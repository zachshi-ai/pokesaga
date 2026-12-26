"""The Richissime. A staffed landing, a continuous service corridor, and
three guest floors sharing the bed and lost-property job coordinates."""
from PIL import ImageDraw
from .plan import cells
from .kalos import quarter,pin,threshold,resident,patch
from .pavillon import room,doors,furniture,note,rug,INK,GOLD,PALE,clock
from .districts import support
from .maisons import till,counter,zones

U,D,R,L="up","down","right","left"
doors("hotel",("lumiose_north_east",36,41,D),("zone_136",48,28,R))
for i in range(136,139):
    doors("zone_"+str(i),("hotel" if i==136 else "zone_"+str(i-1),18,8,L),
          ("zone_"+str(i+1),28,8,R))
threshold("zone_139","zone_138",8,20,L)


def bath(p,x,y):
    support(p,cells(x,y,x+2,y+1))
    def paint(pic):
        d=ImageDraw.Draw(pic)
        l=x*16;t=y*16
        d.rounded_rectangle((l,t-3,l+46,t+30),6,fill="#7098a3",outline=INK)
        d.rounded_rectangle((l,t-3,l+46,t+24),6,fill="#f2f4eb",outline=INK)
        d.rounded_rectangle((l+4,t,l+42,t+21),5,fill="#7fbad0",outline="#5c768f")
        d.rounded_rectangle((l+5,t+6,l+41,t+20),4,fill="#ace2df")
        for i,j in ((8,7),(26,10),(32,6),(17,14)):
            d.line((l+i,t+j,l+i+3,t+j),fill="#fcfadd")
        d.line((l+7,t+6,l+7,t-7,l+14,t-7,l+14,t+1),width=4,fill=INK)
        d.line((l+7,t+5,l+7,t-7,l+14,t-7,l+14,t-1),width=2,fill="#e0bf83")
    p.depth.append(paint)


def luggage(p,x,y,w=2):
    support(p,cells(x,y,x+w-1,y))
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for i in range(w):
            a=(x+i)*16;v=y*16
            b=v+(1 if i%2 else -2)
            body,band=[("#bd6050","#eb995e"),("#517489","#7fadc2"),("#82597d","#bf88a1")][(x+i)%3]
            d.rectangle((a+5,b-3,a+10,b+3),outline=INK,width=2)
            d.rounded_rectangle((a,b,a+14,v+14),2,fill=body,outline=INK)
            d.line((a+1,b+4,a+13,b+4),fill=INK)
            for k in (3,11):
                d.line((a+k,b+1,a+k,v+13),width=2,fill=band)
                d.point((a+k,b+4),fill=PALE)
            d.line((a+6,b+5,a+8,b+5),fill=GOLD)
    p.depth.append(paint)


def trolley(p,x,y):
    support(p,cells(x,y,x+1,y))
    def paint(pic):
        d=ImageDraw.Draw(pic)
        l=x*16;t=y*16
        for off in (4,23):
            d.ellipse((l+off,t+10,l+off+4,t+14),outline=INK,fill="#81747b")
        d.rectangle((l+1,t-7,l+30,t+10),fill="#af885a",outline=INK,width=2)
        for off in (0,6):
            d.rectangle((l+4,t-3+off,l+14,t+off),fill="#eae4cf")
            d.rectangle((l+16,t-3+off,l+27,t+off),fill="#d3e2db")
        for off in (4,10,16):
            d.rectangle((l+off,t-14,l+off+4,t-7),fill="#97c7bd",outline=INK)
            d.rectangle((l+off+1,t-16,l+off+3,t-14),fill="#b96651")
        d.rectangle((l+22,t-11,l+29,t-7),fill="#fff3d8",outline=INK)
    p.depth.append(paint)


@quarter("hotel",kind="inside")
def concierge(p):
    p.data["name"]="密阿雷大酒店・大堂"
    pin(p,spawn=(36,39),guest4=(36,30),guest5=(44,36),side1=(27,36),side6=(46,32))
    room(p,(34,40,38,41),(30,35,42,39),(27,29,45,36),(32,27,40,35),
         (24,32,29,38),(42,27,48,30),(43,31,47,38),
         windows=[(27,29,3),(33,27,2),(38,27,2),(44,27,2)],tone=3,zoom=1.83,floor="promenade")
    rug(p,(34,32,38,39),pattern=1)
    rug(p,(42,28,47,29),(25,34,29,37),(43,34,46,37),pattern=2,tone=0)
    furniture(p,("shelf",35,27,3),("green",32,27),("green",40,27),
         ("green",24,32),("green",47,31),("shelf",43,27,3),("pier",32,34),
         ("pier",40,34),("green",31,39),("green",41,39),("sofa",25,34,3),
         ("tea",25,36,2),("gallery",24,38,3),("sofa",44,34,3),("tea",45,36,2),
         ("desk",28,31,3),("green",47,38),("green",27,29),("chart",39,29,2))
    till(p,33,31,39)
    counter(p,(33,31,39,31),(28,31,30,31))
    luggage(p,28,33)
    luggage(p,42,38,1)
    resident(p,29,30,"clerk","礼宾员","寄存的手提箱请在这里取。整理客房的工作要去正中间找经理登记。")
    resident(p,43,30,"gentleman","门童","右手边上楼。二到四楼有客房，五楼是套房。","left")
    resident(p,40,37,"beauty","旅客","这儿的毛巾绣了金边，我都舍不得擦手。",L)
    note(p,40,29,"值班表　经理在正厅，礼宾处在西侧。客房部的楼梯在东北角。")
    note(p,25,38,"一张泛黄的相片。棱镜塔还没有竣工，酒店已经开张了。")
    p.linking([(36,40),(36,32),(29,32),(27,37),(43,37),(46,33),(47,28)])


@quarter(zones([136,137,138]),kind="inside")
def guests(p):
    floor=p.data["kalos_zone"]-134
    p.data["name"]="密阿雷大酒店・%dF"%floor
    tone,display,theme=[(0,"gallery","红蔷薇"),(2,"tank","蓝绣球"),(3,"tv","紫藤")][floor-2]
    pin(p,spawn=(23,10))
    room(p,(18,6,28,10),(21,11,25,33),(19,17,27,25),(7,20,39,23),
        (7,12,17,17),(12,18,14,19),(30,12,40,17),(33,18,35,19),
        (7,26,17,33),(12,24,14,25),(29,26,40,33),(33,24,35,25),
        tone=tone,windows=[(8,12,2),(13,12,3),(31,12,3),(37,12,2),(22,6,3)],zoom=1.87)
    rug(p,(19,8,27,9),(22,10,24,19),(22,24,24,32),(8,21,38,22),pattern=1)
    rug(p,(20,20,26,23),tone=5,pattern=2)
    furniture(p,("green",18,6),("green",28,6),("chart",22,6,3),
        ("green",19,17),("green",27,17),("green",19,25),("green",27,25),
        ("pier",20,19),("pier",26,19),("pier",20,24),("pier",26,24),
        ("green",7,20),("green",39,23),(display,22,33,3),
        ("bed",10,14),("bed",36,14),("bed",10,30),("green",7,12),
        ("green",40,12),("green",7,33),("green",40,33))
    for x,y in ((14,13),(31,13),(14,29)):
        rug(p,(x-1,y+1,x+2,y+3),tone=(tone+2)%6)
        furniture(p,("shelf",x,y-1,3),("sofa",x,y+1,2),("tea",x,y+3,2))
    furniture(p,("desk",8,12,2),("desk",37,12,2),("desk",8,28,2),
        ("shelf",8,26,3),("green",17,26),(display,13,26,3),("green",29,26),
        ("work",30,26,3),("shelf",37,26,3),("salon",31,31,3),("green",29,33))
    luggage(p,7,17)
    luggage(p,39,17)
    luggage(p,12,33)
    trolley(p,36,29)
    trolley(p,16,20)
    resident(p,35,30,"clerk","客房服务","三间客房在左上、右上和左下。床尾对着走廊，站到床边再开始整理。",L)
    resident(p,25,12,"woman","楼层领班","在这里可以看到过道里的亮光。找失物时记得放慢脚步。",L)
    note(p,23,6,"%dF　%s厅　左梯下到%d楼，右梯上到%d楼。\n南面是客房部，东南角为布草间。"%(floor,theme,floor-1,floor+1))
    note(p,32,31,"叠好的干净床单，最上面夹着一支%s。"%theme)
    p.linking([(19,8),(27,8),(21,7),(23,11),(9,22),(10,16),(36,16),(10,32),(33,29),(23,32)])


@quarter("zone_139",kind="inside")
def suite(p):
    p.data["name"]="密阿雷大酒店・5F 套房"
    pin(p,spawn=(11,20),side8=(29,11))
    room(p,(8,18,20,21),(11,14,18,17),(14,9,22,16),(18,16,25,19),(25,8,32,13),
         (27,14,29,16),(24,16,30,20),tone=3,windows=[(14,9,2),(19,9,3),(30,8,2)],zoom=1.93)
    p.land[patch(p,(25,8,32,13),(27,14,29,14))]="quay"
    rug(p,(10,19,18,20),(15,14,17,18),(20,16,29,18),pattern=1)
    rug(p,(18,10,21,14),pattern=2)
    bath(p,26,9)
    furniture(p,("bed",15,11),("shelf",18,9,3),("sofa",19,11,3),("tea",19,13,2),
          ("green",14,9),("green",8,18),("green",20,21),("gallery",11,14,3),
          ("green",25,8),("green",32,13),("desk",30,9,2),("shelf",30,13,2),
          ("salon",25,20,4),("tank",24,16,2),("green",30,20))
    luggage(p,14,21,3)
    note(p,30,9,"镜子上起了一层雾，擦开才发现墙上刻着一串音符。")
    resident(p,17,17,"gentleman","管家","浴室在东边的走廊尽头。你听，里面还有人在练唱。",L)
    p.linking([(9,20),(16,13),(21,14),(28,17),(29,12)])
