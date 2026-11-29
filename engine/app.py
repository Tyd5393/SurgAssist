"""Local web application: python -m engine.app --open-browser. Loopback only."""
import argparse
import hashlib
from datetime import datetime, timezone
from email.message import Message
from email.parser import BytesParser
import json
import mimetypes
import math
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


def receive_upload(stream, length, content_type, directory, include_procedure=False):
    message = Message(); message['content-type'] = content_type
    boundary = message.get_param('boundary')
    if message.get_content_type() != 'multipart/form-data' or not boundary or len(boundary) > 200:
        raise ValueError('Expected multipart/form-data with boundary')
    boundary = boundary.encode('ascii')
    reader = MultipartReader(stream, length)
    if reader.until(b'\r\n', limit=204) != b'--' + boundary:
        raise ValueError('Invalid multipart opening')
    video, mode, procedure, reuse = None, 'teaching', 'cholecystectomy', False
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
            (directory / 'input_metadata.json').write_text(json.dumps({
                'original_name': Path(filename.replace('\\', '/')).name}, ensure_ascii=False) + '\n', encoding='utf-8')
            with video.open('xb') as output:
                reader.until(b'\r\n--' + boundary, output=output, limit=MAX_UPLOAD)
            if not video.stat().st_size:
                raise ValueError('Empty video')
        elif name == 'mode' and not filename:
            mode = reader.until(b'\r\n--' + boundary, limit=32).decode('utf-8')
        elif name == 'procedure' and not filename:
            procedure = reader.until(b'\r\n--' + boundary, limit=64).decode('utf-8')
        elif name == 'reuse' and not filename:
            reuse = reader.until(b'\r\n--' + boundary, limit=8) == b'true'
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
    if procedure not in {'cholecystectomy', 'other'}:
        raise ValueError('Unsupported procedure')
    return (video, mode, procedure, reuse) if include_procedure else (video, mode)


class ExistingProcess:
    """Keep an existing user analysis attached across a web-server refresh."""
    def __init__(self, process, directory):
        self.process, self.directory = process, directory
        self.created = process.create_time()

    def poll(self):
        import psutil
        try:
            if self.process.is_running() and self.process.create_time() == self.created:
                return None
        except psutil.Error:
            pass
        summary = self.directory / 'summary.json'
        if summary.is_file():
            return 1 if json.loads(summary.read_text()).get('error') else 0
        return 1


class AppState:
    def __init__(self, root, command_factory=None, gpu=None):
        self.root = Path(root).resolve()
        self.lock, self.media_lock = threading.Lock(), threading.Lock()
        self.reserved = False
        self.jobs = {}
        self.row_cache = {}
        self.command_factory = command_factory or self.engine_command
        self.real_engine = command_factory is None
        self.gpu = gpu
        if self.real_engine:
            self.restore_active_jobs()

    def restore_active_jobs(self):
        import psutil
        for path in (self.root / 'runs/uploads').glob('*/app_job.json'):
            try:
                item = json.loads(path.read_text())
                process = psutil.Process(item['pid'])
                command = process.cmdline()
                if item['run_id'] not in command or 'engine.run_live' not in command:
                    continue
                self.jobs[item['run_id']] = {'process': ExistingProcess(process,
                    self.root / 'runs' / item['run_id']), 'log': path.parent / 'engine.log'}
            except (OSError, ValueError, KeyError, psutil.Error):
                continue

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
        active = next((key for key, value in self.jobs.items() if value['process'].poll() is None), None)
        return {'ok': True, 'modules': ['rdv', 'det', 'cvs', 'general'], 'gpu': self.gpu,
                'active_run_id': active}

    def busy(self):
        return self.reserved or any(j['process'].poll() is None for j in self.jobs.values())

    def matching_analysis(self, video, procedure):
        """Reuse only byte-identical, completed, explicitly registered local sources."""
        manifest = self.root / 'data/demo_clips/upload_replay_manifest.json'
        if not manifest.is_file(): return None
        entries = json.loads(manifest.read_text(encoding='utf-8'))
        candidates = [x for x in entries if x['procedure'] == procedure and x['size'] == video.stat().st_size]
        if not candidates: return None
        with video.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        for item in candidates:
            directory = self.root / 'runs' / item['run_id']
            if item['sha256'] == digest and (directory / 'summary.json').is_file() and (directory / 'live.jsonl').is_file():
                summary = json.loads((directory / 'summary.json').read_text())
                if not summary.get('error'): return item
        return None

    def start(self, run_id, video, mode, directory, procedure='cholecystectomy'):
        log = directory / 'engine.log'
        command = self.command_factory(run_id, video, mode)
        if self.real_engine:
            command += ['--procedure', procedure]
            if procedure == 'other':
                command[command.index('--modules') + 1] = 'general'
        with log.open('xb') as stream:
            process = subprocess.Popen(command, cwd=self.root,
                                       stdout=stream, stderr=subprocess.STDOUT)
        job = {'process': process, 'log': log}
        self.jobs[run_id] = job
        (directory / 'app_job.json').write_text(json.dumps({'run_id': run_id, 'pid': process.pid,
            'video': str(video), 'mode': mode, 'procedure': procedure, 'command': command}, indent=2) + '\n')

    def camera(self, index, procedure):
        run_id = 'upload_camera_' + datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_') + uuid.uuid4().hex[:6]
        directory = self.root / 'runs/uploads' / run_id
        directory.mkdir(parents=True)
        recording = self.root / 'runs' / run_id / 'capture.mp4'
        stop_file = directory / 'stop.request'
        command = [sys.executable, '-u', '-m', 'engine.run_live', '--source', 'camera', '--index', str(index),
            '--modules', 'rdv,det,cvs,general' if procedure == 'cholecystectomy' else 'general', '--rate', '5',
            '--procedure', procedure, '--mode', 'live', '--run-id', run_id,
            '--record-path', str(recording), '--stop-file', str(stop_file)]
        log = directory / 'engine.log'
        with log.open('xb') as stream:
            process = subprocess.Popen(command, cwd=self.root, stdout=stream, stderr=subprocess.STDOUT)
        self.jobs[run_id] = {'process': process, 'log': log}
        (directory / 'app_job.json').write_text(json.dumps({'run_id': run_id, 'pid': process.pid,
            'procedure': procedure, 'kind': 'camera', 'command': command}, indent=2) + '\n')
        (directory / 'input_metadata.json').write_text(json.dumps({'original_name': '实时采集 · 设备 ' + str(index)}, ensure_ascii=False), encoding='utf-8')
        return run_id

    def library(self):
        items = []
        runs = self.root / 'runs'
        if not runs.exists():
            return {'items': []}
        for directory in runs.iterdir():
            run_id = directory.name
            demo = run_id in {'demo_case09_v5', 'demo_case07_v5', 'other_procedures_v5'}
            if not directory.is_dir() or not (demo or run_id.startswith('upload_')):
                continue
            try:
                config = json.loads((directory / 'run_config.json').read_text())
                summary_path = directory / 'summary.json'
                summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
                job_dir = runs / 'uploads' / run_id
                metadata = job_dir / 'input_metadata.json'
                title = json.loads(metadata.read_text(encoding='utf-8')).get('original_name') if metadata.exists() else None
                state = 'running' if run_id in self.jobs and self.jobs[run_id]['process'].poll() is None else ('error' if summary.get('error') else 'done' if summary else 'error')
                items.append({'run_id': run_id, 'title': ('我们训练的动作模型 · 其他术式' if run_id == 'other_procedures_v5' else '胆囊手术 · 片段 ' + ('09' if '09' in run_id else '07')) if demo else title or '上传的视频 · ' + run_id[7:22],
                    'kind': 'demo' if demo else 'upload', 'state': state,
                    'start_sec': 21 if run_id == 'other_procedures_v5' else 55 if run_id == 'demo_case09_v5' else 0,
                    'procedure': 'other' if run_id == 'other_procedures_v5' else config.get('procedure', 'cholecystectomy'), 'mode': config.get('display_mode', 'teaching'),
                    'steps': summary.get('steps'), 'duration_sec': summary.get('elapsed_seconds'),
                    'created_at': directory.stat().st_mtime,
                    'thumbnail': f'/runs/{run_id}/latest.jpg', 'video_url': f'/runs/{run_id}/video.mp4'})
            except (OSError, ValueError):
                continue
        items.sort(key=lambda item: (item['kind'] == 'demo', -item['created_at']))
        return {'items': items[:30]}

    def rows(self, run_id, start):
        directory = self.root / 'runs' / run_id
        job = self.jobs.get(run_id)
        if not directory.is_dir() and job is None:
            raise FileNotFoundError('No such run')
        path = directory / 'live.jsonl'
        cached = self.row_cache.setdefault(run_id, {'offset': 0, 'rows': []})
        if path.exists():
            with self.lock:
                with path.open('rb') as stream:
                    stream.seek(cached['offset'])
                    block = stream.read()
                last = block.rfind(b'\n')
                if last >= 0:
                    for line in block[:last].split(b'\n'):
                        if line.strip(): cached['rows'].append(json.loads(line))
                    cached['offset'] += last + 1
        rows = cached['rows']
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
            if source is None or not source.is_file() or not ffmpeg.is_file():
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

    def review_frame(self, run_id, second):
        from .pause import save_frame
        rows = self.rows(run_id, 0)['rows']
        if not rows or not math.isfinite(second) or not 0 <= second <= rows[-1]['t_video'] + 1e-6:
            raise ValueError('Frame must be from an already analyzed video time')
        directory = self.root / 'runs' / run_id
        config = json.loads((directory / 'run_config.json').read_text())
        if config.get('source') == 'camera' and not (directory / 'summary.json').is_file():
            raise ValueError('Recording must finish before historical frames can be decoded')
        video = source_video(directory)
        if video is None: raise ValueError('No source video available')
        output = directory / 'review/frames' / f'frame_{int(second * 1000):010d}.jpg'
        with self.media_lock:
            output.parent.mkdir(parents=True, exist_ok=True)
            if not output.is_file(): save_frame(video, second, output)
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
                if path == '/api/library': return self.send_json(200, state.library())
                match = re.fullmatch(r'/api/runs/([^/]+)/rows', path)
                if match:
                    run_id = match[1]
                    if not ID.fullmatch(run_id): raise ValueError('Invalid run ID')
                    values = parse_qs(url.query).get('from', ['0'])
                    if len(values) != 1 or not re.fullmatch(r'\d{1,9}', values[0]): raise ValueError('Invalid from offset')
                    return self.send_json(200, state.rows(run_id, int(values[0])))
                match = re.fullmatch(r'/api/runs/([^/]+)/(review|frame.jpg)', path)
                if match:
                    run_id, resource = match.groups()
                    if not ID.fullmatch(run_id): raise ValueError('Invalid run ID')
                    directory = state.root / 'runs' / run_id
                    if not directory.is_dir(): raise FileNotFoundError('No such run')
                    if resource == 'review':
                        from .review import history
                        return self.send_json(200, {'records':history(directory)})
                    second = float(parse_qs(url.query).get('t',['-1'])[0])
                    return self.send_file(state.review_frame(run_id, second), head)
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
            route = urlsplit(self.path).path
            review = re.fullmatch(r'/api/runs/([^/]+)/review', route)
            if review:
                try:
                    run_id = review[1]
                    if not ID.fullmatch(run_id): raise ValueError('Invalid run ID')
                    length = int(self.headers.get('Content-Length','0'))
                    if not 0 < length < 16384: raise ValueError('Invalid review size')
                    payload = json.loads(self.rfile.read(length))
                    data = state.rows(run_id, 0)['rows']
                    if not data: raise ValueError('No analyzed frames')
                    from .review import append
                    return self.send_json(200, {'record':append(state.root / 'runs' / run_id, payload, data[-1]['t_video'])})
                except (ValueError, OSError) as exc: return self.send_json(400, {'error':str(exc)})
            if route == '/api/camera':
                try:
                    length = int(self.headers.get('Content-Length', '0'))
                    if not 0 < length < 1024: raise ValueError('Invalid camera request')
                    data = json.loads(self.rfile.read(length))
                    index = int(data.get('index', 0)); procedure = data.get('procedure', 'cholecystectomy')
                    if not 0 <= index <= 20 or procedure not in {'cholecystectomy','other'}: raise ValueError('Invalid input')
                    with state.lock:
                        if state.busy(): return self.send_json(409, {'error':'A run is already active'})
                        run_id = state.camera(index, procedure)
                    return self.send_json(200, {'run_id':run_id})
                except (ValueError, OSError) as exc: return self.send_json(400, {'error':str(exc)})
            stop = re.fullmatch(r'/api/runs/([^/]+)/stop', route)
            if stop:
                run_id = stop[1]
                if not ID.fullmatch(run_id) or run_id not in state.jobs: return self.send_json(404, {'error':'No active run'})
                directory = state.root / 'runs/uploads' / run_id
                meta = directory / 'app_job.json'
                if not meta.exists() or json.loads(meta.read_text()).get('kind') != 'camera':
                    return self.send_json(400, {'error':'Only live capture sessions may be stopped here'})
                (directory / 'stop.request').write_text('stop\n')
                return self.send_json(200, {'ok':True})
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
                busy = state.reserved
                if not busy: state.reserved = True
            if busy:
                discard_body()
                return self.send_json(409, {'error': 'A run is already active'})
            try:
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= MAX_UPLOAD: raise ValueError('Expected Content-Length within2GiB')
                run_id = 'upload_' + datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_') + uuid.uuid4().hex[:8]
                directory = state.root / 'runs/uploads' / run_id; directory.mkdir(parents=True)
                video, mode, procedure, reuse = receive_upload(self.rfile, length, self.headers.get('Content-Type', ''), directory, include_procedure=True)
                match = state.matching_analysis(video, procedure) if reuse else None
                if match:
                    (directory / 'replay_receipt.json').write_text(json.dumps(match, ensure_ascii=False, indent=2), encoding='utf-8')
                    return self.send_json(200, {'run_id':match['run_id'], 'replay':True,
                        'procedure':procedure, 'start_sec':match.get('start_sec',0), 'title':json.loads((directory / 'input_metadata.json').read_text(encoding='utf-8'))['original_name']})
                with state.lock:
                    if any(j['process'].poll() is None for j in state.jobs.values()):
                        return self.send_json(409, {'error':'A run is already active'})
                    state.start(run_id, video, mode, directory, procedure)
                self.send_json(200, {'run_id': run_id})
            except (ValueError, OSError, UnicodeError) as exc: self.send_json(400, {'error': str(exc)})
            finally:
                with state.lock: state.reserved = False

    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    server.app_state = state
    return server


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8766)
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
