"""Twin openings and the first crossroads. Houses, classroom, grounds and port."""
from .districts import district,fixture,row,rail,pads,local,notice,retire,shop,building,reopen
from .boulevard import finish,disc,drain,zebra,color_codes,texture
from .tiles import sprite
from PIL import Image
import numpy as np


def blend(p,patches):
    """Restore buried material transitions and retain outlines in landscape art."""
    def touch(pic):
        uri,x,y=p.art["scene"]
        canvas=Image.new("RGBA",pic.size)
        canvas.alpha_composite(sprite(uri),(x,y))
        ids=color_codes(canvas)
        a=np.array(pic)
        for colors,mat,l,t,r,b in patches:
            roi=np.zeros_like(ids,dtype=bool)
            roi[t*16:(b+1)*16,l*16:(r+1)*16]=True
            paint=roi & np.isin(ids,[int(c,16) for c in colors.split()]) & (a[:,:,3]==0)
            if not np.any(paint):continue
            a[paint,:3]=texture(mat,*pic.size,p.salt)[paint]
            a[paint,3]=255
        pic.paste(Image.fromarray(a))
    p.depth.append(touch)


def neighbors(p,speech):
    for actor in p.npcs:
        spot=tuple(actor["at"])
        if spot in speech and str(actor.get("local_id","")).startswith("unova_ambient_"):
            actor["name"],line=speech[spot]
            actor["lines"]=[line]


@district("bw b2","nuvema")
def headland(p):
    # Keep the lab approach clear for the three scripted positions and reserve
    # both northward destinations in the first era. The second has one route.
    p.lane(3,(21,0),(21,13),(14,14),(9,14),(9,5),(21,5))
    p.lane(3,(14,14),(14,23))
    p.lane(2,(8,21),(8,23),(19,23),(19,21))
    p.lane(2,(6,13),(9,13))
    pads(p,(9,4),(14,12),(8,21),(19,21),mat="cocoa")
    p.square("promenade",(8,4,10,4))
    p.lane(2,(14,12),(14,13))
    p.paving((5,7,19,12),(5,17,22,20),(8,4,11,4),(4,14,9,15),(14,16,22,16))
    p.oval("meadow",(4,7,7,13),(16,18,22,24))
    p.bed("mix",(5,8,6,11),(18,8,18,10),(20,15,22,16),(6,21,6,22),(10,21,11,22))
    p.bed("rose",(11,9,11,12),(17,21,17,22),(20,21,21,22),(5,23,6,24))
    rail(p,"white",(5,15,8,15),(18,16,20,16))
    row(p,"bench",(18,25))
    row(p,"planter_compact",(11,4))
    ends=[(8,22),(14,14),(19,22),(9,5),(21,1)]
    if p.region=="bw":
        p.lane(2,(13,0),(13,5))
        ends.append((13,0))
    p.linking(ends)
    neighbors(p,{(6,13):("邻居","看见蓝屋顶了吗？从那儿绕到北边，银色大屋子就是研究所。"),
        (6,14):("邻居","蓝屋顶的房子还在这里。两年好像一下就过去了。"),
        (15,24):("观潮人","从这里往北走，右边那条路通往１号道路。"),
        (12,24):("观潮人","石头边的浪花一下、两下……就像小时候一样。")})


@district("bw b2","accumula","pavers","promenade")
def terrace(p):
    p.lane(3,(23,31),(23,8),(1,8))
    p.lane(2,(0,7),(3,7))
    p.lane(2,(28,17),(28,20),(23,20))
    p.lane(2,(26,8),(26,9),(29,9),(29,3),(22,3),(22,8))
    p.lane(2,(23,25),(10,25),(3,25),(3,20))
    pads(p,(28,17),(3,20),(9,6),(17,6),(26,8))
    p.paving((2,7,21,9),(8,1,9,5),(10,3,11,7),(16,2,18,6),(24,1,31,10),(2,17,7,21),(2,27,13,31),
             (14,29,18,31),(25,13,31,22),(25,23,31,28),(19,24,20,24))
    p.existing((8,14,9,18),(10,13,10,15),(10,16,10,19),(8,18,8,20),(8,21,17,22))
    # The upper courtyard and the south staircase are real height changes.
    p.existing((22,2,23,8),(14,23,19,28),(23,11,31,12))
    p.box("lawn",(25,8,28,10),(8,11,16,21),(26,23,30,28),(2,27,6,28))
    p.square("promenade",(7,7,20,9),(22,17,24,21),(26,17,29,18))
    p.lane(2,(14,8),(14,17),(23,17))
    blend(p,[("dee6e6 d4e0cc e2e0cd eeeeea d5d3d9 d5d5b4 cdcdc5 cdceb4","pavers",2,2,31,20)])
    p.bed("iris",(25,9,25,10),(10,11,12,11),(15,11,16,11),(26,23,27,24),(26,27,27,28),(2,28,4,28))
    p.bed("rose",(15,20,16,21),(29,23,30,24),(29,27,30,28))
    row(p,"lantern",(7,6),(19,6),(20,24),(25,28))
    row(p,"planter_compact",(27,17),(29,17),(2,20))
    disc(p,23,20,16)
    p.linking([(23,30),(28,18),(14,17),(17,7),(9,7),(1,7),(26,9),(3,21)])
    from .lookout_park import orchestra
    p.depth.append(orchestra)
    if p.region=="bw":local(p,5,22,"散步的爷爷","上了东边的台阶就是广场。再走到北面的石阶，能找到山坡上的人家。",28)
    neighbors(p,{(30,2):("眺望的少年","从这里往下看，广场上的人都好小。"),
        (18,19):("听众","我还记得那次演说，广场上站满了人。"),
        (11,14):("演奏者","两个声部合起来才有意思。"),(11,15):("演奏者","风吹过来，能把歌声带到上一层台阶。")})


@district("bw b2","striaton","lawn","quay")
def academy(p):
    reopen(p,(38,23,42,25),(44,25,48,25),(53,19,56,20),(53,24,57,25))
    p.paving((35,7,55,15),(36,16,57,25),(34,19,35,25),(56,4,58,9),(56,12,59,25))
    # West garden, two bridge landings, school boulevard and the woodland way.
    p.lane(3,(51,31),(51,14),(27,14),(18,14))
    p.lane(2,(38,10),(38,14))
    p.lane(2,(52,10),(52,14),(58,14),(58,5),(68,5),k="trail")
    p.lane(2,(58,14),(58,25),(51,25))
    p.lane(2,(58,14),(52,14),(52,10))
    p.lane(2,(38,23),(36,24),(36,14))
    p.lane(2,(44,14),(44,20))
    p.lane(2,(38,25),(45,25))
    p.lane(2,(45,25),(51,25))
    p.lane(2,(53,19),(51,19))
    p.lane(2,(15,0),(15,11),(18,11),(18,18),(10,18),(10,11),(15,11),k="trail")
    p.lane(2,(18,22),(10,22),(10,18),k="trail")
    p.lane(2,(18,22),(18,14),k="trail")
    p.lane(2,(69,4),(68,5),k="trail")
    pads(p,(45,11),(38,10),(52,10),(38,22),(53,18),(53,23))
    p.square("quay",(37,12,53,15),(49,22,51,26))
    p.plaza("pavers",(42,12,48,16))
    p.box("pavers",(32,8,57,26),(57,16,59,24))
    p.box("lawn",(33,17,34,25),(55,24,57,26),(45,26,46,29))
    p.existing((0,0,28,31))
    blend(p,[("b4ff83 89d57c","lawn",0,0,34,31),("bdcde6 b4c5d4 9bb1d9 cdd5ee","pavers",32,6,59,26)])
    # Keep seats in front of the apartments, clear of the roof lines.
    row(p,"planter_compact",(43,19),(49,19),(40,22),(49,24))
    p.box("lawn",(40,17,43,19),(45,17,48,19))
    p.bed("mix",(40,17,43,17),(46,17,48,17))
    p.paving((39,17,48,20),(40,21,47,24),(39,26,49,26))
    p.bed("iris",(34,20,35,23),(55,24,56,25),(45,26,46,27),(56,4,56,7))
    p.bed("mix",(60,7,64,7),(61,4,63,4),(14,6,14,8),(57,8,57,10))
    row(p,"lantern",(35,11),(40,11),(49,11),(54,11),(48,26),(54,26))
    row(p,"planter_compact",(44,11),(46,11))
    disc(p,45,14,18,("#596a7d","#7eaca8","#fff8d2","#ddac60"))
    p.linking([(51,30),(53,24),(53,19),(52,11),(45,12),(38,11),(38,23),(15,1),(68,5)])
    neighbors(p,{(36,13):("老教师","训练家学校就在路北边。中心再往东走就是三兄弟的店。"),
        (47,15):("园丁","从广场往西过桥，喷泉旁的小径一直通到３号道路。"),(56,8):("女孩","东北边树丛有个缺口，走进去就是梦之遗址。"),
        (58,21):("住户","北边是梦之遗址。往南走，顺着大路就能出城。")})


@district("bw b2","nacrene","sandstone","promenade")
def sidings(p):
    from .terraces import goods
    goods(p)
    if p.region=="bw":
        # Three different meetings outside the museum. Keep the one
        # shared landing and both lanes past the flower beds empty.
        p.data["unova_staging"]={
            "u1_n_museum":{"story":[36,8]},
            "u1_dowsing":{"story":[35,8],"guest1":[37,8]},
            "u1_light_stone":{"story":[36,8],"guest1":[34,8],"guest2":[38,8]}}
    p.paving((9,16,54,23),(48,5,57,13),(27,11,53,15),(31,4,39,7),(1,12,16,15),(54,21,63,23))
    p.lane(3,(0,13),(46,13),(46,22),(3,22))
    p.lane(3,(46,22),(63,22))
    p.lane(3,(36,5),(36,13))
    p.lane(2,(24,13),(24,22))
    p.lane(2,(16,8),(16,13))
    p.lane(2,(46,13),(52,13),(52,6))
    p.lane(2,(49,10),(49,13))
    p.lane(2,(21,18),(21,22))
    p.lane(2,(43,18),(43,22))
    pads(p,(13,21),(18,21),(21,18),(29,21),(40,21),(43,18),(50,21),(52,6),(49,9),(16,8),(36,5),mat="cocoa")
    p.square("quay",(32,6,40,8))
    p.box("lawn",(0,10,18,16),(22,11,26,21),(44,14,47,20),(33,8,39,12))
    p.existing((0,24,63,31),(18,0,26,9),(21,18,21,20),(43,18,43,20),(52,6,52,8))
    p.bed("rose",(6,11,8,11),(16,15,18,15),(33,9,34,11),(38,9,39,11))
    p.bed("mix",(22,15,23,17),(26,15,26,18),(44,15,44,17),(10,15,12,15))
    rail(p,"white",(3,15,7,15),(9,11,12,11))
    row(p,"lantern",(32,9),(40,9),(26,21),(32,21),(48,19))
    p.linking([(1,13),(36,6),(52,7),(49,10),(50,22),(62,22),(43,19),(40,22),
               (29,22),(21,19),(18,22),(13,22),(16,9)])
    from .terraces import rail_square
    rail_square(p)
    neighbors(p,{(16,23):("画家","站在南边，三座仓库的屋顶可以画进同一张画。"),
              (18,26):("旅人","铁道已经不用了。沿着铁轨往东走就能出去。"),
              (16,22):("常客","西边这排房子有一家小店。外梯通后门，也能绕到柜台。"),
              (44,12):("印染学徒","这条街上还在干活的旧仓库，窗边都晾着新染的布。"),
              (34,22):("旅人","看见红色的屋顶了吗？它旁边的台阶通到陶艺仓。"),
              (26,12):("导览员","往东走到花坛，再往北，就是博物馆的大门。"),
              (54,10):("学徒","左边的印染作坊今天也开门了。"),
              (55,10):("学徒","从后门出来就站在屋顶边，别急着往下跑。"),
              (13,11):("旅人","靠近森林一侧的座椅能闻到咖啡香。"),
              (21,6):("咖啡师","火车不再开来，这座旧货仓还飘着咖啡的香气。"),
              (46,18):("画家","从外面的楼梯上去，能看到铁路另一边的风景。"),
              (28,26):("工人","沿着仓库前的路走到东边，过关口就是３号道路。")})


def frontage_at(p,x,y,name,ax=None):
    key=building("@street_"+name)
    w,h=sprite(key).size
    for rows in [p.art["p"],p.props]:
        n=next(i for i,r in enumerate(rows) if r[1:3]==[x,y])
        rows[n]=[key,x,y,[ax or w//2,h]]


def terrace_view(p):
    p.art["field_framing"]={"zoom":1.65,"views":[[4.5,7.75,8,8,77],[15,58,6,7,20]]}
    def mark(pic):
        from PIL import ImageDraw
        d=ImageDraw.Draw(pic)
        from .lookout_park import panorama,school_yard
        panorama(pic,p.id=="b2_aspertia")
        school_yard(pic)
        # Outlook binocular stand on the balustrade, and a flat fan
        # inlay at its foot. Only the inlay is the trigger.
        ink="#3d495e"
        for x in (98,104):
            d.line((x,131,x,141),fill=ink,width=3)
            d.line((x,131,x,139),fill="#839399")
        d.rectangle((94,125,109,132),fill="#5c7284",outline=ink)
        for u in (94,103):
            d.rectangle((u,124,u+6,129),fill="#679596",outline=ink)
            d.line((u+1,125,u+5,125),fill="#bdd7d8")
        d.rectangle((96,141,106,144),fill="#a1a8a3",outline=ink)
        d.ellipse((96,144,110,158),fill="#4e7189",outline=ink)
        d.line(((99,150),(103,147),(107,150)),fill="#fff7cf",width=2)
        d.line(((99,154),(103,151),(107,154)),fill="#fff7cf",width=2)
    p.depth.append(mark)


@district("b2","aspertia","pavers","promenade")
def stairs(p):
    from .terraces import avenue
    avenue(p)
    for actor in p.data["unova_cast"]:
        if actor["local_id"]==2:actor["facing"]="down"
        if actor["local_id"]==7:actor["facing"]="right"
    p.data["unova_staging"]={
        "u2_maps":{"story":[14,36],"guest1":[12,36],"guest2":[18,36]},
        "u2_returns":{"story":[9,36],"guest1":[5,36],"guest2":[11,36]}}
    # Preserve the three actual stair flights, including the angled one.
    p.lane(3,(20,6),(21,21),(21,48),(6,48),(6,37),(21,37))
    p.lane(2,(21,21),(5,21),(5,9),(3,9),(3,6),(5,6),(5,5))
    p.lane(2,(6,9),(5,9))
    p.lane(2,(21,20),(27,20))
    p.lane(2,(21,34),(27,34),(27,31))
    p.lane(2,(11,46),(11,59),(6,59))
    p.lane(2,(11,59),(15,59))
    p.lane(2,(21,48),(21,55))
    p.paving((10,43,17,46),(4,56,18,57),(19,6,23,20),(5,33,17,35),(25,17,29,19))
    p.existing((0,10,15,23),(0,0,6,8))
    p.box("lawn",(2,52,8,57),(12,52,18,57),(23,36,26,42),(24,16,29,19),(2,38,4,50))
    p.bed("mix",(4,58,5,59),(16,57,18,58),(23,36,24,40),(25,39,25,41),(24,18,25,19))
    p.bed("iris",(4,42,4,47),(3,53,4,56),(14,53,17,54),(19,10,19,13))
    pads(p,(20,6),(15,57),(6,57),(11,46),(7,34),(16,35),(27,19))
    row(p,"planter_compact",(6,34),(8,34),(15,35),(17,35),(26,19),(28,19))
    row(p,"lantern",(18,46),(9,46),(19,31),(23,26),(28,31))
    p.square("quay",(5,35,8,36),(15,35,17,36))
    disc(p,21,37,19,("#506375","#90b5b4","#fcde92","#eef4df"))
    from .terraces import boulevard
    boulevard(p)
    from .terraces import banks
    banks(p)
    from .lookout_park import avenue as detail
    p.depth.append(detail)
    terrace_view(p)
    next(w for w in p.warps if w["at"]==[6,9])["to"]["at"]=[5,8]
    p.linking([(15,58),(6,58),(11,47),(7,35),(16,36),(27,20),(20,7),(5,9),(5,5)])
    neighbors(p,{(7,60):("邻居","出门沿石板路往北，绕过两栋绿顶房子就能看见学校。"),
        (4,43):("邻居","左边这段路通往学校，顺着灯柱往北走。"),
        (23,45):("画家","想看全城？走到北端路口，向西上几段台阶就到了。"),
        (27,32):("工人","北边关口外就是１９号道路。"),(25,38):("女孩","看见那盏灯了吗？从灯旁边往西走，就是宝可梦中心。")})


@district("b2","aspertia_lookout","pavers","promenade",yards=False)
def overlook(p):
    from .lookout_park import town_plane
    town_plane(p)
    p.data["unova_staging"]={"u2_first_battle":{"story":[4,5],"guest1":[2,6],
        "lines":{"guest1":"我和伙伴在旁边等你。先去白露那儿选好一起旅行的伙伴吧。"}}}
    p.lane(2,(6,9),(5,9),(3,9),(3,6),(5,6))
    p.existing((0,0,6,8))
    terrace_view(p)
    p.warps[0]["to"]["at"]=[5,10]
    p.linking([(5,9),(3,9),(4,6)])


@district("b2","floccesy")
def mill(p):
    from .pastures import hillside
    hillside(p)
    # The west mill stands in a planted court with a road on three sides.
    p.lane(3,(0,55),(17,55),(17,23),(31,22))
    p.lane(3,(17,55),(27,55))
    p.lane(2,(20,53),(20,55))
    p.lane(2,(17,45),(6,45),(6,32),(17,32))
    p.lane(2,(17,45),(28,45),(28,39),(19,39))
    p.lane(2,(11,21),(11,28),(17,28))
    p.lane(2,(11,23),(14,23),(14,8),(21,8),(21,2))
    pads(p,(9,53),(21,53),(26,53),(11,21),mat="cocoa")
    p.paving((6,45,28,55),(8,20,13,25),(17,20,25,25),(15,31,18,44))
    p.box("sandstone",(7,51,11,53),(19,50,28,53))
    p.oval("meadow",(19,34,27,43),(9,24,12,31))
    p.existing((6,32,15,44),(15,29,18,30),(18,31,27,33),(19,26,26,28))
    p.paving((11,22,15,28),(15,31,18,44),(17,32,20,36),(16,19,25,24))
    p.bed("rose",(10,26,10,27),(18,33,18,36))
    blend(p,[("73cda4 decd83 abab79 a4c3c9 d5b46a 7b7b7b 91928c","lawn",6,18,24,30)])
    rail(p,"fence",(19,48,22,48),(25,48,28,48))
    row(p,"lantern",(7,54),(12,53),(23,53),(29,53),(12,26),(20,23))
    p.bed("iris",(7,46,10,47),(12,46,14,47),(19,46,26,47),(12,21,13,22))
    p.bed("mix",(6,50,6,53),(13,51,14,53),(19,54,20,54),(23,54,24,54),(18,21,21,21),
          (19,40,20,42),(24,40,25,42),(26,42,28,43))
    p.linking([(1,55),(9,54),(26,54),(21,54),(17,45),(11,22),(21,3),(30,22)])
    neighbors(p,{(9,42):("看花的女孩","听，那是风车的声音。过了北边的台阶，就到阿戴克先生家了。"),
        (16,21):("老人","从这里向东去２０号道路。要往牧场，就在岔路口往北转。"),
        (23,43):("农夫","风车东边这片空地是我每天晾干草的地方。")})


@district("b2","virbank","pavers","slate",yards=False)
def foundry(p):
    foundry_channel(p)
    p.data["unova_staging"]={
        "u2_port":{"story":[46,31],"guest1":[44,30],"guest2":[49,30],
                   "lines":{"guest1":"阿修在桥头拦住了他们。你跟着他，我守着这边！"}},
        "u2_ferry":{"story":[19,11],"guest1":[22,11],
                    "lines":{"guest1":"船长回来了。去西边跟他说一声就能出发。"}}}
    next(w for w in p.warps if w["at"]==[20,10])["to"].update(at=[20,32],arrival_from=[20,31],facing="down")
    for x,y in [(36,7),(40,27)]:frontage_at(p,x,y,"port_wing",24)
    frontage_at(p,36,26,"club")
    frontage_at(p,33,27,"loft")
    # Keep the quays visible at both bridge abutments. Reserve the crossing
    # from the Pokemon Center to the boarding desk for the captain event.
    p.lane(3,(2,11),(45,11),(45,30),(4,30))
    p.lane(3,(18,11),(18,31))
    p.lane(3,(24,0),(24,11))
    p.lane(2,(1,10),(3,10))
    p.lane(2,(45,30),(63,30))
    pads(p,(1,10),(18,8),(32,8),(9,28),(33,28),(50,28),(36,27))
    p.lane(2,(20,10),(20,12))
    # Patch the underlying road tones only. Pavement does not cross the
    # open stretches of water, the cranes or the mooring ropes.
    finish(p,{"525252 414139":"slate","abacac 91928c":"pavers"},finish_walk=False)
    zebra(p,(23,10,3,True),(43,28,3,False),(17,26,3,True))
    drain(p,(7,10),(27,12),(29,29),(40,12),(17,22),(46,16))
    row(p,"lantern",(16,9),(22,9),(30,9),(39,9),(8,28),(11,28),(35,28),(38,28),(48,28),(52,28))
    notice(p,21,9,"立涌港  ·  蓝色船锚是去飞云市的登船点。要去工业区，沿桥一直往南走。")
    p.depth.append(anchor_mark(20,10))
    p.linking([(2,10),(18,9),(20,11),(24,1),(32,9),(45,17),(50,29),(62,30),(36,28),(33,29),(18,30),(9,29)])


def anchor_mark(x,y):
    def anchor(pic):
        from PIL import ImageDraw
        d=ImageDraw.Draw(pic)
        u=x*16+8
        v=y*16+8
        d.ellipse((u-8,v-8,u+7,v+7),fill="#44678b",outline="#344759")
        d.ellipse((u-2,v-6,u+1,v-3),outline="#f5efd5")
        d.line((u,v-3,u,v+4),fill="#f5efd5",width=2)
        d.line((u-3,v-2,u+3,v-2),fill="#f5efd5")
        d.line([(u-5,v),(u-4,v+3),(u,v+5),(u+4,v+3),(u+5,v)],fill="#f5efd5",width=2)
    return anchor


@district("b2","film",base="pavers",path="promenade",yards=False)
def stars(p):
    from .studio import star
    from PIL import ImageDraw
    # A projection reel for the theatre and a red carpet for the soundstage.
    # Retain the original gate, film sets, monorail and fountain.
    p.lane(3,(30,60),(31,46),(31,31),(26,31),(26,23),(19,23),(19,20))
    p.lane(3,(26,23),(40,23),(44,21),(44,18))
    p.lane(2,(31,31),(36,31),(36,22))
    p.lane(2,(26,23),(7,23),(7,17))
    p.lane(3,(31,23),(31,9))
    p.lane(2,(11,31),(51,31))
    p.existing((0,24,63,63),(27,0,63,23))
    p.paving((13,9,25,20),(10,12,13,17),(8,19,13,21))
    p.box("rose",(13,13,25,20))
    shop(p,"premiere",19,20,depth=4,mat="rose")
    row(p,"lantern",(12,20),(26,20),(15,22),(23,22))
    row(p,"planter_compact",(16,20),(22,20))
    pads(p,(44,18),mat="rose")
    from .studio import forecourt
    forecourt(p)
    def walk(pic):
        d=ImageDraw.Draw(pic)
        # Names give way to five-pointed brass inserts at field scale.
        for x in (10,13,16,19,22,25):
            u=x*16+8
            v=23*16+8
            d.rectangle((u-12,v-12,u+11,v+11),fill="#8a5e68",outline="#604763")
            d.rectangle((u-11,v-11,u+10,v+10),outline="#e8b37b")
            star(d,u,v,9,"#ffdb84","#a36147")
    p.depth.append(walk)
    p.linking([(30,59),(31,32),(19,21),(44,19),(31,10),(8,23)])
    neighbors(p,{(6,18):("老影迷","我专门为了今天的首映过来的。看到银色胶卷了吗？放映厅就在那儿。"),
                 (7,22):("工作人员","放映厅在西边，摄影棚在东边。拍好的作品可以在这儿回看。")})


@district("b2","pwt","pavers","quay",yards=False)
def tournament(p):
    p.counter((25,17))
    # The source scene used the same direction mark for Cheren and
    # Hugh, also the player's exit when leaving the arena. Stage the
    # three guests on either side of the visible two-tile approach.
    p.data["unova_staging"]={"u2_pwt":{"story":[38,20],"guest1":[35,20],"guest2":[40,20]}}
    # The north water connection is a genuine surf edge, not a promenade.
    p.lane(3,(37,17),(37,51))
    p.lane(3,(16,8),(16,21),(55,21))
    p.lane(2,(16,21),(7,21),(7,25))
    p.lane(2,(37,46),(39,46))
    # The four openings are usable across the actual, one-tile counter.
    # Mark their front approach. The staff cells behind it are not a path.
    p.lane(2,(18,22),(55,22))
    p.linking([(16,21),(21,23),(28,23),(37,22),(46,23),(53,23)])
    def counter(pic):
        from PIL import ImageDraw
        d=ImageDraw.Draw(pic)
        for x,tint in [(21,"#83d4c1"),(28,"#ec977a"),(46,"#ffdb84"),(53,"#9dc4f4")]:
            u=x*16+8;b=24*16
            for yy,dy in ((b-3,1),(27*16+3,-1)):
                d.rounded_rectangle((u-12,yy-3,u+12,yy+3),2,fill=tint,outline="#3f4a69")
                d.line((u-4,yy-dy*2,u,yy+dy*2,u+4,yy-dy*2),fill="#484261",width=2)
            d.rectangle((u-19,b+2,u+18,b+9),fill=tint,outline="#414463")
            d.line((u-18,b+3,u+17,b+3),fill="#fffae1")
    p.depth.append(counter)
    p.existing((0,0,63,63))
    p.doormat(37,17,"slate")
    p.doormat(16,8,"slate")
    from .avenues import enter
    enter(p,[(16,8)])
    from .moorings import vessel
    vessel(p,0,41,36,[(39,46)])
    p.depth.append(anchor_mark(37,33))
    p.linking([(37,18),(16,9),(7,24),(37,24),(38,46)])
    notice(p,35,33,"南码头  ·  沿木栈桥一直走。东侧栈桥的蓝锚连着登船梯，西边是观赛船。")
    neighbors(p,{(51,23):("参赛者","报名处在中央那座蓝色屋顶的圆形场馆里。"),
                 (44,23):("观众","东边两个摊位专教初始伙伴。黄牌是究极招式，蓝牌是誓约招式。"),
                 (25,16):("陪练","西边摊位的绿牌是回忆招式，红牌是遗忘。隔着柜台打声招呼就行。"),
                 (22,11):("水手","带上心之鳞片，能请绿牌摊位的老师帮忙。"),
                 (46,16):("选手","我正和最初的伙伴一起练习，今天准备挑战锦标赛。"),
                 (51,17):("选手","同一个伙伴，和谁搭档也很重要。"),
                 (51,5):("钓客","沿水边走，别急着下水，先看看岸边有没有路。"),
                 (57,19):("维修工","我从码头一路检查到这里，四个摊位都亮灯啦。")})


def foundry_channel(p):
    """The west canal continues beneath the road. The upper rails and
    lower bank are different levels, including on a mid-span reload."""
    from .tiles import surface,speckle
    from .native import coords
    from PIL import ImageDraw
    for y in (8,9,13):
        for x in range(10,13):
            p.wet[y,x]=True
            p.fixed[y,x]=False
            p.dry[y,x]=False
            p.hard.add((x,y))
    z=np.zeros_like(p.fixed,dtype=int)
    z[p.wet]=2
    z[10:13,9:14]=4
    z[10:13,10:13]=15
    p.data["physics"].update(elevation=z.tolist(),water=p.wet.astype(int).tolist(),
                             collision=p.fixed.astype(int).tolist())
    p.art["overpass"]={"lower":2,"upper":4,"deck":[128,128,112,112],
        "underlay":"res://assets/street_layers/"+p.id+"-vault.png",
        "arches":[[10,12,10,12,False]],"wet_columns":[10,11,12],
        "stacked_actors":True,"creek":True}
    p.data["street_plan"]=1
    p.lane(2,(11,21),(16,21),(18,21))
    p.lane(1,(12,5),(13,5),(13,3),(9,3),(9,1),(13,1))
    p.sail((11,21),(11,18),(11,12),(11,9),(11,6),(12,5))
    p.linking([(12,5),(13,3),(9,3),(9,1),(13,1)])
    notice(p,9,20,"西运河　从木梯下水，沿着桥洞向北游。旧仓库旁的折梯可以登上岸。")
    def paint(pic):
        d=ImageDraw.Draw(pic)
        dock_channel(pic,p)
        for y in (9,13):
            v=y*16+(14 if y==9 else 0)
            for x in (9,13):
                a=x*16
                d.rectangle((a,y*16,a+15,y*16+15),fill="#906f5c",outline="#473c4c")
                for j in (2,8):
                    d.line((a+1,16*y+j,a+14,16*y+j),fill="#c5ab84",width=2)
                    d.line((a+1,16*y+j+4,a+14,16*y+j+4),fill="#6a4f58")
            d.rectangle((147,v-3,221,v+3),fill="#4e586c",outline="#303850")
            d.line((148,v-2,220,v-2),fill="#afcad1")
            for x in range(151,221,16):
                d.rectangle((x,v-6,x+3,v+4),fill="#839ca7",outline="#304456")
                d.point((x+1,v-5),fill="#fff5be")
        for x,y in [(11,21),(11,5)]:
            a=x*16;v=y*16
            d.rectangle((a,v,a+31,v+15),fill="#6a5243",outline="#433e4b")
            for j in (1,5,9,13):d.line((a+1,v+j,a+30,v+j),fill="#ddb080",width=2)
            for j in (4,26):d.line((a+j,v,a+j,v+15),fill="#735447",width=2)
        for x,y in ((13,4),(9,2)):
            for j in range(0,16,4):
                a=x*16;v=y*16+j
                d.rectangle((a,v,a+15,v+3),fill="#858997",outline="#565867")
                d.line((a+1,v,a+14,v),fill="#ede7c9")
    p.depth.append(paint)

def dock_channel(pic,p):
    """Harbour water follows the wharf outline. Berths at the west and
    east face are solid only under the hulls and mooring bollards."""
    from PIL import ImageDraw
    from .tiles import surface,speckle
    from .plan import cells
    d=ImageDraw.Draw(pic)
    deck=cells(3,14,8,14)|cells(14,14,16,14)|cells(2,21,16,21)|cells(21,14,21,14)
    deck|=cells(28,14,42,14)|cells(28,21,42,21)
    harbour=cells(3,15,9,20)|cells(32,16,38,20)
    shores=cells(21,15,21,28)|cells(27,14,27,28)|cells(28,15,42,15)|cells(28,20,42,20)
    shores|=cells(16,15,16,20)|cells(20,15,20,20)|cells(29,22,31,22)
    shores|=cells(16,13,16,14)|cells(14,13,15,13)|cells(26,13,27,13)
    shores|=cells(8,22,16,22)|cells(29,22,41,22)
    for j in range(23,26):
        for i in range(29,42):
            pic.paste(surface("pavers",speckle(i,j)%7),(16*i,16*j))
    for i in (2,16,20,27,43):
        for j in range(15,21):
            if p.wet[j,i] or (i,j) in deck:continue
            pic.paste(surface("quay",speckle(i,j)%4),(i*16,16*j))
    # Closed berths have a separate wake. The two bow shapes also
    # provide a natural boundary for Surf.
    for x,y in sorted(deck|harbour|shores|cells(9,14,15,20)|cells(9,6,13,9)|cells(22,14,26,28)
                       |cells(27,16,42,19)|cells(21,15,21,20)|cells(14,21,16,21)|cells(10,13,12,13)):
        u=x*16;v=y*16
        if (x,y) in deck:
            pic.paste(surface("plank",speckle(x,y)%5),(u,v))
            d.line((u,v,u+15,v),fill="#57454a",width=2)
            d.line((u,v+15,u+15,v+15),fill="#57454a")
        elif p.wet[y,x] or (x,y) in harbour:
            pic.paste(surface("canal",speckle(x,y)%8),(u,v))
        else:
            pic.paste(surface("quay",speckle(x,y)%4),(u,v))
            if (x,y) in shores:continue
            d.rectangle((u,v,u+15,v+15),outline="#526577")
            for a in (3,12):
                for b in (3,12):d.rectangle((u+a,v+b,u+a+1,v+b+1),fill="#536984")
    for x,y in zip(*np.nonzero(p.wet.T)):
        if x>42:continue
        u=int(x)*16;v=int(y)*16
        for side,j in ((-1,0),(1,15)):
            if p.wet[y,x+side] or (x+side,y) in harbour:continue
            d.line((u+j,v,u+j,v+15),fill="#344765",width=2)
            d.line((u+j-side*2,v+4,u+j-side*2,v+12),fill="#8bc4d3")
    for x,y in [(6,18),(35,18)]:
        u=x*16+7;v=y*16+3
        navy="#294762";hull="#36687d";white="#ffefce"
        d.ellipse((u-54,v-29,u+54,v+29),fill="#3c6d8d")
        d.rounded_rectangle((u-54,v-23,u+54,v+21),17,fill=navy,outline="#263752",width=2)
        d.rounded_rectangle((u-54,v-28,u+54,v+16),17,fill=white,outline="#263752",width=2)
        d.rounded_rectangle((u-50,v-24,u+50,v+12),13,fill=hull,outline=navy)
        d.rounded_rectangle((u-47,v-21,u+47,v+9),11,fill="#cba572",outline=white)
        for j in range(-17,8,5):d.line((u-42,v+j,u+42,v+j),fill="#aa8059")
        for j in (-40,-32,-24,-16,-8,0,8,16,24,32,40):
            d.ellipse((u+j-1,v+16,u+j+2,v+19),fill="#102842",outline=hull)
        d.rectangle((u-23,v-37,u+14,v+4),fill=white,outline=navy)
        for j in (-20,-12,-4,4):
            d.rectangle((u+j,v-15,u+j+6,v-6),fill="#406983",outline=navy)
            d.line((u+j+1,v-14,u+j+5,v-14),fill="#88c8c9")
        d.rounded_rectangle((u-24,v-40,u+16,v-19),3,fill="#c05742" if x<14 else "#407781",outline=navy)
        d.line((u-21,v-38,u+13,v-38),fill=white)
        for j in (18,30):
            for k in (-19,-7):
                d.rectangle((u+j,v+k,u+j+10,v+k+10),fill="#a3704b",outline=navy)
                d.line((u+j+1,v+k+1,u+j+9,v+k+9),fill="#e6ba7f",width=2)
                d.line((u+j+1,v+k+9,u+j+9,v+k+1),fill="#e6ba7f",width=2)
        d.line((u-14,v-33,u-14,v-50),fill=navy,width=2)
        d.polygon([(u-13,v-50),(u-3,v-47),(u-13,v-44)],fill=white,outline="#724657")
        for side in (-1,1):
            a=u+side*40
            d.line((a,v+12,a+side*7,v+30),fill="#755543",width=2)
            d.ellipse((a+side*7-4,v+28,a+side*7+4,v+34),fill="#b4b6af",outline=navy)
    for x in (5,36):
        a=x*16
        bottom=21*16
        d.rectangle((a,bottom-27,a+16,bottom+1),fill="#8a6758",outline="#4c4053")
        for j in range(7):d.line((a+1,bottom-26+j*4,a+15,bottom-26+j*4),fill="#dbad6e")
    # Stepped quay leads round to the northern lookout.
    for x,y in sorted(cells(9,1,13,1)|cells(9,3,13,3)|cells(10,5,13,5)):
        pic.paste(surface("quay",speckle(x,y)%6),(x*16,y*16))
