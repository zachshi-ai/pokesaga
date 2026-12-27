"""Kalos coastal routes. The cliff and its beach are two walks with
different arrivals. The aquarium is the change of level between them.
"""
import numpy as np
from PIL import ImageDraw
from scipy import ndimage
from .details import mosaic,stairs
from .districts import fixture,support
from .plan import cells
from .promenades import fountain
from .kalos import (quarter,layout,patch,strip,oval,poly,route,marker,pin,place,signs,rail,
                    resident,habitat,woods,front,avenue,outdoor_fixtures,seat,threshold,
                    BROAD,RETURNS,cave,flowers,obstacle)
from .kalos import socket,runout,outlets,rise
from .parfum import connect
from .karst import chamber,vein
from .pavillon import room,rug,furniture,note,doors,install
from .tiles import speckle


connect("8","ambrette",(114,98),(70,5),"down")
connect("8","cyllage",(99,6),(97,124),"up")
connect("cyllage","10",(66,45),(66,123),"up")
threshold("cyllage","cave",112,80,"up")
threshold("8","ambrette_aquarium",99,95,"down")
threshold("ambrette_aquarium","8",4,8,"up")
threshold("ambrette_aquarium","ambrette",19,24,"down")
threshold("ambrette","ambrette_aquarium",54,11)
threshold("ambrette","center_ambrette",64,11)
threshold("ambrette","zone_46",76,25,"right")
threshold("9","zone_46",9,57,"left")
threshold("zone_46","9",18,6,"right")
threshold("zone_46","ambrette",3,6,"left")


def require(p,to,*flags,msg):
    found=False
    for w in p.warps:
        if w["to"]["map"]=="kalos_"+to and not w.get("boulevard_lane"):
            w["to"].update(kalos_requires=list(flags),kalos_denied=msg)
            found=True
    if not found:raise ValueError((p.id,to))


@quarter("cave",base="cave")
def paths(p):
    p.data["name"]="串连地洞"
    pin(p,spawn=(50,49),side8=(62,27),side9=(16,13))
    # Two lighting gradients meet at the high passage. The north
    # west shelf is available from Cyllage. Push east from that side.
    north=[(12,21),(12,17),(17,12),(22,12),(27,17),(27,24),(32,29),(58,29),(63,24),
        (71,24),(75,28),(75,32),(78,35),(82,35)]
    south=[(17,56),(17,52),(21,48),(32,48),(37,53),(46,53),(53,46),(59,46),(59,56)]
    left=[(28,48),(28,42),(23,37),(14,37),(11,40),(11,47),(17,53)]
    right=[(49,50),(55,56),(59,56)]
    rim=[(57,29),(57,35),(62,40),(71,40),(76,35)]
    p.treads=(north,south,left,right,rim,[(52,29),(52,48)])
    grade=strip(p,6,*north)|strip(p,6,*south)|strip(p,5,*left)|strip(p,4,*right)|strip(p,5,*rim)
    grade|=oval(p,(8,9,22,21),(21,12,30,21),(26,22,40,33),(42,26,56,33),
        (59,20,75,30),(70,27,85,36),(58,33,71,44),(30,44,42,56),(44,42,63,55),
        (5,33,21,44),(11,46,23,57),(42,51,51,58))
    grade&=~patch(p,(8,21,15,25),(14,56,20,60),(55,56,62,60),(78,35,86,41),
        (38,22,41,28),(38,30,41,35))
    grade|=patch(p,(12,21,12,21),(82,35,82,35),(17,56,17,56),(59,56,59,56),
                  (50,29,54,48),(40,29,41,29))
    grade&=~patch(p,(50,35,51,38),(53,35,54,38),(40,29,41,29))
    grade[29,40:42]=True
    grade[39:46,55:66]=False
    rockface(p,grade,(51,39,53,40,4,1),(26,19,28,20,6,4),(57,50,60,51,3,4))
    layout(p,grade)
    socket(p,(39,29),(40,29))
    socket(p,(52,38),(52,37))
    for x,y,target in [(12,21,"cyllage"),(82,35,"7_west"),(17,56,"8"),(59,56,"7_west")]:
        marker(p,x,y,"down",target)
    require(p,"cyllage","k_badge_2",msg="这边是遥香市后山。\n先从南侧洞口前往８号道路。")
    resident(p,55,49,"nurse","洞窟里的护士","沿黄石笋往西南走，出口通向８号道路。\n上层的青石笋指向遥香市。","left")
    p.npcs[-1]["heal"]=True
    resident(p,73,34,"hiker","测绘员","顺着青石笋往西是遥香市，岩石得从另一头推。\n要去古香镇，从７号道路找亮黄灯的南口。","right")
    signs(p,(24,50,"串连地洞　往西是８号道路，往东回７号道路。"),
          (49,42,"把圆石推落坑内便能回到上层。请先取得怪力和岩壁徽章。"),
          (35,27,"向东推石填坑，打通前往培育屋的近道。"))
    chamber(p,"limestone",{},flights=[(51,39,53,40),(26,19,28,20),(57,50,60,51)])
    from .dripstone import junction
    junction(p)
    p.linking([(59,55),(54,48),(52,39),(52,36),(55,29),(41,29),(38,29),(12,20)])
    p.linking([(17,55),(12,45),(19,37),(28,47),(42,53),(56,47),(59,55)])


@quarter("ambrette_aquarium",kind="inside")
def aquarium(p):
    pin(p,spawn=(19,21))
    room(p,(3,8,11,16),(10,7,28,18),(15,18,23,24),tone=2,floor="quay",zoom=1.87,
         windows=[(12,7,3),(18,7,3),(26,7,2)])
    rug(p,(17,18,21,23),(4,11,11,13),tone=1,pattern=1)
    install(p,("tanks",9,9),("tanks",15,9),("tanks",25,9),("tanks",14,16),("tanks",25,16))
    p.depth.append(lambda pic:[glazing(pic,x,y,i)for i,(x,y)in enumerate([(9,9),(15,9),(25,9),(14,16),(25,16)])])
    furniture(p,("sofa",5,16,4),("pier",17,16),("pier",22,16),("green",3,16),
           ("green",28,7),("green",15,23),("green",23,23),("desk",20,12,3))
    note(p,9,9,"这边是海边的浅水鱼。往左下楼就是８号道路的沙滩。")
    note(p,15,9,"岩礁区　用不同的钓竿，遇见的伙伴也会不同。")
    note(p,25,9,"古代海床展区　修复化石请前往镇东的化石研究所。")
    resident(p,21,11,"scientist","研究员","南边正门通往古香镇。要去海边，沿着展柜往左，走西边的小门。")
    resident(p,7,14,"schoolkid","参观的小孩","我们来的时候在山上，出门的时候却在沙滩上！","up")
    stairs(p,4,9,5,10)
    require(p,"8","k_fossil",msg="通往海边的通道还在清理。\n先去闪耀洞窟帮研究员找回化石。")
    p.linking([(4,9),(6,12),(14,12),(19,15),(19,23)])


@quarter("8",base="lawn")
def muraille(p):
    p.attendees.update(("side10","side11","side12"))
    pin(p,spawn=(120,25),meet=[(119,23),(122,24)],side8=(135,45),side6=(97,87),side4=(91,78),
        side10=(93,64),side11=(103,28),side12=(70,56),
        train=[(124,31,"right"),(117,71,"left"),(141,59,"left"),(84,65,"right"),
        (123,89,"down"),(91,41,"left"),(87,22,"up"),(79,33,"up"),
        (134,39,"down"),(82,82,"right"),(82,13,"right")])
    # In the south, the lower gate leads straight into the aquarium,
    # whereas the top of the cliff joins the north end of the town.
    upper=[(120,18),(120,27),(125,32),(134,32),(138,36),(138,44),(132,50),
        (124,50),(118,56),(118,62),(125,69),(125,76),(130,81),(130,87),(124,93),(116,93),
        (114,95),(114,98)]
    ridge=[(131,32),(131,40),(126,45),(117,45),(114,48),(114,59),(118,59)]
    belvedere=[(133,49),(133,57),(138,62),(144,62),(148,66),(148,71),
               (143,76),(131,76),(125,72)]
    terrace=[(120,64),(115,69),(115,73),(119,77),(119,84),(125,90)]
    high=oval(p,(114,18,128,28),(123,27,139,36),(123,36,141,47),(114,39,121,51),
        (110,52,123,65),(118,61,128,73),(127,49,141,60),(134,56,149,66),(136,67,153,78),
        (111,69,123,78),(119,75,136,91),(111,85,127,96))
    high|=strip(p,7,*upper)|strip(p,6,*ridge)|strip(p,6,*belvedere)|strip(p,5,*terrace)
    high&=patch(p,(110,17,153,95),(113,96,115,98))
    high[:19,115:126]=False
    high[18,120]=True
    high|=patch(p,(110,76,122,83))
    # Alcove entered by placing a single rock in the socket below it.
    high&=~patch(p,(111,77,111,82),(113,78,113,79),(112,77,113,77),
                 (111,81,113,82),(114,79,114,79),(114,81,114,82))
    high[77,112]=True
    high[77:81,112]=True
    high[80,113]=True
    high[76:78,110:113]=True
    shore=[(99,6),(99,15),(94,20),(94,30),(99,35),(99,43),(94,48),(94,60),
           (88,66),(88,74),(93,79),(98,79),(101,82),(101,90),(99,92),(99,95)]
    beach=oval(p,(87,10,107,22),(83,17,106,34),(91,29,105,45),(88,38,102,47),
              (84,44,107,62),(85,58,99,76),(82,65,99,79),(87,74,105,87),(89,84,105,95))
    beach|=strip(p,8,*shore)
    beach&=patch(p,(79,9,105,94),(98,6,100,9),(99,95,99,95))
    beach|=patch(p,(95,12,108,21),(93,29,105,37),(91,75,99,80))
    beach&=~patch(p,(103,75,110,86),(103,8,110,25))
    # Swimmers get the clear side of each bay, fishers its projecting
    # point and the sky trainers a lookout above the beach.
    shoal=oval(p,(67,54,73,59))
    beach|=patch(p,(90,39,94,43),(92,62,96,68),(88,76,95,80))
    beach&=~patch(p,(82,63,85,67))
    low=beach|shoal
    water=poly(p,(63,7),(89,6),(97,9),(94,19),(97,36),(98,60),(88,69),
               (90,76),(92,85),(95,92),(89,96),(66,96),(60,83),(55,66),(59,46),(55,30))
    water|=ndimage.binary_dilation(beach,iterations=6)&patch(p,(60,10,94,93))
    head=patch(p,(86,20,91,22),(90,39,95,42))
    edge=patch(p,(81,16,90,24),(83,37,93,44))
    beach[edge]=False
    beach|=head
    low=beach|shoal
    water|=edge
    water&=~low
    water&=~oval(p,(64,18,72,25),(72,36,76,40),(84,52,87,54),(64,72,73,78),(77,87,80,88))
    route(p,3,*upper)
    for side in (ridge,belvedere,terrace):route(p,2,*side,k="dirt")
    route(p,2,(112,75),(112,80))
    route(p,2,(139,57),(142,60),(142,62),k="dirt")
    route(p,3,*shore,k="shell")
    route(p,2,(94,19),(89,19),(87,21),k="shell")
    route(p,2,(99,41),(92,41),k="shell")
    route(p,2,(96,49),(101,49),(101,54),(95,59),k="shell")
    p.square("plank",(90,39,95,42),(86,20,91,22))
    grass=patch(p,(125,27,130,32),(134,38,136,43),(114,46,118,50),(119,41,124,47),
        (130,50,134,54),(137,70,141,76),(119,65,122,70),(117,76,120,79),(112,87,117,91))
    for x,y in p.reserved:grass[y,x]=False
    layout(p,high|low,water=water,bank="bluff",liquid="sea",grass=grass)
    # The sea is a separate terrace under a continuous spine of rock.
    p.data["street_disjoint"]=True
    p.land[low]="sand"
    woods(p,ndimage.binary_dilation(high,iterations=5)&patch(p,(127,12,156,16),(134,28,161,42),
          (118,35,129,39),(149,48,158,82),(122,80,141,105)))
    p.swimmers={(84,65),(79,33),(82,82),(82,13)}
    cave(p,120,18,"cave")
    marker(p,99,95,"down","ambrette_aquarium")
    marker(p,99,6,"up","cyllage")
    marker(p,114,98,"down","ambrette")
    rail(p,"piling",(95,91,97,91),(102,91,104,91))
    mooring(p,86,20,91,22)
    mooring(p,90,39,95,42)
    rail(p,"fence",(114,22,116,22),(112,44,112,48),(110,57,110,62),(110,70,110,74),
         (121,95,125,95),(142,57,146,57),(141,64,145,64))
    rise(p,117,60,119,61,6,4,"rock")
    rise(p,129,83,131,84,5,6,"rock")
    socket(p,(112,78),(112,79))
    outdoor_fixtures(p,trees=[(124,25),(140,42),(127,54),(114,65),(134,63),
             (144,74),(120,91),(101,16),(102,37),(99,55),(95,75),(104,89)])
    place(p,"rock",(111,53),(133,87),(120,72),(137,66),(91,16),(100,22),(91,35),(102,53),
          (88,61),(87,75),(99,83),(94,89),(69,58))
    for x,y in [(91,56),(95,26),(96,83),(101,43)]:
        obstacle(p,x,y,"rock",(x+1,y))
        p.objects[-1]["street_from"]=[99,94] # aquarium, lower beach
    seat(p,128,42,"从高处望下去，能看见岩石另一边钓鱼的人。")
    resident(p,100,89,"sailor","引路的船员","走身后的通道能回到古香镇。沿海滩向北，过了栈桥就到遥香市了。","left")
    signs(p,(123,21,"串连地洞南口　沿崖顶走到南端就是古香镇。"),
          (121,55,"东面是眺望台。往南下石阶，转过山角就到古香镇。"),
          (114,93,"想下到海滩？到古香镇水族馆找西侧出口。"),
          (101,80,"沙滩步道　向北通往遥香市，向南通往水族馆。"),
          (97,12,"浅滩上的石头可以用碎岩打开。潮间带里常能找到宝物。"))
    flowers(p,"yellow",(118,27,123,30),(128,38,132,44),(122,51,126,54),(134,56,139,59),
        (142,68,146,73),(115,68,119,73),(124,81,129,85),(131,85,135,91))
    p.bed("iris",(122,19,124,23),(121,69,124,71),(122,93,125,95))
    strand(p,low)
    grotto(p,99,95)
    ridges(p,high,beach)
    p.linking([(120,19),(125,32),(138,39),(123,50),(118,57),(124,68),(130,85),(114,97)])
    p.linking([(99,94),(96,84),(87,71),(94,61),(94,40),(98,22),(99,7)])
    p.sail((91,53),(85,50),(73,54),(70,55),(75,59),(78,71),(80,85),(94,86))


def strand(p,mask):
    """Wrack and foam along the high tide contour. Drift lines break
    near ladders, trainers, paving and every marked item."""
    from .native import coords
    dist=ndimage.distance_transform_cdt(~p.wet,metric="taxicab")
    border=mask&p.dry&(p.road=="")
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(coords(border)-p.reserved-p.cover):
            if p.road[y,x]:continue
            n=speckle(x,y,1)
            u=16*x+8;v=16*y+7
            if dist[y,x] in [2,3] and n%4:
                for j in (0,1):
                    a=u-4+j*6;c=v+j*5-1
                    d.line((a-3,c,a-1,c+1,a+1,c,a+3,c),fill="#d1a169")
                    d.line((a-3,c+1,a-1,c+2,a+2,c+1),fill="#fff5bd")
                if n%8==1:
                    d.pieslice((u-4,v-3,u+4,v+3),190,350,fill="#f4b27e",outline="#b77d69")
                    d.line((u-1,v-3,u,v-1,u+2,v-3),fill="#fff5dc")
            elif dist[y,x]>=5:
                if n%24==1:
                    d.ellipse((u-5,v,u+6,v+3),fill="#d4b271")
                    for delta in (-5,-3,1,3,5):
                        d.line((u+delta//2,v+1,u+delta,v-5+abs(delta)//2),fill="#7c9e52",width=2)
                        d.point((u+delta,v-6+abs(delta)//2),fill="#c6d66d")
                elif n%31==17:
                    for j in (-4,2,5):
                        b=v+j%3*2
                        d.ellipse((u+j-2,b-1,u+j+2,b+1),fill="#c49367")
                        d.point((u+j-1,b-1),fill="#ffebb0")
    p.depth.append(draw)


def ridges(p,upper,lower):
    """Visible strata where a coast runs below a high grassy shelf.
    Work only on the intervening wall, never on planted or wet ground."""
    from .native import coords
    footprint=p.fixed&~p.wet
    high=ndimage.distance_transform_cdt(~upper,metric="chessboard")
    low=ndimage.distance_transform_cdt(~lower,metric="chessboard")
    rock=footprint&(low>0)&(high>0)&(high<=11)&(low<=12)
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(coords(rock)-p.cover-p.support):
            j=high[y,x];i=low[y,x]
            n=speckle(x,y,12)
            u=x*16;v=y*16
            if j in (3,7) and i>=3 and (y//3+j)%5==0:
                d.polygon([(u,v),(u+15,v),(u+15,v+15),(u+12,v+15),(u+9,v+9),
                          (u+3,v+10),(u+1,v+4)],fill="#c18464")
                d.line((u+7,v,u+11,v+3,u+10,v+7,u+14,v+12),fill="#edb38a",width=2)
            if j>1 and i>2 and n%5==1:
                d.line((u+2,v+6,u+6,v+3,u+12,v+5),fill="#9e6958",width=2)
                d.line((u+3,v+4,u+6,v+3,u+10,v+4),fill="#f6c499")
            if i==2 and j>=4 and n%7 in (0,2):
                for a in range(2,13,4):
                    d.line((u+a,v+8,u+a+3,v+4),fill="#94644d",width=2)
                    d.line((u+a,v+6,u+a+1,v+3),fill="#97ac50",width=2)
    p.depth.append(draw)


def grotto(p,x,y):
    """Recessed stairs, not a strip of sand running into stone."""
    from .karst import steps
    def draw(pic):
        d=ImageDraw.Draw(pic)
        a=x*16;v=y*16+16
        d.rectangle((a-14,v,a+29,v+20),fill="#704a48",outline="#553944")
        steps(d,x,y+1,x,y+1)
        for j in (a-16,a+16):
            d.rectangle((j,v-3,j+15,v+19),fill="#ae8163",outline="#66444d")
            d.rectangle((j-1,v-5,j+16,v+1),fill="#d9ae86",outline="#775656")
            d.line((j,v-4,j+15,v-4),fill="#ffe1aa")
        d.line((a,v+17,a+15,v+17),fill="#432e44",width=5)
    p.depth.append(draw)


def mooring(p,l,t,r,b):
    def draw(pic):
        d=ImageDraw.Draw(pic)
        vertical=b-t>r-l
        y0=t*16;y1=(b+1)*16-2
        x0=l*16;x1=(r+1)*16-1
        # Low rubbing strips and inset tie rings along the two sides leave
        # both ends open. Surf and fishing still work over the low edge.
        for sign in (-1,1):
            def point(i,r):
                if vertical:return (x1-r if sign>0 else x0+r,y0+i)
                return (x0+i,y1-r if sign>0 else y0+r)
            w=(y1-y0) if vertical else (x1-x0)
            for inset,k in enumerate(("#513945","#88503f","#fad490","#bc7e4e","#734343")):
                d.line((point(0,inset),point(w,inset)),k)
            for i in range(15,w-8,18):
                a,b1=point(i,2)
                d.ellipse((a-2,b1-2,a+2,b1+2),"#adb5af","#57414a")
                d.point((a,b1),"#493c4c")
        for v in [y0,y1]:
            d.line((l*16,v,(r+1)*16-1,v),fill="#694548",width=2)
            for x in (l,r):
                x=x*16+(3 if x==l else 12)
                d.rectangle((x-3,v-3,x+3,v+6),fill="#935943",outline="#563d47")
                d.ellipse((x-3,v-6,x+3,v-1),fill="#ebc67e",outline="#654349")
                d.line((x-1,v-3,x+1,v-3),fill="#9c603c")
    p.depth.append(draw)


def glazing(pic,x,y,level):
    """Individual exhibits: an eelgrass shoal, a reef, a bed of
    ammonites, a school in open water, a small rocky kelp habitat."""
    u=x*16+8;v=(y+1)*16-25
    d=ImageDraw.Draw(pic)
    base,light,deep=[("#6ab0ae","#99d2bc","#39828a"),("#6d9fc4","#9ccede","#51789d"),
       ("#9ca691","#cad0ae","#6c7d70"),("#5599be","#85c3d5","#415b8a"),
       ("#5ca494","#89c2a3","#436e81")][level]
    d.rectangle((u-33,v-10,u+32,v+10),fill=base)
    d.rectangle((u-33,v-10,u+32,v-7),fill=light)
    d.line((u-33,v+9,u+32,v+9),fill=deep,width=3)
    for i in range(0,63,4):
        a=u-31+i
        q=speckle(a,v,0)
        d.line((a-1,v+7-q%2,a+2,v+7-q%2),fill="#d8c893" if level==2 else light)
        if level in (0,4) and (i<18 or i>46):
            d.line((a,v+8,a-2,v+4,a+1,v+1,a+1,v-q%6),fill="#2c6358",width=2)
            d.line((a,v+7,a-3,v+2),fill="#aed68a")
        if level==1 and i%12==0:
            d.line((a,v+8,a+2,v+4,a+1,v),fill="#b05762",width=2)
            d.line((a+2,v+5,a-3,v+3,a-3,v+1),fill="#e19880",width=2)
    if level==2:
        for i in (-20,-7,7,19):
            a=u+i
            d.ellipse((a-6,v-4,a+6,v+7),fill="#bca076",outline="#75594a")
            d.arc((a-4,v-3,a+4,v+4),-135,156,fill="#f2df9b",width=2)
            d.arc((a-3,v-1,a+2,v+3),33,300,fill="#805d4b",width=2)
    else:
        for i in range([3,3,0,6,2][level]):
            a=u+(i%3-1)*15+3
            b=v-3+i%2*5+i//3*3
            c=["#f5bb66","#fbdd89","", "#91e0f9","#ec9a6c"][level]
            d.polygon([(a-2,b),(a-6,b-2),(a-6,b+2)],fill=c)
            d.ellipse((a-3,b-2,a+3,b+2),fill=c,outline="#4e6074")
            d.point((a+1,b),fill="#283d59")
    for a in [u-26,u+26]:d.line((a-4,v-4,a+1,v-9),fill="#cbf0ea",width=2)


@quarter("ambrette",path="sandstone")
def promontory(p):
    pin(p,spawn=(60,24),side4=(41,39),side8=(56,35))
    route(p,3,(70,5),(70,12),(67,15),(54,15),(50,19),(50,26),(53,29),(68,29),(72,25),(76,25))
    route(p,3,(60,15),(60,36),(56,40),(48,40))
    for x,y in [(54,11),(64,11),(55,22),(68,22),(53,33)]:
        route(p,2,(x,y+1),(x,15 if y<16 else 29 if y<30 else 40))
    p.plaza("sandstone",(55,24,65,33),(54,12,64,17))
    route(p,2,(64,29),(69,34),(69,41),(65,45),(53,45),(48,40),k="trail")
    route(p,2,(51,40),(46,35),(46,26),(50,22),k="trail")
    headland=poly(p,(48,5),(61,2),(67,4),(74,11),(74,19),(77,21),(77,28),(74,33),
          (74,46),(62,50),(54,50),(48,47),(43,39),(43,27),(46,23),(46,13))
    room_below=oval(p,(36,35,57,49),(47,41,75,56))
    shore=room_below&~headland
    jetty=patch(p,(38,38,46,41))
    water=poly(p,(11,4),(36,4),(43,8),(43,17),(39,22),(39,32),(49,41),
            (61,49),(76,38),(79,48),(76,68),(62,74),(26,72),(15,57),(13,32))
    water|=ndimage.binary_dilation(shore,iterations=5)&patch(p,(19,12,79,64))
    islets=oval(p,(24,22,29,26),(20,38,25,46),(25,40,31,47),(36,55,41,60),
                (54,63,57,67),(62,55,65,59))
    ground=headland|shore|patch(p,(69,5,71,13),(71,24,76,26))|jetty
    ground&=~patch(p,(70,0,82,4),(69,3,69,4),(72,3,76,7),(77,22,82,28))
    inlet=patch(p,(32,35,42,43))&~jetty
    ground&=~inlet
    water|=inlet
    water&=~(ground|islets)
    p.square("plank",(38,38,46,41))
    layout(p,ground,water=water,liquid="sea",bank="bluff")
    p.land[shore&p.dry]="sand"
    woods(p,p.fixed&~islets&patch(p,(55,0,85,18),(75,17,85,33)))
    front(p,"ambrette_aquarium","$sea",mat="slate")
    front(p,"center_ambrette","@clinic",mat="rose")
    front(p,"ambrette_fossil_lab","$fossil",mat="slate")
    front(p,"zone_50","$maple")
    front(p,"ambrette_hotel","$hotel",mat="cocoa",depth=6)
    marker(p,70,5,"up","8")
    marker(p,76,25,"right","zone_46")
    rise(p,59,33,61,34,2,6)
    rise(p,68,37,70,38,2,0)
    rail(p,"piling",(47,13,47,18),(44,25,44,32),(47,34,47,36),(48,44,50,44),
        (52,47,59,47),(66,47,70,47))
    rail(p,"white",(49,13,52,13),(65,17,70,17),(62,19,62,23),(48,31,48,32),
        (63,32,65,32),(71,33,71,38))
    outdoor_fixtures(p,trees=[(50,10),(59,11),(73,15),(64,22),(49,27),(73,31),
        (64,37),(53,43),(66,44),(49,36)],
        lamps=[(57,13),(62,13),(57,24),(64,25),(71,24),(56,34),(58,36),(62,36),(49,38)])
    seat(p,50,16,"从水族馆出来，海风里都带着礁石的气味。")
    seat(p,65,35,"沿着石阶走到旧码头，钓鱼的人就坐在前面。")
    resident(p,56,12,"tuber","小游客","穿过水族馆就能下到沙滩。妈妈说别把沙子带进展厅。","left")
    resident(p,70,26,"scientist","化石研究员","化石研究所在这里。往东过关口，骑上独角犀牛去９号道路。","right")
    resident(p,51,41,"sailor","退休船员","那边的老伙计现在随身带着两根钓竿，没准他愿意分你一根。","left")
    signs(p,(68,11,"古香镇　西边的水族馆连通海滩，东边的关口通往９号道路。"),
          (65,24,"化石研究所　化石鉴定与复原。"),
          (58,32,"下石阶向西到旧码头。往南走，可以在潮池旁散步。"))
    for x,y in [(57,50),(49,46),(68,49)]:
        obstacle(p,x,y,"rock",(x+1,y))
    p.bed("mix",(53,12,53,14),(66,12,68,14),(52,25,54,26),(55,35,56,37),(62,33,63,36))
    p.bed("iris",(72,13,74,16),(54,16,56,18),(66,31,67,32),(47,29,48,33))
    mooring(p,38,38,46,41)
    strand(p,shore)
    p.linking([(70,6),(64,12),(54,12),(55,23),(68,23),(75,25),(60,28),(53,34),(43,40)])
    p.sail((43,40),(37,40),(33,38),(31,20),(20,19),(18,53),(45,65),(58,56),(55,50))


@quarter("ambrette_fossil_lab",kind="inside")
def workshop(p):
    pin(p,spawn=(10,24),meet=[(10,17),(13,16)],side1=(16,12),side2=(7,12))
    room(p,(5,9,22,22),(7,23,15,26),(9,27,11,27),(12,6,20,9),tone=2,floor="pavers",
         windows=[(7,9,3),(14,6,4)],zoom=1.87)
    rug(p,(9,19,11,26),(13,11,17,14),tone=1)
    install(p,("samples",7,10),("samples",9,14),("workbench",18,8),("packer",16,16),
        ("workbench",20,21))
    furniture(p,("shelf",5,17,3),("shelf",5,19,3),("desk",17,12,3),("pier",12,9),
        ("green",6,22),("work",20,10,3),("shelf",13,24,3),("green",7,24))
    note(p,7,10,"标本柜里一边放着颚骨，一边放着像扇子一样展开的骨架。")
    note(p,16,16,"复原装置　把找到的化石交给里面的研究员。")
    resident(p,14,22,"clerk","接待员","往里走，蓝色地毯那头可以复原化石。研究所的同事去了东边的闪耀洞窟。","left")


threshold("cyllage","zone_171",67,102)
threshold("cyllage","zone_167",73,92)
threshold("cyllage","gym_cyllage",113,112)


def leg(p,*line):
    # Five racing lines. Count an entire cross-section, not just one
    # pixel in the centre of a lane. Ordered, directional checks.
    route(p,5,*line,k="slate")
    for x,y in line:p.square("slate",(x-2,y-2,x+2,y+2))


def checkpoint(pic,x,y,dx,dy,num):
    d=ImageDraw.Draw(pic)
    u=x*16+8;v=y*16+8
    for j in range(-8,8):
        for i in range(-1,1):
            a=u+5*(dx*i-dy*j)-(5 if dx<0 or dy>0 else 0)
            b=v+5*(dy*i+dx*j)-(5 if dy<0 or dx<0 else 0)
            color=("#fff0cc" if (i+j)%2 else "#eaa663" if num else "#414258")
            d.rectangle((a,b,a+4,b+4),fill=color)
    for j in range(2):
        span=14+j*8
        d.line([(u+dx*(span+n)-dy*k,v+dy*(span+n)+dx*k)for n,k in [(0,-6),(6,0),(0,6)]],
               fill="#ffcd72",width=3)


@quarter("cyllage",path="promenade")
def course(p):
    pin(p,spawn=(90,96),meet=[(103,98)],side1=(64,88),side8=(92,105))
    p.arrivals.add((103,77))
    # The west steps join Route 10 at the foot of the menhirs.
    # A single underpass runs to the interregional mountains.
    route(p,3,(97,124),(97,117),(103,111),(103,87),(98,82),(98,75),(94,71),(79,71),
          (73,77),(73,84),(69,88),(69,105),(73,109),(87,109),(92,114),(97,114))
    route(p,3,(66,45),(66,61),(71,66),(71,70),(75,74))
    route(p,3,(69,96),(103,96))
    route(p,3,(83,71),(83,96))
    route(p,3,(91,82),(91,96))
    route(p,3,(82,96),(82,108))
    route(p,3,(73,85),(99,85))
    route(p,2,(69,88),(60,88))
    route(p,3,(112,80),(112,84),(103,84))
    route(p,2,(103,76),(103,84))
    route(p,3,(98,116),(113,116),(113,112))
    for x,y in [(82,92),(73,92),(93,92),(91,76),(67,102),(82,102),(98,111),(74,66),(83,70),(78,81)]:
        route(p,2,(x,y+1),(x,y+4))
    p.plaza("promenade",(85,93,97,100),(78,82,88,88),(76,69,84,76),(98,83,106,90))
    p.square("plank",(64,52,68,58),(58,87,65,89))
    # Choose a continuous loop of switchbacks around the gym and
    # overlook. The trainer, shop and referee are off the timed lane.
    track=[(107,98),(107,90),(117,90),(117,70),(121,66),(128,66),(132,70),(132,102),
        (128,106),(123,106),(123,116),(107,116),(107,98)]
    leg(p,*track)
    route(p,3,(97,96),(105,96))
    route(p,3,(101,87),(107,87),(107,89))
    route(p,3,(123,119),(116,119),(113,116))
    coast=poly(p,(62,57),(83,57),(93,64),(101,66),(101,78),(107,83),(108,105),(119,108),
           (119,118),(101,122),(86,120),(71,115),(62,106),(62,96),(59,92),(64,85),(67,77),(62,67))
    bank=oval(p,(56,72,73,96),(55,89,66,104),(57,97,77,113),(69,107,87,117))
    top=patch(p,(62,45,70,62),(69,59,87,75),(86,70,105,81),(99,76,113,84),(94,120,100,124),
         (121,73,124,80),(94,103,115,118),(63,83,86,106),(77,70,98,86),(66,97,72,103))
    # Coast remains connected to the inlet but the north arm can't
    # float all the way to the door of Route 10.
    run=strip(p,5,*track)
    roads=(p.road!="")&~run
    shore=bank&~coast
    ground=coast|bank|top|ndimage.binary_dilation(roads,iterations=2)|ndimage.binary_dilation(run,iterations=2)
    ground&=~patch(p,(55,39,64,47),(68,39,79,47),(58,42,78,44),(61,52,63,58),(69,52,87,58),
         (90,123,95,126),(99,123,104,126),(95,125,98,126),(99,74,102,77))
    cove=poly(p,(32,54),(82,50),(95,51),(90,56),(76,58),(61,62),(67,79),(57,98),
            (68,112),(89,116),(95,125),(74,126),(53,124),(29,109),(24,87))
    cove|=ndimage.binary_dilation(shore,iterations=9)
    jetty=patch(p,(58,87,65,89))
    inlet=patch(p,(52,85,62,92))
    ground=(ground&~inlet)|jetty
    cove|=inlet|patch(p,(48,52,84,58))
    cove&=~oval(p,(37,68,44,72),(32,86,37,88),(44,109,55,117),(41,116,46,120),
          (73,119,76,123),(47,93,54,98),(46,61,55,64))
    cove&=~ground
    layout(p,ground,water=cove,bank="chalk",liquid="sea")
    p.land[shore&p.dry]="sand"
    woods(p,p.fixed&patch(p,(50,39,102,52),(71,56,98,66),(79,56,93,68),(93,117,99,126)))
    front(p,"center_cyllage","@clinic",mat="rose")
    front(p,"zone_161","$hotel",mat="cocoa")
    front(p,"zone_163","$cocoa")
    front(p,"cyllage_bike_shop","$wheel",mat="slate")
    front(p,"zone_166","$couture")
    front(p,"zone_167","$cress")
    front(p,"zone_168","$rose")
    front(p,"zone_169","$loire")
    front(p,"zone_170","$rue")
    front(p,"zone_171","$maple")
    front(p,"gym_cyllage","$crag",mat="slate",depth=6)
    cave(p,112,80,"cave",slope=(4,1,7))
    marker(p,97,124,"down","8")
    marker(p,66,45,"up","10")
    # The active interregional transfer is a left press *on* the pad.
    p.arrow(103,76,"left")
    rise(p,65,60,67,61,1,1)
    rise(p,101,80,104,81,1,3)
    rise(p,112,114,114,114,1,1)
    rail(p,"piling",(64,49,64,51),(68,49,68,51),(63,60,63,66),(61,94,61,99),
        (72,113,77,113),(80,113,84,113))
    rail(p,"iron",(110,94,110,102),(114,76,114,78),(120,76,120,86),
         (114,93,117,93),(126,91,126,97),(106,86,113,86),(110,106,116,106),
         (125,70,127,70),(122,63,126,63))
    rail(p,"white",(77,93,77,94),(88,89,88,92),(88,100,88,103),(64,69,68,69),
        (88,75,88,77),(77,104,77,106),(94,116,94,118))
    mooring(p,58,87,65,89)
    outdoor_fixtures(p,trees=[(71,63),(78,67),(89,68),(96,77),(69,79),(86,81),(80,86),
         (65,93),(68,110),(75,101),(88,105),(93,100),(98,88),(88,112),(105,120)],
         lamps=[(69,66),(77,69),(80,72),(87,73),(100,84),(68,84),(77,83),(78,95),(86,94),
                (96,94),(98,100),(71,106),(85,106),(102,109),(110,114),(116,114),(102,78)])
    signs(p,(68,62,"北边过桥　１０号道路，通往石香镇。"),
          (85,83,"从市中心向南到宝可梦中心和自行车店。沿着车道往北可以去串连地洞。"),
          (100,94,"沿海车道　起点在东面。道馆在赛道南端，过了起点沿左侧走。"),
          (104,78,"跨地区山道　站在箭头上向左走，前往伽勒尔。"),
          (110,82,"串连地洞　请从这端使用怪力打通近路。"),
          (96,118,"遥香市　道馆在东北，向西走到海滨住宅，向南去８号道路。"))
    seat(p,67,74,"有人带了望远镜来，想看远处石阵上盘旋的鸟。")
    seat(p,73,107,"比赛开始时，连海浪的声音都会被助威声盖住。")
    seat(p,122,76,"站在弯道内侧可以看见整座城市。")
    resident(p,95,95,"rocker","车行的学徒","自行车店就在旁边。试好车了吗？沿着右边的路走，找起点的计圈员。")
    resident(p,65,90,"fisherman","栈桥钓手","码头上的小家伙在找爱心鱼。钓到的话，问问他想拿什么交换。","up")
    resident(p,77,75,"lass","试衣的游客","沿着长桥往北走就是石阵。穿得太轻，风会把帽子吹跑。","left")
    resident(p,103,103,"camper","计圈员","向北出发，顺时针通过三道橙线，再骑回黑白起点线。","right")
    p.npcs[-1]["kalos_circuit"]=True
    p.data["kalos_circuit"]=[[107,101,0,-1,0],[117,81,0,-1,1],[132,95,0,1,2],[114,116,-1,0,3]]
    # The promenade crosses the track at grade. A lap has to stay on
    # the asphalt and cannot cut through the courtyard or the gym.
    leg(p,*track)
    rows=[]
    for y,line in enumerate(p.road=="slate"):
        cells=np.flatnonzero(np.diff(np.r_[False,line,False])).reshape(-1,2)
        if len(cells):rows.append([y,*map(int,cells.flatten())])
    p.data["kalos_track"]=rows
    p.depth.insert(0,lambda pic:circuit_trim(p,pic,track))
    p.depth.append(lambda pic:[checkpoint(pic,*pt) for pt in p.data["kalos_circuit"]])
    p.bed("mix",(72,68,74,69),(77,74,79,75),(91,79,95,81),(74,94,76,95),(84,102,87,103),
          (90,98,94,100),(95,112,97,114),(65,103,66,105),(110,113,111,114),(115,113,116,114))
    p.bed("iris",(74,83,76,84),(80,94,81,95),(83,93,85,94),(90,93,92,94),(88,73,89,75),(67,70,69,72))
    strand(p,shore)
    # Orient the rider at the two blind corners.
    p.bed("mix",(90,105,94,106),(72,100,74,102),(101,114,102,116),(84,77,86,79))
    for x,y in ((61,78),(65,107),(79,112),(58,100)):
        obstacle(p,x,y,"rock",(x+1,y))
    p.linking([(97,123),(98,115),(113,113),(103,99),(93,93),(82,93),(69,88),(59,88),
        (73,85),(91,77),(103,77),(112,81),(83,71),(66,46)])
    p.linking(track)
    p.sail((63,88),(56,88),(52,79),(51,68),(59,56),(50,60),(32,74),(43,98),(56,108),(69,115),(75,111))


def display_bike(pic,x,y,body):
    d=ImageDraw.Draw(pic)
    u=x*16;v=y*16
    ink="#33425b"
    d.rounded_rectangle((u,v+6,u+45,v+15),radius=4,fill="#788697",outline=ink)
    d.line((u+5,v+8,u+40,v+8),fill="#fbf6e0",width=2)
    for a in (u+10,u+35):
        d.ellipse((a-9,v-10,a+9,v+8),outline=ink,width=3)
        d.ellipse((a-6,v-7,a+6,v+5),outline="#ffedc3")
        d.line((a-4,v+3,a+4,v-5),fill="#e0c797")
        d.line((a-4,v-5,a+4,v+3),fill="#e0c797")
    for width,tint in [(4,ink),(2,body)]:
        d.line([(u+a,v+b) for a,b in [(10,-1),(18,-11),(29,-11),(20,0),(10,-1)]],fill=tint,width=width)
        d.line((u+16,v-15,u+20,v),fill=tint,width=width)
        d.line((u+35,v-1,u+28,v-16),fill=tint,width=width)
    d.line((u+26,v-17,u+33,v-17),fill=ink,width=3)
    d.line((u+12,v-16,u+19,v-16),fill=ink,width=3)
    d.ellipse((u+18,v-2,u+22,v+2),fill="#f8f7cc",outline=ink)


@quarter("cyllage_bike_shop",kind="inside")
def cycles(p):
    pin(p,spawn=(7,8))
    room(p,(2,4,14,9),(4,10,12,10),(6,11,8,11),tone=4,windows=[(3,4,3),(11,4,3)])
    rug(p,(5,7,10,9),tone=2,pattern=1)
    furniture(p,("green",2,4),("green",14,4),("work",7,4,3),("shelf",11,4,2),
        ("desk",9,6,2),("seat",3,9,2),("green",12,10))
    for x,y,body in [(3,6,"#ffd055"),(11,8,"#75d987")]:
        support(p,cells(x,y,x+2,y))
        p.depth.append(lambda pic,x=x,y=y,body=body:display_bike(pic,x,y,body))
    resident(p,8,6,"clerk","车店老板","你也是来挑车的吗？")
    p.npcs[-1]["kalos_cycles"]=True
    resident(p,5,8,"youngster","小车手","遇到行人记得慢一点。出了店，沿右边的大路就能找到赛道。","up")


@quarter("zone_46",kind="inside")
def rhyhorn_station(p):
    pin(p,spawn=(8,6))
    room(p,(3,6,18,7),(5,4,16,9),(7,3,14,10),tone=3,windows=[(7,3,2),(12,3,2)])
    rug(p,(5,6,16,7),pattern=1)
    furniture(p,("chart",10,3,2),("shelf",6,4,2),("desk",8,5,2),
        ("green",15,4),("green",7,10),("seat",10,10,3),("green",14,10))
    resident(p,10,5,"ranger","山道管理员","右边是９号道路。走上碎石路会有独角犀牛来接你，踏上平地就能下地走路。")
    resident(p,15,8,"hiker","探矿人","从最东头往北走到岩壁脚下。洞里的黑影可能会突然扑过来。","left")


def mount(p,mask,species):
    """Every rough tile receives a saddle. Transitions to firm ground
    dismount in place, never teleport the rider or restore stale state."""
    mask=mask&p.dry
    p.data["kalos_cycling"]=False
    p.data["kalos_ride"]=species
    p.data["physics"]["saddle"]=mask.astype(int).tolist()
    if species in (111,473):habitat(p,mask,"rough_terrain")


@quarter("9",base="dust",path="dirt")
def spire(p):
    pin(p,spawn=(16,57),train=[(91,60,"left")])
    path=[(9,57),(25,57),(30,52),(37,52),(43,58),(43,68),(47,72),(61,72),(67,66),
        (67,58),(71,54),(78,54),(84,60),(95,60),(95,46)]
    track=[(30,53),(30,62),(25,67),(25,73),(29,77),(38,77),(43,72),(43,66)]
    cut=[(60,72),(65,77),(74,77),(82,69),(82,58)]
    ledge=[(79,72),(83,76),(90,76),(95,81),(100,81),(104,77),(104,72),(98,66),(95,66),(95,60)]
    stop=patch(p,(9,57,14,57),(12,55,18,60),(15,52,24,62),(22,54,26,60))
    stop|=oval(p,(38,58,49,67),(48,69,56,76),(62,52,71,63),(84,56,105,67),(87,45,101,56),
                 (78,70,87,77),(91,77,100,84))
    stretch=strip(p,5,*path)|strip(p,4,*cut)|strip(p,4,*track)|strip(p,4,*ledge)
    stretch|=oval(p,(23,49,35,57),(32,48,42,57),(38,54,46,62),(21,68,32,77),(39,67,50,75),
        (56,69,66,77),(63,58,70,71),(65,72,75,81),(68,49,76,57),(77,51,85,61),
        (79,60,86,69),(101,68,108,79),(96,77,102,83))
    ground=stretch|stop|patch(p,(91,46,98,59),(79,68,84,74),(17,52,21,55))
    ground&=~patch(p,(5,48,11,56),(5,58,11,65),(5,57,8,57),(86,39,103,45),
            (35,61,39,66),(44,67,47,69),(48,67,48,68),(24,75,26,77))
    layout(p,ground,bank="bluff")
    for sample in (path,cut,track,ledge):route(p,2,*sample)
    p.square("plank",(18,55,23,59),(49,71,55,73),(92,54,97,56))
    p.land[stop&p.dry]="sand"
    marker(p,9,57,"left","zone_46")
    cave(p,95,46,"glitter_entrance",slope=(6,6,5))
    rail(p,"fence",(15,53,22,53),(15,61,20,61),(18,55,21,55),(90,54,93,54),(97,54,99,54),
         (41,65,41,66),(46,60,46,63),(48,69,53,69),(53,75,55,75),(86,57,90,57),(86,63,90,63))
    rail(p,"fence",(80,74,81,74),(93,83,96,83),(95,78,96,78),(97,80,99,80))
    rise(p,94,49,96,50,6,5,"rock")
    place(p,"rock",(40,62),(22,59),(68,56),(90,64),(98,48),(92,52),(95,79))
    outdoor_fixtures(p,trees=[(16,55),(44,60),(56,71),(65,56),(99,58),(90,66),(83,71)])
    seat(p,18,59,"车站旁的木凳落满了尘土。")
    seat(p,50,74,"沿路的休息站每天都会补足水和干粮。")
    resident(p,22,56,"breeder","饲养员","走上碎石路，独角犀牛就会载你过山。骑着它面向挡路的岩石，按Ａ就能撞碎。")
    resident(p,98,52,"nurse","山道护士","进山前，先把伙伴交给我吧。","left")
    p.npcs[-1]["heal"]=True
    signs(p,(23,54,"９号道路　往东骑到山脚，再沿台阶往北就是闪耀洞窟。"),
          (54,70,"上坡往北，经过第二段碎石路就是洞口。南边的岔道通往采石场。"),
          (97,61,"向北上石阶是闪耀洞窟。西边回古香镇，南边去采石场。"))
    pad=patch(p,(48,69,56,76),(63,54,70,60),(85,55,101,64),(89,46,100,58))
    saddle=p.dry&~(stop|pad)
    for x,y in p.reserved:saddle[y,x]=False
    for x,y in [(31,52),(28,65),(43,69),(62,72),(82,66),(104,75),(72,54)]:
        obstacle(p,x,y,"rock",(x,y-1) if x in (43,82,104) else (x-1,y))
        p.objects[-1]["kalos_charge"]=True
    loose_stone(p,saddle,p.road!="")
    mount(p,saddle,111)
    p.bed("iris",(16,58,17,60),(42,60,43,61),(91,47,92,49),(97,47,98,49))
    p.linking([(10,57),(20,57),(30,52),(43,63),(43,70),(52,72),(67,58),(78,54),
              (85,60),(95,60),(95,47)])
    p.linking([(29,53),(25,71),(32,77),(51,73),(72,77),(83,73),(95,82),(104,72),(95,65)])


def loose_stone(p,mask,trail):
    # Preserve the same compacted trail through a patch of loose rocks.
    # The pebbles still mark every encounter cell and every ride cell.
    p.scree=mask
    if p.id in ("kalos_9","kalos_13"):
        from .windcut import flats
        flats(p)
    def scree(pic):
        d=ImageDraw.Draw(pic)
        for y,x in zip(*np.where(mask)):
            x,y=int(x),int(y)
            z=speckle(x,y,p.salt)
            way=trail[y,x]
            u=x*16;v=y*16
            count=(1+z%2) if way else 3+(z%2)
            for i in range(count):
                h=speckle(x,y,135+i*11)
                a=u+4+(i%2)*8+(h%5)-2
                b=v+5+(i//2)*7+((h//3)%5)-2
                if way:b+=(z%6)
                r=2 if way else 2+int(h%3==0)+int(h%9==0)
                warm=h%5!=0
                ink,mid,lit=("#986248","#c98458","#f6bd77") if warm else ("#83665e","#a78067","#e7af81")
                d.polygon([(a-r,b),(a-r+1,b-r+1),(a,b-r),(a+r,b-1),(a+r,b+1),(a,b+2),(a-r,b+1)],fill=mid,outline=ink)
                d.line((a-r+1,b-1,a,b-r+1,a+1,b-r+1),fill=lit)
            if way and z%3:
                d.line((u+10,v+12,u+13,v+11),fill="#dda461")
                d.line((u+10,v+13,u+13,v+12),fill="#fae09c")
    p.feature(scree)


def glimmer(p,theme,interval=9):
    """A sparse mineral seam follows solid walls around the corridor.
    Never paint the edge of a shadow over a threshold or an obstacle."""
    edge=~p.substrate_floor&ndimage.binary_dilation(p.dry)&~p.wet
    return [(x,y)for y,x in np.argwhere(edge) if speckle(int(x),int(y),p.salt)%interval==0]


@quarter("glitter_entrance",base="cave")
def galleries(p):
    pin(p,spawn=(26,71))
    main=[(26,76),(26,63),(31,58),(38,58),(42,54),(42,48),(36,42),(30,42),
        (25,37),(25,31),(32,24),(40,24),(44,20),(44,5)]
    gallery=[(26,66),(19,59),(11,59),(8,56),(8,51),(13,46),(20,46),(25,41),(25,34)]
    seam=[(10,47),(10,39),(15,34),(19,34),(25,34)]
    descent=[(25,36),(18,29),(18,20),(21,17),(25,17),(31,11),(40,11),(44,15)]
    end=[(37,24),(32,29),(32,34),(38,34),(42,38),(42,48)]
    floor=strip(p,5,*main)
    p.treads=(main,gallery,seam,descent,end)
    for way in (gallery,seam,descent,end):floor|=strip(p,4,*way)
    floor|=oval(p,(22,66,31,75),(35,50,45,59),(12,42,21,50),(22,30,32,39),
        (34,31,42,37),(15,17,24,25),(28,7,39,15),(39,6,47,17))
    floor&=patch(p,(3,6,48,75),(26,76,26,76),(44,5,44,5))
    rockface(p,floor,(41,49,43,50,5,4),(24,32,26,33,8,6),(43,16,45,17,6,3))
    layout(p,floor)
    marker(p,26,76,"down","9")
    marker(p,44,5,"up","glitter")
    signs(p,(24,68,"右手的大路通往化石坑。左边的小道和它在北面相连。"),
         (40,23,"沿着蓝色结晶往北，穿过最深处的洞口就是采掘场。"))
    resident(p,14,45,"hiker","矿石收藏家","有些化石藏在裂开的石头里。打碎岩石时，小心藏在里面的宝可梦。","right")
    chamber(p,"copper",{(44,5):True},flights=[(41,49,43,50),(24,32,26,33),(43,16,45,17)],
             glints=glimmer(p,"copper",7))
    p.linking([(26,75),(26,63),(42,53),(25,33),(34,24),(44,16),(44,6)])
    p.linking([(26,69),(8,54),(10,39),(25,34),(18,22),(32,11),(44,15)])


@quarter("glitter",base="cave")
def quarry(p):
    pin(p,spawn=(29,38),meet=[(29,21),(31,23),(28,19)],side8=(12,31),side4=(48,32),
        side3=(44,18))
    knots=[(29,43),(29,32),(35,26),(29,20),(29,12),(32,9),(38,9),(44,15),(44,21)]
    west=[(29,36),(24,31),(13,31),(10,28),(10,21),(15,16),(24,16),(29,21)]
    east=[(29,34),(36,34),(42,28),(42,19)]
    alcove=[(41,30),(46,35),(50,35),(50,31),(46,27),(40,27)]
    p.treads=(knots,west,east,alcove)
    floor=strip(p,6,*knots)|strip(p,5,*west)|strip(p,5,*east)|strip(p,4,*alcove)
    floor|=oval(p,(22,12,37,26),(32,7,42,14),(24,31,34,41),(12,26,23,35),
         (38,12,49,22),(38,19,46,30),(45,29,51,36),(8,16,18,25))
    floor&=patch(p,(5,4,53,42),(29,43,29,43))
    rockface(p,floor,(28,37,30,38,6,5),(41,20,43,21,3,5),(9,25,11,26,2,5))
    layout(p,floor)
    marker(p,29,43,"down","glitter_entrance")
    signs(p,(31,39,"化石采掘场　地面扬起灰尘的时候，要小心埋伏。"),
          (27,24,"采掘区就在前面。采掘岩在东北的晶壁下。"))
    for x,y in [(16,32),(11,24),(34,28),(37,10),(46,17),(49,33),(44,22),(27,36)]:
        obstacle(p,x,y,"rock",(x-1,y))
    p.data["physics"].pop("wild_any",None)
    dust=patch(p,(27,31,31,32),(18,30,19,32),(12,18,14,20),(25,14,27,15),
        (35,9,36,11),(40,23,42,24),(43,27,45,28),(43,33,45,34))&p.dry
    for x,y in p.reserved:dust[y,x]=False
    habitat(p,dust,"ambush_dust")
    dig=mine_equipment(p)
    chamber(p,"slate",{},callback=dig,flights=[(28,37,30,38),(41,20,43,21),(9,25,11,26)],
            glints=glimmer(p,"slate",5))
    p.linking([(29,42),(30,34),(35,26),(29,22),(30,12),(44,16),(43,25),(48,33)])
    p.linking([(29,37),(12,32),(10,20),(24,17),(29,22)])


def mine_equipment(p):
    for x,y,kind in ((24,24,"minecart"),(25,25,"crate"),(34,17,"crate"),(35,20,"minecart"),
                     (31,18,"crystal"),(26,17,"crystal"),(17,18,"ore"),(14,29,"ore"),
                     (40,16,"crystal"),(47,15,"ore"),(44,32,"crystal"),(29,13,"ore"),(35,36,"crate")):
        place(p,"res://assets/switch_fields/props/"+kind+".png",(x,y),width=2)
    for a,b in ((25,20),(33,24),(40,21),(15,31)):
        place(p,"res://assets/switch_fields/props/lamp.png",(a,b))
    def dig(pic):
        d=ImageDraw.Draw(pic)
        for x,y,h in ((24,22,3),(35,18,4)):
            u=x*16+7;v=y*16
            for i in range(0,16*h,7):
                d.rectangle((u-11,v+i,u+10,v+i+4),fill="#8d6248",outline="#674e47")
            for a in (u-8,u+7):
                d.rectangle((a-1,v,a+1,v+16*h),fill="#444156")
                d.line((a-1,v,a-1,v+16*h),fill="#d2d4cd")
        for x,y in ((29,20),(44,18),(18,30)):
            for j in range(13):
                z=speckle(x,y,j)
                a=x*16+(z%83)-40;b=y*16+((z//3)%46)-22
                d.line((a,b,a+4,b+2,a+8,b+1),fill="#846b5d",width=2)
                d.line((a+2,b,a+4,b+1,a+6,b),fill="#e4c19a")
    return dig


def menhir(p,*sites):
    """Individual standing stones. A 2-cell base and a tall, tapering
    shoulder leave the paths between rows open for the player."""
    for x,y,h in sites:
        support(p,cells(x-1,y-1,x,y))
        p.cover.update(cells(x-1,y-3,x,y))
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for x,y,h in sorted(sites,key=lambda v:v[1]):
            a=x*16;b=y*16+14
            z=speckle(x,y,7)
            line,shade,dark,body,lit,light=["#494a57","#5e615d","#78716a","#9a9989","#c6c4a5","#f4e0b0"]
            d.ellipse((a-16,b-6,a+16,b+2),fill="#578662")
            d.ellipse((a-14,b-7,a+13,b),fill="#415952")
            def stone(tint,*line_xy,edge=None):
                d.polygon([(a+u,b+v)for u,v in line_xy],fill=tint,outline=edge)
            skew=z%6-3
            stone(dark,(-13,-5),(-11,-22),(-8,-h+11),(-6+skew,-h+2),(1+skew,-h),
                  (7,-h+9),(11,-24),(12,-6),(9,-2),(-7,-2),edge=line)
            stone(body,(-10,-9),(-8,-h+15),(-4+skew,-h+5),(1+skew,-h+3),(6,-h+16),
                 (5,-25),(3,-16),(5,-6),(-6,-5))
            stone(lit,(-10,-17),(-7,-h+10),(-4+skew,-h+3),(0+skew,-h+2),(-4,-h+16),(-5,-21))
            stone(shade,(6,-h+17),(10,-22),(11,-6),(7,-4),(4,-13),(7,-22))
            d.line((a-6+skew,b-h+7,a-4+skew,b-h+3,a+skew,b-h+2),fill=light,width=2)
            if z%3:
                d.line((a+1,b-23,a-2,b-20,a+1,b-17,a,b-13),fill=shade)
                d.line((a+2,b-23,a-1,b-20,a+2,b-17),fill=lit)
            for j in (-9,-5,6):
                d.ellipse((a+j-3,b-6,a+j+2,b-2),fill="#577448")
                d.line((a+j-2,b-5,a+j,b-7,a+j+1,b-5),fill="#acbd62",width=2)
    p.depth.append(paint)


@quarter("10",base="lawn")
def standing(p):
    pin(p,spawn=(65,116),meet=[(55,80)],side3=(68,73),side8=(39,50),
        train=[(40,37,"right"),(61,102,"left"),(51,46,"down"),(65,62,"left")])
    # Four pauses. An orchard path to the east, two clearings of standing
    # stones separated by a saddle, and a rolling meadow at the north gate.
    spine=[(66,123),(66,113),(60,107),(55,107),(50,102),(50,94),(56,88),(56,72),
           (61,67),(61,56),(57,52),(49,52),(44,47),(44,38),(37,31),(37,23)]
    orchard=[(62,109),(69,102),(69,94),(64,89),(56,89)]
    grove=[(50,97),(42,89),(42,74),(47,69),(62,69),(67,74),(67,88),(56,88)]
    crown=[(61,63),(53,63),(49,59),(43,59),(39,55),(39,49),(45,43)]
    right=[(58,52),(62,48),(62,41),(57,36),(50,36),(45,31),(37,31)]
    route(p,3,*spine)
    for trail in (orchard,grove,crown,right):route(p,2,*trail,k="dirt")
    park=oval(p,(57,102,72,119),(42,89,62,108),(59,87,73,106),(35,67,72,92),
         (38,72,73,87),(38,45,62,62),(34,26,51,46),(46,32,69,54),
         (29,26,44,38),(57,51,72,73))
    park|=patch(p,(36,23,38,28),(65,117,67,123),(37,47,49,56),
         (39,70,68,90),(62,92,68,99),(57,47,66,56))
    field=(park|ndimage.binary_dilation(p.road!="",iterations=3))&patch(p,(25,24,75,119),(36,23,38,23),(65,120,67,123))
    field&=~oval(p,(48,58,56,67),(28,46,36,58),(67,101,76,109),(65,33,73,40))
    field|=strip(p,5,*orchard)|patch(p,(38,45,64,56),(44,57,50,61))
    layout(p,field,forest=~field,bank="bank")
    marker(p,66,123,"down","cyllage")
    marker(p,37,23,"up","geosenge")
    menhir(p,*[(a,b,42+speckle(a,b,1)%17) for a in (45,50,53,60,64) for b in (74,81,86)],
        (55,44,59),(50,44,43),(60,44,49),(55,39,51),(51,39,47),(60,39,52),
        (41,49,42),(47,48,50),(48,56,44),(65,58,48),(40,31,52),(63,108,48),(64,93,44),(49,93,51))
    for h in ((44,77,53,77),(59,77,65,77),(48,83,50,83)):
        p.bed("iris",h)
    rise(p,60,65,62,66,4,8,"grass")
    rise(p,43,40,45,41,6,4,"grass")
    rail(p,"white",(64,115,64,119),(68,115,68,119),(61,112,63,112),
         (35,26,35,29),(39,26,39,29))
    rail(p,"fence",(44,100,46,100),(53,96,53,99),(56,90,61,90),(46,66,50,66),
         (40,56,40,58),(63,44,63,47),(68,78,68,82))
    outdoor_fixtures(p,trees=[(68,111),(59,110),(48,103),(56,100),(71,95),(39,85),(41,71),
          (66,68),(69,70),(55,54),(38,43),(41,43),(53,35),(57,48),(61,33),(33,33)])
    signs(p,(65,113,"１０号道路　沿列石之间的土路走，越过北面的山脊就到石香镇。"),
          (58,86,"列石深埋地下，石柱的排列方向指向石香镇中央。请勿攀爬。"),
          (59,60,"前面的坡道通往北列石群。往西走有一条绕过花田的小路。"),
          (40,39,"向西北走到石香镇，向南回遥香市。"))
    seat(p,53,101,"从这里看过去，列石像一排排斜插在草丛里的牙齿。")
    resident(p,65,74,"breeder","果园看护人","靠近树果树的草丛里有野生宝可梦。想走得轻松点，就沿石柱间的小道向北。","right")
    resident(p,46,36,"scientist","地质学家","高处那排石柱下也有石头。要不要沿着小路绕到背后看看？","right")
    flowers(p,"yellow",(49,74,52,78),(59,79,63,85),(38,77,43,82),(63,94,71,101),
          (35,34,39,40),(45,39,49,44),(50,48,58,52),(64,45,68,50),(65,58,69,65))
    habitat_ground(p,(58,113,62,117),(49,98,51,102),(57,92,62,96),(54,89,57,92),
        (40,82,45,87),(61,70,66,75),(45,70,48,75),(52,59,57,63),(53,41,58,46),
        (61,37,65,42),(41,29,46,32),(32,34,34,37))
    p.linking([(66,122),(50,102),(64,96),(56,88),(56,80),(61,67),(60,53),(44,40),(37,24)])
    p.linking([(50,93),(42,78),(55,69),(68,74),(69,84),(53,83)])
    p.linking([(62,66),(44,59),(39,51),(44,37),(57,37),(62,48),(64,53)])


def habitat_ground(p,*rects):
    ground=patch(p,*rects)&p.dry&~p.step&(p.road=="")
    for x,y in p.reserved:ground[y,x]=False
    habitat(p,ground)


def rockface(p,shape,*grades):
    for l,t,r,b,left,right in grades:
        shape[t:b+1,l-left:l]=False
        shape[t:b+1,r+1:r+1+right]=False
        if not shape[t:b+1,l:r+1].all():raise ValueError((p.id,l,t))

def circuit_trim(p,pic,track):
    # A continuous white margin follows the actual timed surface. Leave
    # visible crossings through the promenade and the steps up to the gym.
    d=ImageDraw.Draw(pic)
    lane=p.road=="slate"
    for j,i in zip(*np.nonzero(lane)):
        x=int(i);y=int(j)
        if x<104 or y<62:continue
        for dx,dy in [(0,-1),(1,0),(0,1),(-1,0)]:
            if lane[y+dy,x+dx]:continue
            u=x*16+(15 if dx==1 else 0)
            v=y*16+(15 if dy==1 else 0)
            def point(offset,side):
                return (u+abs(dy)*offset-dx*side,v+abs(dx)*offset-dy*side)
            if p.road[y+dy,x+dx] in ("promenade","pavers") or (y==114 and x in (112,113,114)):
                for off in (3,10):
                    d.line([point(off,1),point(off+3,1)],"#f5e5c1",2)
                continue
            for side,color in enumerate(("#434153","#deb481","#fff4d1","#686777")):
                d.line([point(0,side),point(15,side)],color)
            if min(max(abs(a-x),abs(b-y)) for a,b in track[1:-2])<=3:
                for step in (0,8):
                    for side in range(3):
                        d.line([point(step,side),point(step+7,side)],"#df7563" if step else "#fff0ca")
    # Paired arrows ahead of every blind turn. The four checkpoint
    # stripes themselves remain the only lines spanning the track.
    for a,b,dx,dy in [(107,93,0,-1),(111,90,1,0),(117,75,0,-1),(124,66,1,0),
                      (132,74,0,1),(132,101,0,1),(127,106,-1,0),(123,111,0,1),(108,116,-1,0)]:
        u=16*a+8;v=16*b+8
        for z in (-5,2):
            pts=[(u+(z+t)*dx-r*dy,v+(z+t)*dy+r*dx) for t,r in [(0,-7),(5,0),(0,7)]]
            d.line(pts,fill="#504958",width=4)
            d.line(pts,fill="#f6dba1",width=2)
