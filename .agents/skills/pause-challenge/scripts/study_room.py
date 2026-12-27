"""Afternoon comic club. The reading child and the teacher exchange looks in five short beats."""
from pixel import *
BLUE='#1a2445'
CREAM='#fff6cc'
DARK='#2d1834'
SUN='#ffd237'

@lru_cache(maxsize=1)
def room():
    im=grad(270,214,[(0,'#3f4491'),(43,'#dc81a2'),(74,'#ffb16c'),(105,'#ffe597'),(170,'#8a779c'),(213,'#46548a')])
    p=Pen(im);rng=random.Random(14)
    # Evening campus seen through the classroom window.
    shade(im,38,55,49,'#ffcf6e',.87)
    p.circle(36,51,18,'#ffe99b');p.circle(36,50,16,'#fff4b3')
    for i in range(18):
        x=rng.randrange(0,150);y=rng.randrange(10,60)
        p.rect(x,y,rng.randrange(4,34),1,'#f2acac')
        if i<9:p.rect(x+6,y-2,10,2,'#e998ac')
    for y,c in [(81,'#c27886'),(98,'#966082')]:
        for x in range(-3,159,10):
            p.rect(x,y-rng.randrange(0,18),10,30,c)
    # Clock tower, flocks, glowing windows.
    p.box(0,93,164,138,'#714873')
    for row in range(3):
        for k in range(16):
            p.rect(10*k+1,98+row*12,6,8,'#ffae6e'if (k+row)%5 else '#a86d80',BLUE)
    p.rect(22,72,27,45,'#955077',BLUE)
    p.poly([(19,74),(35,55),(52,74)],'#714672',BLUE)
    p.line([(36,58),(36,49)],'#7b4b6a',1)
    p.circle(35,86,10,'#ffd992',BLUE,1)
    p.line([(35,79),(35,86),(40,88)],'#81446c',2)
    for x,y in [(53,32),(63,26),(69,37),(123,24)]:
        p.line([(x-3,y),(x,y+2),(x+2,y-1)],'#844b71')
    p.rect(0,0,270,7,'#283262',BLUE,1);p.rect(0,5,270,1,'#6d65a6')
    for x in (2,77,153):
        p.rect(x,0,5,133,'#2c3f6f',BLUE,1);p.rect(x+1,1,1,126,'#ba8c9b')
    p.rect(0,59,162,4,'#44446c',BLUE)
    p.rect(0,122,189,59,'#384c71',BLUE,2)
    p.rect(0,122,157,4,'#e39578')
    p.rect(0,130,158,1,'#597d94')
    for x in range(4,158,14):
        p.line([(x,136),(x,161)],'#293654')
    for a in range(3):
        x=10+51*a
        p.poly([(x,8),(x+4,8),(x+29,58),(x+25,58)],'#f7b896')
    # Bell and half-open classroom door.
    p.box(150,0,269,185,'#5276a0',BLUE,2);p.rect(152,3,115,2,'#a7a9c8')
    p.box(166,9,267,177,'#b57b52',BLUE,3)
    p.box(172,15,264,177,'#623944',BLUE,1)
    p.box(176,17,263,167,'#f79362')
    p.box(176,17,263,105,'#ffe89c')
    p.rect(176,88,89,17,'#ffc478')
    p.rect(176,104,89,5,'#b65548',BLUE)
    for x in [178,256]:
        p.rect(x,22,6,66,'#ffbd75')
    p.rect(191,36,56,25,'#ffbb66','#f3a359')
    for i in range(4):p.rect(194+i*13,40,11,15,'#ffe99a')
    # Height chart & blue wall trim.
    p.box(149,8,169,48,'#87cbd1',BLUE,1)
    p.rect(153,13,13,19,'#3f749f')
    p.rect(156,21,7,7,'#f7eba8')
    p.rect(158,15,4,9,'#ffda7a')
    p.rect(155,35,9,2,'#3e6388')
    p.rect(155,40,5,2,'#3e6388')
    # Bulletin cord with visual mementos.
    p.line([(0,10),(45,18),(89,19),(152,7)],'#352b55',2)
    for x,y in [(22,15),(77,19),(133,10)]:
        p.rect(x-6,y,13,14,'#ffe7b2','#7d5369')
        p.rect(x-4,y+2,10,8,'#605799')
        p.poly([(x-4,y+9),(x+1,y+4),(x+5,y+9)],'#ff9986')
        p.rect(x-1,y-2,3,5,'#bf6632',BLUE)
    # Houseplant in silhouette.
    for x,y in [(8,107),(17,100),(27,107),(32,114),(11,123)]:
        p.line([(16,141),(x,y)],BLUE,2)
        p.oval(x,y,5,8,'#214760',BLUE)
        p.oval(x-2,y-2,3,6,'#407f84')
        p.line([(x+1,y-4),(x+1,y+4)],'#efbf85',1)
    p.poly([(2,138),(31,138),(26,154),(7,154)],'#d4604a',DARK,2)
    p.rect(1,134,31,7,'#ff9855',DARK,2)
    return im
@lru_cache(maxsize=1)
def panel():
    im=sprite(91,171);p=Pen(im)
    p.box(0,0,90,170,'#924b4a',DARK,2)
    p.rect(2,3,82,5,'#ec9656')
    p.box(7,6,84,87,'#cd7748',DARK,2)
    p.box(12,11,80,82,'#503354',DARK,2)
    p.box(16,15,77,79,'#4779ac')
    p.poly([(17,15),(47,15),(17,52)],'#70b3d3')
    p.poly([(17,57),(53,15),(60,15),(17,64)],'#70b3d3')
    p.rect(2,1,3,169,'#e38a59')
    p.box(12,100,80,161,'#b86042',DARK,1)
    p.box(15,103,78,157,'#ad5845')
    p.circle(12,96,8,'#e3843f',DARK,2)
    p.oval(11,94,6,5,'#ffca59','#77334a')
    p.rect(8,91,5,2,WHITE)
    return im
def teacher(p,x,y,mode,d):
    h=p.at(x,y)
    # jacket and book
    h.round(-24,20,27,95,15,'#315b87',BLUE,2)
    h.poly([(-15,20),(14,20),(2,44)],'#ffffe5',DARK)
    for i in (45,55,65):h.circle(2,i,1,'#ffdf79')
    h.line([(-15,37),(-21,65),(-8,76)],DARK,14)
    h.line([(-15,37),(-21,65),(-8,76)],'#447c9d',10)
    h.rect(3,44,23,33,'#d04e39',DARK,2)
    h.rect(6,45,17,3,'#fbe7c1');h.rect(8,53,12,5,'#fff18f')
    h.oval(22,64,5,6,'#ffbe8c',DARK,1)
    h.oval(-11,70,6,6,'#ffbe8c',DARK,1)
    # tied hair, round glasses
    h.circle(17,-26,15,'#37263d',BLUE,2)
    h.arc(17,-25,12,12,239,85,'#975067',2)
    h.rect(6,-24,18,5,'#ffd547',DARK)
    h.oval(0,-1,29,30,'#382033',BLUE,2)
    h.oval(-1,1,26,26,'#ea895c',DARK,2)
    h.oval(-2,1,25,24,'#ffd7a4')
    h.poly([(-29,5),(-27,-15),(-22,-24),(-15,-28),(10,-29),(24,-21),(29,-2),(25,15),(19,6),(16,-7),(7,-17),(-3,-9),(-21,-4),(-25,5)],'#4b283a',BLUE,2)
    h.line([(-21,-14),(-13,-20),(-6,-22)],'#aa5261',2)
    h.oval(25,7,5,6,'#ffbf86',DARK)
    h.circle(25,13,2,'#ffdb60',DARK)
    for s in (-1,1):
        cx=11*s-3;h.oval(cx,4,10,9,'#ffeac5',DARK,2)
        eye(h,cx-1,4,4,5,mode,(-1,0),-s)
        h.oval(cx+4*s,14,4,2,'#fe987e')
        h.line([(cx-6,-7-d*s),(cx+1,-8+d*s)],BLUE,1)
        h.rect(cx-6,0,2,2,'white')
    h.line([(-5,3),(-1,3)],INK,2)
    if mode=='happy':h.arc(-2,16,5,4,10,160,DARK,2)
    elif mode=='dot':h.oval(-3,18,3,3,'#ed6b53',DARK,1)
    else:h.line([(-6,18),(-3,17),(1,18)],DARK,2)

def face(p,x,y,mood,side,slant):
    d=p.at(x,y)
    # cropped navy hair, individual layered tufts, pale orange edge light
    d.oval(0,-2,56,53,'#312145',INK,3)
    d.oval(0,11,52,43,'#e77854',BLUE,3)
    for k in (-1,1):
        d.oval(50*k,16,10,11,'#fb946e',BLUE,2)
        d.oval(52*k,15,5,6,'#ffcd9b');d.oval(52*k,17,3,3,'#e87860')
    d.oval(-1,10,49,41,'#ffcd99');d.oval(-5,6,44,41,'#ffdaac')
    d.poly([(-49,7),(-54,1),(-56,-21),(-50,-35),(-55,-42),(-39,-42),(-32,-54),(-20,-53),(-22,-64),(-7,-57),(7,-66),(11,-55),(25,-57),(39,-47),(44,-42),(56,-41),(51,-30),(56,-17),(55,0),(49,13),(45,-5),(33,-11),(37,-3),(23,-7),(12,-14),(11,-6),(-7,-10),(-15,-15),(-19,-8),(-29,-4),(-25,-13),(-39,-8),(-45,2),(-46,13)],'#37233e',BLUE,3)
    d.poly([(-50,-21),(-46,-33),(-48,-39),(-36,-38),(-30,-49),(-16,-49),(-17,-57),(-5,-53),(5,-59),(7,-51),(23,-53),(39,-42),(45,-37),(51,-38),(46,-29),(51,-15),(37,-25),(28,-27),(34,-18),(20,-25),(3,-28),(-4,-24),(-15,-27),(-30,-21),(-28,-29)],'#60304a')
    d.line([(-51,-19),(-44,-31),(-46,-37),(-34,-37),(-26,-47),(-16,-48)],'#df7050',3)
    d.line([(-39,-24),(-29,-36),(-18,-39)],'#a54447',2)
    d.line([(-10,-43),(3,-45),(11,-42)],'#a54951',2)
    d.rect(-21,-36,9,3,'#f3995d');d.rect(-26,-32,6,2,'#ffc87a');d.rect(20,-37,8,2,'#975067')
    d.line([(33,-12),(43,-19)],'#f3ce39',3)
    d.line([(36,-9),(46,-16)],'#7dead4',2)
    for k in (-1,1):
        d.oval(k*34,25,9,5,'#ff9773')
        for n in [-4,0,4]:d.line([(k*34+n,24),(k*34+n-1,26)],'#ee6359',1)
        d.line([(k*22-7,-2+k*slant),(k*22+5,-4-k*slant)],'#61374a',3)
        eye(d,k*23,12,8,11,mood,(side,.55),-k,'#9d5953')
    d.rect(-2,21,3,2,'#db7658')
    if mood in ('happy','love'):
        d.oval(0,32,9,7,'#89283b',DARK,2)
        d.rect(-6,27,12,3,'#fff9e6');d.oval(0,35,5,2,'#ff7368')
    elif mood=='shut':
        d.oval(0,32,5,4,'#a73c43',DARK,1)
        d.circle(10,35,4,'#91d5eb',BLUE);d.rect(9,32,2,1,WHITE)
    elif mood in ('sad','shock','dot'):
        d.oval(-1,32,6,6,'#9e323c',DARK,2);d.oval(-1,35,3,2,'#ff7265')
    else:d.arc(0,26,8,5,24,136,DARK,2)
def fist(p,x,y,pen=False):
    t=p.at(x,y)
    if pen:
        t.line([(-11,-26),(14,20)],BLUE,6)
        t.line([(-11,-25),(12,17)],'#ffb64b',3)
        t.line([(-11,-26),(-9,-22)],'#fa5d7e',3)
        t.line([(12,17),(14,19)],'#fff1bc',2)
    t.oval(0,0,11,10,'#f08967',DARK,2)
    t.oval(-1,-2,9,7,'#ffcd98')
    for k in [-3,2]:t.line([(k,2),(k,6)],'#c8604c',1)
    t.oval(6,-4,4,4,'#ffd39b')

@lru_cache(maxsize=12)
def comic(style=0):
    im=sprite(101,63);p=Pen(im,50,30)
    c,lo,hi=[('#ed343d','#a51c41','#ff8a39'),('#008e9b','#105582','#52dfbb'),('#8346e1','#49268d','#de6ed2'),('#da3e6b','#852052','#ff8782'),('#ed343d','#a51c41','#ff8a39')][style]
    p.poly([(-45,-27),(-23,-27),(-8,-23),(0,-18),(9,-24),(23,-27),(45,-27),(43,19),(22,20),(0,26),(-26,21),(-43,20)],CREAM,DARK,2)
    p.poly([(-48,-23),(-30,-23),(-7,-20),(0,-17),(21,-22),(47,-23),(44,23),(19,24),(0,29),(-23,24),(-45,23)],lo,BLUE,3)
    for s in (-1,1):
        p.poly([(s*3,-15),(s*23,-19),(s*44,-20),(s*41,18),(s*23,18),(s*3,24)],c)
        p.poly([(s*3,18),(s*42,-12),(s*41,9),(s*4,22)],hi)
        p.line([(s*5,-17),(s*24,-21),(s*44,-22)],'#ffb374')
    p.line([(0,-16),(0,25)],DARK,2)
    p.rect(-37,-12,22,4,CREAM)
    p.rect(-37,-5,13,2,'#ffeda2');p.rect(-37,1,21,2,'#ffeda2')
    p.rect(-34,9,13,6,WHITE,BLUE);p.rect(-31,10,2,4,BLUE);p.rect(-26,11,1,3,BLUE)
    q=p.at(23,0)
    q.poly([(-15,-4),(-8,-5),(-6,-14),(1,-9),(12,-13),(10,-5),(17,-1),(11,4),(13,12),(4,10),(-2,16),(-6,10),(-15,11),(-12,4)],SUN,'#833652')
    q.poly([(2,-12),(-8,1),(-2,1),(-4,12),(9,-3),(3,-2),(6,-12)],'#fffdef',DARK,2)
    return im
def glasses(p,x,y):
    q=p.at(x,y)
    for s in (-1,1):
        q.round(s*23-15,-12,s*23+15,12,7,None,BLUE,3)
        q.line([(s*23-10,-5),(s*23-5,-9)],WHITE,2)
    q.line([(-8,-4),(8,-4)],BLUE,3)
def swish(p,x,y,r):
    for i in range(3):p.arc(x,y,r+i*4,r+i*4,205+i*17,38,'#ffeba1',2)
def paperplane(p,x,y):
    q=p.at(x,y)
    q.poly([(-26,2),(29,-15),(9,16),(-4,7),(-15,14),(-13,5)],'#fff7db',BLUE,2)
    q.poly([(-13,5),(23,-12),(-3,7),(-13,11)],'#83baf0',BLUE,1)
    q.line([(-5,6),(9,14)],'#f2a380',2)
def table(im):
    p=Pen(im);p.rect(0,156,270,58,'#cd7943',BLUE,2)
    p.rect(0,159,270,33,'#ffb555')
    p.rect(0,160,270,2,'#ffe796')
    p.rect(0,187,270,3,'#e68b42')
    p.rect(0,192,270,3,'#ffd16d')
    p.rect(0,197,270,2,BLUE)
    p.rect(0,199,270,6,'#993d35');p.rect(0,205,270,8,'#592c3c')
    for j in [3,39,72,144,208,258]:
        p.rect(j,179+j%11,30,1,'#ee8c45')
        p.rect(j,166,27,1,'#eb8b4a')
        p.rect(j,201,24,1,'#d6723c')
    for j,c in enumerate(['#3db8a5','#ee4d5b','#3c77b1']):
        x=239-j*4;y=179-j*10
        p.rect(x-23,y-10,57,12,c,BLUE,2)
        p.rect(x-17,y-7,49,6,CREAM,BLUE,1)
        p.rect(x+8,y-6,6,10,'#ef4375',DARK)
    p.oval(18,181,17,4,'#bd7146')
    for x,y,c in [(8,141,'#ef5960'),(13,134,SUN),(21,136,'#64e3ee'),(29,144,SUN)]:
        p.line([(x,y),(17,170)],BLUE,5);p.line([(x,y+1),(17,168)],c,3)
    p.poly([(3,151),(31,151),(28,179),(7,179)],'#215680',BLUE,2)
    p.rect(8,155,14,22,'#45b6c6');p.rect(8,155,3,18,'#80f5e3')
    p.star(18,165,6,CREAM)
def textbook(p,x,y):
    q=p.at(x,y)
    for s in [-1,1]:
        q.poly([(0,2),(s*11,-1),(s*40,-2),(s*50,20),(s*13,21),(0,24)],'#458cba',BLUE,2)
        q.poly([(s*2,2),(s*10,-2),(s*39,-2),(s*47,16),(s*11,16),(s*2,20)],'#fff5d4',DARK)
        for i in range(3):
            q.line([(s*10,3+i*4),(s*(35+i),2+i*4)],'#b78c69')
        q.rect(8 if s==1 else -18,12,9,2,'#dc775e')
def paper(p,x,y):
    q=p.at(x,y)
    q.rect(-24,-26,49,52,CREAM,BLUE,2)
    q.rect(-18,-21,26,3,'#7284aa')
    q.rect(-18,-15,34,1,'#978997')
    for y0 in range(-9,21,6):q.rect(-17,y0,30,1,'#bc9d8b')
    q.arc(0,0,18,12,-18,335,'#f3354b',2)
    q.line([(-12,-4),(-10,-6),(-10,5)],'#f3354b',2)
    for k in (-3,7):q.oval(k,0,4,6,None,'#f3354b',2)
    q.line([(10,13),(14,19),(22,8)],'#e82d4b',2)

def stage(st):
    t=st.t;r=st.r%5;a=st.p;win=st.kind=='win';late=st.kind=='late'
    im=room().copy();p=Pen(im)
    for j in range(14):
        x=(11+j*41+t*6)%159;y=(9+j*19+t*10)%140
        if j%5==0:p.star(x,y,1+sin(t*6+j)*1.5,'#ffe89c',WHITE)
        else:p.dot(x,y,'#ffeb9f')
    op=(smooth(a)if st.kind=='early' else 1.)
    if late and not st.final:op*=1-smooth((a-.72)/.3)
    tx=R(221-9*op);ty=R(81+2*sin(6*t)-10*op)
    mode='happy'if win or (late and r==4)else 'dot'if late else 'normal'
    teacher(p,tx,ty,mode,0 if win else 1)
    if late and r==4:
        put(im,comic(r),tx-1,ty+48,.64,6)
        p.oval(tx-26,ty+53,5,6,'#ffce8b',DARK)
        p.oval(tx+23,ty+51,5,6,'#ffce8b',DARK)
    if late and r<4:exclaim(p,tx-28,ty-30)
    elif win or (late and r==4):p.heart(tx-27,ty-23,6+sin(t*9))
    gate=R(221+42*op)
    im.paste(panel(),(gate,13),panel())
    p.rect(266,12,5,150,'#8e413e',DARK,2)
    p.rect(165,8,104,7,'#d67953',DARK,2)
    p.rect(166,17,7,140,'#eb8952',DARK,2)
    hide=1 if win else (1-smooth(a/.25)) if late else smooth((a-.78)/.22)
    lift=sin(pi*clamp(a*1.65)) if late else 0
    x=R(99+2*sin(t*7)+5*hide)
    y=R(87+3*sin(t*7.854)+7*hide-lift*6)
    p.round(x-54,y+36,x+54,191,20,'#1f4460',BLUE,3)
    p.oval(x,164,51,44,'#e87538',DARK,3)
    p.oval(x,158,46,38,'#ffbe37')
    p.poly([(x-36,133),(x-14,134),(x+5,155),(x+25,136),(x+38,138),(x+15,157),(x+3,170)],'#e6642c',DARK,2)
    p.line([(x+7,144),(x+7,170)],CREAM,3)
    mood=['normal','shut','normal','happy','happy'][r]if win else ['dot','shock','happy','sad','love'][r]if late else 'normal'
    if st.kind=='early' and .44<a<.51:mood='blink'
    face(p,x,y,mood,1 if a>.58 else -.1,0 if win else 1)
    if not late and a>.59 and not win:p.drop(x+46,y-11,7)
    if win and r==2:glasses(p,x,y+12)
    if late:
        if r==2:
            rr=R(7+12*lift)
            p.circle(x+12,y+22,rr,'#9edde8',BLUE,2)
            p.arc(x+12,y+22,rr-4,rr-4,194,89,WHITE,3)
        if r<4:p.drop(x+50,y-16,6)
    table(im)
    textbook(p,x,161)
    # bent sweater sleeves stay connected to the hands on the desk
    for d0 in [-1,1]:
        if win and r==3 and d0==1:continue
        xx=x+d0*43
        dx=R((1 if d0>0 else -1)*6)
        p.line([(x+d0*39,y+44),(xx+dx,156),(xx,165)],DARK,19)
        p.line([(x+d0*39,y+44),(xx+dx,156),(xx,165)],'#e87331',15)
        p.line([(x+d0*39,y+44),(xx+dx,154),(xx,162)],'#ffbb35',11)
        p.line([(xx-7,159),(xx+7,159)],'#ffec9f',3)
    if win:
        rays(p,x,y+17,80,75,a,'#fffdb0','#68efcf',r,10)
        if r==0:
            delta=R(10*a+2*sin(14*a))
            p.line([(x-31,174),(x-27,175),(x-23+delta,174)],'#42446f',1)
            fist(p,x-37+delta,155+2*sin(13*a),True);fist(p,x+36,169)
        if r==1:
            for s in [-1,1]:fist(p,x+38*s,157)
            for j in range(3):
                p.arc(x+18,y+28,13+j*5,12+j*6,314,87,'#fff5bf',2)
        if r==2:
            fist(p,x-29+3*sin(11*a),156+sin(10*a),True);fist(p,x+39,166)
            p.star(x+33,y+2,10,'#fff9cd','white')
            p.star(x+48,y-13,6,'#ffe15c',WHITE)
        if r==3:
            p.line([(x+40,157),(x+60,133),(x+59,90)],DARK,19)
            p.line([(x+40,157),(x+60,133),(x+59,90)],'#ffbc3d',14)
            fist(p,x+59,83);fist(p,x-31,166)
        if r==4:
            paper(p,x,154);fist(p,x-26,159);fist(p,x+27,159)
    else:
        cy=R(137+4*sin(t*6)+hide*26)
        turn=4*sin(t*7);cx=x
        if late and r in (1,2,4):cy=153
        if late and r==0:turn=177+6*sin(a*8)
        if late and r==3:
            put(im,comic(r),x-4,y-29,.88,9*sin(t*8));fist(p,x-41,167);fist(p,x+41,167)
            swish(p,x-36,y-25,16)
        else:
            put(im,comic(r),cx,cy,.99-.14*hide,turn)
            fist(p,cx-40,cy+8);fist(p,cx+41,cy+8)
        if late:
            if r==1:
                u=smooth(min(1,a/.93))
                paperplane(p,128+97*u,119-66*sin(u*1.85))
                swish(p,125+90*u,127-56*sin(u*1.85),11)
            elif r==0:question(p,x-57,y+39)
            elif r==4:
                p.heart(x+48,y-13,8);p.star(x-50,y+30,7,SUN,WHITE)
    return im
