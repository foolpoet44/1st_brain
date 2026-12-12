# -*- coding: utf-8 -*-
"""tools/ 공용 함수: 해시, 원자적 쓰기, 매니페스트(manifest.jsonl) 입출력.

세 스크립트(build_checklist_C / migrate_c_cluster / merge_weekly)가 같은
매니페스트 형식을 공유해야 "병합 완료" 같은 상태가 서로 보이므로 한곳에 둔다.
"""

import hashlib
import json
import os
import tempfile
import unicodedata
from datetime import datetime, timezone
from pathlib import Path


def nfc(text):
    """macOS 는 파일명을 NFD 로 줄 때가 있어 키 비교 전에 NFC 로 통일한다."""
    return unicodedata.normalize("NFC", text)


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path, chunk=1 << 20):
    """큰 파일(대화 원본 등)도 메모리를 아끼도록 조각 단위로 읽는다.

    심볼릭 링크는 따라가지 않고 '링크 문자열'을 해시한다. 대상이 없는 끊어진 링크
    (예: csp-brain 의 .claude/debug/latest)도 git 은 추적 파일로 취급하기 때문이다.
    """
    if os.path.islink(path):
        return sha256_bytes(("symlink:" + os.readlink(path)).encode("utf-8"))
    if os.path.isdir(path):
        # git 서브모듈(gitlink)은 파일이 아니라 디렉터리로 보인다. 내용이 이 리포의 일부가
        # 아니므로 내용을 해시하지 않고 '디렉터리 항목'임을 나타내는 고정 표식만 남긴다.
        return sha256_bytes(("gitlink-dir:" + Path(path).name).encode("utf-8"))
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def atomic_write_bytes(path, data):
    """임시 파일에 쓴 뒤 교체한다. 도중에 끊겨도 대상 파일이 반쯤 깨지지 않는다."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-", suffix=".part")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(tmp_name, path)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def read_manifest(path):
    """manifest.jsonl 을 읽는다. 없으면 빈 목록. 깨진 줄은 조용히 넘기지 않고 에러."""
    path = Path(path)
    if not path.exists():
        return []
    records = []
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError("manifest %s:%d 파싱 실패: %s" % (path, number, exc))
    return records


def append_manifest(path, record):
    """한 줄 추가(append-only). 이력을 지우지 않는 것이 롤백 보험이다."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    record = dict(record)
    record.setdefault("ts", now_iso())
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def latest_by_file(records):
    """(repo, file) 별 마지막 기록만 남긴다. 나중 기록이 앞선 상태를 덮는다."""
    latest = {}
    for record in records:
        if record.get("kind", "file") != "file":
            continue
        latest[(record["repo"], nfc(record["file"]))] = record
    return latest
