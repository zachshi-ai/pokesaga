"""The mountainside and four levels of Crystal Cave."""
from PIL import ImageDraw
import numpy as np
from scipy import ndimage
from .kalos import (quarter,layout,patch,poly,strip,oval,route,marker,pin,place,signs,rail,
                    resident,woods,front,avenue,outdoor_fixtures,seat,threshold,rise,cave,
                    habitat,obstacle,outlets)
from .calanques import menhir,habitat_ground,glimmer,rockface
from .karst import chamber
from .tiles import speckle

threshold("reflection","11",20,59,"down")
threshold("11","reflection",71,57,"up")
threshold("reflection","shalour",60,44)
# A stair inside the north branch ends at the upper level of B1,
# the south landing actually abuts the south end of the same passage.
outlets("reflection","zone_306",((58,72,"right"),(15,53,"left")),((65,46,"up"),(24,26,"up")))
threshold("zone_306","zone_307",21,35,"down")
threshold("zone_307","zone_306",47,44,"right")
outlets("zone_307","zone_308",((31,21,"up"),(21,13,"up")),((31,41,"up"),(21,30,"down")))


@quarter("11",base="lawn")
def hillside(p):
    pin(p,spawn=(47,61),side8=(66,54),side4=(50,72),train=[(54,59,"down"),(64,65,"right")])
    trail=[(42,61),(56,61),(61,66),(67,66),(71,62),(71,57)]
    shelf=[(47,61),(47,54),(50,51),(59,51),(63,55),(66,55),(69,58),(71,58)]
    orchard=[(48,61),(48,67),(52,71),(58,71),(62,67)]
    route(p,3,*trail)
    route(p,2,*shelf,k="dirt")
    route(p,2,*orchard,k="dirt")
    grass=oval(p,(43,51,62,66),(43,59,57,74),(57,55,75,69),(47,47,62,56),
              (60,50,74,62),(52,62,69,74))
    field=(grass|strip(p,6,*shelf)|strip(p,6,*orchard)|strip(p,6,*trail))&patch(p,(43,43,77,78),(42,60,42,62))
    field&=~oval(p,(51,53,59,57),(59,56,65,61),(53,65,57,68),(71,49,80,55))
    layout(p,field,forest=~field)
    marker(p,42,61,"left","geosenge")
    cave(p,71,57,"reflection",slope=(3,5,5),theme="sea")
    rise(p,46,57,48,58,3,4,"grass")
    rise(p,69,59,72,60,5,2,"grass")
    rail(p,"fence",(44,64,46,64),(55,63,57,63),(52,59,53,59),(63,68,67,68),(72,65,74,65))
    rail(p,"white",(56,49,59,49),(46,69,46,72),(55,73,58,73))
    signs(p,(45,60,"东　镜穴入口　｜　北面的山路绕经观景岗。"),
         (68,62,"石阶上的洞口通向镜穴。沿最上层的北墙走，就能去娑罗市。"))
    seat(p,58,53,"一阵风从洞口的方向吹来，伙伴们也眯起了眼睛。")
    resident(p,53,70,"picnicker","采果人","果树长在山下，别走过头啦。","left")
    outdoor_fixtures(p,trees=[(51,64),(50,55),(62,52),(67,56),(60,69),(53,74),(69,68),
                        (59,59),(54,49),(75,61)])
    p.bed("mix",(63,53,66,54),(50,50,52,50),(57,69,59,70))
    p.bed("rose",(44,65,47,65),(72,62,74,63),(47,72,48,73))
    obstacle(p,49,67,"cut",(48,67))
    habitat_ground(p,(44,55,46,57),(52,52,56,55),(46,66,48,69),(52,67,55,69),
        (54,71,57,72),(59,63,63,68),(68,65,72,67),(61,54,64,57),(57,57,60,60))
    p.linking([(43,61),(54,61),(61,66),(67,66),(71,58)])
    p.linking([(47,61),(47,53),(52,51),(61,53),(66,55),(71,58)])
    p.linking([(48,62),(48,67),(53,71),(58,71),(63,66)])


def wall_mirrors(p,slabs):
    """Vertical polished faces. A row of glass never extends across
    a stair, a doorway or a neighbouring floor."""
    p.art["mirror_faces"]=[]
    for x,y,r in slabs:
        if p.dry[y-3:y,x:r+1].any() or not p.dry[y,x:r+1].all():
            raise ValueError((p.id,"mirror",x,y,r))
        p.art["mirror_faces"].append([x,y,r])
    def glass(pic):
        d=ImageDraw.Draw(pic)
        for x,y,r in slabs:
            left=x*16;right=(r+1)*16-1;v=y*16-1;t=v-48
            d.polygon([(left,v-4),(left,t+11),(left+11,t),(right-13,t),(right,t+8),
                       (right,v-5),(right-9,v),(left+5,v)],fill="#314067",outline="#202a48",width=2)
            d.polygon([(left+3,v-6),(left+3,t+12),(left+11,t+3),(right-13,t+3),(right-3,t+10),
                       (right-3,v-6),(right-9,v-3),(left+5,v-3)],fill="#75add3",outline="#adf3fb",width=2)
            d.rectangle((left+6,t+12,right-6,v-7),fill="#6391b7")
            for i in range(left+6,right-15,16):
                j=speckle(i,t,p.salt)%9
                d.polygon([(i,t+4),(i+4,t),(i+10,t+2),(i+14,t+8+j),(i+5,t+5+j)],fill="#4d6a91",outline="#344966")
                d.line((i+4,t+1,i+8,t+4+j),fill="#74bdd7",width=2)
            d.rectangle((left+11,t+12,right-12,t+26),fill="#5a83ae")
            d.line((left+8,v-5,right-10,v-5),fill="#d9f6ff")
            for i in range(left+10,right-29,29):
                j=5+speckle(i,v,p.salt)%7
                d.polygon([(i,v-7),(i+13,t+7),(i+13+j,t+7),(i+j,v-7)],fill="#8abedb")
                d.line((i+8,v-7,i+21,t+7),fill="#a4cdec",width=1)
                d.line((i+12,t+6,i+15,t+7),fill="#d9f6ff")
            for i in (left+8,right-9):
                d.polygon([(i-4,v-2),(i-5,v-12),(i+1,v-19),(i+5,v-6),(i+4,v-2)],fill="#6496c9",outline="#405784")
                d.line((i-4,v-5,i+1,v-17),fill="#e2ffff",width=2)
    p.depth.append(glass)


def mirrors(p,ways,coves,stairs,entries,slabs,*,flights=(),dust=(),blocks=(),islands=False):
    p.treads=[way for width,way in ways]
    floor=oval(p,*coves)
    for width,way in ways:floor|=strip(p,width,*way)
    for x,y,r in slabs:
        floor[y-3:y,x:r+1]=False
        floor[y:y+3,x:r+1]=True
    for x,y,f in entries:
        if f=="down":floor[y:y+3,x-1:x+2]=False
        if f=="up":floor[y-2:y+1,x-1:x+2]=False
        if f=="left":floor[y-1:y+2,x-2:x+1]=False
        if f=="right":floor[y-1:y+2,x:x+3]=False
        floor[y,x]=True
    floor&=~patch(p,*blocks)
    rockface(p,floor,*flights)
    layout(p,floor)
    if islands:p.data["street_disjoint"]=True
    for x,y,face in entries:marker(p,x,y,face)
    chamber(p,"sea",stairs,flights=[s[:4] for s in flights],glints=glimmer(p,"sea",7))
    wall_mirrors(p,slabs)
    if dust:
        mask=patch(p)
        for x,y in dust:
            if (x,y) in p.reserved or not p.dry[y,x]:raise ValueError((p.id,"dust",x,y))
            mask[y,x]=True
        habitat(p,mask,"ambush_dust")


@quarter("reflection",base="cave")
def gallery(p):
    pin(p,spawn=(20,57),meet=[(46,56)],side9=(35,65),
        train=[(52,48,"right"),(38,68,"up"),(30,45,"right")])
    main=[(20,59),(20,55),(25,50),(32,50),(38,56),(50,56),(54,52),(54,48),(60,48),(60,44)]
    ring=[(22,54),(22,47),(27,42),(36,42),(39,45),(39,49),(45,55)]
    branch=[(32,50),(32,58),(28,62),(28,67),(34,73),(44,73),(49,68),(54,68),(58,72)]
    middle=[(32,67),(40,67),(45,62),(45,56)]
    top=[(59,48),(65,48),(65,46)]
    mirrors(p,[(5,main),(4,ring),(4,branch),(4,middle),(4,top)],
        [(17,52,25,58),(22,43,35,52),(35,43,42,51),(36,54,52,59),(24,62,35,69),
         (32,64,43,72),(49,46,62,53),(45,66,56,70)],
        {(58,72):False,(65,46):False},[(20,59,"down"),(58,72,"right"),(65,46,"up"),(60,44,"up")],
        [(27,42,35),(37,55,44),(48,47,54),(49,67,53),(32,65,39)],
        flights=[(31,56,33,57,4,3),(53,52,55,53,3,6),(44,60,46,61,3,4)],
        blocks=[(32,45,34,46),(22,51,23,51),(36,51,37,53),(33,61,37,63),(45,69,46,70),(55,67,57,67)],dust=[(29,50),(39,47),(34,67),(50,68),(52,51)])
    signs(p,(24,51,"往东北沿镜壁走到出口。南边两段石阶通向地下。"),
          (59,46,"北　娑罗市　｜　右　地下一层。"))
    resident(p,27,64,"scientist","岩石学家","别把镜面的反光当成出口。真正的台阶在石壁缺口。","right")
    p.linking([(20,58),(27,50),(32,50),(38,56),(47,56),(54,52),(54,49),(60,45),(65,47)])
    p.linking([(20,56),(23,46),(31,43),(39,48),(45,56),(45,61),(37,67),(29,67),(32,54)])
    p.linking([(28,65),(36,73),(45,72),(51,68),(57,72)])


@quarter("zone_306",base="cave")
def hollow(p):
    pin(p,spawn=(19,50),train=[(28,49,"down"),(27,28,"left")])
    upper=[(16,53),(24,53),(30,47),(30,41),(25,36),(25,30),(25,27)]
    lower=[(19,53),(19,41),(21,39),(21,31),(24,28)]
    ledge=[(30,47),(36,41),(36,36),(32,32),(25,32)]
    mirrors(p,[(5,upper),(4,lower),(4,ledge)],
        [(15,45,24,56),(22,29,31,36),(27,36,38,46),(20,23,28,31)],
        {(15,53):True,(24,26):True,(21,35):False},[(15,53,"left"),(24,26,"up"),(21,35,"down")],
        [(21,50,25),(31,36,36),(26,28,30)],flights=[(29,43,31,44,5,2),(19,43,21,44,4,3)],
        blocks=[(25,37,26,40),(33,46,37,48),(25,45,26,47),(22,31,22,32)],dust=[(20,51),(29,48),(30,39),(35,41),(23,33)])
    signs(p,(17,51,"靠左走，镜墙后的楼梯往下。沿右侧斜道走，可以回到镜穴北口。"))
    resident(p,34,38,"hiker","采矿员","别在镜面前停太久，脚边的沙土里也有宝可梦！","left")
    p.linking([(16,53),(23,53),(30,45),(29,37),(25,32),(24,27)])
    p.linking([(19,53),(19,44),(20,39),(21,34),(27,32),(36,36),(36,41),(28,48)])


@quarter("zone_307",base="cave")
def hall(p):
    pin(p,spawn=(45,44),train=[(40,30,"left"),(38,45,"up")])
    right=[(47,44),(40,44),(40,37),(44,33),(44,29),(39,24),(31,24)]
    left=[(39,44),(31,44),(30,43),(27,40),(27,30),(33,24)]
    high=[(29,31),(39,31),(41,34)]
    mirrors(p,[(5,right),(4,left),(4,high)],
        [(26,21,37,27),(23,27,32,35),(36,28,47,35),(27,41,43,47),
         (28,22,33,24),(43,40,47,44),(29,40,34,45)],
        {(47,44):True,(31,21):False,(31,41):False},[(47,44,"right"),(31,21,"up"),(31,41,"up")],
        [(34,24,38),(37,30,42),(42,42,46),(25,30,31)],
        blocks=[(29,26,32,27),(43,31,44,31),(32,45,32,46)],flights=[(39,36,41,37,4,6),(26,36,28,37,5,6)],dust=[(46,43),(40,42),(43,33),(31,24),(29,44)])
    signs(p,(35,43,"南北两段阶梯相通。看清台阶上的光，就不会把镜里的路认成真路。"))
    p.linking([(46,44),(40,44),(31,42),(27,40),(27,31),(31,24),(31,22)])
    p.linking([(27,31),(39,31),(43,32),(39,24),(43,32),(40,37),(40,44)])


@quarter("zone_308",base="cave")
def vault(p):
    pin(p,spawn=(21,15),train=[(22,19,"left"),(15,24,"right")],side1=(19,25))
    ring=[(21,13),(21,17),(16,17),(14,19),(14,25),(18,29),(21,29),(21,30)]
    east=[(20,17),(24,17),(28,21),(28,25),(24,29),(21,29)]
    alcove=[(15,24),(21,24),(22,25),(26,25)]
    mirrors(p,[(4,ring),(4,east),(3,alcove)],
        [(12,15,18,22),(17,17,24,21),(20,22,26,28),(18,26,24,30),(23,18,30,25)],
        {(21,13):True,(21,30):True},[(21,13,"up"),(21,30,"down")],[(13,17,17),(18,24,24),(24,18,27)],blocks=[(15,20,16,22),(21,26,22,27),(27,22,28,23)])
    resident(p,24,26,"scientist","宝石研究员","落日的余光穿过镜壁，能照亮最深处的石头。","left")
    p.linking([(21,14),(15,17),(14,23),(20,24),(24,25),(28,21),(22,17),(15,18),(15,25),(21,29)])
