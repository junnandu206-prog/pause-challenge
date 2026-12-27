"""Render the included scenes offline. No private paths, credentials or network calls."""
from pathlib import Path
import sys, subprocess, argparse, shutil, json, tempfile, wave, random
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parent.parent
def read_json(p):return Path(p).read_text(encoding="utf-8-sig")
def load_json(p):return json.loads(read_json(p))
def put_json(p,body):Path(p).write_text(json.dumps(body,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def validate_cfg(c):
    if type(c) is not dict or c.get("theme") not in ("fish","star","class"):
        raise ValueError('theme 必须与已经绘制的场景匹配（fish、star 或 class）。新题请先绘制专属场景。')
    def line(s,limit):
        if not isinstance(s,str) or not s.strip() or len(s)>limit or not s.isprintable():
            raise ValueError(f'文字应为可见的单行文本，至多 {limit} 字，实际 {s!r}')
    line(c.get('title'),7);line(c.get('rule'),17)
    def three(a,n):
        if not isinstance(a,list)or len(a)!=3:raise ValueError('每轮与状态词均需三段，按提前、命中、错过排列。')
        for v in a:line(v,n)
    three(c.get('feedback'),5)
    if type(c.get('rounds')) is not list or len(c['rounds'])!=5:raise ValueError('这套双结局画面需要五轮内容。')
    for r in c['rounds']:three(r,10)
    return c
def make_plan(seconds=8,fps=30,level='normal'):
    if not 8<=seconds<=20:raise ValueError('整片时长应为 8 到 20 秒。')
    if fps not in (30,60):raise ValueError('帧率选 30 或 60。')
    total=round(seconds*fps)
    sizes={'easy':[13,12,11,10,9],'normal':[10,9,8,7,6],'hard':[7,6,5,4,3]}[level]
    shots=[]
    for r,frac in enumerate([.554,.504,.602,.469,.586]):
        start=round(r*total/5);end=round((r+1)*total/5)
        count=round(sizes[r]*fps/30)
        hit=round(start+(end-1-start)*frac-(count-1)/2)
        shots.append(dict(start=start,hit=hit,last=hit+count-1,end=end,i=0,j=r))
    return dict(fps=fps,frames=total,intro=0,outro=total,eggs=[],shots=shots)

def state(plan,n):
    if not 0<=n<plan['frames']:raise IndexError(n)
    s=next(s for s in plan['shots'] if s['start']<=n<s['end'])
    r=s['j'];fps=plan['fps'];a,b=s['hit'],s['last']
    if n<a:kind,score,p='early',n-a,(n-s['start'])/(a-s['start'])
    elif n<=b:kind,score,p='win',0,(n-a)/max(1,b-a)
    else:kind,score,p='late',n-b,(n-b)/(s['end']-b-1)
    ms=(abs(score)*2000+fps)//(2*fps)
    return SimpleNamespace(n=n,shot=s,p=p,score=score,ms=ms,t=n/fps,kind=kind,r=r,final=r==4,
                           code=None if kind=='early' else 2*r+(1 if kind=='win' else 2))
class Movie:
    def __init__(self,cfg,plan,ff='',draw_stage=None):
        import display as ui
        import pause_clock
        pause_clock.validate_plan(plan)
        self.fp=ui.font_path(ff)
        self.cfg=validate_cfg(cfg);self.plan=plan;self.ui=ui
        self.bg=ui.skybox(self.fp,cfg)
        if draw_stage is None:
            if cfg['theme']=='fish':from fish_shop import stage as draw_stage
            elif cfg['theme']=='star':from star_catcher import stage as draw_stage
            else:from study_room import stage as draw_stage
        self.draw_stage=draw_stage
    def draw(self,n):
        ui=self.ui
        s=state(self.plan,n)
        g=s.shot
        pos=ui.layout(n,g['start'],g['hit'],g['last'],g['end'])
        win=pos[1]<=pos[0]<=pos[2]
        if win!=(s.kind=='win'):raise AssertionError('指针与绿区时间不同步')
        actor=self.draw_stage(s)
        if actor.size!=ui.VIEW:raise ValueError('舞台尺寸错误')
        if actor.mode!='RGB':raise ValueError('请将场景画在不透明的 RGB 画布上。')
        im=self.bg.copy()
        im.paste(actor.resize((1080,856),ui.NEAR),(ui.FRONT_X,ui.FRONT_Y))
        ui.hud(im,self.fp,s,self.cfg,pos)
        seen={'frame':n,'i':0,'j':s.r,'phase':s.kind,'score':s.score,'ms':s.ms,
              'signed_ms':-s.ms if s.score<0 else s.ms,'win':win,'egg':None,
              'needle':pos[0],'green_left':pos[1],'green_right':pos[2],'ending':s.code,
              'caption':self.cfg['rounds'][s.r][['early','win','late'].index(s.kind)]}
        return im,seen

def require_tools(font_name='',silent=False):
    try:
        import PIL
        from PIL import Image
        if not hasattr(Image,'Resampling'):raise ImportError()
    except ImportError:raise OSError('需要 Pillow 9.2 或更新版本。参见 references/arcade.md。')
    for name in ('ffmpeg','ffprobe'):
        if not shutil.which(name):raise OSError('没有找到 '+name+'，请安装带 libx264、AAC 的 FFmpeg。')
    enc=subprocess.check_output(['ffmpeg','-v','error','-encoders'],text=True,errors='replace')
    if 'libx264 ' not in enc or (not silent and ' aac ' not in enc):
        raise OSError('需要带有 libx264 和 AAC 编码器的 FFmpeg')
    import display
    return display.font_path(font_name)

def build_audio(filename,theme,plan):
    """Mix the provided instrumental bed with frame-locked tactile Foley (local only)."""
    from array import array
    from math import sin,cos,tau,exp,pi
    sr=48000
    nr=round(plan['frames']*sr/plan['fps'])
    secs=nr/sr
    score=ROOT/'assets'/(theme+'.m4a')
    if not score.is_file():raise FileNotFoundError('配乐文件缺失。请完整解压或指定 --silent。')
    # Keep five bars aligned with five rounds across alternate speeds. No pitch warping.
    rate=8.0/secs
    chain=('atempo=0.5,atempo=%.9f'%(rate*2) if rate<.5 else 'atempo=%.9f'%rate)
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(score),'-af',chain,
                                 '-ar',str(sr),'-ac','1','-f','s16le','pipe:1'])
    base=array('h');base.frombytes(raw)
    if sys.byteorder!='little':base.byteswap()
    bed=array('f',[0.0])*nr
    peak=max(max(base,default=1),-min(base,default=-1),1)
    for n in range(min(nr,len(base))):
        bed[n]=.45*(base[n]/peak)*min(1,n/220,(min(nr,len(base))-n)/1300)
    rng=random.Random(96)
    # Short UI wood taps, a sliding door / flight sound and a soft bubbly pop.
    def fx(when,flavor,amp=1.,k=0):
        n0=round(when*sr)
        length={'latch':.043,'swipe':.138,'pop':.12,'flash':.09,'spring':.15,'dust':.095}[flavor]
        cnt=round(length*sr)
        low=prev=ang=0.
        for n in range(cnt):
            if n+n0<0 or n+n0>=nr:continue
            q=n/cnt;tt=n/sr
            noise=rng.uniform(-1.,1.)
            low+=.13*(noise-low)
            out=0.
            if flavor=='swipe':
                out=low*(sin(pi*q)**2)*.38+noise*.03*sin(pi*q)
            if flavor=='latch':
                out=(.2*sin(2*pi*tt*(550+110*k))+.14*sin(2*pi*tt*1445)+noise*.16)*exp(-q*7)
            if flavor=='flash':
                out=((noise*.18+low*.27)*(exp(-q*18)+.85*exp(-abs(q-.41)*26))+.16*exp(-abs(q-.45)*21)*sin(tt*4410))
            if flavor=='pop':
                ang+=tau*(355+q*(950+120*k))/sr
                out=(sin(ang)+.35*sin(ang*2))*.31*exp(-q*4)
            if flavor=='spring':
                ang+=tau*(175+235*(1-q)**2+89*cos(q*12))/sr
                out=(sin(ang)+.22*sin(ang*2))*.2*exp(-q*3)+noise*.04*exp(-q*8)
            if flavor=='dust':
                out=low*.7*exp(-q*6)
            bed[n0+n]+=out*amp*min(1,n/55,(cnt-n)/150)
    for s in plan['shots']:
        fr=plan['fps'];h=s['hit']/fr;stop=(s['last']+1)/fr;start=s['start']/fr
        fx(start+.012,'latch',.62,s['j']%3)
        fx(h-.14,'swipe',.95 if theme=='class'else .88)
        fx(h,'pop',.7 if theme=='class'else .94,s['j']%3)
        if theme=='class':fx(h-.033,'dust',1.18)
        fx(h+.004,'flash',.78)
        fx(stop,'spring' if theme!='star'else 'dust',.88)
    amp=min(1.24,.85/max(.001,max(bed),-min(bed)))
    pcm=array('h',(round(v*amp*32767) for v in bed))
    if sys.byteorder!='little':pcm.byteswap()
    with wave.open(str(filename),'wb')as dst:
        dst.setnchannels(1);dst.setframerate(sr);dst.setsampwidth(2);dst.writeframes(pcm.tobytes())

def write_movie(movie,dest,silent=False,proof=True):
    from PIL import Image
    import pause_clock
    plan=movie.plan;theme=movie.cfg['theme']
    dest.mkdir(parents=True,exist_ok=False)
    # Write to a private temporary name. Publish only after the validations pass.
    put_json(dest/'clock.json',plan);put_json(dest/'story.json',movie.cfg)
    final=dest/(theme+'.mp4')
    clock=dest/'actual.json';record=[]
    with tempfile.TemporaryDirectory(prefix='.studio-',dir=dest)as work:
        root=Path(work);snd=root/'mix.wav';clip=root/final.name
        args=['ffmpeg','-v','error','-nostdin','-n','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x1920','-framerate',str(plan['fps']),'-i','pipe:0']
        if not silent:
            build_audio(snd,theme,plan)
            args+=['-i',str(snd),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','128k','-ar','48000']
        args+=['-an']if silent else []
        args+=['-c:v','libx264','-preset','veryfast','-threads','4','-crf','15','-g',str(plan['fps']),
               '-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv',
               '-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
               '-movflags','+faststart',str(clip)]
        proc=subprocess.Popen(args,stdin=subprocess.PIPE)
        try:
            for n in range(plan['frames']):
                img,row=movie.draw(n);record.append(row)
                proc.stdin.write(img.tobytes())
                if n in (0,plan['shots'][0]['hit']):img.save(dest/('opening.png' if not n else 'hit.png'))
                if (n+1)%plan['fps']==0:print('render',n+1,'/',plan['frames'],flush=True)
            proc.stdin.close()
            if proc.wait()!=0:raise RuntimeError('FFmpeg 导出失败，请查看上方错误。')
        finally:
            if proc.poll()is None:proc.kill();proc.wait()
        put_json(clock,record)
        pause_clock.check_observed(plan,clock)
        pause_clock.check_media(plan,clip,'ffprobe')
        pause_clock.write_csv(plan,dest/'checked.csv')
        import verify_arcade
        report=verify_arcade.verify(clip,plan,record,not silent)
        put_json(dest/'verified.json',report)
        clip.replace(final)
    if proof:
        subprocess.run([sys.executable,'-B',str(ROOT/'scripts'/'pause_proof.py'),
                       str(dest/'clock.json'),str(final),str(dest/'proof.html'),'--width','324'],check=True)
    print('完成',final)
    return final

def main(cli=None,*,draw_stage=None,story=None):
    p=argparse.ArgumentParser(description='一条命令生成本地暂停挑战。未指定副本名时写入新的编号目录。')
    p.add_argument('--theme',choices=['fish','star','class'])
    p.add_argument('--config',type=Path,help='自定义文字 JSON，默认由其中的 theme 选择配套场景')
    p.add_argument('--font',type=Path)
    p.add_argument('--fps',type=int,default=30,choices=[30,60])
    p.add_argument('--seconds',type=int,default=8,choices=range(8,21))
    p.add_argument('--level',default='normal',choices=['easy','normal','hard'])
    p.add_argument('--out',type=Path)
    p.add_argument('--silent',action='store_true',help='明确需要无声视频时使用')
    p.add_argument('--check',action='store_true',help='仅检查依赖、字体和配置')
    p.add_argument('--sketch',action='store_true',help='仅生成 5 轮早中晚对照图')
    p.add_argument('--no-proof',action='store_true',help='略过 HTML 抽帧页，仍检查导出帧')
    args=p.parse_args(cli)
    if (draw_stage is None)!=(story is None):
        raise ValueError('自绘主题请同时提供 stage 与故事资料。')
    if story is not None and args.theme:
        raise ValueError('自绘模式不使用 --theme。')
    cfg=validate_cfg(load_json(args.config) if args.config else story if story is not None
                     else load_json(ROOT/'assets'/((args.theme or 'fish')+'.json')))
    if args.theme and args.theme!=cfg['theme']:raise ValueError('配置的 theme 和参数不相符。')
    fp=require_tools(str(args.font)if args.font else '',args.silent or args.sketch)
    plan=make_plan(args.seconds,args.fps,args.level)
    movie=Movie(cfg,plan,fp,draw_stage)
    print('字体',Path(fp).name,'·',cfg['title'],flush=True)
    if args.check:
        for i in ('fish','star','class'):
            if not args.silent and not (ROOT/'assets'/(i+'.m4a')).is_file():raise ValueError('配乐文件缺失。')
        movie.draw(0);print('环境检查通过');return
    dest=args.out
    if not dest:
        for i in range(1,10000):
            dest=Path.cwd()/('pause-'+cfg['theme']+'-%03d'%i)
            if not dest.exists():break
    if dest.exists():raise FileExistsError('输出路径已经存在，请改用新文件夹。')
    if args.sketch:
        from PIL import Image
        grid=Image.new('RGB',(3*274,5*484),'#181028')
        for i,s in enumerate(plan['shots']):
            for j,n in enumerate([(s['start']+s['hit'])//2,(s['hit']+s['last'])//2,(s['last']+s['end'])//2]):
                frame,_=movie.draw(n)
                grid.paste(frame.resize((270,480),Image.Resampling.LANCZOS),(j*274,i*484))
        dest.mkdir(parents=True,exist_ok=False);grid.save(dest/'sketch.png');print(dest/'sketch.png')
    else:write_movie(movie,dest,args.silent,not args.no_proof)
if __name__=='__main__':
    try:
        if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8',errors='replace')
        main()
    except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError,ImportError)as e:
        sys.exit('暂停挑战未完成。'+str(e))
