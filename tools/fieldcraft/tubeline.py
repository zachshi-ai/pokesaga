"""A pedestrian gallery over a working railway. The river remains visible
past the two trusses. Train windows sit in the deck and carry no collision.
"""
from PIL import Image, ImageDraw
from .tiles import surface, speckle, sprite
from .bungalows import FOLDER
from .districts import district,local,fixture,notice,guests
from .plan import cells
from .habitation import (each, init, trim_room, carpet, exhibit, PALETTES,
                         furnish, footprints, track, clock, wood, casement)
from .east_unova import neighbors
from .quays import medallion

INK="#31374c"
CREAM="#fff5ce"
BLUE="#53749b"
STEEL="#81a4b8"
LIGHT="#bcd3d4"
DUSK="#485772"
RUST="#a75e42"
GOLD="#edb962"
RAIL="#475775"
GLASS="#79c3d5"


def roundel(d,x,y,theme,r=18):
    for c in (INK,theme[3],theme[1],theme[2]):
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
        r-=1
    d.arc((x-r+4,y-r+4,x+r-4,y+r-4),200,340,fill=CREAM,width=3)
    d.rectangle((x-r+4,y,x-r+6,y+4),fill=CREAM)
    d.rectangle((x+r-6,y,x+r-4,y+4),fill=CREAM)
    d.line((x-r+4,y+6,x+r-4,y+6),fill=CREAM,width=2)
    for j in (-1,1):
        d.line((x+3*j,y-6,x+8*j,y+6),fill=CREAM,width=2)
    d.line((x-4,y-2,x+4,y-2),fill=CREAM,width=2)
    d.line((x-6,y+2,x+6,y+2),fill=CREAM,width=2)


@each([347,349])
def gate(p):
    southern=p.id.endswith("347")
    a=1 if southern else 0
    start,end=("八号道路","圆筒桥") if southern else ("圆筒桥","九号道路")
    p.data["name"]=("圆筒桥·南门" if southern else "圆筒桥·北门")
    theme=PALETTES[1 if southern else 2]
    # One room faces the wetland and keeps a sheltered drying bench.
    # The other displays a guide to the shops on the eastern slope.
    props=([("books",2,3,2),("leaf",5,3,3),("work",10,3,3),("leaf",14,3,3),
        ("sofa",2,11,3),("leaf",2,13,2),("tank",7,11,3),("tea",12,12,2),("leaf",14,13,4)]
        if southern else
        [("work",1,3,3),("leaf",6,3,4),("chart",11,3,3),("tea",3,12,2),
         ("sofa",6,11,3),("leaf",1,13,2),("leaf",13,13,2),("books",11,11,2)])
    if southern:
        # The researcher faces her samples. She leaves the inspection
        # desk and the north edge of the central path to the watchman.
        for visitor in p.npcs+p.data["unova_cast"]:
            if visitor.get("unova_gfx",visitor.get("model"))==73:
                visitor.update(at=[9,10],facing="down")
    blocked=footprints(props)
    open_floor=cells(1+a,3,13+a,13)|cells(a,7,a,9)|cells(14+a,7,14+a,9)
    init(p,(7,6),(0,1,16+a,14),open_floor,wall=blocked)
    exhibit(p,10 if southern else 1,3,"沿桥向北是九号道路，向南是八号道路。两侧透光板下有列车经过。")
    exhibit(p,8 if southern else 11,11,"这里陈列着湿地里常见的水草。" if southern else "购物中心的导览册。穿过右边的门，看到停车场再左转。")
    p.linking([(1+a,7),(1+a,8),(13+a,8),(13+a,9),(10,7),(9,5),(6,4),(4,7),(4,10),(11,10)])
    neighbors(p,{(5,13):("背包客","坐了一路车，下了车却舍不得走。我还想再看一眼它从桥底下开过去。"),
        (5,12):("背包客","鞋上还沾着草叶。坐下来歇一歇，风一吹就干了。"),
        (7,3):("巡桥员","两条轨道，一条向北，一条向南。桥面上走的是行人。"),
        (9,10):("研究员","我刚从雪花湿地回来。东边有一座被深水包围的小岛。"),
        (5,10):("搬运工","出右门朝东去，路北是购物中心，南边有片很高的草。"),
        (8,12):("搬运工","九号道路那边的店每天都会到货。这会儿应该开门了。"),
        (5,7):("行人","到雪花市就从左门上桥。桥上风大，戴好帽子。")})
    def paint(pic):
        d=trim_room(pic,a+1,3,a+13,13,theme,windows=[(2+a,3),(9+a,3)])
        clock(d,7*16+8,29)
        carpet(d,(6,4,9,5),theme,1)
        carpet(d,((4,12,6,13) if southern else (7,12,10,13)),theme)
        furnish(d,theme,props)
        track(d,a,7,14+a,9,theme)
        roundel(d,(a+7)*16+8,8*16+8,theme,21)
        from .concourse import platform
        platform(d,southern,theme)
    p.depth.append(paint)


# Edges sit under the glass, behind the iron uprights. Trains run
# continuously even where the viewing panels give way to solid floor.
BAYS=[(43,50),(58,71),(79,86),(92,99),(106,113),(118,129),(141,148)]
LEFT=9
RIGHT=21


def carriage(pic,offset,number,body,lead,tail):
    a=offset
    d=ImageDraw.Draw(pic)
    if number:
        d.rectangle((5,a-6,22,a+4),fill=INK,outline="#162333")
        for j in range(a-5,a,2):d.line((6,j,20,j),fill=STEEL)
    d.rounded_rectangle((0,a,27,a+64),7,fill=body,outline="#1f2638",width=2)
    d.line((2,a+8,2,a+57),fill=CREAM)
    d.line((25,a+8,25,a+57),fill=LIGHT)
    for i in range(7,56,10):
        for x in (3,22):
            d.rectangle((x,a+i,x+2,a+i+6),fill=INK)
            d.line((x+1,a+i+1,x+1,a+i+4),fill=GLASS)
    d.rounded_rectangle((6,a+4,21,a+60),3,fill="#c2c9c4",outline=DUSK)
    for y in (17,41):
        d.rectangle((9,a+y,18,a+y+7),fill=DUSK,outline=INK)
        for j in (1,3,5):d.line((10,a+y+j,17,a+y+j),fill=STEEL)
    for y in (14,29,36,51):d.line((7,a+y,20,a+y),fill="#909ca4")
    if lead or tail:
        y=a+7 if lead else a+57
        d.rounded_rectangle((4,y-4,23,y+4),3,fill="#31536d",outline=INK)
        d.line((6,y+1,20,y+1),fill="#76afc4")
        for x in (5,20):d.line((x,y-3 if lead else y+3,x+2,y-3 if lead else y+3),fill="#fff39f" if lead else "#e76d61",width=2)


def create():
    for name,color in [("local","#cb664f"),("express","#48948f")]:
        pic=Image.new("RGBA",(28,275))
        for i in range(4):carriage(pic,i*70,i,color,i==0,i==3)
        pic.save(FOLDER/("train_"+name+".png"))
    grid=Image.new("RGBA",(32,32),(75,182,211,46))
    d=ImageDraw.Draw(grid)
    for x in (-11,-6,-2,2,22):
        d.line((x,31,x+17,0),fill=(226,253,240,76),width=2)
    for x in (0,31):
        d.line((x,0,x,31),fill=INK)
        d.line((abs(x-1),0,abs(x-1),31),fill=LIGHT)
    d.line((1,0,30,0),fill=DUSK,width=2)
    d.line((1,2,30,2),fill=LIGHT)
    for x in (3,28):d.point((x,1),fill=CREAM)
    grid.save(FOLDER/"train_glass.png")


def truss(d,l,t,r,b):
    d.rectangle((l,t,l+19,b),fill=INK)
    d.rectangle((r-19,t,r,b),fill=INK)
    for i,u in enumerate((l,l+14,r-19,r-5)):
        d.rectangle((u,t,u+5,b),fill=DUSK)
        d.line((u+1,t,u+1,b),fill=LIGHT if i%2 else STEEL)
    for y in range(t,b-60,64):
        for a,c in [(l+5,l+14),(r-14,r-5)]:
            d.rectangle((a,y,c,y+63),fill=BLUE)
            for j in range(4):
                v=y+j*16
                d.line((a+1,v,c-1,v+8,a+1,v+16),fill=STEEL,width=3)
                d.line((a+2,v+5,c-2,v+11),fill=DUSK)
            d.rectangle((a-4,y,c+4,y+4),fill=STEEL,outline=DUSK)
            d.point((a-2,y+2),fill=CREAM)
            d.point((c+2,y+2),fill=CREAM)


def pier(d,a,b):
    d.rounded_rectangle((a,b,a+37,b+65),4,fill=BLUE,outline=INK,width=2)
    for j in (4,11,26,33):
        d.line((a+j,b+4,a+j,b+60),fill=STEEL)
        d.line((a+j+1,b+4,a+j+1,b+60),fill=DUSK)
    for v in (b+6,b+51):
        d.rectangle((a-3,v,a+40,v+6),fill=DUSK,outline=INK)
        d.line((a-1,v+1,a+38,v+1),fill=LIGHT)
        for x in range(a+2,a+38,8):d.rectangle((x,v+3,x+1,v+4),fill="#a6bec3")
    d.rectangle((a+8,b+19,a+29,b+44),fill=INK,outline=CREAM)
    d.rectangle((a+11,b+22,a+26,b+40),fill=GOLD,outline=RUST)
    for y in (b+24,b+32):d.line((a+12,y,a+25,y),fill=CREAM,width=2)


def railbed(d,u,top,bottom):
    d.rounded_rectangle((u-4,top-4,u+35,bottom+4),3,fill=STEEL,outline=INK)
    d.rectangle((u,top,u+31,bottom),fill="#25374a")
    for y in range(top+2,bottom,8):
        d.rectangle((u+3,y,u+28,y+3),fill="#674e4a",outline="#483d45")
        d.line((u+4,y+1,u+27,y+1),fill="#886254")
    for x in (u+6,u+23):
        d.line((x,top,x,bottom),fill=BLUE,width=3)
        d.line((x,top,x,bottom),fill=LIGHT)


def railing(d,x,y,right):
    for j in (1,7,13):
        d.line((x,y+j,right,y+j),fill=DUSK,width=4)
        d.line((x,y+j-1,right,y+j-1),fill=STEEL)
    for j in range(right-3,x-1,-16):
        d.rectangle((j-2,y-1,j+3,y+15),fill=DUSK,outline=INK)
        d.line((j,y-1,j,y+14),fill=STEEL)
        d.rectangle((j-3,y-2,j+4,y+2),fill=LIGHT,outline=BLUE)


def marker(d,u,v,up):
    m=-1 if up else 1
    for j in range(2):
        y=v+j*m*6
        for i,c in [(1,DUSK),(0,CREAM)]:
            d.line((u-5,y+i,u,y+i+4*m,u+5,y+i),fill=c,width=2)


def railway(pic):
    water=Image.new("RGB",(256,256))
    for y in range(16):
        for x in range(16):water.paste(surface("canal",speckle(x,y)%4),(x*16,y*16))
    for v in range(0,pic.height,256):
        for u in range(0,pic.width,256):pic.paste(water,(u,v))
    d=ImageDraw.Draw(pic)
    # Deck, shadow on the water, expansion strips, pedestrian promenade.
    d.rectangle((86,506,437,2565),fill="#416683")
    d.rectangle((91,508,431,2562),fill="#365475")
    for y in range(32,160):
        for x in range(6,26):
            mat="brick" if 13<=x<=18 else ("quay" if 7<=x<=24 else "slate")
            if (35<=y<=37 or 153<=y<=155) and x<13:mat="brick"
            if x==7 and (y<36 or y>=155):mat="brick"
            if y in (73,77,93,98,121,125,53,137):mat="pavers"
            pic.paste(surface(mat,speckle(x,y)%4),(x*16,y*16))
    for x in (110,202,304,396):
        for y,z in ([(32,34),(38,152),(156,159)] if x==202 else [(32,159)]):
            d.rectangle((x,y*16,x+5,z*16+15),fill=DUSK)
            d.line((x+2,y*16,x+2,z*16+15),fill=GOLD if x in (202,304) else STEEL,width=2)
            for j in range(16*y,z*16,32):d.line((x+1,j,x+4,j),fill=CREAM)
    for y in (35,38,153,156):
        d.rectangle((128,y*16-3,207,y*16+1),fill=DUSK)
        d.line((128,y*16-1,207,y*16-1),fill=GOLD)
    for y in (53,73,77,93,98,121,125,137):
        u=y*16+6
        d.rectangle((106,u,403,u+5),fill=STEEL,outline=DUSK)
        d.line((107,u+1,402,u+1),fill=LIGHT)
        for x in range(110,405,8):d.point((x,u+3),fill=INK)
    for x in (LEFT,RIGHT):
        for t,b in BAYS:railbed(d,x*16,t*16,b*16+15)
    truss(d,83,511,428,2559)
    for y in (75,95,123):
        for u in (87,387):pier(d,u,16*y-31)
    for y in (32,159):
        railing(d,129,y*16,409)
        for j in (0,4,8,12):
            d.rectangle((110,y*16+j,128,y*16+j+3),fill=BLUE,outline=DUSK)
            d.line((111,y*16+j+1,127,y*16+j+1),fill=LIGHT)
    for y in (36,75,95,123,154):
        roundel(d,256,16*y+(16 if y in (75,95,123) else 8),PALETTES[1 if y<95 else 2],22 if y!=95 else 31)
    for y in (44,63,84,109,131,145):
        marker(d,232,y*16+11,True)
        marker(d,280,y*16+5,False)
    for y in (37,155):
        for x in (151,177):
            d.line((x+6,y*16-14,x,y*16-8,x+6,y*16-2),width=3,fill=CREAM)


@district("bw b2","tubeline_bridge","quay","brick")
def gallery(p):
    p.art["camera_bounds"]=[0,31*16,32*16,161*16]
    p.art["rail_bays"]=[list(b) for b in BAYS]
    if p.region=="bw":
        p.data.setdefault("unova_staging",{})["u1_bridge_ghetsis"]={"story":[15,40],"guest1":[17,39]}
    neighbors(p,{(8,136):("铁道迷","右侧车头的灯亮了！等列车经过这扇窗，我就跑去看下一扇。"),
        (23,57):("旅人","走中间的红砖路就能过桥。脚边透光的地方，也一样可以放心踩过去。"),
        (17,102):("检修员","桥墩得定期检查。看，脚下的银色接缝就是给钢材伸缩留的。"),
        (23,148):("上班族","南门下桥，往西走就是湿地。今天的鞋子可不适合踩泥巴。")})
    # Rest points on solid plates. No seats or signs on top of a viewing bay.
    for x,y in [(10,54),(22,75),(10,103),(22,116),(10,139),(22,151),(22,40)]:
        fixture(p,"bench",x,y)
        fixture(p,"lantern",7 if x==10 else 24,y)
    notice(p,11,38,"圆筒桥　北门通往九号道路，南门通往八号道路。沿红砖路走到尽头，向西转弯即可下桥。")
    notice(p,20,152,"桥下双线铁路　西侧列车向北行驶，东侧向南。可以走到玻璃板上观看。")
    p.lane(3,(7,33),(7,36),(15,36),(15,154),(7,154),(7,158))
    p.lane(2,(11,39),(14,39))
    p.lane(2,(20,153),(16,153))
    for y in (48,61,81,96,108,126,143):
        p.lane(2,(9,y),(22,y))
    p.linking([(7,33),(11,39),(15,46),(9,48),(21,61),(15,76),(21,81),(15,96),
               (10,108),(21,126),(10,143),(20,153),(15,154),(7,158)])
    p.depth.append(railway)
    medallion(p,7,32,"up")
    medallion(p,7,159,"down")
