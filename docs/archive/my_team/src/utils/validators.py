"""데이터 검증 유틸리티"""
from typing import Any
from datetime import datetime

# 유효한 소스 목록
VALID_SOURCES = ['telegram', 'apple_notes', 'notion', 'email']

# 유효한 카테고리 목록
VALID_CATEGORIES = ['업무', '학습', '개인', '아이디어']

# 유효한 우선순위
VALID_PRIORITIES = ['high', 'medium', 'low']

# 유효한 감정
VALID_SENTIMENTS = ['positive', 'negative', 'neutral', 'thoughtful']

# 유효한 에너지 레벨
VALID_ENERGY_LEVELS = ['high', 'medium', 'low']

# 유효한 액션 타입
VALID_ACTION_TYPES = ['research', 'implement', 'review', 'schedule', 'none']


class ValidationError(Exception):
    """검증 에러"""
    pass


def validate_raw_thought(data: dict) -> bool:
    """Raw Thought 데이터 검증

    Args:
        data: 검증할 데이터

    Returns:
        검증 성공 여부

    Raises:
        ValidationError: 검증 실패시
    """
    required_fields = ['timestamp', 'source', 'content']

    # 필수 필드 확인
    for field in required_fields:
        if field not in data:
            raise ValidationError(f"필수 필드 누락: {field}")

    # 타입 검증
    if not isinstance(data['content'], str):
        raise ValidationError("content는 문자열이어야 합니다")

    # 길이 검증
    content_len = len(data['content'].strip())
    if content_len < 10:
        raise ValidationError(f"단상이 너무 짧습니다 (최소 10자, 현재: {content_len}자)")

    if content_len > 4000:
        raise ValidationError(f"단상이 너무 깁니다 (최대 4000자, 현재: {content_len}자)")

    # 소스 검증
    if data['source'] not in VALID_SOURCES:
        raise ValidationError(f"유효하지 않은 소스: {data['source']}")

    # 타임스탬프 검증
    try:
        if isinstance(data['timestamp'], str):
            datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
    except ValueError:
        raise ValidationError(f"유효하지 않은 타임스탬프 형식: {data['timestamp']}")

    return True


def validate_analysis_result(data: dict) -> bool:
    """AI 분석 결과 검증

    Args:
        data: 분석 결과 데이터

    Returns:
        검증 성공 여부

    Raises:
        ValidationError: 검증 실패시
    """
    required_fields = ['category', 'subcategory', 'topics', 'keywords',
                       'sentiment', 'energy_level', 'priority', 'needs_action']

    for field in required_fields:
        if field not in data:
            raise ValidationError(f"분석 결과 필수 필드 누락: {field}")

    # 카테고리 검증
    if data['category'] not in VALID_CATEGORIES:
        raise ValidationError(f"유효하지 않은 카테고리: {data['category']}")

    # 우선순위 검증
    if data['priority'] not in VALID_PRIORITIES:
        raise ValidationError(f"유효하지 않은 우선순위: {data['priority']}")

    # 감정 검증
    if data['sentiment'] not in VALID_SENTIMENTS:
        raise ValidationError(f"유효하지 않은 감정: {data['sentiment']}")

    # 에너지 레벨 검증
    if data['energy_level'] not in VALID_ENERGY_LEVELS:
        raise ValidationError(f"유효하지 않은 에너지 레벨: {data['energy_level']}")

    # 배열 타입 검증
    if not isinstance(data['topics'], list):
        raise ValidationError("topics는 배열이어야 합니다")

    if not isinstance(data['keywords'], list):
        raise ValidationError("keywords는 배열이어야 합니다")

    # needs_action이 true면 action_type 필요
    if data.get('needs_action', False):
        if 'action_type' not in data or data['action_type'] not in VALID_ACTION_TYPES:
            raise ValidationError("액션이 필요하면 유효한 action_type이 필요합니다")

    return True


def validate_context_result(data: dict) -> bool:
    """컨텍스트 매칭 결과 검증

    Args:
        data: 컨텍스트 결과 데이터

    Returns:
        검증 성공 여부
    """
    required_fields = ['related_projects', 'related_documents',
                       'related_thought_ids', 'relevance_score']

    for field in required_fields:
        if field not in data:
            raise ValidationError(f"컨텍스트 필수 필드 누락: {field}")

    # relevance_score 범위 검증
    score = data['relevance_score']
    if not isinstance(score, (int, float)) or not (0 <= score <= 1):
        raise ValidationError(f"relevance_score는 0-1 사이여야 합니다: {score}")

    # 배열 타입 검증
    for field in ['related_projects', 'related_documents', 'related_thought_ids']:
        if not isinstance(data[field], list):
            raise ValidationError(f"{field}는 배열이어야 합니다")

    return True


def sanitize_content(content: str) -> str:
    """콘텐츠 정제

    Args:
        content: 원본 콘텐츠

    Returns:
        정제된 콘텐츠
    """
    if not content:
        return ""

    # 앞뒤 공백 제거
    content = content.strip()

    # 연속된 공백을 하나로
    import re
    content = re.sub(r'\s+', ' ', content)

    # 연속된 줄바꿈을 하나로
    content = re.sub(r'\n{3,}', '\n\n', content)

    return content
