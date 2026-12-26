"""Unova castle. Two high terraces and the staircase between the towers.

The dark courtyards use the same green stone and brasswork as the arch
above the last stair. Architectural edges follow collision and the cast is
kept on the clear disc in the nave.
"""
from PIL import Image,ImageDraw
from .colonnade import INK,IVORY,GOLD,LIGHT,METAL,DEEP,MID,GRAY,pillar,cornice,pennant,dome
from .tiles import speckle
from .districts import reopen,support

AQUA="#92f4d2"
JADE="#3f9990"
REEF="#204b58"
GLASS="#4e7894"
NIGHT="#1d233a"
PLUM="#4c415f"
AMBER="#dea65e"


def jewel(d,x,y,r,tone=AQUA):
    d.polygon([(x-r,y),(x,y-r-1),(x+r,y),(x,y+r+1)],fill=REEF,outline=INK)
    d.polygon([(x-r+2,y),(x,y-r+1),(x+r-2,y),(x,y+r-1)],fill=JADE)
    d.line((x-r+2,y,x,y-r+1,x+r-2,y),fill=tone)
    if r>4:
        d.line((x,y-r+1,x-1,y+1,x,y+r-2),fill=tone)
    d.point((x-1,y-1),fill=IVORY)


def light(d,x,b):
    d.ellipse((x-7,b-2,x+7,b+2),fill="#413a53")
    d.rectangle((x-4,b-6,x+4,b),fill=METAL,outline=INK)
    d.rectangle((x-2,b-12,x+2,b-3),fill=GOLD,outline=INK)
    d.line((x-1,b-9,x-1,b-3),fill=IVORY)
    d.polygon([(x-6,b-19),(x-5,b-13),(x,b-9),(x+5,b-13),(x+6,b-19),(x,b-23)],fill=AMBER,outline=INK)
    d.polygon([(x-4,b-18),(x,b-21),(x+4,b-18),(x+3,b-13),(x-3,b-13)],fill=AQUA,outline=REEF)
    d.line((x-2,b-16,x,b-19,x+1,b-17),fill=IVORY,width=2)
    d.line((x-6,b-12,x+6,b-12),fill=INK)
    d.line((x-5,b-11,x+5,b-11),fill=LIGHT)


def balcony(d,x,t,b):
    for i,c in enumerate((INK,METAL,IVORY,AMBER,INK)):
        d.line((x+i-2,t,x+i-2,b),fill=c)
    for y in list(range(t,b,19))+[b]:
        d.rectangle((x-3,y-3,x+3,y+3),outline=INK,fill=METAL)
        d.rectangle((x-2,y-2,x+2,y+1),fill=AMBER,outline=LIGHT)
        d.point((x-1,y-1),fill=IVORY)


def seal(d,u,v,r):
    for ratio,c,edge in ((1,INK,INK),(.96,AMBER,LIGHT),(.91,DEEP,INK),(.80,REEF,GOLD),(.73,PLUM,"#648899")):
        a=int(r*ratio)
        d.ellipse((u-a,v-a,u+a,v+a),outline=edge,fill=c)
    for x,y in ((0,-1),(0,1),(1,0),(-1,0)):
        def tip(i,j):
            return u+int((i*x+j*y)*r),v+int((i*y-j*x)*r)
        d.polygon([tip(.95,0),tip(.16,.15),tip(.33,0),tip(.16,-.15)],fill=AMBER,outline=INK)
        d.line([tip(.86,0),tip(.26,.08)],fill=IVORY)
        if r>24:
            a,b=tip(.58,.58)
            jewel(d,a,b,5)
    jewel(d,u,v,max(4,r//3))


def ledge(d,l,t,r,b):
    d.rectangle((l,t,r,b),fill=MID,outline=INK)
    for y in range(t+1,b-2,8):
        for x in range(l+1,r-2,9):
            d.line((x,y,min(x+7,r-1),y),fill=GRAY)
            d.line((x,y+1,x,min(y+6,b-2)),fill=DEEP)
    cornice(d,l,r,t-2)
    cornice(d,l,r,b-3)


def portico(d,x,y):
    # The lowest portion is a dark opening above a single landing.
    d.polygon([(x-36,y-2),(x-36,y-40),(x-13,y-57),(x+13,y-57),(x+36,y-40),(x+36,y-2)],
              fill=DEEP,outline=INK)
    for h,c in ((31,METAL),(28,AMBER),(25,INK),(22,GLASS),(19,REEF),(16,NIGHT)):
        d.rounded_rectangle((x-h,y-14-h,x+h,y),radius=h//2,fill=c)
    for s in (-1,1):
        u=x+s*28
        pillar(d,u,y-37,34)
        pennant(d,x+s*40,y-33,27,"league")
        d.line((x+s*37,y-39,x,y-58),fill=INK,width=4)
        d.line((x+s*37,y-40,x,y-59),fill=LIGHT)
    cornice(d,x-36,x+36,y-42)
    seal(d,x,y-44,10)
    d.rectangle((x-7,y-16,x+7,y+2),fill=NIGHT)
    for i in range(2):
        d.line((x-6,y-5*i,x+6,y-5*i),fill="#477179")


def skyline(d):
    for t,b,color in ((64,174,"#304364"),(174,301,"#3e5479"),(301,382,"#5b6b90"),
                      (382,455,"#9787ac"),(455,613,"#c79aa6")):
        d.rectangle((284,t,693,b),fill=color)
    for i in range(53):
        x=322+speckle(i,981)%331
        y=79+speckle(144,i)%117
        d.point((x,y),fill="#91b6cf")
        if i%9==0:
            d.line((x-1,y,x+1,y),fill="#95b4cb")
            d.line((x,y-2,x,y+2),fill=IVORY)
    for layer,(color,hi) in enumerate((("#4b5f86","#7088aa"),("#3b4e75","#5d7495"),("#32385f","#495680"))):
        for x in range(295+layer*11,710,43):
            k=speckle(x,layer,25)
            y=181+layer*97+k%91
            r=15+k%11
            d.rectangle((x-r,y,x+r,638),fill=color)
            d.polygon([(x-r-3,y),(x,y-k%43-35),(x+r+3,y)],fill=color)
            d.line((x-r-1,y-1,x,y-k%43-35),fill=hi,width=2)
            d.line((x-r,y+4,x+r,y+4),fill=hi)
            for j in range(y+10,589,17):
                for i in range(x-r+5,x+r-3,7):
                    d.line((i,j,i,j+5),fill=hi if (i+j)%5 else "#efa687",width=2)
    for s in (-1,1):
        for i in range(3):
            x=488+s*(105+i*27)
            y=249+i*69
            d.rectangle((x-16,y,x+16,616),fill=DEEP,outline=INK)
            for j in range(y+6,621,35):
                for a in (-9,0,9):
                    d.rounded_rectangle((x+a-2,j,x+a+2,j+14),radius=2,fill=INK)
                    d.line((x+a,j+3,x+a,j+9),fill=AMBER)
                cornice(d,x-17,x+17,j+20)
            dome(d,x,y,19,"league")
            cornice(d,x-19,x+19,y+4)
    # Narrow banks of mist pass *behind* the staircase and pillars.
    for y in (205,329,474,511):
        for x in range(302,671,17):
            k=speckle(x,y,17)
            if k%4<2:continue
            r=5+k%16
            d.line((x-r,y+k%7,x+r,y+k%7),fill="#99a4be")
            if k%7:d.line((x,y+k%7+2,x+r+6,y+k%7+2),fill="#b6bbcd")


def stairs(d,l,t,r,b):
    d.rectangle((l,t,r,b),fill=INK)
    for y in range(t,b-3,5):
        for i,c in enumerate(("#f9e9bf","#d5c9be","#baa6a2","#786881","#484664")):
            d.line((l+1,y+i,r-1,y+i),fill=c)
        d.line((l+7,y+1,l+7,y+3),fill="#aa7a5e")
        d.line((r-7,y+1,r-7,y+3),fill="#aa7a5e")
        for i,c in enumerate((JADE,"#306572",REEF)):
            d.line((l+10,y+i,r-10,y+i),fill=c)


def overpass(p):
    # Two passing places bracket the exposed flight. One reversible
    # threshold at either end and no walkable square behind the gate.
    support(p,{(30,34)})
    reopen(p,(29,12,31,32),(27,16,33,18),(27,25,33,27))
    p.square("quay",(29,12,31,32),(27,16,33,18),(27,25,33,27))
    p.linking([(30,12),(27,17),(33,17),(30,22),(27,26),(33,26),(30,32)])
    p.art["field_framing"]={"zoom":1.68}
    p.art["camera_bounds"]=[320,86,656,600]
    def ascent(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width,pic.height),fill=NIGHT)
        skyline(d)
        x=488
        for t,b in ((12,15),(19,24),(28,32)):
            a=t*16;v=(b+1)*16-1
            ledge(d,x-31,a,x+30,v+4)
            stairs(d,x-24,a,x+23,v)
            for i in (-1,1):balcony(d,x+i*26,a,v)
        for y in (16,25):
            v=y*16
            ledge(d,x-60,v-3,x+59,v+62)
            d.rectangle((x-56,v,x+55,v+47),fill="#b3a1aa",outline=PLUM)
            for n in range(6):
                c="#d6bbc1" if n%2 else "#c8b2bb"
                d.line((x-55,v+n*8+1,x+54,v+n*8+1),fill=c)
            for s in (-1,1):
                a,b=sorted((x+s*26,x+s*58))
                cornice(d,a,b,v+45)
                cornice(d,a,b,v)
                light(d,x+s*46,v+3)
                balcony(d,x+s*57,v+2,v+47)
            stairs(d,x-24,v+48,x+23,v+67)
            for side in (-1,1):balcony(d,x+side*26,v+49,v+66)
            seal(d,x,v+23,19)
        portico(d,x,188)
        d.ellipse((x-95,534,x+95,703),fill=INK)
        for n in range(5):
            r=87-n*5
            d.ellipse((x-r,537+n*5,x+r,696-n*4),fill=(METAL,LIGHT,PLUM,GLASS,REEF)[n])
        for j in (-2,-1,0,1,2):
            a=20*j
            d.line((x+a,544+abs(j)*7,x+2*a,612),fill=INK,width=4)
            d.line((x+a-1,544+abs(j)*7,x+2*a-1,612),fill=LIGHT)
        ledge(d,x-34,528,x+33,551)
        d.rectangle((x-8,526,x+7,547),fill=PLUM)
        for s in (-1,1):light(d,x+s*24,535)
    p.depth.append(ascent)


def gallery_floor(d,x,y,upper):
    k=speckle(x,y,89)
    u=x*16;v=y*16
    field,low,edge,high=(("#ccb9ae","#837384","#927d80","#e9d1b5") if upper
                         else ("#847994","#544f72","#716685","#a59ab0"))
    d.rectangle((u,v,u+15,v+15),fill=low)
    d.rectangle((u+1,v+1,u+15,v+15),fill=field)
    d.line((u+1,v+14,u+1,v+1,u+15,v+1),fill=high)
    d.line((u+2,v+15,u+15,v+15,u+15,v+2),fill=edge)
    if (x+y)%2==0:
        d.line((u+2,v+10,u+10,v+2),fill=high)
        d.line((u+8,v+14,u+14,v+8),fill=high)
    if k%11==3:d.line((u+2,v+4,u+5,v+2),fill=edge)


def runner(d,l,t,r,b,across=False):
    d.rectangle((l,t,r,b),fill=REEF)
    for i,c in enumerate((INK,GOLD,IVORY,METAL,REEF,JADE)):
        if across:
            for v in (t+i,b-i):d.line((l,v,r,v),fill=c)
        else:
            for x in (l+i,r-i):d.line((x,t,x,b),fill=c)
    if across:
        for x in range(l+8,r-6,16):jewel(d,x,(t+b)//2,3)
    else:
        for y in range(t+8,b-6,16):jewel(d,(l+r)//2,y,3)


def clerestory(d,u,y,w):
    d.rounded_rectangle((u-w,y-22,u+w,y),radius=5,fill=GLASS,outline=METAL,width=2)
    for x in range(u-w+5,u+w-3,7):
        d.line((x,y-15,x,y-4),fill=REEF,width=6)
        d.line((x-1,y-15,x-1,y-5),fill=JADE,width=3)
        d.line((x,y-13,x,y-5),fill=AQUA)
        d.point((x,y-4),fill=LIGHT)
    d.line((u-w+2,y-8,u+w-2,y-8),fill=METAL)
    cornice(d,u-w-3,u+w+3,y-3)


def memorial(d,x,y):
    """An inscribed plaque the player can read from the lower gallery."""
    a=x*16+8;b=y*16+13
    d.rectangle((a-10,b-16,a+10,b),fill=INK,outline=METAL)
    d.rectangle((a-8,b-13,a+8,b-2),fill=REEF,outline=LIGHT)
    for i in (5,7,10):d.line((a-5,b-i,a+5-i%3,b-i),fill=IVORY)
    jewel(d,a,b-16,4)


def hall(p):
    # The point eastward from the bottom of the stairs should always
    # answer. The old guard shared a square with one of the six visitors.
    guard,=[a for a in p.npcs if str(a.get("local_id","")).startswith("unova_ambient_")]
    if guard["at"] not in ([26,12],[14,11]):raise ValueError(guard)
    guard["at"]=[14,11]
    guard["facing"]="left"
    p.guests.add((14,11))
    p.reserved.add((14,11))
    reopen(p,(10,8,12,10))
    p.art["camera_bounds"]=[8,0,780,368]
    p.art["field_framing"]={"zoom":1.72}
    notes={
        6:"一幅褪色的旧画。两个人共撑一把伞，身边的小伙伴踩着他们的脚印。",
        22:"石板上刻着两条路。一条刻着「真实」，另一条刻着「理想」。",
        33:"石板一直延伸到墙角。两条路越走越远，却从同一块石头上开始。",
        40:"边角的金箔已经磨掉了。掀开一看，底下是孩子画的小火车。"}
    for x,line in notes.items():
        assert p.fixed[9,x] and p.dry[10,x]
        p.objects.append({"at":[x,9],"name":"壁画","kind":"sign","text":line,"street_notice":True})
        p.reserved.add((x,9))
    pieces=((6,14,"白色的城堡棋子。底下压着半张棋谱，先走的是白棋。"),
            (38,14,"黑色的城堡棋子。棋谱的另一半记着同一次对局，最后一手没有落子。"))
    for x,y,line in pieces:
        support(p,{(x,y)})
        p.objects.append({"at":[x,y],"name":"棋子","kind":"sign","text":line,"street_notice":True})
        p.reserved.add((x,y))
        p.square("slate",(x-1,11,x-1,15),(x-1,15,x+1,15))
    p.square("slate",(10,8,12,10),(10,11,12,16),(14,10,42,10),(5,10,8,11),
             (4,11,42,11),(40,10,41,17),(31,16,40,17),(23,16,32,16))
    p.linking([(25,19),(11,16),(6,10),(22,10),(33,10),(40,10),(40,17),(11,15),(11,8),(42,4)])
    def draw(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width-1,pic.height-1),fill=NIGHT)
        ledge(d,28,2,720,136)
        ledge(d,31,144,751,348)
        # Back all the re-entrant corners with masonry. The lighter
        # floor bevel always begins at the first accessible cell.
        for y in range(2,20):
            for x in range(2,47):
                if p.dry[y,x]:gallery_floor(d,x,y,y<8)
        # Six alcoves and paired pennants over the north aisle.
        for x in (2,8,17,26,35):
            u=(x+2)*16+8 if x!=2 else 48
            clerestory(d,u,29,25 if x!=2 else 15)
        for x in (5,14,23,32,41):
            u=16*x+8
            ledge(d,u-22,0,u+21,45)
            for s in (-1,1):pillar(d,u+s*11,2,41,True)
            pennant(d,u,8,32,"league")
            light(d,u,58)
        runner(d,142,68,688,103,True)
        runner(d,166,69,201,253)
        for x in (341,490,635):seal(d,x,85,11)
        seal(d,184,86,17)
        # The upper gate faces east. A flush threshold leads into a
        # return with deep jambs, not into the blank corner of a wall.
        ledge(d,704,18,732,123)
        d.rectangle((702,58,726,82),fill=INK,outline=AMBER)
        d.rectangle((700,63,723,80),fill=NIGHT)
        for y in (48,94):light(d,710,y)
        for a,b in ((18,159),(208,751)):
            ledge(d,a,127,b,156)
            for u in range(a+15,b-6,53):
                d.rectangle((u-12,133,u+12,150),fill=DEEP,outline=INK)
                d.line((u-10,135,u+10,135),fill=GLASS)
                jewel(d,u,141,6)
            for u in (a+7,b-7):pillar(d,u,129,24,True)
        for x in notes:memorial(d,x,9)
        stairs(d,160,124,207,173)
        balcony(d,157,123,173)
        balcony(d,210,123,173)
        for u in (148,220,310,474,596,694):light(d,u,155)
        runner(d,165,247,424,280,True)
        runner(d,390,212,425,325)
        seal(d,184,262,20)
        seal(d,408,263,20)
        # Inlaid arcs separate the assembly dais from the lower aisle.
        for r,shade in ((62,INK),(60,AMBER),(58,PLUM),(55,DEEP),(53,REEF)):
            d.ellipse((408-r,204-r//2,408+r,204+r//2),fill=shade)
        for u in range(328,489,32):
            for y in (199,210):jewel(d,u,y,5)
        seal(d,408,204,27)
        for x,y,_ in pieces:
            chessman(d,x*16+8,y*16+8,x<12)
        for a,b in ((31,399),(416,751)):
            ledge(d,a,320,b,348)
            for u in range(a+11,b,52):light(d,u,330)
        for a,b in ((13,31),(752,768)):
            ledge(d,a,142,b,348)
            for y in (190,233,282,317):pillar(d,(a+b)//2,y-26,24)
        for x,y in ((3,14),(9,10),(13,10),(44,14),(46,18),(2,17)):
            assert p.fixed[y,x],(p.id,x,y)
            pillar(d,x*16+8,y*16-14,25)
    p.depth.append(draw)


def chessman(d,x,y,white):
    body,lit,shade=("#ded4c8","#fff3d4","#a68b83") if white else ("#403550","#756783","#302842")
    for dy in (-13,4,21):
        for dx in (-16,1,18):
            color=shade if (dx+dy)%2 else lit
            d.rectangle((x+dx-8,y+dy-8,x+dx+8,y+dy+8),fill=color,outline=DEEP)
    d.rectangle((x-25,y-22,x+27,y+30),outline=METAL,width=2)
    d.rectangle((x-24,y-21,x+26,y+29),outline=AMBER)
    for t in (0,14):
        d.ellipse((x-10+t//4,y-5-t,x+11-t//4,y+5-t),fill=shade,outline=INK)
    d.polygon([(x-8,y),(x-5,y-6),(x-5,y-16),(x+5,y-16),(x+5,y-6),(x+8,y)],fill=body,outline=INK)
    d.line((x-3,y-4,x-3,y-14),fill=lit,width=2)
    d.rectangle((x-8,y-24,x+8,y-15),fill=body,outline=INK)
    for i in (-6,0,6):
        d.rectangle((x+i-2,y-28,x+i+2,y-22),fill=body,outline=INK)
        d.line((x+i-1,y-27,x+i+1,y-27),fill=lit)
    d.line((x-8,y-18,x+8,y-18),fill=GOLD)
    d.line((x-6,y-17,x+6,y-17),fill=LIGHT)
