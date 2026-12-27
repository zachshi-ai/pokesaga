"""Weathered surfaces on the cliff trail, the snow pass and the cold beach.

These plans change elevation or climate in the middle of a walkable lane.
Blend mineral colours on passable soil only. Leave ledges, plank decks, sea,
stairs and encounter blades under the control of the original layers.
"""
import numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw
from .tiles import speckle


# Low soil, verge, worn track, short turf, loose snow, packed snow.
QUARRY=("b88358","dcae6c","f0d895","a1a76b","9d9d9d","cbcbcb")
PASS=("ad795e","c48f70","dab18a","769654","d0dee3","b0c9db")
BEACH=("a7855d","ddcb94","b69f78","94b591","d8e5e8","aac3d3")


def wear(p,im):
    coast=p.id=="galar_9"
    ridge=p.id=="galar_8"
    pal=BEACH if coast else PASS if ridge else QUARRY
    rgb=np.array([list(bytes.fromhex(c)) for c in pal],np.float32)
    grid=np.where(p.road!="",p.road,p.land)
    soil=np.isin(grid,["marl","dunes","dust","sand","silt","lawn","meadow",
                           "garden","fern","snow","drift","ice"])
    lane=np.isin(grid,["quartz","snowpath","dirt","shell","trail"])
    lane|=np.isin(p.road,("dunes","claypath"))
    mask=(soil|lane)&(p.tiles==0)
    if coast:mask[:,:26]=False
    if p.id=="armor_desert":mask&=grid!="lawn"
    if not mask.any():return
    cold=np.isin(grid,["snow","drift","ice","snowpath"])
    herb=np.isin(grid,["meadow","lawn","garden","fern"])
    shade=np.isin(grid,["dust","marl","dunes"])
    def field(cells):
        arr=(cells&mask).astype(np.float32).repeat(4,0).repeat(4,1)
        return ndimage.gaussian_filter(arr,2.15,mode="nearest")
    weights=np.maximum(.0001,field(mask))
    wet,grass,path,clay=[field(z)/weights for z in (cold,herb,lane,shade)]
    y,x=np.indices((im.height,im.width))
    coords=((y-1.5)/4,(x-1.5)/4)
    def sample(layer):
        return ndimage.map_coordinates(layer,coords,order=1,mode="nearest")
    grit=(((x//2*7+y//2*37+x*y//5)%29)-14)/391
    wind=.044*np.sin((x-1.8*y)/17.)+.036*np.sin((x+2.2*y)/29.)+.025*np.cos((x*2-y)/8.)
    def dye(start,end,q):
        v=np.clip(np.floor(4*q+.5),0,4)[:,:,None]*.25
        return (1-v)*start+v*end
    exposure=sample(clay)
    if ridge:exposure*=.65
    base=dye(rgb[1],rgb[0],.62*exposure+wind*1.8+grit)
    base=dye(base,rgb[3],sample(grass)*1.25+wind+grit-.05)
    track=sample(path)
    ink=np.clip(1.55*track+wind*2+grit-.31,0,1)
    if p.id=="armor_desert":ink*=.81
    if p.id=="galar_dusty":ink*=.70
    warm=dye(base,rgb[2],ink)
    if ridge or coast:
        snow=dye(rgb[4],rgb[5],ink)
        if ridge:
            # Snow also settles on the exposed turns leading into the pass.
            belt=(x+16*np.sin(y/35)+10*np.cos(y/11)-525)/175.
            ice=np.maximum(.8*sample(wet),belt)+wind+grit
        else:
            ice=sample(wet)*.8+wind+grit
        warm=dye(warm,snow,ice)
    # Individual pebbles and wind ripples interrupt a worn edge. Never
    # resample the artwork of an adjacent cliff or render through a door.
    shade=np.where((x//2*109+y*83+x*y//11)%91==3,-12,0)
    shade+=np.where((x*31+y//2*29+x*y//7)%103==11,11,0)
    shade+=np.rint(1.8*np.sin((y+np.sin(x/10)*2)*1.7)).astype(int)
    colour=np.clip(warm+shade[:,:,None],0,255).astype(np.uint8)
    area=mask.repeat(16,0).repeat(16,1)
    result=np.array(im)
    result[area]=colour[area]
    im.paste(Image.fromarray(result),(0,0))
    d=ImageDraw.Draw(im,"RGBA")
    for j,i in zip(*mask.nonzero()):
        a=int(i);b=int(j);z=speckle(a,b,p.salt)
        if (a,b) in p.reserved or (a,b) in p.cover:continue
        u=a*16+z%6+2;v=b*16+z//12%7+4
        for dx,dy in ((0,-1),(-1,0),(1,0)):
            if not p.inside((a+dx,b+dy)):continue
            if grid[b+dy,a+dx] not in ("bluff","chalk","crag","snowbank"):continue
            if dy<0:d.line((16*a,16*b,16*a+15,16*b),fill=(69,52,49,73),width=3)
            elif dx:d.line((16*a+8+dx*7,16*b,16*a+8+dx*7,16*b+15),fill=(73,52,45,54),width=2)
        if z%8==1 or (z%4==2 and not lane[b,a]):
            d.line((u-1,v+1,u+3,v+1,u+5,v-1),fill=(64,63,72,87))
            d.line((u,v,u+3,v),fill=(255,249,210,157))
            d.line((u+6,v+3,u+7,v+3),fill=(75,52,53,72))
        elif not (coast or ridge) and z%5==1:
            d.line((u-1,v,u+4,v,u+6,v-2,u+9,v-2),fill=(125,75,41,62))
            d.line((u-2,v+2,u+4,v+2,u+7,v),fill=(253,225,143,167))
