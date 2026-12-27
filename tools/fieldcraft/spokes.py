"""Castelia's five inner streets and five docks share the bay's entrance language."""
from PIL import Image,ImageDraw
from .districts import district,retire,row,rail,local,notice,fixture,building
from .quays import medallion,distant
from .east_unova import anchor_mark,neighbors
from .boulevard import disc,drain,zebra
from .tiles import sprite,speckle,rail as rail_tile


def spokes(*zones,path="promenade",base="pavers",yards=True):
    def register(fn):
        for era in ("bw","b2"):
            @district(era," ".join(era+"_zone_"+str(z) for z in zones),base,path,yards)
            def street(p):
                fn(p)
                clear_steps(p)
        return fn
    return register


def clear_steps(p):
    # At the southern end of two streets there are two separate steps
    # to the harbour. Keep the matching address on the way back.
    move={"castelia":{(51,70):(51,71),(47,68):(47,69),(68,56):(69,56),(74,66):(73,66),(76,29):(75,29)},
          "30":{(9,32):(9,31),(29,34):(29,33),(41,30):(41,29),(16,35):(16,34)}}
    for w in p.warps:
        to=w["to"]
        redirects=move.get(to["map"].split("_")[-1],{})
        at=tuple(to["at"])
        if at in redirects:to["at"]=list(redirects[at])


def city_wall(p,west,east,top,styles,entrances=()):
    # Buildings follow the curb. Only the real side entrance gets lit
    # doors, an awning, a brass threshold and an arrow. The alley is
    # recessed far enough for both the character and the doorkeeper.
    from .sidewalks import setbacks,walkway
    number=int(p.id[-2:])
    setbacks(p,number)
    (north,ty),=[q for q in p.ports if q[1]==top]
    p.art["field_framing"]={"zoom":1.51 if number!=35 else 1.65,
        "views":[[north,ty+1,11,10,51]]}
    def walls(pic):
        d=ImageDraw.Draw(pic)
        walkway(pic,p,west,east,top,number,entrances)
        for side,edge in enumerate((west,east)):
            for j in range(10):
                y=(j-1)*138+40+(34 if side else 0)
                width=128 if west>9 else 108
                w=width-4
                h=136
                x=edge*16+3 if side else (edge+1)*16-w-4
                d.rectangle((x-3,y+64,x+w+2,y+h+3),fill="#5e6474")
                pic.alpha_composite(distant(w,h,styles[(side+j)%len(styles)]),(x,y))
        from .canopies import skyline,side_lobby
        skyline(p,pic,west,east,top)
        for x,y,delta,color in entrances:
            side_lobby(pic,x,y,delta,color,int(p.id[-2:]))
    from .canopies import directories
    directories(p,top)
    p.depth.append(walls)
    for x,y,delta,color in entrances:
        medallion(p,x,y,"left" if delta<0 else "right",hotel=True)
    for x,y in sorted(p.ports):
        if y in (top,63):
            medallion(p,x,y,"up" if y==top else "down")
    p.paving((0,0,31,63))


def grove(p,*spots):
    for x,y in spots:
        fixture(p,"tree",x,y,anchor=[24,48],depth=2,width=2)


@spokes(31,34,path="quay")
def wide(p):
    gym=p.id.endswith("_31")
    late=p.region=="b2"
    if gym:retire(p,"b2fa29c3")
    west=6 if gym else 7
    east=48 if gym else 46
    p.box("lawn",(8,20,11,28),(20,20,23,28),(8,37,11,42),(20,36,23,41),
          (8,52,11,58),(20,52,23,58))
    p.lane(4,(15,17),(15,62))
    p.lane(3,(9,16),(9,18),(15,18))
    p.lane(3,(west,32),(15,32))
    p.lane(3,(25,east),(15,east))
    p.lane(3,(9,63),(9,61),(15,61))
    if not gym:p.lane(2,(15,60),(15,63))
    p.square("promenade",(12,29,19,34),(12,east-3,19,east+2))
    city_wall(p,5 if gym else 4,26,16,("red","sand","cream","teal") if gym else ("ice","grey","teal","indigo"),
        ((west,32,-1,"#ae424a" if gym else "#548764"),(25,east,1,"#408568" if gym else "#486fa0")))
    # The gym approach must remain clear for the Plasma confrontation.
    grove(p,(10,24),(22,24),(10,41),(22,41),(22,56))
    p.bed("mix",(9,25,11,26),(20,25,22,26),(9,38,11,38),(20,38,22,38),
          (9,55,11,57),(20,57,22,58))
    p.bed("iris",(10,21,11,22),(20,21,22,22),(20,52,22,53),(9,52,11,53))
    row(p,"lantern",(12,27),(19,27),(12,35),(19,35),(12,50),(19,50),(12,59),(19,59))
    row(p,"bench",(10,43),(21,43),(20,29))
    disc(p,15,32,21)
    disc(p,15,east,20,("#31525d","#69a47d","#ebefa5","#77c4c3") if gym else ("#4f567b","#7796c8","#fff1c5","#56749a"))
    p.linking([(9,17),(west+1,32),(24,east),(15,61),(9,62)])
    if not gym:
        p.linking([(15,62),(9,62)])
        p.data["street_refuges"]=[[22,31,21,31]]
        local(p,22,31,"事务员","北边通中央广场，南边通往游览船码头。飞云街沿路有两处侧门。",46,"left")
        local(p,11,48,"旅行者","从海滨拐进来，一路往北穿过喷泉广场，就能到北街。",22,"right")
    else:
        notice(p,20,east-2,"道馆街  ·  东侧绿招牌就是飞云道馆。")
        neighbors(p,{(14,52):("挑战者","沿街往北一点，东边挂绿招牌的那扇门就是道馆。"),
            (16,45):("旅人","走到街道北端，广场中间有座大喷泉。"),
            (10,57):("职员","这条街南边就是港口。如果要去自由码头，过街时要留意车。")})


@spokes(32,33,35)
def arcade(p):
    n=int(p.id[-2:])
    north=n==32
    narrow=n==35
    top=29 if narrow else 16
    left=15 if narrow else 13 if north else 12
    south=13 if narrow else 12
    p.lane(3,(left,top),(left,top+2),(16,top+2),(16,61),(south,61),(south,63),k="brick" if narrow else "promenade")
    if not north:p.lane(2,(16,60),(16,63))
    entries={32:((10,42,-1,"#326281"),(21,36,1,"#89464e"),(21,43,1,"#477455")),
             33:((22,40,1,"#ae3d69"),),35:((20,46,1,"#9d7754"),)}[n]
    city_wall(p,11 if narrow else 8,21 if narrow else 23,top,
              {32:("teal","grey","cream"),33:("red","ice","cream"),35:("indigo","grey","red")}[n],entries)
    for x,y,delta,_ in entries:
        p.lane(2,(x,y),(16,y))
    if north:
        p.square("quay",(12,34,19,38),(12,41,19,45))
        row(p,"lantern",(11,18),(20,18),(11,31),(20,31),(11,49),(20,49),(11,59),(20,59))
        row(p,"planter_compact",(11,24),(20,24),(11,54),(20,54))
        p.linking([(13,17),(20,36),(11,42),(20,43),(12,62)])
    elif n==33:
        p.square("rose",(12,37,19,43))
        disc(p,16,40,20,("#8d4055","#da9083","#fcdbc0","#b55863"))
        row(p,"lantern",(11,20),(20,20),(11,33),(20,33),(11,46),(20,46),(11,58),(20,58))
        row(p,"planter",(11,25),(20,25),(11,53),(20,53))
        notice(p,20,38,"飞云画室  ·  入口就在东侧彩色调色盘下，正在展出合众风景画。")
        p.linking([(12,17),(21,40),(16,62),(12,62)])
    else:
        row(p,"lantern",(14,36),(19,42),(14,52),(19,57))
        row(p,"crate",(13,42),(14,58))
        drain(p,(17,36),(16,41),(17,56))
        p.linking([(15,30),(19,46),(16,62),(13,62)])


@spokes(30,base="pavers",path="quay")
def square(p):
    p.lane(3,(18,0),(19,6),(11,7),(11,21),(9,31),(9,32))
    p.lane(3,(11,19),(32,19),(34,27),(40,28),(41,30))
    p.lane(3,(19,7),(30,7),(31,19))
    p.lane(3,(27,19),(25,27),(27,33),(29,34))
    p.lane(3,(16,19),(16,35))
    p.paving((0,0,44,50))
    p.box("lawn",(6,9,9,15),(32,9,35,15),(2,23,7,28),(36,22,40,25))
    p.linking([(18,1),(9,31),(16,34),(29,33),(41,29)])
    from .rotary import park
    from .relic import start
    start(p,(22,18))
    p.art["field_framing"]={"zoom":1.28,"views":[[21,17,15,9,63]]}
    p.depth.append(lambda pic:park(p,pic))
    for x,y in sorted(p.ports):medallion(p,x,y,"up" if y==0 else "down")
    row(p,"lantern",(10,22),(17,22),(25,22),(32,22))
    row(p,"bench",(7,15),(33,15))
    grove(p,(9,13),(34,13),(6,26),(38,25))
    p.bed("mix",(5,27,7,27),(36,23,38,23),(8,9,9,10),(32,9,33,10))
    p.bed("rose",(5,23,7,23),(36,24,39,25),(8,14,9,14),(32,14,33,14))
    notice(p,22,20,"飞云中央广场  ·  向北是４号道路，南侧从西到东依次是道馆街、窄巷、时尚街和飞云街。")


@spokes(36,37,38,39,40,path="teak",yards=False)
def wharves(p):
    n=int(p.id[-2:])
    late=p.region=="b2"
    p.existing((0,0,p.w-1,p.h-1))
    if n==36:
        from .liberty import boarding
        p.spawn=(22,12)
        p.data["spawn"]=[22,12]
        if late:
            boarding(p,(20,12),(5,12),"right")
        else:
            p.data["unova_script_links"]=["unova_bw_zone_235"]
        neighbors(p,{(21,11):("水手","踩上我脚边的船锚标记就能登船。返航也走岛的西码头。" if late else
                                "船开往自由庭园岛。请在飞云市宝可梦中心领取自由船票。"),
                     (24,15):("旅客","岛上只有一个码头。想回来，就去西边找白帽水手。"),
                     (25,16):("旅客","我喜欢从岛上的大喷泉走到灯塔前，顺便看看海。")})
        p.lane(2,(20,12),(25,12))
        p.lane(3,(31,6),(30,8),(25,8),(20,17),(20,21))
        p.lane(2,(25,4),(25,10))
        p.linking([(31,7),(25,5),(23,12),(21,12),(20,21)])
    elif n in (37,38,39):
        for x,y in p.ports:
            if y<=3:p.lane(3,(x,y),(x,6),(15,6))
        p.lane(3,(15,5),(15,22))
        p.lane(2,(15,16),(19,16))
        p.linking([*[(x,y+1) for x,y in sorted(p.ports) if y<=3],(15,14),(15,22)])
        if n==38 and not late:
            # Retain the story identities. A staggered group lets a northbound
            # visitor see all three faces and talk from either side.
            at={3:[14,12],2:[12,12],4:[13,10]}
            for r in p.data["unova_cast"]:
                if r["local_id"] in at:
                    r["at"]=at[r["local_id"]]
                    r["facing"]="right" if r["local_id"]!=4 else "down"
            neighbors(p,{(15,23):("看海的旅人","这条码头安静，坐在长椅上就能看到船入港。"),
                (11,18):("水手","飞云道馆在西北边的街上，从台阶上去，沿海边向左走。")})
        if n==39:
            # The closed ticket gate is on the gangway itself. A ship
            # returning at either story stage leaves the visitor on the
            # free pier tile to its west. The sailor moves beside the ticket booth.
            for actor in p.npcs + p.data["unova_cast"]:
                if actor.get("unova_local_id",actor.get("local_id"))==0:
                    actor["at"]=[19,16]
            # Remove just the planter directly beside the ticket booth.
            # The spare landing at 18,15 must still work on older saves.
            p.dry[15,17]=True
            p.fixed[15,17]=False
            p.hard.discard((17,15))
            p.data["physics"]["collision"][15][17]=0
            p.guests.difference_update(((18,16),(18,15)))
            p.guests.update(((19,16),(17,15)))
            p.reserved.update(p.guests)
            p.data["street_actors"]=sorted(p.guests)
            next(w for w in p.warps if w.get("source_warp")=="royal_unova")["to"].update(
                at=[29,28],arrival_from=[29,29],facing="up")
            p.linking([(15,14),(17,16)])
    else:
        p.lane(3,(1,9),(11,9),(11,19))
        p.lane(2,(1,12),(15,12),(15,17))
        p.linking([(2,9),(2,12),(11,18),(15,16)])
        if late:
            p.lane(2,(11,18),(10,21),(19,21),(19,17),(18,17))
            p.linking([(11,18),(19,17)])
    from .harbourside import make
    make(p)
    for x,y in sorted(p.ports):
        if y<5 or x==1 or (x,y)==(31,6):
            medallion(p,x,y,"left" if x==1 else "up")
        elif n==40:medallion(p,x,y,"left",hotel=True)
        else:p.depth.append(anchor_mark(x,y))
