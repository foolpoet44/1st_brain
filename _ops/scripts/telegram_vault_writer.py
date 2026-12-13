#!/usr/bin/env python3
"""BRAIN-HUB M1 — 단상 수집기 (텔레그램 -> Gemini 1차 분석 -> 1st_brain 볼트 적립).

my_team 의 telegram_listener / notion_client / gemini_client 를 대체한다.

[왜 이런 구조인가]
- GitHub Actions 에는 상시 실행 봇 프로세스가 없다. 그래서 "계속 듣는 봇" 대신
  우체통을 한 번 열어 쌓인 편지를 한꺼번에 꺼내는 방식(getUpdates pull)을 쓴다.
- 우체통에서 편지를 꺼낸 뒤 "어디까지 읽었는지"를 offset 파일에 적어 두어야
  다음 실행에서 같은 편지를 또 읽지 않는다. 그래도 혹시 중복으로 읽는 상황
  (offset 파일 유실, 중간 실패)이 생기면 노트 안의 HTML 주석 마커(<!-- tg:ID -->)가
  두 번째 방어선이 되어 같은 단상이 두 번 적히는 것을 막는다(멱등성).
- 분석(Gemini)은 수집과 분리한다. 키가 없거나 API 가 죽어도 단상 수집은 계속된다.

사용법:
    python _ops/scripts/telegram_vault_writer.py {pull|analyze|run} [--vault PATH] [--date YYYY-MM-DD]

환경변수: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, GEMINI_API_KEY
종료 코드: 0 정상 / 1 일부 실패 / 2 설정 오류
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set

logger = logging.getLogger("telegram_vault_writer")

# ---------------------------------------------------------------------------
# 상수 (my_team src/utils/validators.py 에서 그대로 이식)
# ---------------------------------------------------------------------------

# 한국은 서머타임이 없으므로 고정 오프셋(+09:00)으로 충분하다.
# zoneinfo 는 OS 에 tzdata 가 없으면 실패할 수 있어 Actions/윈도우에서의 위험을 피한다.
KST = timezone(timedelta(hours=9), "KST")

# 볼트 루트 기본값: _ops/scripts/telegram_vault_writer.py -> parents[2] 가 볼트 루트.
DEFAULT_VAULT_ROOT = Path(__file__).resolve().parents[2]

VALID_SOURCES = ["telegram", "apple_notes", "notion", "email"]
VALID_CATEGORIES = ["업무", "학습", "개인", "아이디어"]
VALID_PRIORITIES = ["high", "medium", "low"]
VALID_SENTIMENTS = ["positive", "negative", "neutral", "thoughtful"]
VALID_ENERGY_LEVELS = ["high", "medium", "low"]
VALID_ACTION_TYPES = ["research", "implement", "review", "schedule", "none"]

MIN_LEN = 10
MAX_LEN = 4000

# 기본 모델. 구글은 모델을 반년 안팎으로 종료한다(gemini-2.0-flash 는 2026-06-01 종료,
# 이후 호출은 HTTP 404). 코드를 고치지 않고 바꿀 수 있게 환경변수 GEMINI_MODEL 을 우선한다.
# 현재 권장 모델: https://ai.google.dev/gemini-api/docs/deprecations
DEFAULT_GEMINI_MODEL = "gemini-3.6-flash"
GEMINI_MODEL = DEFAULT_GEMINI_MODEL  # 하위 호환(기존 import 보호)
GEMINI_WAIT_SECONDS = 4.0  # 무료 한도 15 req/min -> 요청 사이 4초 (my_team 과 동일)

DIGEST_HEADING = "## 소화"
OFFSET_RELPATH = Path("_ops") / "state" / "telegram_offset.json"


# ---------------------------------------------------------------------------
# 예외
# ---------------------------------------------------------------------------

class ValidationError(Exception):
    """입력 데이터가 규칙을 어길 때 (거절하고 다음 메시지로 진행)."""


class ConfigError(Exception):
    """토큰/설정 누락 등 실행 자체가 불가능한 상태 (종료 코드 2)."""


class TransportError(Exception):
    """HTTP 호출 실패. 메시지에는 URL/토큰을 절대 담지 않는다."""


class TelegramError(Exception):
    """Telegram Bot API 호출 실패 (메시지는 마스킹됨)."""


class GeminiError(Exception):
    """Gemini API 호출 실패 (메시지는 마스킹됨)."""


# ---------------------------------------------------------------------------
# 비밀값 마스킹
# ---------------------------------------------------------------------------

_TOKEN_PATTERN = re.compile(r"bot\d+:[A-Za-z0-9_-]+")
_BARE_TOKEN_PATTERN = re.compile(r"\d{6,}:[A-Za-z0-9_-]{20,}")


def mask_secrets(text: str, *secrets: Optional[str]) -> str:
    """문자열에서 알려진 비밀값과 텔레그램 토큰 형태를 가린다.

    왜: Bot API 는 토큰이 URL 경로에 들어간다. 예외/로그에 URL 이 섞이면
    Actions 로그(공개 가능)에 토큰이 남으므로, 출력 직전에 반드시 가린다.
    """
    text = str(text)
    for secret in secrets:
        if secret:
            text = text.replace(secret, "***")
    text = _TOKEN_PATTERN.sub("bot***", text)
    text = _BARE_TOKEN_PATTERN.sub("***", text)
    return text


# ---------------------------------------------------------------------------
# 데이터 클래스
# ---------------------------------------------------------------------------

@dataclass
class Thought:
    """단상 1건. timestamp 는 ISO 문자열(KST 권장; 오프셋이 있으면 KST 로 변환한다)."""
    update_id: int
    chat_id: Any
    timestamp: str
    content: str
    source: str = "telegram"


@dataclass
class Insight:
    """Gemini 1차 분석 결과. note_date + thought_ref 로 어느 단상의 소화인지 가리킨다."""
    note_date: str
    thought_ref: int
    category: str = "기타"
    subcategory: str = "미분류"
    topics: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    sentiment: str = "neutral"
    priority: str = "low"
    needs_action: bool = False
    action_type: str = "none"
    suggested_action: Optional[str] = None
    title: str = ""
    summary: str = ""
    tags: List[str] = field(default_factory=list)
    energy_level: str = "medium"
    analysis_failed: bool = False  # 파싱/검증 실패로 기본값을 쓴 경우 True
    model: str = ""  # 실제 호출한 모델명 (노트에 출처로 표기)


@dataclass
class ParsedThought:
    """노트 파일에서 마커로 다시 읽어낸 단상."""
    update_id: int
    time: str
    content: str


# ---------------------------------------------------------------------------
# 정제 / 검증 (my_team validators 규칙 이식)
# ---------------------------------------------------------------------------

# 비밀값 형식 가림.
# 이유: 단상에 API 키가 섞이면 노트에 그대로 저장되고, GitHub 푸시 보호가 그 커밋을 거부한다.
# 푸시가 막히면 offset 파일도 못 올라가 다음 실행이 같은 메시지를 다시 가져오므로,
# 이후 모든 수집이 멈춘다. 그래서 저장 전에 형식만 보고 가린다(GitHub 탐지 대상과 같은 종류).
# 가린 자리는 어떤 종류였는지만 남긴다. 원문은 텔레그램 쪽에만 남는다.
_SECRET_PATTERNS = [
    ("GOOGLE_API_KEY", re.compile(r"AIza[0-9A-Za-z_-]{30,}")),
    # 서비스 계정에 묶인 새 형식의 구글 API 키(AQ. 로 시작). GitHub 푸시 보호가 별도 종류로 차단한다
    ("GOOGLE_API_KEY_SA", re.compile(r"(?<![A-Za-z0-9_-])AQ\.[A-Za-z0-9_-]{20,}")),
    # 순서 주의: sk-ant- 는 아래 일반 sk- 패턴에도 걸리므로 구체적인 것을 먼저 둔다
    ("ANTHROPIC_KEY", re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}")),
    ("OPENAI_KEY", re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}")),
    # OAuth Client ID 자체는 공개용 식별자지만 GitHub 푸시 보호가 차단 대상으로 보므로 가린다
    ("GOOGLE_OAUTH_CLIENT_ID", re.compile(r"[0-9]{6,}-[a-z0-9]{20,}\.apps\.googleusercontent\.com")),
    ("GOOGLE_OAUTH_CLIENT_SECRET", re.compile(r"GOCSPX-[A-Za-z0-9_-]{20,}")),
    ("GITHUB_TOKEN", re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}")),
    ("GITHUB_PAT", re.compile(r"github_pat_[A-Za-z0-9_]{40,}")),
    ("SLACK_TOKEN", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("TELEGRAM_BOT_TOKEN", re.compile(r"(?<![0-9])[0-9]{8,10}:[A-Za-z0-9_-]{35}(?![A-Za-z0-9_-])")),
    ("AWS_ACCESS_KEY", re.compile(r"(?:AKIA|ASIA)[0-9A-Z]{16}")),
    ("JWT", re.compile(r"eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{10,}")),
    ("PRIVATE_KEY", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]


def redact_secrets(content: str) -> str:
    """알려진 비밀값 형식을 [REDACTED:종류] 로 바꾼다. 해당 없으면 입력 그대로."""
    for name, rx in _SECRET_PATTERNS:
        content = rx.sub("[REDACTED:%s]" % name, content)
    return content


def sanitize_content(content: str) -> str:
    """콘텐츠 정제.

    my_team 원본은 `\\s+ -> ' '` 로 줄바꿈까지 모두 지워 뒤의 "연속 줄바꿈 정리"가
    사실상 죽은 코드였다. 의도(문단 보존)를 살려, 줄 안의 공백만 하나로 줄이고
    줄바꿈은 최대 2개까지 유지한다. 마크다운 노트에서는 문단 구분이 의미가 있기 때문이다.
    """
    if not content:
        return ""
    content = redact_secrets(content.replace("\r\n", "\n").replace("\r", "\n").strip())
    lines = [re.sub(r"[^\S\n]+", " ", line).strip() for line in content.split("\n")]
    content = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", content)


def _parse_timestamp(value: str) -> datetime:
    """ISO 문자열 -> KST datetime. 오프셋이 없으면 KST 로 간주한다."""
    if not isinstance(value, str):
        raise ValidationError(f"유효하지 않은 타임스탬프 형식: {value!r}")
    try:
        # Python 3.10 의 fromisoformat 은 'Z' 접미사를 못 읽으므로 치환한다.
        dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        raise ValidationError(f"유효하지 않은 타임스탬프 형식: {value}") from None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=KST)
    return dt.astimezone(KST)


def validate_thought(thought: Thought) -> None:
    """Raw Thought 검증 (validate_raw_thought 이식). 위반 시 ValidationError."""
    if not isinstance(thought.update_id, int) or isinstance(thought.update_id, bool):
        raise ValidationError(f"update_id 는 정수여야 합니다: {thought.update_id!r}")
    if thought.timestamp in (None, ""):
        raise ValidationError("필수 필드 누락: timestamp")
    if not thought.source:
        raise ValidationError("필수 필드 누락: source")
    if thought.content is None:
        raise ValidationError("필수 필드 누락: content")
    if not isinstance(thought.content, str):
        raise ValidationError("content는 문자열이어야 합니다")

    length = len(thought.content.strip())
    if length < MIN_LEN:
        raise ValidationError(f"단상이 너무 짧습니다 (최소 {MIN_LEN}자, 현재: {length}자)")
    if length > MAX_LEN:
        raise ValidationError(f"단상이 너무 깁니다 (최대 {MAX_LEN}자, 현재: {length}자)")

    if thought.source not in VALID_SOURCES:
        raise ValidationError(f"유효하지 않은 소스: {thought.source}")
    _parse_timestamp(thought.timestamp)


def validate_analysis_result(data: dict) -> None:
    """AI 분석 결과 검증 (validate_analysis_result 이식)."""
    required = ["category", "subcategory", "topics", "keywords",
                "sentiment", "energy_level", "priority", "needs_action"]
    for name in required:
        if name not in data:
            raise ValidationError(f"분석 결과 필수 필드 누락: {name}")
    if data["category"] not in VALID_CATEGORIES:
        raise ValidationError(f"유효하지 않은 카테고리: {data['category']}")
    if data["priority"] not in VALID_PRIORITIES:
        raise ValidationError(f"유효하지 않은 우선순위: {data['priority']}")
    if data["sentiment"] not in VALID_SENTIMENTS:
        raise ValidationError(f"유효하지 않은 감정: {data['sentiment']}")
    if data["energy_level"] not in VALID_ENERGY_LEVELS:
        raise ValidationError(f"유효하지 않은 에너지 레벨: {data['energy_level']}")
    if not isinstance(data["topics"], list):
        raise ValidationError("topics는 배열이어야 합니다")
    if not isinstance(data["keywords"], list):
        raise ValidationError("keywords는 배열이어야 합니다")
    if data.get("needs_action", False):
        if data.get("action_type") not in VALID_ACTION_TYPES:
            raise ValidationError("액션이 필요하면 유효한 action_type이 필요합니다")


def _check_note_date(note_date: str) -> str:
    """YYYY-MM-DD 형식 확인. 파일명으로 쓰이므로 경로 조작('../')도 여기서 차단한다."""
    if not isinstance(note_date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", note_date):
        raise ValidationError(f"note_date 형식 오류(YYYY-MM-DD): {note_date!r}")
    try:
        date.fromisoformat(note_date)
    except ValueError:
        raise ValidationError(f"존재하지 않는 날짜: {note_date}") from None
    return note_date


# ---------------------------------------------------------------------------
# 마크다운 보조 함수
# ---------------------------------------------------------------------------

def _escape_md(text: str) -> str:
    """사용자/AI 텍스트가 노트의 구조(마커 주석, 헤딩)를 깨지 않도록 무해화한다.

    왜: 파서가 '<!-- tg:ID -->' 와 '### ' 줄로 단상 경계를 찾는다. 본문에 같은 모양이
    들어 있으면 멱등성 검사나 파싱이 속을 수 있다.
    """
    text = text.replace("<!--", "&lt;!--").replace("-->", "--&gt;")
    # '# 제목' 처럼 공백이 뒤따르는 헤딩만 이스케이프 ('#태그' 는 태그이므로 그대로 둔다)
    return re.sub(r"^(#{1,6})([ \t])", r"\\\1\2", text, flags=re.MULTILINE)


def _one_line(text: Any) -> str:
    """한 줄 필드용: 모든 공백을 하나로 접고 무해화."""
    return _escape_md(re.sub(r"\s+", " ", str(text or "")).strip())


def _clean_tag(tag: Any) -> str:
    """태그 -> '#' 와 공백 없는 형태 (옵시디언 태그 규칙)."""
    tag = re.sub(r"\s+", "-", str(tag).strip().lstrip("#"))
    return re.sub(r"[^\w\-/가-힣]", "", tag)


def _atomic_write(path: Path, text: str) -> None:
    """임시파일에 쓴 뒤 os.replace — 도중에 죽어도 원본 노트는 온전하다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except FileNotFoundError:
            pass
        raise


def _set_fm_field(text: str, key: str, value: str) -> str:
    """프론트매터의 한 줄 필드를 교체(없으면 추가). 프론트매터가 없으면 그대로 둔다.

    왜 YAML 파서를 안 쓰나: 표준 라이브러리에 YAML 이 없고, 사람이 손으로 쓴
    프론트매터를 재직렬화하면 서식이 망가진다. 필요한 한 줄만 정밀하게 바꾼다.
    """
    m = re.match(r"---\n(.*?)\n---[ \t]*(?:\n|\Z)", text, re.DOTALL)
    if not m:
        return text
    fm = m.group(1)
    line_re = re.compile(rf"^{re.escape(key)}:.*$", re.MULTILINE)
    if line_re.search(fm):
        new_fm = line_re.sub(lambda _m: f"{key}: {value}", fm, count=1)
    else:
        new_fm = f"{fm}\n{key}: {value}"
    return text[:m.start(1)] + new_fm + text[m.end(1):]


_DIGEST_RE = re.compile(r"^## 소화[ \t]*$", re.MULTILINE)
_THOUGHT_RE = re.compile(
    r"^### (\d{2}:\d{2})[ \t]*\n<!-- tg:(\d+) -->[ \t]*\n(.*?)(?=^#{2,3} |\Z)",
    re.MULTILINE | re.DOTALL,
)


def parse_thoughts(text: str) -> List[ParsedThought]:
    """노트 텍스트에서 `<!-- tg:ID -->` 마커 블록을 읽어 단상 목록을 만든다.

    '## 소화' 이후는 분석 영역이므로 제외한다(거기엔 '### ' 헤딩이 또 있다).
    """
    m = _DIGEST_RE.search(text)
    head = text[:m.start()] if m else text
    return [ParsedThought(int(uid), hhmm, body.strip())
            for hhmm, uid, body in _THOUGHT_RE.findall(head)]


def parse_digested_ids(text: str) -> Set[int]:
    """이미 소화(분석 기록)된 단상 id 집합."""
    return {int(x) for x in re.findall(r"<!-- digest:(\d+) -->", text)}


# ---------------------------------------------------------------------------
# VaultWriter
# ---------------------------------------------------------------------------

class VaultWriter:
    """my_team notion_client.py 를 대체하는 볼트 출력기 (inbox/notes/YYYY-MM-DD.md)."""

    def __init__(self, vault_root: Optional[Path] = None,
                 clock: Optional[Callable[[], datetime]] = None):
        self.vault_root = Path(vault_root) if vault_root else DEFAULT_VAULT_ROOT
        self.notes_dir = self.vault_root / "inbox" / "notes"
        # 시계를 주입 가능하게: 테스트가 '오늘'에 의존하지 않도록
        self._clock = clock or (lambda: datetime.now(KST))

    # -- 경로 ---------------------------------------------------------------
    def note_path(self, note_date: str) -> Path:
        return self.notes_dir / f"{_check_note_date(note_date)}.md"

    @staticmethod
    def note_date_of(thought: Thought) -> str:
        """단상의 노트 날짜 = KST 기준 날짜 (UTC 15:00 이후는 다음 날)."""
        return _parse_timestamp(thought.timestamp).strftime("%Y-%m-%d")

    def has_thought(self, thought: Thought) -> bool:
        """같은 update_id 가 이미 노트에 있는가 (멱등성 사전 확인)."""
        path = self.note_path(self.note_date_of(thought))
        if not path.exists():
            return False
        return f"<!-- tg:{thought.update_id} -->" in path.read_text(encoding="utf-8")

    # -- 단상 ---------------------------------------------------------------
    def write_thought(self, thought: Thought) -> Path:
        """단상 1건을 inbox/notes/YYYY-MM-DD.md 에 append. 같은 update_id 는 1회만."""
        thought = Thought(**{**thought.__dict__, "content": sanitize_content(thought.content)})
        validate_thought(thought)

        dt = _parse_timestamp(thought.timestamp)
        note_date = dt.strftime("%Y-%m-%d")
        hhmm = dt.strftime("%H:%M")
        path = self.note_path(note_date)

        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        if f"<!-- tg:{thought.update_id} -->" in existing:
            logger.info("이미 기록된 단상 (update_id=%s) — 건너뜀", thought.update_id)
            return path

        block = f"### {hhmm}\n<!-- tg:{thought.update_id} -->\n{_escape_md(thought.content)}\n"

        if not existing.strip():
            text = (self._new_frontmatter(note_date, hhmm)
                    + f"\n# {note_date}\n\n{block}")
        else:
            m = _DIGEST_RE.search(existing)
            if m:
                # 소화 섹션이 이미 있으면 새 단상은 그 위(단상 영역)에 끼워 넣는다.
                head, tail = existing[:m.start()], existing[m.start():]
                text = head.rstrip("\n") + "\n\n" + block + "\n" + tail
            else:
                text = existing.rstrip("\n") + "\n\n" + block
            text = _set_fm_field(text, "updated", note_date)

        _atomic_write(path, text)
        return path

    @staticmethod
    def _new_frontmatter(note_date: str, hhmm: str) -> str:
        """허브 Frontmatter 표준 + inbox/notes 실제 노트(type: daily) 관례를 따른다.

        generated.by=csp, evidence=confirmed: 단상 원문은 CSP 본인의 직접 진술이다.
        (AI 해석은 '## 소화' 섹션에서 [inferred] 로 따로 표시하고 evidence 를 mixed 로 올린다.)
        processed 필드는 넣지 않는다 — M4 소화기/INGEST 가 '미처리'로 인식해야 하므로.
        """
        return (
            "---\n"
            f'title: "{note_date} 텔레그램 단상"\n'
            f"created: {note_date}\n"
            f"updated: {note_date}\n"
            f"time: {hhmm}\n"
            "type: daily\n"
            "status: Active\n"
            "tags: [telegram, inbox]\n"
            "source: telegram\n"
            f"generated: {{by: csp, at: {note_date}}}\n"
            "evidence: confirmed\n"
            "---\n"
        )

    # -- 소화 ---------------------------------------------------------------
    def write_insight(self, insight: Insight) -> Path:
        """분석 결과를 같은 노트의 '## 소화' 섹션에 append. 같은 단상은 1회만."""
        if not isinstance(insight.thought_ref, int) or isinstance(insight.thought_ref, bool):
            raise ValidationError(f"thought_ref 는 update_id(정수)여야 합니다: {insight.thought_ref!r}")
        path = self.note_path(insight.note_date)
        if not path.exists():
            raise FileNotFoundError(f"노트가 없습니다: {path.name}")

        text = path.read_text(encoding="utf-8")
        if f"<!-- digest:{insight.thought_ref} -->" in text:
            logger.info("이미 소화된 단상 (update_id=%s) — 건너뜀", insight.thought_ref)
            return path

        source = next((t for t in parse_thoughts(text) if t.update_id == insight.thought_ref), None)
        if source is None:
            raise ValidationError(f"노트에 원 단상이 없습니다 (update_id={insight.thought_ref})")

        block = self._digest_block(insight, source.time)
        m = _DIGEST_RE.search(text)
        if m:
            # 소화 섹션 '끝'(다음 '## ' 헤딩 직전 또는 파일 끝)에 붙인다.
            nxt = re.search(r"^## ", text[m.end():], re.MULTILINE)
            end = m.end() + nxt.start() if nxt else len(text)
            tail = text[end:]
            new = text[:end].rstrip("\n") + "\n\n" + block + (("\n" + tail) if tail else "")
        else:
            new = text.rstrip("\n") + f"\n\n{DIGEST_HEADING}\n\n" + block

        new = _set_fm_field(new, "updated", self._clock().strftime("%Y-%m-%d"))
        new = _set_fm_field(new, "evidence", "mixed")  # 원문 confirmed + AI 해석 inferred
        _atomic_write(path, new)
        return path

    @staticmethod
    def _digest_block(ins: Insight, hhmm: str) -> str:
        """Type/Idea.md 양식: 관련 문서 [[링크]] + #태그. 인식 상태(epistemic-status) 표시 포함."""
        title = _one_line(ins.title) or "제목 없음"
        lines = [f"### {hhmm} · {title}", f"<!-- digest:{ins.thought_ref} -->"]
        model = ins.model or DEFAULT_GEMINI_MODEL
        if ins.analysis_failed:
            lines.append(f"> [unknown] 분석 실패 — 기본값 사용 ({model}). 수동 확인 필요")
        else:
            lines.append(f"> [inferred] Gemini 1차 분석 ({model}) — 원문은 위 단상 블록 [confirmed]")
        lines.append("")
        if ins.summary:
            lines += [_escape_md(ins.summary.strip()), ""]

        cat = _one_line(ins.category)
        sub = _one_line(ins.subcategory)
        lines.append(f"- 분류: {cat} / {sub}")
        if ins.topics:
            lines.append("- 주제: " + ", ".join(_one_line(t) for t in ins.topics))
        if ins.keywords:
            lines.append("- 키워드: " + ", ".join(_one_line(k) for k in ins.keywords))
        lines.append(f"- 감정·우선순위: {_one_line(ins.sentiment)} · {_one_line(ins.priority)}")
        if ins.needs_action:
            action = _one_line(ins.suggested_action) if ins.suggested_action else "-"
            lines.append(f"- 액션: {_one_line(ins.action_type)} — {action}")
        # Idea.md 가 '아이디어 기반 프로젝트/개념화' 문서 타입이므로 아이디어 분류만 링크한다.
        if ins.category == "아이디어":
            lines.append("- 관련 문서: [[Idea]]")
        tags = []
        for t in ins.tags:
            ct = _clean_tag(t)
            if ct and ct not in tags:
                tags.append(ct)
        if tags:
            lines.append("- 태그: " + " ".join(f"#{t}" for t in tags))
        return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# HTTP 전송 (주입 가능)
# ---------------------------------------------------------------------------

Transport = Callable[[str, Optional[dict], Dict[str, str]], dict]


def urllib_transport(url: str, payload: Optional[dict], headers: Dict[str, str],
                     timeout: float = 30.0) -> dict:
    """urllib 기반 JSON 호출. payload 가 있으면 POST, 없으면 GET.

    예외 메시지에는 URL 을 넣지 않고 `from None` 으로 원인 체인도 끊는다
    (HTTPError 객체가 토큰이 든 URL 을 들고 있기 때문).
    """
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req_headers = {"Content-Type": "application/json", **headers}
    req = urllib.request.Request(url, data=data, headers=req_headers,
                                 method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (https 고정 URL)
            body = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        raise TransportError(f"HTTP {e.code}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise TransportError(f"네트워크 오류: {type(e).__name__}") from None
    try:
        parsed = json.loads(body)
    except ValueError:
        raise TransportError("응답이 JSON 형식이 아닙니다") from None
    if not isinstance(parsed, dict):
        raise TransportError("응답 JSON 이 객체가 아닙니다")
    return parsed


# ---------------------------------------------------------------------------
# TelegramPuller
# ---------------------------------------------------------------------------

@dataclass
class PullResult:
    pulled: int = 0        # 새로 노트에 기록된 단상
    skipped_dup: int = 0   # 이미 기록돼 있어 건너뜀
    ignored: int = 0       # 허용 chat 외 / 텍스트 아님 / 명령어
    rejected: int = 0      # 검증 위반(길이 등)
    failed: int = 0        # 쓰기 실패 등
    dates: Set[str] = field(default_factory=set)
    last_update_id: Optional[int] = None


class TelegramPuller:
    """getUpdates 를 한 번 호출해 새 메시지를 일괄 수집한다."""

    API = "https://api.telegram.org/bot{token}/{method}"

    def __init__(self, token: str, chat_id: str, writer: VaultWriter,
                 transport: Optional[Transport] = None,
                 clock: Optional[Callable[[], datetime]] = None):
        if not token:
            raise ConfigError("TELEGRAM_BOT_TOKEN 이 설정되지 않았습니다")
        if not str(chat_id or "").strip():
            # my_team 은 chat_id 미설정 시 모두 허용했지만, 볼트에 쓰는 경로이므로
            # 허용 대상이 없으면 아예 실행하지 않는 쪽(fail closed)을 택한다.
            raise ConfigError("TELEGRAM_CHAT_ID 가 설정되지 않았습니다")
        self._token = token
        self._chat_id = str(chat_id).strip()
        self._writer = writer
        self._transport = transport or urllib_transport
        self._clock = clock or (lambda: datetime.now(KST))
        self.offset_path = writer.vault_root / OFFSET_RELPATH

    # -- offset -------------------------------------------------------------
    def load_offset(self) -> Optional[int]:
        """마지막으로 처리한 update_id. 없거나 깨졌으면 None (중복은 마커가 막아 준다)."""
        if not self.offset_path.exists():
            return None
        try:
            data = json.loads(self.offset_path.read_text(encoding="utf-8"))
            value = data["last_update_id"]
            if isinstance(value, int) and not isinstance(value, bool):
                return value
        except (OSError, ValueError, KeyError, TypeError):
            pass
        logger.warning("offset 파일을 읽을 수 없어 처음부터 가져옵니다 (중복은 마커로 방지)")
        return None

    def save_offset(self, last_update_id: int) -> None:
        payload = {"last_update_id": last_update_id,
                   "updated_at": self._clock().isoformat(timespec="seconds")}
        _atomic_write(self.offset_path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")

    # -- 호출 ---------------------------------------------------------------
    def _get_updates(self, offset: Optional[int]) -> List[dict]:
        url = self.API.format(token=self._token, method="getUpdates")
        payload: Dict[str, Any] = {"limit": 100, "timeout": 0, "allowed_updates": ["message"]}
        if offset is not None:
            payload["offset"] = offset
        try:
            resp = self._transport(url, payload, {})
        except Exception as e:  # 전송 계층이 무엇을 던지든 토큰을 가려서 다시 던진다
            raise TelegramError("getUpdates 호출 실패: "
                                + mask_secrets(e, self._token)) from None
        if not isinstance(resp, dict) or not resp.get("ok"):
            desc = resp.get("description", "unknown") if isinstance(resp, dict) else "invalid"
            raise TelegramError("getUpdates 응답 오류: " + mask_secrets(desc, self._token))
        result = resp.get("result", [])
        if not isinstance(result, list):
            raise TelegramError("getUpdates 응답 형식 오류")
        return result

    # -- 수집 ---------------------------------------------------------------
    def pull(self) -> PullResult:
        res = PullResult()
        last_saved = self.load_offset()
        offset = last_saved + 1 if last_saved is not None else None
        updates = self._get_updates(offset)
        ignored_foreign = 0
        last_handled: Optional[int] = None

        for upd in sorted((u for u in updates if isinstance(u, dict)
                           and isinstance(u.get("update_id"), int)),
                          key=lambda u: u["update_id"]):
            uid = upd["update_id"]
            msg = upd.get("message")
            chat = msg.get("chat", {}) if isinstance(msg, dict) else {}

            if not isinstance(msg, dict) or str(chat.get("id", "")) != self._chat_id:
                # 허용되지 않은 발신자: 내용·ID 는 로그에 남기지 않고 건수만 센다.
                ignored_foreign += 1
                res.ignored += 1
                last_handled = uid
                continue

            text = msg.get("text")
            if not isinstance(text, str) or text.lstrip().startswith("/"):
                # 사진·스티커 등 텍스트가 아닌 메시지, 그리고 /start 같은 명령어
                res.ignored += 1
                last_handled = uid
                continue

            thought = Thought(update_id=uid, chat_id=str(chat.get("id")),
                              timestamp=self._message_time(msg), content=text)
            try:
                if self._writer.has_thought(thought):
                    res.skipped_dup += 1
                else:
                    self._writer.write_thought(thought)
                    res.pulled += 1
                res.dates.add(self._writer.note_date_of(thought))
            except ValidationError as e:
                logger.warning("단상 거절 (update_id=%s): %s", uid, e)
                res.rejected += 1
            except OSError as e:
                # 쓰기 실패: 이후 메시지로 넘어가면 offset 이 이 메시지를 건너뛰어
                # 영구 유실되므로 여기서 멈추고 offset 을 올리지 않는다.
                logger.error("노트 쓰기 실패 (update_id=%s): %s", uid, mask_secrets(e, self._token))
                res.failed += 1
                break
            last_handled = uid

        if ignored_foreign:
            logger.warning("허용되지 않은 chat 의 메시지 %d건 무시", ignored_foreign)

        if last_handled is not None and (last_saved is None or last_handled > last_saved):
            try:
                self.save_offset(last_handled)
                res.last_update_id = last_handled
            except OSError as e:
                # offset 저장 실패는 치명적이지 않다: 다음 실행이 같은 메시지를 보더라도 마커가 막는다.
                logger.error("offset 저장 실패: %s", e)
                res.failed += 1
        else:
            res.last_update_id = last_saved
        return res

    def _message_time(self, msg: dict) -> str:
        raw = msg.get("date")
        if isinstance(raw, (int, float)) and not isinstance(raw, bool):
            return datetime.fromtimestamp(raw, KST).isoformat()
        return self._clock().isoformat()


# ---------------------------------------------------------------------------
# GeminiAnalyzer
# ---------------------------------------------------------------------------

# my_team ANALYSIS_PROMPT + TITLE/SUMMARY/TAG 프롬프트의 규칙을 한 번의 호출로 합쳤다.
# 왜: 원본은 단상당 4번 호출(+각 4초 대기)인데, Actions 실행 시간과 무료 한도(15 req/min)를
# 아끼기 위해서다. 판단 기준 문구는 원본 그대로 유지한다.
ANALYSIS_PROMPT = """당신은 일상 단상을 분석하는 전문가입니다.

다음 단상을 분석하고 **반드시 JSON 형식으로만** 응답하세요:

"__CONTENT__"

다음 형식으로 응답:
{
  "category": "업무|학습|개인|아이디어",
  "subcategory": "구체적 분류 (예: 리더십평가, Python, 투자)",
  "topics": ["주요 토픽1", "주요 토픽2", "주요 토픽3"],
  "keywords": ["키워드1", "키워드2", "키워드3", "키워드4", "키워드5"],
  "sentiment": "positive|negative|neutral|thoughtful",
  "energy_level": "high|medium|low",
  "priority": "high|medium|low",
  "needs_action": true|false,
  "action_type": "research|implement|review|schedule|none",
  "suggested_action": "구체적인 액션 (액션 필요시)",
  "title": "15자 이내 제목",
  "summary": "2-3문장 요약",
  "tags": ["태그1", "태그2", "태그3"]
}

판단 기준:
- category: 업무=직장/프로젝트 관련, 학습=새로운 지식, 개인=일상/감정, 아이디어=창의적 발상
- priority: high=즉시 처리 필요, medium=중요하지만 여유 있음, low=참고용
- needs_action: 실행 가능한 구체적 액션이 있으면 true
- sentiment: 감정 톤 파악
- title: 동사형으로 시작, 15자 이내(공백 포함), 핵심만, 구체적으로
- summary: 핵심 내용만, 객관적 톤, 2-3문장, 액션이 있으면 포함
- tags: 3-7개, 명사형, 구체적으로, 도구/기술명은 그대로

JSON만 출력하고 다른 텍스트는 포함하지 마세요.
"""


def _parse_json_response(text: str) -> dict:
    """응답 JSON 파싱 (my_team 방식): 그대로 -> ```json 펜스 제거 -> 중괄호 구간 추출."""
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        cleaned = re.sub(r"```json\s*", "", text or "")
        cleaned = re.sub(r"```\s*", "", cleaned).strip()
        try:
            data = json.loads(cleaned)
        except ValueError:
            start, end = cleaned.find("{"), cleaned.rfind("}")
            if start < 0 or end <= start:
                raise ValueError("JSON 을 찾을 수 없습니다") from None
            data = json.loads(cleaned[start:end + 1])
    if not isinstance(data, dict):
        raise ValueError("JSON 최상위가 객체가 아닙니다")
    return data


class GeminiAnalyzer:
    """Gemini generateContent REST 호출로 단상을 1차 분석한다."""

    ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def __init__(self, api_key: Optional[str] = None, transport: Optional[Transport] = None,
                 sleep: Callable[[float], None] = time.sleep,
                 wait_seconds: float = GEMINI_WAIT_SECONDS, model: Optional[str] = None):
        self._key = (api_key or "").strip()
        self._transport = transport or urllib_transport
        self._sleep = sleep
        self._wait = wait_seconds
        # 우선순위: 인자 > 환경변수 GEMINI_MODEL > 기본값. 빈 문자열은 "미설정"으로 본다
        # (GitHub Actions 에서 빈 변수가 그대로 넘어오는 경우를 막는다).
        self._model = (model or os.environ.get("GEMINI_MODEL", "")).strip() or DEFAULT_GEMINI_MODEL
        self._calls = 0

    @property
    def available(self) -> bool:
        return bool(self._key)

    def analyze(self, content: str, note_date: str, thought_ref: int) -> Optional[Insight]:
        """키가 없으면 None(분석 건너뜀). API 호출 실패는 GeminiError.

        응답이 왔는데 JSON 이 깨졌거나 검증에 실패하면 기본값 + analysis_failed=True.
        (호출 실패와 달리 재시도해도 같은 결과일 가능성이 커서 '분석 실패'로 기록한다.)
        """
        if not self.available:
            logger.warning("GEMINI_API_KEY 없음 — 분석 건너뜀")
            return None

        if self._calls > 0:
            self._sleep(self._wait)  # 요청 사이 대기 (15 req/min 한도)
        self._calls += 1

        prompt = ANALYSIS_PROMPT.replace("__CONTENT__", content)
        url = self.ENDPOINT.format(model=self._model)
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.3, "maxOutputTokens": 2000},
        }
        # 키는 URL 쿼리(?key=) 대신 헤더로 보낸다 -> URL/로그/예외에 키가 섞이지 않는다.
        try:
            resp = self._transport(url, payload, {"x-goog-api-key": self._key})
        except Exception as e:
            msg = "Gemini 호출 실패 (모델=%s): %s" % (self._model, mask_secrets(e, self._key))
            if "404" in str(e):
                # 키가 틀리면 400/403 이 온다. 404 는 모델이 없거나 종료됐다는 뜻이다.
                msg += (" — 모델이 종료되었을 수 있습니다. GEMINI_MODEL 을 "
                        "https://ai.google.dev/gemini-api/docs/deprecations 의 현재 모델로 바꾸세요")
            raise GeminiError(msg) from None

        try:
            text = resp["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError):
            text = ""  # 안전 필터 차단 등으로 후보가 없는 경우 -> 아래에서 '분석 실패' 처리
        if not str(text).strip():
            # 비어 있는 이유를 남긴다: MAX_TOKENS(출력 한도로 잘림) / SAFETY(차단) / 후보 없음.
            # 단상 내용이나 응답 본문은 남기지 않고 사유 코드만 기록한다.
            try:
                reason = resp["candidates"][0].get("finishReason", "없음")
            except (KeyError, IndexError, TypeError, AttributeError):
                reason = "후보 없음(%s)" % (resp.get("promptFeedback", {}).get("blockReason", "원인 불명")
                                          if isinstance(resp, dict) else "응답 형식 이상")
            logger.warning("Gemini 응답이 비어 있음 (update_id=%s, 사유=%s)", thought_ref, reason)
        insight = self._to_insight(text, content, note_date, thought_ref)
        insight.model = self._model
        return insight

    @staticmethod
    def _to_insight(text: str, content: str, note_date: str, thought_ref: int) -> Insight:
        try:
            data = _parse_json_response(text)
            validate_analysis_result(data)
        except (ValueError, ValidationError) as e:
            logger.warning("분석 결과 파싱/검증 실패 (update_id=%s): %s — 기본값 사용", thought_ref, e)
            head = re.sub(r"\s+", " ", content).strip()
            return Insight(note_date=note_date, thought_ref=thought_ref,
                           title=head[:15], summary=head[:100], analysis_failed=True)

        def as_list(v: Any) -> List[str]:
            return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []

        needs_action = bool(data.get("needs_action", False))
        suggested = data.get("suggested_action")
        return Insight(
            note_date=note_date, thought_ref=thought_ref,
            category=data["category"], subcategory=str(data.get("subcategory") or "미분류"),
            topics=as_list(data["topics"]), keywords=as_list(data["keywords"]),
            sentiment=data["sentiment"], priority=data["priority"],
            needs_action=needs_action,
            action_type=data.get("action_type", "none") if needs_action else "none",
            suggested_action=str(suggested) if (needs_action and suggested) else None,
            title=re.sub(r"\s+", " ", str(data.get("title") or "")).strip()[:15]
            or re.sub(r"\s+", " ", content).strip()[:15],
            summary=str(data.get("summary") or "").strip(),
            tags=as_list(data.get("tags"))[:10],
            energy_level=data["energy_level"],
        )


# ---------------------------------------------------------------------------
# 분석 단계 / CLI
# ---------------------------------------------------------------------------

@dataclass
class AnalyzeResult:
    analyzed: int = 0
    failed: int = 0
    skipped_no_key: int = 0


def analyze_dates(writer: VaultWriter, analyzer: GeminiAnalyzer,
                  dates: List[str]) -> AnalyzeResult:
    """각 날짜 노트에서 '소화되지 않은' 단상만 분석해 write_insight (재실행 안전)."""
    res = AnalyzeResult()
    for note_date in dates:
        path = writer.note_path(note_date)
        if not path.exists():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as e:
            logger.error("노트 읽기 실패 (%s): %s", path.name, e)
            res.failed += 1
            continue
        done = parse_digested_ids(text)
        for thought in parse_thoughts(text):
            if thought.update_id in done:
                continue
            if not analyzer.available:
                res.skipped_no_key += 1
                continue
            try:
                insight = analyzer.analyze(thought.content, note_date, thought.update_id)
                if insight is None:
                    res.skipped_no_key += 1
                    continue
                writer.write_insight(insight)
                res.analyzed += 1
            except (GeminiError, ValidationError, OSError) as e:
                # 한 건 실패가 나머지를 막지 않는다. 소화 마커가 없으므로 다음 실행에서 재시도된다.
                logger.error("분석/기록 실패 (update_id=%s): %s", thought.update_id, e)
                res.failed += 1
    return res


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="telegram_vault_writer.py",
        description="텔레그램 단상 -> Gemini 1차 분석 -> 1st_brain 볼트 적립 (BRAIN-HUB M1)")
    p.add_argument("command", choices=["pull", "analyze", "run"],
                   help="pull=수집, analyze=분석, run=수집 후 분석")
    p.add_argument("--vault", help="볼트 루트 경로 (기본: 이 스크립트 기준 parents[2])")
    p.add_argument("--date", help="분석 대상 날짜 YYYY-MM-DD (기본: 오늘+어제 KST)")
    return p


def main(argv: Optional[List[str]] = None, env: Optional[Dict[str, str]] = None,
         tg_transport: Optional[Transport] = None, gemini_transport: Optional[Transport] = None,
         sleep: Callable[[float], None] = time.sleep,
         clock: Optional[Callable[[], datetime]] = None) -> int:
    """CLI 진입점. 종료 코드: 0 정상 / 1 일부 실패 / 2 설정 오류."""
    args = build_parser().parse_args(argv)  # 인자 오류는 argparse 가 코드 2 로 종료
    env = os.environ if env is None else env
    clock = clock or (lambda: datetime.now(KST))
    secrets = [env.get("TELEGRAM_BOT_TOKEN"), env.get("GEMINI_API_KEY")]

    vault = Path(args.vault).expanduser().resolve() if args.vault else DEFAULT_VAULT_ROOT
    if not vault.is_dir():
        logger.error("볼트 경로가 없습니다: %s", vault)
        return 2
    if args.date:
        try:
            _check_note_date(args.date)
        except ValidationError as e:
            logger.error("--date 오류: %s", e)
            return 2

    writer = VaultWriter(vault, clock=clock)
    pull_res = PullResult()
    ana_res = AnalyzeResult()
    touched: Set[str] = set()

    try:
        if args.command in ("pull", "run"):
            try:
                puller = TelegramPuller(env.get("TELEGRAM_BOT_TOKEN", ""),
                                        env.get("TELEGRAM_CHAT_ID", ""), writer,
                                        transport=tg_transport, clock=clock)
            except ConfigError as e:
                logger.error("설정 오류: %s", e)
                return 2
            try:
                pull_res = puller.pull()
                touched = set(pull_res.dates)
            except TelegramError as e:
                logger.error("수집 실패: %s", e)
                pull_res.failed += 1  # run 이면 이미 쌓인 노트의 분석은 계속한다

        if args.command in ("analyze", "run"):
            analyzer = GeminiAnalyzer(env.get("GEMINI_API_KEY"), transport=gemini_transport,
                                      sleep=sleep)
            if args.command == "analyze" and not analyzer.available:
                logger.error("설정 오류: GEMINI_API_KEY 가 설정되지 않았습니다")
                return 2
            if args.date:
                dates = {args.date}
            else:
                today = clock().astimezone(KST).date()
                dates = {today.isoformat(), (today - timedelta(days=1)).isoformat()}
            ana_res = analyze_dates(writer, analyzer, sorted(dates | touched))
    except Exception as e:  # 예상 밖 오류도 토큰이 섞이지 않게 마스킹해서 보고
        logger.error("예기치 못한 오류: %s: %s", type(e).__name__, mask_secrets(e, *secrets))
        return 1

    failed = pull_res.failed + ana_res.failed
    print(f"pulled={pull_res.pulled} skipped_dup={pull_res.skipped_dup} "
          f"ignored={pull_res.ignored} analyzed={ana_res.analyzed} failed={failed} "
          f"rejected={pull_res.rejected} analysis_skipped={ana_res.skipped_no_key}")
    return 1 if failed else 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stderr,
                        format="%(levelname)s %(name)s: %(message)s")
    sys.exit(main())
