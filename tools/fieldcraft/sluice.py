"""Walkable utility levels, high water, a pocket park and the service alley."""
from functools import lru_cache

from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np
from .districts import district,guests,notice,fixture,local,rail
from .east_unova import neighbors
from .habitation import each,exhibit,INK,GOLD,PALE
from .karst import lip,snug,steps
from .native import coords
from .pastures import patch
from .riverways import mark,survey
from .tiles import surface,speckle
from .skyway import METAL,IRON,NIGHT,BRIGHT

# Maintenance steps and grilles are exposed in the dry half of the year.
# The navigation ring, each service door and the cast remain high and dry.
LOW=[(43,19,44,20),(31,35,32,38),(19,64,20,67),(7,62,9,66),(52,62,53,66)]
COLOR=["#ffc165","#63ead1","#c2b6ff","#ff8b72"]
LINE="#232536"


def layout(p):
    # From the waterfront on the right, up to a public gallery where
    # two grunts stand across the passage to the ruins. Side branches
    # take the player to the garden, rooftop and four pump rooms.
    walk=patch(p,(70,19,89,21),(81,11,83,21),(46,10,85,12),
        (49,4,53,14),(50,1,52,6),(51,0,51,0),(46,10,48,14),(40,7,52,8),
        (40,1,43,8),(35,1,36,7),(33,4,42,5),(59,11,61,54),
        (59,22,69,24),(45,19,61,20),(45,20,49,21),
        (15,19,42,21),(1,20,21,21),(18,18,18,19),(25,2,26,37),(25,1,25,1),
        (1,20,2,58),(8,20,9,34),(8,32,19,34),(11,31,11,32),(16,32,19,40),
        (7,40,18,41),(16,40,18,49),(1,40,4,41),(1,45,3,49),
        (9,44,11,49),(9,48,19,49),(18,48,19,63),
        (16,34,27,35),(25,32,36,34),(30,31,30,32),
        (35,32,36,49),(29,39,36,40),(25,39,26,49),(25,36,26,60),
        (25,44,29,46),(32,44,36,46),(34,39,37,42),(27,40,29,40),
        (42,32,53,34),(49,31,49,32),(52,28,53,37),(42,32,44,37),
        (41,36,44,41),(41,40,52,41),(50,40,52,49),
        (43,44,45,49),(43,48,53,49),(52,40,59,41),
        (59,54,60,60),(42,54,60,55),(42,54,43,69),(48,54,54,55),
        (52,54,53,62),(49,58,53,59),(41,62,44,68),
        (4,54,36,55),(4,56,9,58),(7,56,9,61),(9,58,12,59),
        (34,47,36,59),(29,54,36,59),(26,58,32,63),(26,62,43,63),
        (18,68,43,69),(7,67,15,69),(7,69,20,69),(18,69,19,84),
        (33,68,37,73),(25,72,29,77),(25,76,37,77),(36,70,37,76),
        (42,68,52,69),(43,72,45,77),(43,76,55,77),(50,67,52,77),
        (59,67,60,84),(51,68,60,69),(58,81,60,83))
    mark(walk,False,(3,56,3,58),(25,2,26,2),(52,62,53,66))
    mark(walk,True,(25,2,25,2),(26,3,26,19),(8,38,9,40),(42,54,46,55),
        (2,46,4,48),(25,42,28,43),(34,50,36,51),(43,68,44,73))
    pool=patch(p,(62,13,80,17),(62,14,68,21),(84,13,92,17),
        (54,13,58,17),(37,1,39,9),(43,19,44,20),
        (55,23,58,51),(54,48,56,52),(39,51,56,52),(39,40,40,64),
        (52,34,55,36),(45,35,53,37),(39,36,43,37),
        (27,35,34,38),(5,24,6,51),(5,35,19,37),(5,51,17,52),
        (21,31,22,80),(27,51,34,52),(56,51,57,79),
        (55,58,60,65),(7,64,60,65),(7,61,9,67),(50,62,52,67),
        (39,65,40,83),(22,79,56,79),(21,79,22,83),
        (37,20,40,31),(28,22,38,23),(38,28,51,29),*LOW)
    ledge=np.array(p.data["physics"]["ledge"],bool)
    wet=pool&~walk&~ledge
    for x,y in coords(wet):
        if (x,y) in p.reserved|p.arrivals:raise ValueError(("wet",x,y))
    blank=np.zeros_like(walk)
    survey(p,~(wet|walk),wet,blank,blank)
    # Use the underground encounter table. Walking on flagstones does
    # not draw grass, and the entry, lights and rest spots are safe.
    safe=patch(p,(69,19,89,21),(49,0,53,12),(39,6,48,8),(44,18,47,21),
               (17,17,19,21),(24,0,26,3),(28,30,32,33),(10,30,12,33),(47,30,51,33))
    ph=p.data["physics"]
    ph["grass"]=((walk&~safe)|wet).astype(int).tolist()
    ph["phenomena"]=["".join(r) for r in np.where(wet,"4",np.where(walk&~safe,"2","0"))]
    p.step=ledge
    p.encounters=wet
    p.path=p.base="quay"
    p.land.fill("slate")
    p.road[walk]="quay"
    p.road[walk&safe]="pavers"
    p.data["unova_runoff"]={"cells":LOW,
          "drained":"res://assets/street_layers/b2_castelia_sewers-low.png",
          "landings":[[42,20],[31,34],[19,63],[8,61],[52,61]]}
    snug(p,walk|wet)



@district("b2","castelia_sewers","quay","quay")
def sewer(p):
    p.spawn=(87,20)
    p.data["spawn"]=list(p.spawn)
    p.data["unova_staging"]={"u2_sewers":{"story":[51,8],"guest1":[50,6],"guest2":[52,6]}}
    p.guests.add((51,8))
    layout(p)
    for w in p.warps:
        if w["at"]==[51,0]:
            w["to"].update(unova_requires=["u2_sewers"],unova_denied="隧道那头传来一阵争吵声，先去看看阿修。")
    guests(p,"u2_iris_port","u2_sewers",[
          (50,6,293,"down","等离子队队员","那边的两个家伙，怎么一路追到这里来了？"),
          (52,6,293,"down","等离子队队员","不许靠近北边的通道！")])
    p.linking([(88,20),(82,20),(82,11),(60,11),(51,9),(49,7),(51,1),(41,4),(33,4),
        (47,11),(59,19),(46,19),(64,23),(60,40),(49,32),(44,45),(50,44),
        (59,55),(49,58),(52,69),(59,80),(44,73),(42,63),(27,60),
        (34,71),(28,73),(19,84),(9,68),(35,54),(12,58),(4,56),(10,45),
        (11,32),(18,19),(25,2),(1,48),(2,57),(26,34),(30,32),(36,32),(31,40)])
    p.sail((81,14),(78,14),(63,16),(66,20),(66,22))
    for x,y,text in [
        (86,18,"东梯　这里通往飞云港。往西走到水面上方的石桥，过桥再沿黄灯向西，就是古代秘道。"),
        (62,9,"北廊　沿黄灯向西去古代秘道。南边是排水站，通往市内小花园的楼梯亮着绿灯。"),
        (57,18,"水位计　春夏涨水时，有些近道要冲浪。秋冬退水后可踩着排水沟的铁槛过去。南面的铁桥全年开放。"),
        (27,18,"西廊　北梯通往飞云的后街。看见紫灯了吗？沿南岸走是泵房和水样室。"),
        (20,31,"水样室在正东方。穿过桥继续向北，从西廊也能到另一间水样室。"),
        (46,31,"东泵房　提防渠道里的宝可梦。经过吊桥往东，沿着石路折回北廊。"),
        (13,31,"西泵房　上方的干道通往西廊。沿水路往南，能找到工人的休息台。"),
        (38,61,"南渠　这座铁桥一直通到对岸。去港口请向东走，再沿长廊北上。")]:
        exhibit(p,x,y,text)
    p.depth.append(lambda pic:gallery(p,pic))
    neighbors(p,{(42,56):("排水站职员","穿过脚下这块长铁板就是南渠。沿绿灯往北走，路尽头再右转就是港口。")})


@lru_cache(None)
def block(kind,z,exits=0):
    pic=Image.new("RGB",(16,16),LINE)
    d=ImageDraw.Draw(pic)
    if kind=="brick":
        for j in range(0,16,4):
            for i in range(-6 if j%8 else 0,16,8):
                a=speckle(i,z,j)%4
                d.rectangle((i,j,i+6,j+2),fill=["#695363","#815d5c","#795859","#6d5359"][a])
                d.line((i,j,i+6,j),fill="#9f7264")
        d.line((0,14,15,14),fill="#5c4d55")
    elif kind=="wet":
        d.rectangle((0,0,15,15),fill=["#28506a","#274e66","#264d65"][z%3])
        for i in range(3):
            a=speckle(i,z,4)%13;j=speckle(z,4,i)%14
            d.line([(a-2,j),(a+2,j),(a+3,j-1),(a+5,j-1)],
              fill="#327084" if i!=0 or z%3 else "#68a6a6")
        for i in range(4):
            if exits&(1<<i):
                def loc(n,h):return [(n,h),(15-h,n),(15-n,15-h),(h,15-n)][i]
                for j,c in enumerate(("#213244","#436a72","#77ac9c")):
                    d.line((*loc(0,j),*loc(15,j)),fill=c)
                if z%3:d.line((*loc(5,4),*loc(12,4)),fill="#6a9996")
    elif kind=="tunnel":
        for j in [0,8]:
            for i in [-5,11] if (z+j)%4==0 and j else [0]:
                d.rectangle((i,j,i+15,j+7),fill="#354455")
                d.rectangle((i+1,j+1,i+15,j+7),fill="#435367")
                d.line((i+1,j+1,i+15,j+1),fill="#4c5c69")
    elif kind=="dry":
        d.rectangle((0,0,15,15),fill="#796358")
        for j in range(4,16,5):
            i=speckle(j,z)%11
            d.line((i,j,i+2,j+1,i+5,j+1),fill="#a88666")
        for j in (2,12):
            d.line((0,j,15,j),fill="#3d5261",width=2)
            d.line((0,j,15,j),fill="#b09576")
    elif kind=="floor":
        c=["#9b8882","#9d8980","#9a8881","#9a857c"][z%4]
        for j in [0,8]:
            u=8 if j else 0
            for i in range(-u,16,16):
                d.rectangle((i,j,i+15,j+7),fill=c)
                d.line((i,j,i+15,j),fill="#b4a296")
                d.line((i,j+7,i+15,j+7),fill="#827478")
                d.line((i,j,i,j+6),fill="#8b7a79")
        if z%3==0:d.line((4,11,6,10),fill="#897572")
        if z%4==0:d.line((9,3,11,3),fill="#b3a299")
    return pic


def beacon(d,x,y,c=0):
    u=x*16+8;v=y*16+8
    d.rectangle((u-5,v-7,u+5,v+6),fill=IRON,outline=LINE,width=2)
    d.rectangle((u-2,v-4,u+2,v+3),fill=COLOR[c])
    d.line((u-1,v-3,u+1,v-3),fill="#ffffe6")
    d.line((u-3,v+1,u+3,v+1),fill=IRON)
    d.line((u-5,v-6,u+4,v-6),fill=BRIGHT)


def wayplate(d,x,y,color,arrow=None):
    u=x*16+8;v=y*16+8
    d.rounded_rectangle((u-8,v-6,u+7,v+5),2,fill=IRON,outline=LINE)
    d.rectangle((u-6,v-4,u+5,v+3),fill=NIGHT)
    if arrow:
        a,b=arrow
        d.line((u-a*4,v-b*3,u+a*3,v+b*2),fill=color,width=2)
        d.line([(u-3*b,v-3*a),(u+a*3,v+b*3),(u+3*b,v+3*a)],fill=color,width=2)
    else:
        for j in [-3,0,2]:d.line((u-4,v+j,u+(2 if j==2 else 4),v+j),fill=color)


def drained(p,pic):
    out=pic.copy()
    for (l,t,r,b),(sx,sy) in zip(LOW,p.data["unova_runoff"]["landings"]):
        assert p.dry[sy,sx] and p.wet[t:b+1,l:r+1].all()
        assert (sx,sy) not in p.ports|p.guests
        for y in range(t,b+1):
            for x in range(l,r+1):
                out.paste(block("dry",speckle(x,y)%13),(x*16,y*16))
        d=ImageDraw.Draw(out)
        for j in [0,1,2,3]:
            color=[LINE,IRON,METAL,BRIGHT][j]
            if sx<l:
                for u in (l*16,(r+1)*16-4):d.line((u+j,t*16,u+j,b*16+15),fill=color)
            else:
                for v in (t*16,(b+1)*16-4):d.line((l*16,v+j,r*16+15,v+j),fill=color)
    return out


def mouth(d,x,y,group=0,steps_up=True):
    u=x*16+8;v=y*16+8
    c=COLOR[group]
    d.rounded_rectangle((u-16,v-31,u+16,v-1),13,fill=LINE,outline=NIGHT,width=2)
    d.rectangle((u-16,v-16,u+16,v-2),fill=LINE)
    for j in range(4):
        d.arc((u-15+j,v-30+j,u+15-j,v-1-j),180,359,
            fill=[LINE,IRON,BRIGHT,IRON][j])
    for i in [-14,14]:
        d.rectangle((u+i-2,v-16,u+i+2,v-2),fill=IRON,outline=LINE)
        d.line((u+i-1,v-15,u+i-1,v-3),fill=BRIGHT)
        d.rectangle((u+i-2,v-17,u+i+2,v-13),fill=c,outline=LINE)
    d.rectangle((u-3,v-32,u+3,v-27),fill=c,outline=LINE)
    for i in range(4):
        j=i if steps_up else 3-i
        d.rectangle((u-7-j,v-12+i*4,u+6+j,v-9+i*4),fill=IRON,outline=LINE)
        d.line((u-6-j,v-11+i*4,u+5+j,v-11+i*4),fill=BRIGHT)
    d.line((u-8,v+5,u+8,v+5),fill=c,width=2)


def brick_halls(p,pic):
    d=ImageDraw.Draw(pic)
    pic.paste("#181d2d",(0,0,p.w*16,p.h*16))
    edges=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    for x,y in sorted(coords((edges<=2)&p.fixed)):
        z=speckle(x,y)%13
        u=x*16;v=y*16
        pic.paste(block("tunnel",z),(u,v))
        if edges[y,x]==2:
            d.rectangle((u,v,u+15,v+15),fill="#242c3d")
            if z%2:d.line((u+6,v+4,u+10,v+4),fill="#2d3647")
        if y<p.h-1 and not p.fixed[y+1,x]:
            pic.paste(block("brick",z),(u,v))
            d.rectangle((u,v+12,u+15,v+15),fill=LINE)
            d.line((u,v+13,u+15,v+13),fill="#796466")
            d.line((u,v,u+15,v),fill=METAL)
            if y>0 and p.fixed[y-1,x]:
                pic.paste(block("brick",z+1),(u,v-16))
                d.rectangle((u,v-16,u+15,v-12),fill=LINE)
                d.line((u,v-14,u+15,v-14),fill=METAL)
                d.line((u,v-12,u+15,v-12),fill=IRON)
                if z%7==0:
                    d.rectangle((u+3,v-9,u+12,v-2),fill=LINE,outline=IRON)
                    for i in [5,8,11]:d.line((u+i,v-8,u+i,v-3),fill=IRON)
            if z%9==1:
                d.rectangle((u+2,v+1,u+13,v+11),fill=IRON,outline=LINE)
                d.ellipse((u+4,v+2,u+11,v+10),fill=LINE,outline=METAL)
        elif y>0 and not p.fixed[y-1,x]:
            d.rectangle((u,v,u+15,v+4),fill=IRON,outline=LINE)
            d.line((u,v+1,u+15,v+1),fill=METAL)
    for x,y in sorted(coords(~p.fixed)):
        u=x*16;v=y*16
        z=speckle(x,y,2)%13
        if p.wet[y,x]:
            mask=sum(1<<i for i,(a,b) in enumerate(((x,y-1),(x+1,y),(x,y+1),(x-1,y)))
                      if p.inside((a,b)) and not p.wet[b,a])
            pic.paste(block("wet",z,mask),(u,v))
            continue
        pic.paste(block("floor",z),(u,v))
        if y>0 and p.fixed[y-1,x]:
            d.rectangle((u,v,u+15,v+2),fill="#756771")
            if z%3:d.line((u,v+3,u+15,v+3),fill="#867876")
        if y<p.h-1 and p.wet[y+1,x]:
            d.line((u,v+13,u+15,v+13),fill=PALE)
            d.line((u,v+14,u+15,v+14),fill="#665c65",width=2)
        if x>0 and p.fixed[y,x-1]:d.line((u,v,u,v+15),fill="#766775",width=2)
        if x<p.w-1 and p.fixed[y,x+1]:d.line((u+15,v,u+15,v+15),fill="#726472")


def gallery(p,pic):
    brick_halls(p,pic)
    d=ImageDraw.Draw(pic)
    # Metal catwalks live on real tiles across the collector pipes.
    for l,t,r,b,across in [(41,63,43,67,False),(25,34,26,39,False),(8,23,9,28,False),
        (59,32,61,38,False),(18,49,19,53,False),(52,40,58,41,True),
        (38,68,41,69,True),(37,62,41,63,True),(20,54,24,55,True),
        (46,7,48,8,True),(37,4,39,5,True),(52,54,55,55,True)]:
        for y in range(t,b+1):
            for x in range(l,r+1):
                if not p.dry[y,x]:raise ValueError(("catwalk",x,y))
                a=x*16;v=y*16
                for i in range(0,16,4):
                    u,v0=(a+i,v) if across else (a,v+i)
                    d.rectangle((u,v0,u+(3 if across else 15),v0+(15 if across else 3)),fill="#7c8c8d",outline="#505b68")
                    if across:d.line((u+1,v+1,u+1,v+14),fill="#a5ae9f")
                    else:d.line((a+1,v0+1,a+14,v0+1),fill="#a5ae9f")
        for j in [0,1,2,3]:
            c=[LINE,"#c89759",PALE,LINE][j]
            if across:
                for v in (t*16,b*16+12):d.line((l*16,v+j,r*16+15,v+j),fill=c)
            else:
                for u in (l*16,r*16+12):d.line((u+j,t*16,u+j,b*16+15),fill=c)
    lights=[(72,18),(80,18),(84,18),(88,18),(80,9),(73,9),(66,9),(58,9),(54,9),(49,3),(53,3)]
    for group,loc in enumerate([lights,[(61,18),(46,18),(41,18),(26,18),(37,18),
            (23,18),(10,19),(6,19),(2,19),(61,53),(55,53),(45,53),(40,61),(35,61),
            (45,67),(52,66),(34,67),(21,67),(10,66),(29,71),(32,75)],
            [(11,30),(15,31),(35,31),(45,31),(49,30),(18,17),(30,30),
             (15,39),(11,39),(36,43),(44,43),(48,39),(19,47),(10,43),(6,53),(16,53),(23,53),(29,53)]]):
        for x,y in loc:
            if p.fixed[y,x]:beacon(d,x,y,group)
    for row in p.objects:
        if row.get("street_notice"):wayplate(d,*row["at"],PALE)
    for x in (56,64,72,80):
        wayplate(d,x,9,COLOR[0],(-1,0))
    for x,y in [(11,31),(18,18),(30,31),(49,31)]:mouth(d,x,y,2,False)
    for x,y in [(25,1),(45,19)]:mouth(d,x,y,1)
    for x,y in [(51,0)]:
        steps(d,x,y,x,y)
        d.rectangle((x*16+1,y*16+9,x*16+14,y*16+12),fill=COLOR[0],outline=LINE)
    port_stair(d)
    for y in range(56,59):lip(d,2,y,"right")
    for y in range(56,59):
        d.rectangle((3*16,y*16,3*16+15,y*16+15),fill=IRON,outline=LINE)
        for j in (2,7,12):d.line((3*16+j,y*16+1,3*16+j,y*16+14),fill=BRIGHT)


def port_stair(d):
    # Parallel rails turn through ninety degrees and rise towards
    # the daylight, leaving a single threshold facing due east.
    u=88*16;v=20*16
    d.rectangle((u-4,v-5,u+37,v+20),fill=LINE)
    for j in range(7):
        a=u+j*5
        d.rectangle((a,v,a+3,v+15),fill=METAL if j<5 else BRIGHT)
        d.line((a,v+1,a,v+14),fill=IRON)
        d.line((a+3,v+1,a+3,v+14),fill=PALE)
    for i in [-6,20]:
        d.rectangle((u-6,v+i,u+38,v+i+5),fill=IRON,outline=LINE)
        d.line((u-4,v+i+1,u+36,v+i+1),fill=BRIGHT)
        d.rectangle((u-7,v+i-3,u-1,v+i+6),fill=COLOR[0],outline=LINE,width=2)
    d.rectangle((u+34,v-11,u+47,v+24),fill=NIGHT,outline=LINE,width=2)
    d.rectangle((u+35,v-7,u+39,v+21),fill=PALE)
    wayplate(d,87,20,COLOR[0],(1,0))


def manifold(d,u,v,outlet):
    # Pipes terminate on their own side of the maintenance aisle.
    side=1 if outlet else -1
    l,r=(u,159) if outlet else (16,u)
    signal=COLOR[0] if outlet else COLOR[1]
    d.rectangle((l,v-4,r,v+5),fill=INK)
    for dy,c in enumerate((METAL,PALE,BRIGHT,METAL,METAL,IRON,NIGHT)):
        d.line((l,v+dy-3,r,v+dy-3),fill=c)
    for x in (u+side*14,u+side*29):
        d.rectangle((x-2,v-6,x+2,v+6),fill=IRON,outline=LINE)
        d.line((x-1,v-4,x+1,v-4),fill=BRIGHT)
        d.line((x,v-2,x,v+3),fill=signal,width=2)
    x=u+side*23
    d.line((x-3,v,x+3,v),fill=NIGHT,width=2)
    d.line((x,v-3,x+3,v,x,v+3),fill=NIGHT,width=2)


def sample_rack(d,x,y,count,filtered):
    w=count*9+3
    d.rectangle((x,y-16,x+w,y),fill=IRON,outline=LINE)
    d.rectangle((x+1,y-15,x+w-1,y-6),fill="#84b8c2",outline=BRIGHT)
    d.line((x+2,y-4,x+w-2,y-4),fill=METAL)
    for i in range(count):
        u=x+6+i*9
        shade=("#879b66","#598b80","#4b9a9e","#50b4c7","#8ddcd6")[i+(2 if filtered else 0)]
        d.rounded_rectangle((u-3,y-17,u+3,y-8),2,fill="#c9eee4",outline=LINE)
        d.rectangle((u-2,y-13-(i%3),u+2,y-9),fill=shade)
        d.rectangle((u-2,y-20,u+2,y-16),fill=PALE,outline=LINE)
        d.line((u-1,y-19,u+1,y-19),fill=GOLD)
        d.line((u-2,y-15,u-2,y-11),fill=BRIGHT)
        d.line((u-2,y-3,u+1,y-3),fill=PALE)


def trolley(pic):
    d=ImageDraw.Draw(pic)
    u,v=12*16,13*16
    d.ellipse((u+1,v+8,u+31,v+15),fill="#8d8389")
    for dx in (6,24):
        d.ellipse((u+dx-3,v+8,u+dx+3,v+14),fill=NIGHT,outline=LINE)
        d.rectangle((u+dx-1,v+10,u+dx+1,v+12),fill=METAL)
    d.rectangle((u,v+4,u+30,v+9),fill="#c86941",outline=LINE)
    d.line((u+1,v+5,u+29,v+5),fill="#ffd483")
    d.rectangle((u+26,v-9,u+29,v+6),fill=METAL,outline=LINE)
    d.rectangle((u+25,v-11,u+31,v-8),fill=GOLD,outline=LINE)
    for i in range(2):
        a=u+2+i*11
        d.rectangle((a,v-8,a+11,v+4),fill="#b6794c",outline="#643e3a")
        d.rectangle((a+1,v-7,a+10,v-5),fill="#f0bc79")
        d.line((a+2,v+2,a+9,v-3),fill="#ffcb82",width=2)
        d.line((a+1,v+3,a+10,v+3),fill="#854739")


@each([],[496,497,498,499])
def pumps(p):
    from .habitation import PALETTES,init,trim_room,furnish,footprints,carpet,doormat,clock
    from .plan import cells
    ident=int(p.id.split("_")[-1])
    lab=ident>=498
    east=ident in [497,499]
    p.data["name"]="飞云下水道·"+("中央水样室" if east and lab else "西水样室" if lab else "东泵房" if east else "西泵房")
    theme=PALETTES[{496:5,497:2,498:4,499:3}[ident]]
    p.step[:]=False
    p.encounters[:]=False
    if lab:
        l,t,r,b=6,5,18,14
        x=11
        stuff=[("tank",6,5,3),("work",10,5,2),("tv",12,5,2),("books",16,5,3),
               ("exhibit",7,10,3),("exhibit",16,9,2),("sofa",6,14,3),("leaf",18,14,1)]
        if east:stuff.extend([("stove",14,5,2),("books",18,7,1)])
        else:stuff.extend([("leaf",6,7,1),("chart",14,5,2)])
        extra=cells(11,7,13,7)
        init(p,(12,13),(4,2,21,17),cells(l,t,r,b)|cells(11,15,13,15),
             wall=footprints(stuff)|extra)
        exhibit(p,7,5,"玻璃缸的底部铺着细砂，气泡从底下冒出来。")
        exhibit(p,8,10,"沉降试验　从左到右，瓶底的泥沙越来越少。")
        exhibit(p,17,9,"一排采水瓶。越靠近港口，水样就越清。")
        exhibit(p,11,7,"旧城管网图　四间工作室的灯都是紫色。西廊有出口能通往地面。")
        neighbors(p,{(12,8):("水质研究员","我每天都来这里取样。把水装进瓶子一看，就知道上游有没有下雨。" if east else
                          "再过几个月，桥边的水位又会变。可别在低水位的时候把背包搁在沟底。")})
        p.linking([(11,14),(12,14),(13,14),(12,9),(7,6),(11,6),(17,10),(7,13)])
    else:
        l,t,r,b=1,3,9,10
        x=4
        stuff=[("work",4,3,3),("books",8,3,2),("sofa",2,9,2),("leaf",1,9)]
        pumps_at=[(2,4),(7,6)] if east else [(2,5),(7,5)]
        extra=set().union(*(cells(i,j,i+1,j+1) for i,j in pumps_at))
        init(p,(5,9),(0,0,11,13),cells(l,t,r,b)|cells(4,11,6,11),
             wall=footprints(stuff)|extra)
        exhibit(p,5,3,"检修记录　东边铁桥的护栏已修好。去海港走北廊，沿着黄灯往东。" if east else
                "轮值表　水量大时西闸会关。退水后，两道银色门槛之间的水沟可以直接走过去。")
        for i in (2,3):
            exhibit(p,i,9,"坐在泵房的旧沙发上，脚下传来轻微的振动。")
            p.objects[-1].update(bridge_seat=True,seat_prompt="在泵房里休息一会儿吗？")
        p.linking([(4,10),(5,10),(6,10),(5,4),(2,8),(8,8),(5,7)])
    margins=patch(p,(6,7,9,8),(15,6,18,7)) if lab else patch(p,(1,3,3,6),(7,4,9,7))
    encounters=p.dry&margins
    p.data["physics"]["grass"]=encounters.astype(int).tolist()
    p.data["physics"]["phenomena"]=["".join(r) for r in np.where(encounters,"2","0")]
    def paint(pic):
        d=trim_room(pic,l,t,r,b,theme,floor="quay")
        if lab:
            carpet(d,(11,10,13,14),theme,1)
            clock(d,15*16,t*16-16)
            d.rectangle((176,104,223,127),fill=IRON,outline=INK,width=2)
            for u in (179,200):
                d.rectangle((u,106,u+19,119),fill="#69b9a2" if east else "#8aaac9",outline=LINE)
                d.line([(u+3,114),(u+7,113),(u+10,109),(u+14,116),(u+17,114)],fill=BRIGHT)
        else:
            from .foundry import conduits
            grid=patch(p,*(tuple([i,j,i+1,j+1]) for i,j in pumps_at))
            conduits(pic,grid)
            for i,j in pumps_at:
                u,v=i*16+16,j*16+14
                manifold(d,u,v,i>5)
                d.ellipse((u-12,v-12,u+11,v+11),fill=theme[2],outline=INK,width=2)
                for a in (0,1):
                    d.line((u-9*a,v-9*(1-a),u+9*a,v+9*(1-a)),fill=theme[3],width=2)
                d.ellipse((u-5,v-5,u+5,v+5),fill=BRIGHT,outline=LINE)
                d.line((u,v,u+(3 if east else -3),v-3),fill=INK)
        furnish(d,theme,stuff)
        from .concourse import panel
        if lab:
            sample_rack(d,112,175,5,False)
            sample_rack(d,256,159,3,True)
            panel(d,163,69,26,east)
        else:
            panel(d,67,36,42,not east)
        doormat(d,x,b+1,3,theme)
    p.depth.append(paint)


def alleys(p,left,right,north,south,keys):
    from .quays import distant
    def face(pic):
        z=len(keys)
        a=left*16;b=right*16+16
        t=north*16;last=south*16+16
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,p.w*16,p.h*16),fill="#4e5c71")
        for j in range(-1,5):
            v=j*119+5
            for u,n in [(a-116,j),(b,j+2)]:
                pic.alpha_composite(distant(116,118,keys[n%z]),(u,v))
        w=(b-a)//2
        for j,u in enumerate([a,a+w]):
            pic.alpha_composite(distant(w,110,keys[(j+1)%z]),(u,t-110))
            pic.alpha_composite(distant(w,98,keys[j%z]),(u,last+5))
    def facade(pic):
        top=Image.new("RGBA",pic.size)
        face(top)
        box=(left*16,north*16,right*16+16,south*16+16)
        top.paste(pic.crop(box),box)
        pic.paste("#0e1728",(0,0,p.w*16,p.h*16))
        view=tuple(p.art["camera_bounds"])
        pic.paste(top.crop(view),view)
        d=ImageDraw.Draw(pic)
        for j in range(2):
            a=left*16 if j==0 else right*16+13
            d.rectangle((a,north*16,a+2,south*16+15),fill="#625762")
        d.rectangle((left*16,south*16+16,right*16+15,south*16+19),fill=INK)
    p.depth.append(facade)


def drain_steps(p,x,y):
    # Keep the double arrow on the actual descent tile. A narrow lip
    # continues below the arrow to the rail rather than a false door.
    def draw(pic):
        d=ImageDraw.Draw(pic)
        a=x*16;b=y*16+16
        d.rectangle((a-3,b-2,a+18,b+14),fill=LINE,outline=INK)
        for j,c in enumerate((PALE,METAL,IRON,NIGHT)):
            d.rectangle((a,b+j*3,a+15,b+1+j*3),fill=c)
        for u in (a-3,a+16):
            d.line((u+1,b-1,u+1,b+13),fill=METAL)
            d.line((u,b-1,u+2,b-1),fill=BRIGHT)
    p.depth.append(draw)


@each([],[500])
def courtyard(p):
    from .spokes import grove
    from .quays import medallion
    p.data["name"]="飞云市·楼间花园"
    p.spawn=(9,14)
    p.data["spawn"]=list(p.spawn)
    p.reserved.discard((1,1))
    p.reserved.add(p.spawn)
    yard=patch(p,(2,2,13,15))
    turf=patch(p,(4,5,10,8),(5,4,9,9),(4,6,5,9))
    shade=patch(p,(10,5,11,9),(9,8,10,9))
    mark(turf,False,(6,6,7,7))
    blank=np.zeros_like(yard)
    survey(p,~yard,blank,turf&~shade,shade)
    p.land.fill("lawn")
    p.land[12:16,:]="pavers"
    p.land[2:4,:]="pavers"
    p.path="sandstone"
    p.kerb=("sandstone","pavers")
    p.base="lawn"
    p.art["camera_bounds"]=[0,0,17*16,19*16]
    p.lane(2,(3,4),(3,10),(12,10),(12,3),(3,3),(3,4))
    p.lane(2,(7,10),(7,14),(10,14))
    p.lane(2,(5,5),(5,10))
    p.lane(1,(6,9),(9,9),(9,4))
    p.lane(2,(8,7),(13,7))
    alleys(p,2,13,2,15,["teal","indigo","cream"])
    grove(p,(7,7))
    rail(p,"white",(2,12,5,12),(10,12,13,12))
    rail(p,"iron",(2,15,5,15),(11,15,13,15))
    p.bed("mix",(5,2,10,2))
    p.bed("iris",(2,5,2,10))
    p.bed("rose",(5,11,6,11))
    p.bed("mix",(10,11,12,11))
    fixture(p,"lantern",6,12)
    fixture(p,"lantern",9,12)
    notice(p,11,14,"飞云市的小花园　沿台阶下去，就能回到排水站东廊。")
    neighbors(p,{(3,4):("老训练家","大楼之间竟然藏着一片草地。这里的小家伙能从哪儿钻进来呢？")})
    p.linking([(9,14),(7,11),(4,10),(3,5),(7,3),(12,6),(9,7),(6,9)])
    p.bed("mix",(2,13,4,13),(11,13,13,13))
    drain_steps(p,10,14)
    medallion(p,10,14,"down")


@each([],[501])
def alley(p):
    from .foundry import workshop
    from .coldchain import bin_mask,stow
    from .boulevard import drain
    from .quays import medallion
    p.data["name"]="飞云市·装卸后街"
    p.spawn=(16,27)
    p.data["spawn"]=list(p.spawn)
    p.reserved.discard((13,3))
    p.reserved.add(p.spawn)
    shed=(7,4,6,7,2)
    stocks=[(7,11,5,3,2),(7,14,5,3,1),(7,17,4,3,3),
        (19,10,3,4,0),(19,14,3,2,3),(17,21,5,3,1),
        (19,24,3,2,3),(7,21,3,2,4),(7,27,5,2,0)]
    lane=patch(p,(7,4,21,28))
    blank=np.zeros_like(lane)
    survey(p,~(lane&~bin_mask(p,[shed]+stocks)),blank,blank,blank)
    p.base="pavers"
    p.land.fill("pavers")
    p.path="slate"
    p.kerb=("slate","pavers")
    p.art["camera_bounds"]=[4*16,0,25*16,32*16]
    p.lane(2,(10,20),(14,20),(14,24),(8,24),k="quay")
    p.lane(1,(16,8),(13,8),(13,6),k="quay")
    p.lane(2,(16,7),(19,7),(19,5),k="quay")
    p.lane(2,(9,25),(9,24),k="quay")
    p.lane(2,(16,18),(20,18),k="quay")
    p.lane(2,(16,26),(20,26),k="quay")
    p.road[p.road!=""]="pavers"
    p.lane(3,(16,8),(16,18),(14,18),(14,25),(16,25),(16,28))
    p.square("promenade",(13,4,21,7))
    p.linking([(16,27),(15,22),(9,25),(10,20),(14,18),
               (16,13),(20,18),(16,6),(13,6),(19,6),(17,5)])
    alleys(p,7,21,4,28,["sand","grey","red","indigo"])
    p.depth.append(lambda pic:workshop(pic,*shed))
    stow(p,stocks)
    from .districts import support
    from .plan import cells
    support(p,cells(12,13,13,13))
    p.depth.append(trolley)
    exhibit(p,13,13,"手推车的货签上写着「飞云港」。左边的货箱快要装完了。")
    for q in [(13,4),(21,4),(18,11),(12,16),(11,22),(19,20),(14,28),(18,28)]:
        fixture(p,"lantern",*q)
    rail(p,"iron",(12,28,13,28),(19,28,21,28),(20,9,21,9))
    rail(p,"hedge",(18,4,20,4),(18,8,20,8))
    notice(p,15,28,"排水站西廊入口　下楼便是水样室。要回到飞云港，请沿东廊的黄灯走。")
    p.bed("iris",(20,5,21,7))
    p.bed("rose",(12,26,13,27))
    neighbors(p,{(15,5):("舞者","把货箱当舞台？我可不敢！夜里在这片空地练习，就足够了。"),
        (19,5):("搬运工","搬货要绕过蓝箱子。别把角落里的东西给落下了。")})
    drain(p,(15,10),(18,7),(13,21),(16,24),(16,4),(16,20),(18,25))
    drain_steps(p,16,28)
    medallion(p,16,28,"down")
