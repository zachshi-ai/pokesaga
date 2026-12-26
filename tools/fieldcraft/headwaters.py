"""Route 21. The unbroken headland keeps the through beach and the
frigate pier on opposite shores. Four swimmers have real sight lines.
Both galleries keep their jumps, surf pools and Strength boards."""
from PIL import ImageDraw
from scipy import ndimage

from .districts import fixture,guests,notice
from .foothills import uplands
from .habitation import each
from .karst import chamber
from .pastures import patch,contour
from .relic import start,entry,marker,trails
from .tidepools import breakers,tidegrass
from .trailers import streams


def descent(d,x,y,side,paint):
    """A stair cut below grade, with the first tread on the trigger.
    Cheeks and the arch only extend into the non-walkable bank."""
    u=x*16+8;v=y*16+8
    def xy(t,s):
        return (u-s,v+t) if side else (u+t,v+s)
    def shape(coords,c,edge=None):d.polygon([xy(*q)for q in coords],fill=c,outline=edge)
    def box(l,t,r,b,c,edge=None):shape([(l,t),(r,t),(r,b),(l,b)],c,edge)
    shape([(-13,-5),(-8,-7),(9,-7),(14,-3),(14,10),(10,16),(-10,16),(-14,10)],"#a26649")
    box(-9,-7,9,15,"#352632")
    for i,tint in enumerate(["#ffe6af","#edbe84","#c59172","#80576a","#613e4a"]):
        h=-7+i*4
        box(-7,h,7,h+2,tint)
        box(-7,h+1,7,h+2,["#c28c61","#a56950","#8d5755","#60465b","#4c3243"][i])
    for sign in (1,-1):
        for start,wide,top in [(-7,6,"#ffe4a1"),(1,5,"#e6b27d"),(8,5,"#c68b63")]:
            a,b=8*sign,(8+wide)*sign
            shape([(a,start),(b-sign,start),(b,start+2),(b,start+6),(b-sign,start+7),(a,start+7)],
                "#a5664e","#764551")
            box(a,start+1,b-sign,start+4,"#d09362")
            box(a,start+1,b-sign,start+1,top)
        box(sign*9,-5,sign*12,-3,paint)
        d.point(xy(10*sign,-5),fill="#fffdd4")
    for offset,color in [(0,"#543647"),(1,"#995e52"),(4,"#e6ac71"),(5,"#ffe09e")]:
        d.line([xy(-11,10+offset),xy(-7,12+offset),xy(6,12+offset),xy(11,10+offset)],fill=color,width=2)


def shoals(p):
    p.data["street_disjoint"]=True
    p.art["field_framing"]={"zoom":1.45}
    # Do not snap swimming trainers to the nearest piece of land.
    ox,oy=p.data["unova_origin"]
    for actor in p.data["unova_cast"]:
        if actor["model"] not in (40,41):continue
        p.reserved.discard(tuple(actor["at"]))
        x,y=actor["source_at"]
        actor["at"]=[x-ox,y-oy]
        p.reserved.add(tuple(actor["at"]))
    bay=contour(p,(9,0),(17,0),(17,3),(20,6),(20,9),(18,12),(18,16),
        (22,19),(22,24),(19,26),(19,30),(21,32),(21,36),
        (18,40),(18,43),(15,46),(5,45),(2,43),(2,38),(6,33),(6,29),(2,25),(2,20),
        (6,16),(9,16),(9,12),(6,9),(6,6),(9,3))
    # Pair of reef spurs part the current around a palm-covered cay.
    bay&=~patch(p,(9,18,11,20),(11,19,12,23),(12,21,14,22),(7,25,8,27),
        (13,31,13,33),(10,35,12,36),(11,37,11,37),(17,39,19,40))
    cay=patch(p,(14,31,17,34),(14,32,18,33),(15,35,17,35))
    shore=patch(p,(4,41,9,47),(5,40,7,42),(7,44,12,51),(10,46,15,49),
        (11,45,13,46),(6,50,10,55),(5,53,8,56),(11,50,12,51),(14,50,14,50))
    berth=contour(p,(31,35),(36,32),(44,32),(49,37),(49,54),(44,59),(34,59),
        (30,55),(30,50),(31,46),(28,42),(28,38))
    quay=patch(p,(23,49,33,49),(24,48,29,51),(25,47,28,50),(25,52,33,54),
        (27,50,33,55),(28,56,31,56),(30,39,33,43),(31,44,33,50))
    land=shore|cay|quay
    wet=(bay|berth)&~land
    # The sheltered side of a breakwater is a rock wall. Only offshore
    # crests get the pale surf fringe.
    cliff=contour(p,(1,40),(10,40),(14,43),(18,42),(23,39),(26,41),(28,46),
        (31,50),(29,58),(23,61),(22,63),(1,63))
    cliff|=patch(p,(12,49,23,63),(1,48,7,63),(19,41,23,55),(4,38,5,42),
                 (13,32,13,33),(10,19,11,20),(11,20,12,23))
    cliff|=patch(p,(25,41,28,47),(27,45,30,49),(43,30,47,33),(47,33,50,36),
        (15,39,17,41),(15,40,16,43),(17,39,19,42),(4,15,7,16),
        (9,18,11,19),(10,19,12,21),(26,55,28,61))
    sea=~cliff
    thicket=patch(p,(10,55,15,60),(3,59,17,63),(6,58,9,58),(12,53,13,54),
        (17,57,20,63),(20,59,22,63),(17,45,20,47),(19,45,22,46),
        (2,49,4,52),(0,47,2,51),(0,50,1,55),(23,53,24,55))
    uplands(p,land,wet,patch(p),patch(p),~thicket)
    start(p,(11,47))
    for actor in p.data["unova_cast"]:
        if actor["model"] in (40,41):
            x,y=actor["at"]
            assert p.wet[y,x]
    parts,count=ndimage.label(~p.fixed)
    assert count==2 and parts[0,13]==parts[49,14]!=parts[49,24],count
    p.estuary=True
    p.base=p.path="shell"
    p.land[p.dry]="shell"
    streams(p,tidal=True,sea=sea)
    breakers(p,sea)
    for x,y in [(10,20),(12,23),(16,33),(9,43),(4,47),(8,55),(15,54),(21,47),(26,47),(25,54)]:
        fixture(p,"palm",x,y,width=1)
    tidegrass(p,(1,42,3,49),(10,52,16,53),(17,44,22,44),(19,50,22,54),(23,54,25,56))
    p.square("shell",(14,31,17,34),(5,53,8,55))
    p.lane(2,(6,54),(7,54),(7,50),(9,50),(9,47),(11,47),(11,45))
    p.lane(2,(5,40),(5,45),(9,45),(9,47))
    p.lane(2,(10,44),(10,46))
    p.linking([(14,49),(9,47),(5,41),(6,53)])
    p.sail((13,0),(14,12),(17,21),(16,29),(14,32),(14,39),(11,45))
    notice(p,15,48,"海边洞穴  ·  沿南壁的石阶下洞。想去东边的码头，进洞后先往南，沿东墙冲浪向北。")
    notice(p,26,51,"礁壁把海湾隔成了两半。西面岩缝通海边洞穴，东面是等离子驱逐舰停靠的码头。")
    def rock_cut(pic):
        d=ImageDraw.Draw(pic)
        descent(d,14,50,False,"#81e8df")
        descent(d,23,49,True,"#ffcf65")
    p.depth.append(rock_cut)



@each([],["seaside_cave"])
def tides(p):
    from .riverways import survey
    import numpy as np
    p.data.update(name="海边洞穴·潮汐厅",street_disjoint=True,
                  unova_staging={"u2_crustle":{"story":[28,10]}})
    p.art["field_framing"]={"zoom":1.68}
    # A continuous channel, with backwaters and rock teeth, replacing
    # the single featureless column along the east wall. No new way
    # across the jumping ledges or to the cove beyond the eastern door.
    sea=p.wet|patch(p,(24,16,26,22),(23,20,27,25),(27,21,28,23),(24,24,26,30),
        (25,29,27,34),(23,32,26,39),(22,37,25,39),(24,39,26,47),
        (23,44,27,48),(26,45,28,47),(26,48,26,52),(21,18,23,19),(22,17,24,18),
        (18,17,19,17),(16,46,17,47))
    sea&=~patch(p,(23,20,23,20),(26,23,26,23),(24,35,24,36),(26,45,26,46))
    # Make the east door visible on return. The prompt is reachable
    # from the side, even in old saves made east of the blocker.
    rock=(p.fixed|patch(p,(28,9,28,9)))&~sea
    # The hidden cache on the north wall is investigated from below.
    p.reserved.discard((29,3))
    survey(p,rock,sea,p.encounters&~rock&~sea,patch(p))
    p.reserved.add((29,3))
    p.data["physics"]["phenomena"]=["".join(row) for row in np.where(sea,"4",np.where(p.encounters,"2","0"))]
    start(p,(7,16))
    for w in p.warps:
        if w["at"]==[30,10]:
            w["to"].update(unova_requires=["u2_crustle"],
                unova_denied="礁石动了一下！得先叫醒岩殿居蟹。阿克罗玛在青海波市西边的22号道路。")
    guests(p,"u2_badge_8","u2_mchn",[(28,10,326,"left","岩殿居蟹",
        "岩石下面传来呼噜声。去22号道路找阿克罗玛，他或许有叫醒它的办法。")])
    trails(p,[(6,15),(10,12),(6,19),(5,23),(13,22),(19,22),(19,41),(6,41),(6,55),(14,41),(14,51)],
        [(19,42),(19,31),(19,23),(12,23),(12,27),(16,27)],
        [(5,26),(3,30),(6,30)],[(6,33),(5,37),(7,38)],[(9,30),(16,30),(14,37),(14,41)],
        [(10,5),(15,7),(22,7)],[(16,14),(16,11),(22,10),(27,10),(27,11),(29,11),(29,5)])
    p.sail((14,48),(19,49),(25,50),(25,41),(25,30),(25,19),(22,14),(17,14))
    p.sail((14,53),(20,53),(23,51))
    def light(pic):
        d=ImageDraw.Draw(pic)
        for x,y,face,col in [(6,14,"up","#81e8df"),(30,10,"right","#ffcf65"),(6,56,"down","#eead89")]:
            entry(d,x,y,face,glow=col)
    chamber(p,"sea",{(23,7):False,(16,15):False},
        flights=[(9,13,11,14),(19,24,20,25),(11,33,13,34),(5,43,7,44),(14,39,15,40)],
        glints=[(8,6),(21,5),(12,12),(4,18),(13,20),(21,26),(8,35),(10,40),
                (13,49),(26,45)],callback=light)
    marker(p,8,14,"碧色标记通向21号水道。向南，西侧有连续落差。东侧长坡可步行往返。")
    marker(p,18,25,"顺坡向南走到底，向西转。沿窄脊下到水边，从浅滩冲浪向北去东洞口。")
    marker(p,12,40,"西南去涟漪湾，北面石阶通向洞穴中层。登东岸码头请从东南的浅滩下水。")
    marker(p,13,47,"前方是水道南端。向东北，穿过岩柱之间的狭道，一直向北，到对岸再走东边的黄灯洞口。")
    marker(p,24,10,"东行是码头。沿水道南下，左手边有一处小沙洲。要上北台地可以往西下楼。")


@each([],[516])
def undertow(p):
    p.data.update(name="海边洞穴·七石回廊",street_disjoint=True)
    p.art["field_framing"]={"zoom":1.64}
    start(p,(9,16))
    trails(p,[(9,15),(13,16),(13,19),(7,21),(6,24),(5,27),(14,27)],
        [(19,4),(19,7),(24,7),(24,5),(27,5),(27,9)])
    chamber(p,"sea",{(9,14):True,(18,4):True},flights=[(11,18,12,19),(19,5,19,6),(5,25,5,26)],
        glints=[(13,14),(8,19),(11,28),(16,26),(21,4),(27,3),(28,15),(24,23),(18,26)])
    marker(p,11,14,"七石回廊  ·  北侧石梯通向上层的高台。推石前先看它要落进哪一个坑，再找能站脚的位置。")
    marker(p,18,6,"这边石梯上去是高台，朝下跳能回到大厅。西岸的另一座石梯通往潮池。")
    marker(p,8,26,"落石就位后会铺成平地。从两侧找能推动巨石的位置。西南角还有一条小路。")
