"""원문 데이터 소스 로더 — Supabase(bp_reports) 또는 로컬 CSV.

원문 신호 데이터는 Supabase의 테이블(기본 `bp_reports`)에 아카이빙된다. 이 모듈은
그 테이블을 읽어 파이프라인 입력 DataFrame으로 주입한다. 자격증명이 없으면 로컬
CSV로 폴백하므로 오프라인 개발/테스트가 그대로 유지된다.

필요 환경변수 (REST/service_role 방식):
    SUPABASE_URL          프로젝트 URL (https://<ref>.supabase.co)
    SUPABASE_SERVICE_KEY  service_role 키 (서버사이드 읽기, RLS 무관)
    SUPABASE_BP_TABLE     원문 테이블명 (선택, 기본 'bp_reports')
"""

import os
import json
import logging
import pandas as pd

logger = logging.getLogger(__name__)


def _normalize_jsonb(df):
    """Supabase REST는 jsonb 컬럼(opinions/details 등)을 list/dict로 역직렬화한다.

    반면 CSV 경로에서는 같은 컬럼이 JSON '문자열'(예: '[]', '["..."]')로 저장돼 있고,
    다운스트림 전처리(text_processor.clean_text)는 문자열을 가정한다. 두 소스의 입력
    형태를 일치시키기 위해 list/dict 셀을 CSV와 동일한 JSON 문자열로 직렬화한다.
    """
    for col in df.columns:
        if df[col].map(lambda v: isinstance(v, (list, dict))).any():
            df[col] = df[col].map(
                lambda v: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v
            )
    return df

DEFAULT_CSV = "bp_reports_rows_260615.csv"


def supabase_available():
    """REST 읽기에 필요한 자격증명 및 supabase 라이브러리가 모두 갖춰졌는지.

    자격증명이 있어도 supabase 패키지가 미설치면(의존성 생략 환경) auto 소스가
    안전하게 CSV로 폴백하도록 import 가능 여부까지 확인한다.
    """
    try:
        import supabase  # noqa: F401
    except ImportError:
        return False
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_SERVICE_KEY"))


def default_table():
    return os.getenv("SUPABASE_BP_TABLE", "bp_reports")


def load_from_supabase(table=None, page_size=1000):
    """Supabase 테이블 전체를 페이지네이션으로 읽어 DataFrame으로 반환한다.

    supabase-py는 기본 1000행 제한이 있으므로 range로 끝까지 순회한다.
    """
    if not supabase_available():
        raise RuntimeError(
            "SUPABASE_URL / SUPABASE_SERVICE_KEY 환경변수가 필요합니다. "
            "Dashboard → Settings → API 에서 Project URL과 service_role 키를 설정하세요."
        )
    from supabase import create_client  # 지연 import: 미설치 환경에서도 CSV 경로 동작

    client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])
    table = table or default_table()

    rows, start = [], 0
    try:
        while True:
            resp = client.table(table).select("*").range(start, start + page_size - 1).execute()
            batch = resp.data or []
            rows.extend(batch)
            if len(batch) < page_size:
                break
            start += page_size
    except Exception as e:
        url = os.getenv("SUPABASE_URL") or ""
        host = url.split("//")[-1].split("/")[0] if "//" in url else url
        if "allowlist" in str(e).lower():
            raise RuntimeError(
                f"Supabase 호스트 '{host}' 가 네트워크 egress 허용 목록에 없습니다. "
                f"환경 설정 → Network access → Custom 에 이 호스트를 추가하세요."
            ) from e
        raise RuntimeError(f"Supabase 읽기 실패(table='{table}'): {e}") from e
    return _normalize_jsonb(pd.DataFrame(rows))


def load_from_csv(csv_path=DEFAULT_CSV):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    return pd.read_csv(csv_path)


def load_signals(source="auto", csv_path=DEFAULT_CSV, table=None):
    """원문 신호를 로드한다.

    source:
        'auto'     자격증명 있으면 Supabase, 없으면 CSV (기본)
        'supabase' 강제 Supabase (자격증명 없으면 에러)
        'csv'      강제 CSV
    반환: (DataFrame, 실제_사용된_소스)
    """
    chosen = source
    if source == "auto":
        chosen = "supabase" if supabase_available() else "csv"

    if chosen == "supabase":
        df = load_from_supabase(table)
        logger.info("Loaded %d rows from Supabase table '%s'.", len(df), table or default_table())
    elif chosen == "csv":
        df = load_from_csv(csv_path)
        logger.info("Loaded %d rows from CSV '%s'.", len(df), csv_path)
    else:
        raise ValueError(f"알 수 없는 source: {source!r} (auto|supabase|csv 중 하나)")

    return df, chosen
