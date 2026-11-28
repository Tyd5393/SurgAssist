"""Local media writer: existing FFmpeg H264 when available, OpenCV fallback."""
from pathlib import Path
import shutil
import subprocess
import cv2
from PIL import Image,ImageDraw,ImageFont
import numpy as np

ROOT=Path(__file__).resolve().parents[1]

class VideoWriter:
    def __init__(self,path,size=(1920,1080),fps=25):
        self.path=Path(path);self.size=tuple(size);self.frames=0
        if self.path.exists():raise FileExistsError(self.path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        candidates=[ROOT/'data/tools/ffmpeg.exe',ROOT/'third_party/rdv_runtime/video_tools/ffmpeg.exe']
        ffmpeg=next((str(p) for p in candidates if p.is_file()),shutil.which('ffmpeg'))
        self.process=None;self.writer=None;self.log=None
        if ffmpeg:
            log_path=self.path.with_suffix('.encoder.txt') if self.path.resolve().is_relative_to(ROOT) else ROOT/'results/media_encoders'/(self.path.stem+'.encoder.txt')
            log_path.parent.mkdir(parents=True,exist_ok=True)
            self.log=log_path.open('x',encoding='utf-8')
            self.process=subprocess.Popen([ffmpeg,'-hide_banner','-loglevel','warning','-f','rawvideo','-pix_fmt','bgr24',
                '-s',f'{size[0]}x{size[1]}','-r',str(fps),'-i','pipe:0','-an','-c:v','h264_mf','-b:v','8M',
                '-pix_fmt','yuv420p','-movflags','+faststart','-n',str(self.path)],stdin=subprocess.PIPE,stderr=self.log,stdout=subprocess.DEVNULL)
            self.codec='h264_mf'
        else:
            self.writer=cv2.VideoWriter(str(self.path),cv2.VideoWriter_fourcc(*'mp4v'),fps,self.size)
            if not self.writer.isOpened():raise OSError('OpenCV video writer failed')
            self.codec='mp4v'
    def write(self,frame):
        if frame.shape[:2]!=(self.size[1],self.size[0]):raise ValueError('Unexpected media frame size')
        if self.process:self.process.stdin.write(frame.tobytes())
        else:self.writer.write(frame)
        self.frames+=1
    def close(self):
        if self.process:
            self.process.stdin.close();code=self.process.wait(timeout=60);self.log.close()
            if code:raise RuntimeError(f'Encoder failed with{code}: {self.path}')
        else:self.writer.release()
    def __enter__(self):return self
    def __exit__(self,*args):self.close()

def title_card(title,subtitle='',size=(1920,1080)):
    image=Image.new('RGB',size,'#101927');draw=ImageDraw.Draw(image)
    font_path=Path('C:/Windows/Fonts/segoeuib.ttf')
    large=max(20,round(size[0]/30));small=max(14,round(size[0]/54))
    font=ImageFont.truetype(str(font_path),large) if font_path.exists() else ImageFont.load_default(size=large)
    words=title.split();lines=[];line=''
    for word in words:
        new=(line+' '+word).strip()
        if line and draw.textlength(new,font=font)>size[0]*.84:lines.append(line);line=word
        else:line=new
    if line:lines.append(line)
    top=size[1]*.43-len(lines)*(large+12)/2
    for index,text in enumerate(lines):
        draw.text(((size[0]-draw.textlength(text,font=font))/2,top+index*(large+12)),text,font=font,fill='#F2F6FC')
    font=ImageFont.truetype(str(font_path),small) if font_path.exists() else ImageFont.load_default(size=small)
    if subtitle:draw.text(((size[0]-draw.textlength(subtitle,font=font))/2,size[1]*.7),subtitle,font=font,fill='#9FB3CB')
    return cv2.cvtColor(np.asarray(image),cv2.COLOR_RGB2BGR)
