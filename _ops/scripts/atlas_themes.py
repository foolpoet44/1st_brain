"""지식 관제탑(knowledge_atlas.py)의 설정 사전.

프로그램 본체를 건드리지 않고 분류 기준과 어휘 목록을 고칠 수 있도록 따로 둔다.
여기를 고치면 다음 갱신부터 모든 차트와 개념 후보에 반영된다.
(2026-12-18, 「CSP 위키 테마 지형도」 분석에서 쓴 기준을 그대로 옮김)
"""

# 7개 테마와 핵심어. 문서의 제목(3배)·태그(2배)·본문 앞 4,000자에서 등장 횟수를 센다.
# "시장", "자산", "전환", "모델", "의미" 같은 너무 일반적인 말은 오분류를 일으켜 뺐다.
THEMES = {
    "지식 시스템": ["csp-brain", "brain", "wiki", "위키", "지식", "knowledge", "ontology", "온톨로지", "rag",
                "graph", "그래프", "context", "맥락", "memory", "기억", "protocol", "프로토콜", "ingest",
                "compiled truth", "timeline", "obsidian", "옵시디언", "notion", "pkm", "corpus"],
    "AI 에이전트 엔지니어링": ["agent", "에이전트", "harness", "하네스", "claude", "codex", "llm", "prompt",
                      "프롬프트", "skill", "스킬", "workflow", "워크플로", "durable", "eval", "subagent",
                      "token", "토큰", "hermes", "coding", "코딩", "engineering", "자동화", "automation"],
    "에이전틱 채용·HR 테크": ["채용", "recruit", "hiring", "hire", "talent acquisition", "후보", "candidate",
                      "hr tech", "hr-tech", "workday", "linkedin", "링크드인", "sourcing", "소싱",
                      "오케스트레이션", "orchestration", "ta ", "리크루터", "recruiter", "인재 에이전시"],
    "신뢰·공정성·거버넌스": ["신뢰", "trust", "편향", "bias", "공정", "fair", "감사", "audit", "human gate",
                     "휴먼 게이트", "거버넌스", "governance", "규제", "regulation", "책임", "accountab",
                     "투명", "서명", "권한", "승인"],
    "조직심리·구성원 경험": ["심리", "psycholog", "몰입", "engagement", "동기", "motivation", "자기결정", "sdt",
                     "lmx", "리더", "leader", "번아웃", "burnout", "피로", "fatigue", "인지", "cognitive",
                     "웰빙", "wellbeing", "안전감", "safety", "ex ", "구성원", "직원", "employee", "목소리",
                     "voice", "퇴사", "의미 있는", "meaningful"],
    "AX·인재·역량 모델": ["ax", "transformation", "역량", "competency", "인재 모델", "talent model", "fde",
                    "k-smart", "스마트팩토리", "smart factory", "직무", "opq", "assessment", "진단", "육성",
                    "교육", "학습", "skill gap", "내재화", "escon", "oka"],
    "돈의 흐름·투자": ["금리", "환율", "자산배분", "자산 배분", "투자", "invest", "stock market", "증시", "코스피",
                 "kospi", "fed", "연준", "자본", "capital", "trading", "트레이딩", "경제적 자유",
                 "economic freedom", "채권", "주식", "포트폴리오"],
}

# 키워드만으로 판단이 어긋난 문서의 직접 보정 (제목에 이 문구가 있으면 해당 테마로)
OVERRIDES = {
    "헤드앤숄더": "돈의 흐름·투자",
    "채용 시장의 권력 이동": "에이전틱 채용·HR 테크",
    "자율적 인재 에이전시": "에이전틱 채용·HR 테크",
    "Data Sensing": "조직심리·구성원 경험",
    "Ansoff's Weak": "지식 시스템",
    "AIHR 설계": "AX·인재·역량 모델",
    "Layer 1: COMPASS": "지식 시스템",
    "Autonomous Factory": "AX·인재·역량 모델",
    "뇌졸중 후 우울증": "조직심리·구성원 경험",
    "Agentic AI Adoption": "신뢰·공정성·거버넌스",
    "HR Tech Morning Briefing": "에이전틱 채용·HR 테크",
    "Agentic ROI": "AX·인재·역량 모델",
    "Work Network 데이터": "지식 시스템",
}

# 히트맵과 개념 후보에 쓰는 어휘 (표시 이름: 실제로 세는 표기들)
KEYWORD_GROUPS = [
    ("신뢰와 공정", {"신뢰": ["신뢰", "trust"], "신뢰 사다리": ["신뢰 사다리", "trust ladder", "trust-ladder"],
                 "편향": ["편향", "bias"], "휴먼 게이트": ["human gate", "휴먼 게이트"]}),
    ("일하는 사람의 마음", {"결정 피로": ["결정 피로", "의사결정 피로", "decision fatigue", "decision-fatigue"],
                    "인지 부하": ["인지 부하", "인지적 부하", "cognitive load", "cognitive-load"],
                    "인지적 오프로딩": ["오프로딩", "offloading"], "심리적 안전": ["심리적 안전", "psychological safety"],
                    "조용한 퇴사": ["조용한 퇴사", "quiet quitting", "silent quitting"]}),
    ("결정의 주인", {"목소리·청취": ["목소리", "voice", "청취"], "기본값": ["기본값"],
                "서명·결정권": ["서명", "결정권", "decision rights"], "신입·초임": ["신입", "초임", "early-career", "entry-level"],
                "오케스트레이션": ["오케스트레이션", "orchestration"]}),
    ("기술과 돈", {"에이전트": ["에이전트", "agent"], "금리": ["금리"], "환율": ["환율"]}),
    ("CSP의 자기 서사", {"정원사": ["정원사", "gardener"]}),
]

# 위키의 지층(시기). 새 시기가 시작되면 여기에 한 줄을 더한다. end 가 None 이면 지금까지.
STRATA = [
    ("① 창세기", "2026-04-01", "2026-05-31"),
    ("② 정착", "2026-06-01", "2026-07-26"),
    ("③ 브리핑 엔진", "2026-07-27", "2026-09-27"),
    ("④ 고원", "2026-09-28", "2026-11-22"),
    ("⑤ 정지", "2026-11-23", "2026-12-17"),
    ("⑥ 금요일 결재", "2026-12-18", None),
]

# 신호등 기준 (2026-12-18 CSP 승인)
THRESHOLDS = {
    "digest_yellow_days": 7,     # 위키 변경이 없는 날이 이만큼이면 노랑
    "digest_red_days": 14,       # 이만큼이면 빨강
    "approval_red_days": 7,      # 결재 대기가 이 일수를 넘으면 빨강
    "health_red_drop": 3,        # 건강 점수가 지난주보다 이만큼 넘게 떨어지면 빨강
    # 개념 후보: 최근 4주 브리핑 한 편당 평균 이상, 앞선 8주의 몇 배 이상, 개념 문서 없음
    "candidate_min_recent": 2.0,
    "candidate_growth": 2.0,
}
