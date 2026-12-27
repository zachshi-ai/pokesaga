"""Road shoulders, tree clusters and junctions for the island and Galar plans.

Keep visual choices separate from encounters. A turf sprig never becomes tall
grass; the collision support stays beneath the actual trunk.
"""
from math import sin,cos
from functools import lru_cache

from PIL import Image, ImageDraw
from .groves import SPECIES
from .tiles import speckle


ISLAND_PATHS={
    "ancient_path","berry_fields","brooklet","brooklet_den","canyon","canyon_173","canyon_174",
    "poni_grove","poni_gauntlet","poni_coast","royal","school","pikachu_valley","secluded_shore","poni_wilds_beach","tapu","poni_beach","poni_plains","poni_meadow","poni_woods","wilds","battle_tree",
    "ultra_jungle","ultra_forest","ultra_space_wilds","blush_mountain","malie_garden","malie_cape","meadow","iki","ranch","paniola_ranch","paniola","nursery","melemele_meadow","melemele_sea",
    "lush","lush_60","lush_61","lush_62","mahalo","mahalo_bridge","hill","memorial_hill","cemetery","akala_outskirts","ulaula_meadow",
    "cavern","cavern_den","exeggutor","farthest_hollow","conflict",
    "hauoli_outskirts","kalae_bay","hano_beach","heahea_beach","hauoli_beachfront","hokulani",
}


GALAR_PATHS={
    "axew_eye","axewell_west","bridge_field","circhester_bay","dappled","dusty",
    "giant_cap","giant_mirror","hammer_hills","lake_out","meetup","miloch_north",
    "miloch_south","outskirts","riverbank","slope","stony","tangle","watchtower",
    "weald","weald_altar","wild_lake","wild_north","wild_south","pass_armor_fields",
    "pass_crown_freezington","pass_kalos_cyllage",
}


def wild_path(p):
    if p.id.startswith(("dream_","sinnoh_pass_","unova_pass_")):
        return not p.indoor and p.id not in ("dream_sky","unova_pass_blueberry_academy")
    if p.id.startswith("galar_"):
        suffix=p.id[6:]
        return suffix.isdecimal() or suffix in GALAR_PATHS
    if p.id.startswith(("armor_","crown_")):
        return not p.indoor and p.id!="crown_freezington"
    if not p.id.startswith("alola_"):return False
    suffix=p.id[6:]
    return suffix.isdecimal() or suffix in ISLAND_PATHS


# Two-step rests on very small shores. A staggered row of crowns may
# approach a beach but must leave the only landing outside its roots.
# Each pair gives a column and the top of a two-cell rest.
LANDINGS={
    "alola_17": ((8,19),(4,62)),
    "alola_2": ((79,102),(83,106)),
    "alola_8": ((1,86),(1,90)),
    "alola_berry_fields": ((7,58),),
    "alola_brooklet": ((37,28),),
    "alola_brooklet_den": ((5,31),(6,31)),
    "alola_lush_60": ((27,44),),
    "alola_mahalo_bridge": ((57,6),),
    "alola_school": ((81,19),(5,40),(7,44)),
    "galar_7": ((41,26),),
    "armor_water_tower": ((1,2),),
}


def stand(p,k,rect,y):
    x1,y1,x2,y2=rect
    if k!="tree" or x2-x1<6 or y2-y1<4 or not wild_path(p):
        return range(x1+1,x2+1,2)
    # Indent a long windward edge and stagger the rows. Never add a
    # trunk outside the chosen grove or move the supporting collision.
    s=speckle(x1,y,p.salt)
    start=x1+1+(y2-y)//2%2
    stop=x2+1
    if s%5==0:start+=2
    if s//5%5==3:stop-=2
    pins=range(start,stop,2)
    if y==y2 or y-y1<2:
        pins=[x for x in pins if speckle(x//4,y,p.salt)%6]
    if p.id in LANDINGS:
        pins=[x for x in pins if not any(x-1<=a<=x and b<=y<=b+2 for a,b in LANDINGS[p.id])]
    return pins


def woodland(p,k,x,y):
    if k in ("fir","pine"):
        bands=(("spruce","frost",k),(k,"frost","birch"),("frost",k,"spruce"),("birch",k,"frost"))
    elif k!="tree":return k
    elif p.id.startswith(("alola_","aether_","ultra_")):
        if k=="fir":return k
        if p.w<33 or p.h<21:return k
        # A line of planted trees in a square should read as a line.
        if p.data.get("map_type") in ("town","city") and p.id not in ("alola_iki","alola_paniola"):
            return k
        bands=(("alder","fig","linden"),("linden","alder","fig"),("beech","fig","mango"),
               ("fig","beech","linden"),("beech","linden","alder"),("alder","mango","beech"))
    elif p.id.startswith("armor_") and wild_path(p):
        bands=(("fig","alder","linden"),("alder","mango","fig"),("linden","alder","beech"))
    elif p.id.startswith(("galar_","crown_","dream_","sinnoh_pass_","unova_pass_")) and wild_path(p):
        bands=(("alder","beech","cedar"),("linden","beech","alder"),("beech","cedar","linden"),
               ("cedar","alder","beech"),("beech","linden","alder"))
    else:return k
    r=speckle(x,y,p.salt)
    bx=int((x+3*sin(y/5+p.salt%43)+2.7*cos(x/4+y/8))/9)
    by=int((y+2*cos(x/4)+2.5*sin(x/5-y/7))/8)
    group=speckle(bx,by,p.salt)
    species=bands[group%len(bands)][0 if r%14<8 else 1 if r%14<12 else 2]
    return SPECIES.get(species,species)


@lru_cache(None)
def spring(i):
    from .groves import floret
    leaf=Image.new("RGBA",(16,16))
    d=ImageDraw.Draw(leaf)
    # Low cover is softer and shorter than encounter blades.
    for j in range((3,4,6,2)[i%4]):
        v=speckle(j,i,3)
        x=2+v%12
        y=6+v//17%8
        d.line((x-2,y-1,x,y,x+1,y-1),fill=(44,112,71,140))
        d.line((x-2,y-2,x,y-1,x+2,y-3),fill=(163,207,112,216))
        if j%3==0:d.point((x-2,y-3),fill="#e7df89")
    if i in (7,15):
        leaf.alpha_composite(floret(3 if i==7 else 2,4))
    return leaf


EARTH={"trail","shell","dunes","sand","ash","loam","dirt","clay"}
SOFT={"fern","meadow","garden","lawn","pasture","heath","moss","pine"}
STREETS={"pavers","promenade","quay","slate","brick","limestone","sandstone","rose","frost"}


def low_cover(p,im):
    from .plan import adjacent,graphic
    if p.indoor or not p.id.startswith(("alola_","aether_","armor_","crown_","galar_","dream_","sinnoh_pass_","unova_pass_")):return
    open_trail=wild_path(p)
    canopy={graphic("tree"),*SPECIES.values()}
    protected=p.reserved|p.interactions|p.habitat.keys()|p.accents.keys()|p.deck|p.fences.keys()
    # Darken the soil only under a group of trunks. Keep corners loose.
    d=ImageDraw.Draw(im,"RGBA")
    for name,x,y,anchor in p.props:
        if name not in canopy or anchor[0]<23:continue
        if p.terrain((x,y)) not in SOFT:continue
        u=x*16;v=y*16+2
        c=speckle(x,y,p.salt)
        d.ellipse((u-16,v-13,u+15,v+13),fill=(15,90,55,39))
        for dx in (-1,0):
            if (x+dx,y) in protected:continue
            herb=spring((c+dx)%10)
            im.paste(herb,(u+dx*16,v-2),herb)
    if not open_trail:return
    for y in range(1,p.h-1):
        for x in range(1,p.w-1):
            pt=x,y
            if pt in protected or pt in p.hard or p.is_lane(pt):continue
            k=p.terrain(pt)
            if k not in SOFT:continue
            n=speckle(x,y,p.salt)
            near=sum(p.is_lane(q) for q in adjacent(pt))
            if near:
                if n%6>2:continue
            elif (speckle(x//4,y//4,p.salt)%5 and n%31) or n%5>2:continue
            herb=spring((n//13)%16)
            im.paste(herb,(x*16,y*16),herb)


def apron(p,im):
    """Sand crumbles into the last course of paving at outdoor crossings."""
    from .plan import VECTORS
    if p.indoor or not p.id.startswith(("alola_","aether_","armor_","crown_","galar_","dream_","sinnoh_pass_","unova_pass_")):return
    d=ImageDraw.Draw(im,"RGBA")
    for y in range(1,p.h-1):
        for x in range(1,p.w-1):
            if not p.is_lane((x,y)) or p.terrain((x,y)) not in STREETS:continue
            for dx,dy in VECTORS:
                q=x+dx,y+dy
                if not p.is_lane(q) or p.terrain(q) not in EARTH or q in p.deck:continue
                for k in range(-8,8):
                    # Rectangular outer course, with a thin sand-stained lip.
                    u=16*x+8+7*dx+abs(dy)*k
                    v=16*y+8+7*dy+abs(dx)*k
                    a,b=u-dx*2,v-dy*2
                    r=speckle(x,y,k+8)
                    d.point((a,b),fill=(70,74,75,128))
                    d.line((u-dx,v-dy,u+dx,v+dy),fill=(236,212,161,194))
                    d.point((u,v),fill=(254,247,192,188))
                    if k in (-7,1):
                        d.line((u-dx,v-dy,u+dx,v+dy),fill=(131,117,91,190))
                    if r%3==0:d.point((u+dx*3,v+dy*3),fill=(148,121,77,122))


def courses(p,im):
    """One facing course along a change of masonry. Leave the joint flat."""
    if p.id not in {"galar_motostoke","galar_pass_kalos_cyllage","galar_spikemuth","galar_hammerlocke",
                    "galar_wyndon","galar_circhester","galar_turffield","galar_hulbury"}:return
    roads=("brick","basalt","slate","pavers","limestone","quay","promenade","rose","tile")
    d=ImageDraw.Draw(im,"RGBA")
    for y in range(p.h):
        for x in range(p.w):
            pt=x,y
            a=p.terrain(pt)
            if a not in roads or not p.is_lane(pt) or pt in p.hard:continue
            for dx,dy in ((1,0),(0,1)):
                q=x+dx,y+dy
                if not p.is_lane(q) or q in p.hard:continue
                b=p.terrain(q)
                if b==a or b not in roads:continue
                # Keys are laid parallel to the edge of the lighter stone.
                u,v=16*(x+dx),16*(y+dy)
                for i in range(-2,2):
                    color=[(64,54,65,175),(222,183,134,227),(255,231,178,241),(71,66,74,153)][i+2]
                    d.line((u+i*dx,v+i*dy,u+i*dx+15*dy,v+i*dy+15*dx),color)
                for j in (0,8):d.line((u-dx+j*dy,v-dy+j*dx,u+j*dy,v+j*dx),(100,76,75,199))


def shoulders(p,im):
    if getattr(p,"region",None)=="kalos":
        from .woodland_routes import fringe
        fringe(p,im)
    if p.id.startswith(("crown_","galar_","unova_pass_galar_")) and not p.indoor:
        from .thaw import snowline,snowshoe
        snowline(p,im)
        snowshoe(p,im)
    if p.id in ("galar_6","galar_8","galar_9","armor_desert","galar_dusty","galar_stony","galar_wild_north"):
        from .scree_paths import wear
        wear(p,im)
    low_cover(p,im)
    apron(p,im)
    courses(p,im)
