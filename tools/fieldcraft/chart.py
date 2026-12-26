"""Route charts derived from the same doors as gameplay. Percent coordinates
are local to each region. The drawing has no bearing on save or story flags.
"""
from collections import deque
from PIL import Image,ImageDraw
import numpy as np

# Keep the main road legible at 308x217. The chamber and tower markers explain
# the forks and lifts in the physical level, not just the names of the cities.
LOCATIONS={
    "galar":"""
postwick 15 94
weald 5 94
weald_altar 5 79
1 13 86
wedgehurst 16 79
pass_armor_fields 24 84
pass_crown_freezington 23 94
2 11 70
wild_south 39 86
meetup 32 94
dappled 35 75
watchtower 35 65
axewell_west 21 68
wild_lake 40 56
axew_eye 49 65
miloch_south 48 94
miloch_north 49 81
wild_north 59 79
lake_out 63 60
riverbank 69 85
bridge_field 80 73
stony 74 65
giant_cap 70 54
dusty 77 53
giant_mirror 86 51
hammer_hills 69 42
motostoke 32 46
3 16 59
mine 5 43
4 16 51
turffield 23 41
5 32 36
hulbury 42 37
mine2 51 45
outskirts 46 52
hammerlocke 55 35
hammerlocke_castle_room 42 21
energy_plant 34 12
tower_summit 24 6
6 37 28
stow 23 16
tangle 14 24
ballonlea 7 33
7 71 31
8 74 17
circhester 82 9
9 92 10
circhester_bay 88 22
spikemuth 95 31
tunnel 83 40
pass_kalos_cyllage 64 20
10 54 23
slope 48 14
wyndon 55 6
rose 43 6
stadium 65 7
""",
    "armor":"""
fields 46 75
dojo 56 71
wetland 53 55
forest 59 30
water_tower 62 41
steps 74 38
towers 88 47
cave 74 53
lowlands 50 20
warmup 66 13
desert 81 6
challenge_beach 38 49
courageous 45 60
lagoon 38 67
workout_sea 62 90
stepping_sea 28 70
insular_sea 18 42
honey_sea 32 31
honey_island 40 39
""",
    "crown":"""
freezington 33 28
slippery 26 11
max_lair 41 7
frostpoint 35 41
bed 47 49
iron_temple 46 26
rock_temple 55 29
giant_foot 64 45
roaring 72 26
frigid 87 25
three_point 88 48
ruins 79 69
lake 61 68
lakeside_cave 72 84
tree 51 86
cemetery 47 64
slope 34 77
ice_temple 31 51
peak 16 53
peak_path 10 71
top_tunnel 23 70
"""
}

def positions(region):
    return {region+"_"+key:[int(x),int(y)] for key,x,y in
            (line.split() for line in LOCATIONS[region].strip().splitlines())}


def links(maps,region,mid):
    return [warp for warp in maps[mid]["warps"] if not warp.get("lane")
        and warp["to"]["map"] in maps and warp["to"]["map"].startswith(region+"_")]


def route_chart(region,atlas,maps,plans):
    coords=positions(region)
    indexed={row["map"]:row for row in atlas["regions"][region]["locations"]}
    locations=[]
    connected={}
    directions={}
    parents={}
    # Interior plans have a parent on the chart. They do not add a new
    # settlement icon or create an exterior road through a lobby.
    # Subterranean rooms use the cliff renderer but share a single camp pin.
    plans={k:p for k,p in plans.items() if k=="armor_dojo" or
           not p.indoor and not k.startswith("crown_adventure_")}
    missing=[n for n in plans if n.startswith(region+"_") and n not in coords]
    if missing:
        raise ValueError(("uncharted",missing))
    for mid,pt in coords.items():
        data=maps[mid]
        w,h=data["size"]
        point=indexed.get(mid,dict(id=mid,name=data["name"],map=mid,at=data["spawn"],kind="landmark" if mid in plans else "facility"))
        point["pos"]=pt
        locations.append(point)
        directions[mid]={}
        for row in links(maps,region,mid):
            dest=row["to"]["map"]
            if dest not in coords:continue
            x,y=row["at"]
            side="北口" if y==0 else "西口" if x==0 else "东口" if x==w-1 else "南口" if y==h-1 else "入口"
            if side=="入口":
                horiz="西" if x<w*.37 else "东" if x>w*.63 else ""
                vert="北" if y<h*.42 else "南" if y>h*.58 else ""
                side=horiz+vert+"入口"
            if mid not in plans:side="出口" if dest in plans else "内侧"
            directions[mid][dest]=side
            connected[tuple(sorted([mid,dest]))]=True
    for a,b in connected:
        if not (b in directions[a] and a in directions[b]):
            raise ValueError(("one way",a,b))
    reached=set()
    todo=[next(iter(coords))]
    while todo:
        k=todo.pop()
        if k in reached:continue
        reached.add(k)
        todo.extend(directions[k])
    if len(reached)!=len(coords):
        raise ValueError(("disconnected markers",set(coords)-reached))
    # Locate the user in the appropriate district even in a shop, back room or gym.
    q=deque((mid,mid) for mid in coords)
    if region=="galar":
        q.append(("galar_battle_tower","galar_rose"))
        parents["galar_battle_tower"]="galar_rose"
    while q:
        mid,district=q.popleft()
        for row in links(maps,region,mid):
            dest=row["to"]["map"]
            if dest not in parents and dest not in coords:
                parents[dest]=district
                q.append((dest,district))
    # The chart is informational. Only hub.at is a transfer destination.
    charts = [list(k) for k in connected]
    if region=="armor":
        shortcut=["armor_lowlands","armor_wetland"]
        charts.remove(shortcut)
        charts.insert(0,shortcut)
    atlas["regions"][region].update(locations=locations,connections=charts,
        approaches=directions,indoor=parents,sea=sorted(k for k in coords if k in SEA or k in ISLE))
    return coords,connected


SEA={"armor_honey_sea","armor_insular_sea","armor_workout_sea","armor_stepping_sea",
    "crown_frigid","galar_circhester_bay"}
ISLE={"armor_honey_island","galar_axew_eye"}
COLD={"galar_8","galar_9","galar_10","galar_slope","galar_wyndon","galar_circhester","galar_rose","galar_stadium"}
WEST={"crown_lake","crown_tree","crown_cemetery","crown_ruins","crown_lakeside_cave","crown_giant_foot"}
FOREST={"galar_weald","galar_weald_altar","galar_tangle","galar_ballonlea","armor_forest",
        "crown_tree","galar_dappled","armor_courageous"}
PEAKS={"crown_peak","crown_slope","crown_slippery","galar_slope","galar_mine","galar_mine2","galar_8","galar_6",
       "armor_towers","armor_cave","crown_roaring","galar_tower_summit","crown_peak_path"}



def chart_art(region,coords,edges):
    """Build a small original terrain chart. Keep coastlines under the actual
    harbours, and carve out water at the islands and cycling crossings."""
    w,h=308,217
    y,x=np.mgrid[:h,:w]
    rng=np.random.default_rng({"galar":5133,"armor":3242,"crown":8473}[region])
    def noise(nx,ny):
        grid=Image.fromarray(rng.uniform(-1.,1.,(ny,nx)).astype("float32"))
        return np.asarray(grid.resize((w,h),Image.Resampling.BICUBIC))

    pts={key:(round(a*w/100),round(b*h/100)) for key,(a,b) in coords.items()}
    def radius(k):
        u,v=pts[k]
        return np.hypot(x-u,y-v)
    def corridor(a,b):
        u,v=pts[a]
        dx,dy=pts[b][0]-u,pts[b][1]-v
        t=np.clip(((x-u)*dx+(y-v)*dy)/(dx*dx+dy*dy),0,1)
        return np.hypot(x-(u+t*dx),y-(v+t*dy))
    reach={"galar":23,"armor":26,"crown":29}[region]
    altitude=np.full((h,w),-100.,dtype=float)
    snow=np.zeros_like(altitude)
    canopy=np.zeros_like(altitude)
    ridges=np.zeros_like(altitude)
    desert=np.zeros_like(altitude)
    for mid in coords:
        r=radius(mid)
        if mid in SEA or mid in ISLE:continue
        altitude=np.maximum(altitude,reach-r)
        if mid in COLD or (region=="crown" and mid not in WEST):snow=np.maximum(snow,1-r/53)
        if mid in FOREST:canopy=np.maximum(canopy,1-r/29)
        if mid in PEAKS:ridges=np.maximum(ridges,1-r/37)
        if mid in ("armor_desert","armor_warmup"):desert=np.maximum(desert,1-r/41)
    for a,b in edges:
        if {a,b} & (SEA|ISLE):continue
        altitude=np.maximum(altitude,reach*.65-corridor(a,b))
    for mid in (SEA|ISLE) & coords.keys():
        altitude=np.minimum(altitude,radius(mid)-(11 if mid in ISLE else 14))
    for a,b in edges:
        if {a,b} & (SEA|ISLE):
            # Keep tidal channels separate. Coastal trail ends stay on land.
            strip=corridor(a,b)-7.
            for k in (a,b):
                if k not in SEA|ISLE:strip=np.maximum(strip,10-radius(k))
            altitude=np.minimum(altitude,strip)
    coast=noise(17,12)*5+noise(45,32)*3+noise(120,78)*1.35
    altitude+=coast
    for mid in coords:
        if mid in SEA:continue
        altitude=np.maximum(altitude,(5 if mid in ISLE else 7)-radius(mid))
    relief=noise(12,9)*.24+noise(24,18)*.13+noise(65,48)*.072
    hot=(altitude>0)&(desert+relief*.62>.16)
    cold=(altitude>0)&(snow+relief*.65>.22)
    shade=(altitude>0)&(canopy+relief*.53>.18)
    elevation=np.clip(altitude/reach,0,1)*.54+relief+ridges*.70
    light=np.clip(np.floor(elevation*5),0,5).astype(int)
    water=["#497fb8","#568fc1","#70b5ce","#99d6d9","#cee7d7","#dff3db"]
    fields=["#368568","#54a972","#7fbe75","#a4cf78","#c7d97d","#e6d88b"]
    frost=["#568ea2","#77adb7","#98c8d5","#b8dce4","#d4ecf3","#f4fbf6"]
    trees=["#236d5f","#277f61","#369764","#45ae74","#6ac281","#86d287"]
    stone=["#687d70","#8b956b","#adab6e","#c5b478","#dfc891","#f8df9e"]
    sand=["#bc9c57","#c7a967","#d8b86c","#e9c57c","#f4d896","#fce7ab"]
    def rgb(colors):
        return np.array([tuple(bytes.fromhex(k[1:])) for k in colors],dtype="uint8")
    depth=np.where(altitude<-9,y%2,np.where(altitude<-6,2,np.where(altitude<-3,3,np.where(altitude<-1,4,5))))
    chart=rgb(water)[depth]
    for mask,colors in [(altitude>0,fields),(shade,trees),(hot,sand),((ridges+relief*.7>.38)&(altitude>0),stone),(cold,frost)]:
        chart[mask]=rgb(colors)[light[mask]]
    out=Image.fromarray(chart)
    draw=ImageDraw.Draw(out)
    # Small groups of firs and cliff ridges. Do not let them become fake map pins.
    clear=np.ones((h,w),bool)
    for a,b in edges:clear &= corridor(a,b)>6
    for mid in coords:clear &= radius(mid)>10
    for v in range(6,h-4,6):
        for u in range(4+v%4,w-6,7):
            if not clear[v,u] or altitude[v,u]<6:continue
            if ridges[v,u]>.38 and rng.random()<.53:
                ink,base,tip=("#6993a8","#bad4e0","#fffefa") if cold[v,u] else ("#9d805c","#ddbd83","#fff2c1")
                draw.polygon([(u-5,v),(u,v-6),(u+5,v)],fill=ink)
                draw.polygon([(u-4,v-1),(u,v-5),(u,v-1)],fill=base)
                draw.line((u-1,v-4,u,v-5,u+1,v-4),fill=tip)
            elif rng.random()<(.65 if shade[v,u] else .09) and not hot[v,u]:
                ink,cap=("#50868b","#b9d7d8") if cold[v,u] else ("#297b56","#71c46b")
                draw.polygon([(u-2,v),(u,v-4),(u+2,v)],fill=ink)
                draw.line((u-1,v-2,u,v-3),fill=cap)
                draw.point((u,v+1),fill=ink)
    return out
