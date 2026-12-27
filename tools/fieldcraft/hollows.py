"""The last two spurs off the ranch trail. Trail ends, not road junctions."""
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np
from .districts import district,notice,rail
from .pastures import grove,patch,contour,reeds
from .plan import ROOT,raster,cells
from .riverways import survey,mark
from .native import coords
from .tiles import surface,speckle,sprite
from .trailers import streams
from .habitation import exhibit


def create():
    stones()
    # The face can be read at the same tile before and after the event
    # unlocks. A normal character sprite would look like a wandering NPC.
    slab=Image.new("RGBA",(20,22))
    d=ImageDraw.Draw(slab)
    d.polygon([(0,17),(1,7),(6,1),(14,0),(18,5),(19,18),(15,21),(4,21)],
              fill="#665039",outline="#413635")
    d.polygon([(2,16),(3,7),(7,2),(13,1),(17,6),(16,15),(12,18),(6,18)],fill="#b89354")
    d.polygon([(2,11),(3,6),(7,2),(13,1),(16,5),(10,4),(5,8)],fill="#e1bf72")
    for l,t,r,b in [(3,6,10,17),(10,2,10,17),(17,6,10,17)]:
        d.line((l+1,t+1,r+1,b+1),fill="#f9ce74",width=2)
        d.line((l,t,r,b),fill="#50363d",width=2)
    d.line((3,19,12,19,16,18),fill="#806442")
    slab.save(ROOT/"assets/emerald/field/sword_scar.png")


def marked_rock(p):
    """An eroded sandstone face with three deep cuts and a low inscription."""
    def stand(pic):
        u=15*16+8;v=13*16+5
        d=ImageDraw.Draw(pic)
        for radius,c in [(73,"#56a86a"),(69,"#44815a"),(64,"#505346")]:
            d.ellipse((u-radius,v-47,u+radius,v-3),fill=c)
        from .windbreaks import tree
        for x,y,tiny in [(11,7,False),(18,7,False),(11,9,True),(19,9,True),(11,12,True),(19,12,True)]:
            leaf=tree(p,x,y,tiny)
            pic.alpha_composite(leaf,(16*x,16*(y+1)-leaf.height))
        ink="#443544";edge="#664849";dark="#835343";mid="#aa674c"
        warm="#c9875b";sun="#e6ad70";shine="#ffce84"
        def fan(c,*pts,border=None):
            d.polygon([(u+x,v-y) for x,y in pts],fill=c,outline=border)
        def line(c,*pts,w=1):
            d.line([(u+x,v-y) for x,y in pts],fill=c,width=w)
        # Each broken flake is anchored on the same shelf. The scar ends
        # just above the interactable tablet so the player can read it.
        fan(ink,(-67,28),(-65,54),(-59,73),(-45,79),(-37,97),
            (-30,101),(-22,113),(9,115),(29,108),(36,95),(47,90),(51,69),
            (60,63),(67,48),(66,21),(48,11),(11,6),(-21,7),(-52,13))
        fan(edge,(-64,26),(-61,63),(-43,77),(-28,94),(33,87),(57,60),
            (65,39),(63,22),(42,14),(10,8),(-31,11))
        fan(mid,(-48,36),(-44,74),(-35,93),(-27,98),(-19,110),(17,105),
            (31,88),(31,72),(39,65),(31,29),(9,14),(-21,19))
        fan(warm,(-41,67),(-29,99),(-19,110),(13,105),(27,93),
            (17,65),(21,52),(4,23),(-16,30),(-30,48))
        fan(sun,(-29,99),(-21,111),(4,113),(25,106),(29,98),(6,93),(-8,94))
        fan(shine,(-21,109),(-19,111),(8,113),(19,108),(7,109),(-3,108))
        # Cooler, stepped east face and sunlit broken planes on the west.
        fan(dark,(6,17),(23,38),(40,80),(35,93),(46,88),(48,69),(41,56),(39,24))
        fan(mid,(43,17),(44,41),(55,60),(61,52),(63,34),(56,25))
        fan(warm,(45,42),(51,65),(58,60),(59,54),(50,49))
        fan(sun,(-64,41),(-61,68),(-46,78),(-48,60),(-55,58))
        fan(mid,(-62,27),(-54,59),(-46,61),(-47,46),(-28,24),(-38,17),(-49,17))
        line(ink,(-61,40),(-55,38),(-50,42),(-39,40),(-29,34),(-25,21),w=2)
        line(sun,(-62,41),(-55,39),(-50,43),(-40,42))
        line(edge,(1,95),(9,92),(17,96),(26,92),(30,89))
        line(ink,(29,31),(38,37),(42,48),(53,51),(59,48),w=2)
        line(dark,(-32,71),(-29,78),(-25,79),(-26,86),(-22,92))
        line(shine,(-33,72),(-30,79),(-26,80),(-27,86))
        for x,y in [(-25,87),(0,60),(17,54),(21,84),(-16,48),(-54,23),
                    (33,72),(-38,56),(-9,84),(-22,57),(54,42),(6,38)]:
            line(dark,(x,y),(x+3,y+1),(x+5,y+1))
            line(sun,(x+2,y-1),(x+5,y))
        # Three differently angled impact lines taper into one point.
        for q in [((-41,84),(-35,67),(-9,34),(-2,24)),
                  ((-2,105),(-4,77),(-2,60),(0,23)),
                  ((38,82),(24,60),(6,39),(1,24))]:
            line(shine,*[(x+2,y-2) for x,y in q],w=4)
            a,b,c0,e=q
            fan(edge,a,(b[0]-4,b[1]+2),(c0[0]-2,c0[1]),e,(c0[0]+2,c0[1]),(b[0]+3,b[1]))
            line(ink,*q,w=2)
        for x,y in [(-60,19),(-52,11),(-26,13),(25,17),(37,11),(53,15),(63,23)]:
            r=7+speckle(x,y,643)%6
            fan(dark,(x-r,y),(x-r+2,y+9),(x,y+r+4),(x+r-1,y+6),(x+r,y),(x-2,y-3),border=ink)
            fan(warm,(x-r+3,y+8),(x,y+r+3),(x+5,y+8),(x,y+6))
            line(sun,(x-r+3,y+8),(x,y+r+3),(x+3,y+10))
        for x,y in [(-59,17),(-49,13),(-33,12),(-21,10),(23,17),(49,11),(59,19)]:
            for j in range(8):
                a=x+speckle(j,x,y)%12-5
                b=y+speckle(y,j,x)%9-4
                line("#315841",(a-2,b-2),(a+1,b-2),(a+3,b+1),w=2)
                line("#78b047" if j%2 else "#a0cd58",(a-3,b+1),(a,b),(a+1,b+3),w=2)
    p.depth.append(stand)


@district("b2","b2_zone_614")
def glade(p):
    p.data["unova_anchors"]["side1"]=[15,13]
    land=contour(p,(9,6),(20,7),(25,9),(29,15),(28,24),(22,28),(16,29),
        (17,32),(23,37),(23,40),(18,45),(20,53),(15,56),(11,51),(8,49),
        (9,45),(13,40),(9,36),(11,31),(13,25),(6,22),(3,17),(4,11))
    mark(land,True,(12,24,17,33),(11,30,17,31),(12,47,18,53),(13,53,17,54),
         (15,55,15,55),(13,32,16,49),(8,8,10,12),(20,9,25,12))
    # The rock's entire shadow is solid, approaching by either pond.
    mark(land,False,(11,5,19,12),(12,13,13,13),(17,13,18,13),(8,34,11,35),
         (15,55,20,56),(18,44,20,47),(14,37,16,38),(21,35,21,37))
    land[55,15]=True
    water=patch(p,(5,14,8,16),(6,15,9,17),(22,16,26,22),(23,15,25,22),(23,22,25,23))
    grove(p,land,water,hardscape=[(11,6,19,12),(12,13,18,13)])
    streams(p,"pool")
    p.box("lawn",(11,6,19,13))
    marked_rock(p)
    p.oval("meadow",(9,14,20,21),(10,28,18,34))
    p.lane(2,(15,55),(15,50),(12,47),(12,45),(15,42),(19,40),(19,37),
           (15,34),(14,31),(14,25),(15,22),(15,14))
    p.lane(1,(14,34),(12,36),(12,39),(15,41))
    p.lane(1,(15,50),(16,47),(16,43),(15,41))
    p.lane(1,(16,19),(19,19),(20,18),(20,14),(22,12),(24,12))
    p.lane(1,(15,19),(10,19),(10,11),(9,8))
    p.lane(1,(20,18),(20,22),(19,24),(16,24))
    p.lane(1,(12,19),(12,18),(14,16),(15,16),(17,15),(20,13))
    p.square("trail",(14,14,16,15),(12,18,15,19))
    p.bed("iris",(13,17,14,18),(17,17,19,18),(6,12,8,12),(7,18,9,18),(7,20,9,21),(11,15,12,17),
          (16,29,17,31),(19,38,21,39),(18,41,20,43),(14,50,15,52),
          (21,12,23,14),(18,14,20,15))
    p.bed("mix",(15,25,17,26),(12,23,13,24),(22,23,23,24),(26,23,27,24),
          (13,33,14,35),(18,36,19,37),(11,43,12,46))
    p.bed("mix",(6,11,8,12),(21,9,24,10),(22,13,23,14),(15,37,17,40))
    reeds(p,(5,13),(9,14),(7,18),(21,16),(21,17),(23,24),(26,15))
    for q in [(13,17),(19,18),(18,17),(7,11),(8,12),(8,20),(22,9),(24,10),
              (23,14),(12,16),(14,18),(16,25),(12,24),(15,37),(16,40),(20,43)]:
        p.accents.pop(q,None)
    from .relic import start
    start(p,(15,54))
    p.art["field_framing"]={"zoom":1.7,"views":[[15,14,10,7,48,1.24],[15,54,8,5,44]]}
    p.arrow(15,55,"down")
    notice(p,13,53,"誓约之林　沿着相连的小径往北，两座池塘之间能找到那块古老的岩壁。")
    p.linking([(15,54),(16,46),(19,39),(12,37),(14,28),(15,14),(9,8),(24,12),(16,24)])
    p.sail((10,15),(6,15),(8,16))
    p.lane(1,(20,19),(21,19))
    p.sail((21,19),(23,18),(24,22))


GEMS=[(480,6,16,"金黄","七宝市"),(481,18,5,"粉红","天堂之塔"),(482,30,16,"蓝色","２３号道路")]
INK="#393044"


def stones():
    for key,shades in [
        ("dull",("#5e536a","#928497","#c1b4c0")),
        ("480",("#aa6626","#f2bc4d","#fff797")),
        ("481",("#ab456f","#e47493","#ffb5d9")),
        ("482",("#345193","#4da6d6","#93efff"))]:
        gem=Image.new("RGBA",(18,27))
        d=ImageDraw.Draw(gem)
        d.ellipse((0,18,17,26),fill=INK)
        d.ellipse((1,17,16,24),fill="#776477",outline=INK)
        d.ellipse((1,15,16,22),fill="#ac9fb3",outline=INK)
        d.ellipse((4,16,13,20),fill="#514962")
        low,middle,high=shades
        d.polygon([(8,0),(15,9),(11,19),(6,19),(2,9)],fill=low,outline=INK)
        d.polygon([(8,2),(11,9),(8,18),(4,9)],fill=middle)
        d.polygon([(8,2),(13,9),(9,8),(4,9)],fill=high)
        d.line((8,3,6,8,8,15),fill="#fffbde" if key!="dull" else "#dbd1c7")
        d.line((10,10,9,15),fill=high)
        gem.save(ROOT/("assets/emerald/field/lake_glass_"+key+".png"))


def halo(d,x,y,colors):
    v=y*16+10;u=x*16+8
    ink,stone,lit=colors
    for r,h in [(29,21),(22,15)]:
        d.ellipse((u-r,v-h,u+r,v+h),outline=ink,width=2)
        d.arc((u-r+1,v-h+1,u+r-1,v+h-1),200,334,fill=lit)
        d.arc((u-r,v-h,u+r,v+h),20,152,fill=stone)
    for dx,dy in [(-26,0),(26,0),(0,-18),(0,18)]:
        a=u+dx;b=v+dy
        d.polygon([(a,b-4),(a+5,b),(a,b+4),(a-5,b)],fill=lit,outline=ink)
        d.polygon([(a,b-2),(a+3,b),(a,b+2),(a-3,b)],fill=stone)


def cavern(p):
    """Cool stone alongside water. The silhouette follows every step
    of the true rock boundary, right down to the mouth of the cavern."""
    rim=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    def decorate(pic):
        from .mine_trim import pools
        pools(p,pic,"sea")
        d=ImageDraw.Draw(pic)
        for x,y in sorted(coords(p.fixed),key=lambda q:(q[1],q[0])):
            a=x*16;b=y*16
            i=speckle(x,y,p.salt)
            n=int(rim[y,x])
            if n>3:
                d.rectangle((a,b,a+15,b+15),fill="#211f32")
                continue
            rock=["#514b66","#423757","#2e293e"][n-1]
            lit=["#787090","#615478","#39314d"][n-1]
            shade=["#3d374e","#2f2a40","#242235"][n-1]
            d.rectangle((a,b,a+15,b+15),fill=rock)
            for k in (0,1,2):
                u=a+speckle(k+11,x,y)%12;v=b+speckle(y,k+17,x)%13
                d.line((u,v+1,u+1,v,u+3,v+1,u+3,v+3),fill=lit if k else shade,width=2)
            if n!=1:continue
            if y<p.h-1 and not p.fixed[y+1,x]:
                d.rectangle((a,b+7,a+15,b+15),fill=shade)
                d.line((a,b+8,a+4,b+8,a+6,b+5+i%4,a+10,b+4+i%4,a+13,b+8,a+15,b+8),fill=lit,width=2)
                for u in (0,6,13):
                    d.line((a+u,b+10+i%4,a+u,b+15),fill="#2c233e",width=2)
                d.line((a,b+15,a+15,b+15),fill="#241d35")
                if i%3==0:
                    d.polygon([(a+5,b+8),(a+7,b),(a+10,b+6),(a+9,b+10)],fill="#7fbeda",outline="#39365a")
                    d.line((a+7,b+3,a+7,b+7),fill="#c5f0e9")
            elif y>0 and not p.fixed[y-1,x]:
                d.line((a,b+1,a+15,b+1),fill="#2c263e",width=3)
        for (_,x,y,*_),tones in zip(GEMS,[
            ("#66443d","#ba8656","#f4d394"),("#6f455e","#cb799a","#fbcddc"),("#3a5473","#539cc3","#c1e7ff")]):
            halo(d,x,y,tones)
        # The pattern in the hub points to all three arms. It is flush
        # with the paving, with no misleading stairs or extra entrances.
        # Three inlaid spokes end at the thresholds of the actual bridges.
        # The hourglass studs are flush stone. Surf is possible from either side.
        u,v=18*16+8,17*16+10
        for dx,dy,color in [(-1,0,"#ffd182"),(1,0,"#83c8ee"),(0,-1,"#f6b8d8")]:
            def axis(i,j):return u+dx*i-dy*j,v+dy*i+dx*j
            stop=74 if dy else 84
            for a in (-4,4):
                d.line([axis(28,a),axis(stop,a)],fill="#635a70",width=2)
                d.line([axis(29,a-1),axis(stop,a-1)],fill="#c6ac9d")
            for i in range(37,stop-2,14):
                d.polygon([axis(i-4,0),axis(i,-4),axis(i+4,0),axis(i,4)],fill=color,outline="#664b62")
        halo(d,18,17,("#52495d","#89859a","#cfbec7"))
        for x,y,vertical in [(10,16,False),(24,16,False),(17,10,True)]:
            for side in (1,45):
                a=x*16+(side if vertical else 0)
                b=y*16+(0 if vertical else side)
                c=a+(0 if vertical else 47)
                e=b+(47 if vertical else 0)
                d.line((a,b,c,e),fill="#665e78",width=3)
                d.line((a,b,c,e),fill="#bfafad")
                for i,j in [(a,b),(c,e)]:
                    d.rectangle((i-2,j-2,i+2,j+2),fill="#fee3a5",outline="#5e4968")
        for a in (17,20):
            d.line((a*16,352,a*16,469),fill="#8d7b86",width=2)
            for y in (364,397,430,463):
                d.polygon([(a*16-3,y),(a*16,y-3),(a*16+3,y),(a*16,y+3)],fill="#c5ae9b",outline="#77637a")
        for i in range(4):
            u=18*16;v=(30*16)+i*4
            d.rectangle((u-3*i,v,u+15+i*3,v+3),fill="#918393",outline="#4b4054")
    p.depth.append(decorate)


@district("b2","b2_zone_517",base="cave",path="mist")
def three_pools(p):
    from .relic import start
    start(p,(18,29))
    p.art["field_framing"]={"zoom":1.29,"views":[[18,17,9,7,22,1.0],[18,28,5,6,59,1.1]]}
    land=patch(p,(16,21,20,29),(18,30,18,30),(14,14,22,21),
        (15,13,21,22),(13,16,23,18),(8,16,14,18),(22,16,28,18),
        (17,6,19,14),(13,5,18,6))
    wet=patch(p)
    for x,y in [(6,17),(18,6),(30,17)]:
        land|=raster(p.w,p.h,"ellipse",(x-3,y-3,x+3,y+3))
        wet|=raster(p.w,p.h,"ellipse",(x-6,y-6,x+6,y+6))
    mark(wet,False,(0,0,39,0),(0,5,0,24),(36,4,36,28))
    wet[land]=False
    survey(p,~(land|wet),wet,patch(p),patch(p))
    # No encounter bank. Surf is a way to examine the pools, never a
    # substitute for meeting the researcher after the championship.
    p.data["physics"].pop("grass",None)
    p.data["physics"].pop("phenomena",None)
    p.data["physics"].pop("dark_grass",None)
    p.encounters=p.step=patch(p)
    p.land.fill("mist")
    p.land[p.fixed]="crag"
    p.land[p.wet]="pool"
    p.art["camera_bounds"]=[0,0,38*16,32*16]
    p.data["unova_anchors"]["side1"]=[15,18]
    p.lane(3,(18,29),(18,7))
    p.lane(3,(6,17),(30,17))
    p.lane(1,(18,30),(18,29))
    p.lane(2,(13,5),(16,5),(16,7),(18,7))
    p.square("mist",(4,15,8,19),(28,15,32,19),(16,15,20,19),(5,15,7,18),(29,15,31,18),(17,4,19,6))
    p.square("basalt",(10,16,12,18),(24,16,26,18),(17,10,19,12))
    streams(p,"pool")
    cavern(p)
    for creature,x,y,name,location in GEMS:
        p.npcs.append({"local_id":"stone_%s"%creature,"at":[x,y],"facing":"down",
            "name":name+"的水晶","lake_stone":creature,"destination":location,
            "street_resident":True,"field_prop":"lake_glass_dull","lines":["水晶深处有一道微弱的光。"]})
        p.reserved.add((x,y))
        p.guests.add((x,y))
    p.linking([(18,29),(18,17),(6,17),(30,17),(18,6),(13,5)])
    p.sail((13,5),(14,4),(18,2),(22,6),(19,7))
    p.sail((8,16),(10,15),(6,12),(3,15),(4,16))
    p.sail((28,16),(26,15),(30,12),(33,14),(31,15))
