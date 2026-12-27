"""Household objects and class seats tied to each inspected room."""
from .habitation import INK, WOOD, PALE, GOLD
from .keepsakes import SKY, FIR, LIME, CHALK, ORANGE, SLATE, slates, cup
from .hearthpieces import papers


def unflagged(p,by_model):
    # The source order differs between eras. Never allocate a role to
    # the next available slot (it might be a guest with a plot trigger).
    for row in p.data["unova_cast"]:
        model=row["model"]
        if model not in by_model or row.get("flag",0) or not 0<row.get("script",0)<100:continue
        name,line=by_model[model]
        idx=row["local_id"]
        entry=next((a for a in p.npcs if a.get("unova_local_id")==idx),None)
        if not entry:
            assert all(a["at"]!=row["at"] for a in p.npcs)
            entry=dict(at=list(row["at"]),unova_gfx=model,unova_local_id=idx,street_resident=True,
                local_id="resident_"+str(idx),facing=row.get("facing","down"))
            p.npcs.append(entry)
        entry.update(name=name,lines=[line])


def school(p):
    unflagged(p,{
        44:("旁听生","我来接孩子放学，没想到也跟着听了一节课。"),
        11:("做笔记的学生","红色的字是老师划的重点。今天讲的是让伙伴自己携带树果。"),
        12:("值日生","老师说要先浇完花，才能去西边的喷泉广场。"),
        14:("练习生","回合开始前也能换上更合适的伙伴。我在画轮换顺序呢。")})


def neighbours(p,n):
    if n==89:
        unflagged(p,{13:("小观众","电视上那个人推开岩石了！现在就能走到对面。"),
                      17:("邻居","等会儿还要去运动场看练习呢。"),
                      45:("奶奶","走到关口，再往东就是十六号道路。")})
    elif n==94:
        unflagged(p,{31:("饲养员","这里离公园近。伙伴待不住的时候，我就带它出门走走。"),
                      30:("邻居","楼上有一张散步用的地图。")})
        dest=[11,5] if p.region=="b2" else [2,4]
        mouse=next(a for a in p.npcs if a.get("unova_gfx")==131)
        mouse.update(at=dest,facing="left" if p.region=="b2" else "right")
        for r in p.data["unova_cast"]:
            if r["local_id"]==mouse["unova_local_id"]:r["at"]=dest
    elif n==95:
        unflagged(p,{28:("长者","走了一天的路，别忘了让伙伴休息。"),
                     21:("小住户","大运动场和小球场有各自的练习日程。")})


def path_chart(d,u,v,w,river=False):
    d.rectangle((u,v,u+w-1,v+14),fill="#c8de93",outline=INK)
    if river:
        d.line((u+15,v+1,u+26,v+6,u+23,v+13),fill="#65acca",width=4)
    for x,y in [(5,9),(12,4),(w-12,10),(w-6,4)]:
        d.ellipse((u+x-2,v+y-2,u+x+2,v+y+2),fill="#529562")
    d.line((u+3,v+5,u+9,v+5,u+14,v+10,u+w-14,v+10,u+w-9,v+5,u+w-4,v+5),fill=PALE,width=2)
    for x,y in [(5,5),(w-8,5)]:
        d.rectangle((u+x-1,v+y-1,u+x+1,v+y+1),fill="#ce5058")


def feed(d,u,v):
    # A ribbon around cut hay, folded towel and bandage roll.
    d.rectangle((u-9,v-10,u+8,v),fill="#c68d46",outline=WOOD)
    for i in range(-7,7,2):d.line((u+i,v-11+(i%3),u+i-1,v-2),fill="#f9d879")
    d.line((u-9,v-4,u+8,v-4),fill=FIR,width=2)
    for y in [v-3,v-6]:d.rounded_rectangle((u+11,y,u+23,y+3),1,fill=CHALK,outline=SLATE)
    d.ellipse((u+15,v-11,u+21,v-5),fill=PALE,outline=SLATE)
    d.point((u+18,v-8),fill=WOOD)


def farmhouse(d,n):
    if n==7101:
        feed(d,174,38)
        papers(d,79,99)
    if n==7102:
        # A pair of grooved millstones and a miniature rotor by the window.
        for u in [62,78]:
            d.ellipse((u-7,73,u+7,86),fill="#716874",outline=INK)
            d.ellipse((u-7,71,u+7,83),fill="#bca992",outline=WOOD)
            for dx,dy in ((0,5),(5,0),(-5,0),(0,-5)):d.line((u,77,u+dx,77+dy),fill=WOOD)
            d.ellipse((u-1,76,u+1,78),fill=INK)
        for dx,dy in ((0,10),(10,0),(-10,0),(0,-10)):
            d.polygon([(108,17),(108+dx,17+dy),(108+dx+dy//3,17+dy-dx//3)],fill=PALE,outline=WOOD)
        d.ellipse((106,15,110,19),fill=GOLD,outline=INK)
        d.ellipse((19,21,34,34),fill="#df9044",outline=WOOD)
        for k in (23,27,31):d.line((k,24,k-2,28),fill=GOLD)
    if n==7103:
        path_chart(d,99,20,56,True)
        papers(d,214,34)
        path_chart(d,163,91,26)
        d.ellipse((175,90,181,96),fill=SKY,outline=INK)
        d.line((181,90,186,85),fill=WOOD,width=2)


def apartments(d,n):
    if n in (88,89):
        l,r=(83,108) if n==88 else (36,75)
        d.rectangle((l,21,r,34),fill="#59667a",outline=INK)
        d.ellipse((l+2,23,l+11,32),fill="#998278",outline=INK)
        d.line((l+4,26,l+6,24,l+9,25),fill=CHALK)
        d.ellipse((r-7,26,r-1,30),fill=INK,outline=GOLD)
        d.line((r-13,24,r-10,28,r-13,31),fill=CHALK,width=2)
        if n==88:
            papers(d,55,115)
        else:
            # Footwork mat with two staggered sets of woven targets.
            d.rounded_rectangle((24,64,62,90),3,fill="#687593",outline="#c0d4db")
            d.rectangle((27,67,59,87),outline=SKY)
            for a,b in [(34,78),(41,73),(47,80),(53,74)]:
                d.ellipse((a-2,b-3,a+2,b+2),fill="#bacece")
                d.ellipse((a-1,b+3,a+1,b+5),fill="#bacece")
    elif n==93:
        for x in (107,133):
            for y in (102,127):
                d.ellipse((x-7,y-7,x+7,y+7),fill="#44789b" if y>110 else "#df7054",outline=GOLD)
                d.line((x-6,y,x+6,y),fill=PALE)
                d.ellipse((x-2,y-2,x+2,y+2),fill=INK,outline=CHALK)
        slates(d,83,20,42,True)
        for x in [64,176]:papers(d,x,100)
    elif n==94:
        for x in [44,62]:
            d.rectangle((x-7,15,x+6,29),fill=PALE,outline=WOOD)
            d.rectangle((x-5,17,x+4,26),fill="#66aaaa")
            d.ellipse((x-3,21,x+3,26),fill="#de9655",outline=WOOD)
            for dx in (-2,2):d.point((x+dx,23),fill=INK)
        for u in [153,166]:
            d.ellipse((u-5,108,u+5,118),fill=SKY,outline=SLATE)
            d.ellipse((u-4,108,u+4,114),fill="#bb773c" if u==153 else PALE,outline=SLATE)
    elif n==95:
        path_chart(d,67,20,42,True)
        papers(d,142,132)


def mementos(d,n,late):
    if n==9:
        papers(d,32,27)
        # A simple survey notice and chalk arrow, mounted above the books.
        d.rectangle((19,87,60,105),fill="#edcd8d",outline=WOOD)
        for j in range(3):
            u=22+j*12
            d.rectangle((u,89+j,u+8,101-j),fill=PALE,outline=WOOD)
            d.line((u+2,94,u+6,94),fill=FIR)
            d.point((u+4,90+j),fill=ORANGE)
        d.line((95,35,108,35,104,31),fill=GOLD,width=2)
        d.line((108,35,104,39),fill=GOLD,width=2)
    elif n==10:
        for i,y in enumerate([25,30]):
            d.line((53,y,59,y,62,y-3,66,y+2,70,y-3,74,y,90,y),fill=("#ffaccb",SKY)[i])
        d.ellipse((99,74,108,84),fill="#fff3c3")
        d.ellipse((102,72,111,81),fill="#a56499")
        papers(d,212,28)
        if late:
            d.line((196,34,207,23),fill="#8f7985")
    elif n==15:
        slates(d,51,20,42,True)
        for j,y in enumerate((6,9,11)):
            for i,x in enumerate((4,10)):
                if (i+j)%2==0:papers(d,x*16+14,y*16+4,(ORANGE,SKY,LIME)[j])
                else:
                    d.line((x*16+11,y*16+5,x*16+24,y*16+5),fill="#4a6985",width=2)
                    d.ellipse((x*16+30,y*16,x*16+36,y*16+5),fill="#dc7751",outline=WOOD)
                    d.point((x*16+33,y*16-1),fill=FIR)
    elif n==390:
        # The TV recalls a broadcast or a live view of the hometown.
        d.rectangle((100,21,123,33),fill=SLATE if late else SKY)
        d.rectangle((100,29,123,33),fill="#71a060")
        for x in [105,115,119]:
            d.line((x,28,x,32),fill=ORANGE,width=3)
            d.point((x,27),fill=PALE)
        for x in (103,113,119):d.point((x,23),fill=GOLD)
        cup(d,136,85)
        papers(d,151,85)
        d.rounded_rectangle((177,27,189,36),2,fill="#ca6951",outline=INK)
        d.rectangle((176,26,190,28),fill=SKY,outline=INK)
        d.line((181,25,185,25),fill=INK)
    elif n==391:
        papers(d,32,78,SKY)
        for i,c in enumerate((FIR,"#bf5954",SKY)):
            u=37+i*9
            d.line((u,21,u,28),fill=c,width=4)
            d.polygon([(u-2,28),(u+2,28),(u,31)],fill=c)
        d.line((66,31,91,31),fill=SKY)
        d.rectangle((71,23,77,29),fill="#8fcb9c",outline=INK)
        d.rectangle((82,23,88,29),fill="#da7e67",outline=INK)
    elif n==392:
        for x in (43,53,63):
            d.line((x,29,x,32),fill=ORANGE if x==53 else CHALK,width=3)
            d.point((x,28),fill=INK)
        cup(d,102,85)
        papers(d,119,85,FIR)
    elif n==396:
        path_chart(d,83,20,42,True)
        for i in range(3):
            x=216+i*8
            d.line((x,100,x+6,78),fill=WOOD,width=2)
            d.line((x+6,78,x+7,93),fill=PALE)
            d.rectangle((x+5,90,x+7,92),fill=ORANGE)
        papers(d,174,130,"#794c88",True)
        if late:
            # Seaplane silhouette pinned to the habitat survey.
            d.line((107,21,107,32),fill=INK,width=2)
            d.line((100,27,114,27),fill=CHALK,width=2)
            d.line((104,31,110,31),fill=CHALK)
