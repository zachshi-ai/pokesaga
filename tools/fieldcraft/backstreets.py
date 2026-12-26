"""Four inhabited courtyards behind open street arches."""
from PIL import ImageDraw
from scipy import ndimage
from .plan import cells
from .districts import support
from .kalos import (quarter,pin,patch,strip,route,layout,resident,threshold,
                    marker,signs,seat,rail,place,outdoor_fixtures)
from .arrondissements import S,N,E,skyline
from .mansard import blind,EDGE,IVORY,GOLD


def awning(p,x,y,hot):
    support(p,cells(x-2,y,x+2,y))
    def stall(pic):
        d=ImageDraw.Draw(pic)
        l=x*16-30;b=y*16+15
        d.rounded_rectangle((l,b-5,l+76,b),radius=2,fill="#76645b")
        for j in [1,71]:
            d.rectangle((l+j,b-38,l+j+3,b),fill="#a8634a",outline=EDGE)
        d.rectangle((l+3,b-12,l+72,b-2),fill="#9d614c",outline=EDGE)
        d.rectangle((l+4,b-14,l+71,b-8),fill="#ffe4a4",outline=EDGE)
        for j in range(5):
            u=l+9+13*j
            if hot:
                d.ellipse((u-3,b-19,u+7,b-12),fill="#b9663c",outline=EDGE)
                d.ellipse((u-2,b-19,u+6,b-14),fill="#f6bd5e")
                d.line((u,b-15,u+2,b-19),fill=IVORY)
                d.line((u+3,b-15,u+5,b-19),fill=IVORY)
            else:
                d.rectangle((u-1,b-20,u+5,b-13),fill=IVORY,outline=EDGE)
                d.line((u,b-19,u+4,b-19),fill="#9e5f46")
                d.rectangle((u+5,b-18,u+7,b-15),outline=EDGE)
        for j in range(9):
            u=l-2+9*j
            color=("#ca6341" if hot else "#478984") if j%2==0 else IVORY
            d.polygon([(u+4,b-46),(u+12,b-46),(u+8,b-31),(u,b-31)],fill=color)
            d.rounded_rectangle((u,b-32,u+9,b-26),radius=2,fill=color,outline=EDGE)
        d.line((l+2,b-46,l+82,b-46),fill=EDGE,width=2)
        d.line((l-2,b-31,l+79,b-31),fill=EDGE)
    p.feature(stall)


for mid,outside in (("lumiose_galettes",S),("zone_153",N),("zone_154",N),("zone_155",E)):
    threshold(mid,outside,29,55,"down")



def hanging(p,x,y):
    support(p,cells(x,y,x+4,y))
    def laundry(pic):
        d=ImageDraw.Draw(pic)
        l=x*16;t=y*16
        for i in [3,76]:
            d.rectangle((l+i-2,t-20,l+i+2,t+10),fill="#c1865e",outline=EDGE)
            d.line((l+i-1,t-19,l+i-1,t+9),fill=GOLD)
            d.ellipse((l+i-4,t+8,l+i+4,t+14),fill="#a58872",outline=EDGE)
        d.line((l+3,t-17,l+39,t-13,l+76,t-17),fill=EDGE)
        for i,color in enumerate(["#ffffea","#7ab4ce","#ea9180","#ecddba"]):
            u=l+9+i*16;v=t-16+int(i in (1,2))*2
            if i%2==0:d.rectangle((u,v,u+12,v+18),fill=color,outline=EDGE)
            else:d.polygon([(u+2,v),(u+10,v),(u+14,v+3),(u+14,v+8),(u+11,v+7),
                    (u+11,v+16),(u+2,v+16),(u+2,v+7),(u-1,v+8),(u-1,v+3)],fill=color,outline=EDGE)
            d.line((u+3,v+1,u+10,v+1),fill=IVORY)
            for j in [2,10]:d.line((u+j,v-2,u+j,v+1),fill="#935541",width=2)
    p.feature(laundry)


def crates(p,x,y,k=2):
    support(p,cells(x,y,x+k-1,y))
    def stack(pic):
        d=ImageDraw.Draw(pic)
        for j in range(k):
            for level in range(1+int(j==0 and k>1)):
                l=x*16+j*16;b=y*16+15-12*level
                d.rectangle((l,b-15,l+15,b),fill="#99624c",outline=EDGE)
                d.rectangle((l+1,b-14,l+14,b-12),fill="#ddb875")
                d.rectangle((l+1,b-10,l+14,b-1),outline="#d2924d")
                d.line((l+3,b-2,l+12,b-10),fill="#e7ae64",width=2)
                d.line((l+12,b-2,l+3,b-10),fill="#cf924f",width=2)
                if level%2:d.rectangle((l+9,b-9,l+13,b-6),fill=IVORY)
    p.feature(stack)


def stepstones(p,x,y):
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for j,off in enumerate(((0,),(-1,1),(0,),(0,),(-1,1),(0,))):
            for i in off:
                a=16*x+8*i;b=16*y-j*13
                d.rectangle((a+1,b,a+15,b+13),outline=IVORY,width=1)
                c="#de8371" if i==0 else "#8cc8b5"
                d.ellipse((a+5,b+4,a+10,b+9),fill=c,outline=IVORY)
    p.feature(paint)


def alley(p,floor,points,*courts):
    paved=strip(p,4,*points)|patch(p,*courts)
    ground=ndimage.binary_dilation(paved,iterations=1)
    ground&=~patch(p,(0,55,58,69))
    ground[55,28:31]=True
    green=~ground
    layout(p,ground,forest=green)
    skyline(p,green)
    p.road[paved&ground]=floor
    p.road[strip(p,2,*points)&ground]="promenade"
    p.square("promenade",(28,53,30,55))
    warp=p.warps[0]
    warp["trigger"]="step"
    warp["kalos_label"]={S:"南侧大道",N:"北侧大道",E:"车站大道"}[warp["to"]["map"][6:]]
    marker(p,29,55,"down")
    p.art["field_framing"]={"zoom":1.89}


def verge(p,*plots):
    # A planted strip follows a fence or a lamp base. Keep a full tile
    # between it and the cream paving a player follows into the court.
    p.road[patch(p,*plots)&p.dry&(p.road!="promenade")]=""


@quarter("lumiose_galettes",path="pavers")
def chalk(p):
    p.data["name"]="密阿雷市・南侧胡同"
    pin(p,spawn=(29,53),side3=(31,49),side4=(24,47),side5=(21,43),side6=(18,37),side7=(12,35))
    alley(p,"pavers",[(29,55),(29,47),(25,47),(21,43),(21,37),(13,37),(13,35)],
          (25,44,33,50),(18,39,23,46),(10,33,22,39))
    rail(p,"white",(26,50,27,50),(31,52,31,53),(11,39,14,39),(18,40,18,42))
    rail(p,"hedge",(23,39,23,41),(11,33,12,33))
    hanging(p,15,34)
    crates(p,22,42)
    crates(p,32,46,1)
    stepstones(p,29,49)
    verge(p,(10,33,11,38),(21,33,22,35),(14,39,21,40),(24,44,26,45),(31,44,33,45),(31,50,33,51))
    place(p,"planter_compact",(14,34),(18,39),(31,45))
    outdoor_fixtures(p,trees=[(25,45),(11,38),(23,35)],seats=[(14,36),(27,45)],
         lamps=[(27,53),(31,54),(19,45),(21,34)],urns=[(32,50),(18,44)])
    seat(p,14,36,"长凳下面有一张毛毯，旁边摆着一只洗净的小碗。")
    p.bed("rose",(24,44,26,46),(10,34,11,37),(19,39,21,39))
    p.bed("iris",(31,44,33,45),(21,33,22,34),(12,39,14,39))
    signs(p,(32,48,"墙上的粉笔字　今天先跳格子，天黑前记得收衣服！"))
    resident(p,27,49,"woman","邻居","拐进来就能听见孩子们数拍子。最里面有块避风的地方，小家伙们喜欢来这儿取暖。","right")
    p.linking([(29,54),(30,49),(25,47),(20,43),(19,37),(12,36)])


@quarter("zone_153",path="pavers")
def baker(p):
    p.data["name"]="密阿雷市・派饼小巷"
    pin(p,spawn=(29,53),side8=(11,42))
    alley(p,"brick",[(29,55),(29,43),(23,43),(19,39),(16,39),(13,42),(11,42)],
          (25,41,32,49),(16,37,21,42),(9,39,15,45))
    hanging(p,10,40)
    crates(p,25,46)
    crates(p,30,42,2)
    rail(p,"hedge",(22,43,23,43),(31,50,31,53),(9,43,9,44))
    rail(p,"iron",(26,42,27,42),(13,45,15,45))
    outdoor_fixtures(p,trees=[(18,37),(33,44),(19,42),(10,45)],lamps=[(27,53),(31,54),(20,38),(16,42)],
        seats=[(31,47),(12,44)],urns=[(28,41),(21,40)])
    verge(p,(17,37,19,38),(9,43,13,45),(29,41,32,42),(30,48,32,49))
    seat(p,31,47,"附近飘来黄油的香味。送货的师傅把空木箱留在了转角。")
    p.bed("mix",(29,41,32,41),(30,48,32,49),(10,43,13,45),(17,37,19,38))
    resident(p,27,46,"man","送货工","黄油是从车站运来的。沿大道东去，先经过１３号道路关口西侧的小巷，再走一段就是车站。")
    p.linking([(29,54),(29,46),(28,43),(18,39),(11,43)])


@quarter("zone_154",path="pavers")
def porters(p):
    p.data["name"]="密阿雷市・关口小巷"
    pin(p,spawn=(29,53),side8=(15,36),side9=(21,36))
    alley(p,"pavers",[(29,55),(29,49),(33,45),(33,36),(18,36),(15,36)],
        (26,46,33,50),(30,33,37,41),(19,32,26,39),(13,33,18,39))
    rail(p,"white",(28,47,30,47),(31,40,31,43),(25,38,28,38))
    rail(p,"hedge",(20,32,25,32),(35,40,36,40),(27,50,27,52))
    crates(p,23,34,3)
    crates(p,28,49,1)
    hanging(p,14,34)
    outdoor_fixtures(p,trees=[(26,46),(36,41),(31,33),(25,39),(15,39)],
        lamps=[(27,53),(31,54),(35,44),(29,35),(13,37)],seats=[(35,38),(19,39)],urns=[(34,33),(20,33)])
    verge(p,(32,33,37,34),(30,40,32,41),(15,38,18,39),(26,48,28,49))
    seat(p,19,39,"一张盖了邮戳的旧明信片夹在椅背里，画的是密阿雷市北侧的关口。")
    p.bed("iris",(32,33,37,35),(30,40,32,41),(15,38,18,39),(26,48,28,49))
    resident(p,32,39,"camper","门房","如果要去火车站，出拱门后向东走。经过关口不要出去，沿着大道继续走。","right")
    p.linking([(29,54),(31,47),(33,37),(21,37),(15,37)])


@quarter("zone_155",path="pavers")
def sidetrack(p):
    p.data["name"]="密阿雷市・车站小巷"
    pin(p,spawn=(29,53),side8=(12,37),side10=(17,39))
    alley(p,"quay",[(29,55),(29,44),(23,44),(19,40),(16,40),(13,37)],
          (26,41,34,48),(22,38,26,45),(10,34,19,41))
    rail(p,"iron",(26,47,27,47),(26,41,29,41),(19,37,20,37),(10,36,10,40))
    rail(p,"hedge",(31,51,31,53),(21,43,22,43))
    crates(p,31,42,3)
    crates(p,32,46,2)
    crates(p,23,39,3)
    crates(p,14,35,2)
    outdoor_fixtures(p,trees=[(18,34),(26,38),(15,42),(34,48)],lamps=[(27,53),(31,54),(28,42),(18,38)],
        seats=[(13,41),(27,45)],urns=[(32,48),(11,35),(18,41)])
    p.bed("mix",(11,40,14,41),(15,34,19,35),(30,47,34,48))
    verge(p,(11,40,14,41),(15,34,19,35),(30,47,34,48))
    seat(p,13,41,"听，车轮压上接缝。再响三次，下一班车就该进站了。")
    resident(p,32,44,"sailor","搬运工","往西才是车站。沿轨道走到拱门下面，小心别绊着箱子。","left")
    p.linking([(29,54),(29,44),(23,43),(17,40),(12,38)])
