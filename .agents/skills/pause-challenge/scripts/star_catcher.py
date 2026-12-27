"""Celestial observatory. Draw stars and a bunny air courier without image assets."""
from pixel import *

RIM='#1f1641'
VANILLA='#fff8eb'
GOLD='#ffcd56'
CYAN='#87fdff'
W,H=270,214
SWATCH=[('#fff98e','#ffbf21','#e97327'),('#d5fffe','#53e7f8','#498bfd'),
        ('#fff19c','#ff8550','#f13757'),('#ffe4f8','#ff82cc','#b646cc'),
        ('#fffaab','#ffd13b','#f67d47')]

@lru_cache(maxsize=1)
def space():
    im=grad(W,H,[(0,'#100d42'),(35,'#211f66'),(79,'#4e3bb3'),(114,'#bb6ccd'),(148,'#ffae9a'),(213,'#473da5')])
    p=Pen(im);rng=random.Random(99)
    # Northern lights are several irregular, feathered ribbons.
    for x in range(W):
        y=R(29+18*cos(x*.038)+14*sin(x*.017))
        for j in range(45):
            h=y-j
            if h<0:break
            c=blend('#5e60d7','#57efe9',(.5+.5*sin(.022*x)))
            im.putpixel((x,h),blend(im.getpixel((x,h)),c,(.31+.08*sin(.25*x))*(1-j/45)**2))
    for n in range(310):
        x=rng.randint(1,268);y=rng.randint(0,143)
        p.dot(x,y,rng.choice(['#95b4ff','#776ac9','#ffdbff','#66c0db','#fff5d2']))
    for x,y in [(96,27),(145,86),(60,51),(42,36),(222,16),(233,69),(118,40),(98,5),(26,28)]:
        p.star(x,y,3,'#ffe2ad',WHITE)
    for x,y,rx,col in [(9,93,8,'#fbbe8a'),(179,69,7,'#e69fe6'),(261,77,13,'#6d9ad6')]:
        p.oval(x,y,rx+6,4,None,col,2)
        p.circle(x,y,rx,'#775bc0','#3f3786',1)
        p.arc(x,y,rx-2,rx-2,116,140,col,2)
        p.arc(x,y-1,rx+5,5,10,160,col,2)
    shade(im,225,37,55,'#5abafa',.4);shade(im,225,37,42,'#fff291',.52)
    # Far observation tower
    for x,y in [(15,122),(242,103),(222,123),(192,131),(56,120)]:
        p.rect(x-8,y,17,38,'#574492',RIM,1)
        p.poly([(x-11,y),(x,y-15),(x+11,y)],'#363377',RIM)
        p.line([(x-9,y-1),(x,y-14)],'#fd95aa',2)
        p.rect(x,y-20,1,6,'#feacb7');p.dot(x,y-21,'#ffe896')
        for yy in (y+4,y+13,y+22):
            p.rect(x-5,yy,3,6,'#ffcb66');p.rect(x+2,yy,3,6,'#ff975f')
    return im
@lru_cache(maxsize=9)
def cloudbank(v):
    rng=random.Random(27+v)
    a=sprite(540,101);p=Pen(a)
    rim,shadow,main,edge=[('#64409f','#994fae','#dc83cd','#febbc2'),
                          ('#3e368b','#664cbb','#a588eb','#ffe2e9'),
                          ('#261e62','#45399b','#695ec7','#cfaff6')][v]
    p.box(0,39,539,100,main)
    specs=[]
    for i in range(-20,295,12):
        r=rng.randrange(9,25);specs.append((i,37-rng.randrange(0,12),r))
    for dx in (0,270):
        for x,y,r in specs:p.circle(dx+x,y,r,edge,rim,1)
    for dx in (0,270):
        for x,y,r in specs:p.circle(dx+x,y+3,r,main)
        for x,y,r in specs:p.circle(dx+x,y+13,r-1,shadow)
        for x,y,r in specs:
            p.circle(dx+x,y+26,r+1,rim)
            p.rect(dx+x,y+26,13,60,rim)
            if x%3:p.rect(dx+x,y+13,5,1,main)
    return a
@lru_cache(maxsize=8)
def moon(face='normal'):
    im=sprite(65,65);p=Pen(im,32,32)
    p.circle(0,0,28,'#e78151',RIM,2)
    p.circle(0,-1,26,'#ffc95e')
    p.circle(-2,-3,24,'#ffef9c')
    p.arc(0,-1,24,24,194,121,WHITE,2)
    p.circle(-15,-11,4,'#ffd574');p.circle(-10,-17,2,'#ffce71')
    p.oval(15,12,4,2,'#ffe48d')
    for s in (-1,1):
        p.oval(s*14,6,5,3,'#ffab76')
        eye(p,s*8,0,3,4,face,(-.5,0),-s)
    p.arc(0,4,4,4,10,160,INK,2)
    return im
@lru_cache(maxsize=6)
def star(variant):
    light,main,shade1=SWATCH[variant]
    im=sprite(65,65);p=Pen(im,32,32)
    def vec(radius,x,y):
        a=[]
        for i in range(10):
            th=(i/10-.25)*TAU;r=radius*(.54 if i%2 else 1)
            a.append((x+cos(th)*r,y+sin(th)*r))
        return a
    p.poly(vec(31,0,2),RIM)
    p.poly(vec(28,0,2),shade1)
    p.poly(vec(27,0,-1),RIM)
    p.poly(vec(24,0,-1),main)
    p.poly(vec(20,-1,-2),light)
    p.poly([(-17,-7),(-7,-9),(0,-21),(-2,-5)],WHITE)
    p.line([(7,-9),(16,-7)],WHITE,2)
    for s in [-1,1]:
        p.oval(s*6,0,2,4,RIM)
        p.oval(s*10,5,3,1,'#ff8077')
        p.dot(s*6,-2,WHITE)
    p.arc(0,3,3,3,12,156,RIM,1)
    return im

def glowing(im,variant,x,y,scale,turn,ts):
    light,main,col=SWATCH[variant]
    shade(im,x,y,47*scale,main,.68)
    put(im,star(variant),x,y,scale,turn)
    p=Pen(im)
    for i in range(4):
        f=TAU*i/4+.5+.18*sin(8*ts)
        p.star(x+30*scale*cos(f),y+29*scale*sin(f),2+2*sin(i+ts*9)**2,light,WHITE)
def airship(im,xx,yy,sw):
    p=Pen(im,xx,yy)
    # brass and walnut hull with gold star monogram
    p.poly([(-96,-3),(96,-3),(88,24),(62,39),(-53,40),(-86,25)],'#302951',RIM,3)
    p.poly([(-89,2),(91,2),(85,20),(61,33),(-51,33),(-80,20)],'#ab5148')
    p.poly([(-84,0),(85,0),(76,13),(28,20),(-38,18)],'#e9824a')
    for x in range(-69,82,23):
        p.line([(x,3),(x-7,20)],'#713344',2)
        p.circle(x-3,9,3,'#fdcc61',RIM)
    p.rect(-95,-1,190,7,'#824251',RIM,2);p.rect(-93,0,185,3,'#fcb855')
    for h,s in [(36,-1),(51,1)]:
        p.oval(h*s,19,10,9,'#f8ac4e',RIM,2)
        p.circle(h*s,19,6,'#5cc2df',RIM,2)
        p.rect(h*s-3,16,3,3,WHITE)
    p.line([(-73,24),(-27,31),(27,31),(75,22)],'#f6ac54',2)
    for s in (-1,1):
        wing=p.at(84*s,4)
        poly=lambda pts:[(s*x,y)for x,y in pts]
        wing.poly(poly([(0,-6),(46,-24+sw),(44,-10),(36,-4),(38,2),(28,8),(27,12),(12,17),(0,16)]),'#7d83d8',RIM,3)
        wing.poly(poly([(3,-4),(43,-20+sw),(40,-12),(14,2),(34,-4),(31,1),(16,8),(25,8),(15,13),(4,12)]),'#fff8e5')
        wing.circle(2,4,9,'#ec9851',RIM,2);wing.circle(1,3,5,'#ffde70')
        wing.circle(1,3,2,'#f68770',RIM)
    put(im,star(0),xx,yy+16,.62,0)
def goggles(p):
    p.round(-43,-31,43,-13,7,'#653347',RIM,2)
    p.round(-11,-31,11,-24,4,'#ffda6c',RIM,2)
    for x in [-21,21]:
        p.oval(x,-31,19,14,'#c7613b',RIM,2)
        p.oval(x,-33,17,12,'#ffbf49')
        p.oval(x,-33,14,10,'#206fa5',RIM,2)
        p.oval(x,-31,12,7,'#38afda')
        p.oval(x-2,-30,10,5,'#77edee')
        p.arc(x,-33,15,10,206,96,'#fff0ae',2)
        p.line([(x-9,-32),(x-5,-38),(x-2,-38)],WHITE,2)
        p.line([(x+1,-32),(x+5,-37)],WHITE,2)

def bunny(im,x,y,t,mood,wob):
    p=Pen(im,x,y)
    # scarf in two wind-blown tails
    for i in range(2):
        sw=R(sin(t*11+i*3)*6)
        p.poly([(-21,30),(-43,26+i*4),(-65,15+i*22+sw),(-78,18+i*24+sw),
                (-68,25+i*19+sw),(-77,33+i*21+sw),(-60,31+i*21+sw),(-31,47)],'#cd2957',RIM,2)
        p.line([(-27,34),(-49,31+i*4),(-65,20+i*21+sw)],'#ff7664',4)
    p.oval(3,60,37,31,'#e6a554',RIM,3)
    p.oval(4,57,30,27,'#ed7755')
    p.line([(8,43),(8,70)],'#732e49',2)
    p.line([(14,44),(14,65)],'#ffda85',2)
    p.round(-29,24,33,51,9,'#a51f55',RIM,3)
    p.round(-26,24,29,45,7,'#ee3b62')
    p.rect(-12,44,37,3,'#ff9770')
    p.circle(11,49,8,'#ffbf33',RIM,2);p.star(11,49,5,'#fff6af')
    # Articulated ears hinge at the skull; kept above the goggles at all times.
    for i in (-1,1):
        base=19*i-6
        shape=sprite(43,80);q=Pen(shape,21,39)
        q.oval(0,1,16,37,'#bd9dde',RIM,3)
        q.oval(-1,-1,14,33,VANILLA)
        q.oval(-1,1,8,26,'#fd96b1')
        q.oval(-1,-5,6,17,'#ffb5b5')
        q.line([(-10,-12),(-10,-19)],'#ffffff',2)
        ang=37+8*sin(t*7)+wob*10 if i==-1 else 9+8*sin(t*7-.5)+wob*6
        off=R(19*sin(ang*pi/180))
        put(im,shape,x+base-off,y-48+R((ang-14)/5),1,ang)
    p.oval(0,0,50,41,'#ceace5',RIM,3);p.oval(0,12,54,32,'#ceace5',RIM,3)
    p.oval(0,-2,47,37,'#f8e4f1')
    p.oval(0,10,51,31,'#f8e4f1')
    p.oval(0,0,45,36,VANILLA);p.oval(0,8,48,29,VANILLA)
    goggles(p)
    for i in (-1,1):
        p.oval(i*32,18,10,5,'#ff9ba1')
        for xx in [-3,1,4]:p.line([(i*32+xx,17),(i*32+xx-1,20)],'#ee727f')
        eye(p,i*21+4,5,9,13,mood,(1,-.6),-i,'#8142ab')
    p.poly([(1,14),(9,14),(6,18),(4,18)],'#e6587b',INK,1)
    if mood in ('dot','shock','sad'):
        p.oval(5,24,5,5,'#962049',RIM,2);p.oval(5,26,2,1,'#ffa29f')
    else:
        if mood in ('happy','love'):
            p.oval(5,23,5,6,'#cc436c',RIM,2)
            p.rect(3,25,5,2,'#ff9aa2')
        smile(p,5,17,4)
    if mood in ('sad','shock'):p.drop(39,-8,6)

def bowl(p,x,y,lit):
    b=p.at(x,y)
    b.poly([(-37,0),(-31,18),(-18,29),(18,29),(31,18),(37,0)],'#ac5260',RIM,3)
    b.poly([(-33,4),(-23,20),(17,24),(29,12),(31,5)],'#e69543')
    b.rect(-19,21,39,5,'#92434e',RIM)
    b.rect(-29,9,57,7,'#b85b37')
    for x in range(-22,26,9):
        b.line([(x,7),(x-3,18)],'#ffcc6a',3)
        b.line([(x-1,8),(x+4,18)],'#b13840',2)
    b.round(-39,-5,39,6,5,'#82538c',RIM,2)
    b.rect(-35,-3,71,5,'#4ef1be' if lit else '#7edee8')
    b.rect(-34,-2,68,2,WHITE)
    b.circle(0,14,12,'#dd6337',RIM,2)
    b.circle(0,13,9,'#ffd352')
    b.star(0,12,8,'#fffbd9')

def star_win(im,r,x,y,t,a):
    p=Pen(im)
    if r in [0,1,2,4]:
        if r==1:
            for j in range(6):
                ang=j*TAU/6
                cx=x+cos(ang)*38;cy=y+sin(ang)*31
                for k in range(3):
                    wy=k*pi/3;u=cos(wy)*5;v=sin(wy)*5
                    p.line([(cx-u,cy-v),(cx+u,cy+v)],CYAN,2)
        if r==2:
            for j in range(11):
                ang=TAU*j/11+t*.9
                p.line([(x+31*cos(ang),y+31*sin(ang)),(x+39*cos(ang),y+39*sin(ang))],'#ffb94c',3)
        glowing(im,r,x,y,1.15+.05*sin(a*pi),0,t)
    else:
        for s in (-1,1):glowing(im,3 if s==1 else 0,x+16*s,y+5,.77,-8*s,t)
    rays(p,x,y,61,52,a,WHITE,SWATCH[r][0],r,18)
def hot_hair(p,x,y):
    h=p.at(x,y)
    for i in range(10):
        dx=R(-41+9*i);dy=R(-30-23*sin(pi*i/9))
        h.circle(dx,dy,15,'#3c2547',RIM,2)
    for i in range(9):
        dx=R(-35+9*i);dy=R(-30-19*sin(pi*i/8))
        h.circle(dx,dy,14,'#412444')
        h.arc(dx,dy,10,12,203,56,'#a75b5a',2)
    for j in range(4):
        dx=-29+j*20
        h.line([(dx,-48),(dx+6,-55),(dx,-63),(dx+4,-71)],'#ecebff',2)
    for dx in [-17,27]:
        h.oval(dx,18,9,3,'#815062')
def crown(p,x,y):
    s=p.at(x,y)
    s.poly([(-25,4),(-29,-23),(-12,-12),(0,-31),(12,-12),(29,-23),(25,4)],'#f48e30',RIM,2)
    s.poly([(-21,0),(-25,-18),(-10,-9),(0,-26),(11,-9),(25,-18),(21,0)],'#ffdf4c')
    s.round(-24,-2,24,7,3,'#ffb64c',RIM,2)
    s.rect(-20,0,40,2,WHITE)
    for dx,dy in [(-28,-23),(0,-30),(28,-23)]:
        s.circle(dx,dy,4,'#ffe474',RIM)
    s.poly([(0,-14),(6,-7),(0,2),(-6,-7)],'#ff548e',RIM)
    s.star(-2,-10,3,WHITE)

def stage(st):
    t=st.t;r=st.r%5;a=st.p;win=st.kind=='win';late=st.kind=='late'
    im=space().copy();p=Pen(im)
    for i,(x,y)in enumerate([(71,12),(150,17),(205,63),(247,67),(216,94),(120,46),(16,54),(11,84),(57,66),(135,61),(250,13)]):
        n=i%4;fx=(x-4*t*(n+1))%270
        p.star(fx,y+sin(i+t*3)*2,2+1.6*sin(i+t*6.28),['#ffeab9','#b3fff7','#ffbece'][i%3],'white')
    mx=224;my=41+R(3*sin(t*3.14))
    put(im,moon('happy'if win or (late and r==4) else 'normal'),mx,my,.94)
    for i,(v,y) in enumerate([(12,109),(24,132),(51,158)]):
        bank=cloudbank(i);im.paste(bank,(-int(t*v)%270-270,y+R(2*sin(t*3+i))),bank)
    tilt=sin(t*TAU*1.25)
    lift=(smooth((a-.58)/.42)if not win and not late else 1 if win else 1-smooth(a/.48))
    bounce=sin(a*pi)if late else 0
    bx=R(85+3*sin(t*TAU*.625)-bounce*3)
    by=R(101+3*tilt+lift*6+4*bounce)
    mood='normal'
    if not late and not win and .14<a<.25:mood='blink'
    if win:mood=('happy','normal','happy','love','love')[r]
    if late:mood=('dot','shock','sad','shock','dot')[r]
    bunny(im,bx,by,t,mood,bounce)
    if late and r==1:
        ice=Pen(im,bx,by)
        shape=[(-60,-41),(-48,-58),(42,-58),(59,-45),(59,39),(39,53),(-46,53),(-60,43),(-60,-41)]
        ice.line(shape,'#26429e',8);ice.line(shape,'#44cfff',6);ice.line(shape,'#e0ffff',3)
        ice.poly([(-58,-39),(-46,-55),(-4,-55),(-57,-4)],'#9ddef3')
        ice.line([(-56,-18),(-23,-53)],'#efffff',4)
        ice.poly([(52,1),(32,42),(54,35)],'#6dabf6')
        ice.line([(38,30),(55,6)],'#c1ffff',4)
        ice.star(-52,-48,8,WHITE)
    if late and r==2:hot_hair(p,bx,by)
    if win and r==4:crown(p,bx,by-48)
    # Paws follow the basket, a little behind its momentum.
    cx=R(161+sin(t*5)*2);rim=R(147+tilt*2+lift*4+3*bounce)
    startx=[151,175,160,151,134][r]
    airship(im,124,173+R(tilt*2),R(tilt*7))
    p.line([(bx+20,by+55),(cx-33,rim+11)],RIM,22)
    p.line([(bx+20,by+55),(cx-33,rim+11)],'#fd7a5b',17)
    # Each star descends on its own curve; a tiny ghost spark forecasts its path.
    p.oval(cx,rim,38,9,'#7cb2c6',RIM,2);p.oval(cx,rim,34,7,'#292856')
    if not win and not late:
        progress=smooth(.02+.98*a)
        x=R(mix(startx,cx,progress)+[16,-13,9,-19,18][r]*sin(progress*pi))
        y=R(29+(rim-61)*a**1.69)
        phase=(1 if r%2 else -1)*(-.6+a)*38
        for k in range(12):
            yy=y-16-k*4
            xx=x+R(6*sin(t*8+k*.5)*(k/12))
            if yy>0:
                p.rect(xx-2,yy,4,4,SWATCH[r][2] if k%3==0 else SWATCH[r][1])
                if k%2==0:p.star(xx+9*(-1)**(k//2),yy-3,3,SWATCH[r][0])
        if r==3:
            for side in (-1,1):glowing(im,3 if side==1 else 0,x+16*side,y,.73,side*phase,t)
        else:glowing(im,r,x,y,.88+.16*a,phase,t)
        for side in (-1,1):
            qx=cx+side*30;qy=rim-19+R(3*sin(t*12))
            p.line([(qx-4,qy),(qx,qy+4),(qx+4,qy)],WHITE,2)
    elif win:
        star_win(im,r,cx,rim-16,t,a)
    else:
        flight=smooth(min(1,a/.45));h=sin(min(1,a/.45)*pi)*36
        # Once outside, the star is clear of the lip even on the first late frame.
        fx,fy=[(bx-47,by-56),(bx-38,by-19),(bx+32,by-51),(bx+4,by+5),(mx-5,my+17)][r]
        xx=mix(cx+15,fx,flight); yy=max(25,mix(rim-27,fy,flight)-h)
        if r==3:
            for side in (-1,1):
                glowing(im,3 if side==1 else 0,xx+21*side,yy,.55,side*(a*35-20),t)
        else:glowing(im, r,xx,yy,.72 if r in (1,2,4)else .81,15*sin(15*a),t)
        if r==4:p.heart(mx-30,my-8,6)
        if r==0:exclaim(p,bx+53,by-33)
        p.line([(cx+26,rim-31),(cx+35,rim-40)],'#fff5b0',2)
        p.line([(cx+32,rim-23),(cx+47,rim-26)],'#fff5b0',2)
    bowl(p,cx,rim,win)
    # A physical pivot fixes the net to the right wing. Only the nearer paw reaches it.
    p.line([(cx+35,rim+7),(204,176)],RIM,10)
    p.line([(cx+35,rim+7),(204,176)],'#c86234',6)
    p.circle(cx+35,rim+6,7,'#ffcd65',RIM,2)
    p.circle(cx+35,rim+6,3,'#5fb9dd',RIM)
    for x,y in [(cx-36,rim+10),(bx-22,by+59)]:
        p.oval(x,y,11,10,'#c897c0',RIM,2)
        p.oval(x-1,y-2,9,7,VANILLA)
        for dx in [-3,2]:p.line([(x+dx,y+1),(x+dx,y+4)],'#d9a9bd')
    return im
