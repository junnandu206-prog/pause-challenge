"""Hand drawn pixel primitives for the two pause scenes. 270 × 480 design grid."""
from math import sin, cos, pi, floor, ceil, sqrt
from PIL import Image, ImageDraw, ImageColor, ImageFilter
from functools import lru_cache
import random

INK = '#251936'
WHITE = '#fff9d7'
TAU = pi * 2
NEAR = Image.Resampling.NEAREST
def R(v): return int(floor(v+.5))
def clamp(v, lo=0., hi=1.): return max(lo, min(hi,v))
def smooth(v):
    v=clamp(v)
    return v*v*(3-2*v)
def mix(a,b,t): return a+(b-a)*t
@lru_cache(maxsize=512)
def rgb(col):
    return ImageColor.getrgb(col) if isinstance(col,str) else col
def blend(a,b,u):
    return tuple(R(mix(i,j,clamp(u))) for i,j in zip(rgb(a),rgb(b)))
def grad(w,h,stops):
    img=Image.new('RGB',(w,h));d=ImageDraw.Draw(img)
    for (p,a),(q,b) in zip(stops,stops[1:]):
        for y in range(p,q+1):
            d.line((0,y,w,y),blend(a,b,(y-p)/max(1,q-p)))
    return img
def ramp(w,h,c1,c2):return grad(w,h,[(0,c1),(h-1,c2)])
def shade(img,x,y,radius,col,strength=1):
    # Small elliptical halo, clipped by the canvas itself.
    radius=R(radius); x,y=R(x),R(y)
    mask=Image.new('L',(2*radius+1,2*radius+1))
    draw=ImageDraw.Draw(mask)
    for k in range(radius,0,-1):
        draw.ellipse((radius-k,radius-k,radius+k,radius+k),R(255*strength*(1-k/radius)**2))
    img.paste(rgb(col),(x-radius,y-radius,x+radius+1,y+radius+1),mask)
def sprite(w,h):return Image.new('RGBA',(w,h),(0,0,0,0))
def put(dst,src,x,y,scale=1,angle=0,flip=False):
    if flip:src=src.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if abs(scale-1)>.002:
        src=src.resize((max(1,R(src.width*scale)),max(1,R(src.height*scale))),NEAR)
    if abs(angle)>.5:src=src.rotate(R(angle),resample=NEAR,expand=True)
    dst.paste(src,(R(x)-src.width//2,R(y)-src.height//2),src)
def arcpts(x,y,rx,ry,start,span,n=20):
    return [(x+rx*cos((start+span*i/n)*pi/180),y+ry*sin((start+span*i/n)*pi/180))for i in range(n+1)]
class Pen:
    def __init__(self,img,x=0,y=0):
        self.im=img;self.d=ImageDraw.Draw(img);self.x=R(x);self.y=R(y)
    def at(self,x,y):return Pen(self.im,self.x+x,self.y+y)
    def pt(self,x,y):return self.x+R(x),self.y+R(y)
    def dot(self,x,y,c):self.d.point(self.pt(x,y),c)
    def box(self,l,t,r,b,c,e=None,w=1):
        if r<l or b<t:return
        self.d.rectangle((*self.pt(l,t),*self.pt(r,b)),fill=c,outline=e,width=w)
    def rect(self,x,y,w,h,c,e=None,k=1): self.box(x,y,x+w-1,y+h-1,c,e,k)
    def oval(self,x,y,a,b,c,e=None,k=1):
        self.d.ellipse((*self.pt(x-a,y-b),*self.pt(x+a,y+b)),fill=c,outline=e,width=k)
    def circle(self,x,y,a,c,e=None,k=1):self.oval(x,y,a,a,c,e,k)
    def line(self,pts,c,w=1):
        pts=[self.pt(*p)for p in pts]
        self.d.line(pts,fill=c,width=w,joint='curve')
    def poly(self,pts,c,e=None,w=1):
        pts=[self.pt(*p)for p in pts]
        self.d.polygon(pts,fill=c,outline=e,width=w)
    def arc(self,x,y,a,b,t,dt,c,w=1):self.line(arcpts(x,y,a,b,t,dt),c,w)
    def round(self,l,t,r,b,rad,c,e=None,w=1):
        self.d.rounded_rectangle((*self.pt(l,t),*self.pt(r,b)),radius=R(rad),fill=c,outline=e,width=w)
    def star(self,x,y,r,c,core=None):
        x,y,r=R(x),R(y),max(1,R(r));s=max(1,r//4)
        self.poly([(x,y-r),(x+s,y-s),(x+r,y),(x+s,y+s),(x,y+r),(x-s,y+s),(x-r,y),(x-s,y-s)],c)
        if core and r>2:self.circle(x,y,max(1,r//6),core)
    def drop(self,x,y,sz):
        p=self.at(x,y);k=sz
        p.poly([(0,-k),(-k*.66,.1*k),(-k*.55,.7*k),(0,k),(.62*k,.62*k),(.66*k,0)],'#45cff6',INK,1)
        p.box(-1,0,0,2,'#f6ffff')
    def heart(self,x,y,r,col='#ff5377'):
        p=self.at(x,y)
        p.poly([(a*r/6,b*r/6)for a,b in ((0,-3),(2,-5),(5,-5),(7,-3),(7,0),(0,7),(-7,0),(-7,-3),(-5,-5),(-2,-5))],col,INK,max(1,R(r/5)))
        p.rect(-r*.66,-r*.4,max(1,R(r*.38)),max(1,R(r*.18)),WHITE)

def rays(p,cx,cy,dx,dy,progress,c1,c2,phase=0,amount=11):
    if not 0<=progress<=1:return
    for k in range(amount):
        t=TAU*(k+.19*phase)/amount
        z=.72+.31*progress+(k%3)*.026
        x,y=cx+cos(t)*dx*z,cy+sin(t)*dy*z
        color=c1 if k%2==0 else c2
        radius=R((2+(k%4))*sin(pi*(.13+.85*progress)))
        if k%3==0:p.star(x,y,radius,color,WHITE)
        elif k%3==1:p.line([(x,y),(x+cos(t)*radius*1.9,y+sin(t)*radius*1.9)],color,2)
        else:p.rect(x,y,max(1,radius-1),radius,color)

def exclaim(p,x,y,scale=1,col='#ffe573'):
    q=p.at(x,y)
    q.poly([(-3,-11),(4,-11),(2,2),(-2,2)],col,INK,1)
    q.circle(0,6,3,col,INK)
    q.rect(-1,-9,2,5,WHITE)
def question(p,x,y,col='#ffec8d'):
    q=p.at(x,y)
    pts=[(-5,-5),(-5,-8),(-3,-10),(2,-10),(5,-7),(5,-4),(0,0),(0,3)]
    q.line(pts,INK,6);q.line(pts,col,3);q.circle(0,8,3,col,INK)
def smile(p,x,y,r=5,c=INK):
    p.arc(x-r,y,r,r,12,155,c,2);p.arc(x+r,y,r,r,12,155,c,2)
def eye(p,x,y,rx,ry,mood='normal',look=(0,0),mirror=1,color='#76503e'):
    t=p.at(x,y)
    if mood in ('shut','happy','sad','shock','blink','rest'):
        if mood in ('shut','rest'):t.arc(0,-ry*.22,rx,ry*.4,15,150,INK,3)
        elif mood=='blink':t.line([(-rx,0),(rx,0)],INK,3)
        elif mood=='happy':t.arc(0,ry*.24,rx,ry*.55,192,156,INK,3)
        elif mood=='sad':
            t.line([(-rx*.7,-ry*.4),(rx*.7,ry*.4)],INK,3)
            t.line([(-rx*.7,ry*.4),(rx*.7,-ry*.4)],INK,3)
        elif mood=='shock':
            t.line([(-rx*mirror,-.53*ry),(.46*rx*mirror,0),(-rx*mirror,.55*ry)],INK,3)
        return
    if mood=='love':
        t.heart(0,0,rx,'#ff5472');return
    if mood=='dot':t.oval(0,0,max(2,.39*rx),max(3,.45*ry),INK);return
    t.oval(0,0,rx,ry,INK)
    t.oval(0,.7,rx-1,ry-2,'#fff8d8')
    xx,yy=look
    ex,ey=xx*rx*.25,yy*ry*.17
    t.oval(ex,ey,.75*rx,.85*ry,INK)
    t.oval(ex,ey+.29*ry,.62*rx,.49*ry,color)
    t.oval(ex,ey-.15*ry,.6*rx,.73*ry,'#231933')
    t.oval(ex-.25*rx,ey-.43*ry,max(1,.27*rx),max(1,.24*ry),'#fffdf5')
    t.circle(ex+.32*rx,ey+.25*ry,max(1,.13*rx),WHITE)
    if rx>6:t.line([(ex-rx*.42,ey+ry*.58),(ex-rx*.1,ey+ry*.68),(ex+rx*.27,ey+ry*.66)],'#ffd57c',1)
def describe(pal,check,visual):
    return dict(palette=pal,visible=bool(check),pose=visual)
