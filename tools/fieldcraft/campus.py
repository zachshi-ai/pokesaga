"""Open school galleries and their grounds, all on the original campus map."""
from math import hypot
from PIL import ImageDraw
from .island import island
from .plan import cells
from .details import stairs,crossing
from .habitation import (PALETTES,table,cabinet,carpet,casement,leaf,clock,wood,INK,GOLD,PALE)
from .boroughs import EDGE,WHITE,PEACOCK,sidepost
from .landmarks import course,pennant
from .island_porches import LAGOON,HIBISCUS,SAND


def pitch(p,l,t,r,b):
    p.square("court",(l,t,r,b))
    def paint(im):
        d=ImageDraw.Draw(im)
        x,y=(l+r)*8+8,(t+b)*8+8
        for n,c in [(0,"#326454"),(2,"#eca76e"),(7,"#624456"),(9,"#fff6c8")]:
            a,v,h,k=l*16+n,t*16+n,(r+1)*16-1-n,(b+1)*16-1-n
            d.rounded_rectangle((a,v,h,k),radius=12,outline=c,width=5 if n==2 else 2)
        for n,col in [(3,"#38785e"),(1,PALE)]:
            d.line((a,y,h,y),col,width=n+1)
            d.ellipse((x-51,y-51,x+51,y+51),outline=col,width=n+1)
            d.ellipse((x-15,y-15,x+15,y+15),fill="#68ae76",outline=col,width=n+1)
        for s in (-1,1):
            for i in (0,8):
                u=y+s*(65+i)
                d.line((x-13,u,x,u-6*s,x+13,u),PALE,width=3)
    p.feature(paint)


def reading(p,x,y,text):
    p.notice(x,y,text)
    p.objects[-1]["reading"]=True


def wing(p,l,t,r,b,door,kind):
    """Entrances open directly to the gallery. Back walls, shelves and
    the teacher's desk use the same physical cells as the visible wood."""
    study=kind in ("class","junior")
    palette=PALETTES[{"class":0,"junior":4,"archive":1,"office":2}[kind]]
    mat=palette[-1]
    p.box(mat,(l,t,r,b))
    p.square(mat,(l,t,r,b))
    for rect in [(l-1,t-3,r+1,t-1),(l-1,t,l-1,b+1),(r+1,t,r+1,b+1),
                 (l,b+1,door-2,b+1),(door+2,b+1,r,b+1)]:
        p.hard.update(cells(*rect))
        p.cover.update(cells(*rect))
    p.square(mat,(door-1,b+1,door+1,b+1))
    chairs=[]
    shelves=[]
    sets=[]
    if study:
        for x in (l+1,l+5,r-3):
            for y in (t+4,t+7):
                sets.append((x,y,x+1,y,(x+y)%3+1))
                chairs.append((x,y+1))
        shelves.extend([(l,t,3),(r-2,t,3)])
        sets.append((l+5,t+1,l+7,t+1,1))
        reading(p,l+6,t+1,"黑板上画着相连的三角形。水克火，火克草，草克水。旁边还画着一株发芽的种子。" if kind=="junior"
                else "下课别忘了关灯，清点桌上的笔记。今天的值日生画了一张睡着的脸。")
    elif kind=="archive":
        for x in (l+1,l+6,r-3):shelves.append((x,t,3))
        for y in [t+3,t+6]:
            for x in [l+1,r-3]:shelves.append((x,y,3))
        sets.append((l+6,t+4,l+8,t+5,3))
        reading(p,l+7,t+5,"借阅簿里夹着一朵压平的黄花。最后一页写着，还书请到东边的办公室。")
    else:
        for x in (l+1,l+6,r-3):shelves.append((x,t,3))
        sets.extend([(l+1,t+4,l+4,t+4,3),(r-5,t+4,r-2,t+4,2),(l+1,t+7,l+4,t+7,0)])
        chairs.extend([(l+2,t+3),(r-3,t+3),(r-2,t+3)])
        reading(p,l+2,t+4,"老师在登记对战结果。先到跑道、东边的草丛和小班教室找同学，再去正中的球场。")
    for a,v,h,k,_ in sets:p.hard.update(cells(a,v,h,k))
    for x,y,w in shelves:
        p.hard.update(cells(x,y,x+w-1,y))
        p.cover.update(cells(x,y-1,x+w-1,y))
    p.hard.update(chairs)
    p.hard.update([(l,b),(r,b)])
    def paint(im):
        d=ImageDraw.Draw(im)
        light,frame,fabric,accent,_=palette
        a,v,h,k=l*16,t*16,(r+1)*16-1,(b+1)*16-1
        d.rectangle((a-16,v-32,h+16,v-1),light,INK)
        for u in range(a,h,9):d.line((u,v-27,u,v-6),accent)
        from .bungalows import ROOFS,hip,gable
        colors=ROOFS[{"class":"rust","junior":"moss","archive":"teal","office":"blue"}[kind]]
        hip(im,a-16,v-47,h+16,v-33,colors)
        m=(a+h)//2
        gable(im,m,v-30,25,colors,height=17)
        d.ellipse((m-5,v-41,m+5,v-31),GOLD,INK)
        d.line((m-3,v-36,m+3,v-36),PALE,width=2)
        d.rectangle((a-16,v-31,h+16,v-28),fill=colors[0],outline=INK)
        course(d,a-16,h+16,v-5,SAND)
        for u in [a-8,h+8]:
            d.rectangle((u-8,v-27,u+7,k+16),frame,INK)
            for x in [u-5,u+5]:d.line((x,v-26,x,k+15),accent,width=2)
            for y in range(v-23,k,32):
                d.rectangle((u-8,y,u+7,y+5),fabric,INK)
                d.line((u-7,y+1,u+6,y+1),accent)
        for i,j in [(a,door*16-17),((door+2)*16,h)]:
            d.rectangle((i,k+1,j,k+16),frame,INK)
            d.rectangle((i+1,k+2,j-1,k+7),accent,INK)
            for c in range(i+6,j-4,19):
                d.rectangle((c-5,k+7,c+5,k+14),colors[2],INK)
                d.line((c-3,k+9,c+3,k+9),colors[4])
            d.rectangle((i,k+1,j,k+4),colors[1],INK)
            d.line((i+1,k+2,j-1,k+2),colors[4])
        d.rectangle((door*16-16,k+1,(door+2)*16-1,k+16),fabric,INK)
        for i in [door*16-13,door*16+28]:
            d.line((i,k+2,i,k+14),accent,width=2)
        for u in (door*16-24,door*16+39):
            d.rectangle((u-5,k-6,u+5,k+15),colors[1],INK)
            d.rectangle((u-4,k-4,u+4,k+6),colors[4],INK)
            d.rectangle((u-6,k-8,u+6,k-5),colors[2],INK)
            d.line((u-2,k-2,u-2,k+4),PALE,width=2)
        for u in (a+4,h-46):casement(d,u,v-25,42,palette)
        clock(d,h-64,v-15)
        if study:
            d.rectangle((a+62,v-25,h-77,v-3),frame,INK)
            d.rectangle((a+65,v-23,h-80,v-7),"#315d5e",INK)
            for i in range(4):
                u=a+72+13*i
                d.line((u,v-11,u+4,v-20,u+8,v-11),PALE)
        else:carpet(d,(door-1,b-1,door+1,b),palette,1)
        for x,y,w in shelves:cabinet(d,x,y,w,x*5+y)
        for row in sets:table(d,*row)
        for x,y in chairs:
            u,k=x*16+2,y*16+1
            wood(d,u,k,u+12,k+12)
            d.rectangle((u+1,k+3,u+11,k+9),fabric,INK)
        for x in (l,r):leaf(d,x,b,1 if study else 0)
    p.feature(paint)


def track(p):
    for y in range(57,76):
        for x in range(11,38):
            r=hypot(x-max(20,min(28,x)),y-66)
            if 5.5<r<=9.1:p.road[y,x]="claypath"
    def paint(im):
        d=ImageDraw.Draw(im)
        for radius in [90,107,124,142]:
            a,h,y=328,456,1064
            for x,t in ((a,90),(h,270)):
                d.arc((x-radius,y-radius,x+radius,y+radius),t,t+180,PALE,2)
            for s in (-1,1):d.line((a,y+s*radius,h,y+s*radius),PALE,2)
        for x in (394,399):
            d.line((x,1154,x,1206),PALE,width=2)
    p.feature(paint)



@island("school",base="bank",path="promenade")
def campus(p):
    # The pitches are on the entrance level. A raised timber gallery
    # joins two classrooms and continues upstairs to the reading room.
    p.oval("lawn",(3,35,98,90),(17,3,87,68),(81,38,98,84))
    p.oval("meadow",(8,40,41,80),(58,45,90,83),(22,19,79,59))
    p.oval("fern",(0,30,26,64),(68,7,91,52),(63,76,94,89),(9,81,33,93),
            (80,20,112,48),(4,3,37,35))
    p.oval("water",(90,13,127,87),(80,0,114,25),(3,9,26,47),(83,21,103,39))
    p.oval("pool",(86,12,109,27),(96,47,118,75),(3,26,25,39),(9,9,28,29))
    p.oval("lawn",(89,50,94,64),(90,70,96,81),(12,22,18,29),(93,21,100,31))
    p.oval("moss",(94,31,99,33),(103,66,111,74))
    p.oval("bank",(15,78,39,87),(19,14,35,26),(67,66,76,72))
    p.box("lawn",(28,7,77,48),(42,73,58,93),(64,63,78,75))
    p.oval("meadow",(37,72,61,88),(62,60,79,78))
    p.exit("hauoli_outskirts",(48,94))
    p.lane(3,(48,94),(48,76),(50,71),(50,55),(53,50),(53,23))
    p.lane(3,(36,66),(43,66),(53,66),(69,66),(81,69),(86,67))
    p.lane(3,(24,74),(24,77),(48,77),(59,77),(65,72),(65,65))
    p.lane(3,(24,59),(24,54),(77,54),(83,57),(83,68))
    p.lane(2,(37,78),(43,83),(52,84),(57,77))
    p.lane(2,(65,73),(74,79),(85,79),(86,67))
    p.lane(2,(73,78),(78,68),(75,60),(67,55))
    p.lane(2,(67,66),(69,57),(69,53))
    p.lane(2,(24,55),(19,51),(23,43),(26,43),(31,46))
    p.lane(2,(20,52),(13,53),(9,60),(8,69),(14,76),(23,77),k="trail")
    p.plaza("promenade",(44,74,52,80))
    p.plaza("promenade",(46,50,57,57))
    p.square("quay",(79,39,86,46))
    p.square("teak",(88,56,94,61))
    p.lane(3,(83,59),(91,59))
    # Covered passages join the two southern thresholds and frame a court.
    p.square("teak",(31,42,75,46),(51,20,55,51),(31,22,75,24))
    p.lane(3,(82,45),(82,50),(77,54))
    p.lane(2,(74,44),(80,44))
    stairs(p,51,48,55,50)
    stairs(p,51,25,55,27)
    stairs(p,76,43,78,45,across=True)
    wing(p,32,30,46,40,40,"class")
    wing(p,60,30,74,40,66,"junior")
    wing(p,32,10,46,20,40,"archive")
    wing(p,60,10,74,20,66,"office")
    p.square("teak",(49,15,57,20))
    p.box("moss",(49,9,58,14))
    p.rail("piling",(49,14),(57,14))
    p.rail("fence",(84,49),(87,49))
    p.rail("fence",(85,51),(88,51))
    p.rail("piling",(48,21),(50,21))
    p.rail("piling",(56,21),(58,21))
    p.lane(3,(82,45),(82,52))
    p.square("teak",(29,42,31,46),(74,42,75,46),(88,58,93,60))
    p.square("quay",(79,43,86,46))
    p.square("promenade",(51,51,55,52))
    p.oval("court",(15,61,33,71))
    p.verge("court",(17,63,31,69))
    p.prop("berry",(67,59),(49,80))
    p.bed("mix",(76,65,78,67),(66,56,68,60),(64,62,67,64))
    p.rail("fence",(78,71),(84,71))
    p.rail("fence",(59,80),(64,80))
    p.verge("meadow",(53,78,56,79),(51,81,53,82),(46,81,46,82),(42,79,44,80),
            (61,75,63,75),(66,68,67,69),(69,64,69,65),(77,72,78,73))
    p.bed("rose",(53,78,56,79),(42,79,44,80),(51,81,53,82),(46,81,46,82))
    p.rail("piling",(31,47),(50,47))
    p.rail("piling",(56,47),(75,47))
    p.rail("piling",(31,25),(50,25))
    p.rail("piling",(56,25),(75,25))
    p.rail("piling",(50,28),(50,36))
    p.rail("piling",(56,28),(56,36))
    p.rail("piling",(87,39),(87,45))
    p.rail("piling",(94,56),(94,61))
    p.rail("fence",(39,58),(39,64))
    p.rail("fence",(39,68),(39,74))
    p.rail("fence",(61,57),(61,64))
    p.rail("fence",(61,68),(61,73))
    p.rail("fence",(34,87),(46,87))
    p.rail("fence",(50,87),(64,87))
    p.rail("fence",(67,70),(75,70))
    p.rail("fence",(69,62),(75,62))
    p.rail("fence",(70,75),(74,75))
    p.rail("fence",(30,51),(40,51))
    p.rail("fence",(59,51),(69,51))
    school_gate(p,48,88)
    p.prop("kiln",(83,42))
    p.prop("crate",(80,41),(85,42))
    p.prop("bench",(35,49),(69,49),(27,46),(54,16),(18,55),(29,79),(91,57),
           (39,80),(72,80),(75,57),(40,61),(59,71))
    track(p)
    pitch(p,44,59,56,73)
    yard(p)
    p.field("green",(70,57,76,64),(68,70,76,75),(79,72,84,77))
    p.notice(45,85,"训练家学校　正中是球场，西边是跑道，东边是草地。北边上楼是小班教室和自习室。")
    p.notice(57,52,"右边的教室上小班课，左边的教室可自习。再上一级台阶，左边是阅览室，右边是教师办公室。")
    p.notice(65,64,"观察园　请从围栏两头进出。在花圃旁的草里找找看。")
    p.notice(38,68,"起跑线在南边。跑完一圈，沿着东边的红花就能走回球场。")
    p.notice(59,24,"教师办公室　靠窗的书柜里放着往届学生的纪念册。")
    p.visitor(58,57,"值日生","schoolkid","从操场登上北边的台阶，往右走，绿色地毯后面就是小班教室。","left")
    p.visitor(60,19,"保健老师","aroma_lady","在草地上跑完，别忘了去池塘边的长椅吹吹风。","right")
    p.visitor(24,44,"园艺委员","camper","早上的风会把落叶吹得满走廊都是。帮我看着点台阶。","left")
    p.visitor(90,60,"生物课老师","scientist","从这里只能远远看见水草。上面的浅水区长着更多种。","right")
    p.roster((48,75),side=[(24,72),(70,64),(68,36),(50,64),(40,36),(89,59),(52,78),
                    (50,51),(57,27),(71,43),(83,43),(34,14)],
            guests=[(53,45)],extra=[(46,78),(54,75)])
    p.stage(a_school_intro="story down",a_student_athlete="side1 right",
            a_student_joey="side2 down",a_student_mia="side3 left",
            a_student_joseph="side4 down",a_school="guest1 down")
    grounds(p)


def grounds(p):
    p.grove("tree",(4,0,30,11),(11,21,17,29),(25,18,30,39),(17,46,23,50),
            (1,38,15,51),(3,49,7,75),(8,78,22,94),(18,82,38,93),(79,18,86,38),
            (37,4,76,7),(93,22,100,29),(88,40,101,53),(72,82,96,89),(65,86,82,92),
            (22,13,33,18),(59,84,66,89),(100,66,110,74),(43,89,45,93),(52,88,56,93))
    p.prop("tree",(27,38),(50,12),(55,12),(74,28),(76,33),(29,51),(33,82),
            (12,50),(9,55),(8,74),(28,81),(42,79),(57,82),(68,81),(87,75),(94,65))
    p.prop("berry",(33,28),(39,27),(64,28),(72,27),(80,35),(20,47),(26,40),
           (15,54),(34,55),(41,56),(56,86),(62,81),(68,68),(86,55))
    p.prop("bamboo",(23,38),(14,26),(88,40),(78,20),(83,72),(92,62),(91,77))
    p.prop("lilies",(19,27),(17,39),(12,29),(90,27),(96,36),(98,56),(100,61),(94,19),(95,69),solid=False)
    p.palms((40,85),(59,86),(26,49),(18,52),(61,54),(38,73),(78,50),(79,63),(95,52))
    p.prop("streetlamp",(46,90),(50,90),(45,81),(53,81),(42,76),(58,75),
           (42,59),(58,59),(48,51),(57,50),(26,55),(80,55),(79,77),(80,47))
    p.bed("mix",(23,39,30,42),(31,26,49,28),(57,26,75,28),(48,37,50,40),(56,37,59,40),
           (32,49,40,51),(46,55,48,58),(55,55,60,58),(67,49,73,53),(74,56,79,58))
    p.bed("rose",(41,60,43,64),(41,68,43,72),(57,60,59,64),(57,68,59,72),
           (45,85,46,91),(50,85,51,91),(68,76,74,77),(83,80,88,82))
    p.bed("iris",(77,31,80,37),(26,35,28,39),(88,53,92,56),(89,63,92,69),
           (43,82,46,86),(53,81,56,85),(64,66,68,72),(71,70,75,76))


def school_gate(p,x,y):
    from PIL import Image
    from .market_street import clock
    im=Image.new("RGBA",(80,62))
    d=ImageDraw.Draw(im)
    for u in (8,72):
        sidepost(d,u,17,60,LAGOON)
        for y0 in (26,41):
            d.rectangle((u-6,y0,u+6,y0+14),SAND[2],EDGE)
            for k in (3,7,11):d.line((u-5,y0+k,u+4,y0+k),SAND[3])
        course(d,u-7,u+7,55,SAND)
        pennant(d,u,3,HIBISCUS)
    d.rectangle((2,16,77,27),LAGOON[2],EDGE)
    d.line((3,18,76,18),WHITE)
    for u in (13,20,27,53,60,67):
        d.polygon(((u-2,22),(u,20),(u+2,22),(u,24)),GOLD)
    clock(d,40,20,10)
    key="res://assets/street_layers/architecture/venues/school_arch.png"
    p.sheets[key]=im
    p.props.append([key,x,y,[40,62]])
    for u in (x-2,x+2):
        p.hard.add((u,y))
        p.cover.update(cells(u,y-2,u,y))
    p.cover.update(cells(x-2,y-3,x+2,y-2))


def yard(p):
    # The equipment is anchored around the pitch, away from the runners.
    def paint(im):
        d=ImageDraw.Draw(im)
        a,v=17*16,63*16
        h,b=32*16-1,70*16-1
        d.rectangle((a,v,h,b),outline=WHITE,width=2)
        d.line((392,v,392,b),WHITE,width=2)
        d.ellipse((369,1041,415,1087),outline=WHITE,width=2)
        for x,q in [(a+2,1),(h-2,-1)]:
            d.line((x,1036,x+27*q,1036,x+27*q,1092,x,1092),PALE,width=2)
        # Central school crest between the entrance and the arena.
        x,y=48*16+8,77*16+8
        for radius,color in [(31,EDGE),(29,SAND[4]),(27,SAND[2]),(24,LAGOON[0]),(22,LAGOON[2])]:
            d.ellipse((x-radius,y-radius,x+radius,y+radius),color)
        for s in (-1,1):
            d.polygon(((x,y-6),(x+14*s,y-11),(x+14*s,y+6),(x,y+10)),WHITE,EDGE)
            for v in (-2,2,6):d.line((x+3*s,y+v,x+10*s,y+v-3),SAND[2])
    p.feature(paint)
