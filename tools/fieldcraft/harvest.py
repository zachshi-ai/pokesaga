"""The terraced fields have a footpath to the north court, a return
path along the old millpond and a one-way shortcut around the dam.
The two courtyards are framed by pasture fences, not tree walls.
"""
from PIL import ImageDraw
from .districts import notice,local,support,retire,shop,rail
from .east_unova import neighbors
from .habitation import each,init,exhibit,PALETTES,trim_room,carpet,furnish,footprints,doormat
from .pastures import grove,patch,bale,timber
from .pinwheel import guide_stakes
from .plan import cells
from .promenades import stairs
from .relic import start
from .riverways import mark
from .tiles import speckle
from .trailers import streams
from .karst import snug

INK="#503d38"
STONE="#92816b"
LIGHT="#ffe790"
RUSSET="#ad543d"
DARK="#693b3b"


def pavilion(pic,x,y):
    """Open-sided wooden oratory, with a rope, paper streamers and
    two baskets on a stone plinth. The front is an inspectable shelf."""
    d=ImageDraw.Draw(pic)
    u=x*16+8
    v=y*16+15
    def r(l,t,h,b,c,o=None):d.rectangle((u+l,v+t,u+h,v+b),fill=c,outline=o)
    def line(a,b,c,e,col,w=1):d.line((u+a,v+b,u+c,v+e),fill=col,width=w)
    for k in [-1,1]:
        a=k*31
        r(a-5,-22,a+5,-3,STONE,INK)
        r(a-6,-19,a+6,-10,"#ed9157",INK)
        r(a-3,-18,a+3,-12,LIGHT)
        r(a-7,-21,a+7,-19,"#5e7561",INK)
        r(a-4,-23,a+4,-21,"#c7d495",INK)
    r(-23,-7,23,0,STONE,INK)
    r(-21,-9,21,-6,"#ddc597",INK)
    r(-19,-40,19,-10,DARK,INK)
    for a in range(-14,15,5):
        r(a,-28,a+2,-13,"#a96343")
    for a in [-19,16]:
        r(a,-35,a+3,-9,RUSSET,INK)
        r(a,-29,a+1,-11,"#ef9457")
    r(-19,-14,19,-11,"#e1a161",INK)
    r(-11,-12,11,-4,"#98603d",INK)
    for a in range(-9,11,4):
        r(a,-10,a+1,-6,"#ffcb69")
    for a in [-14,14]:
        d.ellipse((u+a-4,v-16,u+a+4,v-11),fill="#f7bc5c",outline=INK)
        d.ellipse((u+a-3,v-19,u+a+2,v-15),fill="#e96a4e",outline=DARK)
    for k in [-1,1]:
        line(0,-24,k*19,-29,INK,4)
        line(0,-24,k*19,-29,LIGHT,2)
        for i in (4,11):line(k*i,-24-i//4,k*i-1,-21-i//4,"#fff5ce",2)
    for a,b,c in [(-31,-35,"#3d594f"),(-27,-40,"#598966"),(-22,-45,"#93b364"),(-16,-50,"#75a65e")]:
        r(a,b,-a,b+7,c,INK)
        r(a+1,b+1,-a-1,b+2,"#cdda81")
        for j in range(a+4,-a,5):line(j,b+3,j-1,b+6,"#486846")
    for a in [-27,27]:r(a-4,-38,a+4,-32,LIGHT,INK)
    r(-9,-54,9,-49,DARK,INK)
    r(-8,-53,8,-52,LIGHT)
    r(-5,-37,5,-27,RUSSET,INK)
    line(0,-35,0,-29,LIGHT,2)
    line(-3,-33,3,-33,LIGHT,2)


def furrows(pic,l,t,r,b,crop):
    # Small plots share the same irrigation cut. Blossoms, ears of grain
    # and leaf crops stay in their own beds instead of acting as texture.
    d=ImageDraw.Draw(pic)
    u=l*16;v=t*16;end=(r+1)*16-1;bottom=(b+1)*16-1
    d.rounded_rectangle((u,v,end,bottom),4,fill="#ad7447",outline="#77543c")
    d.line((u+2,v+2,end-2,v+2),fill="#f7c36a")
    if crop==0 and end-u>62:
        d.line((u+4,v+4,end-4,v+4),fill="#795744",width=5)
        d.line((u+3,v+3,end-3,v+3),fill="#469b9a",width=3)
        for j in range(u+5,end-8,13):
            d.line((j,v+2,j+5,v+2),fill="#b5eacf")
    for y in range(v+(14 if crop==0 and end-u>62 else 10),bottom,8):
        d.line((u+2,y+1,end-2,y+1),fill="#804638",width=2)
        d.line((u+3,y+3,end-3,y+3),fill="#da9757")
        for x in range(u+5,end-2,8):
            k=speckle(x,y,crop)
            if k%20==0:continue
            if crop==0:
                for j in [-2,1,3]:
                    h=(k+j)%3
                    d.line((x,y,x+j,y-6-h),fill="#715b2b",width=2)
                    d.line((x+j-1,y-6-h,x+j,y-2),fill=("#f1b93f","#e2a542","#ffcd4d")[k%3],width=2)
                    d.point((x+j-1,y-6-h),fill="#ffff97")
            else:
                d.ellipse((x-4,y-6,x+3,y),fill="#579847",outline="#497343")
                d.line((x-3,y-3,x-1,y-5,x+1,y-3),fill="#c7e06e",width=2)
                if crop==2 and k%4:d.ellipse((x-2,y-3,x+2,y),fill="#ee6a43",outline="#963a38")


@each([376])
def rural(p):
    retire(p,"dea56b")
    p.land.fill("lawn")
    later=p.region=="b2"
    # The original first encounter had a staging position above the
    # canopy. Keep both events next to the same shrine, off the stairs.
    start(p,(51,50),[(27,20),(25,19),(25,23),(24,13),(21,13),(24,15)])
    water=p.wet.copy()
    land=p.dry.copy()
    mark(land,True,(10,29,20,30),(13,30,15,41),(14,41,15,46),(14,46,21,47),
         (18,26,22,29),(21,18,23,26),(18,13,26,15),(23,16,23,18),(23,18,27,21),
         (26,11,33,13),(28,9,39,10),(39,10,40,16),(39,15,43,17),(45,16,50,17),
         (49,17,50,22),(44,21,50,22),(44,23,46,30),(40,30,46,31),(40,31,43,40),
         (13,40,43,41),(18,37,22,39),(29,35,31,40),(30,35,42,35),(32,32,40,33),
         (40,41,43,48),(43,42,52,43),(51,43,52,51),(46,50,53,53),(47,47,52,48),
         (34,47,42,48),(41,48,42,52),(33,51,41,52),(23,51,32,52),(23,49,26,50))
    # Reopen a break on the upper irrigation walk, not a bridge across
    # the shrine pond. The shore path and the water are distinct.
    mark(land,True,(40,16,50,17),(36,46,36,46),(14,12,18,14),(20,15,24,17),
         (14,15,15,19),(15,20,20,21),(26,12,31,14),(20,26,22,30),(16,37,21,40))
    plots=[(16,43,22,44,0),(25,34,27,38,2),(32,36,38,38,0),(32,27,38,30,1),
           (17,33,20,35,1),(44,44,49,45,2),(24,31,30,32,0),(40,24,42,28,0),
           (16,9,19,10,0),(25,9,27,10,0),(26,22,28,24,2)]
    clear=[(19,9,25,12),(20,13,25,17),(33,43,39,46),(33,49,35,49),
           (37,42,39,43),(43,41,49,41),(48,54,52,54),(13,29,20,29),
           (25,33,27,33),(32,39,38,39),(44,46,49,46),(16,45,21,45),
           (16,16,19,17),(24,16,27,17),(16,32,19,32),(10,32,12,32),
           (49,41,50,41),(19,11,25,12),(43,29,43,29)]
    for rect in clear+[row[:4] for row in plots]:mark(land,False,rect)
    mark(land,True,(12,29,12,31),(13,32,15,33),(20,13,23,17),(24,13,26,15),(36,46,36,46),(50,54,50,54),(13,29,20,29),
         (29,27,31,30),(24,22,25,23),(41,29,42,29),(27,12,30,14),
         (23,30,23,39),(21,30,21,31),(23,33,23,33),(32,34,32,35))
    marks=[(50,45,"up"),(40,42,"left"),(16,39,"left"),(12,31,"up"),(20,28,"up")]
    for x,y,_ in marks:land[y,x]=True
    for x,y in p.reserved|p.arrivals:
        if p.inside((x,y)):land[y,x]=True
    for l,t,r,b,_ in plots:
        assert not (water[t:b+1,l:r+1]|land[t:b+1,l:r+1]).any(),(p.id,l,t,sorted(cells(l,t,r,b)&p.reserved))
    grove(p,land,water,grass=[(10,23,14,26),(14,19,19,22),(15,22,19,25),(16,25,19,27),
        (24,25,29,27),(25,27,31,30),(23,28,26,30),(38,36,41,39),
        (15,36,19,38),(18,36,22,39),(44,30,47,33),(42,31,47,32),(45,22,49,22),
        (40,18,43,22),(40,15,42,16),(46,49,48,51),(18,48,20,50)],
        deep=[(9,25,13,26),(14,17,17,20),(15,20,18,22),(27,28,30,29),
              (45,22,47,23),(40,20,41,22),(17,37,19,38)],
        hardscape=clear+[row[:4]for row in plots])
    p.rural=True
    snug(p)
    p.art["field_framing"]={"zoom":1.58,"views":[[22,14,8,6,61]]}
    streams(p)
    p.lane(2,(50,53),(51,50),(51,42),(41,42),(41,40),(13,40),(13,29),(21,29),(21,16))
    p.lane(2,(41,42),(41,47),(36,47))
    p.lane(2,(14,40),(14,46),(20,46),(20,51))
    p.lane(2,(24,51),(41,51),(41,48))
    p.lane(2,(41,40),(41,30),(44,30),(44,24))
    p.lane(2,(49,21),(49,16),(39,16),(39,9),(28,9),(28,13),(24,13))
    p.lane(2,(29,40),(29,35))
    p.lane(1,(21,30),(21,32),(23,32),(23,39))
    p.lane(1,(30,35),(40,35),(40,32),(32,32),(32,35))
    p.square("sandstone",(20,13,24,17),(50,52,51,54))
    p.lane(2,(36,46),(36,47))
    p.lane(1,(14,13),(20,13))
    p.bed("rose",(14,12,17,15),(23,18,25,19),(27,17,30,18))
    shop(p,"harvest",36,46,depth=2)
    rail(p,"fence",(16,45,21,45),(32,39,38,39),(44,46,49,46),(25,33,27,33),
         (43,41,50,41),(48,54,49,54),(51,54,52,54))
    support(p,{(37,43),(38,43),(39,43)})
    support(p,cells(20,10,24,12))
    stairs(p,20,23,16,17)
    stairs(p,13,15,32,33)
    def paint(pic):
        from .bungalows import brickwork
        for l,t,r,b in [(16,16,19,17),(24,16,27,17),(16,32,19,32),(10,32,12,32)]:
            brickwork(pic,(l*16,t*16,(r+1)*16-1,(b+1)*16-1),"#d6b38b")
        for plot in plots:furrows(pic,*plot)
        bale(ImageDraw.Draw(pic),37,43,3)
        pavilion(pic,22,12)
        timber(pic,50,54,True)
    p.depth.append(paint)
    p.arrow(50,54,"down")
    guide_stakes(p,*marks)
    p.bed("mix",(46,52,49,53),(52,50,54,52),(37,47,39,48),(34,47,35,48),
          (28,37,28,39),(15,30,18,31),(17,14,20,15),(24,14,26,16),(27,20,28,22))
    p.bed("iris",(39,31,40,34),(43,34,45,36),(33,47,35,48),(24,49,28,52),
          (15,46,16,47),(26,12,28,14),(36,9,38,11),(48,16,51,18))
    notice(p,49,52,"丰收之祠　沿木桩往北，经过田舍往西走。沿稻田尽头的石阶上山，神祠就在北边。")
    notice(p,39,46,"守田人的家　门前小路往西通下池。池边的土坎只能往东跳。")
    notice(p,16,31,"上山请往东转，上坡后向北。穿过北池的东岸可以从另一条路下山。")
    for x in range(21,24):
        exhibit(p,x,12,"供桌上放着新收的果实。传说龙卷云和雷电云一同到来时，土地云就会现身。" if not later else
            "神祠的屋檐下悬着一面镜子。带着土地云来请教老人吧。")
    if later:neighbors(p,{(40,20):("种田人","雷雨过后，山脚的稻子又抽穗了。今天我去北池看看水位。")})
    local(p,30,37,"种田人","这片田靠北池灌溉。要去神祠的话，往西出田埂，再沿石阶上去。",57,"right")
    p.linking([(50,53),(51,43),(42,42),(36,47),(42,47),(42,40),(29,40),(14,40),
               (14,30),(21,29),(22,18),(22,14),(28,12),(38,10),(49,17),(50,21),
               (45,25),(41,31),(41,40)])
    p.linking([(14,40),(14,46),(20,47),(21,51)])
    p.linking([(24,51),(31,52),(41,51),(41,47)])
    p.sail((26,13),(34,13),(35,15),(37,12),(38,15),(40,15))
    p.sail((36,47),(30,47),(29,44),(25,45),(30,44),(30,50),(37,50),(41,50))


@each([377])
def home(p):
    p.data["name"]="丰收之祠·守田人的家"
    group=[("books",1,2,2),("chart",5,2,2),("leaf",8,2,1),
           ("bed",7,4),("tea",1,6,2),("leaf",8,7,1)]
    theme=PALETTES[3]
    init(p,(5,8),(0,0,10,11),cells(1,2,8,8)|cells(4,9,6,9),
         wall=footprints(group),anchors=[(4,4),(3,4),(6,4),(6,6),(2,5),(7,8)])
    neighbors(p,{(3,5):("守田人","灌渠的水声一停，我就知道上游蓄满水了。站在门前向西走，就是下池。")})
    exhibit(p,5,2,"表上记着庄稼的轮作顺序。春天种菜，夏天插秧，秋天把最好的谷穗送到北边神祠。")
    def interior(pic):
        d=trim_room(pic,1,2,8,8,theme,windows=[(3,2)])
        carpet(d,(4,5,6,8),theme,2)
        furnish(d,theme,group)
        # The inspected board displays the same three crops as the fields.
        d.rectangle((83,20,108,34),fill="#fff0bb",outline="#806047")
        for i,c in enumerate(("#549758","#daab40","#d45645")):
            u=85+i*8
            d.rectangle((u,22,u+5,26),fill=c)
            d.line((u,29,u+5,29),fill=STONE)
            d.line((u,31,u+3,31),fill=STONE)
        for u in (88,100):d.point((u,21),fill=DARK)
        d.ellipse((22,96,43,103),fill="#9b5f40",outline=INK)
        for u,v,c in [(26,95,"#cd6541"),(32,93,"#e8ad44"),(39,96,"#93b64c"),(31,97,"#ef8553")]:
            d.ellipse((u-3,v-3,u+3,v+3),fill=c,outline=DARK)
            d.line((u-2,v-4,u,v-3),fill="#557543")
            d.point((u-1,v-1),fill="#fff1ad")
        d.line((23,99,41,99),fill="#f3c278",width=2)
        doormat(d,4,9,3,theme)
    p.depth.append(interior)
    p.linking([(4,8),(3,6),(5,3),(6,7),(5,8)])
