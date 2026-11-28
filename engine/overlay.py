"""Causal 1920x1080 smart-camera view. python -m engine.overlay --run RUN --out FILE."""

import argparse
import bisect
import math
from collections import deque
import hashlib
import json
from pathlib import Path
import subprocess
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .pause import read_records, source_video
from .parse import TOOLS
from .safety import GUIDELINE,DEMONSTRATED,UNCLEAR,NOT_DEMONSTRATED

ROOT = Path(__file__).resolve().parents[1]
COLORS = {"grasper": "#4BD5C5", "bipolar": "#B49AFF", "hook": "#57B6FF",
          "scissors": "#FF91AE", "clipper": "#FFD06A", "irrigator": "#9BD572", "specimen_bag":"#D9C29E"}
BG, PANEL, TEXT, MUTED = "#0B111B", "#141F2E", "#EEF4FC", "#96A7BC"


def past_row_index(times, t):
    return bisect.bisect_right(times, t + 1e-9) - 1


class OverlayRenderer:
    def __init__(self,run_dir=None):
        self.fonts = {}
        self.history = []
        self.last_row = None
        self.last_flag = None
        self.base = None
        self.tags = []
        self.cvs_history=deque()
        self.last_cvs_scored=-1
        self.run_dir=Path(run_dir) if run_dir else None
        self.last_alert=None
        self.evidence_cache={}

    def font(self, size, bold=False):
        key = (size, bold)
        if key not in self.fonts:
            path = Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf")
            self.fonts[key] = ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default(size=size)
        return self.fonts[key]

    def text(self, draw, xy, value, size=24, color=TEXT, bold=False):
        draw.text(xy, str(value), font=self.font(size, bold), fill=color)

    def wrapped(self, draw, xy, value, width, size=27, color=TEXT, max_lines=4, bold=False):
        font = self.font(size, bold)
        words, lines, line = str(value).split(), [], ""
        for word in words:
            candidate = (line + " " + word).strip()
            if line and draw.textlength(candidate, font=font) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        if len(lines) > max_lines:
            lines = lines[:max_lines]
            while lines[-1] and draw.textlength(lines[-1] + "…", font=font) > width:
                lines[-1] = lines[-1][:-1]
            lines[-1] += "…"
        for i, line in enumerate(lines):
            self.text(draw, (xy[0], xy[1] + i * (size + 9)), line, size, color, bold)
        return len(lines) * (size + 9)

    def update(self, row):
        if row is None or row.get("t_video") == self.last_row:
            return False
        second = row["t_video"]
        if self.last_row is not None and second < self.last_row:
            raise ValueError("overlay records must arrive in timestamp order")
        self.last_row = second
        cvs=(row.get("specialist") or {}).get("cvs")
        if cvs and self.last_cvs_scored<cvs.get("t_scored",float("inf"))<=second:
            self.cvs_history.append((cvs["t_scored"],{key:cvs[key] for key in ("c1","c2","c3")}))
            self.last_cvs_scored=cvs["t_scored"]
        while self.cvs_history and self.cvs_history[0][0]<second-60:
            self.cvs_history.popleft()
        stable = ((row.get("specialist") or {}).get("triplet_stable") or {})
        self.history.append((second, stable.get("class_id"), stable.get("instrument")))
        for flag in row.get("flags") or []:
            if flag.get("type") == "review":
                self.last_flag = (second, flag)
        if row.get('flags') and any('level' in f for f in row['flags']):
            self.last_alert=(second,row['flags'][0])
        return True

    def make_base(self, row, t, duration):
        if 'safety' in row:
            return self.make_base_v5(row,t,duration)
        image = Image.new("RGB", (1920, 1080), BG)
        d = ImageDraw.Draw(image)
        d.rectangle((0, 0, 1920, 88), fill="#111B29")
        self.text(d, (28, 18), "SurgAssist", 33, bold=True)
        self.text(d, (215, 29), "/ live analysis", 22, MUTED)
        self.text(d, (660, 25), f"VIDEO  {int(t)//60:02d}:{t%60:04.1f}", 26)
        latency = row.get("latency_ms")
        self.text(d, (1005, 27), f"{latency:.0f} ms" if latency is not None else "WARMING UP", 23, "#7DDAD0")
        self.text(d, (1328, 30), "Research prototype - not for clinical decisions", 21, MUTED)
        d.rounded_rectangle((1328, 110, 1896, 1035), radius=20, fill=PANEL)
        parse = row.get("parse") or {}
        specialist = row.get("specialist") or {}
        general=row.get('general')
        compact=general is not None
        self.text(d, (1358, 136), "NOW", 19, MUTED, True)
        confidence = parse.get("confidence", "low").upper()
        chip_color = {"HIGH": "#27665E", "MEDIUM": "#655337", "LOW": "#3B4557"}.get(confidence, "#3B4557")
        d.rounded_rectangle((1740, 133, 1865, 170), radius=11, fill=chip_color)
        self.text(d, (1757, 139), confidence, 17, bold=True)
        self.wrapped(d, (1358, 184), parse.get("observation") or "Waiting for a stable action…", 501, 31, max_lines=3 if compact else 4, bold=True)
        d.line((1358, 365, 1865, 365), fill="#2B394B", width=1)
        self.text(d, (1358, 386), "LIKELY GOAL", 19, MUTED, True)
        self.wrapped(d, (1358, 425), parse.get("likely_goal") or "—", 500, 25, max_lines=2 if compact else 4)
        if compact:
            d.line((1358, 510, 1865, 510),fill='#2B394B',width=1)
            self.text(d,(1358,526),'GENERAL ACTION',19,MUTED,True)
            self.text(d,(1358,551),'any laparoscopic procedure',17,MUTED)
            selective='display_visible' in general
            stable=general.get('display_label_plain') if selective else general.get('stable_label_plain')
            self.text(d,(1358,579),stable or '-',27,TEXT,True)
            probability=general.get('stable_prob') if not selective or general['display_visible'] else None
            if probability is not None:
                value=f'{probability:.0%}'
                self.text(d,(1863-d.textlength(value,font=self.font(24)),581),value,24,'#7DDAD0')
            self.text(d,(1358,620),general.get('training_note',f"trained by us on SLAM ({general['head']})"),17,MUTED)
            scored=general.get('t_scored')
            self.text(d,(1358,646),f'Scored at {scored:.1f}s' if scored is not None else 'Waiting for a full past window',15,MUTED)
        top=675 if compact else 591
        d.line((1358, top, 1865, top), fill="#2B394B", width=1)
        self.text(d, (1358, top+20), "SAFETY VIEW (CVS)", 19, MUTED, True)
        cvs = specialist.get("cvs")
        valid = cvs is not None and cvs.get("t_scored", float("inf")) <= t
        validated=valid and str(cvs.get("threshold_status","")).startswith("validated on Endoscapes val")
        maxima=specialist.get("cvs_max_last_60s")
        if maxima is None and self.cvs_history:
            maxima={key:max(values[key] for _,values in self.cvs_history) for key in ("c1","c2","c3")}
        status = "UNAVAILABLE" if not valid else ("CONFIRMED" if cvs.get("all_met") else "NOT CONFIRMED")
        self.text(d, (1358, top+55), status, 22 if compact else 25, "#64D5AE" if valid and cvs.get("all_met") else "#FFD06A", True)
        criteria = [("c1", "C1  Two structures"), ("c2", "C2  Triangle cleared"), ("c3", "C3  Cystic plate")]
        for i, (key, label) in enumerate(criteria):
            y = (767 if compact else 697) + i * (63 if compact else 74)
            self.text(d, (1358, y), label, 21)
            value=(f"{cvs[key]:.3g}" if validated else f"{cvs[key]:.2f}") if valid else "—"
            self.text(d, (1863-d.textlength(value,font=self.font(21)), y), value, 21, MUTED)
            d.rounded_rectangle((1358, y+34, 1863, y+44), radius=5, fill="#2A374A")
            if valid:
                score = max(0, min(1, cvs[key]))
                if score > 0:
                    d.rounded_rectangle((1358, y+34, 1358+505*score, y+44), radius=5, fill="#64D5AE" if score >= cvs.get("thresholds", {}).get(key, .5) else "#DFB15A")
            tick = 1358 + 505 * (cvs.get("thresholds", {}).get(key, .5) if valid else .5)
            d.line((tick, y+29, tick, y+49), fill="#FFFFFF", width=2)
            if maxima is not None:
                best=1358+505*min(1,max(0,maxima[key]))
                d.line((best,y+31,best,y+47),fill="#68BFFF",width=3)
        self.text(d,(1358,949 if compact else 907),"| best in last 60 s",16 if compact else 18,"#68BFFF")
        cutoff_text=(("VAL cutoffs "+" / ".join(f"{cvs['thresholds'][key]:.3g}" for key in ("c1","c2","c3"))
                     if validated else "Threshold 0.50 · provisional, not validated") if valid else "CVS scores unavailable")
        self.text(d, (1358, 976 if compact else 939), cutoff_text, 16 if compact else 18, MUTED)
        self.text(d, (1358, 1004 if compact else 973), (f"Scored at {cvs['t_scored']:.1f}s · teaching / review aid" if validated else
                                                 f"Scored at {cvs['t_scored']:.1f}s · joint criteria at one step") if valid else
                                                 "Waiting for 5 causal samples / model unavailable", 17, MUTED)
        detector_enabled=bool(specialist.get("detector"))
        self.text(d, (28, 851), "INSTRUMENT DETECTION" if detector_enabled else "INSTRUMENT ATTENTION", 18, MUTED, True)
        self.text(d, (28, 883), "Instrument boxes: SurgAssist detector trained on m2cai16-tool-locations" if detector_enabled else "Approximate locations from attention maps · not a trained detector", 22, MUTED)
        self.text(d, (28, 947), "STABLE ACTION HISTORY", 18, MUTED, True)
        # Only accumulated past stable actions are drawn; the unobserved region stays blank.
        right, left, y = 1304, 28, 997
        span = max(float(duration or 0), t, 1)
        d.rounded_rectangle((left, y, right, y+14), radius=6, fill="#223044")
        for index, (start, class_id, tool) in enumerate(self.history):
            end = self.history[index+1][0] if index+1 < len(self.history) else t
            if class_id is not None and end > start:
                d.rectangle((left+(right-left)*start/span, y, left+(right-left)*end/span, y+14), fill=COLORS.get(tool, "#8094AE"))
        play = min(right, left + (right-left)*t/span)
        d.line((play, y-7, play, y+21), fill=TEXT, width=3)
        self.text(d, (28, 1031), "Past frames only", 18, MUTED)
        self.text(d, (1095, 1031), f"{t:.1f} / {span:.1f} s", 18, MUTED)
        if self.last_flag and 0 <= t-self.last_flag[0] < 5:
            d.rounded_rectangle((48, 710, 1284, 812), radius=12, fill="#493822", outline="#D5A858", width=2)
            self.text(d, (69, 720), "REVIEW", 19, "#FFD06A", True)
            self.wrapped(d, (69, 753), self.last_flag[1]["text"], 1185, 22, "#FFE8BD", max_lines=2)
        self.base = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)

    def make_base_v5(self,row,t,duration):
        image=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(image)
        live=row.get('display_mode')=='live'
        d.rectangle((0,0,1920,88),fill='#111B29')
        self.text(d,(28,18),'SurgAssist',33,bold=True)
        self.text(d,(240,29),'Live OR mode' if live else 'Teaching & review',22,MUTED)
        self.text(d,(700,26),f'{int(t)//60:02d}:{t%60:04.1f}',26)
        latency=row.get('latency_ms')
        self.text(d,(1005,28),'LIVE' if live else f'{latency:.0f} ms' if latency is not None else 'WARMING UP',22,'#7DDAD0')
        self.text(d,(1328,30),'Research prototype - not for clinical use',21,MUTED)
        d.rounded_rectangle((1328,110,1896,1035),radius=20,fill=PANEL)
        parse=row.get('parse') or {};general=row.get('general') or {}
        self.text(d,(1358,168),'NOW',17,MUTED,True)
        self.wrapped(d,(1358,196),parse.get('observation') or 'Waiting for stable evidence…',501,26,max_lines=2,bold=True)
        self.text(d,(1358,300),'LIKELY GOAL',16,MUTED,True)
        self.wrapped(d,(1358,328),parse.get('likely_goal') or '—',501,20,max_lines=2)
        d.line((1358,391,1865,391),fill='#2B394B')
        self.text(d,(1358,402),'GENERAL ACTION',17,MUTED,True)
        self.text(d,(1358,427),'any laparoscopic procedure',16,MUTED)
        self.text(d,(1358,449),general.get('display_label_plain','-'),25,TEXT,True)
        if general.get('display_visible') and not live:
            value=f"{general['stable_prob']:.0%}"
            self.text(d,(1863-d.textlength(value,font=self.font(23)),451),value,23,'#7DDAD0')
        self.text(d,(1358,482),general.get('training_note','General model not enabled'),15,MUTED)
        if not live:
            scored=general.get('t_scored')
            self.text(d,(1358,506),f'General scored at {scored:.1f}s' if scored is not None else 'Waiting for past video window',13,MUTED)
        d.line((1358,531,1865,531),fill='#2B394B')
        self.text(d,(1358,542),'SAFETY VIEW (CVS)',18,MUTED,True)
        safety=row.get('safety') or {}
        self.wrapped(d,(1358,570),safety.get('status_text','CVS not enabled'),501,15,
                  '#64D5AE' if safety.get('cvs_seen_last_60s') else '#FFD06A',max_lines=2)
        colors={DEMONSTRATED:'#64D5AE',UNCLEAR:'#FFD06A',NOT_DEMONSTRATED:'#96A7BC','Seen':'#64D5AE','Not clear yet':'#FFD06A','Not seen':'#96A7BC'}
        symbols={DEMONSTRATED:'✓',UNCLEAR:'?',NOT_DEMONSTRATED:'—','Seen':'✓','Not clear yet':'?','Not seen':'—'}
        for item,y in zip(row.get('cvs_checklist') or [],(620,685,750)):
            color=colors[item['state']]
            if item['state'] in {DEMONSTRATED,'Seen'}:
                d.line(((1360,y+14),(1366,y+20),(1380,y+4)),fill=color,width=4)
            else:
                self.text(d,(1358,y),symbols[item['state']],24,color,True)
            used=self.wrapped(d,(1394,y),item['label'],466,16,max_lines=2)
            self.text(d,(1394,y+used),item['state'],12,color)
            if not live:
                value=f"{item['best_last_60s']:.3f} | confirm {item['confirm_threshold']:.2f}"
                self.text(d,(1864-d.textlength(value,font=self.font(13)),y+used),value,13,MUTED)
                bar_y=y+used+22
                d.rectangle((1394,bar_y,1860,bar_y+4),fill='#2A374A')
                score=min(1,max(0,item['best_last_60s']))
                if score:d.rectangle((1394,bar_y,1394+466*score,bar_y+4),fill=color)
                tick=1394+466*item['confirm_threshold'];d.line((tick,bar_y-2,tick,bar_y+6),fill=TEXT,width=1)
        alert=self.last_alert[1] if self.last_alert and 0<=t-self.last_alert[0]<6 else None
        if alert and not live:
            d.rounded_rectangle((1345,817,1878,1025),radius=9,fill='#243044')
            self.text(d,(1358,826),'WHY THIS PROMPT',15,'#FFD06A',True)
            self.wrapped(d,(1358,852),alert['text'],501,13,max_lines=3)
            guidance=GUIDELINE
            self.wrapped(d,(1358,912),guidance,501,11,MUTED,max_lines=5)
            for i,name in enumerate(alert.get('evidence_frame_files',[])[:3]):
                path=self.run_dir/name if self.run_dir else None
                if path and path.is_file():
                    key=str(path)
                    if key not in self.evidence_cache:
                        with Image.open(path) as raw:
                            thumb=raw.convert('RGB');thumb.thumbnail((153,32));self.evidence_cache[key]=thumb.copy()
                        if len(self.evidence_cache)>48:self.evidence_cache.pop(next(iter(self.evidence_cache)))
                    thumb=self.evidence_cache[key];image.paste(thumb,(1358+i*167,980))
                    second=alert.get('evidence_times',[])[i]
                    self.text(d,(1358+i*167,1016),f'{second:.1f}s',11,TEXT)
        elif not live:
            suppressed=safety.get('suppressed_triggers',[])
            self.text(d,(1358,830),'SAFETY SUMMARY',15,'#FFD06A',True)
            if suppressed:
                self.text(d,(1358,853),f'{len(suppressed)} suppressed triggers (time / level)',12,MUTED)
                columns=3;rows=max(1,math.ceil(len(suppressed)/columns));line_height=min(18,150/max(1,rows))
                for index,item in enumerate(suppressed):
                    x=1358+(index//rows)*167;y=879+(index%rows)*line_height
                    self.text(d,(x,y),f'{int(item["t_video"])//60:02d}:{int(item["t_video"])%60:02d} {item["level"]}',max(9,min(12,int(line_height)-2)),MUTED)
            else:
                self.wrapped(d,(1358,864),'No suppressed triggers. Each prompt is a teaching aid, not clearance.',501,15,MUTED,max_lines=3)
        else:
            self.wrapped(d,(1358,856),'Model evidence supports review. Surgeon judgment remains essential.',501,18,MUTED,max_lines=3)
        phase=row.get('phase') or {}
        self.text(d,(28,851),'PHASE (ESTIMATED)',17,MUTED,True)
        self.text(d,(28,879),phase.get('name','Not applicable'),27,TEXT,True)
        self.wrapped(d,(28,922),(row.get('next_step') or {}).get('text',''),1260,21,MUTED,max_lines=2)
        span=max(float(duration or 0),t,1)
        d.rounded_rectangle((28,1000,1304,1013),radius=6,fill='#223044')
        for index,(start,class_id,tool) in enumerate(self.history):
            end=self.history[index+1][0] if index+1<len(self.history) else t
            if class_id is not None and end>start:
                d.rectangle((28+1276*start/span,1000,28+1276*end/span,1013),fill=COLORS.get(tool,'#8094AE'))
        play=min(1304,28+1276*t/span);d.line((play,994,play,1020),fill=TEXT,width=3)
        self.text(d,(28,1034),'Past frames only',16,MUTED)
        self.base=cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2BGR)

    def alert_banner(self,result,t):
        """One large line; longer messages scroll within a clipped six-second banner."""
        if not self.last_alert or not 0<=t-self.last_alert[0]<6:return result
        alert=self.last_alert[1]
        color={'ANTICIPATORY':'#5A411B','CRITICAL':'#732E34','SEQUENCE':'#732E34','OK':'#205A4E'}[alert['level']]
        text=(alert.get('title') or alert['level'])+'  '+alert['text']+('  '+' / '.join(alert.get('actions',[])) if alert.get('actions') else '');font=self.font(26,True)
        width=round(font.getlength(text))+44
        strip=Image.new('RGB',(max(1872,width),64),color);draw=ImageDraw.Draw(strip)
        draw.text((20,12),text,font=font,fill=TEXT)
        age=t-self.last_alert[0]
        offset=round(max(0,width-1872)*max(0,min(1,(age-.8)/4.4)))
        pixels=cv2.cvtColor(np.asarray(strip.crop((offset,0,offset+1872,64))),cv2.COLOR_RGB2BGR)
        result[94:158,24:1896]=pixels
        return result

    def render(self, frame, row=None, t=None, duration=None):
        row = row or {"t_video": -1}
        t = row["t_video"] if t is None else t
        if row["t_video"] > t + 1e-8:
            raise ValueError("overlay cannot use a future prediction")
        changed = self.update(row)
        v5='safety' in row
        banner_expired = bool((self.last_alert if v5 else self.last_flag) and getattr(self, "banner_active", False)
                              and t-(self.last_alert if v5 else self.last_flag)[0]>=(6 if v5 else 5))
        if self.base is None or changed or banner_expired:
            self.make_base(row, t, duration)
            current=self.last_alert if v5 else self.last_flag
            self.banner_active = bool(current and 0 <= t-current[0] < (6 if v5 else 5))
        result = self.base.copy()
        height, width = frame.shape[:2]
        scale = min(1280/width, 720/height)
        new_w, new_h = round(width*scale), round(height*scale)
        x, y = 24+(1280-new_w)//2, 110+(720-new_h)//2
        result[y:y+new_h, x:x+new_w] = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        for item in (row.get("specialist") or {}).get("boxes", []):
            tool, score = item["instrument"], item["score"]
            a,b,c,e = item["box_xyxy"]
            a,c = [x+round(v*scale) for v in (a,c)]
            b,e = [y+round(v*scale) for v in (b,e)]
            color = COLORS.get(tool, "#FFFFFF")
            rgb = tuple(bytes.fromhex(color[1:]))
            cv2.rectangle(result, (a,b), (c,e), rgb[::-1], 2, cv2.LINE_AA)
            tag = self.tag(tool, None if row.get('display_mode')=='live' else score, color)
            th,tw = tag.shape[:2]
            tx,ty = min(max(x,a),x+new_w-tw), max(y,b-th-3)
            cv2.addWeighted(tag, .92, result[ty:ty+th,tx:tx+tw], .08, 0, result[ty:ty+th,tx:tx+tw])
        # Banner is composited above the video after it is placed.
        if not v5 and self.last_flag and 0 <= t-self.last_flag[0] < 5:
            result[710:813,48:1285] = self.base[710:813,48:1285]
        if v5:result=self.alert_banner(result,t)
        return result

    def tag(self, tool, score, color):
        key = (tool, round(score, 2) if score is not None else None, color)
        if not hasattr(self, "tag_cache"):
            self.tag_cache = {}
        if key not in self.tag_cache:
            label = TOOLS.get(tool,'Specimen bag' if tool=='specimen_bag' else tool)+(f' {score:.2f}' if score is not None else '')
            font = self.font(21, True)
            w = round(font.getlength(label)) + 22
            image = Image.new("RGB", (w, 36), BG)
            d = ImageDraw.Draw(image)
            d.rounded_rectangle((0,0,w-1,35),radius=8,fill=color)
            d.text((11,3),label,font=font,fill=BG)
            if len(self.tag_cache)>400:
                self.tag_cache.clear()
            self.tag_cache[key] = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)
        return self.tag_cache[key]


def render_run(run, out):
    cv2.setNumThreads(2)
    directory = Path(run)
    if not directory.is_dir():
        directory = ROOT / "runs" / run
    rows = read_records(directory)
    times = [row["t_video"] for row in rows]
    video = source_video(directory)
    if video is None:
        raise FileNotFoundError("run source video unavailable")
    output = Path(out)
    if output.exists():
        raise FileExistsError(output)
    cap = cv2.VideoCapture(str(video))
    fps, count = cap.get(cv2.CAP_PROP_FPS), int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    output.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = ROOT / "data/tools/ffmpeg.exe"
    encoder_log = output.with_suffix(".encoder.txt").open("x", encoding="utf-8")
    process = None
    if ffmpeg.is_file():
        # Existing local Windows Media Foundation encoder, verified by task4_h264_probe.mp4.
        process = subprocess.Popen([str(ffmpeg),"-hide_banner","-loglevel","warning","-f","rawvideo",
                                    "-pix_fmt","bgr24","-s","1920x1080","-r",str(fps),"-i","pipe:0",
                                    "-an","-c:v","h264_mf","-b:v","8M","-pix_fmt","yuv420p",
                                    "-movflags","+faststart","-n",str(output)],stdin=subprocess.PIPE,
                                   stdout=subprocess.DEVNULL,stderr=encoder_log)
        writer = None
        codec = "h264_mf"
    else:
        writer = cv2.VideoWriter(str(output), cv2.VideoWriter_fourcc(*"mp4v"), fps, (1920,1080))
        if not writer.isOpened():
            raise OSError("OpenCV mp4v writer could not open")
        codec = "mp4v"
    renderer, consumed, written = OverlayRenderer(run_dir=directory), -1, 0
    started = time.monotonic()
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            t = written/fps
            index = past_row_index(times,t)
            # Feed ALL newly arrived records, including those between adjacent source frames.
            for new_index in range(consumed+1,index+1):
                renderer.update(rows[new_index])
            if index != consumed:
                renderer.base = None
            consumed = index
            pixels = renderer.render(frame, rows[index] if index>=0 else None,t,count/fps)
            if process:
                process.stdin.write(pixels.tobytes())
            else:
                writer.write(pixels)
            written += 1
            if written % 1000 == 0:
                print(f"{directory.name}: {written}/{count} frames, {time.monotonic()-started:.1f}s",flush=True)
    finally:
        cap.release()
        if process:
            process.stdin.close()
            code = process.wait(timeout=60)
            if code:
                raise RuntimeError(f"H264 encoder failed with exit {code}; see encoder log")
        else:
            writer.release()
        encoder_log.close()
    if written != count:
        raise ValueError(f"incomplete source decode: {written}/{count}")
    result = {"frames": written,"fps":fps,"duration_sec":written/fps,"resolution":[1920,1080],
              "codec":codec,"elapsed_sec":time.monotonic()-started,"future_predictions_used":False,
              "video":str(video.resolve()),"output":str(output.resolve())}
    output.with_suffix(".render.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2),flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",required=True)
    parser.add_argument("--out",required=True)
    args=parser.parse_args()
    render_run(args.run,args.out)
