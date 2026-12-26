"""Railways at the edge of town.

The tracks belong on their own formation. They go behind the buildings
and under the brick walk in the industrial town, never over a pedestrian.
"""
from PIL import Image,ImageDraw
from .boroughs import (GOLD,WHITE,IVORY,EDGE,NIGHT,PEACOCK,SCARLET,
                        ROOFS,hip,powder,sidepost)
from .market_street import clock

RAIL="res://assets/street_layers/railway/"
# track start x,y, end x,y, direction of entry, waiting room door
LINES={
    "galar_wedgehurst":(15,0,15,8,"south",15,11),
    "galar_meetup":(0,12,14,12,"east",14,14),
    "galar_motostoke":(30,22,38,22,"west",30,24),
    "galar_hammerlocke":(36,10,42,10,"west",36,12),
    "galar_wyndon":(33,17,38,17,"west",33,19),
    "crown_slippery":(0,3,10,3,"east",10,6),
}


def paint_track(image,l,t,r,b):
    length=(max(r-l,b-t)+1)*16
    sheet=Image.new("RGB",(length,24),"#776663")
    d=ImageDraw.Draw(sheet)
    for i,c in [(0,"#584a4a"),(1,"#928578"),(3,"#635254"),(21,"#8a7467"),(22,"#493c47")]:
        d.line((0,i,length-1,i),fill=c)
    for x in range(1,length,4):
        d.point((x,2+(x*7//5)%19),fill="#b6a790")
    for u in range(2,length,8):
        d.rectangle((u,4,u+4,19),fill="#976d49",outline="#4a3d44")
        d.line((u+1,5,u+1,18),fill="#cd9364")
    for v in (6,15):
        d.rectangle((0,v,length-1,v+3),fill="#474050")
        d.line((0,v+1,length-1,v+1),fill="#d0dcdf")
        d.line((0,v+2,length-1,v+2),fill="#81828b")
        for u in range(4,length,8):d.point((u,v+1),fill="#686073")
    if t==b:image.paste(sheet,(l*16,t*16-4))
    else:image.paste(sheet.transpose(Image.Transpose.ROTATE_90),(l*16-4,t*16))


def ironwork(d,l,t,r):
    d.rectangle((l,t,r,t+7),fill="#696173",outline=EDGE)
    d.line((l,t+1,r,t+1),fill="#c2bdad")
    for x in range(l+2,r-1,7):
        d.line((x,t+3,x+1,t+4),fill="#c2bdad")


def express_bridge(pic):
    # Cross from the north road to the station forecourt at street level.
    x=33*16
    y=21*16
    d=ImageDraw.Draw(pic)
    for i in range(12):
        d.line((x,y+i*4,x+47,y+i*4),fill="#6e5249")
        d.line((x,y+1+i*4,x+47,y+1+i*4),fill="#e9ac77",width=3)
        d.line((x,y+3+i*4,x+47,y+3+i*4),fill="#c08560")
    for u in (x,x+44):
        d.rectangle((u,y,u+3,y+47),fill="#546074",outline=EDGE)
        d.line((u+1,y,u+1,y+47),fill="#bbbfae")
        for v in (y,y+40):
            d.rectangle((u,v,u+3,v+7),fill=EDGE)
            for j in (0,4):d.line((u,v+j,u+3,v+j+2),fill=GOLD,width=2)


def shelter():
    """An open platform at the snow line. The conductor stands in
    front of the ticket grille, so there is no false door to walk into.
    """
    roof=ROOFS["slate"]
    p=Image.new("RGBA",(80,65))
    d=ImageDraw.Draw(p)
    hip(p,0,7,79,29,roof,True)
    d.rectangle((3,33,76,63),fill=roof[0],outline=EDGE)
    for j in range(8,72,8):
        d.rectangle((j,36,j+7,51),fill="#a86950",outline="#754d4d")
        d.line((j+1,37,j+1,50),fill="#d98b61")
    d.rectangle((0,60,79,64),fill="#a9bacc",outline=EDGE)
    d.line((1,61,78,61),fill=WHITE)
    for j in (4,38,75):sidepost(d,j,32,61,roof)
    d.rectangle((9,37,33,51),fill="#e9c087",outline=EDGE)
    for j in range(12,33,4):d.line((j,38,j,50),fill=EDGE)
    d.line((8,51,34,51),fill=IVORY,width=2)
    d.rectangle((11,54,31,58),fill=roof[1],outline=NIGHT)
    for u in (47,57):
        d.rectangle((u,36,u+10,50),fill=IVORY,outline=EDGE)
        for v in range(41,48,3):d.line((u+2,v,u+8,v),fill="#a47d65")
    d.rectangle((44,53,70,57),fill="#ce8a59",outline=EDGE)
    for u in (46,66):d.line((u,57,u,60),fill=EDGE,width=2)
    powder(d,12,68,8)
    powder(d,0,79,29)
    clock(d,40,20,10)
    return p


def alignment(p):
    if p.id not in LINES:return
    from .plan import cells
    l,t,r,b,d,u,v=LINES[p.id]
    horizontal=t==b
    segments=[(l,t,r,b)]
    # A clear approach to the throat. Platform edging is a visible boundary.
    if p.id=="galar_wedgehurst":
        p.box("quay",(14,0,16,7))
        p.rail("iron",(14,0),(14,7))
        p.rail("iron",(16,0),(16,7))
        p.bed("iris",(12,3,13,6),(17,3,17,6))
    if p.id=="galar_meetup":
        segments.append((0,10,14,10))
        p.rail("iron",(0,9),(11,9))
        p.rail("iron",(0,13),(11,13))
        p.box("quay",(0,9,12,13))
        p.square("pavers",(6,14,11,18))
        p.hard.update(cells(0,11,12,11))
        p.cover.update(cells(0,11,12,11))
    if p.id=="galar_hammerlocke":
        p.box("quay",(39,9,42,11))
        p.rail("iron",(39,9),(42,9))
        p.rail("iron",(39,11),(42,11))
    if p.id=="galar_wyndon":
        p.box("quay",(36,16,38,18))
        p.rail("iron",(36,16),(38,16))
        p.rail("iron",(36,18),(38,18))
    if p.id=="crown_slippery":
        p.rail("frost",(0,4),(7,4))
        p.box("quay",(0,3,11,4))
        key=RAIL+"crown_halt.png"
        p.sheets[key]=shelter()
        p.props.append([key,10,6,[40,65]])
        p.cover.update(cells(8,3,12,6))
        p.hard.update(cells(8,4,12,6))
        p.shadows.append((8,3,12,6))
    underpass=p.id=="galar_motostoke"
    for box in segments:
        track=cells(*box)
        if underpass:track-=cells(33,22,35,22)
        p.hard.update(track)
        p.cover.update(track)
        for i,j in track:p.road[j,i]=""
    def formation(image):
        for row in segments:paint_track(image,*row)
        pen=ImageDraw.Draw(image)
        if p.id=="galar_meetup":
            ironwork(pen,0,11*16+4,12*16-1)
        if underpass:express_bridge(image)
    p.feature(formation)
    key=RAIL+("coach.png" if horizontal else "branch.png")
    p.sheets[key]=coach() if horizontal else local()
    p.data["hoenn_art"]["rail_service"]={
        "line":[l,t,r,b],"inbound":d,"clock":[u*16+8,(v+1)*16-(45 if p.id=="crown_slippery" else 57)],
        "service":key,"underpass":[33*16,36*16] if underpass else []}


def coach():
    p=Image.new("RGBA",(154,30))
    d=ImageDraw.Draw(p)
    for start in (0,78):
        a,b=start+1,start+74
        d.rectangle((a+5,23,b-5,27),fill=NIGHT)
        for u in (a+10,a+17,b-18,b-11):
            d.ellipse((u-3,23,u+3,29),fill="#627186",outline=NIGHT)
            d.ellipse((u-1,25,u+1,27),fill="#bccbc9")
        d.rounded_rectangle((a+1,5,b-1,25),radius=5,fill="#e46949",outline=NIGHT)
        d.rounded_rectangle((a+4,2,b-4,10),radius=4,fill="#668797",outline=EDGE)
        d.line((a+6,3,b-6,3),fill="#cee4db")
        d.line((a+4,7,b-4,7),fill="#34556b")
        d.rectangle((a+12,0,a+28,3),fill="#a7baba",outline=EDGE)
        for u in range(a+14,a+28,3):d.line((u,1,u,2),fill=EDGE)
        d.rectangle((a+2,9,b-2,20),fill="#f1deaf")
        d.rectangle((a+3,18,b-3,20),fill=PEACOCK[1])
        for u in range(a+23,b-20,8):
            d.rectangle((u,10,u+6,17),fill="#88b8bc",outline=EDGE)
            d.line((u+1,11,u+5,11),fill=IVORY)
            d.line((u+1,15,u+4,12),fill="#b7dace")
        for u in (a+12,b-19):
            d.rectangle((u-1,8,u+8,24),fill=SCARLET[2],outline=SCARLET[0])
            d.rectangle((u+1,10,u+6,17),fill="#72a9b8",outline=EDGE)
            d.line((u+1,19,u+6,19),fill=GOLD)
            d.line((u+1,23,u+6,23),fill=SCARLET[0])
        for u in (a+3,b-9):
            d.rectangle((u,9,u+6,16),fill="#3d6377",outline=NIGHT)
            d.line((u+1,11,u+5,11),fill="#83bcc4")
            d.line((u+1,13,u+4,10),fill="#7aa6b6")
        for u in (a+4,b-6):
            d.rectangle((u,19,u+2,21),fill="#ffde77")
            d.point((u+1,20),fill=WHITE)
    d.rectangle((74,10,79,21),fill=NIGHT)
    for v in range(12,21,3):d.line((75,v,78,v),fill="#6e7d83")
    return p


def local():
    p=Image.new("RGBA",(24,152))
    d=ImageDraw.Draw(p)
    for a in (0,76):
        d.rounded_rectangle((0,a+1,23,a+74),radius=6,fill=SCARLET[2],outline=NIGHT)
        d.rounded_rectangle((2,a+4,21,a+66),radius=5,fill="#7799a3",outline=EDGE)
        d.line((4,a+7,4,a+62),fill="#c4dfda",width=2)
        d.line((19,a+7,19,a+63),fill=PEACOCK[1],width=2)
        d.rounded_rectangle((3,a+58,20,a+69),radius=3,fill="#ffdfaa",outline=EDGE)
        d.rectangle((5,a+59,18,a+66),fill="#4c7489",outline=PEACOCK[0])
        for u in (6,13):
            d.line((u,a+64,u+3,a+60),fill="#8acfd2")
            d.line((u+4,a+59,u+4,a+66),fill=PEACOCK[0])
        d.line((4,a+68,19,a+68),fill=PEACOCK[2])
        for u in (5,16):d.rectangle((u,a+70,u+2,a+71),fill="#fff2ab")
        for v in (13,36):
            d.rounded_rectangle((6,a+v,17,a+v+13),radius=2,fill="#c1d3c9",outline=EDGE)
            for j in range(2,12,2):d.line((8,a+v+j,15,a+v+j),fill="#53667a")
        for v in (9,19,52):
            d.line((7,a+v,16,a+v),fill="#cddeca")
    d.rectangle((6,73,17,79),fill=NIGHT)
    return p
