"""The inner harbour, its street and wharf entrances, and the two inland terminals."""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
from .districts import district,reopen,retire,shop,row,notice,fixture,local,pads,building,rail
from .urban import block
from .plan import footprint
from .east_unova import anchor_mark,neighbors
from .boulevard import disc,zebra,drain,finish,color_codes
from .tiles import sprite,speckle


def medallion(p,x,y,direction,*,dock=False,hotel=False):
    # Flush with the floor, so the step can be used from both sides.
    assert (x,y) in p.ports,(p.id,x,y)
    if dock:
        p.depth.append(anchor_mark(x,y))
        return
    def draw(pic):
        u=x*16+8
        v=y*16+8
        side=Image.new("RGBA",(16,16))
        d=ImageDraw.Draw(side)
        dark,mid=("#704138","#ad5347") if hotel else ("#304767","#4b7788")
        d.rounded_rectangle((0,0,15,15),3,fill=mid,outline=dark)
        for j in (0,4):
            d.line([(4,7+j),(8,4+j),(11,7+j)],fill="#fff7c6",width=2)
        pic.alpha_composite(side.rotate({"up":0,"left":90,"down":180,"right":270}[direction]),(u-8,v-8))
    p.depth.append(draw)


@lru_cache(None)
def distant(w,h,key):
    return block(w,h,key,shop=False,vents=h>76)


def casements(p,pic):
    # Away from the playable promenade the source has only a grey fill.
    # Lay out blocks and back lanes, guarding the exact mouths of streets.
    # Keep roof silhouettes out of the walk / warp plane.
    depth=Image.new("RGBA",pic.size)
    faces=ImageDraw.Draw(depth)
    # Four avenues meet a fountain on the inside of the ring. They
    # converge to the separate central-square map through the street gates.
    def line(points,color,w):
        faces.line([(x*16+8,y*16+8) for x,y in points],fill=color,width=w,joint="curve")
    avenues=[[(31,38),(34,38),(40,39),(40,50),(46,54)],[(29,57),(47,54),(67,56)],
        [(48,68),(48,55),(48,29),(48,0)],[(63,37),(56,39),(56,52),(48,54)],
        [(30,45),(32,45),(33,47),(40,47)],[(25,10),(67,10)],[(24,20),(69,20)],
        [(32,11),(32,28),(65,28)],[(59,0),(59,28)]]
    for color,w in (("#8c948b",53),("#d9c9ad",49),("#7c878e",26),("#939b9e",23)):
        for points in avenues:line(points,color,w)
    u,v=48*16+7,54*16+7
    for r,tint in [(80,"#676d7a"),(77,"#dce0cf"),(73,"#79a16d"),(62,"#8cb27b"),(55,"#b8a490"),
                   (51,"#f1dbc4"),(39,"#877872"),(36,"#c1cfb6"),(32,"#527db3"),(28,"#78c3d7"),
                   (19,"#64a3be"),(11,"#dde9dc"),(8,"#79bdd6")]:
        faces.ellipse((u-r,v-r,u+r,v+r),fill=tint)
    for r in (23,25):
        faces.arc((u-r,v-r,u+r,v+r),165,294,fill="#d9f2ea")
    for dx in (-1,1):
        faces.line((u,v,u+2*dx,v-32,u+9*dx,v-25),fill="#e9fcff",width=2)
        faces.line((u+dx*13,v+1,u+dx*10,v-16,u+dx*6,v-9),fill="#a2edf1",width=2)
    # Narrow piers have planking. The street stubs end on the asymmetric
    # entrance cells on either side of the inset plaza.
    occupied=p.dry.copy()
    for item in p.props:
        l,t,r,b=footprint(item)
        occupied[max(t,0):b+1,max(l,0):r+1]=True
    palette=("indigo","grey","red","ice","sand","teal")
    for j,y in enumerate((7,17,27,37,47,56,63)):
        for i,x in enumerate(range(25 if j%2 else 24,75,6)):
            n=speckle(x,y,404)
            w=80 if i%3 else 86
            h=(110,144,164,122,136)[n%5]
            a=x*16-w//2
            t=(y+1)*16-h
            if y>30 and (x<34 or x>63):continue
            if y>=56 and (x<38 or x>57):continue
            if y>50 and x in (42,43,48,49):continue
            patch=occupied[max(t,0)//16:y+1,max(0,a//16):(a+w+15)//16]
            if patch.any() or a<20*16:continue
            patch[:]=True
            # A tree court between the two office blocks, with no false doors.
            if y in (37,47) and 43<=x<51:
                faces.rectangle((a,t,a+w-1,(y+1)*16-1),fill="#769781",outline="#536f65")
                for v in range(t+12,y*16,30):
                    for q in (a+5,a+42):depth.alpha_composite(sprite("tree"),(q,v-23))
                continue
            faces.rectangle((a-3,y*16-6,a+w+3,y*16+20),fill="#636d7b")
            depth.alpha_composite(distant(w,h,palette[(i*3+j*5+n)%len(palette)]),(a,t))
    src=sprite(p.art["scene"][0])
    codes=color_codes(src)
    districts=np.isin(codes,[0xa6afaa,0x98a1a0,0xa0aaa6,0xb2b7b2,0x939f9e,0x939994])
    dry=np.repeat(np.repeat(p.dry,16,0),16,1)
    a=np.asarray(depth).copy()
    y,x=np.indices(codes.shape)
    yard=(x>23*16)&(x<73*16)&(y<67*16)
    a[~(districts|yard)|dry,3]=0
    pic.alpha_composite(Image.fromarray(a))


@district("bw b2","castelia","pavers","promenade",yards=False)
def harbour(p):
    if p.region=="bw":
        p.data["unova_script_links"]=[q for q in p.data.get("unova_script_links",[]) if q!="unova_bw_zone_235"]
    retire(p,"castelia_mid","castelia_tall","castelia_low","castelia_corner")
    # Retain the curved line, its marked crossings and both copies of
    # diagonal approaches. Each of the five docks has a blue anchor.
    p.lane(4,(19,31),(24,33),(24,41),(25,45),(25,60),(27,65),(36,69),(41,72),
           (49,74),(57,72),(62,69),(68,65),(72,59),(73,41),(73,34),(76,27))
    p.lane(3,(16,37),(31,37))
    p.lane(3,(24,45),(30,45))
    p.lane(3,(29,57),(25,57),(25,61),(30,61))
    p.lane(3,(17,61),(23,61))
    p.lane(3,(27,66),(28,71))
    p.lane(3,(42,68),(42,72),(45,74),(45,80))
    p.lane(3,(47,68),(47,74),(51,74),(51,70))
    p.lane(2,(51,74),(52,78),(53,78))
    p.lane(3,(63,63),(63,69))
    p.lane(3,(74,66),(69,66),(69,57),(65,57))
    p.lane(2,(65,58),(73,58))
    p.lane(3,(68,56),(72,56))
    p.lane(3,(73,60),(78,60))
    p.lane(3,(71,30),(75,30),(75,33),(78,33))
    p.lane(2,(75,27),(77,27))
    p.lane(3,(19,31),(20,36))
    p.existing((0,0,78,81))
    p.depth.append(lambda pic:casements(p,pic))
    for item in p.objects:
        if item.get("at")==[41,67]:item["at"]=[43,68]
    for rows in (p.props,p.art["p"]):
        for item in rows:
            if item[:3]==["sign",41,67]:item[1:3]=[43,68]
            # Centre the two-tile trough between the signs. The office
            # exit is on the other side of the threshold at (41,68).
            if item[1:3]==[44,68] and item[0].endswith("castelia_tree_box.png"):item[3]=[7,38]
    reopen(p,(43,69,44,69),(43,70,43,70))
    p.reserved.discard((41,67))
    p.reserved.add((43,68))
    shop(p,"lane_offices",42,68,depth=2,width=1)
    p.doormat(63,63,"rose")
    for x,y in [(78,33),(78,60),(53,78),(28,71),(16,37),(17,61),(45,80),(74,66),(76,29)]:
        medallion(p,x,y,"down",dock=True)
    if p.region=="b2":
        medallion(p,20,31,"up",dock=True)
        next(w for w in p.warps if w["at"]==[20,31])["to"].update(at=[20,11],arrival_from=[20,10],facing="down")
        p.data["unova_staging"]={"u2_iris_port":{"story":[72,63],"guest1":[70,63],
            "lines":{"guest1":"问问前面的艾莉丝吧。去下水道得沿东边的岸往北走，到拇指码头再拐进去。"}}}
    for x,y,d in [(68,56,"left"),(47,68,"up"),(29,57,"right"),(31,38,"right"),
                  (65,57,"left"),(51,70,"up"),(30,61,"right"),(71,30,"left"),(30,45,"right")]:
        medallion(p,x,y,d)
    # Offices facing the quay. A side lobby is placed behind the eastern
    # step at the questionnaire headquarters, not on top of its sign.
    for x,y,key in [(27,29,"rooftops"),(36,36,"river_tower"),(34,46,"rowan"),
                    (33,53,"rooftops"),(35,60,"westwing"),
                    (49,65,"rooftops"),(56,64,"factory"),(61,57,"rowan"),
                    (63,51,"westwing"),(66,43,"rooftops"),(67,33,"westwing"),(72,25,"river_tower")]:
        fixture(p,building(key),x,y,depth=1)
    from .skyway import seat
    for x,y,line in [(21,35,"坐在长椅上就能看清西北角的航班。"),
                     (28,34,"穿过斑马线向西是码头，向东的阶梯通往市内。"),
                     (22,46,"沿海是最长的一条散步路。沿路向南能到自由码头。"),
                     (22,56,"船一靠岸，报童就沿着码头叫卖。")]:
        seat(p,x,y,line)
        for part in p.objects[-3:]:part["seat_prompt"]="在海边的长椅上吹会儿风吗？"
    # Cross the paved sidewalks at each bench. Keep the avenue itself
    # narrow and do not extend the asphalt under the furniture.
    p.visit=np.zeros_like(p.dry)
    for y,l,r in [(57,21,25),(47,21,25),(35,25,29),(36,20,23)]:
        p.visit[y,l:r+1]=p.dry[y,l:r+1]
    p.linking([(18,61),(22,57),(22,47),(28,35),(21,36),(18,37)])
    row(p,"planter",(19,34),(27,32),(22,44),(22,51),(28,51),(23,62))
    row(p,"lantern",(20,38),(31,35),(27,54),(31,62),(35,65),(40,68),(48,68),(54,68),
        (61,64),(66,56),(70,39),(74,33),(77,61))
    p.linking([(18,37),(30,38),(29,45),(28,57),(29,61),(18,61),(28,70),(42,69),(43,69),
               (47,69),(45,79),(51,71),(52,78),(63,64),(73,66),(77,60),(66,57),(69,56),
               (77,33),(72,30),(75,29),(77,27),(20,32)])
    for actor in p.npcs:
        if not str(actor.get("local_id","")).startswith("unova_ambient_"):continue
        if actor["at"]==[22,57]:
            assert p.dry[59,21] and (21,59) not in (p.reserved | p.arrivals)
            for group in p.guests,p.reserved:
                group.discard((22,57))
                group.add((21,59))
            actor["at"]=[21,59]
            actor["facing"]="right"
        # Only the office staff use the black suit. Preserve event ids.
        model={(21,59):21,(22,42):24,(69,52):44,(55,68):31,
               (58,72):51,(68,66):35,(74,42):107}.get(tuple(actor["at"]))
        if model:actor["unova_gfx"]=model
    neighbors(p,{
        (21,59):("报童","西侧长街尽头是自由码头。我每天从那儿一路跑到这里。"),
        (22,42):("办事员","问卷总部就在东边。再往北一点，就是去道馆街的路口。"),
        (34,64):("上班族","对战公司在东边那栋高楼里。我刚在那儿打了一场。"),
        (34,70):("职员","第一码头在东南边，沿着弧形街道走就行。"),
        (55,68):("设计师","时尚街在西边，穿过高楼之间的通道就到了。"),
        (58,72):("游客","我最喜欢这里的长椅。傍晚看船一艘艘进港，非常治愈。"),
        (68,66):("旅客","红屋顶是中心，蓝色的锚标记着码头。"),
        (69,52):("画师","往南走两步，在路口往西拐就是飞云街。"),
        (74,42):("海员","右手边是海，沿海往北走是拇指码头。")})
