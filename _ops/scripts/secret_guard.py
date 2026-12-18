"""비밀키 문지기 — 커밋하려는 변경에 비밀키나 외부 코드 묶음이 섞였는지 본다.

2026-12-19 신설. 밤 11시 자동 저장이 새로 깔린 옵시디언 플러그인 폴더를 통째로 담았고,
GitHub 가 그 안에서 API 키로 보이는 문자열을 찾아 업로드를 막았다. 저장소는 공개라서
GitHub 의 차단이 마지막 방어선이 되어서는 안 된다. 그래서 커밋 직전에 한 번 더 본다.

검사 대상은 "이번에 새로 더해지는 줄"뿐이다. 이미 저장소에 있는 내용은 다시 문제 삼지 않는다.
그래야 키 형식을 설명하는 위키 문장 같은 과거 내용 때문에 매일 밤 저장이 멈추지 않는다.

사용:
  python3 _ops/scripts/secret_guard.py           # 스테이징된 변경 검사 (pre-commit 훅, 자동 저장이 부른다)
종료 코드: 0 = 통과, 1 = 의심 발견(목록을 출력), 2 = 검사 자체 실패
"""
import re
import subprocess
import sys

# 형식이 뚜렷한 키만 잡는다. "32자 영숫자" 같은 막연한 패턴은 위키 본문에서 오탐이 쏟아진다.
KEY_PATTERNS = {
    "Anthropic 키": r"sk-ant-[A-Za-z0-9_-]{20,}",
    "OpenAI 키": r"sk-(?:proj-)?[A-Za-z0-9_-]{32,}",
    "GitHub 토큰": r"(?:ghp|gho|ghs|ghu)_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,}",
    "Google API 키": r"AIza[0-9A-Za-z_-]{35}",
    "AWS 접근 키": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "Slack 토큰": r"xox[abprs]-[A-Za-z0-9-]{10,}",
    "Notion 토큰": r"\b(?:secret|ntn)_[A-Za-z0-9]{40,}",
    "텔레그램 봇 토큰": r"\b\d{8,10}:AA[A-Za-z0-9_-]{33}\b",
    "개인 키 파일": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
}

# 이름만으로 커밋하면 안 되는 파일
FORBIDDEN_NAMES = re.compile(r"(^|/)(\.env(\..*)?|\.credentials\.json|credentials\.json|token\.json|id_rsa|id_ed25519)$")
# 외부 코드 묶음이 들어오는 자리 — 플러그인 본체는 설치물이지 지식이 아니다
VENDOR_DIRS = re.compile(r"^\.obsidian/plugins/[^/]+/(main\.js|data\.json)$")
# 코드 파일에서 한 줄이 이보다 길면 압축된 외부 코드로 본다.
# 대시보드 자료(data.json, atlas.json)는 원래 한 줄로 저장되므로 JSON 은 제외한다.
MINIFIED_LINE = 20_000
CODE_SUFFIX = re.compile(r"\.(m?js|cjs|css)$")


def git(*args):
    """git 을 불러 출력 문자열을 돌려준다. 실패하면 검사 실패(종료 코드 2)로 멈춘다."""
    r = subprocess.run(["git", *args], capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        print(f"SECRET_GUARD_ERROR git {' '.join(args)}: {r.stderr.strip()[:200]}")
        sys.exit(2)
    return r.stdout


def added_files():
    """스테이징된 파일 중 새로 생기거나 바뀐 것(삭제 제외)."""
    return [p for p in git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split("\0") if p]


def check_file(path):
    """한 파일의 새로 더해진 줄을 검사해 문제 목록을 돌려준다."""
    problems = []
    if FORBIDDEN_NAMES.search(path):
        problems.append("커밋 금지 파일 이름")
    if VENDOR_DIRS.search(path):
        problems.append("옵시디언 플러그인 본체·설정(외부 코드)")
    diff = git("diff", "--cached", "-U0", "--no-color", "--", path)
    for line in diff.splitlines():
        if not line.startswith("+") or line.startswith("+++"):
            continue
        body = line[1:]
        if CODE_SUFFIX.search(path) and len(body) > MINIFIED_LINE:
            problems.append(f"압축된 코드 한 줄 {len(body):,}자")
            break  # 이런 파일은 줄마다 볼 필요가 없다
        for label, pat in KEY_PATTERNS.items():
            if re.search(pat, body):
                problems.append(label)
    return sorted(set(problems))


def main():
    findings = {}
    for path in added_files():
        probs = check_file(path)
        if probs:
            findings[path] = probs
    if not findings:
        return 0
    # 키 값 자체는 절대 출력하지 않는다 — 이 출력이 텔레그램으로 나간다
    print("SECRET_GUARD_BLOCK 커밋하면 안 될 수 있는 변경이 있습니다:")
    for path, probs in findings.items():
        print(f"  - {path}: {', '.join(probs)}")
    print("처리: 진짜 키라면 파일에서 빼고 키를 재발급. 외부 코드라면 .gitignore 에 추가."
          " 오탐이 확실하면 사람이 직접 git commit --no-verify")
    return 1


if __name__ == "__main__":
    sys.exit(main())
