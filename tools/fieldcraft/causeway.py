"""Four distinct connections between the waterfront, desert and city.

The east/west road is only overhead. Both north/south passages remain
walkable, with stitched curbs, a change of light and no false crossroad.
"""
from PIL import Image,ImageDraw
import numpy as np

from .tiles import ROOT,surface,speckle,sprite
from .urban import block
from .bungalows import FOLDER
from .districts import district,shop,retire,pads,fixture,notice
from .boulevard import texture,color_codes,drain
from .meadows import edge_woods,GRASS,SAND
from .east_unova import neighbors
from .quays import medallion

INK="#313854"
DARK="#555975"
LIT="#dee4cf"
GOLD="#ffdc79"
TEAL="#558690"
DECK=ROOT/"assets/street_layers"


def vehicle(name,colour,width):
    shade,body,lite=colour
    im=Image.new("RGBA",(width,26))
    d=ImageDraw.Draw(im)
    r=width-2
    d.rounded_rectangle((3,8,r,25),4,fill=(28,34,50,104))
    for u in (5,r-12):
        d.rounded_rectangle((u,14,u+8,24),3,fill="#202c41")
        d.rectangle((u+2,21,u+6,23),fill="#778194")
    d.rounded_rectangle((0,3,r,21),4,fill=shade,outline=INK)
    d.rounded_rectangle((0,2,r,18),4,fill=body,outline=INK)
    if name in ("coach","haul"):
        start=3 if name=="coach" else r-14
        if name=="haul":
            d.rectangle((1,1,start-2,20),fill="#737988",outline=INK)
            d.rectangle((1,0,start-2,16),fill="#baced1",outline=INK)
            for x in range(4,start-3,5):
                d.line((x,3,x,14),fill="#9cabb9")
                d.line((x,17,x,19),fill=INK)
            d.line((4,1,start-4,1),fill=LIT)
        else:
            for x in range(3,r-6,6):
                d.rectangle((x,12,x+4,18),fill="#375266",outline=INK)
                d.line((x+1,13,x+3,13),fill="#9ed5e1")
            d.rectangle((9,3,20,8),outline=INK,fill="#959bab")
            d.line((24,4,r-10,4),fill=lite,width=2)
        d.rectangle((start,2,r-4,10),fill=body,outline=shade)
        d.line((start,2,r-5,2),fill=lite)
        d.rectangle((r-6,4,r,15),fill=INK)
        d.rectangle((r-5,5,r-1,13),fill="#5aa5bb")
        d.line((r-2,6,r-4,10),fill="#d4f6f3")
    else:
        d.rounded_rectangle((4,1,r-7,15),3,fill="#31567a",outline=INK)
        d.line((6,2,r-9,2),fill=lite)
        d.rectangle((9,1,r-14,11),fill=body,outline=shade)
        d.line((10,2,r-15,2),fill=lite,width=2)
        d.line((r-12,3,r-9,10),fill="#80bcda",width=2)
        d.line((5,10,7,5),fill="#80bcda")
        d.rectangle((r-6,6,r-1,14),fill=body)
        d.line((r-5,4,r-1,4),fill=lite)
        d.line((5,16,r-9,16),fill=lite)
    for y in (5,13):
        d.rectangle((r-1,y,r,y+2),fill="#fff3aa")
        d.rectangle((1,y,2,y+2),fill="#ff8060")
    im.save(FOLDER/("town_"+name+".png"))


def highway():
    im=Image.new("RGBA",(1024,194))
    d=ImageDraw.Draw(im)
    d.rectangle((0,14,1023,151),fill=INK)
    for y in (13,77):
        d.rectangle((0,y,1023,y+59),fill="#626982")
        for i in range(1024):
            for v in (1,56):
                d.line((i,y+v,i,y+v+2),fill="#464f66")
            for j in range(7,54):
                n=speckle(i,j,11)
                if n%23==0:d.point((i,j+y),fill="#696f86" if n%2 else "#59637a")
        for x in range(0,1024,48):
            d.rectangle((x+4,y+29,x+25,y+30),fill="#dce1cf")
        for v in (5,54):
            d.line((0,v+y,1023,v+y),fill="#d7c396",width=2)
    for v in (0,68,131):
        d.rectangle((0,v+3,1023,v+14),fill=INK)
        d.line((0,v+11,1023,v+11),fill="#93a5ae",width=3)
        d.line((0,v+4,1023,v+4),fill=LIT,width=3)
        for i in range(0,1024,16):
            d.rectangle((i,v+3,i+2,v+11),fill="#91adaf")
            d.line((i,v+3,i,v+9),fill=LIT)
            if i%96==0:d.rectangle((i,v+1,i+6,v+4),fill=GOLD,outline=INK)
    d.rectangle((0,146,1023,158),fill=TEAL,outline=INK)
    d.line((0,148,1023,148),fill="#9dc0c4",width=2)
    for x in range(0,1024,16):
        d.line((x,152,x+8,157,x+16,152),fill="#314f6a",width=2)
        d.line((x,151,x+8,156,x+16,151),fill="#9dc0c4")
    return im


def create():
    highway().save(FOLDER/"town_throughway.png")
    for values in [
        ("coach",("#31687a","#62b397","#bfe1b2"),60),
        ("haul",("#953c47","#de6a4b","#ffb885"),56),
        ("taxi",("#ae7538","#efbe44","#ffef96"),36),
        ("saloon",("#44649a","#68a6db","#b2e0e4"),36)
    ]:vehicle(*values)
    for key,col in [("cobalt","indigo"),("saffron","sand"),("claret","red")]:
        # The entrance is on the side facing the avenue. The trim runs
        # straight down to the threshold, including a projecting canopy.
        im=block(110,125,col,shop=False,hotel=False)
        d=ImageDraw.Draw(im)
        d.rectangle((0,93,22,123),fill="#73555b",outline=INK)
        d.rectangle((1,97,19,122),fill="#21384e",outline=INK)
        d.polygon([(1,100),(15,101),(15,118),(1,121)],fill="#558299",outline="#253b52")
        d.line((3,116,10,102),fill="#afdfdc",width=2)
        d.line((7,116,12,104),fill="#75b1bd",width=2)
        d.rectangle((1,118,20,122),fill="#dfbc78",outline=INK)
        d.rectangle((18,97,22,119),fill="#ffdeb0",outline=INK)
        d.rectangle((0,86,25,99),fill="#bd6551",outline=INK)
        for x in (1,9,17):d.rectangle((x,87,x+3,98),fill="#fff2cb")
        d.line((0,98,23,98),fill="#693e56",width=2)
        d.rectangle((6,75,21,84),fill="#35445f",outline="#efc66e")
        d.line((10,77,15,80,10,82),fill=GOLD,width=2)
        if key=="claret":im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        im.save(FOLDER/("town_"+key+".png"))


def passages(p,late):
    main=(43,49) if late else (40,46)
    spans=[(15,19),main]
    p.art["highway"]={"top":38,"passages":spans}
    for y in range(38,50):
        available={int(i) for i in np.flatnonzero(p.dry[y])}
        if available!={x for a,b in spans for x in range(a,b+1)}:raise ValueError((p.id,"bridge",y))
    def interior(pic):
        # Structural masonry and north/south shade. The traffic and deck
        # form one moving foreground with an openable cutout over EACH span.
        d=ImageDraw.Draw(pic)
        top,bottom=38*16,50*16-1
        d.rectangle((0,top,1023,bottom),fill="#86879b")
        for v in range(top,bottom,9):
            d.line((0,v,1023,v),fill="#696a82")
            d.line((0,v+1,1023,v+1),fill="#a4a7ae")
            offset=(v//9)%2
            for u in range(offset*10,1024,20):d.line((u,v,u,v+9),fill="#626381")
        for lo,hi in spans:
            a,b=lo*16,(hi+1)*16
            for j in range(37,51):
                for i in range(lo,hi+1):
                    k="basalt" if i in (lo,hi) else "quay"
                    pic.paste(surface(k,speckle(i,j,p.salt)%8),(i*16,j*16))
            shade_layer=Image.new("RGBA",(b-a,235))
            lighting=ImageDraw.Draw(shade_layer)
            for dy in range(-5,14):
                shade=max(0,min(127,(10-dy)*26,(dy+3)*32))
                t=top+dy*16
                if shade:lighting.rectangle((0,t-top+16,b-a-1,t-top+31),fill=(33,30,66,shade))
            pic.alpha_composite(shade_layer,(a,top-16))
            d=ImageDraw.Draw(pic)
            for u,flip in [(a-1,-1),(b,1)]:
                v=bottom-35
                left=u-14 if flip<0 else u
                d.rectangle((left,top,left+14,bottom+2),fill=DARK,outline=INK)
                for j in range(top+8,bottom-12,29):
                    d.rectangle((left+1,j,left+13,j+11),fill=TEAL,outline=INK)
                    d.line((left+3,j+5,left+11,j+5),fill=GOLD,width=3)
                    d.line((left+4,j+5,left+10,j+5),fill=LIT)
                d.rectangle((left-1,v,left+15,bottom+1),fill="#ad9e86",outline=INK,width=2)
                for i in (2,9):
                    d.rectangle((left+i,v+2,left+i+3,bottom-3),fill="#e1c8a3")
                d.rectangle((left-2,v,left+16,v+6),fill="#8da4a5",outline=INK)
                d.rectangle((left-2,bottom-3,left+16,bottom+3),fill="#98a0a3",outline=INK)
            for x in [a+8,b-9]:
                for y in (top-11,bottom-20):
                    d.line((x-3,y+2,x,y-2,x+3,y+2),fill="#f9d983",width=2)
            for x in range(a+16,b-16,16):
                d.line((x,top-1,x+13,top-1),fill="#eac777",width=2)
                d.line((x,bottom-4,x+13,bottom-4),fill="#eac777",width=2)
    p.depth.append(interior)


def approach(p,late):
    # The south connection stands under an open passage in the city wall.
    # Keep the exit marker on the side from which the player actually walks.
    def paint(pic):
        d=ImageDraw.Draw(pic)
        u,v=45*16+8,119*16+3
        for j in range(120,128):
            for i in range(43,49):pic.paste(surface("slate",i%8),(i*16,j*16))
        for side in [-1,1]:
            a=u-41 if side<0 else u+13
            d.rectangle((a,v-4,a+26,v+82),fill="#8e8993",outline=INK)
            for y in (v-5,v+21):
                d.rectangle((a,y,a+26,y+23),fill="#c8ad8b",outline=INK)
                for i in range(a+4,a+22,6):d.line((i,y+3,i,y+19),fill=LIT,width=2)
                d.rectangle((a-2,y,a+27,y+7),fill=TEAL,outline=INK)
                d.line((a,y+2,a+24,y+2),fill="#a0d0c5")
        d.rectangle((u-14,v,u+14,v+57),fill=INK)
        for i in range(4):d.line((u-13,v+i*4,u+13,v+i*4),fill="#888c9e",width=2)
        d.rectangle((u-42,v+27,u+42,v+73),fill=TEAL,outline=INK,width=2)
        for j in range(5):
            y=v+30+5*j
            d.line((u-40,y,u+40,y),fill="#79adaf",width=2)
        d.rectangle((u-38,v+57,u+38,v+69),fill="#404f68",outline=INK)
        for i in range(u-34,u+36,8):
            d.rectangle((i,v+59,i+5,v+66),fill=GOLD if (i-u)%3==1 else "#86b6ce")
    p.depth.append(paint)
    medallion(p,45,119,"down")
    for i in (33,40,52,59):
        # Roofs beyond the gate are a skyline. None has a painted entrance.
        rear(p,i,127,["rooftops","westwing"][(i//7)%2])


def rear(p,x,y,key):
    """Closed facades may overhang a solid rear yard, never a walkable base."""
    from .districts import building
    pic=sprite(building(key))
    span=pic.width//32
    for i in range(max(0,x-span),min(p.w,x+span+1)):
        if p.dry[y,i]:raise ValueError((p.id,"street space",x,y,i))
    p.depth.append(lambda out:out.alpha_composite(pic,(x*16+8-pic.width//2,(y+1)*16-pic.height)))


def tenements(p):
    from .districts import building
    for x,y,key in [(50,57,"saffron"),(42,68,"claret"),(50,78,"cobalt"),(50,87,"saffron")]:
        span=1 if x==50 else -1
        # Only the side porch is open. The other windows belong to the
        # same building. The adjacent sidewalk is entirely outside it.
        image=sprite(building(key))
        u=x*16 if span==1 else (x+1)*16-image.width
        v=(y+1)*16-image.height
        if span==1 and y==57:v+=2
        p.depth.append(lambda out,src=image,u=u,v=v:out.alpha_composite(src,(u,v)))
        p.lane(2,(x,y),(x-span*2,y),k="promenade")
        medallion(p,x,y,"right" if span==1 else "left")
    for i,j,key in [
        (53,22,"rowan"),(53,29,"westwing"),(53,36,"rooftops"),(60,36,"factory"),
        (60,59,"westwing"),(53,65,"rooftops"),(60,68,"rowan"),
        (39,77,"rowan"),(60,78,"factory"),(60,91,"rooftops"),
        (60,104,"westwing"),(39,105,"rooftops"),(53,107,"westwing"),
        (39,116,"rowan"),(59,117,"factory")]:
        rear(p,i,j,key)


def sandbank(p,late):
    # Old survey equipment and cliffs sit over the soft sand. Only
    # resurface identified street colours and the encounter ground.
    def finish(plan,paths):
        source=sprite(p.art["scene"][0])
        codes=color_codes(source)
        art=np.array(paths)
        grass=np.isin(codes,[int(v,16) for v in (GRASS+" "+SAND).split()])
        desert=np.isin(codes,[0xffbd83,0xf0d17a,0xfade91,0xeee68b,0xbda474,0xfee6a7])
        ground=(grass|desert)&np.repeat(np.repeat(p.dry&~p.keep,16,0),16,1)
        # Both the boulevard and the bridge aprons extend under the
        # former flowerboxes. They used to be painted across the doors.
        for l,t,r,b in ([(43,15,49,37),(43,50,49,118)] if late else
                        [(43,11,49,17),(40,22,46,37),(43,88,49,118)]):
            ground[t*16:(b+1)*16,l*16:(r+1)*16]=True
        art[~ground,3]=0
        # Fine sand vs. dark, wind-disturbed sand. Give encounter ground
        # its own repeating visual language wherever the two touch.
        wild=p.encounters&~p.wet
        im=Image.fromarray(art)
        d=ImageDraw.Draw(im)
        # A narrow gap in the encounter grid is still desert, not a
        # detached pair of pavement squares in the middle of a dune.
        if not late:
            for j in range(54,86):
                for i in range(32,53):
                    if not p.dry[j,i] or wild[j,i]:continue
                    if not desert[j*16+8,i*16+8] and not grass[j*16+8,i*16+8]:continue
                    im.paste(surface("trail",speckle(i,j,3)%8),(16*i,16*j))
        for j,i in zip(*np.nonzero(wild)):
            i,j=int(i),int(j)
            a,v=i*16,j*16
            d.rectangle((a,v,a+15,v+15),fill="#e2a16c")
            for u in range(3):
                x=a+speckle(i+u,j,p.salt)%9
                y=v+1+u*5
                d.line((x,y+1,x+3,y,x+6,y),fill="#cc8653")
                d.line((x+4,y+1,x+7,y+1),fill="#ffce8b")
            if speckle(i,j,0)%4==0:
                d.polygon([(a+3,v+9),(a+6,v+5),(a+10,v+6),(a+10,v+9)],
                          fill="#c08054",outline="#a96c4a")
                d.line((a+6,v+5,a+9,v+5),fill="#ffe097")
        return im
    p.substrate=finish
    edge_woods(p,[(17,34),(17,26),(20,22),(20,2)],tree_at=(2,32),road_width=80,
               extend=[(14,24,20,31)] if not late else [(15,25,19,31)])


@district("bw b2","4",base="sand",path="sandstone")
def works(p):
    late=p.region=="b2"
    sandbank(p,late)
    retire(p,"c08f8","00435","6d3b6","d32ce","e7f20","4f5e2","b463c")
    # Two consecutive eras. Before road completion the coastal office
    # is approached through the dunes. Afterwards the houses line the
    # new avenue. Both periods retain a continuous west access road.
    p.square("sandstone",(15,32,19,36))
    p.lane(3,(17,32),(17,55),(45,55),k="sandstone")
    p.square("sandstone",(15,33,19,36))
    p.lane(2,(17,55),(13,55),(13,57),(10,57))
    p.lane(2,(22,55),(22,69),(27,72),(27,78),(18,78),(18,98),(19,105),(14,106),(14,112))
    p.lane(2,(14,110),(18,113),(20,116))
    p.lane(2,(18,98),(22,98),(22,105))
    p.lane(2,(22,96),(23,96))
    p.lane(3,(46,109),(45,118),(45,119))
    p.square("promenade",(43,116,48,119))
    shop(p,"lane_site",10,56,width=3,depth=1)
    if late:
        shop(p,"exchange",45,10)
        p.lane(3,(45,10),(46,13),(46,55),(46,109),(45,118))
        p.square("promenade",(40,11,48,15),(43,53,49,58),(43,106,48,118))
        p.square("promenade",(43,16,49,37),(43,59,49,105))
        p.lane(3,(46,14),(46,110),k="quay")
        p.square("quay",(45,43,47,111))
        p.lane(2,(43,110),(26,110),(22,106),(16,106))
        tenements(p)
        yards(p)
        p.linking([(45,118),(46,90),(49,87),(49,78),(43,68),(49,57),
                    (46,42),(45,11),(46,54),(17,55),(17,32),(10,57)])
        p.linking([(45,111),(23,107),(18,106),(14,110)])
    else:
        shop(p,"tram_works",45,9)
        shop(p,"lane_pier",38,97,width=3,depth=1)
        rear(p,59,117,"westwing")
        p.square("sandstone",(40,22,46,37))
        p.lane(3,(45,9),(45,17),(43,21),(43,48),(44,53),(47,56),(47,108),(46,116))
        p.lane(2,(38,97),(38,99),(40,99),(40,109),(47,109))
        p.lane(2,(40,102),(25,102),(21,104),(21,105),(14,105),(14,106))
        p.square("promenade",(43,10,49,14),(40,51,46,55),(43,109,49,115))
        p.linking([(45,118),(47,109),(38,98),(47,87),(47,56),(43,43),(45,10),
                    (44,53),(17,55),(17,32),(10,57)])
        p.linking([(40,102),(18,106),(14,110)])
    p.square("promenade",(43,111,49,118))
    if late:
        p.square("quay",(45,16,47,114))
    else:
        p.square("sandstone",(45,86,47,113))
    passages(p,late)
    approach(p,late)
    from .cuttings import trench
    p.depth.append(lambda pic:trench(p,pic,late))
    p.art["field_framing"]={"zoom":1.58,"views":[[45,12,12,9,24,1.31],
        [17,44,10,13,0,1.44],[46 if late else 43,44,10,13,0,1.44]]}
    neighbors(p,{(17,50):("测量员","两边都是桥洞。这个往北通沙漠，东边那个通市区。"),
                 (45,51):("道路工人","车在上面开，我们从下面走。往西拐，还有另一条穿过桥下的小路。"),
                 (43,112):("路人","沿街走，注意侧面的条纹雨棚。那儿是入口。" if late else
                          "前面的路还没修完。颜色更深的沙地里，有时会钻出野生宝可梦。")})


def yards(p):
    # Courtyards are behind the curbs. Do not reduce the seven traversable
    # cells of the avenue. Each porch has a completely unobstructed fan.
    for x,y in [(53,59),(53,67),(39,70),(39,79),(53,89),(39,107)]:
        fixture(p,"planter",x,y)
        for dx in (-2,2):fixture(p,"tree_compact",x+dx,y)
    for x,y in [(42,26),(50,32),(50,60),(42,71),(50,90),(42,105)]:
        fixture(p,"streetlamp",x,y)
    for x,y in [(42,30),(50,26),(50,34),(42,58),(42,72),(50,91),(42,106)]:
        if p.fixed[y,x]:p.hedge("hedge",(x,y,x,y))
