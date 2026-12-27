"""Decode the exported MP4. Check positions and visible badge colors, not just a JSON plan."""
import json,subprocess,sys,math
from pathlib import Path
from PIL import Image
from display import BAR_L,BAR_R,BAR_Y

def check(ok,reason):
    if not ok:raise ValueError(reason)

def scan(band,s,record):
    # 1080-wide stripe from y=1248 to y=1423. The design scales are intentionally fixed.
    f=record['frame']
    def avg(x,y,w=3,h=3):
        return band.crop((x,y-1248,x+w,y-1248+h)).resize((1,1),Image.Resampling.BOX).getpixel((0,0))
    def green(c):
        r,g,b=c
        return g>136 and g>r+45 and g>b+12
    y=BAR_Y-1248
    pix=band.load()
    whites=[x for x in range(BAR_L-8,BAR_R+9) if min(pix[x,y])>203]
    # Chroma subsampling can turn a single pixel on the edge of green into near white.
    runs=[]
    for x in whites:
        if not runs or runs[-1][-1]+1!=x:runs.append([])
        runs[-1].append(x)
    bars=[g for g in runs if len(g)>=5]
    check(len(bars)==1,'第 %d 帧有 %d 根白针'%(f,len(bars)))
    whites=bars[0]
    center=(min(whites)+max(whites))*.5
    expected=BAR_L+(BAR_R-BAR_L)*(f-s['start'])/(s['end']-1-s['start'])
    check(abs(center-expected)<=2.0 and 5<=len(whites)<=14,'第 %d 帧白针位置异常'%f)
    rate=(BAR_R-BAR_L)/(s['end']-s['start']-1)
    edge0=BAR_L+(s['hit']-.5-s['start'])*rate
    edge1=BAR_L+(s['last']+.5-s['start'])*rate
    check((edge0<=center<=edge1)==record['win'],'第 %d 帧指针在绿区的状态不符'%f)
    # Look on either side of the occluding needle. Validate the actual decoded limits.
    samples=[x for x in range(BAR_L,BAR_R+1,3)if abs(x-center)>14 and abs(x-edge0)>5 and abs(x-edge1)>5]
    for x in samples:
        check(green(pix[x,y])==(edge0<x<edge1),'绿区色带异常，帧 %d，横坐标 %d'%(f,x))
    a,b,c=avg(105,1261,6,10)
    status='win'if b>a+35 else 'early'if a>175 and b>164 else 'late'
    check(status==record['phase'],'第 %d 帧状态牌与结果不符'%f)
    return abs(center-expected)
def readall(stream,count):
    buf=bytearray()
    while len(buf)<count:
        chunk=stream.read(count-len(buf))
        if not chunk:raise ValueError('解码流提前结束')
        buf.extend(chunk)
    return bytes(buf)
def verify(path,plan,records,audible):
    import pause_clock
    check(len(records)==plan['frames'],'记录数量错误')
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
    video=next(x for x in stream if x['codec_type']=='video')
    check(video['width']==1080 and video['height']==1920 and video['codec_name']=='h264','成片规格不符')
    aud=[x for x in stream if x['codec_type']=='audio']
    check(bool(aud)==audible,'声音轨道缺失或静音版含音轨')
    if aud:
        check(aud[0]['codec_name']=='aac' and abs(float(aud[0]['duration'])-plan['frames']/plan['fps'])<.035,'音轨长度错误')
    proc=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-i',str(path),'-map','0:v:0','-vf',
      'crop=1080:176:0:1248,scale=in_color_matrix=bt709:in_range=tv','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE)
    errors=[];success=0;codes=set()
    try:
        for i,(row,ex) in enumerate(zip(records,pause_clock.frame_rows(plan))):
            check(all(row[k]==ex[k]for k in pause_clock.FIELDS),'第 %d 帧时钟不符'%i)
            raw=readall(proc.stdout,1080*176*3)
            band=Image.frombytes('RGB',(1080,176),raw)
            errors.append(scan(band,plan['shots'][row['j']],row))
            success+=int(row['win'])
            if row.get('ending')is not None:codes.add(row['ending'])
        check(not proc.stdout.read(1),'实际视频有多余帧')
        check(proc.wait()==0,'FFmpeg 解码失败')
    finally:
        if proc.poll()is None:proc.kill();proc.wait()
    check(codes==set(range(1,11)),'十个结局没有全部出现')
    return dict(frames=len(errors),successful_frames=success,ending_ids=sorted(codes),
        max_pointer_error_px=round(max(errors),3),badge_checks=len(errors),audio=audible,
        note='解码检查仅核对指针、绿区、状态牌颜色与画幅。中文、动作和遮挡另看 proof.html。')
if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('用法 python scripts/verify_arcade.py path/to/fish.mp4')
    v=Path(sys.argv[1]);load=lambda n:json.loads((v.parent/n).read_text(encoding='utf-8-sig'))
    aud=subprocess.check_output(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',str(v)])
    print(verify(v,load('clock.json'),load('actual.json'),bool(aud.strip())))
