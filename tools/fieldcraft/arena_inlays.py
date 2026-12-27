"""Floor markings that echo the local gym mechanism in each Unova chapter."""
import numpy as np
from .tiles import speckle
from .habitation import INK, PALE, GOLD
from .railway import number


def clay(p,pic,d):
    from .windbreaks import tree
    from .groves import floret
    for x in (1,3,27,29):
        for y in range(1,29,2):
            leaf=tree(p,x,y,False)
            pic.alpha_composite(leaf,(x*16-leaf.width//2,(y+1)*16-leaf.height))
    for x in (5,25):
        for y in range(1,24):
            if y in (4,9,15,21):continue
            k=speckle(x,y)
            if k%3==0:
                pic.alpha_composite(floret(3 if x==25 else 2,k%4+1),(16*x,y*16))
    for j,y in enumerate((128,256)):
        # Chalk player boxes inside the paired courts. These are flush
        # with the clay, leaving all showdowns and arrival tiles clear.
        for side in (0,1):
            x=176+side*115
            d.rounded_rectangle((x,y-29,x+27,y+28),4,outline="#eaa672")
            d.arc((x-7,y-21,x+36,y+21),-69 if side==0 else 111,69 if side==0 else 249,fill="#ffe1a4")
        for x in (154,342):
            d.ellipse((x-7,y-8,x+7,y+8),fill="#ae795a",outline="#866253")
            number(d,x,y,2-j,"#fff0c3")


def mine_index(d):
    # Numbers and tints correspond to the two coordinates of the lift
    # grid. The boss's platform keeps its own match circle.
    for i in range(6):
        for j in range(6):
            if (i,j)==(4,1):continue
            u,v=16*(6+10*i)+8,16*(7+11*j)+8
            t=("#78c4d9","#92d3a1","#e9bf72","#d89162","#c17681","#9f8aca")[i]
            d.rounded_rectangle((u-14,v-24,u+14,v-9),3,fill="#405367",outline="#28344b")
            d.line((u-10,v-22,u+10,v-22),fill=t)
            number(d,u-6,v-15,i+1,t)
            d.line((u,v-20,u,v-11),fill="#708297")
            number(d,u+6,v-15,6-j,PALE)


def lagoon(p,pic):
    from .estuaries import soundings,paint,PAD
    # The planks are the only walkable cells in this exhibit. Use their
    # shoreline to shade the basin before painting the moving lilies.
    wet=~p.dry
    h=soundings(p,np.pad(wet,PAD,mode="edge"))
    paint(pic,np.ones(h.shape,bool),h*.62+.35,0,0,river=True)


def guide_silk(d,loft):
    # Each shuttle runs between the two opposite sides of its cocoon.
    # Dyed fibres run behind the deck right up to its return chamber.
    ends=[(15,19,0,1),(9,12,-1,0)] if loft else [(4,13,0,-1),(6,4,0,-1)]
    for k,(x,y,dx,dy) in enumerate(ends):
        u,v=x*16+8,y*16+8
        def at(s,a):return u+dx*s+dy*a,v+dy*s+dx*a
        for i in (-2,-1,0,1,2):
            c=("#ac698b","#5aa6ae")[k] if i%2==0 else ("#6a567e","#3e778a")[k]
            d.line([at(a,i*(6+int(a/21))+int(3*np.sin(.07*a+i))) for a in range(171)],fill=c,width=2)
        for j in range(35,147,12):
            d.line([at(j,0),at(j-4,-4),at(j-1,0),at(j-4,4),at(j,0)],fill=("#f4cac0","#b9efdd")[k])


def soundcheck(d):
    # One embroidered pulse on the mat facing the live band.
    for u in (111,160):
        for s in range(-2,3):
            h=10-abs(s)*3
            a=u+s*3
            d.line((a,188-h,a,188+h),fill="#c17b9e",width=2)
    d.ellipse((122,174,150,202),fill="#5c405c",outline="#e48597",width=2)
    d.ellipse((125,177,147,199),outline="#b37492")
    for u in range(133,140,3):
        d.arc((u-6,181,u+4,194),275,75,fill="#a25b86")
    d.line((125,188,130,188,133,183,136,194,140,185,142,188,147,188),fill="#ffe0a4",width=2)
    for x in (47,226):
        for y in (80,131,188):
            d.line((x,y-6,x,y+6),fill=INK,width=4)
            d.line((x,y-5,x,y+4),fill="#ff9296",width=2)
            d.point((x,y+5),fill=GOLD)


def dragon_rise(d):
    # A brass turn is visible from the entrance, below the two lifts.
    for i,shade in ((1,"#4a3648"),(0,"#dc9c71")):
        for x in (278,295,312):
            d.line((x+5,744+i,x,750+i,x+5,756+i),fill=shade,width=2)
        for y in (803,821,839):
            d.line((362,y+4+i,368,y+i,374,y+4+i),fill=shade,width=2)


def bookplates(d):
    for x in (4,11):
        for j,y in enumerate((18,10,2)):
            u=x*16+31;v=y*16+11
            d.rectangle((u-12,v-5,u+12,v+3),fill="#623f40",outline="#4f3a37")
            # Number of vertical strokes matches the bay from the door.
            for l in range(j+1):
                a=u+4*l-2*j
                d.line((a,v-3,a,v+1),fill=GOLD,width=2)
    for y in (77,205,333,414):
        d.line((134,y,153,y),fill="#c68a54",width=2)
        d.line((133,y-2,153,y-2),fill="#f6ca80")
        d.polygon(((143,y-6),(149,y-1),(143,y+4),(137,y-1)),fill="#8e5244",outline="#fab96c")



def approach(d,mask,later,ports):
    # In either hangar the turbines are below the deck, not obstacles.
    # Flush lights follow the bends and converge at the runway markings.
    for y,x in zip(*np.where(mask)):
        x=int(x);y=int(y)
        if (x,y) in ports:continue
        u,v=x*16+8,y*16+8
        dy=1 if not mask[y+1,x] else -1 if not mask[y-1,x] else 0
        dx=1 if not mask[y,x+1] else -1 if not mask[y,x-1] else 0
        if not (dx and dy):continue
        a=u+4*dx;b=v+4*dy
        for w,c in ((4,"#465b77"),(2,"#dd9655")):
            d.line((a-6*dx,b,a,b,a,b-6*dy),fill=c,width=w)
        d.ellipse((a-1,b-1,a+1,b+1),fill="#ffefb4")
    x=11 if later else 15
    y=667 if later else 532
    u=x*16+8
    for s in (-1,1):
        a=u+14*s
        for j in range(4):
            b=y+j*11
            d.rectangle((a-2,b-1,a+2,b+6),fill="#4e627d",outline="#8b9eb4")
            d.line((a,b,a,b+4),fill="#abfdf3",width=2)
    for j in (0,13,26):
        b=y+9+j
        for i,c in ((2,"#476182"),(0,"#edf5dd")):
            d.line((u-6,b+i,u,b+i-5,u+6,b+i),fill=c,width=3)
    if later:
        # Protect the cul-de-sacs with striped tips. No arrows pointing
        # at a dead end or into a turbine.
        for x,y,s in ((18,10,1),(18,12,1),(11,8,0),(1,18,-1)):
            a=x*16+8;b=y*16+8
            for j in (-4,1,6):
                if s:d.line((a+3*s,b+j-5,a-2*s,b+j),fill="#c87950",width=2)
                else:d.line((a+j,b-2,a+j-4,b+3),fill="#c87950",width=2)


def menu(d):
    # Each table carries an individual place setting. Keep the element
    # glyphs on the switches and curtains visually distinct.
    for k,x in enumerate((5,18)):
        for i,y in enumerate((7,10,18,21,28,31,38)):
            u=x*16+15;v=y*16+3
            d.rectangle((u-12,v-5,u+12,v+4),fill="#ac7456")
            d.line((u-13,v-5,u+13,v-5),fill="#c38863")
            d.ellipse((u-7,v-6,u+7,v+4),fill="#ffe9bc",outline="#784749")
            d.ellipse((u-5,v-4,u+5,v+2),fill=("#d17739","#54936d","#e3b342")[(k+2*i)%3])
            d.line((u-3,v-2,u+1,v-3,u+3,v-1),fill="#fff3b9")
            d.point((u+1,v+1),fill="#9e5146")
            d.rectangle((u-11,v-5,u-8,v+1),fill="#71a9b9",outline=INK)
            d.line((u-10,v-4,u-9,v-4),fill="#dbf4e8")
            d.line((u+9,v-4,u+9,v+3),fill="#f4dea9")
            d.line((u+11,v-4,u+11,v+3),fill="#f4dea9")
