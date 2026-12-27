"""Street exits, visible through platforms and staffed mainline ticket halls."""
from PIL import ImageDraw
from .station_yards import coach
from .galar_rooms import Room,interior
from .shops import DENIM,JADE,PLUM,COIN,RUBY
from .habitation import INK,WOOD,PALE,GOLD,clock
from .ohana import cartons


def rail_window(im,a,b,theme):
    d=ImageDraw.Draw(im)
    u=a*16;v=(b+1)*16-1
    d.rectangle((u-3,14,v+3,49),INK)
    d.rectangle((u,16,v,42),"#91bebb")
    d.rectangle((u,28,v,43),"#719479")
    d.line((u,43,v,43),GOLD,2)
    train=coach()
    im.paste(train,(u+2,15),train)
    for x in range(u,v,32):
        d.rectangle((x-1,16,x+1,44),theme[1],INK)
        d.line((x,16,x,42),theme[3])
        d.line((x,22,x+7,15),theme[1],3)
        d.line((x-4,16,x+12,16),INK,2)
    d.rectangle((u-2,44,v+2,49),theme[1],INK)
    d.line((u,45,v,45),theme[3])
    d.rectangle((u-2,12,v+2,16),theme[1],INK)
    d.line((u,13,v,13),theme[0])
    for x in range(u+6,v-8,16):
        d.rectangle((x,46,x+5,47),GOLD)


def departures(d,x,y,hue):
    a=x*16;b=y*16
    for dx in (4,27):
        d.rectangle((a+dx-2,b+2,a+dx+2,b+10),INK)
        d.line((a+dx,b+3,a+dx,b+9),hue)
    d.rectangle((a,b-14,a+31,b+4),hue,INK)
    d.rectangle((a+2,b-12,a+29,b+2),"#29384b")
    for i,c in enumerate(("#ffb46a","#93c9dc","#a5e692")):
        v=b-11+5*i
        d.rectangle((a+4,v,a+6,v+2),c)
        d.line((a+9,v+1,a+15+i*2,v+1),PALE)
        for j in range(3):d.line((a+22+j*2,v,a+22+j*2,v+2),c)


def punch(d,x,y,theme):
    # Front of the machine faces the south aisle.
    u=x*16;v=y*16
    d.rounded_rectangle((u,v-11,u+15,v+12),3,theme[2],INK)
    d.rectangle((u+2,v-10,u+13,v+1),theme[3],INK)
    d.rectangle((u+4,v-8,u+11,v-3),"#365367",INK)
    d.line((u+5,v-6,u+10,v-6),"#83ede3",2)
    d.line((u+3,v+6,u+12,v+6),INK,2)
    d.rectangle((u+5,v+5,u+10,v+8),PALE,INK)


def info(r,x,y):
    r.block(x,y,x+1,y)
    r.paint(departures,x,y,r.theme[3])
    for k in (x,x+1):
        r.read(k,y,"列车时刻表",station_board=True)


def ticket(r,x,y):
    p=r.p
    p.visitor(x,y-1,"售票员","clerk","想去哪个车站？")
    p.npcs[-1]["rail_tickets"]=True
    p.data["ticket_window"]=[x,y]
    p.points((x,y+1))
    r.desk(x-1,y,4,kind=1)
    r.paint(punch,x+2,y,r.theme)


def platform_walk(d,theme,door_x,stop,h):
    """A brass strip and chevrons face the platform, never a counter."""
    l=door_x*16+8;r=stop[0]*16+8
    a=(h-5)*16;b=6*16
    for y in range(b,a,2):
        u=round(r+(l-r)*(y-b)/(a-b))
        for s in (-1,1):
            x=u+8*s
            d.line((x,y,x,y+1),theme[1],3)
            d.line((x,y,x,y+1),GOLD)
        if (y-b)%18==6:
            d.line((u-4,y+2,u,y-2,u+4,y+2),theme[1],3)
            d.line((u-3,y+2,u,y-1,u+3,y+2),PALE)
    v=4*16+8
    d.rounded_rectangle((r-10,v-10,r+10,v+7),3,theme[3],INK)
    for i in (r-7,r+1):d.rectangle((i,v-7,i+6,v-1),theme[1])
    for i in (r-5,r+6):
        d.line((i,v+2,i,v+3),PALE,3)
        d.line((i,v+8,i,v+10),INK,3)


def hall(p,theme,door_x,stop,window,till,board,floor):
    w,h=p.w,p.h
    p.data["hoenn_art"]["field_framing"]={"zoom":1.6 if w<24 else 1.48}
    r=Room(p,(1,3,w-2,h-2),theme,[(1,2),(w-4,2)],floor=floor)
    r.entry(door_x,h-2)
    p.data["platform"]=list(stop)
    p.points(stop)
    p.feature(lambda im:rail_window(im,window,window+9,theme))
    r.paint(clock,window*16+80,20)
    r.mat((door_x-1,h-5,door_x+1,h-3),1)
    r.mat((stop[0]-1,3,stop[0]+1,5),0)
    r.paint(platform_walk,theme,door_x,stop,h)
    ticket(r,*till)
    info(r,*board)
    return r


@interior("galar_wedgehurst_station_room",22,16)
def field(p):
    r=hall(p,COIN,7,(8,4),4,(14,7),(10,8),"plank")
    r.mat((2,5,6,9),2,DENIM)
    r.plants((1,4),(6,4),(11,3),(19,6),(20,13),(6,10),kind=1)
    r.couch(2,10,4)
    r.couch(14,11,4)
    r.wares(2,13,3,"blooms")
    r.desk(15,3,4,0,service=False)
    r.paint(cartons,15,3,4)
    r.read(16,3,"行李牌上盖着一座小岛和一朵雪花。拿着车票去左侧候车厅检票。")
    p.points((4,9))
    p.visitor(17,10,"背包客","hiker","我每次都在站台边等，结果这回毛辫羊先到了。","left")


@interior("galar_meetup_station_room",20,15)
def moor(p):
    r=hall(p,JADE,9,(7,4),4,(13,6),(4,6),"teak")
    r.plants((1,3),(2,8),(14,3),(17,8),(12,12))
    r.wares(2,3,2,"herbs")
    r.couch(4,9,4)
    r.appliance(14,10,3,"chart")
    r.read(15,10,"从站外石板路往右转，再沿湖边小径向北，前方就是旷野地带。")
    r.wares(2,12,3,"rolls")
    p.visitor(13,10,"旅行画家","picnicker","从这个角度看湖岸，能画下火车和整片草坡。","right")


@interior("galar_motostoke_station_room",23,17)
def factory(p):
    r=hall(p,RUBY,11,(13,4),9,(5,6),(15,8),"brick")
    r.mat((3,9,8,13),2,COIN)
    r.couch(4,10,4)
    r.couch(4,13,4)
    r.plants((1,3),(8,3),(8,8),(1,12),(20,4),(14,12))
    r.desk(16,12,5,0,service=False)
    r.paint(cartons,16,12,5)
    r.read(18,12,"零件周转箱。机擎市的工厂会把新车轮装在最后一节车厢里。")
    r.appliance(17,5,3,"work")
    p.visitor(15,12,"机械师","man","有人爱听汽笛，我倒更喜欢车轮压过接缝的那一声。","right")


@interior("galar_hammerlocke_station_room",23,16)
def keep(p):
    r=hall(p,PLUM,8,(7,4),3,(15,6),(10,7),"limestone")
    r.mat((2,6,6,9),2,PLUM)
    r.couch(2,10,4)
    r.couch(12,10,3)
    r.couch(17,10,3)
    r.plants((1,3),(6,11),(12,3),(20,3),(20,7),(15,13),kind=2)
    r.wares(1,13,3,"rolls")
    r.read(2,13,"像城墙砖一样的点心。包装上写着「在车上分给朋友吧」。")
    r.appliance(10,13,3,"gallery")
    p.visitor(18,9,"通勤的职员","gentleman","比赛日去宫门的人特别多，出了隧道还有好长一段雪路。","left")


@interior("galar_wyndon_station_room",26,17)
def terminal(p):
    r=hall(p,DENIM,12,(10,4),6,(5,6),(12,8),"promenade")
    p.data["monorail_stop"]=[20,8]
    p.points((20,8))
    r.mat((17,4,22,9),3,COIN)
    r.couch(3,10,5)
    r.couch(3,13,5)
    r.couch(16,12,5)
    r.plants((1,3),(8,8),(16,3),(15,9),(23,4),(24,11),(21,14),kind=1)
    r.appliance(18,3,3,"gallery")
    for x in (18,20,22):
        r.block(x,7,x,7)
        r.paint(punch,x,7,COIN)
        r.read(x,7,"单轨列车检票机。",monorail_gate=True)
    p.visitor(17,5,"站务员","man","普通列车在左边。身后这条单轨线只开往大厦。")
    p.visitor(6,12,"看球的孩子","schoolkid","刚刚走下车的那个，是不是参加冠军杯的选手？","right")
