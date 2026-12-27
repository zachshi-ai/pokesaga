"""Forest edges, planted courts and water tints for the Kalos field plans."""
from functools import lru_cache
from math import sin,cos,pi
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .tiles import speckle,BOND,WATER
from . import groves

# In a clearing, pair two species from the same soil and let the smaller
# trees take the forest edge. Both use the clipped two-cell footprint.
COLOUR={
    "hazel":("754132","985433","ba6434","da8844","f8a745","ffdc83"),
    "rowan":("773338","8f3c2d","b54b39","d66542","f28b49","ffc96e"),
    "juniper":("224e45","28624b","388056","529753","75bf69","bddb90"),
}
@lru_cache(None)
def crown(name,tone,variant):
    pic=groves.foliage(name)
    if tone in COLOUR:
        old=tuple(bytes.fromhex(i) for i in groves.COLOR[name].split())
        new=tuple(bytes.fromhex(i) for i in COLOUR[tone])
        raw=np.array(pic)
        rgb=raw[:,:,:3].copy()
        for a,b in zip(old,new):raw[:,:,:3][np.all(rgb==tuple(a),axis=2)]=tuple(b)
        pic=Image.fromarray(raw)
    if variant&1:pic=pic.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if variant&2:pic=pic.resize((32,42),Image.Resampling.NEAREST)
    return pic


def forest(p,x,y,tone,default):
    ice=tone in ("snow","rime")
    q=speckle(x,y,p.salt+39)
    # Clusters have curved, staggered borders independent of the chunk size.
    col=int((x+2.7*sin(.41*y)+1.6*cos(.33*x+.15*y))/8)
    row=int((y+2.1*sin(.33*x+.21*y)+1.5*cos(.24*y))/7)
    patch=speckle(col,row,p.salt)
    if ice:
        return default if q%7==1 else crown(("frost","birch","spruce")[patch%3],tone,q%4)
    if q%13 in (2,6):return default
    if tone in ("hazel","rowan"):pick=("beech","alder","linden")
    elif tone=="spruce":pick=("cedar","alder","cedar")
    elif tone=="lime":pick=("linden","linden","beech")
    elif tone=="bay":pick=("alder","beech","alder")
    elif p.id in ("kalos_20","kalos_14","kalos_forest","kalos_village"):
        pick=("cedar","beech","alder")
    else:pick=("linden","beech","alder","beech")
    name=pick[(patch+int(q%7==4))%len(pick)]
    return crown(name,tone,q//11%4)


def garden(p):
    name=p.id[6:]
    return name not in ("4","parfum_garden","1") and (name.isdecimal() or name in (
        "7_west","forest","zone_325","zone_327","berry_fields","village","victory","palace_approach",
        "friend_safari","zone_323","couriway","kiloude","laverre","santalune","camphrier","vaniville"))


def brooks(p,im):
    # The bridge on Route 7 occupies the same coordinate frame in both
    # maps. Use the identical phase and an uninterrupted shallow cross-section.
    from .estuaries import paint,soundings,PAD
    from .boulevard import color_codes
    if p.interior or not p.wet.any():return
    named=p.id[6:]
    wet=p.wet.copy()
    kinds=[k for k in ("water","sea","pool","canal") if np.any(wet & (p.land==k))]
    if not kinds:return
    if named in ("7","7_west"):
        wet[71:86,152:161]=True
        wet[77:80,152:161]=False
    codes=color_codes(im)
    for kind in kinds:
        cells=p.wet & (p.land==kind)
        area=cells.repeat(16,0).repeat(16,1)
        swatch=[int(c[1:],16) for c in WATER[kind]]
        if kind in ("pool","canal"):swatch.extend(int(c[1:],16) for c in WATER["water"])
        if kind=="sea":swatch.extend((0x469ed0,0x4db2d4))
        # Restrict to actual water pixels. Keep pier shadows, boulders,
        # waterfalls, shallow breaks and bank foam even in the same cell.
        area&=np.isin(codes,swatch)
        if not np.any(area):continue
        levels=soundings(p,np.pad(wet,PAD,mode="edge"))
        if kind=="pool":levels=.69*levels+.18
        sea=None
        if np.max(levels)>6.6 and kind!="pool" and named not in ("7","7_west"):
            sea=cloud(im.size,p.salt+56)
            levels=np.minimum(levels,7.45+.86*sea)
        if named in ("14","16","20","village"):
            from .shallows import still_water
            still_water(p,im,area,marsh=True)
        else:
            # Keep peak memory bounded on the 193-by-138 sundial canvas.
            for y in range(0,im.height,384):
                sl=slice(y,min(y+384,im.height))
                if not area[sl].any():continue
                cut=im.crop((0,sl.start,im.width,sl.stop))
                paint(cut,area[sl],levels[sl],0,y//16,kind!="sea",
                      drift=None if sea is None else sea[sl])
                im.paste(cut,(0,y))
        if kind=="water" and named in {"3","7","7_west","14","15","16","19","20","21","22","village","berry_fields","couriway","laverre","dendemille","camphrier"}:
            bank(p,im,cells,area)


def fringe(p,im):
    if p.interior or not p.rebuilt:return
    name=p.id[6:]
    from .wayside import spring
    clear=p.dry&~p.step&~p.fixed&~p.wet&~p.encounters
    earth=np.isin(p.land,("meadow","lawn","fern","garden","moss","heath"))
    garden_soil=clear&earth&(p.road=="")
    avoid=p.cover|p.reserved|p.ports|p.support|p.accents.keys()|p.arrivals
    from .woven_streets import joint
    joint(p,im)
    if name in ("8","9","12","13","15","18","19","22","ambrette","azure","cyllage","coumarine","victory","village","shalour"):
        outcrop(p,im)
    if garden(p):
        # Short leaves are clustered along grassy banks, never placed on
        # the road, on an activation tile or inside a tall grass encounter.
        distance=ndimage.distance_transform_edt(garden_soil)
        d=ImageDraw.Draw(im,"RGBA")
        for j,i in zip(*garden_soil.nonzero()):
            x=int(i);y=int(j)
            if (x,y) in avoid:continue
            v=speckle(x,y,p.salt)
            u=x*16;w=y*16
            spot=speckle((x+v%2)//4,(y+(v//2)%2)//4,p.salt)
            if (distance[y,x]>1.1 and spot%7<3 and v%4<2) or (distance[y,x]<=1.1 and v%11==1):
                sprig=spring(v//7%16)
                im.paste(sprig,(u,w),sprig)
            elif v%13==2:
                for a,b in ((4,7),(8,9),(12,6)):
                    d.line((u+a-2,w+b+1,u+a,w+b+2,u+a+1,w+b-1),(34,118,82,145))
                    d.point((u+a,w+b),(198,230,126,194))
    if not (name.isdecimal() or name in ("7_west","forest","village","friend_safari")):return
    # Break the ruler-straight edges of rectangular tall grass patches with
    # short verge blades. The density inside the patch is unchanged.
    tuft=p.encounters&np.isin(p.land,("lawn","meadow","fern","moss"))
    rim=ndimage.binary_dilation(tuft)&garden_soil
    d=ImageDraw.Draw(im,"RGBA")
    for j,i in zip(*rim.nonzero()):
        x=int(i);y=int(j)
        if (x,y) in avoid:continue
        for dx,dy in ((0,1),(1,0),(0,-1),(-1,0)):
            a=x+dx;b=y+dy
            if not p.inside((a,b)) or not tuft[b,a]:continue
            for r in (-5,-1,3,6):
                z=speckle(x,y,r+10)
                if z%5<2:continue
                q=7-z%4
                u=16*x+8+dx*q+abs(dy)*r;v=16*y+8+dy*q+abs(dx)*r
                d.line((u-2,v-1,u,v+1,u+2,v-2),(41,118,86,181),2)
                d.point((u+1,v-1),(173,219,125,240))


def bank(p,im,cells,area):
    """A broken grass lip on traversable shores. The dark ribbon belongs
    to the water side, never to the adjacent field or a jetty."""
    dry=p.dry & ~p.fixed & ~np.isin(p.road,tuple(BOND))
    edge=ndimage.binary_dilation(dry)&cells
    if not edge.any():return
    a=np.array(im)
    def scale(v):
        return ndimage.gaussian_filter(v.repeat(4,0).repeat(4,1).astype(np.float32),1.79)
    mix=scale(dry)/np.maximum(.0001,scale(dry|cells))
    nearest=ndimage.distance_transform_edt(~dry,return_distances=False,return_indices=True)
    yy,xx=np.mgrid[0:16,0:16]
    for j,i in zip(*edge.nonzero()):
        x=int(i);y=int(j)
        u=16*x;v=16*y
        X=u+xx;Y=v+yy
        q=ndimage.map_coordinates(mix,[(Y-1.5)/4.,(X-1.5)/4.],order=1,mode="nearest")
        q+=.048*np.sin((X+Y*.52)/4.5)+.029*np.sin((X-Y*.85)/6.2)+(((X//2+Y*3)*71)%31-15)*.0017
        q[5:11,5:11]=0
        allow=area[v:v+16,u:u+16]
        piece=a[v:v+16,u:u+16,:3]
        loc=tuple(nearest[:,y,x])
        if p.road[loc] in ("trail","dirt","shell"):
            earth,light,top=(145,107,77),(230,188,109),(228,208,144)
        else:earth,light,top=(78,125,77),(154,191,93),(112,187,119)
        for cutoff,rgb in ((.262,(48,108,110)),(.316,earth),(.385,light),(.46,top)):
            piece[(q>cutoff)&allow]=rgb
    im.paste(Image.fromarray(a))


BEDS={
    "1":[(5,4),(9,4),(5,12),(9,12)],
    "2":[(15,8),(6,20),(9,25)],
    "3":[(63,20),(69,35),(37,12),(56,19)],
    "5":[(52,53),(68,75),(96,67),(32,101)],
    "6":[(24,55),(25,72),(63,46),(71,68)],
    "7":[(191,86),(177,46),(169,72)],"7_west":[(99,85),(52,78),(71,85),(133,89)],
    "10":[(57,105),(60,55),(44,52),(67,89)],
    "11":[(52,50),(51,65)],
    "12":[(88,30),(72,44),(75,51),(101,36)],
    "14":[(21,109),(18,128),(16,75),(18,48),(25,42)],
    "15":[(25,35),(26,48),(64,25),(91,62)],
    "16":[(89,49),(66,27),(98,36),(78,18)],
    "18":[(49,50),(58,27),(61,32),(101,60)],
    "19":[(72,88),(57,63),(29,72)],
    "21":[(69,42),(73,44),(86,46)],
    "22":[(23,34),(29,59),(44,45),(47,27)],
    "forest":[(68,87),(73,49),(71,38),(51,38),(70,63),(33,76),(39,38),(87,26),(42,59)],
    "anistar":[(71,61),(101,51),(88,37)],
    "coumarine":[(23,89),(35,77),(59,66)],
    "coumarine_hill":[(49,74),(65,88)],
    "couriway":[(72,21),(77,38),(44,62)],
    "cyllage":[(94,83),(100,92),(114,71),(121,112)],
    "camphrier":[(14,33),(31,34)],
    "berry_fields":[(45,25),(28,55),(53,43)],
    "zone_323":[(45,104),(63,103),(42,130)],
    "zone_325":[(75,54),(65,45),(22,47)],
    "zone_327":[(23,47)],
    "santalune":[(84,74),(87,43),(63,60)],
    "shalour":[(42,106),(57,88),(59,122)],
    "victory":[(47,58),(18,62)],
    "village":[(62,48),(77,45)],
    "geosenge":[(76,58),(86,65)],
    "kiloude":[(43,62),(64,95),(59,76),(36,80)],
    "laverre":[(50,29),(33,43)],
    "league":[(20,58),(55,56)],
    "lumiose":[(165,114),(117,128),(152,119)],
    "lumiose_central":[(56,82)],
    "lumiose_north":[(23,120),(57,56),(81,63)],
    "lumiose_north_east":[(73,128),(85,76),(98,116)],
    "lumiose_plazas_north":[(109,91),(162,99),(115,113)],
    "lumiose_plazas_south":[(117,32),(136,44),(78,33),(140,44)],
    "lumiose_south_west":[(16,113),(23,147),(45,194)],
    "palace_approach":[(37,143),(53,133),(24,131),(21,143)],
    "ambrette":[(59,41),(70,42),(49,22),(53,51)],
}


TREES={
    "3":((62,19),),
    "5":((50,53),(69,77),(97,64)),
    "6":((24,54),(25,71),(60,47),(70,71)),
    "7":((189,86),(177,44)),"7_west":((99,88),(52,76),(72,87),(132,88)),
    "10":((57,104),(57,57),(43,51),(66,87)),
    "12":((88,29),),
    "15":((26,37),(24,48),(64,24)),
    "16":((90,51),(66,26),(99,35),(78,17)),
    "18":((49,53),),"19":((72,87),),"21":((71,39),),
    "22":((23,37),(30,61),(45,44)),
    "forest":((69,88),(72,49),(71,39),(52,38)),
    "anistar":((71,62),(102,51)),
    "coumarine":((23,89),),
    "couriway":((72,21),),
    "cyllage":((114,70),(94,83),(101,92)),
    "zone_323":((46,103),(63,103),(42,131)),
    "zone_325":((74,55),(65,46),(22,48)),
    "zone_327":((23,48),),
    "santalune":((85,73),(87,44),(63,61)),
    "shalour":((42,108),(58,87),(59,122)),
    "victory":((47,59),(18,62)),
    "village":((63,49),(77,44)),
    "geosenge":((76,57),(86,65)),
    "kiloude":((43,61),(63,96),(61,76),(36,81)),
    "laverre":((50,27),(33,44)),
    "league":((21,57),(53,57)),
    "lumiose":((164,114),(118,127),(151,119)),
    "lumiose_central":((56,83),),
    "lumiose_north":((23,121),(58,55),(81,64)),
    "lumiose_north_east":((73,129),(85,75),(98,117)),
    "lumiose_plazas_north":((110,92),(161,98),(115,114)),
    "lumiose_plazas_south":((116,33),(136,45),(79,34),(141,45)),
    "lumiose_south_west":((15,114),(23,146),(45,195)),
    "palace_approach":((37,143),(53,132),(25,130),(21,143)),
    "ambrette":((60,43),(71,44),(48,21)),
}


def verges(p):
    """Local planting directives are checked against script and visit masks."""
    key=p.id[6:]
    if p.interior or not p.rebuilt:return
    if key in TREES:
        from .kalos import outdoor_fixtures
        outdoor_fixtures(p,trees=TREES[key])
    if key.startswith("lumiose"):
        from .woven_streets import crossroads
        crossroads(p)
    if key=="parfum_garden":
        from .woven_streets import knot_garden
        knot_garden(p)
    if key=="20":glades(p)
    if key=="4":court(p)
    # Plant by the shorter of the two crossing lanes and around the feet
    # of trees and survey stones. Keep the width of the trail unobstructed.
    skip=p.reserved|p.guests|p.ports|p.arrivals|p.support|p.cover
    for i,(x,y) in enumerate(BEDS.get(key,())):
        for dx,dy in [(0,0),(-1,0),(1,0),(0,1),(-1,1),(2,0),(2,-1),(2,-2),(-2,1)]:
            a=x+dx;b=y+dy
            if not p.inside((a,b)) or (a,b) in skip:continue
            if p.land[b,a] not in ("lawn","meadow","garden","moss","fern") or p.road[b,a]:continue
            if p.dry[b,a] and not p.step[b,a] and not p.encounters[b,a]:
                p.accents.setdefault((a,b),("iris","mix","rose")[i%3])


def court(p):
    # A rose window set into the high and low ends of the main promenade.
    # The centre of the stone stays flush. Rollers may cross the inlay.
    for x,y in ((61,16),(61,60),(61,84),(61,104)):
        def stained(pic,x=x,y=y):
            heat=("#82676c","#ae7362","#e8a35d","#ffe292","#497871","#7aaf89")
            u=x*16+8;v=y*16+8
            d=ImageDraw.Draw(pic)
            for r,ink in ((22,0),(20,3),(18,0),(16,4)):
                d.ellipse((u-r,v-r,u+r,v+r),heat[ink])
            for j in range(8):
                t=j*pi/4
                def point(r,off):return u+round(r*cos(t+off)),v+round(r*sin(t+off))
                d.polygon([point(5,0),point(10,-.31),point(16,0),point(10,.31)],
                          heat[2 if j%2 else 5],heat[3])
            d.ellipse((u-5,v-5,u+5,v+5),heat[1],heat[3])
        if np.all(p.road[y-1:y+2,x-1:x+2]=="promenade"):p.depth.append(stained)
    for x,y in [(36,20),(74,20),(36,40),(74,40),(36,86),(74,86),(36,100),(74,100)]:
        for sign in (-1,1):
            a=x+5+sign*3
            p.bed("mix",(a,y+3,a,y+3),(a,y+5,a,y+6))


def glades(p):
    """Let fruit, cedar, moss, spring and autumn stands differ even from
    the entry to a glade. Existing ribbons retain their navigation role."""
    p.glades=(
        (119,32,"spruce"),(82,34,"lime"),(118,64,"juniper"),(82,66,"rowan"),
        (151,66,"bay"),(117,99,"juniper"),(44,66,"hazel"),(81,99,"beech"),
        (43,99,"lime"),(13,99,"hazel"),(45,34,"rowan"),(151,99,"spruce"))
    for x,y,tone in p.glades:
        for a,b in ((x-5,y+2),(x+3,y-3),(x+5,y+4)):
            p.bed("rose" if tone in ("rowan","hazel") else "iris",(a,b,a+1,b+1))


def outcrop(p,im):
    """Give long runs of marked, solid rock a contour and a broken lip.
    Banks are bounded by the same fixed cells used by collision tests."""
    palettes={
        "chalk":("#805449","#a56850","#bb845f","#d6a06c","#e2b278","#ebbe82","#f2cd93"),
        "crag":("#473c55","#58475f","#6f586c","#836479","#996f7d","#aa8083","#bf948a"),
        "bluff":("#724546","#924e45","#aa5d48","#bf714f","#d38c5c","#e5a573","#f0b883"),
    }
    d=ImageDraw.Draw(im)
    for ground,pal in palettes.items():
        sel=(p.land==ground)&p.fixed&~p.wet&(p.road=="")
        for x,y in p.support|p.cover|p.reserved:
            if p.inside((x,y)):sel[y,x]=False
        for (x,y),k in getattr(p,"cave_banks",{}).items():
            if k==ground:sel[y,x]=True
        if not np.any(sel):continue
        levels=ndimage.distance_transform_edt(sel)
        # Shallow terraces meet across tile seams. Use the low-frequency
        # contour to place beds of shale instead of stamping a repeating
        # pile of rubble into the centre of every other square.
        shade=ndimage.gaussian_filter(levels.astype(np.float32),.7)
        shade=np.asarray(Image.fromarray(shade).resize(im.size,Image.Resampling.BILINEAR))
        altitude=cloud(im.size,p.salt+309)
        rgb=np.array([list(bytes.fromhex(c[1:])) for c in pal],np.uint8)
        data=np.array(im)
        for top in range(0,im.height,128):
            bottom=min(top+128,im.height)
            y,x=np.mgrid[top:bottom,:im.width]
            mask=sel[y//16,x//16]
            if not mask.any():continue
            level=shade[top:bottom]
            wiggle=.23*np.sin((x+.7*y)/8)+.29*np.sin((y-.1*x)/12)+.111*np.cos(x/5+y/4)
            along=altitude[top:bottom]+.21*np.sin(.027*y+.009*x)+.19*np.sin(.009*y-.022*x)
            contour=level+wiggle+.37*along
            cut=np.digitize(contour,[.7,1.54,2.45,4.1])+2
            shelves=along+.35*wiggle+np.sin(y/11+x/76)*.12
            cut[(level>4.8)&(shelves<.29)]=5
            cut[(level>4.8)&(shelves<-.72)]=4
            tone=rgb[cut].astype(np.int16)
            grain=((x//2*11+y*47+y*x//5)%27-13)//5
            tone+=grain[:,:,None]
            data[top:bottom][mask]=np.clip(tone[mask],0,255)
        im.paste(Image.fromarray(data),(0,0))
        for j,i in zip(*np.nonzero(sel)):
            x=int(i);y=int(j)
            v=speckle(x,y,p.salt)
            if v%13>3 or levels[y,x]<1.75:continue
            a=x*16+v//17%6+5;b=y*16+v//5%4+8
            if v%13<=1:
                ox=(-1,1)[v%2]
                r=6+v%5
                d.line((a-r,b,a-3,b-2,a+2,b-2,a+r,b+1),pal[4],2)
                d.line((a-r,b-1,a-3,b-3,a+2,b-3,a+r,b),pal[6])
                d.line((a+ox*2,b+2,a+ox*5,b+3),pal[3])
            else:
                d.polygon(((a-7,b),(a-4,b-5),(a-1,b-6),(a+4,b-6),(a+6,b-4),(a+7,b)),pal[3],pal[2])
                d.line((a-5,b-3,a-2,b-6,a+4,b-6),pal[4],3)
                d.line((a-5,b-4,a-2,b-6,a+4,b-6),pal[6])
                d.line((a,b-1,a+3,b-2),pal[2])
                d.line((a+6,b+2,a+8,b+2),pal[3])
        # Small shelves at the edge of a traversable or surfable patch.
        for j,i in zip(*np.nonzero(sel[:-1]&~sel[1:])):
            x=int(i);y=int(j)
            if not (p.dry[y+1,x] or p.wet[y+1,x]):continue
            a=x*16;b=y*16
            z=speckle(x,y,p.salt)
            for off in (0,8):
                u=a+off
                high=b+z%3+1
                d.rectangle((u,high,u+7,b+15),pal[0])
                d.polygon([(u+1,high+1),(u+6,high+1),(u+7,b+11),(u+5,b+13),(u+1,b+13)],pal[2])
                d.line((u+2,high+1,u+2,b+11),pal[3],2)
                d.line((u+4,high+5,u+5,b+9),pal[1],2)
                d.line((u,high+1,u+2,high-1,u+6,high,u+7,high+1),pal[6],2)
                d.line((u+1,high+3,u+6,high+2),pal[4])


def cloud(size,salt):
    """Irregular shelves and light reflected from passing clouds. Draw once
    over the full canvas so that the pattern does not repeat at chunk joins."""
    w,h=size
    rng=np.random.default_rng(salt)
    out=np.zeros((h,w),np.float32)
    for stride,weight in ((112,.83),(57,.49),(19,.19),(7,.06)):
        grid=rng.uniform(-1.6,1.6,(h//stride+2,w//stride+2)).astype(np.float32)
        out+=weight*np.asarray(Image.fromarray(grid).resize(size,Image.Resampling.BICUBIC))
    return out
