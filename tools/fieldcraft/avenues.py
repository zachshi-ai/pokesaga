"""Bridges, plazas and actual door addresses of the central Unova towns."""
import json
from functools import lru_cache
from PIL import Image,ImageDraw
import numpy as np
from .native import local as region_path
from .districts import district,retire,local,shop,fixture,pads,row,rail,notice,building,support
from .quays import medallion
from .spokes import grove
from .east_unova import neighbors
from .tiles import sprite,surface,speckle,rail as edging
from .boulevard import disc,drain


@lru_cache(None)
def room(era,key):
    return json.loads(region_path(era,key).read_bytes())


def enter(p,doors=(),exceptions=None):
    """Move off a real reverse step into the front hall. West/east
    concourses and the four market entrances have their own bearings.
    Never adjust a mechanism or a room with an existing clear arrival.
    """
    moves={a:(0,-1) for a in doors}
    moves.update(exceptions or {})
    for w in p.warps:
        at=tuple(w["at"])
        if at not in moves:continue
        dest=w["to"]
        m=room(p.region,dest["map"].removeprefix("unova_"))
        reverse=[row for row in m["warps"] if row["at"]==dest["at"] and row.get("trigger")=="step"]
        if not reverse:continue
        if m["id"]==p.data["id"] or reverse[0]["to"]["map"]!=p.data["id"]:
            raise ValueError((p.id,"different return address",at,dest))
        x,y=dest["at"]
        dx,dy=moves[at]
        x+=dx
        y+=dy
        if not (0<=x<m["size"][0] and 0<=y<m["size"][1]) or m["physics"]["collision"][y][x] or any(
            n.get("at")==[x,y] for n in m["warps"]+m.get("npcs",[])+m.get("objects",[])):
            raise ValueError((p.id,"unclear entry",at,m["id"],x,y))
        dest["at"]=[x,y]


@district("bw b2","nimbasa","pavers","quay",yards=False)
def stadiums(p):
    if p.region=="bw":
        p.data["unova_staging"]={
            "u1_father":{"story":[47,22],"guest1":[48,20],"guest2":[50,21],
                  "lines":{"guest1":"爸爸一路追到剧场来了。我想把自己的打算告诉他。","guest2":"听听他们怎么说吧。"}}}

    # Keep stadium, performance hall, fountains, bridges, two parallel
    # causeways, subway apron and gates. Address the apartment roofs.
    retire(p,"b76f0b68")
    shop(p,"brass",15,39,depth=3)
    shop(p,"loft_red",22,39,depth=3)
    shop(p,"watchhouse",15,51,depth=3)
    p.lane(3,(0,21),(13,22),(54,22),(63,21))
    from .districts import reopen
    # A second pedestrian connection inside the row of street lamps.
    # No trainer in the story queue can seal the route to a venue.
    reopen(p,(3,18,59,19))
    from .depots import file
    for u,venue in ((6,"tennis"),(30,"stadium")):
        notice(p,u,17,"进门后，直走乘升降台去练习场，北侧楼梯通向看台。")
        p.objects[-1]["venue"]=file(venue)
    notice(p,52,17,"音乐剧会馆  ·  走过星光门廊，一楼是换装和排练大厅。")
    p.lane(2,(3,18),(59,18))
    p.linking([(3,18),(9,18),(27,18),(49,18),(59,18)])
    p.lane(3,(9,17),(9,22))
    p.lane(3,(27,17),(27,50),(35,50),(46,50),(45,63))
    p.lane(3,(49,17),(49,50),(45,50))
    p.lane(3,(38,42),(38,50))
    p.lane(3,(49,44),(52,44))
    p.lane(3,(15,39),(15,41),(27,41))
    p.lane(3,(15,51),(15,53),(27,53),(27,49))
    p.lane(2,(22,39),(22,41))
    p.lane(2,(22,51),(22,53))
    p.existing((0,0,63,63))
    p.linking([(45,62),(51,44),(49,18),(62,21),(27,18),(9,18),(1,21),(15,40),(22,40),
               (15,52),(22,52),(38,43)])
    # Preserve the old rail and bench silhouettes. A planted border
    # follows the wall bases, stopping before each walkable forecourt.
    def gardens(pic):
        for x,y,w,h in [(11,32,14,7),(11,43,7,8)]:
            for j in range(y,y+h):
                for i in range(x,x+w):
                    if not p.fixed[j,i]:continue
                    u,v=i*16,j*16
                    pic.paste(surface("lawn",speckle(i,j,p.salt)%7),(u,v))
                    if j in (y,y+h-1) or i in (x,x+w-1):
                        pic.alpha_composite(edging("hedge",10,speckle(i,j,5)%7),(u,v))
    p.depth.append(gardens)
    grove(p,(12,35),(19,35),(12,46))
    row(p,"planter_compact",(12,38),(19,38),(12,50))
    for x,y,face in [(0,21,"left"),(63,21,"right"),(52,44,"right"),(45,63,"down")]:
        medallion(p,x,y,face)
    p.doormat(22,51,"rose")
    enter(p,[(27,17),(22,51),(49,17),(38,42),(15,39),(9,17),(22,39),(15,51)],
          {(45,63):(0,1),(0,21):(-1,0),(63,21):(1,0)})
    neighbors(p,{
        (25,36):("房客","隔着水道的一排屋顶是两座球场和音乐剧会馆。沿着这条路往北就是桥。"),
        (25,34):("房客","要看比赛的话，从这座桥过河刚好就是大球场。"),
        (32,21):("球迷","左手边是小球场，右手边那栋闪闪发亮的是音乐剧会馆。"),
        (34,21):("球迷","我是坐对战地铁从外地赶来看球的。从这儿向西就是大球场。"),
        (41,21):("演员","往东再走一小段就能看到舞台上的星星。"),
        (50,37):("孩子","听见过山车的声音了吗？从桥头沿路向南，再绕去东边。"),
        (51,42):("游客","游乐园的入口在东边，两排树中间。"),
        (49,52):("游客","中间黑色屋顶下有通往对战地铁的台阶。")})


def sea_gaps(p):
    """Complete the missing north-east panel and BW2 south coast with
    registered, phase-aligned swells from the same local backing layer.
    Mark the edge of navigable water where there is no natural breakwater.
    """
    def fill(pic):
        src=np.asarray(sprite(p.art["scene"][0]))
        flat=src[33*16:37*16,68*16:72*16]
        assert flat[:,:,3].min()==255
        a=np.array(pic)
        missing=(src[:,:,3]==0)&(a[:,:,3]==0)
        y,x=np.nonzero(missing)
        a[y,x]=flat[(y-16)%64,x%64]
        pic.paste(Image.fromarray(a))
        d=ImageDraw.Draw(pic)
        colors={"3160aa","3f7bb9","478cd6","3e73b7","000000"}
        for j in range(1,p.h-1):
            for i in range(1,p.w-1):
                if not p.fixed[j,i] or p.wet[j,i] or not p.wet[j-1:j+2,i-1:i+2].any():continue
                if not (i>=63 or j>=38 and i>=42):continue
                patch=src[j*16:j*16+16,i*16:i*16+16,:3]
                if not all(bytes(c).hex() in colors for c in np.unique(patch.reshape((-1,3)),axis=0)):continue
                u,v=i*16+8,j*16+8
                if i%2==0 and (p.wet[j+1,i] or p.wet[j-1,i]) or j%2==0 and (p.wet[j,i+1] or p.wet[j,i-1]):
                    d.arc((u-8,v+1,u+7,v+7),15,165,fill="#a6d9e9")
                    d.ellipse((u-6,v-1,u+6,v+5),fill="#203b6f")
                    d.rounded_rectangle((u-4,v-3,u+4,v+3),2,fill="#d25449",outline="#4a4358")
                    d.rectangle((u-3,v-1,u+3,v+1),fill="#ffedc1")
                    d.line((u,v-4,u,v-8),fill="#483f51",width=2)
                    d.rectangle((u-1,v-9,u+2,v-7),fill="#ffcb63")
    p.depth.append(fill)


def covered_market(p,north):
    """Four exits. The western portico leads to the small separate stall.
    Tile ridges, clerestory, canvas shades & crates, no door on a false front.
    """
    def canopy(pic):
        dusk="#4b4148"
        gold="#eeb05c"
        d=ImageDraw.Draw(pic)
        l=10*16
        r=19*16-1
        y=north*16
        if north==33:
            # Cover the last line of the old awning with an entry apron.
            for i in range(l,r+1,16):
                pic.paste(surface("promenade",speckle(i,y,4)%5),(i,y-16))
        floor=41*16
        u=14*16+8
        for i in range(l,r+1,16):
            for j in range(y,floor,16):
                pic.paste(surface("brick",speckle(i,j,40)%5),(i,j))
        d.rectangle((l+6,y+5,r-5,floor-1),fill="#866452",outline=dusk)
        d.rectangle((l+9,y+6,r-9,floor-4),fill="#f1ca84",outline="#723e3c")
        d.rectangle((l+12,y+7,r-12,floor-10),fill="#6e4e45")
        # The copper roof is divided by a raised skylight along its spine.
        crest=37*16-13
        for x in [l+1,r-9]:
            d.rectangle((x,y+14,x+8,floor-1),fill="#9c6752",outline=dusk)
            d.line((x+2,y+16,x+2,floor-3),fill="#e5ad73",width=2)
        for j in range(0,crest-y+6):
            shade=["#3b706f","#447e78","#629580","#6ca88b","#99be8d","#478576"][j%6]
            edge=max(0,(crest-y-j)//4)
            d.line((l+edge+1,y+j+4,r-edge-1,y+j+4),fill=shade)
        for i in range(l+6,r,12):
            d.line((int(i+(u-i)*.22),y+5,i,crest+8),fill="#395962",width=2)
            d.line((int(i+(u-i)*.22)+1,y+6,i+1,crest+8),fill="#b0cb92")
        d.rectangle((l,crest+7,r,crest+14),fill="#376461",outline=dusk)
        d.line((l+1,crest+8,r-1,crest+8),fill="#e3bf7a",width=2)
        d.rectangle((l+14,crest-18,r-14,crest-2),fill="#e6b671",outline=dusk)
        for x in range(l+17,r-20,12):
            d.rectangle((x,crest-15,x+9,crest-4),fill="#416774",outline=dusk)
            d.rectangle((x+1,crest-14,x+8,crest-9),fill="#86bcc3")
            d.line((x+3,crest-10,x+7,crest-14),fill="#caeddf")
        d.rectangle((l+11,crest-22,r-11,crest-17),fill="#438178",outline="#324c4d")
        d.line((l+12,crest-21,r-12,crest-21),fill="#9fd390")
        for y0 in (crest+16,crest+32):
            for x in range(l+15,r-19,9):
                d.rectangle((x,y0,x+6,y0+10),fill="#385366",outline=dusk)
                d.line((x+2,y0+6,x+4,y0+3),fill="#9acece")
        for x in [l+10,u-18,u+12,r-15]:
            d.rectangle((x,crest+13,x+6,floor-3),fill="#ae6d48",outline=dusk)
            d.line((x+2,crest+15,x+2,floor-5),fill=gold,width=2)
        d.rectangle((u-11,floor-34,u+11,floor-1),fill="#312e40",outline=dusk)
        for n in range(3):d.line((u-11-n,floor-5+2*n,u+11+n,floor-5+2*n),fill=["#b68c69","#fad693","#ae8062"][n])
        for x0 in (l+7,u+17):
            for i in range(7):
                x=x0+7*i
                color="#ad3c36" if i%2==0 else "#fcddb1"
                d.rectangle((x,floor-34,x+6,floor-21),fill=color)
                d.line((x,floor-33,x+6,floor-33),fill="#ffe9b1")
                d.rounded_rectangle((x,floor-26,x+6,floor-18),2,fill="#e86e49" if i%2==0 else "#f8e7c4",outline=dusk)
            for j in range(3):
                x=x0+3+15*j
                d.rectangle((x,floor-15,x+13,floor-3),fill="#a66a3f",outline=dusk)
                d.line((x+1,floor-6,x+12,floor-6),fill="#6e483c")
                for i in range(3):
                    left=x+i*4+1
                    d.ellipse((left,floor-15-i%2,left+4,floor-11-i%2),fill=["#e85439","#b2ce4d","#f6c147"][j],outline="#775339")
                d.line((x+1,floor-9,x+12,floor-9),fill="#ffcb72",width=2)
        d.rounded_rectangle((u-19,floor-44,u+19,floor-29),2,fill="#7f453d",outline=dusk)
        d.rectangle((u-16,floor-42,u+16,floor-31),fill="#376868",outline=gold)
        for x in [u-8,u,u+8]:
            d.ellipse((x-3,floor-38,x+3,floor-33),fill="#ffbc53",outline=dusk)
            d.line((x,floor-39,x+3,floor-41),fill="#b6e380",width=2)
        for x in (l,r-11):
            d.rectangle((x,37*16-3,x+11,38*16+2),fill="#3e3041",outline="#ecb569")
    p.depth.append(canopy)
    for x,y,face in ((14,north,"down"),(14,41,"up"),(10,37,"right"),(18,37,"left")):
        medallion(p,x,y,face,hotel=True)


@district("bw b2","driftveil","pavers","quay",yards=False)
def drawbridge(p):
    late=p.region=="b2"
    north=33 if late else 32
    sea_gaps(p)
    covered_market(p,north)
    p.lane(3,(0,21),(52,21),(52,16))
    p.lane(3,(21,21),(21,16),(28,15),(37,14),(37,11))
    p.lane(3,(21,21),(22,31),(22,48),(16,48),(16,58))
    p.lane(3,(86,47),(81,47),(80,45),(73,45),(71,48),(22,48))
    p.lane(2,(81,50),(72,50),(72,46),(80,46))
    p.lane(3,(22,30),(9,30),(9,37),(9,45),(14,45),(14,41))
    p.lane(2,(14,30),(14,north))
    p.lane(2,(14,43),(22,43))
    p.lane(2,(18,37),(22,37))
    p.lane(2,(14,47),(23,47))
    p.existing((0,0,95,63))
    if late:
        # PWT is reached on foot through the south gatehouse. The
        # open southern sea border remains a separate Surf crossing.
        # Four long green roofs used to be repeated front to back,
        # with two pairs sharing a false doorway. One deep trading floor
        # and a rear warehouse have distinct rooflines, a single entrance.
        retire(p,"3ad06136","3fccf184")
        fixture(p,building("rowan"),9,27,depth=2)
        fixture(p,building("westwing"),34,27,depth=2)
        shop(p,"brass",15,28,depth=3)
        shop(p,"glasshouse",29,44,depth=4)
        fixture(p,building("skyline"),36,44,depth=5)
        homes=[(15,28),(11,53),(29,44),(41,29),(28,28)]
        p.lane(3,(22,31),(41,31),(41,29))
        p.lane(3,(29,48),(29,44))
        p.lane(3,(28,31),(28,28))
        p.lane(3,(15,28),(15,31))
        p.lane(3,(16,59),(16,54),(11,54),(11,53))
        p.lane(2,(21,16),(19,14),(9,14),(9,10),(7,7))
        p.linking([(21,20),(7,8),(15,29),(28,29),(41,30),(29,45),(16,58),(11,54)])
        row(p,"planter_compact",(12,29),(32,29),(37,29))
        row(p,"lantern",(19,34),(19,40),(21,51),(14,57))
        medallion(p,16,59,"down")
        medallion(p,7,7,"up")
    else:
        homes=[(13,27),(27,28),(27,36),(34,36),(27,45),(35,45)]
        p.lane(3,(22,30),(27,30),(27,28))
        p.lane(3,(13,27),(13,30))
        p.lane(3,(22,38),(35,38),(35,36))
        p.lane(2,(27,38),(27,36))
        p.lane(2,(27,48),(27,45))
        p.lane(2,(35,48),(35,45))
        p.lane(3,(17,56),(17,63))
        row(p,"lantern",(19,34),(19,40),(21,51))
        p.linking([(22,30),(13,28),(27,29),(27,37),(34,37),(35,46),(27,46),(17,63)])
    for x,y in homes:
        if not late or (x,y) not in [(15,28),(29,44)]:p.doormat(x,y,"rose" if y==28 else "cocoa")
    from .hill_house import terrace
    terrace(p)
    p.linking([(0,21),(37,12),(52,17),(14,north-1),(9,37),(14,42),(19,37),(85,47)])
    medallion(p,86,47,"right")
    enter(p,homes+[(37,11),(52,16)],{(14,north):(0,1),(14,41):(0,-1),(10,37):(1,0),(18,37):(-1,0),(16,59):(0,1)})
    neighbors(p,{(81,45):("骑车的女孩","别在桥头急转弯！绕过岛中央的雕像再驶上帆巴吊桥。"),
        (84,51):("桥梁技师","这座桥把城里和东边的吊桥连在一起。当初桥墩可没少打。"),
        (11,46):("采购员","市场有四个入口。想去西边堆箱子的地方，得走西门。"),
        (8,31):("商人","沿西墙走有道侧门。那边堆着木箱，藏着好东西呢。"),
        (12,58):("参赛者","穿过南边的拱门就到世界锦标赛会场了。"),
        (26,52):("码头工","南边是冷冻仓库，别跟丢了，在这条长街的西头往南拐。")})


def gate_marks(p,entries):
    for x,y,face in entries:medallion(p,x,y,face)


@district("bw","bw_zone_105",yards=False)
@district("b2","b2_zone_105",yards=False)
def exchange(p):
    p.data["name"]="帆巴市场"
    p.existing((0,0,31,31))
    p.lane(5,(9,0),(9,18))
    p.lane(3,(6,9),(18,9))
    p.lane(3,(0,9),(2,9))
    p.lane(2,(2,9),(2,15))
    p.lane(2,(13,9),(13,10))
    p.linking([(8,1),(7,5),(7,9),(17,8),(13,10),(8,17)])
    p.linking([(1,8),(2,15)])
    # Stalls bookend a cross-shaped aisle. The western service alley
    # has a separate entrance and contains the existing field pickup.
    counters=p.data["physics"].setdefault("counter",[[0]*p.w for _ in range(p.h)])
    for x,y in ((6,5),(14,11),(13,11),(14,7),(15,7)):
        if not p.fixed[y,x]:raise ValueError((p.id,"counter in aisle",x,y))
        counters[y][x]=1
    from .mercantile import market
    market(p)
    neighbors(p,{
        (5,5):("花摊摊主","这里的花天还没亮就送来了。西边货区堆着很多木箱，得走外面的侧门。"),
        (15,6):("果农","要是看见果子熟透了，我就趁早送到市场来。"),
        (14,6):("果农","穿过帆巴吊桥送过来的新鲜水果，今天刚到。"),
        (6,12):("挑花的客人","我想带一束花去看望朋友，就住在山坡上的小屋里。"),
        (15,9):("客人","从东门出去就是市中心，沿着大道向北就能上山。"),
        (10,14):("采购员","大件的货走西门，买东西的客人通常从南边进来。"),
        (14,12):("摊主","我这边的货都摆在前面的柜台上。"),
        (7,3):("老人","走北门去宝可梦中心最近。")})


@district("b2","b2_zone_106",yards=False)
def tournament_hall(p):
    p.data["name"]="帆巴市 · 锦标赛通道"
    p.lane(5,(5,1),(5,14))
    p.existing((0,0,31,31))
    p.linking([(3,2),(7,13),(4,8)])
    def surround(pic):
        # The old display extended far past both exterior walls into
        # enlarged, unrelated tile scraps. Clip to the two end arches.
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width-1,pic.height-1),fill="#1d2331")
        key,x,y=p.art["scene"]
        hall=sprite(key)
        pic.alpha_composite(hall.crop((16,16,160,225)),(16,16))
        ink="#37405a"
        for left in (3,154):
            d.rectangle((left,6,left+18,231),fill="#97a5b7",outline=ink)
            d.rectangle((left+2,7,left+14,229),fill="#69849e")
            for height in [14,66,119,172,222]:
                d.rectangle((left+1,height,left+16,height+7),fill="#aaaeb3",outline=ink)
                d.line((left+2,height+2,left+14,height+2),fill="#ece5c9",width=2)
        for top in (5,224):
            for left,right in [(4,46),(129,172)]:
                d.rectangle((left,top,right,top+15),fill="#748398",outline=ink)
                d.line((left+1,top+2,right-1,top+2),fill="#f8dd99",width=2)
                for u in range(left+4,right-4,6):
                    d.rectangle((u,top+7,u+2,top+11),fill=ink)
        pic.alpha_composite(hall.crop((40,0,136,25)),(40,0))
        from .hallmarks import rondel
        from .habitation import PALETTES
        rondel(d,88,117,244,PALETTES[2],17)
        for v,s in ((57,-1),(178,1)):
            for h in [0,10]:
                a=v+s*h
                d.line((81,a,88,a+4*s,95,a),fill="#add7df",width=2)
        for a in (71,105):
            for b in (76,94,141,160):d.line((a,b,a,b+6),fill="#89a6cd",width=2)
        for y in range(225,268):
            inset=max(0,(y-236)//2)
            pic.alpha_composite(hall.crop((40+inset,y,136-inset,y+1)),(40+inset,y))
    p.depth.append(surround)
    gate_marks(p,[(5,1,"up"),(5,14,"down")])
    neighbors(p,{(1,9):("引导员","前往锦标赛会场请走南门。返回帆巴市请走北门。"),
        (8,11):("观众","以前这里通往冷冻仓库。现在能看到各地训练家的对战了。")})
