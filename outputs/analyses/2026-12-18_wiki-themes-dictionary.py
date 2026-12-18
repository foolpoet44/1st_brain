import re
# 테마 사전: 각 테마를 대표하는 키워드(소문자 비교). 본문 등장 횟수로 점수를 매긴다.
THEMES = {
 "지식 시스템": ["csp-brain","brain","wiki","위키","지식","knowledge","ontology","온톨로지","rag","graph","그래프","context","맥락","memory","기억","protocol","프로토콜","ingest","compiled truth","timeline","obsidian","옵시디언","notion","pkm","corpus"],
 "AI 에이전트 엔지니어링": ["agent","에이전트","harness","하네스","claude","codex","llm","prompt","프롬프트","skill","스킬","workflow","워크플로","durable","eval","subagent","token","토큰","hermes","coding","코딩","engineering","자동화","automation"],
 "에이전틱 채용·HR 테크": ["채용","recruit","hiring","hire","talent acquisition","후보","candidate","hr tech","hr-tech","workday","linkedin","링크드인","sourcing","소싱","오케스트레이션","orchestration","ta ","리크루터","recruiter","인재 에이전시"],
 "신뢰·공정성·거버넌스": ["신뢰","trust","편향","bias","공정","fair","감사","audit","human gate","휴먼 게이트","거버넌스","governance","규제","regulation","책임","accountab","투명","서명","권한","승인"],
 "조직심리·구성원 경험": ["심리","psycholog","몰입","engagement","동기","motivation","자기결정","sdt","lmx","리더","leader","번아웃","burnout","피로","fatigue","인지","cognitive","웰빙","wellbeing","안전감","safety","ex ","구성원","직원","employee","목소리","voice","퇴사","의미 있는","meaningful"],
 "AX·인재·역량 모델": ["ax","transformation","역량","competency","인재 모델","talent model","fde","k-smart","스마트팩토리","smart factory","직무","opq","assessment","진단","육성","교육","학습","skill gap","내재화","escon","oka"],
 "돈의 흐름·투자": ["금리","환율","자산배분","자산 배분","투자","invest","stock market","증시","코스피","kospi","fed","연준","자본","capital","trading","트레이딩","경제적 자유","economic freedom","채권","주식","포트폴리오"],
}
def score(text):
    t=text.lower()
    return {k:sum(t.count(w) for w in ws) for k,ws in THEMES.items()}
def classify(text, min_share=0.18):
    s=score(text); tot=sum(s.values()) or 1
    prim=max(s,key=s.get) if any(s.values()) else None
    multi=[k for k,v in s.items() if v/tot>=min_share]
    return prim, multi, s
