"""Mountain approach and the eight inspection posts."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .pastures import grove,patch,reeds,spillway,rocky_slope
from .districts import district,notice,fixture,rail,local,guests,retire,reopen,support
from .riverways import mark
from .highlands import boardwalk
from .promenades import stairs
from .native import coords
from .habitation import each,exhibit
from .tiles import surface,speckle,sprite
from .colonnade import arch,pennant,pillar,cornice,IVORY,SAND,GOLD,LIGHT,METAL,INK,DEEP
from .east_unova import neighbors
from .plan import cells

SEALS=[
    ("三元","三曜市","再向前会看到小溪，过了木桥就能看见下一位检查员。","#8bb648"),
    ("基础","七宝市","下一关的篱笆像迷宫。留意长草两边的缺口。","#cea579"),
    ("甲虫","飞云市","过了这扇门，沿甲虫石像背上的台阶往北走。","#73bc72"),
    ("伏特","雷文市","下一关有两列发电机。从中间的通道过去吧。","#e0ac45"),
    ("震动","帆巴市","前方的两座门都通往矿轨。沿着铁轨，穿过峡谷。","#c57b4d"),
    ("喷射","吹寄市","山口风大，沿中间的栈桥前进，别走到桥外。","#5cb4c9"),
    ("冰柱","雪花市","过了栈道就到雪地了，小心冰柱之间的窄路。","#79bfee"),
    ("传说","双龙市","最后一枚徽章也核对好了。穿过龙纹山门就是冠军之路。","#947ac9"),
]


def plaque(d,u,v,hue):
    d.polygon([(u-1,v-6),(u+5,v-2),(u+4,v+3),(u,v+6),(u-5,v+2),(u-5,v-2)],
              fill=INK)
    d.polygon([(u,v-4),(u+3,v-2),(u+3,v+2),(u,v+4),(u-3,v+1),(u-3,v-2)],fill=hue)
    d.line((u-2,v-1,u,v-3,u+2,v-2),fill=IVORY)


def hall(pic):
    d=ImageDraw.Draw(pic)
    u=82*16+8
    v=11*16
    for tag in (-1,1):
        a=u+tag*37
        d.rectangle((a-20,v-59,a+20,v),fill=SAND,outline=INK,width=2)
        for j in range(6):d.line((a-18,v-57+j*9,a+18,v-57+j*9),fill="#bd8e65")
        cornice(d,a-21,a+21,v-10)
        for i in (-15,15):pillar(d,a+i,v-55,51)
        d.polygon([(a-24,v-56),(a-15,v-70),(a+14,v-70),(a+23,v-56)],fill="#58758d",outline=INK)
        cornice(d,a-22,a+21,v-58)
        d.line((a-16,v-68,a+15,v-68),fill="#9bc3bf")
        pennant(d,a,v-50,31,"league")
    d.rectangle((u-26,v-68,u+26,v-1),fill="#a87955",outline=INK,width=2)
    d.polygon([(u-33,v-66),(u,v-91),(u+33,v-66)],fill="#54698b",outline=INK,width=2)
    d.line((u-28,v-67,u,v-87,u+28,v-67),fill=LIGHT,width=2)
    cornice(d,u-33,u+33,v-68)
    arch(d,u,v+3,34,47,entry=True)
    for a in (u-22,u+22):pillar(d,a,v-46,44)
    cornice(d,u-29,u+29,v-48)
    d.rectangle((u-51,v-61,u+51,v-48),fill=DEEP,outline=INK)
    for i,(_,_,_,c) in enumerate(SEALS):plaque(d,u-42+i*12,v-55,c)
    plaque(d,u,v-75,GOLD)


@district("bw","10")
def last_climb(p):
    p.data["name"]="１０号道路"
    # Approach from the southwest. Walk through the lower meadow for
    # the main bridge, or follow the uphill path to the long grass.
    court=patch(p,(14,31,14,31),(12,26,17,30),(12,18,23,26),(15,16,25,18),
        (23,15,26,23),(22,22,38,24),(26,20,31,24),(31,21,38,24),
        (35,19,52,25),(38,19,41,19),(51,21,64,23),(20,20,26,23),
        (33,23,39,25),(42,18,52,22),(44,24,48,26),(30,22,34,23))
    upland=patch(p,(21,3,48,5),(26,2,34,6),(28,4,32,7),(29,7,31,13),
        (25,13,33,15),(31,13,42,16),(38,16,41,17),(39,13,44,14),
        (36,4,53,6),(42,3,50,6),(50,6,53,9),(51,8,54,12),
        (52,10,61,12),(60,10,64,21),(59,9,63,11),(62,17,66,21))
    east=patch(p,(63,20,80,22),(66,21,70,25),(66,24,77,26),(71,22,77,22),
        (69,19,79,21),(74,13,77,20),(74,12,75,14),(76,16,89,21),
        (79,11,85,16),(76,14,87,16),(79,19,85,23),(87,14,92,19),
        (88,12,91,18),(89,10,93,15),(65,18,69,20))
    water=patch(p,(20,9,28,12),(22,8,28,9),(32,8,48,12),(47,9,49,13),
         (46,12,51,15),(49,14,58,16),(53,14,59,20),(53,24,59,26),
         (55,26,57,29),(53,29,59,30),(40,7,44,8),(34,7,36,8))
    mark(water,False,(28,7,28,7),(60,10,65,20),(48,8,49,8))
    green=[(13,18,16,20),(15,19,22,21),(19,17,21,20),(21,20,22,22),
           (67,24,75,25),(68,25,70,26),(64,18,66,20),(87,16,89,19),(88,14,89,17),
           (90,11,92,12),(74,13,75,14),(46,25,47,26)]
    dark=[(30,3,35,4),(34,4,37,6),(38,3,49,5),(39,5,46,6),(47,5,52,6),
          (51,6,52,10),(52,7,53,9),(54,10,58,12),(59,9,61,11),(61,12,63,14),
          (62,14,64,18),(60,16,62,19)]
    paved=[(79,7,85,10),(54,27,54,28),(58,27,58,28)]
    grove(p,court|upland|east,water,grass=green,deep=dark,hardscape=paved)
    boardwalk(p,[(29,31,8,12,True),(53,59,21,23,False)],deck=(28,7,33,18))
    rocky_slope(p,(54,27,54,28),(58,27,58,28))
    spillway(p,55,27,57,28)
    p.depth.append(hall)
    p.arrow(14,31,"down")
    p.lane(3,(14,31),(14,25),(16,24),(23,24),(29,22),(40,22),(52,22),(66,22),(74,21),
           (78,20),(82,20),(82,11))
    p.lane(2,(21,24),(21,21),(24,21),(24,16),(17,16))
    p.lane(2,(23,21),(29,21),(30,22))
    p.lane(2,(45,22),(45,21),(51,21),(51,23))
    p.lane(2,(62,22),(62,11),(52,11),(52,5),(45,5),(43,4),(27,4),(22,4))
    p.lane(3,(30,4),(30,14),(40,14),(40,17))
    p.lane(2,(30,14),(27,14))
    p.lane(2,(67,22),(67,25),(76,25))
    p.lane(2,(74,21),(75,18),(75,13))
    p.lane(2,(82,18),(86,17),(90,16),(90,13))
    p.square("promenade",(79,11,85,14))
    p.doormat(82,11,"slate")
    p.square("plank",(30,8,30,12),(53,22,59,22))
    p.lane(1,(49,23),(49,24),(52,24),(52,23))
    p.rural=True
    p.lane(2,(50,21),(50,18))
    p.square("plank",(51,18,52,19))
    p.lane(1,(30,5),(32,5),(34,6))
    p.lane(2,(22,21),(21,18))
    p.lane(1,(14,24),(14,18))
    p.lane(1,(38,15),(38,17))
    p.lane(1,(42,5),(41,4),(38,4),(38,3))
    p.data["unova_staging"]={"u1_last_rival":{"story":[51,22],"guest1":[51,23]}}
    for w in p.warps:
        if w["to"]["map"]=="unova_bw_zone_356":
            w["to"].update(unova_requires=["u1_last_rival"],unova_denied="去徽章检查关之前，先回木桥西头和黑连道别吧。")
    rail(p,"fence",(12,27,12,29),(16,30,17,30),(15,26,17,26),(24,26,29,26),
         (32,16,35,16),(34,20,37,20),(47,18,48,18),(64,24,65,24),(23,3,26,3),
         (77,14,78,14),(85,15,86,15),(90,19,92,19),(91,10,93,10))
    # Timber stairs skip a tight corner. Reeds gather in shallow slack
    # water, never on the step or on a plank extending over the river.
    stairs(p,24,25,17,19)
    reeds(p,(25,13),(27,13),(34,13),(43,13),(44,13),(52,20),(60,15),(59,12),(52,25))
    p.bed("iris",(12,25,12,26),(16,28,17,29),(17,22,18,22),(25,20,27,21),
          (32,24,34,25),(35,19,36,19),(43,18,45,19),(50,25,51,25),
          (63,18,64,19),(71,19,72,20),(76,16,77,17),(84,11,85,13),
          (85,19,87,20),(92,13,93,15))
    p.bed("mix",(16,16,19,16),(22,16,23,17),(23,5,26,5),(26,13,28,13),
          (41,13,43,15),(30,6,32,7),(38,25,41,25),(51,19,52,20),
          (68,18,70,19),(78,17,79,19),(80,22,82,23),(89,12,90,13))
    fixture(p,"bench",45,18,width=2)
    fixture(p,"lantern",79,13)
    fixture(p,"lantern",85,13)
    fixture(p,"bench",91,14,width=2)
    notice(p,16,27,"１０号道路　向东穿过两片草地，沿着桥走到尽头，徽章检查关就在北面。")
    notice(p,60,20,"林间小径　沿东岸北上，过了上游的小桥，往南能跳回下游。")
    notice(p,80,15,"徽章检查关　请准备好八枚徽章。往南回到木桥，向西能去双龙市。")
    neighbors(p,{(26,14):("巡山员","从这个岔口向东走，越过土坡就能回到木桥西岸。")})
    guests(p,"u1_badge_8","u1_master_ball",[(48,24,33,"up","旅行者","你出城前见过红豆杉博士了吗？她好像还在双龙市等你。")])
    p.linking([(14,30),(14,19),(17,16),(14,24),(24,21),(29,22),(41,22),(45,21),(51,18),
               (52,22),(56,22),(64,22),(76,25),(75,13),(82,12),(90,16),(62,11),(52,6),
               (41,4),(38,3),(22,4),(30,10),(27,14),(40,17),(38,17)])
    p.sail((52,19),(56,19),(56,22),(56,25),(55,19),(48,13),(41,9),(30,10),(24,10))


def gates(p,index):
    """A single, readable checkpoint spans the exact transfer column.
    The fifth post also has a wider east arch, both exits check the seal."""
    ups=sorted([tuple(w["at"]) for w in p.warps if w["at"][1]<8])
    downs=sorted([tuple(w["at"]) for w in p.warps if w["at"][1]>18])
    numbers=[a for a,b in ups]
    label="山巅" if index==9 else SEALS[index-1][0]+"徽章"
    tone="#e9c265" if index==9 else SEALS[index-1][3]
    p.data["name"]="徽章检查关·"+label if index<9 else "徽章检查关·龙纹山门"
    if index<9:
        token="u1_badge_"+str(index)
        name,city,speech,color=SEALS[index-1]
        for npc in p.npcs:
            if tuple(npc["at"])==(19,8):
                npc.update(name=label+"检查员",facing="left",seal=token,
                    sealed="缺少"+label+"。请先去"+city+"挑战道馆。",
                    lines=["让我看看……是"+city+"的"+label+"。请通过！",speech])
            else:
                npc.update(name="检修员",facing="down",lines=["脚下这条光带和身后那几排发电机是连着的。亮着灯就能通行。"])
        for w in p.warps:
            if tuple(w["at"]) in ups:
                w["to"].update(unova_requires=[token],unova_denied="还没有"+label+"。请先去"+city+"挑战道馆。")
    for x,y in downs:p.arrow(x,y,"down")
    # Animate just the last step into a court, never a crossing
    # across the entire room. Both directions end off the trigger.
    for w in p.warps:
        north=tuple(w["at"]) in ups
        dest=w["to"]
        x,y=dest["at"]
        dest.update(arrival_from=[x,y+1 if north else y-1],facing="up" if north else "down")
    def frontage(pic):
        d=ImageDraw.Draw(pic)
        a=(6 if index<9 else 7)*16
        r=25*16-1
        v=ups[0][1]*16+(15 if index==9 else 11)
        d.rectangle((a,v-56,r,v+2),fill="#b79066",outline=INK,width=2)
        d.rectangle((a+3,v-49,r-3,v-12),fill=SAND,outline=METAL)
        for z in range(4):
            y=v-48+9*z
            d.line((a+4,y,r-4,y),fill="#b58c62")
            for x in range(a+9+z%2*10,r-5,20):d.line((x,y+1,x,y+8),fill="#c5a170")
        for x in (a+6,r-7):pillar(d,x,v-48,47)
        cornice(d,a-2,r+2,v-55)
        cornice(d,a-2,r+2,v-11)
        for x in range(a+13,r-5,18):
            d.rectangle((x,v-63,x+10,v-55),fill=SAND,outline=INK)
            d.line((x+1,v-61,x+9,v-61),fill=IVORY)
        # Tall pylons frame single doors. The eastern portico on the
        # transport hall has a two-cell opening.
        centers=[(numbers[0]*16+8,28)]
        if index==5:centers.append((17*16,38))
        for u,w in centers:
            if index==9:u=15*16+8
            d.rectangle((u-w//2-9,v-56,u+w//2+8,v-2),fill=METAL,outline=INK)
            arch(d,u,v+2,w,42,entry=True)
            for dx in (-1,1):pillar(d,u+dx*(w//2+4),v-43,42,slim=True)
            cornice(d,u-w//2-10,u+w//2+9,v-46)
            d.polygon([(u-w//2-10,v-45),(u,v-63),(u+w//2+9,v-45)],fill=DEEP,outline=INK)
            plaque(d,u,v-51,tone)
        # Eight sockets from west to east. Colour marks the counter
        # being approached, independent of the player's save state.
        u=21*16+7
        d.rounded_rectangle((u-30,v-43,u+30,v-18),3,fill=DEEP,outline=INK,width=2)
        for k in range(8):
            x=u-21+14*(k%4);y=v-36+12*(k//4)
            plaque(d,x,y,SEALS[k][3] if k<index else "#675970")
            if k==index-1:d.line((x-4,y+5,x+4,y+5),fill=IVORY,width=2)
        for i in (8,10):
            u=i*16+8
            pennant(d,u,v-43,35,"league" if index%2 else "marshal")
        for x,y in downs:
            u=x*16+8;v=y*16+7
            for shift in (-3,2):
                d.line((u-5,v+shift-2,u,v+shift+2,u+5,v+shift-2),fill=IVORY,width=2)
            for i in (-1,1):
                if (x+i,y) in p.ports:continue
                pillar(d,u+i*16,v-13,22,slim=True)
    p.depth.append(frontage)


def inspection(p,index,base,road,land,water=None):
    from .riverways import survey
    if water is None:water=patch(p)
    green=np.asarray(p.data["physics"].get("grass",patch(p)),bool)&land if index==3 else patch(p)
    if index<9:mark(land,True,(10,8,20,9))
    for x,y in p.ports:
        land[y,x]=True
        land[y+(1 if y<8 else -1),x]=True
    water[land]=False
    survey(p,~(land|water),water,green,patch(p))
    if index!=3:
        for key in ("grass","dark_grass","phenomena"):p.data["physics"].pop(key,None)
        if not water.any():p.data["physics"].pop("water",None)
        p.step=p.encounters=patch(p)
    p.art["camera_bounds"]=[3*16,0,28*16,(30 if index==1 else 26)*16]
    p.base=base;p.path=road
    p.land.fill(base)
    p.land[p.fixed]="snowbank" if index==8 else "chalk"
    p.land[p.wet]="pool"
    if index<9:
        p.square("promenade",(9,8,21,9))
        p.lane(1,(13,7),(13,9),k="promenade")
    p.data["street_plan"]=1


def retaining_wall(p,n):
    # The mountain outside a court recedes in two uninterrupted tiers.
    # Avoid isolated caps or spuriously walkable shadows at dead ends.
    from .sanctuary import grove_edge
    inside=p.fixed&np.isin(p.land,["chalk","snowbank"])
    dist=ndimage.distance_transform_cdt(inside,metric="chessboard")
    outside=dist>=3
    p.land[outside]="fern"
    grove_edge(p,outside)
    if n<9:p.square("promenade",(9,8,21,9))
    for x,y in p.ports:
        if y>16:
            p.square("promenade",(x,y,x,y))
            continue
        p.square("promenade",(x,y,x,y+1))
    def footings(pic):
        d=ImageDraw.Draw(pic)
        for a,b in sorted(coords(inside&(dist==1))):
            u=a*16;v=b*16
            contour="#70574f" if n!=8 else "#6c7793"
            edge="#fecc83" if n!=8 else "#e0f6ff"
            # A narrow stone coping joins the two sides of the ravine.
            if b+1<p.h and (p.dry[b+1,a] or p.wet[b+1,a]):
                d.line((u,v+14,u+15,v+14),fill=contour,width=2)
            if a+1<p.w and (p.dry[b,a+1] or p.wet[b,a+1]):
                d.line((u+15,v,u+15,v+15),fill=contour)
                d.line((u+13,v,u+13,v+15),fill=edge)
            if a and (p.dry[b,a-1] or p.wet[b,a-1]):
                d.line((u,v,u,v+15),fill=contour)
                d.line((u+2,v,u+2,v+15),fill=edge)
    if n in (1,2,3):p.depth.append(footings)
    if n==8:
        def trees(pic):
            from .boulevard import color_codes
            rgb=color_codes(pic)
            pix=np.array(pic)
            for k,v in [("398b31","bdd6e0"),("90d673","e0eff0"),("58ab70","aec9d8"),
                ("28734c","6b9eb4"),("244c36","32556e"),("83c562","d9e9e4"),
                ("395200","365766"),("b4ff83","feffff")]:
                pix[rgb==int(k,16),:3]=list(bytes.fromhex(v))
            pic.paste(Image.fromarray(pix))
        p.depth.append(trees)


def forecourt(p,index):
    land=patch(p,(8,8,22,18),(10,17,20,20),(12,20,18,22),(13,23,15,24))
    inspection(p,index,"lawn","promenade",land)
    p.lane(3,(14,24),(14,19),(15,17),(15,11),(13,9))
    for x in (10,20):
        p.lane(2,(x,10),(x,16),(14 if x<14 else 16,18))
        p.bed("iris",(x-2,10,x-1,11),(x+2,13,x+2,15))
    p.square("promenade",(10,16,20,18),(13,9,18,11))
    stairs(p,13,15,22,24)
    rail(p,"fence",(12,21,12,22),(16,21,18,21))
    p.bed("rose",(9,16,9,17),(21,16,21,17),(10,19,12,20),(17,19,20,20))
    for x in (12,18):
        fixture(p,"lantern",x,12)
        fixture(p,"lantern",x,15)
    notice(p,12,19,"徽章检查关　过一座山门，核对一枚徽章。沿北边的八道山门前往冠军之路。")
    def ribbons(pic):
        d=ImageDraw.Draw(pic)
        for i,(x,color) in enumerate([(10,"#6eac63"),(15,"#d66b4e"),(20,"#549cc9")]):
            u=x*16+8 if i==1 else x*16+16
            d.line((u,11*16,u,17*16),fill=METAL,width=5)
            d.line((u,11*16,u,17*16),fill=color,width=3)
            for v in (11,14,17):plaque(d,u,v*16,color)
    p.depth.append(ribbons)
    p.linking([(14,24),(15,15),(10,15),(13,8),(20,15),(15,17)])


def headwaters(p,index):
    land=patch(p,(8,8,22,12),(8,17,21,18),(11,19,19,20),(14,13,16,16))
    inspection(p,index,"lawn","trail",land,patch(p,(8,13,22,16),(22,14,23,15)))
    boardwalk(p,[(14,16,13,16,True)],deck=(13,12,5,6))
    p.lane(3,(13,20),(15,18),(15,10),(13,9))
    p.lane(1,(15,11),(10,11),(10,12))
    p.lane(2,(15,18),(20,18))
    p.square("plank",(15,13,15,16))
    p.lane(1,(10,12),(10,10),(12,10),(13,9))
    reeds(p,(9,12),(13,12),(19,12),(20,12),(10,17),(11,17))
    p.bed("mix",(8,10,9,11),(18,10,20,11),(12,17,13,18),(18,17,20,17))
    fixture(p,"lantern",12,11)
    fixture(p,"lantern",17,11)
    p.linking([(13,20),(20,18),(15,15),(10,12),(13,8)])
    p.sail((10,12),(10,14),(15,14),(21,14))


def garden(p,index):
    p.reserved.discard((15,14))
    p.guests.discard((15,14))
    p.data["unova_anchors"]["story"]=[16,14]
    p.reserved.add((16,14))
    p.guests.add((16,14))
    p.reserved.discard((17,14))
    p.guests.discard((17,14))
    p.data["unova_anchors"]["guest2"]=[18,14]
    p.guests.add((18,14))
    p.reserved.add((18,14))
    inspection(p,index,"lawn","trail",p.dry.copy())
    field=patch(p,(8,10,22,19))
    p.land[p.fixed&field]="lawn"
    for x,y in sorted(coords(p.fixed&field)):
        p.hedge("hedge",(x,y,x,y))
    p.lane(1,(13,20),(13,19),(10,19),(10,17),(12,17),(12,16),(10,16),
           (10,12),(11,12),(11,9),(13,9))
    p.lane(1,(10,17),(9,17),(9,19),(11,19))
    p.lane(1,(10,15),(9,15),(9,12),(14,12),(15,12),(15,9))
    p.lane(1,(15,20),(15,17),(16,17),(16,12))
    p.lane(1,(12,16),(12,14),(15,14),(15,15))
    p.lane(1,(15,19),(18,19),(18,18),(22,18),(22,12),(20,12),(20,11),(17,11),(17,9))
    p.lane(1,(13,20),(17,20))
    p.bed("rose",(19,14,21,15),(13,15,14,15),(11,18,12,18))
    p.linking([(13,20),(10,18),(10,12),(13,8),(15,17),(18,19),(22,12)])


def retain_fixture(p,box):
    # The original, supplied relief stays in one piece. Its central
    # walking strip is on exactly the same pixels as its old collision.
    l,t,r,b=box
    def relief(pic):
        path,u,v=p.art["scene"]
        original=sprite(path).convert("RGBA")
        a=l*16;c=t*16
        right=(r+1)*16;bottom=(b+1)*16
        dy=0
        if p.id.endswith("359"):
            c=9*16
            bottom=21*16
            dy=10
        tile=original.crop((a-u,c-v+dy,right-u,bottom-v+dy))
        d=ImageDraw.Draw(tile)
        if dy:
            # This plate contains a complete, 12-tile relief. Maintain
            # a one-tile causeway the length of its brass spine.
            for y in range(1,tile.height,6):
                d.rectangle((241-a,y,254-a,y+5),fill="#c7ae75",outline="#796147")
                d.line((242-a,y+1,252-a,y+1),fill="#f9edbb")
        pic.alpha_composite(tile,(a,c))
        d=ImageDraw.Draw(pic)
        for x in (a+2,right-3):
            d.line((x,c,x,bottom-1),fill="#765344",width=5)
            d.line((x-1,c,x-1,bottom-1),fill="#d8a36a",width=2)
            for y in range(c+6,bottom-2,19):d.rectangle((x-3,y-2,x+3,y+2),fill=SAND,outline=METAL)
    p.depth.append(relief)


def scarab(p,index):
    land=patch(p,(10,8,20,9),(15,10,15,20),(13,20,17,20))
    inspection(p,index,"promenade","promenade",land)
    p.lane(1,(15,20),(15,9))
    p.square("promenade",(13,19,17,20))
    p.box("wall",(7,10,23,19))
    retain_fixture(p,(7,10,23,19))
    p.linking([(15,20),(15,13),(13,8),(18,9)])


def turbines(p,index):
    land=patch(p,(9,8,21,9),(14,10,16,19),(13,20,17,20))
    inspection(p,index,"slate","slate",land)
    p.lane(3,(15,19),(15,9))
    p.square("promenade",(13,20,17,20))
    p.box("wall",(7,10,23,19))
    retain_fixture(p,(7,10,23,19))
    p.linking([(13,20),(15,10),(13,8),(16,8),(17,8),(17,20)])


def fault(p,index):
    land=patch(p,(10,8,20,10),(13,11,17,12),(14,12,16,20),(13,18,17,20))
    inspection(p,index,"dirt","dirt",land)
    p.square("dirt",(13,10,17,20))
    p.lane(2,(15,13),(15,8))
    def rails(pic):
        d=ImageDraw.Draw(pic)
        u=15*16+8
        # Mine ties are recessed and walkable. Gold-coloured spikes
        # follow the track onto the landing on both sides of the gorge.
        for v in range(11*16,20*16,9):
            d.rectangle((u-20,v,u+20,v+6),fill="#99684c",outline="#6a4946")
            d.line((u-18,v+1,u+17,v+1),fill="#d09766")
            d.line((u-6,v+3,u+10,v+3),fill="#7c513e")
        for i in (-12,12):
            d.rectangle((u+i-2,11*16,u+i+2,20*16+5),fill="#747186",outline=INK)
            d.line((u+i-1,11*16,u+i-1,20*16+4),fill="#e0d8c7")
            for v in range(11*16,20*16,9):d.line((u+i+3,v+3,u+i+4,v+3),fill=GOLD)
        for v in (10,19):
            for x in (12,18):
                j=v*16+8
                d.ellipse((x*16+4,j-12,x*16+12,j+2),fill=GOLD,outline=INK)
                d.rectangle((x*16+5,j-9,x*16+11,j-2),fill=IVORY)
    p.box("chalk",(7,10,23,19))
    retain_fixture(p,(7,10,23,19))
    p.depth.append(rails)
    p.linking([(13,20),(16,20),(15,11),(13,8),(18,8)])


def relocate_anchors(p,spots):
    anchor=p.data["unova_anchors"]
    for old in anchor.values():
        p.guests.discard(tuple(old))
        p.reserved.discard(tuple(old))
    for key,loc in zip(("story","guest1","guest2","side1","side2","side3"),spots):
        anchor[key]=list(loc)
        p.guests.add(loc)
        p.reserved.add(loc)


def sky_pass(p,index):
    # The previous projection let you walk off the invisible sides of
    # the wind lift. Keep its three-tile catwalk and both waiting decks.
    relocate_anchors(p,[(15,14),(14,14),(16,14),(14,16),(16,16),(15,17)])
    land=patch(p,(9,8,21,10),(14,11,16,19),(11,19,19,20))
    inspection(p,index,"promenade","slate",land)
    p.lane(3,(15,20),(15,9))
    p.lane(2,(14,20),(16,20))
    p.box("wall",(8,11,22,18))
    def sky(pic):
        d=ImageDraw.Draw(pic)
        left=0;right=pic.width-1
        for j in range(8*16):
            v=11*16+j
            d.line((left,v,right,v),fill=("#407596","#5288a8","#63a0bb","#78adc1","#91bdc9")[j//26])
        for j in (11*16,19*16-4):cornice(d,left,right,j)
        for i in range(29):
            ux=left+15+speckle(i,10)%(right-left-30)
            v=11*16+14+speckle(i,17)%100
            for n in range(4):
                f=min(ux-5+n*7,right-9)
                h=4+speckle(i,n,74)%7
                d.ellipse((f-9,v-h,f+6,v+h//2),fill="#b0d5db")
            d.line((ux-14,v+2,min(right,ux+16),v+2),fill="#e7f6f5",width=2)
        # Rails are outside the walking grid. A recessed mesh floor
        # and diagonal struts indicate a safe path over the open sky.
        u=14*16
        for s in (u-5,u+52):
            d.rectangle((s-4,174,s+4,306),fill="#626282",outline=INK)
            d.line((s-2,175,s-2,304),fill="#bef1f4",width=2)
            for v in range(176,306,16):
                d.rectangle((s-5,v-4,s+5,v+3),fill=SAND,outline=INK)
                d.line((s-3,v-2,s+3,v-2),fill=IVORY)
        for j in range(16):
            v=176+8*j
            d.rectangle((u,v,u+47,v+7),fill="#5c6580",outline="#484460")
            d.line((u+1,v+1,u+46,v+1),fill="#b6d4dc")
            for z in range(4,47,5):d.line((u+z,v+3,u+z-2,v+5),fill="#99afbd",width=2)
        for i in (10,20):
            x=i*16+8
            pillar(d,x,17*16,35)
            pennant(d,x+6,16*16,30,"caitlin")
    p.depth.append(sky)
    p.linking([(14,20),(15,17),(15,10),(13,8),(17,8)])


def icicles(p,index):
    inspection(p,index,"snow","snowpath",p.dry.copy())
    p.lane(2,(13,20),(15,19),(15,17),(14,16),(14,14),(12,14),(12,9),(13,8))
    p.lane(2,(15,19),(17,17),(18,15),(19,13),(18,9),(13,9))
    p.lane(1,(13,15),(13,11),(15,11),(15,9))
    p.lane(1,(14,12),(16,12),(16,9))
    p.lane(1,(17,16),(17,14),(16,14))
    p.lane(1,(16,19),(16,15))
    p.lane(1,(18,17),(20,17),(20,15),(19,15))
    # Stamp a crystal on each actually solid cell. Keep the bright
    # ground and the shadows off the route between neighbouring peaks.
    spots=sorted(coords(p.fixed&patch(p,(9,11,21,17),(12,10,18,10),(12,18,18,18))))
    for x,y in spots:p.land[y,x]="snow"
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for x,y in spots:
            u=x*16+8;b=y*16+13
            h=14+speckle(x,y)%13
            d.ellipse((u-8,b-4,u+7,b+2),fill="#839dc5")
            d.polygon([(u-7,b-5),(u,b-h),(u+6,b-6),(u+3,b),(u-4,b)],fill="#5486b0",outline=INK)
            d.polygon([(u-6,b-5),(u,b-h+2),(u+2,b-4),(u-3,b-1)],fill="#80c2e8")
            d.line((u-4,b-6,u,b-h+3,u+2,b-8),fill="#f2fdff",width=2)
            d.line((u-3,b-2,u,b-5,u+4,b-4),fill="#b4f8ff")
    p.depth.append(paint)
    p.linking([(13,20),(15,19),(12,13),(13,8),(18,9),(18,15)])


def dragon_mouth(p,index):
    land=patch(p,(14,4,16,15),(13,16,16,18),(12,19,18,20))
    # Keep the two reliefs on the closed sides of the ravine.
    relocate_anchors(p,[(16,13),(14,13),(15,12),(14,15),(16,15),(15,15)])
    inspection(p,index,"dirt","dirt",land)
    p.lane(3,(14,20),(15,17),(15,5))
    p.lane(1,(15,6),(15,4))
    p.box("chalk",(7,7,23,18))
    retain_fixture(p,(7,7,23,18))
    stairs(p,14,16,4,6)
    def shoulders(pic):
        # Shallow rumble strips follow the two carved silhouettes.
        # Make the extent of the stone faces visible on the tan floor.
        d=ImageDraw.Draw(pic)
        for y in range(7,19):
            band=np.flatnonzero(p.dry[y])
            for x,sign in [(int(band[0])*16,1),((int(band[-1])+1)*16-1,-1)]:
                v=y*16
                d.line((x,v,x,v+15),fill="#93643e",width=2)
                for j in (2,9):
                    d.line((x+sign*2,v+j,x+sign*2,v+j+4),fill="#ffe2a1")
                d.line((x+sign*3,v+15,x-sign*3,v+15),fill=METAL)
        for y in (8,11,14,17):
            x=15*16+8 if y<17 else 14*16+16
            d.line((x-5,y*16+10,x,y*16+6,x+5,y*16+10),fill=IVORY,width=2)
    p.depth.append(shoulders)
    p.square("promenade",(12,19,18,20))
    notice(p,18,19,"龙纹山门　前面是冠军之路。过了门，先从正前方的洞口进入。")
    p.linking([(13,20),(15,15),(15,4)])


@each(list(range(356,365)),[])
def inspection_road(p):
    index=int(p.data["unova_zone_id"])-355
    builder=[forecourt,headwaters,garden,scarab,turbines,fault,sky_pass,icicles,dragon_mouth][index-1]
    builder(p,index)
    retaining_wall(p,index)
    gates(p,index)
