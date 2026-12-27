"""Readable 1080x1920 arcade chrome, a single clock for every on-screen cue."""
from pixel import *
from pathlib import Path
from PIL import ImageFont, ImageOps, ImageChops
import os, sys
from types import SimpleNamespace

NAVY='#11132f'
GOLD='#ffda79'
CREAM='#fff5d7'
GREEN='#5ef8b3'
CORAL='#ff8f80'
W=1080;H=1920
BAR_L,BAR_R,BAR_Y=114,940,1388
FRONT_X,FRONT_Y=0,80*4
VIEW=(270,214)
def font_path(custom=''):
    paths=[]
    if custom:paths=[custom]
    elif os.getenv('PAUSE_FONT'):paths=[os.environ['PAUSE_FONT']]
    else:
        wd=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
        paths=[wd/t for t in ['Noto Sans SC Bold (TrueType).otf','msyhbd.ttc','NotoSansSC-VF.ttf','simhei.ttf','msyh.ttc']]
        paths+=[Path('/System/Library/Fonts/PingFang.ttc'),Path('/System/Library/Fonts/STHeiti Medium.ttc'),
                Path('/Library/Fonts/Arial Unicode.ttf'),Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'),
                Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'),Path('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc')]
        if sys.platform!='win32':
            import subprocess
            try:
                paths.append(subprocess.check_output(['fc-match','-f','%{file}',':lang=zh-cn:weight=bold'],text=True,stderr=subprocess.DEVNULL,timeout=4).strip())
            except (OSError,subprocess.SubprocessError): pass
    for fp in paths:
        if not Path(fp).is_file():continue
        try:
            f=ImageFont.truetype(str(fp),48)
            masks={bytes(f.getmask(c))for c in '暂停猫星绿'}
            if len(masks)==5:return str(fp)
        except (OSError,ValueError):continue
    raise OSError('找不到能显示中文的字体。用 --font 指定中文粗体的 TTF、OTF 或 TTC 文件。')
@lru_cache(maxsize=48)
def font(fp,size):
    idx=2 if 'notosanscjk' in Path(fp).name.lower() and fp.lower().endswith('ttc') else 0
    try:f=ImageFont.truetype(fp,size,index=idx)
    except OSError:f=ImageFont.truetype(fp,size)
    try:
        axes=f.get_variation_axes()
        values=[a['default'] for a in axes]
        for k,a in enumerate(axes):
            if a['maximum']>=700 and a['minimum']<=300:values[k]=min(850,a['maximum'])
        f.set_variation_by_axes(values)
    except (AttributeError,ValueError,OSError):pass
    return f

@lru_cache(maxsize=512)
def letters(fp,s,size,fill,edge,sw,fatten):
    f=font(fp,size)
    l,t,r,b=f.getbbox(s);border=sw+fatten+3
    img=sprite(r-l+border*2,b-t+border*2)
    d=ImageDraw.Draw(img)
    if sw:d.text((border-l,border-t),s,font=f,fill=edge,stroke_width=border-3,stroke_fill=edge)
    d.text((border-l,border-t),s,font=f,fill=fill,stroke_width=fatten,stroke_fill=fill)
    return img.crop(img.getbbox())
def text(im,fp,s,cx,cy,size,color,limit,edge=INK,sw=0,bold=1,align='center'):
    while True:
        tx=letters(fp,s,size,color,edge,sw,bold)
        if tx.width<=limit or size<=19:break
        size-=2
    x=R(cx-tx.width/2)if align=='center' else R(cx-tx.width)if align=='right'else R(cx)
    y=R(cy-tx.height/2)
    if x<0 or x+tx.width>im.width or y<0 or y+tx.height>im.height:raise ValueError('文字超出画布 '+s)
    im.paste(tx,(x,y),tx)
    return [x,y,x+tx.width,y+tx.height]

def wordmark(im,fp,title,theme):
    # Individual chunky letters with separate faces, warm highlights and solid extrusion.
    height=R(min(156,805/(len(title)-.22)))
    glyphs=[]
    for idx,ch in enumerate(title):
        m=letters(fp,ch,height,'white',INK,0,R(height*.026)).getchannel('A')
        m=m.rotate([-6,3,-3,4,-6,2,4][idx%7],resample=Image.Resampling.BICUBIC,expand=1)
        m=m.crop(m.getbbox())
        margin=27
        base=Image.new('L',(m.width+2*margin,m.height+2*margin+14))
        base.paste(m,(margin,margin))
        border=base.filter(ImageFilter.MaxFilter(19))
        narrow=base.filter(ImageFilter.MaxFilter(9))
        sheen=ImageChops.subtract(base,ImageChops.offset(base,0,5))
        edge=ImageChops.subtract(base,ImageChops.offset(base,0,-4))
        out=sprite(*base.size)
        def plate(col,mask,y=0):
            layer=Image.new('RGBA',out.size,col)
            if isinstance(col,str):layer.putalpha(mask)
            out.alpha_composite(layer,(0,y))
        plate('#0a0d29',border,20);plate('#110f29',border,11);plate('#1a1132',border)
        plate('#8c352a' if theme=='fish'else '#602c86',narrow,11)
        plate('#d7512b' if theme=='fish'else '#b04690',narrow,7)
        plate('#60223b',narrow)
        top=R(.16*m.height)+margin;mid=R(.68*m.height)+margin
        cols=['#fffcd7','#ffde72','#ff962e']if theme=='fish'else ['#fffbd9','#ffe87d','#ff9b56']
        if ch in '！!':cols=['#fff1a9','#ffac48','#ff633f']
        face=grad(*base.size,[(0,cols[0]),(top,cols[0]),(mid,cols[1]),(margin+m.height,cols[2]),(base.height-1,cols[2])]).convert('RGBA')
        face.putalpha(base);out.alpha_composite(face)
        plate('#fffde6',sheen);plate('#eb672c',edge)
        glyphs.append((out,m.width,m.height))
    gap=7
    full=sum(mw for _,mw,_ in glyphs)+gap*(len(glyphs)-1)
    x=R((W-full)/2)
    for i,(glyph,mw,mh) in enumerate(glyphs):
        y=R(115-mh/2+8*cos((i+.3)*2*pi/len(glyphs)))
        im.paste(glyph,(x-margin,y-margin),glyph);x+=mw+gap
def skybox(fp,cfg):
    theme=cfg['theme']
    stops=([(0,'#100e2e'),(79,'#47204a'),(270,'#71283e'),(337,'#442037'),(420,'#231733'),(479,'#100f27')]if theme=='fish'
           else[(0,'#091436'),(79,'#192f6a'),(280,'#414780'),(355,'#342764'),(412,'#231d4e'),(479,'#111533')])
    if theme=='class':stops=[(0,'#102045'),(79,'#334176'),(284,'#28536d'),(334,'#20435e'),(413,'#17264a'),(479,'#10162d')]
    bg=grad(270,480,stops);p=Pen(bg)
    rng=random.Random(7)
    for k in range(158):
        x=rng.randrange(270);y=rng.randrange(480)
        if y<78 or y>294:p.dot(x,y,rng.choice(('#9a4e6b','#74548e','#e4a976','#815490')))
    shade(bg,130,34,100,'#d46b4f'if theme=='fish'else '#978deb',.22)
    for i,(x,y,s)in enumerate([(18,47,4),(36,12,2),(228,10,3),(248,42,5),(10,15,1),(260,65,2),(32,442,3),(247,433,2),(208,455,2),(19,417,2)]):
        p.star(x,y,s,'#ffb759'if i%2==0 else '#92deff',WHITE)
    for y in [78,294]:
        p.rect(0,y-1,270,4,INK)
        p.rect(0,y,270,2,'#d47344' if theme=='fish'else '#4d81c6')
        p.rect(0,y,270,1,'#ffdc83'if theme=='fish'else '#acf4ff')
    bg=bg.resize((W,H),NEAR)
    wordmark(bg,fp,cfg['title'],theme)
    text(bg,fp,cfg['rule'],528,258,65,'#fff9ed',940,'#15132a',7,0)
    # Base panel is fixed. Player controls go over the unused lower margin.
    q=Pen(bg)
    q.round(55,1210,998,1570,42,'#0a1025','#0e1027',9)
    q.round(59,1205,993,1556,36,'#332138'if theme=='fish'else '#2b2560'if theme=='star'else '#234969','#1c1231',6)
    q.round(67,1212,986,1547,32,'#13142e','#ab5960'if theme=='fish'else '#8470c2' if theme=='star'else '#5d9fb9',5)
    q.round(74,1220,978,1537,29,'#13142e','#342443',3)
    q.line([(103,1221),(228,1221)],'#f8b87c'if theme=='fish'else '#ceb9ff',4)
    q.line([(316,1246),(316,1326)],'#39314f',4)
    q.line([(319,1246),(319,1326)],'#080e21',2)
    text(bg,fp,'共 10 种结局，你停在几号？',524,1674,52,CREAM,837,'#181127',5,1)
    return bg

def layout(n,start,hit,last,end):
    # pointer tip is centered on the frame. Green edges fall halfway between adjacent centers.
    def cx(v):return R(BAR_L+(BAR_R-BAR_L)*(v-start)/(end-1-start))
    return cx(n),cx(hit-.5),cx(last+.5)
def hud(im,fp,st,cfg,bb):
    q=Pen(im); j=st.r
    early=st.kind=='early';win=st.kind=='win'
    tone=GOLD if early else GREEN if win else CORAL
    txt=cfg['rounds'][j][{'early':0,'win':1,'late':2}[st.kind]]
    badge='第 '+str(j+1)+' 轮' if early else str(st.code).zfill(2)+' 号'
    q.round(98,1244,289,1334,16,'#0e091c')
    q.round(98,1240,289,1327,15,tone)
    q.line([(118,1245),(266,1245)],'#fffbd1'if early else '#ffffff',3)
    text(im,fp,badge,194,1282,49,'#17152e',172,sw=0,bold=1)
    text(im,fp,txt,636,1285,60,tone if not early else CREAM,595,sw=0,bold=1)
    nx,g0,g1=bb
    q.round(BAR_L-13,BAR_Y-30,BAR_R+13,BAR_Y+30,12,'#0c0f27')
    q.round(BAR_L-9,BAR_Y-27,BAR_R+9,BAR_Y+27,10,'#ad4456','#ffdc9f',4)
    q.box(g0,BAR_Y-22,g1,BAR_Y+22,'#1ac68d'if not win else '#44e493')
    q.box(g0,BAR_Y-22,g1,BAR_Y-16,'#a1ffb4')
    q.rect(g0,BAR_Y-22,3,45,'#bcffd4');q.rect(g1-2,BAR_Y-22,3,45,'#bcffd4')
    for k in range(1,20):
        x=R(mix(BAR_L,BAR_R,k/20))
        q.line([(x,BAR_Y+22),(x,BAR_Y+(6 if not k%5 else 13))],'#fff5ce',3)
    q.line([(nx-1,BAR_Y-27),(nx-1,BAR_Y+33)],'#111026',19)
    q.line([(nx,BAR_Y-27),(nx,BAR_Y+32)],'#fffffa',9)
    q.poly([(nx-26,BAR_Y-46),(nx+26,BAR_Y-46),(nx,BAR_Y-17)],'#fffefd','#151026',4)
    q.box(nx-5,BAR_Y-28,nx+4,BAR_Y-14,'#ffffff')
    label=cfg['feedback'][{'early':0,'win':1,'late':2}[st.kind]]
    text(im,fp,label,255,1477,54,tone,302,sw=0,bold=0)
    clock=('早 ' if early else '' if win else '晚 ')+str(st.ms)+' 毫秒'
    text(im,fp,clock,705,1476,58,'#faffed'if not win else GREEN,435,sw=0,bold=0)
    # Five round indicators, not a fake count of what a viewer achieved.
    for i in range(5):
        x=158+151*i
        q.round(x,1586,x+128,1601,6,'#784b68'if cfg['theme']=='fish'else '#5b598a')
        if i<=j:q.round(x,1586,x+128,1601,6,tone if i==j else '#e3b080' if cfg['theme']=='fish'else '#a095d9')
        if i==j:
            q.rect(x+8,1587,110,3,WHITE)
            q.star(x+63,1594,12,WHITE)
    return im
