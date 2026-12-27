"""An actual passenger apron at both ends of the flight and the northern wetlands."""
from PIL import Image,ImageDraw
import numpy as np
from .avenues import enter
from .districts import district,retire,shop,fixture,building,row,notice,local,reopen
from .spokes import grove
from .quays import medallion
from .east_unova import neighbors
from .tiles import sprite,speckle,surface,rail
from .boulevard import texture


def fir(ice=False):
    tree=np.array(sprite("tree"))
    for old,cold,warm in [((180,255,131),(229,246,251),(98,198,77)),
                          ((131,197,98),(189,214,224),(46,153,69)),
                          ((57,139,49),(116,164,187),(39,131,75)),
                          ((57,82,0),(66,103,128),(36,80,64))]:
        tree[np.all(tree[:,:,:3]==old,axis=-1),:3]=cold if ice else warm
    return Image.fromarray(tree)


def woodland(p,*corridors):
    """Complete the edge around the source scene, keeping the road open
    all the way to the next region. Stay under relief and all solid art.
    """
    def fringe(pic):
        paper=Image.new("RGBA",pic.size)
        key,x,y=p.art["scene"]
        paper.alpha_composite(sprite(key),(x,y))
        missing=np.asarray(paper)[:,:,3]==0
        if p.id.endswith("_icirrus"):
            missing[30*16:32*16,32*16:]=True
        field=Image.fromarray(texture("fern",*pic.size,p.salt)).convert("RGBA")
        d=ImageDraw.Draw(field)
        from .windbreaks import tree
        for j in range(1,p.h+3,2):
            for i in range((j//2)%2-1,p.w+1,2):
                if not missing[max(0,(j-1)*16):(j+1)*16,max(0,i*16):(i+2)*16].any():continue
                n=speckle(i,j,p.salt)
                if n%19<2:continue
                leaf=tree(p,i,j,False)
                field.alpha_composite(leaf,(i*16,(j+1)*16-leaf.height))
        for x,y,x1,y1 in corridors:
            # Continue the path that is actually visible at the boundary.
            # Its surveyed shoulders can be wider than the worn track.
            for i in range(x*16,(x1+1)*16):
                grass=paper.getpixel((i,y1*16+7))[:3]
                if abs(i-(x+x1+1)*8)>34 and grass[0]<160:continue
                for j in range(y*16,(y1+1)*16):
                    wobble=speckle(i//3,j//4,p.salt)
                    if abs(i-(x+x1+1)*8)>22+wobble%5:continue
                    d.point((i,j),fill="#decd83" if wobble%30 else "#e7d79b")
        a=np.array(pic)
        apply=missing & (a[:,:,3]==0)
        a[apply]=np.asarray(field)[apply]
        pic.paste(Image.fromarray(a))
    p.depth.append(fringe)


def board(p,at,to,landing):
    q=next(r for r in p.warps if r["to"]["map"]=="unova_"+to and r.get("source_warp")=="scripted")
    old=tuple(q["at"])
    x,y=at
    if not p.dry[y,x] or (at!=old and at in p.reserved):raise ValueError((p.id,"boarding position",at))
    q["at"]=list(at)
    q["to"]["at"]=list(landing)
    q["to"]["facing"]="down"
    for index in [p.ports,p.targets,p.reserved]:
        index.discard(old)
        index.add(at)
    def plane(pic):
        u,v=x*16,y*16
        d=ImageDraw.Draw(pic)
        d.rounded_rectangle((u-2,v-2,u+17,v+17),3,fill="#315576",outline="#2c3945")
        d.rounded_rectangle((u,v,u+15,v+15),3,outline="#ffcf70")
        d.polygon([(u+7,v+2),(u+8,v+2),(u+9,v+6),(u+13,v+8),(u+13,v+9),(u+9,v+8),(u+9,v+11),
             (u+11,v+13),(u+5,v+13),(u+6,v+11),(u+6,v+8),(u+2,v+9),(u+2,v+8),(u+6,v+6)],fill="#f2f5dc")
    p.depth.append(plane)


@district("bw b2","mistralton",yards=False)
def tower(p):
    late=p.region=="b2"
    woodland(p,(51,26,55,32))
    p.existing((0,0,63,95))
    # The unobstructed safety lane is on the east of the runway,
    # past the wing tips of all three parked aircraft.
    p.lane(3,(39,55),(39,41),(53,41),(53,32))
    p.lane(3,(39,50),(47,50),(48,52),(54,52),(54,51))
    p.lane(3,(40,39),(40,41),(28,41),(28,39))
    p.lane(3,(44,48),(44,50))
    # The retired central and eastern model bases touched across an
    # otherwise clear side street, cutting off the school from the north.
    reopen(p,(48,43,51,44))
    p.lane(3,(49,41),(49,52))
    p.linking([(49,42),(49,44),(49,49),(49,52)])
    p.lane(3,(39,41),(21,41),(21,15),(14,15),(14,12))
    p.lane(3,(21,41),(21,72),(14,73),(5,73))
    p.lane(3,(14,73),(14,91),(8,91))
    p.lane(2,(14,85),(8,85))
    p.lane(2,(21,54),(30,54),(30,52),(31,53))
    p.lane(2,(23,41),(23,47),(32,47),(32,48))
    p.lane(3,(50,41),(50,35),(53,35))
    p.linking([(39,54),(44,49),(54,52),(53,32),(40,40),(28,40),(14,13),
               (21,55),(6,73),(14,90),(14,85),(21,56),(30,54),(32,47)])
    p.doormat(44,48,"rose")
    for x,y in ((54,51),(28,39),(40,39)):
        p.doormat(x,y,"slate")
    enter(p,[(54,51),(28,39),(40,39)])
    medallion(p,39,55,"down")
    notice(p,37,42,"吹寄机场  ·  西侧是候机楼，沿跑道东侧白线向北是道馆，向南是温室区。")
    row(p,"planter_compact",(33,40),(36,40),(41,48))
    row(p,"lantern",(36,42),(37,53),(55,38))
    if late:
        # A direct cut in the existing fence leads from the terminal
        # forecourt to the parked aircraft, leaving the service lane open.
        reopen(p,(31,43,32,43))
        p.lane(2,(31,41),(31,47))
        p.data["unova_staging"]={"u2_flight":{"story":[31,46],"guest1":[30,46],"guest2":[33,46]}}
        def hangar(pic):
            d=ImageDraw.Draw(pic)
            for x in (31,32):
                for y in range(43,48):
                    pic.paste(surface("quay",speckle(x,y,p.salt)%6),(16*x,16*y))
            for u in (31*16-3,33*16+1):
                d.line((u,43*16,u,48*16),fill="#e7c268",width=2)
                d.rectangle((u-3,43*16-10,u+3,43*16+9),fill="#486374",outline="#365060")
                d.rectangle((u-2,43*16-8,u+2,43*16-5),fill="#f7bd54")
                d.line((u,43*16-2,u,43*16+5),fill="#bdc9d2",width=2)
        p.depth.append(hangar)
        board(p,(32,48),"lentimas",(6,18))
        notice(p,33,42,"南边是停机坪。去山路镇请踩蓝色标记。去自然保护区请在机旁向风露出示许可。")
    if late:
        # The student can give directions from the school verge rather
        # than standing on the centre line of the reopened through road.
        student=next(n for n in p.npcs if n.get("local_id")=="unova_ambient_9")
        if student["at"]==[49,49]:
            assert (51,49)not in p.reserved|p.arrivals and p.dry[49,51]
            student.update(at=[51,49],facing="left")
            for occupied in (p.reserved,p.guests):
                occupied.discard((49,49));occupied.add((51,49))
        assert student["at"]==[51,49]
        p.data["street_refuges"]=[[51,49,50,49]]
    neighbors(p,{(26,40):("地勤","这是候机楼。穿过西侧入口，再沿跑道右边往北走，就能到吹寄道馆。"),
        (17,48):("工人","南端的温室借用了机场的大片平地，绕着跑道边走就能过去。"),
        (8,30):("机修工","我负责检查机翼。进出道馆的训练家一般从跑道东侧走。"),
        (12,24):("地勤","从机翼右边绕过去，蓝色机库就是道馆。"),
        (45,52):("旅客","来坐飞机？先沿着路向西，再往北，候机楼那边能看到飞机标记。"),
        (51,49):("学生","要去七号道路就顺着东边的小路往北。"),
        (18,49):("飞行员","山路镇的飞机停在东边这块坪上，候机楼旁有个小门。"),
        (9,90):("园丁","这些玻璃屋顶能把太阳的热量留下来，冬天也能收成。")})


@district("b2","lentimas",yards=False)
def mesa(p):
    retire(p,"995cbe7b","6d63d36f")
    p.existing((0,0,31,31))
    shop(p,"harvest",18,16,depth=2)
    shop(p,"mill",18,26,depth=3)
    fixture(p,building("rowan"),27,25,depth=2)
    p.lane(3,(6,17),(6,18),(31,18))
    p.lane(2,(18,16),(18,18))
    p.lane(2,(26,16),(26,18))
    p.lane(3,(22,18),(22,27),(18,27),(18,26))
    p.lane(2,(12,18),(11,8),(22,8),(22,15))
    p.lane(2,(11,8),(6,8),(6,4))
    p.lane(2,(22,8),(29,7))
    p.linking([(31,18),(26,17),(18,17),(6,18),(18,27),(21,27),(11,8),(6,5)])
    p.doormat(26,16,"rose")
    enter(p,[(18,16),(18,26)])
    board(p,(6,17),"mistralton",(32,47))
    notice(p,12,20,"山路镇  ·  西侧停机坪可搭乘前往吹寄市的飞机。东边是反转山。")
    row(p,"crate",(13,16),(14,16),(15,25))
    row(p,"lantern",(24,20),(21,24))
    neighbors(p,{(9,15):("地勤","要回吹寄市的话，走到机头下方那块蓝色标记上。"),
        (22,15):("旅人","想去反转山的话，从宝可梦中心前面的街道往东一直走。"),
        (22,28):("牧人","这里的风一起，路上的红土就都飘到屋顶上去了。")})


# The two north-facing ledges at the southeast cottage are one-way.
# Snow bridges two gaps. A player who stayed at the cottage can still
# hop home in any season, even if the snow has melted on re-entry.
DRIFTS=[(8,29,14,30),(37,57,38,57),(38,58,38,58),(36,62,39,62),(34,63,37,63)]
WARM_WAYPOINTS=[(15,30),(37,55),(37,55),(37,55),(37,55)]


def drift(idx):
    """Follow the grade and soften the banks. The foot tracks lead all
    the way onto the next terrace instead of stopping on a single tile."""
    w,h=[(160,80),(102,100),(144,80)][idx]
    sheet=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(sheet)
    centers=[[(150,39),(130,36),(106,33),(86,36),(64,34),(41,38),(17,36)],
             [(45,4),(46,17),(42,33),(39,44),(44,55),(53,62),(76,64),(95,60)],
             [(66,0),(66,22),(77,38),(84,52),(63,56),(40,61),(19,62)]][idx]
    for zone,(ink,wid) in enumerate([("#bed6de",38),("#d4e6ed",36),("#f3f9fa",34),("#e1eff1",31)]):
        for j,(x,y) in enumerate(centers):
            r=wid//2+speckle(x,y,idx)%5
            d.ellipse((x-r,y-r,x+r,y+r),fill=ink)
            if j:d.line([centers[j-1],(x,y)],fill=ink,width=wid)
    for j,(x,y) in enumerate(centers):
        if not j:continue
        left,top=centers[j-1]
        for a in (0,1):
            u=x+(left-x)*a//2
            v=y+(top-y)*a//2
            if abs(left-x)>abs(top-y):v+=2-a*4
            else:u+=2-a*4
            d.ellipse((u-1,v-1,u+2,v+2),fill="#a4c1d0")
            d.line((u-1,v+3,u+2,v+3),fill="#fcffff")
    pixels=np.array(sheet)
    v,u=np.indices((h,w))
    fade=np.clip(np.minimum.reduce([u,v,w-1-u,h-1-v])/12,0,1)
    pixels[:,:,3]=(fade*pixels[:,:,3]).astype(np.uint8)
    return Image.fromarray(pixels)


def winter(p,base):
    from .boulevard import color_codes
    paper=sprite(p.art["scene"][0]).copy()
    paper.alpha_composite(base)
    code=color_codes(paper)
    color=np.zeros((p.h*16,p.w*16,4),np.uint8)
    # Keep soil, shallow water, encounter plants and independent
    # buildings visible. Tint the crowns of native trees individually.
    for prev,new in [
        ("73cda4","dfedf1"),("a4c3c9","f9fcfc"),("43a982","c4d9e2"),
        ("73c5a4","dbebf2"),("a4d5c5","eef6f4"),("41b483","bbd3d9"),
        ("63a477","a8c7d0"),("7bac87","cadcde"),("4a9c66","87aebf"),
        ("4fa574 51755e","799cb3"),("6ca797","bdd5da"),
        ("abab79","b4b5a7"),("e4cf89 e7d79b","dbcdaf"),("cebd73","c0ad91"),
        ("89d57c b4ff83 69c56c 5dd02e","f7fdff"),("18a46a 3a9744","b5d5db"),
        ("397e54","68a0ad"),("3e572e 313939","345569"),
        ("decd83","d3c3a6"),("d5b46a","c0ad91"),("eee6a4","e7dfc2"),
        ("398b31 2e9945","bdd6e0"),("62c64d","e5f6fb"),("27834b","74a4bb"),
        ("245040","426780"),("90d673","e0eff0"),("58ab70","aec9d8"),("28734c","6b9eb4"),("244c36","32556e"),("83c562","d9e9e4"),("395200","365766")]:
        mask=np.isin(code,[int(c,16) for c in prev.split()])
        color[mask]=list(bytes.fromhex(new))+[255]
    if not p.data["unova_drifts"]["steps"]:
        for source,target in [("397e54","90b6c1"),("5dd02e","dcebed"),("398b31","9fc5d5")]:
            color[code==int(source,16)]=list(bytes.fromhex(target))+[255]
    from .windbreaks import season
    season(code,color,"snow")
    # Cluster a little snow on the sides of the worn public paths.
    encounter=np.repeat(np.repeat(p.encounters,16,0),16,1)
    color[encounter]=0
    pic=Image.fromarray(color)
    return pic


def create():
    from .bungalows import FOLDER
    for i in range(3):drift(i).save(FOLDER/("drift_%d.png"%i))


def roof_walk(p):
    """Hillside access to TM36, inside the northeast corner of the field."""
    reopen(p,(31,12,36,13),(34,8,36,11))
    p.lane(2,(20,12),(35,12),(35,8))
    p.linking([(20,12),(35,9)])
    # The little trainer's former spot projects onto the cliff face.
    # He stands on the left shoulder looking down the path, leaving
    # the approach and both turns onto the TM ledge clear all year.
    boy=next(n for n in p.data["unova_cast"] if n["local_id"]==13)
    assert boy["script"]==3571 and p.dry[10,34] and (34,10) not in p.ports
    boy["at"]=[34,10]
    p.reserved.add((34,10))
    def hill(pic):
        d=ImageDraw.Draw(pic)
        for x,y in [(i,j) for i in range(30,37) for j in [12,13]]+[(i,j)for i in [34,35,36] for j in range(8,12)]:
            pic.paste(surface("lawn",speckle(x,y,50)%7),(x*16,y*16))
        for x in range(30*16,35*16+16):
            top=12*16+5+speckle(x//4,1,12)%4
            d.line((x,top,x,top+19),fill="#decd83")
        for y in range(8*16+12,13*16+7):
            left=34*16+12+speckle(y//4,1,16)%4
            d.line((left,y,left+19,y),fill="#decd83")
        for x in (31,32):
            for y in [12,13]:
                u,v=x*16,y*16
                d.rectangle((u,v,u+15,v+15),fill="#b0845f")
                for k in (0,5,10):
                    d.line((u+k,v,u+k,v+15),fill="#6e554f",width=2)
                    d.line((u+k+2,v,u+k+2,v+15),fill="#e7c588",width=2)
            for v in (12*16-3,14*16-2):
                d.rectangle((x*16,v,x*16+15,v+3),fill="#c79462",outline="#665044")
        # The opaque cliff ends at the upper step, away from the collectible.
        for x,y in [(33,9),(33,11),(37,9),(37,11),(37,13),(35,15),(33,15)]:
            pic.alpha_composite(sprite("tree"),(16*x-9,16*y-30))
    p.depth.append(hill)


@district("bw b2","icirrus",yards=False)
def wetlands(p):
    late=p.region=="b2"
    woodland(p,(48,27,51,32))
    p.existing((0,0,63,63))
    p.lane(3,(20,0),(20,22),(20,25),(18,29),(18,37),(17,48),(10,48))
    p.lane(3,(11,7),(12,10),(24,10),(23,7))
    p.lane(3,(13,10),(13,23),(9,23),(9,21))
    p.lane(3,(20,22),(25,22),(25,21))
    p.lane(3,(18,37),(24,37),(24,35))
    p.lane(3,(18,37),(35,37),(45,37),(50,36),(50,32))
    p.lane(3,(18,48),(19,50),(32,50),(32,54),(38,54),(38,56))
    p.lane(3,(32,50),(45,50),(45,52))
    p.lane(2,(38,54),(39,54),(39,51),(45,51))
    p.lane(2,(38,55),(37,55))
    p.lane(2,(31,55),(34,55))
    p.lane(2,(45,54),(45,55))
    p.lane(2,(39,58),(50,58),(50,57))
    p.lane(2,(45,57),(45,58))
    p.lane(2,(15,30),(18,30))
    p.linking([(11,8),(19,0),(23,8),(22,8),(9,22),(25,22),(15,30),(24,36),(50,32),(11,48),
               (37,55),(45,52)])
    p.linking([(45,54),(45,55)])
    p.linking([(39,58),(45,57),(50,58)])
    p.data["unova_drifts"]={"steps":DRIFTS,"landings":WARM_WAYPOINTS,"layers":[
        ["res://assets/street_layers/"+p.id+"-snow.png",0,0]]+[
        ["res://assets/street_layers/architecture/drift_%d.png"%i,x,y]
        for i,(x,y) in enumerate([(112,442),(565,870),(528,950)])]}
    if late:roof_walk(p)
    from .fenland import wading
    wading(p)
    rushes(p)
    # The warden watches the marsh in mild weather and the snow
    # crossing in winter. Both positions leave the stair axis clear.
    local(p,44,43,"湿地巡护员","芦苇丛里的水只到脚踝，不过可别惊动野生宝可梦。蓝色的深潭得靠冲浪才能过去。",30,"down")
    assert p.dry[50,43] and (43,50) not in (p.reserved|p.arrivals)
    p.npcs[-1]["winter_post"]={"at":[43,50],"facing":"left",
          "lines":["积雪把南坡连起来了。顺着西边的雪坡上去，就能绕到风车旁的小屋。回程可以往北跳。"]}
    p.reserved.add((43,50))
    worn(p,[(11,8),(11,10),(21,10),(23,8)],[(9,21),(9,23),(13,23),(13,11)],
        [(25,21),(25,23),(20,23)],[(50,57),(50,58),(44,58)],[(19,36),(24,36)],
        *([[(21,12),(30,12)]] if late else []))
    # Register the lower cottage, city gate, marsh and their jump edges.
    retire(p,"de0bfc45","86b0f3d0")
    shop(p,"lane_lodge",23,7,width=3)
    shop(p,"forest",9,21)
    shop(p,"tavern",25,21)
    shop(p,"lane_winter",50,57,width=4)
    p.doormat(24,35,"rose")
    enter(p,[(23,7),(9,21),(25,21),(50,57)])
    medallion(p,10,48,"left")
    notice(p,32,54,"风车小径  ·  冬季积雪会连起南坡与东南边的小屋。回程可以向北跳下两道土坡。")
    notice(p,14,31,"崖边小路  ·  每年四月、八月、十二月，积雪会铺满山坡。")
    neighbors(p,{(21,40):("观鸟人","东南角的房子只有在积雪够厚时才能走上去。"),
        (27,40):("旅人","西边出城通往罗斯山。向东走过两座桥，能从北口去八号道路。"),
        (10,12):("老人","龙螺旋之塔在城北。山坡上的小路通往另一侧的林间空地。"),
        (15,28):("孩子","天冷的时候，连西边的坡道也能上去玩雪。"),
        (17,28):("孩子","我们就爱在这个街角玩。再往南就是木桥和湿地了。")})



def worn(p,*lines):
    """Worn paths through lawns. Retain all non-grass edging,
    flowers, cliff faces, deck boards, signposts and lane boundaries."""
    from .boulevard import color_codes
    from scipy import ndimage
    def lanes(pic):
        m=Image.new("L",pic.size)
        pen=ImageDraw.Draw(m)
        for lane in lines:
            pen.line([(x*16+8,y*16+8)for x,y in lane],255,width=30,joint="curve")
        key,x,y=p.art["scene"]
        scene=Image.new("RGBA",pic.size)
        scene.alpha_composite(sprite(key),(x,y))
        codes=color_codes(scene)
        mask=np.isin(codes,[0x73cda4,0xa4c3c9,0x43a982,0x89d57c,0xb4ff83])
        dry=np.repeat(np.repeat(p.dry&~p.step,16,0),16,1)
        a=np.array(pic)
        active=mask & dry & (a[:,:,3]==0)
        soft=ndimage.gaussian_filter(np.asarray(m,dtype=np.float32),sigma=4)
        cols=["#decd83","#decd83","#e4cf89","#d5b46a","#eee6a4","#abab79"]
        d=ImageDraw.Draw(pic)
        for j,i in zip(*np.nonzero(active & (soft>35))):
            i,j=int(i),int(j)
            n=speckle(i//3,j//3,p.salt)
            t=soft[j,i]+n%110
            if t<147:continue
            if t<157:col=cols[5]
            else:col=cols[speckle(i,j,18)%4+1] if speckle(i,j,p.salt)%22<2 else cols[0]
            d.point((i,j),fill=col)
    p.depth.append(lanes)


def rushes(p):
    """Deep pools have small solid corners. Show dark stones emerging
    above the reeds instead of leaving fragments of the former water."""
    from scipy import ndimage
    from .native import coords
    corners=coords(p.fixed&ndimage.binary_dilation(p.wet))
    assert len(corners)==14
    def rocks(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(corners):
            u=x*16;v=y*16
            d.rectangle((u,v,u+15,v+15),fill="#67b39f")
            for dx,dy,r in ((4,10,4),(11,11,4),(7,7,6)):
                a=u+dx;b=v+dy
                d.ellipse((a-r,b-r+2,a+r,b+r),fill="#49706b",outline="#314d53")
                d.ellipse((a-r+1,b-r,a+r-2,b+r-4),fill="#85af6d",outline="#42664b")
                d.line((a-r+2,b-2,a-1,b-r+1,a+r-2,b-r+2),fill="#bedc8a",width=2)
            d.line((u+4,v+15,u+11,v+15),fill="#a2d9c1")
        for x,y in sorted(coords(p.dry&~p.encounters&ndimage.binary_dilation(p.encounters&p.dry))):
            # Trim blue fringes left behind outside the old diagonal banks.
            if not 40<=y<=54:continue
            key,_,_=p.art["scene"]
            u=x*16;v=y*16
            raw=sprite(key).crop((u,v,u+16,v+16))
            raw.alpha_composite(pic.crop((u,v,u+16,v+16)))
            a=np.asarray(raw)
            watery=(a[:,:,2]>a[:,:,0].astype(int)+55)&(a[:,:,0]<108)&(a[:,:,1]>105)&(a[:,:,2]>153)
            if watery.any():
                color=surface("lawn",speckle(x,y,3)%8)
                pic.paste(color,(u,v),Image.fromarray(watery.astype("uint8")*255))
    p.depth.append(rocks)
