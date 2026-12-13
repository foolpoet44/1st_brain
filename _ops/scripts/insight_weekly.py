#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M3 주간 실행기: 신호 원천 → InsightPipeline → 허브 Signal 노트(Atoms/signals/).

daily-brain.yml 의 insight-weekly 잡이 월요일마다 호출한다.

    python3 _ops/scripts/insight_weekly.py --source auto [--vault PATH] [--csv PATH] [--date YYYY-MM-DD]

종료 코드: 정상 0 (신호 원천이 설정되지 않아 건너뛴 경우도 0), 설정 오류 2, 실행 실패 1.

데이터 보호 원칙 (명세가 요구하는 "원본 권위는 bp_report2 Supabase" 와 같은 뿌리)
  - 신호 원문(summary·opinions)과 조직·개인을 식별할 수 있는 값은 허브 노트에 쓰지 않는다.
    허브는 공개 저장소로 발행될 수 있고, 이 노트는 한 번 커밋되면 이력에서 지울 수 없다.
  - 노트에는 집계(건수·분포)와 신호 ID 앞 8자리, 클러스터 코드, 신규성 점수만 남긴다.
  - LLM 이 없어 비어 있는 산출은 날조하지 않고 '해당 없음'으로 적는다(M3 원본 원칙 그대로).
"""

import argparse
import os
import sys
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
# 이관된 M3 모듈(insight_pipeline, ingestion, persistence ...)은 이 폴더 기준 평면 구조다.
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

DEFAULT_VAULT = HERE.parents[1]
NOTE_DIR = "Atoms/signals"
KST = timezone(timedelta(hours=9))


class SourceUnavailable(RuntimeError):
    """신호 원천이 설정되지 않아 이번 주 실행을 건너뛰어야 하는 상황."""


def iso_week_id(day):
    year, week, _ = day.isocalendar()
    return "%d-W%02d" % (year, week)


def short_ids(values, minimum=8):
    """신호 ID 를 짧게 줄이되, 서로 구별되는 최소 길이로 맞춘다.

    왜: 전체 UUID 는 원천(bp_report2)에서 역추적할 때만 필요하니 노트에는 줄여 쓴다. 그런데 같은
    시기에 만들어진 ID 는 앞부분이 겹칠 수 있어, 길이를 고정하면 서로 다른 신호가 같은 ID 로
    보인다. 모든 ID 가 유일해질 때까지 길이를 늘린다(최대 전체 길이).
    """
    cleaned = [str(v).replace("-", "") for v in values]
    longest = max((len(c) for c in cleaned), default=minimum)
    for length in range(minimum, longest + 1):
        shortened = [c[:length] for c in cleaned]
        if len(set(shortened)) == len(set(cleaned)):
            return shortened
    return cleaned


def load_signals_df(source, csv_path):
    """원천을 읽는다. 자격증명이 없고 CSV 도 없으면 SourceUnavailable 로 건너뛴다."""
    from ingestion.data_source import load_signals, supabase_available

    if source == "auto" and not supabase_available():
        if not csv_path or not Path(csv_path).exists():
            raise SourceUnavailable(
                "SUPABASE_URL/SUPABASE_SERVICE_KEY 가 없고 --csv 도 없음 — 이번 주 인사이트 갱신을 건너뜀")
    kwargs = {"source": source}
    if csv_path:
        kwargs["csv_path"] = str(csv_path)
    df, used = load_signals(**kwargs)
    return df, used


def summarize(results, payload):
    """보고용 집계. 원문 텍스트는 이 함수 어디에서도 읽지 않는다."""
    processed = results.get("processed_data")
    total = 0 if processed is None else len(processed)
    # cluster_labels 는 numpy 배열일 수 있다. `배열 or []` 는 배열의 진리값을 평가해 터지므로
    # (여러 원소를 가진 배열은 True/False 로 못 바꾼다) None 인지만 명시적으로 확인한다.
    raw_labels = results.get("cluster_labels")
    labels = [] if raw_labels is None else list(raw_labels)
    cluster_sizes = Counter(int(l) for l in labels if l is not None)
    noise = cluster_sizes.pop(-1, 0)  # HDBSCAN 의 -1 은 어느 군집에도 속하지 않은 신호

    novelty = results.get("novelty") or []
    novel_rows = []
    if processed is not None:
        ids = processed["id"].tolist() if "id" in processed.columns else []
        labels_for_ids = short_ids(ids) if ids else []
        for i, item in enumerate(novelty):
            if item and item.get("is_novel") and i < len(labels_for_ids):
                score = item.get("novelty_score")
                if score is not None:
                    novel_rows.append((labels_for_ids[i], float(score)))
    novel_rows.sort(key=lambda r: -r[1])

    cluster_refs = Counter()
    if processed is not None and "cluster_ref" in processed.columns:
        for ref in processed["cluster_ref"].tolist():
            if isinstance(ref, str) and ref:
                cluster_refs[ref] += 1

    risk = Counter()
    if processed is not None and "risk_level" in processed.columns:
        for level in processed["risk_level"].tolist():
            if isinstance(level, str) and level:
                risk[level.upper()] += 1

    return {
        "total": total, "cluster_sizes": cluster_sizes, "noise": noise,
        "novel": novel_rows, "cluster_refs": cluster_refs, "risk": risk,
        "backends": results.get("backends") or {},
        "insight_kinds": Counter(i["kind"] for i in payload["insights"]),
        "enrichments": len(payload["enrichments"]),
    }


def render_note(week_id, run_id, source_used, summary, today):
    b = summary["backends"]
    lines = [
        "---",
        "type: Signal",
        'source: "bp_report2 (Supabase) · M3 insight pipeline"',
        "date: %s" % today.isoformat(),
        "tags: [bp-signal, weak-signal, auto-generated]",
        "related_to: []",
        "---",
        "# BP 신호 주간 인사이트 %s" % week_id,
        "",
        "> insight-weekly 잡이 자동 생성했다. 신호 원문과 식별 정보는 이 노트에 쓰지 않는다 — "
        "원본 권위는 bp_report2 Supabase 이다.",
        "",
        "## 핵심 통계",
        "",
        "- 분석한 신호: **%d건** (원천: %s, run: `%s`)" % (summary["total"], source_used, run_id),
    ]
    if summary["risk"]:
        order = ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        parts = ["%s %d" % (k, summary["risk"][k]) for k in order if summary["risk"].get(k)]
        parts += ["%s %d" % (k, v) for k, v in summary["risk"].items() if k not in order]
        lines.append("- 위험도 분포: " + " · ".join(parts))
    sizes = summary["cluster_sizes"]
    if sizes:
        lines.append("- 군집: %d개 (크기 %s) · 어느 군집에도 속하지 않은 신호 %d건"
                     % (len(sizes), ", ".join(str(v) for _, v in sorted(sizes.items())), summary["noise"]))
    else:
        lines.append("- 군집: 형성되지 않음 (신호 %d건 중 군집 밖 %d건)" % (summary["total"], summary["noise"]))
    if summary["cluster_refs"]:
        lines.append("- 클러스터 코드 분포: " + " · ".join(
            "%s %d" % (k, v) for k, v in summary["cluster_refs"].most_common()))
    lines += ["", "## 약한 신호 (신규성 상위)", ""]
    novel_count = len(summary["novel"])
    if summary["novel"]:
        ratio = (100.0 * novel_count / summary["total"]) if summary["total"] else 0.0
        lines.append("신규 판정 %d건 / 전체 %d건 (%.0f%%). 비율이 높으면 판정 기준이 느슨하다는 뜻이므로 "
                     "건수보다 점수 순서를 본다." % (novel_count, summary["total"], ratio))
        lines += ["", "| 신호 ID | 신규성 점수 |", "| ---- | ---- |"]
        lines += ["| `%s` | %.3f |" % (sid, score) for sid, score in summary["novel"][:10]]
    else:
        lines.append("- 이번 주 신규성 기준을 넘은 신호 없음")
    lines += ["", "## 산출 인사이트", ""]
    if summary["insight_kinds"]:
        lines += ["- %s: %d건" % (k, v) for k, v in sorted(summary["insight_kinds"].items())]
    else:
        lines.append("- 없음")
    lines.append("- 신호 보강(enrichment) 행: %d건" % summary["enrichments"])
    lines += [
        "", "## 분석 환경", "",
        "- 임베딩: %s · 차원축소: %s · 군집: %s" % (
            b.get("embedder", "?"), b.get("reducer", "?"), b.get("clusterer", "?")),
        "- LLM 단계(프레임워크 평정·인과 사슬·8-vocab 코딩): %s" % (
            "사용" if b.get("llm_available") else "미사용 — 키가 없어 생략했고 값을 지어내지 않았다"),
        "",
        "## csp-brain 연결점", "",
        "- 신호 해석과 조직 맥락 연결은 사람의 몫이다. 필요하면 [[Signal]] 양식으로 별도 노트를 만든다.",
        "", "## 관련 신호", "",
    ]
    return "\n".join(lines) + "\n"


def write_note(vault, week_id, text):
    """같은 주 재실행은 같은 파일을 덮어쓴다(주 1건 유지). 원자적으로 교체한다."""
    target = Path(vault) / NOTE_DIR / ("bp-signal-insight-%s.md" % week_id)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".md.part")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, target)
    return target


def run(source, csv_path, vault, day, pipeline_cls=None):
    from persistence.insight_exporter import assert_idempotent_keys, build_payload, make_run_id

    df, used = load_signals_df(source, csv_path)
    if pipeline_cls is None:
        from insight_pipeline import InsightPipeline as pipeline_cls
    results = pipeline_cls().run_pipeline(df)
    run_id = make_run_id("hub")
    payload = build_payload(results, run_id)
    assert_idempotent_keys(payload)
    summary = summarize(results, payload)
    week_id = iso_week_id(day)
    path = write_note(vault, week_id, render_note(week_id, run_id, used, summary, day))
    return path, summary


def main(argv=None):
    parser = argparse.ArgumentParser(description="M3 주간 BP 신호 인사이트")
    parser.add_argument("--source", default="auto", choices=["auto", "supabase", "csv"])
    parser.add_argument("--csv", default=None, help="CSV 폴백 경로(데이터는 허브에 두지 않는다)")
    parser.add_argument("--vault", default=str(DEFAULT_VAULT))
    parser.add_argument("--date", default=None, help="YYYY-MM-DD (기본: 오늘, KST)")
    args = parser.parse_args(argv)

    try:
        day = date.fromisoformat(args.date) if args.date else datetime.now(KST).date()
    except ValueError:
        print("잘못된 --date 형식: %s" % args.date, file=sys.stderr)
        return 2
    try:
        path, summary = run(args.source, args.csv, args.vault, day)
    except SourceUnavailable as exc:
        print("skipped: %s" % exc)
        return 0
    except (RuntimeError, FileNotFoundError, ValueError) as exc:
        # 메시지에 키가 섞이지 않도록 data_source 는 호스트명만 노출한다.
        print("실패: %s" % exc, file=sys.stderr)
        return 1
    print("insight note: %s (signals=%d, clusters=%d, novel=%d)" % (
        Path(path).relative_to(args.vault) if Path(path).is_relative_to(args.vault) else path,
        summary["total"], len(summary["cluster_sizes"]), len(summary["novel"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
