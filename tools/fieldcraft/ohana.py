"""Family rooms, the professor's shore lab and the village workshops."""
from PIL import ImageDraw
from .island import island
from .shops import Room,BAMBOO,PEARL,JADE,DENIM,PLUM,COIN
from .habitation import INK,GOLD,PALE,GLASS,WOOD,PALETTES,clock,bed,console,wood,doormat
from .island_halls import portal,AMBER
from .centers import monitor
from .maisons import map_print


class House(Room):
    def appliance(self,x,y,w,kind):
        self.block(x,y,x+w-1,y)
        self.paint(console,x,y,w,kind)

    def couch(self,x,y,w):
        from .habitation import sofa
        self.block(x,y,x+w-1,y)
        self.paint(sofa,x,y,w,self.theme)
        # Bind after story positions, portable exhibits and paths are known.
        self.p.cushions.update((x+i,y) for i in range(w))

    def cot(self,x,y):
        self.block(x,y,x+1,y+1)
        self.paint(bed,x,y,self.theme)

    def pc(self,x,y,blue=True):
        self.block(x,y,x,y)
        self.paint(monitor,x,y,blue)
        self.p.objects=[o for o in self.p.objects if not (o["kind"]=="pc" and o.get("native_fixture"))]
        self.p.objects.append(dict(kind="pc",at=[x,y],native_fixture=True))

    def double(self,name,x,y):
        p=self.p
        rows=[w for w in p.warps if w["to"]["map"]=="alola_"+name]
        if len(rows)!=2:raise ValueError((p.id,"double door",name))
        for i,w in enumerate(rows):
            w.update(at=[x+i,y],trigger="down")
            p.doorsteps.add((x+i,y-1))
        p.exits["alola_"+name]=((x,y-1),"up")
        p.square(p.path,(x,y-1,x+1,y))
        self.paint(doormat,x,y,2,self.theme)


def cartons(d,x,y,n):
    for i in range(n):
        left=(x+i)*16+1
        v=y*16
        d.rectangle((left,v,left+14,v+14),"#b7804e",INK)
        d.rectangle((left,v-3,left+14,v+5),"#e9b775",INK)
        d.line((left+6,v-2,left+6,v+7),PALE,width=3)
        d.rectangle((left+2,v+8,left+5,v+11),PALE)
        d.line((left+10,v+11,left+10,v+7),WOOD)


@island("home")
def bedroom(p):
    r=House(p,(1,3,14,10),DENIM,[(3,2),(10,2)],floor="plank")
    r.mat((5,6,9,9),3)
    r.cot(2,5)
    r.plants((1,3),(10,3),(14,6),kind=2)
    r.library(12,3,3)
    r.pc(5,3)
    r.paint(map_print,7,3)
    r.block(7,3,7,3)
    p.points((5,4),(7,4))
    r.paint(clock,142,31)
    r.desk(11,5,2,kind=1,service=False)
    r.read(11,5,"写着新地址的明信片还没寄走。旁边的便签提醒你，出门前可以到电脑上整理队伍。")
    r.block(2,9,3,9)
    r.paint(cartons,2,9,2)
    r.read(3,9,"搬家纸箱上写着「旅途纪念品」。最上面压着一张海边拍的合照。")
    portal(p,"home_1f",12,9,"up",AMBER,"steps")
    p.roster((9,5))


@island("home_1f")
def downstairs(p):
    r=House(p,(1,3,21,13),BAMBOO,[(6,3),(13,2),(17,3)])
    r.exit("hauoli_outskirts",11,13)
    portal(p,"home",4,5,"up",AMBER,"steps")
    r.mat((8,5,13,9),3)
    r.mat((10,11,12,12),0)
    r.mat((15,8,20,11),1,JADE)
    r.appliance(9,3,4,"tv")
    r.appliance(15,3,3,"stove")
    r.appliance(18,3,2,"drawers")
    r.library(6,3,2)
    r.plants((1,3),(14,3),(21,3),(1,12),(21,12),(9,12),(13,12),kind=1)
    r.desk(16,9,4,kind=0,service=False)
    r.couch(16,11,4)
    r.couch(8,8,2)
    r.couch(2,7,4)
    r.desk(3,9,2,kind=3,service=False)
    r.read(3,9,"桌上摊着渡轮时刻表。纸角上，妈妈圈出了能看到夕阳的那一班。")
    r.paint(clock,204,28)
    r.block(3,11,5,11)
    r.paint(cartons,3,11,3)
    r.read(17,3,"锅里煨着香喷喷的汤，一旁是刚拆开的马拉萨达纸袋。")
    p.roster((12,7),side=[(8,5),(11,4),(16,7),(18,6)])
    p.stage(a_home="story left")


def tanks(d,x,y,w):
    a,v=x*16+1,y*16
    z=(x+w)*16-2
    for n,c in [(0,INK),(2,"#447c91"),(4,"#76bece")]:d.rectangle((a+n,v-11+n,z-n,v+12-n),c)
    d.line((a+4,v-6,z-4,v-6),PALE)
    for u in range(a+6,z-5,13):
        for sign in [-1,1]:
            d.line((u,v+8,u+sign*4,v+3,u+sign*3,v),fill="#39886a",width=2)
        d.point((u+5,v-2),PALE)
    for u in range(a+14,z-5,25):
        d.ellipse((u-3,v-4,u+4,v),fill="#fdac71",outline=WOOD)
        d.polygon(((u-3,v-2),(u-6,v-5),(u-6,v+1)),fill=GOLD)
        d.point((u+2,v-3),INK)
    d.line((a+1,v+11,z-1,v+11),fill="#aca69a",width=3)


@island("lab")
def lab(p):
    r=House(p,(1,3,21,16),JADE,[(3,2),(8,2),(13,2),(17,2)],floor="quay")
    r.exit("hauoli_outskirts",11,16)
    r.mat((9,5,13,12),2)
    r.mat((10,14,12,15),1)
    r.mat((16,10,19,14),3,BAMBOO)
    r.library(2,3,4)
    r.library(7,3,2)
    r.appliance(10,3,3,"work")
    r.pc(13,3)
    r.block(16,3,20,3)
    r.paint(tanks,16,3,5)
    r.read(18,3,"水槽的记录册上写着，潮水退到木桩一半时，小鱼就会游回礁石之间。")
    r.desk(3,7,5,kind=2,service=False)
    r.desk(3,10,5,kind=1,service=False)
    r.desk(16,7,4,kind=3,service=False)
    from .research_floor import samples,album
    r.paint(samples,4,7,1)
    r.paint(samples,6,7,0)
    r.paint(album,5,10)
    r.paint(map_print,17,7)
    r.library(2,14,5)
    r.couch(16,14,4)
    r.desk(17,12,2,kind=0,service=False)
    r.plants((1,3),(21,3),(1,12),(8,15),(14,15),(20,10),kind=2)
    r.read(5,10,"手稿上记着不同招式击中目标时的变化。页边还有几行字，提醒研究员站远一点。")
    r.read(17,7,"潮汐表旁画着美乐美乐海的木桥。沿桥向南走就能抵达海面。")
    p.roster((11,7),guests=[(13,8)],side=[(15,5)])
    p.stage(a_rotom="story down,guest1 left")



def loom(d,x,y):
    a,v=x*16,y*16
    wood(d,a,v-8,a+46,v+30)
    for i in range(12):
        u=a+6+i*3
        d.line((u,v-4,u,v+24),PALE)
    for j,c in enumerate(("#639957","#a4ba6a","#ecd584","#d38158")*3):
        d.line((a+4+(j%2),v+22-j,a+41,v+22-j),c)
    for i in (0,41):
        d.rectangle((a+i,v-10,a+i+5,v+27),WOOD,INK)
        d.line((a+i+1,v-9,a+i+1,v+24),GOLD)
    d.line((a+9,v+4,a+38,v+11),INK,4)
    d.line((a+9,v+3,a+38,v+10),GOLD,2)


@island("iki_west_house",size=(12,10),spawn=(5,7))
def west(p):
    r=House(p,(1,3,10,8),BAMBOO,[(2,3),(8,2)],floor="plank")
    r.double("iki",5,8)
    r.block(2,4,4,5)
    r.paint(loom,2,4)
    r.library(7,3,3)
    r.plants((1,3),(10,7),kind=1)
    r.mat((6,5,9,7),3,JADE)
    r.desk(7,5,2,kind=1,service=False)
    r.read(3,5,"编到一半的草席上别着一片红叶。边上还有几卷染好的草绳。")
    p.people((2,6,"right"))


@island("iki_east_house",size=(13,11),spawn=(5,8))
def east(p):
    r=House(p,(1,3,11,9),JADE,[(3,2),(9,2)],floor="teak")
    r.double("iki",5,9)
    r.cot(1,6)
    r.appliance(5,3,3,"gallery")
    r.read(6,3,"小小的路线图上画着祭典台和山路的两道石阶。过了竹林就是钟亭。")
    r.library(1,3,2)
    r.plants((11,3),(10,8),kind=2)
    r.mat((4,5,9,7),1)
    r.desk(7,6,2,kind=3,service=False)
    p.people((8,5,"down"))


@island("iki_south_house",size=(13,12),spawn=(6,9))
def south(p):
    r=House(p,(1,3,11,10),PEARL,[(2,3),(5,3),(9,2)],floor="plank")
    r.double("iki",6,10)
    r.mat((3,5,8,8),2)
    r.desk(4,6,3,kind=0,service=False)
    r.couch(4,8,3)
    r.appliance(9,3,3,"stove")
    r.plants((1,3),(7,3),(11,6),kind=1)
    r.plants((5,3),(1,9),kind=2)
    r.library(2,3,2)
    r.read(5,3,"一盘打了花苞的扶桑。花盆底下压着写有浇水日期的小木片。")
    p.people((3,6,"right"))


def woven_circle(d,cx,cy,r):
    u,v=cx*16+8,cy*16+8
    for radius,col,width in [(r+2,INK,3),(r,GOLD,3),(r-5,PALE,2),(r//2,PALE,2)]:
        d.ellipse((u-radius,v-radius,u+radius,v+radius),outline=col,width=width)
    for sign in (-1,1):d.line((u-r+5,v+sign*6,u+r-5,v+sign*6),GOLD,width=2)


@island("hala_house",size=(17,13),spawn=(8,10))
def master(p):
    r=House(p,(1,3,15,11),BAMBOO,[(3,2),(12,2)],floor="teak")
    r.double("iki",8,11)
    r.mat((5,4,11,10),1)
    r.paint(woven_circle,8,7,49)
    r.library(2,3,3)
    r.appliance(7,3,3,"gallery")
    r.couch(12,8,3)
    r.desk(12,6,3,kind=0,service=False)
    r.plants((1,3),(15,3),(2,10),(14,10),kind=2)
    r.block(2,6,3,7)
    r.paint(cartons,2,6,2)
    r.paint(cartons,2,7,2)
    r.read(8,3,"画里的人在圆台上对面站定。台下围满了村里的孩子。")
    p.people((5,7,"right"))



def tourist(p,port):
    end=16 if port else 13
    theme=JADE if port else DENIM
    r=House(p,(1,3,21,end),theme,[(3,3),(10,3),(17,3)],floor="teak" if port else "promenade")
    if port:r.exit("heahea",11,end)
    else:r.double("hauoli",11,end)
    r.mat((10,7,12,end-1),1)
    r.mat((15,6,19,9),0,PEARL)
    r.appliance(3,3,4,"work")
    r.library(8,3,2)
    r.library(16,3,4)
    r.desk(3,6,6,1)
    r.desk(16,7,3,3,service=False)
    r.paint(map_print,17,7)
    from .research_floor import album
    r.paint(album,4,6)
    r.couch(16,9,3)
    r.plants((1,3),(21,3),(1,end-1),(21,end-1),(9,end-1),(13,end-1),kind=2)
    r.couch(3,10,4)
    r.block(13,3,13,3)
    r.paint(map_print,13,3)
    p.objects=[o for o in p.objects if o["kind"]!="wall_map"]
    p.objects.append(dict(kind="wall_map",at=[13,3],native_fixture=True))
    r.paint(clock,186,31)
    def compass(d):
        u=184;v=159
        for size,c in ((16,INK),(14,GOLD),(12,"#396878")):
            d.ellipse((u-size,v-size,u+size,v+size),c)
        d.polygon([(u-4,v-3),(u+8,v-9),(u+3,v+3),(u-8,v+9)],fill=PALE,outline=INK)
        d.polygon([(u+8,v-9),(u+3,v+3),(u,v)],fill="#f47953")
        d.ellipse((u-2,v-2,u+2,v+2),GOLD,INK)
    r.paint(compass)
    r.read(17,7,"慷待市的折页上标着两个码头。一处乘船，另一处是冲浪的沙滩。" if port
            else "导览图把两座桥涂成了不同的颜色。南面的大桥通港口，东北那座桥通往合众。")
    p.people((6,5,"down"))
    p.points((6,7),(13,4))
    if port:
        r.block(16,12,18,12)
        r.paint(cartons,16,12,3)
        r.couch(3,13,4)
        p.roster((14,7))
        p.visitor(18,11,"候船的旅客","sailor","等行李的时候，我喜欢先到东边看看那些新鲜水果。","left")


@island("tourism_bureau",spawn=(11,12))
def info(p):
    tourist(p,False)


@island("heahea_office")
def harbour(p):
    tourist(p,True)


def donuts(d,x,y,n):
    a=x*16;b=y*16
    w=n*16
    wood(d,a,b,a+w-1,b+14)
    for i in range(n):
        u=a+2+i*16
        if i in (3,4):
            if i==3:
                d.rounded_rectangle((u,b,u+26,b+11),2,fill="#327376",outline=INK)
                for j in (3,9,15):
                    d.line((u+j,b+1,u+j+4,b+9),fill="#559990",width=2)
                d.rectangle((u+16,b-3,u+22,b+4),fill=PALE,outline=WOOD)
                d.rectangle((u+17,b-2,u+21,b),fill="#dc8460")
            continue
        if i==7:
            d.rectangle((u,b-4,u+11,b+10),fill="#756278",outline=INK)
            d.rectangle((u+2,b-2,u+9,b+1),fill="#a3e5df",outline=INK)
            for row in (b+3,b+6):
                for x1 in range(u+2,u+10,3):d.line((x1,row,x1+1,row),fill=PALE)
            continue
        d.rounded_rectangle((u,b+1,u+11,b+11),1,fill="#e2d5a9",outline=WOOD)
        for du,dv in [(3,4),(8,4),(5,8)]:
            d.ellipse((u+du-3,b+dv-3,u+du+3,b+dv+2),("#eb9e5c","#c87659","#e9968f")[i%3],"#754942")
            d.line((u+du-1,b+dv-2,u+du+1,b+dv-2),PALE)


@island("malasada_shop",size=(17,14),spawn=(8,11))
def bakery(p):
    r=House(p,(1,3,15,12),BAMBOO,[(2,3),(7,3),(12,3)],floor="plank")
    r.double("hauoli",8,12)
    r.mat((7,7,9,11),1)
    r.mat((2,7,5,10),2,JADE)
    r.mat((11,7,14,10),2,JADE)
    r.appliance(2,3,4,"stove")
    r.appliance(9,3,3,"drawers")
    r.block(4,6,11,6,counter=True)
    r.paint(donuts,4,6,8)
    for x in (3,12):
        r.desk(x,8,2,kind=0,service=False)
        r.couch(x,10,2)
    r.plants((1,3),(7,3),(15,3),(1,11),(15,11),kind=1)
    r.read(4,8,"这桌客人留下了一张配方。出锅稍微晾一晾，趁温热的时候裹糖。")
    p.people((8,5,"down"))
    p.visitor(3,4,"甜点师","clerk","锅里的这一批再等一会儿就好。要带走的话，找柜台前的店员吧。","up")
    p.points((8,7))


@island("hauoli_city_hall")
def municipal(p):
    r=House(p,(1,3,24,16),COIN,[(2,3),(7,3),(15,3),(21,3)],floor="pavers")
    r.exit("hauoli",13,16)
    r.mat((12,5,14,15),1,BAMBOO)
    r.mat((4,10,9,13),0,JADE)
    r.mat((17,10,21,13),1,DENIM)
    r.appliance(12,3,3,"gallery")
    r.paint(clock,211,30)
    for x in (3,17):
        r.library(x,3,6)
        r.desk(x,7,6,kind=1)
        r.couch(x+1,12,4)
    from .research_floor import album
    r.paint(album,6,7)
    r.paint(map_print,18,7)
    r.plants((1,3),(24,3),(1,15),(24,15),(11,7),(15,7),(10,14),(16,14),kind=2)
    r.plants((3,13),(22,13),kind=1)
    r.paint(map_print,19,3)
    r.read(13,3,"市民大会的老照片里，中央喷泉还没有建成。空地上支着一排树果摊。")
    p.visitor(5,6,"户籍员","woman","刚搬来的话，先去大喷泉西北面的旅游服务中心看看地图吧。")
    p.visitor(20,6,"港务员","man","南面的港口有船，东北的长桥是步行道。赶船时记得看清指示牌。")
    p.visitor(7,11,"办手续的市民","gentleman","儿子刚在东边的警局上班。他总会绕过喷泉，再走一次木桥。","left")
    p.points((5,8),(20,8))
    p.roster((15,10))


def testimony(d):
    # Brass floor numbers viewed from the waiting area.
    for n,x in enumerate((8,11,14),1):
        a=x*16+8
        b=7*16+8
        d.ellipse((a-8,b-8,a+8,b+8),outline="#fde1a2",fill="#906043")
        for j in range(n):
            u=a+(2*j-n+1)*3
            d.line((u,b-4,u,b+4),fill=PALE,width=2)


@island("hauoli_police")
def station(p):
    r=House(p,(1,3,21,16),DENIM,[(3,3),(10,3),(17,3)],floor="quay")
    r.exit("hauoli",11,16)
    r.mat((10,12,12,15),1)
    # Line-up positions stay clear for the three witnesses as the case advances.
    r.mat((7,6,15,8),1,COIN)
    r.paint(testimony)
    r.mat((2,8,6,11),1,DENIM)
    r.mat((16,10,20,14),0,JADE)
    for x in (3,15):r.library(x,3,5)
    r.appliance(8,3,7,"drawers")
    r.desk(3,10,4,kind=1)
    r.desk(17,11,4,kind=3,service=False)
    r.couch(17,13,4)
    r.plants((1,3),(21,3),(1,15),(21,15),(8,14),(14,14))
    r.appliance(17,7,3,"work")
    r.paint(monitor,18,7)
    r.paint(map_print,19,11)
    r.paint(map_print,11,3)
    r.plants((2,10),(16,13),(21,13))
    r.read(18,11,"目击记录分成左、中、右三份。先记清楚他们各自站在哪里。")
    p.visitor(4,9,"值班警员","man","来访登记请在这边办理。请把中间的通道留给做笔录的人。")
    p.points((4,11))
    p.roster((12,10),side=[(8,10),(8,7),(11,7),(14,7)])


@island("ilima_room")
def collector(p):
    r=House(p,(1,3,21,13),PLUM,[(2,3),(10,3),(16,3)],floor="teak")
    r.exit("hauoli",11,13)
    r.mat((8,6,14,11),3)
    r.cot(2,6)
    r.library(2,3,6)
    r.appliance(10,3,3,"gallery")
    r.desk(15,10,4,kind=1,service=False)
    from .research_floor import album
    r.paint(album,17,10)
    r.couch(4,10,3)
    r.plants((1,3),(9,3),(14,3),(21,3),(20,12),(2,12),kind=2)
    r.gems(16,5,4,4)
    r.read(17,5,"每颗石头下面都夹着一张观察卡。日期旁边还记着那天使用的招式。")
    r.read(17,10,"桌上是伊利马手绘的对战记录表，最后一页还空着。")
    p.roster((13,7),side=[(10,7)])



def seaside(d,x,y,wide,moon=False):
    a=x*16
    v=y*16
    z=a+wide*16-1
    d.rectangle((a,v,z,v+47),fill="#3d3b51",outline=INK)
    for i,c in enumerate(("#8771ac","#be88a3","#e49b8a","#ecb380") if moon else
            ("#6bbee1","#8fd3e6","#a6e2e7","#c1ecee")):
        d.rectangle((a+2,v+2+i*6,z-2,v+7+i*6),c)
    sun=z-33 if moon else a+30
    d.ellipse((sun-9,v+7,sun+9,v+25),fill=PALE,outline="#ffd785")
    if moon:d.ellipse((sun-6,v+5,sun+11,v+21),"#ae84aa")
    d.rectangle((a+2,v+24,z-2,v+45),"#595887" if moon else "#398ba8")
    for u in range(a+9,z-7,15):
        d.line((u-6,v+29,u-3,v+27,u+1,v+29,u+5,v+28),fill="#9bd9d7")
        d.line((u-2,v+38,u+4,v+38),fill="#89b6cd")
    for u in [sun-6,sun,sun+2]:
        d.line((u,v+27,u+4,v+27),fill=PALE,width=2)
        d.line((u-2,v+32,u+1,v+32),fill=GOLD)
    for side in (1,-1):
        k=z-3 if side<0 else a+3
        d.polygon([(k,v+18),(k+side*9,v+19),(k+side*23,v+25),(k,v+25)],fill="#3c6c72")
        d.line((k,v+16,k+side*12,v+18,k+side*20,v+22),fill="#6eaa74",width=3)
        d.polygon([(k,v+36),(k+side*23,v+39),(k+side*46,v+45),(k,v+45)],fill="#efc788")
        d.line((k+side*3,v+38,k+side*7,v+21,k+side*13,v+14),fill=WOOD,width=3)
        for dx,dy in [(2,11),(8,7),(23,8),(26,17),(20,20),(9,19)]:
            d.line((k+side*13,v+14,k+side*dx,v+dy),fill="#34726b",width=3)
    d.line((a+2,v+45,z-2,v+45),PALE)


def camera(d,x,y):
    a=x*16+8
    b=y*16+14
    for w in (-7,0,7):
        d.line((a,b-13,a+w,b),INK,width=3)
        d.line((a,b-11,a+w,b-2),GOLD)
    d.rectangle((a-5,b-23,a+1,b-17),GOLD,INK)
    d.rounded_rectangle((a-10,b-20,a+10,b-8),2,"#55567d",INK)
    d.line((a-8,b-19,a+8,b-19),PALE)
    for i,c in [(7,INK),(5,"#929fb8"),(4,"#2e3758")]:
        d.ellipse((a-i,b-14-i,a+i,b-14+i),c)
    d.rectangle((a-2,b-17,a,b-16),PALE)
    d.point((a+8,b-16),GOLD)


def studio(p,town,dusk):
    theme=PLUM if dusk else DENIM
    r=House(p,(1,3,21,16),theme,[(2,3),(18,3)],floor="teak" if dusk else "pavers")
    r.exit(town,11,16)
    r.mat((8,5,14,7),2,PEARL if dusk else JADE)
    r.mat((9,12,13,15),0)
    r.block(7,3,15,4)
    r.paint(seaside,7,2,9,dusk)
    # The action cell contains the whole tripod. A player directly below
    # it is never hidden by a counter or an inactive side character.
    r.block(11,9,11,9)
    r.paint(camera,11,9)
    lens,=(o for o in p.objects if o.get("alola_club")=="photo")
    lens.update(reading=True,at=[11,9])
    p.points((11,10))
    r.library(2,3,3)
    r.appliance(18,3,3,"gallery")
    r.couch(3,12,4)
    r.desk(3,10,4,kind=1,service=False)
    r.desk(16,10,4,kind=2)
    r.read(4,10,"客人的留言写着，先走到三脚架正前方按Ａ，再选想合照的伙伴。")
    r.read(19,3,"窗边一排是可霓可市的黄昏照，海面上有一道细细的月光。" if dusk else
           "好奥乐市的样片都在早晨拍摄，能看见海面上细细的金线。")
    for u in [6,16]:
        r.block(u,6,u,6)
        r.paint(strobe,u,6,u<11)
    r.plants((1,3),(21,3),(1,15),(21,15),(8,14),(14,14),kind=2)
    p.visitor(17,9,"摄影助理","clerk","站到黑相机的下方就能开始拍照。拍完别忘了翻翻相册。")
    p.roster((14,8))
    p.data["hoenn_art"]["field_framing"]={"zoom":1.65,"views":[[11,10,9,8,68]]}


def strobe(d,x,y,left):
    u=x*16+8
    v=y*16+15
    d.line((u-6,v,u+6,v),INK,width=2)
    d.line((u,v,u,v-25),INK,width=3)
    d.line((u,v-1,u,v-23),PALE)
    d.ellipse((u-7,v-29,u+7,v-14),fill="#6c7690",outline=INK)
    s=3 if left else -3
    d.ellipse((u+s-5,v-28,u+s+5,v-15),fill="#ffffe7",outline=GOLD)


@island("photo_hauoli",spawn=(11,12))
def daylight(p):
    studio(p,"hauoli",False)


@island("photo_konikoni",spawn=(11,12))
def moonlight(p):
    studio(p,"konikoni",True)


def tent(d,x,y,n,theme):
    a=x*16;b=y*16+13
    z=a+n*16-1
    wood(d,a,b-10,z,b)
    for u in (a+2,z-4):
        d.rectangle((u,b-34,u+3,b-6),theme[1],INK)
        d.line((u+1,b-34,u+1,b-8),theme[3])
    for i in range(10):
        l=a+i*n*16//10
        h=a+(i+1)*n*16//10
        c=theme[2] if i%2 else PALE
        d.polygon([(l,b-22),((a+z)//2,b-43),(h,b-22)],fill=c,outline=INK)
        d.rectangle((l,b-22,h,b-17),fill=c,outline=INK)
    for j in range(n):
        c=a+j*16+7
        d.ellipse((c-5,b-14,c+5,b-5),fill=theme[3],outline=INK)


@island("festival_plaza",base="pavers",path="promenade")
def plaza(p):
    from .hauoli import shell_square
    p.exit("hauoli",(11,17))
    p.lane(3,(11,17),(11,4))
    p.lane(3,(2,9),(20,9))
    p.plaza("rose",(6,4,16,14))
    p.box("meadow",(1,1,6,5),(16,1,21,5),(1,12,6,16),(16,12,21,16))
    p.box("lawn",(7,1,15,3))
    p.square("quay",(2,6,6,7),(16,6,20,7),(2,11,6,12),(16,11,20,12))
    p.arch(11,4,"festival_gate")
    for x,y,theme,label in [(2,5,JADE,"绿帐篷里放着一排签名板。有人画了一只在海面跳跃的小鱼。"),
                           (16,5,PEARL,"一叠对战传单。最上面那张被人用七种颜色的墨水重重涂过。"),
                           (2,12,PLUM,"箱里装着漂洋过海寄来的卡片，最远的一张来自伽勒尔。"),
                           (16,12,BAMBOO,"刚缝好的彩旗，摸起来还有点烫手。")]:
        p.hard.update((u,y) for u in range(x,x+5))
        p.feature(lambda im,x=x,y=y,c=theme:tent(ImageDraw.Draw(im),x,y,5,c))
        p.notice(x+2,y,label)
        p.objects[-1].update(reading=True)
    shell_square(p,11,7,"sun")
    p.bed("mix",(2,3,6,4),(16,3,20,4),(2,14,6,15),(16,14,20,15))
    p.prop("streetlamp",(7,5),(15,5),(7,12),(15,12))
    p.prop("bench",(4,15),(18,15))
    p.visitor(19,6,"彩印摊主","clerk","对着喷泉拍一张，水花会把彩旗上的颜色映到照片里。","left")
    p.visitor(3,6,"旅行者","sailor","我收的每一张卡片都写着寄出时的天气。","right")
    p.roster((9,8),side=[(16,6)])
