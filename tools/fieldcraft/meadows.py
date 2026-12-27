"""Country roads of both Unova visits.

The wooded routes have different slopes, encounter plots and entrances. Their
surface treatment shares a small palette, but the walks and branch points are
laid out by hand. Crossing a grassy patch must never paint it over.
"""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage

from .districts import district,local,notice,shop,pads,retire,fixture,reopen
from .riverways import checkpoint
from .east_unova import neighbors
from .boulevard import finish,color_codes,texture
from .sinnoh_paths import LAWN
from .tiles import sprite,surface,speckle
from .quays import medallion
from .airstrip import woodland

SAND="decd83 d5b46a eee6a4 abab79 e4cf89"
GRASS="73cda4 a4c3c9 43a982 73c5a4 91e7b8"


def verge(p,*,extra="",wood=True,lawn=GRASS):
    # Match only the former ground colours. Leave bridge planks,
    # ledge edges, field signs, picnic tables and the water line alone.
    p.yards=True
    p.rural=True
    turf=lawn+" "+SAND+" "+extra
    finish(p,{turf:p.base},cover=turf)
    # White wildflowers were baked into the verge. Only clear the
    # characteristic three-colour bloom where a path or new bed crosses
    # it. The same whites also occur in kerbs, gates and sign faces.
    tint=p.substrate
    def trim(plan,pic):
        art=tint(plan,pic)
        uri,l,t=plan.art["scene"]
        src=sprite(uri)
        active=plan.dry & (plan.road!="")
        for x,y in plan.accents:active[y,x]=plan.dry[y,x]
        active &= ~(plan.step|plan.expose|plan.keep)
        for y,x in zip(*np.where(active)):
            a,b=16*int(x),16*int(y)
            colors=src.crop((a-l,b-t,a+16-l,b+16-t)).getcolors()
            hues={rgb[:3] for count,rgb in colors}
            if p.id[3:]=="12" and (250,238,191) in hues:
                # Petals cross the sandy loop at the apiarist's meadow.
                # Retain the outside corner cut of the new lane.
                source=src.crop((a-l,b-t,a+16-l,b+16-t))
                bloom=np.isin(color_codes(source),[0xfaeebf,0xfaf7d2,0xeee68b,0xffbd83,0xfee6a7])
                tile=pic.crop((a,b,a+16,b+16))
                art.paste(tile,(a,b),Image.fromarray(np.asarray(tile)[:,:,3]*bloom))
            elif {(105,197,108),(255,189,131),(213,211,217)}<=hues:
                tile=pic.crop((a,b,a+16,b+16))
                art.paste(tile,(a,b),tile)
            elif (137,213,124) in hues and ((246,238,152) in hues or (231,178,188) in hues):
                # Low white and pink blooms are baked into some grass.
                # Match only those pixels. A tree or a sign may share
                # the same cell, even directly over the path.
                source=src.crop((a-l,b-t,a+16-l,b+16-t))
                bloom=np.isin(color_codes(source),[0x89d57c,0xffffff,0xf6ee98,0xe7b2bc,0x6ca797])
                tile=pic.crop((a,b,a+16,b+16))
                art.paste(tile,(a,b),Image.fromarray(np.asarray(tile)[:,:,3]*bloom))
        return art
    p.substrate=trim
    if wood:edge_woods(p)


def sign(p,x,y,text):
    """Give the existing notice board a readable face, in situ."""
    if not p.fixed[y,x] or p.wet[y,x] or (x,y) in p.reserved:
        raise ValueError((p.id,"post",x,y))
    p.objects.append({"at":[x,y],"street_notice":True,"kind":"sign","text":text})
    p.reserved.add((x,y))
    def enamel(pic):
        d=ImageDraw.Draw(pic)
        u,v=x*16+8,y*16+15
        d.ellipse((u-8,v-3,u+8,v+1),fill="#61926e")
        for i in (u-8,u+5):
            d.rectangle((i,v-13,i+3,v),fill="#bf9560",outline="#56444a")
        d.rounded_rectangle((u-12,v-15,u+12,v-4),2,fill="#ffe8b4",outline="#544755",width=2)
        d.line((u-9,v-12,u+8,v-12),fill="#c57552",width=2)
        d.line((u-9,v-8,u+4,v-8),fill="#83624d")
    p.depth.append(enamel)


@district("bw b2","1")
def estuary(p):
    verge(p,wood=False)
    edge_woods(p,[(53,63),(53,69),(50,73),(50,82)],tree_at=(60,2),extend=[(41,64,63,67)])
    # The story runs north. A short west spur is a landing, not a
    # second dry shortcut. The full western terrace requires Surf.
    retire(p,"station_64")
    p.lane(3,(53,63),(53,55),(52,51),(52,35),(52,26),(55,23),(55,15),(54,8),(54,0))
    p.lane(2,(45,37),(52,37))
    p.lane(2,(55,23),(58,23))
    p.square("trail",(51,39,54,41),(52,54,55,55))
    p.bed("rose",(48,55,49,57),(56,18,58,19),(55,35,57,35))
    p.bed("iris",(49,34,50,35),(45,40,46,40),(52,7,52,8))
    p.linking([(53,63),(52,52),(52,37),(45,37),(55,22),(55,0)])
    p.lane(2,(7,75),(12,75),(13,73),(15,72),(15,64),(18,62),(18,56),(22,56),(24,53),(24,51),(19,50))
    p.existing((18,64,23,71),(16,72,23,73),(17,57,23,60))
    p.lane(2,(19,49),(19,51),(9,51),(9,50))
    p.lane(2,(18,62),(22,62),(22,67),(21,72))
    sign(p,15,74,"十七号水路在西边。过关口后是海路，请带上会冲浪的伙伴。")
    p.bed("iris",(8,77,10,78),(22,50,23,50),(19,58,19,60))
    p.linking([(7,75),(15,65),(18,56),(24,51),(19,49),(10,51)])
    p.sail((45,37),(44,37),(40,42),(33,45),(20,48),(20,49))
    checkpoint(p,6,75,"left",2)
    sign(p,55,53,"一号道路　往北是唐草镇，往南是鹿子镇。")
    sign(p,55,38,"西岸的路通向十七号水路。要从石阶下水，得先学会冲浪。")
    neighbors(p,{(50,40):("采花人","长草里的动静和林边不一样。我采花时会绕到路边。"),
                 (45,35):("钓客","顺着水道往西，过了几块礁石就能上岸。")})


@district("bw b2","2")
def dogleg(p):
    verge(p)
    # Opposing traffic: northbound in grass, southbound via two
    # ledge shortcuts. Leave space for the rival and a boulder loop.
    retire(p,"station_64")
    shop(p,"forest",25,39,depth=1)
    p.lane(3,(24,40),(16,40),(14,38),(14,28),(18,26),(40,26),(43,26),(47,25),(47,10),(51,9),(51,0))
    p.lane(3,(40,23),(40,26))
    p.lane(2,(20,27),(20,32))
    p.lane(2,(20,36),(20,40),(17,40),(15,43),(15,44))
    p.lane(2,(40,8),(40,14))
    p.existing((46,17,49,24))
    p.lane(2,(40,17),(40,18))
    p.lane(2,(40,21),(40,24))
    p.lane(2,(37,10),(49,10))
    p.lane(2,(51,10),(53,13),(56,14),(60,14),(60,23))
    p.bed("mix",(22,42,24,42),(25,25,27,25),(42,12,42,13),(47,8,48,8))
    p.bed("iris",(23,29,23,32),(31,24,33,24),(54,10,55,11),(31,12,32,13))
    reopen(p,(16,38,18,38))
    p.lane(2,(17,38),(17,39))
    p.linking([(17,38),(17,39),(19,40)])
    sign(p,17,37,"二号道路　坡坎只能往南跳。往北走的小径藏在长草里。")
    p.linking([(24,40),(14,30),(20,27),(41,26),(47,14),(51,0)])
    neighbors(p,{(15,40):("背包客","北行要穿过草丛。回来时朝南跳下坡坎，能少走一段。")})


@district("bw b2","3")
def nursery(p):
    if p.region=="bw":
        p.data["unova_staging"]={"u1_route3":{"story":[54,19],"guest1":[56,20],
            "lines":{"guest1":"黑连在这边等你。你们都拿到徽章了吗？"}}}
    verge(p,wood=False)
    edge_woods(p,[(79,31),(79,36),(83,40),(83,52)])
    retire(p,"4ff6ed34","c75518af")
    shop(p,"harvest",68,11,depth=1,mat="rose")
    shop(p,"forest",77,11,depth=1)
    p.lane(3,(79,31),(79,22),(76,19),(10,19),(10,11),(8,10))
    p.lane(2,(10,10),(21,10),(26,10),(26,14))
    p.lane(3,(44,19),(44,37),(48,38),(49,42),(49,49),(46,50),(14,50),(12,54),(7,54))
    p.lane(2,(9,19),(10,25),(12,33),(14,38))
    p.lane(2,(71,19),(71,13),(61,13),(60,10))
    p.lane(2,(69,13),(80,13))
    p.square("trail",(67,11,69,13),(76,11,78,13))
    p.lane(2,(72,13),(77,13))
    p.lane(2,(77,12),(77,14))
    p.lane(2,(17,49),(17,51))
    p.bed("rose",(64,12,65,13),(73,12,74,12),(56,9,57,10),(67,15,68,15))
    p.bed("iris",(81,14,83,15),(12,12,13,13),(10,52,11,53),(47,40,47,43))
    p.bed("mix",(26,53,29,53),(35,52,37,52),(12,17,13,17))
    p.linking([(79,31),(77,12),(68,12),(71,19),(10,19),(8,10),(44,20),(44,35),(47,50),(7,54)])
    checkpoint(p,6,54,"left")
    medallion(p,7,10,"left")
    neighbors(p,{(66,14):("保育员","红顶房子是幼儿园。想托付伙伴，沿这条小路往东走，进隔壁的绿顶屋。"),
                 (70,12):("保育员","大路在台阶下面。顺着台阶向南走，就能回到河边。")})


def edge_woods(p,*runouts,tree_at=None,extend=(),road_width=48):
    """Continue an existing woodland into the margin beyond the camera.

    Sample only an existing 2 x 2 closed canopy from this field. Use the
    same alignment on the last row of each terrain chunk. A map exit gets
    visible space on the far side even though it is already on another map.
    """
    def paint(pic):
        key,x,y=p.art["scene"]
        paper=Image.new("RGBA",pic.size)
        paper.alpha_composite(sprite(key),(x,y))
        visible=np.asarray(paper)[:,:,3]
        empty=(visible==0)&(np.asarray(pic)[:,:,3]==0)
        for l,t,r,b in extend:empty[t*16:(b+1)*16,l*16:(r+1)*16]=True
        if not empty.any():return
        if tree_at:
            i,j=tree_at
            pattern=paper.crop((16*i,16*j,16*i+32,16*j+32))
            if pattern.getchannel("A").getextrema()[0]!=255:raise ValueError((p.id,tree_at))
        else:
            choices={}
            for j in range(0,p.h-1,2):
                for i in range(0,p.w-1,2):
                    if not p.fixed[j:j+2,i:i+2].all():continue
                    if not visible[j*16:j*16+32,i*16:i*16+32].all():continue
                    tile=paper.crop((i*16,j*16,i*16+32,j*16+32))
                    token=tile.tobytes()
                    choices[token]=choices.get(token,0)+1
            token=max(choices,key=choices.get)
            if choices[token]<3:raise ValueError((p.id,"specify canopy"))
            pattern=Image.frombytes("RGBA",(32,32),token)
        shade=np.tile(np.asarray(pattern),((p.h+1)//2,(p.w+1)//2,1))[:pic.height,:pic.width]
        if runouts:
            mask=Image.new("L",pic.size)
            outline=Image.new("L",pic.size)
            for lane in runouts:
                path=[(x*16+8,y*16+8)for x,y in lane]
                ImageDraw.Draw(mask).line(path,fill=255,width=road_width,joint="curve")
                ImageDraw.Draw(outline).line(path,fill=255,width=94,joint="curve")
            for im,k in ((outline,p.base),(mask,p.path)):
                selected=empty & (np.asarray(im)>0)
                u,v=np.nonzero(selected)
                shade[selected,:3]=np.asarray(surface(k))[u%16,v%16,:3]
        out=np.array(pic)
        out[empty]=shade[empty]
        pic.paste(Image.fromarray(out))
    p.depth.append(paint)
