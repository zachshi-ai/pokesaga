"""One continuous ascent from the dark spring to the Hall of Fame.
In the roundhouse a floor emblem and a matching light carry across
each doorway. They also show the order chosen in the current attempt."""
from math import sin,cos,pi
from PIL import ImageDraw
import numpy as np
from scipy import ndimage
from .kalos import (quarter,pin,layout,patch,oval,route,marker,threshold,front,rail,signs,
                    rise,outdoor_fixtures,seat,resident,place)
from .pavillon import doors,room,rug,furniture,note,install
from .escarpment import tell,torch
from .plan import cells
from .districts import support
from .details import stairs,mosaic
from .promenades import fountain
from .fen import walkways

U,D,L,R="up","down","left","right"
doors("league",("center_league",31,93,U),("league_lobby",40,38,U))
doors("league_lobby",("league",20,67,D),("league_hall",20,48,U))
doors("league_hall",("league_lobby",13,47,D),("champion_stairs",13,25,U))
doors("champion_stairs",("league_hall",19,64,D),("champion_room",19,42,U))
doors("champion_room",("champion_stairs",25,32,D),("hall_of_fame",25,10,U))
threshold("hall_of_fame","champion_room",14,20,D)
# Zone, route, wing, hue, furnishings, colour on the floor and pendant.
WINGS=[
    (247,"malva","火焰之间",5,"brazier","#de6247"),
    (248,"siebold","水门之间",2,"sluice","#459adb"),
    (249,"wikstrom","钢铁之间",1,"swordrack","#68999b"),
    (250,"drasna","龙纹之间",3,"dragonpillar","#a57bbc"),
]
for i,(n,title,_,tone,article,hue) in enumerate(WINGS):
    wing="zone_"+str(n)
    name="e4_"+title
    threshold("league_hall",wing,24 if i<2 else 2,31+i%2*10,R if i<2 else L)
    doors(wing,("league_hall",11,84,D),(name,11,69,U))
    threshold(name,wing,18,25,D)


@quarter("league",base="meadow",path="promenade")
def approach(p):
    pin(p,spawn=(40,98))
    p.palatial=1.16
    p.scenic=[[40,41,12,11,95],[40,99,9,10,53]]
    route(p,5,(40,103),(40,38))
    route(p,3,(31,93),(31,96),(40,96),(49,96),(49,93))
    route(p,3,(40,88),(33,88),(25,80),(25,74),(30,69),(40,69))
    route(p,3,(40,88),(47,88),(55,80),(55,74),(50,69),(40,69))
    route(p,2,(25,78),(31,78),(35,74),(45,74),(49,78),(55,78))
    route(p,2,(40,62),(30,62),(26,58),(26,55),(29,52),(51,52),(54,55),
          (54,58),(50,62),(40,62))
    p.square("promenade",(35,38,45,45),(30,94,50,97),(37,93,43,101),(36,57,44,60),
             (23,75,27,81),(53,75,57,81))
    p.plaza("promenade",(33,64,47,74),(31,51,49,59),(32,79,48,89),(28,39,52,46))
    for a,b,c in ((28,23,29),(52,57,51)):
        route(p,2,(a,43),(a,40),(b,35),(b,33),(b+(2 if a>b else -2),31),(c,31),(c,36),(a,37),(a,43))
    # Inlaid panels at the stair landings are bounded by the same
    # continuous curb as the central path.
    ground=ndimage.binary_dilation(p.road!="",iterations=2)
    ground|=oval(p,(21,81,58,102),(19,64,42,88),(38,64,61,88),(20,48,59,67),
               (20,24,59,47),(14,70,29,85),(52,67,65,80))
    ground|=patch(p,(27,87,53,100),(30,29,50,42),(27,39,53,44),(33,44,47,55),
             (34,56,46,97),(22,72,58,84),(23,54,57,59),(28,61,52,71),(21,31,30,38),(50,31,59,38))
    ground&=~oval(p,(20,45,29,52),(26,23,33,25),(51,49,57,52),(20,83,25,90),
                  (55,84,62,91),(27,81,28,82),(52,81,53,82),(31,67,34,68),(48,67,51,68))
    ground&=patch(p,(14,27,67,98),(28,99,52,100),(35,101,45,102),(40,103,40,103))
    ground&=~patch(p,(31,26,49,28),(22,86,29,89),(33,66,47,67))
    ground|=patch(p,(37,62,43,69),(23,73,57,78))
    moat=patch(p,(22,46,36,50),(44,46,58,50))|oval(p,(17,40,29,50),(51,40,63,50))
    moat|=oval(p,(15,73,23,81),(57,71,65,79),(26,73,31,76),(49,73,54,76))
    moat&=~patch(p,(22,73,26,83),(54,71,58,82),(26,74,27,77),(53,74,54,77),
                  (26,35,54,42),(21,49,24,52),(56,49,59,52))
    moat|=patch(p,(30,73,32,76),(48,73,50,76))
    moat&=~patch(p,(31,74,36,76),(44,74,49,76))
    cliff=patch(p,(30,21,50,29),(27,61,53,67),(21,85,36,92))
    layout(p,ground,water=moat,bank="bank",forest=~(cliff|ground|moat))
    p.road[~p.dry]=""
    p.decorative=moat
    tell(p,("冠军之路","宝可梦中心","联盟接待厅"))
    marker(p,40,103,D)
    front(p,"league_lobby","$coronation",depth=10,mat="rose",width=19)
    front(p,"center_league","@clinic",depth=4,mat="rose")
    walkways(p,(38,44,42,52),k="quay",style="iron")
    for y,span in [(90,2),(64,12),(58,4),(41,8)]:
        rise(p,38,y,42,y+1,span,span)
    rail(p,"iron",(30,45,36,45),(44,45,50,45),(29,51,36,51),(44,51,51,51),
         (23,73,23,80),(57,73,57,80),(28,77,30,77),(50,77,52,77),
         (37,98,37,102),(43,98,43,102),(29,67,34,67),(46,67,51,67))
    rail(p,"white",(45,92,48,92),(50,92,54,92),(46,99,50,99),(30,99,34,99),
         (33,55,36,55),(44,55,47,55),(31,70,37,70),(43,70,49,70),
         (27,82,29,82),(51,82,53,82),(35,81,35,85),(45,81,45,85))
    rail(p,"hedge",(27,61,32,61),(48,61,53,61),(29,54,29,57),(51,54,51,57),
         (26,97,28,97),(52,97,54,97),(45,90,47,90),(51,90,55,90))
    support(p,cells(48,93,50,95))
    fountain(p,49,94)
    for i,(x,y) in enumerate(((48,57),(49,81),(32,57),(31,81))):
        plinth(p,x,y,i)
    privet=[]
    for x in (36,45):
        privet.extend((x,y)for y in (72,78,88))
    for x in (29,52):
        privet.extend((x,y)for y in (39,60,68,72,85))
    outdoor_fixtures(p,trees=privet+[(24,52),(58,52),(22,66),(56,64),
                 (25,70),(60,81),(27,95),(55,96),(33,101),(48,101)],
        lamps=[(x,y) for x in (37,43) for y in (40,54,62,69,77,86,94,97)],
        urns=[(36,39),(44,39),(34,94),(46,94),(34,57),(46,57),(33,44),(47,44)],
        seats=[(25,72),(55,72),(33,86),(47,86),(31,60),(49,60),(47,98)])
    p.bed("rose",(28,39,36,40),(44,39,52,40),(32,60,37,61),(43,60,48,61),
        (27,71,34,72),(46,71,53,72),(30,89,37,91),(43,89,50,91),
        (27,98,35,100),(45,98,53,100))
    p.bed("iris",(22,53,25,59),(55,53,58,59),(28,62,34,64),(46,62,52,64),
           (30,79,34,86),(46,79,50,86),(31,52,34,54),(46,52,49,54),(50,93,53,95))
    p.bed("mix",(27,93,29,94),(36,95,36,98),(44,95,44,98),(30,43,36,45),(44,43,50,45))
    signs(p,(38,99,"北边石阶通往联盟。左侧的宝可梦中心是挑战前最后一个补给处。"),
          (42,61,"四座侧厅，四种颜色。选择自己想先挑战的房间吧。"))
    resident(p,35,96,"lass","挑战者","护士帮我恢复了体力。再往右走就是补给柜台。","left")
    resident(p,51,96,"gentleman","园丁","喷泉的水来自桥下的水渠，经过这里又流回山谷。","left")
    resident(p,27,78,"beauty","游客","两座花园的尽头都通向上一级台阶。走中间那条路最快。","right")
    resident(p,45,68,"blackbelt","追随者","我选了先挑战钢属性。下次想换个次序试试。","left")
    resident(p,50,58,"schoolkid","看台小观众","我能看见塔尖的旗子了。再往前走一点！","down")
    resident(p,36,43,"ranger","门卫","前方是联盟。四位天王要在一次挑战中全部战胜，中途离场就得从头再来了。","right")
    for x,y in [(25,72),(55,72),(33,86),(47,86),(31,60),(49,60),(47,98)]:
        seat(p,x,y,"远山渐渐染上了蓝色。大家在花园里歇了一会儿。")
    for x in (26,54):
        support(p,cells(x-1,34,x+1,36))
        fountain(p,x,35)
        rail(p,"hedge",(x-2,33,x+2,33))
        rail(p,"white",(x-1,30,x+1,30))
    outdoor_fixtures(p,trees=[(24,30),(28,29),(30,30),(51,30),(53,29),(57,30),
                          (22,36),(59,36),(23,38),(58,38),(26,83),(55,83)],
        lamps=[(24,37),(56,37),(24,32),(56,32)],
        seats=[(26,38),(54,38)])
    seat(p,26,38,"左边的池子里倒映着蓝色的穹顶。")
    seat(p,54,38,"紧张的心情随着水面上的涟漪慢慢散去。")
    p.bed("rose",(22,28,30,30),(50,28,58,30),(21,35,23,39),(57,35,59,39))
    p.bed("iris",(23,38,26,40),(54,38,57,40),(28,36,30,39),(50,36,52,39))
    mosaic(p,40,83,"#517d92",45)
    resident(p,29,33,"schoolkid","小画家","看，从左边看只露出三面小旗。站在桥上才能看全。","left")
    resident(p,57,34,"man","家长","在这里我也能听见大厅传来的欢呼声。","left")
    p.linking([(40,39),(28,41),(23,33),(29,31),(29,36),(33,40)])
    p.linking([(40,43),(52,42),(57,33),(51,31),(51,36),(46,40)])
    p.linking([(40,102),(40,96),(31,94),(40,96),(40,74),(40,52),(40,39)])
    p.linking([(40,91),(25,79),(40,74),(54,79),(50,69),(40,65),(26,56),(40,52),(54,57)])



def sigil(d,a,b,i,rim=True):
    ink="#42324d"
    color=WINGS[i][-1]
    if rim:
        d.ellipse((a-13,b-13,a+13,b+13),fill="#ffe395",outline=ink)
        d.ellipse((a-11,b-11,a+11,b+11),fill=ink,outline="#af784f")
    def figure(points,tint=color):
        d.polygon([(a+u,b+v) for u,v in points],fill=tint,outline="#fff1c3")
    if i==0:
        figure([(-8,2),(-6,-5),(-3,-2),(0,-10),(5,-5),(5,0),(8,-1),
                 (6,5),(1,8),(-5,7)])
        figure([(-2,2),(1,-3),(3,3),(1,7),(-2,5)],"#ffbb62")
    if i==1:
        figure([(0,-9),(7,1),(6,6),(2,8),(-3,8),(-7,5),(-7,1)])
        d.arc((a-4,b-1,a+4,b+5),75,175,fill="#adf7ff",width=2)
    if i==2:
        figure([(0,-8),(8,-4),(8,3),(0,9),(-8,3),(-8,-4)])
        d.ellipse((a-4,b-4,a+4,b+4),fill=ink,outline="#fff4c2")
        d.point((a-3,b-3),fill="#ecfffe")
    if i==3:
        figure([(-9,-1),(-6,-6),(-3,-4),(-1,-8),(4,-5),(8,-8),
                (7,-3),(4,0),(5,4),(0,8),(-5,8),(-1,3),(-4,0)])
        d.line((a-4,b-2,a,b-1),fill=ink,width=2)

def plinth(p,x,y,i):
    support(p,cells(x-1,y,x+1,y))
    def draw(pic):
        d=ImageDraw.Draw(pic)
        a=x*16+8;b=y*16+14
        for offset,w,h,base,cap in [(0,21,6,"#907877","#ffe6b4"),(6,18,5,"#9f7463","#fee0a7"),
                         (11,14,23,"#cb9f72","#d8b47f"),(34,18,6,"#785268","#fff1be")]:
            v=b-offset
            d.rectangle((a-w,v-h,a+w,v),fill=base,outline="#5e4953")
            d.line((a-w+1,v-h+2,a+w-1,v-h+2),fill=cap,width=2)
        sigil(d,a,b-25,i)
    p.depth.append(draw)
    note(p,x,y,("东北的红色石柱，火焰之间。","东南的蓝色石柱，水门之间。",
              "西北的青色石柱，钢铁之间。","西南的紫色石柱，龙纹之间。")[i])


def medallion(p,x,y,r=43,center=None):
    def draw(pic):
        d=ImageDraw.Draw(pic)
        a=x*16+8;b=y*16+8
        for rad,color in ((r+2,"#503c53"),(r,"#f4c580"),(r-4,"#745359"),(r-6,"#46445e")):
            d.ellipse((a-rad,b-rad,a+rad,b+rad),fill=color)
        for j in range(12):
            f=j*pi/6
            pts=[(round(a+rr*cos(f+v)),round(b+rr*sin(f+v)))for rr,v in (
                (r*.25,0),(r*.54,-.19),(r-9,0),(r*.54,.19))]
            d.polygon(pts,fill=WINGS[center if center is not None else j%4][-1],outline="#ffe5a8")
            d.line((pts[0],pts[2]),fill="#ffdb9e")
        d.ellipse((a-11,b-11,a+11,b+11),fill="#ad6754",outline="#ffdb9e",width=2)
        if center is not None:sigil(d,a,b,center)
        else:d.polygon([(a,b-9),(a+6,b),(a,b+9),(a-6,b)],fill="#fff1b9")
    p.depth.append(draw)


@quarter("league_lobby",kind="inside")
def lobby(p):
    pin(p,spawn=(20,64),meet=[(20,57)])
    room(p,(15,48,25,65),(8,52,32,61),(12,50,28,63),(18,65,22,67),windows=[(16,48,2),
        (23,48,2),(9,52,2),(30,52,2)],tone=2,floor="promenade",zoom=1.82)
    tell(p,("联盟花园","四天王回廊"))
    rug(p,(18,59,22,66),(18,49,22,54),tone=6,pattern=1)
    rug(p,(9,54,14,60),(26,54,31,60),tone=3,pattern=2)
    furniture(p,("pier",17,51),("pier",23,51),("pier",17,56),("pier",23,56),
         ("pier",17,63),("pier",23,63),("sofa",10,54,4),("sofa",27,54,4),
         ("tea",11,57,2),("tea",28,57,2),("green",9,53),("green",31,53),
         ("green",13,62),("green",27,62),("gallery",13,50,2),("gallery",26,50,2),
         ("green",16,48),("green",24,48),("desk",15,58,3),("desk",23,58,3))
    resident(p,11,59,"man","落败的挑战者","再走出这道门，本轮的胜利记录就会清零。我想留在这里再考虑一下。","up")
    resident(p,29,55,"beauty","挑战者","我记不清自己走过哪道门的时候，就去看大厅里的四盏灯。")
    resident(p,24,57,"clerk","记录员","挑战途中可以存档。想去中心补给的话，要做好重新挑战四位天王的准备。")
    note(p,13,50,"左侧通往钢和龙，右侧通往火和水。")
    note(p,27,50,"离开联盟再回来，需要重新挑战四位天王。")
    medallion(p,20,56,37)
    p.linking([(20,66),(20,58),(11,56),(17,53),(20,49),(30,59),(20,60)])


@quarter("league_hall",kind="inside")
def roundhouse(p):
    pin(p,spawn=(13,44))
    room(p,(9,25,17,47),(6,28,20,44),(2,29,24,33),(2,39,24,43),
           (4,28,22,30),(4,42,22,44),(8,27,18,45),tone=2,zoom=1.73,
           windows=[(5,28,2),(19,28,2),(10,25,2),(15,25,2)],floor="promenade")
    for w in p.warps:
        if w["to"]["map"].startswith("kalos_zone_"):
            w["to"].update(kalos_requires=["k_league"],kalos_denied="先在南面的接待厅登记挑战。")
    rug(p,(11,26,15,32),(11,40,15,46),tone=6,pattern=1)
    lights=[]
    for i,(n,key,wing,tone,kind,hue) in enumerate(WINGS):
        x=21 if i<2 else 5;y=31+i%2*10
        rug(p,(x-2,y-1,x+2,y+1),tone=tone,pattern=1)
        w=next(w for w in p.warps if w["to"]["map"]=="kalos_zone_"+str(n))
        w["kalos_label"]=wing
        w["kalos_victory"]=key
        lights.append([key,x,y,hue])
        furniture(p,("pier",x,y-2),("pier",x,y+2))
        medallion(p,17 if i<2 else 9,y,26,i)
    p.art["kalos_league_lights"]=lights
    for w in p.warps:
        if w["to"]["map"]=="kalos_champion_stairs":w["kalos_label"]="光之阶梯"
        if w["to"]["map"]=="kalos_league_lobby":w["kalos_label"]="接待厅"
    furniture(p,("pier",10,27),("pier",16,27),("pier",10,45),("pier",16,45),
        ("green",7,35),("green",19,35),("green",7,37),("green",19,37),
        ("chart",8,36,2),("chart",17,36,2),("green",8,44),("green",18,44))
    note(p,9,36,"青色是钢铁之间，紫色是龙纹之间。获胜后门口的明灯会亮起。")
    note(p,17,36,"红色是火焰之间，蓝色是水门之间。四盏灯全亮时，北面的阶梯就通向冠军了。")
    medallion(p,13,36,52)
    p.linking([(13,46),(23,41),(23,31),(13,26),(3,31),(3,41),(13,36)])



@quarter("zone_247 zone_248 zone_249 zone_250",kind="inside")
def ante(p):
    i=p.data["kalos_zone"]-247
    n,code,name,tone,exhibit,_=WINGS[i]
    pin(p,spawn=(11,81))
    room(p,(8,69,14,83),(5,72,17,76),(7,77,15,80),(10,84,12,84),
        tone=tone,windows=[(6,72,2),(15,72,2)],floor=("basalt","quay","pavers","teak")[i])
    tell(p,("四天王之厅",name))
    rug(p,(10,77,12,83),tone=tone,pattern=1)
    rug(p,(10,70,12,71),tone=tone)
    stairs(p,9,76,13,77)
    furniture(p,("pier",8,71),("pier",14,71),("pier",8,79),("pier",14,79),
              ("green",8,82),("green",14,82))
    install(p,(exhibit,6,75),(exhibit,16,75))
    medallion(p,11,74,25,i)
    p.linking([(11,83),(11,77),(11,74),(11,70)])


def basin(p,bounds,kind):
    """Sunken reservoirs, an open forge or a planted channel. No hidden
    collision wall extends over the bridge."""
    for rect in bounds:support(p,cells(*rect))
    edge,band,fill,shade,bright={
        "water":("#373c5c","#d7c896","#478aba","#23628e","#91e3ef"),
        "fire":("#372834","#bc844f","#db5533","#aa3929","#fdb639"),
        "fern":("#3b3442","#e6b787","#61824a","#446948","#aac75b")
    }[kind]
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for x,y,r,b in bounds:
            a=x*16;v=y*16;c=r*16+15;h=b*16+15
            for margin,color in enumerate((edge,band,band,edge,shade,shade,fill)):
                d.rectangle((a+margin,v+margin,c-margin,h-margin),fill=color)
            for u in range(a+8,c-7,7):
                for t in range(v+8,h-6,8):
                    k=(u*37+t*19+(u*t)%23)%14
                    if kind=="fern":
                        d.ellipse((u-2,t-2,min(c-5,u+6),min(h-5,t+4)),fill=fill,outline=shade)
                        d.line((u-1,t,u+1,t-2,min(c-5,u+4),t-2),fill=bright)
                        if k%3==0:d.line((u,t,u+1,t+1),fill="#f8efb4")
                    elif k%3==0:
                        d.line((u,t,u+2,t-1,min(c-5,u+6),t),fill=bright)
                        if t<h-8:d.line((u+1,t+2,min(c-5,u+5),t+2),fill=shade)
                    elif kind=="fire":
                        d.line((u-2,t-1,u,t+1,min(c-5,u+3),t-2),fill=bright if k%2 else shade,width=2)
    p.depth.append(draw)


def field_lines(p,x,y,shade,radius):
    def paint(pic):
        d=ImageDraw.Draw(pic)
        a=x*16+8;v=y*16+8
        for shift,color in [(4,"#ffe7a6"),(2,"#60485b"),(0,shade),(-6,shade)]:
            r=radius+shift
            d.ellipse((a-r,v-r+9,a+r,v+r-9),outline=color,width=2)
        for side in (-1,1):
            d.line((a+side*radius,v,a+side*15,v),fill=shade,width=3)
        d.ellipse((a-15,v-15,a+15,v+15),outline=shade,width=3)
        d.ellipse((a-9,v-9,a+9,v+9),outline=shade,width=2)
    p.depth.append(paint)


@quarter("e4_malva e4_siebold e4_wikstrom e4_drasna",kind="inside")
def halls(p):
    i=p.data["kalos_zone"]-251
    n,title,name,tone,article,hue=WINGS[i]
    pin(p,spawn=(18,22),meet=[(18,10)])
    tell(p,(name,))
    if i==0:
        room(p,(11,7,25,21),(9,10,27,18),(14,5,22,6),(15,20,21,24),(17,25,19,25),
             tone=6,floor="basalt",zoom=1.86)
        basin(p,[(10,11,11,17),(25,11,26,17),(12,8,14,9),(22,8,24,9),
                 (12,19,14,20),(22,19,24,20)],"fire")
        install(p,*[(article,x,y)for x in (13,23)for y in (12,17)],
                (article,15,7),(article,21,7))
        furniture(p,("pier",15,21),("pier",21,21))
        rug(p,(16,6,20,10),tone=6,pattern=1)
        stairs(p,16,19,20,20)
    if i==1:
        room(p,(8,9,28,18),(11,6,25,8),(11,19,25,21),(14,5,22,6),
               (16,20,20,24),(17,25,19,25),tone=tone,floor="quay",zoom=1.74,
               windows=[(12,6,2),(16,5,5),(23,6,2)])
        basin(p,[(9,11,12,18),(24,11,27,18),(12,19,15,20),(21,19,24,20),
                 (14,7,15,9),(21,7,22,9)],"water")
        install(p,*[(article,x,10)for x in (10,12,24,26)])
        furniture(p,("pier",12,8),("pier",24,8),("pier",16,21),("pier",20,21))
        rug(p,(17,5,19,10),tone=2,pattern=3)
        stairs(p,16,19,20,20)
    if i==2:
        room(p,(10,9,26,20),(8,11,28,16),(13,6,23,23),(16,21,20,25),
           tone=tone,floor="pavers",zoom=1.84,windows=[(14,6,2),(21,6,2)])
        p.square("quay",(10,10,26,11),(10,17,26,18),(15,7,21,10),(16,19,20,21))
        install(p,*[(article,x,y)for x in (11,25)for y in (11,14,17)],
                (article,15,9),(article,21,9))
        furniture(p,*[("pier",x,y)for x in (13,23)for y in (8,11,17,20,22)])
        rug(p,(17,7,19,10),tone=1)
        stairs(p,16,18,20,19)
    if i==3:
        room(p,(9,8,27,18),(12,7,24,20),(15,5,21,24),(17,25,19,25),
              tone=tone,floor="teak",zoom=1.82,windows=[(17,5,3)])
        basin(p,[(10,10,11,16),(25,10,26,16),(13,8,14,10),(22,8,23,10),
                 (13,18,15,19),(21,18,23,19)],"fern")
        install(p,*[(article,x,y) for x,y in [(12,13),(24,13),(15,9),(21,9),(15,17),(21,17)]])
        furniture(p,*[("green",x,18)for x in (10,11,25,26)],("pier",16,6),("pier",20,6))
        rug(p,(17,6,19,10),tone=3,pattern=2)
        stairs(p,16,20,20,21)
    rug(p,(17,22,19,24),tone=tone,pattern=1)
    field_lines(p,18,14,"#ffe0a7" if i in (0,3) else "#475586",52)
    p.depth.append(lambda pic:wing_floor(ImageDraw.Draw(pic),296,232,i))
    p.linking([(18,24),(18,18),(18,11),(21,15),(18,14)])



@quarter("champion_stairs",kind="inside")
def sanctuary(p):
    pin(p,spawn=(19,61))
    room(p,(14,42,24,62),(11,47,27,59),(17,62,21,64),windows=[(15,42,2),(22,42,2),
         (12,47,2),(25,47,2)],tone=3,zoom=1.85,floor="promenade")
    tell(p,("四天王之厅","光辉之间"))
    for y in (45,51,57):
        stairs(p,16,y,22,y+2)
    rug(p,(17,43,21,44),(17,48,21,50),(17,54,21,56),(17,60,21,63),tone=6,pattern=0)
    for i,(x,y) in enumerate(((25,50),(25,56),(13,50),(13,56))):plinth(p,x,y,i)
    furniture(p,*[("pier",x,y)for x in (15,23) for y in (45,51,57,62)],
        ("green",13,59),("green",25,59))
    def ascension(pic):
        d=ImageDraw.Draw(pic)
        for row,sy in enumerate((62,55.5,49.5,44)):
            u=19*16+8;b=round(sy*16)
            for i in range(row+1):
                a=u+12*i-6*row
                d.polygon([(a,b-5),(a+3,b),(a,b+5),(a-3,b)],"#ffe8b5","#e49c4c")
                d.line((a,b-2,a,b+2),"#f8be69")
            for s in (1,-1):
                a=u+s*(11+row*6)
                d.line((a,b,a+s*6,b),fill="#e8aa69",width=2)
    p.depth.append(ascension)
    p.linking([(19,63),(19,53),(19,43)])


def lantern(p,x,y,radius,inks):
    """Lead lines of the rose window are repeated on the stone floor."""
    def sun(pic):
        d=ImageDraw.Draw(pic)
        for n in range(24):
            a=x*16+8;b=y*16+8
            angle=pi*n/12
            points=[(round(a+rad*cos(theta+angle)),round(b+rad*sin(theta+angle))) for rad,theta in (
                    (radius*.45,0),(radius*.68,-.113),(radius,0),(radius*.68,.113))]
            d.polygon(points,fill=inks[n%len(inks)],outline="#f8d184",width=2)
            d.line((points[0],points[2]),fill="#fff1c8")
    p.depth.append(sun)


@quarter("champion_room",kind="inside")
def sunlight(p):
    pin(p,spawn=(25,29),meet=[(25,16)])
    room(p,(18,11,32,28),(22,10,28,32),(16,13,34,26),(14,16,36,23),(20,27,30,30),
            windows=[(19,11,2),(30,11,2),(17,13,2),(32,13,2)],tone=3,floor="promenade",zoom=1.71)
    tell(p,("光之阶梯","名人堂"))
    rug(p,(23,27,27,31),(23,11,27,14),tone=3,pattern=1)
    stairs(p,22,25,28,26)
    lantern(p,25,20,84,["#8fc4db","#f8d2cb","#dbb7d6","#b6d6bc"])
    medallion(p,25,20,49)
    furniture(p,*[("pier",x,y) for x in (21,29)for y in (14,26,29)],
         ("green",16,17),("green",16,22),("green",34,17),("green",34,22))
    install(p,("rosette",19,16),("rosette",31,16),("rosette",19,24),("rosette",31,24))
    basin(p,[(16,19,17,20),(33,19,34,20)],"water")
    p.linking([(25,31),(25,17),(22,16),(25,11)])


def archive(p,x,y):
    support(p,cells(x-2,y-1,x+2,y))
    def draw(pic):
        d=ImageDraw.Draw(pic)
        a=x*16+8;b=y*16+14
        for dy,w,h,c in ((0,40,7,"#a6a4a6"),(7,35,9,"#ccbb97"),(16,29,34,"#5f6c84"),
                           (50,34,6,"#dcc6ac")):
            d.rounded_rectangle((a-w,b-dy-h,a+w-1,b-dy),radius=2,fill=c,outline="#434050")
            d.line((a-w+1,b-dy-h+1,a+w-2,b-dy-h+1),fill="#fff1b1")
        d.rectangle((a-24,b-47,a+24,b-19),fill="#343d59",outline="#ffc984")
        for j in range(12):
            u=a-20+(j%6)*8;v=b-39+(j//6)*12
            d.ellipse((u-3,v-3,u+3,v+3),fill="#e65d54",outline="#fbcb80")
            d.pieslice((u-3,v-3,u+3,v+3),0,180,fill="#fff2d1")
            d.line((u-3,v,u+3,v),fill="#3f3b57")
            d.point((u,v),fill="#fffee9")
        d.polygon([(a-21,b-57),(a-21,b-69),(a-10,b-61),(a,b-75),(a+10,b-61),
                    (a+21,b-69),(a+21,b-57)],fill="#fbd164",outline="#825551")
        d.polygon([(a-3,b-63),(a,b-68),(a+3,b-63),(a,b-60)],fill="#e0536b")
    p.depth.append(draw)
    note(p,x,y,"卡洛斯联盟 · 名人堂")
    p.objects[-1]["league_record"]=True

@quarter("hall_of_fame",kind="inside")
def hall(p):
    pin(p,spawn=(14,16),meet=[(12,12)])
    room(p,(8,7,20,18),(6,9,22,14),(11,5,17,8),(12,19,16,20),
         windows=[(9,7,2),(13,5,3),(18,7,2)],tone=3,floor="promenade",zoom=1.98)
    tell(p,("光辉之间",))
    rug(p,(11,9,17,16),(13,17,15,19),tone=6,pattern=1)
    furniture(p,("pier",9,10),("pier",19,10),("pier",9,16),("pier",19,16),
        ("green",7,11),("green",21,11),("green",11,17),("green",17,17))
    archive(p,14,10)
    medallion(p,14,13,32)
    p.linking([(14,19),(14,13),(14,11)])

def wing_floor(d,a,b,i):
    """Carry the doorway, lobby and stair sigil onto the training floor."""
    color=WINGS[i][-1]
    ink=("#6d3843","#345578","#455668","#573852")[i]
    edge="#ffefc3"
    # Flame tongues, a curling current, steel facets, and wing scales
    # leave the horizontal starting lines unbroken.
    design=[
        [(18,0),(22,-.17),(27,-.05),(36,-.24),(39,0),(34,.19),(24,.12)],
        [(19,-.09),(28,-.31),(38,-.23),(40,.06),(34,-.07),(28,.06),(31,.18),(24,.15)],
        [(20,0),(28,-.24),(40,-.09),(40,.09),(28,.24)],
        [(18,-.03),(35,-.24),(40,-.18),(33,-.07),(39,0),(27,.05),(30,.19),(22,.17)]]
    for j in range(8):
        t=(j+.5)*pi/4
        def pos(r,v=0):
            return (a+round(r*cos(t+v)),b+round(.76*r*sin(t+v)))
        pts=[pos(r,v) for r,v in design[i]]
        d.polygon(pts,color,ink,width=2)
        d.line(pts[:3],edge)
        d.line([pos(24),pos(30,-.04 if i!=2 else 0)],edge,2)
        x,y=pos(42,.05)
        d.rectangle((x-1,y-1,x+1,y+1),color,ink)
    sigil(d,a,b,i)
