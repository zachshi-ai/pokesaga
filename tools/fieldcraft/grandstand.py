"""Nimbasa sports grounds: one signed ring lobby, day-specific return pads,
a spectator gallery and distinct surfaces for all five practice areas."""
import math
from PIL import Image, ImageDraw
import numpy as np
from .plan import cells
from .habitation import (each,init,carpet,doormat,trim_room,PALETTES,furnish,
    footprints,conversation,exhibit,casement,clock,wood,stair,leaf,sofa)
from .railway import (DARK,INK,STEEL,LIT,GOLD,PALE,RED,BLUE,number,terrazzo,stripe)
from .tiles import surface,speckle
from .districts import local
from .native import coords
from .east_unova import neighbors

SPORTS={81:"美式橄榄球",82:"棒球",83:"足球",86:"网球",87:"篮球"}
KIT={81:59,82:57,83:58,86:60,87:133}
COLORS={81:("#49558b","#7cabe0"),82:("#ba4e49","#f2a56e"),83:("#106f62","#7ad7b5"),
        86:("#347487","#74d1ce"),87:("#a9493e","#f69c53")}
SMALL="小球场"
LARGE="大运动场"
MILK="#fffcde"
HALLS={79:([81,82,83],LARGE),84:([86,87],SMALL)}
ADVICE={81:"开球线两边都在压低肩膀。等球一离手，四分卫才会往后退。",
    82:"球只要飞过外野那条弧线，坐得最高的观众就有机会接到它了。",
    83:"两个边锋一前一后跑开了。那边的空当，传一脚就能进禁区。",
    86:"我每次走到球网旁，都要蹲下仔细看看边线上的落点。",
    87:"他们投完篮还得立刻跑回去。谁慢了一步，篮下就会空出来。"}
FIXTURES={81:"周三、周六",82:"周日、周一、周四",83:"周二、周五",86:"周日、周一、周三、周五",87:"周二、周四、周六"}


def stadium_badge(d,x,y,n,r=14):
    c,bright=COLORS[n]
    for radius,shade in ((r,INK),(r-1,bright),(r-3,c)):
        d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=shade)
    if n==81:
        d.polygon([(x-9,y+7),(x-6,y-2),(x+1,y-7),(x+9,y-7),(x+6,y+2),
                   (x-1,y+7)],fill="#bc6744",outline=PALE)
        d.line((x-4,y+3,x+5,y-3),fill=PALE,width=2)
        for i in (-3,0,3):
            d.line((x+i-1,y-i//2-2,x+i+1,y-i//2+1),fill=INK)
    else:
        shade={82:MILK,83:MILK,86:"#e1ee68",87:"#feae57"}[n]
        d.ellipse((x-9,y-9,x+9,y+9),fill=shade,outline=INK)
        if n==83:
            for dx,dy in [(0,-7),(-7,-2),(7,-2),(-4,6),(4,6)]:
                d.line((x+dx,y+dy,x,y),fill=INK)
                d.rectangle((x+dx-1,y+dy-1,x+dx+1,y+dy+1),fill=INK)
            d.ellipse((x-3,y-3,x+3,y+3),fill=INK)
        else:
            line={82:RED,86:MILK,87:INK}[n]
            d.arc((x-19,y-9,x-4,y+9),307,53,fill=line,width=2)
            d.arc((x+4,y-9,x+19,y+9),127,233,fill=line,width=2)
            if n==87:
                d.line((x,y-8,x,y+8),fill=INK)
                d.line((x-8,y,x+8,y),fill=INK)


def threshold(d,x,y,c,b,up):
    u=x*16+8;v=y*16+8
    d.rounded_rectangle((u-9,v-9,u+9,v+9),3,fill=c,outline=INK)
    d.rectangle((u-7,v-7,u+7,v+6),outline=b,width=2)
    sign=-1 if up else 1
    d.line((u-4,v-2*sign,u,v+2*sign,u+4,v-2*sign),fill=MILK,width=2)


def notice_board(d,x,y,topics):
    u=x*16+8;v=y*16
    w=len(topics)*17
    for a in (-w+4,w-4):
        d.rectangle((u+a-3,v-18,u+a+3,v+12),fill=STEEL,outline=INK)
        d.line((u+a-2,v-3,u+a-2,v+10),fill=LIT)
        d.line((u+a-5,v+12,u+a+5,v+12),fill=INK,width=3)
    d.rounded_rectangle((u-w-3,v-34,u+w+3,v+5),4,fill=INK,outline=DARK)
    d.rectangle((u-w,v-31,u+w,v+2),fill="#4f6982",outline=LIT)
    for j,n in enumerate(topics):
        stadium_badge(d,u-w+17+34*j,v-14,n)


def lobby_paint(pic,n,theme,pieces):
    d=trim_room(pic,4,2,18,18,theme)
    _,s,c,light,_=theme
    u=11*16+8
    # Ticket check is beside the central pad. The rail opens toward
    # both stair aisles, so the lift can't block the spectator route.
    carpet(d,(9,10,13,18),theme,1)
    sports=HALLS[n][0]
    for j,sport in enumerate(sports):
        stadium_badge(d,u+(2*j-len(sports)+1)*12,199,sport,12)
    for x in (8,14):
        a=x*16+8
        stripe(d,[(a,288),(a,216),(a,86),(u,54)],c,s,3)
    for j in range(6):
        d.rectangle((u-15,29+5*j,u+15,33+5*j),fill=STEEL,outline=INK)
        d.line((u-13,30+5*j,u+13,30+5*j),fill=LIT)
    threshold(d,11,1,c,light,True)
    doormat(d,10,19,3,theme)
    for x in [6,16]:
        notice_board(d,x,6,HALLS[n][0])
    d.rounded_rectangle((150,92,217,122),5,fill=STEEL,outline=INK,width=2)
    d.rectangle((155,96,212,114),fill=DARK,outline=light)
    for j in range(3):
        x=163+j*21
        d.rectangle((x-6,99,x+6,110),fill=c,outline=INK)
        number(d,x,105,j+1)
    for x in (155,212):
        d.rounded_rectangle((x-7,113,x+7,145),2,fill=LIT,outline=INK)
        d.line((x-3,118,x-3,140),fill=PALE,width=2)
        d.rectangle((x-5,124,x+5,137),fill=s,outline=INK)
        d.rectangle((x-3,126,x+3,131),fill="#61eda0")
    d.rounded_rectangle((167,116,200,150),4,fill=s,outline=INK)
    d.rectangle((171,118,196,143),fill=DARK,outline=GOLD)
    threshold(d,11,8,c,light,True)
    furnish(d,theme,pieces)


@each([79,84])
def ground_floor(p):
    n=int(p.data["unova_zone_id"])
    sports,name=HALLS[n]
    p.data["name"]="雷文市·"+name
    theme=PALETTES[0 if n==79 else 2]
    floor=cells(4,2,18,18)|cells(10,19,12,19)|{(11,1)}
    seats=[("sofa",5,11,2),("leaf",4,11),("leaf",18,11),("sofa",16,11,2),
        ("leaf",18,18),("leaf",4,18),("gallery",13,2,3),("tv",7,2,2)]
    wall=cells(5,6,7,6)|cells(15,6,17,6)|cells(10,7,12,7)|{(9,8),(13,8)}|footprints(seats)
    init(p,(10,17),(3,0,20,21),floor,wall=wall,
         anchors=[(11,11),(10,11),(12,11),(8,12),(14,12),(11,12)])
    p.art["field_framing"]={"zoom":1.37,"views":[[11,10,11,10,43],[11,17,11,8,57,1.18]]}
    days=next(w for w in p.warps if w["at"]==[11,8])["to"]
    assert {int(t["map"].split("_")[-1])for t in days["unova_stadium_days"]}==set(sports)
    for t in [days]+days["unova_stadium_days"]:
        sport=int(t["map"].split("_")[-1])
        t["at"]=list(LANDINGS[sport])
        t["sport"]=SPORTS[sport]
    # Arrival at y=9, one pace outside the pad. Numeric cast entries that
    # sealed a timed performance are not active in this practice session.
    p.data["clear_entries"]=[[10,18],[11,9],[11,2]]
    for x in [5,6,7,15,16,17]:
        exhibit(p,x,6,"\n".join([SPORTS[s]+"　"+FIXTURES[s] for s in sports]))
        p.objects[-1]["fixtures_board"]=True
    for x in [10,11,12]:
        exhibit(p,x,7,"中间的闸机通往今天的练习场。绕到后面的楼梯，可以上看台。")
    for actor in p.npcs:
        if actor["at"]==[11,14]:
            actor.update(name="引导员",lines=["中间是练习场入口，沿两侧引导线到后面上看台。"],fixtures_board=True)
        elif actor["at"]==[6,3]:actor.update(name="小观众",lines=["跑到这里来，是为了能赶上看台第一排的好位置。"])
        elif actor["at"]==[5,16]:actor.update(name="观众",lines=["练习结束后，球迷也会拿出精灵球，互相切磋。"])
        else:actor.update(name="观众",lines=["我习惯从大门直走。看见绿色指示灯，就知道今天练哪种球了。"])
    p.linking([(10,18),(11,15),(8,11),(6,7),(8,5),(11,2),(14,5),(16,7),(14,9),(11,9),(12,14),(12,18)])
    p.depth.append(lambda pic:lobby_paint(pic,n,theme,seats))


LANDINGS={81:(9,28),82:(9,60),83:(10,28),86:(6,24),87:(6,24)}


def spectator(d,u,v,key,look="south"):
    # Gaps between families, a few paired scarves and small caps. The
    # rear bank faces the field rather than turning toward the camera.
    coat=("#bf464b","#457ba8","#e59038","#518251","#93538e")[(key//73)%5]
    hair=("#493749","#7c4a38","#af7448","#e7ac5b")[(key//31)%4]
    skin=("#f5ca9a","#cf895f","#f7bc82")[(key//23)%3]
    d.rounded_rectangle((u-5,v-5,u+4,v+1),2,fill=coat,outline=INK)
    d.line((u-3,v,u+2,v),fill=PALE)
    d.ellipse((u-5,v-15,u+4,v-5),fill=hair,outline=INK)
    if look=="north":
        d.line((u-2,v-13,u+1,v-13),fill="#fff1c0" if key%7==1 else hair)
    else:
        offset={"west":-2,"east":2,"south":0}[look]
        a=u+offset
        d.rectangle((a-3,v-10,a+2,v-6),fill=skin)
        for i in (-2,1):
            if abs(offset+i)<4:d.point((a+i,v-9),fill=INK)
    if key%3==2:
        d.line((u-4,v-12,u+3,v-12),fill=coat,width=3)
        d.line((u-3,v-13,u,v-13),fill=PALE)


def side_rows(d,left,right,t,b,c,s,east):
    for j,v in enumerate(range(t,b-9,16)):
        for i,u in enumerate(range(left+6,right-6,15)):
            if j%9==0:
                for k in range(4):d.line((u,v+4*k,u+13,v+4*k),fill=LIT)
                continue
            d.rounded_rectangle((u,v,u+11,v+13),3,fill=c if v%112 else STEEL,outline=DARK)
            d.line((u+2,v+1,u+8,v+1),fill=s)
            x=u+1 if east else u+10
            d.line((x,v+3,x,v+11),fill="#d5bfc1",width=2)
            key=speckle(i,j,left+36)
            if key%10<4:spectator(d,u+6,v+11,key,"east" if east else "west")


def rows(d,x,y,n,heights,shade,people,look="south"):
    """Two aisles break up the bank. Spectators occupy seats only."""
    l=x;r=x+16*n-1
    d.rectangle((l,y-12,r,y+16*heights+4),fill=INK)
    for k in range(heights):
        v=y+k*16
        d.rectangle((l,v-10,r,v+5),fill="#5b6578",outline=INK)
        d.line((l,v+5,r,v+5),fill=LIT,width=2)
        for i in range(n):
            u=x+16*i
            if i%11 in (0,10):
                for h in range(3):d.line((u,v-8+h*4,u+15,v-8+h*4),fill=LIT)
                continue
            d.rounded_rectangle((u+1,v-9,u+14,v+3),2,fill=shade,outline=INK)
            d.line((u+3,v-7,u+12,v-7),fill=LIT,width=1)
            d.line((u+2,v-1,u+13,v-1),fill=INK,width=2)
            key=speckle(i,k,x+y)
            if people and (key%10)<4:spectator(d,u+8,v,key,look)


def board(d,x,y,n):
    c,bright=COLORS[n]
    d.rounded_rectangle((x-53,y-27,x+53,y+18),3,fill=STEEL,outline=INK,width=2)
    d.rectangle((x-49,y-24,x+49,y+11),fill="#173448",outline=LIT)
    for k in (-1,1):
        u=x+k*31
        d.rectangle((u-13,y-19,u+13,y-14),fill=c if k<0 else bright)
        for j in range(2):number(d,u-4+9*j,y-2,0,GOLD)
        d.line((u-9,y+6,u+9,y+6),fill=STEEL,width=2)
    stadium_badge(d,x,y-6,n)


def watchers(pic,n,theme,pieces,border,practice):
    d=terrazzo(pic,border)
    football=practice in (81,82,83)
    c,lit=COLORS[practice]
    # Look down from the seats at the practice floor, behind the rail.
    d.rectangle((0,0,511,251),fill="#4a9c68" if football else "#a8664a",outline=INK,width=2)
    grass=football
    for y in range(16):
        for x in range(32):
            u=x*16;v=y*16
            if grass:
                if (x//4)%2:d.rectangle((u,v,u+15,v+15),fill="#4a9061")
            else:pic.paste(surface("teak",speckle(x,y)%4),(u,v))
    if practice==82:
        d.polygon([(182,0),(330,0),(372,52),(256,167),(140,52)],fill="#c69668",outline=PALE,width=2)
        d.polygon([(204,0),(308,0),(350,52),(256,146),(162,52)],fill="#69a863")
        for a,b in [(256,156),(152,52),(360,52)]:
            d.polygon([(a-9,b),(a,b-9),(a+9,b),(a,b+9)],fill=MILK)
        d.ellipse((236,33,276,72),fill="#c69668")
        d.line((249,52,263,52),fill=PALE,width=3)
        d.line((94,0,256,162,418,0),fill=MILK,width=2)
    elif practice==83:
        d.line((0,167,511,167),fill=MILK,width=3)
        d.line((256,0,256,167),fill=MILK,width=3)
        d.ellipse((197,-59,315,59),outline=MILK,width=3)
        for l,r in [(-2,86),(426,514)]:
            d.rectangle((l,-2,r,110),outline=MILK,width=3)
    elif practice==86:
        d.rectangle((32,0,479,182),fill="#398e7c",outline=MILK,width=2)
        d.line((32,153,479,153),fill=MILK,width=2)
        d.line((131,0,131,153),fill=MILK,width=3)
        d.line((381,0,381,153),fill=MILK,width=3)
        d.rectangle((253,0,260,183),fill=INK)
        for y in range(0,180,6):d.line((254,y,259,y),fill=LIT)
    elif grass:
        for a in range(48,480,52):
            d.line((a,0,a,190),fill=MILK,width=2)
            for v in range(0,170,38):d.line((a-4,v,a+4,v),fill=MILK)
        d.line((0,187,511,187),fill=MILK,width=4)
    else:
        d.rectangle((52,0,458,176),fill="#3f94aa",outline=MILK,width=3)
        d.line((256,0,256,175),fill=MILK,width=3)
        d.ellipse((210,-46,302,46),outline=MILK,width=3)
        for a in [91,419]:d.ellipse((a-77,-89,a+77,89),outline=MILK,width=2)
    drills={
        81:((178,48),(228,92),(228,43),(284,45),(282,92),(360,112)),
        82:((256,54),(355,50),(145,60),(232,149),(256,180)),
        83:((82,51),(222,40),(307,111),(431,36),(185,125)),
        86:((102,119),(419,67),(166,40),(343,128)),
        87:((118,44),(182,99),(308,74),(349,111),(392,75))}
    for i,(x,y) in enumerate(drills[practice]):
        d.ellipse((x-7,y-2,x+7,y+2),fill="#344955")
        d.line((x-2,y-5,x-4,y),fill=INK,width=3)
        d.line((x+2,y-5,x+4,y),fill=INK,width=3)
        d.rounded_rectangle((x-5,y-11,x+5,y-4),2,fill=c if i%2 else MILK,outline=INK)
        d.line((x-1,y-9,x+1,y-9),fill=lit)
        d.ellipse((x-4,y-18,x+4,y-10),fill="#efb67e",outline=INK)
        d.chord((x-4,y-18,x+4,y-10),175,355,fill=c if practice in (81,82) else INK)
    rows(d,0,208,32,4,theme[2],True)
    d.rectangle((0,260,511,282),fill=STEEL,outline=INK)
    d.line((0,267,511,267),fill=lit,width=4)
    for a in range(0,512,16):
        d.line((a,256,a,278),fill=INK,width=3)
    d.line((0,256,511,256),fill=PALE,width=3)
    rows(d,0,378,9,4,theme[2],True)
    rows(d,368,378,9,4,theme[2],True)
    furnish(d,theme,pieces)
    stripe(d,[(256,443),(256,335)],c,theme[1],5)
    for a in (225,287):
        stripe(d,[(a,425),(a,387)],lit,theme[1],3)
    for i,s in enumerate(HALLS[n-1][0]):
        stadium_badge(d,86+166*i if n==80 else 86+i*334,268,s)
    doormat(d,15,29,3,theme)


@each([80,85])
def gallery(p):
    n=int(p.data["unova_zone_id"])
    p.data["name"]=HALLS[n-1][1]+"·看台"
    theme=PALETTES[0 if n==80 else 2]
    ground=cells(4,18,27,21)|cells(8,22,23,22)|cells(13,22,18,28)|cells(9,26,22,28)|cells(15,29,17,29)
    pieces=[("sofa",5,21,3),("sofa",24,21,3),("leaf",4,21),("leaf",27,21),
        ("leaf",9,28),("leaf",22,28),("tea",10,27,2),("tea",20,27,2)]
    init(p,(16,27),(0,6,32,31),ground,wall=footprints(pieces),
         anchors=[(14,19),(12,20),(16,20),(10,20),(21,20),(15,21)])
    p.art["field_framing"]={"zoom":1.5,"views":[[16,18,32,9,92,1.08],[16,26,18,10,68,1.22]]}
    for x in range(4,28):
        exhibit(p,x,17,"从看台能望到整个练习场。想见队员，可以下楼走中间的闸机。")
    for x in (10,20):
        exhibit(p,x,27,"栏杆旁边的座位可以看清边线。两侧球迷的欢呼声一下子传了过来。")
    conversation(p,[("小观众","站在这里，球场看起来正好像一块拼起来的地毯。"),
        ("球迷","在楼下看不出来的跑位，到看台上一眼就能看清了。"),
        ("引座员","北边的栏杆旁视野最好。下楼记得走南边。")])
    p.linking([(15,28),(16,24),(15,20),(5,18),(9,20),(26,19),(18,21),(17,28)])
    border=np.zeros_like(p.dry)
    for x,y in ground:border[y,x]=True
    # Use the same ordered list as the actual lobby warp. The room of
    # the upper gallery doesn't change, only its view over the railing.
    from .avenues import room
    lobby=room(p.region,p.region+"_zone_"+str(n-1))
    days=next(w for w in lobby["warps"] if w["at"]==[11,8])["to"]["unova_stadium_days"]
    choices=[int(row["map"].split("_")[-1]) for row in days]
    assert set(choices)==set(HALLS[n-1][0])
    p.data["unova_dynamic_exits"]=True
    p.data["unova_gallery"]=[["res://assets/street_layers/"+p.id+("-pitch%d"%s if s!=choices[0] else "")+".png",0,0]for s in choices]
    p.depth.append(lambda pic:watchers(pic,n,theme,pieces,border,choices[0]))
    p.gallery_views={}
    for sport in sorted(set(choices)-{choices[0]}):
        image=Image.new("RGBA",(512,512))
        watchers(image,n,theme,pieces,border,sport)
        p.gallery_views[sport]=image


def grass(pic,d,l,t,r,b,band=5):
    # A change across a mowing stripe is a value change, not a material.
    d.rectangle((l,t,r,b),fill="#5ba46a")
    for u in range(l,r,2*band*16):d.rectangle((u,t,min(u+band*16-1,r),b),fill="#62ae6d")
    for y in range(t,b-3,9):
        for x in range(l,r-12,13):
            v=speckle(x,y,32)
            if v%3:continue
            a=x+(v%8);h=y+v%3
            d.line((a,h,a+2,h),fill="#478d60")
            d.point((a+3,h+1),fill="#85be71")


def yard_lines(d):
    l,r=114,908;t,b=112,374
    d.rectangle((l,t,r,b),outline=MILK,width=3)
    for i in range(11):
        x=191+64*i
        d.line((x,t,x,b),fill=MILK,width=3 if i in (0,5,10) else 1)
        if not i or i==10:continue
        for offset in [30,236]:
            number(d,x-6,t+offset,5-abs(5-i))
            number(d,x+6,t+offset,0)
        for y in [t+87,b-87]:
            for a in range(x-57,x+63,13):d.line((a,y,a,y+4),fill=MILK)
    for i,shade in [(114,"#345ea0"),(834,"#a65853")]:
        d.rectangle((i+4,t+4,i+71,b-4),fill=shade)
        for j in range(6):
            v=t+22+j*42
            for k in (-1,1):
                d.line((i+20,v-7,i+36,v+8,i+52,v-7),fill=PALE,width=4)
    # Both goal assemblies occupy solid bases.
    for x in [104,904]:
        d.ellipse((x-11,254,x+12,270),fill="#49714c")
        d.ellipse((x-8,252,x+8,267),fill=INK)
        d.ellipse((x-7,250,x+7,264),fill=BLUE,outline=INK)
        for w,c in ((7,INK),(4,GOLD)):
            d.line((x,247,x,202),fill=c,width=w)
            d.line((x-23,171,x-23,202,x+23,202,x+23,171),fill=c,width=w)
        d.rectangle((x-6,226,x+6,260),fill=BLUE,outline=INK)
        d.line((x-3,228,x-3,257),fill=LIT,width=3)
        for ty in (234,253):
            d.rectangle((x-6,ty,x+6,ty+2),fill=GOLD,outline=INK)
    stadium_badge(d,511,242,81,25)


def soccer(d):
    l,t,r,b=117,105,887,365
    d.rectangle((l,t,r,b),outline=MILK,width=3)
    d.ellipse((446,179,558,291),outline=MILK,width=3)
    d.line((502,t,502,b),fill=MILK,width=3)
    d.ellipse((498,231,506,239),fill=MILK)
    for x,s in ((l,1),(r,-1)):
        for w,h in ((50,51),(120,102)):
            a,c=sorted([x,x+w*s])
            d.rectangle((a,235-h,c,235+h),outline=MILK,width=3)
        k=x+87*s
        d.ellipse((k-3,232,k+3,238),fill=MILK)
        d.arc((k-53,182,k+53,288),307 if s==1 else 127,53 if s==1 else 233,fill=MILK,width=3)
        a,c=sorted([x,x-s*26])
        d.rectangle((a,198,c,273),fill="#4a876c",outline=INK,width=2)
        for y in range(200,270,6):d.line((a+2,y,c-2,y),fill="#bddad1")
        for u in range(a+3,c-2,5):d.line((u,200,u,271),fill=PALE)
        d.line((x,273,x,198),fill=MILK,width=5)
        for v in (t,b):
            d.line((x,v,x,v-17),fill=INK,width=3)
            d.polygon([(x,v-22),(x+13*s,v-18),(x,v-13)],fill="#ffb650",outline=INK)


def diamond(d):
    # Home, third, second and first form a square in the visitor view.
    u=516;v=803
    cream="#fcefd5"
    d.pieslice((u-754,v-754,u+754,v+754),227,313,fill="#c79664")
    d.pieslice((u-726,v-726,u+726,v+726),227,313,fill="#70af69")
    for r in range(550,280,-90):
        d.arc((u-r,v-r,u+r,v+r),227,313,fill="#67aa68",width=44)
    d.ellipse((u-59,v-59,u+59,v+59),fill="#c9905d")
    d.polygon([(u-234,v-234),(u,v-468),(u+234,v-234),(u,v)],fill="#ca9866")
    d.polygon([(u-197,v-234),(u,v-431),(u+197,v-234),(u,v-37)],fill="#69ac61")
    d.line((79,v-437,u,v,953,v-437),fill=cream,width=3)
    for a,b in [(u-234,v-234),(u+234,v-234),(u,v-468)]:
        d.polygon([(a-10,b),(a,b-10),(a+10,b),(a,b+10)],fill=cream,outline="#976959")
    d.ellipse((u-49,v-283,u+49,v-185),fill="#ca9866",outline="#b87d4e",width=2)
    d.line((u-12,v-234,u+12,v-234),fill=cream,width=6)
    d.polygon([(u-9,v-11),(u+9,v-11),(u+9,v+1),(u,v+9),(u-9,v+1)],fill=cream)
    for s in (-1,1):
        a=u+s*30
        d.rectangle((a-11,v-22,a+11,v+20),outline=cream,width=2)
        a=u+s*160
        d.ellipse((a-35,v-28,a+35,v+35),outline=cream,width=3)
    for x,y in ((136,184),(880,184)):
        d.line((x,y,x,y+40),fill=INK,width=4)
        d.line((x,y,x,y+38),fill=GOLD,width=2)


def tennis(d):
    d.rectangle((65,156,445,309),fill="#4b938c",outline=PALE,width=3)
    d.rectangle((66,177,444,288),fill="#4288a4",outline=PALE,width=3)
    for x in [155,355]:d.line((x,178,x,286),fill=PALE,width=3)
    d.line((155,232,355,232),fill=PALE,width=2)
    d.rectangle((241,167,270,316),fill="#265263",outline=INK,width=2)
    for y in range(168,315,6):d.line((243,y,268,y),fill=LIT)
    for x in range(244,270,6):d.line((x,169,x,314),fill=STEEL)
    d.line((257,169,257,315),fill=PALE,width=3)
    for y in (167,315):
        d.rectangle((249,y-7,263,y+5),fill="#456281",outline=INK,width=2)
        d.rectangle((251,y-6,261,y-1),fill=PALE)


def hoops(d):
    l,r,t,b=77,435,153,339
    blue="#4388a5";orange="#c0573d"
    d.rectangle((l,t,r,b),outline=MILK,width=3)
    d.line((256,t,256,b),fill=MILK,width=3)
    d.ellipse((223,213,289,279),fill=blue,outline=MILK,width=3)
    stadium_badge(d,256,246,87)
    for x,s in ((l,1),(r,-1)):
        a,c=sorted([x,x+75*s])
        d.rectangle((a,216,c,276),fill=blue,outline=MILK,width=2)
        u=x+75*s
        d.ellipse((u-31,215,u+31,277),outline=MILK,width=2)
        u=x+25*s
        d.arc((u-98,161,u+98,331),270 if s==1 else 90,90 if s==1 else 270,fill=MILK,width=3)
        d.line((x-1*s,243,u,212),fill=INK,width=7)
        d.rectangle((u-15,191,u+15,213),fill=LIT,outline=INK)
        d.rectangle((u-12,193,u+12,210),fill="#6695b3",outline=MILK)
        d.rectangle((u-5,200,u+5,210),outline=MILK,width=1)
        d.ellipse((u-10,206,u+10,226),fill=MILK,outline=INK)
        for k in range(-5,6,4):d.line((u+k-2,211,u+k+1,223),fill=STEEL)
        d.ellipse((u-11,203,u+11,214),fill=orange,outline=INK)
        d.ellipse((u-8,205,u+8,211),fill="#814540")


def bucket(d,x,y):
    a=x*16+16;b=y*16+8
    d.ellipse((a-13,b+10,a+14,b+19),fill="#46845c")
    d.rectangle((a-13,b-12,a+13,b+13),fill=BLUE,outline=INK,width=2)
    for v in range(b-4,b+13,4):d.line((a-10,v,a+10,v),fill=LIT)
    d.ellipse((a-14,b-20,a+14,b-5),fill=STEEL,outline=INK)
    for i in range(8):
        u=a-9+i%4*6;v=b-15+i//4*5
        d.ellipse((u-3,v-4,u+4,v+3),fill=PALE,outline=INK)
    d.line((a-11,b-5,a+11,b-5),fill="#80bade",width=2)
    for u in (-8,8):d.ellipse((a+u-3,b+11,a+u+3,b+17),fill=INK)


def practice(pic,p,n):
    wide=n in [81,82,83]
    c,s=COLORS[n]
    x,y=LANDINGS[n]
    a=64;r=pic.width-64
    t=64 if wide else 128
    b=y*16
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width,pic.height),fill=DARK)
    # Banked bleachers lie outside the walk mask. The white entrance
    # aisle continues through them across the exact return pad.
    for left,right in [(1,a-1),(r,pic.width-2)]:
        d.rectangle((left,t-2,right,b+9),fill=INK)
        side_rows(d,left,right,t,b,c,s,left==1)
    d.rectangle((0,t-9,pic.width,t+1),fill=STEEL,outline=INK)
    rows(d,0,t-40,p.w,2,c,True)
    board(d,pic.width//2,t-35,n)
    if wide:
        grass(pic,d,a,t,r-1,b-1,5 if n!=82 else 12)
        d.rectangle((a,t,r-1,t+15),fill="#497f61")
        d.rectangle((a,b-64,r-1,b-1),fill="#58975e")
        for sign in (0,1):
            u=87 if sign==0 else r-116
            d.rounded_rectangle((u,t-12,u+96,t+5),4,fill=INK,outline=PALE)
            for h in range(7):
                d.line((u+8+13*h,t-8,u+12+13*h,t-2),fill=s,width=3)
        if n==81:yard_lines(d)
        if n==82:
            diamond_view=pic.copy()
            diamond(ImageDraw.Draw(diamond_view))
            pic.paste(diamond_view.crop((a,t+8,r,b)),(a,t+8))
            bucket(d,8,10);bucket(d,52,54)
        if n==83:soccer(d)
        # A pale border is only a touchline. Equipment and benches have
        # a heavier footprint and occupy the matching hard cells.
        for sign in (0,1):
            h=32+9*sign
            sofa(d,h,y-2,5,(s,INK,c,s,"quay"))
    else:
        for j in range(8,24):
            for i in range(4,28):
                pic.paste(surface("teak" if n==87 else "quay",speckle(i,j,12)%4),(i*16,j*16))
        if n==86:tennis(d)
        else:hoops(d)
    rows(d,0,b+16,x-1,2,c,True,"north")
    rows(d,(x+2)*16,b+16,p.w-x-2,2,c,True,"north")
    d.rectangle(((x-1)*16,b,(x+2)*16-1,b+32),fill=STEEL,outline=INK)
    d.line(((x-1)*16+2,b,(x-1)*16+2,b+30),fill=GOLD,width=2)
    d.line(((x+2)*16-3,b,(x+2)*16-3,b+30),fill=GOLD,width=2)
    threshold(d,x,y+1,c,s,False)


@each([81,82,83,86,87])
def match_day(p):
    n=int(p.data["unova_zone_id"])
    x,y=LANDINGS[n]
    title=SPORTS[n]
    p.data["name"]="雷文市·"+title+"场"
    p.data["unova_sport"]=title
    p.data["clear_entries"]=[[x,y]]
    for w in p.warps:w["to"]["at"]=[11,9]
    wide=n in (81,82,83)
    a=4 if wide else 8
    right=59 if wide else 27
    grass=cells(4,a,right,y-1)|cells(x-1,y,x+1,y+1)
    wall={
        81:cells(6,15,6,16)|cells(56,15,56,16),
        82:cells(8,10,9,11)|cells(52,54,53,55),
        83:cells(5,12,7,17)|cells(55,12,57,17),
        86:cells(15,10,16,20),
        87:{(5,15),(26,15)}
    }[n]
    if wide:wall|=cells(32,y-2,36,y-2)|cells(41,y-2,45,y-2)
    cast={tuple(i["at"]) for i in p.data["unova_cast"] if len(i.get("at",()))==2}
    if not cast<=grass-wall:raise ValueError((p.id,"misplaced player",cast-(grass-wall)))
    u=31 if wide else 15
    anchors=[(u+i,a+1) for i in [0,-2,2,-4,4,6]]
    init(p,(x,y-1),(0,0 if wide else 4,p.w,p.h if wide else 30),grass,wall=wall,anchors=anchors)
    views=[[x,y,15,13,43,1.28]]
    if n==82:views.extend([[32,51,19,16,77,1.1],[32,36,21,13,19,1.2]])
    p.art["field_framing"]={"zoom":1.44,"views":views}
    # Retain every native fixture and fixture-local id needed by
    # trainers. Restore the practice players who have no trainer script.
    occupied={tuple(npc["at"])for npc in p.npcs}
    for j,source in enumerate(p.data["unova_cast"]):
        if source["model"]!=KIT[n] or source["script"]>=3000:continue
        place=tuple(source["at"])
        if place not in occupied and place not in p.guests:
            p.reserved.discard(place)
            local(p,*place,title+"选手",ADVICE[n],KIT[n],source.get("facing","down"))
            p.npcs[-1]["unova_local_id"]=source["local_id"]
            occupied.add(place)
    for j,person in enumerate(p.npcs):
        if person.get("unova_gfx")!=KIT[n]:continue
        person["name"]=title+"选手"
        person["lines"]=[(ADVICE[n],"带队的教练把练习排在"+FIXTURES[n]+"。到时候再来一起练吧。","热身的时候可以在场边走走。比赛一开始就要把场地让出来。")[j%3]]
    if n==82:
        # The event bank only stations the conversational drills, mostly
        # in left field. Reserve the bases, trainer triggers and walk lanes.
        for px,py,job,line,face in [
            (31,13,"中外野手","跑动时一边看球，一边听左右两侧的队友喊话。","down"),
            (43,27,"游击练习生","球在空中时，接应的人已经在往垒包移动了。","down"),
            (32,35,"投手","站稳，再看捕手给的暗号。","down"),
            (47,35,"一垒手","拦住滚地球以后，第一步要往垒包靠！","down"),
            (30,49,"练习打者","一轮五球。先挥两下空棒，找找手感。","up")]:
            if (px,py) in cast or (px,py) in p.guests:raise ValueError((p.id,"practice",job))
            local(p,px,py,job,line,KIT[n],face)
    if wide:
        for i in (32,41):
            for col in range(i,i+5):
                exhibit(p,col,y-2,ADVICE[n])
                p.objects[-1].update(bridge_seat=True,seat_prompt="在替补席上歇一会儿吗？")
    elif n==86:
        for a1 in range(10,21):
            for col in [15,16]:exhibit(p,col,a1,"网带绷得很紧。要到对面，可以从球场两头绕过去。")
    else:
        for a1 in [5,26]:exhibit(p,a1,15,"篮筐与地板之间装着厚厚的保护垫。")
    p.linking([(x,y),(x,y-1),(5,y-2),(5,a+1),(u,a+1),(right-1,a+1),
               (right-1,y-1),(x,y-1),(x,y)])
    p.depth.append(lambda pic:practice(pic,p,n))


from .studio import star


def theatre(pic,pieces):
    theme=PALETTES[3]
    d=trim_room(pic,1,2,28,19,theme,floor="teak",windows=[(3,3),(21,3)])
    # Dressing rooms, programme gallery and central stage. The stairs come
    # through the footlights on the same three steps as the collision cut.
    for x in (39,402):
        for i in range(3):
            u=x+i*24
            d.rounded_rectangle((u,4,u+21,38),3,fill="#533851",outline=INK)
            d.rectangle((u+3,6,u+17,34),fill="#8dbdcd",outline=PALE)
            d.line((u+5,21,u+15,11),fill="#b5e5ef",width=2)
            for j in range(3):
                d.ellipse((u+1,8+j*9,u+4,11+j*9),fill=GOLD)
    wood(d,127,21,335,159)
    for j in range(9):
        u=131+j*23
        d.rectangle((u,12,u+22,46),fill="#453957",outline=INK)
        d.line((u+2,17,u+2,43),fill="#64507d",width=3)
    for j in range(5):
        star(d,168+j*32,27+abs(2-j)*4,13 if j==2 else 8,GOLD,INK)
    for v in range(47,144,8):
        d.line((132,v,330,v),fill="#ae6e57")
        d.line((132,v+1,330,v+1),fill="#e3aa7a")
    for l in (127,293):
        for i in range(6):
            a=l+7*i
            d.rounded_rectangle((a,1,a+8,51+abs(i-3)*4),3,fill="#942f55",outline=INK)
            d.line((a+3,4,a+3,48),fill="#dc5568",width=2)
        d.line((l,41,l+40,41),fill=GOLD,width=3)
    d.rectangle((125,0,336,12),fill="#713150",outline=INK)
    for x in range(129,333,8):
        d.ellipse((x,4,x+3,7),fill=PALE if x%3 else GOLD)
    for x in [144,312]:
        d.rounded_rectangle((x-11,52,x+10,122),4,fill="#312c45",outline=INK,width=2)
        for v in [68,89,110]:
            for r,c in [(9,"#6b5d7a"),(7,"#443157"),(3,"#c7a49a")]:
                d.ellipse((x-r,v-r,x+r,v+r),fill=c)
    for h in (35,32,30):
        d.ellipse((231-h,89-h,231+h,89+h),fill=GOLD if h==32 else "#a23e5d",outline=INK)
    star(d,231,89,22,PALE,INK)
    for a,b in [(131,207),(256,331)]:
        d.rectangle((a,143,b,159),fill="#442f4b",outline=INK)
        for u in range(a+4,b-6,12):
            d.ellipse((u,146,u+7,153),fill="#ef9e8f",outline=INK)
            d.line((u+2,148,u+5,148),fill=PALE,width=2)
    for v in range(143,160,4):
        d.rectangle((208,v,255,v+3),fill="#d8af89",outline="#846147")
    carpet(d,(11,11,17,19),("#efdfb4","#613c58","#ad4165","#ed9f70","plank"),1)
    for j in range(5):
        star(d,232+(j-2)*17,218+abs(2-j)*5,9 if j==2 else 6,"#ffe98b","#80374d")
    for x in [10,18]:
        for j in [12,16]:
            star(d,x*16+8,j*16+8,6,"#ffcf68","#935347")
    furnish(d,theme,pieces)
    doormat(d,13,20,3,theme)


@each([77])
def showhouse(p):
    p.data["name"]="雷文市·音乐剧会馆"
    p.art["field_framing"]={"zoom":1.42,"views":[[14,11,15,13,51],[14,18,14,10,91,1.07]]}
    p.data["unova_staging"]={"u1_musical":{"story":[13,13]}}
    pieces=[("books",1,8,3),("tea",5,6,2),("leaf",7,2),("sofa",4,15,4),("leaf",3,15),
        ("tv",23,8,3),("work",21,4,3),("sofa",22,15,4),("leaf",26,15),("leaf",28,7),
        ("work",2,18,3),("leaf",9,19),("leaf",19,19),("gallery",22,18,3)]
    floor=cells(1,2,28,19)|cells(13,20,15,20)
    wall=cells(8,9,12,9)|cells(16,9,20,9)|cells(8,3,9,7)|cells(19,3,20,7)|footprints(pieces)
    init(p,(14,18),(0,0,30,21),floor,wall=wall,
         anchors=[(13,13),(12,13),(16,13),(14,11),(17,14),(14,15)])
    p.linking([(13,19),(14,12),(15,9),(14,5),(11,5),(5,4),(2,9),(5,13),(9,16),
               (20,16),(21,10),(27,9),(27,4),(24,6),(18,7),(15,9),(15,19)])
    for x,y,line in [(3,8,"节目单用四种颜色标出了登场的顺序。"),
                   (23,4,"演出服上的针脚很细，旁边的小礼帽上别着一片羽毛。"),
                   (24,8,"后台屏幕上演示着挥手和转身的动作。节拍对上，观众便会鼓掌。"),
                   (23,18,"有观众在海报上写了一行字。今晚的小演员，谢幕时也记得鞠躬了！"),
                   (3,18,"音乐剧报名处在舞台台阶前。带上一位伙伴，找团长领一套装饰品。")]:
        exhibit(p,x,y,line)
    neighbors(p,{(2,4):("造型师","把丝带系成蝴蝶结，跑起来的时候它也会跟着跳。"),
        (7,12):("领队","它只要看见舞台上的星星，就会立刻站得笔直。"),
        (11,7):("舞台助理","灯亮的时候，踩住正中央那颗星就好。"),
        (17,3):("灯光师","灯一关，观众席很安静。我最喜欢灯亮前那一瞬间。"),
        (26,4):("道具师","一顶帽子也有好多种戴法。你想让伙伴显得更帅气吗？"),
        (26,6):("演员","第一步踩错拍也没关系。我第一次登台，连挥手的方向都弄反了。"),
        (26,11):("观众","从人群里收到的礼物，可以收进物品箱。")})
    for actor in p.npcs:
        if actor["at"]==[7,12]:actor["facing"]="left"
    p.depth.append(lambda pic:theatre(pic,pieces))


HOMES={
    88:("搬运工之家",4,[("work",5,2,2),("books",11,2,3),("leaf",1,5),("tea",3,7,2),("sofa",10,8,3)],
        "画上标着岩石和凹坑。站在岩石背后朝坑的方向推。"),
    89:("搬运工之家·二楼",2,[("tv",2,2,3),("books",6,2,2),("bed",12,2),("tea",5,6,2),("sofa",9,8,2)],
        "电视画面里，一个人用肩膀抵着一块大圆石。"),
    94:("饲养员之家",1,[("tank",5,2,2),("books",12,2,2),("leaf",1,8),("tea",9,7,2),("sofa",3,8,2)],
        "鱼缸旁贴着宝可梦的成长照片。今天的记录已经写好了。"),
    95:("饲养员之家·二楼",3,[("chart",4,2,3),("bed",1,2),("sofa",11,8,3),("tea",8,8,2),("leaf",13,2)],
        "地图上画了三条散步路线。早晨过桥，傍晚沿着游乐园的花圃绕一圈。"),
    93:("对战爱好会",0,[("gallery",5,2,3),("books",2,2,2),("books",10,2,2),
        ("sofa",2,8,3),("sofa",10,8,3),("tea",3,6,2),("tea",10,6,2),("leaf",1,11),("leaf",13,11)],
        "通讯栏里夹着一张旧车票。大家约好在齿轮站的休息室碰面。")}


@each([88,89,93,94,95])
def suites(p):
    n=int(p.data["unova_zone_id"])
    label,shade,pieces,line=HOMES[n]
    p.data["name"]="雷文市·"+label
    upstairs=n in (89,95)
    living=n in (88,94)
    theme=PALETTES[shade]
    b=12 if n==93 else 9
    floor=cells(1,2,13,b)
    if not upstairs:floor|=cells(6,b+1,8,b+1)
    wall=footprints(pieces)
    from .home_studies import neighbours,apartments
    neighbours(p,n)
    init(p,(11,2) if upstairs else (7,b),(0,0,15,b+2),floor,wall=wall,
        anchors=[(6,4),(5,4),(8,4),(4,5),(8,6),(5,8)])
    conversation(p,{
        88:[("邻居","他最会搬重东西。先找到可以站稳的位置，再想该往哪边推。"),
            ("家人","上楼去看看，电视里正好在讲交手前的训练。"),("住户","去齿轮站的话，从桥边往东走就能看见入口。"),
            ("访客","推不动的时候，先看看石头后面是不是还有空地。")],
        89:[],94:[],
        95:[("邻居","傍晚从桥上看，游乐园的灯一盏一盏全亮了。")],
        93:[("会员","我喜欢和朋友练习双打。选好队伍，再到齿轮站集合。")]
        }[n])
    if n==93:
        p.art["field_framing"]={"zoom":1.45}
        p.reserved.discard((7,9))
        local(p,7,9,"会长","从桥边往东走，齿轮站的 1 号线是单打，3 号线是双打。要查询纪录就走 5 号线。",73)
    exhibit(p,pieces[0][1]+1,2,line)
    p.linking([(11,2) if upstairs else (7,b),(7,6),(6,3),(7,2) if living else (8,4),(11,7)])
    def paint(pic):
        d=trim_room(pic,1,2,13,b,theme)
        if living:stair(d,8,2,True)
        elif upstairs:stair(d,10,2,False)
        else:clock(d,145,15)
        carpet(d,(5,5,9,8) if n!=93 else (5,5,9,10),theme,1 if living else 2)
        furnish(d,theme,pieces)
        apartments(d,n)
        if not upstairs:doormat(d,6,b+1,3,theme)
    p.depth.append(paint)
