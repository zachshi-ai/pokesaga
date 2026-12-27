"""White forest, the school path and the approach to the royal avenue."""
from .kalos import front,avenue,outdoor_fixtures,seat,replace_opening,patio
from .details import mosaic,stairs
from .districts import fixture
import numpy as np
from scipy import ndimage
from .kalos import (quarter,layout,patch,strip,oval,poly,route,marker,pin,place,signs,
                    rail,resident,habitat,woods)
from .tiles import speckle


@quarter("forest",base="fern",path="trail")
def forest(p):
    pin(p,spawn=(57,95),stage={"k_forest_friends":[(54,99),(51,98),(57,98)]},
        side1=(41,88),train=[(74,87,"left"),(67,54,"down"),(36,34,"down")])
    # A south clearing, two forks around the central copse, and a
    # semicircular sweep around the north meadow to the upper gate.
    spine=[(54,103),(54,93),(57,90),(70,90),(73,87),(73,70),(68,65),(60,65),
           (57,62),(57,57),(62,52),(72,52),(76,48),(76,39),(73,36),(58,36),
           (53,41),(44,41),(40,37),(23,37),(23,35)]
    south=[(54,94),(51,91),(40,91),(36,87),(36,77),(39,74),(46,74),(55,65),(60,65)]
    west=[(45,74),(45,65),(41,61),(34,61),(31,58),(31,48),(35,44),(35,37)]
    rim=[(75,46),(83,46),(87,42),(96,42),(98,41)]
    north=[(89,42),(89,32),(83,26),(68,26),(64,30),(64,36)]
    lower=[(72,77),(79,77),(84,82),(84,89),(81,92),(68,92)]
    glades=oval(p,(47,93,61,101),(34,83,46,94),(32,68,50,79),(65,83,80,94),
        (24,46,39,59),(38,56,46,63),(49,53,67,66),(62,48,79,56),(84,35,101,47),
        (52,31,73,41),(29,31,39,41),(74,24,87,30),(63,60,75,71),(78,78,87,88))
    ground=glades|strip(p,7,*spine)|strip(p,6,*south)|strip(p,6,*west)|strip(p,6,*rim)
    ground|=strip(p,6,*north)|strip(p,6,*lower)
    ground&=patch(p,(18,20,103,103))
    ground[102:]=patch(p,(53,102,55,103))[102:]
    ground[0:36,0:28]=False
    ground[35,22:25]=True
    grass=patch(p,(70,75,76,80),(35,77,41,81),(42,64,47,68),(54,56,61,59),
        (73,42,79,45),(38,35,41,40),(81,80,85,87),(85,33,91,37),
        (63,27,68,31),(28,50,33,55),(43,70,48,73),(90,39,94,44))
    grass|=oval(p,(26,47,31,53),(38,84,44,88),(56,32,60,37),(59,60,63,63),
               (70,61,73,65),(78,25,81,27),(53,95,57,96),(76,87,78,90))
    layout(p,ground,forest=~ground,grass=grass)
    # In an outdoor grove encounters belong to the swaying patches,
    # not the gate, the meeting or the dirt trails.
    p.data["physics"].pop("wild_any",None)
    route(p,3,*spine)
    route(p,2,*south)
    for path in [west,rim,north,lower]:route(p,2,*path,k="dirt")
    p.plaza("trail",(50,97,58,100),(53,59,59,64),(73,49,76,52))
    p.box("lawn",(36,85,45,91),(56,32,64,38),(67,86,79,92))
    place(p,"tree",(63,54),(55,34),(78,86),(34,69),(88,40),(39,89),width=2)
    place(p,"stump",(31,33),(59,54),(43,77),(86,45),(79,90))
    place(p,"rock",(35,58),(54,55),(79,87),(74,61),(63,34),(48,94))
    rail(p,"fence",(48,101,51,101),(57,101,60,101),(26,34,29,34))
    signs(p,(51,94,"白檀森林　北口在西北角。\n沿右边的大路走，绕过两片草地再向西去。"),
          (60,67,"东南边回到２号道路。\n西边的小路更近，不过草长得很高。"),
          (79,48,"北口请往西走。往东的小路通到采集地，绕一圈也能回来。"))
    p.bed("iris",(58,97,59,100),(37,70,39,71),(34,50,36,51),(62,55,66,56),(72,24,76,25),(85,39,85,43))
    p.bed("mix",(48,97,49,99),(28,56,30,57),(71,54,74,54),(34,33,35,34),(78,91,80,91),(53,60,54,62))
    marker(p,54,103,"down","2")
    marker(p,23,35,"up","3")
    p.linking([(54,102),(54,100),(57,90),(73,71),(57,61),(66,52),(76,46),(71,36),(44,41),(23,36)])
    p.linking([(30,37),(31,55),(45,69),(36,85),(51,91),(57,90)])
    p.linking([(76,46),(98,41),(89,32),(83,26),(64,32),(64,36)])


@quarter("3")
def school_walk(p):
    pin(p,spawn=(62,36),stage={"k_rules":[(68,37),(65,38),(71,37),(71,39)]},
        train=[(62,30,"right"),(59,24,"left"),(44,11,"right"),(38,19,"up")])
    route(p,3,(69,40),(69,36),(66,33),(61,33),(57,29),(57,19),(54,16),(39,16),(36,13),(36,10))
    route(p,3,(45,16),(45,5))
    route(p,2,(74,40),(74,37),(69,37))
    route(p,2,(57,21),(63,21),(66,18),(66,12),(63,9),(56,9),(51,14),(50,16))
    route(p,2,(38,16),(38,22),(34,26),(34,32),(37,35),(40,35))
    p.plaza("trail",(63,35,73,39),(41,14,48,17))
    islands=oval(p,(43,26,48,30))
    pond=oval(p,(37,21,54,35))&~islands
    ground=ndimage.binary_dilation(p.road!="",iterations=3)|pond|islands
    ground|=patch(p,(43,9,64,20),(61,32,75,40),(32,12,40,22),(35,27,57,35),(54,19,60,29))
    ground&=patch(p,(28,5,78,40))
    ground[5,:]=False;ground[5,44:47]=True
    ground[40,:]=False;ground[40,68:71]=True
    ground[40,73:76]=True
    grass=patch(p,(36,25,37,29),(32,27,36,31),(51,8,56,12),(62,11,66,14),
         (54,25,60,28),(70,31,74,34),(32,12,36,15),(39,8,42,12))
    layout(p,ground,water=pond,forest=~ground,grass=grass)
    p.islands=True
    p.sail((56,28),(46,28),(39,25),(40,35))
    p.land[islands]="meadow"
    p.land[p.wet]="water"
    place(p,"tree",(47,19),(60,13),(38,12),(73,31),width=2)
    place(p,"rock",(44,27),(53,19),(37,24),(60,30))
    rail(p,"white",(31,20,35,20),(41,18,44,18),(57,36,61,36),(64,40,66,40))
    signs(p,(65,34,"３号道路　白檀市往北，去森林往南。"),
          (49,13,"西侧是池塘边的步道。沿池岸向东走，能回到森林入口。"))
    resident(p,40,34,"fisherman","钓客","池塘中间那块小岛上有东西在闪，鱼线够不着，得会冲浪才行。","up")
    p.bed("rose",(54,14,59,14),(48,18,51,18),(62,35,63,36),(34,32,34,33),(39,32,40,33))
    p.bed("mix",(70,35,72,35),(42,7,43,8),(40,13,41,14),(44,29,46,29),(63,17,64,18))
    marker(p,69,40,"down","forest")
    marker(p,45,5,"up","santalune")
    p.linking([(69,39),(68,38),(63,33),(57,20),(45,16),(45,6)])


@quarter("santalune",path="promenade")
def santalune(p):
    pin(p,spawn=(83,70),side1=(74,69))
    # From the school, fork left to the pleasure garden or right to the
    # plaza. The southern commercial street and the north promenade meet
    # again by the fountain. A clear eastern branch serves the Gym.
    route(p,3,(85,84),(85,77),(81,73),(81,68),(83,66),(83,57),(85,55),(85,47),(83,45),(83,39))
    route(p,3,(83,45),(85,47),(99,47),(102,44))
    route(p,3,(85,55),(82,56),(68,56),(65,59),(65,64),(68,67),(74,67))
    route(p,3,(67,65),(71,61),(83,61),(87,65),(96,65))
    route(p,2,(95,65),(100,65),(100,75),(97,75))
    route(p,3,(55,75),(98,75))
    route(p,2,(58,61),(58,63),(65,63))
    route(p,2,(58,63),(53,63),(53,75),(57,75))
    route(p,2,(65,63),(69,63),(71,65),(71,75))
    route(p,2,(85,47),(91,47),(91,55),(88,58),(85,58))
    from .rosettes import court
    court(p,(70,58,84,71),center=65,band=11)
    p.square("promenade",(75,54,81,56),(89,46,97,48),(58,73,68,75),(90,73,99,75))
    envelope=poly(p,(73,39),(88,39),(89,37),(99,37),(102,40),(102,48),(96,53),(96,56),(103,60),
        (103,78),(97,80),(89,80),(86,84),(84,84),(81,81),(54,81),(48,76),(48,59),(54,50),(63,50),
        (69,44),(73,44))
    park=patch(p,(51,54,75,77),(64,51,89,70),(84,64,91,77),(86,60,101,77),(75,43,98,57),(89,38,99,50))
    pond=oval(p,(53,50,60,53),(56,48,65,53))
    avenue(p,2,park,sea=pond,rim="grove",liquid="pool",level=envelope)
    front(p,"center_santalune","@clinic",mat="rose")
    front(p,"zone_57","$couture",mat="rose")
    front(p,"zone_58","$maple")
    front(p,"zone_59","$sage")
    front(p,"zone_60","$rue")
    front(p,"zone_61","$rose")
    front(p,"zone_62","$school",mat="slate")
    front(p,"gym_santalune","$bugs",mat="slate")
    fixture(p,"fountain",77,65,depth=2)
    mosaic(p,77,64,"#ad866d",34)
    outdoor_fixtures(p,trees=[(56,69),(63,70),(52,59),(69,58),(72,51),(75,50),
                              (86,64),(88,61),(88,69),(87,42),(99,51),(55,78),(68,78),(77,78),(90,79)],
        lamps=[(82,81),(88,81),(70,60),(84,60),(72,70),(82,70),(77,54),(81,54),
               (90,46),(96,46),(89,73),(100,73),(69,73),(56,73)],
        seats=[(67,54),(56,65),(87,53),(76,71),(78,59)],urns=[(57,73),(61,73),(64,73),(68,73),(95,73),(99,73)])
    rail(p,"white",(56,66,59,66),(62,66,65,66),(52,79,65,79),(71,79,75,79),
         (79,79,82,79),(89,78,98,78),(85,59,88,59))
    rail(p,"hedge",(62,55,63,57),(64,53,68,53),(70,52,70,54),(89,50,89,51),(97,50,99,50),
         (74,74,78,74),(89,68,89,72))
    p.bed("iris",(67,52,69,52),(90,50,90,52),(96,51,98,53),(87,62,88,63),(90,66,92,67),
          (62,72,63,73),(73,72,79,73),(54,67,55,71),(79,77,81,78))
    p.bed("rose",(57,64,62,65),(66,58,67,60),(72,58,75,59),(79,69,81,70),
          (91,77,97,77),(53,77,58,78),(72,77,75,78),(88,45,89,46),(97,45,98,46))
    p.bed("mix",(51,53,55,56),(87,54,89,55),(99,62,100,63),(73,63,74,64),(80,63,81,64))
    signs(p,(88,77,"白檀市　东侧有宝可梦中心和时装店。\n沿喷泉右侧向北走，学校在左，道馆在右。"),
          (74,55,"训练家学校　从喷泉往北。\n欢迎参观教室，进门别挡着过道哦。"),
          (89,45,"白檀道馆　馆主紫罗兰\n从镜头里捕捉虫子的每个动作。"),
          (81,43,"北　４号道路、密阿雷市\n东　２２号道路、联盟关口"))
    resident(p,75,66,"picnicker","写生的女孩","还差一点点就能画完喷泉了。刚才有只小箭雀停在水边。","right")
    resident(p,66,57,"schoolkid","值日生","我绕一圈去西边的住宅街，帮老师收回大家的观察笔记。","right")
    resident(p,91,74,"woman","等女儿的妈妈","她说去隔壁试件衣服。都换了三套了，还没决定呢。","right")
    resident(p,97,48,"camper","滑轮少年","城东这条路通往２２号道路。转弯之前得先减点速。","left")
    resident(p,57,64,"gentleman","邻居","住在喷泉西边，早上醒来先听到的是上学的脚步声。")
    seat(p,67,54,"上课铃响了。几个孩子捧着本子往教室跑去。")
    seat(p,76,71,"水珠落回池面。喷泉另一边传来轻轻的翻书声。")
    marker(p,85,84,"down","3")
    marker(p,102,44,"right","22")
    marker(p,83,39,"up","4")
    p.linking([(85,83),(85,75),(92,73),(97,73),(83,70),(85,55),(93,47),(101,44),(83,40),(79,54)])
    p.linking([(58,61),(53,62),(53,76),(59,73),(66,73),(74,69),(77,67),(83,63)])


@quarter("vaniville")
def gardens(p):
    replace_opening(p)
    p.npcs[0].update(at=[11,6],facing="right")
    pin(p,side1=(21,13))
    route(p,3,(13,1),(13,13))
    route(p,3,(5,13),(25,13),(25,10))
    route(p,2,(5,10),(5,13),(5,17),(12,17),(12,13))
    route(p,2,(18,10),(18,16),(16,18),(11,18))
    p.plaza("trail",(10,10,16,14))
    ground=patch(p,(2,5,28,19),(11,1,15,6),(5,3,25,7),(5,18,18,19))
    layout(p,ground,forest=~ground)
    front(p,"zone_6","$maple")
    front(p,"home_1f","$rue",mat="rose")
    front(p,"rival_home","$cress")
    p.box("sand",(20,16,27,18))
    rail(p,"white",(19,15,28,15),(28,16,28,18),(19,19,28,19),(19,16,19,18))
    rail(p,"fence",(4,4,8,4),(21,3,25,3),(8,9,10,9),(21,7,21,10))
    fixture(p,"res://assets/kalos/maps/opening_rhyhorn.png",23,17,anchor=(16,29),width=2)
    place(p,"tree",(3,4),(9,6),(11,3),(16,3),(28,4),(3,17),(16,17),(27,13),width=2)
    from .bungalows import uri
    place(p,uri("gate_pot"),(4,11),anchor=(9,20),width=1)
    place(p,"planter_compact",(16,11),(20,11),(23,10),(27,10))
    place(p,"streetlamp",(10,11),(22,11))
    seat(p,9,15,"门前的小路刚扫过。风从一号道路那边吹来，又落了几片叶子。")
    signs(p,(11,5,"往北经过１号道路，可到名水镇。\n想去别的地区，可以问路牌旁的领航员。"))
    p.bed("rose",(8,10,9,11),(6,16,8,16),(7,19,10,19),(21,11,22,12),(26,6,28,7))
    p.bed("iris",(14,16,15,17),(15,7,15,10),(22,5,22,9),(4,18,7,19),(8,7,9,8))
    p.bed("mix",(16,4,21,4),(24,11,27,11),(9,5,10,6))
    from .paddock import fit
    fit(p)
    marker(p,13,1,"up","1")
    p.linking([(5,11),(13,13),(18,11),(25,10),(16,18),(13,2)])


@quarter("1",base="lawn")
def poplar_lane(p):
    replace_opening(p)
    pin(p)
    field=patch(p,(2,3,12,12),(5,1,9,14),(4,2,10,13))
    layout(p,field,forest=~field)
    route(p,3,(7,14),(7,1))
    rail(p,"white",(3,3,3,6),(3,8,3,12),(11,3,11,6),(11,8,11,12))
    place(p,"streetlamp",(3,7),(11,7))
    place(p,"tree",(5,5),(10,5),(5,11),(10,11),width=2)
    p.bed("mix",(4,6,5,10),(9,6,10,10))
    p.bed("rose",(3,3,5,4),(9,3,11,4),(4,12,5,13),(9,12,10,13))
    marker(p,7,1,"up","aquacorde")
    marker(p,7,14,"down","vaniville")


@quarter("aquacorde",path="promenade")
def waterside(p):
    replace_opening(p)
    pin(p,meet=[(9,16),(6,15),(11,16),(10,13)])
    ground=patch(p,(2,9,28,26),(11,26,19,29),(13,29,17,31),(13,1,17,11),(2,2,28,3))
    water=patch(p,(0,4,11,8),(19,4,30,8))
    layout(p,ground,water=water,liquid="canal",forest=~(ground|water))
    route(p,3,(15,31),(15,21),(18,18),(18,14),(15,11),(15,1))
    route(p,3,(15,21),(12,18),(12,14),(15,11))
    p.square("promenade",(3,13,21,22),(21,15,27,24),(4,18,27,22),(20,23,27,24),(12,12,18,26),(4,22,8,22),(13,1,17,3))
    from .rosettes import court
    court(p,(11,11,19,20),band=9)
    p.square("teak",(13,4,17,8))
    # The actual walkable deck is five cells. The two railings have
    # their own foundations and do not leave a lip to walk on the water.
    p.land[4:9,12]="teak"
    p.land[4:9,18]="teak"
    rail(p,"iron",(12,4,12,9),(18,4,18,9),(2,9,11,9),(19,9,28,9),
        (2,26,11,26),(19,26,28,26),(11,27,11,28),(19,27,19,28))
    front(p,"zone_9","$sage",mat="rose")
    front(p,"zone_11","$mart")
    front(p,"zone_10","@salon",mat="rose")
    # Leave room between the cafe and the counter. All four friends
    # can be greeted without going around the far side of the building.
    patio(p,10,15)
    fixture(p,"fountain",15,16,depth=2)
    mosaic(p,15,15,radius=32)
    # The two inset bands meet the plaza but leave the party's meeting
    # area free. The uninterrupted centre lane goes up to the fountain.
    def entry(pic):
        from PIL import ImageDraw
        d=ImageDraw.Draw(pic)
        for s in (-1,1):
            a=15*16+8+s*33
            d.line([(a,428),(a,348),(a+27*s,320)],"#b6987a",3)
            d.line([(a+s,428),(a+s,348),(a+27*s+s,320)],"#fff6ce",2)
            for b in (366,400):
                d.polygon([(a,b-7),(a+5,b),(a,b+7),(a-5,b)],"#fff6ce","#a97960")
                d.polygon([(a,b-4),(a+2,b),(a,b+4),(a-2,b)],"#609ea3")
    p.depth.append(entry)
    stairs(p,13,27,17,29)
    outdoor_fixtures(p,lamps=[(11,10),(19,10),(11,24),(19,24),(12,30),(18,30)],
        seats=[(5,11),(20,11)],urns=[(4,22),(23,15),(27,15),(27,24)])
    place(p,"planter",(8,11),(6,25),(25,25))
    seat(p,5,11,"桥上有人跑过，脚步声在水面上荡开了。")
    signs(p,(8,21,"精灵球专卖店　每个２００元。"),(22,23,"伤药专卖店　每瓶３００元。"))
    resident(p,20,17,"woman","店主","桥边的绿屋顶就是休息之家。要出发去森林的话，先绕过去一趟吧。","right")
    p.bed("rose",(3,23,10,24),(20,23,22,24),(21,12,22,14),(27,17,28,21))
    p.bed("iris",(3,12,9,12),(9,23,10,25),(13,22,13,23),(26,16,28,17))
    marker(p,15,1,"up","2")
    marker(p,15,31,"down","1")
    p.linking([(15,30),(15,21),(9,17),(5,22),(25,24),(25,15),(15,10),(15,2)])


@quarter("2")
def woods_lane(p):
    replace_opening(p)
    pin(p,train=[(12,9,"right")])
    route(p,3,(12,35),(12,28),(8,24),(8,17),(15,15),(15,9),(9,8),(9,1))
    p.plaza("trail",(9,30,15,34))
    field=patch(p,(3,8,17,15),(7,1,11,9),(6,4,14,10),(4,14,19,25),
                (2,17,14,23),(5,24,18,33),(10,30,14,35))
    grass=patch(p,(4,9,10,13),(10,12,14,15),(17,10,18,12),(4,18,6,22),(11,18,18,22),
          (5,26,9,29),(14,25,18,30),(7,28,16,29))
    layout(p,field,grass=grass,forest=~field)
    place(p,"tree",(6,16),(16,24),(14,6),(8,32),(17,32),width=2)
    place(p,"rock",(18,16),(8,6),(7,25))
    signs(p,(11,5,"２号道路　北面就是白檀森林。"))
    rail(p,"white",(5,31,7,31),(16,31,18,31))
    p.bed("rose",(11,23,14,24),(5,6,6,8),(13,10,13,11))
    p.bed("mix",(4,14,5,15),(7,18,8,20),(16,16,18,17),(7,29,8,31))
    marker(p,9,1,"up","forest")
    marker(p,12,35,"down","aquacorde")
    p.linking([(12,34),(12,29),(8,19),(15,12),(9,7),(9,2)])


@quarter("4",path="promenade")
def parterres(p):
    pin(p,spawn=(55,51),meet=[(60,16),(63,16)],train=[
        (39,25,"right"),(63,89,"left"),(54,47,"right"),(71,64,"left"),
        (49,78,"up"),(58,110,"right"),(45,66,"right"),(79,103,"left"),(75,28,"left")])
    # Keep a continuous skater's lane from the south gate through
    # the fountain court. Each knot garden has a different entrance.
    route(p,4,(82,125),(82,119),(79,116),(65,116),(61,112),(61,85))
    circuit=[(61,84),(68,84),(73,79),(73,65),(68,60),(54,60),(49,65),
             (49,79),(54,84),(61,84)]
    route(p,4,*circuit)
    route(p,4,(61,60),(61,55),(55,55),(55,26),(61,26),(61,11))
    route(p,4,(61,55),(67,55),(67,26),(61,26))
    from .rosettes import court
    court(p,(47,58,75,86),band=17)
    p.plaza("promenade",(53,64,69,80))
    p.square("promenade",(53,26,69,28),(54,54,69,56),(56,14,66,18),(40,37,78,39),(40,97,81,98))
    for x in (47,72):
        route(p,2,(x,26),(x,55),k="trail")
        route(p,2,(x,85),(x,109),k="trail")
    for path in [[(37,27),(55,27)],[(67,27),(82,27)],[(47,54),(55,54)],
                 [(67,54),(73,54)],[(49,70),(42,70),(42,80),(37,80)],
                 [(73,70),(82,70)],[(41,107),(55,107),(61,102)],[(62,102),(70,108),(80,108)],
                 [(41,88),(51,88),(55,84)],[(68,84),(72,88),(80,88)]]:
        route(p,2,*path,k="trail")
    # A stone basin with four clipped corners and a solid centre.
    basin=poly(p,(57,65),(65,65),(68,68),(68,76),(65,79),(57,79),(54,76),(54,68))
    basin&=~patch(p,(59,70,63,74))
    space=patch(p,(35,19,85,111),(47,16,74,19),(55,12,67,25),(59,11,63,12),(55,111,84,118),(79,118,85,125))
    space&=~patch(p,(35,57,43,62),(35,84,42,85),(35,109,38,111),(77,57,85,61),(80,78,85,85),
                  (35,30,38,35),(72,31,85,35),(39,91,39,94),(69,91,77,94))
    avenue(p,1,space,sea=basin,rim="grove",liquid="pool",level=patch(p,(32,11,90,125)))
    p.decorative=basin
    def stone_lip(pic):
        from PIL import ImageDraw
        d=ImageDraw.Draw(pic)
        for a,shade in [(3,"#758499"),(2,"#adc3c6"),(1,"#fff0c8")]:
            for x,y in zip(*np.nonzero(basin.T)):
                u,v=int(x)*16,int(y)*16
                if not basin[y,x-1]:d.line((u-a,v,u-a,v+15),fill=shade)
                if not basin[y,x+1]:d.line((u+15+a,v,u+15+a,v+15),fill=shade)
                if not basin[y-1,x]:d.line((u,v-a,u+15,v-a),fill=shade)
                if not basin[y+1,x]:d.line((u,v+15+a,u+15,v+15+a),fill=shade)
    p.feature(stone_lip)
    fixture(p,"fountain",61,73,depth=2)
    mosaic(p,61,72,radius=33)
    # The hedge rooms are paired by colour. The flower beds in their
    # centres have real encounters and are distinct from the small verges.
    for x,y in [(36,20),(74,20),(36,40),(74,40),(36,86),(74,86),(36,100),(74,100)]:
        upper=y in (20,86)
        rail(p,"hedge",(x,y,x+10,y),(x,y+9,x+10,y+9))
        rail(p,"hedge",(x+10 if x<60 else x,y+1,x+10 if x<60 else x,y+(4 if upper else 6)))
        if y!=86:
            rail(p,"hedge",(x if x<60 else x+10,y+1,x if x<60 else x+10,y+8))
            l=x+3 if x<60 else x+4
            rail(p,"hedge",(l,y+4,l+3,y+4))
        p.bed("iris" if upper else "rose",(x+1,y+1,x+9,y+1),(x+2,y+8,x+8,y+8))
    rail(p,"hedge",(58,30,58,35),(64,30,64,35),(59,30,63,30),(59,35,63,35),
         (58,41,58,52),(64,41,64,52),(59,41,63,41),(59,52,63,52),
         (36,66,40,66),(36,67,36,82),(37,82,44,82),(44,74,44,81),
         (39,73,41,73),(39,74,39,78),(40,78,41,78),
         (77,65,84,65),(84,66,84,75),(77,76,84,76),(79,68,79,69),(78,73,82,73))
    p.bed("rose",(59,31,63,34),(59,42,63,51),(72,111,80,112),(37,67,38,71),(82,66,83,67))
    p.bed("mix",(55,17,55,22),(67,17,67,22),(59,59,63,59),(59,84,63,84))
    outdoor_fixtures(p,trees=[(52,19),(49,22),(71,19),(74,32),(49,36),(75,36),(51,44),(72,44),
        (49,52),(74,52),(46,60),(77,60),(39,64),(81,64),(47,84),(77,83),
        (50,95),(72,95),(48,110),(68,112),(81,115),(59,115)],
        lamps=[(58,13),(64,13),(52,27),(70,27),(52,54),(70,54),(53,62),(69,62),(53,82),(69,82),
            (58,97),(64,97),(78,118),(85,118)],seats=[(49,25),(73,25),(61,39),(46,72),(76,72),
            (51,90),(71,90),(59,109)],urns=[(57,16),(65,16),(47,70),(75,70),(47,75),(75,75)])
    rail(p,"white",(55,118,70,118),(75,119,79,119),(48,16,54,16),(68,16,74,16))
    seat(p,61,39,"两侧滚轮的声音一前一后，绕过花坛，又在北头合成一声。")
    seat(p,46,72,"阳光照在水雾上，彩虹从西边的花园跨到了东边。")
    resident(p,70,75,"beauty","观花的少女","红花和黄花丛里的花蓓蓓，手上拿的花也不一样呢。","left")
    signs(p,(79,121,"４号道路　百花大道\n沿路穿过喷泉广场，走到尽头就是密阿雷市的南门。"),
          (58,86,"轮滑绕行喷泉两侧。东西两边的花园各有小径，请慢行。"),
          (65,20,"北　密阿雷市关口\n南　喷泉广场、白檀市"))
    for color,rects in [
        ("red",[(48,28,52,34),(70,40,73,51),(46,91,56,95),(65,100,72,105),
                (47,102,53,106),(47,62,48,68),(59,43,63,51),(70,21,72,23)]),
        ("yellow",[(70,28,80,36),(48,40,52,50),(67,90,75,96),(48,100,54,105),
                   (75,77,78,82),(47,20,51,23),(58,23,64,24),(55,88,58,94)])]:
        flowers=patch(p,*rects)&p.dry&(p.road=="")&~p.encounters
        for x,y in p.reserved|p.cover:flowers[y,x]=False
        # A parterre enclosed on all four sides is ornamental.
        flowers[41:53,58:65]=False
        habitat(p,flowers,color+"_flowers")
    marker(p,82,125,"down","santalune")
    marker(p,61,11,"up","zone_70")
    p.linking([(82,124),(78,116),(61,108),(61,84),(49,79),(49,65),(55,60),(55,27),(61,17),(61,12)])
    p.linking([(61,84),(73,75),(73,65),(66,60),(67,55),(67,26),(61,17)])


@quarter("22")
def cascades(p):
    from .kalos import flowers,cascade,cave
    pin(p,spawn=(13,41),side8=(25,16),side6=(58,57),train=[
        (18,33,"down"),(25,45,"up"),(47,35,"left"),(9,41,"right"),(14,28,"right"),
        (31,31,"left"),(65,48,"down"),(68,65,"left")])
    route(p,3,(3,44),(10,44),(13,41),(13,35),(16,32),(23,32),
          (26,29),(42,29),(48,35),(48,43),(52,47),(64,47),(68,51),(68,49))
    route(p,2,(11,43),(17,43),(20,40),(37,40),(42,45),(50,45))
    route(p,2,(24,31),(24,40))
    route(p,2,(14,34),(14,24),(18,20),(30,20),(34,24),(34,29))
    route(p,2,(62,47),(66,51),(73,51),(76,54),(76,63),(72,67),(60,67),(57,70),(51,70))
    route(p,2,(49,58),(56,58),(59,61),(62,61),(62,58))
    route(p,2,(32,58),(27,58),(24,61),(22,61),k="dirt")
    p.square("quay",(65,49,71,52))
    p.plaza("trail",(10,39,16,45),(43,33,50,39),(54,45,60,49))
    ridge=patch(p,(7,11,15,16),(33,25,46,34),(9,33,26,45),(41,32,51,48),(61,46,77,52),
          (22,40,37,47),(11,21,22,33),(21,15,32,27),(46,41,64,50),(66,64,78,70),(53,65,67,73))
    ridge|=strip(p,3,(11,16),(11,20),(15,24))|ndimage.binary_dilation(p.road!="",iterations=2)
    ridge&=patch(p,(3,10,80,75))
    ridge[:,:7]=False
    ridge[43:46,3:7]=True
    # A continuous band of high rock divides the towpath below the
    # League from the two terraces. Only the cascade pierces it.
    ridge[52:64,17:69]=False
    shore=oval(p,(19,54,34,63))|patch(p,(48,55,65,62))
    shore&=~patch(p,(60,55,65,56),(60,57,61,57),(63,57,65,57))
    water=oval(p,(32,53,50,58),(34,63,52,73))|patch(p,(42,55,45,67),(48,68,51,71))
    ridge[53:66,:36]=False
    ridge[63:66,36:55]=False
    ground=ridge|shore
    ground&=~water
    growth=patch(p,(16,26,19,30),(18,39,23,43),(32,24,40,27),(36,36,40,42),
          (47,39,52,42),(54,44,58,46),(56,71,57,73),(72,56,77,59))
    belt=patch(p,(0,7,80,46))
    belt[40:47,28:]=False
    layout(p,ground,water=water,bank="crag",forest=~(water|ground)&belt,grass=growth)
    p.islands=True
    cascade(p,42,59,45,62)
    cave(p,62,57,"chamber_emptiness",slope=(3,4,4),theme="shale")
    front(p,"league_gate","@watchhouse",mat="slate",pave="quay")
    stairs(p,53,69,55,71)
    outdoor_fixtures(p,trees=[(12,14),(20,23),(30,17),(18,37),(27,30),(30,46),(38,33),
              (44,30),(55,49),(61,45),(75,49),(74,65),(59,66),(24,57)],
            lamps=[(65,51),(71,51)],seats=[(21,21),(59,49)])
    place(p,"stump",(12,18),(39,31),(29,42),(69,66))
    place(p,"rock",(38,47),(28,55),(64,59),(56,56),(39,44),(14,37),(59,73),(74,61))
    rail(p,"fence",(4,42,7,42),(4,46,8,46),(28,36,32,36),(33,33,36,33),
        (15,46,23,46),(46,49,49,49),(56,50,61,50),(70,70,73,70),(60,68,62,68))
    signs(p,(10,41,"２２号道路　向西回白檀市。\n过了草地，沿着山坡向东走，能到联盟关口。"),
        (64,49,"宝可梦联盟关口　在此查验徽章。\n往东下坡可以到瀑布下的池塘。"),
        (53,72,"瀑布顶有两处浅滩。往东可到空虚之间，向西游能找到一片河滩。"))
    resident(p,53,68,"fisherman","溪钓客","从这里下水，朝着瀑布按Ａ。没有学会攀瀑的伙伴，就在下游钓鱼吧。","left")
    p.bed("iris",(15,13,15,16),(22,18,23,20),(42,43,43,45),(50,37,51,40),(20,59,22,60),(59,57,59,60))
    p.bed("mix",(60,65,63,66),(78,61,78,64),(27,56,29,58),(66,53,68,53),(10,34,11,37))
    flowers(p,"yellow",(16,22,21,25),(25,18,31,23),(28,39,33,44),(44,32,46,35),(69,54,74,57),(61,69,66,72))
    marker(p,3,44,"left","santalune")
    p.linking([(4,44),(13,36),(25,30),(42,29),(48,38),(56,47),(68,49),(76,56),(66,67),(53,70)])
    p.linking([(13,41),(27,41),(38,41),(48,45)])
    p.sail((54,70),(44,63),(40,70))
    p.sail((43,58),(26,58),(34,56),(54,58),(62,58))


@quarter("chamber_emptiness",base="cave",kind="inside")
def hollow(p):
    from .karst import chamber
    from PIL import ImageDraw
    pin(p,spawn=(16,33),side1=(17,12))
    p.treads=([(16,36),(16,23),(17,12)],)
    shell=poly(p,(13,7),(21,7),(24,10),(24,14),(27,17),(27,20),(21,26),(18,27),(18,34),
               (16,36),(14,34),(14,27),(9,23),(9,20),(7,19),(7,14),(10,11),(10,9))
    shell&=~patch(p,(9,14,9,14),(23,19,23,19),(21,24,21,24),(11,21,11,21))
    layout(p,shell)
    def gleam(pic):
        d=ImageDraw.Draw(pic)
        for x,y,s in [(8,12,2),(10,8,2),(18,6,4),(25,13,3),(6,17,3),
                      (22,26,2),(11,26,3),(19,31,3),(13,35,1),(9,14,1),(11,21,1),(23,19,1)]:
            u=x*16+8;v=y*16+14
            for j in range(s):
                a=u-6*s+j*11+5;l=8+s*5+((j+1)%3)*4
                d.polygon([(a,v),(a-7,v-l),(a-1,v-l-10),(a+5,v-l),(a+5,v-2)],fill="#60527b",outline="#302e58")
                d.polygon([(a+3,v-4),(a-3,v-l),(a-1,v-l-7),(a+4,v-l)],fill="#ab91dc")
                d.line((a-3,v-l,a,v-l-5,a+1,v-l),fill="#ffeefb")
                d.line((a-6,v-l+1,a-3,v-4),fill="#8ab0e6",width=2)
    chamber(p,"slate",{},flights=[(14,29,18,30)],glints=[(10,25),(27,21),(14,6),(8,21)],callback=gleam)
    marker(p,16,36,"down","22")
    p.linking([(16,35),(16,28),(16,20),(17,13),(11,12),(20,11),(24,17),(16,25)])


@quarter("league_gate",base="pavers",path="promenade",kind="inside")
def gates(p):
    from PIL import ImageDraw
    pin(p,spawn=(16,57),meet=[(15,55)])
    room=patch(p,(3,54,29,61),(11,11,21,54),(9,41,23,49),(10,17,22,22),
               (8,6,24,12),(5,53,27,54),(14,48,18,55))
    room[59:62,3:6]=False
    room[59:62,27:30]=False
    layout(p,room,bank="slate")
    from .kalos import lining
    lining(p,room,windows=[(9,6,2),(18,6,2),(21,6,2),(7,53,2),(23,53,2)],north=[(13,6)],south=[(4,58),(28,58)])
    p.square("quay",(4,55,28,60),(11,14,21,53),(9,7,23,11))
    p.square("promenade",(4,57,28,59),(13,10,19,57),(12,7,20,10),(13,6,13,7))
    p.plaza("pavers",(11,51,21,61),(9,39,23,51),(10,14,22,26))
    mosaic(p,16,56,"#966840",48)
    mosaic(p,16,45,"#4d606b",63)
    mosaic(p,16,20,"#ab5c4b",58)
    stairs(p,13,50,19,52)
    stairs(p,13,11,19,13)
    # Two open waiting rooms flank the examination stage. Each of the
    # eight colours marks the corresponding badge, in regional order.
    colors=["#9dce6c","#be9367","#f7ba65","#87c26c","#f3d35f","#eb99cb","#ad90dc","#70d6e4"]
    for x in (11,21):
        for y in (16,23,29,35,40,49):
            place(p,"streetlamp",(x,y))
    def flags(pic):
        d=ImageDraw.Draw(pic)
        for i,color in enumerate(colors):
            x=(12 if i%2==0 else 20)*16+8
            y=(39-6*(i//2))*16+8
            d.ellipse((x-7,y-4,x+7,y+5),fill="#2e4050",outline="#dfb057",width=2)
            d.line((x,y-39,x,y),fill="#543e50",width=4)
            d.line((x-1,y-39,x-1,y),fill="#ffdc79")
            d.polygon([(x-9,y-36),(x+9,y-36),(x+9,y-15),(x,y-10),(x-9,y-15)],
                      fill=color,outline="#664b4c")
            d.line((x-11,y-36,x+11,y-36),fill="#452f3c",width=4)
            d.line((x-10,y-37,x+10,y-37),fill="#ffda87",width=2)
            d.polygon([(x-5,y-24),(x,y-31),(x+5,y-24),(x,y-17)],fill="#fff4ca",outline="#88664b")
            d.point((x,y-25),fill="#bf5947")
    from .districts import support
    support(p,{(x,y) for x in (12,20) for y in (39,33,27,21)})
    p.depth.append(flags)
    for x,y in [(5,56),(10,56),(22,56),(27,56),(10,8),(22,8),(11,47),(21,47)]:place(p,"planter_compact",(x,y))
    outdoor_fixtures(p,seats=[(8,60),(24,60),(15,41),(17,16)])
    seat(p,8,60,"从２２号道路上来的风带着潮湿的味道。")
    seat(p,15,41,"前方八面旗帜依次排列，尽头就是冠军之路。")
    resident(p,24,56,"ranger","检验员","向东回２１号道路，向西回２２号道路。想去冠军之路，先找大厅中央的守卫。","left")
    signs(p,(7,56,"２２号道路　白檀市方向"),(20,56,"２１号道路　映雪市方向"),
          (14,53,"请向精英训练家出示卡洛斯八枚徽章。\n接受资格赛后再进入冠军之路。"))
    marker(p,4,58,"down","22")
    marker(p,28,58,"down","21")
    marker(p,13,6,"up","victory")
    p.linking([(4,57),(16,57),(28,57),(16,56),(16,46),(16,20),(16,8),(13,7)])
