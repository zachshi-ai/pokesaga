"""Set moorings in open water and keep small plants over wet cells.
A sail can project above its keel, with the same depth rules as a tree.
"""
from functools import lru_cache
from .tiles import WET
from .furniture import PREFIX,stem

# Priority, half width of visible base, length of occupied centre line.
# The animated glints outside a buoy and the ends of a canoe's paddles
# don't add collision. Reeds and floating leaves part without blocking.
KINDS={"sail":(0,1,3), "canoe":(0,2,3), "mangrove":(1,1,3),
       "floe":(2,1,3), "buoy":(3,0,1), "lilies":(4,1,0),"reed":(5,0,0)}


def defer(p,key,x,y,blocking=True):
    if key in KINDS:
        p.waters.append((key,x,y,blocking))
        return True
    return False


@lru_cache(None)
def nearby(radius):
    return sorted((a*a+b*b,a,b) for a in range(-radius,radius+1) for b in range(-radius,radius+1)
                  if a*a+b*b<=radius**2)


def locate(p):
    if not p.waters:return
    from .plan import raw_prop,cells
    occupied=p.reserved|p.hard|p.fences.keys()|p.shores
    for a,b,c in getattr(p,"tide_pockets",[]):
        occupied.update(cells(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])))
        occupied.add(c)
    # A decorative marker never fills a one-square swimming channel.
    wet={(x,y) for y in range(1,p.h-1) for x in range(1,p.w-1) if p.terrain((x,y)) in WET}
    available=wet-occupied
    for name,x,y,solid in sorted(p.waters,key=lambda pin:KINDS[pin[0]][0]):
        rank,span,n=KINDS[name]
        if not solid and name=="floe":n=0
        for dist,dx,dy in nearby(6):
            u,v=x+dx,y+dy
            if (u,v) not in available:continue
            width=cells(u-span,v,u+span,v)
            if not width<=available:continue
            depth={"mangrove":3,"sail":2,"canoe":2,"buoy":1,"lilies":1,"reed":1}.get(name,0)
            if depth and cells(u-span,v-depth,u+span,v-1)&(p.reserved|p.cover):continue
            if name in ("sail","canoe","lilies","mangrove"):
                if not cells(u-span,v-1,u+span,v)<=wet:continue
            if n:
                # Leave passing room beside a solid centre.
                if not any((i,v) in available for i in (u-n//2-1,u+n//2+1)):continue
                p.hard.update(cells(u-n//2,v,u+n//2,v))
            if name=="sail":
                key=PREFIX+"marina/sail.png"
                p.sheets[key]=sail()
                row=[key,u,v,[27,49]]
            else:row=raw_prop("boat" if name=="canoe" else name,u,v)
            p.props.append(row)
            if n:p.cover.update(cells(u-span,v-depth,u+span,v))
            available-=width
            break
        else:p.problems.append(("no berth",name,x,y))


@lru_cache(None)
def sail():
    from .street_details import board,IRON,LIGHT,REED,BRASS,SEA,STRIPE,BERRY
    im,d=board(54,49)
    d.ellipse((1,36,52,48),fill="#306694")
    d.arc((1,37,51,48),20,165,fill=SEA[4])
    d.polygon([(2,33),(51,33),(45,44),(11,44)],fill=REED[1],outline=REED[0])
    d.polygon([(6,36),(50,34),(46,40),(10,41)],fill=REED[2])
    d.line((10,40,43,40,47,38),fill=STRIPE[4],width=2)
    d.ellipse((2,27,51,37),fill=REED[3],outline=IRON)
    d.ellipse((6,29,47,35),fill=REED[1],outline=BRASS[4])
    for i in (13,19,35,41):d.line((i,31,i,34),fill=REED[3],width=2)
    d.line((26,1,26,33),fill=REED[0],width=3)
    d.line((26,1,26,33),fill=BRASS[3])
    d.polygon([(27,1),(41,4),(27,7)],fill=BERRY[3],outline=BERRY[0])
    d.polygon([(24,4),(24,28),(4,28)],fill=STRIPE[3],outline=REED[0])
    d.polygon([(23,7),(22,22),(9,26)],fill=LIGHT)
    d.line((11,22,22,22),fill=SEA[3],width=2)
    d.polygon([(28,10),(28,28),(49,28)],fill=BERRY[2],outline=BERRY[0])
    d.polygon([(29,12),(29,23),(43,26)],fill=BERRY[3])
    d.line((31,20,37,20),fill=LIGHT,width=2)
    return im

# A walled pool, culvert or laboratory tank is never a launch point.
# Other pools include natural springs, the desert oasis and cave lakes.
CONTAINED={
    "pool":{"aether_conservation","alola_malie","alola_heahea","alola_konikoni","alola_hano",
            "alola_royal","alola_po","alola_altar","alola_poni_wormhole",
            "galar_circhester"},
    "canal":{"alola_royal","alola_po","galar_motostoke","galar_hammerlocke","galar_wyndon"},
    "water":{"alola_aether_conservation","alola_moone"},
}


def enclosed(p,k):
    return k in CONTAINED and p.id in CONTAINED[k]


@lru_cache(None)
def bank(k,base,edge,inner,v,enclosure):
    from PIL import ImageDraw
    from .tiles import joined,CORNERS,WATER
    if not enclosure:
        # An open bank has foam and sand right up to the grass.
        return joined("water" if k in ("pool","canal") else k,base,edge,inner,v,False)
    # Draw a light coping stone and a recessed inner face including
    # re-entrant corners. A flight of bridge paving sits above the coping.
    im=joined(k,k,0,0,v,False).copy()
    d=ImageDraw.Draw(im)
    lead,mid,cap,lip=("#474d68","#758699","#b3b9bf","#e9e4d2")
    if k=="pool":lead,mid,cap,lip="#695861","#a58c75","#d1b68c","#fff1c9"
    if k=="water":lead,mid,cap,lip="#526381","#8996ad","#b9cbd7","#f5fbfe"
    dark=WATER[k][3]
    for dist,col in enumerate((lead,lip,cap,mid,lead,dark)):
        for bit in (1,2,4,8):
            if edge&bit:
                if bit&5:
                    y=dist if bit==1 else 15-dist
                    d.line((0,y,15,y),fill=col)
                else:
                    x=dist if bit==8 else 15-dist
                    d.line((x,0,x,15),fill=col)
        for i,(bits,dx,dy) in enumerate(CORNERS):
            if inner & (1<<i) and not (edge&bits):
                a,b=dx*15,dy*15
                x,y=a+dist*(1-2*dx),b+dist*(1-2*dy)
                d.line((a,y,x,y,x,b),fill=col)
    for bit,line in ((1,(8,1,8,3)),(2,(12,8,14,8)),(4,(8,12,8,14)),(8,(1,8,3,8))):
        if edge&bit:d.line(line,fill=mid)
    if edge&1:
        d.line((6,5,9,5),fill=mid)
        d.line((6,6,9,6),fill=dark)
    return im


@lru_cache(None)
def spring(phase):
    """Sheltered foot bath. The stone inlet and steam use the field clock."""
    from .street_details import board,BRASS,IRON,FLINT,LIGHT
    from math import cos,sin,tau
    im,d=board(80,45)
    shade,deep,grey,silver,snow=("#47475b","#626579","#969799","#c9beb1","#f6ecda")
    d.rounded_rectangle((0,13,79,44),radius=5,fill=shade)
    d.rounded_rectangle((2,14,77,42),radius=5,fill=grey)
    d.rounded_rectangle((4,17,75,41),radius=7,fill="#297483",outline=deep)
    d.rounded_rectangle((6,19,73,39),radius=5,fill="#3a9eaa")
    d.rounded_rectangle((9,22,70,36),radius=6,fill="#61c3c1")
    for i in range(10):
        dx=round(2*cos(tau*(phase+i)/8))
        x,y=(i*19)%55+10+dx,(i*11)%14+22
        d.line((x,y,x+3,y,x+4,y-1,x+7,y-1),fill="#a1ece0" if i%2 else "#46adad")
    for i in range(3):
        r=((phase+3*i)%8)+4
        d.arc((39-r*2,25-r,39+r*2,25+r),6,177,fill="#84dacf" if r>8 else "#daf8d8")
    def boulder(x,y,r,h):
        d.ellipse((x-r,y-h,x+r,y+h),fill=deep,outline=shade)
        d.ellipse((x-r+1,y-h,x+r-1,y+h-2),fill=grey,outline=shade)
        d.ellipse((x-r+2,y-h+1,x+r-2,y),fill=silver)
        d.line((x-r+3,y-h+2,x+1,y-h+2),fill=snow)
        d.point((x+r-2,y+1),fill=deep)
    for x,r,h in ((7,6,4),(16,5,5),(26,6,4),(39,10,7),(53,6,5),(64,7,4),(73,4,4)):
        boulder(x,15,r,h)
    for x in (4,75):
        boulder(x,21,4,5)
        boulder(x,29,4,5)
        boulder(x,36,4,4)
    for x in range(5,79,10):boulder(x if x<75 else 74,41,5,3)
    # Copper pipe with a dark bore and a lip of sparkling water.
    d.rounded_rectangle((34,11,44,19),radius=3,fill=BRASS[2],outline=IRON)
    d.rounded_rectangle((35,14,43,20),radius=2,fill=BRASS[4],outline=BRASS[0])
    d.rectangle((36,16,42,19),fill=IRON)
    d.polygon([(37,17),(41,17),(43,25),(35,25)],fill="#84daf0")
    for i in range(3):
        y=18+(phase+3*i)%7
        d.line((37+i*2,y,37+i*2,y+1),fill=LIGHT)
    for k in range(5):
        x=35+(k*11+phase)%10
        y=25-(phase+k)%3
        d.rectangle((x,y,x+1,y+1),fill="#defff5")
    # Narrow, translucent curls rise at different speeds and heights.
    for i,x in enumerate((12,23,49,59,67)):
        y=29+i%2*5
        for j in range(23):
            t=(j+phase*3+5*i)%24
            if t>15:continue
            a=x+round(1.9*cos(tau*(j-phase+i)/14))
            alpha=min(138,18*(16-t),6*(25-j))
            d.line((a-1,y-j,a+1,y-j),fill=(238,252,255,alpha//2))
            d.point((a,y-j),fill=(245,255,254,alpha))
    return im


def bath(p):
    if p.id!="galar_circhester":return
    paths=[PREFIX+"spa/seep_"+str(i)+".png" for i in range(8)]
    for i,path in enumerate(paths):p.sheets[path]=spring(i)
    p.props.append([paths[0],13,15,[40,45]])
    p.data["hoenn_art"].setdefault("prop_cycles",{})[paths[0]]=paths
