"""The two houses at the end of the lane, and the Wedgehurst research room."""
from PIL import Image,ImageDraw
from .galar_rooms import Room,interior
from .habitation import INK,GOLD,PALE,WOOD,clock
from .shops import JADE,PEARL,RUBY,COIN,DENIM,BAMBOO,PLUM
from .island_halls import portal,AMBER
from .island_care import drinks
from .maisons import map_print,mirror
from .ravines import effect


def on_air(p,x,y):
    frames=[]
    for j in range(12):
        im=Image.new("RGBA",(42,17))
        d=ImageDraw.Draw(im)
        d.rectangle((0,0,41,16),"#262d46",INK)
        for row in range(3):
            for i in range(19):
                d.point((i*2+2,row+1),("#b52e5c","#6280ba","#fff7bd","#656686")[(i*3+row*2+j//2)%4])
        d.rectangle((1,5,40,15),"#579798")
        d.ellipse((7,6,33,15),"#60b79e","#daedd5")
        d.line((20,6,20,15),"#daedd5")
        for i,col in enumerate(("#ff6748","#819df9")):
            u=12 if not i else 29
            a=8+int((j+4*i)%6 in [2,3])
            d.ellipse((u-4,10,u+4,13),"#43617a")
            d.rectangle((u-2,a-3,u+2,a+2),col,INK)
            d.point((u,a-2),PALE)
        if j in (5,6,7):d.line((14,9,18+(j-5)*4,8),GOLD,2)
        if j==8:d.rectangle((26,5,30,10),"#fffee0")
        key=f"res://assets/street_layers/rooms/postwick_tv{j}.png"
        p.sheets[key]=im
        frames.append(key)
    effect(p,frames,x,y,[21,29],0)


def easel(d,x,y):
    a=x*16;b=y*16
    for i in (a+3,a+12):
        d.rectangle((i-2,b,i+2,b+14),WOOD,INK)
        d.line((i-1,b+3,i-1,b+13),GOLD)
    d.rectangle((a-6,b+5,a+21,b+8),WOOD,INK)
    map_print(d,x,y-.5)
    d.line((a-5,b+7,a+20,b+7),GOLD)


def chart(r,x,y):
    r.block(x,y,x,y)
    r.paint(easel if y>4 else map_print,x,y)
    r.p.objects=[o for o in r.p.objects if o["kind"]!="wall_map"]
    r.p.objects.append(dict(kind="wall_map",at=[x,y],native_fixture=True))


def cups(d,x,y,size):
    for i in range(size):
        u=(x+i)*16+8;v=y*16+12
        h=(20,24,15)[i%3]
        c=(GOLD,"#ecebea","#fab375")[i%3]
        d.rectangle((u-6,v-4,u+5,v),WOOD,INK)
        d.line((u-3,v-2,u+3,v-2),c)
        d.line((u,v-h+5,u,v-5),INK,4)
        d.line((u,v-h+5,u,v-5),c,2)
        for s in [-1,1]:
            t=u+s*5
            d.ellipse((t-2,v-h+1,t+2,v-h+6),c,INK)
        d.polygon(((u-5,v-h),(u+5,v-h),(u+3,v-h+7),(u,v-h+10),(u-3,v-h+7)),c,INK)
        d.line((u-4,v-h+1,u+4,v-h+1),PALE)
        d.line((u-3,v-h+2,u-2,v-h+6),PALE)


def trophy_shelf(r,x,y,n):
    r.desk(x,y,n,0,service=False)
    r.paint(cups,x,y,n)


@interior("galar_player_home",22,16,spawn=(3,6))
def home(p):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.7}
    r=Room(p,(1,3,20,14),BAMBOO,[(1,2),(7,2),(11,2),(17,3)],floor="plank")
    # The chapter starts watching TV. The south door has its own mat.
    r.entry(5,14,home=False)
    r.mat((2,4,7,7),3,JADE)
    r.appliance(3,3,3,"tv")
    on_air(p,4,3)
    r.read(4,3,"电视台在重播冠军赛。观众的欢呼声盖过了解说员的声音。")
    r.couch(3,8,4)
    r.plants((1,3),(1,8),(7,3),(9,7),(9,12),(20,7))
    r.mat((5,11,7,13),2)
    r.wares(1,12,2,"blooms")
    chart(r,3,12)
    r.appliance(10,3,4,"stove")
    r.library(14,3,3)
    r.desk(10,6,3,2,service=False)
    r.paint(drinks,10,6,2)
    r.read(11,6,"烤面包上抹着一层厚厚的果酱。旁边那个保温杯还热着。")
    r.paint(clock,152,27)
    r.mat((14,9,19,13),1,DENIM)
    r.library(15,8,3)
    r.pc(12,9)
    r.cot(18,10)
    r.block(19,4,19,4)
    r.paint(mirror,19,4)
    r.read(19,4,"出门前，整理一下衣服。",galar_closet=True)
    r.appliance(10,9,2,"work")
    r.read(10,9,"小悠的旅行笔记。下一页空着，留给接下来遇到的伙伴。")
    p.people((13,5,"left"))
    p.points((12,10),(19,5),(3,13))


@interior("galar_hop_home",21,16)
def living(p):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.66}
    r=Room(p,(1,3,19,14),COIN,[(2,2),(7,2),(11,3)],floor="teak")
    r.entry(8,14)
    portal(p,"hop_upstairs",17,4,"up",AMBER,"steps")
    r.mat((3,4,9,8),3,RUBY)
    r.mat((7,11,10,13),1)
    r.appliance(2,3,3,"gallery")
    trophy_shelf(r,6,3,4)
    r.read(7,3,"最小的那座奖杯上贴了张纸条。「给下一位冠军留个位置。」")
    r.couch(4,9,4)
    r.plants((1,3),(9,9),(11,5),(15,3),(19,3),(18,13),(1,12),kind=1)
    r.appliance(12,3,3,"stove")
    r.mat((11,7,16,10),2,BAMBOO)
    r.desk(12,8,4,0,service=False)
    r.paint(drinks,12,8,3)
    r.couch(13,11,3)
    r.wares(16,12,2,"blooms")
    r.library(2,12,4)
    r.read(3,12,"从小学联赛到冠军赛，整排剪报按照年份装订在一起。")
    r.read(14,8,"餐桌上摆着四个杯子。有一个把手上系着小小的红披风。")
    p.data.pop("shop",None)
    p.npcs[0]={"name":"赫普的妈妈","at":[14,7],"gfx":"woman","facing":"left",
        "lines":["每次看完比赛，赫普都要把客厅当作对战场地。","两兄弟的奖杯越摆越多，只好把我的花盆搬到窗边了。"]}


@interior("galar_hop_upstairs",20,14,spawn=(16,5))
def upstairs(p):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.62}
    r=Room(p,(1,3,18,12),DENIM,[(1,3),(6,2),(11,3)],floor="plank")
    portal(p,"hop_home",16,4,"up",AMBER,"steps")
    r.paint(well,16,4)
    r.mat((2,5,7,10),1)
    r.mat((11,6,16,10),2,RUBY)
    r.cot(2,5)
    r.cot(15,8)
    r.appliance(5,3,3,"work")
    r.read(6,3,"赫普的笔记摊在桌上。昨天输掉的那场对战画了好几遍，最后一页换了一种开场。")
    trophy_shelf(r,10,3,4)
    r.read(12,3,"照片里，兄弟俩举着奖杯。哥哥弯着腰，弟弟踮着脚。")
    r.library(9,6,2)
    r.couch(4,11,3)
    r.wares(11,11,2,"seals")
    r.plants((1,10),(17,7),(8,4),(13,5))
    r.block(13,8,13,8)
    r.paint(mirror,13,8)
    r.read(13,8,"镜子背面贴着一张路线图。左转和右转的记号被改过两回。")


def well(d,x,y):
    # Looking down the same flight from above. The stairwell gets
    # darker and narrower toward the bottom, behind the two handrails.
    u=x*16+8;v=y*16
    d.rectangle((u-22,v-28,u+22,v-2),INK)
    for j,c in enumerate(("#655060","#86685c","#ad7853","#db9963","#f0c785")):
        w=10+2*j
        d.rectangle((u-w,v-24+j*4,u+w,v-22+j*4),c)
    for a in (-21,21):
        d.line((u+a,v-27,u+a,v-1),fill=WOOD,width=5)
        d.line((u+a,v-27,u+a,v-3),fill=GOLD,width=2)


def specimens(d,x,y,w):
    # A row of sampling tubes above field notebooks.
    a=x*16;b=y*16
    for i in range(w):
        u=a+i*16+8
        d.rectangle((u-5,b-5,u+5,b+11),"#b6daba",INK)
        d.rectangle((u-3,b+2,u+3,b+8),("#68a2cc","#ba69a6","#7ca05c")[i%3])
        d.rectangle((u-6,b-7,u+6,b-4),"#6d899b",INK)
        d.line((u-3,b-3,u-3,b+5),PALE)
        d.line((u-5,b+11,u+5,b+11),INK)


def microscope(d,x,y):
    u=x*16+8;v=y*16+9
    d.ellipse((u-11,v-4,u+10,v+3),fill="#9298a3",outline=INK)
    for z,c in ((7,INK),(4,"#d9dedf")):
        d.line((u+4,v-1,u+7,v-15,u-4,v-24),fill=c,width=z)
    d.ellipse((u+2,v-20,u+9,v-12),fill=GOLD,outline=INK)
    d.rectangle((u-10,v-11,u+4,v-8),fill="#70a7c4",outline=INK)
    d.rectangle((u-7,v-26,u-2,v-15),fill="#585767",outline=INK)
    d.rectangle((u-9,v-28,u,v-25),fill="#8eb1c5",outline=INK)


@interior("galar_wedgehurst_lab_room",24,17)
def lab(p):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.54}
    r=Room(p,(1,3,22,15),PEARL,[(1,2),(5,3),(11,2),(16,3),(20,2)],floor="limestone")
    r.entry(7,15)
    # The Pokédex meeting, the alarm, and the stolen-pieces scene
    # have three different casts. The path to each is left open.
    from .moorland import threads
    r.mat((4,4,10,8),0,JADE)
    r.paint(threads,120,104,"survey")
    r.mat((7,12,9,14),1)
    r.mat((13,5,20,13),3,DENIM)
    r.library(1,3,3)
    r.library(9,3,4)
    r.library(1,10,4)
    r.library(1,13,3)
    r.appliance(4,3,3,"chart")
    r.read(5,3,"木兰博士的地图。巨石、湖岸和草丛边各钉了一排红色图钉。")
    r.read(3,10,"一本折了角的野外笔记。封面被什么小家伙咬出了两排圆圆的牙印。")
    r.pc(12,7)
    r.plants((1,6),(7,3),(12,5),(21,5),(22,9),(20,14),(5,13))
    r.desk(14,7,6,kind=1,service=False)
    r.paint(microscope,15,7)
    r.paint(specimens,17,7,3)
    r.read(15,7,"显微镜的视野里，细小的红色颗粒正聚成一团。")
    r.appliance(14,3,3,"work")
    r.appliance(18,3,3,"work")
    r.desk(14,11,6,kind=2,service=False)
    r.paint(specimens,14,11,2)
    r.paint(microscope,18,11)
    r.read(17,11,"玻璃柜里垫着厚厚的防震棉。",galar_lab_case=True)
    r.couch(8,10,4)
    r.couch(17,14,3)
    r.read(11,3,"最下面的那层书架，排列着历年的调查报告。")
    r.paint(clock,152,22)
    p.points((12,8),(15,8),(17,12))
