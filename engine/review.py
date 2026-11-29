"""Append-only human review records, kept separate from model predictions."""
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import threading
import uuid

LOCK = threading.Lock()
STATUSES = {'confirmed', 'not_confirmed', 'unassessable', 'reviewed', 'attention', 'unreviewed'}
TARGETS = {'c1', 'c2', 'c3', 'event'}


def history(directory):
    path = Path(directory) / 'review/review_log.jsonl'
    with LOCK:
        return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()] if path.is_file() else []


def append(directory, payload, last_time):
    target, status = payload.get('target'), payload.get('status')
    frame_time = payload.get('frame_time')
    event_time = payload.get('event_time')
    note = payload.get('note', '')
    if target not in TARGETS or status not in STATUSES or (target == 'event' and status not in {'reviewed','attention','unreviewed'}) or (target != 'event' and status not in {'confirmed','not_confirmed','unassessable'}):
        raise ValueError('Unsupported review target or status')
    if not isinstance(frame_time, (float, int)) or not math.isfinite(frame_time) or not 0 <= frame_time <= last_time + 1e-6:
        raise ValueError('Review must refer to an already analyzed video time')
    if target == 'event' and (not isinstance(event_time, (float, int)) or not math.isfinite(event_time) or not 0 <= event_time <= frame_time + 1e-6):
        raise ValueError('Invalid event time')
    if not isinstance(note, str) or len(note) > 2000:
        raise ValueError('Review note must be at most 2000 characters')
    record = {'id': uuid.uuid4().hex, 'created_at': datetime.now(timezone.utc).isoformat(),
        'target': target, 'status': status, 'frame_time': float(frame_time),
        'event_time': float(event_time) if event_time is not None else None,
        'event_level': str(payload.get('event_level', ''))[:30], 'note': note,
        'source': 'human_review', 'clinical_clearance': False}
    directory = Path(directory) / 'review'
    with LOCK:
        directory.mkdir(exist_ok=True)
        with (directory / 'review_log.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + '\n')
    return record
