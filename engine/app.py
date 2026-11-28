"""Local web application: python -m engine.app --open-browser. Loopback only."""
import argparse
from datetime import datetime, timezone
from email.message import Message
from email.parser import BytesParser
import json
import mimetypes
from pathlib import Path
import re
import subprocess
import sys
import threading
from urllib.parse import parse_qs, unquote, urlsplit
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .assets import ROOT
from .pause import source_video

ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]*\Z')
MAX_UPLOAD = 2 * 1024**3


class MultipartReader:
    """Length-bounded streaming parser; keep at most a chunk plus delimiter in RAM."""
    def __init__(self, stream, length):
        self.stream, self.remaining, self.buffer = stream, length, b''

    def more(self):
        if not self.remaining:
            raise ValueError('Truncated multipart body')
        block = self.stream.read(min(65536, self.remaining))
        if not block:
            raise ValueError('Truncated upload')
        self.remaining -= len(block)
        self.buffer += block

    def take(self, n):
        while len(self.buffer) < n:
            self.more()
        value, self.buffer = self.buffer[:n], self.buffer[n:]
        return value

    def until(self, marker, output=None, limit=None):
        pieces, count = [], 0
        while True:
            index = self.buffer.find(marker)
            if index >= 0:
                block, self.buffer = self.buffer[:index], self.buffer[index + len(marker):]
                done = True
            else:
                n = max(0, len(self.buffer) - len(marker) + 1)
                block, self.buffer = self.buffer[:n], self.buffer[n:]
                done = False
            count += len(block)
            if limit is not None and count > limit:
                raise ValueError('Multipart field exceeds limit')
            if output is not None:
                output.write(block)
            else:
                pieces.append(block)
            if done:
                return b''.join(pieces)
            self.more()


def receive_upload(stream, length, content_type, directory):
    message = Message(); message['content-type'] = content_type
    boundary = message.get_param('boundary')
    if message.get_content_type() != 'multipart/form-data' or not boundary or len(boundary) > 200:
        raise ValueError('Expected multipart/form-data with boundary')
    boundary = boundary.encode('ascii')
    reader = MultipartReader(stream, length)
    if reader.until(b'\r\n', limit=204) != b'--' + boundary:
        raise ValueError('Invalid multipart opening')
    video, mode = None, 'teaching'
    for _ in range(8):
        raw_headers = reader.until(b'\r\n\r\n', limit=16384)
        headers = BytesParser().parsebytes(raw_headers + b'\r\n\r\n')
        name = headers.get_param('name', header='content-disposition')
        filename = headers.get_filename()
        if name == 'video' and filename:
            if video is not None:
                raise ValueError('Provide exactly one video')
            ext = Path(filename.replace('\\', '/')).suffix.lower()
            if ext not in {'.mp4', '.m4v', '.mov', '.avi', '.mkv', '.webm'}:
                raise ValueError('Unsupported video extension')
            video = directory / ('input' + ext)
            with video.open('xb') as output:
                reader.until(b'\r\n--' + boundary, output=output, limit=MAX_UPLOAD)
            if not video.stat().st_size:
                raise ValueError('Empty video')
        elif name == 'mode' and not filename:
            mode = reader.until(b'\r\n--' + boundary, limit=32).decode('utf-8')
        else:
            raise ValueError('Unexpected multipart field')
        ending = reader.take(2)
        if ending == b'--':
            break
        if ending != b'\r\n':
            raise ValueError('Invalid multipart delimiter')
    else:
        raise ValueError('Too many multipart fields')
    if video is None or mode not in {'teaching', 'live'}:
        raise ValueError('Provide video and mode=teaching|live')
    return video, mode


class AppState:
    def __init__(self, root, command_factory=None, gpu=None):
        self.root = Path(root).resolve()
        self.lock, self.media_lock = threading.Lock(), threading.Lock()
        self.reserved = False
        self.jobs = {}
        self.command_factory = command_factory or self.engine_command
        self.gpu = gpu

    def engine_command(self, run_id, video, mode):
        return [sys.executable, '-u', '-m', 'engine.run_live', '--source', 'file',
                '--path', str(video), '--modules', 'rdv,det,cvs,general', '--rate', '5',
                '--mode', mode, '--run-id', run_id]

    def health(self):
        if self.gpu is None:
            try:
                import torch
                self.gpu = torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CUDA unavailable'
            except ImportError:
                self.gpu = 'PyTorch unavailable; install requirements'
        return {'ok': True, 'modules': ['rdv', 'det', 'cvs', 'general'], 'gpu': self.gpu}

    def busy(self):
        return self.reserved or any(j['process'].poll() is None for j in self.jobs.values())

    def start(self, run_id, video, mode, directory):
        log = directory / 'engine.log'
        with log.open('xb') as stream:
            process = subprocess.Popen(self.command_factory(run_id, video, mode), cwd=self.root,
                                       stdout=stream, stderr=subprocess.STDOUT)
        job = {'process': process, 'log': log}
        self.jobs[run_id] = job
        (directory / 'app_job.json').write_text(json.dumps({'run_id': run_id, 'pid': process.pid,
            'video': str(video), 'mode': mode, 'command': self.command_factory(run_id, video, mode)}, indent=2) + '\n')

    def rows(self, run_id, start):
        directory = self.root / 'runs' / run_id
        job = self.jobs.get(run_id)
        if not directory.is_dir() and job is None:
            raise FileNotFoundError('No such run')
        path = directory / 'live.jsonl'
        rows = []
        if path.exists():
            for line in path.read_bytes().splitlines(keepends=True):
                if line.endswith(b'\n') and line.strip():
                    rows.append(json.loads(line))
        summary = directory / 'summary.json'
        message = ''
        if job:
            code = job['process'].poll()
            state = 'running' if code is None else 'done' if code == 0 else 'error'
            if state == 'error':
                lines = job['log'].read_text(encoding='utf-8', errors='replace').splitlines()
                message = next((x for x in reversed(lines) if x.strip()), f'Engine exit code {code}')
        elif summary.exists():
            error = json.loads(summary.read_text()).get('error')
            state, message = ('error', str(error)) if error else ('done', '')
        else:
            state, message = 'error', 'No active subprocess and no completed summary; app may have restarted'
        return {'rows': rows[start:], 'next': max(start, len(rows)), 'state': state, 'message': message}

    def browser_video(self, run_id):
        directory = self.root / 'runs' / run_id
        if not directory.is_dir():
            raise FileNotFoundError('No such run')
        output = directory / 'video.mp4'
        with self.media_lock:
            if output.is_file():
                return output
            source = source_video(directory)
            ffmpeg = self.root / 'data/tools/ffmpeg.exe'
            if not source.is_file() or not ffmpeg.is_file():
                raise ValueError('Source clip or local FFmpeg missing; cannot create browser video')
            temporary = directory / ('browser_video_' + uuid.uuid4().hex[:8] + '.mp4')
            log = temporary.with_suffix('.encoder.txt')
            with log.open('xb') as stream:
                result = subprocess.run([str(ffmpeg), '-hide_banner', '-loglevel', 'warning', '-i', str(source),
                    '-map', '0:v:0', '-an', '-c:v', 'h264_mf', '-b:v', '8M', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', '-n', str(temporary)], stdout=subprocess.DEVNULL, stderr=stream)
            if result.returncode:
                raise ValueError('Browser-video encoding failed; see ' + log.name)
            temporary.rename(output)
            return output


def safe_file(base, relative):
    base = Path(base).resolve()
    path = (base / relative).resolve()
    if not path.is_relative_to(base) or not path.is_file():
        raise FileNotFoundError('File not found')
    return path


def make_app(root=ROOT, port=8765, command_factory=None, gpu=None):
    state = AppState(root, command_factory, gpu)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def send_json(self, code, result):
            data = json.dumps(result, allow_nan=False).encode('utf-8')
            self.send_response(code); self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)

        def send_file(self, path, head=False):
            size = path.stat().st_size; start, end, code = 0, size - 1, 200
            byte_range = self.headers.get('Range')
            if byte_range:
                match = re.fullmatch(r'bytes=(\d*)-(\d*)', byte_range)
                if not match or not any(match.groups()):
                    self.send_error(416); return
                a, b = match.groups()
                start = int(a) if a else max(0, size - int(b))
                end = min(size - 1, int(b)) if a and b else size - 1
                if start > end or start >= size:
                    self.send_response(416); self.send_header('Content-Range', f'bytes */{size}'); self.end_headers(); return
                code = 206
            self.send_response(code)
            self.send_header('Content-Type', mimetypes.guess_type(path.name)[0] or 'application/octet-stream')
            self.send_header('Content-Length', str(end - start + 1)); self.send_header('Accept-Ranges', 'bytes')
            if code == 206: self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            self.end_headers()
            if not head:
                with path.open('rb') as stream:
                    stream.seek(start); left = end - start + 1
                    while left:
                        block = stream.read(min(left, 256 * 1024))
                        if not block: break
                        self.wfile.write(block); left -= len(block)

        def do_HEAD(self): self.get(head=True)
        def do_GET(self): self.get()

        def get(self, head=False):
            url = urlsplit(self.path); path = unquote(url.path)
            try:
                if path in {'/', '/index.html'}:
                    return self.send_file(safe_file(state.root / 'webapp', 'index.html'), head)
                if path == '/api/health': return self.send_json(200, state.health())
                match = re.fullmatch(r'/api/runs/([^/]+)/rows', path)
                if match:
                    run_id = match[1]
                    if not ID.fullmatch(run_id): raise ValueError('Invalid run ID')
                    values = parse_qs(url.query).get('from', ['0'])
                    if len(values) != 1 or not re.fullmatch(r'\d{1,9}', values[0]): raise ValueError('Invalid from offset')
                    return self.send_json(200, state.rows(run_id, int(values[0])))
                if path.startswith('/quiz/'):
                    return self.send_file(safe_file(state.root / 'teaching/cvs_quiz', path[6:]), head)
                match = re.fullmatch(r'/runs/([^/]+)/(.+)', path)
                if match:
                    run_id, name = match.groups()
                    if not ID.fullmatch(run_id): raise ValueError('Invalid run ID')
                    if name == 'video.mp4': state.browser_video(run_id)
                    return self.send_file(safe_file(state.root / 'runs' / run_id, name), head)
                self.send_json(404, {'error': 'Not found'})
            except FileNotFoundError as exc: self.send_json(404, {'error': str(exc)})
            except (ValueError, OSError) as exc: self.send_json(400, {'error': str(exc)})
            except (BrokenPipeError, ConnectionResetError): pass

        def do_POST(self):
            def discard_body():
                # Drain a rejected completed upload before closing HTTP/1.0. On
                # Windows unread request bytes can reset the response connection.
                length = int(self.headers.get('Content-Length', '0'))
                if 0 <= length <= MAX_UPLOAD:
                    while length:
                        block = self.rfile.read(min(length, 65536))
                        if not block: break
                        length -= len(block)
            if urlsplit(self.path).path != '/api/analyze':
                discard_body()
                return self.send_json(404, {'error': 'Not found'})
            with state.lock:
                busy = state.busy()
                if not busy: state.reserved = True
            if busy:
                discard_body()
                return self.send_json(409, {'error': 'A run is already active'})
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= MAX_UPLOAD: raise ValueError('Expected Content-Length within2GiB')
                run_id = 'upload_' + datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_') + uuid.uuid4().hex[:8]
                directory = state.root / 'runs/uploads' / run_id; directory.mkdir(parents=True)
                video, mode = receive_upload(self.rfile, length, self.headers.get('Content-Type', ''), directory)
                with state.lock: state.start(run_id, video, mode, directory)
                self.send_json(200, {'run_id': run_id})
            except (ValueError, OSError, UnicodeError) as exc: self.send_json(400, {'error': str(exc)})
            finally:
                with state.lock: state.reserved = False

    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    server.app_state = state
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--open-browser', action='store_true')
    args = parser.parse_args(argv)
    server = make_app(port=args.port)
    url = f'http://127.0.0.1:{server.server_port}'
    print('SurgAssist local app: ' + url, flush=True)
    if args.open_browser: webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__ == '__main__': main()
