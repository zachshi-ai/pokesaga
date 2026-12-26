"""Paired galleries, waterfalls and the narrow cut east of the league."""
import numpy as np
from PIL import Image,ImageDraw

from .native import street,coords
from .tiles import speckle
from .karst import chamber,daylight,steps,vein,lip,tooth,shingle,BEDROCK
from .vaults import side_arch,lintel,WALLS
from .caverns import tracks,exclude_void,drops,axle
from .summits import escarpment,crags

# Each opening describes only the part where two paths coincide.
# A north/south span carries an east/west passage underneath.
ARCHES=((14,16,69,70,True),(24,25,62,63,False),(28,29,62,63,False),
       (28,29,53,54,True),(33,34,53,54,True),(33,34,57,58,True),
       (12,13,47,48,False),(16,17,47,48,False),
       (9,10,30,31,False),(13,14,30,31,False),
       (29,30,32,33,False),(37,39,23,25,True),(37,39,28,28,True))
# Whole lengths include the anchor posts above the solid walls.
SPANS=((14,65,16,74),(20,62,30,63),(28,50,29,55),(33,48,34,59),
       (10,47,21,48),(7,30,18,31),(27,32,32,33),(37,14,39,30))


def suspended(p,openings):
    layer=np.zeros(p.dry.shape,np.int8)
    for l,r,t,b,side in openings:
        assert p.dry[t:b+1,l:r+1].all()
        for part,level in [
                (layer[t:b+1,l-1],2 if side else 4),(layer[t:b+1,r+1],2 if side else 4),
                (layer[t-1,l:r+1],4 if side else 2),(layer[b+1,l:r+1],4 if side else 2),
                (layer[t:b+1,l:r+1],15)]:
            assert ((part==0)|(part==level)).all()
            part[:]=level
    p.data["physics"]["elevation"]=layer.tolist()
    x=min(q[0] for q in openings)-1
    y=min(q[2] for q in openings)-1
    w=max(q[1] for q in openings)-x+2
    h=max(q[3] for q in openings)-y+2
    p.art["overpass"]={"lower":2,"upper":4,"deck":[i*16 for i in (x,y,w,h)],
        "underlay":"res://assets/street_layers/"+p.id+"-vault.png",
        "arches":openings,"stacked_actors":True,"galleries":True}


def truss(pic,l,t,r,b):
    x=l*16;y=t*16
    w=(r-l+1)*16;h=(b-t+1)*16
    sideways=h>w
    if sideways:w,h=h,w
    timber=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(timber)
    ink="#34263c"
    wood="#804443"
    for u in range(0,w,8):
        seed=speckle(l,t,u)
        d.rectangle((u,0,u+7,h-1),fill=("#c67847","#df9852","#cf8852","#d48b4b")[seed%4])
        d.line((u,0,u,h),fill=wood)
        d.line((u+1,0,u+1,h),fill="#f1b870")
        offset=seed%11
        d.line((u+4,7+offset,u+4,13+offset),fill="#b77246")
        for v in (7,h-8):
            d.point((u+4,v+1),fill="#ffdc9f")
            d.point((u+4,v),fill=wood)
    for v in (0,h-5):
        d.rectangle((0,v,w-1,v+4),fill=wood,outline=ink)
        d.line((0,v+1,w-1,v+1),fill="#df9d63")
        for u in [4,*range(31,w-15,32),w-5]:
            d.rectangle((u-3,v-1,u+3,v+5),fill=wood,outline=ink)
            d.rectangle((u-2,v,u+2,v+2),fill="#ecc584")
            d.line((u-2,v,u+2,v),fill="#ffedbb")
            d.point((u,v+1),fill="#b57046")
    if sideways:timber=timber.transpose(Image.Transpose.ROTATE_270)
    pic.paste(timber,(x,y))


def trestles(pic,p,spans,theme):
    # This layer is exposed only between the two stone piers of the
    # player's current passage. A moving player never pops onto the deck.
    over=p.art["overpass"]
    ox,oy,w,h=over["deck"]
    under=Image.new("RGBA",(w,h))
    for l,r,t,b,side in over["arches"]:
        x=l*16-ox;y=t*16-oy
        end=(r+1)*16-ox-1;bot=(b+1)*16-oy-1
        for j in range(t,b+1):
            for i in range(l,r+1):
                under.paste(shingle(theme,speckle(i,j,183)%40,True),(16*i-ox,16*j-oy))
        d=ImageDraw.Draw(under)
        def pt(u,v):return (u,v) if side else (v,u)
        if not side:x,y,end,bot=y,x,bot,end
        for v in (y,bot):
            d.rectangle([pt(x,v-4),pt(end,v+4)],fill="#573943",outline="#2a2033")
            d.line([pt(x+1,v-2),pt(end-1,v-2)],fill="#d78f57",width=2)
            for u in range(x+6,end,15):
                d.line([pt(u,v-3),pt(u,v+3)],fill="#251c2c",width=3)
                d.point(pt(u,v-2),fill="#ebc181")
    p.gallery_floor=under
    for span in spans:truss(pic,*span)


def pass_layout(key,doc):
    doc["spawn"]=[15,77]
    exclude_void(doc,single=True)
    for x,y in ((36,41),(20,32)):
        doc["physics"]["collision"][y][x]=1
        doc["physics"]["grass"][y][x]=0
    # The east path narrows to one cell on both sides of the span.
    # Keep a clear two-cell approach to the opening on each bank.
    for y in (59,60,61,64,65):
        doc["physics"]["collision"][y][29]=0
        doc["physics"]["grass"][y][29]=1


@street("sinnoh","victory","cave","cave",survey=pass_layout)
def passes(p):
    tracks(p)
    suspended(p,ARCHES)
    chamber(p,"shale",{},flights=[(25,26,26,26),(12,54,13,55),(32,64,33,64)])
    def galleries(pic):
        d=ImageDraw.Draw(pic)
        crags(p,pic,"shale")
        drops(d,p)
        escarpment(d,p,"shale")
        for x,y in ((10,26),(20,32),(36,41)):
            tooth(pic,p,"shale",x,y,x*y)
        # The lower stairs are reached from the east, even where the
        # edge of a different gallery is just visible above.
        for a in p.warps:
            x,y=a["at"]
            if a["trigger"]=="down":daylight(d,x,y)
            elif x==34:
                if y==5:side_arch(d,x,y,"left","olive",True)
            else:side_arch(d,x,y,a["trigger"],"royal",x in (4,7,45))
        trestles(pic,p,SPANS,"shale")
    p.depth.append(galleries)
    for route in (
        [(15,78),(18,64),(30,63),(33,60),(34,49),(36,48)],
        [(40,68),(15,69),(7,62),(24,60)],
        [(36,53),(30,53),(25,54),(12,56),(12,43),(10,27),(4,37)],
        [(28,45),(29,57),(29,66),(37,66),(37,57),(30,57)],
        [(7,47),(22,48)],[(22,53),(17,53),(17,42),(42,41)],
        [(44,48),(43,48)],[(41,24),(26,23),(13,37),(22,38),(38,37)],
        [(40,28),(34,28),(34,33),(26,33)],[(44,35),(44,32),(33,28)],
        [(22,33),(21,30),(4,30),(4,25)],[(38,32),(38,13),(34,5)]):
        p.linking(route)



# A short hop enters the nearest landing, a run-up clears the saddle.
# The two western pitches and the last eastern one are cul-de-sacs.
PITCHES=((16,14,0,-1),(13,10,-1,0),(15,21,-1,0),
         (35,32,0,-1),(35,26,0,-1),(46,18,0,-1))


def graded(key,doc):
    doc["spawn"]=[19,16]
    exclude_void(doc,exclude=[(0,0)])
    ph=doc["physics"]
    doc["platinum_gears"]=True
    doc["platinum_ramps"]=[]
    def cell(x,y,wall=True,ledge=0):
        ph["collision"][y][x]=int(wall)
        ph["grass"][y][x]=0
        ph["ledge"][y][x]=ledge
    # The west side of the first ramp links the summit to the rubble
    # shelf. A missed jump drops into the lower clearing. The player can
    # return on foot even with a boulder left against the northern wall.
    cell(5,17,True,4)
    cell(15,17,True,4)
    cell(11,11,False)
    cell(10,11,True,8)
    cell(12,11,True,4)
    for x,y,dx,dy in PITCHES:
        doc["platinum_ramps"].append([x,y,x+2*dx,y+2*dy,x+4*dx,y+4*dy])
        cell(x+dx,y+dy,True,2 if dy<0 else 4)
    cell(11,23)
    for x,y,u,v,a,b in doc["platinum_ramps"]:
        assert not any(ph["collision"][j][i] for i,j in ((x,y),(u,v),(a,b))),(x,y,u,v,a,b)


def passage(pic,p,theme,doors="ore"):
    crags(p,pic,theme)
    d=ImageDraw.Draw(pic)
    for obj in p.objects:
        x,y=obj["at"]
        if p.fixed[y,x]:tooth(pic,p,theme,x,y,x*y)
        elif p.dry[y,x]:
            # A few dark chips, flush with a walkable search tile.
            for a,b in ((4,6),(9,9),(11,5)):
                d.line((16*x+a,16*y+b,16*x+a+1,16*y+b),fill=BEDROCK[theme][4])
                d.point((16*x+a,16*y+b+1),fill=BEDROCK[theme][5])
    for w in p.warps:
        x,y=w["at"]
        up=p.id.endswith("_b1f") or "224" in w["to"]["map"]
        side_arch(d,x,y,w["trigger"],doors,up)


@street("sinnoh","victory_road_2f","cave","cave",survey=graded)
def ramps(p):
    tracks(p)
    chamber(p,"limestone",{})
    def boards(pic):
        passage(pic,p,"limestone","olive")
        skip={(x+dx,y+dy)for x,y,dx,dy in PITCHES}
        drops(ImageDraw.Draw(pic),p,skip)
        for pad in PITCHES:axle(pic,*pad)
    p.depth.append(boards)
    for link in (
        [(20,4),(19,4)],[(17,4),(17,3)],
        [(20,16),(16,14),(17,18)],
        [(16,12),(16,10),(13,10)],[(11,10),(11,4),(4,4)],
        [(4,8),(8,10),(4,17)],[(6,17),(13,16)],
        [(16,20),(17,27)],[(11,21),(12,27),(6,27),(6,31),(15,31)],
        [(9,37),(15,38),(21,36),(22,37)],
        [(23,26),(21,30),(23,36)],[(24,37),(33,38),(35,32),(40,36)],
        [(35,30),(35,26),(39,28)],[(35,24),(38,22)],[(40,23),(56,22),(46,18)],
        [(46,16),(43,13),(41,11)]):
        p.linking(link)


def lower(key,doc):
    if key.endswith("_b1f"):doc["spawn"]=[5,39]
    if key.endswith("_2"):
        # Two breaks in the line of boulders lead back to the maze.
        # A 25-cell island of floor used to have no entrance on any side.
        for x,y in ((37,21),(42,40)):
            doc["physics"]["collision"][y][x]=0
            doc["physics"]["grass"][y][x]=1
        for x,y in ((30,20),(40,41),(50,15),(24,46)):
            doc["physics"]["collision"][y][x]=1
            doc["physics"]["grass"][y][x]=0
    if key.endswith("_3"):doc["spawn"]=[13,16]
    exclude_void(doc,single=True)


@street("sinnoh","victory_road_b1f","cave","cave",survey=lower)
def gorge(p):
    tracks(p)
    p.retire_sheet("7477977c")
    chamber(p,"slate",{},flights=[(15,36,16,37),(28,36,29,37)])
    def land(pic):
        passage(pic,p,"slate")
        drops(ImageDraw.Draw(pic),p)
    p.depth.append(land)
    p.linking([(4,39),(14,39),(16,35)])
    p.linking([(6,46),(10,46)])
    p.linking([(3,22),(5,17),(7,27)])
    p.linking([(28,35),(29,43),(34,39)])
    p.sail((4,39),(15,32),(12,24),(14,21))
    p.sail((14,19),(12,12),(13,17))
    p.sail((6,46),(33,46),(32,42),(28,34),(24,29),(20,21),(25,11),(31,16))
    p.sail((12,9),(16,4),(24,9),(11,3),(3,11),(4,21),(6,35))



@street("sinnoh","victory_road_1f_room_1 victory_road_1f_room_3","cave","cave",survey=lower)
def daylight_tunnel(p):
    tracks(p)
    east=p.id.endswith("_3")
    chamber(p,"jade",{})
    def draught(pic):
        passage(pic,p,"jade","moss")
        if east:
            truss(pic,16,15,25,17)
        else:
            truss(pic,9,19,11,21)
            truss(pic,15,9,17,11)
            steps(ImageDraw.Draw(pic),12,12,14,13)
    p.depth.append(draught)
    if east:p.linking([(12,16),(22,17),(28,14),(29,16)])
    else:p.linking([(5,20),(12,19),(13,10),(21,10)])


@street("sinnoh","victory_road_1f_room_2","cave","cave",survey=lower)
def daylight_lakes(p):
    tracks(p)
    chamber(p,"jade",{})
    def gravel(pic):
        passage(pic,p,"jade","moss")
        # Keep every moving stone free of texture. Static dividers
        # within the central basin are isolated moss-covered outcrops.
        for x,y in sorted(coords(p.fixed)):
            if not (16<=x<=44 and 18<=y<=43):continue
            if p.wet[y,x]:continue
            if (p.dry[y,x-1] and p.dry[y,x+1]) or (p.dry[y-1,x] and p.dry[y+1,x]):
                tooth(pic,p,"jade",x,y,speckle(x,y,4))
        d=ImageDraw.Draw(pic)
        for x,y in ((11,56),(11,46),(15,7),(33,7),(47,39),(53,32),(55,47),(35,55),(13,27)):
            if p.fixed[y,x] and not p.wet[y,x]:vein(d,x,y,"jade")
    p.depth.append(gravel)
    for link in (
        [(3,58),(6,59),(9,60),(8,52)],
        [(7,50),(7,45),(7,38),(14,40),(32,40),(40,40)],
        [(7,23),(8,13),(7,10),(15,11),(20,10)],
        [(13,8),(14,8)],[(13,3),(15,3)],
        [(12,29),(13,15),(31,15),(36,16),(37,17),(40,21),(36,21),(37,33),(42,41),(35,39)],
        [(31,20),(33,18),(24,19),(24,29),(35,30),(32,35)],
        [(40,24),(42,31),(44,24),(54,24),(53,18),(56,13)],
        [(44,10),(44,12),(54,12)],[(22,46),(29,48),(30,57),(43,58)]):
        p.linking(link)
    p.sail((9,60),(15,59),(27,59),(24,48),(30,53),(44,58))
    p.sail((14,40),(16,35),(30,34),(33,35),(36,35))
    p.sail((44,12),(39,11),(41,16),(41,19))
    p.sail((47,24),(50,29),(53,34),(53,44),(53,55))
