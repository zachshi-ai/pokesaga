"""The clock exchange and covered market. Display goods over the solid
counter, with a continuous trail from each entry to its actual service face.
The clock is on the inner island and can never hide a passing trainer."""
from math import sin,cos,pi
from PIL import Image,ImageDraw
from .bungalows import FOLDER,uri

INK="#383246"
BLUE="#374764"
OCHRE="#a5643c"
BRASS="#de994c"
LIGHT="#ffce6e"
MILK="#fff5be"
DARK="#62424a"
WOOD="#915446"
RED="#b84642"
IVY="#49806a"
GREEN="#8ebf62"
ICE="#82bbcb"


def disk(d,x,y,r,c,edge=INK):
    d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=edge)


def dial(d,u,v,r):
    disk(d,u,v,r,BRASS)
    disk(d,u,v,r-2,LIGHT,OCHRE)
    disk(d,u,v,r-4,MILK,DARK)
    for j in range(12):
        a=j*pi/6
        for s in range(r-7,r-(4 if j%3==0 else 6)):
            x=u+int(round(cos(a)*s));y=v+int(round(sin(a)*s))
            d.point((x,y),fill=WOOD)
    d.line((u-6,v-4,u,v,u+7,v-6),fill=BLUE,width=2)
    disk(d,u,v,1,LIGHT)


def wheel(d,u,v,r,a):
    for j in range(0,360,45):
        angle=a+pi*j/180
        x=u+int(round(cos(angle)*(r+1)));y=v+int(round(sin(angle)*(r+1)))
        d.rectangle((x-2,y-2,x+2,y+2),fill=OCHRE,outline=INK)
        d.rectangle((x-1,y-2,x+1,y+1),fill=BRASS)
    disk(d,u,v,r,LIGHT,DARK)
    disk(d,u,v,r-3,BLUE,OCHRE)
    for j in range(0,360,90):
        angle=a+pi*j/180
        d.line((u,v,u+round(cos(angle)*(r-1)),v+round(sin(angle)*(r-1))),fill=BRASS,width=2)
    disk(d,u,v,2,MILK,WOOD)


FRAMES=16

def escapement(i):
    # The bob reverses at the extremes. The opposed wheels keep
    # rotating through one whole tooth per period of the pendulum.
    frame=Image.new("RGBA",(78,97))
    d=ImageDraw.Draw(frame)
    phase=i*2*pi/FRAMES
    d.ellipse((5,83,73,96),fill="#37294266")
    d.polygon([(9,88),(9,22),(22,13),(38,3),(55,13),(68,22),(68,88)],
              fill=BLUE,outline=INK)
    d.rectangle((23,37,54,84),fill=INK,outline=BRASS)
    d.rectangle((25,43,52,84),fill="#5a4452",outline=INK)
    d.polygon([(26,50),(51,44),(51,52),(26,58)],fill="#775559")
    for x in (12,56):
        d.rectangle((x,32,x+9,85),fill=OCHRE,outline=INK)
        d.rectangle((x+2,34,x+6,82),fill=BRASS)
        d.line((x+3,36,x+3,81),fill=MILK)
        d.line((x+5,36,x+5,82),fill=LIGHT)
        for y in (34,77):
            d.rectangle((x-2,y,x+11,y+5),fill=BRASS,outline=INK)
            d.line((x-1,y+1,x+10,y+1),fill=MILK)
    for y,w,c in [(85,62,DARK),(88,68,INK),(84,68,OCHRE),(82,66,LIGHT)]:
        d.rectangle((39-w//2,y,38+w//2,y+3),fill=c,outline=INK)
    for x,s in ((11,1),(66,-1)):
        wheel(d,x,25,8,s*phase/8)
        wheel(d,x+9*s,13,5,-s*phase/8)
        disk(d,x,74,4,LIGHT)
    span=round(10*cos(phase))
    x=39+span;y=71-round(span*span/57)
    d.line((39,37,x,y),fill=INK,width=5)
    d.line((38,37,x-1,y),fill=LIGHT,width=2)
    disk(d,x,y,8,BRASS)
    disk(d,x-1,y-1,6,LIGHT,OCHRE)
    disk(d,x-2,y-2,3,MILK,LIGHT)
    d.arc((36,6,43,14),180,360,fill=LIGHT,width=2)
    dial(d,39,25,21)
    return frame


def create():
    for i in range(FRAMES):
        escapement(i).save(FOLDER/("escapement_%02d.png"%i),optimize=True)


def counter(d,x,y,w,c=WOOD):
    d.rectangle((x,y,x+w-1,y+17),fill=c,outline=INK)
    for a in range(x+2,x+w-3,8):
        d.line((a,y+7,a,y+14),fill="#ffffff" if c==LIGHT else BRASS)
        d.line((a+4,y+7,a+4,y+14),fill=INK)
    d.rectangle((x,y+13,x+w-1,y+16),fill=OCHRE,outline=DARK)
    d.rectangle((x-1,y-3,x+w,y+6),fill=BRASS,outline=INK)
    d.line((x,y-1,x+w-1,y-1),fill=MILK)
    d.line((x,y+4,x+w-1,y+4),fill=LIGHT)


def timeball(d,x,y,c):
    disk(d,x,y,5,"#e9e1d2")
    d.pieslice((x-5,y-5,x+5,y+5),180,360,fill=c,outline=INK)
    d.line((x-2,y-4,x-1,y-4),fill=LIGHT)
    disk(d,x,y,1,MILK)


def timecase(d,u,v,w,balls):
    d.rectangle((u,v,u+w-1,v+33),fill=BLUE,outline=INK)
    for i in (u+1,u+w-6):
        d.rectangle((i,v+1,i+4,v+31),fill=OCHRE,outline=INK)
        d.line((i+2,v+1,i+2,v+30),fill=LIGHT)
    if balls:
        for j in range(3):timeball(d,u+w//2+(j-1)*14,v+13,(IVY,RED,"#507bb3")[j])
        d.rectangle((u+7,v+19,u+w-7,v+23),fill="#627493",outline=INK)
    else:
        for i in range(u+11,u+w-8,14):wheel(d,i,v+13,5,i/5)
    counter(d,u,v+23,w,BLUE)


def plaque(p,x,y,text):
    assert p.fixed[y,x] and (x,y) not in p.reserved,(p.id,x,y)
    p.objects.append({"at":[x,y],"kind":"sign","text":text,"street_notice":True})
    p.reserved.add((x,y))


def timehall(p):
    p.art.update(field_framing={"zoom":1.45},camera_bounds=[0,23,432,401])
    late=p.region=="b2"
    stall=next(r for r in p.npcs if r["name"]=="商人")
    assert stall["at"]==([8,5] if late else [25,13])
    # Both eras already stock Timer, Quick and Dusk balls in slot 8.
    # This is a second sales point for those same goods.
    stall.update(shop=True,unova_shop=8,facing="down" if late else "left",name="钟楼商人")
    for actor in p.npcs:
        if actor.get("name")=="店员":
            actor["lines"]=[("从大钟往北走，蓝柜台旁边的商人卖计时球。" if late else
                            "找卖计时球的商人？从摆锤这儿绕到右边，靠墙那一排就是。")]
    plaque(p,15,19,"钟楼交易厅　摆锤的铜片磨得发亮。\n计时球、先机球和黑暗球在"+("北" if late else "东")+"柜台出售。")
    plaque(p,6,14,"钟表修理处　两侧的小钟都跟着中央的摆锤走。")
    series=[uri("escapement_%02d"%i)for i in range(FRAMES)]
    clock=[series[0],13,17,[39,97]]
    p.art["prop_cycles"]={series[0]:series}
    p.props.append(clock)
    p.additions.append(clock)
    def display(pic):
        d=ImageDraw.Draw(pic)
        d.rounded_rectangle((171,180,260,316),18,fill=INK,outline=BRASS,width=3)
        d.rounded_rectangle((175,185,256,308),16,fill=BLUE,outline=LIGHT,width=2)
        for v in range(188,307,11):
            d.line((181,v,250,v),fill="#46587c",width=2)
        for u in (178,252):
            for v in range(197,300,21):disk(d,u,v,2,LIGHT,OCHRE)
        counter(d,178,302,76,BLUE)
        for x in (191,221):
            disk(d,x,308,4,BRASS)
        d.rectangle((237,302,256,316),fill=BLUE,outline=INK)
        d.rectangle((239,304,254,314),outline=LIGHT)
        d.line((242,308,251,308),fill=MILK,width=2)
        d.line((242,311,249,311),fill=MILK)
        # The four unconnected back rooms contain stock. Do not run
        # the marble promenade into them as if they were public aisles.
        for x in (11,352):
            d.rectangle((x,53,x+69,151),fill=BLUE,outline=INK)
            for y in (53,92):timecase(d,x+9,y,53,y==53)
            counter(d,x,136,70,BLUE)
        for x in (16,352):
            d.rectangle((x,295,x+63,383),fill=BLUE,outline=INK)
            timecase(d,x+6,306,52,False)
            for u in (x+14,x+44):dial(d,u,362,12)
            counter(d,x,292,64,BLUE)
        for x in (96,304):
            d.rounded_rectangle((x,175,x+31,255),5,fill=BLUE,outline=INK,width=2)
            for v in (188,242):wheel(d,x+15,v,9,0)
            dial(d,x+16,214,14)
        for x in (116,273):
            timecase(d,x,38,56,late==(x==116))
        if not late:
            for x in (369,386,403):timeball(d,x,132,RED if x==386 else IVY)
        # A small brass cap closes the violet columns under the new cases.
        for x in (32,399):
            d.rectangle((x-12,278,x+13,289),fill=BLUE,outline=INK)
            d.line((x-11,280,x+12,280),fill=LIGHT,width=2)
            d.line((x-11,284,x+12,284),fill=BRASS)
        for x in (96,304):
            d.rectangle((x+2,169,x+29,180),fill=BLUE,outline=INK)
            d.line((x+3,170,x+28,170),fill=LIGHT,width=2)
        for i in range(3):
            u=201+i*15
            d.line((u-3,390,u,393,u+3,390),fill=MILK,width=2)
    p.depth.append(display)


def awning(d,x,y,w,c,c2):
    d.rectangle((x,y,x+w-1,y+15),fill=DARK,outline=INK)
    for j in range(0,w-2,8):
        a=x+j+1;b=a+6
        color,shade=(c,c2) if j%16==0 else (MILK,"#dfbd87")
        d.rectangle((a,y+1,b,y+11),fill=color)
        d.line((a,y+3,b,y+3),fill="#ffffcf")
        d.line((a,y+9,b,y+9),fill=shade,width=2)
        d.polygon([(a,y+12),(a+6,y+12),(a+4,y+14),(a+2,y+14)],fill=shade)
    d.line((x+1,y+1,x+w-2,y+1),fill=INK)
    d.line((x,y+11,x+w-1,y+11),fill=INK)


def queue(d,l,t,r,b,c,horizontal=False):
    d.rectangle((l,t,r,b),fill=c,outline=DARK)
    d.rectangle((l+2,t+2,r-2,b-2),outline=MILK)
    for i in range(3):
        x=l+8+16*i if not horizontal else (l+r)//2
        y=t+8+16*i if horizontal else (t+b)//2
        if horizontal:
            s=1 if x<150 else -1
            path=[(x+s*2,y-4),(x-s*2,y),(x+s*2,y+4)]
        else:
            s=1 if y<150 else -1
            path=[(x-4,y+s*2),(x,y-s*2),(x+4,y+s*2)]
        d.line(path,fill=MILK,width=2)


def bin_lid(d,x,y):
    d.rectangle((x,y,x+15,y+15),fill=WOOD,outline=INK)
    d.rectangle((x+2,y+1,x+13,y+10),fill="#b78351",outline=LIGHT)
    for i in (4,8,12):d.line((x+i,y+2,x+i,y+9),fill=OCHRE)
    d.line((x+2,y+10,x+13,y+1),fill=LIGHT,width=2)
    d.line((x+1,y+12,x+14,y+12),fill=BRASS)


def vase(d,u,v,c):
    d.ellipse((u-5,v-3,u+5,v+1),fill=DARK)
    d.polygon([(u-2,v-1),(u-5,v-5),(u-2,v-9),(u+2,v-9),(u+5,v-5),(u+2,v-1)],
              fill=c,outline=INK)
    d.line((u-3,v-4,u-2,v-7),fill=MILK)
    d.rectangle((u-2,v-11,u+2,v-8),fill=BRASS,outline=INK)
    d.line((u-2,v-12,u+2,v-12),fill=LIGHT)


def market(p):
    p.art.update(field_framing={"zoom":1.65},camera_bounds=[0,0,304,304])
    plaque(p,3,9,"货运口　左边是西门。想逛摊位，请从市内绕到北、东、南门。")
    plaque(p,6,8,"一排小瓶里盛着不同颜色的薰香。摊主就在隔壁。")
    plaque(p,12,7,"帆巴市场　花摊和薰香在西侧，树果和草药在东侧。\n西门只进货，和大厅不通。")
    # The aisle physically ends at the freight partition. Three arrows
    # at each entrance indicate three distinct live transition lanes.
    def spread(pic):
        d=ImageDraw.Draw(pic)
        for x in (108,187):
            d.line((x,0,x,127),fill=DARK,width=2)
            d.line((x+2,0,x+2,127),fill=LIGHT)
            d.line((x,177,x,303),fill=DARK,width=2)
            d.line((x+2,177,x+2,303),fill=LIGHT)
        for y in (127,176):
            d.line((191,y,298,y),fill=DARK,width=2)
            d.line((191,y+2,298,y+2),fill=LIGHT)
        for u,v in ((115,136),(179,168),(115,168),(179,136)):
            d.polygon([(u-4,v),(u,v-4),(u+4,v),(u,v+4)],fill=MILK,outline=OCHRE)
        awning(d,29,13,73,"#de7282","#a84f61")
        awning(d,206,13,73,"#6ab87d",IVY)
        # The western flower and perfume stalls are backed by the wall
        # separating them from the service entrance and delivery alley.
        counter(d,62,118,47,BLUE)
        for x,c in ((70,ICE),(83,RED),(96,"#967fb8")):vase(d,x,119,c)
        counter(d,66,163,43,BLUE)
        for x,c in ((75,"#9474b2"),(87,GREEN)):vase(d,x,164,c)
        d.rectangle((96,161,108,167),fill=BLUE,outline=INK)
        d.line((99,164,105,164),fill=MILK)
        for y in (124,144,164,208,228,248):
            d.rectangle((48,y,63,y+19),fill=OCHRE,outline=INK)
            d.line((50,y+1,50,y+17),fill=LIGHT,width=2)
            d.line((59,y+1,59,y+17),fill=BRASS,width=2)
            d.line((48,y+2,63,y+2),fill=MILK)
        for a in (184,203):
            d.line((49,a,63,a),fill=DARK,width=2)
            d.line((49,a+2,63,a+2),fill=LIGHT)
        d.rectangle((64,184,76,207),fill=OCHRE,outline=INK)
        d.rectangle((48,192,62,203),fill="#d6bc89",outline=BRASS)
        d.rectangle((46,144,65,158),fill=BLUE,outline=INK)
        d.line((50,151,60,151),fill=MILK)
        d.line((54,147,50,151,54,155),fill=MILK,width=2)
        for y in (182,198,214,230,246):
            bin_lid(d,13,y)
        d.rectangle((32,255,47,271),fill="#ceae77",outline=OCHRE)
        d.line((33,269,46,269),fill=MILK)
        for a in range(16,80,16):bin_lid(d,a,276)
        # A visible ledge on the real, one-cell-deep counters.
        d.rectangle((208,176,271,191),fill=IVY,outline=INK)
        d.rectangle((208,176,271,185),fill=BRASS,outline=DARK)
        d.line((209,183,270,183),fill=LIGHT)
        d.line((210,189,269,189),fill=GREEN)
        d.rectangle((209,178,221,183),fill=BLUE,outline=DARK)
        d.line((212,180,219,180),fill=MILK)
        for x,c in ((227,GREEN),(239,IVY),(251,GREEN),(262,IVY)):
            d.ellipse((x-3,180,x+5,185),fill=OCHRE,outline=DARK)
            for e in (-3,3):
                d.line((x+1,182,x+e,179,x+e,176),fill=c,width=3)
                d.point((x+e,176),fill="#dcee84")
        d.rectangle((192,107,207,128),fill=BLUE,outline=INK)
        d.rectangle((194,109,205,121),fill=MILK)
        for y in (111,114,117):d.line((196,y,202,y),fill=WOOD)
        for x in (116,180):
            for y in (5,295):
                d.rectangle((x-3,y-5,x+4,y+5),fill=BRASS,outline=INK)
                d.line((x,y-4,x,y+4),fill=LIGHT,width=3)
        queue(d,128,0,175,15,IVY)
        queue(d,128,288,175,303,RED)
        queue(d,0,128,15,175,WOOD,True)
        queue(d,288,128,303,175,BLUE,True)
    p.depth.append(spread)
