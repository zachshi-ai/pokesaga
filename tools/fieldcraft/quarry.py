"""Twist Mountain. The open cut and three collections of mine tunnels
share a small set of sign colours. A winter snow ramp is a shortcut, not
a prerequisite for reaching the upper lift or the eastern pocket.
"""
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np

from .ascent import mouth,cairn,shrub
from .districts import district,notice,rail,local,reopen,support,pickups
from .east_unova import neighbors
from .foothills import uplands
from .habitation import each,init,exhibit,trim_room,PALETTES,carpet,furnish,footprints,doormat
from .karst import snug,steps,stair,daylight,lip,chamber,rim,BEDROCK
from .native import coords
from .pastures import patch
from .plan import cells
from .promenades import stairs
from .relic import trails,start,entry,marker
from .tiles import speckle,surface

INK="#392d3a"
OAK="#684236"
WOOD="#965f40"
BEECH="#d39556"
GOLD="#ffcf60"
LIGHT="#fff1c3"
STEEL="#51516a"
GREY="#9ba2ad"
BLUE="#426987"
ICING="#c5e4e8"
BEDROCK["ochre"]=("#8f5c4b","#794337","#85463b","#ac6141","#be7f54","#f0ba73","#d8ae79","#bb8867","#edc583")
COLORS={200:"#fdaf52",201:"#81dc88",202:"#63d9ea",203:"#bfdafe",204:"#f98578",509:"#bd8adb",508:"#f19855"}


def cases(d,x,y,n=1):
    u=x*16;v=y*16
    for i in range(n):
        a=u+i*16
        d.rectangle((a,v-2,a+15,v+14),fill=WOOD,outline=INK)
        d.rectangle((a+2,v,a+13,v+11),outline=OAK)
        d.line((a+1,v-1,a+14,v-1),fill=LIGHT,width=2)
        for j in [2,7,12]:d.line((a+j,v+2,a+j,v+10),fill=BEECH)
        d.line((a+13,v+1,a+2,v+11),fill=OAK,width=3)
        d.line((a+13,v,a+2,v+10),fill=GOLD)


@district("bw b2","twist")
def slope(p):
    start(p,(15,30))
    p.data["name"]="罗斯山·西南登山口"
    rock=patch(p,(0,0,31,16),(9,17,11,17),(17,17,29,19),(0,26,11,31))
    water=np.zeros_like(p.dry)
    uplands(p,p.dry.copy(),water,water,water,rock)
    p.lane(3,(15,31),(15,21),(14,19),(14,15),(22,15))
    p.lane(2,(22,15),(22,11),(12,11))
    p.square("trail",(12,30,19,31),(13,22,16,24),(12,10,12,10),(10,11,23,12))
    p.lane(2,(16,23),(21,23),(21,21))
    stairs(p,22,23,12,14)
    p.bed("iris",(12,25,13,26),(10,21,11,22),(18,27,19,28),(16,17,16,18),(19,20,21,20))
    rail(p,"fence",(16,16,20,16))
    support(p,{(10,24),(11,24),(19,26)})
    notice(p,17,25,"过山要走矿道。橙色路标指向外环，绿标是中层，蓝标通往坑底和雪花市。")
    def porch(pic):
        d=ImageDraw.Draw(pic)
        mouth(pic,12,10)
        cairn(d,12*16+3,16*16+5)
        cases(d,10,24,2)
        for x,y in [(11,20),(19,26),(24,22),(21,19)]:shrub(d,x,y)
    p.depth.append(porch)
    p.linking([(15,31),(14,23),(22,21),(15,16),(22,15),(22,11),(12,11)])


def circuit(p):
    """Walk the approaches in *each* sector of a split mine. Don't
    connect adjacent rooms in the matrix across a pit or a port."""
    floor=p.dry.copy()
    occupied=set(p.guests)|pickups(p.data)
    occupied|={tuple(n["at"])for n in p.data["unova_cast"] if len(n.get("at",[]))==2}
    for w in p.warps:
        if w["trigger"]=="step":
            x,y=w["at"]
            floor[y,x]=False
    labs,n=ndimage.label(floor)
    p.road[p.dry]="cave"
    for j in range(1,n+1):
        area=coords(labs==j)
        if len(area)<2:continue
        access=sorted(area&p.arrivals)
        # Fixed trainer banks can stand on a narrow path. Give priority
        # to their talk squares when selecting remote endpoints.
        available=area-occupied
        if not available:continue
        points=list(q for q in access if q in available)
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            end=min(available,key=lambda q:(q[0]*dx+q[1]*dy,q[1],q[0]))
            if not points or min(abs(a-end[0])+abs(b-end[1])for a,b in points)>3:points.append(end)
        if len(points)>1:p.linking(points)


SLOPE=[(16,46,20,47),(23,43,23,46),(22,43,22,43)]
THAW=[[15,47],[23,42],[22,42]]


def timber(pic,l,t,r,b,horizontal):
    d=ImageDraw.Draw(pic)
    a=l*16;c=(r+1)*16-1
    u=t*16;v=(b+1)*16-1
    def rect(x,y,x1,y1,**kw):d.rectangle((x,y,x1,y1)if horizontal else(y,x,y1,x1),**kw)
    if not horizontal:a,c,u,v=u,v,a,c
    for x in range(a,c+1,8):
        z=speckle(x,u,12)
        rect(x,u,x+7,v,fill="#bf8760" if z%3 else "#ac7655",outline=OAK)
        rect(x+1,u+1,x+2,v-1,fill="#efc082")
        rect(x+4,u+4,x+4,u+8+z%8,fill="#986446")
        for y in [u+2,v-2]:
            rect(x+3,y,x+4,y+1,fill=INK)


def railbeam(d,l,t,r,b):
    horizontal=t==b
    a,c=(l*16,r*16+15)if horizontal else(t*16,b*16+15)
    u=(t if horizontal else l)*16+9
    def rect(x,y,x1,y1,**kw):d.rectangle((x,y,x1,y1) if horizontal else (y,x,y1,x1),**kw)
    rect(a,u-4,c,u+4,fill=INK)
    rect(a,u-3,c,u+1,fill=WOOD)
    rect(a,u-3,c,u-2,fill="#f1c38d")
    for x in range(a+5,c,16):
        rect(x-3,u-7,x+3,u+6,fill=BEECH,outline=INK)
        rect(x-2,u-6,x+2,u-3,fill=LIGHT,outline=OAK)


def bucket(d,x,y,face):
    # The tracked machines sit entirely on the two wide banks, away
    # from the central loop. Their booms point into the spoil piles.
    u=x*16+8;v=y*16+8
    def pts(*q):return [(u+a*face,v+b)for a,b in q]
    def box(a,b,c,e,fill,edge=INK):
        if face<0:a,c=-c,-a
        d.rectangle((u+a,v+b,u+c,v+e),fill=fill,outline=edge)
    d.ellipse((u-27,v-7,u+26,v+9),fill="#774c41")
    for b in [-6,2]:
        box(-22,b,21,b+7,STEEL)
        for k in range(-18,19,6):
            z=u+face*k
            d.ellipse((z-2,v+b+1,z+2,v+b+5),fill=GREY,outline=INK)
    box(-21,-21,16,-5,GOLD)
    box(-20,-21,-1,-17,LIGHT,OAK)
    for i in range(-17,-7,3):box(i,-16,i,-11,WOOD)
    box(-5,-37,16,-12,BEECH)
    box(-3,-34,14,-16,BLUE)
    box(-2,-32,6,-26,"#89ccce",BLUE)
    box(8,-32,13,-26,"#89ccce",BLUE)
    box(-7,-39,18,-34,GOLD)
    arm=pts((8,-10),(29,-45),(47,-20))
    for c,width in [(INK,9),(BEECH,7),(GOLD,4)]:d.line(arm,fill=c,width=width,joint="curve")
    d.polygon(pts((44,-23),(55,-21),(54,-11),(38,-11),(43,-15)),fill=STEEL,outline=INK)
    for a,b in arm:
        d.ellipse((a-3,b-3,a+3,b+3),fill=GREY,outline=INK)
        d.point((a,b),fill=INK)


def direction(p,w):
    x,y=w["at"]
    # Return entrances in these tunnels are set exactly one step in.
    for dx,dy,face in ((0,1,"up"),(0,-1,"down"),(1,0,"left"),(-1,0,"right")):
        if (x+dx,y+dy)in p.arrivals:return face
    for dx,dy,face in ((0,1,"up"),(0,-1,"down"),(1,0,"left"),(-1,0,"right")):
        if p.dry[y+dy,x+dx]:return face
    raise ValueError((p.id,"sealed opening",x,y))


def lamp(d,x,y,c):
    d.rectangle((x-3,y-2,x+3,y+5),fill=STEEL,outline=INK)
    d.rectangle((x-4,y-6,x+4,y+1),fill=c,outline=INK)
    d.line((x-3,y-5,x+2,y-5),fill=LIGHT,width=2)


def open_portal(pic,p,w,theme=0):
    x,y=w["at"]
    to=w["to"]["map"].split("_")[-1]
    tint=COLORS.get(int(to)if to.isnumeric() else 0,COLORS.get(theme,LIGHT))
    d=ImageDraw.Draw(pic)
    face=direction(p,w)
    u=x*16+8;v=y*16+7
    if face=="up" and not p.dry[y-1,x] and not p.dry[y-2,x]:
        mouth(pic,x,y,hue="#c49772")
        d.line((u-12,v-21,u+12,v-21),fill=INK,width=5)
        d.line((u-11,v-21,u+11,v-21),fill=tint,width=3)
        lamp(d,u,v-21,tint)
    else:
        entry(d,x,y,face,stone="#ce9768",glow=tint)
        if face in ("left","right"):lamp(d,u+(-14 if face=="left" else 14),v-9,tint)
        else:lamp(d,u-10,v+(12 if face=="down" else -12),tint)


def work_hut(pic,x,y):
    d=ImageDraw.Draw(pic)
    u=x*16+8;v=y*16+10
    d.rounded_rectangle((u-34,v-9,u+30,v+1),3,fill=OAK)
    d.rectangle((u-29,v-32,u+27,v-2),fill="#c4ac91",outline=INK,width=2)
    for a in range(-24,27,4):
        d.line((u+a,v-26,u+a,v-4),fill="#aa8f75",width=2)
    for a in [u-18,u+17]:
        d.rectangle((a-6,v-19,a+6,v-9),fill=STEEL,outline=INK)
        d.rectangle((a-4,v-18,a+3,v-15),fill=ICING)
        d.line((a,v-17,a,v-10),fill=GREY)
        d.line((a-6,v-8,a+6,v-8),fill=LIGHT)
    d.rectangle((u-8,v-21,u+8,v+1),fill=OAK,outline=INK)
    d.rectangle((u-6,v-19,u+6,v),fill="#312b39")
    d.rectangle((u-10,v-1,u+10,v+4),fill=GREY,outline=INK)
    for i in range(5):
        r=i+28
        z=v-45+i*4
        d.rectangle((u-r,z,u+r,z+4),fill=BLUE,outline=INK)
        d.line((u-r+1,z+1,u+r-1,z+1),fill="#699eb6")
    d.rectangle((u-8,v-32,u+8,v-22),fill=LIGHT,outline=INK)
    d.line((u-4,v-27,u+4,v-27),fill="#d4655d",width=3)
    d.line((u,v-31,u,v-24),fill="#d4655d",width=3)


BEDROCK["iced_cut"]=("#9a9593","#725f58","#78665b","#947767","#ae9582","#c2c9ce","#d8e0dd","#a4c2ce","#ecf4f6")


def terrace(pic,p,winter=False):
    rim(pic,p,"iced_cut" if winter else "ochre")
    d=ImageDraw.Draw(pic)
    # Large unexcavated shelves have a sunlit top. The original cross
    # section remains on the first three rows facing each passage.
    levels=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    scree(pic,p,levels,winter)
    # No patches of earth under a wooden turn. Continue each tread
    # up to its true wall; keep the lower work yard mineral all the way.
    lab,_=ndimage.label(p.dry)
    deck=p.dry&(lab!=lab[31,33])
    for x,y in sorted(coords(deck)):
        pic.paste(surface("plank",speckle(x,y,127)%6),(x*16,y*16))
    # Steel yellow, teal and blue landing lights identify the course,
    # not a random colour on every branch.
    for band in [(14,12,39,13),(38,9,44,10),(18,16,29,17),(28,20,34,21),
                 (15,22,19,23),(11,18,15,19),(8,24,12,25),(8,37,12,38),
                 (17,52,40,53),(21,47,36,48),(35,44,45,45),(22,41,32,42),
                 (44,38,51,39),(50,46,54,47),(47,21,51,22),(50,24,54,25),
                 (47,28,50,29),(42,29,46,30)]:
        l,t,r,b=band
        if p.dry[t:b+1,l:r+1].all():timber(pic,*band,True)
    for band in [(8,25,9,37),(11,18,12,24),(11,38,12,43),(14,13,15,18),
                 (14,43,15,50),(17,49,18,52),(39,44,40,52),(15,24,16,29),
                 (18,18,19,21),(28,18,29,19),(47,22,48,28),(53,25,54,42),(44,38,45,44),
                 (18,39,19,45),(15,33,16,39),(42,30,43,35),(50,35,51,38)]:
        l,t,r,b=band
        if p.dry[t:b+1,l:r+1].all():timber(pic,*band,False)
    for side in [(21,11,33,11),(22,14,33,14),(7,26,7,36),(12,20,12,20),
                 (19,54,31,54),(34,54,38,54),(55,26,55,36),(49,23,49,27),
                 (38,34,38,36),(28,46,33,46),(43,43,43,43)]:
        l,t,r,b=side
        if p.fixed[t:b+1,l:r+1].all():railbeam(d,*side)
    # Two recessed work faces leave the travelled ring unobstructed.
    machines=Image.new("RGBA",pic.size)
    for x,y,way in [(27,35,1),(37,40,-1)]:
        bucket(ImageDraw.Draw(machines),x,y,way)
    body=np.asarray(machines)[:,:,3].reshape(p.h,16,p.w,16).any(axis=(1,3))
    if (body&p.dry).any():raise ValueError((p.id,"machine clips walking route"))
    pic.alpha_composite(machines)
    work_hut(pic,21,30)
    for x,y,num in [(22,39,2),(39,29,2),(52,44,2),(41,16,1)]:
        if p.fixed[y,x:x+num].all():cases(d,x,y,num)
    for w in p.warps:
        if w["trigger"]!="step":lip(d,*w["at"],w["trigger"])
        elif w["at"]!=[21,30]:open_portal(pic,p,w)


@each([199])
def open_cut(p):
    p.data["name"]="罗斯山·露天矿坑"
    start(p,(14,47))
    reopen(p,(21,12,24,13),(31,12,33,13),(47,23,48,27))
    support(p,{(50,18),(52,19),(58,47)})
    p.data["street_disjoint"]=True
    p.art["field_framing"]={"zoom":1.5}
    p.art["quarry"]=True
    p.data["unova_drifts"]={"steps":SLOPE,"landings":THAW,
        "layers":[["res://assets/street_layers/"+p.id+"-snow.png",0,0]]}
    for rect,spot in zip(SLOPE,THAW):
        assert all(p.fixed[y,x]for x,y in cells(*rect)) and p.dry[spot[1],spot[0]]
    circuit(p)
    snug(p)
    p.depth.append(lambda pic:terrace(pic,p))
    marker(p,13,46,"认准洞顶的灯。橙灯通外环，绿灯通中层，蓝灯通坑底。去雪花市往北走高架，积雪时也能沿脚印直接下到坑底。")
    marker(p,32,51,"想拿补给就先往右走到栈道尽头。脚下的橙灯洞通东坡，进去后右边的小岔口通往采样台。")
    marker(p,19,11,"往右过木桥，再往北。穿过橙灯矿道，转入绿灯的中层，往东跳下台阶可到雪花市。")
    marker(p,49,17,"向南经过护栏是落差台。向西跳进坑底前，可以先向南沿支索走到东边的储藏洞。")
    marker(p,26,36,"冰岩矿洞 · 进南边的洞，沿着蓝色灯光走。休息所在西北边的木屋。")
    neighbors(p,{(15,43):("测量员","栈道围着矿坑转了一圈。顺着这条道往北走，过长桥就能看见橙灯。")})


def snow(p,layer):
    snow=Image.new("RGBA",layer.size)
    from .relic import tablet
    terrace(snow,p,True)
    d=ImageDraw.Draw(snow)
    for o in p.objects:
        if o.get("street_notice",False):tablet(d,*o["at"])
    # Broad scalloped caps above the terrace breaks. Don't scatter
    # mounds on machinery or on door sills.
    for l,r,y in [(14,20,11),(2,12,16),(21,35,8),(45,56,14),(46,54,32),
                  (24,36,39),(10,15,41),(21,32,50),(30,41,24),(39,47,19)]:
        for i in range(l*16,r*16,7):
            x=i//16
            if p.dry[y,x] or (x,y+1) in p.ports:continue
            h=y*16+4+speckle(i,y,3)%4
            d.ellipse((i-6,h-3,i+7,h+2),fill="#95adbf")
            d.ellipse((i-6,h-5,i+7,h),fill="#ebf5fb")
    for a,b,c,e in SLOPE:
        d.rectangle((a*16,b*16,c*16+15,e*16+15),fill="#d6e9ef")
    for path in [[(248,751),(272,751),(334,751),(374,749)],[(369,749),(367,718),(367,687),(371,678)]]:
        for c,w in [("#f5fcff",26),("#cce4ed",20),("#deeff5",15)]:d.line(path,fill=c,width=w,joint="curve")
    for i in range(21):
        x,y=(249+i*9,750+(i%2)*4) if i<14 else (367+(i%2)*4,744-(i-14)*10)
        d.rectangle((x-2,y-1,x+1,y+1),fill="#8aa9be")
        d.line((x-1,y+2,x+1,y+2),fill="#f9ffff")
    return snow


@each([200,201,202])
def mine(p):
    n=int(p.id.split("_")[-1])
    p.data["name"]="罗斯山·"+{200:"外环矿道",201:"中层矿道",202:"坑底矿道"}[n]
    p.data["street_disjoint"]=True
    p.art["field_framing"]={"zoom":1.62}
    start(p,{200:(4,60),201:(28,59),202:(50,28)}[n])
    circuit(p)
    kind={200:"shale",201:"iron",202:"limestone"}[n]
    snug(p)
    def tunnel(pic):
        rim(pic,p,kind)
        d=ImageDraw.Draw(pic)
        for w in p.warps:
            if w["trigger"]!="step":lip(d,*w["at"],w["trigger"])
            else:open_portal(pic,p,w,n)
    p.depth.append(tunnel)
    if n==200:
        marker(p,6,59,"西南登山口。右侧通往露天矿坑。向北走高架，过长桥后的橙灯指向老矿区。")
        marker(p,38,52,"外环 · 从东南角的分叉往北走，可到东坡。南边的小口是采样平台。")
    elif n==201:
        marker(p,50,22,"这里的石坎只能往东跳。顺着东侧的细长通道向北，走蓝灯矿道就能到雪花市。")
        marker(p,24,44,"向左绕过弯道进入横廊，东端的出口通往中层栈道。")
    else:
        marker(p,59,16,"东面出口 · 雪花市。南面通往矿坑，西北面通往中层矿道。")
        neighbors(p,{(5,50):("矿工","顺着这条走廊，前面就是结冰的岩石。穿过废矿坑常能感觉到凉风。")})


def floe(d,x,y):
    u=x*16+8;v=y*16+5
    d.ellipse((u-24,v-10,u+24,v+18),fill="#456282")
    d.polygon([(u-22,v+6),(u-14,v-21),(u+3,v-28),(u+18,v-15),(u+22,v+5),
               (u+7,v+16),(u-12,v+14)],fill="#53a4cd",outline=INK)
    d.polygon([(u-21,v+6),(u-13,v-20),(u+2,v-27),(u-10,v-7),(u-8,v+10)],fill="#b4e4ee")
    d.polygon([(u-8,v-6),(u+2,v-26),(u+17,v-14),(u+13,v-3)],fill="#79d8eb")
    d.polygon([(u+17,v-14),(u+21,v+4),(u+7,v+13),(u+13,v-3)],fill="#5188c0")
    for k in [-4,3]:d.line((u+k,v+6,u+k+8,v-11),fill="#d4f7f8",width=2)
    d.line((u-21,v+6,u-13,v-20,u+2,v-27,u+16,v-16),fill="#f6ffff",width=3)
    for a,b in [(u-11,v-16),(u+12,v-7),(u-6,v+2)]:
        d.line((a-3,b,a+3,b),fill="white")
        d.line((a,b-3,a,b+3),fill="white")


@each([203])
def freezer(p):
    p.data["name"]="罗斯山·冰岩矿洞"
    p.data["field_evolution"]="ice"
    start(p,(7,25))
    circuit(p)
    def stone(pic):
        d=ImageDraw.Draw(pic)
        floe(d,13,12)
        if p.region=="b2":mouth(pic,13,5,hue=ICING)
    chamber(p,"glacier",{},callback=stone)
    for point in [(12,12),(14,12),(13,13),(13,11)]:
        exhibit(p,*point,"这块岩石散发着刺骨的寒气。伊布在这间矿洞里升级，会受到冰岩的影响。")
    if p.region=="b2":
        marker(p,16,20,"北口通往巨像之间。记得带上会怪力的伙伴。东南口可以回到菊老大之路。")


@each([],[509])
def vault(p):
    p.data["name"]="罗斯山·巨像之间"
    p.data["street_disjoint"]=True
    start(p,(15,28))
    p.art["field_framing"]={"zoom":1.52}
    trails(p,[(15,28),(14,27),(10,27),(8,20)],[(16,27),(14,26),(14,23)])
    chamber(p,"slate",{},callback=shrine)
    for x,y,material in [(11,4,"岩石"),(15,1,"寒冰"),(19,4,"精钢")]:
        exhibit(p,x,y,"祭坛上刻着"+material+"的纹样。集齐三位守护者，才能唤醒沉睡的巨人。")
    marker(p,17,27,"巨石只要推入凹槽的一角，就可以垫平整块石板。离开后，填平的通道会保留。")


@each([204])
def hut(p):
    p.data["name"]="罗斯山·矿工休息所"
    theme=PALETTES[1]
    group=[("leaf",1,2,1),("books",3,2,3),("bed",1,4),("bed",6,4),("tea",1,7,2),
           ("leaf",7,8,1)]
    init(p,(4,8),(0,0,9,12),cells(1,2,7,9)|cells(3,10,5,10),wall=footprints(group),
         anchors=[(4,5),(3,5),(5,5),(2,6),(6,7),(5,9)])
    local(p,3,6,"值班员","矿坑里冷，先在暖气边歇一会儿吧。",64)
    p.npcs[-1]["road_service"]="mine"
    exhibit(p,4,2,"交班记录。沿坑底绕到东北角，走蓝灯洞就能去雪花市。冰岩矿洞在南边。")
    def cabin(pic):
        d=trim_room(pic,1,2,7,9,theme,windows=[(1,2),(6,2)])
        carpet(d,(3,5,5,8),theme,1)
        furnish(d,theme,group)
        # Wall radiator between the bookcase and the western bed.
        d.rectangle((18,38,31,48),fill="#a67453",outline=INK)
        for u in range(20,31,3):
            d.line((u,39,u,46),fill="#e6bd84",width=2)
            d.point((u,40),fill="#fff0c1")
        doormat(d,3,10,3,theme)
    p.depth.append(cabin)
    p.linking([(3,9),(4,7),(4,3),(6,6),(5,9)])



def scree(pic,p,levels,winter):
    # Wind-scoured lips on the two sides of the cut. The contour hugs
    # the hard wall, including inside corners, rather than a tile grid.
    from .sandstone import boulder
    u=p.w*16
    v=p.h*16
    shelf=levels>2
    alt=Image.new("RGBA",(u,v))
    d=ImageDraw.Draw(alt)
    rock,light,shadow,face=(("#c6d4dc","#edf6fa","#8498aa","#9baeb7") if winter else
                             ("#d99768","#ffca8d","#ac6850","#c57d51"))
    for y in range(p.h):
        for x in range(p.w):
            if not shelf[y,x]:continue
            a=x*16;b=y*16
            seed=speckle(x,y,111)
            d.rectangle((a,b,a+15,b+15),fill=rock)
            if seed%5==0:
                t=a+2+seed%6
                j=b+3+(seed>>8)%10
                d.line((t,j,t+4,j),fill=face)
                d.line((t+1,j+1,t+6,j+1),fill=light)
                d.point((t+6,j-2),fill=shadow)
    # Merge each outcrop with its neighbours. Erode to a rounded,
    # two-pixel rim then add one row of shadow below south edges.
    distance=ndimage.gaussian_filter(shelf.repeat(16,0).repeat(16,1).astype(float),5.)
    cover=distance>.5
    edge=ndimage.binary_erosion(cover,iterations=2,border_value=1)
    for mask,col in [(cover&~edge,shadow),(edge&~ndimage.binary_erosion(edge,border_value=1),light),
                     (edge&~np.roll(cover,-4,axis=0),face)]:
        alt.paste(col,(0,0,u,v),Image.fromarray(mask))
    for x,y in sorted(coords(levels>=4),key=lambda q:(q[1],q[0])):
        z=speckle(x//3,y//2,114)
        seed=speckle(x,y,37)
        if z%5!=0 or seed%4==0:continue
        a=x*16+6+seed%6;b=y*16+10+seed%7
        if not winter and z%3==0:
            shrub(d,x,y)
        else:
            if winter:
                d.ellipse((a-8,b-5,a+9,b),fill="#adc0cd")
                for dx,dy,h in [(2,-2,6),(-4,0,4)]:
                    i=a+dx;j=b+dy
                    d.polygon([(i-h,j-2),(i-h+1,j-h),(i+1,j-h-4),(i+h,j-h),(i+h,j-2),(i,j)],
                              fill="#9aadc0",outline="#75859c")
                    d.line((i-h+1,j-h,i+1,j-h-3,i+h-1,j-h+1),fill=light,width=3)
                    d.line((i-1,j-2,i+2,j-h+1),fill="#c4d3de")
            else:boulder(d,a,b,seed)
    pic.paste(alt,(0,0),Image.fromarray(cover))



def shrine(pic):
    d=ImageDraw.Draw(pic)
    slate="#413848"
    pale="#d5c3ac"
    bronze="#906047"
    # An unbroken, walkable inlay under the giant's feet. Three
    # differently shaped seals can be inspected from the inner court.
    for rad,c in [(34,slate),(32,pale),(31,bronze),(26,slate),(23,pale),(21,bronze),(20,"#a59893")]:
        d.ellipse((232-rad,90-rad//2,232+rad,90+rad//2),fill=c)
    for a,b in [(-27,0),(27,0),(-19,10),(19,10),(-19,-10),(19,-10),(0,14),(0,-14)]:
        u=232+a;v=90+b
        d.polygon([(u-3,v),(u,v-2),(u+3,v),(u,v+2)],fill=LIGHT)
    for u,v,c,shape in [(184,79,"#ff9553",0),(248,31,"#89e7ef",1),(312,79,"#bcc7eb",2)]:
        for r,tone in [(10,INK),(9,slate),(8,"#746878")]:
            d.rectangle((u-r,v-30,u+r,v-2),fill=tone)
        for y in [v-30,v-6]:
            d.rectangle((u-13,y,u+13,y+5),fill="#69586b",outline=INK)
            d.line((u-11,y+1,u+11,y+1),fill=pale)
        d.rectangle((u-6,v-23,u+6,v-8),fill=slate,outline=bronze)
        for x,y in [[(0,-3),(-3,0),(3,0),(-3,3),(0,3),(3,3)],
                    [(0,-5),(-3,-2),(0,0),(3,-2),(-3,3),(3,3),(0,5)],
                    [(-3,-4),(3,-4),(-3,0),(0,0),(3,0),(-3,4),(3,4)]][shape]:
            d.rectangle((u+x-1,v-16+y,u+x+1,v-15+y),fill=c)
            d.point((u+x,v-16+y),fill="white")
