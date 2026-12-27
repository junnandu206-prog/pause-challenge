"""Original night market. One shop, a cat, a suspicious chef and ten outcomes."""
from pixel import *

W,H=270,214
DARK='#241935'
WOOD='#72303b'
HONEY='#ffb156'
LEMON='#fff092'
MINT='#61f2bd'

def cloud(p,x,y,a):
    for n in range(3):
        p.oval(x+14*n,y+(n%2)*-4,14,5,a)
    p.line([(x-20,y+4),(x+46,y+4)],a,2)

@lru_cache(maxsize=1)
def background():
    im=grad(W,H,[(0,'#211f54'),(57,'#474497'),(96,'#be608d'),(132,'#ff996d'),(213,'#342341')])
    p=Pen(im);rng=random.Random(277)
    shade(im,44,46,42,'#ffd880',.62)
    p.circle(45,45,17,'#ffdd91')
    p.circle(44,43,15,'#fff1b8')
    p.oval(51,51,4,2,'#ffe3a1')
    cloud(p,-2,65,'#82609c');cloud(p,97,39,'#6358a1')
    for i in range(65):
        x=rng.randint(0,185); y=rng.randrange(0,77);p.dot(x,y,rng.choice(('#c8beff','#f4d494','#8684ec')))
    for y,col in [(115,'#5e447e'),(127,'#393268')]:
        for x in range(-8,180,12):
            hh=rng.randrange(19,56)
            p.rect(x,y-hh,12,hh,col)
            for ix in range(x+2,x+10,4):
                for iy in range(y-hh+3,y,7):
                    if rng.randint(1,4)==1:p.rect(ix,iy,2,3,rng.choice(('#f9ac77','#e66e7a','#ffd99b')))
    # Lights and tiles across the alley.
    for x,y in ((-9,101),(63,85),(132,97)):
        p.rect(x,y,65,56,'#673750',INK,2)
        for u in range(x+3,x+65,11):
            p.rect(u,y+4,9,24,'#f89258',INK,1);p.rect(u+1,y+6,7,8,'#ffd683')
        p.poly([(x-8,y+3),(x+9,y-15),(x+54,y-15),(x+72,y+3)],'#302751','#201733',2)
        for u in range(x-3,x+60,8):
            p.line([(u,y+1),(u+9,y-12)],'#595294',2)
        p.rect(x-8,y+1,80,2,'#804265')
    for x in (4,167):
        p.rect(x,22,8,164,'#5a2536',INK,2)
        p.rect(x+2,25,2,159,'#ad5140')
    p.box(0,128,179,182,'#67293c',INK,2)
    p.rect(0,129,178,4,'#e37445')
    for x in range(0,178,14):
        p.rect(x,136,13,37,'#793439','#442035')
        p.rect(x+1,139,2,31,'#a74536')
    # Lit kitchen behind the moving shoji screen.
    p.box(170,6,268,177,'#632637',INK,3)
    p.box(176,12,265,179,'#ffaf56',INK,2)
    p.box(179,17,262,162,'#ffe39b')
    for x in (183,208,233,258):p.rect(x,15,2,149,'#ffb656')
    for y in range(31,156,26):p.rect(178,y,85,2,'#ffc469')
    p.rect(178,134,85,4,'#ed7641')
    p.rect(179,139,84,26,'#cb5b3a')
    # pottery shelf, bottles in the kitchen
    for k in range(6):
        x=184+14*k
        p.rect(x-2,108-6*(k%2),5,15,'#b2604e')
        p.round(x-5,116-6*(k%2),x+5,133,3,'#ba5b3f')
        p.rect(x-4,122,9,7,'#ffd08c')
    # A row of deep indigo hanging shop banners.
    p.rect(0,0,270,12,'#34203b')
    p.rect(0,2,270,2,'#9a423d');p.rect(0,7,270,2,'#57263b')
    for i in range(8):
        x=i*34;y=18+(i*13%7)
        p.poly([(x,5),(x+33,5),(x+32,y-1),(x+16,y+2),(x+1,y)],'#302855',INK,2)
        p.line([(x+2,10),(x+1,y-1),(x+12,y+1)],'#51498b',2)
        p.line([(x+28,6),(x+30,y-4)],'#211c3f',2)
        p.line([(x+2,y-3),(x+16,y-1),(x+30,y-4)],'#c16959',1)
    # pennant above the cook
    p.rect(170,7,100,5,'#a04a37',INK)
    p.rect(173,13,91,1,'#fe9a4e')
    # A luminous festoon.
    path=[(6,32),(24,37),(58,40),(89,38),(146,24),(170,17)]
    p.line(path,'#281a3e',1)
    for x,y in [(12,33),(28,37),(60,40),(77,39),(125,29),(147,24)]:
        shade(im,x,y,11,'#ffd06a',.36)
        p.rect(x-1,y-1,3,3,'#ff9844');p.rect(x-1,y+1,3,3,'#ffe67c');p.dot(x,y+1,WHITE)
    return im
@lru_cache(maxsize=1)
def door():
    im=sprite(90,159);p=Pen(im)
    p.box(0,0,89,158,'#66303b',INK,2)
    p.box(4,3,85,147,'#c16d56',INK,1)
    p.box(6,5,83,120,'#e5926c',INK,1)
    for x in range(8,83,15):
        for y in range(8,118,18):
            p.rect(x,y,13,16,'#984a45',INK)
            p.rect(x+1,y+1,11,14,'#f29a6e')
            p.rect(x+1,y+1,11,10,'#ffb47c')
    p.rect(3,0,2,155,'#ffbe7e')
    p.round(7,93,15,119,3,'#402339',INK,2)
    p.rect(10,97,2,15,'#bd6551')
    return im
@lru_cache(maxsize=4)
def lantern(tone=0):
    im=sprite(34,77);p=Pen(im)
    p.rect(16,0,2,16,INK)
    p.box(8,7,25,14,'#60404a',INK,2)
    p.round(1,12,32,53,12,'#a72640',INK,2)
    p.round(4,14,28,48,9,'#fc4f39')
    p.round(5,15,25,45,8,'#ff9042')
    p.round(6,18,22,42,7,'#ffcd58')
    for y in (17,22,27,33,39,45,50):
        lo=5 if y in (17,50) else 3
        p.rect(lo,y,32-2*lo,1,'#e74831')
    p.box(8,52,25,58,'#553045',INK,2)
    p.box(10,54,23,54,'#ffb556')
    p.line([(16,58),(16,67)],'#642238',2)
    p.rect(14,62,5,4,'#ff9d3d',INK)
    p.rect(13,66,7,9,'#cd3344',INK)
    p.rect(15,67,2,6,'#ff8153')
    if tone:p.oval(16,31,10,12,'#ffdf87','#ffd082')
    # cat paw crest, no fake lettering
    p.oval(16,35,6,4,'#82243e')
    for dx,dy in [(-6,-2),(0,-5),(6,-2)]:p.oval(16+dx,31+dy,2,3,'#83253e')
    return im
@lru_cache(maxsize=1)
def counter():
    im=Image.new('RGB',(270,50),'#572134')
    p=Pen(im); rng=random.Random(905)
    for y,col in [(0,'#df6e39'),(10,'#f59045'),(20,'#ffac52')]:
        p.rect(0,y,270,11,col,INK)
        p.rect(0,y+1,270,1,'#ffcb6b')
        for k in range(14):
            x=rng.randint(-18,258)
            p.rect(x,rng.randint(y+3,y+8),rng.randrange(3,26),1,rng.choice(('#cc5735','#ffcb69','#ef7440')))
    p.rect(0,30,270,20,'#8b3436',INK,2);p.rect(0,32,270,3,'#d45833');p.rect(0,36,270,2,'#b54534')
    for x in range(6,270,21):
        p.rect(x,39,15,3,'#5b2635')
        p.rect(x+1,42,12,1,'#df6438')
    p.rect(0,46,270,2,'#e88746')
    # blue wave-edged serving mat
    p.poly([(54,12),(166,12),(181,29),(35,29)],'#22516b',INK,2)
    p.line([(53,15),(163,15),(173,26),(43,26),(53,15)],'#5bc6b5',1)
    for x in range(49,170,8):
        p.arc(x,24,4,4,180,180,'#82d4b5')
    return im
def scenery(t):
    im=background().copy();p=Pen(im)
    for x,y,a in [(19,37,1),(152,31,.7)]:
        xx=x+R(2*sin(t*TAU*.5+x))
        shade(im,xx,y,34*a,'#ff873a',.34+.1*sin(t*TAU))
        put(im,lantern(a<1),xx,y,a,sin(t*TAU*.5+x)*3)
    for x,y,m in [(59,28,0),(70,52,2),(130,47,4),(34,81,3),(159,62,1),(40,39,2)]:
        p.star(x,y,1+R((sin(t*6.283+m)+1)*1.4),'#ffd473',WHITE)
    return im

@lru_cache(maxsize=12)
def fish(variant=0):
    im=sprite(97,54);p=Pen(im,47,27)
    skin,mid,shade1,shade2=[('#ffe085','#ff9a3b','#ed5536','#bc3543'),('#9df8fa','#49c4dd','#5274ca','#454283'),('#ffe99a','#ffc735','#ff8924','#d9462f'),('#ffae89','#ff6c67','#e43c69','#a42c61')][variant%4]
    p.poly([(-7,-12),(-1,-24),(6,-19),(12,-21),(20,-10)],shade1,INK,2)
    p.poly([(-1,-18),(3,-20),(8,-15),(12,-17),(16,-12),(-4,-12)],mid)
    p.poly([(14,-1),(32,-5),(43,-17),(46,-12),(44,-3),(39,1),(44,9),(44,16),(35,14),(28,8),(18,8)],shade1,INK,2)
    p.poly([(28,-1),(42,-12),(39,-3),(35,0),(41,11)],mid)
    p.line([(29,-1),(38,-7)],shade2);p.line([(30,4),(38,10)],shade2)
    outline=[(-42,-2),(-36,-10),(-26,-15),(-15,-18),(-4,-17),(8,-13),(20,-7),(28,-5),(30,5),(20,9),(11,14),(2,17),(-9,18),(-19,17),(-29,14),(-39,7)]
    p.poly(outline,shade2,INK,2)
    p.poly([(-40,0),(-34,-9),(-23,-14),(-13,-16),(-3,-15),(8,-11),(19,-5),(27,-4),(27,4),(18,7),(8,12),(-5,15),(-21,14),(-34,7)],mid)
    p.poly([(-35,5),(-23,6),(-15,4),(-1,5),(10,3),(25,1),(25,4),(11,10),(-8,15),(-21,14),(-29,11)],skin)
    p.poly([(-30,9),(-18,10),(-10,9),(2,10),(10,9),(3,12),(-11,14),(-22,12)],WHITE)
    p.line([(-32,-9),(-23,-13),(-10,-14),(1,-12)],skin,2)
    p.line([(-25,-11),(-21,-12),(-17,-12)],WHITE,2)
    p.arc(-19,0,8,12,-62,126,shade2,2)
    for j in range(3):
        for k in range(3-(j==0)):
            x=-5+8*k+4*(j%2);y=-7+5*j
            p.line([(x-2,y-1),(x+1,y+1),(x+3,y-1)],shade1,1)
    p.poly([(-8,1),(6,3),(3,8),(-5,9)],shade1,shade2)
    p.rect(-5,3,6,2,skin);p.circle(-26,-3,6,WHITE,INK)
    p.circle(-27,-3,4,INK);p.circle(-28,-5,1,'#ffffff')
    p.line([(-38,3),(-35,4),(-32,2)],INK,2)
    p.rect(-24,4,6,2,'#ff7360')
    return im
def cat_head(q,mood,gaze,cheek,tick):
    # silhouette, stripes and a cream comet-shaped blaze.
    red='#ba462b';amber='#ff892e';gold='#ffb243';light='#ffdb78'
    ear='#fa7566';dark=INK
    for s in (-1,1):
        side=lambda pts:[(x*s,y)for x,y in pts]
        q.poly(side([(15,-35),(42,-55+tick),(48,-55+tick),(52,-48+tick),(56,-31),(56,-11),(50,1),(18,-8)]),red,dark,3)
        q.poly(side([(21,-35),(44,-52+tick),(48,-51+tick),(52,-33),(53,-14),(45,-7)]),gold)
        q.poly(side([(28,-32),(45,-46+tick),(47,-46+tick),(50,-29),(49,-18),(42,-17)]),red)
        q.poly(side([(34,-32),(44,-43+tick),(47,-30),(47,-20)]),ear)
        q.line(side([(38,-32),(44,-37+tick),(45,-30)]),'#ffae8b',2)
    # The head is built in local coordinates so all eyes move as a unit.
    q.oval(0,4,57,44,red,dark,3)
    q.oval(0,12,61,35,red,dark,3)
    q.oval(0,4,55,42,amber)
    q.oval(0,10,58,34,amber)
    q.oval(-2,2,52,39,gold)
    q.oval(-2,8,54,32,gold)
    q.arc(0,2,52,39,207,126,light,3)
    q.arc(-6,-7,40,27,207,35,WHITE,2)
    q.poly([(-6,-36),(-1,-37),(6,-36),(3,-23),(0,-18),(-3,-22)],'#cb5527')
    q.line([(-3,-35),(3,-35)],'#f6842f',2)
    for s in [-1,1]:
        side=lambda pts:[(s*x,y)for x,y in pts]
        q.poly(side([(14,-35),(24,-32),(17,-23),(14,-23)]),'#db5d22')
        q.poly(side([(52,-11),(56,0),(42,-3)]),'#cf4a29')
        q.poly(side([(54,4),(57,11),(43,9)]),'#ce4d29')
        q.poly(side([(9,15),(21,11),(41,15),(53,21),(45,33),(24,41),(8,44)]),'#ffe4a1')
        for j in range(3):q.line(side([(42,12+j*5),(63,6+j*9)]),dark,2)
    q.oval(0,24,36,19,'#ffe29e');q.oval(0,24,36,16,WHITE)
    q.oval(-16,20,24,15,WHITE);q.oval(16,20,24,15,WHITE)
    q.poly([(-14,15),(-9,7),(-5,0),(0,-8),(5,0),(9,7),(14,15)],WHITE)
    for s in (-1,1):
        xx=26*s
        q.oval(37*s,16,10,5,'#ff9567')
        for j in (-1,0,1):
            q.line([(37*s+4*j+1,14),(37*s+4*j-1,17)],'#e86a52',1)
        q.line([(xx-6,-17+cheek),(xx+1,-19+cheek),(xx+6,-18+cheek)],'#904028',2)
        eye(q,xx,2+cheek,11,14,mood,(gaze,.5 if mood=='normal'else 0),-s,'#996036')
    q.poly([(-5,12),(5,12),(4,15),(0,18),(-4,15)],'#d56a5c',dark,1)
    q.rect(-2,13,3,1,'#ffbda0')
    if mood in ['dot','sad','shock']:
        q.oval(0,24,6,6,'#682539',INK,2);q.oval(0,27,3,1,'#ff927c')
    elif mood in ['happy','love']:
        q.poly([(-8,19),(8,19),(5,28),(0,30),(-5,28)],'#742236',INK,2)
        q.oval(0,26,4,2,'#ff8374');smile(q,0,17)
    else:smile(q,0,17)
    if mood=='rest':q.oval(7,22,3,4,'#ff9681',INK)
    if mood in ['sad','dot','shock']:q.drop(46,-13,7)

def paw(p,x,y,show=False,k=1):
    t=p.at(x,y);t.oval(0,0,R(14*k),R(12*k),'#ffb24b',INK,2)
    t.oval(0,1,R(12*k),R(9*k),'#e99358');t.oval(-1,-1,R(11*k),R(8*k),WHITE)
    if show:
        t.oval(0,2,5,4,'#f58277')
        for a,b in [(-6,-3),(0,-5),(6,-3)]:t.circle(a,b,2,'#f58983')
    else:
        for i in (-4,3):t.line([(i,2),(i,6)],'#bd6b49',1)
def chef(im,x,y,brow,face):
    p=Pen(im,x,y); oc='#dc6132';oz='#ffa63f';wi='#fff0bc'
    # little Shiba shopkeeper in blue apron and a tied headcloth
    p.round(-25,18,25,111,15,'#1c4465',INK,2)
    p.round(-27,15,28,78,16,'#30649c',INK,2)
    p.poly([(-22,25),(20,25),(8,41),(-3,44)],'#f6f1d1',INK,1)
    p.poly([(5,27),(18,28),(-7,49),(-15,40)],'#5094c0',INK)
    for dx in (-23,22):
        p.round(dx-7,28,dx+7,50,6,'#3876a6',INK,2)
        p.rect(dx-6,41,13,5,'#98d7ce',INK)
    p.poly([(-14,33),(-10,32),(-8,39),(9,39),(12,32),(15,33),(14,47),(19,83),(-20,83),(-15,47)],'#50b4b9',INK,2)
    p.rect(-16,77,33,3,'#ffe69c');p.rect(-12,69,25,3,'#328198')
    p.rect(-10,38,22,2,'#ffe5b5')
    for s in (-1,1):
        p.poly([(s*9,-23),(s*26,-39),(s*30,-37),(s*29,-7)],oc,INK,2)
        p.poly([(s*16,-21),(s*26,-34),(s*26,-16)],'#ffe081')
    p.oval(0,0,32,29,oc,INK,2)
    p.oval(-1,0,29,26,oz)
    p.oval(0,9,33,21,oc,INK,2)
    p.oval(0,8,31,19,oz)
    p.oval(0,14,28,13,wi);p.oval(-2,10,12,12,wi)
    p.poly([(-31,-21),(-23,-27),(15,-27),(28,-24),(31,-14),(13,-17),(-14,-16),(-30,-12)],'#fff6d6',INK,2)
    p.line([(-27,-18),(-19,-21),(14,-22),(26,-20)],'#ff8161',1)
    p.circle(-4,-22,4,'#ec4850')
    p.poly([(25,-23),(34,-30),(36,-24),(30,-19),(37,-17),(35,-11),(25,-18)],'#ffefbf',INK,1)
    for s in (-1,1):
        dx=15*s
        p.oval(dx,-10+brow,5,2,wi)
        eye(p,dx-1,0,5,7,face,(-1,0),-s,'#8c4a38')
        p.oval(22*s,10,5,2,'#fb8555')
    p.oval(-3,9,5,3,INK);p.rect(-5,7,3,1,'#a17c75')
    if face=='dot':p.oval(-3,17,4,4,'#d65350',INK,2)
    else:smile(p,-3,13,3)
    for dx in (-23,22):
        p.oval(dx,52,8,7,wi,INK,2)
        p.line([(dx,53),(dx,56)],'#ce7f51')
    p.oval(0,53,11,10,'#336387','#99e9d4',1)
    p.poly([(-6,53),(-1,48),(4,53),(-1,58)],'#b8fced')
    p.poly([(2,53),(7,49),(7,57)],'#b8fced')

def treat(p,x,y,item,t):
    q=p.at(x,y)
    if item=='tea':
        q.oval(0,16,24,5,'#428aa0',INK,2)
        q.round(-16,-13,16,14,8,'#4595ac',INK,2)
        q.round(-13,-12,10,11,5,'#76ddc6')
        q.oval(0,-12,16,5,WHITE,INK,2);q.oval(0,-12,12,3,'#5c9543')
        q.rect(-11,-6,3,8,WHITE)
        q.poly([(-5,4),(3,-3),(6,-3),(4,3),(-1,7)],'#2d7773')
        for i in range(2):
            q.line([(-6+11*i+sin(t*12+j*.35+i)*2,-19-j)for j in range(12)],'#fff8d6',2)
    elif item=='coin':
        q.oval(0,0,17,19,'#e47827',INK,2)
        q.oval(-1,-2,14,15,'#ffdf46')
        q.oval(-1,-1,11,12,'#fca331','#fff896',2)
        q.rect(-6,-5,10,10,'#ffe87e',INK)
        q.rect(-3,-3,5,5,'#932e26')
        q.star(-9,-10,6,WHITE)
    elif item=='menu':
        q.round(-31,-26,31,25,4,'#b83d39',INK,2)
        q.round(-27,-22,27,22,2,'#ff7647','#ffdd89',2)
        q.oval(0,0,15,16,'#ffdc86')
        for j in range(-2,3):q.rect(-23,j*8,4,2,WHITE);q.rect(20,j*8,4,2,WHITE)
        q.oval(0,4,8,6,'#de5341')
        for x,y in [(-8,-4),(0,-8),(8,-4)]:q.oval(x,y,3,4,'#de5341')
    elif item=='cake':
        q.oval(0,18,34,5,'#78cace',INK,2)
        q.round(-28,-4,28,17,5,'#ff9b72',INK,2)
        q.rect(-25,6,51,5,'#e0485d');q.oval(0,-4,28,7,'#fff5dc',INK,2)
        for x in range(-22,24,10):q.oval(x,0,5,5,'#fff8e0')
        for x in (-17,17):q.oval(x,-9,6,6,'#ff4963',INK);q.rect(x-3,-16,6,3,'#34bc6e')
        q.rect(-3,-18,7,16,'#4be7df',INK)
        q.line([(-2,-9),(2,-13)],WHITE,2)
        q.oval(0,-24,4,6,'#ff7e30',INK);q.oval(sin(t*24),-23,2,4,'#fff188')
        q.star(1,-25,5,WHITE)
def zed(p,x,y,r):
    pts=[(x,y),(x+r,y),(x-1,y+r),(x+r,y+r)]
    p.line(pts,INK,5);p.line(pts,WHITE,2)

def stage(st):
    t=st.t;r=st.r%5;win=st.kind=='win';late=st.kind=='late';a=st.p
    im=scenery(t);p=Pen(im)
    # Dinner rush. The chef looks over, pauses, then withdraws at the next reset.
    open_u=(smooth((a-.05)/.92)if not late and not win else 1)
    reset=(smooth((a-.63)/.4) if late and not st.final else 0)
    look=open_u*(1-.92*reset)
    x=R(222-8*look+2*sin(t*TAU))
    y=R(87-14*look+2*cos(t*7)+(1-look)*5)
    cf=('shut','happy','love','normal','love')[r] if win else ('dot','dot','shock','dot','happy')[r] if late else 'normal'
    chef(im,x,y,0 if not late else -1,cf)
    if late and r==4:
        put(im,fish(1),x-1,y+42,.72,-6)
        for dx in (-23,20):p.oval(x+dx,y+48,7,5,WHITE,INK,2)
    if (late or win)and look>.4:
        if win and r in (1,4):p.heart(x+25,y-40,7+R(2*sin(t*12)))
        elif (late and r<4):exclaim(p,x+26,y-37)
        elif win:question(p,x+25,y-38)
        else:p.heart(x+24,y-41,7)
    gate=R(224+40*look)
    im.paste(door(),(gate,12),door())
    p.rect(169,15,7,150,'#894139',INK,2)
    p.rect(170,16,2,146,'#e37949')
    p.rect(267,12,5,159,'#6a3130',INK,1)
    p.rect(172,10,98,6,'#743238',INK,1);p.rect(174,11,96,1,'#ffa554')
    # Body and head are separate. The kitten crouches on a success and springs up on a miss.
    hide=1.0 if win else (1-smooth(a/.28)) if late else smooth((a-.77)/.23)
    ease=sin(min(1,a*1.7)*pi) if late else 0
    wob=sin(TAU*t*1.25)
    sx=R(104+3*sin(t*TAU*.75)+(-3 if win else 0))
    y0=R(99+wob*2+hide*(20 if r==0 else 9)-ease*6)
    # striped tail curls out from behind the counter
    lift=(smooth(min(1,a*3.3))*(1-reset) if late and r==0 else 0)
    tailx=R(21+6*sin(t*6.5));taily=R(117+6*cos(t*7)-36*lift)
    path=[(53,177),(27,159),(tailx-4,138),(tailx-6,taily+17),(tailx,taily+4),(tailx+10,taily)]
    for w,c in [(23,INK),(18,'#ea6429'),(13,'#ffac3b')]:
        p.line(path,c,w);p.circle(tailx+9,taily,w//2,c)
    p.line([(tailx-10,taily+19),(tailx-1,taily+17)],'#a33924',5)
    p.oval(tailx+10,taily,7,8,'#fff3c9')
    p.oval(sx,165,49,44,'#f77d2d',INK,3)
    p.oval(sx,163,34,32,WHITE)
    p.round(sx-35,123,sx+35,154,11,'#d52e41',INK,3)
    p.rect(sx-26,147,53,2,'#ff8273')
    p.circle(sx,157,10,'#ef862a',INK,2);p.circle(sx-1,155,7,'#ffdc4c')
    p.line([(sx-5,157),(sx+5,157)],INK,2);p.rect(sx-4,151,4,2,WHITE)
    mood=('rest','happy','shut','dot','love')[r]if win else ('dot','shock','sad','dot','happy')[r]if late else 'normal'
    if not (late or win) and .32<a<.39:mood='blink'
    head=Pen(im,sx,y0)
    cat_head(head,mood,1 if a>.4 or r%2 else -.5,-1 if late else 0,R(2*sin(t*12.5)))
    im.paste(counter(),(0,164))
    p.oval(sx,183,53,6,'#192946')
    # Animated, lightly foaming sauce bottle at the right edge.
    b=p.at(242,159)
    b.oval(-3,18,17,4,'#9a433b')
    b.round(-13,-7,11,16,4,'#62314a',INK,2)
    b.rect(-10,-1,19,12,'#ffdd8c');b.rect(-7,-14,12,8,'#763047',INK)
    b.rect(-9,-16,16,6,'#ee473d',INK,1)
    b.poly([(-5,6),(0,1),(5,6),(0,10)],'#c4333c')
    b.rect(-9,-6,5,2,'#e08071')
    for idx in range(3):
        p.line([(192+idx*8,184),(214+idx*8,168)],'#803332',4)
        p.line([(192+idx*8,183),(214+idx*8,167)],'#ffcb69',2)
    # Distinct, visible causes for the ten captures. On a win the fish is fully hidden.
    if win:
        if r==0:
            for k in range(3):
                zed(p,43-k*10,78-14*k-R(3*a),5+2*k)
            paw(p,sx-23,173);paw(p,sx+23,173)
        elif r==1:
            treat(p,sx,160,'tea',t);paw(p,sx-26,166);paw(p,sx+26,166)
        elif r==2:
            treat(p,sx-6,164,'coin',t);paw(p,sx-29,167)
            p.line([(sx+36,166),(sx+49,130)],INK,23);p.line([(sx+36,166),(sx+49,130)],'#ffb13c',18)
            paw(p,sx+49,128-6*sin(a*pi),True,1.17)
            p.star(sx+31,128,7,LEMON,WHITE)
        elif r==3:
            treat(p,sx,146,'menu',t);paw(p,sx-34,157);paw(p,sx+34,157)
        else:
            treat(p,sx,162,'cake',t);paw(p,sx-39,172);paw(p,sx+39,172)
            p.heart(sx-45,61,8);p.heart(sx+46,52,7)
        rays(p,sx,y0,81,72,a,'#fff381',MINT,r,14)
    elif late:
        pop=smooth(a/.18)
        lift=sin(clamp(a*1.6)*pi)
        if r==0:
            fx=R(tailx+17+22*(1-pop));fy=R(taily-12-8*lift+25*(1-pop))
            put(im,fish(0),fx,fy,.81,26-32*pop+10*sin(a*11))
            paw(p,sx-30,170);paw(p,sx+30,170)
            exclaim(p,35,fy-24)
        elif r==1:
            put(im,fish(1),sx-17,y0+37,.93,9+10*sin(t*20))
            paw(p,sx-41,171);paw(p,sx+41,171)
            p.drop(sx+51,y0+15,6)
        elif r==2:
            cx=sx-5;cy=R(y0-36-20*pop-8*lift)
            put(im,fish(2),cx,cy,.84,12*sin(t*13))
            paw(p,sx-39,166);paw(p,sx+39,166)
            p.star(cx+40,cy,6,LEMON,WHITE);p.star(cx-42,cy-8,4,LEMON)
        elif r==3:
            for s in (-1,1):
                put(im,fish(0 if s==-1 else 1),sx+42*s,151-9*lift,.79,34*s,flip=s==1)
                paw(p,sx+26*s,171-8*lift)
        else:
            put(im,fish(3),sx,152-8*lift,.98,-8*sin(12*t))
            paw(p,sx-36,162-8*lift);paw(p,sx+36,162-8*lift)
            p.heart(168,68,7);p.heart(150,43,6)
        if r!=4:
            p.drop(51,y0-19-a*18,5)
            p.line([(sx+58,y0+16),(sx+68,y0+11)],'#ffe6a7',3)
    else:
        dx=5*sin(t*7);swoop=smooth((a-.73)/.27)
        fx=sx+dx-11*swoop;fy=R(143+3*wob+30*swoop)
        # Keep the final, unhidden fragment in the paw until the very last early frame.
        occlusion=im.crop((0,164,190,214)) if swoop>.01 else None
        put(im,fish((0,1,2,0,3)[r]),fx,fy,1-.12*swoop,8*sin(t*6)-8*swoop)
        if occlusion is not None:im.paste(occlusion,(0,164))
        paw(p,fx-35+6*swoop,min(170,fy+11));paw(p,fx+34-6*swoop,min(170,fy+11))
        p.star(fx-46,fy-13,3+sin(t*11)*2,LEMON,WHITE)
        if a>.58:p.drop(sx+46,y0-23,4+2*swoop)
        if r==3:p.star(fx+41,fy-17,5,'#c1f6fc',WHITE)
    return im
