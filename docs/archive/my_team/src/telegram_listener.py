"""Telegram Bot 리스너"""
import os
import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

from telegram import Update, Bot
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from dotenv import load_dotenv

from src.utils.logger import get_default_logger
from src.utils.validators import validate_raw_thought, ValidationError, sanitize_content

load_dotenv()
logger = get_default_logger()

# 타임존 설정
KST = ZoneInfo('Asia/Seoul')


class TelegramBot:
    """Telegram Bot 클래스"""

    def __init__(self, token: str = None, chat_id: str = None):
        """초기화

        Args:
            token: Bot 토큰 (None이면 환경변수에서 로드)
            chat_id: 허용된 Chat ID (None이면 환경변수에서 로드)
        """
        self.token = token or os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = chat_id or os.getenv('TELEGRAM_CHAT_ID')

        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN이 설정되지 않았습니다")

        self.data_dir = Path(__file__).parent.parent / "data" / "daily_thoughts"
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.application = None

    async def start(self):
        """Bot 시작"""
        self.application = Application.builder().token(self.token).build()

        # 핸들러 등록
        self.application.add_handler(CommandHandler("start", self._handle_start))
        self.application.add_handler(CommandHandler("help", self._handle_help))
        self.application.add_handler(CommandHandler("stats", self._handle_stats))
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self._handle_message)
        )

        logger.info("Telegram Bot 시작")
        await self.application.run_polling()

    async def _handle_start(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """시작 명령 처리"""
        await update.message.reply_text(
            "👋 안녕하세요! 일상 단상 캡처 봇입니다.\n\n"
            "메시지를 보내면 자동으로 기록됩니다.\n"
            "밤 11시에 AI가 분석하여 Notion에 정리합니다.\n\n"
            "명령어:\n"
            "/help - 도움말\n"
            "/stats - 오늘 기록한 단상 수"
        )

    async def _handle_help(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """도움말 명령 처리"""
        await update.message.reply_text(
            "📖 사용 방법\n\n"
            "1. 그냥 메시지를 보내세요\n"
            "2. 최소 10자 이상 작성해주세요\n"
            "3. 밤 11시에 자동 분석됩니다\n\n"
            "💡 좋은 단상 작성 팁:\n"
            "- 구체적으로 작성하세요\n"
            "- 맥락을 포함하세요\n"
            "- 액션 가능한 내용이면 더 좋습니다"
        )

    async def _handle_stats(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """통계 명령 처리"""
        count = self._get_today_count()
        await update.message.reply_text(
            f"📊 오늘의 단상: {count}개\n"
            f"📅 날짜: {datetime.now(KST).strftime('%Y-%m-%d')}"
        )

    async def _handle_message(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """일반 메시지 처리"""
        message = update.message
        user_id = str(message.from_user.id)
        chat_id = str(message.chat_id)
        text = message.text
        timestamp = datetime.now(KST)

        # Chat ID 검증 (설정된 경우)
        if self.chat_id and chat_id != self.chat_id:
            logger.warning(f"허용되지 않은 Chat ID: {chat_id}")
            await message.reply_text("⚠️ 이 봇은 허용된 사용자만 사용할 수 있습니다.")
            return

        # 콘텐츠 정제
        text = sanitize_content(text)

        # Raw Thought 생성
        raw_thought = {
            "timestamp": timestamp.isoformat(),
            "source": "telegram",
            "content": text,
            "metadata": {
                "message_id": str(message.message_id),
                "user_id": user_id,
                "chat_id": chat_id,
                "has_attachment": False,
                "attachment_type": None,
                "raw_data": {
                    "date": message.date.timestamp() if message.date else None
                }
            }
        }

        # 검증
        try:
            validate_raw_thought(raw_thought)
        except ValidationError as e:
            await message.reply_text(f"❌ {str(e)}")
            return

        # 저장
        try:
            self._save_thought(raw_thought, timestamp)
            count = self._get_today_count()
            await message.reply_text(
                f"✅ 기록했습니다!\n"
                f"오늘 {count}번째 단상"
            )
            logger.info(f"단상 저장: {text[:50]}...")
        except Exception as e:
            logger.error(f"저장 실패: {e}")
            await message.reply_text(
                "⚠️ 저장 중 오류가 발생했습니다.\n"
                "다시 시도해주세요."
            )

    def _save_thought(self, thought: dict, timestamp: datetime) -> None:
        """단상 저장

        Args:
            thought: Raw Thought 데이터
            timestamp: 타임스탬프
        """
        date_str = timestamp.strftime('%Y-%m-%d')
        filename = self.data_dir / f"{date_str}_thoughts.json"

        # JSONL 형식으로 추가
        with open(filename, 'a', encoding='utf-8') as f:
            f.write(json.dumps(thought, ensure_ascii=False) + '\n')

    def _get_today_count(self) -> int:
        """오늘 단상 수 반환

        Returns:
            오늘 기록한 단상 수
        """
        date_str = datetime.now(KST).strftime('%Y-%m-%d')
        filename = self.data_dir / f"{date_str}_thoughts.json"

        if not filename.exists():
            return 0

        with open(filename, 'r', encoding='utf-8') as f:
            return sum(1 for line in f if line.strip())


def run_bot():
    """Bot 실행 (메인 함수)"""
    bot = TelegramBot()
    asyncio.run(bot.start())


if __name__ == "__main__":
    run_bot()
