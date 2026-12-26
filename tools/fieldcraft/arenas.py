"""Kalos arenas. Build the supporting structure around the playable
grid, including story-dependent links and return paths."""
import math
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np
from .habitation import carpet,doormat,PALETTES,INK,GOLD,PALE,clock
from .plan import cells,adjacent
from .kalos import (quarter,pin,marker,threshold,patch,poly,strip,oval,layout,place,
                     resident,signs,woods,rise,rail,lining)
from .districts import support
from .pavillon import room,rug,furniture,note,doors
from .karst import stair
from .tiles import sprite,speckle,surface


def shape(p,walk,mat="plank",zoom=1.75):
    layout(p,walk)
    p.indoor=True
    p.art["field_framing"]={"zoom":zoom}
    p.land.fill("shadow")
    p.land[p.dry]=mat


def mesh(p,*walks,width=3):
    mask=patch(p)
    for line in walks:
        mask|=strip(p,width,*line)
        half=width//2
        for x,y in line:mask[y-half:y+half+1,x-half:x+half+1]=True
    return mask


def finish(p,foundation,tint,sky=None,trim=None,foot=None):
    """Draw a raised platform. The shape includes any chairs, rails and
    posts standing on it. Side faces and drop shadows lie below the lip."""
    def floor(pic):
        mask=Image.fromarray(foundation.astype(np.uint8)*255).resize(pic.size,Image.Resampling.NEAREST)
        dark,lower,edge,light=tint
        base=Image.new("RGB",pic.size,dark)
        d=ImageDraw.Draw(base)
        if sky:sky(base,d)
        cut=foundation&~np.roll(foundation,-1,axis=0)
        for y,x in zip(*np.where(cut)):
            u=16*int(x);v=16*int(y)+16
            d.rectangle((u,v,u+15,v+10),fill=lower)
            d.rectangle((u,v+1,u+15,v+4),fill=edge)
            d.line((u+2,v+6,u+12,v+6),fill=edge)
            d.line((u,v+10,u+15,v+10),fill=INK)
            if foot:foot(d,u,v)
        base.paste(pic,(0,0),mask)
        for y,x in zip(*np.where(foundation&~ndimage.binary_erosion(foundation))):
            x,y=int(x),int(y)
            u=x*16;v=y*16
            for j,(a,b) in enumerate(adjacent((x,y))):
                if p.inside((a,b)) and foundation[b,a]:continue
                x1,y1,x2,y2=((u,v,u+15,v),(u+15,v,u+15,v+15),(u,v+15,u+15,v+15),(u,v,u,v+15))[j]
                d.line((x1,y1,x2,y2),fill=lower,width=3)
                dx=x-a;dy=y-b
                d.line((x1+2*dx,y1+2*dy,x2+2*dx,y2+2*dy),fill=light)
        if trim:trim(base,d)
        pic.paste(base,(0,0))
    p.custom.insert(0,floor)


def rosette(d,x,y,r,ink,light,petals=6):
    u=x*16+8;v=y*16+8
    d.ellipse((u-r,v-r,u+r,v+r),outline=ink,width=3)
    d.ellipse((u-r+3,v-r+3,u+r-3,v+r-3),outline=light,width=2)
    for i in range(petals):
        a=math.tau*i/petals
        dx=int(math.sin(a)*r*.55);dy=int(math.cos(a)*r*.55)
        d.line((u+dx//2,v+dy//2,u+dx,v+dy),fill=ink,width=6)
        d.line((u+dx//2,v+dy//2,u+dx,v+dy),fill=light,width=3)
    d.ellipse((u-6,v-6,u+6,v+6),fill=light,outline=ink,width=2)


def motes(p,d,palette,count):
    for i in range(count):
        x=speckle(13,i,p.salt)%(16*p.w);y=speckle(94,i,p.salt)%(16*p.h)
        d.point((x,y),fill=palette[i%len(palette)])
        if i%12==0:
            d.line((x-2,y,x+2,y),fill=palette[0])
            d.line((x,y-2,x,y+2),fill=palette[1])


def banner(d,x,y,color,reverse=False):
    u=x*16+8;v=y*16+14
    s=-1 if reverse else 1
    d.ellipse((u-6,v-4,u+6,v+1),fill=INK)
    d.line((u,v-34,u,v-1),fill=INK,width=4)
    d.line((u,v-34,u,v-1),fill="#d9c796",width=2)
    d.ellipse((u-2,v-36,u+2,v-32),fill=GOLD,outline=INK)
    d.polygon([(u,v-31),(u+14*s,v-34),(u+s*11,v-25),(u+s*15,v-20),(u,v-17)],fill=color,outline=INK)
    d.line((u+s*4,v-25,u+s*6,v-23,u+s*9,v-27),fill=PALE,width=2)


def entry(p,x,y,other,tone=1):
    marker(p,x,y,"down",other)
    p.depth.append(lambda pic:doormat(ImageDraw.Draw(pic),x,y,1,PALETTES[tone]))


threshold("gym_santalune","gym_santalune_web",8,10,"up")
threshold("gym_santalune_web","gym_santalune",24,27,"down")


@quarter("gym_santalune",kind="inside")
def studio(p):
    pin(p,spawn=(7,16))
    room(p,(2,10,14,15),(5,16,11,17),(6,18,8,18),tone=4,windows=[(3,10,3),(11,10,3)],zoom=2.01)
    rug(p,(6,12,9,16),pattern=1)
    furniture(p,("gallery",3,10,3),("gallery",11,10,3),("green",2,15),
              ("green",14,15),("sofa",11,15,3),("shelf",3,14,2))
    resident(p,9,12,"camper","道馆向导","顺着镜头前的楼梯下去。踏上亮白色的蛛丝，先往右下方走。")
    note(p,4,10,"照片里有几滴露珠。每滴水里都能看见一只蝴蝶。")
    note(p,12,10,"蛛丝有粗有细，能站得住的只有泛着白光的粗线。")
    def photos(pic):
        d=ImageDraw.Draw(pic)
        for x in (4,12):
            u=x*16+8;v=10*16-3
            for s in (-1,1):
                a=u+s*5
                d.ellipse((a-4,v-6,a+4,v+1),fill="#ff9c61" if x==4 else "#e5cbef",outline=INK)
                d.ellipse((a-3,v,a+3,v+4),fill=PALE,outline=INK)
                d.point((a,v-4),fill=INK)
            d.line((u,v-4,u,v+4),fill=INK,width=2)
        stair(d,8,10,False)
    p.depth.append(photos)


@quarter("gym_santalune_web",kind="inside")
def silk(p):
    pin(p,spawn=(24,26),meet=[(24,5)],
        train=[(36,37,"left"),(13,25,"down"),(25,11,"left")])
    line=[(24,25),(28,29),(30,32),(36,38),(36,41),(32,45),(24,45),(24,42),
        (17,42),(9,34),(9,26),(13,26),(13,21),(18,16),(12,10),(15,7),(19,11),(24,11),(24,5)]
    elbow=[(9,26),(5,26),(5,17),(12,10)]
    center=patch(p,(22,23,26,26),(24,27,24,27))
    decks=((33,35,38,40),(10,24,15,28),(21,9,27,13),(20,3,28,7))
    pads=patch(p,*decks)|center
    walk=mesh(p,line,elbow)|pads
    walk[27:30,20:25]=False
    walk[27,24]=True
    shape(p,walk,"frost",1.68)
    p.land[pads]="teak"
    entry(p,24,27,"gym_santalune",4)
    def web(pic,d):
        u=24*16+8;v=25*16+8
        d.ellipse((u-370,v-370,u+370,v+370),fill="#264747",outline="#316058",width=4)
        for r in (326,293,244,192,129,72):
            pts=[(u+round(math.sin(j*math.tau/12)*r),v+round(math.cos(j*math.tau/12)*r)) for j in range(12)]
            for i,(x,y) in enumerate(pts):
                a,b=pts[(i+1)%12]
                d.line((x,y,int((x+a+u*.08)/2.08),int((y+b+v*.08)/2.08),a,b),fill="#59837b",width=2)
                if r==326:d.line((x,y,u,v),fill="#477a76",width=3)
                if i%3==1:d.ellipse((x-2,y-2,x+2,y+2),fill="#7bbb9b")
        motes(p,d,["#5c946c","#9fc66f","#3c6564"],315)
        leaf=sprite("tree")
        for i in range(2,48,2):
            x,y=math.sin(i)*344,math.cos(i)*356
            pic.paste(leaf,(u+int(x)-16,v+int(y)-18),leaf)
    def cords(pic,d):
        for path in (line,elbow):
            pts=[(x*16+8,y*16+8)for x,y in path]
            d.line(pts,fill="#9aabb2",width=10,joint="curve")
            d.line(pts,fill="#f5f0ca",width=6,joint="curve")
            d.line(pts,fill="#fffbf0",width=2,joint="curve")
        for l,t,r,b in (*decks,(22,23,26,26)):
            d.rounded_rectangle((16*l,16*t,16*r+15,16*b+15),6,fill="#ba8352",outline="#6b4d43",width=2)
            for y in range(16*t+4,16*b+13,7):
                d.line((16*l+3,y,16*r+12,y),fill="#dfad6a",width=5)
                d.line((16*l+3,y-2,16*r+12,y-2),fill="#f3ce7f")
            for x in (l*16+5,r*16+10):
                for y in (t*16+5,b*16+10):
                    d.ellipse((x-3,y-3,x+3,y+3),fill=PALE,outline=INK)
        rosette(d,24,5,28,"#84814a","#ece19a")
        for i in [0,1,2]:
            u=(25+i)*16;v=(25+i)*16
            if i>0:d.line((u-4,v+4,u+3,v+6,u+3,v-2),fill="#738890",width=2)
    finish(p,walk,("#172e35","#4c6871","#7db1ac","#fffcda"),web,cords)
    p.linking([(24,26),(36,38),(32,45),(17,42),(9,26),(13,26),(18,16),(12,10),(19,11),(24,10),(24,6)])
    p.linking([(9,26),(5,17),(12,10)])


def footings(p,d,holds):
    """Climbing courses have coloured handholds and two taut ropes.
    The bottom of each wall lines up with the next great shelf."""
    for x,y,r,b in holds:
        u,v,right,end=x*16,y*16,r*16+15,b*16+15
        d.rectangle((u,v,right,end),fill="#905d49",outline="#5d4642")
        for j in range(v+2,end-1,7):
            for i in range(u+4+(j//7%2)*4,right-3,9):
                v1=speckle(i,j,p.salt)
                d.line((i-2,j,i+3,j),fill=("#805342","#a77455","#845344")[v1%3],width=5)
                if v1%5 in (1,4):
                    d.line((i-1,j+2,i+2,j+2),fill="#673f39",width=3)
                    d.line((i-2,j,i+1,j),fill=("#83cebc" if v1%5==1 else "#edb752"),width=3)
                    d.point((i-1,j-1),fill=PALE)
        for i in (u+3,right-3):
            d.line((i,v-4,i,end+2),fill="#614940",width=5)
            d.line((i,v-4,i,end+2),fill="#ecbb68",width=3)
            d.line((i-1,v-4,i-1,end),fill="#ffe398")
            for j in (v-2,end+2):
                d.ellipse((i-3,j-3,i+3,j+3),fill="#78716c",outline=INK)
                d.line((i-1,j-1,i+1,j-1),fill=PALE)
        for j in range(v+4,end,12):
            i=(u+right)//2
            d.line((i-3,j+3,i,j,i+3,j+3),fill="#f6d779",width=2)


@quarter("gym_cyllage",kind="inside")
def ascent(p):
    pin(p,meet=[(20,6)],train=[(10,41,"right"),(17,33,"left"),(28,26,"down"),(19,18,"left")],side1=(32,32))
    decks=[(15,43,23,46),(7,40,19,43),(7,32,18,35),(14,31,23,34),
           (20,31,33,33),(29,30,33,34),(17,24,30,27),(23,23,31,26),
           (12,16,27,19),(9,14,14,18),(9,16,20,19),
           (10,6,21,9),(15,4,24,9),(16,3,23,6)]
    holds=[(8,36,10,39),(20,28,22,30),(25,20,27,22),(11,10,13,13)]
    walk=patch(p,*decks,*holds,(19,47,19,47))
    shape(p,walk,"marl")
    p.land[patch(p,decks[0],decks[-1],decks[-2])]="sandstone"
    entry(p,19,47,"cyllage")
    resident(p,22,45,"hiker","攀岩教练","沿着两条黄绳中间的彩色岩点爬。半山腰的岔路往右，能看见夕阳。","left")
    support(p,{(16,5),(23,5)})
    place(p,"rock",(7,40),(18,31),(17,24),(31,23),(9,14),(14,14),(23,4))
    signs(p,(29,31,"观景台　｜　傍晚，岩石的影子里有东西在闪。"))
    def cliff(pic,d):
        # Dark recessed rock shafts and hand-cut faces below load-bearing slabs.
        for y,x in zip(*np.where(~walk)):
            i=int(x)*16;j=int(y)*16
            pix=surface("crag",speckle(i,j,p.salt)%6)
            pic.paste(Image.blend(pix.convert("RGB"),Image.new("RGB",pix.size,"#372939"),.76),(i,j))
        for x,y,r,b in decks:
            for i in range(x*16,(r+1)*16,16):
                height=7+speckle(i,0,p.salt)%2
                for j in range(1,height):
                    pix=surface("crag",speckle(i,j,0)%6).convert("RGB")
                    pic.paste(Image.blend(pix,Image.new("RGB",pix.size,"#49323c"),.18+.074*j),(i,16*(b+j)))
                    u=i;v=16*(b+j)
                    shift=speckle(i,b,1)%8
                    for k in (0,6,10):
                        a=u+(shift+k)%16
                        d.line((a,v,a,v+15),fill=("#62434a" if k==0 else "#8f6356" if j<4 else "#79504e"),width=2 if k==0 else 1)
                        if speckle(a,b+j,2)%4==0:
                            d.line((a-2,v+6,a+3,v+3,a+8,v+4),fill="#63464a",width=2)
                            d.line((a+2,v+2,a+5,v+2),fill="#b68066" if j<4 else "#916459")
        motes(p,d,["#bb8453","#604046","#cb9a61"],49)
    def grips(pic,d):
        footings(p,d,holds)
        rosette(d,20,6,36,"#a45e42","#ffe486",4)
        banner(d,16,5,"#58b5b0")
        banner(d,23,5,"#58b5b0",True)
    finish(p,walk,("#372939","#6d4d48","#8b5945","#edc285"),cliff,grips)
    p.linking([(19,46),(9,42),(9,33),(31,32),(21,32),(21,25),(26,25),(26,17),(12,17),(12,8),(20,7)])


@quarter("gym_shalour",kind="inside")
def roller(p):
    pin(p,meet=[(19,23)],train=[(9,42,"right"),(6,23,"right"),(17,10,"down"),(32,30,"left")])
    ring=[(19,44),(12,44),(6,38),(6,14),(12,8),(26,8),(32,14),(32,38),(26,44),(19,44)]
    laps=mesh(p,ring,width=5)
    bays=patch(p,(4,21,10,25),(15,6,23,11),(28,28,34,32),(15,43,23,46),(19,47,19,47))
    circle=oval(p,(13,18,25,26))|patch(p,(17,24,21,26))
    # The bottom edge of the oval meets the main span at y=43, never y=42.
    laps[42,15:24]=False
    bridge=patch(p,(18,27,20,42))
    walk=laps|bays|circle|bridge
    shape(p,walk,"slate",1.55)
    p.land[bays]="quay"
    p.land[circle]="promenade"
    p.land[bridge]="pavers"
    entry(p,19,47,"shalour")
    support(p,{(15,23),(23,23)})
    resident(p,22,45,"blackbelt","赛道领队","外圈四位轮滑手，每赢一场，中间的桥就会接通一段。全部亮灯再从这里直走。","left")
    def rink(pic,d):
        for i in range(-700,680,30):
            d.line((i,820,i+820,0),fill="#284056",width=2)
        for x in (166,460):
            for y in (272,338,404,470,536):
                s=-1 if x<300 else 1
                d.line((x,y,x+8*s,y+8,x,y+16),fill="#497084",width=5)
    def railings(pic,d):
        u,v=19*16+8,26*16
        # Lane marks follow the corners of the course, with unpainted entry.
        closed=list(zip(ring,ring[1:]))
        for (x0,y0),(x1,y1) in closed:
            x0=x0*16+8;y0=y0*16+8;x1=x1*16+8;y1=y1*16+8
            length=math.hypot(x1-x0,y1-y0)
            tx,ty=(x1-x0)/length,(y1-y0)/length
            for i in range(8,int(length)-4,20):
                x=round(x0+i*tx);y=round(y0+i*ty)
                if y>680 and abs(x-u)<48:continue
                d.line((x,y,x+round(9*tx),y+round(9*ty)),fill="#f9d974",width=2)
                for delta in (-21,21):
                    x2=round(x+ty*delta);y2=round(y-tx*delta)
                    d.line((x2,y2,x2+round(16*tx),y2+round(16*ty)),fill="#d9f5fa",width=2)
        for x,y in ((9,41),(6,29),(6,15),(20,8),(32,19),(32,37)):
            tx,ty=([(0,-1),(1,0),(0,1)][int(x==20)+2*int(x==32)])
            if x==9:tx=-1
            i=x*16+8;j=y*16+8
            d.line((i-ty*7,j+tx*7,i+tx*6,j+ty*6,i+ty*7,j-tx*7),fill="#eefaff",width=4)
        for block in range(4):
            top=432+block*64
            d.rectangle((288,top,335,top+63),fill="#8297a2",outline="#36485b",width=2)
            d.rectangle((292,top+2,331,top+60),fill="#bad1d2")
            for x in (294,326):
                d.line((x,top+3,x,top+60),fill="#e6fcfa",width=2)
            for j in (top+9,top+26,top+43):
                d.line((304,j+6,312,j,320,j+6),fill="#407782",width=4)
                d.line((304,j+4,312,j-2,320,j+4),fill="#fff6cb",width=2)
        rosette(d,19,22,50,"#965a45","#fff39d",8)
        banner(d,15,23,"#e95952")
        banner(d,23,23,"#3582bf",True)
    finish(p,walk,("#20344a","#354865","#527799","#8ad1d5"),rink,railings)
    p.linking([(19,46),(10,42),(7,23),(17,9),(31,30),(23,44),(19,43),(19,24)])

def vines(d,x1,y1,x2,y2,color="#36583c"):
    length=max(1,round(math.hypot(x2-x1,y2-y1)/4))
    coords=[(round(x1+(x2-x1)*i/length),round(y1+(y2-y1)*i/length+math.sin(i*math.pi/length)*10)) for i in range(length+1)]
    d.line(coords,fill=color,width=4)
    for i,(x,y) in enumerate(coords):
        if i%2==0:d.point((x,y),fill="#bed777")
        if i%4:continue
        dx=1 if i%8==4 else -1
        d.polygon([(x,y),(x+6*dx,y+2),(x+8*dx,y+7),(x+2*dx,y+6)],fill="#72ac39",outline=color)
        d.line((x+2*dx,y+2,x+5*dx,y+4),fill="#cadd68")


@quarter("gym_coumarine",kind="inside")
def treetop(p):
    pin(p,meet=[(19,6)],train=[(20,39,"down"),(29,30,"down"),(21,24,"down"),(10,15,"right")])
    bridges=[(18,42,20,45),(23,39,29,41),(30,33,32,38),(26,30,30,32),
             (22,26,24,30),(13,23,19,25),(10,18,12,24),(12,14,20,16),(18,9,20,15),
             (6,29,22,31),(6,29,8,35),(6,35,13,37)]
    decks=[(15,44,23,46),(15,37,22,42),(28,38,34,43),(27,27,33,33),
           (19,28,25,33),(19,20,26,25),(8,21,14,26),(7,12,14,17),
           (16,12,22,17),(14,3,24,9),(4,27,10,32),(11,34,15,38)]
    branch=patch(p,*decks)
    walk=branch|patch(p,*bridges,(19,47,19,47))
    shape(p,walk,"teak",1.65)
    p.land[branch]="plank"
    entry(p,19,47,"coumarine_hill",4)
    place(p,"tree",(16,38),(34,39),(27,27),(26,20),(8,22),(9,12),(23,4),(10,27),(13,34),width=2)
    resident(p,13,36,"ranger","树冠观察员","从枝头看过去，通往顶端的吊桥在那边的大树左侧。往东回到岔口，再向上走。","left")
    signs(p,(7,28,"树梢小径　｜　右手边通往主干，往下走是观鸟台。"))
    support(p,{(15,6),(23,6)})
    def wood(pic,d):
        leaf=sprite("tree")
        light=leaf.convert("RGB")
        small=Image.blend(light,Image.new("RGB",leaf.size,"#20483c"),.60)
        for y in range(-16,p.h*16,28):
            for x in range(-14,p.w*16,30):
                pic.paste(small,(x+speckle(x,y,3)%9,y+speckle(y,x,4)%7),leaf)
        for i,j in ((18,2),(10,12),(30,25),(5,28),(17,37)):
            u=i*16+8;v=j*16+8
            for x in (-18,-8,0,6,14):
                d.line((u+x,v+235,u+x+3,v+85,u+x-2,v+5),fill="#584231",width=14)
                d.line((u+x,v+235,u+x+3,v+85,u+x-2,v+5),fill="#975c39",width=10)
                d.line((u+x-2,v+230,u+x+2,v+85,u+x-4,v+5),fill="#bd7e44",width=2)
            for dy in (98,144,204,232):
                pic.paste(small,(u-20,v+dy),leaf)
                pic.paste(small,(u+2,v+dy+10),leaf)
            for dx in (-60,65):
                for k,c in ((24,"#493932"),(20,"#895433"),(12,"#996338"),(4,"#bb7b39")):
                    d.line((u,v+100,u+dx//3,v+70,u+dx,v+30,u+dx-3,v+5),fill=c,width=k,joint="curve")
                pic.paste(leaf,(u+dx-21,v-18),leaf)
            vines(d,u-60,v+32,u+59,v+58)
        for x,y,r,b in decks:
            for i in (x-4,r+1):
                t=y*16+19*int(i%2==0)
                pic.paste(leaf,(i*16,t),leaf)
                vines(d,i*16+16,t+26,i*16+16,t+79)
        motes(p,d,["#ffeb8b","#95bc6b","#c8dd72"],106)
    def tie(pic,d):
        for l,t,r,b in bridges:
            horizontal=r-l>b-t
            for j in range(t,b+1):
                for i in range(l,r+1):
                    if branch[j,i]:continue
                    u,v=i*16,j*16
                    for k in (0,8):
                        if horizontal:
                            d.line((u+k+2,v,u+k+2,v+15),fill="#805a41",width=2)
                            d.line((u+k+3,v,u+k+3,v+15),fill="#ebb865")
                        else:
                            d.line((u,v+k+2,u+15,v+k+2),fill="#805a41",width=2)
                            d.line((u,v+k+3,u+15,v+k+3),fill="#ebb865")
        for y,x in zip(*np.where(walk)):
            i=int(x);j=int(y)
            u=i*16;v=j*16
            if not walk[j+1,i] and i!=19 and (j+i)%2==0:vines(d,u,v+15,u+24,v+14)
            if not walk[j,i-1] and (j+i)%3==0:vines(d,u+1,v-8,u+2,v+18)
        rosette(d,19,6,38,"#597044","#fff59e",5)
        banner(d,15,6,"#69b753")
        banner(d,23,6,"#69b753",True)
    finish(p,walk,("#183637","#644b35","#886547","#f7d589"),wood,tie)
    p.linking([(19,46),(19,40),(31,40),(31,31),(23,31),(7,31),(7,36),(12,36),(7,36),(7,31),
               (23,31),(23,24),(11,24),(11,15),(19,15),(19,7)])


@quarter("gym_laverre",kind="inside")
def dolls(p):
    pin(p,meet=[(24,6)],train=[(24,23,"down"),(40,38,"left"),(8,23,"right"),(40,8,"down")])
    # Match the fabric colour and embroidered flower at the two ends
    # of a link. The star in the entrance hall is a one-badge shortcut.
    flats=[(x,y,x+11,y+8) for y in (4,19,34) for x in (3,19,35)]
    hall=patch(p,*flats)
    shape(p,hall,"plank",1.93)
    p.hall=hall
    p.palette=PALETTES[3]
    p.data["street_disjoint"]=True
    window=[]
    for i,(x,y,r,b) in enumerate(flats):
        window.append((x+4,y,4))
        p.land[y:b+1,x:r+1]=["plank","rose","teak","promenade","teak","rose","teak","promenade","plank"][i]
        rug(p,(x+3,y+2,r-3,b-2),pattern=(i+1)%3,tone=(i+2)%6)
        furniture(p,("green",x+2,y),("green",r-2,y))
    lining(p,hall,palette=3,windows=window,south=[(24,42)])
    furniture(p,("sofa",6,9,4),("tea",7,7,2),("shelf",12,9,2),
              ("pier",22,7),("pier",27,7),("gallery",26,4,2),
              ("desk",42,9,2),("shelf",38,10,3),("green",36,11),
              ("bed",11,21),("seat",7,25,2),("work",5,22,2),
              ("tank",26,19,2),("tea",26,24,2),("seat",26,26,2),
              ("salon",38,21,3),("sofa",40,25,3),("gallery",44,23,2),
              ("shelf",4,38,2),("shelf",11,38,2),("desk",8,40,2),
              ("sofa",27,39,3),("green",19,40),("green",30,40),
              ("seat",37,39,2),("desk",42,40,3),("work",42,37,2))
    resident(p,21,38,"beauty","花纹师","看传送垫两边的花瓣和缎带颜色。同一对花纹，缝在相通的两个房间。金色五瓣花要等拿到徽章才能用。","right")
    p.access[(24,42)]=(24,41)
    stitches=[]
    for w in p.warps:
        if w["to"]["map"]!=p.id:continue
        x,y=w["at"]
        key=int(w["source_warp"].split("_")[-1])-1
        q=next(a["to"]["at"] for a in p.warps if a!=w and a.get("source_warp")==w["source_warp"])
        p.access[(x,y)]=tuple(q)
        name=["绯","青","紫","金"][key//3]
        w["kalos_label"]=name+" · "+["三叶","四叶","五叶"][key%3]
        if key==11:w["kalos_label"]="徽章捷径"
        stitches.append((x,y,key))
    def sew(pic):
        d=ImageDraw.Draw(pic)
        for x,y,key in stitches:
            u=x*16+8;v=y*16+8
            ink,light=[("#953e61","#ffc5b7"),("#255f7a","#a0f7e4"),("#614281","#e8b6fa"),("#985127","#ffdf72")][key//3]
            d.rounded_rectangle((u-11,v-11,u+10,v+10),5,fill=light,outline=INK,width=2)
            d.rounded_rectangle((u-8,v-8,u+7,v+7),3,fill=ink)
            for i in range(key%3+3):
                a=i*math.tau/(key%3+3)
                cx=u+round(5*math.sin(a));cy=v-round(5*math.cos(a))
                d.ellipse((cx-2,cy-2,cx+2,cy+2),fill=light)
            d.ellipse((u-2,v-2,u+2,v+2),fill=PALE)
        rosette(d,24,7,25,"#943e62","#ffde93",5)
    p.depth.append(sew)


def medallion(d,u,v,r,direction,light):
    # A watch face with a narrow gold bezel, set into the walkable tile.
    d.ellipse((u-r,v-r,u+r,v+r),fill="#404771",outline="#222544",width=3)
    d.ellipse((u-r+3,v-r+3,u+r-3,v+r-3),outline="#ce9669",width=4)
    d.ellipse((u-r+5,v-r+5,u+r-5,v+r-5),outline="#fff3b7")
    d.ellipse((u-r+10,v-r+10,u+r-10,v+r-10),fill="#616790",outline="#aca3ae")
    for i in range(12):
        a=math.tau*i/12
        def at(s):
            return (u+round(math.cos(a)*s),v+round(math.sin(a)*s))
        d.line([at(r-8),at(r-15 if not i%3 else r-11)],fill=light,width=3 if i%3==0 else 2)
    dx,dy=direction
    reach=(r-8)/math.hypot(dx,dy)
    j=u+round(dx*reach);k=v+round(dy*reach)
    d.line((u+round(dy*reach*.37),v-round(dx*reach*.37),u,v,j,k),fill="#fbd884",width=4)
    d.ellipse((j-4,k-4,j+4,k+4),fill=light,outline="#68426b")
    d.ellipse((u-4,v-4,u+4,v+4),fill=light,outline=INK)


@quarter("gym_anistar",kind="inside")
def zodiac(p):
    pin(p,meet=[(19,6)],train=[(20,40,"down"),(31,31,"left"),(23,25,"right"),(10,17,"down"),(27,10,"left")])
    # A spiralling star chart. Short spurs end in a viewing disc, the
    # continuous inlaid brass strip is always the through route.
    orbit=[(19,46),(19,41),(24,41),(31,34),(31,27),(25,21),(20,26),(13,26),
           (9,22),(9,16),(14,11),(17,14),(22,14),(28,8),(25,5),(19,5)]
    spurs=[[(19,41),(11,41),(6,36),(6,32)],[(9,16),(5,12),(5,7)]]
    spheres=[(19,41,3),(31,31,3),(24,23,3),(10,17,3),(27,10,3),(6,32,2),(5,7,2),(19,6,4)]
    discs=oval(p,*[(i-r,j-r,i+r,j+r)for i,j,r in spheres])
    walk=mesh(p,orbit,*spurs)|discs
    walk[47:,17:22]=False
    walk[47,19]=True
    shape(p,walk,"slate",1.61)
    p.land[discs]="basalt"
    resident(p,5,7,"scientist","观星员","走过星盘，顺着星星之间那道金线，才能从暗夜里找到馆主。","down")
    resident(p,16,41,"gentleman","钟表匠","金线沿着太阳的轨迹走。长针上的光点指着下一段路，蓝线是观景台。","right")
    signs(p,(6,31,"群星之间，金色是太阳经过的路，蓝色是停下来望星星的路。"))
    entry(p,19,47,"anistar",3)
    def space(pic,d):
        for x,y,r in ((146,355,233),(422,101,120),(464,613,159),(188,456,88)):
            d.ellipse((x-r,y-r,x+r,y+r),outline="#303658",width=2)
        for i,j,r in ((99,142,35),(370,261,28),(506,644,54),(218,539,19),(189,51,12)):
            d.ellipse((i-r,j-r,i+r,j+r),fill="#373c68",outline="#636798",width=2)
            d.ellipse((i-r*4//5+7,j-r*4//5+5,i+r,j+r),fill="#27284f")
            d.arc((i-r-17,j-r//4,i+r+17,j+r//4),320,530,fill="#7b7fa3",width=3)
        motes(p,d,["#719cc6","#efd8a3","#756ab1","#cba6be"],932)
    def brass(pic,d):
        for i,path in enumerate((orbit,*spurs)):
            pts=[(x*16+8,y*16+8)for x,y in path]
            shade,light=("#b37e57","#fff4a7") if not i else ("#3a5399","#9fd4fe")
            d.line(pts,fill="#423956",width=9,joint="curve")
            d.line(pts,fill=shade,width=6,joint="curve")
            d.line(pts,fill=light,width=2,joint="curve")
            for u,v in pts[1:]:
                d.ellipse((u-5,v-5,u+5,v+5),fill=shade,outline="#443451")
                d.line((u-4,v,u+4,v),fill=light,width=2)
                d.line((u,v-4,u,v+4),fill=light,width=2)
        for (i,j,r),direction in zip(spheres,[(1,0),(0,-1),(-1,1),(1,-1),(-1,-1),(0,1),(0,1),(0,-1)]):
            medallion(d,i*16+8,j*16+8,r*16-3,direction,"#fff9b9" if r>2 else "#9bd9fa")
    finish(p,walk,("#191932","#2a2758","#444379","#c7aad6"),space,brass)
    p.linking([(19,46),(19,41),(6,32),(19,41),(31,31),(25,21),(13,26),(9,17),
               (5,8),(9,16),(14,11),(22,14),(28,8),(25,5),(19,7)])


@quarter("gym_snowbelle",kind="inside")
def glacier(p):
    pin(p,meet=[(19,6)],train=[(10,34,"left"),(32,34,"left"),(10,18,"left"),(32,18,"left")])
    # The three one-tile cuts must be the *only* way across each chasm.
    pads=[(8,36,"#c96584","#f9bdd4"),(30,36,"#5083ce","#96d6ff"),
          (8,20,"#58a875","#bff49f"),(30,20,"#dc9b42","#ffea8d")]
    floes=oval(p,*[(x-5,y-5,x+5,y+5)for x,y,*_ in pads],(13,2,25,10))
    ways=patch(p,(11,35,28,37),(11,19,28,21),(18,9,20,45),(15,43,23,46),(19,47,19,47),
               (16,33,22,39),(16,17,22,23),(16,4,22,10))
    walk=floes|ways
    shape(p,walk,"ice",1.63)
    p.land[ways&~floes]="frost"
    p.land[patch(p,(15,43,23,46))]="quay"
    p.linking([(19,46),(19,36),(8,37),(19,36),(30,37),(19,36),(19,20),(8,21),(30,21),(19,20),(19,7)])
    entry(p,19,47,"snowbelle",2)
    signs(p,(17,39,"接通右侧　｜　粉红朝下。\n接通中央　｜　蓝色朝左，粉红再朝右。"),
          (17,23,"接通上方　｜　绿色朝左，黄色朝右。\n已经升起的冰桥不会落下。"))
    resident(p,22,45,"gentleman","冰台管理员","先和开关旁的训练家对战。每按一次，箭头右转一格。冰桥前的标牌记着接通的方向。","left")
    support(p,{(15,6),(23,6)})
    def drift(pic,d):
        # Hollow icicles below a ledge should not resemble solid ground.
        for i in range(124):
            a=speckle(i,7,p.salt)%pic.width
            v=speckle(35,i,p.salt+3)%pic.height
            b=7+speckle(i,3,p.salt)%20
            d.polygon([(a,v),(a-b//2,v+b),(a+2,v+b+7),(a+b//2,v+b)],fill="#2e6082",outline="#326988")
            d.line((a,v,a+2,v+b+4),fill="#437da0")
        motes(p,d,["#5d93b7","#87b7d9","#387394"],538)
    def spikes(d,u,v):
        for i in (3,11):
            n=speckle(i+u,v,3)%9+8
            d.polygon([(u+i-3,v+6),(u+i+3,v+6),(u+i,v+n)],fill="#87c0e0",outline="#6892b5")
            d.line((u+i-2,v+6,u+i-1,v+n-5),fill="#c7eeff")
    def frozen(pic,d):
        for x,y,low,hi in pads:
            u=x*16+8;v=y*16+8
            d.ellipse((u-74,v-74,u+74,v+74),outline=low,width=4)
            d.ellipse((u-72,v-72,u+72,v+72),outline=hi,width=3)
            for i in range(8):
                a=math.tau*i/8
                dx=round(58*math.cos(a));dy=round(58*math.sin(a))
                j=u+dx;k=v+dy
                d.line((u+dx//2,v+dy//2,j,k),fill=hi,width=4)
                d.ellipse((j-6,k-6,j+6,k+6),fill=hi,outline=low,width=2)
            d.ellipse((u-23,v-23,u+23,v+23),fill=hi,outline=low,width=3)
            d.ellipse((u-16,v-16,u+16,v+16),outline="#fbfff8",width=2)
        for x,y,horizontal in ((24,35,True),(18,30,False),(18,13,False)):
            for i in range(3):
                u=(x+(0 if horizontal else i))*16;v=(y+(i if horizontal else 0))*16
                d.rectangle((u,v,u+15,v+15),fill="#8ddccf",outline="#498a94")
                d.line((u+4,v+8,u+7,v+11,u+12,v+4),fill="#f3ffff",width=3)
        rosette(d,19,6,51,"#4676aa","#f8faff")
        banner(d,15,6,"#537fce")
        banner(d,23,6,"#537fce",True)
    finish(p,walk,("#274968","#5280a4","#8dbade","#eafcff"),drift,frozen,spikes)
