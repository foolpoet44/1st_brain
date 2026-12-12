#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""주간노트 병합 보조 도구 (명세 6.2: 유일한 수공업 구간).

병합은 사람의 판단이 필요해서 이 도구는 '무엇이 허브에 없는지'를 보여 주고, 사람이 합친
뒤 '유실 0건'을 기계적으로 확인하는 데까지만 돕는다. 자동으로 파일을 합치지 않는다.

    python3 tools/merge_weekly.py report            # 5건 각각의 미중복 단락 후보를 출력
    python3 tools/merge_weekly.py check             # 합친 결과에서 csp-brain 고유 단락 유실 검사
    python3 tools/merge_weekly.py check --record    # 유실 0건이면 매니페스트에 merged 로 기록
    python3 tools/merge_weekly.py stub              # 병합 후보 문단을 각 허브 노트 끝에 초안으로 덧붙임

'고유 단락'의 정의: csp-brain 노트에서 빈 양식(체크박스 껍데기·빈 표 행)이 아닌 의미 있는 블록.
비교는 공백·표 구분선 차이를 무시한 정규화 텍스트로 한다. 이 기준은 사람이 합쳐도 서식이
조금 바뀔 수 있다는 점을 반영한 것이다.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (append_manifest, latest_by_file, nfc, read_manifest,  # noqa: E402
                     sha256_file, atomic_write_bytes)

HUB = Path(__file__).resolve().parent.parent
SOURCES = HUB.parent / "_sources"
MANIFEST = HUB / "tools" / "manifest.jsonl"
CHECKLIST = HUB / "tools" / "archive_checklist_C.csv"

# 허브 쪽 병합 대상은 자동 digest 가 덮어쓸 수 있는 파일이다(weekly-digest 는 주차 형식이 다름).
# 예: 허브 W18 은 220줄짜리 변화 다이제스트라 csp-brain 의 수동 W18 과 문서 성격이 다르다.


def load_merge_rows():
    import csv
    with open(CHECKLIST, encoding="utf-8-sig", newline="") as handle:
        return [r for r in csv.DictReader(handle) if r["disposition"] == "병합"]


def strip_frontmatter(text):
    text = text.replace("\r\n", "\n")
    match = re.match(r"\A---\n.*?\n---\n", text, re.S)
    return text[match.end():] if match else text


def normalize(block):
    """서식 차이(공백, 표 구분선, 체크박스 표기)를 무시하기 위한 비교용 정규화."""
    block = re.sub(r"[ \t]+", " ", block)
    block = re.sub(r"\|\s*[-:]+\s*(\|\s*[-:]+\s*)*\|?", "|", block)
    block = re.sub(r"\s*\|\s*", "|", block)
    return re.sub(r"\s+", " ", block).strip().lower()


def is_empty_shell(block):
    """빈 양식(체크박스만 있는 줄, 빈 표 행, 구분선, 생성 표식)이면 의미가 없다."""
    meaningful = []
    for line in block.splitlines():
        stripped = line.strip()
        if not stripped or stripped == "---" or stripped.startswith("_generated"):
            continue
        if re.fullmatch(r"- \[[ x]\]\s*", stripped):
            continue
        if re.fullmatch(r"[|\s:\-]*", stripped):  # 빈 표 행 / 구분선
            continue
        if re.fullmatch(r">\s*", stripped):
            continue
        if stripped.startswith("#"):  # 헤딩만 있는 블록은 섹션 틀
            continue
        meaningful.append(stripped)
    return not meaningful


def split_units(text):
    """섹션별로 의미 단위(문단·목록 항목·표 행)를 뽑는다. 헤딩은 단위가 아니라 문맥이다."""
    body = strip_frontmatter(text)
    units = []
    heading = ""
    for raw in body.split("\n"):
        line = raw.rstrip()
        if line.startswith("#"):
            heading = line.lstrip("#").strip()
            continue
        stripped = line.strip()
        if not stripped or stripped == "---" or stripped.startswith("_generated"):
            continue
        if re.fullmatch(r"- \[[ x]\]\s*", stripped) or re.fullmatch(r"[|\s:\-]*", stripped):
            continue
        if re.fullmatch(r">\s*", stripped):
            continue
        # 표 머리글 행은 양식 틀이라 의미가 없다.
        if re.fullmatch(r"\|\s*(결정|프로젝트)\s*\|.*", stripped):
            continue
        if stripped.startswith("> Dream Cycle 날짜"):
            continue  # 날짜는 노트별 메타라 병합 대상이 아니다
        if stripped.startswith("<!-- merged-into") or stripped.startswith("<!-- merge-draft") \
                or stripped.startswith("<!-- /merge-draft"):
            continue  # 우리가 남기는 표식은 내용이 아니다(자기 표식 때문에 유실로 오판하지 않기)
        units.append((heading, stripped))
    return units


def mark_source(src, dest_rel):
    """명세 6.2 ③: 병합 완료 후 csp-brain 측 파일에 merged-into 표기를 남긴다(멱등).

    이 표식은 작업 사본에만 쓰인다. 실제 csp-brain 리포에 반영하려면 아카이브 전환 단계(S4)에서
    사람이 커밋해야 하며, 이 도구는 원격에 아무것도 올리지 않는다.
    """
    marker = "<!-- merged-into: 1st_brain/%s -->" % dest_rel
    text = src.read_text(encoding="utf-8")
    if marker in text:
        return False
    atomic_write_bytes(src, (marker + "\n" + text).encode("utf-8"))
    return True


def unique_units(source_text, hub_text):
    hub_norm = {normalize(u) for _, u in split_units(hub_text)}
    hub_all = normalize(hub_text)
    result = []
    for heading, unit in split_units(source_text):
        norm = normalize(unit)
        if norm in hub_norm or (len(norm) > 12 and norm in hub_all):
            continue
        result.append((heading, unit))
    return result


def hub_target(row):
    return HUB / row["dest_path"]


def source_path(row):
    return SOURCES / row["repo"] / row["src_path"]


def cmd_report(rows):
    for row in rows:
        src, dest = source_path(row), hub_target(row)
        print("=" * 72)
        print("%s  ->  %s" % (row["src_path"], row["dest_path"]))
        if not src.exists():
            print("  원본 없음")
            continue
        if not dest.exists():
            print("  허브 대상 없음: 병합이 아니라 이관 대상입니다")
            continue
        items = unique_units(src.read_text(encoding="utf-8"), dest.read_text(encoding="utf-8"))
        hub_lines = len(dest.read_text(encoding="utf-8").splitlines())
        print("  허브 대상 %d줄, csp-brain 고유 단위 %d건" % (hub_lines, len(items)))
        for heading, unit in items:
            print("   [%s] %s" % (heading or "(머리말)", unit[:110]))
        if not items:
            print("  고유 단락 없음(서식 차이만 있음) → 병합은 '기록만' 남기면 됩니다")


def cmd_check(rows, record):
    failures = 0
    latest = latest_by_file(read_manifest(MANIFEST))
    for row in rows:
        src, dest = source_path(row), hub_target(row)
        key = (row["repo"], nfc(row["src_path"]))
        if not src.exists() or not dest.exists():
            print("[FAIL] %s: 원본 또는 허브 대상 없음" % row["src_path"])
            failures += 1
            continue
        lost = unique_units(src.read_text(encoding="utf-8"), dest.read_text(encoding="utf-8"))
        # 허브가 이미 가진 문장은 걸러졌으므로 남은 것이 곧 유실이다.
        if lost:
            print("[FAIL] %s: csp-brain 고유 단락 %d건이 허브에 없음" % (row["src_path"], len(lost)))
            for heading, unit in lost[:5]:
                print("        [%s] %s" % (heading or "(머리말)", unit[:100]))
            failures += 1
        else:
            prev = latest.get(key)
            print("[PASS] %s: 유실 0건 (허브 %s)" % (row["src_path"], row["dest_path"]))
            if record and not (prev and prev.get("status") == "merged"
                               and prev.get("dest_sha256") == sha256_file(dest)):
                # sha256 은 표식을 붙이기 전의 원본 해시로 남긴다(원본 그대로의 지문).
                append_manifest(MANIFEST, {
                    "kind": "file", "mode": "merge", "repo": row["repo"], "file": row["src_path"],
                    "disposition": "병합", "dest": row["dest_path"], "sha256": sha256_file(src),
                    "dest_sha256": sha256_file(dest), "status": "merged", "renamed": False,
                    "identical": False, "note": "고유 단락 유실 0건 확인"})
            if record and mark_source(src, row["dest_path"]):
                print("       원본에 merged-into 표식 추가: %s" % row["src_path"])
    print("합계: %d/%d PASS" % (len(rows) - failures, len(rows)))
    return 1 if failures else 0


def cmd_stub(rows):
    """고유 단락을 허브 노트 끝에 '병합 초안' 블록으로 덧붙인다. 사람이 제자리로 옮기고 지운다.

    기존 내용은 수정하지 않고 끝에 붙이기만 하며, 같은 표식이 이미 있으면 다시 붙이지 않는다.
    """
    touched = 0
    for row in rows:
        src, dest = source_path(row), hub_target(row)
        if not src.exists() or not dest.exists():
            continue
        marker = "<!-- merge-draft: %s -->" % row["src_path"]
        hub_text = dest.read_text(encoding="utf-8")
        if marker in hub_text:
            print("건너뜀(이미 초안 있음): %s" % row["dest_path"])
            continue
        items = unique_units(src.read_text(encoding="utf-8"), hub_text)
        if not items:
            print("건너뜀(고유 단락 없음): %s" % row["dest_path"])
            continue
        lines = ["", marker, "## 병합 초안 — csp-brain %s" % row["src_path"],
                 "> 사람이 알맞은 섹션으로 옮긴 뒤 이 블록을 지운다. merged-into 표기는 원본 쪽에 남긴다.", ""]
        current = None
        for heading, unit in items:
            if heading != current:
                lines.append("### %s" % (heading or "(머리말)"))
                current = heading
            lines.append(unit)
        lines.append("<!-- /merge-draft -->")
        atomic_write_bytes(dest, (hub_text.rstrip("\n") + "\n" + "\n".join(lines) + "\n").encode("utf-8"))
        touched += 1
        print("초안 추가: %s (%d건)" % (row["dest_path"], len(items)))
    print("수정한 허브 노트 %d개" % touched)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="주간노트 병합 보조")
    parser.add_argument("command", choices=["report", "check", "stub"])
    parser.add_argument("--record", action="store_true", help="check 통과 시 매니페스트에 merged 기록")
    args = parser.parse_args(argv)
    rows = load_merge_rows()
    if args.command == "report":
        cmd_report(rows)
        return 0
    if args.command == "stub":
        return cmd_stub(rows)
    return cmd_check(rows, args.record)


if __name__ == "__main__":
    sys.exit(main())
