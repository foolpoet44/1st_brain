"""Google Gemini API 클라이언트"""
import os
import json
import time
import re
from typing import Dict, Any, List, Optional

import google.generativeai as genai
from dotenv import load_dotenv

from src.utils.logger import get_default_logger, MetricsLogger
from src.utils.validators import validate_analysis_result, validate_context_result
from config.prompts import (
    ANALYSIS_PROMPT,
    CONTEXT_MATCHING_PROMPT,
    DAILY_INSIGHTS_PROMPT,
    WEEKLY_REPORT_PROMPT,
    TITLE_GENERATION_PROMPT,
    SUMMARY_GENERATION_PROMPT,
    TAG_EXTRACTION_PROMPT
)

load_dotenv()
logger = get_default_logger()


class GeminiClient:
    """Gemini API 클라이언트"""

    def __init__(self, api_key: str = None):
        """초기화

        Args:
            api_key: Gemini API 키 (None이면 환경변수에서 로드)
        """
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY가 설정되지 않았습니다")

        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')

        # 설정 로드
        self.temperature = 0.3
        self.max_tokens = 2000
        self.rate_limit_wait = 4  # Gemini: 15 req/min = 4초 대기

        self.metrics = MetricsLogger()

    def _generate_content(self, prompt: str, temperature: float = None) -> str:
        """API 호출 및 응답 반환

        Args:
            prompt: 프롬프트
            temperature: 온도 (None이면 기본값)

        Returns:
            응답 텍스트
        """
        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    'temperature': temperature or self.temperature,
                    'max_output_tokens': self.max_tokens
                }
            )
            self.metrics.log_api_call('gemini')
            return response.text
        except Exception as e:
            logger.error(f"Gemini API 호출 실패: {e}")
            raise

    def _parse_json_response(self, response: str) -> dict:
        """JSON 응답 파싱

        Args:
            response: API 응답 텍스트

        Returns:
            파싱된 딕셔너리
        """
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # ```json 블록 제거 시도
            cleaned = re.sub(r'```json\s*', '', response)
            cleaned = re.sub(r'```\s*', '', cleaned)
            cleaned = cleaned.strip()
            return json.loads(cleaned)

    def analyze_thought(self, content: str) -> dict:
        """단상 분석

        Args:
            content: 단상 내용

        Returns:
            분석 결과 딕셔너리
        """
        prompt = ANALYSIS_PROMPT.format(content=content)
        response = self._generate_content(prompt, temperature=0.3)

        result = self._parse_json_response(response)

        # 검증
        try:
            validate_analysis_result(result)
        except Exception as e:
            logger.warning(f"분석 결과 검증 실패: {e}, 기본값 사용")
            result = self._get_default_analysis()

        return result

    def match_context(
        self,
        new_thought: str,
        context_list: List[str],
        similar_thoughts: List[str]
    ) -> dict:
        """컨텍스트 매칭

        Args:
            new_thought: 새로운 단상
            context_list: 기존 프로젝트/관심사 리스트
            similar_thoughts: 유사한 과거 단상 리스트

        Returns:
            컨텍스트 매칭 결과
        """
        context_str = "\n".join([f"- {c}" for c in context_list])
        similar_str = "\n".join([f"- {s}" for s in similar_thoughts])

        prompt = CONTEXT_MATCHING_PROMPT.format(
            new_thought=new_thought,
            context_list=context_str,
            similar_thoughts=similar_str
        )

        response = self._generate_content(prompt, temperature=0.3)
        result = self._parse_json_response(response)

        # 검증
        try:
            validate_context_result(result)
        except Exception as e:
            logger.warning(f"컨텍스트 검증 실패: {e}, 기본값 사용")
            result = self._get_default_context()

        return result

    def generate_daily_insights(
        self,
        date_str: str,
        thoughts: List[dict]
    ) -> dict:
        """일일 인사이트 생성

        Args:
            date_str: 날짜 문자열
            thoughts: 처리된 단상 리스트

        Returns:
            일일 인사이트 딕셔너리
        """
        from src.utils.formatters import format_thoughts_list_for_prompt

        thoughts_text = format_thoughts_list_for_prompt(thoughts)

        prompt = DAILY_INSIGHTS_PROMPT.format(
            date=date_str,
            thoughts_list=thoughts_text
        )

        response = self._generate_content(prompt, temperature=0.5)
        result = self._parse_json_response(response)

        # 날짜 추가
        result['date'] = date_str

        return result

    def generate_weekly_report(
        self,
        week: str,
        start_date: str,
        end_date: str,
        daily_insights: List[dict],
        stats: dict
    ) -> dict:
        """주간 리포트 생성

        Args:
            week: 주차 (예: 2024-W03)
            start_date: 시작일
            end_date: 종료일
            daily_insights: 일별 인사이트 리스트
            stats: 통계 정보

        Returns:
            주간 리포트 딕셔너리
        """
        # 일별 인사이트 요약
        daily_summary = "\n".join([
            f"- {ins.get('date', '날짜없음')}: {ins.get('narrative', '요약 없음')[:50]}..."
            for ins in daily_insights
        ])

        # 카테고리 분포 문자열
        cat_dist = ", ".join([
            f"{cat}: {count}개"
            for cat, count in stats.get('categories', {}).items()
        ])

        prompt = WEEKLY_REPORT_PROMPT.format(
            week=week,
            start_date=start_date,
            end_date=end_date,
            daily_insights=daily_summary,
            total_thoughts=stats.get('total_thoughts', 0),
            category_distribution=cat_dist
        )

        response = self._generate_content(prompt, temperature=0.5)
        result = self._parse_json_response(response)

        # 메타데이터 추가
        result['week'] = week
        result['date_range'] = {'start': start_date, 'end': end_date}

        return result

    def generate_title(self, content: str) -> str:
        """단상 제목 생성

        Args:
            content: 단상 내용

        Returns:
            15자 이내 제목
        """
        prompt = TITLE_GENERATION_PROMPT.format(content=content)
        response = self._generate_content(prompt, temperature=0.2)
        return response.strip()[:15]

    def generate_summary(self, content: str) -> str:
        """단상 요약 생성

        Args:
            content: 단상 내용

        Returns:
            2-3문장 요약
        """
        prompt = SUMMARY_GENERATION_PROMPT.format(content=content)
        response = self._generate_content(prompt, temperature=0.3)
        return response.strip()

    def extract_tags(self, content: str) -> List[str]:
        """태그 추출

        Args:
            content: 단상 내용

        Returns:
            태그 리스트
        """
        prompt = TAG_EXTRACTION_PROMPT.format(content=content)
        response = self._generate_content(prompt, temperature=0.2)

        # 쉼표로 분리
        tags = [tag.strip() for tag in response.split(',')]
        return [tag for tag in tags if tag][:10]

    def wait_for_rate_limit(self):
        """Rate limit 대기"""
        time.sleep(self.rate_limit_wait)

    def _get_default_analysis(self) -> dict:
        """기본 분석 결과"""
        return {
            "category": "기타",
            "subcategory": "미분류",
            "topics": [],
            "keywords": [],
            "sentiment": "neutral",
            "energy_level": "medium",
            "priority": "low",
            "needs_action": False,
            "action_type": "none",
            "suggested_action": None
        }

    def _get_default_context(self) -> dict:
        """기본 컨텍스트 결과"""
        return {
            "related_projects": [],
            "related_documents": [],
            "related_thought_ids": [],
            "relevance_score": 0.0,
            "reasoning": "관련 컨텍스트를 찾지 못했습니다"
        }
