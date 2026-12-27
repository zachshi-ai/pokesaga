"""Footpaths through the two optional worlds and seven international crossings."""
from math import cos, pi, sin
from PIL import Image, ImageDraw
import numpy as np

from . import boroughs
from . import floating_gardens as sky
from .plan import cells, adjacent, VECTORS
from .tiles import WET, speckle
from .galar_rooms import Room
from .shops import JADE, PLUM, COIN, DENIM
from .habitation import clock
from .ravines import effect

ROUTES = {}
OUT = "res://assets/street_layers/passages/"


def passage(mid, base="meadow", pavement="trail", rim="hedge"):
    def register(fn):
        ROUTES[mid] = (base, pavement, rim, fn)
        return fn
    return register


def guide(p, text, x, y, facing="down"):
    p.people((x, y, facing))
    p.npcs[0]["lines"] = [text]


def landmark(p, key, picture, x, y, width, depth, anchor=None):
    asset = OUT + key + ".png"
    p.sheets[asset] = picture
    ox, oy = anchor or [picture.width//2, picture.height]
    p.props.append([asset, x, y, [ox, oy]])
    left = x - width//2
    p.hard |= cells(left, y-depth+1, left+width-1, y)
    p.bearings[asset,x,y] = tuple(range(left, left+width))
    p.cover |= cells(x+(8-ox+3)//16, y+1-oy//16, x+(8-ox+picture.width-4)//16, y)


@passage("dream_cottage", "wall", "plank", "iron")
def cottage(p):
    # The room is twelve tiles tall. Keep the windows, PC and exit in
    # view at once and give the camera equal margins on either side.
    p.data["hoenn_art"]["field_framing"] = {"zoom": 5/3}
    r = Room(p,(1,3,13,11),PLUM,[(2,2),(6,3),(11,2)],floor="plank")
    r.entry(7,11,home=False)
    r.plants((1,3),(13,3),(1,10),(13,10),(5,3))
    r.appliance(6,3,3,"work")
    r.read(7,3,"小册子上画着一圈箭头。去西边找大树，穿过云海，沿海滩往北，最后从洋馆回家。")
    r.paint(clock,80,28)
    r.library(2,3,3)
    r.cot(11,3)
    r.mat((2,5,6,8),3,JADE)
    r.mat((7,9,8,10),2)
    r.couch(3,6,3)
    r.desk(10,8,3,2,service=False)
    r.paint(teapot,11,8)
    r.read(11,8,"玻璃壶里的花茶还是温的。")
    r.wares(1,8,1,"blooms")
    r.pc(9,3)
    p.points((7,10),(8,10),(9,4),(7,4))


def teapot(d, x, y):
    u,v = x*16+7,y*16
    d.ellipse((u-10,v-1,u+10,v+6),"#fff3cf","#99869d")
    d.ellipse((u+3,v-5,u+9,v+1),"#ac7e9e","#613c69")
    d.polygon([(u-2,v-1),(u-11,v-6),(u-6,v+1)],"#aa7193","#704061")
    d.ellipse((u-5,v-7,u+5,v+3),"#b772a1","#593959")
    d.line((u-3,v-5,u+3,v-5),"#ffefa2")
    d.line((u-1,v-8,u+1,v-8),"#524057")
    d.point((u-2,v-2),"#fff2cb")


def canopy(medical):
    """The red awning has a pharmacy emblem, the blue one a row of produce."""
    a,b,c = ("#a44563","#ee6775","#ffb784") if medical else ("#406489","#4ea0b9","#93dfce")
    im=Image.new("RGBA",(66,42))
    d=ImageDraw.Draw(im)
    ink="#4b3c51"
    for x in (6,57):
        d.rectangle((x,16,x+3,40),"#a96d48",ink)
        d.line((x+1,22,x+1,39),"#ffe399")
    d.rectangle((8,28,57,39),"#a26747",ink)
    for i in range(5):
        u=10+9*i
        if medical:
            d.rectangle((u,24,u+6,30),b if i%2 else "#fff5d9",ink)
            d.line((u+1,23,u+5,23),a)
            d.point((u+1,26),"#fffed4")
        else:
            d.ellipse((u,24,u+7,31),["#ff9e41","#ff6469","#abd04e"][i%3],ink)
            d.line((u+3,25,u+5,22),"#598755",2)
            d.point((u+2,26),"#fff7ab")
        d.line((u,34,u+6,34),"#db9859",3)
    d.rectangle((5,30,60,32),"#ffdb92",ink)
    d.polygon([(1,15),(9,1),(56,1),(64,15),(64,20),(1,20)],ink)
    for i in range(7):
        x=10+i*6.5; u=2+i*9
        d.polygon([(round(x),2),(round(x+6),2),(u+8,15),(u,15)],b if i%2==0 else "#fff1c2")
        d.rectangle((u,15,u+8,18),a if i%2==0 else "#dfbd94")
        d.rectangle((u+1,19,u+7,20),b if i%2==0 else "#ffe8ba")
    d.line((10,3,55,3),c)
    if medical:
        d.ellipse((26,1,40,15),"#fff4d8",ink)
        d.rectangle((28,7,38,9),a)
        d.rectangle((32,3,34,13),a)
    return im


@passage("dream_village")
def village(p):
    p.people((10,16,"left"),(24,10),(27,16,"left"),(21,13,"left"))
    p.npcs[0]["lines"]=["花田中间的脚印绕着池子转了一圈。清早我来浇水时，它们还没在这儿呢。"]
    p.notice(3,12,"西边的林荫路通往梦之树。")
    p.notice(18,23,"红屋顶小屋以南，沿石板路去洋馆。")
    p.notice(24,17,"过木桥走梦烟小径，可回到合众的梦的遗址。")
    p.oval("moss",(-2,-4,21,3),(-6,22,10,29))
    p.oval("water",(24,18,33,25),(27,17,31,21))
    p.oval("garden",(1,14,14,22),(14,2,23,9))
    p.lane(3,(0,13),(9,13),(16,14),(24,14),(26,16),(26,26))
    p.lane(3,(17,26),(17,21),(14,18),(14,14))
    p.spans.append((26,18,24,True,"teak"))
    for x in (24,28):p.rail("piling",(x,19),(x,23))
    p.verge("meadow",(22,24,24,26),(19,24,21,26))
    p.box("meadow",(24,17,33,17))
    p.box("meadow",(25,25,27,26))
    p.lane(2,(9,10),(9,14))
    p.lane(2,(4,13),(4,18),(5,19),(12,19),(14,17))
    p.lane(2,(21,14),(22,11),(24,11))
    p.lane(2,(12,19),(12,22),(17,22))
    p.lane(1,(6,16),(10,16),(12,16),(12,18))
    p.square("promenade",(22,10,26,11),(26,15,28,17))
    p.square("trail",(21,12,25,14),(23,15,25,16),(25,17,25,18))
    p.verge("meadow",(21,16,23,17))
    p.verge("garden",(13,10,14,11))
    p.verge("meadow",(24,17,24,17))
    p.rail("white",(28,16),(30,16))
    p.plaza("promenade",(14,11,23,17))
    p.verge("garden",(5,14,7,14),(11,14,12,14),(6,18,7,18),(12,20,13,20))
    p.bed("mix",(11,14,12,14),(12,20,13,20))
    p.bed("rose",(5,14,10,15),(7,17,10,18),(14,7,16,9),(6,10,7,10))
    p.bed("iris",(16,5,21,7),(17,8,18,9),(13,16,13,17),(19,19,22,20),(2,16,3,18),(5,17,6,18))
    p.bed("mix",(5,21,9,22),(10,11,12,11),(28,12,31,13),(28,22,32,23))
    p.rail("white",(3,11),(6,11))
    p.rail("white",(9,20),(12,20))
    p.rail("white",(12,11),(13,11))
    p.rail("fence",(18,21),(21,21),(21,23))
    p.rail("fence",(13,23),(13,24),(15,24))
    p.rail("white",(28,10),(31,10),(31,11))
    p.prop("bench",(17,10),(19,19))
    p.prop("streetlamp",(11,10),(22,16),(15,22),(22,10))
    p.prop("berry",(5,6),(17,6),(19,6),(21,6))
    p.prop("lilies",(30,20),(29,22))
    p.prop("reed",(32,22),(24,22))
    p.grove("tree",(0,0,5,10),(4,0,20,3),(13,1,15,7),(25,0,34,6),(30,5,34,10),
            (0,21,10,26),(0,14,2,23),(18,24,24,26),(32,10,34,17))
    p.prop("tree",(2,10),(13,7),(21,8),(24,6),(27,8),(30,10),(21,22),(9,24))
    house=boroughs.cottage("briar",112,56)
    landmark(p,"rose_gable",house,9,9,7,6)
    p.shadows.append((6,4,12,9))
    p.buildings.append((6,4,12,9,"dream_cottage"))
    p.doorsteps.add((9,10))
    p.exits["dream_cottage"]=((9,10),"down")
    landmark(p,"healing_tent",canopy(True),24,9,3,2)
    landmark(p,"market_tent",canopy(False),29,15,3,2)
    p.points((24,11),(26,16),(19,14))


def inscription(p, x, y, line):
    p.objects.append(dict(kind="sign", at=[x,y], text=line, reading=True))


def focus(p, scale, *places):
    p.data["hoenn_art"]["field_framing"]={"zoom":scale,"views":list(places)}


def loop(p, name, frames, x, y, anchor=None, start=0):
    """A visual effect without a second footprint (lights, waves, birds)."""
    urls = [OUT + name + "_%02d.png" % t for t in range(len(frames))]
    for key,frame in zip(urls,frames):
        p.sheets[key]=frame
    effect(p,urls,x,y,anchor or [frames[0].width//2,frames[0].height],start)
    p.bearings[urls[start],x,y]=()


def moving(p,key,frames,x,y,width,depth,anchor=None):
    names=[OUT+key+"_%02d.png"%i for i in range(len(frames))]
    landmark(p,key+"_00",frames[0],x,y,width,depth,anchor)
    p.sheets.update(zip(names,frames))
    p.data["hoenn_art"].setdefault("prop_cycles",{})[names[0]]=names


def star(d,x,y,r,a,b):
    d.line((x-r,y,x+r,y),a)
    d.line((x,y-r-1,x,y+r+1),a)
    if r>1:d.rectangle((x-1,y-1,x+1,y+1),a)
    d.point((x,y),b)


def wishing_tree():
    im=Image.new("RGBA",(192,154))
    d=ImageDraw.Draw(im)
    dark="#393449"
    leaf=["#1b4940","#215d48","#2c7c49","#469744","#73b346","#acd152","#d5eb74","#fcf5a1"]
    d.ellipse((28,131,164,153),(26,59,43,95))
    # Buttress roots, alternating grooves and the arch over the hollow.
    for s in (-1,1):
        def path(coords):return [(96+s*x,y) for x,y in coords]
        d.polygon(path([(-4,143),(39,149),(59,141),(41,138),(26,122),(19,102),
                        (20,94),(46,85),(65,62),(37,70),(4,86),(-5,71)]),"#815038",dark)
        d.polygon(path([(14,92),(23,91),(20,114),(28,133),(47,146),(30,147),
                        (13,134),(10,116)]),"#573842")
        for i in range(4):
            u=i*6
            a=path([(u+10,83),(u+2,99),(u+3,112),(u+7,129),(u+14+i*3,141),(u+20+i*6,144)])
            d.line(a,"#503544",4)
            d.line([(x-s*2,y) for x,y in a[1:]],"#b97541",3)
            d.line([(x-s*3,y) for x,y in a[2:]],"#f6b653")
        d.line(path([(13,111),(16,103),(15,99)]),"#5b363b",2)
        d.line(path([(25,128),(29,133),(33,134)]),"#ffc875")
    d.ellipse((81,104,109,141),"#c88848",dark)
    d.ellipse((83,107,107,139),"#513944","#f0b950",2)
    d.ellipse((88,112,103,134),"#292d42")
    for j in range(4):
        y=134+2*j
        d.arc((78,y-7,112,y),0,180,"#cd8d45",2)
    # Broad sprays of leaves stay legible at field resolution.
    def bough(x,y,w,h,tier):
        d.ellipse((x-w,y-h,x+w,y+h),leaf[tier],leaf[0])
        for row in reversed(range(-h+2,h+1,4)):
            span=int(w*max(0,1-(row/h)**2)**.5)
            for i in range(-span,span+1,6):
                s=speckle(i+x,row+y,tier)
                u=x+i+s%3-1;v=y+row+(s//7)%3-1
                n=min(6,max(1,tier+round(1.1-1.5*row/h-.54*i/w)+(s>>8)%2))
                d.polygon([(u-4,v-1),(u-1,v-4),(u+3,v-2),(u+3,v+1),
                           (u+1,v+4),(u-3,v+2)],leaf[n-1])
                d.polygon([(u-3,v-2),(u-1,v-4),(u+3,v-1),(u+1,v+2),(u-1,v+1)],leaf[n])
                d.line((u-2,v-3,u,v-3),leaf[n+1])
                if s%4==0:d.line((u-1,v-2,u+1,v),leaf[n+1])
    for args in ((93,66,63,33,1),(42,63,32,22,1),(139,58,43,22,1),
                 (32,75,23,18,2),(156,72,28,16,2),(58,75,24,22,2),
                 (131,81,21,15,2),(30,55,19,14,2),(162,49,18,13,2),
                 (94,72,23,15,2),(126,52,24,21,3),(62,44,27,25,3),
                 (145,39,21,14,3),(95,43,23,23,2),(109,32,26,20,3),(88,23,18,15,3)):
        bough(*args)
    for args in ((54,139,13,6,2),(138,138,15,7,2),(72,145,12,4,2),(117,143,8,4,1)):
        bough(*args)
    for x,y,gap in [(26,85,12),(46,84,23),(72,87,11),(122,87,20),(145,76,11),(162,78,24)]:
        d.line((x,y,x,y+gap),"#603542")
        d.point((x+1,y+gap-3),"#ffc656")
        y+=gap
        d.line((x,y+4,x,y+9),"#b83c45",2)
        d.rounded_rectangle((x-4,y,x+4,y+6),2,"#ff8c55","#633241")
        d.rectangle((x-2,y+1,x+2,y+5),"#ffdf77")
        d.rectangle((x-1,y+1,x,y+4),"#fffed3")
        d.line((x-2,y+7,x+2,y+7),"#6b3842")
    return im


def pollen(w,h,seed=11,n=30):
    for t in range(12):
        im=Image.new("RGBA",(w,h))
        d=ImageDraw.Draw(im)
        for i in range(n):
            key=speckle(i,94,seed)
            x=6+key%(w-12)
            y=6+(key>>10)%(h-12)
            angle=pi*(i*7+t)/6
            radius=round(1+1.7*sin(angle))
            if radius<0:continue
            x+=int(3*sin(angle));y+=int(3*cos(angle))
            d.ellipse((x-4,y-4,x+4,y+4),(255,230,94,46))
            star(d,x,y,radius,"#ffec7d","#ffffec")
        yield im


@passage("dream_oak","fern")
def oak(p):
    guide(p,"树洞里藏了好多许愿笺。右边两条小道，上面一条回花田，下面那条会走到云上。",16,16,"right")
    p.notice(30,11,"向东回梦境小屋。")
    p.notice(30,22,"穿过东边的林隙，前往开阔天空。")
    p.oval("meadow",(3,7,30,25))
    p.grove("tree",(11,0,27,8))
    p.oval("moss",(11,1,29,14),(0,3,12,18))
    p.oval("water",(3,4,12,10),(6,8,12,12))
    p.lane(3,(34,13),(27,13),(24,15),(18,15))
    p.lane(3,(34,20),(25,20),(21,18),(19,15))
    p.lane(2,(25,13),(25,20))
    p.lane(2,(19,15),(12,15),(8,13),(5,13),(5,18),(8,21),(16,21),(18,20),(20,17))
    p.lane(2,(10,14),(10,12))
    p.square("plank",(8,10,11,12))
    p.rail("piling",(8,10),(11,10))
    p.verge("meadow",(23,15,24,17))
    p.plaza("trail",(15,13,23,17))
    p.verge("fern",(15,13,16,14),(21,16,22,17),(22,14,23,14),(12,16,13,16))
    p.bed("mix",(15,13,16,14),(21,16,22,17),(22,14,23,14))
    p.prop("berry",(14,14),(21,17))
    p.field("shade",(7,16,14,19),(13,17,16,19),(10,22,19,24),(26,15,31,18))
    p.rail("fence",(28,14),(31,14))
    p.rail("fence",(27,19),(31,19))
    p.rail("white",(6,12),(8,12))
    p.bed("iris",(13,12,16,13),(21,12,23,13),(6,14,7,15),(22,21,26,22))
    p.bed("rose",(9,12,13,13),(22,16,24,17),(18,19,19,20))
    p.prop("lilies",(7,7),(10,8))
    p.prop("reed",(5,9),(11,9))
    p.grove("tree",(0,0,34,3),(0,1,4,24),(3,21,8,26),(27,2,33,10),
            (20,22,34,25),(1,25,19,26))
    p.prop("tree",(5,4),(11,7),(13,10),(30,8),(33,16),(20,23))
    p.prop("stump",(4,15),(26,22))
    p.prop("bench",(8,11))
    p.bed("rose",(7,19,9,20),(13,18,16,19),(15,22,18,23))
    p.bed("iris",(23,15,24,16),(26,15,27,18))
    p.prop("tree",(28,17))
    landmark(p,"wishing_tree",wishing_tree(),19,12,7,3)
    loop(p,"pollen",list(pollen(212,142)),19,13)
    inscription(p,19,12,"树洞里有一张画着海浪的许愿笺。背面写着「但愿在海上也能看见这棵树的灯」。")
    p.points((19,13),(19,14))
    focus(p,1.32,[19,15,10,9,68])



def winter_garden(west):
    """Paired hothouses on the two sides of the open clock passage."""
    im=Image.new("RGBA",(112,110))
    d=ImageDraw.Draw(im)
    ink=boroughs.NIGHT
    cream=("#eccd9b","#d2a479","#ad6f60","#805256","#fff2c2")
    roof=boroughs.VIOLET
    boroughs.wall(d,(4,56,107,109),cream,stone=True)
    boroughs.hip(im,1,27,110,57,roof)
    for x in (17,55,94):
        d.rounded_rectangle((x-11,68,x+11,98),8,"#fff7cd","#83555c")
        d.ellipse((x-8,71,x+8,87),"#55729b",ink)
        d.rectangle((x-8,78,x+8,97),ink)
        boroughs.glass(d,x-8,78,17,20,lit=x==(17 if west else 94),bars=5)
        d.line((x,71,x,78),"#efc079")
        d.line((x-7,78,x+7,78),"#ebac68")
        d.line((x-8,88,x+8,88),"#804755")
        boroughs.trough(d,x-11,99,22,"#ff6274" if west else "#a9acff")
    for x in (33,77):
        d.rectangle((x-3,61,x+3,108),cream[0],ink)
        for y in (62,66,97,104):
            d.rectangle((x-4,y,x+4,y+2),cream[4],cream[2])
    d.rectangle((27,25,83,50),cream[0],ink)
    boroughs.glass(d,30,31,51,17,bars=7)
    d.line((30,40,80,40),ink)
    boroughs.dome(d,55,30,28,boroughs.PEACOCK)
    d.ellipse((53,0,57,4),"#ffdb6f",ink)
    for x in (10,100):
        for j in range(25):
            u=x+round(2*sin(j/2));v=46+j*2
            d.line((u,v,u,v+3),"#3b6647")
            if speckle(u,v)%5==0:continue
            s=(-1)**j
            d.polygon([(u,v),(u+s*4,v-1),(u+s*2,v+3)],"#548443","#39664a")
            d.point((u+s*2,v),"#abcc56")
    return im


def covered_walk():
    im=Image.new("RGBA",(112,92))
    d=ImageDraw.Draw(im)
    cream=("#e7cca1","#ca9578","#9e625e","#7e5257","#fff2c2")
    ink=boroughs.NIGHT
    for x in (8,103):
        boroughs.wall(d,(x-7,40,x+7,91),cream,stone=True)
        d.line((x+4,42,x+4,85),cream[2],2)
        d.line((x-4,44,x-4,85),cream[4],2)
        for y in (55,82):
            d.rectangle((x-7,y,x+7,y+3),cream[0],ink)
    boroughs.wall(d,(0,24,111,60),cream,stone=True)
    # Cut the arch free. A tile-aligned arcade remains five cells wide.
    d.ellipse((16,42,95,101),(0,0,0,0))
    d.rectangle((16,72,95,91),(0,0,0,0))
    for r,c in enumerate((ink,cream[2],cream[0],cream[4],ink)):
        d.arc((12+r,38+r,99-r,106-r),189,351,c)
    boroughs.hip(im,0,18,111,31,boroughs.VIOLET)
    boroughs.gable(im,56,37,29,boroughs.VIOLET,height=29)
    d.ellipse((44,15,68,39),cream[4],ink)
    clock(d,56,27)
    return im


@passage("dream_manor","moss")
def manor(p):
    guide(p,"洋馆的两座花房还亮着灯。听见整点的钟声了吗？穿过钟楼的拱门就到村子了。",19,15,"left")
    p.notice(12,3,"北行经钟楼回梦境小屋。")
    p.notice(17,27,"往南去光辉海洋，浅色路面一直铺到灯塔。")
    p.oval("meadow",(1,4,28,25))
    p.oval("garden",(0,16,14,29),(15,15,30,29))
    p.oval("water",(13,14,17,17))
    p.bed("mix",(13,14,13,14),(17,14,17,14),(13,17,13,17),(17,17,17,17))
    p.rail("iron",(13,13),(17,13))
    p.lane(3,(15,0),(15,11),k="promenade")
    p.lane(3,(15,20),(15,30))
    for s in (-1,1):
        x=15+s*4
        p.lane(3,(15,11),(x,12),(x,19),(15,21),k="promenade")
        p.lane(2,(x,12),(15+s*10,12),(15+s*11,15),(15+s*10,21),
               (15+s*6,25),(15,25))
        p.rail("white",(15+s*9,13),(15+s*6,13))
        p.rail("white",(15+s*9,20),(15+s*6,20))
        p.prop("streetlamp",(15+s*7,12),(15+s*4,23))
        p.prop("bench",(15+s*3,24))
    p.square("promenade",(13,18,17,19))
    p.verge("garden",(11,16,11,16),(7,18,8,19),(21,18,22,18),(8,15,9,15))
    p.bed("iris",(7,18,8,19),(21,18,22,18),(8,15,9,15))
    p.field("shade",(5,15,9,19),(6,21,10,23),(21,14,25,19),(20,21,23,23))
    p.bed("rose",(7,14,9,14),(13,13,17,13),(13,19,17,19),(6,22,10,23),(20,22,25,22))
    p.bed("iris",(5,14,6,16),(20,14,23,15),(17,23,18,24),(12,23,13,24))
    p.prop("lilies",(15,17))
    p.prop("berry",(5,20),(24,20),(9,25),(22,24))
    p.grove("tree",(0,0,4,28),(26,0,30,28),(4,0,12,3),(18,0,25,3),
            (4,26,13,30),(18,26,26,30))
    for x in (8,22):
        landmark(p,"winter_garden_"+str(x),winter_garden(x==8),x,10,7,7)
        p.shadows.append((x-3,4,x+3,10))
    # The arch has only two load-bearing jambs. The whole vault is walkable.
    landmark(p,"clock_span",covered_walk(),15,10,0,0)
    p.hard.update(cells(12,9,12,10)|cells(18,9,18,10))
    p.bearings[OUT+"clock_span.png",15,10]=(12,18)
    p.cover-=cells(14,9,16,10)
    p.points((14,10),(15,10),(16,10),(15,20))
    inscription(p,8,10,"左侧花房。玻璃上有一串小小的足印，从花架旁绕到了草丛里。")
    inscription(p,22,10,"右侧花房。夜里开花的那一株，花瓣的颜色像月光。")
    focus(p,1.4,[15,13,11,8,55])



def headlight():
    from .liberty import lens
    im=Image.new("RGBA",(74,125))
    d=ImageDraw.Draw(im)
    ink=boroughs.NIGHT
    for y in range(54,119):
        r=15+(y-54)//10
        colors=("#7c96ae","#d1dedf","#ffffdc","#efeed5","#acb9bf","#627390")
        if 68<=y<80 or 97<=y<109:colors=("#a84d54","#e96456","#ff956e","#ff724f","#c14d55","#723851")
        for w,tint in zip([r,r-1,r-4,r-7,r-15,5-r,2-r],[ink,*colors]):
            d.line((37-w,y,37+r,y),tint)
        d.point((37+r,y),ink)
    for y in (83,100):
        for u in ((29,45) if y==83 else (37,)):
            d.rounded_rectangle((u-3,y,u+3,y+10),3,"#c0e9ed",ink,2)
            d.line((u-2,y+8,u+2,y+8),"#417c9a")
    for i in range(3):
        a=13-i*3;b=114+3*i
        d.rectangle((a,b,74-a,b+3),"#758aa3",ink)
        d.line((a+1,b+1,72-a,b+1),"#ebebce")
    lens(d,37,51)
    return im


def flash():
    im=headlight()
    for t in range(12):
        light=Image.new("RGBA",im.size)
        d=ImageDraw.Draw(light)
        angle=pi*t/6
        x=37+round(11*sin(angle))
        r=round(6+6*cos(angle))
        for i in range(3,0,-1):
            size=r*2*i//3
            d.ellipse((x-size,34-size,x+size,34+size),(255,235,97,130-36*i))
        if r>1:star(d,x,34,r//2,"#ffffba","#fff")
        yield Image.alpha_composite(im,light)


def coast(p):
    from .borders import shells
    def trim(pic):
        d=ImageDraw.Draw(pic,"RGBA")
        sand=[]
        for y,x in np.ndindex(p.road.shape):
            pt=int(x),int(y)
            k=p.terrain(pt)
            seed=speckle(x,y,82)
            if k in ("sand","shell") and not p.is_lane(pt) and seed%9==0:
                sand.append(pt)
            if k not in WET:continue
            u,v=x*16,y*16
            if not seed%9:
                t=u+5+(seed>>4)%7
                d.line((t-4,v+6,t+4,v+6),"#89edeb")
                d.line((t,v+8,t+6,v+8),"#b8faff")
                d.line((t-3,v+10,t+2,v+10),"#7fcef1")
            for i,j in VECTORS:
                q=x+i,y+j
                if not p.inside(q) or p.terrain(q) not in ("sand","shell"):continue
                for a,c in enumerate(("#72c6ca","#a8e0d5","#e6fff1","#cbf3e5","#8ddce1","#7bcbdc")):
                    for n in range(16):
                        z=(15 if i+j==1 else 0)-(i+j)*a
                        d.point((u+(z if i else n),v+(n if i else z)),c)
        shells(d,sand)
    p.feature(trim)


@passage("dream_sea","sea","shell","piling")
def dream_sea(p):
    from .ravines import flock
    p.oval("sand",(3,3,26,22),(0,10,13,20),(21,12,28,18),(6,14,17,25))
    p.box("sea",(0,8,1,21))
    p.oval("meadow",(5,5,21,16),(10,0,23,8))
    p.box("meadow",(13,0,20,4))
    p.oval("moss",(3,9,10,16))
    p.oval("deep",(-14,23,23,43),(22,-9,44,9),(25,19,39,37))
    p.lane(3,(17,0),(17,6),(15,10),(15,14),(19,15),(26,15))
    p.lane(2,(15,12),(8,12),(7,14),(7,18),(11,20),(15,20),(19,16))
    p.square("promenade",(9,12,13,13))
    p.square("teak",(25,14,34,16))
    p.square("plank",(11,21,13,27),(9,26,15,27))
    p.box("teak",(25,13,34,13),(25,17,34,17))
    p.box("plank",(10,23,10,25),(14,23,14,25))
    p.rail("piling",(25,13),(34,13))
    p.rail("piling",(25,17),(34,17))
    p.rail("piling",(10,23),(10,25))
    p.rail("piling",(9,27),(10,27))
    p.rail("piling",(14,27),(15,27))
    p.prop("lantern",(15,26))
    p.prop("driftwood",(21,17))
    p.rail("piling",(14,23),(14,25))
    p.rail("white",(5,17),(6,17))
    p.rail("white",(9,14),(11,14))
    p.rail("white",(19,4),(19,8))
    p.bed("rose",(5,12,6,14),(12,8,14,10),(17,10,18,11))
    p.bed("iris",(18,8,21,10),(8,14,12,15),(12,5,15,7))
    p.prop("palm",(4,14),(6,10),(18,10),(21,8),(13,17),(11,18),(6,18),(20,20),(23,13))
    p.prop("driftwood",(4,18),(16,21))
    p.prop("bench",(19,13),(9,26))
    p.prop("sail",(27,23),(5,25))
    p.prop("boat",(18,27))
    p.prop("buoy",(21,24),(29,12),(30,19),(27,9),(6,21))
    p.prop("crate",(24,17))
    p.rail("piling",(2,11),(2,13))
    guide(p,"海上看得到两种灯。灯塔一闪一闪，西边树梢上的小灯却整晚都亮着。",14,14,"right")
    p.notice(19,2,"灯塔西，栈桥东，北面通往洋馆小径。")
    p.notice(27,13,"往东过栈桥，走上云端。")
    moving(p,"willow_light",list(flash()),10,11,5,3)
    inscription(p,10,11,"灯塔底座上挂着许愿笺。有人用金色的线把树梢和灯塔连在了一起。")
    coast(p)
    flock(p,29,9)
    flock(p,19,29,6)
    p.points((12,27),(10,12))
    focus(p,1.58,[10,14,8,7,62])



@passage("dream_sky","crag","promenade")
def open_sky(p):
    from .ravines import flock
    guide(p,"这边总有两股风。一股带着花粉，通往梦之树；另一股闻起来咸咸的，通往大海。",17,14,"left")
    p.notice(3,11,"上层西口通往梦之树。")
    p.notice(4,22,"下层西口通往光辉海洋。")
    p.oval("meadow",(8,9,22,18),(23,3,32,10),(22,15,32,24))
    p.box("meadow",(0,11,5,15),(0,18,6,22))
    p.oval("garden",(8,4,17,10),(9,19,17,24))
    p.lane(3,(0,13),(10,13),(15,15),(18,15))
    p.lane(3,(0,20),(13,20),(15,15))
    p.lane(2,(11,13),(11,7),(12,6),(15,6))
    p.box('garden',(15,17,17,19),(25,16,29,18))
    p.lane(3,(18,15),(26,15),(27,16),(27,19))
    p.lane(2,(15,20),(21,20),(27,20))
    p.lane(2,(24,6),(27,6),(27,10))
    p.plaza("promenade",(12,12,18,16))
    p.verge("crag",(18,16,20,17),(10,17,11,18))
    p.rail("white",(1,15),(4,15))
    p.rail("white",(1,18),(4,18))
    p.bed("rose",(9,9,10,11),(12,8,16,9),(26,16,29,17),(10,22,13,23))
    p.bed("iris",(3,14,5,15),(17,10,20,11),(15,22,17,23),(29,19,31,22))
    p.prop("berry",(14,7),(19,13),(30,8),(29,23))
    p.prop("bench",(12,22),(25,18))
    p.prop("streetlamp",(5,12),(5,21),(12,14),(16,18),(25,8),(29,19))
    p.box("meadow",(25,14,29,16))
    p.box("garden",(16,4,16,8))
    sky.horizon(p,day=True)
    for x,y,n,v in [(5,13,9,False),(6,20,10,False),(16,6,24,False),
                    (27,9,14,True),(18,20,23,False),(21,15,25,False)]:
        sky.span(p,x,y,n,v,True)
    flock(p,21,5,3)
    flock(p,6,9,1)
    flock(p,27,14,7)
    moving(p,"wind",list(map(sky.windsock,range(12))),27,5,1,1,[20,71])
    inscription(p,27,5,"风向袋朝东飘。掠过木杆的白羽毛打了个转，又飘到了下层的花圃里。")
    p.points((27,18),(27,7),(12,7))
    focus(p,1.7)



def pylons(p,*points,amber=False,h=22):
    for x,y in points:
        landmark(p,"marker_%s_%d"%("amber" if amber else "blue",h),sky.needle(amber,h),x,y,1,1)


@passage("distortion_threshold","crag","basalt")
def threshold(p):
    p.people((17,14,"right"),(23,16,"left"))
    p.npcs[0]["lines"]=["我把仪器的金环对准了送行之泉。回去时，走右上方有金色石柱的那座桥。"]
    p.notice(35,5,"东边的金色石柱通向神奥的送行之泉。")
    p.notice(34,17,"下方的东桥通往倒置石柱群。")
    p.notice(21,27,"南桥直达归途祭台。")
    p.oval("mist",(11,6,27,21),(4,10,10,17),(29,3,41,10),(30,12,41,18))
    p.box("mist",(16,25,22,30))
    p.lane(3,(38,7),(28,7),(25,10),(25,13),(22,15))
    p.lane(3,(38,15),(19,15),(19,30))
    p.lane(2,(19,15),(8,15),(7,13),(7,12))
    p.lane(2,(14,15),(14,11),(17,11))
    p.plaza("basalt",(14,11,24,19))
    p.square("slate",(16,14,22,16),(18,12,20,18))
    sky.horizon(p,sun=(125,81))
    sky.span(p,26,7,30,False)
    sky.span(p,26,15,31,False)
    sky.span(p,19,20,25,True)
    sky.span(p,9,15,13,False)
    sky.roundel(p,19,15)
    moving(p,"armillary",list(map(sky.orrery,range(12))),19,11,5,2)
    inscription(p,19,11,"星仪上刻着一条环路。顺着蓝色晶石走一圈，可以沿南桥回到这里。")
    pylons(p,(32,5),(32,9),(17,27),(21,25),amber=True)
    pylons(p,(33,13),(33,17),(16,18),(22,18),(6,11),(8,11))
    p.points((19,12),(19,15),(7,12),(20,15))
    focus(p,1.55,[19,14,9,9,54])



@passage("distortion_pillars","crag","slate")
def columns(p):
    guide(p,"倒挂在上面的晶石纹丝不动。我扔的石子却飞了上去。沿着脚下的蓝桥往南，就能看到水往上流。",19,12,"down")
    p.notice(4,11,"向西回反转世界入口。")
    p.notice(21,23,"南边通往逆流瀑布。")
    p.oval("mist",(-3,9,9,16),(12,6,24,17),(26,6,36,14),(27,16,35,22))
    p.box("mist",(15,21,23,26))
    p.lane(3,(0,13),(19,13),(19,26))
    p.lane(3,(15,13),(15,9),(31,9),(31,19))
    p.lane(3,(31,19),(31,21),(28,23),(19,23))
    p.oval("mist",(24,20,32,24))
    p.plaza("basalt",(15,10,22,16))
    p.square("basalt",(17,22,21,25))
    sky.horizon(p,sun=(521,55))
    for x,y,n,v in ((8,13,13,False),(19,16,21,True),(23,9,27,False),(31,13,17,True),(23,23,27,False)):
        sky.span(p,x,y,n,v)
    sky.vault(p,(3,4,26,False),(7,2,59,True),(11,4,42,False),(17,1,30,True),
              (23,1,34,False),(26,2,18,False),(7,19,56,True),(13,18,38,False),
              (24,14,40,True),(26,15,20,False),(37,12,65,True))
    sky.roundel(p,18,14,26,sky.JADE)
    pylons(p,(5,15),(6,11),(13,9),(21,7),(22,15),(15,16),(16,22),(22,22),h=28)
    pylons(p,(29,7),(34,10),(28,18),(34,19),amber=True,h=48)
    inscription(p,34,10,"石柱基座上的箭头朝上。对面悬着的那一根，也刻着一模一样的箭头。")
    p.points((18,14),(32,9),(31,19),(19,24))
    focus(p,1.6)



@passage("distortion_cascade","crag","basalt")
def falls(p):
    guide(p,"试试站在西桥正中。水珠从脚下升起来，到桥的另一侧才冒出来。",24,9,"left")
    p.notice(17,3,"北面返回倒置石柱群。")
    p.notice(4,13,"过了瀑布向西，抵达归途祭台。")
    p.box("mist",(16,0,22,4),(17,8,20,13))
    p.oval("mist",(-4,7,8,15),(16,6,27,14),(20,15,29,20),(2,15,9,21))
    p.lane(3,(19,0),(19,8),(21,10),(21,11),(0,11))
    p.lane(3,(21,11),(24,11),(24,17),(27,17))
    p.lane(2,(6,11),(6,18))
    p.plaza("slate",(19,9,24,13))
    p.square("slate",(26,16,28,18))
    sky.horizon(p,sun=(66,58))
    sky.span(p,19,4,7,True)
    sky.span(p,7,11,17,False)
    sky.span(p,24,13,16,True)
    sky.span(p,6,14,16,True)
    sky.roundel(p,21,11,30,sky.JADE)
    sky.vault(p,(26,2,27,True),(16,16,55,False),(19,17,21,False),(37,9,41,True))
    # At x=12, the middle of the rising cascade is behind the crossing.
    for side,x in enumerate((12,32)):
        start=3 if not side else 2
        clip=(16*(10-start),16*(13-start)) if not side else None
        w=82 if not side else 98
        seq=[sky.counterflow(w,(20-start)*16,t,4*side,clip) for t in range(12)]
        loop(p,"reverse_flow"+str(x),seq,x,19)
    pylons(p,(5,9),(17,9),(17,13),(26,11),(22,19),(26,19))
    pylons(p,(4,19),(8,19),amber=True,h=36)
    p.points((17,11),(12,11),(28,17),(6,18))
    focus(p,1.6)



@passage("distortion_altar","crag","slate")
def altar(p):
    guide(p,"石碑记着一条近路。沿北桥回入口，再跟着金色的晶石去送行之泉。",12,15,"right")
    p.notice(31,17,"向东前往逆流瀑布。")
    p.notice(14,4,"向北抵达反转世界入口。")
    p.oval("quartz",(6,7,23,21),(25,9,38,20),(8,22,20,28))
    p.box("mist",(14,0,20,4),(9,9,20,17),(19,4,22,10))
    p.lane(3,(17,0),(17,4),(21,4),(21,15),(34,15))
    p.lane(3,(21,15),(15,15),(11,16),(11,18),(15,19),(19,18),(21,15))
    p.lane(3,(15,19),(15,24))
    p.lane(2,(11,15),(8,13),(8,10),(11,7),(14,7),(14,4),(17,4))
    p.plaza("basalt",(11,12,19,17),(11,23,18,26))
    p.lane(2,(13,13),(17,13))
    sky.horizon(p,sun=(473,57))
    p.box("quartz",(8,6,14,11))
    p.box("mist",(13,3,16,6))
    p.verge("crag",(16,6,19,7))
    sky.span(p,21,6,8,True)
    sky.span(p,22,15,26,False)
    sky.span(p,15,20,23,True)
    sky.roundel(p,15,15)
    sky.roundel(p,15,25,25,sky.JADE)
    sky.vault(p,(4,3,51,True),(8,2,23,False),(25,2,46,True),(24,20,69,False),(32,22,29,False))
    moving(p,"altar",list(map(sky.altar,range(12))),15,12,9,3)
    inscription(p,15,12,"石碑上有四道刻痕。入口、倒柱、瀑布、祭台。沿金色刻痕向北，便能回到起点。")
    pylons(p,(27,13),(27,17),(29,13),(29,17),(9,19),(21,18))
    pylons(p,(15,2),(19,2),amber=True,h=20)
    pylons(p,(12,25),(18,25),amber=True,h=32)
    p.points((15,13),(15,25),(8,10))
    focus(p,1.44,[15,15,10,7,60])



@passage("sinnoh_pass_distortion_threshold","crag","trail")
def fissure(p):
    p.shape("pine",(0,17),(4,13),(8,12),(10,9),(18,9),(23,11),(30,10),(30,30),(0,30))
    p.oval("fern",(1,14,27,29),(6,9,19,19))
    p.oval("water",(13,17,28,29),(18,16,26,23),(-3,14,5,20))
    p.box("mist",(11,0,19,4))
    p.lane(3,(30,15),(22,15),(18,14),(14,14),(12,17),(10,20))
    p.lane(3,(15,0),(15,14),k="slate")
    p.lane(2,(11,18),(7,18),(7,22),(9,24),(12,24),(12,21),(10,19))
    p.lane(2,(17,14),(17,17))
    p.square("plank",(16,17,18,20))
    p.plaza("basalt",(12,10,18,13))
    p.rail("fence",(8,14),(10,14),(10,15))
    p.rail("fence",(26,17),(28,17))
    p.rail("piling",(16,18),(16,20),(18,20),(18,18))
    p.square("plank",(16,16,18,17))
    p.rail("white",(9,25),(12,25))
    p.bed("mix",(10,22,11,23),(10,18,11,21),(7,24,8,25))
    p.verge("meadow",(10,21,11,22))
    p.prop("stump",(10,21))
    p.grove("tree",(21,11,26,13),(28,18,30,26))
    p.bed("iris",(7,15,9,16),(13,15,14,16),(19,12,22,12),(8,21,10,21),(13,24,14,26))
    p.bed("mix",(17,14,20,16),(1,22,6,23),(25,13,27,13))
    p.prop("tree",(5,15),(8,13),(11,13),(21,13),(23,12),(26,12),(6,20))
    p.grove("tree",(0,21,7,30),(5,27,16,30),(26,25,30,30),(25,11,30,13))
    p.prop("reed",(25,18),(13,23),(14,25))
    p.prop("lilies",(21,20),(18,25),(3,18))
    p.prop("bench",(9,23))
    p.prop("log",(6,22))
    guide(p,"水里倒映着两片天空。想去反转世界，就从石台上沿蓝桥往北走。",11,16,"right")
    p.notice(28,13,"东边是送行之泉的西岸。")
    p.notice(17,10,"往北过裂隙，前往反转世界。")
    sky.horizon(p,sun=(407,77))
    sky.span(p,15,4,9,True)
    sky.vault(p,(3,4,39,False),(7,2,43,True),(21,5,30,False),(28,3,34,True))
    pylons(p,(13,3),(17,3),(13,10),(18,11))
    p.points((12,17),(17,19),(15,2))
    focus(p,1.62)


def vermilion_gate():
    im=Image.new("RGBA",(110,97))
    d=ImageDraw.Draw(im)
    ink="#363147";tile="#2a4d58";edge="#698796";gold="#ffd379"
    red="#c8443c";shade="#883143";glint="#fc7e43"
    for x in (23,87):
        d.rectangle((x-5,11,x+5,93),red,ink)
        d.line((x-3,13,x-3,88),glint,2)
        d.line((x+3,13,x+3,83),shade,2)
        d.rectangle((x-6,83,x+6,93),tile,ink)
        d.rectangle((x-7,91,x+7,96),edge,ink)
        d.line((x-5,84,x+5,84),gold)
        for n in (18,21,78):
            d.line((x-5,n,x+5,n),shade)
        d.line((x-4,19,x+4,19),gold)
    d.rectangle((11,27,99,33),red,ink)
    d.line((12,28,98,28),glint)
    d.line((12,32,98,32),shade)
    d.rectangle((10,10,100,16),red,ink)
    d.line((10,13,100,13),glint)
    d.rounded_rectangle((47,12,63,35),2,shade,ink)
    d.rectangle((49,14,61,33),gold,ink)
    d.rectangle((51,16,59,31),tile)
    d.polygon([(52,24),(55,19),(58,24),(55,28)],gold)
    for x in range(1,109):
        b=round(abs((x-55)/55)**4*7)
        y=8-b
        d.line((x,y,x,y+5),ink)
        d.line((x,y+1,x,y+3),tile)
        d.point((x,y+1),edge)
        if x%5==0:d.point((x,y+5),gold)
    for x in range(24,87):
        y=37+round(sin((x-24)*pi/63)*6)
        d.line((x,y,x,y+2),shade)
        d.point((x,y+1),gold)
        if x%10==0:
            d.line((x,y+2,x,y+5,x-2,y+5,x-2,y+9),"#fff4bd",2)
    return im


@passage("sinnoh_pass_hisui_jubilife","fern","trail")
def old_stones(p):
    guide(p,"南面是神和镇，西边通往祝庆村。石灯上的苔藓长得最厚的那面，一直朝着村子。",20,8,"left")
    p.notice(3,9,"往西到洗翠的祝庆村。")
    p.notice(19,19,"往南到神奥的神和镇。")
    p.oval("moss",(9,1,24,14),(22,4,38,24))
    p.oval("meadow",(-1,7,18,17),(12,9,28,22))
    p.oval("water",(24,3,33,9))
    p.box("bank",(18,0,32,2),(31,3,34,4))
    p.lane(3,(0,11),(7,11),(10,9),(14,9),(17,11),(17,22))
    p.lane(3,(17,21),(17,9),k="pavers")
    p.lane(2,(6,11),(7,15),(11,16),(14,15),(17,15))
    p.lane(2,(17,11),(26,11),(27,13),(25,16),(20,15),(18,15))
    p.plaza("pavers",(12,6,23,12))
    p.rail("fence",(2,13),(5,13))
    p.rail("fence",(21,14),(23,14))
    p.rail("fence",(19,21),(23,21))
    p.rail("fence",(10,19),(14,19))
    p.field("green",(9,12,14,16),(22,8,27,10),(24,17,30,20))
    p.bed("iris",(5,8,9,9),(17,4,22,6),(13,16,15,17),(21,17,24,18))
    p.bed("rose",(14,4,17,5),(20,11,22,12),(26,12,29,13))
    p.prop("reed",(25,7),(31,8))
    p.prop("lilies",(29,6))
    p.prop("column",(13,8),(21,8),(12,11),(22,11))
    p.prop("cairn",(14,11),(24,8),(7,9),(27,15))
    p.prop("boulder",(13,5),(17,4),(21,5),(24,4),(8,18))
    p.prop("rock",(22,6),(14,6),(11,18),(26,14))
    p.grove("tree",(0,1,12,6),(0,14,6,22),(6,19,12,22),(30,9,34,22))
    p.grove("tree",(10,0,23,3),(0,5,3,9),(18,19,24,22),(24,0,32,1))
    p.square("pavers",(16,11,18,20))
    p.grove("tree",(31,3,34,7))
    p.bed("mix",(7,16,9,18),(25,14,26,16))
    landmark(p,"vermilion_gate",vermilion_gate(),17,17,0,0)
    p.bearings[OUT+"vermilion_gate.png",17,17]=(15,19)
    p.hard.update({(15,17),(19,17)})
    p.cover-=cells(16,15,18,17)
    p.points((17,17),(17,16),(20,9))
    focus(p,1.72,[17,18,6,6,42])



@passage("unova_pass_alola_hauoli","sea","quay","piling")
def ferry(p):
    from .ravines import flock
    guide(p,"挂着红旗的帆船刚从阿罗拉回来。步行的话，沿木桥一直向南走，尽头就是好奥乐市。",17,11,"left")
    p.notice(4,11,"向西回合众立涌市。")
    p.objects[-1]["bw_text"]="向西回合众飞云市。"
    p.notice(17,23,"桥的南端通向美乐美乐岛的好奥乐市。")
    p.oval("deep",(4,-9,32,14),(-8,15,13,34),(21,17,44,39))
    p.box("quay",(0,8,7,16))
    p.oval("quay",(-5,3,8,15))
    p.oval("sand",(11,20,24,30))
    p.oval("meadow",(17,23,21,28))
    p.lane(3,(0,13),(6,13))
    p.lane(3,(6,13),(17,13),(18,12),(20,12),k="teak")
    p.lane(3,(15,13),(15,21),k="teak")
    p.lane(3,(15,22),(15,26),k="shell")
    p.square("teak",(12,10,18,14),(8,8,16,10),(19,11,21,12))
    p.lane(2,(5,13),(5,9),(7,9))
    p.lane(2,(15,23),(18,22),(20,23),k="shell")
    p.box("teak",(8,8,17,10),(12,11,19,14),(20,10,22,13))
    p.spans.extend([(7,13,12,False,"teak"),(15,14,21,True,"teak")])
    for y in (11,15):p.rail("piling",(7,y),(12,y))
    for x in (13,17):p.rail("piling",(x,15),(x,20))
    p.rail("piling",(8,8),(16,8))
    p.box("teak",(17,10,21,11),(18,13,19,14))
    p.rail("piling",(22,10),(22,13),(19,13))
    moving(p,"derrick",list(map(derrick,range(12))),4,6,3,2,[27,84])
    p.box("quay",(2,4,6,7))
    p.rail("iron",(1,7),(2,7))
    p.rail("iron",(1,16),(7,16))
    p.rail("white",(17,25),(20,25))
    p.prop("crate",(3,8),(4,8),(3,9),(14,9),(19,11))
    p.prop("streetlamp",(2,11),(6,15),(12,9),(18,13))
    p.prop("bench",(5,10),(19,23))
    p.prop("palm",(20,22),(12,24),(22,25))
    p.bed("rose",(17,24,20,25))
    p.prop("alola/facilities/passenger_ferry",(23,8),size=(5,2))
    p.prop("sail",(9,22))
    p.prop("boat",(24,17))
    p.prop("buoy",(12,6),(16,5),(26,10),(20,17),(8,18),(6,22))
    coast(p)
    flock(p,21,6,5)
    flock(p,5,22,10)
    p.points((15,10),(21,12),(15,23))
    focus(p,1.77)



def derrick(t):
    im=Image.new("RGBA",(117,84))
    d=ImageDraw.Draw(im)
    ink="#383c56";amber="#e58b37";light="#ffd477"
    d.rectangle((8,72,49,81),"#58617b",ink)
    for a in (11,42):
        d.rectangle((a-4,78,a+4,83),"#8086a1",ink)
        d.ellipse((a-2,79,a+2,83),ink)
    d.polygon([(12,73),(22,32),(31,32),(43,73)],amber,ink)
    d.polygon([(19,72),(27,49),(35,72)],"#64576a",ink)
    d.line((14,71,23,34),light,2)
    d.rectangle((9,34,40,48),amber,ink)
    d.rectangle((12,22,36,42),light,ink)
    for x in (14,25):boroughs.glass(d,x,24,10,12)
    d.rectangle((9,19,38,22),amber,ink)
    for x in (22,28):
        d.line((x,19,x+2,6,107,11),ink,2)
    for i in range(6):
        x=34+i*12
        y=31-3*i
        d.polygon([(x,y),(x+12,y-3),(x+12,y+6),(x,y+9)],amber,ink)
        d.polygon([(x+2,y+2),(x+10,y),(x+10,y+5)],"#695259")
        d.line((x+1,y+1,x+11,y-1),light)
    d.ellipse((101,10,111,20),amber,ink)
    d.ellipse((104,13,108,17),ink)
    bottom=49+round(5*sin(pi*t/6))
    for x in (104,108):d.line((x,20,x,bottom),ink)
    d.rectangle((102,bottom-1,110,bottom+4),light,ink)
    d.arc((102,bottom+3,111,bottom+12),265,174,ink,3)
    d.line((108,bottom+5,110,bottom+7),"#92bad0")
    return im



def survey_school(phase):
    from .oceanarium import shoal
    im=Image.new("RGBA",(104,52))
    d=ImageDraw.Draw(im)
    for j,(u,v,n) in enumerate(((5,12,2),(31,1,0),(32,26,0),(64,11,1))):
        a=(phase+j)*pi/6
        x=u+round(4*sin(a))
        y=v+round(2*cos(a))
        im.alpha_composite(shoal(n,int(sin(a)>0)),(x,y))
        for i in (1,2):
            r=i-1
            x0=x+25-i*3
            y0=y+6-round((i*5+phase)%10)
            d.ellipse((x0-r,y0-r,x0+r,y0+r),outline="#c1f5e5")
    return im


def sea_tube(p):
    from .oceanarium import seabed,coral
    def fill(pic):
        w,h=pic.size
        ocean=seabed(p).convert("RGB")
        d=ImageDraw.Draw(ocean,"RGBA")
        d.rectangle((0,0,432,80),(23,54,89,114))
        for i in range(24):
            u=speckle(i,92,6)%w
            v=(i%2)*(h-79)+70+speckle(i,24,7)%8
            coral(d,u,v,(10 if v<90 else 21)+speckle(i,7)%11,i%4)
            d.ellipse((u-12,v-2,u+12,v+5),"#21536d","#1e3454")
        for l in range(39,w,95):
            d.polygon([(l,0),(l+26,0),(l-4,70),(l-47,70)],(161,246,246,23))
            d.line((l+32,0,l+2,70),fill=(208,255,250,40),width=4)
        region=np.repeat(np.repeat((p.land=="wall")&(p.road==""),16,axis=0),16,axis=1)
        pic.paste(ocean,(0,0),Image.fromarray(region.astype("uint8")*255))
        d=ImageDraw.Draw(pic,"RGBA")
        dark="#233453";rim="#477293";hi="#acd9d9";light="#eaffd9";blue="#467fa1";yellow="#ffcc71"
        def strip(x,y,x1,y1):
            d.rectangle((x,y,x1,y1),rim,dark,2)
            if x1-x>y1-y:
                d.line((x+2,y+2,x1-2,y+2),hi)
                d.line((x+2,y1-2,x1-2,y1-2),blue)
                for a in range(x+4,x1-5,15):
                    v=(y+y1)//2
                    d.line((a,v,a+6,v),light,2)
            else:
                d.line((x+2,y+2,x+2,y1-2),hi)
                d.line((x1-3,y+2,x1-3,y1-2),blue)
                for b in range(y+5,y1-4,14):
                    u=(x+x1)//2
                    d.line((u,b,u,b+5),light,2)
        # Window ribs and bottom lighting are on the wall, outside the walkable band.
        strip(0,0,432,8)
        strip(0,80,432,95)
        for x in range(0,385,128):
            strip(x,2,x+11,90)
            for y in (10,75):
                d.rounded_rectangle((x-3,y-4,x+14,y+4),2,rim,dark)
                d.line((x+2,y,x+10,y),yellow,2)
        strip(423,2,432,190)
        strip(0,176,192,191)
        strip(304,176,425,191)
        strip(182,176,191,h)
        strip(304,176,313,h)
        # The emergency stripe follows the same L as the route to the academy.
        for x in range(5,202,21):
            d.line((x,130,x+4,135,x,140),blue,3)
            d.line((x,130,x+4,135,x,140),light)
        for y in range(187,268,23):
            d.line((241,y,247,y+5,253,y),blue,3)
            d.line((241,y,247,y+5,253,y),light)
        for x in (64,193,320):
            for i in range(3):
                a=x-10+i*8
                d.rectangle((a,83,a+6,93),dark)
                d.rectangle((a+1,85,a+5,89),yellow if i==0 else hi)
        for x,y in ((3,6),(18,13)):
            u,v=x*16+8,y*16+14
            d.rectangle((u-7,v-16,u+7,v),rim,dark)
            d.rectangle((u-6,v-15,u+6,v-5),dark,hi)
            d.line((u-3,v-12,u+3,v-12),hi)
            d.line((u-3,v-10,u,v-10),yellow)
            d.line((u-4,v-3,u+4,v-3),light)
    p.feature(fill)


@passage("unova_pass_blueberry_academy","wall","quay","iron")
def gallery(p):
    from .oceanarium import ray
    p.sheltered=True
    p.square("quay",(0,6,25,10),(12,10,18,16))
    p.square("frost",(0,7,17,9),(14,8,16,16),(18,7,23,9))
    p.verge("wall",(0,6,0,6),(0,10,0,10),(12,16,13,16),(17,16,18,16))
    guide(p,"慢一点，前面有一群小鱼。看完沿地灯往南走，就能到蓝莓学园。",17,6,"down")
    inscription(p,3,6,"西口通向合众的涟漪镇。")
    inscription(p,18,13,"南口通向蓝莓学园。")
    for x,y in ((3,6),(18,13)):p.hard.add((x,y))
    p.box("quay",(12,5,12,5))
    p.hard.add((12,5))
    inscription(p,12,5,"玻璃上印着一行小字。鳐鱼绕过礁石，宽阔的胸鳍像翅膀一样起伏。")
    p.prop("bench",(8,10),(22,10),(18,12))
    sea_tube(p)
    for x,phase in ((4,0),(20,5)):
        loop(p,"glass_fish",list(map(survey_school,range(12))),x,4,[56,59],phase)
    seq=[]
    for t in range(12):
        im=Image.new("RGBA",(97,69))
        a=pi*t/6
        im.alpha_composite(ray(round(1+sin(a))),(10+round(5*sin(a)),round(2+2*cos(a))))
        seq.append(im)
    loop(p,"glass_ray",seq,12,4)
    p.points((12,6),(15,13),(22,8))
    focus(p,1.81,[12,7,22,4,26])



def vapor(t):
    im=Image.new("RGBA",(108,83))
    d=ImageDraw.Draw(im)
    for i in range(19):
        a=pi*((i*5+t)%12)/6
        u=49+round(26*sin(a))+speckle(i,7,9)%16
        v=78-round(((t+i*5)%12)*5.2)
        w=14+round(sin(i+t*pi/6)*8)
        c=(238,178,224,22+round(52*(1-cos(a))))
        d.ellipse((u-w,v-w//2,u+w,v+w//2),c)
        d.arc((u-w,v-w//2,u+w,v+w//2),185,282,(255,220,237,c[3]+29))
        if i%4==0:
            star(d,u-9,v-6,1,"#fbcbff","#fff8b6")
    return im


@passage("unova_pass_dream_village","fern","trail")
def dream_road(p):
    guide(p,"从遗址飘来的粉色烟雾越过水面，到了桥那头就散了。看，东边已经能看见花圃了。",15,13,"left")
    p.notice(3,9,"往西回合众的梦的遗址。")
    p.notice(31,9,"往东穿过花圃，抵达梦境小屋。")
    p.oval("meadow",(1,5,19,19),(23,3,35,18))
    p.oval("garden",(26,4,34,10),(24,11,36,18))
    p.river("water",5,(19,0),(16,5),(21,10),(21,15),(18,22))
    p.oval("water",(18,11,25,18))
    p.lane(3,(0,11),(7,11),(10,14),(14,14),(17,10),(24,10),(28,12),(34,11))
    p.lane(2,(5,11),(5,8),(10,6),(13,7),(13,13))
    p.verge("meadow",(8,8,12,11),(7,10,8,10),(10,15,11,15),(13,9,13,10))
    p.bed("iris",(7,10,8,10),(10,15,11,15),(13,9,13,10))
    p.lane(2,(9,14),(8,17),(12,19),(15,18),(15,15))
    p.lane(2,(26,11),(26,7),(30,7),(31,11))
    p.verge("garden",(28,8,30,10))
    p.verge("fern",(11,16,13,17),(8,12,9,13),(13,15,14,15),(10,16,10,16))
    p.bed("mix",(8,12,9,13),(13,15,14,15))
    p.spans.append((16,10,24,False,"plank"))
    for y in (8,12):p.rail("piling",(17,y),(23,y))
    p.field("shade",(8,8,12,12),(2,13,7,17),(26,14,32,17))
    p.rail("white",(28,13),(32,13))
    p.rail("fence",(2,8),(5,8))
    p.bed("iris",(28,8,30,10),(25,17,28,18),(4,6,6,7),(12,15,13,16))
    p.bed("rose",(28,6,31,6),(25,8,26,9),(31,8,33,9),(29,18,34,19))
    p.prop("lilies",(20,14),(19,18),(18,5))
    p.prop("reed",(15,4),(24,15),(17,20))
    p.prop("tree",(3,7),(5,17),(9,7),(14,6),(26,16),(28,6),(30,6))
    p.prop("berry",(10,10),(12,17),(31,8),(32,16))
    p.prop("stump",(25,13))
    p.rail("white",(28,8),(30,8))
    p.square("trail",(31,7,32,10))
    p.prop("bench",(10,5))
    p.grove("tree",(0,0,15,4),(21,1,34,5),(1,17,8,22),(10,20,17,22),(24,18,34,22))
    p.grove("tree",(0,3,3,8),(29,20,33,22))
    seq=list(map(vapor,range(12)))
    loop(p,"pastel_cloud",seq,17,7)
    loop(p,"pastel_cloud",seq,21,18,start=6)
    p.points((7,8),(28,7),(14,12))
    focus(p,1.8)



@passage("unova_pass_galar_wedgehurst","bank","trail")
def stone_pass(p):
    from .details import stairs,crossing
    from .ravines import waterfall
    guide(p,"想去木杆镇？过桥向西走，沿着羊圈下山。往东沿石阶下去，雪松那边是雪花市。",20,12,"left")
    p.notice(7,23,"向南到伽勒尔的木杆镇。")
    p.notice(21,23,"向南到合众的雪花市。")
    p.notice(18,11,"西岸通往木杆镇。东岸通往雪花市。")
    # A single saddle above the meltwater. The two southerly exits should
    # not read as parallel doors in the same meadow.
    p.oval("moss",(1,5,12,20))
    p.oval("meadow",(3,17,13,29))
    p.oval("fern",(5,7,11,17))
    p.oval("meadow",(1,6,9,14))
    p.box("meadow",(7,14,11,14))
    p.oval("snowbank",(14,-8,49,34))
    p.oval("drift",(15,5,35,20),(17,14,31,32))
    p.box("snowbank",(18,0,34,2))
    p.oval("snow",(26,5,37,12),(16,21,26,31))
    p.river("icewater",4,(14,0),(14,17),(15,22),(15,26))
    p.oval("water",(10,7,17,12),(11,14,17,19))
    p.box("bank",(2,15,11,16))
    p.box("snowbank",(17,17,24,18),(20,7,29,8))
    waterfall(p,12,3,4,4,"snowbank")
    p.lane(3,(9,26),(9,21),(6,19),(6,12),(9,10),(10,10),(10,13))
    p.lane(3,(10,13),(22,13),(25,15),(26,19),(23,20),(19,20),(19,26),k="snowpath")
    p.lane(2,(20,13),(21,9),(28,9),(31,11),(31,15),(28,18),(26,18),k="snowpath")
    p.verge("drift",(23,11,28,12),(26,12,28,14))
    p.lane(2,(27,20),(27,23),(23,24),(20,23),k="snowpath")
    p.verge("fern",(8,14,10,14),(3,9,5,11))
    p.verge("snow",(22,22,25,23))
    p.square("trail",(8,12,10,13))
    crossing(p,10,13,17)
    stairs(p,5,15,7,16)
    stairs(p,25,17,27,18)
    p.rail("fence",(3,21),(6,21),(6,24),(3,24))
    p.rail("white",(11,22),(12,22),(12,25))
    p.rail("fence",(2,13),(4,13))
    p.rail("frost",(21,21),(24,21))
    p.prop("fir",(24,15),(25,8),(31,17))
    p.rail("frost",(22,14),(22,16))
    p.rail("frost",(29,11),(29,14))
    p.prop("wooloo",(4,23))
    p.prop("hay",(6,25))
    p.prop("campbig",(31,9))
    p.prop("fir",(21,6),(23,6),(25,6),(27,6),(19,17),(18,8),(28,21),(24,25))
    p.prop("cairn",(19,11),(29,16))
    p.prop("tree",(9,20),(11,22),(3,18))
    p.prop("rock",(7,6),(11,8),(17,7),(19,10),(20,16),(24,15),(33,13))
    p.prop("boulder",(11,6),(22,6),(27,8),(28,17),(32,18))
    p.grove("tree",(0,1,10,5),(0,5,2,12),(0,18,3,24))
    p.grove("fir",(18,0,36,5),(33,5,38,16),(28,18,37,25),(22,24,27,26))
    p.field("shade",(2,7,6,12),(7,21,11,23))
    p.rail("fence",(7,7),(9,7))
    p.prop("tree",(8,4),(10,4),(1,15),(2,13))
    p.field("snow",(22,10,28,13),(26,11,28,14),(21,22,26,24))
    p.bed("mix",(5,8,9,9),(9,18,11,19),(4,18,6,21),(11,24,12,25))
    p.prop("reed",(12,16),(15,22))
    p.prop("lilies",(13,10))
    treeline(p,(1,2),(5,2),(7,2),(9,2),(2,5))
    p.points((6,14),(20,13),(26,19),(31,13))
    focus(p,1.64)



def treeline(p,*points):
    from .airstrip import fir
    for x,y in points:
        landmark(p,"hillside_fir",fir(),x,y,2,1,[24,48])


@passage("kalos_pass_paldea_n3","bank","trail")
def mountain_gap(p):
    from .details import stairs,crossing
    from .ravines import waterfall
    guide(p,"听水声就能找到连理镇的方向。过了瀑布前的小桥，沿东岸爬上北坡的石阶就到了。",18,11,"left")
    p.notice(13,3,"北上通往卡洛斯的连理镇。")
    p.notice(3,9,"往西进入帕底亚的北第三区。")
    p.oval("moss",(-6,5,14,16),(10,7,30,20))
    p.oval("meadow",(0,7,10,15),(11,7,23,14),(11,-8,24,5))
    p.box("meadow",(0,8,3,13),(13,0,17,3))
    p.oval("fern",(14,12,28,19))
    p.box("bank",(11,5,26,6))
    p.river("water",4,(9,0),(9,14),(6,22))
    p.oval("water",(7,7,12,14),(4,15,10,20))
    p.box("bank",(10,15,18,16))
    waterfall(p,7,3,4,4,"bank")
    p.lane(3,(15,0),(15,3),(20,3),(20,9),(17,12),(13,12),(6,12),(3,11),(0,11))
    p.lane(2,(14,12),(14,16),(16,18),(23,18),(26,15),(26,10),(21,9))
    p.lane(2,(21,11),(21,14),(19,17))
    p.verge("fern",(22,11,24,15),(16,14,19,14))
    p.square("trail",(13,13,15,17))
    stairs(p,19,5,21,6)
    stairs(p,13,15,15,16)
    crossing(p,6,12,13)
    p.bed("rose",(3,7,6,8),(17,1,19,2),(12,7,14,8),(21,7,22,8),(23,16,25,18))
    p.bed("iris",(1,13,4,14),(13,13,16,14),(18,16,20,18),(21,10,23,10))
    p.field("shade",(22,11,25,15),(16,13,19,15),(3,13,5,15))
    p.rail("fence",(1,8),(3,8))
    p.rail("fence",(22,4),(25,4))
    p.rail("white",(16,7),(18,7))
    p.rail("fence",(17,19),(21,19))
    p.prop("bench",(15,9))
    p.prop("cairn",(4,14),(18,4),(22,7),(26,14))
    p.prop("rock",(6,6),(11,5),(18,5),(23,6),(20,16),(9,17))
    p.prop("boulder",(3,7),(5,5),(25,6),(16,6),(28,10))
    p.prop("lilies",(8,8),(8,18))
    p.prop("reed",(6,17),(11,14))
    p.prop("tree",(3,5),(13,6),(17,3),(25,4),(28,10),(15,19),(22,16),(27,17))
    p.grove("tree",(0,12,3,21),(21,0,30,3),(26,8,30,16),(23,19,29,22))
    treeline(p,(1,2),(3,2),(5,2),(4,4),(6,4),(23,2),(26,2),(29,2),(27,4),(29,4),
             (1,18),(3,18),(2,21),(12,21),(14,21),(23,21),(25,21),(27,20),(29,21))
    p.points((16,12),(20,4),(14,14),(15,17))
    focus(p,1.68)
