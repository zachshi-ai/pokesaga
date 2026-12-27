"""The cutbanks between Driftveil, the laboratory and the high tower."""
from PIL import Image,ImageDraw
import numpy as np

from .districts import district,retire,shop,fixture,local,pads,notice,rail
from .plan import cells
from .meadows import verge,sign
from .trailers import streams
from .tiles import surface,sprite,speckle
from .east_unova import neighbors
from .habitation import (each,init,trim_room,casement,clock,footprints,
    furnish,exhibit,carpet,doormat,PALETTES,conversation)

INK="#38344b"
BRASS="#f2c686"
WOOD="#9f6248"
GLASS="#98cfdb"


def boardwalk(p,openings,deck=(4,11,51,45)):
    """A deck and the water below it are different terrain. The flight
    across the western creek has a rock in one version. Read the actual
    lip before exposing either side of any channel.
    """
    z=np.zeros_like(p.dry,dtype=int)
    z[p.wet]=2
    arches=[]
    for l,r,t,b,across in openings:
        if across:
            z[t-1:t,l:r+1]=4
            z[b+1:b+2,l:r+1]=4
            mouths=p.wet[t:b+1,l-1]&p.wet[t:b+1,r+1]
        else:
            z[t:b+1,l-1:l]=4
            z[t:b+1,r+1:r+2]=4
            mouths=p.wet[t-1,l:r+1]&p.wet[b+1,l:r+1]
        if not mouths.any():continue
        assert p.dry[t:b+1,l:r+1].all() and not p.step[t:b+1,l:r+1].any()
        z[t:b+1,l:r+1]=15
        arches.append([l,r,t,b,across])
    p.data["physics"]["elevation"]=z.tolist()
    p.art["overpass"]={"lower":2,"upper":4,"deck":[n*16 for n in deck],
        "underlay":"res://assets/street_layers/"+p.id+"-vault.png",
        "arches":arches,"wet_columns":sorted({x for a,b,*_ in arches for x in range(a,b+1)}),
        "stacked_actors":True,"creek":True}
    streams(p,open_banks=[(a,t,b,v) for a,b,t,v,_ in arches])
    def decks(pic):
        for l,r,t,b,across in openings:
            # Posts rest on the abutments, not the open water. The
            # entrance to each bridge uses its entire walkable width.
            x,y,w,h=l*16,t*16,(r-l+1)*16,(b-t+1)*16
            if across:y-=16;h+=32;w,h=h,w
            else:x-=16;w+=32
            board=Image.new("RGBA",(w,h),WOOD)
            d=ImageDraw.Draw(board)
            for u in range(0,w,8):
                k=speckle(u,l,t)%3
                d.rectangle((u,0,u+7,h-1),fill=("#c48b58","#cd9761","#d3a06a")[k])
                d.line((u,0,u,h),fill="#955746")
                d.line((u+1,0,u+1,h),fill="#ecc291")
                for v in (8,h-10):
                    d.point((u+4,v),fill=WOOD)
                d.line((u+5,11+k,u+5,15+k*3),fill="#b97f52")
            for v in (0,h-6):
                d.rectangle((0,v,w-1,v+5),fill=WOOD,outline=INK)
                d.line((1,v+1,w-2,v+1),fill=BRASS)
                for u in range(3,w,16):
                    u=min(u,w-4)
                    d.rectangle((u-3,v,u+3,v+5),fill="#915644",outline=INK)
                    d.line((u-2,v+1,u+2,v+1),fill=BRASS,width=2)
            if across:board=board.transpose(Image.Transpose.ROTATE_270)
            pic.paste(board,(x,y))
    p.depth.append(decks)


def waterline(p):
    ox,oy,w,h=p.art["overpass"]["deck"]
    art=Image.new("RGBA",(w,h))
    for l,r,t,b,across in p.art["overpass"]["arches"]:
        for x in range(l,r+1):
            for y in range(t,b+1):
                a=x*16-ox
                u=y*16-oy
                k=speckle(x,y,50)
                art.paste(surface("canal",k%8),(a,u))
                d=ImageDraw.Draw(art)
                if k%3:d.line((a+2,u+8,a+5,u+7,a+10,u+7),fill="#92c5ce")
        a=l*16-ox
        u=t*16-oy
        v=(b+1)*16-oy-1
        z=(r+1)*16-ox-1
        if across:
            for i in (u,v):
                d.rectangle((a,i-4,z,i+4),fill=WOOD,outline=INK)
                d.line((a+1,i-2,z-1,i-2),fill=BRASS)
                for j in range(a+6,z,16):d.line((j,i-3,j,i+3),fill=INK,width=2)
        else:
            for i in (a,z):
                d.rectangle((i-4,u,i+4,v),fill=WOOD,outline=INK)
                d.line((i-2,u+1,i-2,v-1),fill=BRASS)
                for j in range(u+6,v,16):d.line((i-3,j,i+3,j),fill=INK,width=2)
        # Timber piles taper into the shadow at both ends. The wisps of
        # reflected light mark the mouth, leaving the swimmer legible.
        def uv(along,through):
            if across:return a+through,u+along
            return a+along,u+through
        span=(v-u) if across else (z-a)
        length=(z-a) if across else (v-u)
        for sign,bank in [(1,0),(-1,span)]:
            for j in (4,length-4):
                x,y=uv(bank+sign*2,j)
                d.ellipse((x-5,y-4,x+5,y+4),fill="#614233",outline=INK)
                d.ellipse((x-4,y-4,x+4,y+2),fill="#c7854e",outline="#73452e")
                d.line((x-1,y-2,x+2,y-2),fill="#f3c284")
            for j in range(9,length-9,9):
                d.line([uv(bank+6*sign,j),uv(bank+7*sign,j+2),
                        uv(bank+8*sign,j+6)],fill="#aae1df")
        for j in (1,length-1):
            d.line([uv(8,j),uv(span-8,j)],fill="#3f6888",width=2)
    return art


@district("bw b2","6")
def watershed(p):
    late=p.region=="b2"
    verge(p)
    # The last step at each end is kept on dry land. The small stream
    # crossing the west meadow flows eastward under a north/south span.
    bridges=[(6,8,13,14,True),(25,26,20,22,False),
        (49,52,27,29,False),(49,52,40,42,False),(49,52,52,54,False)]
    boardwalk(p,bridges)
    puddles(p,[(6,19,9,22),(14,22,17,25),(32,24,33,25)])
    rapids(p,[(46,0,52,5),(24,23,27,31),(48,34,53,37),(48,55,53,63)])
    p.lane(3,(63,53),(46,53),(39,50),(39,45),(40,41),(55,41),(55,28),(44,28),(44,21),(8,21))
    p.lane(2,(7,21),(7,0))
    p.lane(2,(7,22),(12,21),(17,19))
    p.lane(2,(8,11),(20,10))
    p.lane(2,(17,10),(23,10),(23,4),(17,4),(17,0))
    p.lane(2,(23,5),(35,5))
    p.lane(2,(55,53),(58,51),(58,49))
    p.lane(2,(57,45),(56,40))
    p.lane(2,(39,17),(39,21))
    p.lane(2,(33,13),(33,24))
    p.lane(2,(43,25),(40,26))
    p.lane(2,(41,44),(37,44))
    p.lane(2,(55,30),(59,30))
    p.lane(2,(54,9),(60,9))
    p.lane(2,(57,10),(57,11))
    p.lane(2,(54,19),(57,19),(57,14))
    p.lane(2,(46,46),(46,48))
    p.lane(2,(32,10),(43,10))
    # The old doorways were different widths but share an approach.
    # Retain the two eras of the station, with the same measuring dome.
    retire(p,"995d8c71")
    shop(p,"station_modern" if late else "station_timber",39,17,depth=3)
    def forecourt(pic):
        # Remove only the previous entrance and apron, extending the
        # paths to both instrument posts. Do not cover the garden route.
        for x,y in sorted(cells(36,11,42,18)):
            if y<=16 or y==17 and x!=39:kind="lawn"
            else:kind="pavers"
            pic.paste(surface(kind,speckle(x,y,p.salt)%8),(x*16,y*16))
        for x in (37,42):
            u,v=x*16,18*16
            d=ImageDraw.Draw(pic)
            d.ellipse((u,v+8,u+15,v+15),fill="#777a75")
            d.rectangle((u+6,v-5,u+10,v+11),fill=BRASS,outline=INK)
            d.rectangle((u+2,v-9,u+14,v+4),fill="#f5dda5",outline=INK)
            for y in (-5,-2,1):d.line((u+4,v+y,u+12,v+y),fill=WOOD)
            d.rectangle((u,v-11,u+15,v-8),fill="#5077a8" if late else "#c36544",outline=INK)
        im=ImageDraw.Draw(pic)
        im.rectangle((39*16,17*16,40*16-1,17*16+3),fill="#625251")
        im.line((39*16+1,17*16+1,40*16-2,17*16+1),fill="#d4c9a6")
    p.depth.append(forecourt)
    p.square("pavers",(37,17,41,18),(38,19,40,19))
    pads(p,(20,9))
    p.bed("mix",(31,19,32,19),(34,18,35,18),(42,19,43,19),(45,23,47,23),(34,15,35,16))
    p.bed("iris",(13,10,15,10),(17,8,19,8),(40,40,43,40),(56,55,59,55),(56,8,58,8))
    p.bed("rose",(35,23,37,23),(29,16,29,19),(40,19,42,19),(59,42,59,45))
    rail(p,"fence",(44,18,46,18),(60,50,62,50))
    notice(p,32,19,"季节研究所　河东岸的岩洞要绕水路过去。想去电气石洞穴，就往西走，在草甸里找向北的木桥。")
    notice(p,60,52,"六号道路　过三座木桥再向西，能看到研究所。东边是帆巴市。")
    neighbors(p,{(7,12):("看桥人","溪水在这里转了个弯，木桥也换了方向。一过桥就是林间小屋。"),
        (49,41):("护林员","我在桥上数鱼，能从脚底下看到它们的影子。"),
        (23,11):("远足者","我沿着北面那道草坡去了洞穴。你也可以从木桥北边走。"),
        (34,13):("气温观测员","我每天都得来这儿，看看水边的气温跟门口差几度。"),
        (17,10):("看桥人","西边的桥下淤了石头。走桥面就能过去。")})
    if late:p.data.setdefault("unova_staging",{})["u2_surf"]={"story":[39,20]}
    exhibit(p,37,18,"西侧百叶箱　每天同一时刻抄录最高温和最低温。")
    exhibit(p,42,18,"东侧百叶箱　温度计和湿度计都要放在背光处。")
    p.linking([(63,53),(50,53),(39,48),(40,41),(54,41),(55,29),(44,28),
        (44,21),(39,18),(33,21),(33,15),(26,21),(9,21),(8,13),(20,10),(7,0)])
    p.sail((44,21),(48,21),(50,25),(50,31),(48,33),(54,20),(57,14),
           (51,19),(44,21))
    p.sail((55,41),(51,38),(51,45),(46,46),(51,50),(51,55))
    p.sail((7,11),(11,13),(21,13),(25,14),(25,24))
    p.sail((39,10),(39,8),(53,9),(59,9))


@each([332])
def observatory(p):
    # Rotate specimens between the public workroom and the nursery.
    # Keep the actual scientists. The old northern edge had two NPCs
    # entirely inside the wall; they now stand with their instruments.
    late=p.region=="b2"
    p.data["name"]="六号道路·季节研究所"
    theme=PALETTES[2 if late else 4]
    offsets={8:[5,3],9:[2,4],6:[6,3]} if late else {}
    for person in p.data.get("unova_cast",[]):
        if person.get("local_id") in offsets:person["at"]=offsets[person["local_id"]]
    for person in p.npcs:
        if person.get("unova_local_id") in offsets:person["at"]=offsets[person["unova_local_id"]]
    props=[("work",1,2,3),("chart",5,2,3),("tank",9,2,3),
        ("leaf",11,4,3),("books",1,7,2),("tea",4,5,1),("tea",8,5,2),
        ("leaf",11,8,2),("leaf",1,8,4)]
    floor=cells(1,2,11,8)|cells(5,9,7,9)
    blocked=footprints(props)
    init(p,(6,8),(0,0,13,10),floor,wall=blocked)
    for row in p.data["unova_cast"]:
        if tuple(row.get("at",())) in blocked:raise ValueError((p.id,row))
    exhibit(p,1,2,"四本采集簿按春、夏、秋、冬放在一起。叶子都是从河边同一棵树上采下来的。")
    exhibit(p,10,2,"水槽标签　浅滩的水、桥荫下的水。温度计上的刻度只差一点。")
    exhibit(p,6,2,"一月、五月、九月是春天。每过一个月换一个季节。到了冬天，雪会填平雪花市的几处高差。")
    neighbors(p,{(5,3):("研究员","刚来的时候我把冬天的记录跟夏天的弄混了。现在每换季我就在簿子上贴一片叶子。"),
        (7,3):("研究员","每天正午，我都会去桥下记录水温。先看这张表，能少跑好几趟。"),
        (10,6):("饲育员","水槽里两支温度计的位置可不能调换。"),
        (2,4):("助手","今年冬天的记录在左边，春天的在最下面。")})
    p.linking([(5,8),(5,4),(3,4),(1,3),(8,4),(10,3),(10,5),(7,8)])
    def space(pic):
        d=trim_room(pic,1,2,11,8,theme)
        clock(d,71,15)
        carpet(d,(5,5,7,7),theme,2)
        furnish(d,theme,props)
        for i,k in enumerate(["#da7c99","#559a5e","#e69547","#86bed0"]):
            u=5*16+5+10*i
            d.rectangle((u,23,u+7,31),fill=k,outline=INK)
            d.point((u+3,26),fill="#fff2b2")
        from .workbench import seasonal
        seasonal(d)
        doormat(d,5,9,3,theme)
    p.depth.append(space)


def station(late):
    from .bungalows import ROOFS,window,hip,gable,IVORY
    roof=ROOFS["blue" if late else "rye"]
    im=Image.new("RGBA",(112,98))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((1,89,110,97),4,fill=(34,30,45,108))
    d.rectangle((4,51,107,95),fill=IVORY,outline=INK)
    for y in range(54,92,5):
        d.line((5,y,106,y),fill="#e5cea1")
    for a,b in [(4,8),(101,107)]:
        d.rectangle((a,55,b,95),fill="#c59e78",outline=INK)
        d.line((a+1,56,a+1,94),fill="#ecce97")
    for y,c in [(90,"#a27c63"),(92,"#d5b391"),(94,"#916b60")]:
        d.line((5,y,106,y),fill=c,width=2)
    for x in (14,77):window(im,x,68,20,14,flowers=not late)
    hip(im,0,29,111,56,roof,metal=late)
    # A measurement dome and its mast distinguish the laboratory from
    # the timber cabin upstream, even if the roof is partly off-screen.
    d.rectangle((11,28,44,41),fill=roof[1],outline=INK)
    d.pieslice((9,10,46,45),180,360,fill="#76a8bb",outline=INK,width=2)
    for a in (11,16,23):
        d.arc((a,11,55-a,45),181,357,fill="#466785",width=2)
        d.arc((a+1,12,54-a,44),189,349,fill=IVORY)
    d.line((10,28,45,28),fill=INK,width=2)
    d.line((11,30,44,30),fill="#a3d6ca",width=2)
    for x in range(14,41,5):
        d.line((x,34,x,38),fill=roof[3],width=2)
    d.rectangle((79,23,88,33),fill="#d5b891",outline=INK)
    d.line((83,4,83,27),fill=INK,width=3)
    d.line((83,6,83,25),fill=IVORY)
    d.line((69,11,96,11),fill=INK,width=2)
    for x in (69,95):
        d.pieslice((x-4,7,x+4,16),0,180,fill="#eb9d54",outline=INK)
    d.polygon([(83,1),(85,3),(85,6),(81,6),(81,4)],fill=BRASS,outline=INK)
    d.rectangle((39,61,72,96),fill=IVORY,outline=INK)
    d.rectangle((45,71,66,96),fill="#7e5c54",outline=INK)
    d.rectangle((48,73,63,96),fill="#403949",outline=INK)
    for x in (48,56):
        d.rectangle((x,74,x+7,87),fill="#40758e",outline="#203854")
        d.rectangle((x+1,75,x+6,80),fill=GLASS)
        d.line((x+1,79,x+4,76),fill="#dbeddf")
        d.line((x,90,x+6,90),fill="#b48c66")
    for x in (40,67):d.rectangle((x,67,x+4,95),fill="#dcbb8e",outline="#885850")
    gable(im,56,62,22,roof,height=17)
    for i,c in enumerate(("#d95a78","#63a264","#d48043","#6594c1")):
        d.rectangle((44+6*i,62,49+6*i,68),fill=c,outline=INK)
        d.point((46+6*i,64),fill=IVORY)
    return im


def create():
    from .bungalows import FOLDER
    for late in (False,True):
        station(late).save(FOLDER/("town_station_modern.png" if late else "town_station_timber.png"))


def rapids(p,boxes):
    from .boulevard import color_codes
    def layer(pic):
        uri,l,t=p.art["scene"]
        for x,y,x1,y1 in boxes:
            src=sprite(uri).crop((x*16-l,y*16-t,x1*16+16-l,y1*16+16-t))
            mask=color_codes(src)
            moved=np.zeros_like(np.asarray(src))
            solid=np.repeat(np.repeat(p.fixed[y:y1+1,x:x1+1],16,axis=0),16,axis=1)
            for k,tint in [(0x43a982,(85,142,188)),(0x397e54,(71,126,180)),
                    (0x73cda4,(116,197,215)),(0x18a46a,(57,107,157)),(0x395200,(48,91,140))]:
                moved[solid&(mask==k)]=(*tint,255)
            pic.alpha_composite(Image.fromarray(moved),(x*16,y*16))
    p.depth.append(layer)


def puddles(p,areas):
    """Wet pasture. Lighter, shallower and smaller than navigable water.
    Remove the old white reflection rectangles on the dry trail."""
    def pools(pic):
        for l,t,r,b in areas:
            for x,y in cells(l,t,r,b):
                if not p.dry[y,x] or p.step[y,x]:raise ValueError((p.id,x,y))
                pic.paste(surface("lawn",speckle(x,y,p.salt)%8),(x*16,y*16))
            d=ImageDraw.Draw(pic)
            a,v,z,u=16*l+5,16*t+6,16*r+11,16*b+10
            w,h=z-a,u-v
            for parts,color in enumerate(["#64ac7f","#bad79a","#73c4ad"]):
                j=parts
                for (i,k,e,f) in (((2,2,7,8),(0,1,6,5),(4,0,8,6)) if (l+t)%3 else
                                    ((1,3,8,8),(3,0,7,7),(0,3,5,7))):
                    d.ellipse((a+i*w//8+j,v+k*h//8+j,a+e*w//8-j,v+f*h//8-j),fill=color)
            for i in range(max(1,h//8)):
                x=a+w//4+speckle(i,l,t)%(w//3)
                y=v+6+i*6
                d.line((x,y,x+5+i%4,y),fill="#d7f0ce")
            for x,y in [(a+4,v+h//2),(a+w*3//4,u-2),(z-4,v+h//2)]:
                for dx in (-4,0,3):
                    d.line((x,y,x+dx,y-7+abs(dx)),fill="#5b8d51",width=2)
                    d.line((x,y-2,x+dx,y-9+abs(dx)),fill="#92c452")
    p.depth.append(pools)


# Closed squares along the painted rails are the footprint of support
# piers, not an obstruction at foot level. Retain the nearby solid trees.
def meadow_boards(p):
    from .districts import reopen
    from .boulevard import color_codes
    reopen(p,(18,49,19,49),(45,21,45,21))
    # Survey each run between turns so a one-tile northbound route is
    # also reliable on the return trip. Four spurs connect to land.
    runs=[[(19,53),(19,49),(11,49),(11,34),(9,34),(9,37)],
          [(11,34),(17,34),(17,35),(18,35)],
          [(20,27),(20,20),(29,20),(29,21),(30,21)],
          [(45,22),(45,21),(47,21),(47,19),(54,19),(54,23),(47,23),(47,21)],
          [(54,21),(56,21),(56,22),(57,22)],
          [(41,14),(41,7),(52,7),(52,2),(50,2),(50,0),(49,0),(49,1),(48,1)],
          [(41,10),(47,10),(47,7)],[(52,2),(53,2)]]
    boards=set()
    for run in runs:
        for (x,y),(u,v) in zip(run,run[1:]):
            assert x==u or y==v
            boards.update(cells(min(x,u),min(y,v),max(x,u),max(y,v)))
    uri,left,top=p.art["scene"]
    assert not left and not top
    # The rail highlight is unique to these original paths. This catches
    # an alignment mistake before it can turn into a wall or a grass patch.
    measured=(color_codes(sprite(uri))==0xf0b46f).reshape(p.h,16,p.w,16).sum((1,3))>3
    from .native import coords
    assert boards==coords(measured),(p.id,boards^coords(measured))
    assert not p.hard&boards
    ph=p.data["physics"]
    for x,y in sorted(boards):
        p.road[y,x]="teak"
        p.step[y,x]=p.encounters[y,x]=False
        ph["grass"][y][x]=0
        ph["dark_grass"][y][x]=0
        row=ph["phenomena"][y]
        ph["phenomena"][y]=row[:x]+"0"+row[x+1:]
    p.existing(*[(x,y,x,y)for x,y in sorted(boards)])
    def decking(pic):
        pen=ImageDraw.Draw(pic)
        for x,y in sorted(boards):
            a,b=16*x,16*y
            up=(x,y-1) in boards
            left=(x-1,y) in boards
            down=(x,y+1) in boards
            right=(x+1,y) in boards
            vertical=(up or down) and not left and not right
            # A low stepping board without a fence. A player can step off
            # onto the grass at any point. There are no lateral hard stops.
            u=a if left else a+1
            r=a+15 if right else a+14
            v=b if up else b+1
            z=b+15 if down else b+14
            pen.rectangle((u,v,r,z),fill="#91634b")
            for j in (1,6,11):
                if vertical:
                    pen.rectangle((u,b+j,r,b+j+3),fill="#cc9766")
                    pen.line((u,b+j,r,b+j),fill="#ebbe78")
                    pen.point((u+2,b+j+2),fill=INK)
                    pen.point((r-2,b+j+2),fill=INK)
                else:
                    pen.rectangle((a+j,v,a+j+3,z),fill="#d6a86d")
                    pen.line((a+j,v,a+j,z),fill="#edca90")
                    pen.point((a+j+2,v+2),fill=INK)
                    pen.point((a+j+2,z-2),fill=INK)
            if not left:pen.line((u,v,u,z),fill="#755342")
            if not up:pen.line((u,v,r,v),fill="#89634c")
            if not right:pen.line((r,v,r,z),fill="#673f3f")
            if not down:
                pen.line((u,z,r,z),fill="#553e3d")
                pen.line((u,z+1,r,z+1),fill=(32,26,47,125))
    p.depth.append(decking)


@district("bw b2","7")
def moor(p):
    verge(p)
    retire(p,"6f6500b3")
    shop(p,"forest",6,36)
    shop(p,"harvest",34,18)
    pads(p,(11,8))
    # A low pass, a lookout above the city and the slope to the tower.
    # The shortest branch crosses wild grass. The boards avoid it.
    p.lane(2,(21,63),(21,58),(18,57),(9,56),(9,54),(5,53),(5,44),(9,44),(9,37),(6,37))
    p.lane(2,(21,57),(19,56),(19,52))
    p.lane(2,(6,37),(10,37),(18,37),(19,34),(17,30),(17,28),(20,27))
    p.lane(2,(17,31),(16,29),(16,16),(11,16),(11,9))
    p.lane(2,(16,15),(26,15))
    p.lane(2,(16,22),(10,22))
    p.lane(2,(30,21),(34,21),(34,18))
    p.lane(2,(34,20),(41,20),(41,13),(50,13),(50,0),(48,0))
    p.lane(2,(42,19),(44,21),(46,21))
    p.lane(2,(57,22),(59,22),(59,20))
    p.square("quay",(9,9,13,10),(11,8,11,8))
    p.lane(2,(15,28),(17,28))
    p.existing((7,42,7,45),(16,56,16,58),(38,18,39,21),(47,16,49,17),(51,10,52,13))
    meadow_boards(p)
    ridges(p,(26,0,39,11),[(2,1),(4,1),(6,1),(3,3),(9,1),(12,2),(11,4),(7,5),(8,7),(2,8)])
    p.bed("mix",(12,13,13,13),(17,31,19,31),(21,33,22,35),(42,22,44,22))
    rail(p,"fence",(8,14,10,14),(21,30,22,30),(42,15,44,15),(36,22,37,22))
    puddles(p,[(23,35,25,37)])
    p.bed("iris",(8,9,8,12),(13,11,14,12),(13,13,15,14),(20,28,21,30),
            (40,18,43,18),(55,12,56,13),(32,19,33,19))
    p.bed("rose",(15,31,16,32),(40,22,42,23),(6,38,7,39),(25,15,27,15),
            (35,19,37,20),(20,61,23,61),(13,58,14,58))
    p.bed("mix",(8,53,9,53),(17,55,18,56),(20,35,21,36),(59,21,60,22))
    neighbors(p,{(10,57):("牧草管理员","沿着西边的坡走，会经过交换小屋。想试试木板的话，就从东边的草丛上去。"),
        (18,53):("工匠","贴着木板走，不会惊动草丛里的宝可梦。前面的弯，走慢些。"),
        (10,53):("巡山人","翻过两道台阶就能看见交换小屋。窄木板也通到那儿。")})
    from .peal import approach
    approach(p)
    notice(p,9,11,"天堂之塔　请轻声行走。顺小径南下，可到吹寄市。")
    notice(p,21,28,"北面的路通向天堂之塔。向东走过长草间的木板，可以在山脚的小屋歇一歇。")
    notice(p,23,60,"七号道路　木板上的脚步声很轻。留在木板上，深草里的伙伴就不会被惊动。")
    if p.region=="bw":
        # The route message tells the player to meet the two visitors
        # on the stair landing. This is the last solid bank before the
        # narrow boards; keep the actual treads and the exit clear.
        p.data.setdefault("unova_staging",{})["u1_surf"]={"story":[49,13],"guest1":[50,12]}
    else:
        from .districts import guests
        guests(p,"u2_frigate_port","u2_champion",[(49,13,22,"down","山道巡查员",
             "罗斯山的路正在清理。先回吹寄市去搭飞机吧。联盟之旅结束后，山道就通了。")])
        for w in p.warps:
            if w["to"]["map"]=="unova_twist":
                w["to"].update(unova_requires=["u2_champion"],unova_denied="罗斯山正在清理落石。先从吹寄市搭飞机去山路镇，联盟之旅结束后再来吧。")
    p.linking([(21,63),(19,56),(19,50),(11,49),(11,36),(6,37),
               (9,43),(5,48),(9,56),(21,58),(17,35),(17,30),
               (11,9),(16,21),(20,26),(20,20),(34,19),(41,20),
               (47,21),(59,20),(41,13),(41,7),(52,6),(48,0)])


def ridges(p,box,trees):
    """A smaller shelf on an otherwise smooth rocky summit. Use the
    established tree sprites to keep perspective and foliage in scale."""
    from .relief import ledge
    left,top,right,bottom=box
    if not p.fixed[top:bottom+1,left:right+1].all():raise ValueError((p.id,box))
    def hillside(pic):
        d=ImageDraw.Draw(pic)
        canopy=sprite('tree')
        palette="chalk" if p.region=="b2" else "bluff"
        for i,j,k in [(1,4,3),(3,5,7),(5,4,13),(6,4,15),(8,3,4),(10,7,11),
                      (1,10,7),(3,10,9),(6,9,5),(11,8,17)]:
            ledge(d,(left+i)*16,(top+j)*16,palette,k)
        for i,j in sorted(trees,key=lambda v:v[1]):
            x,y=16*(left+i),16*(top+j)
            d.ellipse((x+1,y-7,x+26,y+3),fill="#66523e")
            d.ellipse((x+2,y-9,x+26,y+1),fill="#839444")
            pic.alpha_composite(canopy,(x-1,y-46))
    p.depth.append(hillside)
