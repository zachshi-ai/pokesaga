"""Wayside kitchens, small rest stops and the two river crossings."""
from PIL import Image,ImageDraw
import numpy as np

from .tiles import surface,sprite,speckle,joined,meadow_sprig
from .bungalows import FOLDER
from .plan import cells
from .districts import district,retire,local,notice,fixture,shop,pads
from .habitation import each,init,carpet,trim_room,furnish,exhibit,doormat,PALETTES
from .meadows import verge,sign
from .riverways import checkpoint
from .east_unova import neighbors
from .quays import medallion
from .promenades import waterfall
from .native import coords
from .boulevard import disc

INK="#3c354b"
CREAM="#fff1ca"
GLASS="#8acecd"
DARK="#3e5b72"
WOOD="#995948"


def camper(cafe):
    dark,body,lit=("#904649","#df674a","#faac66") if cafe else ("#365268","#498792","#89c6b2")
    im=Image.new("RGBA",(96,61))
    d=ImageDraw.Draw(im)
    d.ellipse((1,47,95,60),fill=(34,51,74,92))
    for x in (15,79):
        for r,c in [(7,INK),(5,"#66637a"),(3,INK),(2,CREAM)]:
            d.ellipse((x-r,52-r,x+r,52+r),fill=c)
    d.polygon([(1,34),(9,20),(29,20),(29,51),(1,51)],fill="#d0a775",outline=INK)
    d.rectangle((9,23,25,43),fill=CREAM,outline=INK)
    d.polygon([(4,34),(10,23),(18,23),(18,34)],fill=DARK,outline=INK)
    d.line((6,33,11,25,14,25),fill=GLASS,width=2)
    d.rectangle((20,24,25,33),fill=DARK,outline=INK)
    d.rectangle((1,42,5,47),fill="#ffdc7b",outline=INK)
    d.rectangle((14,37,24,38),fill="#b27a5f")
    d.rounded_rectangle((24,5,94,52),5,fill=CREAM,outline=INK,width=2)
    d.rounded_rectangle((23,3,95,26),6,fill=body,outline=INK,width=2)
    for y in range(7,24,4):
        d.line((27,y,91,y),fill=lit)
        d.line((27,y+2,91,y+2),fill=dark)
    d.rectangle((72,0,87,12),fill="#9cb0ac",outline=INK)
    for y in (3,6,9):d.line((75,y,84,y),fill=DARK)
    d.rectangle((27,43,91,48),fill=body)
    d.line((27,47,91,47),fill=dark,width=2)
    for x in (28,64,77):
        d.rectangle((x,27,x+11,40),fill=DARK,outline=INK)
        d.rectangle((x+1,28,x+10,35),fill=GLASS)
        d.line((x+3,34,x+7,30),fill="#e1f5cf",width=2)
    if cafe:
        for x,k in [(67,"#f2a651"),(73,"#df564d"),(79,"#87bd6c"),(85,"#f6c762")]:
            d.ellipse((x-2,35,x+2,39),fill=k,outline=INK)
            d.point((x,34),fill="#3b7950")
        d.rectangle((62,39,91,42),fill="#de9958",outline=INK)
    else:
        d.rectangle((68,27,83,40),fill=CREAM,outline=DARK)
        d.line((71,33,80,33),fill=body,width=3)
        d.line((75,29,75,37),fill=body,width=3)
    d.rectangle((42,24,57,55),fill=WOOD,outline=INK,width=2)
    d.rectangle((45,27,55,40),fill=GLASS,outline=DARK)
    d.line((46,37,52,29),fill="#e2f1e9",width=2)
    d.line((53,44,54,44),fill="#ffee9c",width=2)
    d.rectangle((39,53,59,59),fill="#918690",outline=INK)
    d.line((41,56,57,56),fill=CREAM)
    d.rectangle((37,18,61,25),fill=body,outline=INK)
    for x in [39,47,55]:d.rectangle((x,19,x+3,24),fill=CREAM)
    return im


def create():
    for key,cafe in [("kitchen",True),("ranger",False)]:
        camper(cafe).save(FOLDER/("town_"+key+".png"))


@each([330,367])
def van(p):
    cafe=p.id.endswith("_330")
    p.data["name"]="五号道路·果汁餐车" if cafe else "十一号道路·护林员营车"
    # The two side seats sit opposite the service end. The door is
    # three cells across, but there is only one direction of travel.
    floor=cells(1,2,8,4)|cells(4,5,6,5)
    wall=cells(1,2,3,2)|cells(6,2,8,2)|cells(1,4,2,4)|{(8,4)}
    init(p,(5,4),(0,0,10,6),floor,wall=wall,
         anchors=[(6,3),(4,3),(5,3),(3,3),(2,3),(3,4)])
    p.npcs[:]=[r for r in p.npcs if r.get("local_id")!="unova_ambient_0"]
    p.npcs.append({"at":[7,3],"name":"餐车老板" if cafe else "护林员","street_resident":True,
                   "local_id":"unova_ambient_0","unova_local_id":0,"unova_gfx":65 if cafe else 37,
                   "facing":"left","road_service":"juice" if cafe else "rest",
                   "lines":["吃点水果再出发吧。"] if cafe else ["桥边的营车可以歇脚。"]})
    p.guests.add((7,3))
    p.data["street_actors"]=sorted(p.guests)
    theme=PALETTES[0 if cafe else 2]
    exhibit(p,2,2,"黑板上写着，带一颗橙橙果，换一瓶树果汁。" if cafe else
            "巡护日志上记着，西桥下能冲浪，河谷里的瀑布通向上游。")
    p.linking([(4,4),(2,3),(6,3),(7,4),(6,4)])
    def interior(pic):
        d=trim_room(pic,1,2,8,4,theme,windows=[(4,2)])
        carpet(d,(4,4,6,4),theme,0)
        furnish(d,theme,[("work" if cafe else "chart",1,2,3),
                        ("stove" if cafe else "books",6,2,3),("sofa",1,4,2),("leaf",8,4)])
        from .workbench import juice
        juice(d,cafe)
        doormat(d,4,5,3,theme)
    p.depth.append(interior)


def truck(p,x,y,cafe):
    retire(p,"456ca4f")
    shop(p,"kitchen" if cafe else "ranger",x,y,width=4,depth=1,
         anchor=[49,61],mat="rose" if cafe else "slate")
    def lot(pic):
        # The old cab was partially painted into the grass. The exact
        # vehicle bay has stone chocks and an apron below the door.
        for j in range(y-3,y+1):
            for i in range(x-4,x+3):
                if j==y and i==x:continue
                if not p.fixed[j,i] and j<y:continue
                pic.paste(surface("promenade",speckle(i,j,p.salt)%8),(i*16,j*16))
    p.depth.append(lot)


@district("bw b2","5")
def fair(p):
    # The central area has to hold the two performers, twins and rival
    # on different days. Keep them together on the performance ground.
    from .districts import rail
    verge(p,wood=False)
    retire(p,"c75518af")
    if p.region=="bw":
        p.data["unova_staging"]={"u1_bridge":{"story":[41,20],"guest1":[39,18],"guest2":[42,22],
            "lines":{"guest1":"他们在等着和你们一起对战。","guest2":"桥上还在过船，等一下再过去吧。"}}}
    truck(p,45,18,True)
    checkpoint(p,57,21,"right",1)
    medallion(p,9,15,"left")
    p.lane(3,(10,16),(23,16),(30,17),(39,18),(41,21),(56,21))
    p.lane(3,(24,16),(24,21),(35,21),(37,18))
    p.square("promenade",(41,18,47,21))
    p.lane(2,(49,21),(50,18),(50,14),(49,13),(49,10),(26,10),(25,11))
    p.lane(2,(14,16),(14,12))
    p.lane(2,(24,16),(24,14))
    p.lane(2,(39,16),(39,14))
    p.lane(2,(28,16),(28,20))
    p.lane(2,(35,17),(35,20))
    p.plaza("promenade",(27,15,37,22))
    p.bed("iris",(19,18,20,18),(21,20,22,21),(40,19,40,21),(54,16,55,17))
    p.bed("rose",(26,22,28,22),(36,22,39,22),(44,22,47,22))
    p.linking([(10,15),(24,16),(32,18),(37,18),(45,19),(56,21),(50,17)])
    p.linking([(49,10),(29,10),(25,11)])
    # Reinforce the road edge without crossing the market's free aisle.
    fixture(p,"planter",34,23)
    fixture(p,"tree_compact",21,23)
    fixture(p,"tree_compact",48,23)
    notice(p,54,20,"五号道路　东边是雷文市。西边通帆巴吊桥。红色餐车提供鲜榨果汁。")
    disc(p,32,18,29)
    neighbors(p,{(12,13):("桥梁工人","桥板落稳以后，才能从西边走过去。"),
        (31,19):("街头艺人","等前面空出地方，我们就在这圈石头中间表演。"),
        (52,17):("旅行者","前面的路上有不少训练家。我想先带一瓶树果汁上桥。"),
        (28,22):("街头艺人","从雷文来的客人，总要在这里停一会儿。"),
        (39,14):("学徒","餐车在东侧。我们每天开演之前，都会去那边碰头。")})


@district("bw b2","12")
def orchard(p):
    from .spokes import grove
    from .districts import rail
    from .sinnoh_paths import LAWN
    verge(p,lawn=LAWN,wood=False)
    retire(p,"route_g")
    checkpoint(p,7,14,"left",2)
    # A wide path by the lake and a smaller loop above the meadows.
    # The most direct eastern shortcut is still an encounter patch.
    p.lane(2,(8,14),(21,14),(24,15),(24,21),(26,23),(33,24),(43,26),(57,26),(63,27))
    p.lane(2,(12,15),(12,16))
    p.lane(2,(24,14),(29,14),(33,12),(41,12),(46,14),(50,14),(53,16),(53,23),(55,26))
    p.lane(2,(27,14),(27,8),(30,7),(46,7),(53,8),(54,13),(51,15))
    p.lane(2,(44,7),(44,12))
    p.lane(2,(37,13),(41,18),(44,21),(45,24))
    p.lane(2,(56,8),(53,8))
    p.lane(2,(12,21),(12,19),(23,19),(24,20))
    p.lane(2,(57,7),(56,8))
    p.lane(2,(27,5),(27,9))
    p.lane(2,(49,13),(49,9))
    p.bed("mix",(14,13,16,13),(20,16,21,17),(29,11,30,12),(32,9,37,10),
          (39,14,42,15),(42,16,44,16),(55,22,57,23),(26,19,27,20))
    p.bed("iris",(9,19,10,20),(17,19,19,19),(14,21,15,22),(52,18,54,19),
          (22,9,24,10),(46,11,48,11),(40,9,42,10))
    p.bed("rose",(28,5,31,5),(46,4,47,5),(53,10,54,10))
    grove(p,(24,9),(22,10),(31,11),(38,11),(40,11),(48,10),(49,18),(47,17),(19,17))
    rail(p,"fence",(31,9,33,9),(40,9,42,9),(45,18,47,18))
    fixture(p,"carebench",15,18)
    fixture(p,"tree_compact",16,18)
    local(p,43,9,"采蜜人","花开的这段路最香。想找野生的伙伴，试试花圃外面颜色深的草吧。",22)
    notice(p,21,12,"十二号道路　主路沿水边通到笼目镇。北面是花田和林间小径。")
    p.linking([(8,14),(24,15),(24,21),(31,24),(42,26),(63,27),(53,22),
               (46,14),(41,12),(34,12),(27,8),(27,5),(44,7),(54,8),(57,7)])
    p.linking([(12,15),(13,20),(24,20)])


def streams(p,kind="canal",*,mask=None,open_banks=(),tidal=False,sea=None):
    """The DS encounter flag includes water. Cover all its submerged
    grasses with the stream and draw a shore only on a real dry bank.
    Never paint across a directional water seam, bridge or portage.
    """
    wet=p.wet.copy() if mask is None else p.wet&mask
    if sea is not None:wet|=sea&p.fixed
    for a,b,c,d in open_banks:wet[b:d+1,a:c+1]=True
    def landscape(pic):
        for x,y in sorted(coords(p.wet&wet)):
            k=speckle(x,y,p.salt)
            u,v=16*x,16*y
            pic.paste(surface(kind,k%8),(u,v))
            d=ImageDraw.Draw(pic)
            for i,(dx,dy) in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
                if not (0<=x+dx<p.w and 0<=y+dy<p.h) or wet[y+dy,x+dx]:continue
                if (x,y) in p.ports and p.wet[y,x]:continue
                def at(t,s):
                    return [(u+t,v+s),(u+15-s,v+t),(u+t,v+15-s),(u+s,v+t)][i]
                for k1,col in enumerate(("#53677d","#cca472" if tidal else "#89a579","#dcf6d9","#97dbde")):
                    d.line((*at(0,k1),*at(15,k1)),fill=col)
                if k%3:
                    d.line((*at(2,4),*at(6,4)),fill="#cde9ee")
                    d.line((*at(7,5),*at(9,5)),fill="#cde9ee")
            if k%5==0:
                d.line((u+3,v+10,u+6,v+11,u+10,v+11,u+12,v+10),fill="#a2dcef")
            if (x,y) in p.ports:continue
            # Match the two adjacent outlines with a quarter turn instead
            # of letting the last straight stroke erase the first one.
            # A concave corner only exists when the diagonal is land.
            tones=("#53677d","#cca472" if tidal else "#89a579","#dcf6d9","#97dbde")
            for dx in (-1,1):
                for dy in (-1,1):
                    if not (0<=x+dx<p.w and 0<=y+dy<p.h):continue
                    a,b=wet[y,x+dx],wet[y+dy,x]
                    if a!=b or a and wet[y+dy,x+dx]:continue
                    sx=u+(15 if dx==1 else 0);sy=v+(15 if dy==1 else 0)
                    if a:
                        for i in range(4):
                            for j in range(4):
                                val=int(((i+.5)**2+(j+.5)**2)**.5)
                                if val<4:d.point((sx-i*dx,sy-j*dy),fill=tones[val])
                    else:
                        for i in range(7):
                            for j in range(7):
                                val=round(6-((6-i)**2+(6-j)**2)**.5)
                                if val<4:d.point((sx-i*dx,sy-j*dy),fill=tones[max(val,0)])
    p.depth.append(landscape)


def bridges(p):
    z=np.zeros_like(p.dry,dtype=int)
    z[4:13,24:35]=2
    z[4:13,44:56]=2
    z[18:26,23:32]=2
    z[18:26,43:51]=2
    spans=[(26,30),(44,48)]
    for a,b in spans:
        z[13:18,a-1:b+2]=4
        z[13:18,a:b+1]=15
        p.encounters[13:18,a-1:b+2]=False
        p.step[13:18,a-1:b+2]=False
    ph=p.data["physics"]
    ph["elevation"]=z.tolist()
    ph["grass"]=p.encounters.astype(int).tolist()
    p.art["overpass"]={"lower":2,"upper":4,"deck":[25*16,13*16,25*16,5*16],
        "underlay":"res://assets/street_layers/"+p.id+"-vault.png",
        "arches":spans,"wet_columns":list(range(26,31)),"stacked_actors":True}

    def cap(pic):
        d=ImageDraw.Draw(pic)
        for a,b in spans:
            l,t,r,v=(a-1)*16,13*16,(b+2)*16-1,18*16-1
            for j in range(13,18):
                for i in range(a-1,b+2):pic.paste(surface("teak",speckle(i,j,p.salt)%8),(i*16,j*16))
            for y in (t-4,v-6):
                d.rectangle((l,y,r,y+7),fill="#986340",outline=INK)
                for q in (0,4):
                    d.line((l+1,y+q+1,r-1,y+q+1),fill="#e1b477")
                for i in range(l+3,r,17):
                    d.rectangle((i-3,y-3,i+3,y+9),fill="#97594a",outline=INK)
                    d.rectangle((i-3,y-4,i+3,y),fill="#efc696",outline=INK)
                    d.point((i,y+4),fill=CREAM)
            for x in (l,r-6):
                d.rectangle((x,v+1,x+6,v+10),fill="#716981",outline=INK)
                d.line((x+1,v+2,x+1,v+7),fill="#9a9bb0")
        # The upstream rapids and the two outflows are part of the
        # same river. Recolour their submerged vegetation in situ. Retain
        # all rock, foam and cliff silhouettes in the original scene.
        from .boulevard import color_codes
        uri,left,top=p.art["scene"]
        for l,t,r,b in [(26,0,30,4),(13,24,17,31),(45,24,49,31)]:
            field=sprite(uri).crop((16*l-left,16*t-top,16*r+16-left,16*b+16-top))
            codes=color_codes(field)
            pixels=np.zeros_like(np.asarray(field))
            exposed=np.repeat(np.repeat(p.fixed[t:b+1,l:r+1],16,axis=0),16,axis=1)
            for color,rep in [(0x43a982,(85,142,188)),(0x397e54,(71,126,180)),
                    (0x73cda4,(116,197,215)),(0x18a46a,(57,107,157)),(0x395200,(48,91,140))]:
                pixels[exposed&(codes==color)]=(*rep,255)
            pic.alpha_composite(Image.fromarray(pixels),(l*16,t*16))
        # A shoal just off the landing is a single solid cell, not a
        # sliver of a diagonal bank. Continue the river beyond the last
        # swimmable cell so the two tails flow back into their rapids.
        for x,y in [(31,21),(13,24),(14,24),(46,24),(47,24)]:
            assert p.fixed[y,x] and not p.wet[y,x]
            u,b=x*16,y*16
            pic.paste(surface("canal"),(u,b))
            d.ellipse((u,b+6,u+15,b+14),fill="#90c8d2")
            pic.alpha_composite(sprite("rock"),(u,b-1))
        # The western river drops just north of the bridge. White water
        # occupies only the vertical obstruction with its actual crest.
        for c in range(25,32):
            a,v=c*16,8*16
            for j in range(16):
                t=speckle(c,j,51)
                d.line((a+j,v-7,a+j,v+19),fill=("#56bfc8","#59cfbb","#92e0cc")[t%3])
                d.line((a+j,v-9+t%3,a+j,v-6+t%3),fill="#cfebdd")
                d.line((a+j,v+15+t%4,a+j,v+17+t%5),fill=CREAM)
                if j%5==1:d.line((a+j,v+2,a+j,v+10),fill="#b6f2de")
        d.line((25*16,8*16+21,32*16-1,8*16+21),fill="#85d5d8",width=2)
    p.depth.append(cap)


def vault(p):
    im=Image.new("RGBA",(25*16,5*16),INK)
    for a,b in p.art["overpass"]["arches"]:
        d=ImageDraw.Draw(im)
        wet=a==26
        for x in range(a,b+1):
            for j in range(5):
                i=(x-25)*16
                im.paste(surface("canal" if wet else "trail",speckle(x,j,p.salt)%8),(i,j*16))
                if wet and (x+j)%3==1:d.line((i+3,j*16+5,i+9,j*16+5,i+11,j*16+4),fill=GLASS)
        for x in [(a-25)*16,(b-24)*16-1]:
            d.rectangle((x-4,0,x+4,79),fill=WOOD,outline=INK)
            for y in range(5,80,15):d.line((x-3,y,x+3,y),fill="#daac74",width=2)
    return im


@district("bw b2","11")
def parkway(p):
    verge(p,wood=False)
    retire(p,"c75518af")
    truck(p,39,12,False)
    checkpoint(p,6,14,"left",1)
    checkpoint(p,55,14,"right",2)
    p.lane(3,(7,15),(54,15))
    p.lane(2,(15,15),(15,10),(12,9),(8,8))
    p.lane(2,(23,8),(17,8))
    p.lane(2,(39,12),(39,16))
    p.lane(2,(37,16),(37,19),(31,19))
    p.lane(2,(13,19),(24,19))
    p.lane(2,(32,6),(37,6))
    p.square("trail",(44,6,54,7),(44,8,48,20))
    p.lane(2,(54,5),(50,6))
    p.lane(2,(48,20),(53,20))
    p.square("trail",(45,13,48,17))
    p.square("teak",(25,13,31,17),(43,13,49,17))
    p.bed("iris",(8,17,13,17),(18,13,22,13),(41,13,42,13),(38,10,39,10))
    p.bed("rose",(34,13,36,13),(50,17,52,17))
    streams(p,open_banks=[(26,13,30,17),(31,21,31,21),(13,24,14,24),(46,24,47,24)])
    waterfall(p,25,8,31,8,[])
    bridges(p)
    p.linking([(7,14),(15,15),(28,15),(39,13),(46,14),(54,14)])
    p.linking([(46,19),(46,14),(46,10),(53,6)])
    p.sail((37,19),(37,21),(28,22),(28,18),(28,12),(28,10),(28,22),(19,22),(15,19))
