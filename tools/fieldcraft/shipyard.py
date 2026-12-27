"""Canalave. The bridge runs clear across all four trigger rows. Build
the suspension above the north rail. The lower gear housings and the
pier are deliberately below waist level. The central channel still leads
through the two actual, asymmetric moorings to the south bank."""
from PIL import Image,ImageDraw
import numpy as np

from . import marina,frontage,porches
from .tiles import surface,speckle
from .bungalows import FOLDER,uri,ROOFS,POST,SILL,GOLD,EDGE,IVORY
from .civic import glass

SALT="#f5fbeb"
IRON="#435069"
RUST="#a6543d"
BRONZE="#bc7754"
RIM="#ecaf69"
COOL="#6091a0"
MINT="#b0d6cf"
WARM="#bfad89"
GREEN="#417576"
BOLD="#344058"
CORAL="#d44e48"
TEAL="#3c888e"


def hatch(d,x,y,fil):
    d.ellipse((x-3,y-3,x+3,y+3),fill=fil,outline=BOLD)
    d.arc((x-2,y-2,x+2,y+2),180,270,fill=SALT)
    d.point((x+1,y+1),fill=RIM)


def lifering(d,x,y):
    d.ellipse((x-5,y-5,x+5,y+5),fill=RUST,outline=EDGE)
    d.ellipse((x-4,y-4,x+4,y+4),fill=IVORY)
    for dx,dy in ((3,0),(-3,0),(0,3),(0,-3)):
        d.rectangle((x+dx-1,y+dy-1,x+dx+1,y+dy+1),fill=CORAL)
    d.ellipse((x-2,y-2,x+2,y+2),fill=IRON)


def cabin(d,u,v,tone,passenger=False):
    ink,shade,tile,lit,ridge=ROOFS[tone]
    d.rounded_rectangle((u-14,v-3,u+14,v+26),3,fill=shade,outline=BOLD)
    d.rounded_rectangle((u-13,v,u+13,v+23),3,fill=SALT,outline=ink)
    glass(d,u-10,v+14,21,8)
    d.rounded_rectangle((u-14,v-5,u+14,v+13),4,fill=tile,outline=ink)
    d.line((u-11,v-4,u+10,v-4),fill=ridge)
    d.line((u-13,v-1,u-13,v+8),fill=lit)
    d.line((u+12,v-2,u+12,v+9),fill=shade,width=2)
    d.line((u-12,v+12,u+12,v+12),fill=shade,width=2)
    if passenger:
        for dx in (-9,9):d.rectangle((u+dx-1,v-1,u+dx+1,v+7),fill=lit)
        lifering(d,u,v+4)
    else:
        for dx in (-8,0,8):hatch(d,u+dx,v+4,lit)


def coaster(tone,role):
    p=Image.new("RGBA",(52,128))
    d=ImageDraw.Draw(p)
    ink,shade,tile,lit,ridge=ROOFS[tone]
    # A passenger launch has to leave room for the one-tile channel
    # down the right and the slip on the left. The bow is one tile wide.
    reach=role=="launch"
    u,v=26,8 if reach else 11
    for x in (1,4,47,50):
        for y in (31,48,64,84,102):
            if speckle(x,y,99)%4:d.line((x,y,x+1,y+2,x+1,y+7,x,y+9),fill="#98d6d6")
    d.ellipse((7,93,48,124),fill=(36,68,99,112))
    d.polygon([(26,v),(33,16),(44,31),(47,40),(47,106),(41,119),(11,119),(5,106),
               (5,40),(8,31),(19,16)],fill=shade,outline=IRON,width=2)
    d.polygon([(26,v+2),(42,32),(45,41),(44,105),(39,114),(13,114),(8,105),(7,41),(10,32)],
              fill=IVORY,outline=MINT,width=2)
    d.polygon([(26,17),(41,39),(41,103),(38,110),(15,110),(11,103),(11,39)],
              fill=SILL,outline=POST)
    for j in range(42,106,5):
        d.line((12,j,40,j),fill=BRONZE)
        d.line((12,j+1,40,j+1),fill="#edc18d")
    for x in (9,43):
        for y in (43,54,74,84,101):
            d.rectangle((x-1,y,x+1,y+4),fill=ink)
            d.line((x,y,x,y+3),fill=SALT)
    for dx in (-12,12):d.line((26,20,26+dx,37),fill=SALT)
    if role in ("launch","mail"):
        cabin(d,u,62,tone,True)
        d.rounded_rectangle((14,28,38,54),5,fill=IVORY,outline=IRON)
        for x in (16,32):
            glass(d,x,33,5,16)
        d.line((u,17,u,43),fill=EDGE,width=2)
        d.line((u-5,27,u+5,27),fill=EDGE,width=2)
        d.polygon([(u+1,17),(u+8,19),(u+1,22)],fill=CORAL,outline=POST)
        for x in (17,35):hatch(d,x,101,tile)
        d.rounded_rectangle((u-4,91,u+4,102),2,fill=IRON,outline=EDGE)
        d.ellipse((u-4,88,u+4,94),fill=CORAL,outline=IRON)
        d.line((u-2,90,u+2,90),fill=EDGE,width=2)
        if reach:
            d.line((9,90,9,101),fill=SILL,width=4)
            d.line((12,91,12,100),fill=GOLD,width=2)
    else:
        cabin(d,u,36,tone)
        if role=="freight":
            for j,c in enumerate(("teal","rye")):
                ink,shade,tile,lit,ridge=ROOFS[c]
                v=68+20*j
                d.rectangle((14,v,38,v+17),fill=shade,outline=EDGE)
                d.rectangle((15,v+1,37,v+12),fill=lit,outline=ink)
                for x in range(18,38,4):
                    d.line((x,v+2,x,v+11),fill=shade,width=2)
                    d.point((x+1,v+14),fill=IVORY)
        else:
            for x in (15,27):
                for y in (69,80,91):
                    d.rectangle((x,y,x+10,y+10),fill=BRONZE,outline=POST)
                    d.line((x+1,y+1,x+9,y+1,x+9,y+9),fill=RIM)
                    d.line((x+1,y+1,x+8,y+8),fill=RIM)
            d.line((26,64,26,79),fill=IRON,width=5)
            lifering(d,u,76)
        d.line((26,13,26,40),fill=IRON,width=2)
        d.line((20,19,32,19),fill=IRON,width=2)
        d.polygon([(27,11),(36,13),(27,16)],fill=CORAL,outline=POST)
    return p


def gear(d,x,y,r):
    d.ellipse((x-r+1,y-r+1,x+r+1,y+r+1),fill=EDGE)
    d.ellipse((x-r,y-r,x+r,y+r),fill=RIM,outline=POST)
    d.ellipse((x-r+2,y-r+2,x+r-2,y+r-2),fill=IRON,outline=BRONZE)
    for dx,dy in ((1,0),(0,1),(1,1),(-1,1)):
        n=r-2 if not dx*dy else r-3
        d.line((x-dx*n,y-dy*n,x+dx*n,y+dy*n),fill=SILL,width=2)
    hatch(d,x,y,GOLD)


def ironspan():
    p=Image.new("RGBA",(176,97))
    d=ImageDraw.Draw(p)
    for a in (1,-1):
        def beam(points):
            wire=[(88+x*a,y) for x,y in points]
            for w,c in [(5,IRON),(3,BRONZE),(1,RIM)]:d.line(wire,fill=c,width=w)
        # Paired girders. North rail and walkway share an axis.
        beam([(0,63),(11,62),(23,58),(38,47),(50,33)])
        beam([(50,34),(64,55),(76,72),(85,78)])
        for t,b in [(0,63),(12,62),(24,59),(36,49),(48,37),(64,56),(76,72)]:
            u=88+t*a
            d.line((u,b+2,u,88),fill=IRON,width=2)
            d.line((u,b+2,u,88),fill=COOL)
        u=88+52*a
        d.rectangle((u-14,71,u+14,92),fill=GREEN,outline=BOLD)
        d.rectangle((u-13,73,u+13,78),fill=MINT,outline=IRON)
        for dx in (-7,6):
            d.rectangle((u+dx-3,29,u+dx+3,80),fill=RUST,outline=EDGE)
            d.line((u+dx-1,30,u+dx-1,78),fill=RIM)
            for y in range(32,76,7):d.point((u+dx+1,y),fill=GOLD)
        for y in (43,58):
            beam([(52-6,y),(52+6,y+13)])
            beam([(52+6,y),(52-6,y+13)])
        for y in (40,55,70):
            d.rectangle((u-11,y,u+11,y+4),fill=BRONZE,outline=IRON)
            d.line((u-10,y+1,u+10,y+1),fill=RIM)
        d.rectangle((u-10,25,u+10,38),fill=GREEN,outline=IRON)
        gear(d,u,34,9)
        d.polygon([(u-13,26),(u-6,19),(u+6,19),(u+13,26)],fill=TEAL,outline=IRON)
        d.line((u-8,24,u+6,24),fill=MINT)
        d.line((u,4,u,20),fill=BOLD,width=2)
        d.polygon([(u+1,5),(u+13*a,9),(u+1,13)],fill=CORAL,outline=RUST)
        d.line((u+2*a,6,u+7*a,8),fill=IVORY)
    for x in range(6,176,9):d.rectangle((x,83,x+2,93),fill=COOL,outline=IRON)
    d.rectangle((2,82,173,86),fill=RUST,outline=EDGE)
    d.line((3,83,172,83),fill=RIM)
    d.rectangle((2,91,173,94),fill=BRONZE,outline=IRON)
    for u in (10,36,140,166):
        d.rectangle((u-3,79,u+3,94),fill=COOL,outline=BOLD)
        frontage.lamp(d,u,78)
    return p


LIBRARY="res://assets/platinum_native/library/quayside.png"


def create():
    from platinum_canalave_library import facade
    from platinum_layout import ROOT
    facade().save(ROOT/LIBRARY.removeprefix("res://"),optimize=True)
    for name,tone in [("launch","blue"),("freight","rust"),("mail","teal"),("tug","slate")]:
        coaster(tone,name).save(FOLDER/("harbour_"+name+".png"),optimize=True)
    ironspan().save(FOLDER/"harbour_span.png",optimize=True)


def quay_wall(d,x,t,b,side):
    # Retaining blocks along the actual bank, flags and mooring pins
    # at intervals. Keep the top ledge clear at the boarding steps.
    l,r=sorted([x,x+side*14])
    d.rectangle((l,t,r,b),fill=IRON)
    for y in range(t,b-3,11):
        n=min(b,y+10)
        d.rectangle((l+1,y+1,r-1,n),fill="#8d9997")
        d.rectangle((l+3,y+1,r-3,n-2),fill="#c8c9b6")
        d.line((l+4,y+2,r-4,y+2),fill=IVORY)
        d.line((x+side*2,y+2,x+side*2,n),fill="#7ba1aa")
    d.line((x+side*12,t,x+side*12,b),fill="#e7d8b0",width=2)


def walkway(d,x1,x2,y):
    for x in range(x1,x2+1,13):
        d.rectangle((x,y,x+3,y+10),fill=COOL,outline=IRON)
        d.line((x+1,y+1,x+1,y+6),fill=MINT)
    d.rectangle((x1,y+9,x2,y+12),fill=IRON)
    d.rectangle((x1,y,x2,y+4),fill=RUST,outline=IRON)
    d.line((x1+1,y+1,x2-2,y+1),fill=RIM)


def marker(d,x,y,c=TEAL):
    d.ellipse((x-6,y-2,x+6,y+2),fill=IRON)
    d.rectangle((x-4,y-13,x+4,y),fill=c,outline=BOLD)
    d.rectangle((x-3,y-8,x+3,y-4),fill=IVORY)
    d.rectangle((x-2,y-11,x,y-1),fill=(241,237,187))
    d.ellipse((x-5,y-15,x+5,y-10),fill=SALT,outline=IRON)
    d.line((x-2,y-13,x+3,y-13),fill=c)


def roadstead(d):
    for x,j in [(191,-1),(288,1)]:
        for a,b in [(160,297),(385,719),(768,859)]:
            if j==1 and a==385:b=767
            quay_wall(d,x,a,b,j)
        for y in (184,260,420,496,577,625,696,787,844):
            marker(d,x+8*j,y,CORAL if j<0 else TEAL)
        for y in (235,547,657,810):
            lifering(d,x+8*j,y)
    # Dock taper and bollards are outside the library path.
    for x,j in ((111,-1),(368,1)):
        quay_wall(d,x,96,158,j)
    for x,z,y in ((111,191,155),(288,368,155),(368,479,96),(32,111,96)):
        d.rectangle((x,y-2,z,y+4),fill="#afbeaf",outline=IRON)
        d.line((x+1,y,z-1,y),fill=IVORY)
        for u in range(x+6,z-4,18):
            d.line((u,y-1,u,y+3),fill="#758580")
    for x in (143,158,321,335):
        a=173 if x<200 else 306
        d.line((x,142,a,162),fill=EDGE,width=2)
        d.line((x,141,a,161),fill=IVORY)
        marker(d,a,163)
    # Wooden bench looks onto the two berths. Neither of its legs
    # covers the trainer or her companion in the next column.
    for y in (187,222):
        d.rounded_rectangle((337,y-13,350,y+14),2,fill=IRON)
        for i in (338,342,346):
            d.rectangle((i,y-12,i+2,y+12),fill=BRONZE)
            d.line((i,y-11,i,y+11),fill=RIM)
        for t in (y-9,y+10):d.line((337,t,350,t),fill=EDGE,width=2)


def bridge(d):
    # Piers occupy the two ends, never the sailor's cell at (11, 21).
    d.rectangle((190,297,290,391),fill=IRON,outline=EDGE)
    d.rectangle((181,304,299,367),fill=POST)
    for x in range(183,298,6):
        for j in (0,1):
            y=304+j*32
            d.rectangle((x,y,x+4,y+31),fill="#ba8057" if (x//6+j)%3 else "#c18a5f")
            d.line((x,y,x,y+31),fill="#e6b57f")
            d.line((x+1,y+2,x+3,y+2),fill=POST)
            d.point((x+2,y+29),fill=POST)
    for u in (178,237,297):
        d.rectangle((u,304,u+5,367),fill=COOL,outline=BOLD)
        d.line((u+1,306,u+1,365),fill=MINT)
        for v in (307,315,356,364):d.point((u+3,v),fill=GOLD)
    for y in (302,367):
        d.rectangle((186,y,294,y+3),fill=RIM,outline=POST)
        d.line((186,y+1,294,y+1),fill=IVORY)
    # Short nearside rail, low enough to leave all four lanes readable.
    walkway(d,193,287,369)
    for u in (201,278):
        gear(d,u,377,8)
    for u in (224,254):
        d.rectangle((u,369,u+3,385),fill=COOL,outline=IRON)
        d.point((u+1,376),fill=IVORY)
    d.rectangle((190,385,289,389),fill=GREEN,outline=BOLD)
    d.line((192,390,286,390),fill="#9edceb")
    for x in (174,305):
        d.line((x,306,x,365),fill="#9a9284",width=2)


def landing(d):
    # Both ends are low launch steps. Avoid a decorative rail on
    # either side from which players are allowed to use Surf.
    for x in (177,183,189,195,201,207,213,219):
        d.rectangle((x,720,x+5,767),fill=BRONZE,outline=POST)
        d.line((x+1,721,x+1,766),fill=RIM)
        for y in [723,763]:d.point((x+3,y),fill=EDGE)
    for a in (720,765):
        d.line((178,a,223,a),fill=BOLD,width=2)
        d.line((179,a,222,a),fill="#eab378")
    for x in (222,225):d.line((x,739,x,754),fill=RIM,width=2)
    for y in range(740,755,3):d.line((222,y,225,y),fill=POST)
    for y,k in ((762,CORAL),(816,TEAL)):
        d.line((229,y,185,y+19),fill=POST,width=3)
        d.line((229,y-1,185,y+18),fill=IVORY)
        marker(d,184,y+20,k)


def harbour(p):
    from .tiles import sprite
    library=sprite(LIBRARY)
    for rows in (p.art["p"],p.props):
        entry,=[row for row in rows if row[0]==LIBRARY]
        assert entry[1:3]==[5,15]
        entry[3]=[library.width//2,library.height+17]
    p.retire_sheet("bb56c07a","739461d6","ee3dafae","e3b498fb","c1e1977f",
                   "8b551d35","a5897af4","82080c79")
    top=[(2,0,29,5),(7,6,22,9),(12,10,17,18)]
    slips=[(15,41,15,41),(14,42,16,48),(14,50,16,56)]
    marina.embankment(p,top+slips)
    def add(key,x,y,cx,cy):
        item=[uri("harbour_"+key),x,y,[cx,cy]]
        p.additions.append(item)
        p.props.append(item)
    for row in [("tug",9,9,26,126),("mail",20,9,26,126),
                ("launch",15,48,26,128),("freight",15,56,26,122),
                ("span",15,18,96,96)]:add(*row)
    assert np.all(p.dry[19:23,11:19])
    p.lane(2,(13,46),(12,46),(8,46))
    p.square("plank",(11,45,13,47))
    # Walk around the capstan and between the two berth numbers.
    p.lane(1,(8,47),(8,52),(9,52))
    p.lane(1,(8,50),(4,50))
    p.lane(1,(8,49),(9,49))
    p.square("lawn",(2,58,5,59))
    p.lane(2,(2,59),(4,59),(4,62),(14,62),(14,60))
    p.sail((13,47),(13,49),(17,49),(17,42),(17,25),(12,25),(12,42),(12,45))
    p.sail((13,47),(12,49),(12,58),(14,60),(4,62),(3,58),(14,62),(15,60),(17,58),(17,49),(13,47))
    marina.board(p,[(12,23)],"水脉吊桥\n西岸是图书馆和道馆，乘船请到道馆南面的码头。")
    marina.board(p,[(10,49)],"南岸小径\n从木栈桥下水，绕过货船，在两棵树之间靠岸。")
    marina.board(p,[(10,52)],"去钢铁岛的客船就在北边，认准蓝顶的驾驶舱。")
    def paint(im):
        d=ImageDraw.Draw(im)
        roadstead(d)
        bridge(d)
        landing(d)
        # Clear the circular old base under the new fountain.
        for x,y in ((10,49),(10,52)):
            u,v=x*16+8,y*16+10
            d.ellipse((u-7,v-10,u+6,v+6),fill="#c5c9b8")
            porches.route_marker(d,u,v)
        marina.fountain(d,32,269)
        # Low terrace and track, including two sand steps at the real
        # surf landing. Leave the rest of the forest edge unbroken.
        for j in (60,61):
            for i in (14,15):im.paste(surface("shell",i+j),(i*16,j*16))
        for i in range(4,16):
            for j in (62,63):
                im.paste(surface("lawn",speckle(i,j,122)%8),(i*16,j*16))
        for t in range(18):
            x=226-8*t
            y=1005+speckle(t,4,13)%6
            for u in (x,x+3):d.ellipse((u,y,u+1,y+1),fill="#91ba84")
        for i in range(9):
            u=79+speckle(i,2,33)%6
            d.ellipse((u,943+i*7,u+2,944+i*7),fill="#8db883")
        for i in (14,15):
            d.line((i*16,959,i*16+15,959),fill="#cdedd5",width=2)
        # Flush paving inlay for the south route. A pair of guide lamps
        # frames the exit from the city at the bottom of the footpath.
        for x in (23,25):
            u=x*16+8
            d.rounded_rectangle((u-4,855,u+4,865),2,fill=COOL,outline=IRON)
            frontage.lamp(d,u,853)
        d.line((376,866,407,866),fill=RIM,width=2)
    p.depth.append(paint)
