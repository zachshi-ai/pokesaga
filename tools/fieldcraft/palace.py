"""Castle rooms, old playroom, upper circuit and the two throne halls."""
from PIL import ImageDraw
from .habitation import (each,PALETTES,INK,WOOD,PALE,GOLD,carpet,leaf,exhibit,
                         doormat,trim_room,furnish,footprints)
from .family import dress,host
from .academy import inside
from .platforms import decks,arrow
from .pastures import patch
from .peal import arch,lamp
from .sanctuary import column
from .centers import terminal,monitor
from .tiles import speckle
from .soundstage import side_door
from .native import coords

STONE=("#c6c8c6","#514d65","#6d4174","#edc76a","quay")
WORN=("#989b9b","#474456","#764456","#a79376","basalt")


@each([266,267,268,270,271,272,275,276],[])
def apartments(p):
    n=p.data["unova_zone_id"]
    def suite(name,*args,**options):
        dress(p,name,*args,spawn=(9,19),zoom=1.44 if n!=270 else 1.58,**options)
        p.depth.append(lambda pic:archive(pic,n))
    if n==266:
        suite("N的城堡·值班室",(2,5,16,19),STONE,[(7,6,11,19),(12,10,15,15)],
              [("chart",7,5,5),("books",2,5,4),("books",13,5,4),("desk",12,12,4),
               ("sofa",3,11,3),("leaf",2,9),("sofa",4,17,3),("leaf",15,17)],
              "交班簿  ·  本层有三扇门。恢复室在正中，往东走是物资仓。",
              service=host(["从走廊最右边的阶梯上楼。","巡逻时要绕过楼梯下的立柱。"],"队员"))
    if n==267:
        inside(p,10,16,193,"侍女","王座还在上面。让同伴在这里休息一会儿再走吧。")
        suite("N的城堡·恢复室",(2,5,16,19),1,[(7,6,11,13),(7,15,11,19)],
              [("gallery",7,5,5),("drawers",2,5,4),("drawers",13,5,4),("leaf",2,12),("leaf",16,12),
               ("tea",8,10,3),("sofa",8,8,3)]+[("bed",i,j)for i in (4,13)for j in (8,13)],
              "窗外没有晨光，床单刚刚换过。",
              service=[("侍女","需要让同伴恢复体力吗？")])
        next(n for n in p.npcs if n["at"]==[8,16])["heal"]=True
    if n==268:
        suite("N的城堡·物资仓",(2,5,16,19),0,(8,6,10,19),
              [("work",4,5,4),("books",2,5,2),("books",14,5,3),("leaf",2,17)]+
              [("drawers",x,y,4)for x in (3,12)for y in (8,10,14,17)],
              "物资清单  ·  最后一批补给单独放在右后方。",
              service=host(["东边的货物是刚运到的。","东西太多了，幸好中央还能推车。"],"队员"))
    if n==270:
        suite("N的城堡·终端室",(4,7,14,19),2,(8,9,10,19),
              [("work",5,7,3),("tv",11,7,3),("exhibit",9,8),("drawers",5,9,2),
               ("sofa",11,15,3),("leaf",4,13),("books",12,10,3),("desk",5,12,2)],
              "终端已接入寄存系统。正前方的电脑可以用来整理队伍。",
              service=host(["中央是能使用的电脑。","系统还能运转，小心别拔掉电源。"],"研究员"))
        terminal(p,(9,8),"pc")
    if n==271:
        suite("N的城堡·藏书室",(2,5,16,19),3,(7,7,11,19),
              [("desk",8,10,3),("books",2,5,6),("books",11,5,6),("sofa",8,8,3),
               ("leaf",2,16),("leaf",16,16)]+[("books",x,y,4)for x in (2,13)for y in (10,13)],
              "翻开的书上画着两条龙。旁边的笔记写了一半。",
              service=[("队员","左边靠墙的书架之间，好像落了什么。")])
    if n==272:
        suite("N的城堡·休息室",(2,5,16,19),4,[(3,9,7,16),(8,13,10,19)],
              [("tank",4,5,4),("gallery",11,5,4),("leaf",2,6),("leaf",16,6),("tea",4,11,3),
               ("sofa",4,9,3),("drawers",12,9,4),("sofa",12,14,3),("leaf",15,16)],
              "玻璃上有个小小的爪印。明明擦过很多次，它还是会出现。",
              service=host(["它愿意跟谁走，该由它自己决定。","休息的时候，就让它们在这里玩。"],"队员"))
    if n==275:
        inside(p,6,16,98,"队员","有人刚经过这里。往东的那间屋子还亮着灯。")
        suite("N的城堡·客室",(2,5,16,19),3,(7,7,11,18),
              [("gallery",7,5,5),("drawers",2,5,4),("books",13,5,4),("sofa",8,9,3),
               ("tea",8,11,3),("bed",4,8),("bed",4,12),("leaf",14,17),("sofa",12,8,3)],
              "画框的背面刻着一个名字，已经磨得看不清了。")
    if n==276:
        suite("N的城堡·会议室",(2,5,16,19),STONE,(5,7,13,18),
              [("chart",7,5,5),("leaf",3,6),("leaf",15,6),("books",2,10,2),("books",15,10,2),
               ("tea",6,10,8),("sofa",6,8,8),("sofa",6,13,8),("leaf",2,17),("leaf",16,17)],
              "战术图上，四座塔楼围绕着中央的大殿。",
              service=host(["我们还能回到从前的生活吗？","我也在想同一件事。"],"队员"))


def cracks(d,x,y):
    u=x*16+8;v=y*16+8
    for s in (-1,1):
        a=u;b=v
        for i,j in [(s*4,-5),(s*4,-9),(s*8,-12),(s*10,-11),(s*16,-16)]:
            d.line((a,b+1,u+i,v+j+1),fill="#b4b4ad")
            d.line((a,b,u+i,v+j),fill="#525064")
            a=u+i;b=v+j


def boulders(d,x,y):
    u=x*16+8;v=y*16+8
    d.ellipse((u-14,v-1,u+14,v+7),fill="#4f4854")
    for a,b,r in [(u-7,v,7),(u+5,v-3,9),(u,v+4,5),(u+9,v+3,4)]:
        d.polygon([(a-r,b),(a-r+2,b-r),(a+2,b-r-2),(a+r,b-4),(a+r-2,b+2),(a,b+3)],
                  fill="#888288",outline=INK)
        d.line((a-r+2,b-r+2,a+2,b-r,a+4,b-r+3),fill="#c0b7a8",width=2)


@each([274])
def playroom(p):
    worn=p.region=="b2"
    info="褪色的小火车还摆在原处，车厢里落满了灰。" if worn else "小火车只绕得过半圈。另一半轨道被小小的积木城堡挡住了。"
    def draw(pic,d,theme):
        # The train and its oval track occupy the same island of flooring.
        for inset,color in ((0,INK),(2,"#a3836a"),(4,INK)):
            d.rounded_rectangle((50+inset,147+inset,123-inset,205-inset),17,outline=color,width=2)
        d.rectangle((65,142,90,153),fill="#b45046",outline=INK)
        d.rectangle((65,135,76,145),fill="#449592",outline=INK)
        d.rectangle((67,136,73,142),fill=PALE)
        d.rectangle((84,136,87,143),fill=INK)
        for x in (71,84,102,114):
            if x==102:d.rectangle((96,142,119,152),fill="#599ab7",outline=INK)
            d.ellipse((x-4,149,x+3,156),fill=GOLD,outline=INK,width=2)
        for i in range(3):
            for j in range(3-i):
                a=71+j*10+i*5;v=185-i*10
                d.rectangle((a,v,a+9,v+9),fill=["#db6f5e","#519da7","#dba345"][(i+j)%3],outline=INK)
                d.line((a+2,v+1,a+7,v+1),fill=PALE)
        # A small court, a basketball hoop and a ball left on the rack.
        u=14*16+6;v=8*16
        d.line((u,v-11,u,v+23),fill=INK,width=4)
        d.rectangle((u-14,v-19,u+14,v-3),fill=PALE,outline=INK,width=2)
        d.rectangle((u-6,v-13,u+6,v-4),outline="#be5448",width=2)
        d.ellipse((u-7,v-6,u+7,v+1),outline="#c5483d",width=2)
        d.ellipse((u-28,v+10,u-17,v+21),fill="#da8140",outline=INK)
        d.line((u-22,v+10,u-22,v+21),fill=WOOD)
        d.line((u-27,v+16,u-17,v+16),fill=WOOD)
        d.arc((u-32,v+9,u+32,v+69),5,175,fill=PALE,width=2)
        # Brass sleepers and a legible link from the mat to the track.
        for x in range(66,112,6):d.line((x,200,x,205),fill="#76625c" if worn else GOLD)
        c=theme[3]
        d.rounded_rectangle((126,252,176,291),11,outline=c,width=2)
        d.rectangle((137,261,150,277),outline=c,width=2)
        d.rectangle((150,268,165,277),outline=c,width=2)
        d.line((160,269,160,263),fill=c,width=3)
        d.line((157,263,164,263),fill=c,width=2)
        for x in (141,151,161):d.ellipse((x-3,277,x+3,283),outline=c,width=2)
        if worn:
            for a,b in [(5,6),(12,12),(7,15),(10,17),(14,5)]:cracks(d,a,b)
            for a,b in [(3,7),(4,7),(13,17),(14,17)]:boulders(d,a,b)
    parts=[("exhibit",3,y,5)for y in range(9,13)]+[
        ("exhibit",12,8,4),("exhibit",12,9,4),("bed",3,4),("books",7,4,4),
        ("drawers",13,4,4),("leaf",1,14),("sofa",3,17,3)]
    if worn:parts+=[("exhibit",3,7,2),("exhibit",13,17,2)]
    dress(p,"N的城堡·旧玩具室" if worn else "N的城堡·玩具室",(1,4,17,19),
          WORN if worn else 5,[(2,8,8,13),(11,8,16,13),(7,15,11,19)],parts,details=draw,
          subjects=[((4,9),info),((14,9),"篮筐下方的地板深深凹了进去。")],zoom=1.31,spawn=(9,15))


def pennant(d,x,y,theme,ripped=False):
    u=x*16+8;v=y*16
    d.line((u-12,v-24,u+12,v-24),fill=INK,width=4)
    d.line((u-12,v-25,u+12,v-25),fill=theme[3])
    d.polygon([(u-9,v-23),(u+9,v-23),(u+9,v-5),(u+4,v-10 if ripped else v),
               (u,v-7 if ripped else v+4),(u-9,v-4)],fill=theme[2],outline=theme[1])
    d.line((u-5,v-20,u-5,v-6,u+5,v-18,u+5,v-5),fill=theme[3],width=2)


def lapis(d,u,v,r,theme):
    for n,tone in [(r,INK),(r-2,theme[3]),(r-4,theme[1]),(r-6,theme[2])]:
        d.polygon([(u-n,v),(u,v-n),(u+n,v),(u,v+n)],fill=tone)
    d.line((u-4,v,u,v-5,u+4,v,u,v+5,u-4,v),fill=PALE)


@each([265,269,273,277],[273,277])
def gallery(p):
    from .family import flight
    late=p.region=="b2"
    n=p.data["unova_zone_id"]
    right=n==269
    top=n==277
    floor=(n-265)//4
    silk=("#40578b","#277571","#784682","#753744")[floor]
    theme=WORN if late else (STONE[0],STONE[1],silk,STONE[3],STONE[4])
    p.data["name"]="N的城堡·"+("遗址" if late else "")+{265:"西回廊",269:"东回廊",273:"塔楼",277:"王座前厅"}[n]
    rooms=[23] if top else ([14,26,38] if right else [10,22,34])
    l,t,r,b=(19,9,45,13) if top else ((5,9,41,16) if right else
            (5,9,49,20) if late else (7,9,43,16))
    # Walls bound the upper flight on three sides. Its only approach
    # is the original return cell, so leaving never retriggers a step.
    mask=patch(p,(l,t,r,b))
    if not top:
        ax=6 if right else 42
        sx=5 if right else 43
        mask[8,sx]=True
        mask[9,ax]=False
    for x,y in p.ports:mask[y,x]=True
    pillars=[(x,y)for x in ([20,25,32,37,44] if top else
                    [10,18,29,35,41] if right else [7,14,25,31,38])for y in ([10] if top else [10,16])]
    rocks=[]
    if late:
        rocks=([(31,10),(36,12),(27,9),(21,13)] if top else
               [(22,9),(21,9),(23,9),(33,9),(34,9),(35,9),(37,10),(29,12),(22,10),
                (9,18),(18,19),(19,19),(21,19),(22,18),(23,17),(25,17),(26,17),
                (27,16),(14,19),(35,17),(40,19),(45,11),(46,12),(46,13),(8,10),(33,13)])
    for x,y in rocks+pillars:mask[y,x]=False
    decks(p,(40,12) if top else (39,13) if right else (9,13),mask=mask,zoom=1.71 if top else 1.47)
    def paint(pic):
        d=trim_room(pic,l,t,r,b,theme)
        def runner(area):
            carpet(d,area,theme,1)
        runner((22,11,42,12) if top else (l,12,r,14))
        if not top:
            for x in (rooms if not late else [10]):
                inlay(d,x*16+8,13*16+8,theme,floor+1)
        else:
            inlay(d,32*16+8,12*16,theme,4)
        for i in (rooms if not late or top else [10]):
            runner((i-1,9,i+1,11))
            arch(d,i*16+8,8*16+11,False)
            if top:
                lapis(d,i*16+8,103,11,theme)
                for j in (-1,1):
                    a=i*16+8+13*j
                    d.line((a,109,a,103,a+4*j,97),fill=theme[3],width=2)
            for s in (-1,1):lamp(d,i*16+8+24*s,8*16+10)
        for x in ([28,35,42] if top else [11,20,32] if right else [17,28,39]):
            pennant(d,x,9,theme,late)
        if late:
            if not top:
                for x in (22,34):
                    d.rectangle((x*16-4,110,x*16+19,141),fill="#464759",outline=INK)
                    for k in (-3,3):d.line((x*16-7,112+k,x*16+23,135+k),fill="#93744e",width=3)
            for x in range(l+2,r-1,4):
                cracks(d,x,10+speckle(x,n,5)%(b-10))
        if top:
            doormat(d,42,14,1,theme)
            lapis(d,23*16+8,11*16+8,14,theme)
        else:
            flight(d,ax,8,1 if right else -1,True)
            if late:
                side_door(d,7,13,False)
                for x,y in [(6,19),(48,20)]:
                    d.ellipse((x*16-5,y*16+1,x*16+19,y*16+14),fill="#554f69",outline=theme[3])
            else:flight(d,42 if right else 6,14,1 if right else -1,False)
        for x,y in pillars:
            if late and x%3==1:
                column(d,x*16+8,y*16+10,17)
                boulders(d,x,y)
            else:column(d,x*16+8,y*16+10,42 if y==10 else 28,not late)
        for x,y in rocks:boulders(d,x,y)
    p.depth.append(paint)


def ceremonial_seat(d,u,v,hue):
    d.ellipse((u-30,v-6,u+30,v+6),fill=INK)
    for s in (-1,1):
        for i in (12,20,27):
            a=u+s*i
            d.polygon([(a-5,v-12),(a-5,v-33),(a+s*5,v-83+i),(a+5,v-37),(a+5,v-12)],
                      fill=hue[1],outline=INK)
            d.line((a,v-26,a+s*5,v-79+i),fill=hue[3],width=2)
    for i,c in enumerate((INK,hue[3],hue[1],hue[2])):
        r=17-2*i
        d.rounded_rectangle((u-r,v-60+i*3,u+r,v-6),r,fill=c)
    lapis(d,u,v-40,10,hue)
    d.rectangle((u-20,v-19,u+20,v-3),fill=hue[2],outline=INK,width=2)
    d.line((u-17,v-14,u+17,v-14),fill=hue[3],width=2)
    for a in (u-19,u+19):
        d.rectangle((a-4,v-23,a+4,v),fill=hue[1],outline=INK,width=2)
        d.ellipse((a-5,v-27,a+5,v-18),fill=hue[3],outline=INK)
        d.point((a-2,v-25),fill=PALE)


def dais(d,l,y,r,hue):
    for x in range(l,r+1):
        u=x*16;v=y*16
        for j in range(0,16,4):
            d.rectangle((u,v+j,u+15,v+j+3),fill=hue[1])
            d.line((u,v+j+1,u+15,v+j+1),fill=hue[0],width=2)
            d.line((u,v+j+1,u,v+j+1),fill=hue[3])
    for u in (16*l,16*(r+1)-1):
        d.line((u,y*16,u,y*16+15),fill=hue[3],width=2)


@each(["ns_castle"])
def throne(p):
    late=p.region=="b2"
    theme=WORN if late else STONE
    p.data["name"]="N的城堡·"+("荒废的王座" if late else "王座大殿")
    mask=patch(p,(9,9,23,59),(15,60,17,60))
    mask[9:11,14:19]=False
    pillars=[(x,y)for y in (10,22,30,43,51,58)for x in (11,21)]
    wings=[(x,y,x+2,y+4) for x in (9,21)for y in (24,45,53)]
    rubble=[(11,16),(10,16),(10,17),(12,22),(22,26),(20,27),(20,28),(18,30),(12,35),
            (13,36),(19,39),(20,40),(21,41),(10,50),(12,50),(13,51),(20,55)] if late else []
    for x,y in rubble+pillars:mask[y,x]=False
    mask[patch(p,*wings)]=False
    events={
        "u1_reshiram":{"story":[16,14],"guest1":[12,14]},
        "u1_n_final":{"story":[16,14],"guest1":[20,14]},
        "u1_ghetsis":{"story":[16,19],"guest1":[13,17],"guest2":[19,17]},
    }
    posts={(16,14)} if late else {tuple(q)for row in events.values()for q in row.values()}
    decks(p,(16,57),mask=mask,reserve=posts,zoom=1.45)
    p.art["field_framing"]["views"]=[[16,16,9,9,38]]
    if late:p.data["unova_anchors"]["side1"]=[16,14]
    else:p.data["unova_staging"]=events
    def paint(pic):
        d=trim_room(pic,9,9,23,59,theme)
        for x in (13,19):pennant(d,x,9,theme,late)
        for a,v,c,z in [(12,9,20,13),(13,14,19,21),(14,23,18,29),(11,32,21,41),
                        (14,44,18,50),(14,52,18,59)]:
            carpet(d,(a,v,c,z),theme,1)
        for v,l in [(13,11),(22,13),(31,12),(42,12),(51,13)]:
            dais(d,l,v,32-l,theme)
        for a,v,c,z in wings:
            # Sunken galleries outside the procession. The darker center
            # and stanchions follow the same footprint as the ground.
            x=a*16;y=v*16;u=c*16+15;t=z*16+15
            d.rectangle((x,y,u,t),fill=INK)
            d.rectangle((x+4,y+4,u-4,t-4),outline=theme[3])
            for j in range(y+7,t-10,8):
                d.line((x+5,j+2,u-5,j+2),fill=theme[1])
                d.line((x+6,j,u-6,j),fill="#3d3950")
            for i in (x+3,u-3):
                d.line((i,y,i,t),fill=theme[0],width=2)
                for b in (y+3,t-3):lamp(d,i,b)
        lapis(d,264,36*16+8,56,theme)
        regalia(d,theme,late)
        for y in (26,47,55):inlay(d,264,16*y+8,theme,1)
        for i in (11,21):
            for j in (36,38):lapis(d,i*16+8,j*16,10,theme)
        ceremonial_seat(d,264,173,theme)
        if late:
            for j in range(12,58,2):cracks(d,11+speckle(j,12,13)%11,j)
            for x,y in rubble:boulders(d,x,y)
        for x,y in pillars:
            h=18 if late and (x+y)%3==0 else 49
            column(d,x*16+8,y*16+9,h,light=x==11)
            if h<40:boulders(d,x,y)
            elif y not in (10,58):lamp(d,x*16+8,y*16+8)
        doormat(d,15,60,3,theme)
    p.depth.append(paint)


def archive(pic,n):
    from .workbench import mugs, lamp as lantern
    from .hearthpieces import papers
    d=ImageDraw.Draw(pic)
    if n in (266,276):
        # The chart shows the real three doors on the duty floor, the
        # meeting table has four watchtowers and the central keep.
        d.rectangle((116,69,187,83),fill="#32555c",outline=INK)
        d.line((119,79,181,79),fill=GOLD,width=2)
        if n==266:
            for u in (128,151,174):
                d.line((u,78,u,72),fill=PALE)
                d.rectangle((u-3,71,u+3,76),fill=GOLD,outline=INK)
            papers(d,223,194,broad=True)
            lantern(d,248,195)
        else:
            for u,v in ((131,72),(131,80),(171,72),(171,80)):
                d.line((151,75,u,v),fill=GOLD)
                d.rectangle((u-2,v-2,u+2,v+2),fill=PALE,outline=INK)
            d.rectangle((147,72,155,79),fill=GOLD,outline=INK)
            for u in (106,139,175,205):papers(d,u,165,"#5f94ad")
            for u in (125,191):lantern(d,u,163)
    elif n in (267,275):
        papers(d,147,165 if n==267 else 181,broad=True)
        for i,u in enumerate((48,65,82)):
            d.rectangle((u-5,71,u+5,83),fill="#f5e4b5",outline=INK)
            d.rectangle((u-3,68,u+3,72),fill=WOOD,outline=INK)
            d.rectangle((u-3,75,u+3,79),fill=("#b45553","#51997e","#7a568e")[i])
        if n==267:
            for u in (77,221):
                for v in (142,222):
                    # Embroidered leaf, distinct from loose pickups.
                    d.polygon([(u-4,v+3),(u-4,v-1),(u+5,v-6),(u+4,v+2),
                               (u-1,v+5)],outline=PALE)
                    d.line((u-6,v+6,u+2,v-2),fill=GOLD)
        else:
            mugs(d,164,181)
            lantern(d,138,177)
    elif n==268:
        papers(d,96,76,broad=True)
        for i,x in enumerate((48,192)):
            for j,y in enumerate((128,160,224,272)):
                for k in range(3):
                    if not i and j==3 and k==1:continue  # Guard's sightline
                    a=x+3+k*20
                    if (7*j+k+i)%6==0:continue
                    h=8+((i*2+j+k)%3)*3
                    c=("#56899e","#a95044","#68a374","#b78859")[(k+j+2*i)%4]
                    d.rectangle((a,y-h,a+17,y+5),fill="#cb9553",outline=INK)
                    d.rectangle((a+2,y-h+1,a+15,y-h+4),fill=GOLD,outline=WOOD)
                    d.rectangle((a+5,y-h+1,a+8,y+4),fill=c)
                    d.line((a+1,y+4,a+16,y+4),fill=WOOD)
                    d.rectangle((a+11,y-3,a+14,y),fill=PALE)
    elif n==270:
        d.rectangle((180,99,219,112),fill="#295462")
        for j in range(4):
            v=101+j*3
            d.line((183,v,195+6*(j%3),v),fill="#7aceb5")
            d.rectangle((211,v,216,v+1),fill=GOLD if j==3 else "#8fcd9a")
        for u in (111,190):
            d.line((u,117,u,123,152,123),fill=INK,width=4)
            d.line((u,117,u,123,152,123),fill="#67959d")
        monitor(d,9,8)
        papers(d,98,193,"#65afbd")
    elif n==271:
        d.rectangle((139,153,164,167),fill="#f9d196",outline=INK)
        for s in (-1,1):
            d.line((152,154,152,166),fill=WOOD)
            d.line((152+2*s,156,152+7*s,156,152+5*s,160,152+8*s,164,152+3*s,165),
                   fill="#b75946" if s>0 else "#597399",width=2)
        lantern(d,169,164)
    elif n==272:
        for u in (75,103):mugs(d,u,183)
        d.ellipse((101,76,107,80),fill="#cadac1")
        for i in range(-3,4,3):d.point((104+i,74),fill=PALE)
        lantern(d,231,144)


def inlay(d,u,v,c,num):
    """A light or dark wing on each side of a lozenge marks a junction."""
    for s,hue in ((-1,c[1]),(1,c[0])):
        for j in range(3):
            x=u+s*(9+j*5)
            d.polygon([(x,v-1),(x+s*7,v-8),(x+s*9,v-7),(x+s*4,v+2),
                       (x,v+4)],fill=hue,outline=c[3])
    lapis(d,u,v,11,c)
    for j in range(num):
        x=u-3*(num-1)+6*j
        d.rectangle((x-1,v-2,x+1,v+2),fill=c[3])


def regalia(d,theme,late):
    u,v=264,36*16+8
    for r,c in ((34,theme[1]),(32,theme[3]),(31,theme[2]),(29,theme[3]),(28,theme[1])):
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    for i in range(8):
        a,b=i-3,26-abs(i-3)
        for s in (-1,1):
            d.point((u+a,v+b*s),fill=theme[3])
            d.point((u+b*s,v+a),fill=theme[3])
    for s in (-1,1):
        for j in range(3):
            x=u+7*s
            y=v+j*6-9
            d.polygon([(x,y+1),(x+14*s,y-7),(x+18*s,y-8),
                       (x+12*s,y+2),(x,y+7)],fill=theme[0] if s>0 else theme[2],outline=theme[3])
    lapis(d,u,v,13,theme)
    if late:cracks(d,16,36)
