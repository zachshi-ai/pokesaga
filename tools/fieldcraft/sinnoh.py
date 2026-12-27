"""Sinnoh's native movement cells. Door coordinates refer to the original map records."""
from .native import street
from .tiles import speckle
from .plan import cells
from . import porches,marina,midway,oreyard,metropolis,hillsides,pastoral,solar,breakwater,pageant,shipyard


def home_threshold(p,name,x,y):
    # These two interiors put a visiting adult across the sill in their
    # original records. Their greeting places now flank the family.
    door,=[w for w in p.warps if w["to"]["map"]=="sinnoh_"+name]
    assert door["trigger"]=="door" and door["to"]["at"] in ([x-1,y],[x,y])
    door["to"]["at"]=[x,y]


@street("sinnoh","twinleaf",yards=True,survey=porches.guide)
def twinleaf(p):
    home_threshold(p,"twinleaf_town_player_house_1f",6,10)
    porches.village(p)
    # The pond and the gap between the four yards are the focal points here.
    p.land[p.wet]="pool"
    p.reveal_water=True
    p.lane(3,(16,0),(16,24))
    p.lane(2,(9,14),(22,14))
    p.lane(2,(10,24),(21,24))
    p.lane(2,(18,1),(16,1))
    p.lane(2,(17,4),(19,4),(19,0))
    p.square("trail",(18,2,19,4))
    p.square("trail",(17,4,19,5))
    p.lane(2,(15,24),(15,26))
    p.plaza("trail",(14,12,18,16))
    porches.pond(p)
    p.doors((9,11),(20,11),(10,21),(20,21))
    p.hedge("fence",(6,3,11,3),(20,3,25,3),(11,0,11,2),(20,1,20,2))
    p.ornament("planter_compact",13,10)
    p.ornament("planter_compact",18,20)
    p.bed("mix",(7,1,10,2),(21,1,24,2),(7,5,10,5),(22,5,24,5),
          (8,16,12,16),(20,16,23,16),(6,22,8,24),(22,24,24,25))
    p.bed("rose",(6,10,7,12),(23,9,24,11),(9,26,12,26),(19,26,23,26))
    p.boundary()
    p.linking([(20,22),(10,22),(16,15),(9,12),(20,12),(16,1),(17,4),(19,1)])


@street("sinnoh","sandgem",yards=True)
def sandgem(p):
    porches.village(p)
    p.shape("sand",(21,18),(30,18),(31,31),(17,31),(17,27),(20,24))
    p.lane(3,(0,13),(27,13))
    p.lane(3,(26,0),(26,3),(23,7),(23,13))
    p.lane(3,(12,13),(12,24),(7,24))
    p.lane(2,(12,24),(17,24),(21,23))
    p.lane(3,(23,13),(23,17),(22,22),(22,31))
    p.square("trail",(22,12,24,14))
    p.box("lawn",(22,15,26,17))
    p.plaza("trail",(20,21,27,27))
    p.square("promenade",(6,11,10,12),(16,11,18,12),(26,11,28,12))
    for x in (8,17,27):p.doormat(x,11,"slate")
    p.doors((16,22),(7,22))
    p.hedge("white",(0,10,4,10),(11,9,14,9))
    porches.seafront(p)
    p.bed("mix",(11,10,14,11),(19,11,21,11),(2,15,5,15),(14,16,18,16),(7,16,10,17))
    p.bed("iris",(7,25,8,25),(14,23,15,23),(20,4,22,5),(25,6,25,9),(27,15,29,16))
    p.boundary()
    p.linking([(8,11),(17,11),(27,11),(26,1),(1,13),(7,23),(16,23),(22,30)])



@street("sinnoh","floaroma",yards=True)
def floaroma(p):
    pastoral.perfume(p)


@street("sinnoh","celestic",yards=True)
def celestic(p):
    hillsides.sanctuary(p)


@street("sinnoh","pastoria",yards=True)
def pastoria(p):
    p.lane(3,(0,47),(20,47),(20,38),(30,38),(30,31),(28,27),(27,20),(33,14),(34,10))
    p.lane(3,(33,12),(63,12))
    p.lane(2,(35,12),(39,17),(41,21),(49,21),(52,17),(52,12))
    p.lane(2,(41,21),(29,21))
    p.lane(2,(27,18),(20,18),(20,30),(25,30),(29,26))
    p.lane(3,(11,29),(21,29))
    p.lane(2,(20,26),(28,26))
    p.lane(2,(25,38),(25,36))
    p.lane(3,(29,38),(35,38),(35,43),(26,46),(20,47))
    p.lane(2,(30,39),(30,42),(24,42))
    p.lane(2,(9,47),(9,52))
    p.square("teak",(32,36,37,39),(35,39,37,44))
    p.square("promenade",(31,10,38,14))
    p.doors((13,27),(25,35),(25,44),(24,24),(35,35),(48,19),(13,44),(34,9),(24,15))
    p.lane(2,(24,16),(24,18))
    p.lane(2,(25,45),(25,47))
    p.lane(2,(13,45),(13,47))
    p.bed("mix",(7,45,11,46),(15,46,17,47),(24,39,28,41),(29,43,32,44),
          (21,23,23,24),(18,19,19,22),(34,16,37,17),(38,14,41,15),
          (53,10,56,11),(52,21,54,23),(22,30,24,31))
    p.bed("iris",(18,49,21,53),(6,49,8,50),(27,45,29,47),(17,23,18,26),(42,19,46,20),(24,27,26,28))
    p.boundary()
    marina.pastoria(p)
    marina.shoals(p)
    p.linking([(1,47),(13,45),(25,45),(25,36),(35,36),(13,28),(24,25),(24,16),(34,10),(48,20),(62,12)])


@street("sinnoh","solaceon",yards=True)
def solaceon(p):
    pastoral.paddock(p)


@street("sinnoh","canalave",base="pavers",path="quay")
def canalave(p):
    home_threshold(p,"canalave_city_sailor_eldritch_house",4,8)
    from .neighbours import reading
    # The lock plate is on the inn door, not on the roof one square behind.
    reading(p,"CanalaveCity_Door",(26,9))
    # The bridge mouth on each bank is the node. The west quay passes the
    # library, the gym and the pier. The east promenade serves the shops.
    p.existing((11,18,18,23),(12,45,14,47),(20,11,21,14),
               (8,10,10,14),(9,15,10,18),(9,35,10,38),(4,16,4,18))
    p.lane(3,(5,15),(5,21),(2,21),(2,45))
    p.lane(3,(2,21),(27,21))
    p.lane(3,(2,31),(7,31))
    p.lane(2,(7,28),(7,31))
    p.lane(2,(2,39),(7,39),(7,37))
    p.lane(2,(2,45),(2,46),(13,46))
    p.lane(2,(7,45),(7,46))
    p.lane(3,(27,19),(27,50),(31,50))
    p.lane(2,(23,50),(27,50),(27,52),(24,52))
    p.lane(2,(24,51),(24,53))
    p.lane(2,(27,46),(22,46),(22,45))
    p.lane(2,(21,38),(27,38))
    p.lane(2,(21,30),(27,30))
    p.lane(2,(26,10),(26,13),(23,13),(23,21))
    p.doors((7,27),(26,18),(21,36),(5,14),(22,44),(26,9),(7,44),(21,28),(6,36),mat="slate")
    p.square("quay",(4,15,6,18),(6,28,8,29),(21,37,23,39),(25,19,28,21))
    p.mats.clear()
    p.substrate=harbour_flags
    shipyard.harbour(p)
    p.boundary()
    p.linking([(5,16),(5,15),(7,28),(6,37),(7,45),(12,47),(14,21),(26,19),(26,10),
               (21,29),(21,37),(22,45),(24,52),(31,50)])



def harbour_flags(p,pic):
    """Fit the two footpaths to the stonework of the existing quay, not to
    the full squares, some of which include the edge of the sea wall."""
    from PIL import Image, ImageDraw
    import numpy as np
    from scipy import ndimage
    from .tiles import sprite
    rgba=np.asarray(sprite(p.art["scene"][0]))
    w,h=pic.size
    assert (h,w)==rgba.shape[:2]
    x,y=np.meshgrid(np.arange(w),np.arange(h))
    ground=np.zeros_like(x,dtype=bool)
    palette=[(170,188,181),(161,179,172),(181,187,173),(205,208,191),
             (149,163,154),(212,212,192),(177,182,166),(195,195,175),
             (215,213,190),(163,172,158)]
    for rgb in palette+[(i,i+4,i-12) for i in range(194,204,2)]:
        ground|=np.all(rgba[:,:,:3]==rgb,axis=-1)
    # The fountain has a round plinth. The drawbridge deck, moorings, light
    # standards and planter outlines are separate colours and keep their art.
    ground|=(x>=470)&(y>=768)&(y<864)&p.dry[y//16,x//16]
    ground&=((x-32)/22)**2+((y-274)/16)**2>1
    walking=(p.road[y//16,x//16]!="")&~p.keep[y//16,x//16]
    # Follow each visible door to its bottom edge. DS collision covers the
    # doors themselves, while the landing starts immediately in front.
    doors=[(x,p.jamb(x,y+1)) for w in p.warps if w.get("trigger")=="door" for x,y in [w["at"]]]
    for cx,top in doors:
        u=cx*16+8
        walking[top:top+19,u-10:u+11]=True
    surface=np.zeros_like(rgba)
    canvas=surface[:,:,:3]
    row=y//10
    offset=(x+9*(row%2))%19
    block=(x+9*(row%2))//19
    tone=(block*17+row*23+(row//3)*5)%5-2
    canvas[:]=(198,202,186)+tone[:,:,None]*2
    canvas[(y%10==0)|(offset==0)]=(181,187,173)
    canvas[(y%10==1)&(offset>1)&(offset<16)]=(205,208,191)
    spine=ndimage.gaussian_filter(walking.astype(np.float32),5)>.51
    # A muted blue-green apron and slim brass separator. The approach narrows
    # gently around each corner instead of leaving single square dents.
    canvas[spine]=(164,181,178)
    course=y//6
    joint=(x+5*(course%2))%11
    canvas[spine&(((y%6)==5)|(joint==0))]=(151,170,169)
    canvas[spine&((y%6)==0)&(joint>0)]=(177,191,185)
    border=ndimage.binary_dilation(spine)&~spine
    canvas[border]=(123,146,145)
    canvas[ndimage.binary_dilation(border)&~spine&~border]=(225,214,184)
    # Compass rose in the otherwise blank southern berth. Flush mosaic,
    # clear of both bollards and the hidden item by the dock.
    u,v=83,819
    radius=np.hypot(x-u,y-v)
    canvas[(radius<=28)&(radius>26)]=(143,160,154)
    canvas[(radius<=26)&(radius>24)]=(227,215,183)
    canvas[(radius<=23)&(radius>22)]=(156,170,164)
    surface[ground,3]=255
    out=Image.fromarray(surface)
    brush=ImageDraw.Draw(out)
    for dx,dy in [(1,0),(0,1),(-1,0),(0,-1)]:
        def at(a,b):return u+a*dx-b*dy,v+a*dy+b*dx
        brush.polygon([at(0,0),at(17,17),at(5,9)],fill="#a69a80")
        brush.polygon([at(0,0),at(17,17),at(9,5)],fill="#ded0a6")
        brush.polygon([at(0,0),at(28,0),at(6,6)],fill="#759592")
        brush.polygon([at(0,0),at(28,0),at(6,-6)],fill="#e9e2c1")
    brush.ellipse((u-4,v-4,u+4,v+4),fill="#d9bd83",outline="#738687")
    for cx,top in doors:
        u=cx*16+8
        for i,c in enumerate(("#706454","#c5b399","#ece1b9","#a2856d","#776a64")):
            brush.line((u-10,top+i,u+9,top+i),fill=c)
    return out



@street("sinnoh","snowpoint",base="snow",path="snowpath",yards=True,snow=True)
def snowpoint(p):
    # Two natural two-cell bottlenecks through the northern firs, and a
    # ring road around the gym. Access to the temple is still by its guard.
    p.lane(2,(14,5),(14,23))
    p.square("frost",(13,7,16,8))
    p.square("snowpath",(14,15,15,16))
    p.lane(2,(1,18),(7,18),(10,22),(19,22),(23,18),(27,18))
    p.lane(2,(9,22),(9,30),(11,33),(18,33),(20,30),(20,22))
    p.lane(2,(4,28),(8,28))
    p.lane(2,(21,28),(26,28))
    p.lane(2,(1,42),(5,42),(6,40),(10,34),(11,33),(18,33),(23,38),(23,42),(27,42))
    p.lane(2,(14,33),(14,48))
    p.square("snowpath",(24,40,24,42),(6,40,7,42))
    p.lane(2,(0,46),(2,46),(2,49),(14,49))
    p.lane(2,(0,47),(2,47))
    p.lane(2,(4,49),(4,54))
    p.lane(2,(11,49),(11,53),(19,53))
    p.square("quay",(1,53,20,54))
    p.square("snowpath",(11,50,12,52))
    from .details import stairs
    stairs(p,14,7,15,7)
    p.lane(2,(14,31),(14,33))
    p.square("snowpath",(12,32,17,33))
    p.doors((1,16),(27,16),(1,40),(27,41),(15,30),mat="snow")
    p.square("frost",(14,31,16,31))
    p.boundary()
    p.linking([(1,41),(15,31),(27,42),(14,47),(4,54),(1,47),(1,17),(27,17),(14,6)])
    p.substrate=powder
    marina.embankment(p,[(3,56,9,58)],ice=True)
    from .frozen_port import winter
    winter(p)


def powder(p,pic):
    from .tiles import sprite,surface
    from PIL import Image
    import numpy as np
    src=np.asarray(sprite(p.art["scene"][0]))
    rgba=np.array(pic)
    snowy=np.tile(np.array(surface("snow")),(p.h,p.w,1))
    ground=np.zeros(rgba.shape[:2],dtype=bool)
    for c in ((115,205,164),(164,195,201),(67,169,130),(115,197,164),(164,213,197)):
        ground|=(src[:,:,:3]==c).all(2)
    # Snow around tree roots also covers the baked green lawn beneath them.
    # Do not tint the quayside vehicles, ship or drifting ice.
    ground&=rgba[:,:,3]==0
    rgba[ground,:3]=snowy[ground]
    rgba[ground,3]=255
    return Image.fromarray(rgba)



@street("sinnoh","jubilife",base="pavers",path="pavers",yards=True)
def jubilife(p):
    metropolis.festival(p)


@street("sinnoh","oreburgh",base="marl",path="trail",yards=True)
def oreburgh(p):
    oreyard.machines(p)
    oreyard.stoneworks(p)
    # The city loop touches each front door. The freight yard is reached
    # via the fork south of the clinic; the outer lane bypasses the pit.
    p.square("trail",(2,12,35,14),(11,14,13,24),(20,15,22,23),
             (31,15,33,23),(11,22,48,24),(41,0,43,24),(41,0,46,3),
             (42,13,53,15),(37,17,43,18),(52,15,53,29),(52,29,57,29),
             (44,22,47,31),(45,32,47,57),(44,57,48,59))
    p.square("promenade",(10,12,35,12),(14,10,16,11),(21,10,23,11),(28,10,30,11),
             (44,13,53,15),(47,11,51,12),(23,21,29,21),(25,20,27,20),(46,20,48,21),
             (16,20,18,21),(36,16,38,17),(54,29,58,29),(50,37,53,37))
    p.square("promenade",(14,21,31,21),(31,12,33,21),(36,17,40,18),(52,15,53,29))
    p.square("dirt",(51,38,52,49),(48,47,58,49),(59,47,59,53),(55,52,58,53),
             (54,54,56,59),(45,44,53,45),(40,52,47,53),(37,53,39,54),
             (37,39,38,48),(36,46,37,52),(35,37,38,39),(44,29,47,31),(36,44,38,46))
    p.square("trail",(44,29,47,31),(45,32,47,57))
    for x,y in ((26,20),(47,20),(29,10),(15,10),(17,20),(37,16),(56,28),(22,10),(51,36)):
        p.doormat(x,y+1,"slate")
    p.boundary()
    p.linking([(2,13),(15,11),(22,11),(29,11),(17,21),(26,21),(37,17),
               (43,1),(49,12),(56,29),(47,21),(46,58),(51,37),(56,54),(38,39)])


@street("sinnoh","eterna",base="pavers",path="pavers")
def eterna(p):
    from .backcountry import extend
    extend(p)
    from .boulevard import finish,street,drain,zebra
    # The statue is approached from the north side of the bicycle shop.
    # The wall at x30 remains a real barrier between the east & west roads.
    p.lane(3,(0,21),(27,21))
    p.lane(3,(16,21),(16,57))
    p.lane(3,(11,21),(11,12),(35,12))
    p.lane(2,(17,8),(17,12))
    p.lane(2,(28,10),(28,12))
    p.lane(2,(17,19),(17,21))
    p.lane(2,(16,30),(28,30))
    p.lane(3,(10,39),(28,39))
    p.lane(2,(10,51),(24,51))
    p.lane(2,(35,12),(35,9),(41,9),(44,12),(44,16),(38,16),(35,14),(35,12))
    p.lane(3,(40,16),(40,19),(46,20),(63,20))
    p.lane(2,(46,20),(46,27),(39,27))
    p.doors((17,18),(21,36),(22,27),(17,7),(27,36),(10,50),(39,25),(28,9),(24,50),(22,18),mat="slate")
    p.boundary()
    paving="958b67 676658"
    finish(p,{"5a5a73":lambda a,m:street(a,m,(99,111,114)),paving:"pavers"},cover=paving+" 73cda4 43a982 a4c3c9")
    zebra(p,(15,20,4,False),(20,20,4,False),(14,35,5,True),(14,45,5,True))
    drain(p,(14,33),(18,48),(7,23),(29,12))
    marina.embankment(p,town=True)
    p.linking([(0,21),(17,19),(22,19),(22,28),(21,37),(27,37),(17,56),
               (10,51),(24,51),(17,8),(28,10),(35,12),(39,26),(63,20)])



@street("sinnoh","hearthome",base="promenade",path="promenade")
def hearthome(p):
    # A loop of arcades framing the performance hall. Avoid the fenced-off
    # centres of the three southern fountains, down to their last corner.
    p.lane(3,(11,11),(11,28),(52,28),(52,41),(12,41),(12,37))
    p.lane(3,(19,28),(19,41))
    p.lane(3,(31,20),(31,29))
    p.lane(3,(53,11),(53,18),(44,19),(44,28))
    p.lane(3,(39,41),(39,54),(6,54))
    p.lane(3,(39,54),(57,54))
    p.lane(2,(10,54),(10,57))
    p.lane(2,(24,47),(24,54))
    p.plaza("promenade",(27,26,35,31))
    p.doors((31,19),(17,25),(22,25),(46,38),(51,25),(24,38),(29,38),(40,38),(38,25),
            mat="rose")
    p.boundary()
    pageant.city(p)
    p.linking([(17,26),(11,12),(22,26),(31,20),(38,26),(53,12),(51,27),
               (46,39),(40,39),(29,39),(24,39),(12,38),(6,55),(11,56),(57,54)])


@street("sinnoh","veilstone",base="lawn",path="quay",yards=True)
def veilstone(p):
    breakwater.city(p)


@street("sinnoh","fight",base="lawn",path="promenade",yards=True)
def fight(p):
    # Keep the entire boarding platform and the two-column gate clear.
    # Stone flags for the freight yard, warm clay for the spectator approach.
    p.paving((16,6,27,10),(17,8,29,17),(17,20,35,29),(32,14,42,17),
             (37,0,55,14),(41,17,49,28),(58,20,61,21))
    p.box("quay",(16,10,29,28),(16,8,19,9),(26,8,27,9),(29,20,32,25),(17,27,29,29),(24,26,35,27))
    p.box("promenade",(20,5,25,7),(30,15,35,17),(36,8,55,17),(42,0,51,8),
          (56,14,57,19),(34,17,63,18),(33,19,37,20))
    p.box("lawn",(20,8,21,9),(24,8,25,9),(30,10,35,14),(43,14,50,16))
    p.square("brick",(10,18,46,19),(45,7,48,18))
    p.square("promenade",(22,5,23,17),(49,17,63,18),(46,17,49,18),
             (39,14,40,17),(52,14,53,23),(46,23,52,24),(43,23,44,30),
             (43,29,46,30),(43,23,46,24))
    p.square("brick",(45,17,48,18))
    p.lane(2,(23,20),(23,24),(20,24),(20,28),(25,28),(25,27),(34,27),k="quay")
    p.lane(2,(32,20),(32,22),(28,22),(28,24),(23,24),k="quay")
    p.doors((39,13),(52,13),(46,22),(46,28),mat="rose")
    p.bed("rose",(43,14,44,16),(49,14,50,16),(33,15,35,15),
          (20,8,21,9),(24,8,25,9),(54,19,56,20),(41,23,42,24),(50,26,51,27))
    p.hedge("hedge",(42,6,43,6),(50,6,51,6),(49,19,49,22),(49,26,49,29),
            (41,21,42,22),(58,20,61,21))
    p.hedge("iron",(20,11,20,17),(17,17,19,17),(20,20,31,20),(31,21,31,21),
            (21,25,29,25),(29,23,29,24),(33,23,33,25))
    p.boundary()
    marina.fight(p)
    p.linking([(39,14),(46,10),(52,14),(63,18),(46,23),(46,29),(28,27),(10,18),(22,6)])


@street("sinnoh","survival",base="lawn",path="dirt",yards=True)
def survival(p):
    hillsides.mountainside(p)


@street("sinnoh","resort",base="lawn",path="shell",yards=True)
def resort(p):
    # Pool gardens and private villa. The timber bridge is the only crossing.
    p.lane(3,(3,0),(3,6),(6,10),(23,10),(24,6))
    p.lane(3,(7,10),(7,25),(2,25))
    p.lane(2,(7,25),(16,25),(20,23),(22,22))
    p.lane(2,(20,24),(20,26),(23,26))
    p.doors((10,7),(22,21),(2,24),mat="rose")
    p.existing((0,13,10,19))
    p.plaza("shell",(18,22,24,26))
    from .boulevard import disc
    disc(p,21,24,19,("#ad7755","#e9b996","#ffe5bb","#be776e"))
    p.bed("iris",(0,6,2,8),(9,10,11,11),(17,8,19,9),(17,11,19,12),
          (20,7,21,8),(1,27,4,29),(7,27,9,28),(9,22,10,24))
    p.bed("rose",(1,3,1,6),(7,7,9,9),(18,22,23,22),(14,25,16,26),(10,25,12,26))
    p.boundary()
    marina.embankment(p,town=True)
    marina.estate(p)
    p.linking([(2,25),(7,19),(3,1),(10,8),(24,6),(22,22)])



@street("sinnoh","battle_frontier",base="lawn",path="promenade",yards=True)
def frontier(p):
    from .boulevard import disc
    midway.park(p)
    disc(p,48,45,16,("#566680","#c8d9dc","#f1dfac","#6379a4"))


@street("sinnoh","sunyshore",base="lawn",path="promenade")
def sunyshore(p):
    solar.town(p)
