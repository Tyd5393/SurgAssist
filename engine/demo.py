"""One-command all-module real-time demonstration, with a local pause API."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import threading
from .assets import ROOT
from .sources import VideoSource
from .pause_server import make_server
from .run_live import build_modules,run_live

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    inputs=parser.add_mutually_exclusive_group()
    inputs.add_argument('--video',type=Path)
    inputs.add_argument('--camera',type=int)
    parser.add_argument('--max-seconds',type=float)
    parser.add_argument('--mode',choices=['teaching','live'])
    parser.add_argument('--run-id',default='demo_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--no-show',action='store_true')
    parser.add_argument('--show',action='store_true',help='default; use --no-show for headless execution')
    args=parser.parse_args(argv)
    if not args.run_id or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-' for c in args.run_id) or args.run_id in {'.','..'}:
        parser.error('run-id must be a simple directory name')
    video=args.video or ROOT/'data/demo_clips/case09_clipping.mp4'
    if args.camera is None and not video.is_file():
        parser.error(f'Video missing: {video}. Supply --video PATH or --camera N; patient videos are not shipped.')
    directory=ROOT/'runs'/args.run_id
    if directory.exists():parser.error('Run already exists; choose a new --run-id')
    modules=build_modules('rdv,det,cvs,general',5)
    source=VideoSource('camera',index=args.camera) if args.camera is not None else VideoSource('file',path=str(video.resolve()))
    server=make_server(directory,port=args.port)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    print(f'Pause API: http://127.0.0.1:{server.server_port}/pause?t=10 (teaching only; video continues).',flush=True)
    print(f'Health: http://127.0.0.1:{server.server_port}/health; outputs: {directory}',flush=True)
    try:
        summary=run_live(source,args.run_id,5,args.max_seconds,modules=modules,runs_dir=ROOT/'runs',show=not args.no_show,display_mode=args.mode)
        print(json.dumps(summary,indent=2),flush=True)
    finally:
        server.shutdown();server.server_close();thread.join(timeout=3)

if __name__=='__main__':main()
