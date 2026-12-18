
import http.server
import socketserver
import json
import os
import subprocess
import re
from urllib.parse import urlparse, parse_qs

PORT = 8080
ROOT_DIR = "/Users/dkmac/csp-brain"
WEB_DIR = "/Users/dkmac/csp-brain/_ops/web"
RAG = os.path.join(ROOT_DIR, "_ops/scripts/rag.py")

# 위키 질문(/api/ask)은 검색 프로그램(rag.py)을 따로 실행해 답을 받는다 (2026-12-19).
# 이 서버를 돌리는 시스템 파이썬에는 numpy 가 없어서, numpy 가 있는 파이썬을 골라 쓴다.
PY_CANDIDATES = [
    os.path.expanduser("~/.pyenv/versions/3.11.9/bin/python3"),
    "/opt/homebrew/bin/python3",
    "/opt/anaconda3/bin/python3",
]
_rag_python = None


def rag_python():
    """numpy 를 불러올 수 있는 첫 파이썬 경로. 한 번 찾으면 기억한다."""
    global _rag_python
    if _rag_python is None:
        for py in PY_CANDIDATES:
            if os.path.exists(py) and subprocess.run([py, "-c", "import numpy"], capture_output=True).returncode == 0:
                _rag_python = py
                break
    return _rag_python


def ask(question, k, confirmed_only):
    """질문 하나를 검색해 JSON 문자열을 돌려준다. 실패하면 이유를 담은 JSON."""
    py = rag_python()
    if not py:
        return json.dumps({"error": "numpy 가 있는 파이썬을 찾지 못했다"}, ensure_ascii=False), 500
    cmd = [py, RAG, "query", question, "--k", str(k), "--json"]
    if confirmed_only:
        cmd.append("--confirmed-only")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=ROOT_DIR)
    except subprocess.TimeoutExpired:
        return json.dumps({"error": "검색이 60초 안에 끝나지 않았다"}, ensure_ascii=False), 504
    if r.returncode != 0:
        return json.dumps({"error": (r.stderr or r.stdout).strip()[-300:]}, ensure_ascii=False), 500
    return r.stdout, 200

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'X-Requested-With, Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        url_path = urlparse(self.path)
        if url_path.path == '/api/ask':
            query = parse_qs(url_path.query)
            q = (query.get('q', [''])[0] or '').strip()[:300]   # 너무 긴 입력은 자른다
            if not q:
                body, code = json.dumps({"error": "질문이 비어 있다"}, ensure_ascii=False), 400
            else:
                try:
                    k = max(1, min(10, int(query.get('k', ['8'])[0])))
                except ValueError:
                    k = 8
                body, code = ask(q, k, query.get('confirmed', ['0'])[0] == '1')
            self.send_response(code)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(body.encode('utf-8'))
            return

        elif url_path.path == '/api/open':
            query = parse_qs(url_path.query)
            file_name = query.get('file', [None])[0]
            if file_name:
                found_path = None
                for r, d, f in os.walk(ROOT_DIR):
                    if file_name in f:
                        found_path = os.path.join(r, file_name)
                        break
                
                if found_path:
                    subprocess.run(["open", found_path])
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b"OK")
                else:
                    self.send_response(404)
                    self.end_headers()
                    self.wfile.write(b"File Not Found")
            return
        
        elif url_path.path == '/api/toggle_checklist':
            query = parse_qs(url_path.query)
            file_name = query.get('file', ['meta-harnessing-review.md'])[0]
            target_idx = int(query.get('index', [-1])[0])
            checked = query.get('checked', ['false'])[0].lower() == 'true'
            
            if file_name and target_idx >= 0:
                checklist_path = os.path.join(ROOT_DIR, "_ops/checklists", file_name)
                if os.path.exists(checklist_path):
                    with open(checklist_path, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                    
                    match_idx = 0
                    modified = False
                    for i, line in enumerate(lines):
                        match = re.match(r'^(\s*-\s*\[)([ xX])(\]\s*.*)', line)
                        if match:
                            if match_idx == target_idx:
                                new_char = 'x' if checked else ' '
                                lines[i] = f"{match.group(1)}{new_char}{match.group(3)}\n"
                                modified = True
                                break
                            match_idx += 1
                    
                    if modified:
                        with open(checklist_path, 'w', encoding='utf-8') as f:
                            f.writelines(lines)
                        
                        # Trigger update
                        subprocess.Popen(["python3", os.path.join(ROOT_DIR, "_ops/scripts/update_dashboard.py")])
                        
                        self.send_response(200)
                        self.end_headers()
                        self.wfile.write(b"OK")
                        return
            
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Invalid Parameters")
            return

        elif url_path.path == '/api/connect':
            query = parse_qs(url_path.query)
            file1 = query.get('file1', [None])[0]
            file2 = query.get('file2', [None])[0]
            
            if file1 and file2:
                path1 = os.path.join(ROOT_DIR, file1)
                path2 = os.path.join(ROOT_DIR, file2)
                
                if os.path.exists(path1) and os.path.exists(path2):
                    title1 = os.path.basename(path1)[:-3]
                    title2 = os.path.basename(path2)[:-3]
                    
                    # add link to path1
                    with open(path1, 'r', encoding='utf-8') as f:
                        content1 = f.read()
                    if f"[[{title2}]]" not in content1:
                        # Append before metadata or at the end
                        with open(path1, 'a', encoding='utf-8') as f:
                            f.write(f"\n\n## Related (Soul Bridge)\n- [[{title2}]]\n")
                            
                    # add link to path2
                    with open(path2, 'r', encoding='utf-8') as f:
                        content2 = f.read()
                    if f"[[{title1}]]" not in content2:
                        with open(path2, 'a', encoding='utf-8') as f:
                            f.write(f"\n\n## Related (Soul Bridge)\n- [[{title1}]]\n")
                            
                    # Trigger update
                    subprocess.Popen(["python3", os.path.join(ROOT_DIR, "_ops/scripts/update_dashboard.py")])
                    
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b"OK")
                    return
            
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Missing files or path mismatch")
            return
        
        # Default behavior: serve static files from WEB_DIR
        os.chdir(WEB_DIR)
        return super().do_GET()

os.chdir(WEB_DIR)
socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("", PORT), DashboardHandler) as httpd:
    print(f"Serving at port {PORT}")
    httpd.serve_forever()
