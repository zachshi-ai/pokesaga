"""Shalour: the sea wall, the tidal path to the tower and the pastures."""
import math
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .districts import support
from .kalos import (quarter,layout,patch,poly,strip,oval,route,marker,pin,place,signs,rail,
                    resident,woods,front,avenue,outdoor_fixtures,seat,threshold,rise,cave,
                    habitat,obstacle,outlets,flowers,runout)
from .parfum import connect
from .calanques import habitat_ground,glimmer,rockface,mooring,mount
from .karst import chamber
from .pavillon import room,rug,furniture,note,doors,install
from .tiles import speckle,sprite
from .arenas import shape,finish,rosette,banner,entry
from .plan import cells

doors("shalour",("reflection",51,136,"down"),("mastery",41,40,"up"),
      ("zone_173",84,117,"right"),("zone_176",30,116,"up"),("zone_177",39,116,"up"),
      ("zone_178",61,116,"up"))
doors("mastery",("shalour",13,29,"down"),("mastery_summit",16,4,"up"),
      ("zone_184",7,11,"up"),("zone_186",25,11,"up"))
threshold("mastery_summit","mastery",84,131,"down")
outlets("mastery","zone_183",*(( (i,21,"up"),(i+2,14,"down"))for i in (6,7,5)),reverse=[0,2,1])
outlets("mastery","zone_185",*(( (i,21,"up"),(i-18,14,"down"))for i in (26,25,27)))
threshold("12","zone_173",36,16,"left")
threshold("12","zone_271",77,32)


def breakers(p,*rocks):
    """Dark outcrops rise from the water, with foam confined to their
    wet edge. The mask is cut first, so no rock tile is surfable."""
    for x,y in rocks:
        if not p.wet[y,x] or (x,y) in p.reserved:raise ValueError((p.id,"reef",x,y))
        p.wet[y,x]=False
        p.fixed[y,x]=True
        p.land[y,x]="crag"
    def foam(pic):
        d=ImageDraw.Draw(pic)
        for x,y in rocks:
            i=x*16+8;j=y*16+10;m=speckle(x,y,p.salt)
            d.ellipse((i-10,j-4,i+10,j+5),fill="#89d8ed",outline="#cbf7f3")
            d.polygon([(i-8,j),(i-7,j-8),(i-2,j-13-m%5),(i+5,j-9),(i+7,j-1),(i+3,j+3),(i-3,j+3)],
                      fill="#6c7a87",outline="#48485c",width=2)
            d.polygon([(i-6,j-2),(i-5,j-8),(i-2,j-11),(i+4,j-8),(i,j-8),(i-3,j-2)],fill="#b7bbac")
            d.line((i-9,j+1,i-5,j+2,i-3,j+1),fill="#f7ffff")
    p.depth.append(foam)


def tides(p,beach):
    shore=beach&p.dry&ndimage.binary_dilation(p.wet)&(p.road=="")
    p.land[beach&p.dry]="sand"
    def shells(pic):
        d=ImageDraw.Draw(pic)
        for y,x in np.argwhere(shore):
            h=speckle(int(x),int(y),p.salt)
            if h%5:continue
            u=16*int(x)+4+h%8;v=16*int(y)+4+h%7
            for i in range(5):
                a=math.tau*i/5
                d.line((u,v,u+round(4*math.cos(a)),v+round(4*math.sin(a))),fill="#dc8d60" if h%3 else "#b67e61",width=2)
            d.point((u,v),fill="#ffe88e")
    p.depth.append(shells)


@quarter("shalour",base="lawn",path="promenade")
def harbour(p):
    pin(p,spawn=(51,121),meet=[(79,116)])
    # The city fits between a low fisherman's wharf and the dunes.
    # Main street stays a few tiles south of each set of front doors.
    route(p,3,(51,136),(51,118))
    route(p,3,(26,119),(72,119),(74,117),(84,117))
    route(p,3,(27,119),(21,113),(21,106),(27,100),(67,100))
    route(p,3,(13,93),(13,100),(27,100))
    route(p,3,(67,100),(67,114),(72,119))
    route(p,3,(45,118),(45,100),(41,96),(41,91))
    route(p,2,(61,117),(61,120))
    route(p,2,(24,97),(24,100))
    route(p,2,(39,117),(39,120))
    route(p,2,(30,117),(30,120))
    route(p,2,(72,119),(67,124),(58,124),(55,121),k="trail")
    route(p,2,(27,119),(33,125),(41,125),(46,120),k="trail")
    route(p,2,(21,110),(34,110),(39,105),(49,105),(55,111),(67,111),k="trail")
    p.plaza("promenade",(37,94,46,103))
    p.square("promenade",(9,94,17,100),(22,97,26,100),(39,91,43,98),(48,117,54,121),(63,101,71,104),
             (74,115,80,119),(40,98,44,104),(41,47,43,55))
    # The tower stands on one island. A sand bar fans out at the southern
    # foot of two stone ramps and narrows to a causeway at the halfway bell.
    neck=[(41,93),(41,87),(46,82),(46,78),(41,73),(41,40)]
    route(p,3,*neck,k="quay")
    p.plaza("pavers",(33,38,49,49))
    p.square("pavers",(39,41,43,47))
    p.square("quay",(40,48,42,73))
    p.square("promenade",(40,94,42,100),(63,97,69,102))
    p.square("promenade",(26,99,28,100))
    p.plaza("quay",(37,64,45,70))
    route(p,3,(33,100),(33,94))
    p.square("plank",(32,84,34,94),(27,84,36,86))
    route(p,2,(48,100),(54,94),(61,94),(65,98),k="trail")
    city=oval(p,(16,97,73,126),(9,88,34,111),(38,98,82,124),(24,104,59,128),
              (38,117,63,132),(52,85,75,115),(24,89,60,116))
    city|=patch(p,(8,86,20,102),(21,91,29,98),(25,113,67,122),(77,115,80,120),
                (50,129,52,136),(81,116,84,118),(46,121,56,129))
    city&=~oval(p,(23,102,33,106),(34,106,40,108),(52,104,57,106),
               (55,122,63,123),(4,107,18,124),(71,103,82,113))
    city|=ndimage.binary_dilation((p.road!="")&patch(p,(10,99,83,130)),iterations=2)
    city&=patch(p,(6,84,82,133),(50,134,52,136),(83,116,84,118))
    dune=oval(p,(28,26,54,55),(24,36,57,48),(37,46,45,57),(34,61,48,72),(35,72,52,92),
              (13,81,32,90),(51,82,73,98))
    dune|=strip(p,7,*neck)|strip(p,5,(33,95),(33,91),(29,87),(27,87))
    dune|=patch(p,(33,30,49,46),(21,85,29,94),(32,87,37,98),(45,94,67,101))
    sea=(oval(p,(-10,12,79,103),(16,7,65,49),(43,45,100,100))|patch(p,(3,32,77,87)))&~(city|dune)
    sea&=~patch(p,(0,86,19,103),(66,91,100,109))
    city|=patch(p,(22,102,39,110),(51,102,56,108))
    basin=patch(p,(29,73,37,91),(23,79,35,87),(31,84,35,93))&~patch(p,(32,84,34,94),(27,84,36,86))
    field=(city|dune|patch(p,(27,84,36,86)))&~basin
    sea=(sea|basin)&~field
    field&=~patch(p,(45,62,45,62))
    sea[62,45]=True
    layout(p,field,water=sea,forest=~(field|sea),liquid="sea")
    tides(p,dune&~city)
    p.land[oval(p,(31,29,50,44))&p.dry]="meadow"
    p.land[patch(p,(31,105,47,110),(62,110,64,112))&p.dry]="lawn"
    mooring(p,27,84,36,86)
    for x,y,f,t in ((51,136,"down","reflection"),(84,117,"right","zone_173")):marker(p,x,y,f,t)
    for key,style in [("gym_shalour","$rink"),("center_shalour","@clinic"),("zone_176","$mint"),
           ("zone_177","$sage"),("zone_178","$rue"),("zone_179","$sea"),("zone_180","$cress"),("mastery","$keep")]:
        front(p,key,style,mat="rose" if key.startswith("center") else "slate")
    p.scenic_zoom=1.20
    p.scenic=[[41,42,12,11,88],[13,95,10,9,42]]
    rise(p,40,46,42,47,6,6)
    rise(p,40,93,42,94,4,4)
    rise(p,50,129,52,130,4,5,"grass")
    rail(p,"piling",(38,56,38,62),(44,56,44,62),(38,70,38,73),(44,70,44,73),
                    (44,79,44,82),(48,79,48,82),(27,84,28,84))
    rail(p,"iron",(35,42,37,42),(45,42,47,42),(34,49,38,49),(44,49,48,49),(37,65,37,68),(45,65,45,68))
    rail(p,"white",(27,113,27,116),(33,114,35,114),(33,122,38,122),(54,126,56,126),
                   (64,115,64,118),(73,114,78,114),(77,121,79,121),(57,97,59,97),
                   (14,103,19,103),(8,91,8,93),(30,94,31,94),(23,106,27,106),(30,105,33,105),(57,107,60,107))
    for a in ((36,43,38,43),(44,43,46,43),(50,99,53,99),(34,115,36,116),
              (48,113,48,115),(54,116,56,117),(29,121,31,122),(65,109,66,110),(71,116,72,117)):p.bed("mix",a)
    for a in ((23,108,26,109),(54,108,57,109),(36,96,37,97),(47,96,49,98),
              (71,101,71,103),(58,125,62,126),(23,104,26,105),(57,108,60,109),(14,95,16,95)):p.bed("iris",a)
    outdoor_fixtures(p,trees=[(33,43),(50,42),(50,45),(55,99),(60,103),(57,111),(53,104),
              (64,105),(47,114),(43,112),(27,111),(36,111),(25,104),(20,97),(20,112),(68,124),
              (40,123),(46,125),(47,127),(60,127),(78,113),(10,102),(73,105),(29,105),(33,104),(56,106),(37,105),(20,93),(58,99)],
         lamps=[(38,42),(44,42),(39,53),(43,53),(39,66),(43,66),(43,85),(39,92),(43,92),
            (18,97),(27,99),(35,101),(44,97),(47,109),(27,117),(36,118),(48,119),(54,117),
            (63,121),(73,116),(80,119),(65,103),(49,127),(53,127)],
         urns=[(9,94),(17,94),(26,97),(48,41),(34,41),(63,117),(69,101)])
    breakers(p,(24,50),(30,51),(34,55),(32,68),(26,72),(19,67),(19,69),(10,71),
             (53,53),(55,56),(56,71),(56,72),(50,63),(62,68),(32,77),(32,81),(67,79),
             (15,75),(20,46),(51,27),(35,22),(41,18))
    place(p,"rock",(31,48),(54,42),(48,50),(36,53),(45,63),(39,74),(51,83),(53,91),(63,88),(49,81),(44,75),(47,84),(39,83),(51,46),(49,48),(31,41))
    signs(p,(53,132,"娑罗市　｜　沿大街向西去道馆，向北穿过海滩，到精练之塔。"),
        (43,101,"前方海堤通向精练之塔。下台阶后沿石路一直走，不必下水。"),
        (77,116,"东　１２号道路与蔚蓝湾　｜　南　镜穴"),
        (16,98,"娑罗道馆　｜　跟着箭头绕场一周，向四位轮滑手挑战。"),
        (39,50,"精练之塔　｜　请在前厅集合，沿中间的楼梯登顶。"))
    seat(p,37,45,"海风穿过石垛，塔顶的旗子被吹得猎猎作响。")
    seat(p,60,96,"从这边能看清海堤和沙洲的分界。")
    seat(p,31,108,"头顶的海鸟在绕圈，远处的海堤也绕了一道弯。")
    seat(p,65,122,"等伙伴们歇好脚，就能继续往东去牧场。")
    resident(p,34,119,"lass","茶铺学徒","茶铺门前是东街，向北的石堤通往精练之塔。","right")
    resident(p,30,85,"fisherman","钓客","以前退潮才能走上沙洲。石路修好后，往来方便多了。","up")
    resident(p,15,96,"blackbelt","轮滑教练","到前面的塔拜访超级进化爷爷，再来挑战可尔妮吧。","left")
    resident(p,43,68,"sailor","守塔人","要去塔上？沿着路灯一直往北，过了两座石墩就是台阶。","left")
    resident(p,67,107,"youngster","学徒","那边是我师父家。我沿堤跑到塔下再回来，每天都跑两圈。","right")
    p.linking([(51,135),(51,118),(29,119),(22,108),(13,94),(41,99),(41,91),(41,66),(41,41)])
    p.linking([(41,41),(41,84),(41,100),(45,109),(45,119),(69,119),(83,117)])
    p.linking([(27,85),(33,98),(61,94),(67,101),(67,119),(57,124),(51,128)])
    p.sail((43,64),(54,65),(68,71),(61,48),(46,25),(46,43))
    p.sail((39,68),(23,68),(26,54),(33,46))


@quarter("mastery",kind="inside")
def rotunda(p):
    pin(p,spawn=(13,27),meet=[(16,15),(14,14),(18,14),(19,16)],side8=(9,16),
        stage={"k_ring_rival":[(17,16),(16,14),(19,15)]})
    room(p,(10,11,22,26),(13,4,19,12),(7,14,25,18),(5,11,9,16),(23,11,27,16),
         (3,21,29,25),(11,27,17,28),(13,29,13,29),tone=1,floor="promenade",
         zoom=1.75,windows=[(13,4,2),(18,4,2),(10,11,3),(20,11,3)],steps={(16,4):True})
    titles={"shalour":"娑罗市","zone_183":"入门讲堂","zone_184":"塔内藏书室","zone_185":"练习场",
            "zone_186":"守塔人的房间","mastery_summit":"登上塔顶"}
    for w in p.warps:
        k=w["to"]["map"][6:]
        if k in ("zone_183","zone_185") and w["at"][0] not in (6,26):continue
        w["kalos_label"]=titles[k]
    rug(p,(12,13,20,19),pattern=1)
    rug(p,(15,5,17,11),(12,22,14,28),(15,22,25,23),(7,22,11,23),tone=2,pattern=1)
    furniture(p,*(("pier",x,y)for x in (11,21)for y in (12,19,25)),
        ("pier",14,6),("pier",18,6),("green",5,12),("shelf",8,11,2),("shelf",23,11,2),
        ("green",27,12),("gallery",14,9,1),("gallery",18,9,1),("sofa",3,25,4),
        ("sofa",25,25,4),("green",10,23),("green",22,23),("green",17,28))
    resident(p,15,26,"blackbelt","守门人","先到前厅拜访超级进化爷爷。左边是讲堂，右边是练习场。去塔顶要从正中的石阶上去。","left")
    note(p,14,9,"墙上画着两颗彼此呼应的石头。一颗在训练家腕间，一颗挂在伙伴颈上。")
    note(p,18,9,"精练之塔　｜　沿着脚下的蓝毯上去，是海风吹过的塔顶。")
    def crest(pic):
        d=ImageDraw.Draw(pic)
        rosette(d,16,16,42,"#164958","#f3db8c",8)
        for x in (6,26):
            u=x*16+8;v=21*16
            d.rectangle((u-25,v-29,u+24,v-1),fill="#73504a",outline="#382e3d",width=2)
            d.rectangle((u-21,v-24,u+20,v-2),fill="#192332",outline="#ffd399")
            d.line((u-21,v-18,u+19,v-18),fill="#33455b",width=2)
    p.depth.append(crest)
    p.linking([(13,28),(13,22),(6,22),(26,22),(16,22),(16,16),(7,12),(25,12),(16,5)])


@quarter("zone_183 zone_184 zone_185 zone_186",kind="inside")
def annexes(p):
    n=p.data["kalos_zone"]
    color=(2,4,0,1)[n-183]
    pin(p,spawn=(8 if n in (183,185)else 7,12))
    room(p,(2,5,14,12),(4,13,12,14),tone=color,windows=[(3,5,3),(10,5,3)])
    for w in p.warps:
        if w["at"][0] in ([8] if len(p.warps)>1 else [7]):w.update(kalos_label="回前厅")
    furniture(p,("green",2,12),("green",14,12))
    if n==183:
        rug(p,(6,8,10,12),tone=2)
        furniture(p,("chart",6,5,4),("desk",6,7,3),("seat",3,9,2),("seat",3,11,2),
            ("seat",11,9,2),("seat",11,11,2),("shelf",12,5,3))
        resident(p,9,6,"gentleman","教习","训练家戴着钥石，伙伴带着相应的超级石。两颗石头都到位，才能在战斗中回应彼此。")
        resident(p,5,10,"schoolkid","听课的少年","我坐在窗边，海堤上跑步的人我全看得见。","up")
    if n==184:
        rug(p,(4,8,11,12),tone=0,pattern=1)
        furniture(p,("shelf",2,5,4),("shelf",7,5,3),("shelf",11,5,4),
                  ("shelf",2,8,3),("shelf",11,8,4),("desk",6,10,4),("seat",8,11))
        note(p,7,5,"《石头与共鸣》　同一种宝可梦也可能有两种不同的超级进化姿态。")
        resident(p,10,10,"scientist","藏书员","关于塔的记录在后排。擦净鞋底的沙粒再进去吧。","left")
    if n==185:
        rug(p,(5,7,11,12),tone=0,pattern=2)
        furniture(p,("pier",3,6),("pier",13,6),("sofa",2,9,2),
                  ("sofa",12,9,2),("display",6,5,5))
        resident(p,8,8,"blackbelt","练习生","在擂台上稳住重心，听风声，等伙伴准备好。")
        resident(p,12,10,"lass","见习训练家","今天轮到我记录每场练习用了几回合。","left")
    if n==186:
        rug(p,(7,8,11,11),tone=1,pattern=1)
        furniture(p,("bed",2,5),("bed",5,5),("shelf",8,5,3),("tea",9,9,2),
            ("seat",9,10,2),("sofa",12,8,3),("tank",12,5,3))
        resident(p,8,9,"sailor","守塔人","夜里涨潮时，要让石堤上的灯一直亮着。","right")


@quarter("mastery_summit",kind="inside")
def crest(p):
    pin(p,spawn=(84,129),meet=[(84,119),(86,120)])
    deck=oval(p,(72,109,96,129))|patch(p,(81,126,87,130),(84,131,84,131))
    shape(p,deck,"promenade",1.47)
    p.indoor=False
    p.border=(11,11,11,11)
    p.land[oval(p,(76,112,92,126))]="quay"
    entry(p,84,131,"mastery")
    p.warps[0].update(kalos_label="下楼")
    support(p,{(75,116),(93,116),(77,125),(91,125)})
    def sea(pic,d):
        # A narrow band of deep water far below the deck. Use
        # asymmetric tidal shoals so they don't suggest landing pads.
        from .estuaries import paint
        from .woodland_routes import cloud
        size=(58*16,48*16)
        water=Image.new("RGBA",size)
        yy,xx=np.mgrid[:size[1],:size[0]]
        depth=7.7+.7*cloud(size,p.salt)
        for i,j,r,slant in ((68,106,3,-.42),(99,110,5,.26),(65,121,6,-.29),(87,138,7,.34),(104,132,2,-.31)):
            x=xx-(i-55)*16;y=yy-(j-96)*16
            d1=np.hypot(x,(y-slant*x)*1.9)
            d2=np.hypot(x-6*r,(y+2*r-slant*x)*1.35)
            d3=np.hypot(x+6*r,(y-r+slant*x)*2.3)
            dist=np.minimum(d1,np.minimum(d2+2*r,d3+4*r))
            shore=dist+.87*np.sin(y*.56+x*.11)+1.88*np.cos(x*.17+y*.21)+2.4*np.sin(.3*x+y*.08)
            depth=np.minimum(depth,(shore-r*5.4)*.162)
        paint(water,np.ones(depth.shape,bool),depth.astype(np.float32),55,96)
        arr=np.array(water)
        arr[depth<0,:3]=(247,225,159)
        arr[depth<-.65,:3]=(232,189,116)
        arr[depth<-1.5,:3]=(156,178,93)
        arr[depth<-2.2,:3]=(83,155,103)
        pic.paste(Image.fromarray(arr),(55*16,96*16))
    def fences(pic,d):
        for j,i in zip(*np.where(deck&~ndimage.binary_erosion(deck))):
            i=int(i);j=int(j)
            if j>=128 and 81<=i<=87:continue
            a=i*16;v=j*16
            d.rectangle((a,v,a+15,v+15),fill="#a78671",outline="#705f57")
            d.rectangle((a+1,v-5,a+14,v+7),fill="#ede1bf",outline="#6f625f")
            d.rectangle((a+2,v-2,a+12,v+5),fill="#d9bf95")
            d.line((a+1,v+6,a+14,v+6),fill="#ffeed7")
        rosette(d,84,119,96,"#476d7a","#ffe397",8)
        for x,y in ((75,116),(93,116),(77,125),(91,125)):banner(d,x,y,"#259baf",x>84)
    # Every battlement has a matching physical footprint. Keep the neck
    # and the complete staircase landing outside of the circular parapet.
    rim={(int(i),int(j))for j,i in np.argwhere(deck&~ndimage.binary_erosion(deck))
         if not(j>=128 and 81<=i<=87)}
    support(p,rim)
    finish(p,deck,("#5b9ed0","#65565e","#a99778","#ffe6ae"),sea,fences)
    p.linking([(84,130),(84,124),(76,119),(84,112),(92,119),(84,124),(84,120)])


connect("12","coumarine",(122,50),(2,91),"right")
threshold("azure","sea_spirits_den",72,71,"right")
threshold("sea_spirits_den","azure",18,25,"down")


def water_passage(p,x,y,dy,dest):
    gate=next(w for w in p.warps if w["at"]==[x,y])
    if gate["to"]["map"]!="kalos_"+dest or not p.wet[y,x] or not p.wet[y-dy,x]:
        raise ValueError((p.id,x,y,dest))
    gate.update(kalos_label="蔚蓝湾" if dy<0 else "１２号道路")
    def buoys(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16+8
        for a in (-1,1):
            i=u+a*29
            d.ellipse((i-9,v,i+10,v+6),outline="#fef6d3",width=1)
            d.ellipse((i-6,v-7,i+6,v+4),fill="#c95245",outline="#6d5352")
            d.line((i-5,v-2,i+5,v-2),fill="#fbde9f",width=3)
            d.line((i-3,v-5,i-1,v-6),fill="#ffd5ab")
        for delta in (0,6):
            j=v-dy*delta
            d.line((u-5,j,u,j+4*dy,u+5,j),fill="#faffdb",width=2)
    p.depth.append(buoys)


def paddock(p,x,y,b):
    rail(p,"fence",(x,y,x,b))
    p.data.setdefault("kalos_ramps",[]).extend([l,j,r,j] for j in range(y+1,b) for l,r in ((x-1,x+1),(x+1,x-1)))
    def red(pic):
        d=ImageDraw.Draw(pic)
        for j in range(y+1,b):
            u=x*16;v=j*16
            d.rectangle((u+4,v,u+11,v+15),fill="#704442",outline="#674049")
            for i in [0,8]:
                d.rectangle((u+5,v+i,u+10,v+i+4),fill="#e56755")
                d.rectangle((u+5,v+i+5,u+10,v+i+7),fill="#ffe9b5")
            for a in (-1,1):
                i=u+8+a*14
                d.line((i+a*3,v+4,i-a*1,v+8,i+a*3,v+12),fill="#fff6ca",width=2)
    p.depth.append(red)


@quarter("12",base="lawn")
def ranch(p):
    # The person offering a suitable partner stands *before* the crossing.
    # The farm and the connected eastern meadows are always on the far side.
    pin(p,spawn=(40,16),side1=(49,15),side8=(89,46),side9=(63,52),
        train=[(88,22,"down"),(71,34,"right"),(106,49,"down"),(73,52,"up"),(48,21,"right")])
    path=[(36,16),(52,16)]
    road=[(62,16),(69,16),(73,20),(73,28),(69,32),(69,40),(75,46),(99,46),(103,50),(122,50)]
    north=[(73,24),(87,24),(93,30),(96,30),(99,27),(99,23)]
    way=[(69,35),(77,35),(81,39),(81,46)]
    south=[(75,46),(70,51),(66,51),(62,55),(62,61),(58,65),(58,68)]
    hollow=[(96,46),(96,40),(92,40),(90,38),(86,38),(83,41),(83,46)]
    route(p,3,*path)
    route(p,3,*road)
    for trail in (north,way,south,hollow):route(p,2,*trail,k="dirt")
    route(p,2,(77,32),(77,35))
    p.square("plank",(50,15,52,17),(62,15,64,17))
    west=oval(p,(36,9,51,23),(39,7,47,17),(42,18,50,26))
    west|=patch(p,(36,15,49,17),(45,14,52,18))
    west&=patch(p,(37,5,49,27),(36,15,36,17),(50,15,52,17))
    east=oval(p,(63,10,77,32),(62,28,85,48),(71,34,96,54),(78,17,100,39),
              (92,18,100,32),(92,35,116,56),(108,44,121,55),(56,47,74,63),(51,59,66,76))
    east|=patch(p,(62,15,69,17),(65,12,71,18),(68,21,86,39),(90,33,99,41),
                 (69,38,84,47),(56,68,61,73),(116,49,122,51),(94,20,99,27))
    east|=strip(p,7,*south)|strip(p,6,*north)
    east&=~oval(p,(69,53,82,59),(103,36,112,42),(78,35,81,36),(84,40,92,42),
                (64,55,68,60),(52,65,55,69),(70,17,76,20),(89,18,93,20))
    east|=strip(p,4,*road)|patch(p,(63,49,70,56),(74,27,82,36),(71,26,87,31))
    east&=patch(p,(48,6,120,79),(121,49,122,51))
    east&=~patch(p,(0,0,63,28))
    east|=patch(p,(62,15,65,17))
    # Narrow side groves each have their own visible tree to cut.
    east&=~patch(p,(52,67,65,77),(91,33,97,39))
    east|=patch(p,(58,66,58,69),(55,69,61,74),(94,38,94,40),(92,35,96,37))
    east&=~patch(p,(100,16,110,26))
    island=oval(p,(102,21,106,25))
    sea=((oval(p,(44,1,70,32),(57,26,72,46),(94,10,116,32))|
        patch(p,(54,5,56,11)))&~(west|east|island))&patch(p,(34,6,118,47),(54,5,56,5))
    field=west|east|island
    # Preserve a locked one-cell entrance on each side path.
    sea&=~patch(p,(91,33,97,40),(55,66,61,74))
    layout(p,field,water=sea,forest=~field&~sea,liquid="sea")
    p.islands=True
    tides(p,ndimage.binary_dilation(sea,iterations=2)&field)
    p.land[island]="sand"
    marker(p,36,16,"left","zone_173")
    marker(p,122,50,"right","coumarine")
    runout(p,55,5,"up")
    water_passage(p,55,5,-1,"azure")
    front(p,"zone_271","$maple")
    mooring(p,50,15,52,17)
    mooring(p,62,15,64,17)
    rise(p,72,26,74,27,4,7,"grass")
    rise(p,60,57,63,58,4,2,"grass")
    rail(p,"fence",(70,29,70,32),(82,26,87,26),(83,34,85,34),(67,38,67,41),
         (72,40,72,42),(75,43,78,43),(93,44,99,44),(96,48,99,48),(76,49,81,49),
         (115,48,119,48),(115,52,119,52),(66,18,66,21),(58,62,60,62))
    rail(p,"white",(39,13,42,13),(40,19,43,19),(69,14,72,14),(88,25,90,25),
         (98,28,99,28),(110,44,112,44),(112,53,114,53))
    outdoor_fixtures(p,trees=[(45,12),(39,20),(47,24),(67,13),(72,22),(70,24),(76,22),(85,20),
                (96,25),(82,32),(97,34),(105,46),(110,48),(71,47),(60,53),(68,56),(57,60),
                (60,64),(55,72),(79,51),(100,52),(117,55)])
    signs(p,(46,15,"蔚蓝湾在北方。往东冲浪，过了水道就是牧场。"),
         (66,15,"东　比翼市　｜　南　牧场小屋，沿栅栏可骑乘坐骑小羊。"),
         (73,36,"坐骑小羊　｜　踏入草场就能骑乘，按住Ｂ向红白栏杆奔跑，可以跳到另一边。"),
         (61,65,"果园小径　｜　砍开小树，里面有一片安静的林地。"),
         (114,49,"前方就是比翼市海滨。想去道馆，请到海边的车站乘坐单轨列车。"))
    seat(p,76,37,"坐骑小羊们跑累了，一只接一只地趴在长椅后面。")
    resident(p,67,19,"breeder","牧场帮手","到了房前，沿黄土路往右就是牧场。去比翼市可以从南侧的路绕过去。","left")
    resident(p,101,29,"fisherman","采石人","水上那座小岛边有块蓝色的石头。岛很小，沿着岸边慢慢找吧。","left")
    obstacle(p,58,68,"cut",(58,67))
    obstacle(p,94,39,"cut",(94,40))
    obstacle(p,85,25,"rock",(85,24))
    obstacle(p,107,52,"rock",(106,52))
    for gate in p.objects:
        if gate.get("street_gate"):gate["street_from"]=[77,33]
    hay(p,(81,44),(87,44),(88,34),(75,50),(81,50),(83,50),(86,51))
    breakers(p,(55,26),(55,27),(59,22),(61,10),(53,10),(101,18),(107,20),(111,22))
    for key in [(82,29,83,30),(69,36,70,37),(80,42,82,42),(83,36,84,36),(67,32,67,34),
                (76,39,77,40),(87,31,88,32)]:p.bed("mix",key)
    # Crossing the meadow is optional. The full-size outer route stays clear.
    paddock(p,84,28,32)
    paddock(p,86,35,39)
    paddock(p,79,37,41)
    pasture=(patch(p,(80,27,90,33),(81,33,90,39),(73,38,86,42),(74,34,80,36))&p.dry)
    pasture&=~patch(p,(71,26,76,34))
    p.land[pasture]="meadow"
    mount(p,pasture,672)
    flowers(p,"yellow",(39,10,43,12),(43,20,46,23),(66,20,72,24),(85,21,89,24),
             (93,26,97,32),(93,50,98,53),(102,46,106,49),(87,48,92,50),(61,59,66,64),(56,70,61,73))
    habitat_ground(p,(41,14,45,15),(41,18,46,21),(65,26,68,34),(69,42,73,46),
        (75,20,78,23),(62,50,66,54),(56,58,60,63),(59,61,62,65),(99,39,102,45),
        (105,51,110,55),(109,45,115,50))
    p.linking([(37,16),(52,16),(47,21),(44,10),(40,16)])
    p.linking([(62,16),(69,16),(73,24),(73,27),(69,35),(77,33),(83,30),(89,30),
         (90,37),(85,38),(83,46),(98,46),(108,50),(121,50)])
    p.linking([(73,24),(87,24),(93,30),(99,23),(98,34),(94,40),(95,46),(75,46),(63,51),(62,61),(58,67)])
    p.sail((52,16),(55,16),(55,6),(59,14),(62,16))
    p.sail((99,23),(101,23),(103,23))

def hay(p,*stacks):
    for x,y in stacks:support(p,cells(x,y,x+1,y))
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y in stacks:
            a=x*16;v=y*16
            d.ellipse((a,v+6,a+31,v+15),fill="#668749")
            d.rounded_rectangle((a+2,v-9,a+29,v+12),4,fill="#d99444",outline="#684743",width=2)
            for i in range(3,28):
                j=speckle(x,y,i)
                d.line((a+i,v-7,a+i,v-5+j%11),fill="#f5c25e" if i%2 else "#efd176")
                if j%4:d.line((a+i,v+3+j%4,a+i,v+10),fill="#b27934")
            for i in (7,22):
                d.line((a+i,v-9,a+i,v+11),fill="#65534c",width=3)
                d.line((a+i,v-7,a+i,v+8),fill="#f1ebbb")
            d.line((a+4,v-5,a+27,v-5),fill="#ffe194")
    p.depth.append(draw)


def open_sea(p,area):
    """A surf lane ends at a physical string of breakers, with darker
    offshore water beyond them. Never draw clear sea up to a hidden wall."""
    from .tiles import surface
    fringe=ndimage.binary_dilation(area)&~area
    field=ndimage.binary_dilation(area,iterations=20)&~area
    edge=sorted(np.argwhere(fringe).tolist())
    def horizon(pic):
        for y,x in np.argwhere(field):
            u=int(x)*16;v=int(y)*16
            pic.paste(surface("deep",speckle(u,v,7)%7),(u,v))
        d=ImageDraw.Draw(pic)
        for y,x in edge:
            u=x*16+8;v=y*16+8;z=speckle(x,y,p.salt)
            c=z%6
            d.ellipse((u-10,v-3,u+10,v+7),fill="#6999b8",outline="#a3dfee")
            d.polygon([(u-8,v+2),(u-7,v-5),(u-2,v-10-c),(u+6,v-7),(u+8,v+1),
                       (u+4,v+5),(u-5,v+5)],fill="#4d6782",outline="#375368",width=2)
            d.polygon([(u-6,v+2),(u-6,v-4),(u-2,v-9-c),(u+5,v-6),(u+1,v-3)],
                      fill="#7e94a3")
            d.line((u-6,v-3,u-2,v-8-c,u+3,v-6),fill="#b2bba8",width=2)
            if c<2:d.line((u-7,v+4,u-3,v+3,u,v+6),fill="#edfffa",width=2)
    p.depth.append(horizon)


def jetsam(p,*points):
    """Sea marks with a common north arrow guide the long crossing."""
    for x,y in points:
        if not p.wet[y,x] or (x,y)in p.reserved:raise ValueError((p.id,"buoy",x,y))
        p.wet[y,x]=False
        p.fixed[y,x]=True
        p.land[y,x]="crag"
    def floaters(pic):
        from .tiles import surface
        d=ImageDraw.Draw(pic)
        for x,y in points:
            i=x*16;j=y*16
            pic.paste(surface("sea",3),(i,j))
            d.ellipse((i-3,j+6,i+18,j+15),fill="#62bef1",outline="#bceaf0")
            d.ellipse((i,j+1,i+15,j+13),fill="#c3534c",outline="#784552")
            d.line((i+1,j+6,i+14,j+6),fill="#ffe6b2",width=3)
            d.rectangle((i+5,j-10,i+10,j+3),fill="#d8a079",outline="#794a49")
            d.line((i+7,j-6,i+7,j),fill="#fff59e")
            d.ellipse((i+4,j-12,i+11,j-6),fill="#ffc457",outline="#8f5442")
            d.line((i+5,j-10,i+8,j-11),fill="#fffbdb")
            d.line((i+3,j-15,i+7,j-20,i+12,j-15),fill="#e1ffea",width=2)
    p.depth.append(floaters)


@quarter("azure",base="lawn",path="trail")
def currents(p):
    from .ascent import mouth
    from .calanques import strand
    pin(p,spawn=(99,183),side1=(61,111),side8=(92,190),
        train=[(62,184,"left"),(72,149,"right"),(92,178,"left"),(84,146,"left"),
               (65,87,"right"),(58,99,"right")])
    p.swimmers={(62,184),(72,149),(65,87)}
    # The red spars lead to the nesting island. A chain of shoals
    # splits the branch to the dive beach from the direct route.
    main=[(55,204),(55,187),(62,180),(62,170),(71,161),(71,148),
          (66,143),(66,131),(74,123),(74,108),(68,102),(68,83),(72,79)]
    crescent=[(55,195),(67,195),(80,182),(92,182),(111,182),(111,171),(99,159),(83,159),(68,166)]
    east=[(69,162),(86,146),(86,126),(80,120),(74,120)]
    west=[(67,143),(55,131),(55,118),(49,112),(49,100),(60,89),(68,89)]
    area=strip(p,16,*main)|strip(p,14,*crescent)|strip(p,14,*east)|strip(p,15,*west)
    area|=oval(p,(85,166,112,197),(62,148,101,178),(40,89,84,124),(52,58,91,94),
               (53,172,84,200),(65,119,95,160),(43,109,68,139),(55,77,81,103))
    area&=patch(p,(22,40,122,201),(53,202,57,203),(55,204,55,204))
    den=oval(p,(60,63,84,78),(65,71,77,81))
    base=oval(p,(86,170,108,194),(94,168,105,178))
    base|=patch(p,(88,174,106,189),(84,176,92,178))
    rock=oval(p,(80,139,90,151),(73,158,81,165))
    inlet=oval(p,(54,106,66,117),(50,95,60,102))
    field=base|den|rock|inlet
    area|=field
    sea=area&~field
    route(p,2,(92,190),(92,184),(98,178),(104,178),k="dirt")
    route(p,2,(70,79),(70,73),(71,72))
    p.square("plank",(84,176,91,178))
    layout(p,field,water=sea,liquid="sea",bank="crag")
    p.islands=True
    open_sea(p,area)
    beach=ndimage.binary_dilation(sea,iterations=3)&field
    tides(p,beach)
    strand(p,beach)
    runout(p,55,204,"down")
    water_passage(p,55,204,1,"12")
    marker(p,72,71,"right","sea_spirits_den")
    # The recorded return is to the west of the threshold.
    # The approach follows the lip of the bank and turns east on the last tile.
    headland(p,oval(p,(66,64,78,70))|patch(p,(67,67,77,70),(73,71,77,71),(75,72,77,72)))
    p.square("trail",(71,71,72,73))
    p.depth.append(lambda pic:mouth(pic,72,71,hue="#a6bdce"))
    mooring(p,84,176,91,178)
    rise(p,97,181,99,182,3,4,"grass")
    rail(p,"piling",(88,179,90,179),(90,183,90,185),(97,189,100,189))
    outdoor_fixtures(p,trees=[(96,174),(98,174),(105,181),(96,187),(61,109),(57,100),
             (87,143),(65,69),(66,73),(80,69)])
    place(p,"rock",(90,175),(102,184),(104,188),(59,114),(55,97),(84,148),(76,160),
          (65,67),(79,71),(79,73),(65,70),(68,78),(73,77),(75,78),(73,76))
    signs(p,(94,180,"西　主航道　｜　沿红色浮标向北去海神之穴。东面的浅滩有深海的宝物。"),
          (69,74,"海神之穴　｜　仔细听，浪声里藏着远方的鸟鸣。"),
          (62,113,"向东回主航道。北面是海神之穴，南边顺着浮标回１２号道路。"))
    seat(p,100,176,"浪花打在踏板上，远处的浮标敲出轻轻的响声。")
    resident(p,95,185,"sailor","潜水教练","南边的沙地常有东西被冲上岸。带上探宝器四处看看。","right")
    resident(p,81,145,"hiker","风向观察员","再往北就是海神之穴。在西边的礁石上，有人发现过不寻常的石头。","right")
    for x,y,start in [(89,182,(99,183)),(102,177,(99,183)),(64,73,(71,71))]:
        obstacle(p,x,y,"rock",(x,y+1) if (x,y)==(64,73) else (x+1,y))
        p.objects[-1]["street_from"]=list(start)
    jetsam(p,(58,196),(53,185),(65,176),(69,163),(74,151),(64,139),(69,130),(72,119),
           (77,108),(65,100),(71,88),(69,82))
    breakers(p,(49,192),(49,193),(68,188),(69,188),(72,189),(80,175),(81,175),(76,171),
        (51,180),(55,175),(55,176),(67,155),(65,154),(60,140),(78,142),(79,142),
        (81,135),(80,134),(83,135),(64,126),(55,122),(58,126),(51,110),(48,103),
        (63,103),(67,95),(73,99),(58,89),(59,88),(66,80),(80,81),(81,82),(85,73))
    habitat_ground(p,(93,175,96,179),(96,183,100,185),(93,186,98,189),(99,170,103,176),
                   (55,110,59,113),(82,142,85,144),(75,160,78,164))
    p.linking([(85,177),(91,174),(101,174),(99,179),(98,183),(103,188),(91,188),(91,180)])
    p.linking([(70,79),(70,73),(71,71),(78,72),(72,63),(63,72)])
    p.sail((55,203),(55,192),(60,181),(62,171),(71,157),(71,147),(66,132),
           (74,114),(69,101),(68,87),(70,79),(71,71))
    p.sail((55,197),(68,194),(85,177),(99,183),(110,182),(102,161),(86,146),
           (86,126),(77,113),(61,112),(55,99),(67,86))
    p.sail((72,168),(75,163),(79,154),(67,134),(55,129),(57,112),(72,109))


@quarter("sea_spirits_den",base="cave")
def roost(p):
    pin(p,spawn=(18,24),side1=(18,9))
    field=oval(p,(5,4,30,21),(14,17,22,25))
    field|=patch(p,(18,25,18,25))
    field&=~oval(p,(6,3,12,8),(24,1,33,9))
    lake=oval(p,(7,10,29,19))&~patch(p,(17,10,19,20))
    rockface(p,field,(17,20,19,21,6,7))
    layout(p,field,water=lake,liquid="pool")
    p.decorative=lake
    marker(p,18,25,"down","azure")
    chamber(p,"sea",{},flights=[(17,20,19,21)],glints=glimmer(p,"sea",6))
    p.land[lake]="pool"
    p.linking([(18,24),(18,12),(18,10),(14,8),(22,8)])


def headland(p,rock,trees=((69,67),(72,66),(76,68))):
    """A knoll is solid through the top of its ridge. A tall rock
    face at its southern foot anchors the doorway and hides no paths."""
    from .karst import block,vein
    support(p,{(int(x),int(y)) for y,x in np.argwhere(rock)})
    p.land[rock]="crag"
    def faces(pic):
        d=ImageDraw.Draw(pic)
        from .tiles import surface
        for y,x in np.argwhere(rock):
            i=int(x);j=int(y)
            exposed=not rock[y+1,x]
            v=speckle(i,j,7)
            pic.paste(block("sea",v%21,exposed or not rock[y+2,x],1),(i*16,j*16))
            if rock[y+2,x]:
                a=i*16;b=j*16
                pic.paste(surface("moss",v%7),(a,b))
                if not rock[y+3,x]:
                    d.line((a,b+10,a+6,b+11,a+15,b+9),fill="#aec46c",width=3)
                    d.line((a,b+13,a+6,b+14,a+15,b+12),fill="#48595a",width=3)
                if v%7==2:
                    d.ellipse((a+3,b+5,a+11,b+10),fill="#405c64")
                    d.line((a+4,b+6,a+7,b+3,a+10,b+6),fill="#85a0a1",width=3)
            if not rock[y-1,x]:
                a=i*16;b=j*16
                d.line((a,b,a+15,b),fill="#514c53",width=3)
                d.line((a,b+2,a+6,b+3,a+15,b+1),fill="#b4c0a1",width=2)
            if exposed and v%3==1:vein(d,i,j,"sea",2)
        for i,j in trees:
            leaf=sprite("tree")
            pic.paste(leaf,(i*16-leaf.width//2,j*16+12-leaf.height),leaf)
    p.depth.append(faces)
