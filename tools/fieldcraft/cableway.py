"""A port split by a cliff. The monorail is the short link between
the two markets. The western stairs lead back to the angling piers."""
from PIL import ImageDraw
from scipy import ndimage
import numpy as np
from .kalos import (quarter,pin,layout,patch,oval,strip,poly,route,avenue,front,marker,rail,
                    signs,resident,seat,outdoor_fixtures,place,threshold,rise,runout,
                    habitat,obstacle,pond)
from .districts import support
from .plan import cells
from .pavillon import room,rug,note,furniture,doors
from .calanques import mooring,require
from .granite import breakers,tides
from .tiles import speckle

LOW="coumarine_monorail_west"
HIGH="coumarine_monorail_east"

doors("coumarine_hill",("zone_189",43,108,"down"),("zone_197",51,79,"up"),
      ("zone_198",50,92,"up"),("zone_199",59,92,"up"))
doors(LOW,("coumarine",11,12,"down"),(HIGH,10,3,"up"))
doors(HIGH,("coumarine_hill",4,12,"down"),(LOW,5,3,"up"))


@quarter("coumarine",path="promenade")
def port(p):
    pin(p,spawn=(29,91),side4=(24,73),side7=(64,67))
    route(p,3,(2,91),(34,91),(38,95),(59,95),(61,93),(61,91))
    route(p,3,(19,91),(19,88),(22,85),(33,85),(38,80),(51,80),(55,84),(55,94))
    route(p,3,(48,81),(48,71),(54,71),(54,69))
    route(p,2,(63,68),(60,71),(54,71),k="trail")
    route(p,2,(64,68),(64,76),(59,81),(53,81),k="trail")
    route(p,2,(44,95),(44,83),(41,80))
    route(p,2,(28,84),(28,91))
    route(p,2,(16,91),(22,97),(31,97),(35,93),k="trail")
    p.plaza("promenade",(24,87,32,94))
    p.square("promenade",(27,86,30,93),(42,78,52,82),(50,69,56,73),(54,91,65,96),(20,83,26,87))
    p.square("quay",(13,84,17,92),(18,81,24,85),(34,78,40,80))
    p.square("plank",(14,74,16,84),(12,73,24,75),(22,75,24,81),(35,69,37,78),(34,68,40,70))
    lowland=oval(p,(6,85,39,98),(19,80,38,100),(33,78,56,99),(49,83,72,100),
                 (46,60,62,80),(54,64,67,83),(39,68,58,86))
    lowland|=patch(p,(13,84,27,94),(18,81,30,87),(25,78,33,86),(32,78,54,84),
                    (56,84,66,95),(48,62,58,71),(60,65,66,71),(23,98,28,100),(2,90,9,92))
    lowland|=ndimage.binary_dilation((p.road!="")&(p.road!="plank"),iterations=2)
    lowland&=~oval(p,(7,74,17,83),(17,71,24,80),(30,69,42,77),(34,86,42,89),(47,87,52,93))
    lowland&=patch(p,(2,90,5,92),(6,50,73,105))
    field=lowland|(p.road=="plank")
    sea=(patch(p,(0,38,79,85))|oval(p,(0,50,14,88),(57,56,90,87)))&~field
    sea&=~patch(p,(0,84,10,87),(32,85,43,92),(66,75,85,88))
    layout(p,field,water=sea,forest=~(field|sea),liquid="sea")
    marker(p,2,91,"left","12")
    front(p,"zone_196","$sea",mat="slate")
    front(p,"zone_194","$hotel",mat="rose")
    front(p,LOW,"$railway",mat="slate")
    mooring(p,12,73,24,75)
    mooring(p,22,76,24,80)
    mooring(p,14,76,16,83)
    mooring(p,35,70,37,77)
    mooring(p,34,68,40,70)
    rise(p,47,75,49,76,5,9)
    rise(p,54,84,56,85,2,6,"grass")
    rail(p,"piling",(12,73,16,73),(24,76,24,79),(14,77,14,80),(37,72,37,74),(39,68,40,68))
    rail(p,"iron",(19,81,21,81),(30,87,33,87),(39,78,42,78),(50,77,53,77),
                    (46,69,46,72),(58,68,63,68),(61,65,65,65),(66,67,66,70),(63,84,65,84))
    rail(p,"white",(10,89,12,89),(9,93,12,93),(19,94,22,94),(19,96,20,96),(23,99,27,99),
                   (39,93,41,93),(47,97,53,97),(63,98,66,98),(67,89,67,90),(39,82,41,82),
                   (47,85,50,85))
    for r in ((11,94,14,94),(22,95,26,95),(29,95,31,96),(39,96,42,97),(47,98,51,98),
              (58,98,61,98),(63,85,65,85),(49,74,51,74),(59,69,60,70),(51,78,53,78),
              (39,83,42,84),(31,86,33,86)):p.bed("iris",r)
    for r in ((19,82,21,82),(60,72,61,74),(53,82,54,83),(45,77,46,78),
              (66,93,67,95),(42,91,43,92),(33,93,34,93),(14,93,16,94)):p.bed("mix",r)
    outdoor_fixtures(p,trees=[(12,88),(18,88),(18,95),(24,98),(32,98),(36,97),(37,93),
         (34,84),(33,80),(39,84),(48,84),(43,77),(46,74),(59,67),(63,73),(60,78),(61,82),(64,81),(69,87),(67,87),(64,74),
         (68,95),(69,91),(56,98),(46,98),(47,93),(41,91),(52,87),(53,91),(66,77)],
        lamps=[(12,90),(18,83),(24,85),(32,89),(34,79),(42,80),(45,72),(58,70),
               (52,82),(56,91),(66,92),(64,96),(47,94),(37,98),(10,92)],
        urns=[(26,84),(30,84),(52,69),(56,69),(58,91),(64,91)])
    signs(p,(9,90,"比翼市　｜　往西回１２号道路。东侧挂着列车徽章的楼是单轨列车海边站。"),
          (21,88,"往北去钓鱼台和海风旅馆。沿大道向东搭车上山，宝可梦中心在山顶站旁。"),
          (39,81,"北面的长栈桥可钓鱼。沿岸向东，上台阶到海风旅馆。"),
          (46,80,"上台阶到旅馆。向东经下坡道回车站。"),
          (57,93,"比翼单轨列车　｜　山顶站方向。上山可前往比翼道馆和１３号道路。"))
    seat(p,41,97,"海风把一阵悠长的汽笛声送到耳边。")
    seat(p,61,75,"崖下的海水由浅入深，仿佛一块渐变的蓝玻璃。")
    resident(p,16,76,"sailor","水手","我们拿绳子把两座小码头连了起来。好钓竿就在另一头那位老兄手里。","right")
    resident(p,26,93,"beauty","旅馆职员","顺着渔夫家的小路沿水边走，就能到海风旅馆。东边的海角上还可以猜谜。","up")
    resident(p,54,72,"camper","旅客","从旅馆往东是看日出的好地方。有人每天都往那儿跑。","right")
    resident(p,63,94,"clerk","站务员","请进站后从北边的车门上车。山顶站下车，往西就是宝可梦中心。","left")
    breakers(p,(10,78),(11,78),(26,75),(29,71),(39,73),(40,73),(43,68),(49,61),
             (60,59),(61,60),(68,69),(69,70),(11,68),(15,65),(32,63))
    p.linking([(3,91),(15,91),(15,74),(23,74),(23,85),(28,84),(28,91),(39,95),
               (61,91),(55,88),(56,81),(48,81),(48,71),(54,69),(64,68),(60,80),
               (36,79),(36,69),(40,70)])



@quarter("coumarine_hill",path="promenade")
def hillside(p):
    # Door-side battle has its own forecourt. Keep both approaches open
    # during the rival's visit. Descent from the station has one turn.
    pin(p,spawn=(60,84))
    route(p,3,(43,108),(43,65))
    route(p,3,(43,84),(72,84),(72,82),(70,82),(70,81))
    route(p,3,(43,96),(62,96),(65,93),(65,84))
    route(p,2,(51,80),(51,84))
    route(p,2,(60,81),(60,84))
    route(p,2,(50,93),(50,96))
    route(p,2,(59,93),(59,96))
    route(p,2,(43,99),(39,99),(33,93),(33,88),(38,83),(43,83),k="trail")
    route(p,2,(35,86),(35,76),(39,72),(43,72),k="trail")
    route(p,2,(47,73),(50,70),(55,70),(55,74),(56,75),(56,84),k="trail")
    p.square("promenade",(68,81,72,85),(57,82,62,85),(39,65,47,68),(41,71,45,74),(46,93,47,96),(41,87,45,92),(40,91,41,91),(61,81,61,82))
    p.plaza("promenade",(38,79,48,89))
    p.plaza("promenade",(39,93,47,100))
    lots=oval(p,(31,59,55,83),(25,74,49,100),(33,92,50,105),
              (52,72,80,89),(37,72,69,101),(44,84,71,100))
    lots|=patch(p,(34,60,50,77),(31,83,40,96),(48,73,75,85),(45,87,70,95),
                (40,99,47,105),(42,106,44,108),(48,70,56,80))
    lots&=~oval(p,(33,88,40,93),(53,90,56,94),(60,67,66,76),(29,72,34,77),
                (68,86,83,102),(37,75,39,80))
    pond_area=oval(p,(28,85,32,94),(31,89,39,95),(34,87,38,90))
    keep=ndimage.binary_dilation(p.road!="",iterations=2)
    lots|=keep
    lots&=patch(p,(15,44,85,104),(42,105,44,108))
    moat=(pond_area&~ndimage.binary_dilation(p.road!=""))|oval(p,(27,90,30,94))
    lots|=patch(p,(47,72,54,79),(56,74,64,80),(35,70,52,74),(48,88,52,93),(57,88,61,93))
    moat&=~patch(p,(0,0,26,105))
    layout(p,lots&~moat,water=moat,forest=~(lots|moat))
    p.decorative=moat
    front(p,"gym_coumarine","$treetop",mat="slate")
    front(p,"center_coumarine","@clinic",mat="rose")
    front(p,HIGH,"$railway",mat="slate")
    front(p,"zone_197","$clover")
    front(p,"zone_198","$studio")
    front(p,"zone_199","$loire")
    marker(p,43,108,"down","zone_189")
    runout(p,43,108,"down")
    rise(p,42,76,44,77,3,4,"grass")
    rise(p,42,101,44,102,4,5,"grass")
    rise(p,42,69,44,70,6,6)
    rise(p,64,88,66,89,2,2)
    rail(p,"white",(38,63,38,66),(48,63,48,66),(36,73,39,73),(37,78,37,81),(28,82,32,82),
         (48,87,52,87),(54,91,55,91),(57,87,61,87),(53,94,56,94),(56,99,60,99),(48,99,51,99),
         (39,94,39,97),(34,97,36,97),(32,84,32,86),(36,85,39,85),
         (70,88,73,88),(74,81,74,84),(46,103,46,104),(40,103,40,104))
    rail(p,"iron",(47,82,49,82),(53,82,54,82),(63,82,66,82),(67,86,69,86),
         (40,74,40,75),(46,74,46,75))
    outdoor_fixtures(p,trees=[(37,67),(50,66),(52,67),(35,69),(34,72),(32,79),
        (33,81),(30,84),(33,95),(38,98),(37,100),(48,100),
        (47,90),(46,91),(56,90),(63,91),(63,98),(53,99),(56,86),(59,86),(65,80),
        (76,83),(72,87),(73,86),(76,80),(32,74),(32,77),(35,63),(36,62),(53,69),(50,64),(58,73),(37,83),(47,78),(39,79),(42,92),(56,80)],
        lamps=[(39,66),(47,66),(41,72),(45,72),(41,78),(45,78),(39,84),
               (47,85),(49,81),(57,81),(64,81),(68,83),(73,84),(68,91),
               (47,95),(55,93),(62,94),(41,100),(45,100),(41,103),(45,103)],
        urns=[(40,65),(46,65),(58,81),(62,81),(67,81),(73,81),(48,93),(61,93)])
    for b in ((37,68,40,68),(46,68,49,68),(47,72,48,73),(49,81,50,81),
              (49,86,53,86),(53,95,56,95),(57,98,61,98),(65,87,67,87),
              (40,92,41,94),(35,96,38,96),(41,75,41,75),(45,75,45,75)):p.bed("mix",b)
    for b in ((62,91,63,92),(37,74,38,75),(40,71,41,71),(45,71,46,71),
              (40,87,41,89),(46,86,47,88),(53,98,55,98),(60,87,62,87),
              (31,82,32,84),(29,83,30,84),(67,91,68,93),(64,92,64,94)):p.bed("iris",b)
    signs(p,(41,67,"比翼道馆　｜　跟着藤绳，向树冠上的庭院进发。"),
          (45,82,"北　比翼道馆　｜　南　１３号道路　｜　东　宝可梦中心、山顶站。"),
          (41,96,"西　池边小径　｜　南　１３号道路。去荒地前记得补充好伤药。"),
          (62,85,"车站在东边。向西直走，在广场右转上台阶去比翼道馆。"))
    seat(p,38,87,"一阵风吹过，池面漂着的叶片荡起了小小的波纹。")
    seat(p,51,72,"抬起头，能看到道馆顶棚里悬挂的藤蔓。")
    resident(p,52,81,"breeder","园丁","比翼道馆的树冠比我爷爷的年纪还大。你在台阶上闻到花香了吗？","right")
    resident(p,35,93,"schoolkid","写生的小孩","我把山顶的花画成了黄色。山下那些是蓝紫色的，和海很配。","up")
    resident(p,49,97,"beauty","画家","从西边走一圈，也能回到上面的广场。我在池塘边画了一整个早上。","up")
    resident(p,69,85,"clerk","站务员","西边有宝可梦中心。顺着这条路一直走，再向北上台阶就是道馆。","left")
    p.linking([(70,81),(60,81),(51,80),(43,84),(43,67),(43,65),(35,80),
               (33,89),(39,99),(43,107),(50,93),(59,93),(65,94),(65,84)])



def platform(p,x,at):
    """Side-on local shuttle. The one open door lines up with the
    active boarding cell. A yellow safety line stops at that door."""
    def shuttle(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8
        v=at*16
        left=17
        right=239
        d.rectangle((left-1,v-47,right,v+4),fill="#344155")
        for off in (-44,-43,-5,-4):
            d.line((left,v+off,right,v+off),fill="#97c2d1")
        d.rounded_rectangle((left,v-39,right,v+1),radius=10,fill="#d1d3c8",outline="#332f43",width=2)
        d.rounded_rectangle((left+3,v-36,right-4,v-25),radius=6,fill="#ffffdc")
        d.rectangle((left+2,v-29,right-2,v-14),fill="#325369")
        d.line((left+2,v-12,right-2,v-12),fill="#b75944",width=4)
        d.line((left+2,v-14,right-2,v-14),fill="#ff9f5f",width=2)
        d.line((left+4,v-4,right-4,v-4),fill="#7e8187",width=3)
        for s in range(left+9,right-11,21):
            if s-3<u+11 and s+17>u-10:continue
            d.rounded_rectangle((s,v-27,s+15,v-16),2,fill="#72b2c3",outline="#112d46")
            d.line((s+1,v-24,s+5,v-24,s+7,v-26,s+13,v-26),fill="#b9ecf0",width=2)
            d.line((s+13,v-24,s+7,v-18),fill="#5691a2",width=2)
        for a in (37,192):
            d.rectangle((a,v-42,a+24,v-38),fill="#8f97a2",outline="#423965")
            d.line((a+3,v-41,a+19,v-41),fill="#ceded9")
        for s in (left+6,right-9):
            d.ellipse((s-2,v-10,s+3,v-5),fill="#fcce63",outline="#533146")
        d.rectangle((u-11,v-33,u+11,v+1),fill="#dde3d5",outline="#4d5060")
        d.line((u-6,v-31,u+6,v-31),fill="#2da170",width=2)
        d.rectangle((u-8,v-28,u+7,v+5),fill="#22253a")
        for y in [v-4,v+1,v+6]:
            d.line((u-8,y,u+7,y),fill="#b2c2cd",width=2)
        for j in range(left+17,right-15,6):
            if abs(u-j)>11:d.rectangle((j,v+9,j+3,v+10),fill="#e99e3f")
        for z in (-1,1):d.line((u-1,v+10,u+z*5-1,v+14),fill="#944c3e",width=2)
        for z in (-1,1):d.line((u-1,v+9,u+z*5-1,v+13),fill="#fff9b2",width=2)
    p.depth.append(shuttle)


@quarter(LOW+" "+HIGH,kind="inside")
def ticket_hall(p):
    from .maisons import till,counter
    base=p.id=="kalos_"+LOW
    x=10 if base else 5
    door=11 if base else 4
    if base:
        pin(p,spawn=(10,9),meet=[(8,8),(6,8)])
        require(p,HIGH,"k_monorail",msg="上山前，先和候车厅里的布拉塔诺博士打个招呼。")
    else:pin(p,spawn=(5,9))
    room(p,(2,3,13,11),(door-1,12,door+1,12),tone=2,floor="pavers")
    rug(p,(x-1,5,x+1,9),(door-1,10,door+1,11),pattern=1,tone=3)
    shift=0 if base else 8
    furniture(p,("green",2,3),("green",13,3),("green",13,11),("green",2,11),
              ("chart",3+shift,4,2),("seat",3+shift,10,3),
              ("pier",7,4),("pier",13 if base else 2,6))
    k=2 if base else 10
    till(p,k,8,k+3)
    counter(p,(k,8,k+3,8))
    resident(p,k+1,7,"clerk","列车员",
          "上方开着门的列车开往山顶。上车时请和同伴站在一起。" if base else
          "往海边站的列车已经进站，向上穿过黄线就能上车。")
    note(p,3+shift,4,"单轨时刻表　｜　海边站　⇄　山顶站。全程不停靠，全天免费运行。")
    if not base:
        resident(p,8,9,"schoolkid","学生","山顶站出来往西走，经过红屋顶的宝可梦中心，第一个大路口右转就到道馆了。","left")
    platform(p,x,3)
    p.linking([(door,11),(k+1,9),(4+shift,5),(x,5),(x,4),(door,11)])



threshold("13","zone_72",96,115,"down")
doors("power_plant_gate",("power_plant",6,26,"up"),("13",5,40,"down"))
doors("power_plant",("zone_337",5,4,"up"),("zone_338",20,13,"right"))
threshold("zone_337","power_plant",34,43,"down")
threshold("zone_338","power_plant",3,10,"left")


def windfarm(p,*spots):
    """Three-bladed turbines sit behind the fence, out of the walking
    lane. The base is solid, and each rotor has clear space around it."""
    p.art["unova_marks"]="windfarm"
    p.art["turbines"]=[]
    p.art["work_lights"]=[[x,y,6] for x,y in spots]
    for x,y in spots:
        pad=cells(x-1,y-1,x+1,y)
        support(p,pad)
        p.art["turbines"].append([x*16+8,y*16-55,35])
    def wind(pic):
        d=ImageDraw.Draw(pic)
        for x,y in spots:
            u=x*16+8;v=y*16
            # The mounting plate fills the same two rows as the
            # collision footprint, even behind the narrow mast.
            d.rounded_rectangle((u-23,v-15,u+23,v+13),5,fill="#be9160",outline="#805942")
            d.rounded_rectangle((u-22,v-14,u+22,v+10),4,fill="#aaa296",outline="#715d55")
            for i in (-18,18):
                for j in (-10,6):
                    d.ellipse((u+i-1,v+j-1,u+i+1,v+j+1),fill="#694e4f")
                    d.point((u+i,v+j-1),fill="#f7dc99")
            for off,col in ((10,"#674c48"),(7,"#918080"),(3,"#dfb27f")):
                d.ellipse((u-23,v-6,u+23,v+off),fill=col)
            d.rectangle((u-18,v-8,u+17,v+3),fill="#766375",outline="#493f59")
            d.rectangle((u-16,v-7,u+15,v-3),fill="#c2c6b9")
            d.polygon([(u-7,v),(u-3,v-60),(u+3,v-60),(u+7,v)],fill="#a19991",outline="#543f4e")
            d.polygon([(u-5,v-3),(u-2,v-58),(u+1,v-58),(u+1,v-3)],fill="#ffefc7")
            d.line((u-3,v-31,u+3,v-31),fill="#c44f3d",width=6)
            d.line((u-5,v-18,u+5,v-18),fill="#c44f3d",width=6)
            d.line((u-3,v-30,u,v-30),fill="#fa8357",width=4)
            d.line((u-4,v-17,u,v-17),fill="#fa8357",width=4)
            d.rounded_rectangle((u-10,v-61,u+11,v-50),radius=3,fill="#abd2d5",outline="#433750")
            d.line((u-7,v-60,u+7,v-60),fill="#fffcd8",width=2)
    p.depth.append(wind)


def solar(p,*spots):
    """Tilted banks of photovoltaic cells mark the plant's access road."""
    for x,y in spots:support(p,cells(x,y-1,x+3,y))
    def panels(pic):
        d=ImageDraw.Draw(pic)
        for x,y in spots:
            u=x*16;v=y*16
            d.rectangle((u+3,v+5,u+61,v+12),fill="#996351")
            for a in (u+7,u+54):
                d.rectangle((a,v-5,a+4,v+10),fill="#87757a",outline="#494456")
                d.line((a+1,v,a+1,v+8),fill="#e4dec8")
            d.rectangle((u,v-24,u+63,v+4),fill="#746879",outline="#433957",width=2)
            d.rectangle((u+2,v-23,u+61,v+1),fill="#403860",outline="#ddddc6",width=2)
            for j in range(3):
                for i in range(5):
                    a=u+5+i*11;h=v-20+j*7
                    d.rectangle((a,h,a+9,h+5),fill="#446295" if (i+2*j+x)%5 else "#5185a8")
                    d.line((a,h,a+6,h),fill="#75a6b7")
                    if (i+j)%4==0:d.line((a+2,h+4,a+5,h+1),fill="#7cb5d5")
    p.depth.append(panels)


@quarter("13",base="dunes",path="trail")
def badlands(p):
    # Separate the two scientists at the northern checkpost from the
    # sentry on the western branch and the encounter at the south gate.
    pin(p,spawn=(120,25),meet=[(56,71),(98,108),(65,71)],
        stage={"k_mountain":[(122,24),(118,24)]},side8=(84,58))
    main=[(120,20),(120,36),(111,45),(111,53),(116,58),(116,69),(108,77),
          (100,77),(95,82),(95,94),(100,99),(100,104),(96,108),(96,115)]
    west=[(112,47),(100,47),(93,54),(78,54),(70,62),(70,69),(66,73),(49,73),(49,71)]
    ring=[(120,32),(129,32),(133,28),(137,28),(139,30),(139,39),(132,46),(115,46),(111,47)]
    east=[(116,64),(127,64),(139,76),(139,81),(134,86),(124,86),(116,78),(109,78)]
    loop=[(99,47),(91,39),(79,39),(74,44),(74,49),(79,54)]
    fieldwork=[(58,73),(58,79),(71,92),(79,92),(83,88),(95,88)]
    spur=[(71,92),(71,97),(74,100),(77,100),(77,92)]
    direct=[(70,69),(79,78),(88,78),(95,85)]
    for line in (main,west):route(p,3,*line)
    for line in (ring,east,loop,fieldwork,spur,direct):route(p,2,*line,k="dirt")
    p.square("pavers",(117,20,123,25),(94,109,98,114))
    p.square("sandstone",(47,71,52,75),(52,72,58,74))
    p.square("sandstone",(108,45,113,49))
    land=ndimage.binary_dilation(p.road!="",iterations=2)
    land|=oval(p,(111,18,128,34),(107,39,122,54),(107,57,126,68),(98,70,115,81),(85,79,102,96),
           (90,99,106,112),(99,38,110,48),(82,33,94,44),(71,37,84,50),(74,48,89,60),
           (63,58,75,74),(45,65,58,80),(48,70,71,77),(55,75,66,85),(65,88,83,101),
           (122,60,136,68),(129,71,146,86),(115,78,128,90),(132,23,145,42),
           (72,71,85,82),(80,75,94,83),(90,42,104,56))
    land|=patch(p,(116,15,124,23),(43,64,58,74),(73,92,78,100),(137,73,142,82),
                  (53,69,68,74),(78,37,82,42),(77,54,86,58),(134,26,139,42))
    land&=~oval(p,(103,49,109,54),(96,59,111,72),(123,34,133,41),(92,95,96,99),
                (57,65,64,69),(79,65,98,74),(122,69,129,79),(130,79,135,83))
    land&=patch(p,(33,21,159,111),(116,15,124,20),(94,112,98,114),(96,115,96,115))
    layout(p,land,bank="bluff")
    trestle(p,100,77,108)
    trestle(p,77,78,84)
    trestle(p,122,46,129)
    front(p,"zone_189","$border",mat="slate",pave="pavers")
    front(p,"power_plant_gate","$service_station",mat="slate",pave="sandstone")
    p.art["plant_gate"]=["res://assets/street_layers/architecture/k_service_"+state+".png"
                         for state in ("station","access","online")]
    require(p,"power_plant_gate","k_power_pass",msg="门口的读卡器亮着红灯。放行证掉在入口以东的大岩石附近。")
    require(p,"zone_72","k_giant",msg="城北还在检修。去西边的发电厂恢复供电，再看看南边路口等着的人。")
    marker(p,96,115,"down","zone_72")
    runout(p,96,115,"down")
    rise(p,119,29,121,30,5,5,"rock")
    rise(p,115,60,117,61,5,6,"rock")
    rise(p,69,65,71,66,4,4,"rock")
    rise(p,94,90,96,91,4,5,"rock")
    solar(p,(54,68),(58,71),(63,76),(48,77),(81,52),(88,37),(133,35),(123,84))
    windfarm(p,(116,26),(106,44),(88,53),(67,63),(79,91),(104,104),(123,65),(135,75))
    rail(p,"iron",(46,71,47,71),(51,71,54,71),(44,74,46,74),(53,75,56,75),
         (113,27,117,27),(123,28,125,28),(102,45,107,45),(123,66,126,66),
         (91,110,94,110),(98,110,101,110),(68,95,69,95),(80,93,82,93))
    rail(p,"fence",(78,56,82,56),(81,42,84,42),(95,49,99,49),(110,42,114,42),(78,34,83,34),(117,66,120,66),(130,63,132,63),
         (135,39,137,39),(110,64,112,64),(109,74,112,74),(97,81,97,84),
         (90,86,93,86),(54,80,55,80),(67,77,69,77),(118,79,121,79))
    place(p,"rock",(124,23),(113,23),(117,34),(124,34),(108,42),(113,44),(106,49),(117,49),(121,43),(99,42),(93,48),(92,36),
        (74,41),(78,47),(76,50),(78,57),(65,60),(86,58),(64,70),(66,70),(62,75),
        (47,78),(45,76),(52,78),(60,77),(57,77),(70,96),(76,97),(83,90),(90,82),(96,101),(94,103),(103,100),
        (94,109),(124,62),(130,67),(133,76),(142,77),(139,84),(119,81),(138,34),
        (132,30),(137,25),(135,28),(99,80),(113,70),(118,58),(131,49))
    signs(p,(118,26,"１３号道路　｜　沿风车往南。黄砖路口西行前往发电厂，南行通往密阿雷市。"),
          (108,45,"西　卡洛斯发电厂　｜　南　密阿雷市　｜　北　比翼市。"),
          (69,72,"西面的灰色厂房是发电厂入口。向东过木桥，从南边的石阶下山。"),
          (97,87,"往南下石阶去密阿雷市。向西经采石场到发电厂。"),
          (94,107,"南　密阿雷市北门　｜　北　比翼市。西侧的检修道通往发电厂。"))
    seat(p,113,51,"配电箱旁的座椅背着风。远处的叶片在沙尘中缓缓转动。")
    resident(p,51,73,"scientist","值班员","进门的路上能看到三个太阳能板。要是有通行证，读卡器会自动感应。","right")
    resident(p,100,108,"hiker","测绘员","从南门沿西边的台阶上去，穿过采石场就能走到发电厂。","left")
    for x,y,d in ((82,39,-1),(142,80,1),(73,98,1),(86,79,-1),(134,31,1),
                  (72,46,1),(120,80,-1),(96,48,1)):
        obstacle(p,x,y,"rock",(x+d,y))
    # Loose rock beds occupy the insides of bends. A clear service track
    # threads the flats and two scree fans cross the road.
    bed=oval(p,(110,32,125,44),(101,45,109,51),(113,52,119,59),(105,61,117,65),(94,72,112,78),
          (125,67,140,80),(138,28,144,43),(125,42,131,49),(87,42,100,54),
          (72,40,82,54),(71,49,78,60),(65,57,71,64),(83,75,94,84),(59,78,72,94),
          (74,93,80,98),(90,92,103,96),(93,99,99,104),(111,80,125,87))
    grit=bed&p.dry&~np.isin(p.road,list(("pavers","plank","sandstone")))
    for a,b in p.reserved:grit[b,a]=False
    habitat(p,grit,"rough_terrain")
    p.linking([(120,20),(120,34),(111,47),(112,54),(116,64),(109,77),(95,84),(96,114)])
    p.linking([(110,47),(99,47),(79,54),(70,63),(70,69),(65,72),(56,72),(49,71),
               (58,79),(71,92),(71,98),(77,95),(95,88)])
    p.linking([(119,32),(137,28),(137,38),(128,46),(116,32),(94,46),(79,38),(74,47),(84,57)])
    p.linking([(116,64),(134,72),(141,80),(135,86),(113,78),(89,81),(70,69)])



def trestle(p,l,y,r):
    """Two mouths of an eroded gully disappear under a narrow timber
    span. Solid headwalls end at the fence, leaving all three files open."""
    banks=patch(p,(l+1,y-5,r-1,y-3),(l+1,y+3,r-1,y+5))
    deck=patch(p,(l,y-2,r,y+2))
    b=deck&~p.dry
    if (deck&p.wet).any():raise ValueError("trestle over stream")
    for j,i in np.argwhere(b):
        p.hard.discard((int(i),int(j)))
    p.dry[b]=True
    p.fixed[b]=False
    p.land[deck]="plank"
    p.road[banks]=""
    support(p,{(int(i),int(j)) for j,i in np.argwhere(banks)})
    p.square("plank",(l,y-1,r,y+1))
    rail(p,"piling",(l+1,y-2,r-1,y-2),(l+1,y+2,r-1,y+2))
    def cleft(pic):
        d=ImageDraw.Draw(pic)
        a=l*16+16;u=r*16-1
        for rel in (-5,3):
            v=(y+rel)*16
            for n,clr in enumerate(("#925144","#713f40","#653844","#4a3344")):
                tip=8-2*n
                points=[(a+n*4,v),(a+16+n*3,v+tip),(a+32+n*2,v+tip),
                        (a+42,v+1),(u-n*4,v+3),(u-n*4,v+47),
                        (u-19-n*3,v+44),(a+21+n*2,v+42),(a+n*4,v+47)]
                if rel<0:points=[(i,2*v+47-j)for i,j in points]
                d.polygon(points,fill=clr)
            for i in range(7):
                q=a+15+speckle(i,l,rel+7)%(u-a-31)
                h=v+9+speckle(i,y,18)%28
                d.line((q-3,h,q+5,h),fill="#694449",width=2)
            for i,j in [(a,1),(u-3,-1)]:
                for z in [0,13,24,39]:
                    d.line((i,v+z,i+j*3,v+z+3,i+j*3,v+z+8),fill="#d89a60",width=2)
            for h in (a+8,u-12):
                d.rectangle((h,v,h+5,v+47),fill="#553843",outline="#382b3b")
                d.line((h+1,v+2,h+1,v+43),fill="#97654d",width=2)
                for k in (8,33):
                    d.line((h,v+k,h+4,v+k),fill="#352e40",width=3)
                    d.line((h,v+k-1,h+3,v+k-1),fill="#ae9c8d")
        for i in [a-3,u+1]:
            for j in [y-1,y,y+1]:
                d.rectangle((i,j*16+1,i+3,j*16+14),fill="#987155",outline="#71464a")
    p.depth.append(cleft)



def dynamo(p,*specs):
    from .moorings import turbine,accumulator
    # Rebuild the panel indicators from the machines on this floor.
    lamps=p.art["work_lights"]=[]
    for key,x,y in specs:
        if not p.hall[y:y+3,x:x+3].all():raise ValueError((p.id,"outside plant",key,x,y))
        support(p,cells(x,y,x+2,y+2))
        lamps.append([x+1,y+2])
    def run(pic):
        d=ImageDraw.Draw(pic)
        for key,x,y in specs:
            if key=="cell":accumulator(d,x,y,"#62aaad")
            else:
                u=x*16;v=y*16
                d.rounded_rectangle((u,v-4,u+47,v+46),radius=5,fill="#655e72",outline="#372c48")
                d.rounded_rectangle((u+2,v-4,u+45,v+40),radius=5,fill="#87939c",outline="#b9d5dd")
                turbine(d,u+24,v+17,17,x+y*.5)
                for a in (u+3,u+37):d.line((a,v+43,a+6,v+43),fill="#edb051",width=2)
    p.depth.append(run)


def caution(p,*lines):
    def linesman(pic):
        d=ImageDraw.Draw(pic)
        for l,t,r,b in lines:
            a=l*16+8;v=t*16+8;h=b*16+8;u=r*16+8
            d.line((a,v,u,h),fill="#514957",width=5)
            if t==b:
                for x in range(a,u,7):
                    d.line((x,v+2,x+3,v-2),fill="#ffcc61",width=3)
            else:
                for y in range(v,h,7):
                    d.line((a-2,y,a+2,y+3),fill="#ffcc61",width=3)
    p.depth.insert(0,linesman)


@quarter("power_plant_gate",kind="inside")
def checkpost(p):
    pin(p,spawn=(6,33))
    room(p,(4,26,8,40),(2,28,10,37),tone=2,floor="quay")
    dynamo(p,("cell",8,28),("rotor",2,28),("cell",2,35),("rotor",8,35))
    caution(p,(4,31,4,34),(8,31,8,34),(4,38,4,39),(7,38,7,39))
    furniture(p,("chart",9,33,2),("work",2,33,2),("pier",4,26),("pier",8,26))
    note(p,9,33,"北门　配电大厅　｜　大厅右边是值班室，左上方是发电车间。")
    note(p,2,33,"请将通行证靠近读卡器。屏幕上出现了“允许进入”。")
    require(p,"power_plant","k_power_pass",msg="进配电大厅需要发电厂通行证。")
    p.linking([(5,39),(3,34),(9,34),(6,27)])


@quarter("power_plant",kind="inside")
def grid(p):
    pin(p,spawn=(10,20),meet=[(10,10),(12,10),(15,10)],side8=(5,15))
    room(p,(4,4,17,19),(3,7,6,16),(16,10,20,16),(8,18,12,25),(6,17,14,21),
         tone=2,floor="quay",windows=[(8,4,3),(13,4,3)],zoom=1.78)
    dynamo(p,("cell",3,9),("cell",15,6),("rotor",7,15),("rotor",12,15),
            ("cell",4,17),("cell",15,17))
    caution(p,(7,11,14,11),(7,14,14,14),(7,9,7,11),(14,9,14,11),
            (9,15,9,18),(11,15,11,18),(9,22,9,24),(11,22,11,24),
            (16,12,19,12),(16,14,19,14))
    furniture(p,("work",8,7,6),("tv",9,4,3),("pier",4,4),("pier",6,4),
              ("pier",8,20),("pier",12,20),("chart",17,10,3),("desk",18,16,3))
    note(p,10,7,"配电日志　｜　北环区正常负载六千。请勿在高峰期合并外接线路。")
    note(p,18,10,"右侧通道　值班室。西北门　发电车间。南侧警戒线　１３号道路。")
    note(p,4,11,"储能单元　｜　调度室的指示灯和城里的用电状态同步。")
    p.linking([(10,24),(10,13),(5,13),(5,14),(7,9),(5,5),(11,8),(11,12),(19,13),(10,21)])


@quarter("zone_337",kind="inside")
def generators(p):
    pin(p,spawn=(34,40))
    room(p,(27,27,41,39),(24,30,44,37),(30,40,38,42),(33,43,35,43),
         tone=2,floor="slate",windows=[(28,27,3),(38,27,3)],zoom=1.84)
    p.land[patch(p,(33,28,35,42),(27,34,41,35),(28,30,40,31))]="quay"
    dynamo(p,*[("rotor",x,y) for y in (31,36) for x in (24,29,37,42) if x not in (24,42) or y==31],
           ("cell",28,27),("cell",38,27))
    caution(p,(32,31,32,40),(36,31,36,40),(25,35,31,35),(37,35,43,35))
    furniture(p,("work",32,28,5),("desk",25,36,2),("desk",42,36,2),("pier",31,40),("pier",37,40))
    resident(p,35,29,"scientist","调度员","我在这里盯着负载。风车吃风，光伏板晒太阳，等入夜了就由蓄电池补上。","left")
    note(p,34,28,"监控屏里能看见海岸的风和石壁投下的影子。")
    note(p,29,33,"三号机组　｜　工作时从廊桥经过，留意黄色警戒线。")
    note(p,38,38,"风电机组　｜　北口的风力最稳，城南的机组只在顺风时工作。")
    p.linking([(34,42),(34,34),(27,34),(27,31),(33,29),(40,31),(40,34),(41,37),(34,39)])


@quarter("zone_338",kind="inside")
def first_aid(p):
    pin(p,spawn=(7,10))
    room(p,(5,5,16,14),(3,9,5,11),tone=4,floor="promenade",windows=[(9,5,3)])
    rug(p,(10,9,14,13),tone=1)
    furniture(p,("bed",6,5),("bed",9,5),("green",5,5),("chart",13,5,3),("shelf",16,6),
              ("tea",11,11,3),("seat",11,13,3),("tv",15,9,2),("green",6,14),("desk",8,13,2))
    resident(p,8,7,"nurse","值班护士","这里可以歇脚。让我给伙伴们做个检查吧。")
    p.npcs[-1]["heal"]=True
    resident(p,14,10,"scientist","技工","轮班时我会去大厅西边看看。那里的蓄电池附近掉了一张招式学习器。","left")
    note(p,14,5,"十三号道路检修图　｜　厂区向东还有一条岔道，沿着南边的短木桥能抄近路回城。")
    p.linking([(4,10),(8,8),(14,6),(15,11),(10,12)])
