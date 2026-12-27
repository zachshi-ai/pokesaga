"""A circular lobby, four elevated quiz decks and an observation ring."""
from PIL import ImageDraw
import numpy as np
from .plan import cells
from .districts import support
from .habitation import PALETTES,INK,GOLD,doormat
from .kalos import (quarter,pin,patch,strip,oval,poly,layout,marker,threshold,RETURNS,
                    resident,rail)
from .pavillon import room,rug,furniture,note,install,doors
from .calanques import require
from .arenas import shape,finish,rosette,entry,mesh
from .tiles import speckle

LIFTS=["tower","zone_79","zone_80","zone_81","zone_82","gym_lumiose"]
CENTRE="lumiose_central"
# The former four doors are the four files of a single fan-shaped
# vestibule. Leaving by any file returns through the plaza facade.
RETURNS[CENTRE,"tower"]=(20,34,"up")
threshold("tower","zone_79",20,13,"up")
for i,mid in enumerate(LIFTS[1:5]):
    doors(mid,(LIFTS[i],18,25,"down"),(LIFTS[i+2],18,9,"up"))
threshold("gym_lumiose","zone_82",15,23,"down")

DYE=["#4cbad2","#d36863","#87c352","#a178d7","#f8c64b","#f3b536"]


def lift(pic,x,y,floor,at_top):
    d=ImageDraw.Draw(pic)
    accent=DYE[floor]
    u=x*16+8;v=y*16
    if at_top:
        d.rounded_rectangle((u-29,v-48,u+28,v+12),6,fill="#414966",outline=INK,width=2)
        for i in [-1,1]:
            a=u+22*i
            d.rectangle((a-5,v-37,a+5,v+10),fill="#8596a3",outline=INK)
            d.rectangle((a-2,v-33,a+2,v+6),fill=accent,outline="#dce0bf")
        d.rectangle((u-16,v-36,u+16,v+11),fill="#98b8bf",outline=INK)
        d.rectangle((u-12,v-32,u+12,v+9),fill="#1c243c",outline="#55688b")
        for k in range(4):
            d.line((u-10,v-8+k*4,u+10,v-8+k*4),fill="#90b4bd",width=2)
        d.line((u-11,v+9,u+11,v+9),fill=GOLD,width=3)
        d.rectangle((u-18,v-46,u+18,v-37),fill="#29304f",outline=INK)
        for i in range(5):
            d.rectangle((u-14+6*i,v-43,u-11+6*i,v-40),fill=GOLD if i<=floor else "#728790")
        d.polygon([(u-4,v+13),(u,v+9),(u+4,v+13)],fill="#fff6da")
    else:
        doormat(d,x,y,1,PALETTES[2])
        for a in [u-16,u+16]:
            d.rounded_rectangle((a-5,v-7,a+5,v+11),2,fill="#758daa",outline=INK)
            d.rectangle((a-3,v-5,a+3,v+8),fill=accent,outline="#e9ebcb")
        d.line((u-26,v+16,u+26,v+16),fill=INK,width=3)


def outlook(p,floor):
    """Lights recede along the river as the quiz decks gain altitude."""
    def city(pic,d):
        mid=p.w*8
        for y in range(0,p.h*16,8):
            fade=min(1,.4+y/(p.h*12))
            band=int(40*fade)
            d.rectangle((0,y,p.w*16,y+8),fill=(24+band,29+band,55+band))
        for i in range(135):
            h=speckle(i,2,13)
            u=h%(p.w*16);v=speckle(i,7,24)%245
            d.line((u,v,u+h%3,v),fill="#acacb9")
        for i in range(2):
            step=23+i*14
            for a in range(0,p.w*16,step):
                h=speckle(a,i,459)
                v=102+floor*26+42*i+h%94
                dark="#3e466b" if not i else "#303654"
                d.rectangle((a,v,a+step-1,p.h*16),fill=dark,outline="#2e314e")
                if h%3:
                    d.polygon([(a,v),(a+step//2,v-18),(a+step-1,v)],fill=dark,outline="#262d48")
                for u in range(a+5,a+step-2,8):
                    for b in range(v+6,min(p.h*16,v+190),12):
                        if speckle(u,b,32)%4==1:
                            d.rectangle((u,b,u+2,b+4),fill=("#ebbc79","#6f9eb3")[i])
        for x in (mid-8*16,mid+8*16):
            for i in range(-1,3):
                d.line((x-15,87+75*i,x+16,162+75*i),fill="#252743",width=5)
                d.line((x+16,87+75*i,x-15,162+75*i),fill="#252743",width=5)
            d.line((x-17,0,x-17,343),fill="#293651",width=6)
            d.line((x+18,0,x+18,343),fill="#293651",width=6)
            d.line((x+17,0,x+17,343),fill="#636478",width=2)
    return city



def furnishings(p,platform,tone=2):
    p.hall=platform
    p.palette=PALETTES[tone]


@quarter("tower",kind="inside")
def foyer(p):
    entries=[w for w in p.warps if w["to"]["map"]=="kalos_"+CENTRE]
    for w,x in zip(entries,(20,21,19,22)):
        w["at"]=[x,35]
        w["trigger"]="step"
    p.ports={tuple(w["at"])for w in p.warps}
    p.targets=p.ports.copy()
    pin(p,spawn=(20,31),side6=(27,21))
    hall=oval(p,(8,13,32,33))|patch(p,(17,13,23,19),(17,30,24,34),(19,35,22,35))
    hall&=~patch(p,(13,12,17,14),(23,12,27,14))
    shape(p,hall,"quay",1.85)
    furnishings(p,hall)
    p.land[oval(p,(12,19,28,30))|patch(p,(19,13,21,34))]="pavers"
    for x in range(19,23):entry(p,x,35,CENTRE,2)
    marker(p,20,13,"up","zone_79")
    require(p,"zone_79","k_prism",msg="电梯暂时停运。去广场上找莎娜和希特隆，一起点亮棱镜塔。")
    finish(p,hall,("#28293f","#555076","#9aaab8","#f2ca75"))
    furniture(p,("green",16,16),("green",24,16),("chart",13,18,3),("work",10,23,4),
        ("green",9,25),("tv",28,19,2),("shelf",26,24,5),("seat",13,29,4),
        ("seat",24,29,4),("pier",17,31),("pier",23,31),("green",17,33),("green",24,33))
    rug(p,(19,31,22,34),tone=2)
    def light(pic):
        d=ImageDraw.Draw(pic)
        lift(pic,20,13,0,True)
        rosette(d,20,24,65,INK,GOLD,8)
        rosette(d,20,24,43,"#336e98","#a6f6f0",4)
        for x in [18,22]:d.line((x*16+8,15*16,x*16+8,19*16),fill="#4cbad2",width=4)
    p.depth.append(light)
    note(p,14,18,"导览图　｜　南门通往中央广场。北边是上行电梯，经过四层问答台就是道馆。")
    note(p,28,19,"夜景摄影展　｜　亮灯的棱镜塔，五条大路在脚下交会。")
    resident(p,12,22,"clerk","迎宾员","参加挑战请走北边的电梯。每层先看剪影，再挑一个答案。")
    resident(p,23,17,"schoolkid","小观众","第三层的题我答错了两次。眼睛要看轮廓，别只看耳朵！","left")
    resident(p,26,26,"beauty","游客","我从北侧广场进城。绕了一大圈，塔就在中间。","left")
    p.linking([(20,34),(20,24),(13,19),(20,14),(27,21),(25,28),(22,34)])


@quarter("zone_79 zone_80 zone_81 zone_82",kind="inside")
def quizzes(p):
    floor=LIFTS.index(p.id[6:])
    pin(p,spawn=(18,21))
    l,r=[(9,27),(7,28),(8,29),(10,26)][floor-1]
    decks=[oval(p,(l,11,r,22)),poly(p,(7,15),(12,10),(23,10),(28,15),(28,18),(23,23),(12,23),(7,18)),
           patch(p,(8,14,29,19),(11,11,25,22)),oval(p,(l,9,r,24))][floor-1]
    decks|=patch(p,(16,9,20,25),(15,11,21,22),(13,14,23,20))
    sky=outlook(p,floor)
    accent=DYE[floor]
    shape(p,decks,"slate",1.92)
    furnishings(p,decks)
    p.land[strip(p,3,(18,10),(18,24))|patch(p,(12,15,24,18))]="quay"
    p.land[oval(p,(14,13,22,21))]="pavers"
    entry(p,18,25,LIFTS[floor-1],2)
    marker(p,18,9,"up",LIFTS[floor+1])
    furniture(p,("pier",15,12),("pier",21,12),("pier",15,21),("pier",21,21),
              ("work",13,14,3),("work",21,14,3),("seat",13,19,3),("seat",21,19,3))
    finish(p,decks,("#2f2c46","#575178","#88a2bc",accent),sky)
    def light(pic):
        d=ImageDraw.Draw(pic)
        lift(pic,18,9,floor,True)
        lift(pic,18,25,floor,False)
        rosette(d,18,17,47,INK,accent,4+floor)
        # The visible entry mat repeats the quiz number in the wall notes.
        from .kalos_crafts import number
        d.rounded_rectangle((286,360,306,378),radius=4,fill=INK,outline=accent,width=2)
        number(d,296,369,floor)
        for j in (16,20):
            x=j*16+8
            for t,b in [(11,14),(20,23)]:
                d.line((x,t*16,x,b*16),fill=INK,width=6)
                d.line((x,t*16,x,b*16),fill=accent,width=4)
        for x in [l+2,r-2]:
            u=x*16+8;v=16*16+8
            for k in [-1,1]:
                d.line((u-9,v+k*8,u+9,v+k*8),fill=accent,width=2)
            for k in range(floor):
                a=u-3*(floor-1)+6*k
                d.rectangle((a-1,v-3,a+1,v+3),fill=GOLD)
    p.depth.append(light)
    topics=["先看影子，再从名字里挑出答案。","小鸟看着都像，留意尾巴和头顶。",
            "这一层的三个选项是同类，轮廓可差不少。","留意编号，剪影的顺序和答案一一对应。"]
    hints=["回程电梯在南边。","答错了还能重选。","每台电梯的训练家只挑战一次。","再往上就是道馆。"]
    resident(p,15 if floor%2 else 21,16,"schoolkid" if floor<3 else "lass","观众",topics[floor-1],
             "right" if floor%2 else "left")
    note(p,14,14,"第%d问　｜　"%floor+topics[floor-1])
    note(p,22,14,hints[floor-1])
    p.linking([(18,24),(14,17),(14,15),(18,10),(22,15),(22,17),(18,24)])


@quarter("gym_lumiose",kind="inside")
def acme(p):
    pin(p,spawn=(15,21),meet=[(15,9)])
    stage=oval(p,(5,5,25,21))|patch(p,(12,6,18,22),(14,22,16,23))
    shape(p,stage,"basalt",1.83)
    furnishings(p,stage)
    p.land[oval(p,(8,7,22,19))]="quay"
    p.land[patch(p,(13,7,17,21))]="pavers"
    entry(p,15,23,"zone_82",2)
    furniture(p,("work",13,6,5),("pier",10,8),("pier",20,8),("pier",10,17),("pier",20,17),
            ("tv",6,12,2),("tv",23,12,2))
    def rays(pic):
        d=ImageDraw.Draw(pic)
        lift(pic,15,23,4,False)
        for s in (-1,1):
            points=[(15+s*x,y) for x,y in [(3,19),(3,16),(6,13),(6,11),(3,8),(3,7)]]
            line=[(a*16+8,b*16+8)for a,b in points]
            d.line(line,fill="#51627e",width=8)
            d.line(line,fill="#ffca65",width=5)
            for a,b in line:
                d.ellipse((a-6,b-6,a+6,b+6),fill="#fffac3",outline=INK)
                d.ellipse((a-3,b-3,a+3,b+3),fill="#44bcdb")
        rosette(d,15,13,57,"#545b75","#ffe89e",8)
    finish(p,stage,("#212943","#484675","#68bcb6","#ffda67"),outlook(p,5))
    p.depth.append(rays)
    note(p,15,6,"电梯运行记录　｜　四层问答全部通过。")
    p.linking([(15,22),(10,14),(15,10),(20,13),(15,22)])



@quarter("lysandre_cafe",kind="inside")
def back_room(p):
    """Leave a real gap between bookcases. An actor controls the
    shutter, so the two encounters have distinct staging."""
    from .maisons import till,counter
    pin(p,spawn=(7,14),meet=[(10,9),(12,9)],stage={"k_cafe_password":[(5,7)]},side1=(11,12))
    room(p,(3,4,13,13),(4,12,12,14),(6,15,8,16),tone=5,floor="teak",zoom=1.98)
    p.art["secret_shelf"]=[8,4]
    furniture(p,("shelf",3,4,5),("shelf",9,4,5),("work",4,5,2),("green",13,6),
            ("tea",10,10,3),("seat",10,11,3),("green",13,13),("green",3,13),
            ("desk",4,11,2),("seat",4,12,2),("gallery",11,6,2))
    till(p,3,8,6)
    counter(p,(3,8,6,8))
    rug(p,(9,8,13,12),pattern=0,tone=0)
    rug(p,(6,14,8,15),pattern=2,tone=5)
    resident(p,4,7,"clerk","咖啡师","请进。吧台边有本相册，是从前在广场拍的。")
    note(p,4,11,"一张合照夹在书页里。弗拉达利和博士都笑得很开心。")
    note(p,7,4,"书架上有一条不太自然的缝，地板上也留着弧形的痕迹。")
    note(p,11,6,"相框背面印着火焰形的标志。")
    p.linking([(7,15),(5,9),(8,6),(8,5),(11,7),(9,9),(8,12)])
