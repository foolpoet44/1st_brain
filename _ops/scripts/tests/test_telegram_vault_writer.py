"""telegram_vault_writer 테스트 — 전부 tmp_path + 가짜 transport, 네트워크 호출 0."""
import json
import logging
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pytest

# tests/ 폴더에는 __init__.py 가 없으므로(요구사항) 상위 scripts/ 를 직접 경로에 추가한다.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import telegram_vault_writer as tvw  # noqa: E402
from telegram_vault_writer import (  # noqa: E402
    GeminiAnalyzer, GeminiError, Insight, TelegramError, TelegramPuller, TransportError,
    Thought, VaultWriter, ValidationError,
)

TOKEN = "123456789:AAFakeTokenValueForTestsOnly_abcdefghij"
CHAT = "4242"
GEMINI_KEY = "AIzaFakeGeminiKeyForTests0000000000"


# ---------------------------------------------------------------------------
# 도우미
# ---------------------------------------------------------------------------

def epoch(y, mo, d, h, mi, tz=timezone.utc) -> int:
    return int(datetime(y, mo, d, h, mi, tzinfo=tz).timestamp())


def make_update(uid, text, chat=CHAT, date=None):
    msg = {"message_id": uid, "chat": {"id": int(chat)},
           "date": date or epoch(2026, 12, 11, 1, 30)}  # UTC 01:30 = KST 10:30
    if text is not None:
        msg["text"] = text
    return {"update_id": uid, "message": msg}


class FakeTelegram:
    """getUpdates 흉내: offset 이상의 update 만 돌려준다."""

    def __init__(self, updates):
        self.updates = updates
        self.calls = []

    def __call__(self, url, payload, headers):
        self.calls.append((url, payload))
        off = (payload or {}).get("offset")
        res = [u for u in self.updates if off is None or u["update_id"] >= off]
        return {"ok": True, "result": res}


GOOD_ANALYSIS = {
    "category": "아이디어", "subcategory": "자동화", "topics": ["볼트", "텔레그램"],
    "keywords": ["수집", "분석"], "sentiment": "thoughtful", "energy_level": "high",
    "priority": "medium", "needs_action": True, "action_type": "implement",
    "suggested_action": "수집기 구현", "title": "수집기 만들기",
    "summary": "텔레그램 단상을 볼트에 쌓는다.", "tags": ["자동화", "telegram"],
}


def gemini_reply(text):
    return {"candidates": [{"content": {"parts": [{"text": text}]}}]}


class FakeGemini:
    def __init__(self, reply=None, error=None):
        self.reply = reply if reply is not None else gemini_reply(json.dumps(GOOD_ANALYSIS, ensure_ascii=False))
        self.error = error
        self.calls = []

    def __call__(self, url, payload, headers):
        self.calls.append((url, payload, headers))
        if self.error:
            raise self.error
        return self.reply


def thought(uid=1, content="오늘 떠오른 단상입니다 열자 이상", ts="2026-12-11T10:30:00+09:00"):
    return Thought(update_id=uid, chat_id=CHAT, timestamp=ts, content=content)


def split_frontmatter(text):
    assert text.startswith("---\n")
    fm, _, body = text[4:].partition("\n---\n")
    return fm, body


@pytest.fixture
def vault(tmp_path):
    return tmp_path / "vault"


@pytest.fixture
def writer(vault):
    vault.mkdir()
    return VaultWriter(vault, clock=lambda: datetime(2026, 12, 12, 9, 0, tzinfo=tvw.KST))


# ---------------------------------------------------------------------------
# VaultWriter
# ---------------------------------------------------------------------------

def test_default_vault_root_is_two_levels_above_script():
    assert VaultWriter().vault_root == Path(tvw.__file__).resolve().parents[2]


def test_new_note_has_frontmatter(writer):
    path = writer.write_thought(thought())
    assert path == writer.vault_root / "inbox" / "notes" / "2026-12-11.md"
    fm, body = split_frontmatter(path.read_text(encoding="utf-8"))
    for expected in ("created: 2026-12-11", "updated: 2026-12-11", "time: 10:30",
                     "type: daily", "status: Active", "source: telegram",
                     "tags: [telegram, inbox]", "evidence: confirmed"):
        assert expected in fm
    assert "processed" not in fm  # M4 가 '미처리'로 인식해야 한다
    assert "### 10:30\n<!-- tg:1 -->\n오늘 떠오른 단상입니다 열자 이상" in body


def test_append_same_day(writer):
    writer.write_thought(thought(1, "첫 번째 단상입니다 충분히 길게", "2026-12-11T09:05:00+09:00"))
    path = writer.write_thought(thought(2, "두 번째 단상입니다 충분히 길게", "2026-12-11T21:40:00+09:00"))
    text = path.read_text(encoding="utf-8")
    assert text.count("---\n") == 2  # 프론트매터는 한 번만
    assert "### 09:05\n<!-- tg:1 -->" in text and "### 21:40\n<!-- tg:2 -->" in text
    assert text.index("tg:1") < text.index("tg:2")
    assert len(tvw.parse_thoughts(text)) == 2


def test_duplicate_update_id_is_idempotent(writer):
    p1 = writer.write_thought(thought(7))
    before = p1.read_text(encoding="utf-8")
    p2 = writer.write_thought(thought(7))
    assert p1 == p2
    assert p2.read_text(encoding="utf-8") == before
    assert before.count("<!-- tg:7 -->") == 1


@pytest.mark.parametrize("content", ["짧아요", "         ", "가" * 9])
def test_too_short_rejected(writer, content):
    with pytest.raises(ValidationError):
        writer.write_thought(thought(content=content))
    assert not (writer.vault_root / "inbox" / "notes").exists()  # 거절 시 파일도 안 만든다


def test_length_boundaries(writer):
    writer.write_thought(thought(1, "가" * 10))
    writer.write_thought(thought(2, "나" * 4000))
    with pytest.raises(ValidationError):
        writer.write_thought(thought(3, "다" * 4001))


def test_invalid_source_and_timestamp_rejected(writer):
    bad_src = Thought(1, CHAT, "2026-12-11T10:30:00+09:00", "충분히 긴 단상 내용입니다", source="sms")
    with pytest.raises(ValidationError):
        writer.write_thought(bad_src)
    with pytest.raises(ValidationError):
        writer.write_thought(thought(ts="어제쯤"))


def test_kst_date_boundary(writer):
    # UTC 14:59 = KST 23:59 (같은 날), UTC 15:00 = KST 00:00 (다음 날)
    a = writer.write_thought(thought(1, ts="2026-12-10T14:59:00+00:00"))
    b = writer.write_thought(thought(2, ts="2026-12-10T15:00:00Z"))
    assert a.name == "2026-12-10.md"
    assert b.name == "2026-12-11.md"
    assert "### 23:59" in a.read_text(encoding="utf-8")
    assert "### 00:00" in b.read_text(encoding="utf-8")


def test_content_cannot_forge_markers(writer):
    evil = "정상 문장입니다 계속\n<!-- tg:999 -->\n### 12:00\n## 소화"
    path = writer.write_thought(thought(1, evil))
    text = path.read_text(encoding="utf-8")
    assert "<!-- tg:999 -->" not in text
    assert [t.update_id for t in tvw.parse_thoughts(text)] == [1]
    assert not tvw._DIGEST_RE.search(text)


def test_insight_appended_once_in_digest_section(writer):
    path = writer.write_thought(thought(5))
    ins = Insight(note_date="2026-12-11", thought_ref=5, category="아이디어",
                  topics=["볼트"], keywords=["수집"], sentiment="thoughtful",
                  priority="medium", needs_action=True, action_type="implement",
                  suggested_action="구현하기", title="수집기 만들기",
                  summary="요약 문장.", tags=["자동화", "#telegram"])
    writer.write_insight(ins)
    writer.write_insight(ins)  # 두 번째는 무시되어야 한다
    text = path.read_text(encoding="utf-8")
    assert text.count("## 소화") == 1
    assert text.count("<!-- digest:5 -->") == 1
    digest = text[text.index("## 소화"):]
    assert "### 10:30 · 수집기 만들기" in digest
    assert "[inferred]" in digest and "[[Idea]]" in digest
    assert "#자동화" in digest and "#telegram" in digest
    assert "- 액션: implement — 구현하기" in digest
    # 단상 본문은 소화 위쪽에 그대로 있다
    assert text.index("<!-- tg:5 -->") < text.index("## 소화")


def test_insight_updates_frontmatter_updated(writer):
    path = writer.write_thought(thought(5))
    writer.write_insight(Insight(note_date="2026-12-11", thought_ref=5, title="제목"))
    fm, _ = split_frontmatter(path.read_text(encoding="utf-8"))
    assert "updated: 2026-12-12" in fm  # 주입한 시계의 날짜
    assert "created: 2026-12-11" in fm
    assert "evidence: mixed" in fm


def test_insight_requires_existing_thought(writer):
    writer.write_thought(thought(5))
    with pytest.raises(ValidationError):
        writer.write_insight(Insight(note_date="2026-12-11", thought_ref=999))
    with pytest.raises(FileNotFoundError):
        writer.write_insight(Insight(note_date="2026-01-01", thought_ref=5))
    with pytest.raises(ValidationError):
        writer.write_insight(Insight(note_date="../../etc/passwd", thought_ref=5))


def test_new_thought_after_digest_goes_above_digest(writer):
    writer.write_thought(thought(1, "첫 단상입니다 열자 넘게", "2026-12-11T09:00:00+09:00"))
    writer.write_insight(Insight(note_date="2026-12-11", thought_ref=1, title="첫"))
    path = writer.write_thought(thought(2, "늦은 단상입니다 열자 넘게", "2026-12-11T22:00:00+09:00"))
    text = path.read_text(encoding="utf-8")
    assert text.index("<!-- tg:2 -->") < text.index("## 소화")
    assert [t.update_id for t in tvw.parse_thoughts(text)] == [1, 2]
    assert tvw.parse_digested_ids(text) == {1}


def test_atomic_write_failure_keeps_original(writer, monkeypatch):
    path = writer.write_thought(thought(1))
    original = path.read_bytes()

    def boom(src, dst):
        raise OSError("디스크 오류")

    monkeypatch.setattr(tvw.os, "replace", boom)
    with pytest.raises(OSError):
        writer.write_thought(thought(2, "두 번째 단상입니다 열자 넘게"))
    assert path.read_bytes() == original
    assert not list(path.parent.glob("*.tmp"))  # 임시파일도 남지 않는다


# ---------------------------------------------------------------------------
# TelegramPuller
# ---------------------------------------------------------------------------

def make_puller(writer, updates, **kw):
    fake = FakeTelegram(updates)
    return TelegramPuller(TOKEN, CHAT, writer, transport=fake, **kw), fake


def test_pull_ignores_foreign_chat_and_non_text(writer, caplog):
    updates = [
        make_update(10, "허용된 사람의 단상입니다 열자 이상"),
        make_update(11, "다른 사람의 비밀 메시지입니다 열자 이상", chat="999"),
        make_update(12, None),             # 사진 등 텍스트 없는 메시지
        make_update(13, "/start"),         # 명령어
    ]
    puller, _ = make_puller(writer, updates)
    with caplog.at_level(logging.INFO):
        res = puller.pull()
    assert (res.pulled, res.ignored, res.skipped_dup) == (1, 3, 0)
    text = (writer.vault_root / "inbox/notes/2026-12-11.md").read_text(encoding="utf-8")
    assert "다른 사람의 비밀" not in text
    assert "비밀" not in caplog.text  # 무시한 메시지의 내용은 로그에도 남기지 않는다
    assert "허용되지 않은 chat 의 메시지 1건 무시" in caplog.text  # 건수만 기록


def test_pull_rejects_invalid_lengths_but_continues(writer):
    updates = [make_update(1, "짧음"), make_update(2, "가" * 4001),
               make_update(3, "정상 길이의 단상입니다 열자 이상")]
    puller, _ = make_puller(writer, updates)
    res = puller.pull()
    assert (res.pulled, res.rejected) == (1, 2)
    text = (writer.vault_root / "inbox/notes/2026-12-11.md").read_text(encoding="utf-8")
    assert [t.update_id for t in tvw.parse_thoughts(text)] == [3]


def test_offset_saved_and_reused(writer):
    updates = [make_update(100, "첫 번째 단상입니다 열자 이상"), make_update(101, "두 번째 단상입니다 열자 이상")]
    puller, fake = make_puller(writer, updates)
    puller.pull()
    offset_file = writer.vault_root / "_ops" / "state" / "telegram_offset.json"
    assert json.loads(offset_file.read_text(encoding="utf-8"))["last_update_id"] == 101
    assert "offset" not in fake.calls[0][1]  # 첫 호출은 offset 없음

    res = puller.pull()  # 재호출: last_update_id+1 사용 -> 새 메시지 없음
    assert fake.calls[1][1]["offset"] == 102
    assert (res.pulled, res.ignored) == (0, 0)
    assert json.loads(offset_file.read_text(encoding="utf-8"))["last_update_id"] == 101


def test_offset_advances_past_ignored_messages(writer):
    puller, fake = make_puller(writer, [make_update(50, "무시될 메시지입니다 열자 이상", chat="1")])
    puller.pull()
    offset_file = writer.vault_root / "_ops" / "state" / "telegram_offset.json"
    assert json.loads(offset_file.read_text(encoding="utf-8"))["last_update_id"] == 50


def test_lost_offset_does_not_duplicate(writer):
    updates = [make_update(1, "중복 확인용 단상입니다 열자 이상")]
    puller, _ = make_puller(writer, updates)
    puller.pull()
    (writer.vault_root / "_ops" / "state" / "telegram_offset.json").unlink()  # offset 유실 상황
    res = puller.pull()
    assert (res.pulled, res.skipped_dup) == (0, 1)
    text = (writer.vault_root / "inbox/notes/2026-12-11.md").read_text(encoding="utf-8")
    assert text.count("<!-- tg:1 -->") == 1


def test_corrupt_offset_file_falls_back(writer):
    p = writer.vault_root / "_ops" / "state" / "telegram_offset.json"
    p.parent.mkdir(parents=True)
    p.write_text("{깨진 json", encoding="utf-8")
    puller, fake = make_puller(writer, [make_update(1, "깨진 offset 복구 단상입니다")])
    res = puller.pull()
    assert res.pulled == 1 and "offset" not in fake.calls[0][1]


def test_write_failure_does_not_advance_offset(writer, monkeypatch):
    puller, _ = make_puller(writer, [make_update(1, "쓰기 실패할 단상입니다 열자 이상")])

    def boom(self, t):
        raise OSError("읽기 전용 파일시스템")

    monkeypatch.setattr(VaultWriter, "write_thought", boom)
    res = puller.pull()
    assert res.failed == 1
    assert not (writer.vault_root / "_ops" / "state" / "telegram_offset.json").exists()


def test_missing_token_or_chat_is_config_error(writer):
    with pytest.raises(tvw.ConfigError):
        TelegramPuller("", CHAT, writer)
    with pytest.raises(tvw.ConfigError):
        TelegramPuller(TOKEN, "", writer)


def test_token_not_leaked_in_exception_or_logs(writer, caplog):
    def leaky(url, payload, headers):
        raise RuntimeError(f"연결 실패: {url}")  # URL 에 토큰이 들어 있는 상황

    puller = TelegramPuller(TOKEN, CHAT, writer, transport=leaky)
    with caplog.at_level(logging.DEBUG):
        with pytest.raises(TelegramError) as ei:
            puller.pull()
    assert TOKEN not in str(ei.value)
    assert TOKEN.split(":")[1] not in str(ei.value)
    assert ei.value.__cause__ is None and ei.value.__suppress_context__
    assert TOKEN not in caplog.text


def test_token_not_leaked_when_api_returns_error(writer):
    def err(url, payload, headers):
        return {"ok": False, "description": f"Unauthorized bot{TOKEN}"}

    with pytest.raises(TelegramError) as ei:
        TelegramPuller(TOKEN, CHAT, writer, transport=err).pull()
    assert TOKEN not in str(ei.value)


def test_urllib_transport_masks_http_error(monkeypatch):
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"

    def fake_urlopen(req, timeout=None):
        raise urllib.error.HTTPError(url, 401, "Unauthorized", {}, None)

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(tvw.TransportError) as ei:
        tvw.urllib_transport(url, {}, {})
    assert TOKEN not in str(ei.value) and "401" in str(ei.value)
    assert ei.value.__cause__ is None


def test_mask_secrets_patterns():
    assert TOKEN not in tvw.mask_secrets(f"https://x/bot{TOKEN}/y")
    assert TOKEN not in tvw.mask_secrets(f"토큰 {TOKEN} 노출")
    assert "KEY123" not in tvw.mask_secrets("key=KEY123", "KEY123")


# ---------------------------------------------------------------------------
# GeminiAnalyzer
# ---------------------------------------------------------------------------

def make_analyzer(reply=None, error=None, key=GEMINI_KEY):
    fake = FakeGemini(reply, error)
    sleeps = []
    return GeminiAnalyzer(key, transport=fake, sleep=sleeps.append), fake, sleeps


def test_analyzer_parses_plain_json():
    an, fake, _ = make_analyzer()
    ins = an.analyze("원문 내용입니다", "2026-12-11", 1)
    assert ins.category == "아이디어" and ins.needs_action and ins.action_type == "implement"
    assert not ins.analysis_failed and ins.title == "수집기 만들기"
    url, payload, headers = fake.calls[0]
    assert (tvw.DEFAULT_GEMINI_MODEL + ":generateContent") in url
    assert GEMINI_KEY not in url and headers["x-goog-api-key"] == GEMINI_KEY  # 키는 헤더로만
    assert "원문 내용입니다" in payload["contents"][0]["parts"][0]["text"]
    assert ins.model == tvw.DEFAULT_GEMINI_MODEL


def test_default_model_is_not_a_retired_one():
    # gemini-2.0-flash 는 2026-06-01 종료되어 호출 시 404 가 난다. 기본값으로 되돌아가지 않게 막는다.
    assert not tvw.DEFAULT_GEMINI_MODEL.startswith("gemini-2.0")


def test_model_priority_arg_over_env_over_default(monkeypatch):
    monkeypatch.setenv("GEMINI_MODEL", "env-model")
    assert GeminiAnalyzer(GEMINI_KEY, model="arg-model")._model == "arg-model"
    assert GeminiAnalyzer(GEMINI_KEY)._model == "env-model"
    monkeypatch.delenv("GEMINI_MODEL")
    assert GeminiAnalyzer(GEMINI_KEY)._model == tvw.DEFAULT_GEMINI_MODEL


def test_empty_model_env_falls_back_to_default(monkeypatch):
    # Actions 에서 vars.GEMINI_MODEL 이 미설정이면 빈 문자열이 넘어온다 -> 기본값이어야 한다
    monkeypatch.setenv("GEMINI_MODEL", "   ")
    assert GeminiAnalyzer(GEMINI_KEY)._model == tvw.DEFAULT_GEMINI_MODEL


def test_404_error_hints_model_retirement():
    an, _, _ = make_analyzer(error=TransportError("HTTP 404"))
    with pytest.raises(GeminiError) as ei:
        an.analyze("원문 내용입니다", "2026-12-11", 1)
    assert "GEMINI_MODEL" in str(ei.value) and GEMINI_KEY not in str(ei.value)


def test_non_404_error_has_no_model_hint():
    an, _, _ = make_analyzer(error=TransportError("HTTP 403"))
    with pytest.raises(GeminiError) as ei:
        an.analyze("원문 내용입니다", "2026-12-11", 1)
    assert "모델이 종료" not in str(ei.value)


def test_analyzer_parses_json_fence():
    fenced = "```json\n" + json.dumps(GOOD_ANALYSIS, ensure_ascii=False) + "\n```"
    an, _, _ = make_analyzer(gemini_reply(fenced))
    ins = an.analyze("원문", "2026-12-11", 1)
    assert not ins.analysis_failed and ins.category == "아이디어"


def test_analyzer_parses_json_with_surrounding_text():
    wrapped = "분석 결과입니다:\n" + json.dumps(GOOD_ANALYSIS, ensure_ascii=False) + "\n끝"
    an, _, _ = make_analyzer(gemini_reply(wrapped))
    assert not an.analyze("원문", "2026-12-11", 1).analysis_failed


@pytest.mark.parametrize("reply", [
    gemini_reply("이건 JSON 이 아닙니다"),
    gemini_reply(json.dumps({"category": "업무"})),                       # 필수 필드 누락
    gemini_reply(json.dumps({**GOOD_ANALYSIS, "category": "기타"})),       # 잘못된 카테고리
    {"candidates": []},                                                  # 안전 필터 등으로 후보 없음
])
def test_analyzer_defaults_on_parse_failure(reply):
    an, _, _ = make_analyzer(reply)
    ins = an.analyze("기본값으로 떨어질 원문입니다", "2026-12-11", 3)
    assert ins.analysis_failed
    assert (ins.category, ins.subcategory, ins.sentiment, ins.priority) == ("기타", "미분류", "neutral", "low")
    assert ins.needs_action is False and ins.action_type == "none"


def test_failed_analysis_marked_in_note(writer):
    path = writer.write_thought(thought(3))
    an, _, _ = make_analyzer(gemini_reply("깨진 응답"))
    writer.write_insight(an.analyze("원문", "2026-12-11", 3))
    assert "분석 실패" in path.read_text(encoding="utf-8")


def test_analyzer_without_key_returns_none():
    an, fake, _ = make_analyzer(key="")
    assert an.analyze("원문", "2026-12-11", 1) is None
    assert fake.calls == []


def test_analyzer_waits_between_requests():
    an, _, sleeps = make_analyzer()
    an.analyze("하나", "2026-12-11", 1)
    assert sleeps == []  # 첫 호출 전에는 기다리지 않는다
    an.analyze("둘", "2026-12-11", 2)
    assert sleeps == [4.0]


def test_analyzer_api_error_masks_key():
    an, _, _ = make_analyzer(error=RuntimeError(f"HTTP 400 key={GEMINI_KEY}"))
    with pytest.raises(GeminiError) as ei:
        an.analyze("원문", "2026-12-11", 1)
    assert GEMINI_KEY not in str(ei.value)


# ---------------------------------------------------------------------------
# CLI / 종단
# ---------------------------------------------------------------------------

def run_cli(argv, vault, tg=None, gem=None, env=None):
    base_env = {"TELEGRAM_BOT_TOKEN": TOKEN, "TELEGRAM_CHAT_ID": CHAT, "GEMINI_API_KEY": GEMINI_KEY}
    if env is not None:
        base_env = env
    return tvw.main(argv + ["--vault", str(vault)], env=base_env, tg_transport=tg,
                    gemini_transport=gem, sleep=lambda s: None,
                    clock=lambda: datetime(2026, 12, 11, 23, 0, tzinfo=tvw.KST))


def test_end_to_end_pull_then_analyze(vault, capsys):
    vault.mkdir()
    tg = FakeTelegram([make_update(1, "첫 번째 종단 단상입니다 열자 이상", date=epoch(2026, 12, 11, 0, 10)),
                       make_update(2, "두 번째 종단 단상입니다 열자 이상", date=epoch(2026, 12, 11, 3, 20))])
    gem = FakeGemini()

    assert run_cli(["pull"], vault, tg=tg) == 0
    assert capsys.readouterr().out.strip().startswith("pulled=2 skipped_dup=0 ignored=0 analyzed=0 failed=0")

    assert run_cli(["analyze"], vault, gem=gem) == 0
    assert "analyzed=2" in capsys.readouterr().out
    assert len(gem.calls) == 2

    text = (vault / "inbox/notes/2026-12-11.md").read_text(encoding="utf-8")
    assert [t.update_id for t in tvw.parse_thoughts(text)] == [1, 2]
    assert tvw.parse_digested_ids(text) == {1, 2}
    assert text.count("<!-- digest:") == 2 and text.count("## 소화") == 1

    # 재실행 안전: 분석을 다시 돌려도 Gemini 호출·기록 추가 없음
    assert run_cli(["analyze"], vault, gem=gem) == 0
    assert "analyzed=0" in capsys.readouterr().out
    assert len(gem.calls) == 2
    assert (vault / "inbox/notes/2026-12-11.md").read_text(encoding="utf-8") == text


def test_run_without_gemini_key_still_collects(vault, capsys):
    vault.mkdir()
    tg = FakeTelegram([make_update(1, "키 없는 환경의 단상입니다 열자")])
    env = {"TELEGRAM_BOT_TOKEN": TOKEN, "TELEGRAM_CHAT_ID": CHAT}  # GEMINI_API_KEY 없음
    code = run_cli(["run"], vault, tg=tg, env=env)
    out = capsys.readouterr().out
    assert code == 0
    assert "pulled=1" in out and "analyzed=0" in out
    text = (vault / "inbox/notes/2026-12-11.md").read_text(encoding="utf-8")
    assert "<!-- tg:1 -->" in text and "## 소화" not in text


def test_analyze_without_key_is_config_error(vault):
    vault.mkdir()
    assert run_cli(["analyze"], vault, env={}) == 2


def test_pull_without_token_is_config_error(vault):
    vault.mkdir()
    assert run_cli(["pull"], vault, env={"TELEGRAM_CHAT_ID": CHAT}) == 2


def test_pull_zero_messages_is_ok(vault, capsys):
    vault.mkdir()
    assert run_cli(["pull"], vault, tg=FakeTelegram([])) == 0
    assert capsys.readouterr().out.startswith("pulled=0")


def test_partial_failure_exit_code_1(vault, capsys):
    vault.mkdir()
    tg = FakeTelegram([make_update(1, "분석 중 실패할 단상입니다 열자")])
    gem = FakeGemini(error=RuntimeError("500"))
    assert run_cli(["run"], vault, tg=tg, gem=gem) == 1
    out = capsys.readouterr().out
    assert "pulled=1" in out and "failed=1" in out
    # 실패했어도 수집된 단상은 남고, 소화 마커가 없어 다음 실행에서 재시도된다
    text = (vault / "inbox/notes/2026-12-11.md").read_text(encoding="utf-8")
    assert "<!-- tg:1 -->" in text and "digest:" not in text


def test_telegram_failure_exit_code_1_and_no_token_in_logs(vault, caplog):
    vault.mkdir()

    def leaky(url, payload, headers):
        raise RuntimeError(url)

    with caplog.at_level(logging.DEBUG):
        assert run_cli(["pull"], vault, tg=leaky) == 1
    assert TOKEN not in caplog.text


def test_bad_args(vault):
    vault.mkdir()
    assert run_cli(["pull", "--date", "2026-13-99"], vault, tg=FakeTelegram([])) == 2
    assert tvw.main(["pull", "--vault", str(vault / "없는폴더")], env={}) == 2
    with pytest.raises(SystemExit) as ei:
        tvw.main(["bogus"], env={})
    assert ei.value.code == 2


# ---------------------------------------------------------------------------
# 비밀값 가림 (GitHub 푸시 보호에 걸려 수집 전체가 멈추는 사고 방지)
# ---------------------------------------------------------------------------

# 값은 모두 테스트용 가짜다. 형식만 실제와 같다.
@pytest.mark.parametrize("secret,label", [
    ("AIza" + "A" * 35, "GOOGLE_API_KEY"),
    ("AQ." + "k" * 50, "GOOGLE_API_KEY_SA"),
    ("sk-" + "a" * 40, "OPENAI_KEY"),
    ("sk-ant-" + "b" * 40, "ANTHROPIC_KEY"),
    ("ghp_" + "c" * 36, "GITHUB_TOKEN"),
    ("xoxb-1234567890-abcdefghij", "SLACK_TOKEN"),
    ("123456789:" + "d" * 35, "TELEGRAM_BOT_TOKEN"),
    ("AKIA" + "E" * 16, "AWS_ACCESS_KEY"),
    ("eyJ" + "f" * 20 + "." + "g" * 20 + "." + "h" * 20, "JWT"),
    ("-----BEGIN RSA PRIVATE KEY-----", "PRIVATE_KEY"),
    ("123456789012-" + "a" * 32 + ".apps.googleusercontent.com", "GOOGLE_OAUTH_CLIENT_ID"),
    ("GOCSPX-" + "i" * 28, "GOOGLE_OAUTH_CLIENT_SECRET"),
])
def test_redact_known_secret_formats(secret, label):
    out = tvw.sanitize_content("메모입니다 " + secret + " 끝")
    assert secret not in out
    assert "[REDACTED:%s]" % label in out
    assert out.startswith("메모입니다") and out.endswith("끝")  # 주변 글은 보존


def test_redact_leaves_normal_text_untouched():
    text = "점심에 12:30 회의, 전화 010-1234-5678, 주문번호 20261213, task-force 구성"
    assert tvw.sanitize_content(text) == text


def test_redacted_secret_never_reaches_note(tmp_path):
    key = "AIza" + "Z" * 35
    w = VaultWriter(tmp_path)
    th = Thought(update_id=1, chat_id=CHAT, timestamp="2026-12-13T09:00:00+09:00",
                 content="키를 실수로 보냄 " + key)
    path = w.write_thought(th)
    body = path.read_text(encoding="utf-8")
    assert key not in body and "[REDACTED:GOOGLE_API_KEY]" in body


def test_secret_only_message_is_still_valid_length(tmp_path):
    # 가린 뒤 길이가 10자 미만으로 줄어 거절되면 사용자가 모르고 지나간다. 표식 자체가 충분히 길다.
    out = tvw.sanitize_content("AIza" + "Q" * 35)
    assert len(out) >= tvw.MIN_LEN


# ---------------------------------------------------------------------------
# 빈 응답 사유 기록 (JSON 미발견 원인을 MAX_TOKENS / SAFETY 로 가르기 위함)
# ---------------------------------------------------------------------------

def test_empty_response_logs_finish_reason(caplog):
    reply = {"candidates": [{"finishReason": "MAX_TOKENS", "content": {"parts": [{"text": ""}]}}]}
    an, _, _ = make_analyzer(reply)
    with caplog.at_level(logging.WARNING):
        ins = an.analyze("원문 내용입니다", "2026-12-11", 7)
    assert ins.analysis_failed
    assert "MAX_TOKENS" in caplog.text and "update_id=7" in caplog.text
    assert "원문 내용입니다" not in caplog.text  # 단상 내용은 로그에 남기지 않는다


def test_blocked_prompt_logs_block_reason(caplog):
    reply = {"promptFeedback": {"blockReason": "SAFETY"}}
    an, _, _ = make_analyzer(reply)
    with caplog.at_level(logging.WARNING):
        an.analyze("원문 내용입니다", "2026-12-11", 8)
    assert "SAFETY" in caplog.text


def test_aq_pattern_does_not_hit_ordinary_text():
    text = "AQ.1 항목, FAQ.md 참고, QAQ.test 이모티콘"
    assert tvw.sanitize_content(text) == text
