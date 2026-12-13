#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 클러스터 마이그레이션 실행기 (명세 6.1, 핵심 구현물 1).

archive_checklist_C.csv 를 읽어 처분 열에 따라 실행한다.

    python3 tools/migrate_c_cluster.py            # R1: dry-run(기본). 아무것도 쓰지 않는다
    python3 tools/migrate_c_cluster.py --apply    # 실제 실행
    python3 tools/migrate_c_cluster.py --verify   # 수용 기준 점검(A1·A3·A4·A8 등)

규칙
  R1 dry-run 이 기본이며 --apply 로만 실수행한다.
  R2 이관처에 동명 파일이 있으면 csp- 접두어를 붙여 이관한다. 덮어쓰기는 금지.
  R3 이관 후 지식 인덱스 점검 — 명세가 말한 generate_synapse.py 는 두 문서를 받아
     시냅스 노트 1건을 만드는 도구라 인덱스 재생성기가 아니다. 그래서 verify 의 A3 에서
     gen_knowledge_index.py 의 발행 판정 함수로 이관 전후 문서 수를 비교한다.
  R4 모든 처분을 manifest.jsonl 에 append 한다(파일, 처분, 이관처, sha256, 타임스탬프).

병합(5건)은 사람의 판단이 필요한 구간이라 이 도구는 건드리지 않는다. tools/merge_weekly.py 가
미중복 단락 추출을 돕고, 끝나면 매니페스트에 merged 로 기록한다.
"""

import argparse
import csv
import importlib.util
import os
import re
import subprocess
import sys
import uuid
from collections import Counter, OrderedDict
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (append_manifest, atomic_write_bytes, latest_by_file, nfc,  # noqa: E402
                     read_manifest, sha256_bytes, sha256_file)

HUB = Path(__file__).resolve().parent.parent
DEFAULT_SOURCES = HUB.parent / "_sources"
CHECKLIST = HUB / "tools" / "archive_checklist_C.csv"
MANIFEST = HUB / "tools" / "manifest.jsonl"
DRYRUN_MANIFEST = HUB / "tools" / "manifest.dryrun.jsonl"
BACKUP_BRANCH = "pre-integration-backup"
WORK_BRANCH = "integration/brain-hub-v1"

# 명세 6.3 의 "허브 기존 파일은 수정하지 않는다" 예외: 이중 실행이라 제거하기로 한 launchd 3종
ALLOWED_HUB_DELETIONS = {
    "_ops/scripts/com.csp-brain.auto-sync.plist",
    "_ops/scripts/com.csp-brain.eval-dashboard.plist",
    "_ops/scripts/com.csp-brain.health-watchdog.plist",
}

DISPOSITIONS = ["이관", "병합", "보관", "참고", "탈락", "폐기"]


# --------------------------------------------------------------------------- 경로 안전
def safe_join(base, rel):
    """base 밖으로 나가는 경로(.., 절대경로)를 거부한다. 심볼릭 링크는 따라가지 않는다."""
    base = Path(os.path.normpath(str(base)))
    target = Path(os.path.normpath(str(base / rel)))
    if target != base and base not in target.parents:
        raise ValueError("경로가 작업 폴더를 벗어납니다: %s" % rel)
    return target


# --------------------------------------------------------------------------- 변환
def rewrite_imports(text):
    """bpr_analytics 의 `src.` 패키지 접두어를 허브 평면 구조로 바꾼다.

    왜: 허브의 _ops/scripts 는 스크립트를 `cd _ops/scripts && python3 x.py` 로 돌리는 평면
    폴더다. 원본의 `from src.mapping.x import` 는 저장소 루트가 sys.path 에 있다는 가정이라
    그대로 두면 import 에러가 난다. 명세가 정한 배치(pipeline 은 insight_pipeline.py 로
    평탄화, 나머지는 패키지 폴더 유지)에 맞춰 경로를 고친다.
    """
    text = re.sub(r"\bfrom src\.pipeline\.(\w+) import", r"from \1 import", text)
    text = re.sub(r"\bfrom src\.(\w+)", r"from \1", text)
    text = re.sub(r"\bimport src\.pipeline\.(\w+)", r"import \1", text)
    text = re.sub(r"\bimport src\.(\w+)", r"import \1", text)
    return text


def apply_transform(name, data):
    if not name:
        return data, []
    if name != "py-imports":
        raise ValueError("알 수 없는 변환: %s" % name)
    text = data.decode("utf-8")
    new = rewrite_imports(text)
    warnings = []
    # 남은 `src` 참조는 자동 변환으로 안전하게 못 고친 것이므로 사람에게 알린다.
    for number, line in enumerate(new.splitlines(), 1):
        if re.search(r"\bsrc\.|from src import|import src\b", line):
            warnings.append("%d행에 src 참조가 남음: %s" % (number, line.strip()[:80]))
    return new.encode("utf-8"), warnings


# --------------------------------------------------------------------------- 입력
def load_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["src_path"] = nfc(row["src_path"])
        row["dest_path"] = nfc(row["dest_path"])
    return rows


def git(hub, *args, check=False):
    proc = subprocess.run(["git", "-C", str(hub)] + list(args), capture_output=True)
    if check and proc.returncode != 0:
        raise RuntimeError("git %s 실패: %s" % (" ".join(args), proc.stderr.decode("utf-8", "replace")))
    return proc.returncode, proc.stdout.decode("utf-8", "replace")


def current_branch(hub):
    return git(hub, "branch", "--show-current")[1].strip()


def branch_exists(hub, name):
    return git(hub, "rev-parse", "--verify", "--quiet", "refs/heads/" + name)[0] == 0


# --------------------------------------------------------------------------- 계획
def plan_copy(row, src_abs, hub, prev):
    """이관·참고 1건의 계획을 세운다. 덮어쓰기를 하지 않는 것이 핵심."""
    result = {"status": None, "dest": None, "sha256": None, "dest_sha256": None,
              "renamed": False, "identical": False, "note": "", "data": None}

    # 이미 적용한 기록이 있으면 그 위치를 존중한다. 사람이 허브에서 고친 파일을 되돌리지 않는다.
    if prev and prev.get("status") == "applied" and prev.get("dest"):
        dest_abs = safe_join(hub, prev["dest"])
        result.update(dest=prev["dest"], sha256=prev.get("sha256"), dest_sha256=prev.get("dest_sha256"))
        if dest_abs.exists():
            result["status"] = "already-applied"
            if sha256_file(dest_abs) != prev.get("dest_sha256"):
                result["note"] = "적용 후 허브에서 수정됨(건드리지 않음)"
            return result
        result["note"] = "이전에 적용했으나 허브에서 사라져 복원"

    if not os.path.lexists(src_abs):
        result["status"] = "source-missing"
        return result

    data = src_abs.read_bytes()
    new_data, warnings = apply_transform(row["transform"], data)
    sha_src = sha256_bytes(data)
    sha_new = sha256_bytes(new_data)
    if warnings:
        result["note"] = "; ".join(warnings[:3])
    dest_rel = result["dest"] or row["dest_path"]
    dest_abs = safe_join(hub, dest_rel)
    # dest 를 반드시 채운다. 이전에는 개명(R2)이 일어난 경우에만 값이 들어가서, 나머지 332건이
    # dest=None 인 채로 --apply 에서 죽었다. dry-run 이 dest 를 보여 주지 않아 놓친 결함이다.
    result.update(sha256=sha_src, dest_sha256=sha_new, data=new_data, dest=dest_rel)

    if not dest_abs.exists():
        result["status"] = "to-copy"
    elif sha256_file(dest_abs) == sha_new:
        result.update(status="identical", identical=True)
    else:
        # R2: 같은 이름이 이미 있다 → csp- 접두어로 개명해 나란히 둔다. 덮어쓰기 금지.
        posix = PurePosixPath(dest_rel)
        renamed_rel = posix.with_name("csp-" + posix.name).as_posix()
        renamed_abs = safe_join(hub, renamed_rel)
        result.update(dest=renamed_rel, renamed=True)
        if not renamed_abs.exists():
            result["status"] = "to-copy"
            result["note"] = ("동명 파일 충돌 → csp- 접두어로 이관 " + result["note"]).strip()
        elif sha256_file(renamed_abs) == sha_new:
            result.update(status="identical", identical=True)
        else:
            result["status"] = "conflict-unresolved"
            result["note"] = "csp- 이름도 이미 존재하고 내용이 다름: 사람이 해결해야 함"
    return result


def plan_all(rows, sources, hub, latest):
    plan = []
    for row in rows:
        repo, src_rel, disp = row["repo"], row["src_path"], row["disposition"]
        src_abs = safe_join(Path(sources) / repo, src_rel)
        prev = latest.get((repo, src_rel))
        item = {"row": row, "src": src_abs, "disp": disp, "dest": None, "status": None,
                "sha256": None, "dest_sha256": None, "renamed": False, "identical": False,
                "note": "", "data": None}

        if disp in ("이관", "참고"):
            item.update(plan_copy(row, src_abs, hub, prev))
        elif disp == "병합":
            item["dest"] = row["dest_path"]
            item["status"] = "merge-done" if (prev and prev.get("status") == "merged") else "merge-pending"
        elif disp == "폐기":
            if os.path.lexists(src_abs):
                item["sha256"] = sha256_file(src_abs)
                item["status"] = "to-delete"
            else:
                item["status"] = "already-deleted"
                item["sha256"] = prev.get("sha256") if prev else None
        else:  # 보관, 탈락
            if os.path.lexists(src_abs):
                item["sha256"] = sha256_file(src_abs)
                item["status"] = "to-keep" if disp == "보관" else "to-drop"
            else:
                item["status"] = "source-missing"
        plan.append(item)
    return plan


# --------------------------------------------------------------------------- 실행
def record_for(item, run_id, status, mode):
    row = item["row"]
    return {"kind": "file", "run_id": run_id, "mode": mode, "repo": row["repo"], "file": row["src_path"],
            "disposition": row["disposition"], "dest": item["dest"], "sha256": item["sha256"],
            "dest_sha256": item["dest_sha256"], "status": status, "renamed": item["renamed"],
            "identical": item["identical"], "note": item["note"]}


def execute(plan, hub, run_id, latest):
    """계획을 실행하고 매니페스트에 기록한다. 실패한 항목은 건너뛰고 끝에서 모아 보고한다."""
    errors = []
    written = 0
    for item in plan:
        status = item["status"]
        row = item["row"]
        try:
            if status == "to-copy":
                atomic_write_bytes(safe_join(hub, item["dest"]), item["data"])
                written += 1
                final = "applied"
            elif status == "identical":
                final = "applied"
            elif status == "to-delete":
                # 자격파일은 허브로 복사하지 않고, 소스 작업 사본에서만 지운다. 원격 이력 정화는 별개.
                os.unlink(item["src"])
                final = "deleted"
            elif status == "to-keep":
                final = "kept"
            elif status == "to-drop":
                final = "dropped"
            else:
                continue  # already-*, merge-*, conflict, source-missing 은 기록하지 않는다
            prev = latest.get((row["repo"], row["src_path"]))
            candidate = record_for(item, run_id, final, "apply")
            same = prev and all(prev.get(k) == candidate[k]
                                for k in ("status", "sha256", "dest", "dest_sha256"))
            if not same:
                append_manifest(MANIFEST, candidate)
        except (OSError, ValueError) as exc:
            errors.append((row["repo"], row["src_path"], str(exc)))
    return written, errors


def validate_plan(plan):
    """쓰기 전에 계획 자체의 일관성을 검사한다. 하나라도 걸리면 apply 는 아무것도 쓰지 않는다.

    왜: 부분 실행은 '일부만 옮겨진 허브'를 만든다. 계획이 깨졌는지는 첫 쓰기 전에 알 수 있으므로
    여기서 한꺼번에 막는 편이 중간에 죽는 것보다 훨씬 싸다.
    """
    problems = []
    seen = {}
    for item in plan:
        row = item["row"]
        label = "%s/%s" % (row["repo"], row["src_path"])
        if item["status"] in ("to-copy", "identical") and not item["dest"]:
            problems.append("%s: 이관처(dest)가 비어 있음" % label)
            continue
        if item["status"] == "to-copy":
            if item["data"] is None:
                problems.append("%s: 쓸 내용(data)이 없음" % label)
            if item["dest"] in seen:
                problems.append("%s: 이관처 %s 가 %s 와 중복" % (label, item["dest"], seen[item["dest"]]))
            seen[item["dest"]] = label
    return problems


def summarize(plan, title):
    table = OrderedDict((d, Counter()) for d in DISPOSITIONS)
    for item in plan:
        table[item["disp"]][item["status"]] += 1
    print("== %s ==" % title)
    for disp, counter in table.items():
        total = sum(counter.values())
        detail = ", ".join("%s %d" % (k, v) for k, v in sorted(counter.items()))
        print("  %-3s %5d  [%s]" % (disp, total, detail))
    renamed = [i for i in plan if i["renamed"] and i["status"] in ("to-copy", "identical", "already-applied")]
    conflicts = [i for i in plan if i["status"] == "conflict-unresolved"]
    warned = [i for i in plan if i["note"] and "src 참조" in i["note"]]
    if renamed:
        print("  R2 개명 이관 %d건:" % len(renamed))
        for i in renamed[:10]:
            print("     %s/%s -> %s" % (i["row"]["repo"], i["row"]["src_path"], i["dest"]))
    for i in conflicts:
        print("  !! 충돌 미해결: %s/%s -> %s" % (i["row"]["repo"], i["row"]["src_path"], i["dest"]))
    for i in warned:
        print("  !! 변환 경고: %s — %s" % (i["row"]["src_path"], i["note"]))
    pending = sum(1 for i in plan if i["status"] == "merge-pending")
    if pending:
        print("  병합 대기 %d건 — tools/merge_weekly.py 로 처리 후 --apply 를 이어가도 됩니다" % pending)
    return len(conflicts)


def write_dryrun_manifest(plan, run_id):
    DRYRUN_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with open(DRYRUN_MANIFEST, "w", encoding="utf-8") as handle:
        for item in plan:
            rec = record_for(item, run_id, "planned:" + item["status"], "dry-run")
            handle.write(__import__("json").dumps(rec, ensure_ascii=False) + "\n")


# --------------------------------------------------------------------------- 검증
def load_index_module(hub):
    spec = importlib.util.spec_from_file_location("gen_knowledge_index", hub / "_ops/scripts/gen_knowledge_index.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def count_publishable(module, hub, paths):
    """gen_knowledge_index.main() 과 같은 기준(.md, 발행 대상, 제외 아님, 파일 존재)으로 센다."""
    count = 0
    for path in paths:
        if not path.endswith(".md"):
            continue
        if not module.publishable(path) or module.excluded(path):
            continue
        if not (hub / path).exists():
            continue
        count += 1
    return count


def verify(rows, sources, hub):
    records = read_manifest(MANIFEST)
    latest = latest_by_file(records)
    results = []

    def check(name, ok, detail):
        results.append((name, ok, detail))

    # V1 처분별 건수: 판정표와 매니페스트 최신 상태가 일치하는가
    want = Counter(r["disposition"] for r in rows)
    okay_status = {"이관": "applied", "참고": "applied", "병합": "merged", "보관": "kept",
                   "탈락": "dropped", "폐기": "deleted"}
    got = Counter()
    for (repo, file), rec in latest.items():
        if rec.get("status") == okay_status.get(rec.get("disposition")):
            got[rec["disposition"]] += 1
    mism = {d: (want[d], got[d]) for d in DISPOSITIONS if want[d] != got[d]}
    check("V1 처분별 건수가 판정표와 일치", not mism,
          " / ".join("%s %d" % (d, want[d]) for d in DISPOSITIONS) if not mism
          else "불일치(판정표,기록): %s" % mism)

    # V2 A1 이관·참고: 허브에 존재하고 sha256 이 기록과 일치
    # 이관 후 사람이 의도적으로 고친 파일은 여기에 이유와 함께 명시한다.
    # (허용 목록 밖의 변조는 계속 실패로 잡힌다. 목록 파일은 "일치"로 세지 않고 따로 보고한다.)
    intentional = {
        "_ops/scripts/tests/bpr/test_data_source.py":
            "원본 테스트가 HR 데이터 CSV(미이관)를 읽어, 합성 CSV 로 대체",
    }
    skipped_intentional = []
    bad = []
    total_copy = 0
    for row in rows:
        if row["disposition"] not in ("이관", "참고"):
            continue
        total_copy += 1
        rec = latest.get((row["repo"], row["src_path"]))
        if not rec or rec.get("status") != "applied":
            bad.append((row["src_path"], "적용 기록 없음"))
            continue
        dest = safe_join(hub, rec["dest"])
        if not dest.exists():
            bad.append((rec["dest"], "허브에 없음"))
        elif sha256_file(dest) != rec["dest_sha256"]:
            if rec["dest"] in intentional:
                skipped_intentional.append(rec["dest"])
            else:
                bad.append((rec["dest"], "sha256 불일치"))
        elif not row["transform"]:
            src = safe_join(Path(sources) / row["repo"], row["src_path"])
            if src.exists() and sha256_file(src) != rec["dest_sha256"]:
                bad.append((rec["dest"], "원본과 다름"))
    check("V2 A1 이관·참고 %d건 sha256 일치" % total_copy, not bad,
          ("모두 일치" if not skipped_intentional else
           "%d건 일치, 의도적 수정 %d건 제외: %s" % (
               total_copy - len(skipped_intentional), len(skipped_intentional),
               "; ".join("%s (%s)" % (p, intentional[p]) for p in skipped_intentional)))
          if not bad else "%d건 실패, 예: %s" % (len(bad), bad[:3]))

    # V3 덮어쓰기 금지: 이관처가 백업 브랜치에 이미 있던 경로이면서 동일 내용이 아니면 위반
    overwritten = []
    for (repo, file), rec in latest.items():
        if rec.get("status") != "applied" or not rec.get("dest") or rec.get("identical"):
            continue
        if git(hub, "cat-file", "-e", "%s:%s" % (BACKUP_BRANCH, rec["dest"]))[0] == 0:
            overwritten.append(rec["dest"])
    check("V3 R2 기존 허브 파일 덮어쓰기 0건", not overwritten,
          "0건" if not overwritten else "위반 %d건: %s" % (len(overwritten), overwritten[:3]))

    # V4 보관: 원본이 그대로 있고 해시가 변하지 않았다
    moved = []
    keep_total = 0
    for row in rows:
        if row["disposition"] != "보관":
            continue
        keep_total += 1
        rec = latest.get((row["repo"], row["src_path"]))
        src = safe_join(Path(sources) / row["repo"], row["src_path"])
        if not rec or not src.exists() or (rec.get("sha256") and sha256_file(src) != rec["sha256"]):
            moved.append(row["src_path"])
    check("V4 보관 %d건(대화 원본 포함)이 아카이브 리포에 그대로 존재" % keep_total, not moved,
          "모두 존재" if not moved else "변경/누락 %d건: %s" % (len(moved), moved[:3]))

    # V5 병합: 5건 모두 merged
    merge_rows = [r for r in rows if r["disposition"] == "병합"]
    pending = [r["src_path"] for r in merge_rows
               if (latest.get((r["repo"], r["src_path"])) or {}).get("status") != "merged"]
    check("V5 병합 %d건 완료(merged 기록)" % len(merge_rows), not pending,
          "완료" if not pending else "대기 %d건: %s" % (len(pending), pending))

    # V6 A8 자격파일: 소스에서 삭제, 허브 작업트리·추적목록·전체 이력 어디에도 없음
    cred_rows = [r for r in rows if r["disposition"] == "폐기"]
    cred_problems = []
    for row in cred_rows:
        if safe_join(Path(sources) / row["repo"], row["src_path"]).exists():
            cred_problems.append("소스에 남아 있음")
    tracked = git(hub, "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.credentials.json")[1].split()
    if tracked:
        cred_problems.append("허브 추적/작업트리: %s" % tracked)
    history = git(hub, "log", "--all", "--oneline", "--", ":(glob)**/.credentials.json")[1].strip()
    if history:
        cred_problems.append("허브 이력에 존재")
    check("V6 A8 .credentials.json 폐기 %d건 · 허브 어디에도 없음" % len(cred_rows), not cred_problems,
          "소스 삭제 확인, 허브 작업트리·이력에 없음" if not cred_problems else "; ".join(cred_problems))

    # V7 A4 주간노트 연속성 W16~W49
    weeks = set()
    for folder in ("outputs/weekly", "weekly"):
        base = hub / folder
        if base.is_dir():
            for entry in base.iterdir():
                m = re.fullmatch(r"2026-W(\d\d)\.md", entry.name)
                if m:
                    weeks.add(int(m.group(1)))
    missing = [w for w in range(16, 50) if w not in weeks]
    check("V7 A4 주간노트 W16~W49 결측 0", not missing,
          "결측 없음" if not missing else "결측 주: %s" % missing)

    # V8 A3 지식 문서 수: 이관 후 발행 대상 문서가 늘었는가
    try:
        module = load_index_module(hub)
        before_paths = git(hub, "ls-tree", "-r", "--name-only", BACKUP_BRANCH)[1].splitlines()
        after_paths = git(hub, "ls-files", "--cached", "--others", "--exclude-standard")[1].splitlines()
        before = count_publishable(module, hub, before_paths)
        after = count_publishable(module, hub, after_paths)
        # 백업에만 있던(지금은 없는) 파일은 exists 검사에서 빠지므로 before 는 상한이 아닌 근사치다.
        check("V8 A3 발행 대상 지식 문서 수 증가", after > before,
              "이관 전 %d → 후 %d (gen_knowledge_index 판정 기준)" % (before, after))
    except Exception as exc:  # 인덱스 모듈 로딩 실패도 검증 실패로 드러낸다
        check("V8 A3 발행 대상 지식 문서 수 증가", False, "계산 실패: %s" % exc)

    # V9 허브 불변: 허브 기존 파일은 삭제하지 않는다(예외: launchd 3종), 수정 목록은 보고
    code, diff = git(hub, "diff", "--name-status", BACKUP_BRANCH)
    deleted = [l.split("\t", 1)[1] for l in diff.splitlines() if l.startswith("D\t")]
    modified = [l.split("\t", 1)[1] for l in diff.splitlines() if l.startswith("M\t")]
    unexpected = [d for d in deleted if d not in ALLOWED_HUB_DELETIONS]
    check("V9 허브 기존 파일 삭제는 launchd 3종뿐", not unexpected,
          "삭제 %d건(허용 목록 내), 수정 %d건: %s" % (len(deleted), len(modified), modified[:8])
          if not unexpected else "예상 밖 삭제: %s" % unexpected[:5])

    # V10 변환 잔여: 이관된 파이썬 파일에 src 참조가 없다
    leftovers = []
    for (repo, file), rec in latest.items():
        if rec.get("status") == "applied" and rec.get("dest", "").endswith(".py") \
                and rec["dest"].startswith("_ops/scripts/"):
            text = safe_join(hub, rec["dest"]).read_text(encoding="utf-8", errors="replace") \
                if safe_join(hub, rec["dest"]).exists() else ""
            if re.search(r"\bfrom src\b|\bimport src\b|\bsrc\.\w+", text):
                leftovers.append(rec["dest"])
    check("V10 이관된 .py 의 `src.` import 잔여 0", not leftovers,
          "0건" if not leftovers else "잔여: %s" % leftovers[:5])

    print("== 검증 결과 ==")
    failed = 0
    for name, ok, detail in results:
        print("  [%s] %s\n         %s" % ("PASS" if ok else "FAIL", name, detail))
        failed += 0 if ok else 1
    print("합계: %d/%d PASS" % (len(results) - failed, len(results)))
    return 1 if failed else 0


# --------------------------------------------------------------------------- 진입점
def main(argv=None):
    parser = argparse.ArgumentParser(description="C 클러스터 마이그레이션 실행기")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="실제로 실행한다(기본은 dry-run)")
    mode.add_argument("--verify", action="store_true", help="수용 기준을 점검한다")
    parser.add_argument("--sources", default=str(DEFAULT_SOURCES), help="원본 리포 사본 폴더")
    parser.add_argument("--checklist", default=str(CHECKLIST))
    parser.add_argument("--hub", default=str(HUB))
    parser.add_argument("--allow-any-branch", action="store_true", help="작업 브랜치 확인을 건너뛴다")
    args = parser.parse_args(argv)

    hub = Path(args.hub).resolve()
    rows = load_rows(args.checklist)

    if args.verify:
        return verify(rows, args.sources, hub)

    latest = latest_by_file(read_manifest(MANIFEST))
    plan = plan_all(rows, args.sources, hub, latest)
    run_id = uuid.uuid4().hex[:12]

    if not args.apply:
        conflicts = summarize(plan, "DRY-RUN (쓰기 없음) run=%s" % run_id)
        problems = validate_plan(plan)
        for message in problems[:10]:
            print("  !! 계획 오류:", message)
        write_dryrun_manifest(plan, run_id)
        print("dry-run 매니페스트:", DRYRUN_MANIFEST)
        return 1 if (conflicts or problems) else 0

    # 명세 W0 준비: 백업 브랜치가 있어야 롤백이 성립한다.
    if not branch_exists(hub, BACKUP_BRANCH):
        print("중단: 백업 브랜치 %s 가 없습니다." % BACKUP_BRANCH, file=sys.stderr)
        return 2
    if not args.allow_any_branch and current_branch(hub) != WORK_BRANCH:
        print("중단: 작업 브랜치가 %s 가 아닙니다(현재 %s)." % (WORK_BRANCH, current_branch(hub)),
              file=sys.stderr)
        return 2
    conflicts = summarize(plan, "APPLY run=%s" % run_id)
    if conflicts:
        print("중단: 해결되지 않은 충돌이 있어 아무것도 쓰지 않았습니다.", file=sys.stderr)
        return 1
    problems = validate_plan(plan)
    if problems:
        for message in problems[:10]:
            print("  !! 계획 오류:", message, file=sys.stderr)
        print("중단: 계획이 일관되지 않아 아무것도 쓰지 않았습니다(%d건)." % len(problems), file=sys.stderr)
        return 1
    written, errors = execute(plan, hub, run_id, latest)
    print("쓴 파일 %d개, 오류 %d건. 매니페스트: %s" % (written, len(errors), MANIFEST))
    for repo, file, message in errors:
        print("  오류:", repo, file, message, file=sys.stderr)
    print("R3: 이관 후 --verify 의 V8 이 gen_knowledge_index 기준 문서 수를 비교합니다.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
