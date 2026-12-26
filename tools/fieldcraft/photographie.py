"""Two distinct ways of looking at a landscape. Light, pose and shoot
in the video studio or follow a photographer's contact sheets west to east."""
from PIL import Image,ImageDraw
from .plan import cells
from .kalos import quarter,pin,resident,threshold,patch
from .pavillon import room,rug,furniture,note,INK,GOLD,PALE
from .passages import desk,tripod,backdrop,guide
from .richissime import U,D,L,R
from .maisons import till,counter
from .atelier import rack,glass
from .districts import support
from .galerie import landscape
from .brasserie import table

threshold("zone_107","zone_108",2,28,L)
threshold("zone_108","zone_107",14,34,D)
threshold("zone_124","lumiose_south_west",6,16,D)


def proof(p,x,y,subject,caption,scale=1):
    support(p,cells(x-2*scale,y,x+2*scale,y))
    def lightbox(pic):
        d=ImageDraw.Draw(pic)
        u=16*x+8;v=16*y+5;w=32*scale
        d.rectangle((u-w-6,v-w-6,u+w+5,v+7),fill="#58485e",outline=INK)
        d.rectangle((u-w-3,v-w-3,u+w+2,v+3),fill="#ffffe3",outline="#b4d5cf")
        view=landscape(subject)
        if scale>1:view=view.resize((w*2,w),Image.Resampling.NEAREST)
        pic.paste(view,(u-w,v-w))
        for dx in (-w,w-1):
            d.rectangle((u+dx-2,v-w-8,u+dx+1,v-w-3),fill="#769398",outline=INK)
            d.line((u+dx-1,v-w-7,u+dx-1,v-w-6),fill=PALE)
    p.depth.append(lightbox)
    note(p,x,y,caption)


def tape(p,x,y):
    def draw(pic):
        d=ImageDraw.Draw(pic)
        u=x*16+8;v=y*16+10
        for i in (-1,1):
            d.line((u-6,v+6*i,u+6,v-6*i),fill="#804439",width=4)
        for i in (-1,1):d.line((u-6,v+6*i,u+6,v-6*i),fill=GOLD,width=2)
    p.depth.append(draw)
    p.linking([(x,y)])


@quarter("zone_107",kind="inside")
def reception(p):
    p.data["name"]="宣传片摄影棚・接待处"
    pin(p,spawn=(12,32))
    room(p,(5,16,21,28),(2,26,6,30),(7,29,18,31),(10,32,14,34),
        (7,13,16,16),(22,20,24,26),windows=[(7,13,3),(14,13,3),(17,16,1)],
        tone=2,zoom=1.88,floor="promenade")
    rug(p,(10,25,14,31),(3,27,9,29),(18,21,23,25),(9,16,15,19),pattern=1)
    desk(p,12,24)
    furniture(p,("work",10,14,4),("desk",9,17,6),("seat",10,16),("seat",13,16),
        ("green",5,16),("green",5,25),("green",21,16),("green",2,30),("green",18,31),
        ("green",24,20),("green",24,26),("green",7,31),("green",7,13),
        ("sofa",18,21,3),("tea",19,23,2),("seat",21,23),("shelf",16,31,2),
        ("display",7,26,2),("sofa",15,28,3),("shelf",5,20,3),("gallery",18,26,4))
    for x in (6,8):tripod(p,x,23,x==6)
    proof(p,19,18,0,"练习镜头　镜头固定不动，等左边的路灯自己亮起来。")
    resident(p,12,23,"clerk","接待员","摄影棚从左边进去。里面的地板上贴了三个叉号，站好以后往北看。")
    resident(p,12,16,"woman","剪辑师","我剪了两版片尾。夜景慢慢暗下来的这一版更好些。",U)
    resident(p,18,23,"beauty","试镜的女孩","我总在开拍的时候眨眼睛。又要重新来了。",R)
    note(p,7,26,"器材借用簿　「带三脚架的摄影机和两盏灯，录制后请放回标线内。」")
    p.linking([(12,33),(12,25),(3,28),(7,24),(12,18),(19,19),(18,24)])


def runway(p,x,y,w,h,color,edge):
    def lay(pic):
        d=ImageDraw.Draw(pic)
        a=x*16-w*8+8;b=y*16
        d.rounded_rectangle((a,b,a+w*16-1,b+16*h-1),radius=7,fill=color,outline=edge,width=2)
        for i in range(5,w*16-4,8):
            d.rectangle((a+i,b+16*h-6,a+i+2,b+16*h-5),fill=PALE)
        for j in range(3,h):
            for side in (a+4,a+w*16-8):d.rectangle((side,b+j*16-3,side+2,b+j*16+1),fill=GOLD)
    p.depth.append(lay)


@quarter("zone_108",kind="inside")
def sets(p):
    p.data["name"]="宣传片摄影棚・录制厅"
    pin(p,spawn=(14,32))
    room(p,(6,19,35,30),(9,16,31,18),(12,31,16,34),(16,10,26,16),
        (18,8,24,11),(27,13,30,16),(32,17,38,26),(4,22,7,27),
        windows=[(12,16,2),(37,17,2)],tone=4,floor="teak",zoom=1.76)
    # Frame the backdrop as the actor steps on the cross, and return
    # to the normal shoulder view as they step back into the aisle.
    p.art["field_framing"]["views"]=[[x,y,4,5,36] for x,y in [(10,23),(21,13),(32,23)]]
    rug(p,(12,25,16,32),(17,23,31,27),(19,16,23,22),pattern=1)
    for x,y,film,mat,edge,label in [
        (21,10,3,"#724363","#e29879","花园的灯刚刚亮起。站到中央，目光落到窗台的高度。"),
        (10,20,1,"#397d9a","#b6dec7","海港的清晨。画面北侧已经留了船帆，人物要靠近镜头。"),
        (32,20,6,"#bf734f","#faca62","热风穿过麦田。导演在画面右侧留了一点空。")]:
        runway(p,x,y,9,6,mat,edge)
        proof(p,x,y,film,label,2)
        tape(p,x,y+3)
        for delta in (-4,4):tripod(p,x+delta,y+4,True)
        tripod(p,x+2 if x==21 else x+1,y+6)
    furniture(p,("sofa",7,29,4),("green",6,30),("shelf",17,30,3),
        ("gallery",4,23,2),("work",21,28,5),("seat",22,29),("seat",25,29),
        ("work",27,13,4),("shelf",37,18,2),("green",35,30),("shelf",31,29,4),
        ("desk",16,18,2),("display",29,15,2),("sofa",26,23,2),("tea",26,25,2),
        ("green",4,27),("green",38,26),("green",37,26),("green",27,16))
    for x,color in [(17,"#8ed9d0"),(25,"#80b798")]:rack(p,x,21,color)
    glass(p,(17,24),(37,22),(5,25))
    resident(p,21,26,"man","导演","换好衣服沿地毯走。右手边是风车，左边是海港，走到最里面是夜景。",U)
    resident(p,24,17,"man","摄影师","就在台前的记号上。想象你正在看第一簇烟花。",L)
    resident(p,34,27,"woman","摄影助理","温暖的风吹过麦田那一刻，光刚好擦过头发。",U)
    resident(p,11,27,"camper","水手演员","我明明在拍海港的镜头，刚才却听见麦田那边叫我看风车。",U)
    note(p,23,28,"三个分镜按顺序排在了监视器上。")
    p.linking([(14,33),(14,27),(10,23),(10,21),(17,23),(21,13),(21,11),(29,18),(32,23),(32,21),(37,24),(22,27)])


# The shutterbug club is a long print gallery, not one enormous table.
# The central lane stays clear for the walk back. The staff can also
# escort the player between exhibits without leaving the map.
@quarter("zone_124",kind="inside")
def long_prints(p):
    p.data["name"]="快门咖啡馆・摄影长廊"
    pin(p,spawn=(6,14))
    room(p,(3,6,15,13),(5,14,8,16),(16,8,23,11),(22,5,35,14),
          (36,7,42,12),(43,5,55,14),(56,8,63,11),(64,5,77,14),
          (78,7,84,12),(85,6,97,13),(87,4,92,6),(89,14,94,15),
          tone=5,windows=[(5,6,3),(13,6,2),(17,8,3),(24,5,2),(31,5,2),
               (45,5,2),(52,5,2),(57,8,4),(66,5,2),(74,5,2),(87,4,1),(94,6,2)],
          zoom=1.9)
    rug(p,(5,10,7,14),(16,9,21,10),(36,9,42,10),(56,9,63,10),(78,9,84,10),
         (86,8,95,12),pattern=1)
    desk(p,7,9,5)
    furniture(p,("green",3,6),("green",3,13),("shelf",10,6,3),("green",15,6),
        ("sofa",11,8,3),("tea",11,10,2),("seat",13,10),("green",15,13),
        ("sofa",11,13,3),("display",8,13,2))
    guide(p,7,8,"prints","clerk","咖啡师","先看哪一组底片？")
    note(p,9,13,"展签　从西向东，林间小路、春汛、雪水，最后有一间临窗茶室。")
    for x,subject,title,text in [
        (28,2,"林间小路","两排树影在午后碰到一起。摄影师要早起才能拍到中间的阳光。"),
        (49,4,"春汛","长时间曝光，河水就像白雾，近处的石头却还是那样硬。"),
        (70,5,"雪水","相纸上留得最白的地方，恰好就是山顶第一次落雪的地方。")]:
        proof(p,x,6,subject,"《"+title+"》　"+text)
        rug(p,(x-3,8,x+3,12),tone={28:4,49:1,70:2}[x],pattern=2)
        furniture(p,("green",x-5,5),("green",x+5,5),("green",x-5,14),
            ("green",x+5,14),("sofa",x-2,12,5),("pier",x-5,8),("pier",x+5,8))
        guide(p,x+4,11,"prints","clerk","导览员",text,L)
        if x==28:
            resident(p,x-3,8,"picnicker","徒步者","石头晒热了，坐下来，鞋上有浓浓的松脂香气。",U)
            furniture(p,("gallery",x-4,7,2))
        elif x==49:
            resident(p,x-4,11,"fisherman","钓客","这样的水流，连钓竿都拿不稳。我改用照相机了。",R)
            furniture(p,("display",x+3,7,2))
        else:
            tripod(p,x-3,7)
            resident(p,x-3,8,"woman","摄影助理","最后一排从玻璃上看过去。你瞧，镜头刚好能框住山顶。",U)
        p.linking([(x-4,10),(x,7),(x,11),(x+3,11),(x+4,10)])
    for x in (39,81):
        furniture(p,("shelf",x-1,7,3),("green",x-3,7),("green",x+3,7),
            ("seat",x-2,12),("seat",x+2,12),("display",x-1,12,3))
    note(p,39,12,"老照相机的皮套，边缘磨得发亮。")
    note(p,81,12,"一支长长的白色镜头，取景器正对着天花板。")
    proof(p,90,6,8,"明信片　「去百刻市看一眼水中的日晷吧。」")
    furniture(p,("green",85,6),("green",97,6),("green",85,13),("green",97,13),
        ("sofa",86,8,2),("sofa",93,8,3),("display",89,14,2),("shelf",92,15,3))
    table(p,94,10,"#d78262")
    table(p,87,11,"#d4945e")
    guide(p,91,12,"prints","man","摄影师","哪一张最打动你？想再看看，我可以带路。",U)
    resident(p,95,12,"old_woman","茶客","杯子里的水面上，好像也映出了蓝色的日晷。",U)
    p.art["photo_gallery"]=[[7,10],[28,8],[49,8],[70,8],[90,8]]
    p.linking([(6,15),(7,10),(28,10),(49,10),(70,10),(90,10),(91,11),(90,7)])
