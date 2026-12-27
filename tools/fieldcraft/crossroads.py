"""The old railway, research hill, riverside wood and two bridge terminals."""
from PIL import ImageDraw,Image
from scipy import ndimage
import numpy as np
from .districts import district,fixture,local,shop,retire,notice,rail,building
from .riverways import mark,checkpoint
from .pastures import patch
from .native import coords
from .promenades import stairs
from .foothills import uplands
from .highlands import boardwalk
from .tidepools import tidegrass
from .trailers import truck
from .habitation import (each,init,carpet,wood,cabinet,clock,doormat,track,trim_room,
                         PALETTES,furnish,footprints,exhibit,conversation,leaf,casement,INK,PALE)
from .plan import cells
from .tiles import sprite,speckle,surface


@district("bw b2","15")
def weald(p):
    retire(p,"c75518af","456ca4f8")
    # A stair descends from the high road into the research camp. The east
    # return to the bridge passes two staggered one-way ledges and a pit.
    land=patch(p,(7,19,11,19),(8,15,20,22),(10,13,16,16),(12,11,15,13),(8,11,10,15),(13,11,16,14),
        (8,10,17,11),(10,9,16,10),(13,7,16,9),(15,5,16,7),
        (10,21,15,23),(12,22,16,26),(15,25,23,26),(18,19,20,20),
        (18,12,21,18),(19,10,27,12),(21,9,23,12),(23,4,24,9),(22,5,25,7),
        (27,9,37,12),(29,8,35,14),(28,12,34,15),(34,10,53,12),
        (39,5,44,12),(40,4,42,6),(40,12,44,14),
        (23,12,24,16),(24,15,26,18),(25,17,26,21),(25,20,29,22),
        (26,21,37,22),(34,22,40,25),(35,24,39,25),
        (22,25,29,28),(19,24,29,27),(25,24,31,24),(31,25,32,28),
        (34,25,35,28),(36,24,43,26),(37,25,42,27),
        (43,13,44,17),(42,16,43,19),(40,18,41,21),(40,20,46,21),
        (43,20,45,22),(44,20,47,22),(39,21,41,23),(41,22,41,24),
        (42,23,46,25),(45,23,48,27),(44,21,46,23),
        (50,9,56,13),(53,7,56,10),(51,13,53,21),(49,15,51,16),(47,15,48,16),
        (55,10,57,10),(48,19,50,23),(47,22,53,23),
        (49,24,53,26),(51,25,52,28),(53,26,56,28),(50,24,53,26),
        (52,22,54,22),(54,25,54,26))
    # The holes remain barriers until filled. Leave enough elbow room
    # to get behind the rock again after each change of direction.
    mark(land,True,(42,17,44,21),(41,20,45,21),(43,20,46,22),
         (48,24,54,25),(53,25,54,27),(52,26,56,27))
    mark(land,False,(42,22,43,22),(35,25,35,25),(32,24,33,24),
         (43,16,44,16),(44,17,44,17),(12,13,17,14),(11,12,11,14))
    mark(land,True,(43,13,43,17),(34,25,36,25),(43,20,43,22))
    # Keep the turning tile; no shortcut from the first rock into a pit.
    rock=patch(p,(6,0,55,17),(16,14,51,22),(31,14,59,31),
               (5,23,11,28),(18,23,23,24),(14,27,29,31))
    grove=patch(p,(7,5,13,8),(18,0,22,4),(21,0,28,3),(36,0,46,2),
                (48,1,54,6),(51,3,59,7),(39,15,41,17))
    grass=patch(p,(7,9,12,11),(6,13,11,14),(16,7,19,10),(22,5,25,7),
        (39,5,44,9),(40,12,42,14),(24,18,26,21),(25,20,28,21),
        (19,24,24,28),(23,26,27,28),(28,26,28,27),(34,23,41,26),(36,24,41,27),
        (45,19,49,21),(47,22,50,25),(45,24,49,26),(45,26,47,27),(48,15,50,16))
    deep=patch(p,(40,5,42,7),(22,26,25,28),(35,24,38,26),(46,24,49,25))
    uplands(p,land,np.zeros_like(land),grass,deep,rock&~grove)
    p.land[p.dry&patch(p,(40,15,46,22),(50,17,57,29))]="dust"
    p.lane(3,(7,19),(19,19),(19,11),(31,11),(43,11),(53,11),(53,10),(57,10))
    p.lane(2,(15,15),(15,19))
    p.lane(2,(23,11),(23,5))
    p.square("promenade",(27,10,36,12),(30,9,34,13))
    p.lane(2,(41,11),(41,5),(43,5))
    p.lane(2,(43,12),(43,17),(42,17),(42,20),(45,20),(45,22),(51,22))
    p.lane(2,(52,10),(52,20),(51,20),(51,22),(51,25),(54,25),(54,27))
    p.lane(2,(23,12),(23,15),(25,15),(25,22),(36,22),(36,24),(43,24),(45,23),(46,23))
    p.lane(2,(13,19),(13,25),(25,25),(28,26),(29,26))
    p.lane(2,(31,25),(31,28))
    p.square("trail",(25,22,30,22),(25,24,29,24),(29,25,29,28),(34,25,34,28))
    stairs(p,18,21,13,16)
    stairs(p,51,53,17,18)
    checkpoint(p,7,19,"left",1)
    checkpoint(p,57,10,"right",2)
    truck(p,15,15,False)
    shop(p,"tram_works",32,9,depth=2,width=6)
    p.square("promenade",(31,9,33,12))
    stairs(p,8,10,12,14)
    p.lane(2,(9,19),(9,10),(15,10),(15,6))
    rail(p,"fence",(27,16,29,16),(33,16,35,16),(45,12,48,12))
    p.bed("mix",(17,16,17,17),(9,20,11,21))
    p.bed("iris",(8,15,10,17),(13,21,14,22),(28,13,34,14))
    p.bed("rose",(29,9,30,9),(34,9,35,9),(18,13,18,13),(54,11,56,12))
    tidegrass(p,(21,13,23,15),(25,5,26,9),(24,18,24,21),(15,22,19,24),
              (38,15,40,19),(45,15,48,17),(53,22,56,25),(35,17,36,19))
    notice(p,27,9,"宝可传送工厂　西边下阶梯去奇幻桥，东边通往黑色市与白色森林一带。")
    notice(p,12,23,"下层是单向石坎。越过第一道后，可以在中间的窄台上歇脚。")
    local(p,36,10,"研究员","工厂的仪器怕沙尘，货车只能停在西边的平地。",73)
    p.linking([(8,19),(15,16),(19,15),(23,5),(32,10),(43,5),(56,10),(52,19)])
    p.linking([(8,19),(9,11),(15,6)])
    p.linking([(8,19),(13,25),(29,26)])
    p.linking([(23,12),(25,20),(29,22)])
    p.linking([(31,25),(31,27)])



@district("bw b2","16")
def wild_edge(p):
    retire(p,"004353d2","c75518af","d32ced9d")
    # A single street comes out of the entertainment district. The
    # unpaved upper trail passes the cut tree, never the downhill ledge.
    land=patch(p,(6,21,9,21),(7,20,11,23),(7,15,21,19),(11,19,21,24),(15,18,21,19),
        (17,23,21,29),(19,25,53,29),(48,19,53,27),(49,12,54,21),
        (54,15,55,16),(46,10,54,11),(43,7,46,12),
        (43,4,44,8),(42,10,45,18),(40,16,45,17),
        (34,16,37,18),(32,18,41,19),(32,19,39,21),(34,20,35,26),
        (23,24,28,26),(25,14,27,24),(27,13,30,15),(27,10,32,13),
        (31,8,37,9),(35,0,36,6),(35,4,38,6),(37,5,38,9),
        (31,9,32,12),(26,9,28,10),(25,4,26,8),(25,4,28,5),
        (27,2,28,3),(26,6,26,8),(24,14,25,19),(23,19,24,23),
        (24,11,25,15),(23,14,23,16),(27,15,28,20),(28,19,29,21))
    # Keep the cut-tree approach one cell wide on its uphill side.
    mark(land,False,(25,9,25,10),(26,10,26,10),(25,8,25,8))
    # A parcel of scrub under the freight fence makes the high and low
    # passages visibly different even before the path turns the corner.
    grass=patch(p,(22,12,25,16),(23,14,27,21),(27,10,29,13),
        (27,17,29,22),(25,5,27,7),(32,16,36,19),(33,17,38,18),
        (37,19,39,21),(40,16,41,18),(42,13,45,17),(43,6,46,9),
        (45,10,47,11),(23,23,25,24),(37,7,38,9))
    deep=patch(p,(24,16,26,19),(27,18,28,20),(32,18,34,20),(37,19,39,21),
                (43,12,44,15),(43,6,44,8),(26,5,27,6))
    stone=patch(p,(21,9,23,13),(38,0,44,5),(47,6,54,10),
        (30,18,33,23),(36,20,40,22),(38,14,41,15),(39,6,40,11))
    uplands(p,land,np.zeros_like(land),grass,deep,stone)
    # One back elevation for the buildings west of the grove. The old
    # facades were tall enough to cover the path and the exit behind them.
    for x,key in [(10,"westwing"),(18,"rowan")]:
        fixture(p,building(key),x,16,depth=2)
    p.land[15:18,7:22]="promenade"
    checkpoint(p,6,21,"left")
    checkpoint(p,55,15,"right",1)
    p.lane(3,(6,21),(19,21),(19,27),(51,27),(51,15),(55,15))
    p.square("promenade",(7,20,15,22),(13,20,19,22))
    p.lane(2,(26,27),(26,15),(28,15),(28,12),(31,12),(31,8),
           (37,8),(37,4),(35,4),(35,0))
    p.lane(2,(28,12),(28,10),(26,10),(26,8),(25,8),(25,4),(27,4),(27,2))
    p.lane(2,(34,27),(34,18),(40,18),(40,16),(43,16),(43,10),
           (52,10),(52,15))
    p.lane(2,(43,10),(43,4))
    p.lane(2,(52,10),(54,10))
    rail(p,"white",(7,19,14,19),(7,17,11,17),(18,17,21,17),(8,24,13,24),(15,25,16,25),(17,30,24,30))
    rail(p,"fence",(21,24,22,24),(28,24,33,24),(36,24,41,24),(44,24,47,24),
         (47,14,47,20),(29,7,32,7))
    p.bed("rose",(9,23,13,24),(16,17,18,18),(42,23,46,23))
    p.bed("mix",(12,17,14,18),(15,23,17,24),(22,25,24,25),(30,25,32,25))
    p.bed("iris",(30,29,34,29),(37,29,42,29),(47,29,50,29),(53,18,54,20))
    fixture(p,"planter",16,19)
    fixture(p,"planter",20,19)
    p.lane(2,(18,18),(18,21),k="promenade")
    notice(p,21,22,"西　雷文市　　东　奇幻桥\n过篱笆后向北穿过长草，可到迷幻森林。")
    notice(p,30,9,"迷幻森林　往北。西边的灌木丛挡住了山路。")
    notice(p,36,0,"迷幻森林　往北走过树洞和小桥。\n听见瀑布声，说明已经接近林间空地了。")
    notice(p,30,25, "坡上有落石。把石头推入坑里，就能从这里登上山脊。")
    local(p,14,23,"骑车客","东边要拐个急弯。前面常有带孩子散步的人，我都会在弯前刹车。",48)
    p.linking([(7,21),(19,22),(26,26),(41,27),(51,18),(54,15)])
    p.linking([(26,26),(26,16),(28,11),(31,9),(35,1)])
    p.linking([(52,15),(54,10),(44,10),(43,4),(43,16),(35,18)])



@each([385])
def clearing(p):
    from .pastures import spillway,reeds,timber
    late=p.region=="b2"
    # The old camper's turn-off ends in a meadow after two years. The
    # southern grass, landing and falls use identical coordinates in both.
    land=patch(p,(10,50,15,51),(12,51,12,52),(11,46,13,50),
        (9,40,17,46),(8,35,12,39),(9,32,13,37),(10,31,17,38),
        (8,42,8,45),(12,29,19,32),(15,28,21,31),(19,33,24,37),(19,38,20,40),
        (19,39,20,46),(19,43,20,46),(24,43,27,49),(21,50,26,52),
        (25,47,28,50),(20,50,25,50),(23,50,27,51),(15,44,17,45))
    mark(land,False,(11,39,17,39),(11,40,13,41),(13,42,13,43),(16,41,17,42))
    mark(land,True,(12,41,12,41),(12,42,12,43),(14,40,17,40))
    wet=patch(p,(5,47,10,49),(7,46,9,46),(11,47,21,49),(15,47,18,50),
        (21,43,23,49),(22,39,25,41),(21,40,22,42),(22,41,23,44))
    mark(wet,False,(11,47,13,49),(24,43,25,44),(21,42,21,44),(15,50,15,50))
    rock=patch(p,(12,40,14,42),(18,31,18,46),(21,37,25,46),(26,39,28,42),(19,47,20,49))
    mark(land,False,(11,39,13,41),(21,42,21,46))
    mark(land,True,(12,41,12,42))
    grass=patch(p,(8,33,12,37),(11,32,15,33),(8,38,10,40),(13,34,15,37),
        (15,36,17,38),(8,41,12,44),(14,40,16,43),(13,43,15,45),
        (19,33,21,39),(22,34,24,38),(19,41,20,44),
        (24,43,27,48),(26,46,28,49),(21,50,25,52))
    deep=patch(p,(9,35,11,38),(14,34,16,37),(14,40,15,42),(22,34,24,37),
               (24,44,26,46),(22,51,25,52))
    if late:
        mark(land,True,(5,10,9,13),(8,11,23,15),(2,14,29,16),(4,16,9,21),
             (8,16,25,19),(23,11,24,17),(20,10,23,11),(26,14,27,19),
             (7,19,17,23),(17,18,26,22),(4,21,26,26),(6,25,23,28),(12,27,17,31),
             (9,13,12,19),(25,17,29,17),(15,10,17,12))
        mark(land,False,(10,18,11,20),(5,23,6,23),(10,23,11,24),
             (19,14,20,16),(18,16,19,17),(20,21,22,22),(14,26,15,27))
        mark(grass,True,(3,14,7,16),(5,16,7,19),(8,21,9,24),
             (11,11,13,13),(21,11,22,14),(23,13,26,15),
             (19,19,21,20),(16,28,20,30),(9,26,11,28),(23,23,26,25))
    else:
        mark(land,True,(10,17,19,19),(14,17,18,22),(10,19,12,22),
             (12,20,14,24),(12,23,22,26),(13,26,20,30),(18,22,21,24),
             (19,14,20,22),(10,18,12,19),(9,19,10,20),(7,21,10,23))
        mark(grass,True,(7,22,10,23),(18,24,21,26),(13,27,14,29),(11,31,14,32))
    uplands(p,land,wet,grass,deep,rock)
    from .relic import start
    start(p,(12,51))
    p.rural=True
    p.lane(3,(12,52),(12,46),(10,45),(10,36),(12,34),(12,32),(15,31))
    p.lane(2,(12,46),(15,46),(15,40))
    p.lane(2,(15,31),(16,32),(16,38))
    p.lane(2,(16,31),(19,31),(19,33),(23,33),(23,37))
    p.lane(2,(19,33),(19,46))
    p.lane(2,(24,46),(24,49),(22,50),(22,51))
    p.lane(2,(24,48),(27,48))
    p.lane(2,(12,43),(12,41))
    boardwalk(p,[(11,13,47,49,True)],deck=(10,45,5,7))
    spillway(p,22,42,23,44)
    reeds(p,(10,46),(17,46),(20,46),(25,49))
    if late:
        # A second route behind the middle grove, with an overgrown site
        # where the caravan stood and two fixed trainers on either side.
        p.lane(2,(14,31),(12,28),(12,25),(13,22),(9,21),(8,20),(8,14),(6,14),(6,11))
        p.lane(2,(8,14),(15,14),(15,19),(13,22))
        p.lane(2,(15,19),(22,19),(23,18),(25,18),(25,15),(28,15),(28,14))
        p.lane(2,(23,18),(23,23),(18,24),(18,31))
        p.lane(2,(7,21),(7,24),(6,24))
        p.lane(2,(7,24),(12,25))
        p.bed("iris",(8,11,10,13),(23,17,24,18),(22,24,24,26),(10,20,12,23))
        p.bed("rose",(13,15,14,17),(17,15,18,17),(23,11,24,12),(16,16,17,17))
        p.bed("mix",(9,15,10,17),(13,18,15,19),(7,26,9,27),(19,26,21,28))
        fixture(p,"tree",12,17,depth=2)
        notice(p,14,17,"林间休息地　草里还留着两道很深的车辙。")
        p.linking([(12,51),(12,27),(6,24),(6,11),(15,15),(18,24),(28,14)])
    else:
        truck(p,16,17,False)
        p.lane(2,(16,18),(16,21),(13,21),(13,24),(16,24),(16,31))
        p.lane(2,(10,18),(16,18))
        p.bed("mix",(10,19,12,21),(18,18,20,20),(15,25,17,26))
        p.linking([(12,51),(13,23),(15,18)])
    p.bed("iris",(14,30,16,32),(10,45,12,46),(19,37,20,40))
    p.bed("mix",(14,50,15,51),(10,50,10,51),(16,44,17,46),(20,44,20,46))
    p.depth.append(lambda pic:timber(pic,12,53,True))
    if late:
        def abandoned(pic):
            d=ImageDraw.Draw(pic)
            # Traces rather than an intact concrete pad, around the new
            # tree. The twin ruts run south from the two old wheel marks.
            for x,y in [(218,257),(232,254),(279,268),(269,261),(268,251),(289,256)]:
                d.polygon([(x-6,y-1),(x-3,y-3),(x+6,y-3),(x+4,y+1),(x-3,y+1)],fill="#acb783")
                d.line((x-3,y-3,x+5,y-3,x+4,y-1),fill="#d7cea3")
            for x in (13,16):
                for y in range(18*16+5,21*16):
                    z=speckle(y,x,16)
                    if z%6>4:continue
                    u=16*x+5+((y-293)//6)
                    d.line((u,y,u+2,y),fill=("#b39060","#a68755","#a0a76c")[z%3])
                    if y%4==0:d.line((u-1,y,u+3,y-1),fill="#a4ad61")
                    if z%5==0:d.point((u+3,y),fill="#f9e097")
        p.depth.append(abandoned)
    p.linking([(12,51),(10,41),(12,35),(16,33),(16,38)])
    p.linking([(12,51),(16,46),(15,40)])
    p.linking([(24,46),(27,48),(22,51)])
    p.sail((12,46),(9,48),(6,48),(17,48),(22,48),(23,46),(24,46))



@each([382,386],[382])
def little_van(p):
    woodlands=p.id.endswith("386")
    p.data["name"]="迷幻森林·林中营车" if woodlands else "十五号道路·调查车"
    theme=PALETTES[4 if woodlands else 2]
    pieces=[("chart" if woodlands else "work",1,2,3),
            ("stove" if woodlands else "books",6,2,3),("sofa",1,4,2 if woodlands else 1),("leaf",8,4)]
    init(p,(5,4),(0,0,10,6),cells(1,2,8,4)|cells(4,5,6,5),wall=footprints(pieces),
         anchors=[(5,3),(4,3),(6,3),(3,3),(2,3),(3,4)])
    exhibit(p,2,2,"地图的南面画着一条小溪，溪边用铅笔记着瀑布的高度。" if woodlands else
            "路线记录上标出了两块石头。东侧那块要先推到下方，再调头往右。")
    conversation(p,[("住客","外面很安静。我在车里都能听见溪水拍打桥墩。") if woodlands else
                    ("调查员","看到东边石坑了吗？要是推错了，离开这段山路再回来试试。")])
    p.linking([(4,4),(2,3),(6,3),(7,4),(6,4)])
    def inside(pic):
        d=trim_room(pic,1,2,8,4,theme,windows=[(4,2)])
        carpet(d,(4,4,6,4),theme,2)
        furnish(d,theme,pieces)
        from .concourse import van
        van(d,woodlands)
        doormat(d,4,5,3,theme)
    p.depth.append(inside)


def coil(d,x,y,tint):
    """Insulated glass and copper winding. The narrow viewing window
    exposes the specimen plate, with a conduit on the rear wall."""
    u,v=x*16+8,y*16+14
    d.rounded_rectangle((u-24,v-39,u+24,v),6,fill="#465779",outline=INK,width=2)
    d.rectangle((u-22,v-16,u+21,v-5),fill="#93aaba",outline=INK)
    d.ellipse((u-21,v-22,u+21,v-10),fill="#9dd3d7",outline=INK)
    for a in (u-20,u+17):d.line((a,v-42,a,v-18),fill="#ece8bc",width=4)
    d.ellipse((u-14,v-24,u+14,v-14),fill="#516987",outline="#e6d595")
    d.rectangle((u-13,v-48,u+13,v-22),fill="#70c7d1",outline=INK)
    d.line((u-10,v-41,u-10,v-24),fill="#e0fff1",width=3)
    d.ellipse((u-7,v-33,u+7,v-21),fill=tint,outline=INK)
    d.ellipse((u-5,v-31,u-1,v-28),fill=PALE)
    for i in (0,4,8):
        d.rounded_rectangle((u-21,v-52+i,u+21,v-45+i),4,fill="#977155",outline=INK)
        d.line((u-18,v-51+i,u+17,v-51+i),fill="#f8da90",width=2)
    d.line((u-15,v-7,u-6,v-7),fill=tint,width=3)
    for i in (3,8,13):d.line((u+i,v-8,u+i,v-4),fill="#4e6583",width=2)


@each([381])
def laboratory(p):
    from .sanctuary import ring
    theme=PALETTES[2]
    left,right=3,16
    pieces=[("work",4,3,4),("work",12,3,4),("books",3,10,2),("books",3,11,2),
            ("work",6,12,2),("tv",12,10,3),("work",12,12,3),("chart",15,16,2),
            ("work",4,16,3),("sofa",5,21,3),("leaf",3,22),("leaf",16,22),
            ("sofa",13,21,3),("tank",15,5,2),("leaf",3,5)]
    coils=cells(4,6,6,7)|cells(13,6,15,7)
    wall=footprints(pieces)|coils
    room=cells(left,3,right,22)|cells(9,23,11,23)
    init(p,(10,21),(2,1,18,24),room,wall=wall)
    exhibit(p,5,7,"隔着厚厚的玻璃，可以看见金色的线圈一匝匝缠绕在管道外。")
    exhibit(p,13,12,"屏幕分成左右两列。左列显示发出的信号，右列记录接收时间。")
    exhibit(p,5,16,"值班表上写着，晚班要检查西边山谷的岩石。")
    p.linking([(9,22),(11,22),(10,19),(6,17),(5,8),(10,5),(13,8),(13,13),(15,17),(10,20)])
    def lab(pic):
        d=trim_room(pic,left,3,right,22,theme,floor="quay",windows=[(8,4)])
        for y in (9,18):
            for shift,c in enumerate((INK,"#ddb66d","#ffe8a9",INK)):
                d.line((48,y*16+shift,271,y*16+shift),fill=c)
        for a,b in [(3,8),(12,16)]:
            for j in range(10,18):
                for i in range(a,b+1):pic.paste(surface("slate",speckle(i,j,62)%6),(i*16,j*16))
            for j in [11,17]:
                for i in range(a*16+3,b*16+11,12):
                    d.line((i,j*16+1,i+4,j*16+1),fill="#a1d5d2",width=2)
        for a,step in [(91,1),(223,-1)]:
            for z,c in [(8,INK),(5,"#579ab2"),(2,"#a9ebda")]:
                d.line([(a,109),(a+step*12,109),(a+step*12,84),(159,84)],fill=c,width=z)
        for j in [14,16,18,20]:
            d.line((155,j*16+10,167,j*16+3,179,j*16+10),fill="#b4dedf",width=2)
        ring(d,166,98,29,23,INK,"#6683a9","#bceadc")
        furnish(d,theme,pieces)
        from . import concourse
        concourse.lab(d)
        for x in (5,14):coil(d,x,7,"#cb6653" if x==5 else "#eef388")
        clock(d,182,30)
        carpet(d,(9,21,11,22),theme,3)
        doormat(d,9,23,3,theme)
    p.depth.append(lab)



@each([380,384])
def aerial_lift(p):
    """Two dogleg concourses. A round lift badge joins a three-wide
    side entrance to the single northbound cabin on that same bank."""
    from .quays import medallion
    from .tubeline import roundel
    west=p.id.endswith("384")
    theme=PALETTES[1 if west else 5]
    x,y=(20,3) if west else (4,1)
    dx,dy=(1,9) if west else (23,7)
    arrive=2 if west else 22
    left,top,right,bottom=(2,4,23,13) if west else (1,2,22,11)
    p.data["name"]="奇幻桥·西岸升降厅" if west else "奇幻桥·东岸升降厅"
    fittings=([("leaf",2,4),("leaf",23,13),("work",6,6,4),("books",13,4,3),
              ("chart",17,4,2),("leaf",22,4),("sofa",18,12,3),
              ("tea",17,12,1),("sofa",2,12,3),("tv",9,13,3)] if west else
              [("leaf",1,2),("leaf",1,11),("leaf",22,11),("work",10,4,3),
               ("books",17,2,3),("chart",7,2,3),("leaf",21,2),
               ("sofa",3,10,3),("tea",7,10,1),("sofa",17,10,3)])
    room=cells(left,top,right,bottom)|cells(dx,dy-1,dx,dy+1)|{(x,y)}
    fixed=footprints(fittings)
    init(p,(4,9) if west else (20,7),(left-1,top-2,right+2,bottom+2),room,wall=fixed)
    p.linking([(arrive,dy-1),(arrive,dy+1),(x,dy),(x,y+1)])
    if west:
        exhibit(p,17,4,"门外是十六号道路。乘北边的升降机上桥，东岸有通往十五号道路的出口。")
        conversation(p,[("旅客","北面左数第二个窗子可以看见桥。"),("小朋友","我踮起脚，才看得见操作台上的按钮。"),
                         ("职员","升降机到站就会开门。沿着地毯拐过去吧。")])
    else:
        exhibit(p,8,2,"东岸的检修记录显示，桥上设有三处观景平台。")
        conversation(p,[("值班员","沿着地毯向右走，从东门出去就是十五号道路。"),
                        ("旅行者","我想回雷文市。先坐升降机上桥，再沿着桥面往西走。"),
                        ("旅行者","柜台旁边的公示栏换了新地图。"),("小朋友","站在桥上最宽的地方，能望见河面。")])
    def art(pic):
        d=trim_room(pic,left,top,right,bottom,theme,floor="promenade",
                    windows=[(6,4),(12,3)] if west else [(10,3),(14,3)])
        furnish(d,theme,fittings)
        from .concourse import consoles
        consoles(d,west)
        # A continuous band turns through 90 degrees. No crossing mats.
        a,b=sorted((x,dx))
        track(d,a,dy-1,b,dy+1,theme)
        u=x*16+8;v=dy*16+8
        d.rectangle((u-24,y*16,u+23,v),fill=theme[2])
        for k,c in enumerate([theme[1],theme[3],PALE,theme[3],theme[1]]):
            for t in (-1,1):
                z=u+(23-k)*t
                d.line((z,y*16,z,v),fill=c)
        roundel(d,u,v,theme,23)
        # Open lift and two call lights in the wall above the trigger.
        t=y*16
        d.rectangle((u-26,t-14,u+26,t+15),fill=theme[2],outline=INK,width=2)
        d.rectangle((u-10,t-10,u+10,t+13),fill="#1e3345",outline=INK)
        for side in (-1,1):
            c=u+side*16
            d.rectangle((c-4,t-10,c+4,t+12),fill="#bccfd4",outline=INK)
            d.line((c-2,t-8,c-2,t+7),fill=PALE,width=2)
            d.ellipse((u+side*23-2,t,u+side*23+2,t+4),fill="#d4ff93",outline=INK)
        d.line((u-16,t+12,u+16,t+12),fill="#85dbdd",width=3)
        clock(d,11*16 if west else 13*16,top*16-17)
    p.depth.append(art)
    medallion(p,x,y,"up")
    medallion(p,dx,dy,"left" if west else "right")


def lattice(d,l,r,v,face,dark,lit):
    d.rectangle((l,v-3,r,v+3),fill=dark)
    d.line((l,v,r,v),fill=lit,width=2)
    for x in range(l+2,r-8,16):
        d.line((x,v,x+8,v-10*face,x+16,v),fill=dark,width=2)
        if (x-l)%64==2:
            d.rectangle((x-2,v-8,x+3,v+7),fill=dark,outline=INK)
            d.line((x,v-4,x,v+3),fill=lit,width=2)
    d.line((l,v-9*face,r,v-9*face),fill=dark,width=3)
    d.line((l,v-10*face,r,v-10*face),fill=lit)


@each([263])
def long_span(p):
    from .east_unova import neighbors
    from .quays import medallion
    from .tubeline import roundel
    from .trusses import skyline,lift
    from .relic import start
    start(p,(14,34))
    p.art["field_framing"]={"zoom":1.39,"views":[[14,32,10,9,28],[161,32,10,9,28]]}
    p.depth.append(skyline)
    p.art["camera_bounds"]=[0,16*17,16*177,16*50]
    p.existing((0,0,p.w-1,p.h-1))
    p.square("quay",(10,31,165,36))
    p.linking([(14,32),(29,34),(48,34),(68,35),(87,34),(109,34),(132,34),(157,35),(161,32)])
    p.linking([(14,32),(10,34),(14,35),(161,35),(165,34),(161,32)])
    for x in [47,87,127]:
        from .plan import footprint
        seat=fixture(p,"bench",x-3,31)
        l,_,r,_=footprint(seat)
        note={47:"西边是十六号道路。近岸的树梢在风里摇个不停。",
              87:"从桥中央望去，水面上能看见一整圈桥拱的倒影。",
              127:"东岸的风带来一点沙土的味道。红褐色的山崖就在十五号道路那一侧。"}[x]
        for a in range(l,r+1):
            exhibit(p,a,31,note)
            p.objects[-1]["bridge_seat"]=True
        fixture(p,"lantern",x-6,31)
        fixture(p,"lantern",x+6,31)
    for x in [24,56,76,100,117,153]:
        fixture(p,"lantern",x,36)
    notice(p,19,31,"奇幻桥　西端升降机通向十六号道路。沿桥面向东，可抵达十五号道路。")
    notice(p,156,31,"东岸升降机　门在右侧塔楼下。沿桥往西走能到雷文市。")
    notice(p,88,31,"中段观景台　看，河面上有桥拱的倒影。")
    neighbors(p,{(38,31):("摄影师","我等了一上午，终于等到水面平静。看，这座桥在照片里变成了两座。"),
                 (146,36):("观光客","沿着地上的引导线走，一直能到对岸的升降机。")})
    if p.region=="b2":local(p,90,35,"画师","隔了两年又来看这座桥。这次我想画桥上的人。",11,"left")
    else:local(p,91,35,"画师","画这座长桥，我得把画本横着打开。",11,"left")
    def decorate(pic):
        d=ImageDraw.Draw(pic)
        dark="#455570";light="#acd6df"
        for start,stop in [(10,20),(155,165)]:
            for x in range(start,stop+1):
                for y in range(31,37):
                    pic.paste(surface("quay",speckle(x,y,43)%7),(x*16,y*16))
        for x in (14,161):
            u=x*16+8;v=31*16+14
            lift(d,u,v-1,x==161)
            d.rectangle((u-10,v-20,u+10,v),fill="#2e364e",outline=INK,width=2)
            for side in (-1,1):
                a=u+side*12
                d.rectangle((a-3,v-21,a+3,v+2),fill="#8e9fb7",outline=INK)
                d.line((a,v-18,a,v),fill="#c8e6df",width=2)
            d.rectangle((u-15,v-22,u+15,v-17),fill="#607d97",outline=INK)
            d.line((u-5,v-20,u+5,v-20),fill="#e9fc93",width=2)
            for s in range(4):d.line((u-13,v+3*s,u+13,v+3*s),fill=dark)
        l=21*16;r=155*16-1;t=31*16;b=37*16-1
        d.rectangle((l,t,r,b),fill="#89aec5")
        for x in range(l,r,16):
            for y in (t+4,b-27):
                d.rectangle((x+1,y,x+15,y+23),fill="#6286a8",outline=dark)
                d.line((x+2,y+1,x+14,y+1),fill=light)
                d.line((x+5,y+5,x+5,y+17),fill="#83b7c5",width=2)
                d.line((x+8,y+21,x+13,y+16),fill="#99cbd6",width=2)
        for x in range(l,r,32):
            d.rectangle((x,t+28,x+31,b-28),fill="#acbfcd",outline="#798ea7")
            d.line((x+1,t+29,x+30,t+29),fill="#ccdbe1")
            d.rectangle((x+5,t+45,x+9,t+50),fill="#e8d88f",outline=dark)
        for y in (t+27,b-27):
            d.line((l,y,r,y),fill=dark,width=3)
            d.line((l,y,r,y),fill="#e6ece1")
        lattice(d,l,r,t-2,1,dark,light)
        lattice(d,10*16,166*16-1,b+1,-1,dark,light)
        for x in range(26,154,20):
            u=x*16
            for i,c in enumerate((dark,light,"#8496af",dark)):
                d.line((u+i,t,u+i,b),fill=c)
        for x in [47,87,127]:
            u=x*16+8;v=t+48
            d.rounded_rectangle((u-104,t+3,u+104,b-2),22,fill="#7084a3",outline=dark,width=2)
            d.rounded_rectangle((u-101,t+6,u+101,b-5),19,outline=light)
            for q in range(-2,3):
                d.line((u-98,t+16*q+48,u+98,t+16*q+48),fill="#647894")
            for side in (-1,1):
                for i in range(3):
                    a=u+side*(62+i*8)
                    d.line((a,v-6,a+side*5,v,a,v+6),fill=light,width=2)
            roundel(d,u,v,PALETTES[{47:2,87:1,127:5}[x]],30)
        for x in [15,160]:
            u=(14 if x==15 else 161)*16+8;v=t+49
            direction=-1 if x==15 else 1
            for size,color in [(6,dark),(3,"#fff2bf")]:
                d.line((u-direction*46,v,u,v,u,v-21),fill=color,width=size)
                d.line((u-6,v-15,u,v-22,u+6,v-15),fill=color,width=size)
            j=159 if x==15 else 2656
            d.line((j,t-9,j,b+9),fill=INK,width=5)
            d.line((j,t-9,j,b+9),fill=light,width=3)
            for q in range(t-6,b+9,16):
                d.rectangle((j-4,q-3,j+3,q+3),fill=dark,outline=INK)
                d.line((j-3,q-2,j+2,q-2),fill=light,width=2)
    p.depth.append(decorate)
    for x in (14,161):medallion(p,x,31,"up")
