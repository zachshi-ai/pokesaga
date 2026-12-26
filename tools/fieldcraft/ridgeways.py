"""Mountain footbridges. Deck footprints and spans between the actual piers
are two separate things. Keep the layer through the entire crossing and
reveal only the currently used opening. A bridge can span land AND water.
"""
from PIL import Image,ImageDraw
from .tiles import surface,speckle
from .passes import suspended,truss

# left, top, right, bottom of the planks (inclusive)
BOARDS={
    "205":[(14,37,16,45)],
    "207":[(32,17,33,24)],
    "208":[(22,10,23,17),(11,19,20,20),(25,19,34,20)],
    "211":[(16,12,19,13),(11,20,24,21)],
    "route_210_north":[(44,9,52,10),(41,11,42,27),(15,18,29,19)],
    "215":[(26,6,36,7),(37,7,39,21),(15,11,17,18),(48,16,49,20)],
    "216":[(46,12,47,27),(62,13,63,26),(74,14,75,25)],
    "225":[(15,52,16,66),(22,52,23,57),(18,69,25,70),
           (9,72,10,76),(27,72,28,76),(18,79,25,80)]}
# Left/right columns, first/last rows and whether the lower trail runs E-W.
PASSAGES={
    "205":[(14,16,40,44,True)],
    "207":[(32,33,20,23,True)],
    "208":[(22,23,14,15,True),(14,17,19,20,False),(28,31,19,20,False)],
    "211":[(17,18,12,13,False),(15,16,20,21,False),(18,19,20,21,False)],
    "route_210_north":[(46,50,9,10,False),(41,42,17,19,True),(41,42,22,23,True),
                       (21,21,18,19,False),(25,27,18,19,False)],
    "215":[(28,34,6,7,False),(37,39,14,17,True),(15,17,14,17,True),(48,49,18,19,True)],
    "216":[(46,47,17,21,True),(62,63,17,21,True),(74,75,17,21,True)],
    "225":[(15,16,62,63,True),(22,23,54,55,True),(20,23,69,70,False),
           (9,10,74,75,True),(27,28,74,75,True),(20,23,79,80,False)]}


def landing(key,doc):
    # The river is now below both decks. A single low slip connects
    # the western bank to the stream, not the middle of either bridge.
    if key=="sinnoh_211":
        for y in (15,16,17):doc["physics"]["collision"][y][16]=0


def prepare(p):
    name=p.data["id"][7:]
    if name not in PASSAGES:return
    for l,t,r,b in BOARDS[name]:
        assert p.dry[t:b+1,l:r+1].all(),(name,l,t)
        assert not p.step[t:b+1,l:r+1].any(),(name,l,t)
    for l,r,t,b,v in PASSAGES[name]:
        assert not any((x,y) in p.guests for y in range(t,b+1) for x in range(l,r+1))
        assert any(i<=l<=r<=a and j<=t<=b<=c for i,j,a,c in BOARDS[name])
    suspended(p,PASSAGES[name])
    spans=p.art["overpass"]
    wet=[]
    for l,r,t,b,v in PASSAGES[name]:
        for y in range(t,b+1):
            for x in range(l,r+1):
                near,far=(p.wet[y,l-1],p.wet[y,r+1]) if v else (p.wet[t-1,x],p.wet[b+1,x])
                assert near==far,(name,x,y,"half channel")
                if near:wet.append([x,y])
    if wet:spans["channel_cells"]=wet
    spans["planks"]=BOARDS[name]
    # Outside an opening the player can only enter at a planked end.
    # The terrain beside a deck may be lower even when it is dry.
    grade=p.data["physics"]["elevation"]
    rail=[[0]*p.w for _ in range(p.h)]
    for l,t,r,b in BOARDS[name]:
        if b-t>r-l:
            for y in range(t,b+1):
                if grade[y][l]!=15:rail[y][l]|=4
                if grade[y][r]!=15:rail[y][r]|=8
        else:
            for x in range(l,r+1):
                if grade[t][x]!=15:rail[t][x]|=2
                if grade[b][x]!=15:rail[b][x]|=1
    # Junction of two perpendicular spans, wide enough for a turn.
    if name=="215":rail[7][37]&=~4
    p.data["physics"]["dirblock"]=rail
    if name=="211":
        p.square("dirt",(15,13,15,20),(15,15,16,17),(15,21,16,22))
        p.lane(2,(15,13),(23,13),(23,10),(27,10),(27,13),(25,13),(25,20))
        p.square("dirt",(22,12,25,13),(25,13,25,20),(25,20,27,21))
    if name=="route_210_north":
        p.lane(2,(11,18),(30,18),(30,22),(36,22),(36,28),(21,28))
        p.lane(1,(21,9),(21,28))
        p.lane(2,(30,22),(42,22),(42,10))
        p.lane(2,(36,23),(36,29),(39,29),(39,28),(41,28),(41,9),(30,9))
    if name=="216":
        p.square("snowpath",(43,10,47,11),(47,27,55,27),(60,11,64,12),(74,12,76,13))
        p.lane(2,(62,25),(62,26),(58,26),(53,27))
        p.lane(2,(74,25),(81,25),(81,21))
    if name=="215":
        p.lane(2,(7,22),(13,22),(16,22),(16,11),(12,11),(12,16),(28,16),(28,23),(38,23))
        p.lane(2,(38,6),(25,6),(25,3),(28,3),(28,9),(30,9),(30,11),(32,11),
               (32,14),(40,14),(40,13),(48,13),(48,8))
        p.lane(2,(30,15),(30,23),(40,23),(43,20),(44,13),(44,8))
        p.lane(2,(26,6),(38,6),(38,22))
        p.lane(2,(21,16),(33,16),(42,16),(43,18),(52,18),(53,23))
    if name=="225":
        p.lane(2,(22,83),(22,74),(10,74),(6,75),(6,61),(9,61),(9,67),(11,69))
        p.lane(2,(10,62),(10,63),(18,63),(18,59),(22,59),(22,51),(15,51),(15,69),(27,69),(27,79),(16,79),(16,83))
        p.lane(2,(9,68),(9,80),(6,80),(6,83),(8,83))
        p.lane(2,(22,74),(28,75),(29,75))
    p.depth.append(lambda im:draw(p,im,name,spans))


def arch(p,spans,snow):
    ox,oy,w,h=spans["deck"]
    under=Image.new("RGBA",(w,h))
    for l,r,t,b,v in spans["arches"]:
        for y in range(t,b+1):
            for x in range(l,r+1):
                k="water" if [x,y] in spans.get("channel_cells",[]) else (
                    "snowpath" if snow else "trail" if p.base=="lawn" else "dirt")
                under.paste(surface(k,speckle(x,y,72)%8),(x*16-ox,y*16-oy))
        d=ImageDraw.Draw(under)
        x,t0=l*16-ox,t*16-oy
        u,b0=(r+1)*16-ox-1,(b+1)*16-oy-1
        def xy(i,j):return (i,j) if v else (j,i)
        if not v:x,t0,u,b0=t0,x,b0,u
        for i in (x+4,u-5):
            d.line([xy(i,t0),xy(i,b0)],fill=(53,47,63,174),width=2)
            d.line([xy(i+1,t0),xy(i+1,b0)],fill=(67,49,66,207))
        for j in (t0,b0):
            d.rectangle([xy(x,j-4),xy(u,j+4)],fill="#704047",outline="#32273d")
            d.line([xy(x+1,j-3),xy(u-1,j-3)],fill="#e2a758",width=2)
            d.line([xy(x+1,j),xy(u-1,j)],fill="#ac6143")
            for i in range(x+4,u,8):
                d.line([xy(i,j-2),xy(i,j+2)],fill="#352942",width=3)
                d.point(xy(i,j-1),fill="#fadf95")
    p.gallery_floor=under


def draw(p,im,name,spans):
    snow=name=="216"
    arch(p,spans,snow)
    d=ImageDraw.Draw(im)
    if name=="211":
        for i in range(6):
            y=15*16+i*8
            d.rectangle((16*16,y,17*16-1,y+7),fill="#cfa574",outline="#805944")
            d.line((16*16+1,y+1,17*16-2,y+1),fill="#f8dda0")
            for x in (16*16+2,17*16-3):d.point((x,y+4),fill="#5a4946")
    for l,t,r,b in BOARDS[name]:
        truss(im,l,t,r,b)
        horizontal=(r-l)>(b-t)
        u,v=l*16,t*16
        s,e=(r+1)*16-1,(b+1)*16-1
        # White bollard caps, red guard paint or snow-dusted ropes help
        # to distinguish the ends from the shadow under a span.
        for x in (u+2,s-3):
            for y in (v+2,e-3):
                d.rounded_rectangle((x-2,y-3,x+3,y+2),1,fill="#88503c",outline="#452f3c")
                d.rectangle((x-1,y-2,x+2,y),fill="#effaff" if snow else "#fadb91")
        if snow:
            for x in (u,s-4):
                for y in range(v+6,e-6,8):
                    if speckle(x,y//8,33)%4:
                        d.line((x+1,y,x+1,y+6),fill="#c2def3",width=3)
                        d.line((x+1,y,x+1,y+4),fill="#ffffff")
        if horizontal:
            for x in range(u+11,s-6,32):d.line((x,e-3,x+6,e-3),fill="#ffe7b1")
