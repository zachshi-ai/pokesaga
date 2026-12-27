"""Kalos homes, services, hotels and workshops. People wait at their
tables, not in the entrance. The front of each counter is part of the route.
"""
from PIL import ImageDraw
from .habitation import register,backdrop,INK,PALE,GOLD,PALETTES,clock
from .districts import support
from .centers import monitor,reception
from .plan import cells
from .kalos import quarter,pin,patch,resident,threshold,replace_opening
from .pavillon import room,rug,furniture,note,install,doors


def zones(numbers):
    return " ".join("zone_"+str(i) for i in numbers)


def counter(p,*rects):
    mask=patch(p,*rects)
    if (mask&p.dry).any():raise ValueError((p.id,"walkable counter"))
    p.data["physics"]["counter"]=mask.astype(int).tolist()


def till(p,l,y,r):
    support(p,cells(l,y,r,y))
    p.depth.append(lambda pic:register(ImageDraw.Draw(pic),l,y,r-l+1,"till",p.palette))


def map_print(d,x,y):
    a=x*16;b=y*16
    d.rectangle((a-6,b-4,a+21,b+14),fill="#e3b36e",outline=INK)
    d.rectangle((a-4,b-2,a+19,b+12),fill="#86c4d9",outline="#fff2cf")
    d.polygon([(a-3,b),(a+17,b),(a+12,b+4),(a+14,b+9),(a+6,b+10),(a+4,b+4),(a-2,b+6)],fill="#8cb86e")
    d.line((a+1,b+2,a+9,b+2,a+9,b+7,a+12,b+7),fill="#ffdd8e",width=2)
    for i,j in [(10,2),(10,8),(4,2)]:d.rectangle((a+i-1,b+j-1,a+i,b+j),fill="#e85355")


def wall_chart(p,x,y):
    for obj in p.objects:
        if obj["kind"]=="wall_map":
            obj.update(at=[x,y],native_fixture=True)
            break
    else:
        p.objects.append(dict(kind="wall_map",at=[x,y],native_fixture=True,street_notice=True))
    p.depth.append(lambda pic:map_print(ImageDraw.Draw(pic),x,y))


# Familiar service aisle in every town, different lobby displays to
# help identify the destination when coming back after a blackout.
STATIONS={
    13:("古木镇","古堡的钟楼上能望见７号道路的桥。","gallery",0),
    24:("石香镇","北边的列石比镇上的房子还高。向东能去镜穴。","chart",1),
    33:("风絮镇","风车一停，北面结冰的洞口就会起雾。","work",2),
    40:("连理镇","瀑布的声音一直能传到车站。","tank",1),
    47:("古香镇","水族馆有通往海滩的门。崖顶的路则通往串连地洞。","tank",2),
    54:("白檀市","听说馆主拍下了道馆蛛网上的露珠。","gallery",0),
    75:("密阿雷市・南侧大道","去研究所看看吧。从大厅搭电梯就能上楼。","work",0),
    76:("密阿雷市・北侧大道","美术馆和酒店都在北侧大道。","gallery",1),
    159:("遥香市","去车店领辆车，找起点旁的计圈员报个名吧。","chart",2),
    174:("娑罗市","精练之塔在海上。趁着潮水退下，走沙洲过去。","gallery",0),
    190:("比翼市","山脚和山顶各有一个车站，两边都能搭车。","chart",1),
    202:("香薰市","据说在道馆里换一间房，就能看到完全不同的颜色。","gallery",3),
    214:("百刻市","看日晷的影子，傍晚的光线最显眼。","tv",2),
    225:("映雪市","出门时顺路买点补给，森林深处很容易迷路。","tank",2),
    234:("奇楠市","来这里的训练家，有人热衷对战，也有人喜欢去朋友狩猎。","chart",0),
    244:("卡洛斯联盟","联盟就在前面。想换队伍的话，左边的电脑可以用。","gallery",3),
    359:("密阿雷市・北广场","广场周围好几条小巷里都有咖啡店。","tv",3),
}


@quarter("center_camphrier center_geosenge center_dendemille center_couriway center_ambrette center_santalune center_lumiose center_lumiose_north center_cyllage center_shalour center_coumarine center_laverre center_anistar center_snowbelle center_kiloude center_league lumiose_center_magenta",kind="inside")
def centre(p):
    city,hint,exhibit,theme=STATIONS[p.data["kalos_zone"]]
    p.data["name"]=city+"・宝可梦中心"
    u=12 if len(p.warps)>1 else 11
    pin(p,spawn=(u,15),nurse=(u,11),mart=(u+7,11),pc=(u-6,11),
        side1=(u-4,14),side5=(u+5,16),side6=(u-5,16),side7=(u+6,14),
        side12=(u+8,14),guest5=(u+4,15))
    room(p,(u-8,10,u+9,16),(u-3,9,u+3,18),(u-6,17,u+6,17),
         (u-1,19,u+1,20),tone=theme,windows=[(u-7,10,2),(u+4,10,2)],floor="promenade",zoom=1.89)
    rug(p,(u-1,13,u+1,18),tone=0,pattern=1)
    rug(p,(u+5,13,u+8,13),tone=2)
    support(p,cells(u-2,10,u+2,10)|cells(u-1,12,u+1,12)|{(u-6,11)})
    p.depth.append(lambda pic:reception(ImageDraw.Draw(pic),u,11))
    p.depth.append(lambda pic:monitor(ImageDraw.Draw(pic),u-6,11))
    till(p,u+5,12,u+8)
    counter(p,(u-1,12,u+1,12),(u+5,12,u+8,12))
    furniture(p,("shelf",u+6,10,3),("green",u-8,10),("green",u+9,10),
         ("sofa",u-8,15,3),(exhibit,u-8,13,2),("green",u-3,17),("green",u+3,17),
         ("sofa",u+7,16,3),("green",u+9,13))
    if p.data["kalos_zone"]==234:
        resident(p,u+5,16,"scientist","能力评定员","想看看谁的潜力？","left")
        p.npcs[-1]["kiloude_duty"]="judge"
    note(p,u-7,13,hint)
    wall_chart(p,u-4,9)
    from .hallmarks import clinic
    clinic(p,u,theme)
    resident(p,u-4,16,"camper" if theme%2 else "lass","旅行者",hint,"left")
    p.linking([(u,19),(u,13),(u-6,12),(u-4,10),(u,13),(u+7,13),(u,18)])


doors("home_2f",("home_1f",21,7,"right"))
doors("home_1f",("home_2f",38,26,"right"))
doors("rival_home",("rival_home_2f",4,6,"left"))
doors("rival_home_2f",("rival_home",4,6,"left"))
doors("zone_6",("zone_7",3,6,"left"))
doors("zone_7",("zone_6",3,6,"left"))


def mirror(d,x,y):
    u=x*16+8;v=y*16
    d.ellipse((u-10,v+8,u+10,v+15),fill="#96705d")
    d.rounded_rectangle((u-10,v-22,u+10,v+11),5,fill="#895645",outline=INK)
    d.rounded_rectangle((u-8,v-20,u+8,v+8),3,fill="#a6e1eb",outline=GOLD,width=2)
    d.line((u-5,v-7,u+3,v-15),fill="#fcffd3",width=2)
    d.line((u-4,v-1,u+5,v-10),fill="#dbfcef",width=2)
    for s in [-1,1]:
        d.line((u+7*s,v+9,u+9*s,v+13),fill=INK,width=2)
        d.point((u+8*s,v),fill="#fff2b8")


@quarter("home_2f",kind="inside")
def bedroom(p):
    # Keep the first playable tile, mirror approach and world map from
    # existing games. The bedroom stairs face the landing, not a wall.
    pin(p,spawn=(14,11),meet=[(8,7)])
    room(p,(7,6,18,14),(16,7,21,9),(15,11,19,14),(10,15,15,15),
        tone=1,windows=[(10,6,3),(16,6,2)],zoom=2.1)
    rug(p,(10,9,14,12),tone=2,pattern=2)
    furniture(p,("green",7,6),("shelf",10,6,3),("desk",16,6,2),("seat",17,8),
        ("bed",15,10),("green",18,10),("tv",7,13,2),("sofa",10,14,3),("shelf",17,14,3),
        ("green",19,11),("green",15,15))
    wall_chart(p,14,5)
    p.depth.append(lambda pic:mirror(ImageDraw.Draw(pic),8,7))
    note(p,16,6,"旅行笔记　起床照镜子，看看墙上的地图。楼梯在房间右上角。")
    note(p,18,14,"运动服和换洗衣物已经叠好了。")
    note(p,7,13,"电视里正在播放遥香市的自行车赛。")
    p.linking([(14,11),(8,11),(8,8),(14,6),(20,7)])


@quarter("home_1f",kind="inside")
def kitchen(p):
    pin(p,spawn=(29,34),meet=[(31,33)])
    room(p,(24,26,35,34),(28,25,32,35),(34,26,38,29),(25,35,31,35),(27,36,29,37),
         tone=0,windows=[(25,26,2),(29,25,3),(33,26,2)])
    rug(p,(25,30,29,33),tone=1,pattern=2)
    rug(p,(27,35,29,35),tone=0)
    furniture(p,("green",24,26),("shelf",28,25,2),("work",30,25,3),
        ("desk",30,27,3),("shelf",34,26,2),("tv",25,28,3),
        ("sofa",25,33,3),("tea",26,31,2),("green",24,34),
        ("salon",32,31,3,2),("seat",33,30),("seat",33,33),
        ("green",35,34),("green",35,29),("green",31,35))
    note(p,32,27,"两只杯子旁边压着一张字条。别忘了把信交给妈妈。")
    note(p,27,31,"桌上摆着一张赛场合照。妈妈穿着红色的骑手服。")
    p.linking([(37,26),(36,28),(30,29),(31,34),(28,36)])


@quarter("rival_home rival_home_2f zone_6 zone_7",kind="inside")
def neighbours(p):
    n=p.data["kalos_zone"]
    if n==4:
        p.data["name"]="莎莉娜的家"
        pin(p,spawn=(11,10))
        room(p,(4,6,17,9),(7,4,16,11),(10,12,12,13),tone=3,windows=[(9,4,3),(14,4,2)])
        rug(p,(10,7,14,10),tone=3,pattern=1)
        furniture(p,("shelf",7,4,2),("tv",10,4,3),("green",16,4),("green",17,9),
             ("tea",12,8,2),("sofa",13,10,2),("salon",7,8,2,2),("green",7,11))
        resident(p,9,7,"woman","邻居","莎莉娜习惯早出门。听说你们约好一起去名水镇。","right")
    elif n==5:
        p.data["name"]="莎莉娜的房间"
        pin(p,spawn=(9,9))
        room(p,(4,6,13,9),(7,4,15,11),(9,12,14,12),tone=3,windows=[(9,4,2)])
        rug(p,(9,7,11,10),tone=0,pattern=2)
        furniture(p,("bed",13,6),("green",15,6),("desk",9,4,2),("shelf",12,4,3),
            ("seat",9,5),("green",7,10),("gallery",12,12,2))
        note(p,10,4,"桌角压着一张名水镇的明信片，河边摆着几张小圆桌。")
    elif n==6:
        p.data["name"]="朝香镇・摄影师之家"
        pin(p,spawn=(9,8))
        room(p,(3,6,15,9),(5,4,14,11),(7,12,9,14),tone=1,windows=[(6,4,2),(11,4,3)])
        rug(p,(7,7,11,10),tone=1)
        furniture(p,("gallery",8,4,3),("shelf",12,4,3),("sofa",11,11,3),
             ("tea",11,9,2),("green",5,4),("green",5,11))
        resident(p,7,5,"gentleman","老摄影师","曾经拍过一张骑手在沙地上训练的照片。那时你还小呢。","right")
        note(p,9,4,"山坡上站着一个红衣骑手，身边是独角犀牛。")
    else:
        p.data["name"]="朝香镇・暗房"
        pin(p,spawn=(8,7))
        room(p,(3,5,14,8),(7,3,15,9),tone=4)
        furniture(p,("gallery",8,3,3),("work",12,3,4),("desk",10,7,3),
            ("shelf",14,9,2),("green",7,9))
        note(p,11,7,"相纸浸在浅盘里。远处的风车一点点显出来了。")


@quarter("zone_9 zone_10 zone_11",kind="inside")
def quay_shops(p):
    n=p.data["kalos_zone"]
    replace_opening(p)
    pin(p,spawn=(8,9))
    tone={9:0,10:1,11:2}[n]
    room(p,(3,5,12,9),(5,10,8,10),(5,4,11,5),tone=tone,windows=[(6,4,2),(9,4,2)])
    if n==9:
        furniture(p,("bed",10,5),("sofa",3,9,2),("green",12,9),("green",3,5),("desk",5,4,2),
            ("shelf",7,4,2))
        rug(p,(6,7,8,9),pattern=1)
        note(p,5,4,"旅行者可以在这里歇脚。队伍受伤就请这里的女士帮忙吧。")
    else:
        furniture(p,("shelf",4,5),("shelf",7,4,2),("shelf",10,4,2),("green",12,9),
            ("display",10,7,2),("green",3,9))
        rug(p,(6,7,8,9),pattern=0)
        till(p,5,5,5)
        support(p,{(5,6),(5,7)})
        p.depth.append(lambda pic:register(ImageDraw.Draw(pic),5,6,1,"desk",p.palette))
        p.depth.append(lambda pic:register(ImageDraw.Draw(pic),5,7,1,"desk",p.palette))
        counter(p,(5,5,5,7))
        note(p,10,7,"货架上各色瓶子沿着标签排得整整齐齐。" if n==10 else "柜子里放着打开的展示球，中间的按钮被摸得发亮。")
    p.linking([(7 if n==9 else 6,9),(7,7) if n==9 else (6,6),(10,8)])


INNS={
    17:("古木镇・驿站旅馆",0,"gallery","透过西边窗子能看见古堡。想听钟声，就在这儿多坐一会儿。"),
    25:("石香镇・列石旅馆",4,"chart","石柱之间能捡到小块的石板。请把大的留在原处。"),
    41:("连理镇・瀑布旅馆",2,"tank","夜里水声太大，可以到走廊西边的客房住。"),
    51:("古香镇旅馆",1,"tank","客房里放着一本化石图册。那边的训练家也刚从海边回来。"),
    161:("遥香市・山景旅馆",5,"tv","窗外的车手一直在练习弯道。比赛那天，沿街的房间最抢手。"),
    194:("比翼市・海风旅馆",3,"gallery","这边是港口。要上山，记得先去车站。"),
}
for number in INNS:
    lobby="ambrette_hotel" if number==51 else "zone_"+str(number)
    above="zone_"+str(number+1)
    threshold(lobby,above,3,7,"left")
    threshold(above,lobby,3,9,"left")


@quarter("zone_17 zone_25 zone_41 ambrette_hotel zone_161 zone_194",kind="inside")
def hostelry(p):
    n=p.data["kalos_zone"]
    title,tone,kind,hint=INNS[n]
    p.data["name"]=title
    pin(p,spawn=(14,12),side8=(21,11),side9=(22,10))
    room(p,(3,7,8,9),(5,5,10,12),(10,6,25,13),(12,14,16,14),(13,15,15,15),
        (19,5,25,13),tone=tone,windows=[(6,5,3),(11,6,2),(17,6,2),(22,5,2)],zoom=1.91)
    rug(p,(11,10,17,13),(4,7,10,8),pattern=1)
    rug(p,(20,9,24,12),pattern=2,tone=(tone+2)%6)
    furniture(p,("green",5,5),("shelf",7,5,3),("green",5,12),("green",25,5),
          ("green",11,13),("green",17,13),("green",25,13),("shelf",13,6,3),
          (kind,21,6,3),("sofa",23,9,2),("tea",23,11,2),("gallery",6,10,3))
    till(p,12,9,16)
    counter(p,(12,9,16,9))
    resident(p,14,8,"clerk","旅馆前台","左边尽头上楼。楼上有客房和小书架，走累了可以到窗边歇歇。")
    resident(p,8,11,"woman" if tone%2 else "gentleman","旅客",hint,"up")
    note(p,22,6,hint)
    note(p,8,10,"房间分布图　上楼后沿走廊往东，三间客房的门都朝南。")
    p.linking([(14,14),(14,10),(22,11),(9,8),(4,7)])


@quarter(zones([n+1 for n in INNS]),kind="inside")
def guest_rooms(p):
    number=p.data["kalos_zone"]-1
    title,tone,kind,hint=INNS[number]
    p.data["name"]=title+"・客房"
    pin(p,spawn=(14,8),guest5=(23,6))
    room(p,(3,8,27,9),(5,10,26,11),(4,4,10,8),(13,4,19,8),(21,4,27,8),
        tone=tone,windows=[(7,4,2),(15,4,3),(22,4,2)],zoom=1.92,
        extra_wall=[(4,7,5,7),(8,7,11,7),(12,7,15,7),(18,7,22,7),(25,7,27,7)])
    # Keep the common aisle horizontal. The stair has a landing before
    # the first bedroom. There is no warp in a bedroom doorway.
    rug(p,(5,8,26,9),tone=tone,pattern=1)
    furniture(p,("bed",9,4),("bed",13,4),("bed",25,4),("tea",5,4,2),("shelf",17,4,3),
         ("green",4,4),("green",21,4),("desk",22,4,2),("green",27,4),
         ("shelf",6,11,3),("sofa",12,11,3),(kind,17,11,3),("green",26,11))
    resident(p,15,5,"beauty" if tone%2 else "man","住客",hint,"down")
    resident(p,10,10,"clerk","客房服务","走廊西端的楼梯回前台。客房的钥匙要交给楼下的同事。","left")
    from .hallmarks import rondel
    for i in [8,17,24]:
        icon={17:12,25:24,41:40,51:47,161:159,194:190}[number]
        p.depth.append(lambda pic,i=i:rondel(ImageDraw.Draw(pic),16*i+8,144,icon,p.palette,13))
    note(p,7,11,"客房留言簿　"+hint)
    if number==51:note(p,22,4,"《古代的海》　化石从洞窟中取出后，可以交给镇上研究所的研究员。")
    p.linking([(4,9),(7,5),(17,6),(24,6),(24,10)])


# An address determines the work and furniture in that house. Keep
# street-side visitors separate from the player and the local quest cast.
HOMES={
19:("letters",5,"邮差","man","你去过桥西面吗？我得从这里一路送信到培育屋。"),
20:("greenhouse",4,"园丁","breeder","从镇子往西出发，刚到７号道路就能看到去树果园的小路。"),
27:("tea",4,"石匠","gentleman","这些杯垫是从南边捡来的石片。那里的巨石下面藏着什么，谁也说不准。"),
28:("chart",3,"测量员","hiker","绕着三块石头走一圈，就能量出镇中心的高度。我们家的图纸用了三种墨水。"),
35:("hearth",2,"守山人","hiker","雪越积越厚。北边的洞窟很滑，起步前要看清会在哪里停下来。"),
36:("brew",5,"面包师","woman","我在炉子上烤了面包，打算给看守风车的人送去。"),
37:("shed",1,"风车技师","man","扇叶停转时，先查结冰的轴承。上回花了一整个下午才融开。"),
43:("chart",2,"站务员","clerk","瀑布旁是车站。要走到下一座城，就从镇南过关口。"),
44:("fish",4,"溪钓客","fisherman","别只盯着瀑布。水流缓下来的地方，也能钓到好东西。"),
50:("fossil",1,"化石爱好者","pokemaniac","想复原化石可以去镇东的研究所。想看水里的伙伴就去北边的水族馆。"),
58:("camera",0,"摄影学徒","lass","馆主常蹲下来拍草叶上的虫子。走到道馆下面，你还能看见整张网。"),
59:("brew",1,"点心师","woman","名水镇那两个小店，一个只卖精灵球，一个只卖伤药。"),
60:("letters",2,"小学生","schoolkid","我上课把虫和草的弱点混在一起了。有个好记的办法，火和飞行都能克制它们！"),
61:("tea",3,"裁缝","beauty","我把新帽子送到时装店了。选个自己喜欢的颜色吧。"),
167:("tea",0,"退休车手","gentleman","我绕过道馆跑了一圈又一圈，最难的还是最后一个弯。"),
168:("fish",2,"钓客","fisherman","我在西边栈桥认识了一个喜欢爱心鱼的小伙子。听说他想交换伙伴。"),
169:("shed",1,"修车师傅","man","我只修车。要领新车，就去中心东边那家挂着车轮招牌的店。"),
170:("camera",5,"赛事摄影师","camper","按快门的时机，就选车手刚要越过黑白线的一刻。"),
171:("shell",3,"捡贝壳的女孩","lass","沿着海滩往南能回古香镇。从高处下到海滩，却得从水族馆里穿过。"),
176:("tea",4,"茶铺主人","woman","海风很咸。每回从塔上下来，我一定要先喝杯热茶。"),
177:("letters",3,"见习训练家","youngster","塔上的爷爷知道超级进化的秘密。光有石头还不够呢。"),
178:("dojo",1,"武道学徒","blackbelt","刚学轮滑的时候别急着转弯。正对起跳处冲过去，落地才稳。"),
179:("shell",2,"船匠","sailor","沙洲上留下的脚印，潮水一涨就会消失。"),
180:("chart",0,"向导","ranger","镜穴里的路绕来绕去。把入口和楼梯画下来，回家就不会走错。"),
196:("fish",2,"港口渔夫","fisherman","我把细线缠在小线轴上，搭车上山就不会缠到别人了。"),
197:("greenhouse",4,"园艺师","breeder","这里的藤蔓长得飞快。道馆后面的枝条都交给我修剪。"),
198:("camera",1,"旅行画家","beauty","山顶能看见车厢越过树梢，我总在那个时候铺开画纸。"),
199:("letters",5,"抄写员","gentleman","海边的车站和山上的车站用同一张线路图。从这边坐车能回港口。"),
207:("loom",3,"制衣师","beauty","树冠下有种柔和的光。我总在傍晚挑衣服的颜色。"),
208:("greenhouse",4,"菌菇研究员","scientist","有些蘑菇爱长在老树根下。下雨后沿木道找最容易看到。"),
209:("brew",5,"糖果师","woman","带着毒系或钢系的招式进道馆吧。别看糖果甜，那些妖精可厉害了。"),
210:("shed",2,"工厂职员","clerk","工厂里的传送带换了方向，货箱才会进包装机。"),
219:("tea",0,"老钟匠","gentleman","听得到吗？这里每只钟都快慢不同，只有日晷从来不用上发条。"),
220:("scope",3,"观星者","scientist","日晷的影子到了傍晚格外长。我在窗台上也立了一根小木棍。"),
221:("letters",2,"旅行作家","woman","中心里有人根据时辰赠送不同的招式学习器。换个时间再去看看。"),
228:("hearth",0,"木工","man","大雪封山前要把木柴搬进屋。门边那一摞是留给邻居的。"),
229:("loom",5,"织毛衣的人","lass","厚围巾能挡风。进道馆可得留意那些会转动的冰桥。"),
230:("brew",4,"熬汤的阿姨","woman","去森林之前先喝碗汤。那座村子很安静，遇见伙伴时别惊动它们。"),
231:("tea",1,"巡林员","ranger","森林里的两条路，走进去未必从同一个地方出来。记好路口的样子。"),
232:("chart",2,"绘图员","hiker","从映雪市向西还有一条去联盟的路。去之前记得数数徽章。"),
235:("dojo",4,"练习生","blackbelt","对战屋里的规则和野外不同。出发前要把队伍排好。"),
237:("camera",3,"写生的学生","schoolkid","我的画册还缺几页。今天打算到朋友狩猎那边画新伙伴。"),
238:("greenhouse",1,"花农","breeder","从密阿雷坐车来的客人，常把花种塞进行李。我在这里试种。"),
239:("letters",2,"集邮爱好者","gentleman","这张明信片上盖着密阿雷车站的章。那天我第一次坐长途列车。"),
240:("tea",5,"旅行搭档","camper","对战屋的门前总能遇到人。输一场就回来看看笔记，下一场换个战术。"),
}


def hobby(d,x,y,kind):
    u=x*16+7;v=y*16
    if kind=="loom":
        d.rectangle((u-17,v-17,u+16,v+12),fill="#945b46",outline=INK)
        for j,c in enumerate(["#cb6792","#ffce6b","#fff5be","#997fb8","#cb6792"]):
            d.rectangle((u-12,v-13+5*j,u+11,v-9+5*j),fill=c)
            for k in range(-11,12,4):d.line((u+k,v-13+5*j,u+k+2,v-10+5*j,u+k+4,v-13+5*j),fill="#955e78")
        d.line((u-15,v-16,u-15,v+11),fill=GOLD,width=2)
        d.line((u+15,v-16,u+15,v+11),fill=GOLD,width=2)
    elif kind in ("hearth","brew"):
        d.rectangle((u-20,v-21,u+19,v+15),fill="#916a69",outline=INK)
        for i in (-20,-13,-6,1,8):
            d.line((u-20,v+i,u+19,v+i),fill="#cea480")
            for j in range(-13+i%8,18,11):d.line((u+j,v+i,u+j,v+i+6),fill=INK)
        d.rounded_rectangle((u-12,v-10,u+11,v+12),5,fill=INK,outline="#ebbb7e")
        for i in (-7,1,7):
            d.polygon(((u+i-4,v+10),(u+i-2,v+2+i//2),(u+i+1,v-4),(u+i+2,v+6),(u+i+4,v+10)),fill="#dc6849")
            d.ellipse((u+i-2,v+6,u+i+1,v+10),fill="#ffe385")
        if kind=="brew":
            d.ellipse((u-9,v-12,u+8,v+1),fill="#567282",outline=INK)
            d.ellipse((u-9,v-12,u+8,v-7),fill="#f1b744",outline=INK)
    elif kind=="scope":
        for i in (-10,2,9):d.line((u,v-3,u+i,v+13),fill=INK,width=3)
        d.line((u-11,v-3,u+13,v-20),fill=INK,width=10)
        d.line((u-11,v-3,u+13,v-20),fill="#5582a4",width=7)
        d.line((u-11,v-5,u+13,v-22),fill="#92e4de",width=2)
        d.line((u+10,v-24,u+17,v-14),fill=GOLD,width=3)
    else:
        for j in range(3):
            a=u-13+13*j
            d.rounded_rectangle((a-5,v-4,a+5,v+13),3,fill="#5d6e7c",outline=INK)
            d.line((a-4,v-1,a+4,v-1),fill=PALE,width=2)
            d.ellipse((a-5,v-12,a+5,v-4),fill="#a84545",outline=INK)
            d.line((a-3,v-10,a+1,v-10),fill="#ffdf81",width=2)


@quarter(zones(HOMES),kind="inside")
def villa(p):
    n=p.data["kalos_zone"]
    kind,tone,host,gfx,words=HOMES[n]
    p.data["name"]=p.data.get("name","").split("・")[0]+"・"+{
        171:"海边小屋",209:"糖果工坊",228:"木工坊",229:"编织小屋",230:"热汤小屋",
        238:"花圃小屋",207:"裁衣工坊",169:"单车修理铺",37:"风车工坊"}.get(n,host+"的家")
    x,b=p.warps[0]["at"]
    # The width varies by plot. Old projected houses sometimes had a
    # whole walkable strip behind the entry mat or beside the stairs.
    u=min(p.w-7,max(7,x))
    y=b-8
    pin(p,spawn=(x,b-2))
    if n==238:pin(p,side8=(u-2,y+2))
    if n==240:pin(p,side9=(u+2,y+2))
    left=kind in ("letters","tea","loom","greenhouse","hearth","scope")
    window=[(u-3,y,3)] if not left else [(u+2,y,3)]
    parts=[(u-5,y,u+5,y+5),(u-4,y+5,u+4,y+6),(x-1,b-1,x+1,b-1),(x,b,x,b)]
    if kind in ("tea","brew","fish","scope"):parts+=[(u+6,y+1,u+6,y+4)]
    if kind in ("loom","greenhouse","shed","dojo"):parts+=[(u-6,y+2,u-6,y+5),(u-4,y+6,u+4,y+6)]
    room(p,*parts,tone=tone,windows=window,zoom=2.12)
    if kind in ("letters","hearth","tea","brew","scope"):
        rug(p,(u-2,y+2,u+2,y+5),pattern=1 if left else 2)
        if kind in ("letters","tea"):
            furniture(p,("desk" if kind=="letters" else "shelf",u-5,y,3),("desk" if n==61 else "tv",u-1,y,2))
            if n==61:
                note(p,u-4,y,"缎带和里布按色调分开卷好，下层还留了一个空位。")
                note(p,u-1,y,"针脚刚好停在帽檐的收边处，手轮上缠着一段红线。")
            else:
                note(p,u-4,y,"没寄出去的信压在镇上买来的明信片下面。" if kind=="letters" else "玻璃罐里装着晒干的花瓣。")
        else:
            a=u-3 if left else u+3
            support(p,cells(a-1,y,a+1,y))
            p.depth.append(lambda pic:hobby(ImageDraw.Draw(pic),a,y,kind))
            note(p,a,y,{"hearth":"炉火把木头烤得噼啪作响。","brew":"锅里咕嘟咕嘟的，窗户上都起雾了。","scope":"镜头对着日晷顶端。"}[kind])
        if n in (19,61,176,199,221,231,219):
            furniture(p,("desk" if kind=="letters" else "tea",u-1,y+3,3),("seat",u,y+2),
                      ("green",u-5,y+5),("seat",u+2,y+5))
            if n==61:note(p,u,y+3,"草帽边上别着三根针。蝴蝶结的位置还没有定下来。")
            if n==219:p.depth.append(lambda pic:clock(ImageDraw.Draw(pic),u*16+10,y*16-20))
        else:furniture(p,("tea",u-1,y+3,2),("sofa",u+1,y+5,2),("green",u-5,y+5))
        if left:furniture(p,("bed",u+4,y+1),("green",u+5,y+5))
        else:furniture(p,("bed",u-5,y+1),("shelf",u-1,y,2),("green",u+5,y+3))
        resident(p,u-2,y+3,gfx,host,words,"right")
    elif kind in ("camera","fish","fossil","chart","shell"):
        display={"camera":"gallery","fish":"tank","fossil":"work","chart":"chart","shell":"tank"}[kind]
        furniture(p,(display,u+1,y,4),("green",u+5,y),("shelf",u-5,y,2))
        if kind=="shell" or n==196:
            rug(p,(u-3,y+2,u+1,y+5),tone=4,pattern=1)
            furniture(p,("display",u+2,y+4,2),("bed",u-5,y+2),
                ("tea",u-2,y+3,2),("green",u-5,y+5),("seat",u-1,y+2))
            resident(p,u+1,y+3,gfx,host,words,"left")
        elif n in (232,180,198,237):
            furniture(p,("desk",u-4,y+3,3),("seat",u-4,y+2),("green",u-5,y+5),
                ("gallery",u+2,y+4,3),("shelf",u+5,y+4))
            rug(p,(u-5,y+1,u-2,y+4),pattern=1)
            resident(p,u-2,y+2,gfx,host,words)
        else:
            furniture(p,("display",u+2,y+4,2),("desk",u-4,y+2,2),("green",u+5,y+5),("sofa",u-4,y+5,2))
            rug(p,(u+1,y+3,u+4,y+5),pattern=2)
            resident(p,u+1,y+2,gfx,host,words,"up")
        if kind=="chart":p.depth.append(lambda pic:map_print(ImageDraw.Draw(pic),u+2,y-1))
        if kind=="shell" and n!=179:
            def shells(pic):
                d=ImageDraw.Draw(pic)
                for dx,c in ((3,"#ef9889"),(11,"#8ad0c9"),(19,"#ffd875")):
                    a=(u+2)*16+dx+3;v=(y+4)*16
                    d.ellipse((a-4,v-3,a+4,v+4),fill=c,outline=INK)
                    d.arc((a-2,v-2,a+2,v+2),-95,190,fill=PALE,width=2)
            p.depth.append(shells)
        if n==170:
            note(p,u+2,y+4,"镜头上还沾着细沙。取景框正对着墙上那张冲线照。")
            note(p,u+3,y,"冲线的一刻，前轮刚擦到黑白格。后面的车手只差半个轮子。")
        elif n==179:
            note(p,u+2,y+4,"小木船的白帆缝得很细，船舷漆成了红色。")
            note(p,u+3,y,"浅水船的剖面图。船底做得又宽又平，退潮时也不怕搁浅。")
        else:
            note(p,u+2,y+4,{"camera":"相框里的主角是刚展翅的粉蝶。","fish":"一排鱼钩挂在软木板上，从小到大。","fossil":"这块石头里有一圈螺旋形的痕迹。","chart":"地图的角落里标着几条细细的岔道。","shell":"贝壳上还有细细的盐霜。"}[kind])
    elif kind=="greenhouse":
        furniture(p,("green",u+5,y),("shelf",u-4,y,3),("work",u+2,y+2,3),
                  ("desk",u-4,y+4,3),("seat",u-3,y+5))
        for i in (0,2,4):furniture(p,("green",u-5,y+i),("green",u+5,y+i+1))
        if n in (238,208):furniture(p,("green",u+2,y+5),("green",u+3,y+5),("green",u+4,y+5))
        if n==20:rug(p,(u-4,y+2,u-1,y+5),tone=1,pattern=1)
        note(p,u+3,y+2,"玻璃罩蒙着水汽，里面有一片嫩绿的新叶。")
        resident(p,u+2,y+3,gfx,host,words,"up")
    elif kind=="shed":
        furniture(p,("work",u+2,y,4),("shelf",u-5,y,3),("work",u-4,y+3,3),
                  ("desk",u+2,y+5,3),("seat",u+3,y+4),("green",u-5,y+5))
        resident(p,u-1,y+3,gfx,host,words,"left")
        note(p,u-2,y+3,"工具箱收得很整齐。最上面放着常用的扳手。")
    else:
        rug(p,(u-3,y+2,u+3,y+5),pattern=0)
        support(p,cells(u-1,y,u+1,y))
        p.depth.append(lambda pic:hobby(ImageDraw.Draw(pic),u,y,kind))
        furniture(p,("green",u-5,y),("green",u+5,y),("shelf",u-4,y+5,2),
                  ("shelf",u+3,y+5,2),("seat",u+4,y+2))
        resident(p,u+2,y+3,gfx,host,words,"left")
    if n==228:
        support(p,cells(u-3,y+6,u-2,y+6))
        note(p,u-2,y+6,"一捆干柴，已经用草绳扎好了。上面压着一张邻居写的谢条。")
        note(p,u-1,y+3,"推一推这辆木头小火车，三对轮子会一起转起来。")
    from .kalos_crafts import domestic
    p.depth.append(lambda pic:domestic(ImageDraw.Draw(pic),n,u,y,kind,p.palette))
    if n==239:
        resident(p,u+2,y+2,"rocker","收藏家","如果你有酋雷姆，能让我看看吗？","left")
        p.npcs[-1]["kiloude_duty"]="splicers"
    elif n==235:
        resident(p,u-2,y+2,"beauty","花招爱好者","我想看看哪一位伙伴能用落英缤纷。","right")
        p.npcs[-1]["kiloude_duty"]="petals"
    p.linking([(x,b-1),(u,y+5),(u,y+4),(u+1,y+1)])


@quarter("zone_34",kind="inside")
def moves(p):
    p.data["name"]="风絮镇・招式之家"
    pin(p,spawn=(9,10),side1=(6,6),side2=(13,6))
    room(p,(3,5,16,10),(6,11,13,11),(8,12,10,13),tone=1,windows=[(4,5,2),(13,5,2)])
    rug(p,(4,8,7,9),tone=2,pattern=1)
    rug(p,(11,8,14,9),tone=0,pattern=1)
    furniture(p,("desk",5,7,3),("desk",12,7,3),("shelf",7,5,5),
        ("green",3,5),("green",16,5),("green",6,11),("green",13,11))
    counter(p,(5,7,7,7),(12,7,14,7))
    note(p,9,5,"左边的女士帮忙回忆招式，右边的爷爷可以遗忘招式。")
    p.linking([(9,12),(6,8),(13,8),(9,6)])


@quarter("zone_62",kind="inside")
def school(p):
    p.data["name"]="白檀市・训练家学校"
    pin(p,spawn=(9,18))
    room(p,(3,7,16,17),(6,6,13,18),(8,19,10,22),tone=1,
         windows=[(4,7,2),(14,7,2)],zoom=1.9)
    furniture(p,("green",3,7),("green",16,7),("shelf",3,9,2),("shelf",15,9,2),
        ("desk",9,9,2),("green",5,17),("green",14,17))
    rug(p,(7,7,12,10),tone=4,pattern=1)
    rug(p,(8,18,10,21),tone=4)
    for x in (6,11):
        for y in (12,15):
            furniture(p,("desk",x,y,2),("seat",x+1,y+1))
    resident(p,8,8,"woman","老师","来做个小测验吧。火系招式打在草系身上会怎么样？看看右边同学的笔记。")
    resident(p,6,13,"schoolkid","做笔记的学生","精灵球不要乱扔，先让野生伙伴的体力降下来。","up")
    resident(p,11,16,"youngster","听课的学生","我的伙伴中毒了。老师说，中心有位护士能治好它。","up")
    resident(p,11,13,"lass","举手的学生","效果绝佳！不过，遇到有两种属性的对手，要把两种属性都考虑进去。","up")
    note(p,11,12,"火对草效果绝佳。火对水效果不好。火对火的效果也不好。")
    note(p,6,15,"笔记　队伍里尽量带上擅长不同招式的伙伴。")
    def board(pic):
        d=ImageDraw.Draw(pic)
        u=8*16;v=6*16-24
        d.rectangle((u-6,v,u+70,v+20),fill="#96593f",outline=INK)
        d.rectangle((u-4,v+2,u+68,v+17),fill="#35685c",outline=GOLD)
        for i,c in enumerate(["#ffae7d","#89d68d","#93dafa"]):
            a=u+10+22*i
            d.ellipse((a-5,v+5,a+4,v+13),outline=c,width=2)
            d.line((a+7,v+9,a+14,v+9,a+11,v+6),fill=PALE)
        d.line((u+55,v+18,u+62,v+18),fill=PALE)
    p.depth.append(board)
    p.linking([(9,21),(9,11),(5,12),(9,10),(13,13),(11,17)])


@quarter("zone_271 zone_311",kind="inside")
def works(p):
    ranch=p.data["kalos_zone"]==271
    if ranch:
        p.data["name"]="１２号道路・牧场小屋"
        pin(p,spawn=(10,9))
        room(p,(4,4,16,10),(9,11,11,12),tone=4,windows=[(5,4,2),(13,4,3)])
        furniture(p,("work",5,4,3),("green",16,4),("shelf",10,4,3),
            ("tea",6,7,3),("sofa",6,9,3),("desk",13,8,3),("green",16,10))
        rug(p,(5,6,9,9),pattern=1)
        resident(p,12,8,"breeder","饲养员","到了牧场，沿着草垫走，小羊就会来载你。回到步道，它会自己跑回草地。","left")
        resident(p,8,6,"tuber","牧场的小孩","照顾小羊可不能让它们饿着。每天早上我都把干草搬到围栏旁。")
        note(p,14,8,"喂食记录　今天有一只小羊把同伴的份也吃掉了。")
    else:
        p.data["name"]="精灵球工厂・休息室"
        pin(p,spawn=(7,8))
        room(p,(3,4,14,9),(3,10,5,11),tone=2,windows=[(6,4,3)])
        furniture(p,("shelf",4,4,2),("work",11,4,3),("green",14,4),
            ("tea",9,7,3),("sofa",9,9,3),("seat",12,7),("green",6,9))
        resident(p,9,6,"clerk","车间员工","指示灯切换颜色时，传送带会反过来走。站稳再上去。")
        resident(p,5,7,"nurse","医务员","当心传送带。先让我看看伙伴的情况吧。","right")
        p.npcs[-1]["heal"]=True
        note(p,12,4,"安全须知　请勿逆向攀爬运转中的传送带。")


def tailor(pic,x,y,accent):
    d=ImageDraw.Draw(pic)
    a=x*16+8;v=y*16
    d.line((a-26,v+12,a-26,v-10,a+26,v-10,a+26,v+12),fill=INK,width=3)
    d.line((a-26,v-10,a+26,v-10),fill=GOLD,width=2)
    for j,c in enumerate(["#f3b34b","#c77691",accent,"#749bd5"]):
        r=a-18+j*12
        d.line((r,v-9,r,v-6),fill=INK)
        d.polygon(((r,v-6),(r-6,v-2),(r-5,v+3),(r-4,v+1),(r-5,v+12),
            (r+4,v+12),(r+4,v+1),(r+5,v+3),(r+6,v-2)),fill=c,outline=INK)
        d.line((r-2,v-4,r,v-2,r+2,v-4),fill="#fff2bc")
        d.line((r-3,v+9,r+3,v+9),fill="#fbe3a2")


@quarter("zone_57 zone_166 zone_206 zone_218 zone_227",kind="inside")
def boutique(p):
    n=p.data["kalos_zone"]
    title,tone,accent={57:("白檀市",4,"#92d884"),166:("遥香市",2,"#79dec3"),206:("香薰市",3,"#d2729f"),
          218:("百刻市",1,"#a782d9"),227:("映雪市",5,"#8abef8")}[n]
    p.data["name"]=title+"・时装店"
    pin(p,spawn=(11,13),side1=(11,8))
    room(p,(4,7,19,13),(6,6,17,14),(10,15,12,16),tone=tone,
          windows=[(7,6,2),(14,6,2)],zoom=1.95)
    furniture(p,("shelf",10,6,3),("green",4,7),("green",19,7),("green",6,14),("green",17,14),
        ("sofa",14,14,2),("shelf",7,14,2))
    for x,y in [(7,9),(16,9),(7,12),(16,12)]:
        support(p,cells(x-1,y,x+1,y))
        p.depth.append(lambda pic,x=x,y=y:tailor(pic,x,y,accent))
    for x in (5,18):
        support(p,{(x,7)})
        p.depth.append(lambda pic,x=x:mirror(ImageDraw.Draw(pic),x,7))
        note(p,x,7,"镜子照出了小悠现在的装束。试戴喜欢的头饰可以找中间的店员。")
    till(p,10,9,12)
    counter(p,(10,9,12,9))
    rug(p,(10,10,12,14),pattern=1)
    if n!=57:
        resident(p,11,8,"woman","试衣间店员","来试顶帽子吧。")
        p.npcs[-1]["kalos_caps"]=True
    resident(p,14,11,"beauty","买衣服的客人","试过的头饰还可以再换。今天想戴什么颜色呢？","right")
    p.linking([(11,15),(11,10),(5,8),(8,11),(14,10),(18,11),(11,14)])


# Each entrance and its return have the same axis. In particular the
# two doors at the end of an east-west gate no longer both face south.
PASSES={
    31:("15","dendemille","１５号道路","风絮镇",5,"风絮镇的风车离这里很近。"),
    32:("dendemille","17","风絮镇","１７号道路",2,"雪地上有象牙猪带路，看到路边的标记再下去。"),
    71:("5","lumiose_south_west","５号道路","密阿雷市西南",1,"５号道路上有轮滑场。跳之前先看看另一端有没有人。"),
    74:("lumiose_north_east","16","密阿雷市东北","１６号道路",0,"去１６号道路钓鱼？在岸上面向水面再甩竿。"),
    173:("shalour","12","娑罗市","１２号道路",1,"牧场的草地从小屋前一直铺到栅栏旁。"),
    201:("laverre","15","香薰市","１５号道路",3,"道路上有落叶堆，里面可不一定只有树叶。"),
    212:("17","anistar","１７号道路","百刻市",2,"当心深雪。骑行途中看到拦路的岩石，面朝它按Ａ。"),
    223:("21","snowbelle","２１号道路","映雪市",2,"前方通往联盟关口，别忘记先检查徽章。"),
    224:("snowbelle","19","映雪市","１９号道路",1,"吊桥上风很大，遇到朋友就停下来聊聊天。"),
}
VERTICAL={
    39:("couriway","19","连理镇","１９号道路",1,"南边是去映雪市的路。过了吊桥再往西走。"),
    70:("lumiose","4","密阿雷市南侧","４号道路",4,"从这里进城就到南侧大道，研究所也在那边。"),
    72:("13","lumiose_north","１３号道路","密阿雷市北侧",5,"发电厂在荒地里。风大的时候还能听见电线响。"),
    73:("14","lumiose_north","１４号道路","密阿雷市北侧",3,"去香薰市要穿过湿地。在木道上走鞋子就不会陷进泥里。"),
    189:("coumarine_hill","13","比翼市山顶","１３号道路",0,"往北回城，缆车能送你下到港口。"),
    213:("anistar","18","百刻市","１８号道路",2,"终结洞窟有不止一个入口。备好离洞绳再去吧。"),
}
for n,(west,east,*_) in PASSES.items():
    doors("zone_"+str(n),(west,3,7,"left"),(east,18,7,"right"))
for n,(north,south,*_) in VERTICAL.items():
    doors("zone_"+str(n),(north,7,4,"up"),(south,7,19,"down"))


@quarter(zones([*PASSES,*VERTICAL]),kind="inside")
def passage(p):
    n=p.data["kalos_zone"]
    horizontal=n in PASSES
    a,b,outside,inside,tone,hint=(PASSES if horizontal else VERTICAL)[n]
    p.data["name"]=outside+"－"+inside+"关口"
    from .kalos_crafts import route_badge
    p.depth.append(lambda pic:route_badge(ImageDraw.Draw(pic),horizontal,a,b,p.palette))
    if horizontal:
        pin(p,spawn=(10,7),guest5=(14,9))
        room(p,(3,6,18,8),(5,4,16,9),(7,3,14,10),tone=tone,
             windows=[(7,3,2),(13,3,2)],zoom=1.91)
        rug(p,(4,6,17,8),pattern=1)
        furniture(p,("green",5,4),("green",16,4),("tv",10,3,3),
            ("desk",7,5,3),("gallery",13,5,3),("seat",8,10,3),
            ("green",13,10),("shelf",5,9,2))
        counter(p,(7,5,9,5))
        resident(p,8,4,"ranger","关口向导","往西是"+outside+"，往东是"+inside+"。"+hint)
        note(p,14,5,"← "+outside+"　　　"+inside+" →")
        p.linking([(4,7),(8,6),(10,8),(14,8),(17,7)])
    else:
        pin(p,spawn=(7,11))
        room(p,(6,4,8,19),(4,6,11,17),(3,8,13,14),
             tone=tone,windows=[(4,6,2),(10,6,2)],zoom=1.92)
        rug(p,(6,5,8,18),pattern=1)
        furniture(p,("green",4,6),("green",10,6),("desk",5,9,1,4),
             ("gallery",10,9,3),("shelf",3,12,2),("green",13,14),
             ("sofa",10,13,3),("green",4,17),("green",10,17))
        counter(p,(5,9,5,12))
        resident(p,4,10,"ranger","关口向导","往北是"+outside+"，往南是"+inside+"。"+hint,"right")
        resident(p,10,14,"camper","过路人",hint,"left")
        note(p,11,9,"↑ "+outside+"\n↓ "+inside)
        p.linking([(7,5),(6,10),(11,10),(7,13),(7,18)])


TEAROOMS={163:("遥香市・山坡咖啡馆",5,"有人会把秒表放在桌上，一边喝咖啡一边算今天骑得快不快。"),
    204:("香薰市・树屋咖啡馆",4,"二楼的窗边听得见工厂的汽笛声。"),
    216:("百刻市・日影咖啡馆",3,"每当影子落在楼上的桌子上，就快到傍晚了。")}
for n in TEAROOMS:
    threshold("zone_"+str(n),"zone_"+str(n+1),6,8,"left")
    threshold("zone_"+str(n+1),"zone_"+str(n),6,6,"left")


@quarter(zones(TEAROOMS),kind="inside")
def coffee(p):
    title,tone,remark=TEAROOMS[p.data["kalos_zone"]]
    p.data["name"]=title
    pin(p,spawn=(12,12))
    room(p,(6,8,19,13),(9,6,17,14),(10,15,12,16),(19,9,22,12),tone=tone,
        windows=[(9,6,2),(16,6,2)])
    rug(p,(10,10,12,14),pattern=2)
    furniture(p,("work",12,6,3),("green",17,6),("shelf",9,6,2),
         ("tea",15,11,2),("seat",15,10),("seat",16,12),
         ("tea",20,11,2),("seat",20,12),("green",9,14),("green",18,13))
    till(p,11,9,15)
    counter(p,(11,9,15,9))
    resident(p,13,8,"clerk","咖啡师",remark)
    resident(p,19,11,"gentleman","常客","楼上的长桌适合看书，楼下的座位适合看人。","right")
    note(p,16,11,"菜单角落上写着，楼上的阅览席从左边的楼梯上去。")
    p.linking([(11,15),(13,10),(7,8),(17,10)])


@quarter(zones([n+1 for n in TEAROOMS]),kind="inside")
def reading(p):
    title,tone,remark=TEAROOMS[p.data["kalos_zone"]-1]
    p.data["name"]=title+"２Ｆ"
    pin(p,spawn=(13,6))
    room(p,(6,5,21,7),(9,3,20,8),tone=tone,windows=[(10,3,3),(17,3,3)])
    rug(p,(10,6,19,7))
    furniture(p,("shelf",9,3,2),("desk",12,4,5),("seat",13,5),("seat",15,5),
        ("gallery",18,3,3),("sofa",17,8,3),("green",21,7),("green",9,8))
    note(p,14,4,"窗外的阳光正照在摊开的书页上。")
    resident(p,18,5,"lass","咖啡馆的客人",remark,"up")
