"""Virbank's unloading apron, cut-through, process tanks and reclaim yard."""
import numpy as np
from PIL import ImageDraw

from .boulevard import drain,zebra
from .coldchain import freight,stow,bin_mask,strip
from .districts import retire,notice,row,rail,local
from .east_unova import neighbors
from .foothills import uplands
from .habitation import each,PALE,INK,GOLD
from .pastures import patch
from .riverways import mark
from .skyway import IRON,BRIGHT,NIGHT,METAL,seat,lantern
from .trailers import streams

BOLT="#d7e3de"
BRICK="#ac5b4c"
GREEN="#95d1ba"


def shutter(d,u,v,door=31):
    # Closed rolling shutters have a continuous striped bottom bar.
    d.rectangle((u-door//2-2,v-25,u+door//2+2,v),fill=NIGHT,outline=INK)
    for j in range(v-23,v-1,4):
        d.rectangle((u-door//2,j,u+door//2,j+2),fill="#798592")
        d.line((u-door//2,j,u+door//2,j),fill="#a5b6bb")
    for j in range(-door//2+3,door//2-1,6):
        d.line((u+j-2,v-1,u+j+1,v-4),fill=GOLD,width=3)
    d.rectangle((u-3,v-14,u+3,v-8),fill=BRICK,outline=INK)
    d.line((u-2,v-11,u+2,v-11),fill=PALE)


def workshop(pic,x,y,w,h,shade=0):
    d=ImageDraw.Draw(pic)
    l=x*16+1;r=(x+w)*16-2;t=y*16+1;b=(y+h)*16-2
    c=(l+r)//2
    edge,base,light,warm=[("#34405a","#506079","#8da7b9",BRICK),
        ("#39575f","#547983","#8ab8ba","#b16b48"),
        ("#724956","#a05c5b","#dc8980","#3c6b7a")][shade]
    cornice=b-35
    d.rectangle((l+1,t+6,r,b+1),fill=NIGHT)
    d.rectangle((l+2,t+10,r-2,b-1),fill="#ceb9a2",outline=INK)
    for v in range(cornice+10,b,6):
        d.line((l+3,v,r-3,v),fill="#b19d91")
        for u in range(l+6+v%4*2,r-3,12):d.line((u,v-4,u,v),fill="#b19d91")
    for u in (l+2,r-6):
        d.rectangle((u,cornice,u+4,b-1),fill="#9c8b86",outline=edge)
        d.line((u+1,cornice,u+1,b-2),fill=BOLT)
    for u in [l+9,r-18]:
        d.rectangle((u,b-21,u+9,b-9),fill="#4b7382",outline=INK)
        d.line((u+1,b-20,u+8,b-20),fill="#7aa8ba")
        d.line((u+1,b-16,u+8,b-16),fill=edge)
        d.line((u+5,b-20,u+5,b-9),fill=BOLT)
        d.line((u-1,b-8,u+10,b-8),fill="#806b75",width=2)
    shutter(d,c,b-1,31 if w>=5 else 19)
    d.rectangle((l+1,cornice-3,r-1,cornice+8),fill=warm,outline=INK)
    d.line((l+2,cornice+5,r-2,cornice+5),fill=PALE)
    for u in (l+4,r-7):d.rectangle((u,cornice+3,u+2,cornice+6),fill=GOLD,outline=INK)
    # A raised monitor roof and flashing. The light side faces south.
    ridge=t+(cornice-t)//3
    d.polygon([(l,cornice),(l+3,t),(r-3,t),(r,cornice)],
              fill=base,outline=INK)
    d.rectangle((l+4,t+1,r-4,ridge),fill=edge)
    for u in range(l+6,r-2,7):
        d.line((u,t+2,u,cornice-1),fill=edge,width=2)
        d.line((u+1,ridge,u+1,cornice-1),fill=light)
    for v in (ridge,cornice-4):
        d.rectangle((l+1,v,r-1,v+3),fill=edge,outline=INK)
        d.line((l+2,v+1,r-2,v+1),fill=light)
    for u in [l+9,r-22]:
        d.rectangle((u,ridge+6,u+12,ridge+14),fill=BRIGHT,outline=NIGHT)
        for i in (8,10,12):d.line((u+2,ridge+i,u+10,ridge+i),fill=IRON)
    d.rectangle((c-7,t,c+7,ridge+9),fill=IRON,outline=NIGHT)
    d.rectangle((c-7,t-1,c+7,t+6),fill=light,outline=NIGHT)
    d.rectangle((c-4,t+1,c+4,t+4),fill=INK)


def silo(d,x,y,w,h,c=0):
    """Twin steel bands, curved highlights, top hatch and sight glass."""
    l=x*16+2;r=(x+w)*16-3;t=y*16+1;b=(y+h)*16-3
    u=(l+r)//2
    trim,belly,high,white=[("#406467","#608b86",GREEN,"#c2f4ce"),
        ("#475971","#73899c","#96b0ba","#d7e4d8"),
        ("#764953","#a56155","#d78965","#ffdf9f")][c]
    d.rounded_rectangle((l-2,b-24,r+2,b+1),4,fill=IRON,outline=INK,width=2)
    d.line((l+3,b-1,r-3,b-1),fill=METAL)
    d.ellipse((l,b-24,r,b-3),fill=belly,outline=INK)
    d.rectangle((l,t+11,r,b-15),fill=high,outline=INK)
    for a,z,hue in [(1,4,trim),(5,10,belly),(11,14,white),(w*11,w*14,belly),
                    (w*14,w*16-6,trim)]:
        d.rectangle((l+a,t+11,l+z,b-13),fill=hue)
    for v in [t+13,(b+t)//2,b-25]:
        for j,color in enumerate([INK,white,belly,trim]):
            d.arc((l-1,v-10+j,r+1,v+11+j),0,180,fill=color)
    d.ellipse((l,t,r,t+23),fill=high,outline=INK,width=2)
    d.ellipse((l+4,t+2,r-4,t+19),outline=white,width=2)
    d.ellipse((u-10,t+5,u+10,t+14),fill=trim,outline=INK,width=2)
    d.ellipse((u-9,t+2,u+9,t+10),fill=METAL,outline=INK)
    d.line((u-4,t+4,u+3,t+4),fill=BRIGHT)
    d.rounded_rectangle((u-11,b-20,u+10,b-4),3,fill=IRON,outline=INK)
    d.ellipse((u-7,b-18,u+6,b-6),fill=PALE,outline=NIGHT,width=2)
    d.line((u,b-12,u+3,b-15),fill=BRICK,width=2)
    k=r-10
    d.rectangle((k-2,t+21,k+3,b-13),fill=trim,outline=INK)
    d.rectangle((k,t+23,k+1,b-16),fill=BOLT)
    d.line((k,(t+b)//2,k,b-16),fill="#e39548",width=2)


def pass_gate(p,north):
    """Preserve all five columns as the player crosses the works limit."""
    y,landing,facing=(21,18,"down") if north else (17,20,"up")
    p.warps[:]=[w for w in p.warps if w.get("source_warp")!="native_0"]
    for x in range(16,21):
        p.warps.append({"at":[x,y],"trigger":"step","source_warp":"native_0","settled":True,
            "to":{"region":"unova","unova_native":True,"map":"unova_b2_zone_"+("457" if north else "456"),
                  "at":[x,landing],"facing":facing,"arrival_from":[x,landing-1 if north else landing+1]}})
        p.ports.add((x,y))
        p.reserved.add((x,y))
    p.data["clear_entries"]=[[x,20 if north else 18] for x in range(16,21)]
    from .tiles import surface
    def crossing(pic):
        d=ImageDraw.Draw(pic)
        for v in range(y-1 if north else y-5,y+5 if north else y+2):
            for x in range(16,21):
                pic.paste(surface("slate"),(16*x,16*v))
        for x in (15,21):
            u=x*16+8
            for v in (y*16+9,y*16+(-15 if north else 33)):
                d.rectangle((u-5,v-21,u+5,v+3),fill=IRON,outline=INK,width=2)
                d.rectangle((u-3,v-19,u+3,v),fill=METAL)
                for s in (0,-8):
                    d.line((u-2,v+s-8,u+2,v+s-4),fill=GOLD,width=2)
                lantern(d,u,v-18)
        a=y*16+5
        for u in range(257,336,9):
            d.rectangle((u,a-3,u+4,a+8),fill="#e1dec4")
            d.line((u,a+9,u+4,a+9),fill=IRON)
    return crossing


@each([],[456])
def apron(p):
    p.data["name"]="立涌联合工业区·北区"
    retire(p,"8a916ff")
    crossing=pass_gate(p,True)
    sheds=[(4,8,7,6,1),(7,16,7,6,0),(22,16,7,6,0)]
    loads=[(5,1,4,3,3),(10,1,4,2,1),(23,8,4,3,0),(27,8,3,3,1),
           (5,16,2,3,3),(4,19,3,3,1),(29,16,3,3,3)]
    structures=bin_mask(p,loads+sheds)
    wet=patch(p,(23,0,26,5),(22,3,27,5),(23,2,27,4))
    keep=patch(p,(16,22,20,24),(15,19,15,21),(21,19,21,21))
    land=patch(p,(2,1,30,15),(1,3,8,7),(3,7,6,16),(11,15,23,17),(14,17,22,18),
        (16,18,20,21),(14,18,14,20),(22,17,24,18),(28,0,30,3),(17,0,19,1),
        (2,0,2,3),(21,0,21,0))
    mark(land,False,(29,0,30,0))
    grass=patch(p,(11,8,14,13),(10,5,13,6),(22,11,27,12),(29,1,30,3))
    uplands(p,land&~structures,wet,grass,np.zeros_like(land),np.zeros_like(land),~(structures|keep))
    # The strip is drawn last, clear of all railings and planting.
    p.depth.append(crossing)
    p.art["camera_bounds"]=[0,0,512,24*16]
    p.land.fill("pavers")
    p.land[wet]="canal"
    p.land[patch(p,(1,1,3,15),(9,4,14,7),(11,7,15,13),(22,11,27,13),(28,0,30,2))]="lawn"
    p.land[structures]="quay"
    p.land[p.fixed&~structures&~keep]="fern"
    p.art["field_framing"]={"zoom":1.45}
    streams(p,tidal=True)
    p.path="pavers"
    p.lane(3,(18,0),(18,21),k="slate")
    p.lane(2,(2,2),(2,5),(15,5),(16,5))
    p.lane(1,(2,0),(2,4))
    p.lane(2,(17,3),(21,3),(21,0))
    p.lane(2,(18,14),(29,14),(29,6),(28,6),(28,0))
    p.lane(2,(3,5),(3,14),(17,14))
    p.lane(2,(22,6),(22,9),(18,9))
    p.lane(2,(12,14),(12,11),(17,11))
    p.lane(2,(15,5),(15,14))
    p.lane(1,(15,6),(29,6),(29,7))
    p.square("slate",(16,19,20,21),(17,0,19,19))
    p.linking([(2,0),(3,5),(10,5),(4,14),(16,19),(18,20),(20,20),(18,0),
               (21,0),(21,6),(22,8),(28,0),(28,6),(29,11),(26,14),(13,11)])
    p.sail((22,2),(23,2),(25,5),(27,4),(28,4))
    p.depth.append(lambda pic:[workshop(pic,*q) for q in sheds])
    p.depth.append(lambda pic:yard_lanes(pic,False))
    stow(p,loads)
    row(p,"lantern",(16,1),(20,1),(16,13),(20,13),(27,7),(5,7))
    rail(p,"white",(4,1,4,3),(6,4,8,4),(12,4,13,4))
    p.bed("iris",(3,1,3,3))
    p.bed("mix",(7,4,8,4))
    seat(p,8,7,"厂房传来一声汽笛，工人们排着队穿过马路。")
    for item in p.objects:
        if item.get("bridge_seat"):item["seat_prompt"]="在厂房外的长椅上歇一会儿吗？"
    notice(p,20,16,"立涌联合工业区　往北返回港口，跨过斑马线就是南作业区。")
    neighbors(p,{(21,9):("码头工人","下班以后，我就靠在这些货柜旁边，听从道馆传来的鼓声。")})
    drain(p,(7,15),(16,9),(20,11),(14,15),(22,2),(28,14))
    zebra(p,(17,5,3,True),(17,13,3,True))


@each([],[457])
def mill(p):
    p.data["name"]="立涌联合工业区·南区"
    retire(p,"8a916ff")
    crossing=pass_gate(p,False)
    tanks=[(6,23,5,5,0),(21,23,5,5,1),(11,31,4,5,0),(21,31,4,5,0),
           (11,39,4,5,1),(21,39,4,5,2),(5,51,5,6,2),(21,51,4,6,1),
           (1,54,4,6,0),(15,51,4,5,0)]
    loads=[(7,17,4,3,3),(23,17,4,3,4),(27,17,4,3,0),
        (5,39,3,3,1),(5,42,3,2,2),(8,42,2,2,0),(27,41,4,3,1),
        (12,47,3,2,1),(15,47,3,2,3),(26,53,3,3,4),(29,53,3,2,0),
        (26,59,4,2,1),(22,59,4,2,0),(6,59,3,2,3)]
    sheds=[(5,11,10,6,0),(22,11,7,6,0),(26,35,5,5,1)]
    kit=bin_mask(p,tanks+loads+sheds)
    ledge=patch(p,(5,37,9,37))
    lot=patch(p,(16,17,20,23),(4,20,30,22),(12,18,14,21),(4,23,4,25),
        (4,26,9,36),(5,36,9,39),(12,23,19,29),(27,23,30,34),(24,28,30,30),
        (9,29,29,30),(15,26,20,49),(10,36,26,38),(5,38,10,39),(10,37,10,45),
        (25,31,25,44),(18,39,20,45),(8,44,30,46),(8,46,11,49),(17,46,28,49),
        (25,45,30,52),(10,50,14,58),(12,55,21,59),(19,47,20,59),(25,56,30,58),
        (25,51,25,58),(7,57,21,58),(9,58,20,59),(14,49,17,50),(21,57,25,58),(20,49,25,50),(8,39,10,43))
    mark(lot,False,(3,23,3,25),(4,35,4,36),(10,31,10,36),(10,39,10,42),
           (5,40,7,42),(10,51,10,56),(5,26,5,27))
    # The small pocket on the left is one-way: a cut tree guards
    # the approach, a short ledge returns to the lower work floor.
    mark(lot,False,(9,29,9,34))
    mark(lot,True,(4,24,4,29),(9,34,9,36),(8,28,9,28))
    # A concrete breakwater separates the busy quay from open water.
    quay=patch(p,(0,59,31,63),(14,17,15,19),(21,17,21,19),(16,11,20,16),(15,17,15,20),(21,17,21,20))
    light=patch(p,(11,24,13,28),(6,30,8,34),(17,38,20,42),(8,44,11,47),
        (18,43,24,49),(26,45,28,46),(26,28,28,33),(25,39,25,42))
    dark=patch(p,(27,32,30,34),(26,30,29,32),(23,46,27,49),(19,46,20,48))
    blank=np.zeros_like(lot)
    frame=patch(p,(5,22,30,27),(9,27,30,43),(10,46,25,58),(8,39,30,43),
                (14,17,28,20),(10,16,11,20),(29,31,30,43))&~(lot|kit|quay|ledge)
    uplands(p,lot&~kit,blank,light,dark,blank,~(kit|quay|frame))
    p.land.fill("pavers")
    gardens=patch(p,(3,23,5,30),(4,28,9,35),(12,23,14,29),(25,28,30,34),
             (15,38,20,44),(8,44,11,48),(18,43,25,49),(25,39,28,49))
    p.land[gardens&~kit]="lawn"
    p.land[kit|frame]="quay"
    p.land[p.fixed&~(kit|quay|frame|ledge)]="fern"
    p.art["field_framing"]={"zoom":1.46,"views":[[18,22,12,10,50]]}
    from .relic import start
    start(p,(18,24))
    p.art["camera_bounds"]=[0,14*16,512,64*16]
    p.path="pavers"
    p.lane(3,(18,17),(18,29),(18,37),k="slate")
    p.square("slate",(16,17,20,18))
    p.lane(2,(4,21),(30,21))
    p.lane(2,(4,21),(4,28),(6,28),(6,36))
    p.lane(2,(6,38),(8,38),(8,44),(10,44))
    p.lane(2,(30,21),(28,21),(28,28),(28,32))
    p.lane(2,(10,29),(28,29))
    p.lane(2,(13,21),(13,29))
    p.lane(2,(15,27),(15,37),(25,37),(25,30))
    p.lane(2,(8,38),(11,37),(11,36),(15,36))
    p.lane(2,(20,29),(20,37))
    p.lane(2,(25,37),(25,44),(29,44),(29,51),(25,51),(25,57),(30,57))
    p.lane(2,(12,57),(25,57))
    p.lane(2,(18,37),(16,37),(16,44),(10,44),(10,49),(12,49),(12,57))
    p.lane(1,(15,37),(15,44))
    p.lane(2,(16,44),(25,44),(21,44),(21,49),(19,49),(19,57))
    p.lane(2,(11,49),(20,49))
    p.lane(2,(11,53),(13,53))
    p.lane(1,(19,32),(20,32))
    p.lane(2,(22,44),(22,49))
    p.square("slate",(17,17,19,37))
    p.linking([(16,18),(18,18),(20,18),(4,22),(4,23),(13,24),(14,29),(15,27),
               (18,36),(20,33),(20,29),(26,29),(28,22),(28,33),(25,36),(25,43),
               (29,45),(29,51),(27,57),(16,57),(11,53),(9,45),(9,39),(6,38),
               (13,36),(15,40),(21,46),(17,44)])
    p.linking([(4,25),(5,28),(6,30),(7,36)])
    neighbors(p,{(15,26):("领班","西面的近道被小树堵了。绕东边的大罐走，照样能到下层。"),
        (29,32):("实习研究员","浓密的草丛里常有两只一起跳出来。别独自往里钻啊。"),
        (11,54):("球迷","我的朋友在南边的护栏边等我。走到红色的大罐旁，要沿着管线拐个弯。")})
    row(p,"lantern",(7,20),(14,20),(22,20),(27,20),(14,28),(20,30),(15,35),
        (26,44),(13,46),(14,51),(26,52))
    notice(p,21,22,"南作业区　东侧检修路通往码头。西侧单行路需要居合斩。")
    notice(p,5,23,"近道　前面有棵小树。走到台阶边缘，可向南跳到下一层。")
    notice(p,16,43,"向南沿两座圆罐之间的小路可以到海边。向北沿深色主路回立涌市。")
    rail(p,"white",(22,28,24,28),(12,38,14,38),
         (11,58,13,58),(17,59,19,59),(28,58,30,58))
    drain(p,(16,22),(19,30),(13,37),(25,31),(29,50),(13,56),(20,58))
    zebra(p,(17,21,3,True),(17,29,3,True),(17,36,3,True))
    def art(pic):
        from .tiles import surface,speckle
        d=ImageDraw.Draw(pic)
        for y in range(60,64):
            for x in range(32):
                if kit[y,x] or lot[y,x]:continue
                pic.paste(surface("canal",speckle(x,y)%8),(x*16,y*16))
                if y==60 or kit[y-1,x]:
                    d.rectangle((16*x,y*16,16*x+15,y*16+6),fill=IRON,outline=NIGHT)
                    d.line((16*x,y*16+8,16*x+15,y*16+8),fill=BRIGHT)
        conduits(pic,frame)
        for args in sheds:workshop(pic,*args)
        for args in tanks:silo(d,*args)
        for x,y,w in [(5,35,5),(15,31,2),(27,56,4)]:strip(d,x,y,w)
        yard_lanes(pic,True)
    p.depth.append(art)
    stow(p,loads)
    p.depth.append(crossing)


def conduits(pic,frame):
    from .native import coords
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords(frame)):
        u=x*16+8;v=y*16+8
        dirs=[(i,j) for i,j in ((0,1),(1,0),(-1,0),(0,-1)) if frame[y+j,x+i]]
        d.rectangle((u-8,v-8,u+7,v+7),fill=IRON,outline=NIGHT)
        for i,j in dirs:
            for k,c in enumerate((INK,"#934e40","#c67757","#e89e68",PALE,"#f3975b","#ba5a40","#8e4843",INK)):
                a=u+abs(j)*(k-4);b=v+abs(i)*(k-4)
                d.line((a,b,a+i*8,b+j*8),fill=c)
        if len(dirs)==2 and dirs[0][0]+dirs[1][0]==dirs[0][1]+dirs[1][1]==0:
            i,j=map(abs,dirs[0])
            d.rectangle((u-2-3*j,v-2-3*i,u+2+3*j,v+2+3*i),fill=METAL,outline=INK)
            d.point((u-1,v-1),fill=BRIGHT)
        else:
            d.rounded_rectangle((u-6,v-6,u+6,v+6),3,fill=METAL,outline=INK)
            d.ellipse((u-4,v-4,u+4,v+4),fill=IRON,outline=BOLT)
            for i in (-3,0,3):d.line((u-3,v+i,u+3,v+i),fill=NIGHT)

def yard_lanes(pic,south):
    # Dashed markings lead the eye to each crossing, stopping before
    # a real stripe, grate, directional transfer or equipment pad.
    d=ImageDraw.Draw(pic)
    x=18*16+8
    for y in ((19,23,24,25,26,27,31,32,33,34) if south else (1,3,4,7,8,9,10,11,12,15,16,17)):
        v=y*16
        d.line((x,v+3,x,v+11),fill="#d6cfac",width=2)
    if south:
        d.line((17*16,37*16+12,20*16-1,37*16+12),fill="#e8c27e",width=2)
        for k in range(17*16+5,20*16-1,8):
            d.line((k,37*16+11,k+3,37*16+8),fill="#e8c27e",width=2)
    for y in ((26,33) if south else (8,16)):
        v=y*16+7
        for s in (-1,1):
            a=x+s*14
            d.line((a,v-5*s,a,v+5*s),fill=PALE,width=2)
            d.line((a-4,v+s,a,v+5*s,a+4,v+s),fill=PALE,width=2)
