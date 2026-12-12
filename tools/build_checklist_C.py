#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""archive_checklist_C.csv 초안 생성기.

명세(6장)는 판정표를 입력으로 쓰지만 원본 CSV 가 전달되지 않았다. 그래서 명세의
처분 규칙을 코드(RULES)로 옮기고, 5개 원본 리포의 추적 파일 전체에 규칙을 적용해
같은 형식의 판정표를 만든다. 규칙은 위에서부터 처음 맞는 것이 이긴다.

파일 내용은 읽지 않는다. 경로만 보고 처분을 정한다(자격파일·HR 데이터 보호).
"""

import argparse
import csv
import fnmatch
import subprocess
import sys
from collections import Counter, OrderedDict
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import nfc  # noqa: E402

HUB = Path(__file__).resolve().parent.parent
SOURCE_REPOS = ["csp-brain", "my_team", "bp_signal", "bpr_analytics", "obsi_vault26"]

# 명세 6장 요약치. 실제 건수와 나란히 보여 주기 위한 기준선일 뿐 규칙이 아니다.
SPEC_COUNTS = OrderedDict([("이관", 101), ("병합", 5), ("보관", 50),
                           ("참고", 4), ("탈락", 67), ("폐기", 1)])

COLUMNS = ["no", "repo", "src_path", "disposition", "dest_path", "transform", "rule", "note"]


def rule(repo, patterns, disposition, dest="", transform="", rule_id="", note=""):
    if isinstance(patterns, str):
        patterns = [patterns]
    return (repo, tuple(patterns), disposition, dest, transform, rule_id, note)


def _bpr_move(src, dest, rule_id, note):
    return rule("bpr_analytics", src, "이관", dest, "py-imports", rule_id, note)


SUPPORT_NOTE = "명세 표에 없으나 파이프라인이 import 하는 필수 의존성"

RULES = [
    # ---- 공통 -------------------------------------------------------------
    rule("*", "*.gitkeep", "탈락", rule_id="X0", note="빈 폴더 자리표시자"),

    # ---- csp-brain --------------------------------------------------------
    rule("csp-brain", ".claude/.credentials.json", "폐기", rule_id="D1",
         note="OAuth 토큰이 든 자격파일(값은 열람·출력하지 않음). 허브 이관 금지, 소스 사본 삭제. "
              "원격 커밋 이력 정화와 토큰 폐기는 이 도구 범위 밖"),
    rule("csp-brain", ".claude/transcripts/*", "보관", rule_id="K1",
         note="대화 원본: 아카이브 리포 안에 그대로 보관(명세 1.1 기록 불손실)"),
    rule("csp-brain", "knowledge/raw/archive/*", "보관", rule_id="K2",
         note="레거시 대화 샤드와 지도: 아카이브 리포 안에 보관(허브 .gitignore 도 같은 대용량 경로를 제외)"),
    rule("csp-brain", "knowledge/raw/inbox.md", "이관", "inbox/raw/inbox.md", "", "M2",
         note="M2: 미처리 항목의 내용 소화는 사람이 하는 후속 작업"),
    rule("csp-brain", "knowledge/concepts/extracted-*.md", "이관", "Atoms/concepts/{name}", "", "M5a",
         note="M5: 대화 추출 지식(명세는 47건으로 적었으나 실제는 더 많음)"),
    rule("csp-brain", "knowledge/concepts/*.md", "이관", "Atoms/concepts/{name}", "", "M5b",
         note="M5: 수동 개념"),
    rule("csp-brain", "weekly/2026-W17.md", "병합", "outputs/weekly/2026-W17.md", "", "M6m",
         note="허브 기존 주간노트와 병합(미중복 단락만). 이름만 바꿔 이관 금지"),
    rule("csp-brain", "weekly/2026-W18.md", "병합", "outputs/weekly/2026-W18.md", "", "M6m",
         note="허브 기존 주간노트와 병합(미중복 단락만). 이름만 바꿔 이관 금지"),
    rule("csp-brain", "knowledge/weekly/2026-W16.md", "병합", "outputs/weekly/2026-W16.md", "", "M6m",
         note="이중 구조(knowledge/weekly) 중 허브 기존 노트와 겹치는 주"),
    rule("csp-brain", "knowledge/weekly/2026-W17.md", "병합", "outputs/weekly/2026-W17.md", "", "M6m",
         note="이중 구조(knowledge/weekly) 중 허브 기존 노트와 겹치는 주"),
    rule("csp-brain", "knowledge/weekly/2026-W18.md", "병합", "outputs/weekly/2026-W18.md", "", "M6m",
         note="이중 구조(knowledge/weekly) 중 허브 기존 노트와 겹치는 주"),
    rule("csp-brain", "weekly/*.md", "이관", "weekly/{name}", "", "M6", note="M6: 주간노트 아카이브"),
    rule("csp-brain", "knowledge/skills/*.md", "이관", ".agents/skills/{name}", "", "M8",
         note="M8: 기억 스킬 3종과 README"),
    rule("csp-brain", "knowledge/decisions/*.md", "이관", "decisions/{name}", "", "M7a",
         note="M7: 결정 기록"),
    rule("csp-brain", "knowledge/people/*.md", "이관", "people/{name}", "", "M7b",
         note="M7: 허브에 같은 이름이 있으면 R2 로 csp- 접두어를 붙여 이관"),
    rule("csp-brain", "scripts/brain_build.py", "이관", "_ops/scripts/brain_build.py", "", "M4",
         note="M4: 빌드 규칙 편입 대상. 경로 가정이 csp-brain 구조라 편입 시 조정 필요"),
    rule("csp-brain", ["CLAUDE.md", "README.md", "MANUAL.md", "INIT_PROMPT.md"], "참고",
         "docs/archive/csp-brain/{name}", "", "REF", note="참고 문서"),
    rule("csp-brain", ".claude/skills/*", "탈락", rule_id="X-skills",
         note="외부 유래 범용 개발 스킬(명세 M8). 필요하면 재포크. 실제 22종이라 명세의 20종과 다름"),
    rule("csp-brain", ".claude/plugins/*", "탈락", rule_id="X-plugins", note="플러그인 설치본"),
    rule("csp-brain", ".claude/*", "탈락", rule_id="X-claude", note="세션 런타임 부산물·설정 캐시"),
    rule("csp-brain", "_templates/*", "탈락", rule_id="X-tpl", note="명세: _templates 5종 탈락"),
    rule("csp-brain", "scripts/validate_brain.py", "탈락", rule_id="X-validate",
         note="명세 M4: 검증 규칙 중 허브 체크리스트에 없는 것을 반영한 뒤 폐기"),
    rule("csp-brain", "scripts/*", "탈락", rule_id="X-scripts", note="cron·러너 일원화(명세 7장)"),
    rule("csp-brain", ".github/workflows/*", "탈락", rule_id="X-wf", note="통합 스케줄러로 대체(명세 7장)"),
    rule("csp-brain", ["LICENSE.md", ".gitignore"], "탈락", rule_id="X-meta", note="리포 메타 파일"),

    # ---- my_team ----------------------------------------------------------
    rule("my_team", ["src/telegram_listener.py", "src/gemini_client.py", "src/utils/validators.py"],
         "참고", "docs/archive/my_team/{path}", "", "M1ref",
         note="M1 telegram_vault_writer.py 로 로직을 재구현·흡수한 원본. 실행 대상 아님"),
    rule("my_team", ["src/notion_client.py", "notion-templates.md"], "탈락", rule_id="M1x",
         note="Notion 출력 채널 폐지(명세 M1)"),
    rule("my_team", "src/chromadb_client.py", "탈락", rule_id="M1x",
         note="이중 임베딩 인덱스 제거(명세 M1). 단상 유사도 검색을 실제 쓰는지는 M3 이관 후 재판정"),
    rule("my_team", "config/prompts.py", "탈락", rule_id="M1x",
         note="프롬프트 문구는 M1 분석기로 옮긴 뒤 폐기(명세 M1)"),
    rule("my_team", ".github/workflows/*", "탈락", rule_id="X-wf", note="통합 스케줄러로 대체(명세 7장)"),
    rule("my_team", "*", "탈락", rule_id="X-my_team", note="수집기 외 모듈·문서·테스트: 아카이브 리포에 보존"),

    # ---- bp_signal --------------------------------------------------------
    rule("bp_signal", ["BP_Signal_Intelligence_*.md", "agents/*.md", "docs/*.md", "CLAUDE.md"],
         "이관", "docs/archive/bp_signal/{path}", "", "S1",
         note="명세 이관(설계서). 허브 inbox/papers 에는 내용이 다른 개발명세서 사본이 따로 있음"),
    rule("bp_signal", "bp_reports_rows.csv", "탈락", rule_id="S-data",
         note="데이터 파일(내용 미열람). 원본 권위는 bp_report2 Supabase(명세 M3)"),
    rule("bp_signal", "*", "탈락", rule_id="S-x",
         note="명세는 '실행체 없음'이나 실제로는 scripts·migrations·tests 가 있음 — 아카이브 보존, 필요 여부 확인"),

    # ---- bpr_analytics (M3) ----------------------------------------------
    _bpr_move("src/pipeline/insight_pipeline.py", "_ops/scripts/insight_pipeline.py", "B1",
              "M3 코어: 전처리→클러스터링→인사이트 파이프라인"),
    _bpr_move("src/insights/insight_engine.py", "_ops/scripts/insights/insight_engine.py", "B1",
              "M3 코어: 인사이트 엔진"),
    _bpr_move("src/clustering/clusterer.py", "_ops/scripts/clustering/clusterer.py", "B1",
              "M3 코어: 클러스터러"),
    _bpr_move("src/clustering/embedder.py", "_ops/scripts/clustering/embedder.py", "B1",
              "M3 코어: 임베더"),
    _bpr_move("src/mapping/cluster_classifier.py", "_ops/scripts/mapping/cluster_classifier.py", "B1",
              "M3 코어: 클러스터 분류"),
    _bpr_move("src/mapping/cross_mapper.py", "_ops/scripts/mapping/cross_mapper.py", "B1",
              "M3 코어: 교차 매핑"),
    _bpr_move("src/preprocessing/text_processor.py", "_ops/scripts/preprocessing/text_processor.py",
              "B2", SUPPORT_NOTE),
    _bpr_move("src/evaluation/framework_evaluator.py", "_ops/scripts/evaluation/framework_evaluator.py",
              "B2", SUPPORT_NOTE),
    _bpr_move("src/llm/manual_store.py", "_ops/scripts/llm/manual_store.py", "B2", SUPPORT_NOTE),
    _bpr_move("src/ingestion/data_source.py", "_ops/scripts/ingestion/data_source.py", "B2",
              "신호 원문 읽기(Supabase 또는 CSV 폴백)"),
    _bpr_move("src/persistence/insight_exporter.py", "_ops/scripts/persistence/insight_exporter.py", "B2",
              "산출물 적재 계약 변환(bp_report2 연계용)"),
    rule("bpr_analytics",
         ["src/clustering/__init__.py", "src/evaluation/__init__.py", "src/ingestion/__init__.py",
          "src/insights/__init__.py", "src/llm/__init__.py", "src/mapping/__init__.py",
          "src/persistence/__init__.py", "src/preprocessing/__init__.py"],
         "이관", "_ops/scripts/{pkgpath}", "", "B-init", note="패키지 표식(빈 파일)"),
    _bpr_move("tests/test_smoke.py", "_ops/scripts/tests/bpr/test_smoke.py", "B-test",
              "오프라인 스모크 테스트(합성 데이터)"),
    _bpr_move("tests/test_exporter.py", "_ops/scripts/tests/bpr/test_exporter.py", "B-test",
              "적재 계약 테스트(합성 데이터)"),
    _bpr_move("tests/test_manual_llm.py", "_ops/scripts/tests/bpr/test_manual_llm.py", "B-test",
              "수동 LLM 답안 저장소 테스트"),
    _bpr_move("tests/test_data_source.py", "_ops/scripts/tests/bpr/test_data_source.py", "B-test",
              "데이터 소스 테스트"),
    rule("bpr_analytics", ["README.md", "docs/*", "EX_Insight_Mining_Pipeline_*.md"], "참고",
         "docs/archive/bpr_analytics/{path}", "", "B-ref", note="M3 배경 문서"),
    rule("bpr_analytics", "frontend/*", "탈락", rule_id="B-x", note="Next 대시보드: 4벌→2벌 정리(명세 M3)"),
    rule("bpr_analytics", ["run_analysis.py", "run_batch.py", "main.py", "scripts/*", "src/llm/export_tasks.py"],
         "탈락", rule_id="B-x", note="독립 러너는 통합 cron 으로 대체(명세 M3)"),
    rule("bpr_analytics", ["*.csv", "*.html", "EX_Insight_Mining_Report_*.md"], "탈락", rule_id="B-data",
         note="데이터·분석 결과물(내용 미열람). 원본 권위는 bp_report2 Supabase(명세 M3)"),
    rule("bpr_analytics", "*", "탈락", rule_id="B-x2",
         note="적재용 signal_loader·CI·설정 등: 허브에서 쓰지 않음(아카이브 보존)"),

    # ---- obsi_vault26 (M9) -----------------------------------------------
    rule("obsi_vault26", "Templates/*.md", "이관", "templates/obsi-strategy/{name}", "", "O1",
         note="M9: 양식 7종. Jekyll Liquid({{ }}) 충돌을 피하려 발행 제외 폴더 templates/ 에 두고 Type/ 에서 링크로 등록"),
    rule("obsi_vault26",
         ["01-Strategic-Messages/CEO-2025-*.md", "02-Strategic-Themes/DX-Transformation.md",
          "03-Strategic-Objectives/SO-001-*.md", "06-Progress-Tracking/Dashboard-2025.md"],
         "이관", "inbox/notes/{name}", "", "O2", note="M9: 표본 적재(살아있는 내용물 4건)"),
    rule("obsi_vault26", "*", "탈락", rule_id="O-x", note="설치 스크립트·안내문·설정 캐시(명세 M9)"),

    # ---- 그물망: 여기까지 왔다면 규칙에 구멍이 있다는 뜻 ----------------------
    rule("*", "*", "탈락", rule_id="DEFAULT", note="미분류 — 규칙 점검 필요"),
]


def classify(repo, path):
    """첫 번째로 맞는 규칙의 처분을 돌려준다."""
    for rule_repo, patterns, disposition, dest, transform, rule_id, note in RULES:
        if rule_repo not in ("*", repo):
            continue
        if not any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns):
            continue
        posix = PurePosixPath(path)
        pkg = PurePosixPath(*posix.parts[1:]) if posix.parts and posix.parts[0] == "src" else posix
        dest_path = dest.format(name=posix.name, path=path, pkgpath=pkg.as_posix())
        return disposition, dest_path, transform, rule_id, note
    raise AssertionError("도달 불가: DEFAULT 규칙이 모든 경로를 받는다")


def list_files(repo_dir):
    """git ls-files -z 로 추적 파일 목록을 얻는다(한글·공백 파일명 안전)."""
    proc = subprocess.run(["git", "-C", str(repo_dir), "ls-files", "-z"],
                          capture_output=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError("git ls-files 실패(%s): %s" % (repo_dir, proc.stderr.decode("utf-8", "replace")))
    return sorted(nfc(item.decode("utf-8")) for item in proc.stdout.split(b"\0") if item)


def build_rows(sources_dir):
    rows = []
    number = 0
    for repo in SOURCE_REPOS:
        repo_dir = Path(sources_dir) / repo
        if not (repo_dir / ".git").exists():
            raise SystemExit("원본 리포 사본이 없습니다: %s" % repo_dir)
        for path in list_files(repo_dir):
            number += 1
            disposition, dest, transform, rule_id, note = classify(repo, path)
            rows.append({"no": number, "repo": repo, "src_path": path, "disposition": disposition,
                         "dest_path": dest, "transform": transform, "rule": rule_id, "note": note})
    return rows


def write_csv(rows, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig: 엑셀로 열어도 한글이 깨지지 않게 BOM 을 붙인다.
    with open(path, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows):
    counts = Counter(row["disposition"] for row in rows)
    print("판정표 초안: %d행" % len(rows))
    print("%-4s %7s %7s" % ("처분", "실제", "명세"))
    for name, spec in SPEC_COUNTS.items():
        print("%-4s %7d %7d" % (name, counts.get(name, 0), spec))
    print("-- 리포별 처분 --")
    per_repo = Counter((row["repo"], row["disposition"]) for row in rows)
    for repo in SOURCE_REPOS:
        parts = ["%s %d" % (name, per_repo[(repo, name)]) for name in SPEC_COUNTS if per_repo[(repo, name)]]
        print("%-14s %s" % (repo, " · ".join(parts)))
    unclassified = [row for row in rows if row["rule"] == "DEFAULT"]
    print("미분류(DEFAULT 규칙): %d건" % len(unclassified))
    for row in unclassified[:20]:
        print("   ", row["repo"], row["src_path"])
    return len(unclassified)


def main(argv=None):
    parser = argparse.ArgumentParser(description="archive_checklist_C.csv 초안 생성")
    parser.add_argument("--sources", default=str(HUB.parent / "_sources"), help="원본 리포 사본 폴더")
    parser.add_argument("--out", default=str(HUB / "tools" / "archive_checklist_C.csv"))
    args = parser.parse_args(argv)

    rows = build_rows(args.sources)
    write_csv(rows, args.out)
    unclassified = summarize(rows)
    print("저장:", args.out)
    return 1 if unclassified else 0


if __name__ == "__main__":
    sys.exit(main())
