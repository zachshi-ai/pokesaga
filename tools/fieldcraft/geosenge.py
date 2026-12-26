"""A ring of old stones. The market, hall of records and entrances sit
outside the changing footprint, even after the ground collapses."""
import math
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .districts import support
from .kalos import (quarter,layout,patch,poly,strip,oval,route,marker,pin,place,signs,rail,
                    resident,woods,front,avenue,outdoor_fixtures,seat,threshold,rise,cave)
from .parfum import connect
from .calanques import menhir,require
from .pavillon import room,rug,furniture,note,doors
from .tiles import speckle
from .plan import cells

connect("10","geosenge",(37,23),(76,100),"up")
connect("geosenge","11",(100,77),(42,61),"right")
threshold("geosenge","zone_342",55,52)
threshold("geosenge","zone_28",86,56)
threshold("geosenge","crystals",76,70)
threshold("crystals","geosenge",76,70,"down")
doors("zone_342",("geosenge",5,10,"down"),("flare_hq",5,3,"up"))


def stone_circle(p,x,y):
    """The core has permanent foundations. Keep circulation on each side
    of any cells newly occupied by cracked masonry or the crystal petals."""
    shape=oval(p,(x-5,y-3,x+5,y+3))
    anchor=(x-7,y-8)
    core={(int(j),int(i)) for i,j in zip(*np.where(shape))}
    support(p,core)
    p.town_views={}
    p.art["monument"]={}
    # Real phase-dependent, per-square collision, including fractured edges.
    for tag in ("stones","weapon","crater"):
        start=anchor
        blockers=[]
        if tag=="weapon":
            blockers=[(x+dx,y+dy)for dx in (-6,6) for dy in (-1,0,1)]
        if tag=="crater":
            blockers=[(x+dx,y+dy) for dx,dy in ((-5,2),(-4,3),(4,3),(5,2),(-5,-2),(4,-3),(5,-2))]
        for a,b in blockers:
            if (a,b) in p.reserved or not p.dry[b,a]:raise ValueError((tag,"blocked approach",a,b))
        im=Image.new("RGBA",(240,208))
        d=ImageDraw.Draw(im)
        u=120;v=136
        def band(a,b,c,edge="#4d524a",shift=0):
            d.ellipse((u-a,v-b+shift,u+a,v+b+shift),fill=c,outline=edge,width=2)
        def faceted(palette,a,b,dx,h):
            edge,shadow,body,light,shine=palette
            tip=(a+dx,b-h)
            left=(a-14+dx*2//3,b-h*3//4)
            right=(a+14+dx*2//3,b-h*3//4)
            knee=a-15,b-h//3
            base=a+1,b-3
            d.polygon([(a-11,b),knee,left,tip,right,(a+14,b-h//3),(a+10,b-1)],fill=shadow,outline=edge,width=2)
            d.polygon([(a-9,b-4),knee,left,tip,(a+dx//3,b-h//2),base],fill=body)
            d.polygon([left,tip,(a+5+dx*2//3,b-h*3//4),knee],fill=light)
            d.polygon([tip,right,(a+dx//2+1,b-h//2)],fill=light)
            d.line([knee,left,tip],fill=shine,width=2)
            d.line((a+2+dx//3,b-h//2,a+4,b-7),fill=edge,width=2)
            d.line((a+4,b-7,a+9,b-4),fill=light,width=2)
        stone=("#444555","#706d68","#9c9584","#c6be99","#e4d9b7")
        crystal=("#4d3675","#72438d","#b560b3","#ee92dc","#fdf5eb")
        glow=("#334569","#417ca6","#5ac7d6","#b3e9ed","#fff9e8")
        if tag!="crater":
            band(85,45,"#706957",shift=3)
            band(85,44,"#aaa284")
            band(79,40,"#67705a",edge="#ddd1a2")
            band(69,35,"#8e9771")
            for i in range(24):
                a=math.tau*i/24;j=round(math.sin(a)*73);k=round(math.cos(a)*38)
                d.ellipse((u+j-3,v+k-2,u+j+2,v+k+1),fill="#ddd5a0" if tag=="stones" else "#95e4e2")
        if tag=="stones":
            for a,b,h in ((-25,-14,55),(20,-13,47),(-54,-1,41),(55,0,35),(0,8,96),(-25,17,40),(28,19,52)):
                faceted(stone,u+a,v+b,a//6,h)
            for dx,dy,h in ((-30,26,3),(35,24,6),(-62,8,5),(8,25,4),(-41,15,5),(49,11,4)):
                j=u+dx;k=v+dy
                d.ellipse((j-h,k-h,j+h,k+h),fill="#578543",outline="#435a39")
                d.arc((j-h+2,k-h,j+h-1,k+h-2),185,345,fill="#add766",width=2)
        elif tag=="weapon":
            for a,b in ((87,44),(96,35)):
                band(a,b,None,edge="#859ee5")
            for i in range(39):
                a=u+speckle(i,u,2)%172-86;b=v-speckle(i,v,0)%125
                d.line((a-2,b,a+2,b),fill="#aff8f0")
                d.line((a,b-2,a,b+2),fill="#f9faf4")
            for dx in (-1,1):
                for k in range(3):
                    j=u+97*dx;b=v-16+k*16
                    d.ellipse((j-7,b-9,j+7,b+5),fill="#76558c",outline="#424a6c")
                    d.line((j-4,b-5,j+3,b),fill="#90d5ed",width=4)
            for a,b,i,h in ((-45,0,-39,69),(43,0,41,69),(-26,5,-29,92),(26,5,29,92)):
                faceted(glow,u+a,v+b,i,h)
            faceted(crystal,u,v-2,0,102)
            for a,b,i,h in ((-39,20,-14,51),(39,20,14,51),(-20,27,-4,65),(20,27,4,65)):
                faceted(crystal,u+a,v+b,i,h)
            faceted(glow,u,v+29,0,75)
            d.polygon([(u,v-57),(u+11,v-46),(u,v-34),(u-11,v-46)],fill="#fafeca",outline="#ffb1db",width=2)
        else:
            for a,b,c in ((85,47,"#bb9570"),(78,44,"#8d6c5a"),(74,37,"#68515a"),
                          (69,34,"#4d4348"),(64,27,"#373546"),(53,21,"#222138")):
                band(a,b,c,edge="#544552",shift=(47-b)//4)
            for i in range(21):
                t=math.tau*i/21
                j=round(u+math.sin(t)*78);k=round(v+math.cos(t)*41)
                tx=round(8*math.sin(t));ty=round(5*math.cos(t))
                d.line((j-tx*2,k-ty*2,j,k,j+tx//2-2,k+ty),fill="#403741",width=3)
            for a,b in blockers:
                i=16*(a-x)+u;j=16*(b-y)+v
                d.polygon([(i-8,j+3),(i-4,j-7),(i+4,j-6),(i+8,j+2),(i+6,j+6),(i-4,j+6)],fill="#a68162",outline=stone[0])
                d.line((i-6,j+2,i-4,j-5,i+3,j-4),fill="#d6be8b",width=2)
        name=p.id+"-"+tag+".png"
        p.town_views[name]=im
        p.art["monument"][tag]=dict(overlay=["res://assets/street_layers/"+name,start[0]*16,start[1]*16],blocked=blockers)
    p.scenic=[[x,y+5,14,13,92 if p.id=="kalos_geosenge" else 80]]
    p.scenic_zoom=1.34


@quarter("geosenge",base="lawn",path="promenade")
def stone_town(p):
    pin(p,spawn=(76,87),meet=[(75,78),(73,77),(78,78)],side8=(64,71),
        stage={"k_korrina_duo":[(95,76),(93,78)],"k_crater_gate":[(58,57),(60,58)]})
    require(p,"zone_342","k_crater_gate",msg="西北的石门紧紧合着。")
    route(p,3,(76,100),(76,72))
    route(p,3,(61,88),(85,88))
    route(p,3,(61,85),(61,88))
    route(p,3,(70,96),(70,94),(85,94),(85,96))
    route(p,3,(60,77),(100,77))
    route(p,3,(66,77),(66,65),(72,59),(84,59),(88,63),(88,77))
    route(p,2,(66,69),(59,69),(55,65),(55,52),k="trail")
    route(p,2,(55,58),(66,58),(71,61),k="trail")
    route(p,2,(62,77),(59,80),(59,83),k="trail")
    route(p,2,(84,77),(88,81),(88,88),(83,88),k="trail")
    route(p,2,(86,56),(86,61))
    p.plaza("promenade",(67,59,85,77))
    p.plaza("pavers",(68,60,84,74))
    p.square("promenade",(73,70,79,75),(66,93,72,97),(82,93,88,97))
    park=oval(p,(60,85,89,98),(74,73,95,93),(56,73,75,91),(55,60,93,82),
              (49,48,68,65),(64,53,86,70),(78,48,94,64))
    park|=patch(p,(66,89,89,97),(57,80,68,89),(69,57,88,68),(51,50,61,65),
                  (98,76,100,78),(75,98,77,100))
    avenue(p,2,park,rim="grove",level=patch(p,(45,44,97,98),(98,76,100,78),(75,99,77,100)))
    for x,y,f,t in ((76,100,"down","10"),(100,77,"right","11"),(76,70,"up","crystals")):
        marker(p,x,y,f,t)
    cave(p,55,52,"zone_342")
    for w in p.warps:
        if w["to"]["map"]=="kalos_crystals":w.update(kalos_label="遗迹观景台")
        if w["to"]["map"]=="kalos_zone_342":w.update(kalos_label="西北石门")
    front(p,"center_geosenge","@clinic",mat="rose")
    front(p,"zone_25","$hotel",mat="slate")
    front(p,"zone_27","$cocoa")
    front(p,"zone_28","$sage")
    stone_circle(p,76,66)
    # The north-west road climbs to a rock door. The outside street
    # around the circle remains clear even when the inner ring changes.
    rise(p,55,61,56,62,4,6,"grass")
    rise(p,75,80,77,81,9,7)
    menhir(p,(71,74,50),(82,74,44),(70,62,47),(83,62,52),(59,54,53),(52,54,47),
           (80,86,51),(73,86,43),(92,68,43),(90,67,50),(60,73,54),(62,74,33))
    rail(p,"white",(73,97,73,98),(79,97,79,98),(87,89,89,89),(91,81,91,85),
         (94,74,97,74),(94,80,97,80))
    rail(p,"fence",(51,57,51,60),(61,57,65,57),(68,54,73,54),(89,58,91,58),(76,53,79,53))
    rail(p,"iron",(68,70,73,70),(79,70,84,70))
    outdoor_fixtures(p,trees=[(65,92),(80,91),(65,81),(86,81),(73,83),(91,93),(91,88),(83,84),(87,74),
                    (94,71),(65,72),(64,67),(58,65),(50,59),(62,55),(81,55),(67,57)],
                    lamps=[(73,94),(79,95),(65,86),(64,79),(72,79),(80,79),(90,76),(84,57),(62,70)],
                    urns=[(67,95),(87,96),(64,85),(83,56)])
    for b in ((62,72,63,74),(71,87,73,87),(79,87,80,87),(83,85,84,86),(81,96,82,97),
              (71,55,74,56),(84,71,85,73),(61,91,64,92),(59,60,63,60)):p.bed("iris",b)
    for b in ((89,63,90,65),(74,73,74,74),(78,73,78,74),(56,70,58,71),(85,79,86,80)):p.bed("rose",b)
    signs(p,(74,97,"石香镇　｜　正北是遗迹观景台。向东走，穿过十一号道路就是镜穴。"),
          (79,71,"巨石遗迹　｜　中央登台，左侧的小路通往西北石门。"),
          (92,76,"１１号道路　往东去镜穴，往西回石香镇。"),
          (57,56,"石门旧址　｜　山路陡峭，夜间请沿石灯原路返回。"))
    seat(p,69,75,"坐在石圈边上，风穿过石缝，像是谁在低声说话。")
    seat(p,89,84,"这张长椅朝着小旅馆的屋顶，窗台上停着一只小箭雀。")
    resident(p,71,89,"gentleman","退休石匠","你看，南边那两块小石头，正对着十号道路上的列石。","right")
    resident(p,85,75,"camper","绘图的少年","从旅馆右边绕上来，比走石阶省力气。","left")
    resident(p,60,59,"scientist","测量助手","测量员住在北边。沿着石圈外侧走，屋顶就在拐角。")
    p.linking([(76,99),(76,94),(70,96),(85,96),(76,89),(76,82),(76,77),(76,71),
               (66,77),(66,69),(55,65),(55,53),(69,60),(86,57),(88,75),(99,77)])
    p.linking([(76,88),(61,86),(62,77),(76,77),(88,81),(88,88),(77,88)])


@quarter("crystals",base="meadow",path="pavers")
def overlook(p):
    pin(p,spawn=(76,69))
    route(p,3,(76,70),(76,67))
    route(p,3,(61,66),(91,66))
    route(p,2,(63,66),(63,57),(68,52),(84,52),(89,57),(89,66))
    p.plaza("pavers",(64,52,88,68))
    p.plaza("promenade",(67,53,85,65))
    p.square("promenade",(73,64,79,66))
    field=oval(p,(57,48,95,69))|patch(p,(74,67,78,69),(76,70,76,70),
                        (59,57,65,66),(87,57,93,66),(66,51,87,55))
    layout(p,field,forest=~field)
    p.land[:]=np.where(p.dry,"lawn",p.land)
    marker(p,76,70,"down","geosenge")
    p.warps[0].update(kalos_label="石香镇")
    stone_circle(p,76,60)
    rise(p,75,67,77,68,8,8)
    menhir(p,*[(i,58,54)for i in (65,67,85,87)],(66,63,52),(86,63,48),
        (71,52,48),(76,52,60),(81,52,46))
    rail(p,"iron",(66,55,69,55),(83,55,86,55),(61,58,61,62),(91,58,91,62))
    signs(p,(79,65,"从北向南看，列石排成一个圆。石头的影子指向中央。"),
        (64,60,"风化记录　｜　岩石最早受风的一面有细小凹纹。"),
        (88,60,"测量记录　｜　石圈正中有很深的缝隙，下面似乎有东西。"))
    outdoor_fixtures(p,trees=[(61,56),(68,51),(73,50),(80,50),(91,56)],lamps=[(70,66),(82,66)])
    seat(p,62,64,"伙伴们望着古老的列石安静了下来。")
    seat(p,90,64,"四周很安静，连花瓣掉落的声音都能听见。")
    for b in ((64,61,64,64),(88,61,88,64),(75,53,77,53),(73,64,74,64),(78,64,79,64)):
        p.bed("iris",b)
    resident(p,81,65,"hiker","向导","绕外圈走一遍，往北有三块高低不一的立石。往南下台阶就回镇上了。","left")
    p.linking([(76,69),(76,65),(63,65),(63,57),(68,52),(76,53),(86,53),(89,58),(89,66),(76,65)])


@quarter("zone_342",kind="inside")
def passage(p):
    pin(p,spawn=(5,9))
    room(p,(3,3,7,6),(2,6,8,9),(5,10,5,10),tone=0,floor="slate",zoom=1.95)
    rug(p,(4,4,6,9),tone=0)
    furniture(p,("pier",3,4),("pier",7,4),("work",2,6,2),("work",7,6,2))
    note(p,2,6,"指示灯从红色变成了绿色。再往前就是秘密基地。")
