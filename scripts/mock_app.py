"""Reference mock of the SurgAssist local app API (for testing webapp/index.html without the GPU).
The real app (engine/app.py) must implement the same endpoints:
  GET  /                      -> webapp/index.html
  GET  /api/health            -> {"ok": true, "modules": [...], "gpu": "..."}
  POST /api/analyze           -> multipart: video=<file>, mode=live|teaching  -> {"run_id": "..."}  (409 if a run is active)
  GET  /api/runs/<id>/rows?from=N -> {"rows": [live.jsonl rows N..], "next": N2, "state": "running|done|error", "message": "..."}
  GET  /quiz/<file>           -> files from teaching/cvs_quiz/ (CVS_quiz_for_Build.json + images)
Usage: python scripts/mock_app.py --replay runs/demo_case09_v4/live.jsonl --quiz teaching/cvs_quiz --port 8765
"""
import argparse, json, os, threading, time, uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
ap = argparse.ArgumentParser(); ap.add_argument('--replay', required=True); ap.add_argument('--quiz', default='')
ap.add_argument('--web', default=os.path.join(os.path.dirname(__file__), '..', 'webapp')); ap.add_argument('--port', type=int, default=8765)
ap.add_argument('--speed', type=float, default=1.0); A = ap.parse_args()
REPLAY = [json.loads(l) for l in open(A.replay, encoding='utf-8') if l.strip()]
RUNS = {}
def worker(rid):
    t0 = time.time(); r = RUNS[rid]
    for row in REPLAY:
        while time.time() - t0 < row['t_video'] / A.speed: time.sleep(0.02)
        r['rows'].append(dict(row, run_id=rid))
    r['state'] = 'done'
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ctype='application/json'):
        b = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urlparse(self.path); p = u.path
        if p in ('/', '/index.html'): return self.send(200, open(os.path.join(A.web, 'index.html'), 'rb').read(), 'text/html; charset=utf-8')
        if p == '/api/health': return self.send(200, {'ok': True, 'modules': ['rdv', 'det', 'cvs', 'general'], 'gpu': 'mock'})
        if p.startswith('/api/runs/') and p.endswith('/rows'):
            rid = p.split('/')[3]; r = RUNS.get(rid)
            if not r: return self.send(404, {'error': 'no such run'})
            n = int(parse_qs(u.query).get('from', ['0'])[0]); rows = r['rows'][n:]
            return self.send(200, {'rows': rows, 'next': n + len(rows), 'state': r['state'], 'message': ''})
        if p.startswith('/quiz/') and A.quiz:
            f = os.path.join(A.quiz, os.path.basename(p))
            if os.path.exists(f):
                ct = 'application/json' if f.endswith('.json') else 'image/jpeg'
                return self.send(200, open(f, 'rb').read(), ct)
        return self.send(404, {'error': 'not found'})
    def do_POST(self):
        if urlparse(self.path).path != '/api/analyze': return self.send(404, {'error': 'not found'})
        if any(r['state'] == 'running' for r in RUNS.values()): return self.send(409, {'error': 'a run is already active'})
        _ = self.rfile.read(int(self.headers.get('Content-Length', 0)))  # mock: body ignored (real app saves the upload)
        rid = 'upload_' + uuid.uuid4().hex[:6]; RUNS[rid] = {'rows': [], 'state': 'running'}
        threading.Thread(target=worker, args=(rid,), daemon=True).start()
        return self.send(200, {'run_id': rid})
ThreadingHTTPServer(('127.0.0.1', A.port), H).serve_forever()
