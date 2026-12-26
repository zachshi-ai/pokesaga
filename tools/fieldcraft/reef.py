"""The bay, four separate swim passages, and a stepped ruin on the survey grid.

The water hole and torch colours match at both ends. A landing always has
an unoccupied cell before the next threshold, including the return direction.
"""
from functools import lru_cache
from math import sin,cos,tau
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .districts import district
from .tiles import sprite,speckle

SITES=[(33,20),(18,34),(48,34),(33,52)]
LIGHT=["#f1cc78","#a8e1aa","#ff9d82","#86def1"]
FACES=["北","西","东","南"]


def depths(start,end=None):
    def decorate(fn):
        for era in ["bw","b2"]:
            names=" ".join(era+"_zone_"+str(i) for i in range(start,(end or start)+1))
            district(era,names,base="slate",yards=False)(fn)
        return fn
    return decorate


def redirect(p,w,at):
    old=tuple(w["at"])
    if old==at:return
    if at in p.reserved or not (p.wet[at[1],at[0]] or p.dry[at[1],at[0]]):
        raise ValueError((p.id,"shaft",at))
    for index in (p.ports,p.reserved,p.targets):
        index.discard(old)
        index.add(at)
    w["at"]=list(at)


def foam(pic,x,y,tint,up=False):
    u,v=16*x+8,16*y+8
    d=ImageDraw.Draw(pic)
    for r,c in ((23,"#3a78a1"),(21,"#438fae"),(19,"#2d668c"),(16,"#214e81"),(13,"#153a67"),(9,"#0d2855")):
        d.ellipse((u-r,v-r*2//3,u+r,v+r*2//3),fill=c)
    for i in range(5):
        for r in (18,22):
            a=i*72+r*2
            d.arc((u-r,v-r*2//3,u+r,v+r*2//3),a,a+42,fill="#afede9" if r==18 else "#65c3cb",width=2)
        a=.9+i*tau/5
        px=u+round(cos(a)*15)
        py=v+round(sin(a)*10)
        d.ellipse((px-1,py-1,px+1,py+1),fill=tint)
    dy=-1 if up else 1
    for b in (-3,2):
        d.line([(u-5,v+dy*(b-2)),(u,v+dy*(b+2)),(u+5,v+dy*(b-2))],fill=tint,width=2)
    for a,b,r in [(-14,-8,2),(12,-16,2),(9,-12,1),(-16,-15,1),(15,-19,1)]:
        d.ellipse((u+a-r,v+b-r,u+a+r,v+b+r),outline="#c5f5ef")


def bay_edge(p):
    """Fill the blue printed gap next to route 13 and route 21 with the
    island's own sea chip. Do not modify the sea wall or remove reefs."""
    def fill(pic):
        key,x,y=p.art["scene"]
        field=Image.new("RGBA",pic.size)
        field.alpha_composite(sprite(key),(x,y))
        mask=np.asarray(field)[:,:,3]==0
        painted=np.asarray(pic)[:,:,3]>0
        a=np.array(pic)
        sea=field.crop((38*16,21*16,40*16,23*16))
        # Where the sea has been clipped all the way to the edge the
        # silhouette behind the boulders should still continue.
        if sea.getchannel("A").getextrema()[0]<255:
            sea=field.crop((33*16,22*16,35*16,24*16))
        assert sea.getchannel("A").getextrema()[0]==255
        tile=np.tile(np.asarray(sea),((p.h+1)//2,(p.w+1)//2,1))[:pic.height,:pic.width]
        a[mask&~painted]=tile[mask&~painted]
        pic.paste(Image.fromarray(a))
    p.depth.append(fill)


@depths(240)
def bay(p):
    from .tideways import swimmers
    swimmers(p)
    p.lane(2,(0,48),(6,48))
    p.existing((0,0,63,63))
    if p.region=="b2":
        from .tidepools import bay_approach
        bay_approach(p)
    p.sail((0,48),(0,51),(33,53),(49,34),(33,21),(18,35))
    if p.region=="b2":
        p.lane(2,(14,6),(14,10))
        p.linking([(14,7),(14,9)])
    bay_edge(p)
    from .districts import notice
    notice(p,20,54,"涟漪湾潮汐观测点　向北能看到西侧潜水点，往东是南侧潜水点。四处水穴都通往海底遗迹。")
    p.data["street_plan"]=1
    p.data["street_disjoint"]=True
    for w in p.warps:
        if w.get("source_warp")!="dive":continue
        i=SITES.index(tuple(w["at"]))
        assert w["to"]["map"].endswith("_"+str(241+i))
        w["to"].update(at=[25,15],surf_arrival=True,unova_dive=True)
    def holes(pic):
        for i,(x,y) in enumerate(SITES):
            if not p.wet[y-1:y+2,x-1:x+2].all():raise ValueError((p.id,x,y))
            foam(pic,x,y,LIGHT[i])
    p.depth.append(holes)


def stair(pic,x,y,c,up,*,gate=False):
    u=x*16
    v=y*16
    d=ImageDraw.Draw(pic)
    d.rectangle((u-1,v-1,u+16,v+15),fill="#172b44",outline="#6a97a6")
    for j in range(4):
        line=v+(4*j if up else 12-4*j)
        d.rectangle((u+1,line,u+14,line+2),fill="#597c94" if j<2 else "#628e9f")
        d.line((u+1,line,u+14,line),fill=c)
    for a in (u-4,u+14):
        d.rectangle((a,v-4,a+5,v+13),fill="#475172",outline="#242e50")
        d.line((a+1,v,a+1,v+11),fill="#6591a4")
        d.rectangle((a-1,v-7,a+6,v-1),fill="#58768c",outline="#1c3453")
        d.rectangle((a+1,v-6,a+4,v-3),fill=c)
    if gate:
        d.line((u-2,v-10,u+17,v-10),fill="#222842",width=5)
        d.line((u-2,v-11,u+17,v-11),fill=c,width=2)
    d.rectangle((u+3,v+2,u+12,v+12),fill="#263756")
    s=1 if up else -1
    d.line([(u+4,v+7+2*s),(u+8,v+7-2*s),(u+11,v+7+2*s)],fill=c,width=2)


def frond(d,a,b,seed):
    green=("#57a780","#388688","#316d74")[seed%3]
    for dx in (-5,0,4):
        top=b-5-((seed+dx)%7)
        d.line([(a,b),(a+dx,b-5),(a+dx//2,top),(a+dx,top-3)],fill="#163e54",width=3)
        d.line([(a,b),(a+dx,b-5),(a+dx//2,top),(a+dx,top-3)],fill=green,width=2)
        d.point((a+dx,top-3),fill="#a4d6aa")


@depths(241,244)
def tunnel(p):
    i=int(p.id[-3:])-241
    p.data["name"]="海底遗迹·"+FACES[i]+"水道"
    p.data["unova_shaft"]=i+1
    p.data["spawn"]=[25,15]
    p.data["street_plan"]=1
    p.data["street_shores"]=[[25,15]]
    p.data["street_disjoint"]=True
    for w in p.warps:
        if w.get("source_warp")=="surface":
            redirect(p,w,(26,15))
            x,y=SITES[i]
            w["to"].update(at=[x,y+1],surf_arrival=True)
    p.sail((25,15),(19,8),(11,12),(10,12),(11,17),(19,22),(25,15))
    def sea(pic):
        tint=LIGHT[i]
        # A current curls around the central ruin. Readable limestone
        # edges follow every passable swimming cell, never the scene crop.
        deep=Image.new("RGBA",pic.size,"#132945")
        d=ImageDraw.Draw(deep)
        near=ndimage.distance_transform_edt(~p.wet)
        depth=ndimage.distance_transform_edt(p.wet)
        # A small outcrop supports each group of fronds. Keep the
        # deepest part of the channel quiet, free of floating stems.
        for a,b in [(6,15),(12,5),(11,23),(21,4),(21,27),(28,10),(27,22),(16,15)]:
            u,v=a*16,b*16
            salt=speckle(a,b,i)
            for k in (-1,0,1):
                x=u+13*k
                y=v+5*abs(k)
                r=9+(salt+3*k)%8
                d.ellipse((x-r,y-r+3,x+r,y+r),fill="#18394f",outline="#102640")
                d.arc((x-r,y-r+4,x+r,y+r),190,319,fill="#395b68",width=2)
                frond(d,x,y,salt+k)
                d.line((x-6,y+1,x+4,y+1),fill="#3d6674",width=2)
        for y in range(p.h):
            for x in range(p.w):
                u,v=16*x,16*y
                s=speckle(x,y,241+i)
                if p.wet[y,x]:
                    d.rectangle((u,v,u+15,v+15),fill="#347a91" if depth[y,x]<=1 else "#286b87" if depth[y,x]<=2 else "#245e82")
                    for j in range(3):
                        a,b=u+(s//(j+1))%13,v+((s+5*j)%15)
                        d.line((a,b,a+2,b),fill="#35728d")
                    if s%8==1:d.arc((u+1,v+2,u+9,v+10),160,325,fill="#5296a8")
                    continue
                if near[y,x]<2.1:
                    d.rectangle((u,v,u+15,v+15),fill="#274c61",outline="#233d5a")
                    if s%7 in (0,1):
                        d.rectangle((u+2,v+2,u+13,v+13),fill="#355d6d",outline="#528083")
                        d.rectangle((u+5,v+5,u+10,v+10),outline="#30546e")
                    if s%11==2:frond(d,u+8,v+13,s)
                elif s%11==0:d.line((u+7,v+8,u+11,v+7),fill="#1b3f59")
        for y,x in zip(*np.nonzero(p.wet)):
            x,y=int(x),int(y)
            u,v=x*16,y*16
            for dx,dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                if p.wet[y+dy,x+dx]:continue
                for k,c in enumerate(("#0e2d4c","#568e95","#40828a","#275c76")):
                    a=u+8+dx*((7 if dx>0 else 8)-k)
                    b=v+8+dy*((7 if dy>0 else 8)-k)
                    d.line((a-8*abs(dy),b-8*abs(dx),a+7*abs(dy),b+7*abs(dx)),fill=c)
        # One marker in the colour of this water hole at each fork.
        for x,y in ((19,7),(19,22),(13,13),(14,17)):
            u,v=16*x+8,16*y+8
            d.polygon([(u-6,v),(u-1,v-4),(u+4,v-4),(u,v),(u+4,v+4),(u-1,v+4)],
                      fill=tint,outline="#356885")
        for x,y in ((10,9),(13,9),(16,13),(16,17)):
            u,v=16*x+8,16*y
            d.rectangle((u-6,v,u+6,v+23),fill="#39587a",outline="#173753")
            d.line((u-3,v,u-3,v+22),fill="#64979e",width=2)
            d.rectangle((u-8,v-2,u+8,v+8),fill="#528591",outline="#1a3051")
            d.rectangle((u-4,v,u+4,v+6),fill=tint,outline="#2c526d")
        stair(deep,10,11,tint,True,gate=True)
        foam(deep,26,15,tint,True)
        pic.paste(deep)
    p.depth.append(sea)



# Successive floors use a different glazed stone band. Walls always have a
# dark foot and pale cap. Floors are quieter, so the stair colours carry.
PALETTES=[
    ("#184564","#276384","#396888","#457994","#79afaa","#f3d781"),
    ("#1d4756","#327077","#407d7d","#498686","#98bca1","#bce596"),
    ("#383e62","#505781","#5a6387","#68698e","#baacc6","#f4a483"),
    ("#493751","#694966","#855c72","#935d74","#d39783","#ffe088"),
]


@lru_cache(None)
def slab(level,opened,sides,variant):
    foot,base,mid,face,light,gold=PALETTES[level]
    tile=Image.new("RGB",(16,16),mid)
    d=ImageDraw.Draw(tile)
    ink="#14263e" if level<=1 else "#21213a"
    if opened:
        tile.paste(face,(0,0,16,16))
        d.line([(0,15),(0,0),(15,0)],fill=mid)
        if variant==1:d.line((4,2,9,2),fill=light)
        if variant==4:d.point((10,10),fill=mid)
        if variant==6:d.line([(12,15),(12,13),(9,11)],fill=mid)
        if sides&1:
            d.rectangle((0,0,15,3),fill=foot)
            d.line((0,4,15,4),fill=base)
        if sides&8:
            d.line((0,0,0,15),fill=foot,width=2)
            d.line((1,0,1,15),fill=base)
        if sides&2:d.line((15,0,15,15),fill=base)
        if sides&4:d.line((0,15,15,15),fill=base)
        return tile
    # The block cap and the recessed front of the wall occupy one
    # impassable cell. The lower edge cannot hide the next passage.
    tile.paste(foot,(0,0,16,16))
    d.rectangle((0,0,15,4 if sides&4 else 15),fill=base,outline=foot)
    if sides&1:d.line((0,0,15,0),fill=light)
    if sides&2:d.line((14,1,14,14),fill=mid)
    if sides&8:d.line((1,1,1,14),fill=light)
    if sides&4:
        d.rectangle((0,5,15,15),fill=ink)
        d.rectangle((1,6,14,12),fill=foot)
        d.line((0,3,15,3),fill=mid)
        d.line((0,4,15,4),fill=light)
        if variant!=0:
            d.line((1,13,14,13),fill=base)
            d.line((2,7,2,11),fill=base)
        else:
            d.polygon([(8,5),(12,9),(8,13),(4,9)],outline=base)
            d.point((8,9),fill=light)
    elif sides:
        d.line((3,3,11,3),fill=mid)
        d.line((4,12,12,12),fill=foot)
    return tile


def torch(d,x,y,tint):
    d.rectangle((x-3,y-5,x+3,y+5),fill="#4d4961",outline="#102141")
    d.rectangle((x-5,y-4,x+5,y-1),fill="#876759",outline="#242640")
    d.line((x-3,y-3,x+3,y-3),fill="#ead397")
    d.polygon([(x,y-14),(x+3,y-9),(x+3,y-5),(x-4,y-5),(x-3,y-11),(x-2,y-8)],
              fill=tint,outline="#375978")
    d.line((x-1,y-9,x,y-6),fill="#fffedb",width=2)


def masonry(p,level,floor):
    foot,base,mid,face,light,gold=PALETTES[level]
    def draw(pic):
        img=Image.new("RGBA",pic.size,"#101c38" if level<2 else "#1a1732")
        d=ImageDraw.Draw(img)
        # Deep pockets between walls stay dark. A row of inset stones
        # backs the cap, without covering nearby interactive pillars.
        ridge=ndimage.binary_dilation(floor,structure=np.ones((3,3)),iterations=2)
        band=ndimage.binary_dilation(floor,structure=np.ones((3,3)))
        for row,col in zip(*np.nonzero(ridge)):
            x,y=int(col),int(row)
            u,v=x*16,y*16
            n=speckle(x,y,level+3702)
            if not band[y,x]:
                d.rectangle((u,v,u+15,v+15),fill=foot,outline="#14243d")
                if n%3==0:d.line((u+4,v+3,u+10,v+3),fill=base)
                continue
            ground=bool(floor[y,x])
            sides=0
            for j,(dx,dy)in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                if bool(floor[y+dy,x+dx])!=ground:sides+=1<<j
            img.paste(slab(level,ground,sides,n%8),(u,v))
        # On broad wall sections, engrave a stone relief at the centre
        # of the block instead of repeating a motif on every floor tile.
        centres=ndimage.binary_erosion(~floor,np.ones((3,3)))&ridge
        occupied=np.zeros_like(floor)
        for y,x in zip(*np.nonzero(centres)):
            if occupied[y,x] or (x+3*y)%7 or not floor[max(0,y-2):y+3,max(0,x-2):x+3].any():continue
            occupied[y-2:y+3,x-2:x+3]=True
            u,v=16*int(x)+8,16*int(y)+8
            d.rectangle((u-8,v-8,u+8,v+8),fill=foot,outline=mid)
            d.polygon([(u-6,v),(u,v-6),(u+6,v),(u,v+6)],fill=base,outline=mid)
            d.rectangle((u-2,v-2,u+2,v+2),fill=light,outline=foot)
        # Torch pairs at room mouths mark architectural changes. They
        # point to stairs or the main hall, never to an arbitrary warp.
        for w in p.warps:
            x,y=w["at"]
            target=int(w["to"]["map"][-3:])
            tint=LIGHT[target-241] if target<=244 else gold
            for dx in (-2,2):
                if not floor[y,x+dx] and floor[y-1:y+2,x+dx-1:x+dx+2].any():
                    torch(d,(x+dx)*16+8,y*16+8,tint)
            stair(img,x,y,tint,target>level+245,gate=target<=244)
        if level==3:
            # The last hall has a single runner. Leave the offering at
            # the centre clear of the dais and the bordering lamps.
            x0,y0=13*16+8,10*16+8
            for r,ink in [(32,"#3d2d4e"),(30,gold),(27,"#ad735a"),(25,"#794452")]:
                d.ellipse((x0-r,y0-r,x0+r,y0+r),fill=ink)
            for j in range(8):
                u=x0+round(cos(tau*j/8)*19);v=y0+round(sin(tau*j/8)*19)
                d.polygon([(u-3,v),(u,v-4),(u+3,v),(u,v+4)],fill=gold)
            d.rectangle((x0-11,y0-4,x0+11,y0+9),fill="#b0765e",outline="#47304b")
            d.rectangle((x0-10,y0-8,x0+10,y0+5),fill="#ddb878",outline="#4a3147")
            for y in range(13,21):
                v=16*y
                d.rectangle((x0-20,v,x0+20,v+15),fill="#823d53")
                for a in (x0-20,x0+17):
                    d.rectangle((a,v,a+3,v+15),fill=gold)
                    d.line((a+1,v,a+1,v+15),fill="#b77354")
                d.line([(x0-5,v+8),(x0,v+3),(x0+5,v+8),(x0,v+13),(x0-5,v+8)],fill="#d88357")
        pic.paste(img)
    p.depth.append(draw)


@depths(245,248)
def ruins(p):
    level=int(p.id[-3:])-245
    p.data["name"]="海底遗迹·"+["回廊","青石厅","双环厅","王冠厅"][level]
    p.data["street_plan"]=1
    for w in p.warps:
        t=w["to"]
        target=int(t["map"][-3:])
        if target<245:t.update(at=[10,12],surf_arrival=True)
        elif level==0:t.update(at=[30,33])
        elif level==1:t.update(at=[80,75] if target==245 else [42,23])
        elif level==2:
            if target==248:redirect(p,w,(9,38))
            t.update(at=[14,21] if target==246 else [13,21])
        else:t.update(at=[9,39])
    # Remove single-cell outliers from the exported survey, where the
    # edge of a projection plate looks like a free-floating floor tile.
    regions,count=ndimage.label(p.dry)
    main=int(np.bincount(regions.ravel())[1:].argmax())+1
    floor=regions==main
    for j,i in zip(*np.nonzero(p.dry&~floor)):
        x,y=int(i),int(j)
        if (x,y) in p.reserved|p.arrivals:raise ValueError((p.id,"detached threshold",x,y))
        p.data["physics"]["collision"][y][x]=1
        p.fixed[y,x]=True
        p.dry[y,x]=False
        p.hard.add((x,y))
    p.road[floor]="slate"
    p.existing((0,0,p.w-1,p.h-1))
    p.linking([
        [(86,22),(80,75),(5,92),(68,155),(140,89)],
        [(30,33),(14,21)],
        [(42,23),(9,39)],
        [(13,21),(13,11)],
    ][level])
    masonry(p,level,floor)
