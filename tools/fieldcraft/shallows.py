"""Sinnoh's pond margins, sand bars and the fishing bridge.

The old backdrop shares a swatch between dry banks and water. Sample
only that material, and read the underlying movement type separately.
"""
from PIL import Image, ImageDraw
from scipy import ndimage
import numpy as np

from .boulevard import color_codes, texture
from .estuaries import paint, soundings, PAD
from .tiles import speckle, sprite

POOLS={"204","212","214","225","228","229","route_205_north","pal_park"}
SAND_BARS={"213","220","223","224"}
WASH=(0x96a4b4,0x9295b2,0xbdcde6,0x9cb4de,0x7598c3)


def expand(cells):
    return cells.repeat(16,axis=0).repeat(16,axis=1)


def mask_layer(pic,mask,rgb):
    ys,xs=np.nonzero(mask)
    if not len(xs):return
    top,left=int(ys.min()),int(xs.min())
    bottom,right=int(ys.max())+1,int(xs.max())+1
    box=(left,top,right,bottom)
    cut=mask[top:bottom,left:right]
    data=np.array(pic.crop(box))
    data[cut,:3]=rgb
    data[cut,3]=255
    pic.paste(Image.fromarray(data),(left,top))


def still_water(p,pic,area,marsh=False):
    """Short shore shadows below the bank. Long reflections in deeper water."""
    y,x=np.nonzero(area)
    if not x.size:return
    levels=ndimage.distance_transform_edt(area)[area]
    cx,cy=x.astype(np.float32),y.astype(np.float32)
    angle=np.sin(cx*.13+cy*.05)+np.sin(cy*.24-cx*.06)
    depth=levels+angle*1.2+np.sin(cx*.034+cy*.036)*2
    palette=("427889","508e96","5bada0","78c5ac","9dd4b6") if marsh else (
        "336499","3b7ca9","449aba","60b7c4","8acfc8")
    swatch=np.array([list(bytes.fromhex(c)) for c in palette],np.uint8)
    colors=swatch[4-np.digitize(depth,[4,10,21,38])]
    # Sunlight comes from the top left, the north bank is cooler.
    shade=(levels<5)&~area[(y-5).clip(min=0),x]
    colors[shade]=(49,102,126)
    crest=(cy+np.rint(angle)+np.floor(cx/52))%19
    split=(cx+cy*2+np.floor(cy/14)*17)%51
    colors[(crest==0)&(split<12)]=(116,201,203)
    colors[(crest==3)&(split>39)&(split<45)]=(150,225,220)
    colors[(levels<2)&(angle>-.23)&~shade]=(204,241,213)
    mask_layer(pic,area,colors)
    leaves=Image.new("RGBA",pic.size)
    ink=ImageDraw.Draw(leaves)
    for x,y in sorted(zip(*np.nonzero(area[::16,::16].T))):
        x,y=int(x),int(y)
        s=speckle(x,y,p.salt)
        if s%9:continue
        X,Y=x*16,y*16
        if not (12<X<pic.width-12 and 12<Y<pic.height-12):continue
        if area[Y-10:Y+11,X-10:X+11].all():continue
        if not area[Y-5:Y+6,X-6:X+7].all():continue
        for dx,dy,r in [(0,0,4),(7,3,2),(-5,5,2)]:
            a,b=X+dx,Y+dy
            ink.ellipse((a-r,b-r//2,a+r,b+r//2+1),fill="#376873")
            ink.ellipse((a-r,b-r//2-1,a+r,b+r//2-1),fill="#69af60")
            ink.line((a-r+1,b-2,a+1,b-2),fill="#b3dd77")
            ink.line((a,b-1,a+2,b-1),fill="#49775e")
        if s%2:
            ink.line((X-2,Y-2,X+2,Y-2),fill="#ffb7ae",width=2)
            ink.point((X,Y-2),fill="#ffe59f")
    detail=np.asarray(leaves)
    mask=area & (detail[:,:,3]>0)
    mask_layer(pic,mask,detail[mask,:3])


def fishing_deck(p,pic):
    # Three tile wide timber elbows. Keep the inside clear for the anglers
    # and B-button turns. Low beams follow the water, never a land approach.
    cells={(x,y) for a,b,r,s in [(9,18,18,20),(16,21,24,23)]
           for y in range(b,s+1) for x in range(a,r+1)}
    d=ImageDraw.Draw(pic)
    for x,y in sorted(cells):
        assert p.dry[y,x]
        u,v=x*16,y*16
        for j in range(0,16,8):
            c=speckle(x,y,j)
            d.rectangle((u+j,v,u+j+7,v+15),fill=("#b97d4b","#c68c58","#b77b51")[c%3])
            d.line((u+j,v,u+j,v+15),fill="#795241")
            d.line((u+j+1,v,u+j+1,v+15),fill="#edbc81")
            d.line((u+j+5,v+c%6,u+j+5,v+8+c%7),fill="#a87048")
            if c%4==0:d.line((u+j,v,u+j+7,v),fill="#78503e")
        for side in [-1,1]:
            if not p.wet[y+side,x]:continue
            edge=v+(15 if side>0 else 0)
            for dy,color in [(3,"#624638"),(2,"#976442"),(1,"#f0c687"),(0,"#614243")]:
                d.line((u,edge-dy*side,u+15,edge-dy*side),fill=color)
            if x%2==1:
                a,b=u+7,edge-side*2
                d.rectangle((a-3,b-3,a+3,b+3),fill="#896046",outline="#533e39")
                d.ellipse((a-3,b-4,a+3,b+1),fill="#f1c683",outline="#644039")
                d.line((a-1,b-2,a+1,b-2),fill="#ac7648")
    for x,y,direction in [(16,21,-1),(18,20,1)]:
        u,v=x*16+(15 if direction==1 else 0),y*16
        for t,col in enumerate(("#5d4039","#ecbe7f","#ae7344","#76533b")):
            d.line((u-direction*t,v,u-direction*t,v+15),fill=col)

def moonglade(p,pic,codes,wet,name):
    if name.endswith("_forest"):
        # These ornamental springs have no surf tile. The encounter platform,
        # crescent, stepping stones and bridge remain on top of the water.
        pool=np.isin(codes,[0x8bc0ea,0x9cd5ff,0x73bdf6])
        still_water(p,pic,pool)
        if name.startswith("newmoon"):
            rgb=np.asarray(pic)[pool,:3].astype(float)
            rgb=rgb*[.96,.77,.93]+[7,2,14]
            mask_layer(pic,pool,np.clip(rgb,0,255).astype(np.uint8))
    else:
        # The upper tree bank is on land. Blue was baked into the floor
        # even in the western cove with its low, windswept bushes.
        land=np.isin(codes,[0x4a7bde,0x3e73b7,0x62acee,0x478cd6,0x9cd5ff,0x8bc0ea])&~wet
        y,x=np.nonzero(land)
        keep=(y<243)|((x<151 if name.startswith("newmoon")else x>325)&(y<322))
        land[y[~keep],x[~keep]]=False
        turf=texture("fern",pic.width,pic.height,p.salt)
        mask_layer(pic,land,turf[land])


def marshland(p,pic,codes,base):
    """Stipple the walkable mud and the patches of shallow rainwater.
    The large feature on the eastern bank is not a gap in the map."""
    area=np.isin(codes,[0x525252,0x397e54,0x52627e,0x414a6a])
    area[:,:1152]=False
    area[161:,1780:]=False
    # Discard isolated dark pixels on the path, the cottage and the cliffs.
    labels,_=ndimage.label(area)
    area&=np.bincount(labels.ravel())[labels]>120
    y,x=np.nonzero(area)
    d=ndimage.distance_transform_edt(area)[area]
    l=d+np.sin(x/9+y/6)+np.cos(y/7-x/5)*1.3
    sun=np.sin(y/13+x/25)+np.cos(x/7-y/21)
    colors=np.uint8([[112,156,89],[79,125,80],[94,112,74],[122,105,72],[109,91,66],[94,79,62]])
    ink=colors[np.digitize(l+sun,[2,5,9,14,22])]
    ink[(l>7)&(sun>1.2)]=(73,110,84)
    s=(x//3*7+y//2*11+(x//8)*(y//6))%33
    ink[(s==3)&(d>3)]=(132,136,80)
    ink[(s==6)&(d>9)]=(93,95,62)
    ink[((y+np.rint(sun))%15==0)&((x-y*5)%39<11)&(l>9)&(sun>1.35)]=(172,190,130)
    mask_layer(pic,area,ink)
    d=ImageDraw.Draw(pic)
    for j,i in np.argwhere(area[8::16,8::16]):
        u,v=int(i)*16+8,int(j)*16+8
        k=speckle(int(i),int(j),731)
        if k%4 or not area[v-5:v+6,u-6:u+7].all():continue
        if k%7<3:
            d.line((u-5,v+1,u+1,v+1,u+4,v),fill="#d1b47b")
            d.line((u-2,v+3,u+3,v+3),fill="#8b895a")
        else:
            for dx in (-5,0,4):
                d.line((u,v+2,u+dx,v-3-k%3),fill="#47553c",width=2)
                d.line((u,v,u+dx,v-5),fill="#b2b963")
    timber(p,pic,[(48,23,51,24),(54,19,63,20)],[(52,10,53,24)])
    # The boards meet a short gravel approach to the door. End the
    # material at the same lip as the timber, not a bare strip of lawn.
    from .tiles import surface
    for y,start in ((17,69),(18,68),(19,64),(20,64)):
        for x in range(start,70):
            if p.dry[y,x] and not p.step[y,x] and (x,y) not in p.accents:
                pic.paste(surface("dirt",speckle(x,y,17)%8),(x*16,y*16))
    # The cycling beam crosses above the path on row thirteen.
    pic.paste(base.crop((832,204,864,212)),(832,204))


def timber(p,pic,horizontal,vertical=()):
    d=ImageDraw.Draw(pic)
    for upright,spans in enumerate((horizontal,vertical)):
        for l,t,r,b in spans:
            assert p.dry[t:b+1,l:r+1].all(),(p.id,l,t)
            def xy(a,z):return (z,a) if upright else (a,z)
            a,z=xy(l*16,t*16)
            end,side=xy(r*16+15,b*16+15)
            for u in range(a,end+1,8):
                k=speckle(u,z,27)
                d.rectangle([xy(u,z),xy(u+7,side)],fill=("#b78256","#b67c56","#c78857")[k%3])
                for i,c in [(0,"#70483e"),(1,"#eabe84"),(7,"#996744")]:
                    d.line([xy(u+i,z),xy(u+i,side)],fill=c)
                d.line([xy(u+4,z+5+k%5),xy(u+4,z+17+k%8)],fill="#a86b45")
                d.line([xy(u+3,z+10+k%5),xy(u+3,z+12+k%5)],fill="#d29b68")
                for j in (z+5,side-5):d.point(xy(u+4,j),fill="#583e42")
            for h,sign in ((z,1),(side,-1)):
                for u in range(a,end+1,16):
                    x,y=xy(u//16,h//16-sign)
                    if not p.wet[y,x]:continue
                    for j,c in enumerate(("#613d3c","#edbd7b","#b68046","#735442")):
                        d.line([xy(u,h+j*sign),xy(u+15,h+j*sign)],fill=c)
                    if u%32==0:
                        X,Y=xy(u+8,h+2*sign)
                        d.rectangle((X-3,Y-4,X+3,Y+3),fill="#7d563d",outline="#573e3d")
                        d.ellipse((X-3,Y-5,X+3,Y),fill="#e3b975",outline="#6c4337")
                        d.line((X-1,Y-3,X+1,Y-3),fill="#966242")


def finish(p,pic):
    name=p.data["id"][7:]
    island=name.startswith(("fullmoon_island","newmoon_island"))
    if not island and name not in POOLS|SAND_BARS|{"route_212_south","iron_island"}:return
    scene,l,t=p.art["scene"]
    base=Image.new("RGBA",pic.size)
    base.alpha_composite(sprite(scene),(l,t))
    base.alpha_composite(pic)
    codes=color_codes(base)
    wet=expand(p.wet)
    if island:moonglade(p,pic,codes,wet,name)
    if name in POOLS:
        pool=(codes==0x8bc0ea)&wet
        if not pool.any():raise ValueError((p.id,"lost pond"))
        still_water(p,pic,pool)
        if name=="route_205_north":fishing_deck(p,pic)
    if name in SAND_BARS:
        # The old repeating diagonal blue streaks could extend inland.
        # Follow rock and item silhouettes even partway through a tile.
        bars=np.isin(codes,WASH)
        # The baked grey fringe of the old sand bar can extend a whole
        # cell beyond the animated swatch. Do not pick up grey roofs.
        bank=ndimage.binary_dilation(bars,iterations=19)
        bars|=bank&np.isin(codes,[0xacbdd3,0xa9afc9,0xe2e0cd])
        on_land=bars & ~wet
        if on_land.any():
            shore=texture("shell",pic.width,pic.height,p.salt)
            level=ndimage.distance_transform_edt(~wet)
            fringe=level[on_land]<6
            grain=shore[on_land].astype(np.float32)
            grain[fringe]=grain[fringe]*.86+np.array([12,32,27])
            mask_layer(pic,on_land,grain.astype(np.uint8))
        at_sea=bars&wet
        if at_sea.any():
            from .estuaries import BASINS, SHORES, channel
            group=SHORES[BASINS[name]]
            paint(pic,at_sea,channel(p,name,group),*group[name])
    if name in {"pal_park","route_212_south","iron_island"}:
        # Rocks and narrow bridges interrupt navigation but not the water
        # around their bases. Only replace the wave colours in the channel.
        reaches=wet|ndimage.binary_dilation(wet,iterations=17)
        sea=reaches&np.isin(codes,[0x4a7bde,0x3e73b7,0x62acee,0x478cd6,0x9cd5ff])
        if sea.any():
            paint(pic,sea,soundings(p,np.pad(p.wet,PAD,mode="edge")),0,0,name=="route_212_south")
        if name=="iron_island":
            timber(p,pic,[(3,21,6,22)])
    if name=="route_212_south":
        marshland(p,pic,codes,base)
        # Small walkable rain pools on both banks. Keep blades fully legible.
        puddles=(codes==0x8bc0ea)&expand(p.dry&~p.step)
        v,u=np.nonzero(puddles)
        d=ndimage.distance_transform_edt(puddles)[puddles]
        rgb=np.tile(np.uint8([110,181,163]),(len(u),1))
        rgb[d<4]=(139,202,177)
        rgb[(u*3+v*11)%47<2]=(90,161,141)
        rgb[((v+np.rint(np.sin(u/4)))%11==0)&((u+v*7)%21<7)]=(192,231,205)
        mask_layer(pic,puddles,rgb)
