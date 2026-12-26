"""Long shore itineraries. The beaches, headlands and the gap under each
timber span are defined by the same cells used for walking and swimming."""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .districts import district,retire,shop,local,rail,notice,fixture
from .east_unova import neighbors
from .foothills import uplands
from .promenades import stairs,parasol
from .ascent import cairn,shrub
from .highlands import boardwalk
from .native import coords
from .pastures import patch,contour
from .riverways import mark
from .trailers import streams
from .tiles import surface,speckle


def breakers(p,waterline):
    """A single row of visible wave-washed rock marks the limit of Surf.
    Beyond that the ocean continues all the way to the edge of the view."""
    hard=p.fixed&waterline
    seed=p.wet.copy()
    seed[0,:]|=hard[0,:];seed[-1,:]|=hard[-1,:]
    seed[:,0]|=hard[:,0];seed[:,-1]|=hard[:,-1]
    hard&=ndimage.binary_propagation(seed,mask=hard|seed)
    limit=ndimage.binary_dilation(p.wet|p.dry)&hard
    from collections import defaultdict
    groups=defaultdict(set)
    for w in p.warps:
        if not w["to"].get("surf_arrival") or w["to"]["map"]==p.data["id"]:continue
        x,y=w["at"]
        if not p.wet[y,x] or w["trigger"] not in ("up","right","down","left"):continue
        dx,dy={"up":(0,-1),"right":(1,0),"down":(0,1),"left":(-1,0)}[w["trigger"]]
        # Split the shoreline into continuous runs. A bend in the matrix
        # may place the next field in the middle of the backing canvas.
        groups[(dx,dy,x if dx else y)].add(y if dx else x)
        a,b=x+dx,y+dy
        if p.inside((a,b)):limit[b,a]=False
    currents=np.zeros_like(hard)
    for x,y,dx,dy in p.art.get("tidal_lanes",[]):
        limit[y,x]=False
        currents[y,x]=True
    def coast(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(coords(hard)):
            u,v=16*x,16*y
            pic.paste(surface("canal",speckle(x,y,7)%8),(u,v))
            if limit[y,x]:
                z=speckle(x,y,153)
                u+=z%3-1
                d.ellipse((u,v+7,u+15,v+15),fill="#c6f4ef")
                d.ellipse((u+1,v+7,u+14,v+14),fill="#4284b8")
                a=u+2+z%4;b=v+2+z%6
                d.polygon([(u+1,v+10),(a,b),(u+8,b-2),(u+13,b+1),(u+14,v+9),(u+10,v+13),(u+4,v+12)],
                          fill=("#71758a","#647082","#817c85")[z%3],outline="#384961")
                d.line((a-1,b+5,a,b,u+8,b-1,u+11,b+1),fill="#b5bbae",width=2)
                d.line((u+6,v+9,u+10,v+10,u+12,v+7),fill="#55506a",width=2)
            elif speckle(x,y,73)%19==0:
                d.line((u+3,v+9,u+6,v+8,u+11,v+9),fill="#89cfed")
        if getattr(p,"estuary",False):
            shoals(pic,(hard|p.wet)&~limit,currents,limit)
            d=ImageDraw.Draw(pic)
        for (dx,dy,axis),positions in groups.items():
            # The continuous sea has no turn arrows at a chart border.
            # Moor buoys on one side only. Keep real currents distinct.
            if p.art.get("neighbours") and (dx<0 or dy<0):continue
            for t in sorted(positions):
                a,b=(axis,t) if dx else (t,axis)
                u,v=a*16+8,b*16+8
                if not p.art.get("neighbours"):
                    d.line((u-5*dy,v-5*dx,u+5*dy,v+5*dx),fill="#80cddc")
                if t-1 not in positions or t+1 not in positions:
                    side=-4 if t-1 not in positions else 4
                    u+=side*abs(dy);v+=side*abs(dx)
                    d.ellipse((u-4,v+1,u+4,v+5),fill="#356a92",outline="#e0f6ee")
                    d.rectangle((u-2,v-6,u+2,v+3),fill="#de603b",outline="#653f4e")
                    d.line((u-1,v-1,u+1,v-1),fill="#fffbbe",width=2)
                    d.line((u-1,v-4,u+1,v-4),fill="#ffc36b")
                elif not p.art.get("neighbours") and (t%4==0 or t-2 not in positions and t+2 not in positions):
                    for z in (-3,1):
                        d.line([(u+dx*(z+i)-dy*j,v+dy*(z+i)+dx*j)
                                for i,j in [(0,-4),(3,0),(0,4)]],fill="#fbffdd",width=2)
    p.depth.append(coast)


def tidegrass(p,*bars):
    def edge(pic):
        d=ImageDraw.Draw(pic)
        for l,t,r,b in bars:
            for y in range(t,b+1):
                for x in range(l,r+1):
                    if not p.fixed[y,x] or (x,y) in p.fences:continue
                    z=speckle(x,y,p.salt)
                    if z%5 in (1,4):shrub(d,x,y)
                    if z%18==0:cairn(d,16*x+8,16*y+14)
    p.depth.append(edge)


def coast_road(p):
    """The north side folds back south twice. Retain the boulder shortcut
    above the one-way drop and an alternate route through the grass."""
    sequel=p.region=="b2"
    p.lane(3,(32,17),(42,17),(42,20))
    p.lane(2,(42,17),(45,17),(45,14),(52,14),(52,10),(54,10),
           (54,5),(52,5),(52,3),(50,3),(50,1),(47,1),(47,0))
    p.square("trail",(46,0,49,1),(46,14,48,15))
    p.lane(2,(54,11),(57,11),(57,20),(60,20),(60,17))
    p.lane(2,(58,19),(58,23))
    if sequel:
        p.lane(2,(42,20),(42,30),(43,30),(43,34),(42,34),(42,41),(47,41))
        p.lane(2,(42,20),(48,20),(48,26),(50,26),(50,28),
               (52,28),(52,39),(50,39),(50,41),(47,41))
        p.lane(2,(37,45),(37,42),(41,42),(41,41),(49,41),(49,44),(54,44),(54,52))
        p.lane(2,(24,54),(24,44),(33,44),(33,45),(37,45))
    else:
        p.lane(2,(43,20),(43,26),(46,26),(46,32),(45,32),(45,36),
               (44,36),(44,39),(42,39),(42,41),(40,41),(40,45),(45,45),
               (45,50),(53,50),(53,52))
        p.lane(2,(40,26),(40,30),(42,30),(42,32))
        p.lane(2,(42,34),(44,34))
        p.lane(2,(40,43),(24,43),(24,54))
    if sequel:p.lane(2,(44,41),(44,45))
    p.lane(2,(45,45),(44,45),(44,50),(54,50))
    p.lane(2,(4,47),(4,50),(9,50),(9,54),(24,54))
    p.lane(2,(16,54),(16,56))
    p.lane(2,(24,54),(28,54),(28,55))
    p.lane(2,(43,50),(43,59),(46,59),(46,69),(47,69),(47,72),(51,72))
    p.lane(3,(54,49),(54,59),(56,59),(56,72),(58,72),(58,79))
    p.lane(2,(37,74),(37,77),(45,77),(45,78),(53,78),(53,79),(58,79))
    p.lane(2,(37,77),(41,77),(41,68),(34,68),(34,63))
    p.lane(2,(58,79),(58,88),(54,88),(54,103),(82,103),(82,106),
           (86,106),(86,117),(110,117),(110,120),(112,120),(112,127))
    p.lane(2,(54,103),(54,108),(42,108),(42,100),(46,100),(46,94),
           (48,94),(48,85),(53,85))
    p.lane(2,(54,104),(59,104),(59,115),(63,115),(63,117))
    p.lane(2,(86,97),(86,98))
    p.lane(2,(55,98),(86,98),(86,102),(104,102),(104,107),
           (108,107),(108,111),(111,111))
    p.lane(2,(109,114),(109,117))
    p.square("trail",(108,112,112,112),(108,114,112,114))
    p.lane(2,(110,111),(114,111),(114,106),(116,106))
    p.lane(2,(87,102),(87,106),(86,106))
    if sequel:
        p.lane(2,(112,120),(119,120),(119,119),(127,119))
        p.lane(2,(124,119),(124,114),(127,114))
        p.lane(2,(124,119),(124,124),(127,124))


@district("bw b2","13")
def cape(p):
    sequel=p.region=="b2"
    retire(p,"24866")
    land=p.dry.copy()
    wet=p.wet.copy()
    mark(land,True,(46,0,49,2),(48,1,51,3),(50,3,53,5),(52,5,55,6),
         (53,6,55,11),(52,10,58,11),(52,11,53,15),(57,11,58,19),
         (58,17,61,21),(44,14,48,15),(41,39,45,42),
         (37,42,41,43),(23,43,34,45),(33,44,38,46),
         (3,47,7,48),(24,51,25,55),(24,54,29,55),
         (35,62,35,70),(33,68,42,69),(41,68,42,77),
         (42,58,48,62),(46,62,48,64),(46,70,49,73),(49,72,52,73),
         (40,77,55,79),(53,77,61,81),(58,78,60,88),
         (53,88,59,89),(54,88,56,104),(46,94,47,101),
         (42,100,47,102),(42,102,43,108),(48,84,49,90),(48,85,53,86),(49,89,49,90),(49,15,49,15),
         (46,94,49,95),(54,108,59,109),(59,104,60,115),(59,114,63,116),
         (62,115,64,117),(54,102,83,104),(81,103,83,107),
         (82,105,87,107),(85,106,87,117),(86,116,111,118),
         (110,117,112,121),(111,120,114,126),
         (85,98,87,102),(86,101,104,103),(86,102,88,106),
         (104,103,105,108),(104,107,109,108),(108,108,109,111),
         (114,105,115,111),(108,114,112,116))
    # Retain the switchback and do not let the road broaden around a cut tree.
    mark(land,False,(59,110,60,113))
    mark(land,True,(59,110,59,113))
    if sequel:
        mark(land,True,(42,40,50,42),(49,41,50,44),(49,44,55,45),(54,44,55,51),
             (43,29,44,33),(46,20,48,21),(48,26,50,27),(50,28,53,29),
             (50,37,53,41),(51,31,52,35),(114,119,123,121),(117,116,120,122))
        mark(land,False,(118,111,124,112),(118,113,121,114),(118,115,119,115),
             (118,123,120,127),(121,126,124,127),(118,122,118,122))
    else:
        mark(land,True,(45,34,46,38),(44,38,45,40),(43,39,44,40),
             (40,41,41,45),(44,45,46,49),(44,50,54,51))
    # Three bridges. Channels below them must share an unbroken water surface.
    for l,r,t,b in [(43,45,52,57),(46,48,64,70),(55,58,62,70)]:
        mark(land,True,(l,t-1,r,b+1))
        mark(wet,True,(l-1,t,l-1,b),(r+1,t,r+1,b))
        mark(wet,False,(l,t-1,r,b+1))
    mark(wet,False,(41,68,42,76),(34,68,42,69),(24,54,29,55),
         (58,78,60,88),(53,88,59,89),(55,97,87,98),(85,99,87,102))
    mark(wet,True,(31,57,38,60),(29,57,34,60),(36,57,40,60),
         (37,56,39,61),(36,61,38,64),(41,64,45,67),(43,67,45,71),
         (43,71,45,74),(50,67,54,69),(52,65,54,69))
    if sequel:mark(wet,False,(114,119,127,127))
    mark(land,True,(34,74,40,76),(35,71,39,74),(36,70,38,71),(87,102,89,105),
         (105,118,106,121),(106,118,110,120),(106,118,108,120))
    mark(land,False,(113,123,115,125),(115,122,117,123),(105,121,106,122))
    grass=patch(p,(38,14,39,15),(40,22,44,25),(41,23,45,25),(42,24,43,26),
         (43,22,44,24),(50,3,51,5),(22,46,27,50),(24,48,30,51),
         (40,58,43,61),(41,59,46,62),(45,60,48,61),
         (69,81,75,86),(71,79,78,87),(75,80,81,85),(77,82,80,86),
         (40,98,43,106),(42,100,45,103),(43,95,46,99),
         (88,109,93,114),(92,110,104,113),(97,112,99,114),
         (65,100,71,101),(71,101,74,102),(73,105,77,106),(88,110,90,112))
    if sequel:mark(grass,True,(48,20,49,27),(50,26,51,27),(49,28,53,36),(50,37,53,40),
         (27,47,30,50),(40,28,41,31),(45,30,46,32),(120,114,121,116),(120,122,122,124))
    else:mark(grass,True,(44,26,47,27),(46,28,47,35),(45,30,46,33))
    deep=patch(p,(70,83,74,87),(71,82,77,85),(73,84,78,86),
               (40,101,41,106),(43,97,44,99),(26,48,29,50),(98,110,102,112))
    for x,y in p.reserved:
        if wet[y,x] or land[y,x]:continue
        if 64<=x<=110 and 64<=y<=97:wet[y,x]=True
        else:land[y,x]=True
    sea=patch(p,(64,0,127,76),(62,17,127,66),(65,65,127,96),
         (94,90,127,99),(100,98,127,100),(117,100,127,109),
         (75,65,97,87),(13,53,40,60),(32,56,55,75))
    sea&=~patch(p,(30,61,35,75),(36,68,43,75),(46,70,52,75),(19,53,33,55))
    rock=patch(p,(40,7,52,14),(46,21,58,46),(51,16,56,44),
         (58,23,63,43),(11,43,22,53),(23,47,37,56),(15,41,21,49),
         (0,57,35,61),(27,61,53,76),(38,78,51,106),(42,94,54,109),
         (59,96,107,106),(60,107,65,120),(72,114,115,127),
         (105,100,127,127),(90,104,105,110),(119,110,124,114))
    uplands(p,land,wet,grass,deep,rock|sea)
    sand=patch(p,(0,42,22,57),(29,49,41,58),(51,41,63,56),
               (56,14,64,45),(33,61,42,78),(38,77,65,89),(51,84,58,99),
               (34,71,43,77),(57,55,64,73),(49,71,52,74),(46,71,48,71),
               (46,84,52,90),(68,71,95,89),(55,96,117,102),
               (89,101,127,108),(108,104,127,127),(106,115,107,119))
    p.land[p.dry&sand]="shell"
    p.land[69:76,35:40]="shell"
    coast_road(p)
    boardwalk(p,[(43,45,52,57,True),(46,48,64,70,True),(55,58,62,70,True)],deck=(42,50,18,23))
    breakers(p,sea)
    shop(p,"surf",4,47)
    shop(p,"island_lodge",37,74)
    p.doormat(112,126,"slate")
    south_posts(p,112,127)
    stairs(p,53,55,7,9)
    stairs(p,52,53,12,13)
    stairs(p,85,87,109,113)
    stairs(p,59,60,106,108)
    tidegrass(p,(46,9,52,13),(16,48,22,51),(36,72,42,73),
              (88,106,102,109),(50,94,52,98),(109,119,110,124))
    parasol(p,46,80,"blue")
    parasol(p,92,101,"rust")
    p.bed("iris",(3,48,9,49))
    p.bed("rose",(35,74,40,76))
    p.bed("mix",(35,14,38,20))
    p.bed("iris",(71,100,77,103))
    p.bed("mix",(88,114,95,115))
    rail(p,"fence",(62,107,69,107),(77,107,80,107))
    notice(p,60,101,"东行下坡去涟漪镇。北边沙洲可以下水，西边的石阶通往林间小径。")
    notice(p,40,18,"北坡通往巨人洞窟。过了木桥往南是海滨，西岔路去笼目镇。")
    neighbors(p,{(43,77):("护滩员","顺着木桥游过两座小岛，就能到西边的浅滩。"),
                 (44,79):("护滩员","往西走几步是海边小屋。再往北的那座小岛要从木桥上绕过去。"),
                 (43,52):("观鸟人","桥洞下的水鸟从礁石后钻进来，我一动它们就跑了。"),
                 (59,85):("游客","沙滩上留下的两串脚印，走到海边就不见了。"),
                 (52,46):("渔夫","礁石那边潮水急。我在桥西边下钓，也能钓上大鱼。")})
    if sequel:
        parasol(p,122,116,"rose")
        local(p,120,118,"巡滩员","往东是涟漪湾。从浅滩向南沿岸走，也能回到涟漪镇。",30,"right")
        p.linking([(112,126),(119,120),(127,119),(127,114),(127,124)])
    p.linking([(32,17),(42,20),(41,42),(24,54),(4,48),(54,51),(44,52),(51,72)])
    p.linking([(54,51),(56,66),(37,75),(58,80),(55,98),(86,103),(110,111),(86,117),(112,126)])
    p.linking([(34,63),(41,69),(37,77)])
    p.sail((16,56),(18,57),(34,58),(37,62),(43,66),(52,66),(61,67),(63,75),(68,83),(67,90),(86,94),(87,97))


def bay_approach(p):
    # 13's seventeen east edge tiles used to return to a single isolated
    # column edged by six unwalkable tiles. Cut two broad stairs past the
    # bluff without cutting through the dive channel or the southern jetty.
    from .districts import reopen
    reopen(p,(1,15,2,31),(3,17,4,21),(5,18,5,25),(3,21,5,26),
           (3,28,5,31),(4,31,5,35))
    p.keep[15:32,0:6]=False
    p.keep[21:32,6:8]=False
    p.keep[32:35,4:8]=False
    p.keep[35:48,3:8]=False
    p.keep[48:50,:8]=False
    p.paving((0,15,5,31),(6,21,7,31),(4,32,7,34),(3,35,7,47),(0,48,7,49))
    p.land[15:50,0:8]="shell"
    p.land[p.fixed]="bluff"
    p.path="trail"
    p.keep[21:23,8:11]=False
    p.paving((8,21,10,22))
    p.land[21:23,8:11]="shell"
    def finish(pic):
        d=ImageDraw.Draw(pic)
        for x,y in ((8,22),(9,22),(10,22),(10,21)):
            for dx,dy in ((1,0),(0,1)):
                if not p.wet[y+dy,x+dx] and p.dry[y+dy,x+dx]:continue
                for t,c in enumerate(("#edfce6","#fff7d6","#fdedbe")):
                    u=x*16+15;v=y*16+15
                    a=t*dx;b=t*dy
                    d.line((u-15*dy-a,v-15*dx-b,u-a,v-b),fill=c)
    p.depth.append(finish)
    p.lane(2,(0,18),(3,18),(3,23),(6,23),(6,31),(5,31),(5,48),(0,48))
    p.lane(2,(0,23),(3,23))
    p.lane(2,(0,28),(4,28),(4,33),(6,33))
    p.lane(2,(1,18),(1,28))
    stairs(p,3,4,19,20)
    stairs(p,4,5,31,33)
    local(p,3,36,"打捞员","沿岸往北，上石阶就到13号道路。湾里四个深蓝的旋涡，下面是同一片遗迹。",63)
    notice(p,2,30,"西　13号道路　　南　涟漪镇")
    p.linking([(0,48),(6,41),(6,24),(0,18),(0,23),(0,28)])


def south_posts(p,x,y,tint=0):
    """An outward gate framed by two hip-roofed sentry boxes. Do not draw a
    lintel over the point where the player is still walking up to the exit."""
    from .districts import support
    from .plan import cells
    assert (x,y) in p.ports
    for l in (x-3,x+1):support(p,cells(l,y-1,l+1,y))
    def portal(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=(y+1)*16
        ink="#45394a"
        deep,body,bright=[("#325475","#508a9d","#85ced3"),("#7b473c","#ae6945","#f0b56b"),
                           ("#376048","#629544","#a4d176")][tint]
        for side in [-1,1]:
            a=u+side*34
            d.rectangle((a-20,v-41,a+20,v-1),fill="#c58b65",outline=ink,width=2)
            for j in range(4):
                h=v-31+j*8
                d.line((a-18,h,a+18,h),fill="#efc991")
                d.line((a-18,h+5,a+18,h+5),fill="#92604d",width=2)
            d.rectangle((a-8,v-29,a+8,v-10),fill=deep,outline=ink,width=2)
            d.rectangle((a-5,v-27,a+5,v-14),fill=bright)
            d.line((a-5,v-25,a+2,v-25),fill="#f6f9cf",width=2)
            d.line((a,v-27,a,v-13),fill=ink)
            d.line((a-6,v-20,a+6,v-20),fill=ink)
            d.rectangle((a-10,v-13,a+10,v-10),fill="#f6df98",outline=ink)
            d.polygon([(a-23,v-34),(a-13,v-59),(a+12,v-59),(a+23,v-34)],fill=deep,outline=ink,width=2)
            for j in range(5):
                h=v-56+j*5
                w=11+2*j
                d.line((a-w,h,a+w,h),fill=body,width=3)
                d.line((a-w,h,a+w,h),fill=bright)
                for i in range(a-w+4,a+w-1,6):d.line((i,h+1,i,h+2),fill=deep)
            d.rectangle((a-15,v-62,a+15,v-58),fill=bright,outline=ink)
            d.rectangle((a-23,v-36,a+23,v-32),fill=deep,outline=ink)
            d.rectangle((a-20,v-6,a+20,v-1),fill=deep,outline=ink)
            d.line((a-17,v-4,a+17,v-4),fill=bright)
            a=u+side*10
            d.rectangle((a-3,v-31,a+3,v-3),fill="#bd7952",outline=ink)
            d.rectangle((a-4,v-35,a+4,v-25),fill="#fcd574",outline=ink)
            d.rectangle((a-2,v-33,a+2,v-28),fill="#fff5ae")
        for a in [v-10,v-6]:
            d.line((u-4,a,u,a+3,u+4,a),fill=ink,width=3)
            d.line((u-4,a-1,u,a+2,u+4,a-1),fill="#fff5ae",width=2)
    p.depth.append(portal)


def shoals(pic,water,lanes,reefs):
    """Half-resolution contour bands. The crest foam and rock sprites are
    preserved. Only the underlying water is tinted, never a dry sandbank."""
    repeat=lambda a,n:np.repeat(np.repeat(a,n,axis=0),n,axis=1)
    scale=8
    area=repeat(water,scale)
    dist=ndimage.distance_transform_edt(area)
    y,x=np.mgrid[:area.shape[0],:area.shape[1]]
    swell=(np.sin(x*.12+y*.07)+np.cos(y*.29-x*.04)+np.cos(y*.4+x*.48)*.5)
    depth=dist+np.minimum(dist/6,2.5)*swell
    band=np.digitize(depth,[2,4,9,15,20,29,43])
    band[repeat(lanes,scale)]=3
    colors=np.array([(127,214,215),(104,192,212),(85,169,211),(77,151,202),
                     (74,139,194),(67,127,186),(60,116,179),(57,107,174)],np.uint8)
    a=np.array(pic)
    band[repeat(reefs,scale)]=1
    clear=(a[:,:,0]==82)&(a[:,:,1]==125)&(a[:,:,2]==168)&repeat(water|reefs,16)
    a[clear,:3]=colors[repeat(band,2)[clear]]
    pic.paste(Image.fromarray(a))
