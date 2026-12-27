"""Oreburgh's stone steps, load bays and elevated coal trestles.
The girders stand on paired blocked tiles. A belt can cross a public
walk only in the foreground, where the field reveals the player.
"""
from PIL import Image,ImageDraw
from math import hypot
import numpy as np
from .tiles import surface,speckle,sprite
from .bungalows import FOLDER,uri,EDGE,GOLD,IVORY,POST,SILL,ROOFS,hip,window
from .civic import glass
from .spires import band,stone
from .porches import route_marker
from .marina import board

INK="#343144"
SHADOW="#66504d"
STEEL="#788697"
STEEL_HI="#b5c6c4"
RUST="#994830"
ORE="#595b6b"
BLACK="#37374a"
GILT="#df8537"
SUN="#ffeb89"
PAPER="#fff3cb"
# (west support column, first blocked row) in game coordinates.
BRACES=((42,42),(54,42),(42,49),(48,50),(58,50),(42,55),(48,60))
# Left edge of machine, rearmost row, orientation, payload. The collision
# outlines differ between parked haul trucks and the diggers at the face.
VEHICLES=((40,39,0),(35,43,1),(37,51,1),(51,51,0),(55,51,0),
          (52,53,0),(50,54,1),(35,56,1),(39,56,0),(50,56,0),(58,56,0))
FRAMES=6
LEFT=42*16
TOP=34*16


def wheel(d,u,v,r):
    d.ellipse((u-r,v-r,u+r,v+r),fill=BLACK,outline=INK)
    d.ellipse((u-r+2,v-r+2,u+r-2,v+r-2),fill=STEEL,outline=EDGE)
    d.point((u-1,v-1),fill=IVORY)
    d.point((u,v),fill=INK)


def ore(d,u,v,n,coal=True):
    dark,body,hi=(INK,ORE,"#92919b") if coal else ("#704444","#a76352","#daa567")
    d.polygon([(u-n,v+1),(u-n+1,v-n//2),(u,v-n),(u+n-1,v-n+2),
               (u+n,v+1),(u+1,v+3),(u-n+1,v+2)],fill=body,outline=dark)
    d.line((u-n+2,v,u,v-n+2,u+n-2,v-n+3),fill=hi)
    d.line((u,v+2,u+2,v-1),fill=dark)


def coal_heap():
    p=Image.new("RGBA",(126,76))
    d=ImageDraw.Draw(p)
    for j in range(7):
        half=11+j*8
        for i in range(63-half,64+half,9):
            h=speckle(i,j,12)
            ore(d,i,12+j*8-h%5,6+h%5,h%17!=0)
    d.rectangle((2,62,123,74),fill=SHADOW,outline=INK)
    for j in (63,68):
        d.line((3,j,122,j),fill=SILL)
    for u in range(6,123,16):
        d.rectangle((u-1,57,u+3,75),fill=STEEL,outline=INK)
        d.line((u,58,u,72),fill=STEEL_HI)
        d.point((u+1,65),fill=INK)
    return p


def plant(d,x,y,w,h):
    d.rectangle((x,y,x+w,y+h),fill=GILT,outline=RUST)
    d.line((x+1,y+1,x+w-1,y+1),fill=SUN)
    d.line((x+1,y+h-1,x+w-1,y+h-1),fill="#c96138")
    d.line((x+1,y+2,x+1,y+h-2),fill=GOLD)


def truck(d,tall):
    b=46 if tall else 30
    d.ellipse((0,b-7,31,b+1),fill="#513e425c")
    d.rectangle((1,b-10,30,b-5),fill=STEEL,outline=INK)
    if tall:
        for x in (4,26):
            d.rounded_rectangle((x-3,b-23,x+2,b-1),radius=2,fill=EDGE,outline=INK)
            for v in range(b-21,b-1,4):
                d.line((x-2,v,x+1,v),fill=STEEL)
        plant(d,6,18,19,22)
        glass(d,8,21,15,8)
        d.rectangle((8,17,22,21),fill=GOLD,outline=RUST)
        for x in range(9,23,3):
            d.line((x,32,x,38),fill=SHADOW)
        d.polygon([(4,4),(26,4),(28,18),(2,18)],fill=GILT,outline=INK)
        d.polygon([(7,4),(23,4),(25,14),(5,14)],fill=SHADOW,outline=RUST)
        for x in (8,15,22):
            ore(d,x,10,5)
            d.line((x,15,x,17),fill=SUN)
    else:
        plant(d,1,12,17,10)
        for x in (4,10,15):ore(d,x,12,4)
        d.line((1,14,18,14),fill=SUN,width=2)
        for x in (4,9,14):
            d.line((x,16,x,21),fill=RUST,width=2)
            d.line((x+1,16,x+1,21),fill=GOLD)
        plant(d,19,7,9,15)
        glass(d,20,9,8,7)
        plant(d,26,16,5,6)
        d.line((17,4,17,12),fill=INK,width=2)
        d.rectangle((16,2,19,4),fill=STEEL,outline=INK)
        for x in (5,13,24):wheel(d,x,b-4,4)
        d.rectangle((29,18,30,20),fill=PAPER)


def strut(d,x,y,step=12):
    crown=y-5-step*3
    d.rectangle((x-6,crown+1,x+6,y),fill=INK)
    d.rectangle((x-4,crown+3,x+4,y-3),fill=SHADOW)
    for j in range(3):
        a=y-5-j*step
        d.line((x-4,a-step+2,x+4,a),fill=GILT,width=2)
        d.line((x-4,a,x+4,a-step+2),fill=GILT,width=2)
    for a in (x-6,x+5):
        d.line((a,crown+3,a,y-4),fill=RUST,width=2)
        d.line((a,crown+3,a,y-4),fill="#dd7859")
    for v in (crown,y-5):
        d.rectangle((x-7,v,x+7,v+5),fill=STEEL,outline=INK)
        d.line((x-6,v+1,x+6,v+1),fill=STEEL_HI)
        for a in (-5,5):d.point((x+a,v+3),fill=INK)


def conveyor(frame):
    p=Image.new("RGBA",(19*16,28*16))
    d=ImageDraw.Draw(p)
    # A load travels from the mine to the mill. The screen projection of
    # the sloping belt clears the entire walk, including the worker's lane.
    def xy(a,b):return a*16+8-LEFT,b*16+8-TOP
    for x,y in BRACES:
        u,v=xy(x,y)
        # Shorter end trusses keep the miner and east exit clear.
        step=10 if (x,y) in ((48,60),(58,50)) else 12
        if (x,y)==(58,50):v-=4
        for a in (u,u+32):strut(d,a,v+22,step)
        cap=v+17-3*step
        d.rectangle((u-6,cap,u+38,cap+6),fill=RUST,outline=INK)
        d.line((u-5,cap+1,u+37,cap+1),fill=GILT)
    def section(points,offset):
        pts=[xy(x,y) for x,y in points]
        for w,c in ((17,INK),(15,STEEL_HI),(13,STEEL),(11,EDGE),(9,"#303342")):
            d.line(pts,fill=c,width=w,joint="curve")
        starts=offset
        for a,b in zip(pts,pts[1:]):
            h=hypot(b[1]-a[1],b[0]-a[0])
            dx=(b[0]-a[0])/h
            dy=(b[1]-a[1])/h
            for i in range(int(h)):
                u,v=round(a[0]+i*dx),round(a[1]+i*dy)
                pos=(starts+i-frame*2)%12
                if pos==0:
                    d.line((u-dy*4,v+dx*4,u+dy*4,v-dx*4),fill="#666f79")
                elif pos==5:
                    ore(d,u,v,4)
                if (i+starts)%9==3:
                    for s in (-7,7):
                        d.point((u+round(s*dy),v-round(s*dx)),fill=INK)
            starts+=round(h)
        for u,v in pts[1:-1]+[pts[-1]]:
            for a,c in ((10,INK),(9,STEEL),(7,EDGE),(5,RUST),(3,GOLD)):
                d.ellipse((u-a,v-a,u+a,v+a),fill=c)
            dx,dy=((3,0),(2,2),(0,3),(-2,2),(-3,0),(-2,-2))[frame]
            d.line((u-dx,v-dy,u+dx,v+dy),fill=INK)
    section([(43,62),(43,41),(49,42),(55,41),(55,36)],0)
    section([(49,62),(49,49),(59,49),(59,36)],7)
    return p


def create():
    workshops()
    coal_heap().save(FOLDER/"mine_ore.png",optimize=True)
    for i in (0,1):
        p=Image.new("RGBA",(32,32+16*i))
        truck(ImageDraw.Draw(p),i)
        p.save(FOLDER/("mine_hauler%d.png"%i),optimize=True)
    for j in range(FRAMES):conveyor(j).save(FOLDER/("mine_belt%d.png"%j),optimize=True)


def machines(p):
    p.retire_sheet("75a3aeed","ba077e31","2796310d","a37475d0","stores.p","16774afe","f30fc4ef")
    def part(name,x,y,ax,ay):
        row=[uri("mine_"+name),x,y,[ax,ay]]
        p.additions.append(row)
        p.props.append(row)
    for x,y,i in VEHICLES:
        assert np.all(p.fixed[y-1-i:y+1,x:x+2]),("lorry",x,y)
        part("hauler%d"%i,x,y,8,32+i*16)
    part("ore",39,37,55,76)
    part("lodging",34,10,40,100)
    part("silo",38,13,40,150)
    part("kilns",20,29,72,93)
    for x,y in ((15,10),(22,10),(56,28)):part("door",x,y,10,33)
    for x,y in ((17,20),(37,16),(51,36)):part("door_blue",x,y,10,32)
    for x,y in BRACES:
        assert all(p.fixed[j,i] for j in (y,y+1) for i in (x,x+2)),("beam",x,y)
    part("belt0",51,61,152,448)
    cycle=[uri("mine_belt%d"%i) for i in range(FRAMES)]
    p.art["prop_cycles"]={cycle[0]:cycle}


def stair(d,l,t,r,b,*,rail=True):
    d.rectangle((l,t,r,b),fill=SHADOW)
    for y in range(t,b-2,5):
        d.line((l+1,y,r-1,y),fill=IVORY)
        d.line((l+1,y+1,r-1,y+1),fill="#c9b493",width=2)
        d.line((l+1,y+3,r-1,y+3),fill="#887266")
    if rail:
        for u in (l,r-4):
            d.rectangle((u,t-1,u+4,b+1),fill=POST,outline=EDGE)
            d.line((u+1,t+1,u+1,b-2),fill=SILL)
            for v in (t-1,b-5):d.rectangle((u-1,v,u+5,v+6),fill=GOLD,outline=POST)


def rubble(d,x,y):
    for dx,dy,n in ((-4,-3,3),(3,-2,4),(-1,2,4)):
        ore(d,x+dx,y+dy,n,False)


def terrace(im,l,t,r,b):
    """Stepped sediment in the quarry, all edges facing south."""
    d=ImageDraw.Draw(im)
    for v in range(t,b,8):
        d.line((l,v,r,v),fill="#a06e55")
        for x in range(l+7*((v-t)//8%2),r-12,14):
            j=speckle(x,v)%4
            d.polygon([(x+1,v+6),(x,v+3),(x+3,v+1),(x+10,v),(x+13,v+3),
                       (x+10,v+7),(x+5,v+7)],fill=("#b98459","#cb915c","#bc865d","#bd875b")[j])
            d.line((x+1,v+3,x+3,v+1,x+10,v+1),fill="#dda570")
            if j==2:d.line((x+9,v+6,x+11,v+4),fill=POST)
    d.line((l,t,r,t),fill="#f0c28e",width=2)
    d.line((l,b,r,b),fill="#764d46",width=2)


def stoneworks(p):
    p.paving((0,0,63,63))
    p.land[p.fixed]="bluff"
    p.box("marl",(9,7,39,26),(44,7,58,18),(24,27,42,29),(43,18,49,29),(15,26,23,29),
          (50,19,58,29),(35,34,43,56),(44,34,60,56),(54,57,60,60))
    # Retain raised stone behind the workshops and steps on both sides
    # of the main exit into the pit.
    p.box("bluff",(35,27,43,27),(32,27,34,29),(25,27,30,29),(54,19,58,21),
          (50,30,60,32),(35,33,43,36),(54,18,57,18),(59,55,60,56))
    p.box("marl",(54,18,55,18),(54,19,54,21),(43,27,43,36),(49,27,49,36),
          (36,12,39,16),(42,57,43,57),(49,57,49,57))
    p.box("dirt",(35,46,38,48),(40,44,60,45),(40,47,48,54),(49,47,59,49),
          (54,54,57,59),(44,34,48,42))
    p.box("dirt",(35,37,60,56),(43,57,49,59),(54,57,60,60))
    p.box("bluff",(35,55,36,56),(55,59,59,60),(35,57,42,63),(50,57,53,63),(35,54,36,56))
    p.box("dirt",(35,54,36,56),(43,57,49,59))
    p.land[35:][p.dry[35:]]="dirt"
    p.box("garden",(9,7,35,11),(14,16,19,20),(23,16,29,20),
          (34,18,40,21),(15,25,33,26),(50,15,51,20),(54,22,55,27),(15,26,23,29))
    p.box("marl",(15,16,19,16),(25,18,27,19),(16,20,18,20),(36,18,37,18),
          (41,18,43,21),(44,17,49,20))
    p.box("promenade",(10,12,35,12),(23,21,29,21),(48,11,50,12))
    p.bed("mix",(10,11,12,11),(18,11,19,11),(25,11,27,11),(32,11,34,11),
          (14,17,15,18),(35,20,37,20),(50,15,51,16),(50,19,51,20),(30,25,32,26))
    p.hedge("white",(10,10,12,10),(18,10,19,10),(25,10,27,10),(20,20,21,20))
    p.hedge("hedge",(23,20,24,20),(28,20,29,20),(15,27,15,29))
    p.hedge("iron",(35,27,43,27),(43,28,43,39),(49,21,49,43),
            (39,40,43,40),(39,41,39,52))
    board(p,{(43,30)},"黑金炭坑　↓ 走下石阶，沿人行道往南。\n高架带下可以通行，请避开橙色支架。")
    def finish(im):
        d=ImageDraw.Draw(im)
        hills(im,p)
        terrace(im,136,85,650,108)
        terrace(im,705,67,939,85)
        terrace(im,21,119,105,156)
        terrace(im,803,481,971,507)
        stair(d,656,63,703,97)
        stair(d,704,517,783,548)
        # The stair sinks into a dark, timber-lined shaft; the last
        # step still sits on the five working southward exits.
        d.rectangle((693,945,792,1023),fill=BLACK,outline=INK)
        for x in (697,789):
            d.line((x,945,x,1023),fill=POST,width=6)
            d.line((x-1,945,x-1,1023),fill=GILT,width=2)
        for v in (955,981,1007):band(d,696,v,791,ROOFS["rye"])
        stair(d,704,929,783,967)
        for j in range(5):
            d.rectangle((704,968+j*4,783,971+j*4),fill=["#92796b","#7d675b","#5c5155","#433943",BLACK][j])
            d.line((704,971+j*4,783,971+j*4),fill=INK)
        for x in (688,784):
            for v in (987,1001):
                d.rectangle((x-5,v,x+20,v+8),fill=RUST,outline=INK)
                d.line((x-5,v+1,x+20,v+1),fill=GOLD)
        # Split the broad outer cliff into shelves and leave the gate visible.
        for x in (880,944):
            d.rounded_rectangle((x-3,556,x+19,587),3,fill=STEEL,outline=INK)
            d.rectangle((x,561,x+16,587),fill=INK)
            for j in range(562,575,6):d.line((x,j,x+16,j),fill=SHADOW,width=2)
        for v in range(192,240,6):
            d.line((112,v,158,v),fill="#e7c397",width=2)
            d.line((112,v+3,158,v+3),fill="#c49268")
        for u in (115,124,133,142,151):
            d.line((u,192,u,239),fill=POST)
            d.line((u+1,192,u+1,239),fill=IVORY)
        for v in (189,239):
            d.rectangle((112,v-2,159,v+2),fill=SILL,outline=POST)
        # The only west transfer is the middle square in the passage.
        d.rectangle((0,178,31,253),fill="#724e45",outline=SHADOW)
        d.rectangle((0,197,31,234),fill="#a37e5d")
        d.rectangle((0,208,31,223),fill=BLACK)
        for v in (193,226):band(d,0,v,31,ROOFS["rye"])
        for x,y in ((9,8),(11,7),(19,7),(26,7),(21,18),(56,18),(58,18),(36,29),(39,29),
                    (34,36),(56,60),(57,55),(59,60),(40,30),(27,28)):
            if p.fixed[y,x]:rubble(d,16*x+8,16*y+8)
        for x,y in ((42,46),(58,50),(60,43),(41,51),(50,46),(54,58),(56,55),(38,44)):
            # Scuffs beside the working trucks; nothing solid on the lane.
            u,v=x*16,y*16
            for j in range(0,15,4):
                for a in (0,10):
                    d.line((u+a,v+j,u+a+4,v+j-2),fill="#a78456",width=2)
        # Double gates between the municipal and loading areas.
        for a in (706,776):
            d.rectangle((a,550,a+4,593),fill=SHADOW,outline=EDGE)
            for v in range(551,591,7):
                d.line((a+1,v+4,a+3,v+1),fill=GOLD,width=2)
        route_marker(d,696,493)
    p.depth.insert(0,finish)


def hills(im,p):
    # Recessed plateaus. Each face spans two logical rows. Do not tile
    # the large unused corner south-west of the town with identical stones.
    from scipy import ndimage
    height,width=p.h,p.w
    hills=(p.land=="bluff")&p.fixed
    full=np.pad(hills,6,mode="edge")
    reach=ndimage.distance_transform_cdt(full,metric="taxicab")[6:-6,6:-6]
    trees=sprite("tree")
    groves=[sprite(uri("grove_"+k)) for k in ("beech","linden","alder","cedar")]
    ground=Image.new("RGBA",im.size)
    d=ImageDraw.Draw(ground)
    for y,x in zip(*np.nonzero(hills)):
        x,y=int(x),int(y)
        k=speckle(x,y,23)
        u,v=x*16,y*16
        lower=y>27 and x<=34
        rich=reach[y,x]>4 or x<12 and y<7 or (y<4 and reach[y,x]>=2)
        cap="fern" if rich else "marl" if lower else "dunes"
        ground.paste(surface(cap,k%8),(u,v))
        if rich and k%8==0:
            d.line((u+5,v+7,u+6,v+9,u+11,v+7),fill="#88ad50")
        if x<63 and not hills[y,x+1]:
            d.rectangle((u+8,v,u+15,v+15),fill="#a76f53")
            d.line((u+10,v,u+10,v+15),fill="#ebad74",width=2)
            d.line((u+15,v,u+15,v+15),fill="#73464a",width=2)
        if x and not hills[y,x-1]:
            d.rectangle((u,v,u+7,v+15),fill="#845548")
            d.line((u+5,v,u+5,v+15),fill="#d59b64",width=2)
            d.line((u,v,u,v+15),fill="#6d4441")
        if y and not hills[y-1,x]:
            d.rectangle((u,v,u+15,v+7),fill="#ad7750")
            d.line((u,v,u+15,v),fill="#714938",width=2)
            d.line((u,v+6,u+15,v+6),fill="#fad080",width=2)
    # Terraces break at valleys, not random rectangular patches.
    for y in range(1,height-1):
        mask=hills[y] & ~hills[y+1]
        spans=np.diff(np.r_[0,mask,0])
        for l,r in zip(np.where(spans>0)[0],np.where(spans<0)[0]):
            terrace(ground,int(l)*16,y*16-8,int(r)*16-1,y*16+15)
    terrace(ground,137,489,511,511)
    terrace(ground,522,485,683,510)
    for y0 in (35,43,53,60):
        pts=[(x*16,y0*16+(x%13-7)**2//2+round(21*np.sin(x*.29)))for x in range(35)]
        for (x,a),(r,b) in zip(pts,pts[1:]):
            terrace(ground,x,a,r,max(a,b)+14)
    # Native canopies with non-overlapping feet, clumped into pockets
    # on the upper shelves. The front row stays away from the road.
    for j in range(1,64,2):
        for i in range(0,64,2):
            if not hills[max(0,j-2):j+1,i:i+2].all() or reach[j,i]<2:continue
            if 33<=i<=61 and j>24:continue
            k=speckle(i//2,j//2,81)
            if i<34 and j>30 and (j%10 in (3,5) and k%5):continue
            if i>8 and j<6 and j>2 and k%3==0:continue
            if p.dry[max(0,j-2):j+1,i:i+2].any() or (i>=9 and j>=7 and i<58 and j<=29):continue
            if (i<10 or j<5 or i>58 or reach[j,i]>3) and k%13<10:
                cluster=speckle(i//8,j//6,39)%4
                tree=groves[cluster] if k%7<5 else trees if k%7==5 else groves[k%4]
                ground.alpha_composite(tree,(i*16,(j+1)*16-tree.height-k%4))
    ground.putalpha(Image.fromarray(np.repeat(np.repeat(hills.astype("uint8")*255,16,0),16,1)))
    im.alpha_composite(ground)


def workshops():
    # One dormitory along the northern wall, a single connected stairwell
    # above the real door, and windows facing away from the pit. This used
    # to be three independent roofs stacked in the same four columns.
    p=Image.new("RGBA",(64,91))
    stone(p,4,37,60,88,"sand")
    hip(p,0,13,63,39,ROOFS["teal"],True)
    for x in (10,26,42):
        for y in (48,69):window(p,x,y,10,10,flowers=y==69)
    p.save(FOLDER/"mine_lodging.png",optimize=True)
    p=Image.new("RGBA",(64,142))
    d=ImageDraw.Draw(p)
    stone(p,5,38,58,140,"grey")
    hip(p,0,3,63,41,ROOFS["slate"])
    for x in (10,26,42):
        window(p,x,16,10,10)
        for y in (52,76,100):window(p,x,y,10,10)
    for y in (68,92,116):band(d,4,y,59,ROOFS["teal"])
    p.save(FOLDER/"mine_silo.png",optimize=True)
    p=Image.new("RGBA",(128,88))
    d=ImageDraw.Draw(p)
    stone(p,5,36,122,86,"red")
    hip(p,1,11,126,37,ROOFS["teal"],True)
    for x in (10,32,54,76,98):
        glass(d,x,51,18,17)
        for j in range(3):d.line((x+1,71+j*3,x+16,71+j*3),fill=EDGE)
    for x in (20,84):
        stone(p,x,6,x+10,26,"sand")
        band(d,x-2,5,x+12,ROOFS["rust"])
    p.save(FOLDER/"mine_kilns.png",optimize=True)
    for name,c in (("door","rye"),("door_blue","blue")):
        p=Image.new("RGBA",(20,21))
        d=ImageDraw.Draw(p)
        ink,shade,mid,hi,cap=ROOFS[c]
        d.rectangle((0,0,19,20),fill=mid,outline=EDGE)
        glass(d,3,2,14,9)
        d.rectangle((3,13,16,18),fill=hi,outline=shade)
        d.rectangle((14,12,16,14),fill=GOLD,outline=ink)
        d.line((1,19,18,19),fill=IVORY)
        p.save(FOLDER/("mine_"+name+".png"),optimize=True)
