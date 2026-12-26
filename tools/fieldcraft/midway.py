"""The battle park. Heights refer to thresholds, not centres of the old models.
The ground, booths, market and five working entrances use one world grid.
"""
from math import cos,sin,pi,sqrt
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .bungalows import FOLDER,uri,hip,gable,IVORY,EDGE,POST,GOLD,SILL
from .civic import COLORS,star,glass,portal,lamp
from .spires import stone,band,vault,spire,lancet,vane
from . import marina
from .tiles import rail,sprite,speckle
from .porches import route_marker

# Original artwork z-sorted under the visitor as soon as they step out.
# [file key, left edge, base (exclusive), width, height]
STRUCTURES=(
    ("spire",42,18,224,288),("theatre",6,39,208,218),
    ("workshop",78,39,196,220),("keep",22,67,176,223),
    ("carousel",65,67,184,211)
)
INK="#354563"
SHINE="#fff5d8"
ORANGE="#ef9657"
SEAL="#b44053"
GILT="#fec05c"


def medallion(d,x,y,r,back=SEAL):
    for n,c in enumerate((INK,GOLD,SHINE,back)):
        a=r-n
        d.ellipse((x-a,y-a,x+a,y+a),fill=c)
    star(d,x,y)


def sash(d,x,t,h,color):
    ink,dark,mid,lit,hi=COLORS[color]
    d.polygon([(x-6,t),(x+6,t),(x+6,t+h),(x,t+h-5),(x-6,t+h)],fill=mid,outline=ink)
    d.line((x-4,t+2,x-4,t+h-5),fill=lit)
    d.line((x+4,t+2,x+4,t+h-5),fill=dark)
    d.line((x-4,t+h-9,x,t+h-12,x+4,t+h-9),fill=hi,width=2)
    star(d,x,t+11)
    d.line((x-8,t,x+8,t),fill=INK,width=3)
    d.line((x-8,t-1,x+8,t-1),fill=GOLD)


def lights(d,x,y,w,pitch,style):
    ink,dark,mid,lit,hi=COLORS[style]
    d.rectangle((x,y,x+w,y+7),fill=mid,outline=ink)
    for i in range(x+3,x+w-1,pitch):
        d.ellipse((i-2,y+2,i+2,y+6),fill=dark)
        d.rectangle((i-1,y+2,i+1,y+4),fill=hi)
        d.point((i,y+3),fill=SHINE)


def tower(p):
    d=ImageDraw.Draw(p)
    # The metal decks and their white guard rails are visible even
    # with the camera centred one step below the ground floor.
    for s in (-1,1):
        x=112+s*58
        stone(p,x-21,74,x+20,217,"indigo")
        hip(p,x-24,53,x+23,73,COLORS["rust"],True)
        vane(d,x-3,54,"blue")
        for y in (86,120,154):
            glass(d,x-14,y,27,19)
            band(d,x-19,y+21,x+18,COLORS["aqua"])
    stone(p,67,40,156,245,"grey")
    vault(p,112,43,32,48,"blue",True)
    d.line((112,0,112,12),fill=INK,width=3)
    d.line((111,1,111,10),fill=GOLD)
    for y in (49,90,131):
        for x in (77,96,115,134):
            glass(d,x,y+3,14,21)
            d.line((x+1,y+6,x+1,y+19),fill="#cefcff")
        band(d,63,y+26,160,COLORS["copper"])
        for x in range(67,158,8):
            d.line((x,y+31,x,y+35),fill=INK,width=3)
            d.line((x-1,y+31,x-1,y+34),fill=IVORY)
        band(d,64,y+35,159,COLORS["slate"])
    stone(p,8,188,215,284,"cream")
    hip(p,2,172,221,189,COLORS["rust"],True)
    # Side towers at x=42..44 & 53..55; no overhang at the two signs.
    for x in (27,196):
        stone(p,x-20,165,x+20,286,"grey")
        vault(p,x,167,17,22,"aqua",True)
        vane(d,x-4,149)
        for y in (175,205):
            glass(d,x-11,y,23,18)
            band(d,x-13,y+19,x+13,COLORS["blue"])
        sash(d,x,234,43,"rust")
        band(d,x-21,276,x+21,COLORS["slate"])
    for x in (57,166):
        glass(d,x-6,209,13,24)
        glass(d,x-6,243,13,26)
    stone(p,69,188,154,287,"red")
    gable(p,112,202,50,COLORS["rust"],height=29)
    medallion(d,112,198,16)
    lights(d,72,219,79,7,"copper")
    for x in (78,145):
        d.rectangle((x-4,227,x+4,283),fill=IVORY,outline=EDGE)
        d.line((x+2,228,x+2,281),fill=SILL,width=2)
        band(d,x-6,279,x+6,COLORS["copper"])
        lamp(d,x,245)
    portal(p,112,287,16,38,"copper",open_gate=False,door=True)
    for x in (99,122):
        d.rectangle((x,274,x+2,280),fill=GOLD,outline=POST)


def tier(d,cx,cy,w,h,high,style):
    ink,lo,mid,lit,bright=COLORS[style]
    for x in range(-w,w+1):
        offset=round(h*sqrt(1-(x/w)**2))
        c=lo if x<-.8*w or x>.65*w else lit if x<0 else mid
        d.line((cx+x,cy+offset,cx+x,cy+offset+high),fill=c)
        d.line((cx+x,cy+offset+high-3,cx+x,cy+offset+high),fill=lo)
        d.point((cx+x,cy+offset+high),fill=ink)
        if x%14==0:d.line((cx+x,cy+offset,cx+x,cy+offset+high-2),fill=bright)
    d.ellipse((cx-w,cy-h,cx+w,cy+h),fill=lit,outline=ink)


def theatre(p):
    d=ImageDraw.Draw(p)
    for y in (128,92):
        tier(d,98,y,95,48,39,"rose")
        for i in range(-4,5):
            x=98+i*19
            v=y+round(48*sqrt(1-(i*19/95)**2))+4
            glass(d,x-6,v+3,13,19,lit=i%2==0)
            d.line((x-7,v+26,x+7,v+26),fill=IVORY,width=2)
    tier(d,98,80,100-3,58,16,"rust")
    for s in range(0,360,15):
        a=s*pi/180
        x,y=98+round(92*cos(a)),82+round(56*sin(a))
        d.ellipse((x-3,y-3,x+3,y+3),fill=GOLD,outline=POST)
        d.rectangle((x-1,y-2,x+1,y),fill=SHINE)
    tier(d,98,68,80,50,13,"rose")
    for n,c in enumerate((IVORY,SEAL,IVORY,"#b84969","#864961","#a24762")):
        r,h=77-n*3,47-n*2
        d.ellipse((98-r,68-h,98+r,68+h),fill=c)
    for i in range(12):
        x=98+round(51*cos(pi*i/6))
        y=68+round(29*sin(pi*i/6))
        star(d,x,y)
    # Theatre marquee with a lit stage and tied-back crimson curtains.
    stone(p,70,44,126,83,"sand")
    d.rectangle((76,52,120,79),fill=INK,outline=EDGE)
    for sign in (-1,1):
        x=98+sign*21
        d.polygon([(x,52),(x-16*sign,52),(x-7*sign,69),(x-11*sign,77),(x,77)],
                  fill="#d74c5c",outline="#6e374a")
        d.line((x-2*sign,52,x-6*sign,68,x-3*sign,75),fill=ORANGE)
        d.line((x,68,x-7*sign,68),fill=GOLD,width=2)
    star(d,98,65)
    gable(p,98,51,34,COLORS["rose"],height=21)
    medallion(d,98,43,10)
    lights(d,68,81,60,6,"copper")
    medallion(d,98,149,16,INK)
    sash(d,65,166,38,"blue")
    sash(d,131,166,38,"blue")


def gear(d,x,y,r):
    for i in range(12):
        a=i*pi/6
        ux,uy=cos(a),sin(a)
        pts=[(x+round(ux*z-uy*b),y+round(uy*z+ux*b)) for b,z in ((-3,r-6),(-3,r),(3,r),(3,r-6))]
        d.polygon(pts,fill="#97b4bd",outline=EDGE)
    for a,c in ((r-4,EDGE),(r-5,IVORY),(r-6,"#9bbbc3"),(r-10,EDGE),(r-11,INK),(5,EDGE),(4,GOLD)):
        d.ellipse((x-a,y-a,x+a,y+a),fill=c)


def factory(p):
    d=ImageDraw.Draw(p)
    for x,h in ((41,12),(72,36),(157,21)):
        stone(p,x-9,h+4,x+10,125,"grey")
        for y in range(h+14,108,24):
            band(d,x-10,y,x+11,COLORS["rust"])
        band(d,x-12,h+5,x+13,COLORS["slate"])
        d.ellipse((x-12,h,x+13,h+8),fill=INK,outline=IVORY)
        d.line((x-6,h+3,x+7,h+3),fill=EDGE)
    stone(p,13,97,188,214,"grey")
    for x in (20,70,120):
        stone(p,x,63,x+53,122,"teal")
        hip(p,x-4,54,x+57,70,COLORS["teal"],True)
        for j in range(3):glass(d,x+7,78+j*12,40,9)
    hip(p,5,111,194,149,COLORS["blue"],True)
    for x in (39,86,133):
        d.ellipse((x-14,119,x+14,139),fill="#577f9a",outline=EDGE)
        d.ellipse((x-12,121,x+12,137),fill=INK,outline="#b3d9dc")
        for i in (-1,1):
            d.line((x-7,129+4*i,x+7,129-4*i),fill="#b0b5b7",width=3)
        d.ellipse((x-3,126,x+3,132),fill=GOLD,outline=POST)
    for x in (56,149):
        for i in range(4):
            d.line((x-3,154+i*14,x-3,209),fill=INK,width=9)
            d.line((x-4,154+i*14,x-4,209),fill="#92adb1",width=5)
            d.line((x-5,154+i*14,x-5,209),fill=IVORY)
            band(d,x-8,156+i*14,x+1,COLORS["slate"])
    for x in (31,72,117,161):
        glass(d,x,166,16,14)
        for y in range(186,203,4):
            d.line((x,y,x+15,y),fill=EDGE,width=2)
    stone(p,76,147,130,218,"indigo")
    d.rectangle((83,154,123,209),fill=INK,outline=EDGE)
    gear(d,103,182,22)
    lights(d,74,147,57,7,"teal")
    band(d,74,211,132,COLORS["blue"])



def castle(p):
    d=ImageDraw.Draw(p)
    for x in (38,137):
        stone(p,x-14,87,x+14,182,"grey")
        spire(p,x,83,18,46,"moss")
        vane(d,x,34,"rust")
        for j in (110,140):lancet(d,x,j,4,17,"blue")
    stone(p,56,48,119,167,"cream")
    for x in (70,88,106):
        lancet(d,x,88,5,25,"moss",True)
    spire(p,88,57,36,37,"teal")
    vane(d,88,19,"rust")
    hip(p,36,100,139,126,COLORS["moss"])
    stone(p,18,136,157,214,"cream")
    for x in range(24,156,16):
        stone(p,x,127,x+9,139,"cream")
    band(d,17,139,158,COLORS["copper"])
    for x in (27,148):
        stone(p,x-18,120,x+18,222,"sand")
        lancet(d,x,153,6,22,"rust",True)
        spire(p,x,120,23,56,"teal")
        sash(d,x,163,41,"teal")
        vane(d,x,60,"rust")
        for y in (153,208):
            band(d,x-19,y,x+19,COLORS["copper"])
    for x in (55,121):
        for y in (166,201):
            lancet(d,x,y,4,19,"teal",y<200)
    stone(p,67,117,108,220,"red")
    gable(p,88,124,26,COLORS["teal"],height=25)
    medallion(d,88,143,14,"#3b7771")
    for x in range(76,102,12):
        lancet(d,x,197,3,24,"rye",True)
    band(d,66,210,109,COLORS["copper"])


def arcade(p):
    d=ImageDraw.Draw(p)
    stone(p,15,117,168,207,"indigo")
    for x,h in ((45,64),(137,64),(92,34)):
        stone(p,x-17,h+20,x+17,159,"red")
        for a in (-9,0,9):
            glass(d,x+a-3,h+26,7,24,a!=0)
        vault(p,x,h+16,24,21,"copper" if x==92 else "blue",True)
        vane(d,x,h-11,"blue" if x==92 else "rust")
    for u in (25,158):
        stone(p,u-16,134,u+16,209,"sand")
        spire(p,u,131,19,43,"blue")
        for y in (143,171):glass(d,u-7,y,15,19,y==143)
        for y in (135,193):lights(d,u-18,y,36,6,"rose")
    # Bright radial blades give the arcade its silhouette. The operating
    # entrance remains on the west side of the building, outside the wheel.
    for x in range(45,137,12):
        d.rectangle((x,154,x+10,200),fill=SEAL if x%24==21 else GOLD,outline=POST)
        star(d,x+5,185)
    x,y=92,118
    for r,c in ((59,INK),(58,ORANGE),(55,IVORY),(53,"#9f4b37"),(46,GOLD),(44,INK)):
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    for n in range(16):
        a=n*22.5
        d.pieslice((x-42,y-42,x+42,y+42),a,a+22.5,fill=("#3978a7","#e5654e","#54ab97","#ebb84c")[n%4],outline=IVORY)
        dx,dy=cos(a*pi/180),sin(a*pi/180)
        u,v=x+round(50*dx),y+round(50*dy)
        d.ellipse((u-3,v-3,u+3,v+3),fill=GOLD,outline=POST)
        d.rectangle((u-1,v-2,u+1,v),fill=SHINE)
    medallion(d,x,y,18,INK)
    d.polygon([(x-9,56),(x,77),(x+9,56)],fill=GOLD,outline=POST)
    lights(d,40,197,104,6,"lilac")


def create():
    for (name,left,foot,w,h),draw in zip(STRUCTURES,(tower,theatre,factory,castle,arcade)):
        p=Image.new("RGBA",(w,h))
        draw(p)
        p.save(FOLDER/("frontier_"+name+".png"),optimize=True)


def roofline(p):
    p.retire_sheet("9c2e1ade","ba210f9a","6cc49b2b","72771429","34806e61","7a33700c","civic_sl")
    for name,left,foot,w,h in STRUCTURES:
        key=uri("frontier_"+name)
        i=left+w//32
        rec=[key,i,foot-1,[(i-left)*16+8,h]]
        p.additions.append(rec)
        p.props.append(rec)


def vestibule(d,x,y,facing,theme):
    """Side doors behind the actual pads; frame both walk-in lanes."""
    ink,dark,body,hi,shine=COLORS[theme]
    u=x*16+(0 if facing<0 else 16)
    v=y*16+16
    for step in range(-6,29):
        a=u+step*facing
        c=ink if step in (-6,28) else "#27273f" if step>3 else "#4b4b64"
        d.line((a,v-16,a,v+15),fill=c)
    for s in (-1,1):
        b=v+s*21
        l,r=sorted((u-facing*25,u+facing*28))
        d.rectangle((l,b-4,r,b+4),fill=body,outline=ink)
        d.line((l+1,b-3,r-1,b-3),fill=shine)
        for i in (-20,-5):
            a=u+i*facing
            d.rectangle((a-4,b-5,a+4,b+5),fill=dark,outline=EDGE)
            d.rectangle((a-3,b-4,a+3,b+1),fill=GOLD,outline=POST)
            d.line((a-2,b-3,a+2,b-3),fill=IVORY)
    for i in (7,11,15):
        a=u-i*facing
        d.line((a,v-16,a,v+15),fill=hi if i==7 else IVORY)
    for i in (0,14):
        a=u+i*facing
        d.line((a,v-16,a,v+15),fill="#776781",width=2)


def kiosk(im,x,y,facing,style):
    # Counters face inwards. Do not paint awning fabric over the attendant.
    d=ImageDraw.Draw(im)
    u=x*16+8
    v=y*16+8
    ink,lo,mid,hi,cap=COLORS[style]
    d.rounded_rectangle((u-23,v-23,u+23,v+23),4,fill=SILL,outline=POST)
    for j in range(-20,20,6):
        d.line((u-21,v+j,u+21,v+j),fill=IVORY)
    d.rectangle((u-11,v-9,u+11,v+15),fill="#866660",outline=EDGE)
    for dy in (-15,16):
        d.rectangle((u-22,v+dy-5,u+22,v+dy+5),fill=mid,outline=ink)
        d.line((u-20,v+dy-4,u+20,v+dy-4),fill=cap)
    for i in range(-20,21,8):
        d.rectangle((u+i-3,v-23,u+i+3,v-11),fill=IVORY if i%16==4 else hi,outline=lo)
    a=u+facing*16
    d.rectangle((a-6,v-12,a+6,v+17),fill=lo,outline=ink)
    d.rectangle((a-5,v-11,a+5,v+11),fill=IVORY,outline=POST)
    d.line((a-4,v-10,a-4,v+10),fill=SHINE)
    d.rectangle((a-3,v-8,a+3,v-3),fill=mid,outline=ink)
    d.rectangle((a-2,v+2,a+2,v+8),fill=GOLD,outline=POST)
    b=u-facing*17
    d.rectangle((b-4,v-9,b+4,v+13),fill=POST,outline=EDGE)
    for dy in (-7,0,7):
        d.rectangle((b-3,v+dy,b+3,v+dy+3),fill=hi,outline=lo)


def tabletop(im):
    d=ImageDraw.Draw(im)
    u,v=832,608
    d.rounded_rectangle((u-31,v-31,u+31,v+31),6,fill=POST,outline=EDGE)
    d.rounded_rectangle((u-29,v-30,u+29,v+24),4,fill="#b1c79d",outline=IVORY)
    d.rectangle((u-16,v-14,u+16,v+12),outline="#528ab7",width=3)
    for i in (-1,1):
        d.line((u-23,v+10*i,u+23,v+10*i),fill=IVORY,width=2)
    d.line((u,v-16,u,v+16),fill=SHINE,width=2)
    for x,y,s in ((0,-12,"rust"),(-20,-8,"rose"),(20,-8,"blue"),(-18,16,"moss"),(18,16,"copper")):
        h=14 if not x else 8
        d.rectangle((u+x-5,v+y-h,u+x+5,v+y+2),fill=IVORY,outline=EDGE)
        glass(d,u+x-2,v+y-4,5,5)
        spire(im,u+x,v+y-h,6,6,s)
    d.rectangle((u-8,v+18,u+8,v+26),fill=IVORY,outline=POST)
    d.line((u-4,v+21,u+4,v+21),fill=SILL)



def park(p):
    roofline(p)
    # Decorative stage wings and scenery beyond the rail are not shortcuts.
    land,_=ndimage.label(p.dry)
    live=land==land[18,48]
    assert all(live[y,x] or p.fixed[y,x] for x,y in p.ports|p.guests)
    p.paving((0,0,95,95))
    p.land[p.wet]="pool"
    p.reveal_water=True
    # One continuous apricot walk around the venue, cold stone bridges over
    # narrow canals. Each attraction has two walk-in rows and an access ramp.
    p.box("promenade",(18,34,77,35),(45,18,52,22),(48,21,49,33),
          (42,33,55,52),(36,34,37,58),(60,34,61,58),(30,45,67,46),
          (33,62,64,63),(36,57,61,64),(36,20,61,21))
    p.box("pavers",(18,34,23,35),(73,34,77,35),(33,62,36,63),(60,62,64,63),
          (42,36,55,44),(42,47,55,52))
    p.square("promenade",(24,34,72,35),(48,18,49,52),(36,36,37,58),(60,36,61,58),
             (36,57,61,58),(37,62,59,63),(30,45,67,46),(38,20,59,21))
    p.square("pavers",(19,34,23,35),(73,34,77,35),(33,62,36,63),(60,62,64,63),
             (42,36,43,44),(54,36,55,44),(42,40,55,41),(42,47,43,50),
             (54,47,55,50),(42,50,55,51),(47,36,49,44),(50,40,50,44),(44,47,53,47))
    # From either upper terrace the promenade returns to the nearest bridge;
    # an attendant has a bypass when standing in the centre of the path.
    p.square("promenade",(26,29,27,35),(70,29,71,35),(26,28,37,29),
             (60,28,71,29),(36,21,37,28),(60,21,61,28),
             (39,59,40,61),(57,59,58,61),(48,59,49,61),
             (26,36,27,40),(27,39,31,40),(70,36,71,40),(66,39,70,40),
             (30,41,31,52),(66,41,67,52),(31,51,37,52),(60,51,66,52))
    p.box("lawn",(42,48,45,49),(52,48,55,49),(43,59,46,61),(51,59,54,61))
    p.verge("lawn",(44,36,46,38),(44,42,46,44),(51,42,53,44))
    p.box("lawn",(42,14,44,19),(53,14,55,19),(44,14,53,17))
    for a,b in [(24,25),(72,73)]:
        p.bed("rose",(a,38,b,39))
    for a,b in [(34,35),(62,63)]:
        p.bed("mix",(a,24,b,25))
    p.bed("rose",(39,26,40,27),(57,26,58,27),(35,22,35,23),(62,22,62,23),
          (25,41,28,43),(69,41,72,43),(27,47,28,48),(69,47,70,48),
          (43,59,45,60),(52,59,54,60))
    p.boundary()
    p.arrows[:]=[a for a in p.arrows if a[1]==52]
    p.doors((48,17),(49,17),mat="slate")
    # A rail where a public path actually ends. The floor at each working
    # door, street, counter, footbridge and the statues remains unobstructed.
    rim=ndimage.binary_dilation(live)&~live&~p.wet&p.fixed
    def hedge(k,*rects):
        for l,t,r,b in rects:
            for j in range(t,b+1):
                for i in range(l,r+1):
                    if rim[j,i] and (i,j) not in p.reserved:p.fences[i,j]=k
    hedge("hedge",(20,14,77,32),(20,35,29,57),(68,35,77,57),
          (30,53,36,57),(61,53,67,57),(29,56,40,65),(57,56,67,65),
          (42,30,47,33),(50,30,55,33))
    hedge("white",(32,30,34,33),(63,30,65,33),(29,32,42,49),(55,32,68,49),
          (38,47,42,54),(55,47,59,54),(37,56,60,56),(37,65,60,65))
    # Fence callbacks above never place extra walls in the collision mask.
    for x in (46,47,50,51):
        for y in (48,49):p.fences.pop((x,y),None)
    marina.board(p,{(47,52),(50,52)},"南门　↓ 返回对战区\n沿中轴向北是对战塔。上层西侧为对战舞台，东侧为对战工厂。\n去城堡或轮盘，请从两侧的长桥绕到南花园。")
    p.linking([(48,18),(24,34),(72,34),(49,51),(37,62),(59,62),(36,27),(61,27)])
    grounds(p,live)
    arcades(p,live)
    p.depth.append(furnish)


def promenade(im,l,t,r,b,theme="blue"):
    # Arched span, thin bronze rails at the edges and stone paving.
    d=ImageDraw.Draw(im)
    u=l*16
    v=t*16
    length=r-l+1
    width=(b-t+1)*16
    for i in range(length):
        v0=v-max(0,min(i,2,length-1-i))
        for y in range(v0,v+width,8):
            d.rectangle((u+i*16,y,u+i*16+15,y+7),fill="#bdcacf",outline="#a2afb6")
            d.line((u+i*16+1,y+1,u+i*16+14,y+1),fill="#efecd8")
    for i in (0,length-2):
        for a in (3,9,15,21,27):
            dx=i*16+a
            d.line((u+dx,v,u+dx,v+width),fill="#7a8294")
            d.line((u+dx+1,v,u+dx+1,v+width),fill="#f0ead3")
    for y in (v-3,v+width-1):
        band(d,u,y,(r+1)*16-1,COLORS[theme])
        for x in range(u+1,(r+1)*16,16):
            d.rectangle((x,y-2,x+4,y+5),fill="#64748b",outline=INK)
            d.rectangle((x+1,y-2,x+3,y),fill=GOLD)


def column(d,x,y,theme):
    d.ellipse((x-12,y-10,x+12,y),fill="#739284")
    d.rectangle((x-10,y-11,x+10,y-3),fill="#c6cdb7",outline=INK)
    d.rectangle((x-7,y-33,x+7,y-9),fill="#93acaf",outline=INK)
    d.line((x-5,y-31,x-5,y-10),fill="#c4e5de",width=2)
    band(d,x-11,y-36,x+11,COLORS[theme])
    medallion(d,x,y-45,11,INK)


def furnish(im):
    d=ImageDraw.Draw(im)
    # The lower wing is not connected through the south gate. The two
    # bridges flank it and feed into the arcade and castle courtyard.
    for x in (42,55):
        marina.fountain(d,x*16+8,70*16+8)
    for x in (47,50):
        for y in (59,62):
            a,v=x*16+8,y*16+14
            d.rectangle((a-6,v-10,a+6,v),fill=SILL,outline=INK)
            d.line((a,v-42,a,v-6),fill=INK,width=5)
            d.line((a-1,v-41,a-1,v-9),fill=GOLD)
            d.ellipse((a-7,v-47,a+7,v-32),fill=GILT,outline=INK)
            d.ellipse((a-4,v-44,a+3,v-35),fill=SHINE)
            band(d,a-6,v-49,a+6,COLORS["teal"])
            d.line((a-5,v-30,a+5,v-30),fill=INK,width=3)
    for l,r in ((28,35),(38,41),(56,59),(62,69)):
        promenade(im,l,34,r,35,"teal")
    for l,r in ((32,35),(38,41),(56,59),(62,65)):
        promenade(im,l,45,r,46)
    for y in (23,24,25):
        for j in range(0,16,8):
            band(d,768,y*16+j,799,COLORS["aqua"])
    for x,y,i,c in ((19,34,-1,"rose"),(77,34,1,"blue"),(33,62,-1,"moss"),(64,62,1,"copper")):
        vestibule(d,x,y,i,c)
        for a in range(2,5):
            u=x*16+8-i*16*a
            v=y*16+16
            d.line((u-i*3,v-6,u+i*3,v,u-i*3,v+6),fill=COLORS[c][0],width=3)
            d.line((u-i*2,v-6,u+i*4,v,u-i*2,v+6),fill=IVORY)
    for x in (47,51):bronze(d,x*16,798,x==51)
    for x in (38,60):column(d,x*16,527,"copper")
    # The two gate notices are legible from the promenade.
    for x in (47,50):
        route_marker(d,x*16+8,841)
    for x,y,c in ((45,37,"moss"),(45,43,"blue"),(52,43,"rust")):
        kiosk(im,x,y,1 if x==45 else -1,c)
    tabletop(im)
    for x in (46,51):
        d.rounded_rectangle((16*x+1,529,16*x+14,542),radius=5,fill="#58854e",outline="#416052")
        star(d,16*x+8,536)
    # A threshold marks where players exit at the foot of the market.
    for j in range(4):
        u=768-2*j
        v=848+4*j
        d.rectangle((u,v,1567-u,v+3),fill="#9d7460",outline=POST)
        d.line((u+1,v,1566-u,v),fill=SHINE)
    stone(im,693,865,874,901,"sand")
    hip(im,684,854,883,877,COLORS["teal"])
    for u in (710,731,830,851):glass(d,u,885,12,9)

    medallion(d,784,883,11,INK)


def grounds(p,live):
    # Continuous rail along each ornamental basin. No partial rail turns
    # into a post beside a real walkway. The mirrored plans meet at x=49.
    for i,j in list(p.fences):
        if 29<=i<=68 and 29<=j<=56:
            del p.fences[i,j]
    extra=[]
    def mirror(a):
        l,t,r,b=a
        return a,(97-r,t,97-l,b)
    def row(kind,*rects):
        for r in rects:
            for l,t,x,b in mirror(r):
                for j in range(t,b+1):
                    for i in range(l,x+1):
                        if not live[j,i] and p.fixed[j,i] and not p.wet[j,i] and (i,j) not in p.reserved:
                            p.fences[i,j]=kind
    row("white",(29,33,35,33),(29,36,35,36),(32,41,32,44),(35,41,35,44),
        (32,47,32,50),(35,47,35,50),(38,41,38,44),(41,41,41,44),
        (39,47,39,55),(41,47,41,55),(38,56,48,56),(37,65,48,65))
    row("hedge",(32,37,35,39),(29,37,32,37),(40,36,41,39),(40,40,41,40),
        (41,36,41,40),(32,41,35,41),(32,50,35,50),(38,41,41,41),
        (38,48,38,55),(38,47,39,47),(38,53,39,55),(42,53,47,55),
        (42,23,47,23),(42,24,42,29),(42,29,47,29),(39,30,47,31),
        (42,32,47,32),(35,31,36,31),(29,30,34,30),(34,31,35,32))
    # The hedge traces the outside bends as a continuous run.
    for x,y in list(p.fences):
        if p.fences[x,y]=="hedge" and not any((x+a,y+b) in p.fences for a,b in ((0,-1),(1,0),(0,1),(-1,0))):
            extra.append((x,y))
    for x,y in extra:del p.fences[x,y]
    for a in ((42,24,47,28),(32,42,34,43),(33,48,34,49),(30,31,33,32),
              (38,42,40,43),(40,48,40,55),(42,53,47,55)):
        for r in mirror(a):p.box("garden",r)
    p.land[p.wet]="pool"
    p.bed("mix",(44,48,45,49),(52,48,53,49))
    # Green borders on both sides of the court. The two featured hedges,
    # solid narrow columns and fenced pools must be on blocked ground.
    for x in (44,53):
        assert np.all(p.fixed[24:29,x-1:x+3])
    for r in ((37,32,38,32),(59,32,60,32),(47,59,47,59),(50,59,50,59),
              (47,62,47,62),(50,62,50,62),(46,48,47,49),(50,48,51,49)):
        l,t,x,b=r
        assert np.all(p.fixed[t:b+1,l:x+1])
    # A continuation of the forest in the part below the visible stage.
    # Never add another tree on top of existing native roots.
    def details(im):
        d=ImageDraw.Draw(im)
        for t in (24,):
            for x in (45,53):
                # Star laurels as topiary, recessed within a boxed bed.
                u,v=x*16,(t+2)*16+7
                d.rounded_rectangle((u-32,v-38,u+31,v+38),5,fill="#b8996d",outline=POST,width=2)
                d.rounded_rectangle((u-30,v-36,u+29,v+36),4,fill="#f1cf8e",outline=IVORY)
                d.rounded_rectangle((u-26,v-32,u+25,v+32),3,fill="#87b755",outline="#437347")
                for i in (-1,1):
                    for j in range(6):
                        h=j*0.39-0.4
                        a=u+i*round(20*cos(h))
                        b=v+round(24*sin(h))
                        d.ellipse((a-4,b-5,a+4,b+5),fill="#31734b",outline="#315538")
                        d.line((a-2,b-3,a+1,b-2),fill="#bfe278",width=2)
                medallion(d,u,v-6,13,"#3c815d")
        for x in (32,38,56,62):
            for j in (44,47):
                for i in range(x,x+4):
                    if p.fixed[j,i] and not p.wet[j,i] and (i,j) not in p.fences:
                        im.alpha_composite(rail("hedge",10,0),(16*i,16*j))
        for x in range(0,96,2):
            for y in range(69,83,2):
                if y<72 and not (x<22 or x>76):continue
                if y<76 and 36<=x<=60:continue
                if not p.fixed[y,x:x+2].all() or np.any(p.wet[y-1:y+1,x:x+2]):continue
                im.alpha_composite(sprite("tree"),(x*16,(y+1)*16-48))
    p.depth.append(details)


def bronze(d,x,y,right):
    # The two plaques describe a catch. The statues stand on 2x2 plinths
    # flanking the exit instead of obscuring the two working gate tiles.
    s=-1 if right else 1
    dark="#315365"
    mid="#4e8b85"
    light="#95c3a4"
    def line(points,c,w=1):
        d.line([(x+i*s,y-v) for i,v in points],fill=c,width=w)
    def circle(i,v,r,c):
        a=x+i*s
        d.ellipse((a-r,y-v-r,a+r,y-v+r),fill=c,outline=dark)
    d.rounded_rectangle((x-14,y-15,x+13,y+1),2,fill=INK)
    d.rectangle((x-13,y-17,x+12,y-2),fill="#9eaaac",outline=EDGE)
    d.rectangle((x-7,y-11,x+6,y-4),fill=GOLD,outline=POST)
    for j in (-9,-7):d.line((x-5,y+j,x+3,y+j),fill=SILL)
    band(d,x-15,y-18,x+14,COLORS["slate"])
    for pts in [[(-11,17),(-8,18),(-2,28)],[(10,17),(7,18),(5,24),(-2,27)]]:
        line(pts,dark,6)
        line(pts,mid,3)
        line(pts,light)
    circle(-8,33,6,mid)
    line([(-5,27),(-1,36)],dark,11)
    line([(-5,27),(-1,36)],mid,8)
    line([(-2,28),(1,36)],light,2)
    circle(-1,43,7,mid)
    line([(-6,45),(-2,49),(7,45)],light,2)
    line([(1,35),(6,36),(11,42)],dark,5)
    line([(1,35),(6,36),(11,42)],light,2)
    circle(11,44,4,GOLD)
    line([(9,45),(11,46)],IVORY)



def arcades(p,live):
    """The last bends around the exhibition halls. Two formal lawns
    below the estate are seen through the white south fence only."""
    from .borders import daisies
    from .sidewalks import round_tree
    mask=ndimage.binary_dilation(live)&p.fixed&~p.wet
    for l,t,r,b,k in ((28,32,30,33,"white"),(30,31,30,31,"hedge"),
                      (35,30,36,30,"hedge"),(39,30,41,33,"hedge"),
                      (39,36,39,39,"hedge"),(29,39,32,40,"hedge"),
                      (28,44,29,46,"hedge"),(29,49,29,52,"hedge"),
                      (29,53,30,54,"hedge"),(31,54,32,57,"hedge"),
                      (41,50,42,50,"white")):
        for x in range(l,r+1):
            for i in (x,97-x):
                for j in range(t,b+1):
                    if mask[j,i] and (i,j) not in p.reserved:p.fences[i,j]=k
    # Backfill the inside of the corners as well as the first blocked
    # tile so the fence never breaks into diagonal, single-tile posts.
    for x,y in [(39,30),(40,30),(39,31),(40,31),(40,32),(41,32),(40,33),(41,33),
                (28,51),(28,52),(29,53),(29,54),(30,55),(32,58)]:
        for i in (x,97-x):
            if p.fixed[y,i] and not p.wet[y,i] and (i,y) not in p.reserved:p.fences[i,y]="hedge"
    def grove(im):
        d=ImageDraw.Draw(im)
        for x in (34,62):
            assert p.fixed[53:55,x:x+2].all()
            u,v=16*(x+1),16*54
            d.rounded_rectangle((u-16,v-15,u+15,v+15),5,fill="#bf9378",outline=POST)
            d.rounded_rectangle((u-15,v-14,u+14,v+12),4,fill="#9dc56a",outline=IVORY,width=2)
            round_tree(d,u,v-1,"juniper",4)
        # Single stumps left by the old hedge sweep. Clip every
        # arrangement to the actual root on the ground.
        for x,y in [(31,24),(24,32),(31,26),(32,27),(31,27)]:
            for i in (x,97-x):
                if not p.fixed[y,i] or (i,y) in p.reserved:continue
                daisies(d,i*16+8,y*16+8,0 if x%2 else 2)
        # Garden beyond the two lower ramps. Repeat the colors of
        # the castle and arcade, with a small flower star on the axis.
        assert not live[66:74,32:66].any()
        for x in (37,60):
            for i in range(3):
                round_tree(d,x*16+8,67*16+13+i*28,"bay",1 if i%2 else 3)
        for x in (42,55):
            u,v=x*16+8,70*16+8
            d.rounded_rectangle((u-46,v-51,u+45,v+46),9,fill="#b48868",outline="#80554b")
            d.rounded_rectangle((u-45,v-50,u+44,v+42),8,fill="#80bd69",outline="#f3d88f",width=3)
            for side in (-1,1):
                for dy in [-30,-14,2,18,30]:daisies(d,u+side*37,v+dy,2 if dy==2 else 3)
                for dx in [-19,-4,11,26]:daisies(d,u+dx,v+side*36,1 if x==42 else 0)
        for y in [67,71]:
            for u in [48*16-6,50*16+6]:
                round_tree(d,u,y*16+9,"juniper",1)
        medallion(d,49*16,69*16+9,15,"#497963")
        for x in range(328,1247,17):
            if 36*16<x<62*16:continue
            if p.fixed[66,x//16] and speckle(x,66,47)%3:daisies(d,x,66*16+11,3 if x%4 else 0)
    p.depth.append(grove)
