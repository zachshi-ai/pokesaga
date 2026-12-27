"""The western shallows and the island. Surf currents are not jumps.
Every animated strip sits on an actual one-way passage, with real water
under the takeoff and the landing in both story periods."""
from PIL import ImageDraw,Image
import numpy as np
from scipy import ndimage
from .districts import district,retire,shop,local,notice,fixture,rail
from .moorings import vessel
from .habitation import (each,init,trim_room,carpet,furnish,footprints,exhibit,clock,
                         doormat,PALETTES,conversation)
from .plan import cells
from .pastures import patch,contour,timber
from .riverways import mark,survey
from .native import coords
from .tidepools import breakers,tidegrass
from .foothills import uplands
from .promenades import stairs,parasol
from .trailers import streams
from .tiles import surface,speckle


def tides(p,land,wet,grass,deep,sea,cliff,extra):
    field=p.data
    # Some strips have an arrow and no approach because of stray collision
    # on a seam. Restore the matching port before removing generic lip bits.
    vec={"left":(-1,0),"right":(1,0),"up":(0,-1),"down":(0,1)}
    for x,y,d in extra:
        dx,dy=vec[d]
        enter=(x-dx,y-dy)
        if any(w["at"]==list(enter) and w["trigger"]==d for w in p.warps):continue
        p.warps.append({"at":list(enter),"trigger":d,"source_warp":"ledge_"+d,
            "to":{"region":"unova","map":field["id"],"at":[x+dx,y+dy],"unova_native":True}})
        p.ports.add(enter)
        p.reserved.add(enter)
    lanes=[]
    for w in p.warps:
        if not str(w.get("source_warp","")).startswith("ledge_"):continue
        dx,dy=vec[w["trigger"]]
        x,y=w["at"]
        a=x+dx;b=y+dy
        assert w["to"]["at"]==[x+2*dx,y+2*dy] and w["to"]["map"]==field["id"]
        lanes.append([a,b,dx,dy])
        w["water_current"]=True
        wet[y,x]=wet[b+dy,a+dx]=True
        land[y,x]=land[b+dy,a+dx]=False
    for x,y,_,_ in lanes:
        land[y,x]=wet[y,x]=False
        sea[y,x]=True
    for w in p.warps:
        if w.get("source_warp")=="matrix":
            a,b=w["at"]
            assert w["to"].get("surf_arrival",False)
            land[b,a]=False
            wet[b,a]=True
    field["physics"].pop("ledge",None)
    p.art["tidal_lanes"]=lanes
    p.estuary=True
    field["street_disjoint"]=True
    land&=~wet
    for a,b,dx,dy in lanes:assert wet[b-dy,a-dx] and wet[b+dy,a+dx]
    uplands(p,land,wet,grass,deep,sea|cliff)
    # The foam mesh behind the arrow is open water to the rendering pass.
    # Navigation gets there only as part of a directed two-cell ride.
    streams(p,tidal=True,sea=sea,open_banks=[(x,y,x,y)for x,y,_,_ in lanes])
    breakers(p,sea)
    def crests(pic):
        d=ImageDraw.Draw(pic)
        for x,y,dx,dy in lanes:
            u=16*x+8;v=16*y+8
            d.rectangle((u-8,v-8,u+7,v+7),fill="#4275a4")
            def pt(a,b):return (u+dx*a-dy*b,v+dy*a+dx*b)
            for i,col in ((-6,"#6bb3ce"),(1,"#9ee2df")):
                d.line([pt(i-2,-6),pt(i+2,0),pt(i-2,6)],fill="#335783",width=4)
                d.line([pt(i-2,-6),pt(i+2,0),pt(i-2,6)],fill=col,width=2)
                d.line([pt(i-1,-5),pt(i+3,0),pt(i-1,5)],fill="#eefff3")
    p.depth.append(crests)


@district("bw b2","17")
def estuary(p):
    # A northern traffic lane, a smaller landing with the supply cache,
    # and a broader southern current going out to the island. Keep dry
    # sanctuary cells around every trainer, collectible and story anchor.
    wet=patch(p,(0,10,31,19),(20,7,31,20),(22,6,29,6),(2,9,27,10),
              (14,19,31,28),(0,24,31,28),(0,20,2,25),(0,28,3,38),
              (28,26,31,34),(26,34,38,38),(25,36,32,40),(29,32,44,38),
              (37,32,45,40),(48,32,49,36),(49,32,50,32),(48,35,50,37),(34,38,42,44),(42,34,45,46),(45,39,52,46),
              (50,32,52,46),(39,41,57,55),(33,42,39,54),(13,37,25,47),
              (14,39,26,48),(0,43,34,56),(0,54,30,57),(32,44,38,51),
              (43,45,55,54),(52,44,56,49),(9,41,15,45))
    land=patch(p,(56,43,63,45),(57,42,62,46),(59,40,63,48),(56,46,57,50),
               (55,48,60,49),(39,49,52,52),(40,53,48,53),(40,48,42,48),
               (43,47,51,48),(47,45,52,50),(45,44,47,45),(49,46,52,46),
               (37,42,43,43),(40,41,42,42),(38,44,39,44),
               (32,32,36,36),(33,36,36,37),(30,33,34,34),
               (17,42,21,47),(18,41,20,43),(19,48,21,48),
               (28,10,29,16),(28,15,30,17),(30,5,31,5),
               (9,20,12,22),(0,21,1,22))
    wet&=~land
    # A reef below the lab is visible right through the channel. The
    # launch from Route 1 has no foot connection to any of the islands.
    land[40:43,61:64]=False
    mark(land,False,(58,46,59,47),(57,40,58,41),(63,44,63,48))
    mark(land,True,(59,47,60,48),(61,42,62,42))
    mark(wet,False,(2,46,4,47),(7,40,12,41),(12,46,13,47),(13,51,13,54),
         (26,40,27,44),(9,18,10,19),(14,21,15,22),(27,21,28,22),
         (21,20,23,20),(30,13,30,14),(39,36,40,37),(46,40,47,41),
         (34,45,35,46),(13,49,14,50),(30,45,31,47),(26,57,31,57))
    mark(wet,True,(30,6,31,6),(11,19,12,19),(2,21,2,22),(16,39,19,40),
         (31,45,33,47),(37,46,38,47))
    sea=~patch(p,(60,41,63,46),(57,43,60,47),(56,45,57,49),(37,41,51,52),(17,42,21,47),
               (32,32,36,37),(62,39,63,40))
    # This water route has no land encounter table. Leave the small
    # islands as open turf and shingle, away from the navigation marks.
    grass=np.zeros_like(land)
    tides(p,land,wet,grass,grass.copy(),sea,~sea,
          [(19,y,"right")for y in (9,10,11)]+[(x,33,"down")for x in (50,51,52)])
    from .tideways import swimmers
    swimmers(p)
    p.land[p.dry]="shell"
    p.land[patch(p,(40,48,51,52),(45,47,49,48),(17,43,20,46),
                 (32,34,35,36),(57,42,60,45))&p.dry]="lawn"
    p.square("plank",(61,43,63,43))
    p.lane(2,(56,43),(61,43))
    p.lane(2,(58,43),(58,45),(56,45),(56,49))
    p.lane(2,(46,47),(46,51),(39,51))
    p.lane(2,(46,49),(51,49),(51,46))
    p.lane(2,(38,42),(42,42))
    p.lane(2,(19,42),(19,48))
    p.lane(2,(29,11),(29,16))
    p.lane(2,(34,32),(34,37))
    p.lane(2,(34,33),(30,33))
    p.lane(2,(43,51),(43,53))
    p.lane(2,(39,51),(39,49))
    p.lane(2,(51,49),(52,49))
    p.bed("iris",(39,50,41,52),(48,50,51,51),(57,44,59,45))
    p.bed("mix",(17,44,20,46),(32,35,36,36),(43,48,45,49))
    p.bed("rose",(49,47,50,48))
    parasol(p,48,47,"teal")
    for xy in [(48,47),(48,48),(49,47),(49,48)]:p.accents.pop(xy,None)
    notice(p,59,42,"十七号水路　从西侧下水。白色浪尖指向水流方向。南航道通十八号道路，北航道通实验室。")
    notice(p,47,52,"向西顺流，沿着南侧礁石前进。北面有几处可以歇脚的沙洲。")
    local(p,60,45,"舵手","潮水把我推到了出发点。顺着白色的浪走，就不会逆流打转了。",30,"left")
    from .quays import medallion
    p.square("plank",(61,42,62,45),(63,43,63,43))
    rail(p,"piling",(61,41,63,41),(61,46,63,46))
    medallion(p,63,43,"right")
    p.linking([(62,43),(56,43),(56,49)])
    p.linking([(51,46),(51,49),(46,49),(40,51)])
    p.sail((56,43),(54,43),(52,49),(39,51),(37,50),(30,51),(25,54),(25,48),
           (19,44),(16,44),(8,44),(0,44))
    p.sail((38,43),(35,43),(35,39),(34,37),(34,32),(37,32))
    p.sail((0,12),(9,12),(13,17),(15,24),(12,27),(22,25),(29,21),(29,16),(31,18))



@each([238])
def peninsula(p):
    retire(p,"e86ce9")
    late=p.region=="b2"
    land=patch(p,(11,7,14,14),(10,10,14,13),(13,11,23,14),(16,8,24,14),
        (17,7,21,7),(19,8,24,11),(23,12,25,12),
        (16,15,18,20),(15,16,17,17),(11,16,12,20),
        (10,18,16,21),(11,21,15,23),(15,18,19,20))
    wet=patch(p,(0,7,9,30),(10,26,20,28),(5,28,13,31),(18,26,20,31),
         (7,24,11,26),(4,28,5,29),(0,29,3,31),(20,25,22,27),
         (21,16,29,24),(25,14,30,24),(27,3,30,15))
    mark(wet,False,(1,14,3,14),(3,7,4,8),(9,16,10,20),(1,22,2,23),
         (21,21,22,23),(26,19,27,20),(17,26,17,26))
    mark(wet,True,(1,13,3,13),(21,24,22,26),(22,14,23,16),
         (23,15,27,17),(25,15,29,21),(26,11,28,14))
    mark(land,False,(11,8,12,9),(10,10,11,10),(11,16,12,17))
    grass=patch(p,(11,18,14,21),(10,20,15,22),(11,22,13,23))
    deep=patch(p,(12,20,13,22))
    cliff=patch(p,(10,4,24,14),(10,14,20,24))
    sea=~cliff
    tides(p,land,wet,grass,deep,sea,patch(p,(9,14,15,17),(15,14,20,17)),
          [(10,y,"right")for y in (26,27,28)])
    beach=patch(p,(10,7,14,15),(20,13,24,14),(17,18,19,21))
    p.land[beach&p.dry]="shell"
    p.lane(2,(10,12),(21,12),(21,7))
    p.lane(2,(12,12),(12,14))
    p.lane(2,(17,12),(17,19),(14,19),(14,22),(11,22))
    stairs(p,16,18,15,16)
    # Bind the cliff lip to a single stair apron. The small sand cuts on
    # the south side otherwise leave unconnected diamonds of grass.
    p.square("trail",(13,13,21,14),(16,17,18,17))
    shop(p,"signal_lab",21,7,depth=2)
    p.lane(2,(21,14),(21,12),(25,12))
    p.bed("mix",(17,9,19,10),(22,13,23,14),(16,18,17,18))
    p.bed("iris",(11,10,13,11))
    rail(p,"white",(22,7,24,7),(16,7,18,7))
    notice(p,19,11,"P2实验室　从西面的沙滩可以下水。往南穿过礁石，就是十七号水路。")
    if late:
        vessel(p,3,27,2,[(25,12)])
        p.square("teak",(23,12,25,12))
        notice(p,23,11,"东侧栈桥　亮起绿灯时才能登船。")
    else:
        fixture(p,"lantern",24,12)
    p.linking([(21,8),(21,14),(23,12),(10,12),(12,14),(17,17),(14,19),(11,22)])
    from .relic import start
    start(p,(21,12))
    p.art["field_framing"]={"zoom":1.46,"views":[[21,9,8,11,60]]}
    p.sail((10,12),(7,12),(0,12),(5,21),(6,30),(5,31),(14,27),(18,31))


@each([239])
def lab_room(p):
    # A separate unused editor matrix began at y32 and supplied the old
    # spawn and every story anchor. The actual laboratory occupies y2..9.
    theme=PALETTES[2]
    p.data["name"]="P2实验室·研究室"
    pieces=[("work",5,2,3),("tv",2,2,2),("books",9,2,2),("work",1,4,2),
            ("work",1,6,2),("work",10,5,2),("books",10,7,2),("leaf",1,8)]
    init(p,(6,6),(0,0,13,10),cells(1,2,11,8)|cells(5,9,7,9),
         wall=footprints(pieces),anchors=[(6,4),(4,4),(8,4),(3,6),(9,6),(6,5)])
    exhibit(p,6,2,"旧终端的指示灯一直闪着。屏幕里留下了一幅结构图，右上角标着四个不同颜色的插槽。")
    exhibit(p,10,7,"日志的最后一页浸过海水。只看得清日期旁边的字样，研究终止。")
    p.linking([(5,8),(7,8),(6,3),(9,7),(3,4)])
    def workshop(pic):
        d=trim_room(pic,1,2,11,8,theme,floor="quay",windows=[(8,3)])
        for col in (1,10):
            for y in range(3,9):
                for u in range(2):
                    pic.paste(surface("slate",speckle(u,y,col)%6),((col+u)*16,y*16))
        clock(d,72,14)
        furnish(d,theme,pieces)
        from .workbench import INK,PALE,JADE
        # The four ports of the retired terminal match the log at this
        # very desk. Leave the specimen on the floor in front of it.
        d.rounded_rectangle((83,23,124,42),2,fill="#8b9ba0",outline=INK)
        d.rectangle((85,24,122,40),fill="#1d3b53",outline="#bec6bd")
        for i,c in enumerate(("#ffe478","#db6969","#84cfed","#9d77c8")):
            u=88+i*9
            d.rectangle((u,28,u+5,37),fill=JADE,outline="#819aa6")
            d.rectangle((u+1,29,u+4,35),fill=c)
            d.point((u+2,30),fill=PALE)
        d.rectangle((34,26,61,35),fill="#273d53")
        d.line((35,31,40,31,42,28,47,34,49,30,57,30),fill="#81d5bc",width=2)
        for x,y in ((16,57),(160,73)):
            d.rectangle((x+2,y,x+29,y+14),fill="#2d5065",outline=INK)
            for i in range(3):
                u=x+6+i*8
                d.rectangle((u-2,y+2,u+3,y+12),fill="#419599",outline="#70c9c2")
                d.line((u-1,y+5+i,u+2,y+5+i),fill="#fbe0a9")
                d.point((u,y+3),fill=PALE)
        for u in (20,28,36):
            d.rounded_rectangle((u,92,u+5,103),2,fill="#72b9bd",outline=INK)
            d.line((u,92,u+5,92),fill=PALE)
            d.line((u+3,98,u+3,101),fill=PALE)
        carpet(d,(5,6,7,7),theme,1)
        doormat(d,5,9,3,theme)
    p.depth.append(workshop)


@each([388])
def house(p):
    p.data["name"]="十八号道路·山腰小屋"
    theme=PALETTES[5]
    pieces=[("chart",3,2,3),("stove",8,2,2),
            ("bed",1,2),("books",8,5,2),("tea",6,6,2),("sofa",7,8,3),("leaf",1,9)]
    init(p,(4,9),(0,0,11,11),cells(1,2,9,9)|cells(3,10,5,10),wall=footprints(pieces))
    exhibit(p,4,2,"海图的西南角画着一处浅滩。北边那行字说，顺着白浪走，就能绕回实验室。")
    conversation(p,[("护林员","小屋前面的石阶通往山下。西边是沙滩，东边是海湾。"),
                    ("旅人","赶了一天的路，总算能在这里喝口热茶。")])
    p.linking([(3,9),(5,9),(4,3),(7,4),(2,7)])
    def lounge(pic):
        d=trim_room(pic,1,2,9,9,theme,windows=[(1,2),(6,2)])
        carpet(d,(3,4,6,7),theme)
        furnish(d,theme,pieces)
        from .keepsakes import routes
        routes(d,388,p.region=="b2")
        doormat(d,3,10,3,theme)
    p.depth.append(lounge)


@district("bw b2","18")
def mesa(p):
    # Three landings. The old sand spit at the west end holds the waterfall
    # machine. The upper and lower paths can also be joined by two boulders.
    p.lane(2,(54,57),(54,53),(53,53),(53,47),(51,47),(51,44),
           (46,44),(46,42),(40,42),(40,37),(38,36),(38,32),(33,32),(33,34),(28,34))
    p.lane(2,(55,45),(51,45),(51,40),(50,40),(50,35),(47,34),(46,33),
            (46,23),(42,23),(42,20),(33,20),(33,13),(34,13),(34,7),(26,7))
    p.lane(2,(39,14),(39,10),(49,10),(49,9),(56,9),(56,13),(58,13))
    p.lane(2,(39,14),(34,14))
    p.lane(2,(26,7),(26,4),(12,4),(12,10),(7,10),(7,13),(5,13),(5,17),
           (9,17),(9,21),(8,21),(8,26),(6,26),(6,31),(5,31),(5,50),(7,50),(7,53),
           (12,53),(12,55),(19,55),(19,52),(30,52),(30,56),(34,56),(34,57))
    p.lane(2,(19,55),(21,55),(21,52))
    p.lane(2,(34,56),(42,56),(42,54),(47,54),(47,56),(52,56),(52,54))
    p.lane(2,(5,40),(14,40),(14,42),(24,42),(24,48),(24,52))
    p.lane(2,(5,39),(15,39))
    p.lane(2,(28,33),(28,36),(25,36),(25,42),(35,42),(35,37))
    p.lane(2,(5,17),(21,17),(21,10),(22,10),(22,7),(26,7))
    p.lane(2,(27,36),(21,36),(21,29))
    p.lane(2,(37,41),(40,41))
    p.lane(2,(49,36),(49,40))
    p.lane(2,(48,40),(51,40))
    p.lane(2,(43,23),(43,26))
    p.lane(2,(13,55),(13,58))
    p.lane(2,(21,10),(18,10),(18,7))
    # The imported island retains its terrace outline but has isolated
    # collision-free scraps outside it. Keep only the connected mainland.
    land=p.dry.copy()
    land|=p.road!=""
    mark(land,True,(25,4,27,8),(17,7,20,9),(14,14,17,17),(4,47,8,52),
         (9,6,13,11),(10,53,14,56),(13,54,19,56),(17,53,19,57),
         (23,43,26,47),(24,48,25,50),(37,33,40,36),(43,21,47,26),
         (32,12,35,18),(38,54,45,57),(45,51,47,56),(54,44,55,46),
         (8,32,10,37),(18,33,23,36),(14,39,17,43),(20,39,24,42),
         (34,37,37,43),(47,32,51,36),(49,32,52,40),(38,39,42,41),
         (55,9,58,13),(57,11,59,13),(43,18,45,20),(36,16,38,21))
    mark(land,False,(17,38,19,40),(18,43,20,44),(23,49,23,50),(26,49,27,50),
         (26,31,30,32),(0,0,1,63),(58,15,63,63),(0,60,63,63),(59,11,63,14),(54,11,54,14),(45,12,53,14))
    for x,y in p.reserved:
        if x<60:land[y,x]=True
    islands,n=ndimage.label(land)
    keep={islands[y,x] for x,y in p.reserved if x<60}
    land&=np.isin(islands,list(keep))
    wet=patch(p,(49,17,60,20),(57,13,62,18),(55,14,60,18),
        (48,18,53,27),(48,25,56,30),(48,28,52,34),(53,32,60,36),
        (53,34,56,40),(55,38,61,42),(55,41,61,47),(56,45,62,52),
        (56,51,60,55),(51,55,61,60),(41,57,52,60),(21,58,40,60),
        (6,56,23,59),(3,51,13,55),(2,45,5,53),(1,42,4,46),
        (2,21,5,42),(2,14,6,25),(55,22,59,31),(57,26,60,28),(52,19,56,25),
        (49,7,60,11),(36,7,53,10),(32,4,48,8),(28,3,37,6),(54,11,54,14),
        (10,2,27,5),(6,4,13,12),(4,6,9,13),
        (59,11,63,19),(57,23,63,26),(58,32,63,38),(59,43,63,57))
    mark(wet,False,(59,14,60,15),(59,34,61,35),(57,45,59,46),
         (53,28,54,29),(3,28,3,30),(31,59,34,59),(39,57,41,57))
    wet&=~land
    grass=patch(p,(17,7,21,16),(21,12,23,14),(14,15,19,17),
        (26,6,33,8),(31,7,36,9),(34,12,37,13),(38,12,42,14),
        (12,17,16,18),(8,15,11,18),(20,18,23,20),(24,21,26,22),
        (7,27,10,30),(7,33,9,38),(9,40,11,45),(19,27,22,29),
        (19,36,22,39),(23,39,25,40),(28,40,31,43),
        (32,36,35,38),(35,43,37,44),(47,34,50,37),
        (44,42,48,44),(47,43,51,45),(26,52,33,55),(29,51,33,52),
        (33,53,35,55),(17,52,20,55),(20,54,22,57),(52,46,54,48))
    deep=patch(p,(17,9,19,14),(19,14,20,16),(31,6,34,8),
               (7,34,8,36),(8,41,10,44),(19,37,20,38),(30,52,33,54),
               (47,43,49,44),(19,54,21,56))
    extent=patch(p,(8,9,36,22),(15,6,24,20),(20,6,37,14),(12,16,25,31),
                 (6,22,14,44),(10,29,36,50),(18,38,40,53),(24,20,43,33),
                 (26,11,46,19),(30,31,43,48),(42,13,48,21),(39,42,51,55),
                 (26,44,47,55),(15,46,35,55),(48,44,53,56))
    rock=patch(p,(18,9,35,17),(25,11,42,24),(19,19,42,34),
         (17,26,26,35),(10,30,20,44),(17,36,31,49),(29,34,43,47),
         (31,45,51,51),(27,47,31,53),(44,43,53,50),(44,17,48,23),
         (7,21,14,36),(42,14,49,16),(36,6,44,10),(12,43,22,54))
    rock&=~patch(p,(13,32,17,36),(19,23,25,26),(26,21,32,25),
                  (34,26,38,30),(33,46,41,48),(16,45,21,48),(40,24,44,28))
    uplands(p,land,wet,grass,deep,rock|~extent)
    p.estuary=True
    p.data["street_disjoint"]=True
    sand=patch(p,(0,0,15,14),(0,14,7,27),(0,28,6,55),(5,47,16,58),
          (50,5,61,16),(37,9,58,11),(44,14,51,33),(31,18,46,25),
          (47,32,58,58),(41,53,52,58),(14,56,39,58),(41,38,49,41))
    p.land[sand&p.dry]="shell"
    streams(p,tidal=True,sea=~extent)
    breakers(p,~extent)
    stairs(p,38,40,34,35)
    stairs(p,32,34,16,17)
    stairs(p,45,47,25,26)
    stairs(p,23,26,44,46)
    stairs(p,10,13,7,9)
    # Move the guest off the eave and keep the return from indoors free.
    for key,pos in [("guest1",(30,34)),("side1",(26,34))]:
        old=tuple(p.data["unova_anchors"][key])
        p.guests.discard(old)
        if old not in p.ports:p.reserved.discard(old)
        p.data["unova_anchors"][key]=list(pos)
        p.guests.add(pos)
        p.reserved.add(pos)
    p.land[30:33,26:31]="lawn"
    shop(p,"harvest",28,33,width=5)
    rail(p,"fence",(25,38,28,38),(31,38,32,38),(35,31,38,31),(36,27,39,27))
    p.bed("rose",(26,33,30,34),(30,35,34,37),(39,29,42,30))
    p.bed("iris",(9,24,10,27),(8,29,10,31),(20,30,22,32),(28,41,33,42))
    p.bed("mix",(25,4,31,6),(38,10,40,15),(21,18,24,21),(38,53,41,55),(43,44,45,45))
    tidegrass(p,(13,33,18,36),(16,44,21,48),(30,18,33,20),(34,25,42,30),(39,46,48,50))
    notice(p,51,51,"山腰小屋　往北上石阶。沿南岸向西绕到沙滩，可找到"+("招式学习器１９。" if p.region=="b2" else "攀瀑的秘传学习器。"))
    notice(p,27,37,"西边的石坑通往沙滩。往南推落第二块石头可到山脚。")
    local(p,53,50,"渔夫","从南边登岸，往北走，过两片草丛就是上山的台阶。",63,"right")
    p.linking([(55,45),(54,54),(46,44),(40,42),(38,34),(28,34),(21,33),(24,42),(35,37)])
    p.linking([(55,45),(49,36),(46,31),(43,26),(34,20),(34,7),(26,7),(56,13)])
    p.linking([(26,7),(12,7),(19,17),(5,13),(6,32),(5,48),(13,58),
               (18,56),(22,52),(34,57),(42,54),(54,54)])
    p.sail((55,45),(57,44),(63,44),(61,50),(60,56),(58,57),(54,58))
    p.sail((58,13),(60,12),(63,12),(60,19),(60,23),(63,23),(52,25),(52,30))
    p.sail((49,36),(53,36),(63,37))
