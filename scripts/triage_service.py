#!/usr/bin/env python3
"""
1st_brain Triage Service — WSL 환경용
inbox 폴더를 감시하여 새로운 파일이 생성되면 Ollama 로컬 모델로 분류합니다.

목표:
  - 문서 카테고리 판정 (concepts, projects, signals 등)
  - 민감도 판정 (internal, personal, external)
  - 관련 wiki 문서 후보 찾기 (bge-m3 임베딩 기반)
  - 개인정보 검출 (규칙 기반)

실행 모드:
  - --watch : inbox 폴더 감시 모드 (데몬)
  - --test [file] : 단일 파일 분류 테스트
  - --help : 도움말
"""

import os
import sys
import json
import time
import hashlib
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
from urllib.parse import quote

# === 설정 ===
HOME = os.environ.get("HOME", "/home/dkcho/server-storage/csp_brain")
INBOX_DIR = Path("/home/dkcho/server-storage/csp_brain/inbox")
TRIAGE_LOG = Path("/home/dkcho/server-storage/csp_brain/_ops/triage-log.md")
STATE_FILE = Path("/home/dkcho/server-storage/csp_brain/_ops/state-triage.json")
OLLAMA_URL = "http://localhost:11434"

# === 상태 관리 ===
def load_state():
    """처리 이력 로드"""
    try:
        if STATE_FILE.exists():
            with open(STATE_FILE) as f:
                return json.load(f)
    except:
        pass
    return {"processed": {}, "last_scan": None}

def save_state(state):
    """상태 저장"""
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

# === Ollama API 호출 ===
def query_ollama(messages, model="qwen3:30b-a3b"):
    """Ollama chat API 를 통한 분류 요청"""
    try:
        response = subprocess.run(
            ["ollama", "chat", model, "--format", "json"],
            input=json.dumps({"messages": messages}),
            capture_output=True,
            text=True,
            timeout=120
        )
        return json.loads(response.stdout) if response.returncode == 0 else None
    except:
        return None

def call_ollama_api(prompt, system):
    """Ollama chat API 직접 호출"""
    try:
        import requests
        url = f"{OLLAMA_URL}/api/chat"
        data = {
            "model": "qwen3:30b-a3b",
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt}
            ],
            "stream": False
        }
        r = requests.post(url, json=data, timeout=120)
        return r.json() if r.status_code == 200 else None
    except Exception as e:
        print(f"API 오류: {e}")
        return None

def classify_with_model(text):
    """로컬 모델로 문서 분류"""
    system_prompt = """당신은 HR 지식 베이스 (1st_brain) 의 분류기입니다. 주어진 문서를 분석하여 다음 세 가지를 JSON 으로 반환하세요:
{
  "category": "concepts|projects|signals|wiki|notes|unknown",
  "sensitivity": "internal|personal|public",
  "action": "ingest_to_wiki|archive_inbox|personal_review|delete",
  "confidence": 0.0-1.0,
  "related_topics": ["키워드 1", "키워드 2"],
  "reason": "분유 이유 한 줄"
}

분석할 문서:"""

    prompt = f"{system_prompt}\n\n{text}"
    result = call_ollama_api(prompt, system_prompt)

    if result and "message" in result:
        content = result["message"]["content"]
        try:
            # JSON 추출 시도
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except:
            pass

    # 실패 시 기본값 반환
    return {
        "category": "notes",
        "sensitivity": "internal",
        "action": "ingest_to_wiki",
        "confidence": 0.3,
        "related_topics": ["수동검토필요"],
        "reason": "모델 응답 파싱 실패"
    }

def find_similar_docs(query):
    """bge-m3 임베딩을 유사 문서 찾기 (현재는 키워드 매칭)"""
    # TODO: bge-m3 로 임베딩 후 similarity search
    # 현재는 단순 키워드 매칭
    wiki_dir = Path("/home/dkcho/server-storage/csp_brain/wiki")
    candidates = []

    query_words = set(query.lower().split())
    for md_file in wiki_dir.glob("**/*.md"):
        try:
            with open(md_file) as f:
                content = f.read().lower()
                overlap = len(query_words & set(content.split()))
                if overlap > 2:
                    candidates.append({
                        "file": str(md_file.relative_to(wiki_dir)),
                        "score": overlap
                    })
        except:
            pass

    return sorted(candidates, key=lambda x: -x["score"])[:5]

# === 개인정보 검출 (규칙 기반) ===
def detect_pii(text):
    """휴대전화번호, 이메일, 주민등록번호 검출"""
    import re
    findings = []

    # 휴대전화번호 (한국 형식)
    if re.search(r"\b\d{2,3}-\d{3,4}-\d{4}\b", text):
        findings.append("휴대전화번호")

    # 이메일
    if re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", text):
        findings.append("이메일")

    # 주민등록번호 (13 자리 숫자)
    if re.search(r"\b\d{6}-\d{7}\b", text):
        findings.append("주민등록번호")

    return findings

# === 파일 분석 ===
def analyze_file(file_path):
    """파일 내용 읽기 및 분석"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        # md 파일만 처리
        if file_path.suffix not in [".md", ".txt"]:
            return None

        return {
            "path": str(file_path),
            "content": content,
            "size": os.path.getsize(file_path),
            "modified": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
        }
    except Exception as e:
        print(f"파일 읽기 오류 {file_path}: {e}")
        return None

def process_file(file_path, state):
    """파일 분류 및 처리"""
    data = analyze_file(file_path)
    if not data:
        return

    file_hash = hashlib.md5(data["content"].encode()).hexdigest()
    if state.get("processed", {}).get(file_hash):
        print(f"기존 파일: {data['path']} (skip)")
        return

    # PII 검출
    pii = detect_pii(data["content"])

    # 모델 분류
    result = classify_with_model(data["content"][:5000])  # 컨텍스트 제한
    result["file"] = data["path"]
    result["pii_detected"] = pii
    result["analyzed_at"] = datetime.now().isoformat()

    # 관련 wiki 문서 추천
    if result.get("related_topics"):
        query = " ".join(result["related_topics"])
        result["wiki_candidates"] = find_similar_docs(query)

    # 로컬 전용 표시
    if pii or result.get("sensitivity") == "personal":
        result["local_only"] = True
        print(f"🔒 로컬 전용: {data['path']} (PII 탐지: {pii})")
    else:
        print(f"✅ 분류 완료: {data['path']} → {result['category']}/{result['action']}")

    # 로그 기록
    with open(TRIAGE_LOG, "a", encoding="utf-8") as log:
        log.write(f"\n### {data['path']} ({datetime.now().isoformat()})\n")
        log.write(f"- 분류: {result['category']}/{result['sensitivity']}\n")
        log.write(f"- 조치: {result['action']}\n")
        log.write(f"- PII: {pii if pii else '없음'}\n")

    # 상태 업데이트
    state["processed"][file_hash] = data["path"]
    save_state(state)

    return result

# === 파일 감시 ===
def watch_inbox():
    """inbox 폴더를 실시간으로 감시"""
    print("🔍 inbox 감시 시작 (Ctrl+C 로 종료)...")
    state = load_state()

    while True:
        time.sleep(5)  # 5 초마다 스캔

        try:
            files = list(INBOX_DIR.iterdir())

            # md5 해시 기반 중복 방지
            new_files = []
            for f in files:
                if not f.is_file():
                    continue
                file_hash = hashlib.md5(f.read_bytes()).hexdigest()
                if not state.get("processed", {}).get(file_hash):
                    new_files.append((f, file_hash))

            if new_files:
                print(f"\n📥 새로운 파일 발견: {len(new_files)}개")
                for f, file_hash in new_files:
                    # 해시 기반 중복 방지
                    result = process_file_with_hash(f, state, file_hash)
        except Exception as e:
            print(f"감시 오류: {e}")

def test_classification(file_path):
    """단일 파일 테스트"""
    state = load_state()
    result = process_file(Path(file_path), state)
    if result:
        print(f"\n📊 분류 결과:\n{json.dumps(result, ensure_ascii=False, indent=2)}")

# === 메인 ===
def main():
    parser = argparse.ArgumentParser(description="1st_brain Triage Service")
    parser.add_argument("--watch", action="store_true", help="inbox 폴더 감시 모드")
    parser.add_argument("--test", type=str, help="테스트할 파일 경로")
    parser.add_argument("--model", default="qwen3:30b-a3b", help="사용할 Ollama 모델")

    args = parser.parse_args()

    if args.test:
        test_classification(args.test)
    else:
        watch_inbox()

if __name__ == "__main__":
    main()
