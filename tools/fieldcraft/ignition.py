"""The two research wings and the underground power station.
Each transfer panel has one paired, numbered return and a clear stop."""
from PIL import ImageDraw
import numpy as np
from .kalos import quarter,pin,patch,resident,signs,threshold,seat
from .pavillon import doors,room,rug,furniture,install,note
from .districts import support
from .plan import cells
from .calanques import require
from .maisons import counter
from .tiles import speckle


DARK="#292641"
RIM="#564960"
RED="#da483d"
GOLD="#ffd66c"
PANEL="#978e98"
TEAL="#6ee1dc"
ICE="#dbefee"

doors("flare_labs",("zone_97",15,4,"up"),("zone_98",39,4,"up"),
      ("zone_99",48,19,"right"),("zone_100",6,19,"left"),("zone_101",27,4,"up"),
      ("zone_102",41,14,"up"),("flare_labs_b2",34,12,"up"))
threshold("zone_99","flare_labs",2,11,"left")
threshold("zone_100","flare_labs",18,11,"right")
doors("zone_102",("zone_103",27,3,"up"),("flare_labs",26,36,"down"))
doors("flare_labs_b2",("flare_labs",7,10,"down"),("flare_labs_b3",36,10,"down"))
threshold("flare_labs_b3","flare_labs_b2",12,33,"down")


def computer(p,x,y,w=2):
    support(p,cells(x,y,x+w-1,y))
    def display(pic):
        d=ImageDraw.Draw(pic)
        u=x*16;v=y*16
        for i in range(w):
            a=u+i*16
            d.rectangle((a,v-13,a+15,v+15),fill=DARK)
            d.rectangle((a+1,v-12,a+14,v+11),fill=RIM)
            d.rectangle((a+2,v-11,a+13,v-3),fill="#1e384c",outline="#867384")
            tint=RED if i==0 else TEAL
            for b in range(4,10,2):
                d.line((a+b,v-5,a+b,v-6-speckle(x,b,i)%4),fill=tint)
            d.rectangle((a+1,v,a+14,v+6),fill=PANEL)
            d.line((a+2,v+1,a+7,v+1),fill=ICE)
            d.line((a+2,v+3,a+7,v+3),fill=DARK)
            d.rectangle((a+10,v+2,a+12,v+4),fill=tint,outline=RIM)
            d.line((a+2,v+9,a+13,v+9),fill=tint)
    p.depth.append(display)


def server(p,x,y,w=1):
    support(p,cells(x,y,x+w-1,y))
    def rack(pic):
        d=ImageDraw.Draw(pic)
        for i in range(w):
            a=(x+i)*16;b=y*16+13
            d.rectangle((a,b-38,a+15,b+1),fill=RIM,outline=DARK)
            d.rectangle((a+2,b-37,a+13,b-32),fill="#b5a0a1")
            for j in range(4):
                h=b-30+j*7
                d.rectangle((a+2,h,a+13,h+5),fill=DARK,outline="#7b7287")
                for z in range(speckle(x+i,y,j)%3+1):
                    d.point((a+4+z*2,h+2),fill=TEAL if j%2 else GOLD)
            d.line((a+12,b-29,a+12,b-4),fill=RED)
    p.depth.append(rack)


def stripe(p,*spans,mark=RED):
    for area in spans:
        l,t,r,b=area
        if not p.hall[t:b+1,l:r+1].all():raise ValueError((p.id,"broken cable",area))
    def edge(pic):
        d=ImageDraw.Draw(pic)
        for l,t,r,b in spans:
            a=l*16;z=t*16;u=(r+1)*16-1;v=(b+1)*16-1
            for n in range(2):
                if r-l>b-t:
                    h=z+2 if n==0 else v-3
                    d.line((a,h,u,h),fill=RIM,width=4)
                    d.line((a,h-1,u,h-1),fill=mark,width=2)
                else:
                    h=a+2 if n==0 else u-3
                    d.line((h,z,h,v),fill=RIM,width=4)
                    d.line((h-1,z,h-1,v),fill=mark,width=2)
    p.depth.append(edge)


def floor_pads(p):
    entries=[w for w in p.warps if w["to"]["map"]==p.id]
    assert len(entries)==14
    lut={tuple(w["at"]):w for w in entries}
    color=["#61eeff","#ff8371","#aaf390","#ffd570","#ceabff","#ffa4e4","#a4c5ff"]
    glyphs=("010110010010111","111001111100111","111001111001111","101101111001001",
            "111100111001111","111100111101111","111001010010010")
    for i,w in enumerate(entries):
        x,y=w["at"];a,b=w["to"]["at"]
        back=lut[(a,b+1)]
        assert back["to"]["at"]==[x,y-1] and entries[i^1] is back
        w["kalos_label"]="传送板　"+str(1+i//2)
        w["pad_pair"]=1+i//2
    def pads(pic):
        d=ImageDraw.Draw(pic)
        for i,w in enumerate(entries):
            x,y=w["at"];u=x*16;v=y*16
            c=color[i//2]
            d.rounded_rectangle((u-1,v-1,u+16,v+16),radius=4,fill=RIM,outline=DARK)
            d.rounded_rectangle((u+1,v+1,u+14,v+14),radius=3,fill="#27344a",outline=c,width=2)
            for n,l in enumerate(glyphs[i//2]):
                if l=="0":continue
                a=u+5+n%3*2;b=v+4+n//3*2
                d.rectangle((a,b,a+1,b+1),fill=ICE)
            for t in [0,14]:
                d.line((u-2,v+t,u,v+t),fill=GOLD,width=2)
                d.line((u+15,v+t,u+17,v+t),fill=GOLD,width=2)
    p.depth.append(pads)


def transfers(p):return {tuple(w["at"]) for w in p.warps if w["to"]["map"]==p.id}


@quarter("flare_labs",kind="inside")
def lab(p):
    p.data["name"]="弗拉达利研究所・传送大厅"
    pin(p,spawn=(26,36),meet=[(26,33),(14,20),(40,19),(27,10)],
        stage={"k_lift_key":[(32,15)]},side8=(6,6))
    room(p,(23,32,29,38),(25,39,27,39),(18,27,34,32),(9,28,21,33),
         (10,17,19,29),(6,18,14,21),(12,4,18,18),(9,9,20,13),
         (2,3,10,10),(17,7,44,9),(22,4,30,14),(24,13,27,32),
         (36,4,43,9),(44,3,53,12),(42,6,46,9),
         (31,12,37,17),(31,14,45,24),(38,14,45,31),(43,17,48,21),
         (28,19,38,24),(32,25,39,30),(20,21,26,27),tone=6,
         floor="basalt",floor_ports=transfers(p),zoom=1.77,
         extra_wall=[(14,13,15,13),(12,24,13,27),(34,17,38,18),(40,22,43,22),
                     (27,12,28,13),(13,7,13,8)])
    p.land[patch(p,(24,28,28,37),(21,28,31,31),(15,20,17,29),
         (14,9,16,22),(16,7,39,9),(38,15,39,26),(25,10,26,26),(31,20,42,21),
         (33,27,41,29),(32,14,42,16))&p.dry]="quay"
    stripe(p,(25,33,27,37),(14,18,16,21),(24,8,26,13),(33,13,35,16))
    rug(p,(23,29,29,31),tone=5,pattern=2)
    furniture(p,("seat",23,35,2),("seat",28,35,2),("green",23,33),("green",29,33),
       ("work",19,27,2),("display",18,32,4),("desk",13,32,3),("tank",10,20,2),
       ("shelf",18,18,2),("desk",11,22,3),("work",11,17,3),
       ("display",12,10,2),("work",17,6,2),("shelf",2,6,2),("desk",7,7,3),
       ("tv",23,5,3),("display",28,10,2),("tank",44,6,3),("desk",47,10,3),
       ("seat",39,17,3),("desk",43,21,3),("work",33,23,3),("chart",38,26,2),
       ("shelf",43,30,3),("work",36,26,2),("green",36,15))
    for args in [(21,9,2),(31,8,2),(48,4,3),(18,15),(44,15),(18,26),(24,19),(40,29),
                 (34,20),(38,5),(16,32)]:server(p,*args)
    for args in [(23,28),(9,30),(16,12,3),(21,23),(35,13),(39,14),(25,12),(42,19)]:computer(p,*args)
    note(p,24,28,"传送板的数字和灯色成对。出站后往回走一步，就能回到原来那块板。")
    note(p,36,13,"升降机　｜　凭电梯钥匙通往地下二层。")
    note(p,42,19,"东翼　｜　向右是休息室。向北到备用传送区。")
    note(p,10,30,"传送板２与３分到西北角。传送板１通往西侧回廊。")
    note(p,13,17,"西翼有资料室、维修间。通往电梯的钥匙由茉蜜姬保管。")
    for w in p.warps:
        dst=w["to"]["map"]
        if dst!=p.id:w["kalos_label"]={"kalos_lysandre_cafe":"红色咖啡馆","kalos_flare_labs_b2":"电梯・地下二层",
              "kalos_zone_97":"资料室","kalos_zone_98":"研究室","kalos_zone_99":"休息室",
              "kalos_zone_100":"维修间","kalos_zone_101":"监控室","kalos_zone_102":"备用传送区"}[dst]
    floor_pads(p)
    p.linking([(26,38),(26,34),(17,29),(14,21),(16,16),(15,5),(27,5),
        (39,5),(48,8),(27,9),(26,28),(38,28),(40,20),(34,13),(41,15),(47,19)])



@quarter("zone_102",kind="inside")
def auxiliary(p):
    p.data["name"]="弗拉达利研究所・备用传送区"
    pin(p,spawn=(26,33))
    room(p,(24,29,29,36),(20,28,33,33),(9,20,20,32),(18,22,26,27),
        (6,14,14,25),(3,3,11,14),(11,7,15,17),(14,10,25,13),
        (23,3,31,12),(29,6,45,10),(42,3,53,13),(33,11,40,24),
        (40,10,52,18),(41,18,49,27),(35,25,48,31),(29,20,36,31),
        (27,16,34,24),(23,11,27,19),(16,14,20,21),
        extra_wall=[(38,13,40,16),(31,23,32,25),(12,24,16,27),(7,11,9,11),
        (43,21,45,23),(22,24,22,25),(25,14,25,16),(26,29,27,30)],
        floor="slate",tone=6,floor_ports=transfers(p),zoom=1.83)
    p.land[patch(p,(9,12,11,29),(4,6,15,7),(13,10,27,12),(23,4,25,18),
          (23,16,30,18),(29,6,48,8),(47,12,49,24),(30,26,43,28),(19,30,32,32),
          (18,19,20,31),(35,11,36,23))&p.dry]="basalt"
    stripe(p,(24,33,28,35),(26,4,28,6),mark=TEAL)
    rug(p,(16,10,21,13),tone=2)
    for args in [(5,4,2),(10,5),(13,10,2),(10,17),(6,20),(11,23),(9,29,2),(17,22,2),
                   (23,23,3),(16,31),(29,31),(31,26),(28,16,3),(30,4),(14,8),
                   (33,10),(37,9),(41,8),(39,18),(29,20),(43,13),(48,4,4),
                   (50,14,2),(48,21),(41,25),(44,29,2),(46,29)]:server(p,*args)
    for args in [(4,12),(10,20,3),(11,28),(17,17),(18,30,3),(22,29),(23,5),(26,10,2),
                 (31,18),(36,13),(41,11),(44,17,3),(35,28),(44,25,3)]:computer(p,*args)
    install(p,("workbench",11,22),("samples",17,28),("crate",47,14),("xy_flareconsole",34,7))
    furniture(p,("chart",16,12,2),("desk",4,6,3),("seat",10,31,2),("work",12,16,2),
            ("shelf",16,15,2),("tv",23,17,2),("seat",29,33,3),("display",32,30,2),
            ("seat",33,22,2),("work",36,16,2),("desk",47,10,3),("chart",49,11,2),
            ("display",36,25,4),("work",24,11,2))
    note(p,22,29,"这是备用回路。只有出口和北边的档案室通往别处。１号板能去西北角。")
    note(p,23,5,"通讯记录里，所有发往石香镇的文件都做了加密处理。")
    note(p,4,12,"测试记录　｜　３号传送板另一端接近南侧出口。")
    note(p,41,11,"把东西运去档案室，请先踩东北角的７号板。")
    for w in p.warps:
        if w["to"]["map"]!=p.id:w["kalos_label"]="传送大厅" if w["at"][1]==36 else "档案室"
    floor_pads(p)
    p.linking([(26,35),(23,31),(19,28),(10,24),(10,15),(13,14),
         (19,11),(27,4),(28,9),(42,8),(47,6),(46,15),(47,24),(40,27),(31,20),
         (24,18),(24,9),(36,8),(35,21),(34,28),(32,29),(26,32)])


WINGS={
    97:("资料室","研究员","旧笔记上画着一二三号板的连线。最北边的门是监控室。","scientist"),
    98:("研究室","实验员","我们只负责登记。那些橙色的罐子，谁也不肯告诉我它们的用途。","clerk"),
    99:("休息室","值班护士","休息一下吧，我会照顾好大家。","nurse"),
    100:("维修间","维修员","一旦断电，请走大厅的连廊。所有传送板都有步行能到的出口。","rocker"),
    101:("监控室","值班员","电梯在大厅右边。没有电梯钥匙，按多少次按钮都没有用。","scientist"),
    103:("档案室","档案管理员","这一排档案都只剩了封皮。有人在调查所长的实验。","clerk")}


@quarter(" ".join("zone_"+str(i) for i in WINGS),kind="inside")
def wings(p):
    n=int(p.id.rsplit("_",1)[-1])
    title,role,words,gfx=WINGS[n]
    p.data["name"]="弗拉达利研究所・"+title
    if n in [99,100]:
        west=n==99
        pin(p,spawn=(5 if west else 16,11))
        room(p,(4,4,16,13),(2,10,6,12) if west else (14,10,18,12),floor="quay" if west else "basalt",
             tone=6,zoom=1.92)
        if west:
            rug(p,(7,7,14,12),tone=0,pattern=1)
            furniture(p,("bed",4,5),("bed",7,5),("work",10,4,2),("green",16,4),("tv",13,4,2),
                     ("seat",11,11,3),("tea",11,9,3),("green",16,13),("shelf",5,13,3))
            resident(p,8,8,gfx,role,words)
            p.npcs[-1]["heal"]=True
            note(p,5,6,"床铺整理得很整齐。护士正在照看身边的伙伴。")
        else:
            install(p,("workbench",7,7),("crate",5,11),("crate",8,12),("packer",13,6))
            computer(p,10,10,3)
            server(p,4,4,5)
            furniture(p,("work",14,8,3),("shelf",12,13,4))
            resident(p,9,7,gfx,role,words,"left")
            note(p,12,10,"本周保养记录　｜　更换了３号板的定位器，已经恢复双向传送。")
        return
    pin(p,spawn=(6,16))
    room(p,(3,6,12,16),(5,17,7,19),tone=6,floor="quay" if n in (97,103) else "basalt")
    stripe(p,(5,17,7,18))
    if n==97:
        furniture(p,("shelf",3,6,5),("shelf",9,6,4),("display",4,9,4),("shelf",4,13,4),
                  ("desk",10,13,2),("seat",10,14,2),("green",12,16))
        note(p,6,9,"泛黄的草图上，研究所从西向东依次是资料室、监控室和实验室。")
        resident(p,9,12,gfx,role,words,"up")
    elif n==98:
        install(p,("samples",5,7),("xy_powercore",11,7),("workbench",10,13))
        computer(p,4,11,3)
        server(p,12,11)
        resident(p,7,9,gfx,role,words,"up")
        note(p,5,11,"研究日志　｜　能量输送管的另一端，接在石香镇地下。")
    elif n==101:
        server(p,3,6,3)
        server(p,10,6,3)
        furniture(p,("tv",7,6,2),("seat",4,13,3),("seat",10,13,2))
        computer(p,6,10,5)
        counter(p,(6,10,10,10))
        resident(p,8,9,gfx,role,words)
        note(p,6,10,"屏幕上显示着电梯的状态。控制层在最下面。")
    else:
        for x in (3,9):
            for y in (6,10,14):furniture(p,("shelf",x,y,4))
        resident(p,8,12,gfx,role,words,"right")
        note(p,11,10,"项目编号只剩下一个模糊的字母。最后一页记录着一套能改变外貌的装置。")



def hold(p,l,y,r,hatch):
    bar=cells(l,y,r,y)-{(hatch,y)}
    support(p,bar)
    def screen(pic):
        d=ImageDraw.Draw(pic)
        for x in range(l,r+1):
            if x==hatch:continue
            u=x*16;v=y*16+14
            for i in (1,9):
                d.rectangle((u+i,v-27,u+i+4,v),fill=DARK)
                d.line((u+i+1,v-24,u+i+1,v-2),fill="#adbfc5")
            for t in (v-26,v-17,v-2):
                d.rectangle((u,t-1,u+15,t+1),fill=RIM)
                d.line((u,t,u+15,t),fill=PANEL)
    p.depth.append(screen)


@quarter("flare_labs_b2",kind="inside")
def detention(p):
    p.data["name"]="研究所・地下二层"
    pin(p,spawn=(7,8),meet=[(20,5),(22,7)],side2=(10,6),side3=(20,8),side4=(33,6))
    room(p,(3,4,13,8),(6,8,8,10),(10,5,33,8),(16,3,24,8),(29,4,40,8),(35,8,37,10),
        tone=6,floor="basalt",zoom=1.92)
    p.land[patch(p,(5,6,38,7),(6,8,8,10),(35,8,37,10))&p.dry]="quay"
    stripe(p,(11,6,16,7),(25,6,31,7))
    p.square("slate",(18,3,22,5))
    hold(p,17,5,23,20)
    server(p,3,4,3)
    server(p,38,4,3)
    computer(p,9,4,4)
    computer(p,32,4,2)
    furniture(p,("seat",4,7,2),("work",30,4,2),("desk",38,8,3),
             ("pier",16,4),("pier",24,4),("tv",21,3,2))
    note(p,10,4,"地下二层　｜　西侧电梯回传送大厅，穿过拘留室到东边换乘。")
    note(p,33,4,"机房电梯的开关在下面。")
    for w in p.warps:w["kalos_label"]="传送大厅" if w["at"][0]==7 else "机房・地下三层"
    p.linking([(7,9),(10,5),(20,6),(31,7),(36,9)])


def buttons(p,x,y):
    support(p,cells(x-2,y,x+2,y))
    def machine(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16+13
        d.rounded_rectangle((u-39,v-23,u+39,v),4,fill=RIM,outline=DARK,width=2)
        d.rectangle((u-35,v-20,u+35,v-8),fill=PANEL,outline=DARK)
        for dx,mid,lit in [(-18,"#e74239","#ffbe83"),(18,"#299fc8","#94ffff")]:
            for h,c,w in [(0,DARK,11),(-2,mid,9),(-5,lit,7)]:
                d.ellipse((u+dx-w,v-14-w//2+h,u+dx+w,v-14+w//2+h),fill=c)
            d.line((u+dx-10,v-4,u+dx+10,v-4),fill=mid,width=2)
        for j in range(3):
            d.line((u-4,v-12-j*3,u+4,v-12-j*3),fill=DARK)
    p.depth.append(machine)


@quarter("flare_labs_b3",kind="inside")
def last_switch(p):
    p.data["name"]="研究所・地下三层"
    pin(p,spawn=(12,31),meet=[(10,10)],side5=(13,27),side6=(8,23),
        side7=(15,17),side8=(12,11),side9=(10,14))
    room(p,(5,5,15,16),(3,8,17,12),(8,14,12,24),(6,17,17,21),(5,21,10,25),
         (7,24,14,30),(11,30,13,33),tone=6,floor="slate",zoom=1.8)
    p.land[patch(p,(11,26,13,33),(7,24,12,27),(7,20,9,24),(7,18,14,20),
                          (9,9,11,19),(6,7,14,11))&p.dry]="basalt"
    stripe(p,(11,28,13,32),(9,13,11,18))
    rug(p,(7,9,13,12),tone=6)
    buttons(p,10,8)
    server(p,5,5,3)
    server(p,13,5,3)
    computer(p,8,5,5)
    computer(p,3,10,2)
    computer(p,16,10,2)
    computer(p,14,19,3)
    server(p,6,17,3)
    server(p,5,22)
    server(p,7,28,2)
    furniture(p,("pier",5,12),("pier",15,12),("seat",12,21,3),("work",8,25,2),
          ("shelf",7,30,3),("tv",12,24,3))
    note(p,12,8,"蓝色是紧急停止键，红色是启动键。旁边还有遥控器的插口。")
    note(p,9,5,"屏幕上是石香镇广场的实时图像。")
    note(p,13,24,"下方电梯通往拘留室。")
    p.linking([(12,32),(12,26),(7,24),(10,20),(13,18),(10,15),(9,10),(11,9)])


doors("flare_hq",("zone_340",7,39,"up"),("zone_342",18,71,"down"))
doors("zone_340",("flare_hq",75,11,"right"),("flare_hq_control",42,32,"up"))
threshold("flare_hq_control","zone_340",17,36,"down")


def trunks(p,*points):
    for x,y in points:support(p,cells(x,y,x+1,y))
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y in points:
            u=x*16;v=y*16
            d.ellipse((u,v+6,u+31,v+15),fill=DARK)
            d.rectangle((u+2,v-28,u+29,v+10),fill="#813345",outline=DARK)
            for dx,col in [(4,"#d7604c"),(8,"#fe945a"),(20,"#b23842"),(24,"#6e3443")]:
                d.line((u+dx,v-26,u+dx,v+9),fill=col,width=4)
            for t in [-27,-13,3]:
                d.rectangle((u+1,v+t,u+30,v+t+5),fill=RIM,outline=DARK)
                d.line((u+2,v+t+1,u+29,v+t+1),fill=PANEL)
                for dx in (5,12,20,27):d.point((u+dx,v+t+3),fill=GOLD)
            d.ellipse((u+1,v-33,u+30,v-24),fill="#ba5e4e",outline=DARK,width=2)
            d.ellipse((u+8,v-31,u+23,v-26),fill="#ffbc69",outline=RIM)
    p.depth.append(draw)


def feed(p,x,top,bottom,core=False):
    # Recessed conduit runs between the two glowing lines. No new collisions.
    assert p.hall[top:bottom+1,x-1:x+2].all()
    def draw(pic):
        d=ImageDraw.Draw(pic)
        mid=x*16+8
        for y in range(top,bottom+1):
            b=y*16
            for side in (-1,1):
                u=mid+side*14
                d.rectangle((u-3,b,u+3,b+15),fill=RIM,outline=DARK)
                for j in range(2,16,4):
                    d.line((u-2,b+j,u+2,b+j),PANEL)
                    d.line((u-2,b+j+1,u+2,b+j+1),DARK)
                if (y-top)%3==0:
                    d.rectangle((u-4,b+4,u+4,b+11),fill=DARK,outline=RIM)
                    d.line((u-2,b+7,u+2,b+7),TEAL if core else GOLD,2)
            if (y-top)%3==1:
                for v in (b+4,b+9):
                    d.line((mid-5,v+3,mid,v,mid+5,v+3),fill="#9ea4b4" if core else "#be8678",width=2)
    p.depth.append(draw)


@quarter("flare_hq",kind="inside")
def reception(p):
    p.data["name"]="闪焰队秘密基地・入口大厅"
    pin(p,spawn=(18,68),meet=[(18,55),(16,57)])
    room(p,(17,66,19,71),(13,59,23,66),(9,50,28,61),(12,45,25,53),
         (5,39,10,47),(6,43,17,49),(23,45,31,55),(6,46,11,55),tone=6,floor="basalt",
         extra_wall=[(11,50,13,52),(24,49,26,50),(19,45,20,47)],zoom=1.66)
    p.land[patch(p,(17,50,19,70),(7,53,28,55),(7,43,9,55),(7,45,27,47),(27,47,29,54))&p.dry]="slate"
    stripe(p,(17,61,19,69),(7,42,9,49),(14,45,18,47))
    feed(p,18,61,69)
    rug(p,(14,51,22,58),tone=6,pattern=1)
    trunks(p,(12,56),(23,56),(16,48),(21,48),(14,64),(21,64),(6,51),(28,50))
    install(p,("xy_flareconsole",18,52),("xy_flareconsole",29,47))
    furniture(p,("work",9,42,2),("shelf",14,43,3),("display",26,52,2),
        ("seat",10,59,4),("seat",23,59,4),("tv",15,61,2),("tv",20,61,2))
    server(p,5,40)
    server(p,12,46,2)
    server(p,30,54,2)
    computer(p,14,50)
    computer(p,9,52)
    computer(p,21,50)
    note(p,9,42,"通过北边的通道，到达能源室外环。警报尚未解除。")
    note(p,15,61,"北边的出入口由首领控制。巡逻的人都撤到内部了。")
    note(p,18,52,"传送自石香镇地表的影像在闪烁。")
    require(p,"zone_340","k_lysandre_hq",msg="先去大厅中央，与弗拉达利对峙。")
    p.linking([(18,70),(18,63),(18,58),(18,54),(28,54),(28,46),(17,46),(8,45),(7,40)])


@quarter("zone_340",kind="inside")
def escort(p):
    p.data["name"]="闪焰队秘密基地・能源室外环"
    pin(p,spawn=(71,11),meet=[(49,34),(51,35),(53,34)])
    room(p,(69,9,75,13),(62,7,72,16),(59,13,66,27),(53,19,63,24),
         (42,14,56,22),(38,18,46,28),(42,23,50,29),(46,27,56,37),
         (39,32,46,37),(52,31,62,39),(59,25,64,34),tone=6,floor="slate",zoom=1.73,
         extra_wall=[(63,18,66,20),(48,17,51,18),(45,23,47,26),(52,30,53,32)])
    p.land[patch(p,(63,10,74,12),(60,12,62,33),(45,20,62,22),(41,20,43,27),
         (41,26,49,28),(48,27,50,36),(41,34,61,36))&p.dry]="quay"
    stripe(p,(66,10,73,12),(60,16,62,19),(60,26,62,30),(48,28,50,32),(44,34,47,36))
    trunks(p,(63,9),(70,9),(70,15),(57,23),(54,20),(43,16),(53,16),
           (39,22),(39,27),(48,25),(55,28),(59,38),(43,33))
    for args in [(66,8,3),(64,23,2),(52,22),(41,18,2),(47,17),(54,32),(62,34)]:server(p,*args)
    for args in [(65,14,3),(60,14),(45,16),(41,24),(46,29),(56,37,2)]:computer(p,*args)
    install(p,("xy_powercore",50,20),("xy_flareconsole",56,33))
    note(p,65,14,"外环的东西两路通往同一座门，控制室的门锁由干部保管。")
    note(p,56,37,"供能管线集中在北面的控制室，仪表指针指向了红色。")
    p.linking([(74,11),(68,11),(61,17),(61,27),(60,35),(50,36),(42,33),
               (48,35),(49,28),(42,27),(42,21),(55,21),(61,21)])


@quarter("flare_hq_control",kind="inside")
def reactor(p):
    p.data["name"]="闪焰队秘密基地・能源中枢"
    pin(p,spawn=(17,33),meet=[(17,29),(14,25),(20,25)],
        stage={"k_legend":[(17,17)],"k_last_lysandre":[(17,23),(14,25),(20,25)]})
    room(p,(16,31,18,36),(13,25,21,32),(8,17,26,27),(11,11,23,26),
        (4,14,11,23),(23,14,30,23),(14,8,20,12),tone=6,floor="basalt",zoom=1.55,
        extra_wall=[(9,19,11,20),(23,19,25,20),(13,11,14,12),(20,11,21,12)])
    p.land[patch(p,(15,12,19,34),(6,16,28,18),(6,22,28,24),(7,18,8,22),(27,18,28,22))&p.dry]="slate"
    stripe(p,(16,28,18,34),(5,16,12,18),(22,16,29,18))
    feed(p,17,28,34,True)
    rug(p,(12,15,22,24),tone=6,pattern=1)
    trunks(p,(7,14),(25,14),(4,21),(29,21),(12,27),(21,27),(12,17),(21,17))
    for x,y in [(16,9),(8,22),(24,22),(14,30),(19,30)]:computer(p,x,y,3 if x==16 else 2)
    install(p,("xy_flareconsole",14,21),("xy_flareconsole",20,21))
    server(p,10,16)
    server(p,24,16)
    note(p,25,22,"状态记录　｜　核心脱离后，所有供电将自动切断。")
    note(p,14,30,"通向地表的门在最南边。")
    support(p,cells(15,14,19,16))
    p.art["flare_core"]=[17,16]
    p.scenic=[[17,18,10,7,49]]
    p.linking([(17,35),(17,31),(17,28),(16,23),(17,18),(9,17),(7,22),(14,24),
               (20,24),(27,22),(27,17),(17,18)])
