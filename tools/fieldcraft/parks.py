"""Reserve boardwalks, ruins and walking parks."""
import numpy as np
from PIL import Image,ImageDraw
from .tiles import sprite,surface,speckle
from .boulevard import color_codes,texture
from .sinnoh_paths import way,edgework,snowfields,bay,LAWN,EARTH,OLD_PATH
from .boulevard import finish,disc
from .native import street
from . import companions,orangery
from .alpine import saddle,sleet


def embankment(key,doc):
    # A two-tile link behind the trees north of the third platform.
    # Adjacent trees are untouched, as are the rails, mud and Safari zones.
    physics=doc["physics"]
    physics.pop("grass",None)  # generated after laying the boardwalk
    if key.endswith("_3"):
        art=doc["hoenn_art"]
        trunks=[r for r in art["p"] if r[0]=="tree" and r[1]==23 and r[2] in (1,3)]
        assert len(trunks) in (0,2)
        if trunks:art["p"]=[r for r in art["p"] if r not in trunks]
        for y in range(1,4):
            for x in (22,23):
                assert not physics["water"][y][x]
                physics["collision"][y][x]=0
    if key.endswith("_4"):
        # The rest of this escarpment stays a southbound jumping ledge.
        for x in (16,17):
            assert physics["ledge"][20][x] in (0,2)
            physics["ledge"][20][x]=0
            physics["collision"][20][x]=0


def timber_steps(pic):
    d=ImageDraw.Draw(pic)
    x,y=16*16,20*16
    for n in range(4):
        top=y+n*4
        d.rectangle((x,top,x+31,top+3),"#855443")
        d.rectangle((x+1,top,x+30,top+2),"#c48958")
        d.line((x+1,top,x+30,top),"#f3d08c")
    for l in (x,x+29):
        d.rectangle((l,y-2,l+2,y+16),"#533f34")
        d.line((l,y-2,l,y+14),"#ffdea3")
        for t in (y-3,y+13):
            d.rectangle((l-1,t,l+3,t+4),"#473c35")
            d.rectangle((l,t,l+2,t+2),"#e3ac63")


@street("sinnoh","great_marsh_1 great_marsh_2 great_marsh_3 great_marsh_4 marsh great_marsh_6",path="plank",survey=embankment)
def marsh(p):
    area=int(p.id[-1]) if p.id[-1].isdigit() else 5
    if area in (2,4):p.existing((0,0,3,31))
    if area==1:
        p.lane(2,(24,31),(26,28),(26,16),(22,16),(22,12),(20,2),(27,2),(27,0),(31,0))
        p.lane(2,(26,16),(29,16),(29,12))
        p.lane(2,(26,27),(23,27))
        p.lane(2,(29,12),(31,12))
        p.bed("iris",(20,15,21,16),(28,19,29,21),(29,27,30,28),(22,30,23,31))
        p.linking([(24,31),(26,16),(31,0)])
    if area==2:
        p.lane(2,(0,0),(11,0),(11,3),(22,3),(22,9),(16,9),(16,31))
        p.lane(2,(0,12),(6,12),(6,13),(16,13),(21,13),(21,11))
        p.bed("mix",(8,15,10,15),(19,14,20,15),(12,10,13,11))
        p.linking([(0,0),(16,13),(16,31)])
    if area==3:
        p.lane(2,(16,31),(27,31),(27,23),(31,23))
        p.lane(2,(27,23),(25,23),(25,21),(22,20),(22,4),(22,1),(24,1),(24,0))
        p.lane(2,(25,24),(23,24))
        p.bed("iris",(28,26,29,27),(24,27,25,28),(22,29,23,29))
        p.linking([(16,31),(31,23),(24,0)])
    if area==4:
        p.lane(2,(16,0),(16,8),(16,10),(16,12),(17,14),(17,18),(16,21),(16,23),(20,23),(20,28),(16,28),(16,31))
        p.lane(2,(0,23),(16,23))
        p.lane(2,(7,21),(7,23))
        p.depth.append(timber_steps)
        p.bed("mix",(9,21,10,22),(14,21,14,22),(10,25,12,25),(18,25,19,25))
        p.linking([(16,0),(16,20),(0,23),(16,31)])
    if area==5:
        p.lane(2,(31,20),(29,18),(29,16),(24,16),(24,17),(22,19),(11,20),(11,12),(12,0),(16,0))
        p.lane(2,(31,20),(28,20),(24,18))
        p.lane(2,(12,16),(16,16))
        p.bed("iris",(16,22,18,22),(27,21,28,21),(22,16,23,16))
        p.linking([(31,20),(11,20),(16,0)])
    if area==6:
        p.lane(2,(4,22),(4,18),(9,18),(9,14),(12,14),(12,0),(16,0))
        p.lane(2,(0,20),(5,20))
        p.bed("mix",(2,17,3,18),(6,21,7,22),(7,15,8,15))
        p.linking([(4,22),(0,20),(4,20),(16,0)])
    from .wetland import platform
    platform(p,area)
    # Detect reed tufts in the supplied scene using the colour of their
    # highlights. Resolve the scene offset first (area 5 starts at +32 px).
    # The original habitat tables were loaded, but all six grass grids were
    # missing, so walking through the reeds could never start Safari play.
    bg=Image.new("RGBA",(p.w*16,p.h*16))
    uri,x,y=p.art["scene"]
    bg.alpha_composite(sprite(uri),(x,y))
    reeds=(color_codes(bg)==0x83c562).reshape(p.h,16,p.w,16).sum(axis=(1,3))>6
    p.encounters=reeds & p.dry & ~p.step & (p.road=="")
    for x,y in p.reserved:
        if p.inside((x,y)):p.encounters[y,x]=False
    assert p.encounters.sum()>=45
    p.step|=p.encounters
    p.data["physics"]["grass"]=p.encounters.astype(int).tolist()
    p.boundary()
    finish(p,{LAWN:"lawn"})

@way("fullmoon_island",yards=False)
def west_cove(p):
    p.lane(2,(7,21),(7,18),(5,18),(5,12),(10,12),(17,13),(17,15),(21,15),(21,12))
    p.existing((6,18,10,22),(5,16,5,16))
    p.bed("iris",(4,16,5,17),(9,15,10,15),(15,11,17,11),(23,14,23,16))
    edgework(p)
    bay(p)
    p.linking([(7,21),(5,14),(21,12)])


@way("newmoon_island",base="dust",yards=False)
def east_cove(p):
    p.lane(2,(24,21),(24,18),(26,12),(21,12),(15,13),(10,14),(10,12))
    p.existing((22,18,25,22))
    p.bed("iris",(12,11,13,12),(24,10,26,10))
    finish(p,{LAWN:"lawn",OLD_PATH:"dust"},cover=LAWN+" "+OLD_PATH)
    bay(p)
    p.linking([(24,21),(26,12),(10,12)])


def pool_shore(key,m):
    # The island water is a spring, with no Surf trips or fishing. Delineate
    # the bank and an exposed stone crossing. Older saves on previously dry
    # blue cells use the same connected-shore recovery as the coastal towns.
    full=key.startswith("sinnoh_full")
    ph=m["physics"]
    m["street_plan"]=1
    uri,x,y=m["hoenn_art"]["scene"]
    assert x==y==0
    ink=color_codes(sprite(uri).crop((0,0,512,512)))
    water=np.isin(ink,[0x8bc0ea,0x9cd5ff,0x73bdf6]) if full else ink==0x8bc0ea
    water=water.reshape(32,16,32,16).sum(axis=(1,3))>88
    if full:water[17:20,16:18]=False
    else:
        water[12:15,15:18]=False
        water[15:18,16:18]=False
    for y,x in zip(*np.nonzero(water)):
        ph["collision"][y][x]=1


def spring_walk(im,full):
    d=ImageDraw.Draw(im)
    if full:
        # Arched footbridge over the shallow end of the crescent.
        for i in range(10):
            y=278+4*i
            d.rectangle((256,y,287,y+3),fill="#895742")
            d.rectangle((257,y,286,y+2),fill="#d5995d")
            d.line((257,y,286,y),fill="#ffe3a2")
            for x in (259,284):d.point((x,y+1),fill="#6a4b49")
        for x in (254,285):
            d.rectangle((x,275,x+4,316),fill="#63413b")
            d.rectangle((x+1,275,x+2,315),fill="#f8cd7c")
            for y in (273,294,313):
                d.ellipse((x-1,y-1,x+5,y+5),fill="#805340",outline="#553b37")
                d.ellipse((x-1,y-3,x+5,y+2),fill="#dca763",outline="#684339")
                d.line((x+1,y-2,x+3,y-2),fill="#ffedb4")
    else:
        # Basalt islet, with the original encounter on its centre stone.
        for i,c in ((4,"#6996bb"),(2,"#466685"),(0,"#686686")):
            d.rounded_rectangle((239,192+i,289,241+i),radius=12,fill=c)
        for j in range(3):
            for i in range(3):
                x=240+16*i
                y=192+16*j
                d.rounded_rectangle((x,y,x+15,y+15),radius=3,fill="#9b9caf",outline="#626684")
                d.line((x+2,y+1,x+12,y+1),fill="#dddae1")
                d.line((x+2,y+13,x+12,y+13),fill="#85839b")
        d.ellipse((248,200,280,232),fill="#636185",outline="#edf0e3")
        d.ellipse((256,201,281,225),fill="#9b9caf")
        for x,y in [(268,214),(274,209),(271,218)]:d.line((x-1,y,x+1,y),fill="#fceacc")
        for y in (239,255):
            for x in (256,272):
                d.rounded_rectangle((x,y+3,x+15,y+17),radius=5,fill="#446c8f")
                d.rounded_rectangle((x,y,x+15,y+14),radius=5,fill="#b7b6b4",outline="#515e7b")
                d.line((x+3,y+1,x+11,y+1),fill="#ede3c7")
                d.line((x+4,y+12,x+11,y+12),fill="#909397")


@street("sinnoh","fullmoon_island_forest newmoon_island_forest",survey=pool_shore)
def moon_grove(p):
    full="fullmoon" in p.id
    end=16 if full else 14
    p.lane(2,(16,21),(16,end))
    p.lane(2,(13,18),(16,18))
    p.existing((15,18,18,19))
    p.bed("iris" if full else "rose",(13,16,14,16),(18,16,18,17),(14,19,15,20))
    if full:edgework(p,"5dd02e")
    else:finish(p,{"958b67 cc9a9c bc948b":"marl","5dd02e 18a46a":"lawn"},cover="958b67 cc9a9c bc948b 5dd02e 18a46a")
    p.depth.append(lambda im:spring_walk(im,full))
    p.boundary()
    p.linking([(16,21),(16,end)])


@way("amity_square",yards=False,survey=companions.pool)
def friends(p):
    # Keep two separate receptions and all four directions of the little
    # hut puzzles. The walks stop one cell short of the transfer triggers.
    p.lane(2,(10,51),(12,49),(12,40),(15,40),(15,34),(17,34))
    p.lane(2,(15,40),(24,41),(27,39),(27,37))
    p.lane(2,(15,34),(15,32),(16,32),(16,25),(14,25),(14,20),(17,20),(17,19))
    p.lane(2,(16,25),(27,25),(27,19),(35,19),(35,18))
    p.lane(2,(25,25),(27,27),(35,27),(35,37),(32,39),(29,39))
    p.lane(2,(33,27),(35,25),(38,25),(39,27))
    p.lane(1,(37,27),(42,27),(42,43),(40,47),(40,50),(16,50))
    p.lane(1,(15,40),(15,32),(22,32))
    p.lane(1,(21,32),(23,29),(27,27))
    p.lane(2,(53,51),(51,49),(51,44),(52,28))
    p.lane(2,(47,37),(47,41),(45,41))
    p.lane(2,(41,19),(41,23),(39,25))
    p.lane(2,(33,10),(33,13),(36,13))
    p.lane(2,(26,12),(26,15))
    p.lane(2,(15,13),(12,13))
    p.lane(2,(47,11),(50,11))
    p.lane(2,(47,11),(49,14),(49,28),(52,29))
    p.lane(1,(47,11),(46,12),(42,12),(42,9))
    p.lane(1,(33,10),(33,11),(38,11))
    p.lane(1,(15,14),(20,14))
    p.bed("mix",(10,41,11,43),(15,42,18,42),(21,39,24,39),(13,23,14,24),
          (48,42,50,42),(53,36,54,38),(49,30,50,31),(26,35,26,36))
    p.bed("iris",(18,30,19,32),(50,44,50,45),(18,27,20,27),(30,21,32,21))
    finish(p,{LAWN:"lawn",OLD_PATH:"dust"},cover=LAWN+" "+OLD_PATH)
    companions.apply(p)
    companions.waystones(p)
    p.linking([(10,51),(12,46),(15,40),(27,37),(17,19),(35,18)])
    p.linking([(53,51),(51,46),(52,28)])


@way("pal_park",yards=False)
def catching_show(p):
    # The western grass and the two ponds are actual capture zones. Keep
    # the sandy shoreline and forest path distinct from the entrance plaza.
    p.lane(2,(24,51),(24,37),(13,37))
    p.lane(2,(24,39),(30,39),(32,36))
    p.lane(2,(24,48),(27,48))
    p.lane(2,(32,36),(32,32),(38,32))
    p.lane(2,(23,35),(24,30),(26,30))
    p.bed("mix",(26,42,27,45),(21,41,22,43),(15,39,17,39),(33,35,34,37))
    p.bed("iris",(29,37,30,37),(20,34,22,35),(27,30,28,31))
    edgework(p,"decd6d")
    p.linking([(24,51),(24,47),(27,48),(30,39),(13,37)])


@way("spring_path")
def deep_wood(p):
    p.lane(2,(27,41),(16,43),(16,46),(4,46),(4,35),(0,35))
    p.bed("iris",(18,45,20,46),(24,41,25,41),(11,44,12,44),(6,39,6,41))
    p.linking([(0,35),(27,41)])
    from .wooded_lake import pass_ridge
    from .porches import TREES
    # Trim the corners of the former rectangular tree belt.
    p.props[:]=[r for r in p.props if r[0] not in TREES or not (16<=r[1]<=38 and 15<=r[2]<=32)
                or ((r[1]-25)**2+(r[2]-23)**2*1.7<57 and r[1]+r[2]%7<33)
                or ((r[1]-34)**2+(r[2]-27)**2<16)]
    p.art["p"]=p.props.copy()
    p.depth.append(lambda im:pass_ridge(p,im))


@way("trophy_garden",yards=False,survey=orangery.gate)
def terrace(p):
    p.lane(2,(14,25),(14,12))
    p.existing((13,19,16,20))
    p.square("promenade",(13,21,16,25))
    from .junctions import garden_exit
    p.depth.append(garden_exit)
    orangery.record(p)
    p.square("trail",(10,18,16,18))
    p.bed("rose",(5,11,6,14),(9,18,10,20),(21,18,22,20),(26,11,27,14),
          (12,22,13,23),(18,22,19,23),(11,4,14,5),(17,4,20,5))
    p.bed("iris",(5,17,6,19),(25,17,26,19),(12,7,13,7),(18,7,19,7))
    edgework(p)
    p.visit=orangery.lawn(p)
    p.linking([(15,25),(14,12),(10,8),(20,12),(15,19),(14,25)])


@way("floaroma_meadow",yards=False)
def apiary(p):
    # West of the valley works is entered upstream. Do not connect that
    # half of the meadow to the beekeeper's shack across the raised bank.
    p.lane(2,(13,54),(13,48),(14,46),(39,46))
    p.doors((39,45),mat="cocoa")
    p.lane(2,(51,9),(51,29),(20,29),(13,29),(13,36),(11,36))
    p.lane(2,(14,29),(14,16))
    p.lane(2,(20,29),(20,28))
    p.lane(2,(51,18),(45,18),(45,15),(38,15))
    p.lane(2,(51,30),(51,38),(44,38))
    p.lane(2,(13,35),(13,40),(21,40))
    p.bed("mix",(15,48,17,48),(33,47,36,48),(40,48,42,49),(48,14,49,16))
    # Preserve the existing flower drifts except for the narrow walking trail.
    finish(p,{LAWN:"lawn",OLD_PATH:"dust"})
    from .sinnoh_gardens import honey_meadow
    p.depth.append(lambda im:honey_meadow(p,im))
    p.linking([(13,54),(14,46),(39,46)])
    p.linking([(51,9),(46,29),(20,28),(14,16),(11,36)])


@way("mt_coronet_outside_north",base="snow",path="snowpath",snow=True,survey=saddle)
def north_face(p):
    p.lane(2,(42,40),(44,38),(46,37),(49,37),(49,33),(45,33),(45,28),(45,22))
    p.lane(2,(49,36),(49,19))
    p.lane(2,(39,22),(31,21),(31,17),(21,17),(21,15),(13,15),(13,19))
    p.lane(2,(14,16),(20,14),(20,12))
    p.lane(1,(32,18),(30,18),(30,21))
    p.lane(1,(39,14),(44,14),(44,12))
    p.lane(1,(45,22),(45,18),(48,18))
    sleet(p,[(8,3,23,7),(16,21,35,25),(40,7,53,10),(38,27,43,40),(48,36,54,45)],
        [(12,10,13,11),(12,13,13,14)])
    p.linking([(42,40),(45,28),(45,22)])
    p.linking([(39,22),(13,19)])


@way("mt_coronet_outside_south",base="snow",path="snowpath",snow=True,survey=saddle)
def south_face(p):
    p.lane(2,(12,35),(12,37),(19,37),(19,35),(28,35),(28,24),(31,24),(31,23))
    p.lane(2,(31,19),(39,19),(39,18))
    p.lane(2,(31,19),(21,19),(21,28),(16,28),(16,19),(14,18),(11,18),(11,17))
    p.lane(2,(21,30),(21,32),(24,32))
    p.lane(2,(38,19),(41,19))
    p.lane(1,(31,13),(42,13))
    sleet(p,[(17,11,29,16),(4,10,16,14),(44,16,50,33),(3,39,23,42),(34,26,41,38)],
        [(20,23,22,24),(28,31,28,32)])
    p.linking([(12,35),(28,35),(31,23)])
    p.linking([(31,19),(39,18),(11,17)])


def altar_wings(key,doc):
    # The isolated two-by-two patches are on the raised outside plinths,
    # behind the broken columns. The dais in the sky has separate bounds.
    if key!="sinnoh_hall_of_origin":
        for x in (23,24,38,39):
            for j in (14,15):doc["physics"]["collision"][j][x]=1


@way("spear spear_pillar_dialga spear_pillar_distorted spear_pillar_palkia hall_of_origin",
     base="promenade",path="sandstone",yards=False,survey=altar_wings)
def platform(p):
    # Keep the same approaches in all story stages, including the
    # distortion. Do not cover the inscriptions, pillars or archway.
    p.lane(3,(31,53),(31,35),(31,19))
    p.lane(2,(25,33),(37,33))
    p.lane(2,(26,37),(36,37))
    p.lane(2,(27,24),(35,24))
    p.square("promenade",(29,42,33,46),(29,30,33,32))
    from .monuments import ruins
    p.depth.append(lambda im:ruins(p,im))
    if "distorted" in p.id:
        p.existing((27,19,36,32))
    if "origin" in p.id:
        p.existing((27,15,36,48))
        p.depth.append(sky_dais)
    palette="d5d3ae bebd87 d5d49d abab79"
    finish(p,{palette:"promenade"},cover=palette)
    stop=29 if "distorted" in p.id else (28 if "origin" in p.id else 19)
    p.linking([(31,53),(31,38),(31,stop)])

def sky_dais(pic):
    # The white stair-landing texture used to tile a row of diagonal slashes.
    # Set the marble platform into its own edge. The stair is exposed at south.
    d=ImageDraw.Draw(pic)
    x,y=448,388
    d.rectangle((x,y,x+111,y+175),fill="#767386")
    for r in range(11):
        for c in range(7):
            l=x+16*c
            t=y+16*r
            d.rectangle((l,t,l+15,t+15),fill="#b5baca")
            d.rectangle((l,t,l+14,t+14),fill=("#e4ebed","#ecede6")[(r+c)%2])
            d.line((l,t+14,l,t,l+14,t),fill="#fffcf0")
    for col in (x,x+104):
        d.rectangle((col,y,col+7,y+175),fill="#94795a")
        d.rectangle((col+1,y,col+6,y+175),fill="#d7ae6a")
        d.line((col+1,y,col+1,y+175),fill="#ffeeba")
        for r in range(11):
            v=y+8+r*16
            d.polygon([(col+3,v-4),(col+6,v),(col+3,v+4),(col,v)],fill="#636e92")
            d.line((col+3,v-2,col+4,v),fill="#c4edf2")
    for c,r in (("#a88a59",42),("#f1d599",41),("#fff4bf",39),("#a78c6c",37),("#dde5e4",36)):
        d.ellipse((504-r,440-r,504+r,440+r),fill=c)
    for n in range(8):
        import math
        ang=math.pi*n/4
        def pt(i,j):return 504+round(i*math.cos(ang)-j*math.sin(ang)),440+round(j*math.cos(ang)+i*math.sin(ang))
        d.polygon([pt(35,0),pt(11,-6),pt(6,0),pt(11,6)],fill="#e5bf70",outline="#9b7753")
        d.line([pt(32,0),pt(11,-4),pt(8,0)],fill="#fff5c8")
    d.ellipse((495,431,513,449),fill="#707f9e",outline="#927957")
    d.ellipse((497,433,511,447),fill="#b2dce8",outline="#fffacb")
    d.line((500,435,505,435),fill="white")


@way("verity_cavern acuity_cavern valor_cavern",base="basalt",path="slate",yards=False)
def lake_chamber(p):
    # Three different floor seals in the lake caves. The old bright blue
    # seal used the very same pigment as water, although the entire area
    # is walkable and the encounters are on its surface.
    x,y,tone={
        "sinnoh_verity_cavern":(12,13,(146,110,122)),
        "sinnoh_acuity_cavern":(14,10,(151,125,91)),
        "sinnoh_valor_cavern":(16,14,(101,116,148))
    }[p.id]
    p.lane(3,(14,29),(14,y+1),(x,y+1))
    p.square("slate",(x-2,y-1,x+2,y+2))
    def seal(plan,pic):
        uri,i,j=plan.art["scene"]
        full=Image.new("RGBA",pic.size)
        full.alpha_composite(sprite(uri),(i,j))
        bg=color_codes(full)
        inside=np.isin(bg,[0x8bc0ea,0x62acee,0x7598c3])
        art=np.zeros_like(np.array(pic))
        # Outside the cave's walls is dark even at camera limits.
        art[(np.asarray(full)[:,:,3]==0)|(bg==0xffffff)]=(38,35,51,255)
        flags=texture("basalt",*pic.size,plan.salt)
        stone=np.clip(flags.astype(int)+np.array(tone)-[137,136,153],0,255)
        art[inside,:3]=stone[inside]
        art[inside,3]=255
        art[bg==0x62acee]=(211,171,108,255)
        art[bg==0x7598c3]=(89,68,67,255)
        # Small studs at junctions, never a free-standing collision prop.
        result=Image.fromarray(art)
        d=ImageDraw.Draw(result)
        for v in range(32,pic.height-32,32):
            for u in range(32,pic.width-32,32):
                if inside[v-4:v+5,u-4:u+5].all():
                    d.polygon([(u,v-3),(u+3,v),(u,v+3),(u-3,v)],fill="#d6b37b",outline="#56485c")
                    d.point((u,v-1),fill="#fff0bd")
        return result
    p.substrate=seal
    p.linking([(14,29),(x,y+1)])
