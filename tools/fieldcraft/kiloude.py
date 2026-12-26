"""TMV stations and the garden terraces at Kiloude."""
from PIL import ImageDraw
from scipy import ndimage
import numpy as np
from .plan import cells
from .kalos import (quarter,pin,layout,patch,oval,strip,route,marker,threshold,
                    front,rail,signs,rise,seat,outdoor_fixtures,resident,place,habitat)
from .pavillon import doors,room,furniture,install,rug,note
from .escarpment import tell
from .coronation import medallion,field_lines,basin
from .maisons import till,counter
from .arrondissements import service_tracks
from .details import mosaic,stairs
from .districts import support
from .promenades import fountain
from .tiles import speckle

U,D,L,R="up","down","left","right"

doors("lumiose_station",("lumiose_north_east",10,31,D),("kiloude_station",31,13,U))
doors("kiloude_station",("kiloude",11,86,D),("lumiose_station",11,73,U))
doors("kiloude",("kiloude_station",20,88,U),("zone_235",32,89,U),
    ("center_kiloude",40,89,U),("zone_240",58,89,U),("zone_237",25,74,U),
    ("zone_238",25,58,U),("zone_239",36,58,U),("battle_maison",46,74,U),
    ("friend_safari_gate",68,57,U))
doors("battle_maison",("kiloude",12,21,D),("zone_242",12,5,U))
threshold("zone_242","battle_maison",18,28,D)
doors("friend_safari_gate",("kiloude",8,17,D),("friend_safari",10,5,U))
threshold("friend_safari","friend_safari_gate",23,37,D)


def express(p,platform,left,right,boarding,west):
    """The bright train door stays flush
    with the one break in the tactile yellow pavement."""
    def train(pic):
        d=ImageDraw.Draw(pic)
        a=left*16+2;b=platform*16;c=(right+1)*16-3
        ink="#343448";chrome="#768799";rim="#fff3cf"
        u=16*boarding+8
        def nose(j):
            return a+j if west else c-j
        def part(x,y,h,w,color):
            d.rectangle((x,b+y,x+w-1,b+y+h-1),fill=color)
        d.rectangle((a-2,b-60,c+2,b-1),fill="#31344c")
        for y in (-56,-50,-9,-4):part(a,y,2,c-a,chrome)
        pts=[(nose(x),b+y) for x,y in [(0,-9),(7,-19),(18,-27),(38,-40),(52,-44),
               (c-a-5,-44),(c-a,-40),(c-a,-4),(c-a-24,-2),(32,-2),(4,-5)]]
        d.polygon(pts,fill="#dfebe0",outline=ink,width=2)
        l,r=(a+42,c-1) if west else (a+1,c-42)
        part(l,-41,4,r-l,rim)
        part(l,-34,16,r-l,ink)
        part(l,-16,6,r-l,"#284978")
        part(l,-9,4,r-l,"#5e94be")
        part(l,-11,2,r-l,"#e89e51")
        for v in range(l+6,r-12,18):
            if abs(v-u)<24:continue
            d.rounded_rectangle((v,b-32,v+13,b-21),radius=2,fill="#5f9bb8",outline="#221e38")
            d.line((v+1,b-30,v+10,b-30),fill="#98dcef",width=2)
            d.line((v+3,b-26,v+8,b-30),fill=rim,width=2)
        for offs,y,w,h,color in ((-14,-41,29,40,ink),(-12,-40,25,38,"#96adab"),(-10,-37,21,39,"#27263a"),
                (-8,-36,17,3,"#37b378"),(-7,-35,15,1,"#e2ffa8"),(-11,-6,23,9,"#697989")):
            part(u+offs,y,h,w,color)
        for dy in [-5,-1,3]:part(u-10,dy,2,21,rim)
        d.polygon([(nose(n),b+y)for n,y in [(14,-20),(37,-35),(42,-34),(42,-17),(18,-17)]],fill="#36546c",outline=ink)
        d.line((nose(19),b-20,nose(38),b-32),fill="#87d6de",width=3)
        d.line((nose(7),b-14,nose(46),b-14),fill="#2a5084",width=4)
        d.line((nose(12),b-13,nose(22),b-13),fill="#ffe990",width=2)
        for at in range(a+3,c-4,6):
            if abs(at-u)>14:d.rectangle((at,b+6,at+3,b+8),fill="#eea844",outline="#ba7538")
        for j,color in [(1,ink),(0,"#ffef92")]:
            d.line((u-6,b+14+j,u,b+9+j,u+6,b+14+j),fill=color,width=2)
    p.depth.append(train)


@quarter("lumiose_station",kind="inside")
def terminus(p):
    pin(p,spawn=(10,28),side1=(18,22),side2=(42,21),side3=(48,17),side4=(55,22))
    room(p,(5,17,58,27),(17,13,52,16),(7,27,21,29),(8,30,12,31),
         (50,16,57,19),(29,28,40,29),tone=2,zoom=1.78,floor="pavers",floor_ports=[(31,13)],
         windows=[(6,17,3),(13,17,2),(53,16,3)])
    tell(p,("密阿雷街道","奇楠市站"))
    p.warps[1]["to"]["kalos_denied"]="需要ＴＭＶ自由票。庆典结束后，来听听布拉塔诺博士的消息。"
    rug(p,(9,26,11,30),tone=3,pattern=1)
    guidance(p,(10,26),(10,23),(31,23),(31,14))
    for x,y,length in [(46,15,5),(53,18,5),(54,26,4),(40,20,4)]:
        lockers(p,x,y,length)
    note(p,55,18,"这里的寄物柜有一道新划痕。有人从站厅匆匆离开过。")
    furniture(p,("chart",7,18,3),("green",6,18),("green",14,18),
         ("seat",19,16,4),("seat",25,16,3),("seat",34,16,3),("seat",39,16,4),
         ("tv",18,19,3),("green",27,25),("green",33,27),("seat",29,28,4),("chart",35,27,4),("green",18,16),("green",43,16),
         ("pier",28,19),("pier",34,19),("pier",14,25),("pier",24,25),
         ("pier",38,21),("pier",45,21),("pier",52,21),
         ("green",6,26),("green",21,28),("seat",17,26,4),
         ("green",46,26),("seat",48,26,4),("green",53,26),
         ("shelf",41,26,3),("seat",6,22,2),("seat",23,20,3),
         ("seat",36,18,2),("display",50,19,2),("green",57,17))
    till(p,9,20,16)
    counter(p,(9,20,16,20))
    resident(p,12,19,"clerk","站务员","往奇楠市请向右走，看到蓝色地砖向北转。检票的地方亮着绿灯。")
    resident(p,29,18,"clerk","检票员","从正中的车门上车。要是没有自由票，就先到左侧的候车区看看。","right")
    resident(p,23,15,"schoolkid","乘客","从站台向东走，行李房后面常有人偷偷摸摸的。","right")
    resident(p,34,27,"woman","游客","检票口正对着的路线图标出了所有通往广场的路。")
    resident(p,50,24,"gentleman","拾得物管理员","找东西就沿着站台走到头。寄物柜旁边的角落也别漏了。","left")
    note(p,9,18,"ＴＭＶ售票处　·　车站的正门通向密阿雷北侧的环形大街。")
    note(p,19,19,"本次列车直达奇楠市。站台地面设有黄色警戒线。")
    note(p,36,27,"附近的广场和出租车都能通到这里。终点是奇楠市。")
    note(p,43,26,"招领处收着一只落在末班车上的手提箱。")
    express(p,13,17,52,31,False)
    p.linking([(10,30),(12,21),(18,23),(31,23),(31,14),(42,22),(48,18),(55,23),(10,28)])


@quarter("kiloude_station",kind="inside")
def local_station(p):
    pin(p,spawn=(11,79))
    room(p,(3,73,21,83),(6,82,17,84),(9,85,13,86),tone=1,
           floor="pavers",floor_ports=[(11,73)],zoom=1.89)
    tell(p,("奇楠市","密阿雷站"))
    guidance(p,(11,82),(11,74))
    express(p,73,3,21,11,True)
    rug(p,(10,82,12,85),tone=3,pattern=1)
    furniture(p,("green",3,76),("green",21,76),("seat",4,76,4),("seat",16,76,4),
        ("pier",9,76),("pier",13,76),("chart",4,79,2),("green",4,82),
        ("tv",15,79,2),("shelf",18,78,3),("seat",6,83,3))
    lockers(p,4,81,3)
    till(p,16,81,20)
    counter(p,(16,81,20,81))
    resident(p,18,80,"clerk","车站职员","东边的柜台可以暂存失物。回密阿雷请沿蓝色地砖走到北面。")
    resident(p,7,78,"schoolkid","等车的学生","考考你，知道这趟车开往哪里吗？","right")
    p.npcs[-1]["kiloude_duty"]="platform"
    resident(p,14,83,"camper","对战迷","向右沿着街道走，过宝可梦中心的路口就转向北，正前面就是对战屋。","left")
    note(p,5,79,"这里是奇楠市站。请在南门出站。")
    note(p,15,79,"站台广播　开往密阿雷的列车就要出发了。")
    p.linking([(11,85),(11,74),(7,79),(18,82),(11,79)])



def guidance(p,*points):
    """Blue glazed border down the centre of a wider slate walk."""
    floor=strip(p,3,*points)
    p.land[floor]="quay"
    def edging(pic):
        d=ImageDraw.Draw(pic)
        pts=[(u*16+8,v*16+8)for u,v in points]
        for w,c in [(7,"#405672"),(5,"#4b8bc3"),(3,"#7eb6de")]:
            d.line(pts,fill=c,width=w,joint="curve")
        for x,y in pts[1:-1]:
            d.ellipse((x-6,y-6,x+6,y+6),fill="#385473",outline="#f3d898")
            d.ellipse((x-3,y-3,x+3,y+3),fill="#f7ffe7")
        for (x,y),(a,b) in zip(pts,pts[1:]):
            ux,uy=np.sign(a-x),np.sign(b-y)
            for delta in range(20,max(abs(a-x),abs(b-y))-8,64):
                z=x+delta*ux;t=y+delta*uy
                for k in (0,5):
                    def q(i,j):return int(z+ux*(i+k)-uy*j),int(t+uy*(i+k)+ux*j)
                    d.line([q(-2,-4),q(1,0),q(-2,4)],fill="#264260",width=3)
                    d.line([q(-2,-3),q(1,0),q(-2,3)],fill="#fff0cf",width=2)
    p.depth.append(edging)


def lockers(p,x,y,length):
    support(p,cells(x,y,x+length-1,y))
    def storage(pic):
        d=ImageDraw.Draw(pic)
        for i in range(length):
            a=(x+i)*16;b=y*16+14
            d.rectangle((a,b-25,a+15,b),fill="#36516d",outline="#333349")
            for pos in (b-12,b-24):
                d.rectangle((a+1,pos,a+14,pos+10),fill=["#6297a9","#a7b6ab","#4f8091"][(x+i)%3])
                d.line((a+1,pos,a+14,pos),fill="#ebf6e5")
                d.line((a+3,pos+3,a+7,pos+3),fill="#fbedb4")
                d.rectangle((a+10,pos+4,a+12,pos+7),fill="#283f5d")
    p.depth.append(storage)



@quarter("kiloude",path="promenade")
def garden_city(p):
    pin(p,spawn=(22,93),side1=(48,51))
    route(p,3,(20,88),(20,93),(63,93),(66,90),(66,84),(60,78),(16,78))
    route(p,3,(46,78),(46,93))
    route(p,3,(46,74),(46,78))
    route(p,2,(40,89),(40,93))
    route(p,2,(58,89),(58,93))
    route(p,2,(32,89),(32,93))
    route(p,2,(25,74),(25,78))
    route(p,3,(34,78),(34,63),(29,63),(25,63),(25,58))
    route(p,3,(34,63),(58,63),(58,78))
    route(p,2,(36,58),(36,63))
    route(p,3,(58,63),(68,63),(68,57))
    route(p,2,(58,69),(68,69),(68,63))
    route(p,2,(68,69),(72,73),(72,84),(66,90),k="promenade")
    route(p,2,(72,73),(66,73),(61,78))
    route(p,3,(48,63),(48,49))
    route(p,2,(40,63),(40,52),(56,52),(56,63))
    route(p,2,(39,73),(39,78),(39,82),(52,82),(52,78))
    route(p,2,(34,76),(27,83),(20,83),(16,79),(16,68),(21,63),(26,63))
    route(p,2,(20,93),(23,96),(34,96),(37,93))
    route(p,2,(55,93),(59,97),(67,97),(72,92),(72,84))
    p.square("pavers",(16,89,24,92),(38,90,42,93),(31,90,33,91),(57,90,59,91),
             (41,75,51,78),(23,75,27,76),(65,58,71,61),(23,59,27,61),
             (34,59,38,61),(43,49,53,54))
    p.plaza("promenade",(41,77,51,82),(31,74,37,80),(55,60,61,66),(43,60,53,66))
    ground=ndimage.binary_dilation(p.road!="",iterations=2)|oval(p,(12,83,39,99),
         (34,80,75,98),(55,77,77,96),(37,42,62,62),(10,59,31,84),(18,51,41,70),
         (23,67,65,84),(52,49,80,71),(59,58,78,83),(15,73,33,85),(28,60,66,78))
    ground&=~oval(p,(14,62,17,64),(30,57,31,59),(21,65,28,69),(40,53,44,58),
                   (52,54,55,60),(61,66,66,68),(67,83,69,85),(32,84,35,87))
    ground|=patch(p,(16,84,24,88),(30,85,34,90),(38,85,42,89),(56,85,60,89),
                 (23,68,27,75),(40,66,52,74),(22,54,38,58),(64,51,72,58),
                 (31,62,37,79),(55,62,60,79),(42,47,54,53),(38,50,42,63),
                 (56,50,57,63),(18,77,59,82),(20,91,65,95),(44,79,48,90))
    ground&=~patch(p,(13,66,16,73),(11,81,14,89),(26,83,29,86),(13,56,20,61),(37,68,39,72),(34,83,36,86),(75,51,82,69))
    stream=oval(p,(35,38,61,49),(29,40,42,50),(57,40,66,49),(62,44,70,52))
    stream|=oval(p,(35,46,43,55),(53,45,60,54))
    stream&=~patch(p,(35,53,57,56),(39,50,57,54),(61,50,72,57))
    stream&=~oval(p,(58,40,64,45),(29,46,34,48))
    stream&=~patch(p,(42,49,54,50))
    rock=patch(p,(14,62,34,70),(38,56,57,60),(30,38,69,46),
               (17,82,23,87),(28,81,43,88),(54,70,65,76))
    layout(p,ground,water=stream,forest=~(rock|ground|stream),bank="bank")
    p.road[~p.dry]=""
    p.decorative=stream
    tell(p,("宝可梦中心","练习生的家","奇楠市站","写生小屋","花圃小屋","明信片之家",
            "茶室","对战屋","朋友狩猎区"))
    for target,style in [("kiloude_station","$railway"),("zone_235","$rue"),("center_kiloude","@clinic"),
            ("zone_240","$rose"),("zone_237","$studio"),("zone_238","$sage"),("zone_239","$cress"),
            ("battle_maison","$jouste"),("friend_safari_gate","$safari")]:
        front(p,target,style,depth=7 if target=="battle_maison" else 5,mat="rose" if target=="center_kiloude" else "slate")
    service_tracks(p,4,85,14)
    rise(p,45,82,47,83,4,4)
    rise(p,33,69,35,70,5,4)
    rise(p,57,69,59,70,5,3)
    rise(p,47,57,49,58,3,3)
    outdoor_fixtures(p,trees=[(14,90),(19,97),(26,89),(29,91),(36,87),(37,90),
        (51,88),(55,89),(62,89),(68,93),(54,96),(75,86),(70,80),
        (62,81),(64,75),(66,81),(69,67),(74,73),(76,64),(74,58),
        (62,56),(64,60),(53,52),(44,51),(38,53),(30,58),(21,60),(16,65),
        (21,71),(29,71),(31,75),(38,74),(40,81),(51,81),(55,73)],
        seats=[(25,91),(38,95),(51,95),(69,91),(26,80),(61,80),(62,61),(52,50),(28,64)],
        lamps=[(16,90),(23,90),(30,92),(43,92),(49,92),(61,92),
            (43,76),(49,76),(32,72),(36,72),(56,72),(60,72),(46,55),(50,55),(66,60),(70,60)])
    rail(p,"iron",(20,82,26,82),(31,82,36,82),(54,82,60,82),
         (30,67,32,67),(36,67,39,67),(54,67,56,67),(60,67,64,67),
         (37,83,40,83),(52,83,55,83),(43,49,46,49),(50,49,53,49))
    rail(p,"hedge",(27,94,34,94),(35,88,35,91),(50,90,55,90),(64,83,64,87),
         (18,73,20,73),(28,73,30,73),(52,74,55,74),(29,59,29,61),
         (38,61,38,62),(61,57,61,59),(64,64,66,64),(70,64,73,64))
    rail(p,"white",(14,91,14,95),(37,97,44,97),(48,97,54,97),(70,76,70,78),
        (23,66,27,66),(30,61,33,61),(43,53,43,56),(53,53,53,56))
    p.bed("rose",(23,89,29,91),(28,95,34,95),(40,95,44,97),(48,95,52,97),
        (50,91,55,92),(27,75,32,77),(40,75,42,76),(50,75,55,76),
        (44,54,47,56),(49,54,52,56),(42,50,44,51),(52,50,54,51))
    p.bed("iris",(21,57,23,62),(27,56,30,62),(30,56,33,60),(62,57,66,61),
        (70,58,74,63),(63,65,67,68),(71,67,74,70),(17,70,21,75),(18,80,24,81),
        (48,86,53,87),(36,87,40,89),(64,86,65,89),(66,93,71,95))
    p.bed("mix",(27,80,31,82),(16,80,20,83),(53,79,58,81),(40,81,43,82),
        (49,81,52,82),(53,68,56,72),(32,65,35,66),(37,63,44,66))
    signs(p,(22,92,"奇楠市站　朝东到宝可梦中心。路口沿着阶梯往北是对战屋。"),
        (48,86,"上层是对战屋，后面有两条登山步道。西边是花圃，东边通往朋友狩猎区。"),
        (55,62,"北边的水池旁经常有训练家切磋。参加过对战屋的比赛后，再去看看吧。"),
        (66,62,"朋友狩猎区　先在柜台选名片，带上精灵球再出门。"))
    resident(p,65,79,"ranger","巡护员","右手边这条小路从树林外绕到狩猎区，不经过对战屋。","left")
    resident(p,34,92,"blackbelt","道场学徒","我同伴在车站旁的屋子里。她一直想看看落英缤纷。","down")
    resident(p,28,77,"schoolkid","画友","前面那个学生把粉蝶画得可像了，我也带了画册。","left")
    resident(p,52,94,"youngster","小客人","茶室里那个小不点知道好多钢属性招式。","right")
    resident(p,42,78,"beauty","双打选手","差一个伙伴？多人对战可以和别的训练家一起出场。","up")
    resident(p,40,55,"lass","写生的女孩","池面倒映着野花。总忍不住多画几笔。","up")
    for x,y in [(25,91),(38,95),(51,95),(69,91),(26,80),(61,80),(62,61),(52,50),(28,64)]:
        seat(p,x,y,"坐下来交换了一会儿对战心得。")
    outdoor_fixtures(p,trees=[(19,64),(30,66),(14,76),(22,79),(69,77),
        (70,82),(76,68),(75,87),(74,52),(62,71),(58,55),(71,89),
        (21,54),(19,56),(14,68)],
        urns=[(67,60),(69,60),(38,79),(55,78),(48,75),(44,75)])
    p.bed("mix",(27,50,31,56),(58,53,61,56),(74,65,76,71),(70,77,71,83),(17,65,21,69))
    rail(p,"fence",(74,74,74,77),(74,82,74,85),(15,70,15,74),(63,72,67,72))
    mosaic(p,48,63,"#6a997c",33)
    p.linking([(20,89),(20,93),(32,90),(40,90),(46,87),(46,75)])
    p.linking([(46,78),(25,75),(34,72),(34,63),(25,59),(36,59),(48,52)])
    p.linking([(48,52),(58,63),(68,58),(72,78),(67,96),(58,90),(20,91)])



@quarter("battle_maison",kind="inside")
def admission(p):
    pin(p,spawn=(12,18),side1=(7,10),side2=(18,10))
    room(p,(3,8,22,17),(9,5,15,20),(5,18,20,19),(11,21,13,21),tone=3,
          floor="promenade",windows=[(4,8,3),(17,8,3),(10,5,1),(14,5,1)],zoom=1.93)
    tell(p,("奇楠市","对战屋场地"))
    rug(p,(11,15,13,20),(11,6,13,11),tone=6,pattern=1)
    rug(p,(4,12,9,13),tone=0)
    rug(p,(15,12,21,13),tone=1)
    medallion(p,12,13,34)
    furniture(p,("pier",10,9),("pier",14,9),("pier",10,16),("pier",14,16),
        ("tv",6,8,2),("shelf",16,8,4),("green",4,8),("green",21,8),
        ("seat",5,18,3),("seat",17,18,3),("chart",4,15,2),("green",19,15))
    till(p,4,11,9)
    till(p,15,11,21)
    counter(p,(4,11,9,11),(15,11,21,11))
    note(p,5,15,"左边红毯报名，右边绿毯兑换点数。场地从中央的北门进。")
    resident(p,8,15,"camper","搭档","登记时要看自己带了什么，别忘了同一种携带道具不能带两件。","right")
    resident(p,17,17,"lass","挑战者","一场结束后选暂时休息，下次可以继续。","up")
    p.linking([(12,20),(7,12),(12,6),(18,12),(12,19)])


@quarter("zone_242",kind="inside")
def match_room(p):
    pin(p,spawn=(18,24))
    p.data["name"]="对战屋・比赛场地"
    room(p,(6,12,30,24),(11,9,25,26),(16,27,20,28),tone=3,floor="teak",
         windows=[(8,12,2),(26,12,2),(14,9,3),(20,9,3)],zoom=1.87)
    tell(p,("对战屋接待处",))
    for x in (7,26):
        for y in (14,17,20,23):
            furniture(p,("seat",x,y,4))
    furniture(p,("tv",16,10,5),("pier",12,12),("pier",24,12),
               ("green",12,24),("green",24,24),("pier",15,26),("pier",21,26))
    basin(p,[(11,14,11,22),(25,14,25,22)],"fern")
    rug(p,(16,24,20,27),tone=6)
    field_lines(p,18,18,"#fff2c3",86)
    resident(p,18,12,"clerk","裁判","已经报名的选手在这里也可以继续比赛。")
    p.npcs[-1]["kiloude_duty"]="referee"
    resident(p,8,16,"man","观众","这一边是单打训练家的席位。","right")
    resident(p,27,19,"beauty","观众","我喜欢看到伙伴之间配合得天衣无缝。","left")
    resident(p,9,22,"youngster","小观众","我数了好久，裁判都记得谁连胜了多少场！","right")
    p.linking([(18,27),(18,13),(14,14),(14,24),(10,22),(18,25),(28,18)])


@quarter("friend_safari_gate",kind="inside")
def reception(p):
    pin(p,spawn=(8,15),side1=(5,9))
    room(p,(2,7,17,15),(8,5,12,6),(6,16,10,17),tone=4,windows=[(3,7,2),(14,7,3)])
    tell(p,("奇楠市","朋友狩猎区"))
    rug(p,(7,13,9,16),(9,6,11,12),tone=4,pattern=1)
    furniture(p,("shelf",3,7,3),("green",7,7),("chart",13,8,3),
           ("seat",13,13,3),("green",17,12),("green",13,15),("green",3,14))
    till(p,3,10,7)
    counter(p,(3,10,7,10))
    note(p,14,8,"每张名片有三种固定的伙伴。要换个地方试试的话，请再来找接待员。")
    resident(p,14,12,"breeder","饲育家","给不同朋友留张名片吧。狩猎区里的伙伴总有两项本领特别出色。","up")
    p.linking([(8,16),(5,11),(10,6),(14,9),(8,15)])


@quarter("friend_safari",base="meadow",path="trail")
def expedition(p):
    pin(p,spawn=(23,34))
    route(p,3,(23,37),(23,10))
    route(p,2,(23,31),(14,31),(8,25),(8,16),(13,11),(31,11),(37,17),(37,25),(31,31),(23,31))
    route(p,2,(8,21),(37,21))
    p.plaza("trail",(18,17,28,25))
    ground=oval(p,(4,6,28,27),(16,5,41,27),(5,13,28,37),(19,15,41,36))
    ground|=patch(p,(7,14,38,28),(12,9,34,33),(20,6,26,36),(23,37,23,37))
    ground&=~oval(p,(5,11,8,13),(38,14,42,16),(33,31,36,35),
                  (18,8,20,9))
    ground|=strip(p,2,(28,11),(33,11))
    layout(p,ground,forest=~ground)
    marker(p,23,37,D)
    tell(p,("名片柜台",))
    rail(p,"fence",(17,34,21,34),(25,34,29,34),(6,18,6,23),(39,17,39,24),
          (10,19,15,19),(30,19,35,19),(18,23,20,23),(26,23,28,23),
          (19,12,20,12),(26,12,27,12),(18,29,20,29),(26,29,29,29))
    outdoor_fixtures(p,trees=[(9,13),(14,10),(19,10),(28,10),(33,10),(39,16),(41,23),
         (31,24),(18,18),(15,20),(10,28),(19,33),(28,33),(37,29),(35,22)],
         seats=[(20,20),(27,20)])
    for x in (20,27):seat(p,x,20,"交换了遇到伙伴的心得。")
    signs(p,(21,32,"在草地里寻找名片上的伙伴。沿外圈走，或从中间的空地穿过，都可以回到这里。"))
    p.bed("iris",(13,7,20,10),(26,7,32,10),(6,24,9,28),(36,24,38,28))
    p.bed("mix",(25,31,30,34),(15,32,21,34))
    zones=oval(p,(10,12,20,19),(25,12,35,19),(9,23,20,30),(25,23,36,30))
    zones|=patch(p,(13,13,19,18),(27,13,33,18),(12,24,18,28),(27,25,34,28))
    live=zones&p.dry&(p.road=="")
    for x,y in p.reserved|p.cover:live[y,x]=False
    habitat(p,live)
    p.bed("mix",(6,15,7,18),(38,20,39,26),(23,7,27,9),(8,27,11,31))
    mosaic(p,23,21,"#bd764d",22)
    p.linking([(23,36),(23,21),(13,15),(30,15),(30,26),(13,26),(23,32)])
