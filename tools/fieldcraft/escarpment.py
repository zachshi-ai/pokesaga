"""The last ascent. Each paired corridor has a named landing.
A lower water passage, two old fortifications and a high waterfall."""
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np
from .kalos import (quarter,pin,layout,patch,oval,strip,poly,route,front,marker,rail,
                    signs,resident,seat,outdoor_fixtures,place,threshold,rise,runout,
                    habitat,obstacle,flowers,cascade,cave,outlets)
from .districts import support
from .plan import cells
from .pavillon import doors
from .parfum import connect
from .tiles import speckle
from .calanques import glimmer,rockface,mooring,require
from .karst import chamber
from .fen import walkways,reeds
from .sidings import suspension,stores,pit
from .granite import breakers

U,D,L,R="up","down","left","right"
threshold("victory","league_gate",32,75,D)
threshold("victory","zone_322",32,37,U)
threshold("zone_322","victory",48,79,D)
outlets("zone_322","zone_323",((9,55,L),(57,132,D)),((18,41,U),(68,112,D)))
threshold("zone_322","zone_324",47,40,U)
threshold("zone_324","zone_322",66,82,D)
outlets("zone_323","zone_324",((37,82,U),(30,82,D)),((20,104,U),(9,24,L)),((58,86,U),(50,89,D)))
outlets("zone_324","zone_325",((57,22,U),(31,61,D)),((78,62,R),(43,71,D)))
outlets("zone_325","zone_326",((77,29,U),(13,23,L)),((66,56,U),(9,60,L)),((88,49,U),(15,37,L)))
threshold("zone_326","zone_327",83,42,R)
threshold("zone_327","zone_326",35,47,U)
threshold("zone_327","zone_328",16,64,D)
threshold("zone_328","zone_327",33,84,D)
threshold("zone_328","league",32,13,U)
threshold("league","zone_328",40,103,D)


def tell(p,labels):
    assert len(p.warps)==len(labels)
    for w,text in zip(p.warps,labels):w["kalos_label"]=text


def torch(p,points):
    for q in points:support(p,{q})
    def fire(pic):
        d=ImageDraw.Draw(pic)
        for x,y in points:
            u=x*16+8;v=y*16+14
            # Warm pool of light over the natural rock and the two
            # or three steps ahead. Keep the tiled pixel scale.
            if p.base=="cave":
                yy,xx=np.mgrid[-34:35,-34:35]
                a=np.maximum(0,1.-((xx/34)**2+(yy/29)**2))
                # Keep the water behind the ledge blue even where
                # the warm pool of torchlight reaches across the bank.
                wet=p.wet[(yy+v-17)//16,(xx+u)//16]
                shade=Image.fromarray(np.uint8(11*np.floor(a**2*9)*(~wet)))
                pic.paste("#ffba50",(u-34,v-51,u+35,v+18),shade)
            d.rectangle((u-6,v-15,u+6,v),fill="#736881",outline="#312f46")
            d.rectangle((u-3,v-14,u+3,v-4),fill="#524e68")
            d.line((u-6,v-3,u+6,v-3),fill="#b8abc0")
            d.line((u-6,v-12,u+6,v-12),fill="#e8b471",width=2)
    from .springs import brazier
    for x,y in points:brazier(p,x,y)
    p.depth.append(fire)


@quarter("victory",base="meadow",path="quay")
def guard(p):
    pin(p,spawn=(32,70))
    route(p,3,(32,75),(32,37))
    route(p,2,(32,66),(23,66),(20,63),(20,55),(26,49),(32,49),k="trail")
    route(p,2,(32,60),(41,60),(47,54),(47,45),(43,41),(32,41),k="trail")
    p.square("pavers",(28,38,36,43),(28,48,36,51),(28,58,36,62),(29,69,35,73))
    ground=ndimage.binary_dilation(p.road!="",iterations=2)
    ground|=oval(p,(24,37,46,48),(17,44,37,57),(14,53,35,68),(27,61,40,74),(35,46,51,62))
    ground&=~oval(p,(25,51,28,60),(17,46,21,54),(36,51,41,55),(37,44,43,50),(40,55,42,57))
    ground|=patch(p,(29,39,35,74),(23,42,35,47))
    ground&=patch(p,(13,38,54,74),(32,37,32,37),(32,75,32,75))
    cliff=patch(p,(21,33,44,42),(35,49,42,54))
    layout(p,ground,bank="bank",forest=~(cliff|ground))
    tell(p,("徽章大门","暗河洞口"))
    marker(p,32,75,D,"league_gate")
    runout(p,32,75,D,width=3)
    cave(p,32,37,"zone_322",slope=(8,8,7),theme="iron")
    for y in (44,54,64):rise(p,31,y,33,y+1,3 if y==44 else 5,5)
    for y in (41,51,62,69):
        torch(p,[(29,y),(35,y)])
    rail(p,"iron",(27,46,30,46),(34,46,37,46),(27,56,30,56),(34,56,37,56),
         (27,66,30,66),(34,66,37,66),(30,72,30,74),(34,72,34,74))
    rail(p,"white",(22,55,22,61),(40,44,42,44),(45,49,45,53),(38,58,41,58))
    outdoor_fixtures(p,trees=[(19,55),(24,57),(24,61),(26,50),(24,45),(40,40),
        (46,43),(42,53),(39,60),(23,63),(37,68)],seats=[(25,68),(48,49)])
    p.bed("iris",(22,47,27,50),(23,62,26,65),(27,69,28,72),(36,69,37,72))
    p.bed("rose",(44,46,46,50),(36,52,38,53),(26,38,28,42),(36,38,38,42))
    resident(p,34,71,"ranger","巡山员","里面的暗河要用冲浪渡过。看到两盏灯，就知道找对了上山的入口。","left")
    seat(p,25,68,"检验大门已经在身后了。大家又确认了一次行装。")
    signs(p,(30,61,"冠军之路　北边暗河通向第一座吊桥。出口在岩壁上，回程请找向下的石阶。"))
    p.linking([(32,74),(32,60),(32,47),(32,38)])
    p.linking([(32,66),(20,60),(27,44),(32,41),(47,47),(40,60)])


def darkness(p,kind,patches):
    m=patch(p,*patches)&p.dry
    for x,y in p.reserved|p.cover:m[y,x]=False
    if kind=="ambush_shadow":
        # One coherent moving shadow for a group, following a series
        # of adjacent cells. The encounter area is exactly that strip.
        swaths=[]
        for l,t,r,b in patches:
            best=[]
            for y in range(t,b+1):
                line=[]
                for x in range(l,r+1):
                    if m[y,x]:
                        line.append((x,y))
                        if len(line)>len(best):best=list(line)
                    else:line=[]
            if not best:raise ValueError((p.id,"no flight",l,t))
            swaths.append(best)
        p.art["flight_shadows"]=[[line[0][0],line[0][1],len(line)]for line in swaths]
        m.fill(False)
        for line in swaths:
            for x,y in line:m[y,x]=True
    habitat(p,m,kind)
    # The shadow passes over the road, without cutting a green trench in the paving.
    if kind=='ambush_shadow':p.step[m]=False


@quarter("zone_322",base="cave")
def hidden_river(p):
    pin(p,spawn=(48,74),train=[(40,68,"down"),(16,53,"right"),(31,48,"down")])
    near=[(48,79),(48,72),(43,67),(36,67),(32,63)]
    rim=[(48,73),(55,66),(55,58),(51,54),(47,54)]
    far=[(9,55),(21,55),(29,47),(37,47),(42,52)]
    ascent=[(20,55),(16,51),(16,43),(18,41)]
    gap=[(32,47),(39,40),(43,40),(47,44),(47,40)]
    p.treads=(near,rim,far,ascent,gap)
    floor=strip(p,6,*near)|strip(p,5,*rim)|strip(p,6,*far)|strip(p,4,*ascent)|strip(p,5,*gap)
    floor|=oval(p,(38,64,56,75),(25,60,40,70),(49,59,59,69),(44,48,57,59),
         (12,49,25,59),(12,40,21,48),(22,42,38,55),(34,38,49,49),(16,54,32,62))
    floor&=patch(p,(10,37,61,78),(9,55,9,55),(48,79,48,79))
    floor&=~patch(p,(14,36,22,41),(44,36,50,40))
    floor[41,18]=floor[40,47]=True
    river=strip(p,6,(12,65),(23,65),(39,49),(46,49),(49,46),(53,46),(59,40))
    river|=oval(p,(24,56,37,63),(35,50,46,57),(43,45,54,50))
    river|=patch(p,(6,62,20,65),(52,37,60,44))
    river&=~patch(p,(44,37,50,44))
    floor&=~river
    floor&=~oval(p,(24,40,29,46),(12,55,14,59),(18,51,23,53),(25,51,29,53),
                  (29,67,37,71),(48,57,53,65),(17,38,21,40),(38,42,40,44),
                  (54,53,60,56),(47,64,49,70),(49,71,54,72))
    river&=~oval(p,(8,60,14,63),(17,62,19,63),(30,58,31,59),(29,61,31,62),
                  (40,52,41,53),(35,54,36,55),(51,44,53,45),(54,37,58,40),(61,35,64,44))
    river&=~patch(p,(2,57,9,67),(55,32,65,36))
    floor|=patch(p,(32,63,36,67),(14,46,17,47),(47,74,49,75),(46,68,54,70))
    floor&=~river
    grades=[(47,74,49,75,5,5),(15,46,17,47,5,4)]
    rockface(p,floor,*grades)
    layout(p,floor,water=river)
    p.islands=True
    tell(p,("入口台阶","西坡","高桥边","采石间"))
    for x,y,face in [(48,79,D),(9,55,L),(18,41,U),(47,40,U)]:marker(p,x,y,face)
    chamber(p,"slate",{(9,55):True,(18,41):True,(47,40):False},
            flights=[s[:4]for s in grades],glints=glimmer(p,"slate",6))
    p.land[p.wet]="canal"
    stores(p,crystal=[(28,48),(20,50),(42,43),(53,61),(34,68)],ore=[(23,55),(51,58),(41,70)])
    torch(p,[(46,72),(50,72),(31,65),(35,65),(16,43),(20,43)])
    signs(p,(41,66,"河岸　正北靠岸后往西去吊桥。河对岸的东北角还有一间采石洞。"),
          (21,54,"西口通往下层，西北的石阶通往高桥东端。"))
    for x,y in [(53,57),(24,56),(29,45),(44,42),(51,67)]:
        obstacle(p,x,y,"rock",(x,y+1))
        if x<50:p.objects[-1]["street_from"]=[18,42]
    p.sail((48,78),(33,65),(33,60),(30,51),(10,55))
    p.sail((49,70),(54,56),(46,51),(43,48),(47,41),(18,42))


@quarter("zone_323")
def highbridge(p):
    pin(p,spawn=(57,126),train=[(51,119,"left"),(56,105,"down"),(28,114,"left")])
    main=[(57,132),(57,125),(47,115),(47,108),(38,99),(38,88),(37,82)]
    east=[(47,111),(53,105),(62,105),(68,111),(68,112)]
    rim=[(58,105),(58,86)]
    west=[(45,106),(36,115),(26,115),(20,109),(20,104)]
    route(p,3,*main)
    for path in (east,rim,west):route(p,2,*path)
    route(p,2,(62,105),(66,101),(66,94),(61,89),(58,89),k="dirt")
    route(p,2,(26,115),(26,122),(30,126),(40,126),(47,119),(47,114),k="dirt")
    route(p,2,(41,119),(41,125),(46,130),(55,130),(57,128),k="dirt")
    p.plaza("trail",(35,96,45,104),(43,106,52,115),(51,101,62,110),(35,121,46,129))
    land=ndimage.binary_dilation(p.road!="",iterations=2)|oval(p,(15,103,31,117),(21,108,43,129),
          (29,119,57,133),(42,102,57,121),(33,84,46,104),(49,100,71,113),(51,85,69,107))
    land&=~oval(p,(25,109,29,113),(28,118,36,123),(45,119,48,123),(60,93,64,100))
    land&=patch(p,(11,83,72,131),(37,82,37,82),(57,132,57,132))
    land|=patch(p,(18,104,23,108),(34,82,40,93),(55,85,61,90),(66,107,70,111))
    land&=~patch(p,(26,93,33,105),(42,82,54,97),(52,80,64,85),(56,128,63,132),(66,112,71,117))
    land|=patch(p,(37,89,58,93))
    land[112,68]=land[132,57]=True
    land|=patch(p,(55,126,59,131))
    land&=~patch(p,(42,82,54,88),(42,94,54,98))
    ravine=patch(p,(30,86,61,101))
    layout(p,land,bank="bank",forest=~(land|ravine|patch(p,(13,99,26,110),(30,78,46,88),(50,82,65,88))))
    tell(p,("暗河西口","暗河北口","岩廊","暗室","石窟南缘"))
    for x,y in [(57,132),(68,112)]:marker(p,x,y,D)
    for x,y,name in [(37,82,"zone_324"),(20,104,"zone_324"),(58,86,"zone_324")]:
        cave(p,x,y,name,theme="iron")
    gorge(p,42,94,54,98)
    gorge(p,42,84,54,88)
    sluice(p)
    suspension(p,40,90,56,92)
    rise(p,46,110,48,111,4,5,"grass")
    rise(p,56,127,58,128,1,1,"rock")
    rise(p,57,98,59,99,4,3,"rock")
    rail(p,"fence",(26,116,30,116),(27,124,28,124),(30,128,38,128),(35,116,38,116),
         (44,114,44,117),(50,126,53,126),(52,122,54,122),(65,108,65,110),(63,93,63,97),
         (35,89,35,96),(52,103,55,103),(33,109,36,109),(21,111,22,111))
    outdoor_fixtures(p,trees=[(23,107),(27,114),(33,111),(31,124),(37,122),(43,122),
         (53,124),(49,119),(55,116),(63,109),(67,103),(61,100),(40,85),(57,94),(29,112),(39,115),(36,120),(23,112),(66,107),(56,112)])
    signs(p,(55,121,"沿山路向北。西面的小径通往一座封闭石室，通往遗迹的主路在北面。"),
         (41,101,"过吊桥到东边是石窟南缘，直走是岩廊。"))
    p.data["physics"].pop("wild_any",None)
    darkness(p,"ambush_shadow",[(35,95,39,97),(25,113,26,115),(43,123,45,125),
        (55,104,57,106),(65,97,67,99),(47,117,49,118),(34,110,36,111)])
    p.linking([(57,131),(47,115),(38,99),(37,83),(40,91),(58,91),(58,87),(68,111)])
    p.linking([(57,131),(41,125),(27,121),(20,105),(26,115),(47,108),(38,91)])


def gorge(p,l,t,r,b):
    """Vertical facets on the far side of a bridge, with depth below it."""
    def walls(pic):
        d=ImageDraw.Draw(pic)
        flank=p.cover|p.ports|p.support
        for x in range(l,r+1):
            for j in range(t,b+1):
                if p.dry[j,x] or p.wet[j,x] or (x,j) in flank:continue
                n=speckle(x,j,12)
                low=j-t
                shade="#51394a" if low<2 else "#392d43"
                mid="#885450" if low<2 else "#603d48"
                light="#bc785a" if low<2 else "#85534f"
                u=x*16;v=j*16
                d.rectangle((u,v,u+15,v+15),fill=shade)
                for a in [u,u+8]:
                    d.polygon([(a,v),(a+6,v),(a+7,v+13),(a+3,v+16),(a+1,v+10)],fill=mid)
                    d.line((a+1,v,a+2,v+6+n%7),fill=light,width=2)
                    if not low:
                        d.polygon([(a,v),(a+7,v),(a+6,v+3),(a+2,v+5)],fill="#abce62")
                    if low==b-t:
                        d.line((a,v+14,a+3,v+13-n%3,a+7,v+15),fill="#291f34",width=3)


        # The narrow stream continues out of sight under the deck.
        d=ImageDraw.Draw(pic)
        for y in range(t*16,(b+1)*16):
            bend=int(7*np.sin(y*.052))
            left=(l+3)*16+int(7*np.sin(y*.09))+bend
            right=(r-3)*16+int(5*np.sin(y*.13))+bend
            h=speckle(l,y,97)
            for edge,c in [(8,"#423147"),(5,"#424566"),(3,"#467598"),(1,"#629ebb"),(0,"#497da6")]:
                d.line((left-edge,y,right+edge,y),fill=c)
            if h%6==1:
                x=left+h%(right-left-15)
                d.line((x,y,x+7,y),fill="#8fd5d6")
            if y//4%2==0:
                d.point((left-2,y),fill="#acdee2")
                d.point((right+2,y),fill="#acdee2")

    p.depth.append(walls)

def sluice(p):
    def draw(pic):
        d=ImageDraw.Draw(pic)
        a=48*16
        # Rock spring recessed in the north wall.
        for rad,c in ((65,"#59424d"),(61,"#96604e"),(55,"#b88456"),(51,"#4b3543"),(46,"#342735")):
            d.pieslice((a-rad,1356-rad//3,a+rad,1356+rad//3),180,360,fill=c)
        for x in range(-45,46):
            n=speckle(x//3,62,23)
            h=1356-12+abs(x)//4
            d.line((a+x,h,a+x,1368),fill=("#72ccdf","#5393bf","#569ac8","#4592c5")[n%4])
            d.line((a+x,h+1,a+x,h+4+n%6),fill="#afdee7")
            d.line((a+x,1367-n%4,a+x,1371+n%4),fill=("#e5faf7","#92cde6")[n%2])
        # An overtopping lip goes behind the near bank. Vary the rock
        # profile on each side, with no rectangle cut off against the lawn.
        for x in range(a-57,a+59):
            n=speckle(x//2,111,83)
            y=1552+round((x-a)**2*.0009)+n%3
            d.line((x,y,x,1584),fill=("#35537b","#48779e","#5687ae")[n%3])
            d.line((x,y,x,y+2+n%3),fill=("#96ccea","#c9e9ed")[n%2])
        for y in (1343,1585):
            for x in range(42*16,55*16):
                n=speckle(x//5,y,43)
                b=y+n%4+(-1 if y==1343 else -5)+round(3*np.sin(x*.13))
                if y==1343 and abs(x-a)<61:continue
                d.line((x,b-3,x,y+3),fill="#3f633c")
                d.line((x,b-6,x,b-3),fill="#5c964e")
                d.line((x,b-6,x,b-5),fill="#acc557")
        for x in (42,53,54):
            for y in (86,95,97):
                for i in range(3):
                    u=x*16+(i*4)%14;v=y*16-2
                    d.line((u,v,u,v+8+i*3),fill="#486438",width=2)
                    d.line((u-2,v+4+i*3,u+2,v+3+i*3),fill="#83a853",width=2)
        d.rectangle((43*16,1504,54*16,1507),fill="#283d5a")
    p.depth.append(draw)


@quarter("zone_324",base="cave")
def vaults(p):
    pin(p,spawn=(30,77),train=[(22,61,"right"),(43,44,"down"),(69,60,"left")],side9=(23,15))
    main=[(30,82),(30,71),(24,65),(24,58),(35,47),(45,47),(54,38),(54,30),(57,27),(57,22)]
    western=[(29,53),(29,42),(35,36),(42,36),(49,43)]
    lower=[(50,89),(50,78),(56,72),(56,66),(51,61),(45,61),(39,55),(39,47)]
    notch=[(66,82),(66,74),(62,70),(56,70)]
    eastern=[(56,68),(64,60),(66,60),(74,62),(78,62)]
    stair=[(57,67),(48,76),(38,76),(33,71),(27,71)]
    cavelet=[(9,24),(14,24),(19,19),(23,19),(23,16)]
    rim=[(14,24),(19,29),(25,29),(29,25),(24,20)]
    spur=[(58,66),(58,57),(54,53),(54,39)]
    ways=[(6,main),(4,western),(5,lower),(5,notch),(5,eastern),(4,stair),(4,cavelet),(4,rim),(5,spur)]
    flights=[(29,73,31,75,6,5),(23,59,25,60,4,5),(28,45,30,46,3,5),
             (53,34,55,35,6,5),(65,76,67,77,4,5),(49,82,51,83,3,3),(53,49,55,50,4,4)]
    pit(p,"copper",ways,[(26,71,36,80),(19,54,29,66),(26,47,37,56),(24,36,36,46),
               (33,33,46,40),(35,42,48,54),(43,37,54,47),(51,23,61,32),(36,54,44,62),
               (12,18,25,28),(18,23,31,31),(31,70,42,79),(45,70,54,80),
               (50,56,62,71),(56,57,74,65),(61,68,70,80),(45,50,58,61)],
          {(66,82,D):False,(30,82,D):False,(9,24,L):False,(50,89,D):False,
           (57,22,U):True,(78,62,R):True},flights=flights,drops=[(23,15)],
          rock=[(21,56),(47,40),(56,29),(51,57),(66,59),(52,73)],
          mounds=[(30,67,32,70),(23,63,25,64),(28,40,31,42),(38,37,39,39),(43,47,46,49),
                  (53,30,54,31),(46,57,49,58),(56,63,57,65),(66,73,68,75),
                  (36,73,38,76),(16,21,18,22),(24,27,26,30)],
          ore=[(18,27),(26,22),(36,44),(25,50),(41,52),(51,63),(58,68),
               (54,38),(66,71),(32,77)],crystal=[(26,62),(30,48),(29,39),(39,34),
               (40,48),(55,24),(55,52),(69,59),(54,70),(37,78)],separate=True)
    tell(p,("暗河采石间","高桥","西道暗室","南缘","遗迹正门","遗迹侧道"))
    for o in p.objects:
        if o.get("at")==[23,16]:o["street_from"]=[10,24]
    torch(p,[(28,78),(32,78),(55,26),(59,26),(74,60),(74,64)])
    signs(p,(28,71,"岩廊　循阶梯往北到遗迹。东南的矿坑绕过去也通。"),
          (41,46,"西面是矿工巡视的环路。正东能上山，东南通往遗迹侧道。"),
          (16,26,"死胡同。一道细缝后好像有什么东西。"))
    p.linking([(30,81),(24,64),(29,50),(30,39),(45,47),(54,36),(57,23)])
    p.linking([(50,88),(50,78),(56,69),(66,79),(66,60),(77,62),(57,57),(40,47),(57,23)])
    p.linking([(10,24),(24,28),(23,17),(12,24)])


def sentries(p,x,y,length):
    """Broken colonnades. Supports occupy the bottom row alone."""
    for i in range(length):
        at=x+i*3
        support(p,{(at,y),(at+1,y)})
    def pillars(pic):
        d=ImageDraw.Draw(pic)
        for i in range(length):
            a=x*16+i*48+16;b=y*16+13
            hh=(49,27,18,39,55)[(x+y+i)%5]
            d.ellipse((a-18,b-7,a+18,b+2),fill="#687759")
            d.rectangle((a-11,b-hh,a+11,b-5),fill="#bbaa89",outline="#5a5056",width=2)
            for j in (-8,-3,3,7):
                d.line((a+j,b-hh+2,a+j,b-7),fill="#877360",width=2)
                d.line((a+j-1,b-hh+4,a+j-1,b-8),fill="#e3d4aa",width=2)
            for v in (b-hh,b-7):
                d.rectangle((a-13,v-2,a+13,v+4),fill="#cabc9c",outline="#574e53",width=2)
                d.line((a-10,v,a+11,v),fill="#f1e4c8")
            d.line((a-11,b-hh-3,a-4,b-hh-4,a+3,b-hh-3),fill="#7b9f46",width=3)
            for k in range(3):
                u=a-9+k*4
                d.line((u,b-hh,u+1,b-hh+4+(i+k)%4*3),fill="#59703c",width=2)
            if i%2:d.line((a+1,b-5,a-3,b-10,a+1,b-12,a-1,b-16),fill="#565355")
    p.depth.append(pillars)


@quarter("zone_325",base="meadow")
def citadel(p):
    pin(p,spawn=(32,56),meet=[(56,49)],
        train=[(35,43,"left"),(48,60,"down"),(80,44,"left")])
    route(p,3,(31,61),(31,49),(77,49),(77,29))
    route(p,3,(43,71),(43,62),(48,62),(48,49))
    route(p,2,(34,49),(34,39),(39,34),(45,34),(51,40),(51,50),k="dirt")
    route(p,2,(43,64),(36,64),(30,70),(22,70),(17,65),(17,56),(23,50),(31,50),k="dirt")
    route(p,2,(62,49),(62,56),(66,60),(70,60),(75,55),(75,48))
    route(p,2,(66,60),(66,56))
    route(p,2,(77,48),(80,51),(88,51),(88,49))
    route(p,2,(77,42),(86,42),(93,49),(93,54),(90,57),(83,57),(77,51),k="dirt")
    route(p,2,(62,48),(62,40),(68,34),(77,34))
    p.square("sandstone",(28,47,51,51),(61,47,79,51),(69,46,75,49),(24,48,32,50),(75,33,79,50),
             (64,57,69,60),(85,50,90,53),(39,61,46,65))
    p.plaza("sandstone",(30,42,41,54),(42,44,53,54),(66,42,78,53))
    ground=oval(p,(16,43,46,55),(12,49,32,73),(18,60,37,74),(29,56,50,70),(40,47,53,64),
                (25,34,45,53),(35,30,52,45),(40,38,52,55),(58,29,84,48),(58,40,81,63),
                (66,26,83,43),(78,38,96,59))
    ground&=~oval(p,(24,53,27,59),(22,59,30,67),(33,52,40,61),(38,39,46,46),
                 (41,56,45,59),(65,38,71,43),(79,52,86,55),(80,43,84,49))
    ground|=ndimage.binary_dilation(p.road!="",iterations=2)
    ground&=patch(p,(10,30,98,70),(43,71,43,71),(77,29,77,29),(20,70,34,73))
    ground&=~patch(p,(28,61,33,64),(37,66,42,74),(44,68,52,74),(53,23,59,72))
    ground|=patch(p,(49,47,62,51),(30,52,32,60),(42,66,44,70),(43,71,43,71))
    ground[61,31]=True
    fissure=patch(p,(53,37,59,60))
    bank=patch(p,(69,23,85,34),(82,42,93,50),(60,47,71,56))
    layout(p,ground,bank="bank",forest=~(ground|fissure|bank))
    p.road[~p.dry]=""
    tell(p,("岩廊","遗迹侧道","北峰","林道","石桥"))
    for x,y in [(31,61),(43,71)]:marker(p,x,y,D)
    for x,y in [(77,29),(66,56),(88,49)]:cave(p,x,y,"zone_326",theme="iron")
    for w in p.warps:
        if w["to"]["map"]=="kalos_zone_326":
            w["to"].update(kalos_requires=["k_road_rival"],kalos_denied="先和遗迹桥上的伙伴做个约定吧。")
    walkways(p,(51,47,61,51),k="quay",style="iron")
    trench(p,53,38,59,45)
    trench(p,53,53,59,59)
    wall_ferns(p)
    rise(p,76,36,78,37,7,4)
    rise(p,42,66,44,67,2,2)
    rise(p,30,53,32,54,4,6)
    sentries(p,30,46,3)
    sentries(p,39,38,3)
    sentries(p,26,68,2)
    sentries(p,45,52,2)
    sentries(p,69,45,3)
    sentries(p,82,41,3)
    sentries(p,71,32,2)
    rail(p,"iron",(36,52,41,52),(39,47,44,47),(64,39,68,39),(81,47,83,47),
         (50,55,50,57),(37,64,41,64),(65,62,69,62),(67,35,72,35))
    rail(p,"fence",(18,61,21,61),(27,47,28,47),(21,68,23,68),(33,37,37,37),
         (46,58,46,60),(91,51,91,55),(85,55,89,55))
    outdoor_fixtures(p,trees=[(17,53),(23,55),(22,53),(21,56),(18,63),(24,67),(33,59),(32,40),(30,42),(34,44),(44,36),(50,44),
        (43,57),(82,54),(78,57),(92,45),(66,31),(64,33),(61,38),(72,40)],seats=[(24,52),(49,46)])
    signs(p,(33,56,"遗迹庭院　从石桥过峡谷。沿着石柱一直上坡，便是北峰。"),
        (80,50,"西南是林道，东北有座石桥。两条路最后都能通往山顶。"))
    seat(p,24,52,"歇脚的时候，山风从破损的石柱间穿过。")
    resident(p,45,60,"nurse","巡山医护","北面的桥边和西边的山路有长椅。坐下歇一会儿，伙伴们就能恢复精神。","right")
    seat(p,49,46,"把擦伤包扎起来，再喝点水。伙伴们恢复了精神。")
    p.bed("rose",(24,47,29,48),(29,42,32,44),(34,39,36,41),(35,53,42,55),(39,60,42,62),
           (74,41,76,45),(72,35,75,36),(90,50,92,53))
    p.bed("iris",(18,63,23,68),(31,55,34,56),(49,57,51,62),(80,33,83,37),(83,58,88,61))
    p.data["physics"].pop("wild_any",None)
    darkness(p,"ambush_shadow",[(34,41,37,42),(19,60,23,61),(42,50,45,51),
         (69,48,72,49),(72,37,75,39),(90,55,92,57)])
    p.linking([(31,60),(31,49),(39,34),(49,48),(55,49),(60,49),(77,49),(77,30)])
    p.linking([(43,70),(23,70),(17,61),(31,49),(60,49),(66,57),(76,51),(88,50)])


def trench(p,l,t,r,b):
    def abyss(pic):
        d=ImageDraw.Draw(pic)
        for x in range(l,r+1):
            for y in range(t,b+1):
                if not p.fixed[y,x] or (x,y) in p.cover|p.support:continue
                u=x*16;v=y*16
                deep=min(x-l,r-x)
                tone=["#754e4d","#543c47","#332838","#201e2f"][min(deep,3)]
                d.rectangle((u,v,u+15,v+15),fill=tone)
                for k in (0,7):
                    m=speckle(x+k,y,17)
                    d.line((u+k,v+1,u+k+2,v+9+m%6),fill=["#bd855f","#896052","#583d4e","#322a40"][min(deep,3)],width=3)
                if y==t and t<49 or y==b and t>49:
                    d.ellipse((u-6,v-7,u+13,v+10),fill="#497643",outline="#3d663a")
                    d.arc((u-6,v-7,u+13,v+10),180,330,fill="#839e42",width=3)
    p.depth.append(abyss)


def wall_ferns(p):
    """Vines hang over a ragged, narrowing lip above the dark cleft."""
    def leaves(pic):
        d=ImageDraw.Draw(pic)
        for edge,side in [(53,1),(60,-1)]:
            for top,base in [(38,46),(53,60)]:
                for v in range(top*16,base*16):
                    n=speckle(v//8,edge,11)
                    lip=int(3*np.cos(v*.17))+9+n%6
                    u=edge*16
                    for j in range(lip):
                        c=("#c49d70","#a37955","#704a40","#4b3e47")[min(3,j*4//lip)]
                        d.point((u+j*side,v),fill=c)
                    if n%5 and v%14==5:
                        a=u+side*(lip-2)
                        d.line((a,v-8,a,v+6),fill="#496338",width=2)
                        for k in range(3):
                            d.line((a-side*4,v-7+k*4,a,v-5+k*4,a+3*side,v-8+k*4),fill="#749443",width=2)
        for j in (38*16,59*16):
            for x in range(53*16,60*16):
                m=speckle(x//6,j,711)
                delta=round(4*np.sin(.08*x))+m%5
                t=j+delta-5 if j<800 else j+delta
                d.line((x,t-6,x,t+5),fill="#47804c")
                d.line((x,t-8,x,t-4),fill="#8eb94d")
                d.point((x,t-8),fill="#bcce6b")
            for i in range(7):
                u=53*16+7+i*16;v=j+speckle(i,9,21)%5
                d.line((u-2,v-5,u,v,u+2,v-4),fill="#426438",width=2)
    p.depth.append(leaves)



@quarter("zone_326",base="cave")
def confluence(p):
    pin(p,spawn=(19,59),train=[(42,30,"down"),(62,44,"left"),(32,57,"right")])
    north=[(13,23),(24,23),(31,30),(31,35),(41,35),(48,28),(54,28)]
    notch=[(15,37),(21,37),(28,44),(37,44),(37,35)]
    low=[(9,60),(23,60),(29,54),(38,54),(43,49),(45,49)]
    center=[(37,44),(41,44),(46,49),(49,49),(55,43),(55,28)]
    walk=[(45,49),(45,59),(51,65),(56,65),(61,60),(61,53),(66,48)]
    vault=[(55,42),(59,46),(67,46),(71,42),(83,42)]
    bypass=[(55,28),(62,28),(68,34),(70,34),(75,39),(75,42)]
    skirt=[(23,60),(30,67),(36,67),(40,63),(40,52)]
    east=[(61,58),(71,58),(78,51),(78,42)]
    flights=[(30,31,32,32,3,5),(36,39,38,40,4,4),(44,55,46,56,4,3),
             (54,32,56,34,5,5),(60,53,62,54,4,5),(77,47,79,48,4,4)]
    pit(p,"iron",[(6,north),(5,notch),(6,low),(6,center),(5,walk),(6,vault),
                    (4,bypass),(4,skirt),(4,east)],
        [(15,19,28,27),(24,26,34,36),(30,32,44,38),(17,33,25,40),(29,41,44,47),
         (37,26,51,37),(49,21,63,31),(59,24,68,34),(68,32,78,40),(50,36,60,45),
         (43,43,55,54),(55,42,69,50),(68,38,82,45),(12,56,25,65),(22,50,38,60),
         (35,49,44,58),(28,61,41,70),(44,57,57,67),(49,60,63,69),(57,54,74,63),
         (71,48,82,57)],
        {(13,23,L):False,(15,37,L):False,(9,60,L):False,(83,42,R):True},
        flights=flights,rock=[(28,45),(32,34),(48,26),(55,41),(68,34),(36,65),(63,57)],
        mounds=[(20,22,22,25),(38,33,40,36),(21,35,23,38),(32,43,34,44),
                (18,59,21,61),(30,54,33,55),(33,65,36,67),(46,47,47,50),
                (51,29,53,30),(64,45,65,48),(72,40,73,42),(69,56,72,58),
                (49,61,51,63),(54,39,56,40)],
        ore=[(19,21),(29,34),(24,40),(35,36),(45,34),(58,26),(78,39),(68,43),
             (54,44),(21,62),(32,67),(42,50),(47,61),(59,62),(67,56)],
        crystal=[(26,25),(33,44),(23,58),(38,52),(51,25),(54,37),(61,48),(62,29),
                 (73,36),(80,51),(52,66),(71,60),(37,62)])
    tell(p,("北峰","林道","石桥","泉谷"))
    torch(p,[(35,37),(39,37),(51,48),(53,50),(59,44),(59,48),(76,40),(76,44)])
    signs(p,(31,42,"石桥回程走西侧坡道。北峰和林道分别在西北角和西南角。"),
          (57,46,"泉谷在东。两排火把之间的小道通往山脚的泉水。"),
          (45,52,"向南沿旧矿道绕行，贴着东边的崖壁也能抵达泉谷。"))
    p.linking([(14,23),(31,33),(42,34),(54,28),(55,38),(61,46),(82,42)])
    p.linking([(16,37),(27,43),(37,41),(37,35),(37,43),(46,48),(57,44),(74,42)])
    p.linking([(10,60),(23,60),(34,66),(40,54),(45,57),(53,65),(61,59),(75,54),(78,43),(82,42)])



@quarter("zone_327",base="meadow",path="trail")
def last_spring(p):
    pin(p,spawn=(35,52),train=[(23,54,"right"),(52,61,"up"),(18,57,"right")],side1=(61,55))
    route(p,3,(35,47),(35,56),(21,56),(17,60),(17,62),(16,63),(16,64))
    route(p,2,(35,55),(43,55),(47,59),(60,59),(61,58),(61,56))
    route(p,2,(22,56),(22,50),(27,45),(27,49),(32,54),(35,54),k="dirt")
    route(p,2,(24,56),(29,61),(32,61),(36,57),(36,55))
    route(p,2,(16,61),(14,61),(14,51),(20,45),(26,45),k="dirt")
    route(p,2,(43,55),(43,46),(46,43),(59,43),(65,49),(65,56),(62,59),k="dirt")
    route(p,2,(48,59),(53,64),(57,64),(60,61),(60,59))
    p.square("sandstone",(33,48,37,51),(32,54,38,57),(14,60,20,63),(49,58,55,60),
             (57,54,63,60),(40,54,43,56),(50,42,53,45))
    p.plaza("sandstone",(19,52,25,59))
    ground=oval(p,(9,45,23,64),(17,40,33,55),(24,48,39,65),(13,53,30,65),
                (39,42,57,56),(44,37,63,48),(57,42,71,63),(42,53,65,68))
    ground&=~oval(p,(16,49,19,54),(24,50,30,52),(29,54,32,58),
        (45,46,52,52),(54,58,57,63),(55,45,62,50))
    ground|=ndimage.binary_dilation(p.road!="",iterations=2)
    ground&=~patch(p,(31,40,39,47),(13,64,20,69),(57,48,63,52))
    ground[47,35]=ground[64,16]=True
    spring=strip(p,6,(38,69),(38,61),(41,58),(40,50),(44,39),(48,35))
    spring|=oval(p,(26,63,48,75),(27,68,51,80),(46,48,63,56),(49,44,60,52),(37,48,47,54))
    spring&=~oval(p,(45,67,53,72),(28,61,32,65),(36,73,40,75),
                  (52,48,54,51),(31,74,33,76),(57,53,65,57),(39,63,41,65))
    spring&=~patch(p,(31,41,39,48),(32,46,38,51),(31,54,44,57),(36,56,44,59),(45,53,52,60),
                    (43,39,64,45),(41,45,44,53),(41,60,48,65),(57,52,66,58))
    ground&=~patch(p,(37,52,40,53),(37,60,40,65))
    ground|=patch(p,(32,54,44,58),(34,48,36,54),(58,52,64,60),(15,60,19,63))
    # The two sides of the pool meet the stone parapet. A curved ledge
    # leaves the water accessible from the small beach south of the bridge.
    spring|=patch(p,(38,52,40,53),(38,59,40,63),(37,61,40,66),(52,48,55,51),(45,47,47,51),(36,59,40,63),(37,62,41,66))
    cliff=patch(p,(31,38,38,50),(54,47,64,57),(40,37,55,41))
    layout(p,ground,water=spring,bank="bank",forest=~(cliff|ground|spring))
    p.road[~p.dry]=""
    tell(p,("三岔石室","瀑布石窟"))
    cave(p,35,47,"zone_326",theme="iron")
    marker(p,16,64,D)
    walkways(p,(35,55,43,57),k="quay",style="iron")
    rise(p,16,59,18,60,1,2)
    rise(p,34,52,36,53,2,0)
    sentries(p,58,54,3)
    sentries(p,64,57,2)
    sentries(p,19,53,2)
    rail(p,"iron",(15,54,15,57),(24,51,26,51),(46,56,49,56),(55,45,58,45),
         (51,63,55,63),(16,45,18,45),(28,47,30,47))
    rail(p,"fence",(25,59,26,59),(13,51,13,54),(31,60,32,60),(46,60,48,60),
         (57,41,60,41),(63,52,63,53))
    outdoor_fixtures(p,trees=[(21,50),(17,47),(23,43),(24,62),
        (15,50),(12,58),(51,57),(46,42),(50,40),(67,51),
        (65,61),(52,66)],seats=[(26,62),(58,44)])
    signs(p,(33,55,"泉谷　西南下山坡就是最后的石窟。过桥去东边看断柱。"),
          (54,58,"东崖的石柱上刻着字。『等日影触到裂缝，月光下的宝石便会开眼。』"))
    seat(p,26,62,"泉眼旁吹来清凉的风。")
    seat(p,58,44,"天边传来鸟鸣。伙伴们也安静下来了。")
    p.bed("mix",(16,55,18,57),(20,43,27,44),(24,48,30,51),(32,59,35,64),
             (45,43,49,47),(49,52,52,56),(58,60,63,63))
    p.bed("iris",(12,54,14,60),(21,61,25,62),(28,61,31,63),(49,39,54,41),
          (63,53,67,55),(57,54,60,56),(53,61,57,64))
    p.data["physics"].pop("wild_any",None)
    darkness(p,"ambush_shadow",[(21,56,25,57),(15,49,18,51),(29,59,33,62),(48,58,51,59),
                                   (51,42,56,43),(62,57,65,59)])
    p.linking([(35,48),(35,55),(30,56),(22,56),(17,61),(16,63)])
    p.linking([(14,55),(24,45),(27,48),(35,55),(43,55),(51,59),(61,56),(65,52),
               (55,43),(44,50),(35,55)])
    p.sail((28,61),(33,67),(35,72),(40,68),(39,60))



@quarter("zone_328",base="cave")
def springhead(p):
    pin(p,spawn=(33,80),train=[(38,68,"left"),(18,39,"right"),(34,20,"left")],side8=(53,34))
    south=[(33,84),(33,74),(39,68),(39,65),(33,59),(33,55)]
    south_rim=[(33,73),(28,73),(21,66),(21,60),(25,56),(33,56)]
    landing=[(18,52),(18,42),(23,37),(23,29),(32,20),(32,13)]
    west=[(18,42),(13,37),(13,29),(18,24),(27,24),(32,19)]
    east=[(23,36),(29,36),(34,31),(34,26),(32,24),(32,17)]
    waterway=[(39,65),(45,59),(46,59),(50,55)]
    top=[(53,36),(59,36),(61,38),(61,42),(57,46)]
    p.treads=(south,south_rim,landing,west,east,waterway,top)
    floor=strip(p,6,*south)|strip(p,5,*south_rim)|strip(p,6,*landing)|strip(p,5,*west)
    floor|=strip(p,5,*east)|strip(p,4,*waterway)|strip(p,4,*top)
    floor|=oval(p,(28,72,40,81),(27,65,42,74),(16,57,29,71),(22,52,34,61),
                  (24,57,38,63),(33,59,47,69),(45,54,54,61),(13,43,24,54),
                  (14,33,25,46),(8,28,16,38),(12,22,24,29),(18,26,28,37),
                  (23,32,35,42),(28,18,39,30),(26,13,37,23),(49,31,63,39),(54,35,64,46))
    floor&=~oval(p,(22,60,28,66),(31,66,34,71),(34,57,37,63),(36,69,39,70),
                (15,26,18,34),(25,23,26,28),(25,32,27,34),(29,39,33,44),(32,29,33,33),
                (50,37,54,41),(58,39,59,42),(17,46,19,48))
    floor&=patch(p,(4,14,64,83),(32,13,32,13),(33,84,33,84))
    # Water wraps the upper cave, leaving the players a choice:
    # paddle west to the bright north landing, or climb the chute.
    lower=oval(p,(12,49,36,56),(24,44,47,55),(39,48,58,56),(42,43,56,53))
    lower|=patch(p,(18,49,33,52),(33,48,52,52),(38,46,39,48))
    lower&=~oval(p,(27,47,30,49),(37,53,42,58),(40,46,42,48),
                  (20,54,25,57),(46,54,49,56),(48,51,50,52))
    upper=oval(p,(40,32,55,42),(48,39,57,45))
    upper&=~oval(p,(39,31,45,35),(45,36,46,37),(53,39,57,42))
    upper&=patch(p,(37,29,52,41),(48,39,56,41))
    lower&=patch(p,(6,47,58,60),(26,43,42,47))
    lower|=oval(p,(30,43,38,47))
    water=upper|lower|patch(p,(47,38,51,48))
    water&=~patch(p,(52,31,64,37),(53,38,58,39),(14,47,21,49),(31,55,36,57))
    floor&=~patch(p,(38,21,48,46),(38,41,63,46),(54,47,64,50),(34,36,44,45))
    floor|=patch(p,(20,62,22,63),(32,76,34,77),(31,53,35,59),(16,44,20,49),(17,39,19,44),
                   (52,33,56,37),(54,35,62,38),(12,33,14,34),(22,29,24,32),(30,17,34,26))
    floor&=~water
    grades=[(32,76,34,77,4,5),(20,62,22,63,6,5),(17,44,19,45,5,6),
             (22,30,24,31,4,5),(12,33,14,34,5,3),(31,17,33,18,5,7)]
    rockface(p,floor,*grades)
    layout(p,floor,water=water)
    p.islands=True
    tell(p,("泉谷","联盟正门"))
    marker(p,33,84,D)
    marker(p,32,13,U)
    chamber(p,"slate",{(33,84):False},flights=[r[:4]for r in grades],glints=glimmer(p,"slate",6))
    p.land[p.wet]="canal"
    cascade(p,47,42,51,46)
    stores(p,ore=[(33,72),(26,67),(30,61),(27,57),(44,61),(50,57),(14,38),
                     (25,33),(18,27),(32,26),(53,37),(60,35)],
        crystal=[(37,75),(32,68),(22,58),(41,64),(46,60),(20,47),
                 (29,37),(12,30),(21,25),(35,23),(61,41),(59,37)])
    torch(p,[(31,80),(35,80),(30,56),(36,56),(16,48),(20,48),(22,35),(26,35),
             (30,21),(34,21),(30,15),(34,15)])
    signs(p,(31,59,"出口在西北岸。顺着两岸的火光穿过暗河即可。"),
          (44,57,"东北面隐约有瀑布声。水帘上方有一道裂口。"),
          (21,42,"顺着岩阶上坡，在两座石灯间穿过就是联盟。"))
    p.sail((33,83),(33,73),(40,66),(33,55),(33,51),(18,51),(18,47),(23,29),(32,14))
    p.sail((32,73),(20,65),(24,57),(32,56),(40,50),(49,47))
    # Climbing itself needs A, tested by test_kalos_ascent.
    p.sail((49,41),(53,35))
    p.linking([(18,47),(18,40),(13,32),(20,24),(24,26),(33,26),(32,14)])
