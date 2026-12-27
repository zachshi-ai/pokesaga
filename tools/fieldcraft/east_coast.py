"""The eastern Unova plateau, its two road levels and coastal approaches."""
import numpy as np
from PIL import Image,ImageDraw
from .districts import district,retire,shop,fixture,building,row,rail,local,notice,pads,plant
from .spokes import grove
from .avenues import enter
from .east_unova import neighbors
from .quays import medallion,distant
from .tiles import sprite,surface,speckle,rail as edge
from .boulevard import disc,drain,zebra,texture


@district("bw b2","lacunosa",yards=False)
def walled(p):
    retire(p,"24866127","45d20cc8","4122eae4","08f78139")
    shop(p,"clinic",20,24,mat="rose")
    shop(p,"forest",8,24)
    shop(p,"salon",17,9)
    shop(p,"mill",27,5,width=4)
    shop(p,"terrace",12,9,width=5)
    p.lane(3,(0,26),(29,26),(29,17),(31,17))
    p.lane(3,(8,24),(8,26))
    p.lane(3,(20,24),(20,26))
    p.lane(3,(14,26),(14,11),(7,11),(7,2),(25,2),(25,6),(27,6))
    p.lane(2,(12,9),(12,11),(17,11),(17,9))
    p.lane(2,(12,11),(25,11),(29,12),(29,17))
    p.lane(2,(6,11),(6,17),(25,17),(25,26))
    p.lane(2,(1,19),(1,17),(7,17))
    p.lane(2,(25,6),(29,6))
    p.existing((0,0,31,31))
    p.linking([(0,27),(8,25),(20,25),(14,20),(12,10),(17,10),(27,6),(6,17),(23,17),(25,25),(31,17)])
    p.linking([(27,6),(1,19)])
    enter(p,[(8,24),(12,9),(17,9),(27,5)])
    # A ramp and its central underpass overlap for two rows. Height 15
    # retains the level of entry, just like the existing Hoenn bridges.
    level=np.zeros((p.h,p.w),np.uint8)
    level[13:23,12:17]=2
    level[17:19,10:19]=4
    level[17:19,12:17]=15
    p.data["physics"]["elevation"]=level.tolist()
    # The arch projects two rows north of its walking cells. Give the
    # landings half that rise and carry it down the two approach ramps.
    lift=np.zeros_like(level)
    lift[17:19,1:27]=19
    lift[17:19,9:20]=[21,28,32,32,32,32,32,32,32,28,21]
    lift[15:17,1:8]=[[5],[10]]
    lift[19:21,1:6]=[[10],[5]]
    lift[19:25,25:27]=[[19],[19],[16],[11],[7],[3]]
    # This passage and its street share a bond pattern. The former copy
    # of the scene below the arch was still showing the old large cobbles.
    key=p.id+"-passage.png"
    vault=Image.fromarray(texture("quay",80,112,p.salt)).crop((0,14,80,112))
    walls=ImageDraw.Draw(vault)
    for x in (0,79):
        k=1 if x==0 else -1
        for j,color in enumerate(("#45485c","#646d81","#8995a0","#8694a0","#9ca2aa")):
            walls.line((x+k*j,0,x+k*j,97),fill=color)
        for j in range(2,98,8):
            walls.line((x,j,x+k*5,j),fill="#bbc0b9")
    p.room_layers={key:vault}
    p.art["overpass"]={"deck":[192,222,80,98],"floor":[0,0],
        "floor_texture":"res://assets/street_layers/"+key,"lower":2,"upper":4,"lift":lift.tolist()}
    # Face the west and east landings, keeping both lanes of stairs free.
    row(p,"planter_compact",(3,23),(2,29),(9,29),(26,29),(23,5))
    row(p,"lantern",(7,15),(21,15),(24,23))
    notice(p,11,21,"笼目镇  ·  石桥下的街道通往北侧民宅。要上桥，请走东侧石阶。")
    local(p,4,17,"巡夜人","日落后，我从高处巡到西墙，再沿小路回家。桥下面的街道也要看看。",44,"right")
    local(p,22,12,"住户","这座石墙一直护着镇子。沿墙上那条小路，能找到东北角的家。",20,"left")
    local(p,27,27,"散步的女孩","想去十三号道路，从这边向北，再往东走就到了。",21,"up")


def enclosing_wall(p,skip):
    """Low retaining wall, on the blocked side of each planted terrace.
    Follow the walkable silhouette. Never draw across a real entrance."""
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(p.hard):
            if (x,y) in skip or p.wet[y,x]:continue
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                n=x+dx,y+dy
                if not p.inside(n) or not p.dry[n[1],n[0]] or n in p.ports:continue
                a,b=16*x+8+dx*7,16*y+8+dy*7
                for k,color in enumerate(("#575568","#848299","#dbd7bd","#bab4a3","#6c6977")):
                    u,v=a-dx*k,b-dy*k
                    d.line((u-8*abs(dy),v-8*abs(dx),u+7*abs(dy),v+7*abs(dx)),fill=color)
                if (x+y)%2==0:
                    d.point((a-dx*2,b-dy*2),fill="#6f7177")
    p.depth.append(draw)


def ramparts(p):
    """Inaccessible roof rows enclose the outer ring between the two gates."""
    def draw(pic):
        # Back alleys are discontinuous at the central garden and the north gate.
        for x,y,w,h,color in [
            (-1,8,106,142,"teal"),(6,9,88,122,"grey"),(12,8,64,140,"red"),
            (26,8,100,131,"indigo"),(33,7,78,110,"grey"),(38,8,74,146,"teal"),
            (52,7,98,106,"indigo"),(59,9,98,143,"grey"),
            (-1,18,116,139,"indigo"),(6,17,86,125,"cream"),(58,17,113,118,"teal"),
            (51,17,97,134,"grey"),(56,26,140,126,"indigo"),(51,26,73,114,"red"),
            (-2,27,94,122,"grey"),(0,36,119,139,"teal"),(6,37,79,156,"grey"),
            (53,42,95,102,"grey"),(59,42,115,158,"teal"),
            (-1,59,87,102,"red"),(6,60,108,130,"grey"),(13,61,93,130,"indigo"),
            (21,62,90,113,"grey"),(27,63,101,139,"teal"),(34,63,83,117,"grey"),
            (46,64,119,148,"indigo"),(54,63,79,124,"cream"),(59,63,106,117,"grey")]:
            pic.alpha_composite(distant(w,h,color),(16*x,16*(y+1)-h))
    p.depth.append(draw)


@district("bw b2","opelucid","lawn","slate")
def twin_spires(p):
    from .districts import reopen,guests
    late=p.region=="b2"
    retire(p,"1825de1f","a674f3a8","2b8503b4","a6be59f0","30eb41e9","6d3b663c","08f78139")
    # The central house was a 13-tile cul-de-sac. Two public footways
    # now lead to the east promenade and the western gym approach.
    reopen(p,(23,34,31,36),(37,34,45,36),(32,32,36,35),
           (8,21,18,28),(18,23,20,25),(49,29,57,35))
    p.paving((0,0,63,63))
    p.box("pavers",(0,45,63,49),(13,36,18,44),(19,17,23,39),(22,17,49,19),
          (32,19,49,21),(45,6,49,46),(39,27,46,30),
          (31,32,37,44),(23,34,45,36),(17,50,41,52),(40,51,46,52),
          (8,21,17,28),(18,23,18,25),(49,29,57,35))
    p.box("pavers",(0,0,63,5),(0,7,13,17),(49,0,63,26),(26,8,44,16),
          (12,32,16,36),(31,26,37,31),(39,25,43,27),(39,41,43,44),(17,8,25,16),
          (0,54,63,63),(4,32,9,38),(50,37,63,42),(59,29,63,35))
    p.box("quay",(19,15,23,19),(32,31,36,33),(17,45,25,50),(39,44,43,45))
    shop(p,"river_club",31,16)
    shop(p,"loft_red",40,16)
    shop(p,"watchhouse",14,36)
    shop(p,"arc",41,26)
    shop(p,"clinic",41,44,mat="rose")
    shop(p,"terrace",34,31,depth=4,mat="cocoa")
    p.doormat(21,16)
    if not late:shop(p,"tollhouse",46,6)
    # Clear, unbroken road between the gates. The square gives walkers a
    # two-tile bypass even when the story party occupies the central rosette.
    p.lane(3,(0,47),(15,47),(21,47),(35,47),(47,47),(63,47))
    p.lane(3,(15,47),(15,38),(21,38),(21,18),(47,18),(47,47))
    p.lane(3,(34,47),(34,35),(34,31),k="quay")
    p.lane(3,(21,35),(47,35),k="quay")
    p.lane(3,(47,10 if late else 7),(47,18))
    p.lane(2,(21,16),(21,18))
    p.lane(2,(40,16),(40,18))
    p.lane(2,(31,16),(31,18))
    p.lane(2,(14,36),(14,38))
    p.lane(2,(41,26),(41,28),(47,28))
    p.lane(2,(41,44),(41,47))
    p.lane(2,(21,24),(14,24),(14,22),(10,22),(10,27),(14,27),(14,24),k="quay")
    p.lane(2,(47,33),(54,33),(54,30),(47,30),k="quay")
    p.lane(2,(20,47),(20,51),(35,51),(35,47),k="quay")
    p.square("quay",(17,45,25,49),(31,33,37,37),(19,17,23,19))
    # Paths and banks have a purpose. Separate an inhabited fountain
    # court, a tree-lined bus stop and paired sculptures by the gym.
    ramparts(p)
    rosebeds(p)
    street_trim(p)
    enclosing_wall(p,{(i,j-1) for i,j in p.ports})
    row(p,"statue",(18,17),(24,17),(31,31),(37,31))
    fixture(p,"fountain",12,25,width=3,depth=2)
    fixture(p,"canvas",52,32,width=2,depth=1)
    row(p,"bench",(9,24),(16,22),(52,35),(26,52),(30,52))
    row(p,"planter",(26,16),(35,16),(34,21),(37,21),(51,29),(56,29),
          (26,44),(31,44),(29,50),(40,50))
    row(p,"lantern",(4,44),(10,44),(19,44),(22,44),(37,44),(44,44),(50,44),(57,44),
          (5,50),(14,50),(37,51),(51,50),(59,50),(18,21),(24,26),(18,33),
          (24,32),(29,33),(39,33),(29,37),(39,37),(45,24),(50,23),(50,37),
          (28,16),(37,16),(44,14),(50,14),(45,7),(48,7))
    row(p,"planter_compact",(32,32),(36,32),(14,28),(55,35),(8,21))
    grove(p,(7,23),(7,26),(10,19),(14,19),(17,15),(26,13),(36,14),
          (44,12),(50,11),(51,20),(57,28),(59,31),(58,35),
          (11,33),(18,32),(25,23),(29,23),(26,40),(30,41),
          (45,32),(9,41),(12,42),(24,53),(39,54))
    plant(p,(0,38,10,43),(50,39,51,43),(0,50,12,52),(51,51,63,54),(16,0,24,4),
          (12,11,15,17),(23,28,24,32),(43,0,44,8))
    for key,x,y in [("rowan",27,31),("river_tower",61,34),
                    ("westwing",42,61)]:
        fixture(p,building(key),x,y,depth=3)
    rail(p,"iron",(30,26,30,32),(38,27,38,32),(24,37,28,37),(20,40,23,40),(20,41,20,43),(21,43,30,43))
    p.bed("iris",(16,23,16,27),(13,21,15,21),(32,20,41,21),(19,34,19,36))
    p.bed("rose",(56,30,57,34),(50,35,51,35),(20,50,24,50))
    disc(p,21,47,32,("#59465c","#8bb2b0","#ffdf8e","#456479"))
    disc(p,34,35,24,("#554756","#c19662","#f7df9f","#3d767e"))
    drain(p,(1,49),(11,49),(43,49),(52,45),(60,49),(23,30),(46,22),(49,39))
    zebra(p,(14,46,3,False),(46,46,3,False),(46,21,3,True))
    medallion(p,0,46,"left")
    medallion(p,63,46,"right")
    if late:
        p.art["siege_layer"]=["res://assets/street_layers/b2_opelucid-ice.png",0,0]
        p.data["unova_staging"]={"u2_freeze":{"story":[20,18],"guest1":[22,18]},
                                 "u2_shadow":{"story":[58,47],"guest1":[56,46]}}
        guests(p,"u2_splicers","u2_freeze",[
            (20,32,293,"down","等离子队队员","夏卡刚从家里赶到道馆。你也想过去？"),
            (46,40,293,"left","等离子队队员","你听到了吗？刚才那声巨响是从天空传来的。"),
            (40,46,293,"right","等离子队队员","维奥大人就在道馆前面。"),
            (42,46,294,"left","等离子队队员","别在这里挡路！")])
        guests(p,"u2_shadow","u2_ghetsis",[
            (19,23,20,"right","街坊","街上的冰还没化。修路的人已经把道馆前的路清出来了。"),
            (52,48,28,"up","旅行者","去涟漪镇的话，东门还走得通。")])
        rail(p,"iron",(45,8,49,8))
        fixture(p,building("factory"),48,6,depth=2)
        notice(p,46,10,"旧北关  ·  通往１０号道路的关口已经关闭。")
        local(p,53,32,"花商","这里的花都是从西边水池旁的老花圃分出来的。",21,"left")
        local(p,49,20,"邮递员","走到两座石像中间，北面就是道馆。夏卡家在南边的小巷里。",44,"left")
    else:
        p.data["unova_staging"]={"u1_master_ball":{"story":[23,18]}}
        guests(p,"u1_bridge_ghetsis","u1_dragons",[
            (25,47,180,"left","夏卡","艾莉丝，我们先回家吧。两条龙的传说，得从头讲起。"),
            (25,48,92,"up","艾莉丝","跟我来！从大路正中的花纹向东，再沿着石像之间的路往北走。"),
            (20,48,28,"up","行人","大家聚在这儿，刚才还在议论那场演说。"),
            (21,48,20,"up","街坊","和宝可梦一起生活的日子，我真舍不得。"),
            (22,48,22,"up","园丁","我每天都带伙伴来这片花园。"),
            (19,45,99,"down","等离子队队员","演说到此结束。"),
            (23,45,98,"down","等离子队队员","该集合了。")])
        p.lane(2,(46,6),(46,9))
        neighbors(p,{
            (46,37):("园丁","石像前的小巷通往夏卡家。沿着巷子一直向西走，就能到道馆那条街。"),
            (46,47):("行人","向北过三盏灯，转弯就能看到通往１０号道路的关口。"),
            (20,32):("送货员","老街的客人喜欢从东边来。现在我走小巷送东西，少绕半圈。"),
            (52,48):("游客","出了东关就是１１号道路，出了西关就是９号道路。"),
            (19,23):("居民","我每天都在喷泉边坐一会儿。往北走几步就能看见道馆。")})
    local(p,13,26,"园艺师","水从这里顺着石槽流向东边的花坛。树挡住了风，花期就长些。",22,"left")
    notice(p,30,33,"双龙市  ·  北面的石像之间是夏卡家，向西沿主街往北就是道馆。")
    notice(p,38,45,"双龙市  ·  北去夏卡家，向东到１１号道路，向西到９号道路。")
    enter(p,[(21,16),(34,31),(40,16),(14,36),(41,26),(31,16),(46,6)],{(0,46):(-1,0),(63,46):(1,0)})
    p.linking([(1,46),(14,37),(10,27),(21,18),(31,17),(40,18),(47,11) if late else (46,7),
               (41,27),(54,33),(34,32),(41,45),(62,46),(35,51),(21,47)])
    p.linking([(34,32),(26,35),(21,18),(47,18),(42,35),(34,32)])

def rosebeds(p):
    from .tiles import meadow_sprig
    def draw(pic):
        for x,y,w,h,tone in ((8,29,9,2,1),(11,20,6,1,1),(24,21,7,1,0),
                (20,42,10,1,0),(22,39,8,1,1),(3,44,9,1,0),(11,39,2,2,1),
                (51,36,7,1,0),(51,43,8,2,0),(32,53,6,1,1),
                (25,14,3,2,1),(34,22,5,1,1),(39,38,5,1,0),(49,53,4,1,0),
                (1,19,6,1,0),(49,7,3,1,0),(27,9,12,1,0)):
            for j in range(y,y+h):
                for i in range(x,x+w):
                    if (i,j) not in p.hard or (i,j) in p.support or (i,j) in p.fences:continue
                    v=speckle(i,j,11)
                    pic.alpha_composite(meadow_sprig(3527+4*tone+(v%4)),(16*i,16*j))
        for x,y,w in [(8,30,9),(13,18,5),(51,44,12),(19,53,8),(3,18,10),(50,9,12),
                      (39,28,4),(25,25,5),(11,37,2),(24,14,4),(35,11,2),(0,37,10)]:
            for i in range(x,x+w):
                if (i,y) not in p.hard or (i,y) in p.support:continue
                pic.alpha_composite(edge("hedge",10,speckle(i,y,4)%7),(i*16,y*16))
    p.depth.append(draw)


def street_trim(p):
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y in p.network:
            if p.road[y,x]!="slate" or (x,y) in p.ports:continue
            u,v=16*x,16*y
            for i,j in [(0,1),(0,-1),(-1,0),(1,0)]:
                q=(x+i,y+j)
                if not p.inside(q) or q in p.network or q in p.ports:continue
                for t,c in enumerate(("#494768","#ecdfb3","#978975")):
                    a=u+8+(7 if i==1 else 8)*i-t*i
                    b=v+8+(7 if j==1 else 8)*j-t*j
                    d.line((a-8*abs(j),b-8*abs(i),a+7*abs(j),b+7*abs(i)),fill=c)
    p.depth.append(draw)

def ice_fields(p):
    """Draw ice on the ground at the attack stage. Solid ice spires
    only occupy walled planters. The walking plane stays free of columns."""
    import random
    rng=random.Random(9754)
    im=Image.new("RGBA",(p.w*16,p.h*16))
    d=ImageDraw.Draw(im)
    def shard(u,v,r,h,lean):
        a,b=u+lean,v-h
        # Three distinct icy facets, bright shoulder and a shadow at the foot.
        d.polygon([(u-r,v-4),(a-r//2,b+7),(a,b),(a+r//2+1,b+11),
                   (u+r,v-1),(u,v+3)],fill="#78c7e0",outline="#4187ad")
        d.polygon([(u-r+2,v-3),(a-r//2+1,b+7),(a,b+1),(a+1,b+15),(u,v+1)],fill="#b6e8f2")
        d.polygon([(u,v+1),(a+1,b+12),(u+r-1,v-1)],fill="#519fc9")
        d.line((u-r+2,v-8,a-r//2+1,b+8,a,b+1,a+r//2,b+10),fill="#edffff",width=2)
        d.line((u,v+1,a,b+12),fill="#ecfcff")
        d.line((u-2,v-2,u+1,v-7,u+4,v-8),fill="#c3f8ff")
    # Glaze with thin veins. Cover neither the door mats nor the central
    # city rosettes. Group masses by the direction of the blast.
    for x,y,w,h in [(20,23,6,4),(17,32,5,3),(32,39,4,6),(46,28,6,5),
                    (36,19,8,2),(49,48,8,2),(16,47,5,2),(28,46,6,2),
                    (49,15,5,4),(54,37,4,4),(11,27,5,2),(8,46,5,2)]:
        u,v=x*16+8,y*16+8
        from math import cos,sin,tau
        outline=[]
        for i in range(48):
            theta=i*tau/48
            scale=rng.uniform(.70,1.05)
            outline.append((u+round(w*16*cos(theta)*scale),v+round(h*16*sin(theta)*scale)))
        d.polygon(outline,fill=(136,205,230,152),outline=(216,247,255,202))
        for i in range(48):
            a,b=outline[i]
            c,e=outline[(i+1)%48]
            k=rng.uniform(.21,.86)
            d.polygon([(a,b),(c,e),(int(c*(1-k)+u*k),int(b*(1-k)+v*k))],
                      fill=rng.choice([(126,195,226,176),(157,220,240,167),(196,243,252,181)]))
            if i%5==0:
                d.line((a,b,(a*3+u)//4,(b*3+v)//4,(a+u)//2+5,(b+v)//2),fill="#e6ffff")
        for i in range(w*h):
            a=u+rng.randrange(-12*w,12*w)
            b=v+rng.randrange(-10*h,10*h)
            r=rng.randrange(3,14)
            d.line((a-r,b+3,a+r,b-3),fill=(236,255,255,144))
            if i%7==5:d.line((a,b-3,a,b+4),fill="#efffff")
    for x,y in p.ports:
        d.rectangle((16*x-1,16*y-5,16*x+16,16*y+15),fill=(0,0,0,0))
    for x,y,w in [(25,22,5),(24,32,5),(38,32,2),(24,42,6),(51,44,6),(6,43,5),
                  (10,37,3),(42,38,3),(44,27,1),(13,20,4),(37,24,3),
                  (39,54,6),(54,28,3),(23,54,9),(30,13,4),(17,15,2),(50,14,5)]:
        for i in range(w):
            if (x+i,y) not in p.hard or (x+i,y) in p.ports:continue
            u,v=(x+i)*16+8,y*16+11
            d.ellipse((u-11,v-6,u+10,v+4),fill=(47,109,149,178))
            shard(u-2,v,7,rng.randint(19,54),rng.randint(-10,6))
            shard(u+5,v+1,5,rng.randint(14,25),6)
            shard(u-5,v+2,5,rng.randint(10,19),-4)
    return im
