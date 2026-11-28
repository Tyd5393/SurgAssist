"""Local pause-card HTTP API using the standard-library HTTP server."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import threading
from urllib.parse import parse_qs, urlsplit

from .pause import make_pause_card


def make_server(run_dir: str | Path, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    directory = Path(run_dir)
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            request = urlsplit(self.path)
            status = 200
            try:
                if request.path == "/health":
                    result = {"ok": True}
                elif request.path == "/pause":
                    values = parse_qs(request.query)
                    if len(values.get("t", [])) != 1:
                        raise ValueError("provide exactly one numeric t")
                    with lock:
                        result = make_pause_card(directory, float(values["t"][0]))
                else:
                    status, result = 404, {"error": "not found"}
            except (ValueError, OSError) as exc:
                status, result = 400, {"error": str(exc)}
            data = json.dumps(result, allow_nan=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, format, *args):
            return

    return ThreadingHTTPServer((host, port), Handler)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--runs-dir", type=Path, default=Path("runs"))
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", args.run):
        parser.error("run must be a simple run ID")
    directory = args.runs_dir / args.run
    if not (directory / "live.jsonl").is_file():
        parser.error("run live.jsonl does not exist")
    server = make_server(directory, port=args.port)
    print(f"Pause API listening at http://127.0.0.1:{server.server_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
