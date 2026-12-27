"""Tree silhouettes and wildflower colonies for the northern field maps.

The same chunk boundary can show three canopies. Keep a tree's crown
inside the original 32x48 silhouette and retain its two support cells.
"""
from functools import lru_cache
from math import sin, cos
from PIL import Image, ImageDraw

from .tiles import speckle
from .bungalows import FOLDER, uri

BRANCHES=("cedar","linden","beech","alder","spruce","frost","birch","fig","mango")
SPECIES={k:uri("grove_"+k) for k in BRANCHES}
WINTER={SPECIES[k] for k in ("spruce","frost","birch")}
# Dark outline, bounce, main tone, sunlit face, light and glints.
COLOR={
    "fig":   "224846 27534b 397657 56a260 77bf6a b0da80",
    "mango": "35483f 3f6849 668749 89b453 acc55a dbe47c",
    "cedar": "274b3c 285845 347555 519657 75b85e b0d86c",
    "linden":"344f40 356947 518d52 7cb355 a4d366 d2ed8b",
    "beech": "304e40 2d624b 498652 619f52 8dc75f b6dd76",
    "alder": "315548 2f7053 36855c 58aa64 84ce71 bcec8c",
    "spruce":"485f69 466965 679288 88ac9b b3c7c8 deeae6",
    "frost": "596d7d 617e85 83a3a5 a7bdbf c8dade f5faff",
    "birch": "708497 8aa0b2 a6b9c6 c2d4df d6e7ed f5fcff",
}


def foliage(key):
    conifer=key in ("cedar","spruce","frost")
    snow=key in ("birch","spruce","frost")
    seed=17+BRANCHES.index(key)*11
    ink,low,base,mid,leaf,light=["#"+s for s in COLOR[key].split()]
    pic=Image.new("RGBA",(32,48))
    d=ImageDraw.Draw(pic)
    d.ellipse((1,38,31,47),fill=(32,62,62,102) if not snow else (88,118,156,108))
    d.rectangle((12,31,19,45),outline=ink,fill="#76544b")
    d.line((14,38,14,43,10,45),fill="#b88361",width=2)
    d.line((17,37,17,44,21,45),fill=ink,width=2)
    if key in ("mango","fig"):
        # An umbrella crown. The fork and exposed roots stay above the
        # same two contact cells as the taller, narrow rainforest tree.
        for sign in (-1,1):
            u=15+sign*10
            d.line((15,39,u,26),fill=ink,width=5)
            d.line((14,39,u,26),fill="#956145",width=2)
            d.line((14,43,u,45),fill=ink,width=2)
        for i,(x,y,w,h) in enumerate([(8,30,8,7),(22,31,9,7),(15,30,8,8),
                                     (7,26,7,8),(24,24,7,8),(16,22,9,10),
                                     (7,20,6,5),(22,18,7,6),(14,17,7,7)]):
            if key=="fig":
                y-=max(0,(29-y)//2)
            tone=(low,base) if i<3 else (base,mid) if i<6 else (mid,leaf)
            d.ellipse((x-w,y-h,x+w,y+h),outline=ink,fill=tone[0])
            d.ellipse((x-w+1,y-h+1,x+w-2,y+2),fill=tone[1])
            for j in range(8):
                k=speckle(i,j,seed)
                u=x+(k%(w+1))-w//2
                v=y+(k//37%(h+1))-h//2
                d.line((u-1,v+1,u+1,v,u+2,v-2),fill=tone[0])
                d.line((u-2,v,u,v-1,u+1,v-3),fill=light if i>=5 else leaf)
        if key=="mango":
            for a,b in ((7,26),(21,30),(17,24),(25,23)):
                d.rectangle((a-1,b-1,a+1,b+2),fill="#7b6641")
                d.line((a,b-1,a,b+1),fill="#f1c860",width=2)
                d.point((a+1,b+1),fill="#e98f49")
    elif conifer:
        # Overlapping whorls. Separate the shaded and snow-loaded branches.
        pivot=15+(seed%3-1)
        for row,(top,bottom,width) in enumerate([(22,39,15),(15,33,13),(8,25,10),(3,18,7)]):
            x=pivot+row%2
            tips=[(x-width,bottom-1),(x-width+4,bottom-2),(x-width+6,bottom),
                  (x-3,bottom-1),(x,bottom+2),(x+3,bottom-1),(x+width-1,bottom)]
            d.polygon([(x,top-1),*tips],outline=ink,fill=low)
            for u in range(x-width+1,x+width-1):
                v=abs(u-x)
                h=bottom-top
                offset=int(v*(h-1)/width)
                a=top+offset
                k=speckle(u//2,row,seed)
                b=min(bottom-2,a+3+k%4)
                d.line((u,a,u,b),fill=base if u>x+2 else mid)
                d.line((u,a,u,min(b,a+2+k%3)),fill=mid if u>x+2 else leaf)
                if snow or k%3==1:d.line((u,a,u,min(b,a+int(snow))),fill=light if u<x+2 else leaf)
                if k%4==0:d.point((u,b+1),fill=base)
            for dx in (0,-3,3,-6,6,-10,10):
                if abs(dx)>width-3:continue
                a=x+dx
                y=bottom-4+int(speckle(row,dx+10,seed)%3)
                d.line((a-2,y,a,y-3,a+2,y), fill=base)
                d.line((a-2,y-1,a,y-4,a+2,y-1), fill=leaf if dx<2 else mid)
                d.point((a,y-3), fill=light if snow else mid)
        d.line((pivot+1,2,pivot+1,7),fill=leaf)
        d.point((pivot+1,3),fill=light)
    else:
        # A narrow-waisted edge, a rounded lower crown, and two unequal lobes.
        rise={"linden":1,"beech":0,"alder":4,"birch":2}[key]
        for i,(x,y,w,h) in enumerate([(15,33,10,8),(7,32,7,7),(23,32,8,7),
                        (14,29,8,8),(8,24,8,7),(22,23,8,8),(15,20,8,8),
                        (9,17,6,6),(20,15,7,6),(14,11,7,7)]):
            k=speckle(i,seed)
            x=min(31-w,max(w,x+int(k%5)-2))
            y+=int(k//4%3)-1+int(rise*(34-y)/23)
            edge=ink if i<4 else low
            c,dark=(base,low) if i<=2 else (mid,base) if i<=6 else (leaf,mid)
            sun=mid if i<=2 else leaf if i<=6 else light
            d.ellipse((x-w,y-h,x+w,y+h),fill=dark,outline=edge)
            d.ellipse((x-w+1,y-h+1,x+w-2,y+2),fill=c)
            for j,(dx,dy) in enumerate([(-4,-1),(-3,-4),(0,-2),(2,-4),(3,1),(-1,2),(5,-1)]):
                v=speckle(j,k)
                u=x+dx+int(v%2); b=y+dy
                d.line((u-2,b+1,u,b-1,u+1,b),fill=dark)
                if dx<3 or v%2:
                    d.line((u-2,b,u-1,b-1,u+1,b-1),fill=sun)
            for dx in range(-w+3,w-1,4):
                a,b=x+dx,y+h-3-(dx*dx)//w
                d.line((a-1,b,a+1,b-1),fill=c)
                d.point((a,b+1),fill=edge)
            if snow:
                d.line((x-3,y-h+3,x+1,y-h+3),fill=light)
                d.point((x+2,y-h+4),fill=light)
    if snow:
        d.ellipse((7,43,23,46),fill="#c9dce8")
        d.line((9,44,14,43,17,44),fill="#f6fbff")
    return pic


def create():
    FOLDER.mkdir(parents=True, exist_ok=True)
    for k in BRANCHES:foliage(k).save(FOLDER/("grove_"+k+".png"),optimize=True)


def grove(p,x,y,snow,maples,drift,fir):
    """Grow a few local species together on an irregular contour."""
    salt=p.salt
    q=speckle(x,y,salt)
    i=int((x+2.1*sin(y/4+salt%37)+1.75*cos(x/5+y/4))/10)
    j=int((y+1.8*sin(x/5)+1.5*cos(x/3+y/6))/9)
    v=speckle(i,j,salt)
    if snow:
        sets=((SPECIES["frost"],drift,SPECIES["birch"]),(SPECIES["spruce"],SPECIES["frost"],fir),
              (SPECIES["birch"],drift,SPECIES["spruce"]),(drift,SPECIES["frost"],fir))
    else:
        sets=((maples[0],SPECIES["beech"],SPECIES["linden"]),
              (SPECIES["beech"],SPECIES["alder"],maples[0]),
              (SPECIES["alder"],maples[1],SPECIES["beech"]),
              ("tree",SPECIES["linden"],maples[0]),
              (SPECIES["linden"],SPECIES["beech"],maples[0]))
        if p.id.removeprefix("sinnoh_") in {
            "203","205","208","210","211","214","215","225","227","forest",
            "eterna","celestic","route_210_north","route_211_east","spring","spring_path",
            "verity","valor","lake_verity_low_water","lake_valor_drained","valor_lakefront","verity_lakefront"}:
            sets=sets[:3]+((SPECIES["cedar"],maples[1],SPECIES["alder"]),)
    primary,secondary,accent=sets[v%len(sets)]
    return primary if q%11<8 else secondary if q%11<10 else accent

WILD={"forest","lost_tower_outside","verity_lakefront","windworks","great_marsh_1","great_marsh_2",
      "great_marsh_3","great_marsh_4","great_marsh_5","great_marsh_6","fuego_ironworks_outside",
      "pal_park","resolve","spring","twinleaf","sandgem","solaceon","valor_lakefront","acuity_lakefront","spear_pillar"}


def wild_border(plan):
    if plan.id.startswith(("b2_","bw_")):
        return plan.id[3:].isdecimal() or plan.id[3:] in ("aspertia","aspertia_lookout","floccesy","ranch","b2_zone_445","b2_zone_584","b2_zone_614","b2_zone_573","b2_zone_588","b2_zone_589","b2_zone_592","b2_zone_595","nuvema","accumula","white_forest","humilau","undella")
    if plan.id.startswith("kalos_"):
        from .woodland_routes import garden
        return garden(plan)
    if plan.id.startswith(("alola_","galar_","armor_","crown_","dream_","sinnoh_pass_","unova_pass_")):
        from .wayside import wild_path
        return wild_path(plan)
    if not plan.id.startswith("sinnoh_"):return False
    name=plan.id[len("sinnoh_"):]
    return name.isdecimal() or name.startswith("route_") or name in WILD


@lru_cache(None)
def floret(tone,form):
    """One leading flower and a few buds. Keep the outside pixels transparent."""
    patch=Image.new("RGBA",(16,16))
    d=ImageDraw.Draw(patch)
    petals=[("#c55969","#ff8983","#ffd0b3"),("#6366a5","#9690de","#ebddff"),
            ("#bc8344","#f6bd55","#ffed9f"),("#77ad9f","#daf4d5","#fffce2")][tone]
    for dx,dy in [(4,10),(9,9),(12,11)]:
        d.line((dx-2,dy,dx+1,dy+3,dx+3,dy-2), fill="#399165",width=2)
        d.line((dx-1,dy,dx+1,dy+2), fill="#afe87c")
    buds=([(5,8,3),(11,5,2),(11,11,2)],[(10,8,3),(4,10,2)],
          [(4,7,2),(11,9,2)],[(7,9,3),(12,4,1)],[(5,11,1),(11,9,1)],[])
    for x,y,r in buds[form]:
        d.line((x,y,x,y+3), fill="#568853")
        if r==1:
            d.rectangle((x,y-1,x+1,y),fill=petals[2])
            continue
        d.ellipse((x-r,y-r,x+r,y+r),fill=petals[0])
        d.ellipse((x-r+1,y-r,x+r-1,y+r-1),fill=petals[1])
        d.line((x-1,y-r,x+1,y-r), fill=petals[2])
        d.line((x-1,y,x+1,y),fill="#ffec91")
        d.point((x+1,y-1),fill="#fffbe1")
    return patch


def flowers(p,x,y,k):
    near=sum(p.accents.get((x+dx,y+dy)) in ("rose","iris","mix")
             for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)])
    n=speckle(x,y,p.salt)
    section=speckle((x+y//4)//7,(y+x//5)//7,p.salt)
    form=(0,1,3,3,0,2,4)[n%7] if near>=3 else (1,2,3,4,4,1,5,3,2)[n%9]
    if near==0:form=1
    hue={"rose":0,"iris":1,"mix":(0,2,3,0,2)[section%5]}[k]
    if n%9==2:hue=3
    return floret(hue,form)



def undergrowth(p,pic):
    """The blue used as backing for a row of crowns must stay out of clearings."""
    from .porches import TREES
    from .tiles import surface, sprite
    for name,x,y,(ax,ay) in p.props:
        if name not in TREES or name in WINTER or name.endswith(("snowtree.png","snow_fir.png")):continue
        width=sprite(name).width
        first=x+(8-ax)//16
        last=x+(8+width-ax-1)//16
        for i in range(first,last+1):
            if (i,y) in p.reserved or not p.fixed[y,i] or p.wet[y,i]:continue
            color=speckle(i,y,p.salt)
            tile=surface("fern",color%8)
            pic.paste(tile,(i*16,y*16))
            d=ImageDraw.Draw(pic)
            # The contact shadow is widest directly under the trunk.
            for j in range(2+(color%3)):
                u=i*16+2+(color//(7+j))%12
                v=y*16+10+(color//(3+j))%5
                d.line((u-1,v-1,u,v,u+2,v-2),fill="#40845c")
                d.point((u+1,v-2),fill="#aae77a")
