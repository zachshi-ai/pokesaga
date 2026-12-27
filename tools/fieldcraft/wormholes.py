"""Seven far shores reached from the light gates in the Poni observatory."""
from math import cos,sin,tau
from PIL import Image,ImageDraw
from .island import island
from .island_halls import medallion,AMBER,ICE,IRIS,ROSE,JADE,STEEL,WINE
from .island_landmarks import rift
from .details import stairs,crossing,wetland,mosaic
from .grottos import chamber,tunnel
from .plan import cells
from .tiles import speckle
from .ravines import effect,waterfall,whitewater
from .firewalk import fumaroles
from .sandsea import corridor,mesa,sands
from .skyline import runway


def return_gate(p,x,y,c):
    def foot(im):
        # Recessed local stone with three radial steps under the light gate.
        d=ImageDraw.Draw(im,"RGBA")
        u=x*16+8;v=y*16+7
        for w,h,k in [(42,23,(25,16,36,53)),(38,20,c[0]),(36,18,c[1]),(34,16,c[2]),(32,15,c[0]),(31,14,c[4])]:
            d.ellipse((u-w,v-h,u+w,v+h),fill=k)
        for n in range(12):
            t=n*tau/12
            def pt(a,b):return u+round(a*cos(t)),v+round(b*sin(t))
            d.line((pt(31,14),pt(37,19)),fill=c[0])
        for j in range(3):
            a=13-j
            d.rectangle((u-a,v+12+j*3,u+a,v+15+j*3),fill=c[1],outline=c[0])
            d.line((u-a+1,v+12+j*3,u+a-1,v+12+j*3),fill=c[2])
    p.feature(foot)
    rift(p,"poni_wormhole",x,y,c,label="返回究极之洞的环廊。")
    p.objects[-1]["at"]=[x+3,y]
    p.square(p.path,(x-1,y-1,x+1,y+1))


def ash_plume(p,x,y):
    """Steam from the fissures picks up streaks of orange light."""
    fumaroles(p,(x,y))
    for off in (-2,2):
        p.prop("ore",(x+off,y))


@island("ultra_crater",base="crag",path="ash",rim="fence",spawn=(11,29))
def plume(p):
    p.strata="lava"
    chamber(p,(12,26,8,7),(10,14,4,9),(22,10,9,6),(36,12,12,7),(45,22,5,8),
            (31,29,15,5),(28,21,5,4),floor="cave")
    for path in [
        [(9,25),(10,19),(16,13),(22,13),(29,9),(40,9),(45,14),(45,22),(39,28),
         (34,28),(29,32),(19,32),(16,29),(9,29),(9,25)],
        [(22,13),(22,19),(27,23),(34,23),(39,28)],
        [(19,32),(19,27),(24,22),(27,22)]]:
        tunnel(p,*path,width=2,bed="marl")
    p.oval("crag",(9,12,14,16),(14,17,19,22),(25,12,37,19),(31,24,36,27),
           (45,24,54,33),(46,3,55,9),(2,26,6,33),(21,27,26,28),(9,30,13,34))
    p.oval("bluff",(0,4,9,12),(8,32,18,38),(34,19,39,23),(50,7,55,21))
    p.plaza("ash",(36,7,45,14),(6,25,15,31),(25,19,33,25))
    p.lane(3,(45,14),(45,22))
    p.lane(3,(9,21),(9,29))
    stairs(p,44,16,46,18)
    stairs(p,8,22,10,24)
    return_gate(p,12,26,WINE)
    ash_plume(p,14,19)
    ash_plume(p,29,16)
    ash_plume(p,39,19)
    ash_plume(p,47,30)
    ash_plume(p,30,28)
    p.prop("boulder",(11,11),(16,30),(22,10),(25,28),(37,22),(43,24),(48,17))
    p.prop("crystal",(7,25),(23,30),(36,12),(25,17),(42,14),(48,21),(21,20))
    p.prop("fossil",(26,10),(41,26))
    p.prop("ore",(8,18),(12,16),(24,22),(16,24),(46,14),(35,32),(43,28))
    fumaroles(p,(21,10),(36,6))
    p.prop("ore",(29,8),(8,27),(22,31),(29,20),(32,19),(27,12))
    p.prop("quarry",(4,13),(18,5),(48,6),(25,35),(48,24))
    def soot(im):
        d=ImageDraw.Draw(im,"RGBA")
        for x,y,r in [(41,11,65),(15,8,32),(23,26,23),(24,6,18)]:
            a=x*16+8;b=y*16+8
            for n in range(7):
                t=n*tau/7+.2
                def pt(g,f=0):return a+round(cos(t+f)*g*r),b+round(sin(t+f)*g*r*.72)
                d.line([pt(.14),pt(.49,.11),pt(.62),pt(.86,.24),pt(1.13,.16)],(76,37,44,120),3)
                d.line([pt(.62),pt(.52,-.13),pt(.77,-.28)],(85,31,42,130),2)
                d.line([pt(.12),pt(.49,.11),pt(.62)],"#f77e51")
            for i in range(3):
                z=r//4+i*4
                d.arc((a-z,b-z*.65,a+z,b+z*.65),i*62,270+i*62,fill="#713f40",width=2)
    p.feature(soot)
    p.notice(18,29,"石面有几道焦黑的痕迹，全都向东北方延伸。")
    p.notice(34,10,"近处的大坑还烫得很。仿佛刚才有什么从这里飞走了。")
    p.roster((10,26),side=[(40,10)])


def fluted(p,*spires):
    """Windborne pillars with a tapered foot and a thin cap of pale sand."""
    def draw(im):
        d=ImageDraw.Draw(im)
        for x,y,k in spires:
            u=x*16+8;v=y*16+13
            d.ellipse((u-17,v-6,u+21,v+1),fill="#bd8756")
            for i in range(k):
                w=8+max(0,7-i//2)+max(0,7-(k-i)//3)+int(1.5*cos(i/4))
                t=u+int(3*sin(i/17))
                if i in [6,13,24,43,46,60]:w+=2
                for a,b,c in [(-w,w,"#7f5245"),(-w+1,w-2,"#a95e43"),(-w+1,w-5,"#c47746"),
                              (-w+1,0,"#dd9357"),(-w+3,-w+4,"#fec57d")]:
                    d.line((t+a,v-i,t+b,v-i),fill=c)
                if i in [8,14,26,47]:d.line((t-w+2,v-i,t+w-2,v-i),"#eeaf65")
            d.ellipse((t-w-1,v-k-3,t+w+1,v-k+4),fill="#e5a358",outline="#8e5c3d")
            d.ellipse((t-w+1,v-k-3,t+w-2,v-k+1),fill="#ffdc90")
            d.line((t-w+2,v-k,t-3,v-k-2,t+3,v-k-1),"#fff1bf")
    for x,y,k in spires:
        p.hard.update(cells(x-1,y,x+1,y))
        p.cover.update(cells(x-1,y-k//16,x+1,y))
    p.feature(draw)


@island("ultra_desert",base="chalk",path="dunes",rim="fence",spawn=(49,26))
def dunes(p):
    p.oval("sand",(3,4,24,23),(12,16,42,32),(26,6,54,28),(40,18,56,35))
    p.oval("dust",(7,7,28,30),(34,19,57,34),(26,8,46,21))
    mesa(p,(23,11),6,5)
    mesa(p,(37,21),5,4)
    mesa(p,(12,28),4,3)
    mesa(p,(40,4),4,4)
    mesa(p,(53,12),3,5)
    corridor(p,(48,28),(43,28),(39,31),(30,31),(27,28),(27,19),(22,16),(16,16),(12,12))
    corridor(p,(49,26),(49,17),(43,11),(34,11),(27,18))
    corridor(p,(12,12),(8,16),(8,20),(14,24),(19,24),(27,28),span=7)
    p.oval("bluff",(17,18,22,21),(28,20,33,24),(32,26,38,28),(12,17,14,20))
    p.lane(3,(49,18),(49,29))
    p.plaza("dunes",(7,8,15,15),(44,26,54,32))
    return_gate(p,51,27,AMBER)
    fluted(p,(45,24,64),(52,23,45),(48,14,47),(32,10,64),(30,12,36),(25,25,55),(24,23,37),
           (11,23,48),(10,18,52),(7,12,62),(15,10,76),(17,13,39),(34,23,36),(39,17,52),(36,16,66))
    p.prop("fossil",(44,16),(41,30),(31,19),(20,27),(10,15))
    p.prop("cactus",(18,8),(12,28),(36,6),(8,25),(32,32),(45,31),(48,20),(43,14))
    p.prop("ore",(7,17),(12,9),(20,19),(18,24),(35,28),(41,22),(48,30))
    stairs(p,48,20,50,22)
    def squall(im):
        d=ImageDraw.Draw(im,"RGBA")
        for x,y,rad in [(11,12,66),(20,24,41),(43,12,47),(40,25,42),(33,17,30),(24,30,47)]:
            a=x*16+8;b=y*16+8
            for j in range(7):
                w=rad+j*5
                ty=b-j*4
                d.arc((a-w,ty-9,a+w,ty+9),55,160,(161,85,47,146),2)
                d.arc((a-w,ty-10,a+w,ty+8),55,140,(255,243,182,206),1)
        for x,y in [(8,11),(20,14),(32,16),(39,12),(47,23),(33,30)]:
            u=x*16+3;v=y*16+9
            for j in range(8):
                d.line((u-4+j*8,v-5+j%2*7,u+2+j*8,v-6+j%2*7),fill=(133,71,53,146),width=2)
    p.feature(squall)
    p.notice(42,26,"这里没有风声，只有沙子落下的声音。西北边的石林后面好像有东西跑过去了。")
    p.notice(18,15,"很浅的脚印停在两座高高的石柱之间。")
    p.roster((48,27),side=[(11,11)])
    sands(p)


def cleave(p,*stands):
    """Hollow bamboo cut at varying angles, with splinters in the trail."""
    def trunks(im):
        d=ImageDraw.Draw(im,"RGBA")
        for x,y,side in stands:
            u=x*16+8;v=y*16+10
            d.ellipse((u-12,v-3,u+12,v+3),fill=(24,68,61,120))
            for idx,(i,j,k) in enumerate([(-6,-2,15),(5,1,29),(0,3,12)]):
                a=u+i*side;b=v+j
                d.rectangle((a-4,b-k,a+4,b),"#a8be57","#3b6337")
                d.rectangle((a+1,b-k+1,a+3,b-1),"#6a9e4d")
                d.line((a-2,b-k+2,a-2,b-1),"#e6ee86")
                d.line((a-4,b-6,a+4,b-6),"#395d3e",2)
                d.line((a-4,b-7,a+4,b-7),"#c9e984")
                ring=[(a+round(5*cos(t*tau/11)),b-k+round(2.5*sin(t*tau/11)+side*3*cos(t*tau/11))) for t in range(11)]
                d.polygon(ring,"#756040","#faf1b2")
            for n in range(7):
                a=u-10+n*4;b=v+4+round(4*sin(n))
                d.line((a,b,a+4,b-side*4),"#5b7941",2)
                d.line((a+2,b,a+6,b-side*4),"#baca6b")
    for x,y,_ in stands:
        p.hard.add((x,y))
        p.cover.update(((x,y),(x,y-1)))
    p.feature(trunks)


@island("ultra_forest",base="fern",path="trail",rim="hedge",spawn=(24,31))
def edged(p):
    p.shape("moss",(4,8),(14,6),(23,8),(32,5),(46,4),(50,15),(51,27),(42,33),
            (25,36),(12,33),(7,32),(3,21))
    p.oval("lawn",(7,21,27,32),(20,16,32,33),(4,9,24,21),(21,12,46,22),
           (32,3,51,17),(31,20,51,31))
    p.oval("meadow",(12,4,22,17),(8,15,15,22),(35,8,48,15),(22,23,38,32))
    p.river("water",4,(18,0),(17,7),(22,11),(25,19),(24,22),(18,26),(15,36))
    p.oval("water",(14,4,19,12),(18,18,26,23),(11,25,18,29))
    p.oval("moss",(22,24,33,28))
    p.oval("bank",(0,2,16,9),(4,10,10,16),(26,1,38,8),(42,14,53,19),
           (33,19,39,23),(22,5,30,10))
    p.lane(2,(24,30),(24,27),(30,24),(30,15),(34,11),(42,11))
    p.lane(2,(20,31),(10,31),(7,28),(7,21),(14,15),(29,15))
    p.lane(2,(24,30),(24,31),(20,31),(34,31),(42,27),(45,24),(45,21),(39,15),(39,11))
    p.lane(1,(30,18),(35,15),(39,15))
    p.lane(3,(7,31),(23,31))
    p.lane(3,(14,15),(31,15))
    p.lane(3,(31,15),(31,18))
    crossing(p,17,15,31,style="piling",surface="teak")
    crossing(p,10,31,21,style="piling",surface="teak")
    return_gate(p,26,27,JADE)
    p.object("bamboo",(6,16),(14,12),(11,23),(15,21),(25,8),(32,20),(34,19),
           (37,9),(44,8),(49,15),(40,24),(23,35),(35,29),(31,9),(47,30),(7,26))
    p.grove("tree",(0,1,12,9),(2,9,5,16),(7,4,15,11),(0,18,6,33),(9,33,20,36),(16,26,21,28),
            (23,0,47,6),(47,5,53,17),(48,19,53,35),(29,32,47,36),(32,19,41,21))
    p.grove("berry",(29,2,35,10),(42,16,49,21),(40,29,47,35),(12,11,16,14),
            (16,16,21,21),(27,24,32,27))
    p.prop("berry",(14,20),(7,25),(34,25),(43,9),(42,28),(29,33),(31,11))
    p.bed("iris",(5,20,9,25),(10,17,17,23),(27,21,31,28),(31,9,35,13),(38,7,45,12),
            (44,21,48,27),(29,27,36,29),(34,27,40,32))
    p.bed("mix",(36,6,39,11),(11,9,14,13),(33,23,37,26))
    wetland(p,(17,9),(15,8),(21,21),(11,27),(21,24),(26,19))
    canopy(p,(9,13),(28,12),(35,10),(16,19),(5,22),(33,24),(41,20),(48,28),(13,8))
    cleave(p,(33,14,-1),(37,13,1),(42,13,-1),(25,25,-1),(36,26,1),(14,18,1),(42,21,-1))
    p.notice(28,19,"这些竹子都是从中间一刀切断的。切口越新，颜色越浅。")
    p.notice(44,25,"细细的叶片落到刀口上，顷刻就分成了两片。")
    p.roster((32,28),side=[(41,10)])


@island("ultra_jungle",base="bank",path="dirt",rim="hedge",spawn=(12,35))
def grove(p):
    p.oval("fern",(0,1,32,40),(19,5,42,26),(30,1,58,42))
    p.oval("lawn",(4,21,23,41),(7,6,22,26),(17,7,40,19),(29,14,47,34),(36,6,56,23),
            (35,29,54,39))
    p.oval("moss",(3,12,13,26),(15,6,31,11),(24,24,45,36),(46,12,55,33))
    p.river("water",5,(27,0),(27,11),(24,18),(20,25),(23,30),(32,35),(32,43))
    p.river("water",4,(55,1),(49,10),(50,18),(55,31),(51,43))
    p.oval("water",(21,6,33,12),(15,25,24,33),(23,32,38,40),(43,24,55,29),(20,16,27,21))
    p.oval("deep",(24,35,36,39),(19,26,22,30),(47,25,52,28))
    p.oval("bank",(16,6,34,8),(35,5,43,11),(7,17,15,21),(36,22,50,26),
           (41,3,55,6),(36,36,45,41))
    waterfall(p,25,5,5,5,"bank")
    p.box("water",(25,2,29,4),(25,10,29,11))
    whitewater(p,(22,10,32,11))
    p.lane(2,(10,36),(10,30),(13,27),(13,24),(17,20),(17,13),(34,13),(34,17),(42,17))
    p.lane(2,(26,27),(35,27),(38,24),(38,17))
    p.lane(1,(10,36),(6,32),(6,23),(10,23),(13,25))
    p.lane(1,(31,27),(31,21),(34,18),(34,13))
    p.lane(3,(16,13),(36,13))
    p.lane(2,(35,28),(39,33),(45,33),(48,31),(48,21),(43,17))
    p.plaza("dirt",(39,14,45,19))
    p.verge("fern",(33,22,37,24),(29,16,32,18))
    p.oval("fern",(14,20,19,24),(22,26,33,31),(16,30,23,37))
    p.lane(3,(48,19),(48,33))
    p.lane(2,(44,19),(48,19))
    p.square("dirt",(10,33,14,36))
    crossing(p,17,13,34,style="piling")
    p.box("lawn",(18,33,21,34),(20,29,24,33),(21,26,26,31),(46,16,50,19))
    p.lane(2,(15,36),(18,36),(21,32),(24,28),(27,27))
    crossing(p,48,20,32,True)
    p.object("mangrove",(8,15),(18,10),(37,9),(32,17),(16,29),(23,36),(50,36),(41,31),(43,22))
    p.palms((7,29),(13,18),(10,26),(33,12),(17,36),(27,26),(39,25),
            (12,39),(44,34))
    p.prop("gianttree",(41,12),(35,24),(22,6),(8,28),(12,12),(15,39),(41,36),size=(3,2))
    p.grove("tree",(0,4,12,14),(0,14,5,36),(5,36,22,42),(14,1,22,7),
            (32,1,47,8),(52,11,58,24),(46,33,57,41),(20,19,26,25),(40,24,43,30))
    p.grove("berry",(7,10,14,17),(28,30,40,34),(16,23,19,26),(38,9,44,13),(41,27,44,30))
    p.prop("berry",(12,28),(26,25),(30,32),(46,11),(45,20),(38,29),(16,19))
    p.prop("boulder",(19,23),(23,27),(9,22),(29,38),(41,26),(44,30),(47,23),(16,32))
    p.bed("rose",(6,23,13,33),(17,21,21,23),(28,23,31,28),(34,19,37,23),
           (39,11,47,15),(38,19,46,23),(35,30,42,36),(11,37,16,39))
    wetland(p,(17,27),(17,32),(26,34),(31,39),(44,25),(51,30),(51,17),(23,20))
    return_gate(p,13,33,ROSE)
    p.notice(14,23,"从这条路向北，可以穿过水帘。湿泥里有一串很深的脚印。")
    p.notice(38,31,"这棵树被连根拔起，树根上还有几朵红花。")
    p.roster((11,31),side=[(42,16)])


def canopy(p,*patches):
    """Split culms, fresh shoots and hanging leaves frame the narrow western path."""
    for x,y in patches:
        p.hard.update(cells(x-1,y,x+1,y))
        p.cover.update(cells(x-1,y-4,x+1,y))
    def screen(im):
        d=ImageDraw.Draw(im,"RGBA")
        for x,y in patches:
            u=x*16+8;v=y*16+12
            c=("#264244","#285541","#528140","#80ae54","#b5dc74","#e1ef95")
            d.ellipse((u-21,v-6,u+24,v+2),fill=(24,60,61,92))
            for n in [0,4,2,1,3]:
                a=u+9*(n-2);b=v-(n%2)*4
                seed=speckle(x,y,n)
                r=3+n%2
                h=32+seed%23+(18 if n==2 else 0)
                for j in range(h):
                    t=a+round((n-2)*j/17)
                    for i,k,shade in [(-r,r,0),(-r+1,r-1,2),(-r+1,0,3),(-r+1,-r+1,4)]:
                        d.line((t+i,b-j,t+k,b-j),c[shade])
                    if j%13==3:
                        d.line((t-r-1,b-j,t+r+1,b-j),c[1],2)
                        d.line((t-r,b-j,t+r,b-j),c[5])
                for s in (-1,1):
                    aa=t+12*s;bb=b-h-6
                    d.line((t,b-h+5,aa,bb),c[0],2)
                    for j in range(4):
                        a1=aa-j*4*s;b1=bb+j*3
                        a2=a1+(8+seed%6)*s;b2=b1+j*4-4
                        d.polygon([(a1,b1),(a1+4*s,b1-3),(a1+10*s,b1-2),(a2,b2),(a1+6*s,b1+2)],
                                c[2+(j+seed)%3],c[1])
                        d.line((a1,b1,a1+7*s,b1),c[4])
    p.feature(screen)


def coil(p,*sockets):
    """Paired coils arc over a trench. The energized plates are never footpath."""
    frames=[]
    for phase in range(12):
        path=f"res://assets/street_layers/nature/condenser_{phase}.png"
        im=Image.new("RGBA",(144,76))
        d=ImageDraw.Draw(im)
        ink="#252942"
        d.rounded_rectangle((3,42,141,73),5,fill="#353954",outline=ink,width=2)
        d.rounded_rectangle((6,45,138,70),3,fill="#20243d",outline="#6d7991")
        for i in range(16,134,7):d.line((i,49,i,67),fill="#435d6b",width=3)
        for u in (22,122):
            for k,c in [(17,ink),(15,"#7592ac"),(13,"#2c495d"),(10,"#070e2c")]:
                d.ellipse((u-k,60-k//2,u+k,60+k//2),fill=c)
            d.rectangle((u-6,17,u+6,60),fill="#578ca8",outline=ink)
            for j in range(6):
                a=25+j*6
                d.ellipse((u-13,a-4,u+13,a+4),fill="#243a57",outline=ink)
                d.arc((u-12,a-6,u+12,a+1),0,180,fill="#71d5ca" if (phase+j*2)%12<3 else "#e59c58",width=2)
            d.rectangle((u-5,13,u+5,24),fill="#8c9abd",outline=ink)
            for k,c in [(9,ink),(7,"#6daee5"),(5,"#82f2e2"),(3,"white")]:
                d.ellipse((u-k,14-k,u+k,14+k),fill=c)
        pts=[(22,14)]+[(i,8+speckle(i,phase,33)%12) for i in range(31,122,7)]+[(122,14)]
        for w,c in [(7,(42,154,255,82)),(3,"#209abf"),(1,"#cdfdfc")]:
            d.line(pts,fill=c,width=w,joint="curve")
        p.sheets[path]=im
        frames.append(path)
    for x,y in sockets:
        p.cover.update(cells(x-4,y-4,x+4,y))
        p.hard.update(cells(x-4,y-1,x+4,y))
        effect(p,frames,x,y,[72,76],speckle(x,y)%12)


@island("ultra_plant",base="wall",path="quay",rim="iron",spawn=(8,26))
def grid(p):
    p.oval("basalt",(2,18,16,30),(24,13,44,29),(28,3,46,20),(1,4,22,14))
    p.box("slate",(5,8,19,22),(12,20,27,27),(15,5,34,15),(37,13,43,25),(19,13,26,25))
    p.box("pool",(8,13,16,18),(27,15,35,21),(21,6,22,8),(13,23,16,25))
    p.lane(3,(8,26),(6,26),(6,11),(19,11),(19,21),(24,21),(24,12),(31,12),(33,10),(38,10))
    p.lane(3,(10,26),(10,21),(19,21))
    p.lane(3,(19,21),(19,26),(39,26),(39,11))
    p.square("quay",(6,26,12,27),(21,19,24,22),(18,9,24,11))
    p.plaza("quay",(32,6,43,14))
    return_gate(p,9,24,ICE)
    medallion(p,38,10,3,STEEL,"gear")
    coil(p,(12,8),(30,8),(31,23))
    p.rail("iron",(8,12),(16,12))
    p.rail("iron",(8,20),(16,20))
    p.rail("iron",(8,14),(8,18))
    p.rail("iron",(26,14),(26,24))
    p.rail("iron",(36,15),(36,24))
    p.rail("iron",(41,15),(41,25))
    p.rail("iron",(19,28),(36,28))
    p.rail("iron",(4,12),(4,22))
    p.object("coil",(15,21),(22,17),(36,7),(41,7))
    p.object("reactor",(3,10),(19,8),(24,8),(43,12),(43,25))
    p.prop("crate",(7,28),(3,25),(36,24),(25,28))
    p.prop("streetlamp",(17,14),(41,22),(26,10),(11,28))
    p.notice(17,24,"从下面传来持续的嗡嗡声。沿蓝光向右绕一圈，可以走到发电机上方。")
    runway(p,[[(7,21),(6,21),(6,11),(19,11),(19,18)],[(19,22),(19,26),(39,26),(39,15)],
              [(21,21),(24,21),(24,12),(30,12),(32,10),(34,10)]],[(38,10,0,8)])
    p.roster((8,27),side=[(38,10)])


def collapse(p,x,y,width,floors,lean):
    """The cliff is the back of a split block of flats. The upper storeys
    are torn open. Nobody can step on a balcony or enter a false doorway."""
    h=(floors+2)
    p.box("crag",(x,y-h,x+width-1,y))
    p.cover.update(cells(x,y-h,x+width-1,y))
    def face(im):
        d=ImageDraw.Draw(im)
        u=x*16;v=y*16+14
        ink="#392e43"
        finish=(x+width)%4
        if x in (14,44):finish=1
        for i in range(floors):
            b=v-i*16
            shift=i*lean
            cut=max(0,i-floors//2+1) if finish==1 else 0
            l=u+5+max(shift,0)+cut*8
            r=u+width*16-6+min(shift,0)-cut*5
            light=["#a56956","#ad805d","#95635a"][(width+i)%3]
            d.rectangle((l,b-16,r,b-1),fill="#674557",outline=ink)
            for n in range(l+4,r-13,13):
                if finish==1 and (n//13+i)%3==0:continue
                seed=speckle(i,n,p.salt)
                c="#211f34" if seed%4 else "#5a5b69"
                d.rectangle((n,b-13,n+11,b-3),fill=c,outline=ink)
                d.line((n+1,b-14,n+11,b-14),fill=light)
                if seed%3:
                    d.polygon([(n+1,b-12),(n+9,b-12),(n+6,b-8),(n+4,b-9),(n+1,b-5)],fill="#726573")
                    d.line((n+2,b-12,n+6,b-12,n+2,b-8),fill="#94867d")
                if seed%5==3:
                    d.line((n+1,b-8,n+3,b-6,n+9,b-3),fill="#cc9b69",width=2)
            d.rectangle((l-2,b-3,r+2,b),fill=light,outline=ink)
            if i:
                d.line((l,b-2,l+(r-l)//3,b-2),fill="#deb987")
            for n in range(l+1,r,39):
                d.line((n,b-15,n,b-3),fill="#96645e",width=3)
                d.line((n,b-14,n,b-7),fill="#cd9e71")
        for n in range(l+1,r-5,9+finish*5):
            a=b-16-speckle(n,x)%21
            d.rectangle((n,a,n+5,b-15),fill="#775053",outline=ink)
            d.line((n+1,a+1,n+1,b-16),fill="#c18d68")
            if n%3:d.line((n+3,a,n+3,a-7,n+8,a-14),fill=ink)
        if finish==2:
            # Split warehouse roof with a bent gutter and an old water tank.
            s=l+4
            d.rectangle((l,b-21,r,b-16),fill="#76666b",outline=ink)
            d.line((l+2,b-20,r-4,b-20),fill="#c3a785")
            d.rectangle((s,b-37,s+19,b-21),fill="#597176",outline=ink)
            for v0 in (b-33,b-25):d.line((s+1,v0,s+18,v0),fill="#baa88b",width=2)
            d.ellipse((s,b-40,s+19,b-34),fill="#859091",outline=ink)
        if finish in (1,3):
            a=l+6 if finish==1 else r-30
            d.polygon([(a,b-15),(a+25,b-17),(a+22,v-4),(a+2,v-7)],fill="#544955",outline=ink)
            for j in range(b-11,v-11,9):
                d.line((a+5,j,a+19,j-2),fill="#956c5f",width=3)
                d.line((a+5,j+1,a+19,j-1),fill="#c28e68")
        mid=(l+r)//2 + (finish-1)*3
        d.polygon([(mid-5,b-17),(mid+6,b-17),(mid-7,b+9),(mid,b+18),(mid-19,b+35),
                   (mid-25,b+31),(mid-7,b+18),(mid-15,b+7)],fill=ink)
        for j in range(3):
            d.arc((mid-21,v-47+j*3,r+3,v-16+j*3),17,159,fill=ink)
        for n in range(u+2,u+width*16-8,7):
            y0=v-4-speckle(n,y)%5
            d.polygon([(n,v),(n+2,y0-3),(n+7,y0),(n+9,v)],fill="#a66c4d",outline=ink)
            d.line((n+2,y0-2,n+5,y0),fill="#d19360")
    p.feature(face)


@island("ultra_ruin",base="crag",path="quartz",rim="iron",spawn=(42,34))
def hollow(p):
    p.oval("marl",(4,7,31,28),(19,8,46,24),(14,20,37,38),(32,17,52,39))
    p.box("yard",(9,10,43,18),(21,15,29,34),(30,23,49,33))
    p.oval("ash",(3,8,20,19),(6,21,23,33),(24,10,36,22),(38,27,49,34))
    p.oval("crag",(6,14,10,24),(11,29,22,37),(29,35,41,39),(44,9,53,24))
    p.oval("pool",(3,17,17,22),(14,16,22,24),(27,17,31,22),(35,26,39,29))
    p.lane(3,(43,33),(39,33),(32,31),(25,31),(25,23),(25,14),(12,14))
    p.lane(2,(43,33),(44,29),(44,23),(42,21),(42,19),(37,19),(37,14),(25,14))
    p.lane(2,(27,31),(33,29),(33,23),(29,23),(25,23))
    p.lane(2,(39,20),(35,24),(33,24))
    p.lane(2,(25,27),(17,27),(13,24),(13,14))
    p.plaza("ash",(7,9,18,16))
    crossing(p,13,14,25,True,"iron","slate")
    collapse(p,4,8,8,4,3)
    collapse(p,14,9,11,5,-4)
    collapse(p,28,6,7,3,6)
    collapse(p,35,11,7,6,-5)
    collapse(p,44,18,10,6,-4)
    collapse(p,28,20,6,3,3)
    collapse(p,16,23,4,3,-3)
    collapse(p,3,33,8,5,1)
    p.rail("iron",(4,16),(8,16))
    p.rail("iron",(20,17),(22,17))
    p.rail("iron",(33,34),(37,34))
    p.rail("iron",(38,22),(40,22))
    p.object("broken_sign",(17,14),(29,12),(37,30),(46,31))
    p.object("crate",(20,29),(28,34),(48,25))
    p.object("reactor",(32,11))
    p.prop("pipes",(40,25),(22,10))
    p.prop("boulder",(24,26),(40,35))
    p.prop("boulder",(9,23),(10,31),(16,29),(21,32),(29,17),(34,21),(33,35),(45,21),(50,34))
    p.prop("ore",(46,28),(39,31),(29,26),(24,19),(8,15),(13,11),(35,17))
    return_gate(p,42,31,STEEL)
    def fissures(im):
        d=ImageDraw.Draw(im,"RGBA")
        for m in range(5,48):
            for n in range(6,37):
                if p.terrain((m,n)) not in ("yard","quartz","marl","ash") or (m,n) in p.hard:continue
                seed=speckle(m,n,p.salt)
                u=m*16;v=n*16
                if (23<=m<=26 and n<=32 and n%2 and m==25) or (n==14 and m%2 and m>=16):
                    w,h=(12,1) if n==14 else (1,12)
                    d.rectangle((u+5,v+4,u+5+w,v+4+h),fill=(231,200,137,156))
                if seed%16==1:
                    d.line((u-2,v+2,u+7,v+4,u+5,v+8,u+15,v+14),fill=(70,52,63,145))
                    d.line((u+6,v+7,u+9,v+9,u+14,v+5),fill=(70,52,63,145))
                if seed%7==2:
                    for off in range(3):
                        a=u+speckle(off,seed)%14;b=v+speckle(seed,off)%13
                        d.polygon([(a,b),(a+2,b-2),(a+5,b+1),(a+1,b+1)],fill="#716064")
                        d.line((a+1,b-1,a+2,b-1),fill="#d4a989")
    p.feature(fissures)
    p.notice(23,26,"半截广告牌上还能辨认出几个字……阿……拉……特卖会。")
    p.notice(20,15,"旧广播断断续续地响着。避难的人已经走了，它还在重复撤离的通知。")
    p.visitor(35,15,"留守者","gentleman","还记得那边的商店吗？傍晚，整条街闻起来都是刚出炉的面包味。","left")
    p.roster((24,15),side=[(11,12)])


@island("ultra_space_wilds",base="crag",path="mist",rim="frost",spawn=(32,30),size=(65,51))
def crossroads(p):
    """Three southbound steps from the ring to the guide. The four habitats
    have no overlap. The middle and both ways back are encounter-free."""
    p.oval("moss",(2,3,26,21),(15,8,34,20))
    p.oval("fern",(4,5,18,17),(13,9,30,18))
    p.oval("lawn",(8,7,27,18),(11,12,20,22))
    p.oval("drift",(35,2,61,21),(41,8,56,24))
    p.oval("snow",(39,5,60,17),(36,8,52,18))
    p.oval("snowbank",(35,4,42,11),(46,1,61,5),(53,18,62,23))
    p.oval("icewater",(42,4,48,10),(55,9,62,13))
    p.oval("dust",(3,29,26,48),(11,27,33,42))
    p.oval("sand",(7,33,19,45),(17,31,27,39))
    p.oval("chalk",(6,26,10,33),(15,42,26,47),(21,27,31,31))
    p.oval("sea",(33,30,67,50),(50,26,63,38))
    p.oval("sand",(37,29,57,44),(49,29,61,37))
    p.oval("lawn",(39,29,53,37),(45,33,55,42))
    p.oval("deep",(40,45,53,50),(58,39,65,47))
    p.river("water",4,(1,9),(8,12),(10,19),(9,24),(17,26),(31,23),(34,16),(34,0))
    p.oval("water",(4,13,11,19),(12,21,19,27),(24,18,42,30),(39,22,52,28))
    p.oval("mist",(22,13,42,37),(25,18,39,30),(26,9,38,21),(28,30,38,37))
    p.oval("limestone",(25,16,39,34),(21,20,42,28))
    p.oval("pool",(24,19,28,25),(36,19,40,25))
    p.box("lawn",(12,15,15,18))
    p.lane(3,(32,15),(32,31),k="slate")
    p.square("slate",(28,19,36,25))
    p.box("limestone",(28,19,36,25))
    p.lane(3,(26,15),(39,15),k="slate")
    p.lane(3,(26,32),(38,32),k="slate")
    p.lane(1,(27,15),(21,15),(16,10),(12,10),(12,16),(16,17),(20,15),k="trail")
    p.lane(2,(38,15),(47,15),(52,10),(52,8),k="snowpath")
    p.lane(1,(51,9),(50,13),(52,15),(55,15),k="snowpath")
    p.lane(1,(50,13),(53,13),k="snowpath")
    p.lane(1,(12,13),(14,13),k="trail")
    p.lane(2,(27,32),(24,35),(19,35),(15,40),(11,40),(11,36),(13,34),(19,35),k="dunes")
    p.lane(2,(37,32),(42,32),(47,37),(54,37),(54,34),(49,32),(42,32),k="shell")
    p.lane(1,(12,10),(18,7),(23,9),(23,15),k="trail")
    p.lane(1,(19,35),(21,40),(24,39),(24,35),k="dunes")
    p.river("sea",6,(32,50),(32,41),(32,36),(35,39),(35,47))
    p.oval("sand",(23,36,29,43),(36,37,44,44))
    p.lane(2,(42,33),(42,40),(25,40),(22,37),k="shell")
    p.lane(2,(23,35),(26,38),(26,40),k="dunes")
    p.lane(3,(24,40),(41,40),k="shell")
    p.lane(3,(22,38),(25,40),k="dunes")
    crossing(p,26,40,40,style="piling",surface="plank")
    p.box("limestone",(28,19,36,25))
    medallion(p,32,25,4,IRIS,"four",bed="slate")
    return_gate(p,32,23,JADE)
    p.rail("iron",(30,17),(30,18))
    p.rail("iron",(34,17),(34,18))
    p.rail("iron",(26,27),(28,27))
    p.rail("iron",(36,27),(38,27))
    p.rail("iron",(28,12),(36,12))
    # The cross-shaped platform has four labelled stone sills. These
    # covers are flush, including where the routes cross the tidal edge.
    def sills(im):
        d=ImageDraw.Draw(im)
        for x,y,col in ((26,15,JADE),(38,15,ICE),(27,32,AMBER),(37,32,ROSE)):
            u=x*16+8;v=y*16+8
            for half,c in ((13,col[0]),(11,col[2]),(9,col[4])):
                d.rectangle((u-half,v-23,u+half,v+23),fill=c)
            for i in (-13,0,13):
                d.polygon([(u-6,v+i),(u,v+i+4),(u+6,v+i),(u,v+i-4)],fill=col[3],outline=col[0])
    p.feature(sills)
    p.object("amethyst",(27,18),(37,18),(27,31),(37,31))
    p.object("crystals",(24,27),(40,27),(26,12),(38,12))
    p.object("vortex",(32,11))
    p.object("ice_shard",(41,12),(54,10),(48,18))
    p.object("bamboo",(15,8),(21,12),(18,19))
    p.palms((45,30),(55,37),(50,40),(40,35))
    p.grove("tree",(5,4,19,7),(5,8,9,12),(19,3,27,8),(22,16,27,21),(11,17,18,22))
    p.grove("fir",(45,2,58,7),(56,11,60,19),(36,7,40,12),(43,16,48,19))
    p.prop("fir",(48,10),(45,12),(56,14))
    p.prop("cactus",(9,39),(14,43),(22,33),(16,32),(8,35))
    p.prop("fossil",(11,43),(18,39),(23,37))
    p.prop("driftwood",(43,41),(57,33))
    p.field("shade",(10,7,18,16),(15,8,24,16),(14,13,23,19))
    p.field("snow",(42,11,50,17),(49,6,56,14),(50,12,57,16))
    p.field("dry",(8,33,14,43),(12,34,21,41),(17,32,25,40))
    p.field("coast",(40,31,49,36),(45,34,54,40),(52,30,57,36))
    p.bed("rose",(9,10,12,15),(15,9,21,11),(16,14,18,18),(19,11,24,13))
    p.bed("iris",(48,30,52,34),(42,32,47,35),(50,38,53,40))
    p.notice(30,30,"零地带　记录四个观测点，再来这里领取调查补给。")
    p.objects[-1].update(light_survey="log")
    p.visitor(34,30,"考察员","scientist","光洞把四处草场拼在了一起。北边向左找竹林，向右看雪。南边有沙丘和海滩。")
    p.data["light_groves"]=[]
    # Bounds, local identifier, observation point, and species at this gate.
    for area,lens,ids,(x,y),text in [
        ("竹林","green",[275,531,326,452,689],(14,13),"落叶里有一串细细的脚印，树顶的竹叶却在摇。"),
        ("雪岭","blue",[460,334,581,277,561],(53,13),"在雪上能看到几根羽毛。风沿冰壁吹上来，一直吹到高空。"),
        ("沙丘","yellow",[219,558,695,687,469],(16,36),"沙子底下传来沉闷的回声。那堆岩石刚才还在另一边。"),
        ("海岸","red",[195,419,272,618,693],(48,35),"潮水退去，岸边的长草里传来拍打尾巴的声音。")]:
        p.notice(x,y,text)
        p.objects[-1].update(light_survey=lens)
        p.data["light_groves"].append(dict(label=area,key=lens,at=[x,y],species=ids))
    p.roster((32,32))
