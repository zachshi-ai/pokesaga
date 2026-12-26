"""Continue local paving under a shopfront, and give its doorway a sill.

Materials are specified by frontage. Only the last row or two before the
door may be widened. A wall, landing stage, stair or growing plot belongs
to the adjacent parcel, including when the door is at the end of a quay.
"""
from PIL import ImageDraw
from .tiles import BOND,STONE,WET,GRASS,LOOSE

# The market and the shore have distinct cross streets. Preserve those
# junctions and make the material change across the whole approach.
APRONS={
    "alola_lanakila_119":{38:"frost",57:"frost"},
    "alola_megalopolis":{29:"quay"},
    "alola_malie":{15:"promenade",34:"promenade"},
    "alola_konikoni":{18:"promenade",36:"promenade"},
    "alola_heahea":{15:"promenade",37:"promenade"},
    "alola_2":{58:"pavers",70:"pavers",39:"promenade"},
    "alola_5":{50:"pavers"},
    "alola_8":{46:"pavers",94:"pavers",152:"pavers"},
    "alola_10":{10:"pavers"},
    "alola_hokulani":{91:"quay",102:"quay"},
    "alola_13":{15:"sandstone"},
    "alola_14":{66:"slate"},
    "alola_15":{73:"promenade"},
    "alola_aether_docks":{98:"frost"},
    "galar_wedgehurst":{30:"promenade"},
    "galar_hammerlocke":{13:"promenade",14:"promenade"},
    "galar_stow":{14:"sandstone",31:"sandstone"},
    "galar_hulbury":{6:"quay",5:"quay",20:"plank"},
    "galar_motostoke":{24:"brick"},
    "galar_circhester":{x:"frost" for x in (5,7,12,21,25,28,31)},
    "galar_spikemuth":{5:"slate",28:"slate",14:"slate"},
    "galar_wyndon":{3:"promenade"},
    "crown_freezington":{11:"plank",24:"plank"},
}


def approach(p,x,y,reach):
    # Constructing a house must not erase an existing plaza. Its designer
    # can still specify a custom threshold in the street plan.
    for j in range(y,y+reach+1):
        for i in range(x-1,x+2):
            if not p.road[j,i]:p.road[j,i]=p.path


def join(p):
    choices=APRONS.get(p.id,{})
    if not choices:return
    beds=set(p.accents)|set(p.habitat)
    for l,t,r,b,site in p.buildings:
        for w in p.warps:
            x,y=w["at"]
            if x not in choices or not (l<=x<=r and b<=y<=b+2):continue
            material=choices[x]
            for j in range(b+1,b+3):
                for i in range(l,r+1):
                    xy=i,j
                    if not p.inside(xy) or xy in beds or xy in p.hard or xy in p.fences:continue
                    old=p.terrain(xy)
                    if old in WET or old in STONE or old in ("tile","mosaic"):continue
                    if old in ("plank","teak") and material not in ("plank","teak"):continue
                    if j>b+1 and not p.is_lane(xy) and abs(x-i)>1:continue
                    if old not in set(BOND)|GRASS|LOOSE|{"sand","dust","yard","marl","drift","snow"}:continue
                    if p.is_lane(xy):
                        p.road[j,i]=material
                    else:
                        # The short return beside a window is foundation
                        # trim. Keep the original clear navigation line.
                        p.land[j,i]=material


def steps(p,image):
    """A shallow stone, timber or copper threshold joins the door to
    the walk. Neutral trim does not represent another patch of road.
    """
    if not p.buildings or p.indoor:return
    d=ImageDraw.Draw(image)
    for l,t,r,b,site in p.buildings:
        for w in p.warps:
            x,y=w["at"]
            if not (l<=x<=r and y in (b,b+1)):continue
            if w.get("trigger")!="door" and y==b:continue
            if "ruin" in site or "temple" in site or site in {"dojo","dark_floor_1","water_floor_1"}:continue
            u,v=x*16+8,(b+1)*16
            k=p.terrain((x,b+1))
            stone=("#685962","#958379","#c8ae8c","#fbe3b2")
            if k in ("quay","slate","frost","basalt","pavers") or p.base=="snow":
                stone=("#50546a","#8d919d","#bac2c6","#f3f1de")
            if k in ("plank","teak") or k in GRASS|LOOSE:
                stone=("#69453f","#955e47","#ca8961","#f2bf82")
            low,mid,light,high=stone
            d.rectangle((u-12,v,u+11,v+5),fill=mid,outline=low)
            d.line((u-11,v+1,u+10,v+1),fill=high)
            d.line((u-11,v+2,u+10,v+2),fill=light)
            if y>b:
                d.rectangle((u-9,v,u+8,v+10),fill="#6f4346",outline=low)
                d.rectangle((u-8,v+1,u+7,v+9),fill="#b55346")
                for a in (1,7):d.line((u-7,v+a,u+6,v+a),fill="#fbd788")
                d.line((u-2,v+5,u,v+3,u+2,v+5),fill="#ffd996")
            else:
                for a in (-9,8):d.point((u+a,v+3),fill=high)
