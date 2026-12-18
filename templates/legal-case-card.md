---
# 법령 적용 해석 케이스 카드 — 양식 (caching-based-compliance-design 의 양식을 그대로 옮김)
# status 는 AI 가 만들면 항상 "초안". "승인" 은 reviewer 가 원문과 대조한 뒤에만 적는다.
case_id:
source:
  종류:        # 법령 | 판례 | 정부해석 | 사내판단  (종류를 항상 구분해 표시한다)
  문서번호:
  일자:        # YYYY-MM-DD
  원문경로:    # 저장소 안 원문 파일 경로. 인용 검증은 이 파일을 대상으로 한다.
law:
  - 법령:
    조항:      # 예: 제56조
    적용시점:  # YYYY-MM-DD
issue:         # 무엇이 쟁점인가
facts: []      # 결론을 가른 사실
conclusion:    # 원문의 결론
quote:         # 근거가 된 원문 구절 (원문 파일에 그대로 있어야 한다)
limits:        # 이 결론이 적용되지 않는 조건
status: 초안   # 초안 | 승인 | 재검토
reviewer:      # 승인한 담당자
---
