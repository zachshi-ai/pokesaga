"""From a family garden to the seafront, academy and port town."""
from math import cos,sin,tau
from PIL import Image,ImageDraw
from .island import island
from .details import stairs,crossing,mosaic
from .plan import cells
from .island_porches import (EDGE,NIGHT,IVORY,WHITE,GOLD,LEAF,SAND,LAGOON,HIBISCUS,
    PEACOCK,VIOLET,COPPER,clock,coin,hip,gable,dome,sidepost,trough,wall,glass,
    course,lintel,balustrade,blind,pennant,FACINGS,ROOFS,rock_gate)


def home(im,c,b):
    d=ImageDraw.Draw(im)
    roof=ROOFS["blue"]
    wall(d,(3,35,108,b-2),FACINGS["milk"],wood=True)
    hip(im,0,8,111,46,roof)
    for u in [14,79]:
        glass(d,u,55,18,16,bars=6)
        blind(d,u-3,u+20,52,HIBISCUS)
        trough(d,u-3,72,24)
    gable(im,c,50,22,roof,height=31)
    glass(d,c-6,34,13,11,bars=6)
    for u in (7,37,75,104):sidepost(d,u,47,b-3,SAND)
    lintel(d,c,b-2,HIBISCUS,glassdoor=False)
    course(d,36,76,48,roof)
    for x in [20,89]:
        d.line((x,16,x+5,16),roof[4])
        d.line((x-1,18,x+4,18),roof[0])


def research(im,c,b):
    d=ImageDraw.Draw(im)
    # Observatory above an open work veranda, with glass facing the water.
    wall(d,(3,43,140,b-3),FACINGS["ice"],wood=True)
    wall(d,(47,16,110,82),FACINGS["shell"])
    hip(im,0,27,143,57,LAGOON,metal=True)
    dome(d,81,30,24,PEACOCK,True)
    course(d,52,111,30,LAGOON)
    for u in (8,98):
        glass(d,u,63,36,11,bars=5)
        glass(d,u,84,36,15,bars=9)
        balustrade(d,u-1,98,37)
    for u in (21,120):
        d.line((u,10,u,32),fill=NIGHT,width=2)
        for i in (11,15,19):
            d.line((u-6,i,u+6,i),fill=NIGHT)
    for u in (5,47,97,138):sidepost(d,u,58,108,LAGOON)
    course(d,4,139,76,LAGOON)
    lintel(d,c,b-3,SAND)
    gable(im,c,81,25,COPPER,height=30)
    coin(d,c,72,"fish",LAGOON)


def academy(im,c,b):
    d=ImageDraw.Draw(im)
    w=im.width-1
    roof=HIBISCUS
    wall(d,(3,54,w-3,b-2),FACINGS["milk"],stone=True)
    hip(im,0,27,w,60,roof)
    for u in [12,39,66,w-32,w-59,w-86]:
        for v in [65,92]:glass(d,u,v,21,17,bars=7)
        trough(d,u-1,109,23,"#fc9a5a" if u<c else "#f67772")
    for u in (6,91,w-91,w-6):sidepost(d,u,60,b-4,COPPER)
    course(d,4,w-4,84,COPPER)
    wall(d,(c-28,29,c+28,b-2),FACINGS["shell"],stone=True)
    gable(im,c,40,34,roof,height=36)
    course(d,c-32,c+32,39,roof)
    clock(d,c,38,14)
    for u in (c-22,c-7,c+8):
        glass(d,u,55,14,19,bars=7)
    balustrade(d,c-24,73,47)
    for u in (c-23,c+23):sidepost(d,u,85,b-3,COPPER)
    hip(im,c-32,76,c+32,92,roof)
    lintel(d,c,b-3,LAGOON,span=12)
    for x in (22,w-32):pennant(d,x,13,LAGOON)


def laundry(p,x,y):
    # Only the posts and the line itself are solid. The path in front
    # is usable, even when the sheets are blowing towards the camera.
    urls=[]
    for i,sway in enumerate([0,1,2,3,2,1,0,-1,-2,-2,-1,0]):
        im=Image.new("RGBA",(80,39))
        d=ImageDraw.Draw(im)
        for u in (7,71):
            sidepost(d,u,5,37,SAND)
        d.line((7,8,33,11,47,11,71,8),NIGHT,2)
        for u,v,r,h,t in [(14,9,10,13,HIBISCUS),(28,11,21,16,PEACOCK),(54,10,10,10,LEAF)]:
            d.polygon([(u,v),(u+r,v),(u+r+sway,v+h),(u+sway,v+h)],t[3],t[0])
            d.line((u+1+sway,v+h-2,u+r-1+sway,v+h-2),IVORY)
            for a in (u+1,u+r-1):d.line((a,v-2,a,v+2),GOLD)
        key=f"res://assets/street_layers/nature/laundry_{i}.png"
        p.sheets[key]=im
        urls.append(key)
    p.props.append([urls[0],x,y,[40,39]])
    p.data["hoenn_art"].setdefault("prop_cycles",{})[urls[0]]=urls
    p.hard.update(cells(x-2,y,x+2,y))
    p.cover.update(cells(x-2,y-2,x+2,y))


@island("hauoli_outskirts",path="trail")
def outskirts(p):
    # The family lane and school path meet before the town gate. People
    # walking home never have to enter a wild patch or wade across a ford.
    p.shape("bank",(0,0),(119,0),(119,37),(110,44),(106,37),(102,21),
            (97,15),(83,13),(72,19),(49,12),(26,23),(0,28))
    p.oval("fern",(8,8,42,37),(44,3,84,30),(77,11,115,43),(28,38,58,60),(0,35,28,54))
    p.oval("lawn",(18,14,42,40),(48,11,78,39),(74,14,101,34))
    p.oval("meadow",(58,16,86,32),(10,30,31,46),(78,24,106,40),(27,40,57,51))
    p.oval("bank",(37,9,54,24),(76,30,85,36),(5,44,35,59),(43,44,54,66))
    p.oval("lawn",(44,9,52,15),(6,41,26,50),(41,45,52,57))
    p.oval("moss",(52,38,73,55),(93,28,108,47),(66,31,76,44))
    p.river("pool",4,(48,0),(45,6),(41,13),(43,23),(44,33),(42,43),(33,46),(29,62))
    p.oval("pool",(39,19,48,29),(39,38,47,45),(25,46,37,54))
    p.shape("bluff",(109,29),(119,20),(119,68),(87,70),(85,60),(87,53),(102,47))
    p.oval("bluff",(91,39,113,57),(96,9,118,27))
    p.oval("fern",(89,43,104,57),(104,24,113,39))
    p.oval("lawn",(92,45,104,52),(105,30,115,42))
    p.shape("sand",(0,50),(13,48),(31,53),(48,57),(56,48),(70,46),
            (85,49),(95,56),(103,64),(119,65),(119,76),(0,76))
    p.shape("sea",(0,57),(23,58),(31,56),(42,63),(55,60),(61,66),(72,66),
            (81,62),(88,66),(100,64),(106,69),(119,66),(119,76),(0,76))
    p.oval("water",(7,54,31,61),(39,61,58,70),(72,61,88,69),(96,66,112,74))
    p.oval("lawn",(51,44,71,56),(82,46,92,55))
    p.oval("dunes",(32,55,43,59),(2,53,7,56),(86,58,98,63))
    p.oval("lawn",(51,47,71,57),(91,43,105,53),(14,23,22,30),(101,9,112,18))
    p.oval("moss",(98,13,105,19),(104,16,113,21),(106,41,118,49),(100,54,114,64))
    p.oval("bluff",(104,57,110,61),(108,11,116,17),(102,46,108,49))
    p.box("meadow",(58,5,59,15),(48,12,53,24),(41,20,42,31))
    p.oval("meadow",(58,30,71,40),(15,43,26,48),(32,8,38,14))
    p.oval("sand",(82,60,91,65),(80,52,95,59))
    p.oval("lawn",(55,38,62,45),(93,31,102,40),(88,28,94,36),(102,29,111,39))
    p.box("meadow",(55,8,59,13),(10,34,16,41))
    p.river("dunes",3,(73,58),(85,61),(95,59),(98,55))
    p.exit("1",(57,0))
    p.exit("hauoli_beachfront",(0,38))
    p.exit("melemele_sea",(75,76),kind="teak")
    # West is the only ordinary route to town: school above, open water below.
    p.lane(3,(0,38),(18,38),(25,36),(53,36),(62,32),(70,32),(84,27),(97,27))
    p.lane(3,(57,0),(57,17),(60,22),(60,33))
    p.lane(3,(70,26),(70,34),(63,40),(57,44),(57,51),(57,58),(64,58))
    p.lane(3,(64,55),(64,58),(75,58),(75,63))
    p.lane(3,(75,58),(79,54),(88,54),(93,51),(100,51),(100,48))
    p.lane(2,(65,32),(65,27),(70,27),(81,27),(81,18),(68,14),(59,14),(57,13))
    p.lane(2,(70,15),(85,14),(95,19),(94,27),(101,32),(94,38),(85,44),(88,53))
    p.lane(2,(96,28),(104,27),(110,29),(109,37),(100,41),(95,37))
    p.lane(2,(83,28),(80,37),(74,44),(62,43),(61,41))
    p.lane(2,(83,41),(88,44),(91,39),(86,35),(80,37))
    p.lane(2,(57,14),(50,17),(51,25),(57,28),(60,28))
    p.lane(2,(52,36),(51,43),(54,46),(57,44))
    p.lane(3,(35,31),(35,36))
    p.lane(2,(35,36),(35,42),(24,44),(16,46),(10,42),(9,38))
    p.lane(2,(15,38),(14,30),(18,25),(24,25),(25,36))
    p.lane(2,(23,44),(23,49),(12,53),(3,52),(4,39))
    p.lane(2,(75,58),(85,61),(93,60),(98,56),(96,51))
    crossing(p,39,36,48)
    stairs(p,56,5,58,7)
    stairs(p,56,46,58,48)
    stairs(p,24,35,26,37,across=True)
    stairs(p,88,53,90,55,across=True)
    p.square("teak",(74,60,76,76),(62,56,66,59),(70,61,80,64))
    p.square("teak",(72,65,78,69))
    for x in [73,77]:
        p.rail("piling",(x,70),(x,75))
    p.rail("piling",(71,65),(71,69))
    p.rail("piling",(79,65),(79,69))
    p.rail("piling",(70,60),(73,60))
    p.rail("piling",(77,60),(80,60))
    p.venue("home_1f",70,25,3,5,home)
    p.venue("lab",64,55,4,7,research)
    p.venue("school",35,31,7,8,academy)
    p.house("hill",100,48,"ruin")
    p.square("promenade",(27,31,40,34))
    p.verge("meadow",(27,33,31,34),(37,33,40,34))
    p.square("teak",(62,55,66,59),(67,57,76,59),(74,56,76,57))
    p.lane(3,(63,58),(57,58),(57,55),k="teak")
    p.square("teak",(62,55,66,57))
    p.verge("lawn",(62,30,67,30),(69,29,69,29),(66,35,67,36),(57,27,58,28),
            (84,26,85,26),(97,26,98,26),(53,39,54,41))
    p.bed("mix",(63,30,66,30),(57,27,58,28),(66,35,67,36))
    p.verge("meadow",(56,34,59,34),(59,36,61,37),(64,33,65,34),
            (61,43,63,43),(53,44,54,45),(70,35,71,36),(78,31,79,32))
    p.bed("mix",(56,34,59,34),(59,36,61,37),(64,33,65,34),
          (53,44,54,45),(70,35,71,36),(78,31,79,32))
    p.rail("fence",(56,33),(59,33))
    p.prop("bench",(60,38))
    p.palms((52,32),(62,39),(62,61),(68,62))
    p.prop("driftwood",(59,63),(66,64))
    laundry(p,77,23)
    p.rail("fence",(63,18),(74,18))
    p.rail("fence",(63,19),(63,24))
    p.rail("fence",(62,29),(67,29))
    p.rail("fence",(73,29),(79,29))
    p.rail("fence",(18,29),(23,29))
    p.rail("piling",(36,38),(38,38))
    p.rail("fence",(27,29),(27,34))
    p.rail("fence",(27,39),(34,39))
    p.rail("fence",(11,35),(17,35))
    p.rail("fence",(61,10),(70,10))
    p.rail("fence",(65,47),(70,47))
    p.rail("fence",(72,48),(72,54))
    p.rail("piling",(35,45),(40,45))
    p.rail("piling",(96,53),(102,53))
    p.rail("piling",(53,53),(53,58))
    p.rail("piling",(81,48),(81,53))
    p.rail("fence",(95,22),(95,26))
    p.rail("fence",(106,34),(106,39))
    p.rail("fence",(93,44),(102,44))
    p.box("bluff",(97,43,102,46))
    p.oval("bluff",(96,42,104,46))
    p.oval("lawn",(98,37,104,41))
    p.rail("piling",(54,59),(54,60))
    p.verge("lawn",(79,48,84,51),(84,56,87,57),(89,53,91,53),(91,39,92,40),
            (53,31,54,32),(62,31,65,31),(72,30,75,30))
    p.bed("mix",(84,56,87,57),(91,39,92,40),(53,31,54,32),(72,30,75,30))
    p.prop("berry",(88,35),(92,46),(107,40))
    p.prop("bamboo",(95,42),(89,48),(84,47))
    decorate_outskirts(p)
    p.stations({1:(25,40,"right"),26:(90,25,"down")})
    p.roster((72,33))



def decorate_outskirts(p):
    p.grove("tree",(103,12,111,20),(108,43,115,48),(100,54,107,60),(108,54,114,63),
            (0,2,20,27),(3,28,9,35),(22,4,35,18),(15,12,18,22),(19,17,24,19),(26,17,29,20),(3,21,11,28),(11,18,14,23),
            (49,0,54,13),(60,0,77,9),(78,5,93,13),(100,4,118,19),
            (111,21,118,26),(109,38,119,49),(101,36,107,43),(92,35,95,42),
            (80,29,82,35),(82,17,87,23),(44,47,53,52),(19,47,22,50),
            (48,25,53,31),(3,40,8,47),(66,41,71,46),(74,45,79,52))
    p.prop("berry",(102,14),(110,61),(65,21),(77,21),(20,34),(52,31),(78,42),(55,44),(99,28))
    p.prop("tree",(25,24),(10,31),(23,42),(28,41),(55,39),(45,50),
            (48,20),(53,23),(64,11),(84,24),(101,22),(106,30),(80,39),(69,40))
    p.palms((6,35),(14,46),(19,41),(24,33),(9,51),(25,51),(36,47),(40,57),
        (51,55),(55,58),(60,46),(70,55),(74,50),(87,59),(93,56),(100,60),
        (103,52),(85,52),(98,35),(50,34),(62,27),(74,25),(34,21))
    p.prop("bamboo",(13,33),(15,40),(50,24),(47,40),(84,36),(102,37),(109,31),(85,17))
    p.prop("boulder",(109,19),(101,16),(112,46),(103,60),(110,58),(105,63),(103,45),(98,45),(91,47),(87,43),(109,41),(114,34),
                    (96,20),(40,53),(56,51),(18,22),(112,25),(27,17))
    p.prop("cairn",(96,49),(102,49),(93,54),(83,56))
    p.prop("driftwood",(32,54),(16,51),(57,60),(89,62),(107,64),(50,58))
    p.prop("lilies",(45,21),(44,28),(44,43),(31,50),(47,6),solid=False)
    p.prop("bench",(14,35),(37,40),(52,27),(28,32),(51,47),(71,52),(90,58),(88,22))
    p.prop("streetlamp",(26,34),(38,33),(48,34),(55,16),(65,35),(8,36))
    p.prop("crate",(59,55),(68,56),(71,62),(79,62))
    p.object("sea_lantern",(72,64),(78,64),(72,69),(78,69))
    p.oval("lawn",(20,14,37,22),(27,22,42,33))
    p.box("lawn",(27,22,42,31),(58,46,69,56),(91,14,99,21))
    p.bed("mix",(11,32,16,36),(13,40,17,42),(19,30,23,31),(19,40,22,42),
          (30,20,36,22),(35,39,38,42),(48,27,53,34),(61,26,67,28),(74,26,77,28),
          (74,34,78,37),(87,24,93,26),(53,43,56,46),(79,48,84,53))
    p.bed("rose",(27,33,31,34),(37,33,40,34),(28,38,32,41),(23,20,25,23),
          (60,11,70,12),(64,19,67,23),(73,19,76,24),(48,38,51,43),(17,47,22,49),
          (55,49,59,54),(67,53,71,56),(85,49,90,51),(93,34,96,37))
    p.bed("iris",(46,22,50,31),(35,44,40,47),(46,49,50,52),(58,17,62,21),
          (102,23,107,31),(81,34,86,36),(18,31,23,35),(5,27,10,32),(74,12,77,16))
    p.field("green",(18,25,24,31),(86,15,94,23),(50,20,56,25),(81,30,91,37))
    p.field("shade",(61,37,74,42),(96,29,104,36),(50,38,57,42))
    p.notice(55,31,"向北上坡是１号道路，过河是训练家学校。顺着南边的椰树下坡，去研究所。")
    p.notice(67,26,"院子里晒着刚洗好的衣服。家门口的信箱上还留着搬家用的贴纸。")
    p.notice(29,33,"训练家学校　先在校门内的操场集合。往西去好奥乐市。")
    p.notice(77,62,"木桥通往美乐美乐海。十克拉山丘在东北的岩壁下。")
    p.notice(82,52,"西南方向是库库伊博士的研究所。涨潮时，请从北面的石阶绕行。")
    p.notice(74,30,"围栏外是草丛。要去海边的研究所，回到西边的岔路往南走。")
    p.visitor(21,37,"送孩子的家长","aroma_lady","不用钻草丛。顺着路灯一直走，就能到学校门口。","right")
    p.visitor(56,54,"研究所助手","scientist","木桥底下能看见鱼群。我正把今天的水温记下来。","right")
    p.visitor(89,15,"捕虫少年","bug_catcher","清早草叶上都是露珠。到中午就该往树荫底下找了。","down")



def civic_hall(im,c,b):
    w=im.width-1
    d=ImageDraw.Draw(im)
    wall(d,(5,43,w-5,b-2),FACINGS["limestone"],stone=True)
    hip(im,0,15,w,53,SAND,metal=True)
    for u in (12,39,w-56,w-29):
        glass(d,u,60,18,21,bars=6)
        balustrade(d,u-1,78,20)
        glass(d,u,93,18,22,bars=6)
    for u in (7,34,w-34,w-7):sidepost(d,u,55,b-3,COPPER)
    course(d,4,w-4,85,COPPER)
    wall(d,(c-29,27,c+29,b-2),FACINGS["milk"],stone=True)
    gable(im,c,44,38,COPPER,height=42)
    clock(d,c,35,13)
    for u in (c-23,c-7,c+9):glass(d,u,54,14,23,bars=7)
    balustrade(d,c-24,76,48)
    course(d,c-34,c+34,b-39,COPPER)
    for u in (c-26,c-17,c+17,c+26):
        sidepost(d,u,b-35,b-3,SAND)
        d.rectangle((u-2,b-33,u+1,b-9),fill=IVORY)
    lintel(d,c,b-2,PEACOCK,span=12)


def marshal(im,c,b):
    d=ImageDraw.Draw(im)
    roof=ROOFS["blue"]
    wall(d,(3,28,108,b-2),FACINGS["ice"],stone=True)
    hip(im,0,11,111,39,roof,metal=True)
    for u in (7,67):
        for v in (46,70):glass(d,u,v,38,15,bars=5)
    course(d,3,108,62,roof)
    for u in (10,97):
        d.rectangle((u-4,24,u+5,31),fill=WHITE,outline=EDGE)
        d.rounded_rectangle((u-3,16,u+4,25),radius=3,fill=HIBISCUS[2],outline=EDGE)
        d.line((u-1,18,u-1,21),WHITE,width=2)
    wall(d,(c-17,35,c+17,94),FACINGS["milk"],stone=True)
    gable(im,c,42,22,roof,height=26)
    d.polygon([(c-11,36),(c+11,36),(c+10,49),(c,57),(c-10,49)],fill=GOLD,outline=EDGE)
    d.polygon([(c-8,39),(c+8,39),(c+7,48),(c,53),(c-7,48)],fill=roof[1],outline=EDGE)
    d.line((c-5,43,c,48,c+5,43),GOLD,2)
    lintel(d,c,b-2,roof)
    course(d,c-20,c+20,b-34,roof)


def ilima(im,c,b):
    d=ImageDraw.Draw(im)
    color=VIOLET
    wall(d,(5,36,138,b-3),FACINGS["shell"],wood=True)
    hip(im,0,10,143,50,color)
    course(d,2,140,76,HIBISCUS)
    for x in [11,32,94,115]:
        glass(d,x,54,16,17,bars=4)
        glass(d,x,84,16,14,bars=4)
        trough(d,x-1,99,18)
    for u in [6,52,91,137]:sidepost(d,u,51,b-4,VIOLET)
    balustrade(d,7,69,130)
    for u in [27,115]:
        gable(im,u,38,13,color,height=22)
        glass(d,u-6,26,12,10,bars=6)
    gable(im,c,56,30,color,height=40)
    coin(d,c,43,"gem",HIBISCUS)
    glass(d,c-11,58,22,15)
    lintel(d,c,b-2,VIOLET,glassdoor=False)
    hip(im,c-23,70,c+23,81,HIBISCUS)


def carnival(im,c,b):
    d=ImageDraw.Draw(im)
    colors=[LAGOON,SAND,HIBISCUS,VIOLET]
    for x in (19,c,124):
        peak=8 if x==c else 24
        r=39 if x==c else 20
        wall(d,(x-r+3,peak+39,x+r-3,b-3),FACINGS["lavender"])
        for i in range(6):
            a=x-r+i*r//3
            d.polygon(((x,peak+5),(a,peak+48),(a+1+r//3,peak+48)),
                       fill=(SAND[4] if i%2 else colors[(i+x)%4][2]),outline=EDGE)
        pennant(d,x,peak-2,colors[x%4])
        course(d,x-r+1,x+r-1,peak+48,LAGOON)
        for u in range(x-r+4,x+r-2,9):
            d.ellipse((u-2,peak+49,u+2,peak+54),fill=GOLD,outline=EDGE)
        if x!=c:
            glass(d,x-11,b-29,22,16,bars=6)
            balustrade(d,x-13,b-13,25)
    for x in (c-33,c+33):
        sidepost(d,x,61,b-4,LAGOON)
        for y in (70,86):
            d.polygon(((x,y-6),(x-6,y),(x,y+6),(x+6,y)),fill=GOLD,outline=EDGE)
    dome(d,c,79,23,VIOLET)
    coin(d,c,69,"bell",VIOLET)
    lintel(d,c,b-2,VIOLET,span=12)


def atelier(im,c,b):
    d=ImageDraw.Draw(im)
    wall(d,(2,31,109,b-2),FACINGS["milk"],wood=True)
    hip(im,0,8,111,36,PEACOCK,metal=True)
    for u in (7,78):
        glass(d,u,57,27,22,bars=9)
        for j,col in enumerate((LEAF[3],SAND[3],HIBISCUS[3])):
            x=u+3+j*7
            d.rectangle((x,61,x+7,71),IVORY,EDGE)
            d.rectangle((x+1,62,x+6,68),col)
            d.point((x+3,64),WHITE)
        trough(d,u-1,81,29)
    course(d,0,111,43,PEACOCK)
    for u in range(3,110,6):d.rectangle((u,43,u+3,46),fill=IVORY)
    lintel(d,c,b-2,PEACOCK)
    from .island_porches import porthole
    d.rounded_rectangle((c-18,26,c+18,53),4,fill=IVORY,outline=EDGE)
    d.rectangle((c-12,22,c-4,26),fill=GOLD,outline=EDGE)
    d.rectangle((c-16,34,c+16,49),fill=HIBISCUS[2],outline=EDGE)
    porthole(d,c,41,12,PEACOCK)
    d.ellipse((c-5,36,c+5,46),fill=NIGHT)
    d.ellipse((c-3,37,c,40),fill=WHITE)


def island_shop(p,name,x,y,im):
    # Reuse a measured island storefront without scaling its bright trim.
    w,h=im.size
    def place(sheet,c,b):
        sheet.alpha_composite(im,(c-w//2,b-h))
    p.venue(name,x,y,(w-1)//32,(h+15)//16,place)


def shell_square(p,x,y,style="shell"):
    from .bungalows import uri
    frames=[uri(f"fount_{style}_{j}") for j in range(8)]
    p.data["hoenn_art"].setdefault("prop_cycles",{})[frames[0]]=frames
    p.prop(frames[0],(x,y),anchor=[24,48],size=(3,2))
    def tilework(im):
        d=ImageDraw.Draw(im)
        u=x*16+8
        v=y*16
        for r,a,c in ((51,40,"#7e5c55"),(49,38,"#fff5cf"),(45,34,"#bf7555"),(40,29,"#fff2ae")):
            d.ellipse((u-r,v-a,u+r,v+a),outline=c,width=2)
        for i in range(16):
            q=round(u+46*cos(i*tau/16));w=round(v+35*sin(i*tau/16))
            d.polygon(((q,w-3),(q-3,w),(q,w+3),(q+3,w)),fill="#7fbfbc",outline="#64566a")
    p.feature(tilework)



@island("hauoli")
def commercial(p):
    from .island_porches import bureau,rest,department
    p.people((53,37,"up"))
    p.box("bank",(0,0,106,8))
    p.oval("bank",(9,4,38,26),(50,3,96,25))
    p.oval("fern",(0,8,29,58),(71,8,101,51),(39,54,87,67),(49,5,69,27))
    p.oval("meadow",(10,10,36,29),(31,14,91,45),(27,40,56,58),(57,38,86,56))
    p.oval("lawn",(15,12,33,25),(48,10,83,30),(11,27,24,42))
    p.oval("pool",(3,4,12,17),(8,20,17,30),(33,6,40,17),(66,35,74,44))
    p.river("canal",5,(2,16),(9,20),(10,29),(5,40),(7,53),(14,62))
    p.river("canal",4,(73,39),(78,39),(90,37),(103,29))
    p.shape("sand",(0,55),(19,53),(31,57),(59,59),(65,56),(79,59),(88,55),
            (100,52),(106,53),(106,77),(0,77))
    p.shape("sea",(0,58),(18,58),(29,62),(41,61),(49,66),(69,60),(75,63),(96,58),
            (106,55),(106,77),(0,77))
    p.oval("water",(16,57,30,64),(41,63,62,70),(59,60,74,69),(92,56,105,65))
    p.oval("deep",(1,62,23,72),(32,70,63,85),(81,67,110,84))
    p.shape("sea",(84,0),(106,0),(106,38),(99,32),(96,24),(83,14))
    p.oval("water",(79,1,104,13),(92,7,106,26))
    p.oval("pool",(89,3,98,12))
    p.shape("lawn",(82,14),(92,13),(95,24),(93,34),(82,35),(77,28))
    p.box("meadow",(76,32,93,35),(16,42,21,48),(16,10,28,16))
    p.oval("meadow",(11,22,22,39),(8,34,15,52),(81,14,92,21))
    p.oval("lawn",(11,27,20,38),(22,10,32,24),(46,12,59,24),(62,10,73,24))
    p.box("lawn",(24,44,43,56),(30,21,39,31),(72,43,83,54))
    # Broad promenades link the four exits. Smaller garden paths loop
    # back onto them before the next row of buildings.
    p.exit("2",(45,0))
    p.exit("hauoli_beachfront",(106,44))
    p.exit("hauoli_marina",(89,77),kind="teak")
    p.jetty("unova_pass_alola_hauoli",101,23,"up",symbol="path")
    p.lane(3,(45,0),(45,18),(50,23),(50,31),(53,36),(53,40))
    p.lane(3,(106,44),(91,44),(85,45),(82,52),(64,52),(56,47))
    p.lane(3,(89,77),(89,56),(84,53),(82,52))
    p.lane(3,(98,44),(98,37),(92,31),(77,31),(69,34),(62,36),(53,36))
    p.lane(3,(93,31),(99,29),(101,27),(101,23),k="teak")
    p.square("teak",(99,23,103,28))
    p.lane(3,(45,18),(34,18),(31,15),(22,15),(22,21),(18,26),(18,41))
    p.lane(3,(18,31),(29,31),(35,27),(44,27),(50,30))
    p.lane(3,(32,26),(32,34),(37,37),(53,37))
    p.lane(3,(20,35),(19,42),(25,45),(28,52),(41,53),(48,46))
    p.lane(2,(32,33),(32,40),(24,40))
    p.lane(3,(42,31),(42,37),(42,44),(46,44))
    p.lane(3,(50,26),(58,26),(63,23),(74,23),(77,26),(77,31))
    p.lane(3,(59,20),(59,25),(62,32),(62,37),(62,50))
    p.lane(3,(72,23),(72,31))
    p.lane(3,(77,27),(89,27),(89,33))
    p.lane(3,(71,51),(70,46),(64,45),(62,44))
    p.lane(3,(78,48),(78,52))
    p.lane(2,(34,53),(34,58),(54,58),(54,50))
    p.lane(3,(54,47),(54,54))
    p.plaza("promenade",(45,31,61,49))
    p.square("promenade",(31,51,41,54))
    p.lane(2,(18,27),(14,25),(15,18),(22,18),k="trail")
    p.lane(2,(25,15),(29,10),(38,10),(45,11))
    p.lane(2,(49,23),(55,15),(51,10),(45,11),k="trail")
    p.lane(2,(30,53),(19,53),(13,48),(13,35),(18,33))
    p.lane(2,(19,43),(24,40),(24,34),(29,31))
    p.lane(2,(32,16),(32,20),(37,23),(39,27))
    p.lane(2,(75,25),(79,19),(80,15),(74,12),(69,14),(68,23))
    p.lane(3,(82,31),(82,44),(86,45))
    p.lane(2,(74,48),(70,51),(70,55),(81,57),(87,55))
    p.lane(2,(46,58),(46,49))
    p.lane(2,(85,53),(94,53),(101,51),(102,44))
    p.lane(2,(63,36),(64,29),(72,29))
    p.lane(2,(78,51),(72,51))
    p.lane(2,(54,58),(61,58),(70,55))
    borders(p)
    p.house("center_hauoli",32,26,"center")
    island_shop(p,"hauoli_mall",59,21,department())
    island_shop(p,"tourism_bureau",42,32,bureau())
    island_shop(p,"malasada_shop",72,22,rest("alola_hauoli"))
    p.venue("festival_plaza",88,26,4,7,carnival)
    p.venue("hauoli_city_hall",36,51,5,8,civic_hall)
    p.venue("hauoli_police",78,49,3,6,marshal)
    p.venue("photo_hauoli",16,41,3,6,atelier)
    p.venue("ilima_room",20,14,4,7,ilima)
    p.square("promenade",(13,41,18,43),(18,14,23,16),(30,26,34,28),(57,21,61,24),
              (76,49,81,51),(68,22,75,24),(84,26,92,28))
    p.verge("lawn",(70,26,70,29),(76,28,77,29),(27,37,29,40),(28,46,29,48),
            (48,38,49,42),(57,39,58,42),(45,38,46,41),(51,46,52,47),
            (54,30,57,32),(48,32,50,33),(48,51,50,52),(44,52,44,53),
            (60,50,61,51),(82,46,83,47),(87,50,89,51),(28,31,30,32))
    shell_square(p,53,42)
    p.bed("rose",(48,38,49,42),(57,39,58,42),(45,38,46,41),(54,30,57,32),
          (48,32,50,33),(60,50,61,51),(82,46,83,47),(87,50,89,51),(28,31,30,32))
    p.prop("streetlamp",(51,39),(55,39),(51,44),(55,44))
    parkland(p)
    p.roster((54,35),side=[(25,17),(13,31),(32,20),(29,27),(41,35),(16,44),
           (40,52),(77,51),(56,22),(90,28),(67,23),(74,25)],extra=[(52,27)])
    boulevard(p)



def borders(p):
    p.square("teak",(87,56,91,77),(85,58,93,62))
    p.rail("piling",(87,63),(87,76))
    p.rail("piling",(91,63),(91,76))
    p.rail("piling",(85,58),(85,60))
    p.rail("piling",(93,58),(93,62))
    p.box("teak",(99,22,103,28))
    p.rail("piling",(99,22),(99,27))
    p.rail("piling",(103,22),(103,27))
    p.rail("piling",(100,22),(102,22))
    p.rail("piling",(101,30),(105,30))
    p.object("sea_lantern",(88,60),(90,60),(88,71),(90,71),(100,25),(102,25))
    stairs(p,44,5,46,7)
    crossing(p,82,34,42,True)
    crossing(p,98,32,40,True)
    crossing(p,32,10,41)
    p.square("teak",(97,29,99,31),(100,29,101,29),(85,34,87,39),(84,62,87,64))
    p.square("promenade",(81,42,83,45),(84,31,88,34))
    p.rail("piling",(88,35),(88,39))
    p.rail("piling",(85,40),(87,40))
    p.rail("piling",(83,62),(83,64))
    p.rail("piling",(84,65),(86,65))
    p.square("teak",(84,60,86,63))
    p.rail("hedge",(11,32),(11,39))
    p.rail("fence",(18,19),(21,19))
    p.rail("hedge",(8,44),(8,52))
    p.rail("fence",(26,24),(31,24))
    p.rail("hedge",(37,20),(42,20))
    p.rail("fence",(21,54),(27,54))
    p.rail("piling",(49,60),(58,60))
    p.rail("piling",(93,55),(102,55))
    p.rail("piling",(64,42),(67,42))
    p.rail("piling",(89,35),(92,35))
    p.rail("hedge",(43,49),(43,52))
    p.rail("fence",(63,16),(66,16))
    p.rail("fence",(41,16),(41,20))
    p.rail("fence",(85,20),(92,20))


def boulevard(p):
    p.notice(55,35,"好奥乐市　西侧是宝可梦中心，北面是购物中心。沿南边的海滨步道向东就到港口。")
    p.notice(99,30,"美乐美乐群岛长桥在北边。过桥后可以去合众。南边的桥通市内。")
    p.notice(42,14,"往北上台阶到２号道路。左边的小路通伊利马家。")
    p.notice(80,33,"圆庆广场在东北方向。顺着木桥往南过河，就能看到警察局的蓝屋顶。")
    p.notice(86,55,"南边去港口。沿海边的步道往东回海滩区。")
    p.notice(22,44,"西街　相机标志下是摄影俱乐部。东南方的大钟楼是市政府。")
    p.notice(69,24,"购物中心门前有卖树果的小摊。东边红白色雨篷下，能买到刚出锅的马拉萨达。")
    p.prop("canvas",(54,26),(65,27))
    p.visitor(67,28,"卖水果的阿姨","woman","刚从果园送来的，买几个带在路上吧。","down")
    p.visitor(19,46,"街拍爱好者","beauty","顺着这条街走，镜头里刚好能装下市政府的钟。","right")
    p.visitor(88,61,"码头工人","sailor","从半岛南边上船。别走错，北边那座长桥通往合众。","down")
    p.visitor(52,28,"挑贝壳的孩子","schoolkid","妈妈说挑一个和屋顶同色的贝壳。我选了蓝的！","up")
    p.visitor(32,52,"报时员","gentleman","钟一响，港口就要放下跳板了。沿海边的路一直往东吧。","right")
    p.visitor(80,27,"派传单的女孩","lass","帐篷尖尖的那座是圆庆广场。往东再过两座桥就是海滩。","right")
    p.visitor(42,43,"带孩子的妈妈","woman","小家伙在商场前的贝壳摊挑得好慢呀。我在喷泉边等他。","right")
    p.visitor(37,11,"观鱼人","man","我在桥上等了好一会儿，池里的鱼才探出头。","up")



def parkland(p):
    # Separate the busy paths with small islands instead of filling a
    # whole avenue with the same paver. No post in the middle of a lane.
    p.verge("lawn",(49,39,49,42),(57,38,59,42),(47,32,48,35),(52,31,55,32),
          (46,45,47,45),(59,45,61,47),(63,46,65,47),(51,49,52,50),
          (14,32,17,33),(27,25,28,29),(27,38,30,39),(38,33,39,35),
          (31,15,33,16),(61,25,62,26),(74,27,76,29),(90,47,93,50),
          (78,55,83,55),(46,21,47,22),(48,25,49,26),(67,28,70,28))
    p.square("promenade",(52,25,56,28),(63,26,68,29))
    # Stone quay around the sand. The front steps of city hall continue
    # into the square, then the paving changes once, at the harbour.
    p.square("quay",(33,57,61,59))
    p.lane(3,(61,58),(70,55),(85,55),k="quay")
    p.square("quay",(87,54,91,55))
    p.square("promenade",(22,16,31,17),(28,13,30,16),(30,51,40,54))
    p.verge("meadow",(14,24,16,26),(22,32,23,33),(43,26,45,28),(57,24,57,25),
            (79,53,81,53),(88,30,90,31),(62,33,65,34),(74,30,79,31),
            (80,47,80,48),(79,42,80,43),(35,45,37,46),(47,46,48,46),(49,49,52,51),
            (47,54,49,55),(23,51,25,51),(34,28,36,29),(30,34,31,36))
    p.bed("mix",(22,32,23,33),(43,26,45,28),(35,45,37,46),(88,30,90,31),(62,33,65,34),
            (74,30,79,31),(80,47,80,48),(47,54,49,55),(23,51,25,51),(34,28,36,29),(30,34,31,36))
    p.verge("meadow",(74,53,79,53),(70,53,72,53),(81,53,83,53),(63,54,65,54),
            (56,44,58,45),(63,30,65,31),(61,27,62,28),(87,42,93,42))
    p.bed("rose",(74,53,79,53),(70,53,72,53),(81,53,83,53),(63,54,65,54),
            (56,44,58,45),(63,30,65,31),(61,27,62,28),(87,42,93,42))
    p.rail("piling",(70,57),(79,57))
    p.rail("piling",(87,41),(94,41))
    p.rail("fence",(76,33),(79,33))
    p.prop("palm",(85,43),(94,43),(69,54))
    p.rail("hedge",(36,39),(39,39))
    p.rail("hedge",(20,49),(24,49))
    p.grove("tree",(0,2,5,26),(0,20,6,49),(12,1,16,20),(14,6,28,11),
            (27,7,31,10),(0,44,8,52),(71,1,82,11),(47,4,56,11),(26,35,31,38),
            (51,11,56,16),(26,18,31,26),(49,51,52,56),(85,13,94,18),(88,46,97,54))
    p.prop("tree",(16,18),(26,14),(22,28),(13,24),(22,46),(38,18),(32,21),
           (37,35),(42,40),(57,56),(89,48),(96,51),(65,14),(52,13),(49,10),
           (68,15),(81,21),(75,34),(58,33))
    p.prop("berry",(20,19),(25,28),(33,33),(38,35),(40,20),(63,16),
           (67,31),(76,27),(48,31),(65,47),(95,46),(39,55))
    p.palms((10,36),(14,46),(20,50),(26,50),(32,56),(46,54),(53,53),(61,55),
          (75,55),(83,53),(85,48),(102,52),(99,42),(30,35),(23,34),
          (25,11),(34,14),(43,24),(46,33),(55,28),(64,22),
          (74,32),(81,28),(92,22),(71,47),(39,45))
    p.field("green",(20,21,28,29),(36,12,41,19),(26,32,31,39),
           (51,50,58,56),(65,44,72,49),(64,15,69,19),(90,43,95,50))
    p.bed("rose",(24,13,28,17),(43,39,47,43),(40,34,41,35),(49,50,53,56),
          (70,26,73,29),(59,48,62,50),(32,39,38,41),(75,26,80,30),
          (63,15,66,18),(27,24,30,28),(30,54,33,56),(37,54,40,55))
    p.bed("mix",(15,31,17,34),(26,44,30,46),(34,34,39,35),(48,47,51,50),
          (66,52,70,54),(29,16,33,21),(13,21,17,25),(74,13,77,18),(48,22,54,26))
    p.bed("iris",(12,41,15,45),(21,41,24,44),(85,47,91,50),(62,36,66,43),
          (78,43,83,47),(90,33,94,36),(67,23,69,29),(25,31,29,36),(36,21,40,26))
    p.prop("streetlamp",(43,13),(47,13),(27,17),(15,34),(21,40),(29,29),(35,28),
          (30,52),(42,52),(40,31),(55,23),(66,24),(75,23),(83,28),
          (92,29),(80,40),(80,52),(59,50),(95,46),(93,53))
    p.prop("bench",(26,19),(19,30),(14,48),(39,18),(49,24),(51,32),
            (64,41),(68,47),(47,55),(51,60),(69,53),(95,48))
    p.prop("lilies",(7,14),(12,24),(7,39),(34,14),(70,41),(76,39),(89,37),solid=False)
    p.prop("boat",(28,67),(49,67),(78,62),(96,13))
    p.prop("crate",(92,60),(84,62),(93,58),(100,28))
