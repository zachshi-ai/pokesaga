"""The four restaurants. Each has a reception desk near the door,
a service aisle to the kitchen and an unoccupied battle floor."""
from PIL import ImageDraw
from .plan import cells
from .kalos import quarter,pin,resident,patch
from .districts import support
from .pavillon import room,rug,furniture,note,INK,GOLD,PALE
from .maisons import till,counter
from .coronation import field_lines
from .richissime import U,D,L,R


def table(p,x,y,cloth,courses=2):
    support(p,cells(x-1,y,x+1,y+1))
    def serve(pic):
        d=ImageDraw.Draw(pic)
        l=x*16-16;t=y*16
        d.rounded_rectangle((l,t-2,l+47,t+30),radius=5,fill="#7d5346",outline=INK)
        d.rounded_rectangle((l,t-4,l+47,t+26),radius=5,fill=cloth,outline=INK)
        d.rounded_rectangle((l+3,t-2,l+44,t+24),radius=4,outline=GOLD)
        for j in range(courses):
            u=l+12+j%2*23;v=t+11 if courses<=2 else t+5+j//2*12
            d.ellipse((u-6,v-5,u+6,v+5),fill=PALE,outline="#845d5f")
            d.ellipse((u-3,v-2,u+3,v+2),fill=["#de8348","#69a45c","#dda66c","#be565c"][j])
            d.line((u-1,v-2,u+2,v),fill="#f4d166")
        d.rectangle((l+21,t+7,l+26,t+15),fill="#85bbd3",outline=INK)
        d.line((l+23,t+8,l+23,t-1),fill="#396350")
        d.ellipse((l+20,t-4,l+26,t+2),fill="#d8748b",outline=INK)
        d.point((l+23,t-1),fill=GOLD)
    p.depth.append(serve)


def kitchen(p,x,y,length):
    support(p,cells(x,y,x+length-1,y))
    def pass_through(pic):
        d=ImageDraw.Draw(pic)
        a=x*16;t=y*16;b=a+length*16
        d.rectangle((a,t-7,b-1,t+14),fill="#a0adaa",outline=INK)
        for u in range(a,b,16):
            d.rectangle((u,t+6,u+15,t+14),fill="#788793",outline=INK)
            d.line((u+5,t+9,u+9,t+9),fill=PALE)
            if (u//16)%3:
                d.ellipse((u+2,t-5,u+13,t+4),fill="#374456",outline="#556174")
                d.ellipse((u+3,t-6,u+12,t+1),fill="#f1ac53",outline=INK)
                d.line((u+5,t-1,u+9,t-4),fill="#faf9c7",width=2)
            else:
                d.rectangle((u+2,t-7,u+14,t+1),fill="#e9e4cd",outline=INK)
                d.ellipse((u+2,t-10,u+14,t-5),fill="#b0dece",outline=INK)
                d.line((u+6,t-11,u+10,t-11),fill=INK,width=2)
    p.depth.append(pass_through)


def host(p,desk,hint):
    x,y=desk
    till(p,x-1,y,x+1)
    counter(p,(x-1,y,x+1,y))
    board=x-3 if x==12 else x+3
    furniture(p,("desk",board,y,2))
    note(p,board,y,hint)
    p.linking([(x,y+1),(board,y+1)])


@quarter("zone_141",kind="inside")
def nah(p):
    pin(p,spawn=(15,38),guest4=(15,32))
    room(p,(6,22,23,32),(9,31,21,37),(13,38,17,40),(8,18,18,21),(19,20,22,21),
          tone=5,windows=[(8,18,3),(15,18,2),(20,20,2)],zoom=1.85)
    rug(p,(13,34,17,37),(7,25,11,30),(19,25,22,30),pattern=1)
    host(p,(15,33),"一星餐厅　双打套餐，共三道。每道菜的最佳享用时间都是第二回合。")
    field_lines(p,15,27,"#bf7157",39)
    kitchen(p,11,19,5)
    furniture(p,("shelf",17,18,2),("green",8,18),("green",22,20),("green",6,22),
        ("green",6,32),("green",23,32),("green",9,37),("green",21,37),
        ("sofa",8,24,3),("sofa",19,24,3),("sofa",10,36,2),("shelf",18,37,3))
    table(p,9,27,"#da9264")
    table(p,21,27,"#da9264")
    resident(p,14,21,"clerk","厨师","我做的第一道菜，刚摆上桌就要趁热吃。第二回合出手可得利落。")
    resident(p,10,30,"camper","客人","只要两只能上场的伙伴，就可以点一星套餐。",U)
    p.linking([(15,39),(15,34),(15,28),(14,22),(9,29),(21,29)])


@quarter("zone_126",kind="inside")
def yeah(p):
    pin(p,spawn=(15,38),guest4=(12,32))
    room(p,(4,16,25,28),(9,29,23,37),(13,38,17,40),(12,13,18,16),(5,29,8,31),
         windows=[(5,16,3),(13,13,3),(21,16,3)],tone=1,floor="promenade",zoom=1.84)
    rug(p,(14,28,17,37),(11,34,13,35),(5,20,10,28),(20,20,24,28),pattern=1)
    host(p,(12,33),"二星餐厅　四道料理，可选三打或轮盘。结账后从右边的过道进场。")
    field_lines(p,15,23,"#527a80",50)
    kitchen(p,12,15,7)
    furniture(p,("green",5,16),("green",25,16),("green",5,31),("green",23,37),
        ("green",9,37),("green",19,16),("shelf",8,16,3),("tank",19,30,4),
        ("sofa",19,34,3),("tea",20,36,2),("shelf",9,31,2),("pier",11,29),("pier",19,29))
    for x in (7,22):
        for y in (20,26):
            table(p,x,y,"#6da699",4)
            furniture(p,("sofa",x-1,y-2,3),("seat",x-2,y+1))
    resident(p,16,17,"clerk","厨师","第一道菜端起来容易。第二道菜要等汤汁刚好被吸收，轮盘的客人可得多等一会儿。")
    resident(p,19,22,"gentleman","常客","这里的过道够宽，三个伙伴并排走都没问题。",R)
    resident(p,21,32,"woman","领位员","已经点过菜的客人，回到领班那里就能继续用餐。",L)
    p.linking([(15,39),(12,34),(16,30),(15,23),(7,22),(22,23),(16,18),(21,31)])


@quarter("zone_140",kind="inside")
def wow(p):
    pin(p,spawn=(15,38),guest4=(15,31))
    room(p,(12,36,18,40),(7,26,23,36),(5,16,25,27),(10,11,20,18),
        (3,22,6,30),(24,22,27,30),tone=3,floor="promenade",
        windows=[(10,11,2),(14,11,3),(19,11,2),(6,16,3),(22,16,3)],zoom=1.8)
    rug(p,(13,33,17,38),(4,23,9,28),(21,23,26,28),tone=0,pattern=1)
    rug(p,(11,18,19,27),tone=3,pattern=1)
    field_lines(p,15,22,"#f9d197",52)
    kitchen(p,11,13,9)
    host(p,(15,32),"三星餐厅　五道料理。双打、三打、轮盘均可。预约后请从领班两旁绕到中庭。")
    for x in [8,22]:
        for y in (19,25):
            table(p,x,y,"#ae6781",4)
            furniture(p,("sofa",x-1,y-2,3),("seat",x-2,y+1),("seat",x+2,y+1))
    furniture(p,("green",10,11),("green",20,11),("green",5,16),("green",25,16),
        ("green",3,30),("green",27,30),("green",7,36),("green",23,36),
        ("shelf",13,29,5),("sofa",8,32,3),("sofa",20,35,3),("tea",9,34,2),
        ("pier",11,16),("pier",19,16),("pier",11,29),("pier",19,29),
        ("pier",12,36),("pier",18,36))
    resident(p,12,14,"clerk","厨师","轮盘套餐的最后一道是甜点。听到最后的铃声时，冰沙刚好开始融化。")
    resident(p,18,14,"clerk","领位员","每张桌上都有一张手写的卡片。那是上一位客人留下的用餐感想。")
    resident(p,22,28,"beauty","客人","为了第一口的温度，连对手换人的时候我也在数回合。",U)
    note(p,8,19,"卡片上只有一行小字　「喜欢蘑菇的伙伴今天可要高兴坏了！」")
    p.linking([(15,39),(15,33),(11,31),(15,25),(22,21),(12,15),(8,21),(19,31)])



def carousel(p,l,t,r,b):
    """The moving plates sit on a solid counter, never on walk tiles."""
    rail=cells(l,t,r,t)|cells(l,b,r,b)|cells(l,t,l,b)|cells(r,t,r,b)
    # Cooks work behind the refrigerated island and the guests sit outside.
    support(p,rail)
    p.art["sushi_rail"]=[l,t,r,b]
    def draw(pic):
        d=ImageDraw.Draw(pic)
        x=l*16+8;y=t*16+7;u=r*16+8;v=b*16+7
        for width,color in ((16,INK),(14,"#ba6846"),(12,"#f6b970"),(10,"#54576c"),(8,"#696f7b")):
            w=width//2
            d.rounded_rectangle((x-w,y-w,u+w-1,v+w-1),radius=7,outline=color,width=width)
        for offset in range(6,u-x,8):
            for j in (y,v):d.line((x+offset,j-3,x+offset,j+2),fill="#505267")
        for offset in range(6,v-y,8):
            for j in (x,u):d.line((j-3,y+offset,j+2,y+offset),fill="#505267")
    p.depth.append(draw)


@quarter("sushi_high_roller",kind="inside")
def sushi(p):
    p.data["name"]="高级寿司店・回转餐厅"
    pin(p,spawn=(14,39),guest4=(14,34))
    room(p,(12,38,16,41),(7,28,22,37),(5,13,24,28),(10,10,19,13),
         tone=0,floor="teak",windows=[(6,13,3),(20,13,3),(13,10,3)],zoom=1.82)
    field_lines(p,14,30,"#f8cd89",43)
    rug(p,(12,36,16,39),(6,17,8,26),(21,17,23,26),pattern=1)
    host(p,(14,35),"高级寿司店　五道寿司，上菜速度很快。寿司台围着水族箱转，人从两旁过道走。")
    kitchen(p,11,12,7)
    # The central tank fills the entire dry island. There is no cell to
    # accidentally respawn inside if a previous save is upgraded.
    carousel(p,10,18,19,22)
    support(p,cells(11,19,18,21))
    def aquarium(pic):
        d=ImageDraw.Draw(pic)
        u=176;v=304
        d.rounded_rectangle((u,v,u+127,v+47),radius=4,fill="#447a98",outline=INK)
        d.rounded_rectangle((u+3,v+2,u+124,v+44),radius=4,fill="#539bb4",outline="#a5ebe6")
        for x in range(8,121,17):
            d.ellipse((u+x-5,v+36,u+x+7,v+42),fill="#2d736e")
            d.line((u+x,v+39,u+x+2,v+28,u+x-2,v+24-x%8),fill="#86cc91",width=2)
            d.ellipse((u+x-1,v+18-x%6,u+x+2,v+21-x%6),outline="#ace5da")
        for x,y,color in [(18,12,GOLD),(43,24,"#eb825f"),(69,10,PALE),(95,19,"#f29b69")]:
            d.polygon([(u+x-11,v+y-4),(u+x-4,v+y),(u+x-11,v+y+4)],fill=color,outline=INK)
            d.ellipse((u+x-6,v+y-4,u+x+6,v+y+4),fill=color,outline=INK)
            d.point((u+x+3,v+y-1),fill=INK)
        for i in (9,13,57,114):d.line((u+i,v+12,u+i+7,v+5),fill="#cfeceb",width=2)
    p.depth.append(aquarium)
    for x in (11,13,16,18):
        furniture(p,("seat",x,17),("seat",x,23))
    furniture(p,("green",5,13),("green",24,13),("green",7,37),("green",22,37),
        ("green",5,28),("green",24,28),("pier",9,27),("pier",20,27),
        ("gallery",6,15,3),("gallery",20,15,3),("sofa",8,34,3),("shelf",20,35,3))
    for x in (7,22):
        table(p,x,24,"#608680")
        furniture(p,("sofa",x-1,22,3))
    resident(p,16,14,"clerk","厨师","绿盘配了柑橘，橘色的是今天早上现切的。等它们转回来的时候别错过了。")
    resident(p,20,20,"sailor","客人","我看这几条小鱼比看盘子转得还起劲。",L)
    resident(p,8,20,"woman","服务员","领班就在入口旁，订了位可以先去见他。",R)
    note(p,14,22,"水族箱里浮起一串气泡，一只盘子刚好转到你面前。")
    p.linking([(14,40),(14,36),(11,34),(14,30),(14,23),(9,20),(16,15),(21,21)])
