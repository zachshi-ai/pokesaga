"""The boardwalk from the park to Laverre, and the Poké Ball works."""
from PIL import ImageDraw
from scipy import ndimage
import numpy as np
from .kalos import (quarter,pin,layout,patch,oval,strip,poly,route,avenue,front,marker,rail,
                    signs,resident,seat,outdoor_fixtures,place,threshold,rise,runout,
                    habitat,obstacle,pond,flowers)
from .districts import support
from .plan import cells
from .pavillon import room,rug,note,furniture,doors,install
from .parfum import connect
from .tiles import speckle,surface,sprite
from .calanques import require,mooring

threshold("14","zone_73",21,123,"down")
connect("14","laverre",(22,5),(23,82),"up")
connect("laverre","factory_gate",(26,27),(65,84),"up")
doors("laverre",("zone_201",57,70,"right"),("zone_209",15,41,"up"),("zone_210",24,41,"up"),
      ("zone_206",30,69,"up"),("zone_207",20,69,"up"),("zone_208",52,53,"up"))


def walkways(p,*spans,k="plank",style="piling"):
    """A dry approach at each end, railings on the two water edges.
    All bridge rails share the same footprint as the underlying deck."""
    for l,t,r,b in spans:
        p.square(k,(l,t,r,b))
        if r-l>b-t:
            ends=[(l+1,t-1,r-1,t-1),(l+1,b+1,r-1,b+1)]
        else:
            ends=[(l-1,t+1,l-1,b-1),(r+1,t+1,r+1,b-1)]
        for rect in ends:p.box(k,rect)
        rail(p,style,*ends)


def pools(p,mask):
    """Light catching in muddy ruts. Ripples, reeds, and patches of open
    black water differ in colour from the walkable shallow bed."""
    mask=mask&p.dry&(p.road!="plank")
    for i,j in p.reserved:mask[j,i]=False
    habitat(p,mask,"rough_terrain")
    p.rough_painted=True
    rim=mask&~ndimage.binary_erosion(mask)
    def clay(pic):
        d=ImageDraw.Draw(pic)
        for y,x in np.argwhere(mask):
            i=int(x);j=int(y)
            s=speckle(i,j,p.salt)
            shade=["#977353","#9d7a59","#976f52","#916e56"]
            col=shade[s%4]
            u=i*16;v=j*16
            d.rectangle((u,v,u+15,v+15),fill=col)
            if rim[y,x]:
                for dx,dy in [(0,-1),(1,0),(0,1),(-1,0)]:
                    if mask[y+dy,x+dx]:continue
                    a=u+(15 if dx>0 else 0);b=v+(15 if dy>0 else 0)
                    c=a+15*abs(dy);e=b+15*abs(dx)
                    d.line((a,b,c,e),fill="#8f9853",width=3)
                    d.line((a-dx,b-dy,c-dx,e-dy),fill="#bc9a69",width=2)
            a=u+2+s%4;h=v+5+(s//3)%6
            d.ellipse((a,h,a+8,h+3),fill="#706757")
            if s%3:
                d.line((a-1,h+1,a+2,h,a+7,h),fill="#d1b682")
                d.line((a+5,h+2,a+8,h+2),fill="#b8b48e")
            else:
                d.line((a,h-1,a+5,h-1),fill="#6a5845")
                d.line((a+3,h-2,a+2,h-5),fill="#c0cc7b")
            d.line((u+3,v+13,u+5,v+13),fill="#79553e")
    p.feature(clay)


def reeds(p,*points):
    for x,y in points:
        if not p.wet[y,x]:raise ValueError((p.id,"lily on bank",x,y))
    def blades(pic):
        d=ImageDraw.Draw(pic)
        for x,y in points:
            h=speckle(x,y,p.salt)
            u=x*16+7;v=y*16+10
            d.ellipse((u-8,v-2,u+7,v+3),fill="#428294",outline="#79c2c0")
            if h%3:
                for dx in (-5,-2,2,5):
                    d.line((u+dx,v+1,u+dx*2,v-6-h%6),fill="#40674f",width=3)
                    d.line((u+dx,v,u+dx*2,v-5-h%6),fill="#9cc854")
                d.line((u-1,v,u-3,v-12),fill="#f6d36a",width=2)
                d.line((u-3,v-10,u-4,v-17),fill="#8b4d39",width=3)
            else:
                d.pieslice((u-7,v-6,u+5,v+2),35,348,fill="#6ba666",outline="#356455")
                d.line((u-4,v-5,u+1,v-5),fill="#c9e37f")
                if h%2:d.ellipse((u+1,v-8,u+5,v-5),fill="#fff3db")
    p.depth.append(blades)



@quarter("14",base="moss",path="trail")
def fen(p):
    pin(p,spawn=(21,117),train=[(26,97,"left"),(28,78,"right"),(27,55,"right"),(17,35,"up")],
        side5=(12,92),side8=(40,88),side9=(12,41))
    # Rival waits on the southern park walk. The planks lead to the
    # cottage. Optional cut-throughs cross the submerged tree roots.
    spine=[(21,123),(21,111),(25,107),(25,102),(21,98),(21,90),
           (26,85),(31,85),(31,77),(26,72),(26,52),(20,46),(20,39),
           (15,34),(15,26),(20,21),(20,16),(22,14),(22,5)]
    loop=[(21,100),(17,100),(13,96),(13,92),(17,88),(22,88)]
    west=[(13,92),(10,89),(10,82),(14,78),(23,78),(26,81),(31,81)]
    east=[(31,86),(35,90),(41,90),(43,88),(43,83),(39,79),(37,79)]
    bower=[(31,78),(36,73),(37,73),(37,63),(32,58),(28,58)]
    dell=[(26,60),(21,60),(17,56),(17,49),(20,46)]
    silt=[(20,46),(14,40),(12,40),(10,38),(10,32),(15,27)]
    coppice=[(21,44),(29,44),(34,39),(34,32),(30,28),(24,28),(19,23)]
    route(p,3,*spine)
    for line in (loop,west,east,bower,dell,silt,coppice):route(p,2,*line,k="dirt")
    route(p,2,(10,23),(10,25),(15,25))
    route(p,2,(17,111),(12,106),(12,102),(16,98),k="dirt")
    p.square("promenade",(18,117,24,122),(20,112,22,117))
    p.plaza("trail",(15,106,27,114))
    p.plaza("trail",(8,23,14,27),(18,86,25,91))
    bridges=[(20,91,22,96),(30,79,32,84),(25,59,27,71),(19,37,21,42)]
    # Only the vertical spans carry the path. A short fishing pier
    # on the eastern bank ends above the pond.
    land=ndimage.binary_dilation(p.road!="",iterations=2)
    land|=oval(p,(11,102,31,121),(13,95,28,108),(8,83,28,98),(9,72,31,85),
             (24,75,49,92),(28,57,43,82),(12,43,32,61),(13,36,27,48),(9,27,38,46),
             (6,16,26,34),(14,10,27,22),(30,90,40,95))
    land|=patch(p,(6,16,15,25),(17,116,25,122),(20,123,22,123),(10,74,16,81),
                (34,72,40,81),(16,48,22,58),(23,48,30,61),(20,60,31,72),(13,106,27,113))
    land&=~oval(p,(15,81,23,86),(26,33,33,40),(29,65,33,70),
                (35,82,39,85),(22,30,26,39),(28,92,36,97))
    land&=patch(p,(5,9,51,121),(20,122,22,122),(21,123,21,123),(21,5,23,8))
    # An islet off the boardwalk requires actual Surf in both directions.
    water=oval(p,(4,57,42,73),(12,54,26,72),(14,63,28,75),
                 (25,78,37,86),(14,90,25,97),(16,37,28,42),(24,31,33,37))
    water|=patch(p,(18,92,24,95),(28,80,34,83),(19,60,33,70),(15,38,22,41))
    water&=~patch(p,(15,51,20,59),(21,51,30,58),(32,53,41,59),(34,60,39,73),
              (5,87,14,97),(23,86,26,91),(10,74,24,79),(37,77,41,82),(16,33,19,36),
              (22,72,29,78),(11,55,18,58),(38,59,44,70),(21,59,25,60),(22,43,27,46))
    water&=~oval(p,(12,65,16,69),(9,53,14,58),(31,67,38,72),(28,69,34,74))
    platform=patch(p,(19,91,23,96),(28,76,34,79),(29,79,33,86),(24,59,28,71),(18,37,22,42),
                   (28,33,34,35),(28,57,34,59),(31,35,35,41))
    land|=platform|oval(p,(12,65,16,69))
    water&=~platform
    ground=land&~water
    layout(p,ground,water=water,forest=~(ground|water))
    p.islands=True
    walkways(p,*bridges)
    p.square("plank",(28,33,34,35))
    mooring(p,28,33,34,35)
    p.road[~p.dry]=""
    front(p,"scary_house","@forest")
    marker(p,21,123,"down","zone_73")
    marker(p,22,5,"up","laverre")
    runout(p,21,123,"down")
    rise(p,21,10,23,11,2,2,"grass")
    rail(p,"white",(16,116,19,116),(23,116,26,116),(13,107,13,111),(29,108,29,112))
    rail(p,"fence",(7,24,7,27),(9,28,12,28),(24,17,24,20),(34,40,36,40),(25,48,29,48),
               (8,78,8,81),(19,75,22,75),(39,69,39,72),(38,91,41,91),(17,99,19,99),
               (26,104,28,104),(22,58,24,58),(36,76,36,78),(38,76,38,78),(37,76,37,76))
    place(p,"stump",(24,74),(19,89),(34,61),(32,30),(32,39),(12,36),(12,53),
          (41,83),(16,80),(13,65),(31,57),(19,59))
    place(p,"rock",(8,23),(15,68),(32,72),(36,70),(17,76),(34,89),(22,49),(32,42),
          (9,39),(20,18),(28,116),(28,103),(11,94))
    outdoor_fixtures(p,trees=[(19,18),(17,20),(25,22),(25,25),(16,24),(12,16),(8,16),(15,30),(9,33),(11,43),
       (25,44),(36,37),(38,41),(28,42),(14,44),(16,46),(23,53),(30,54),(37,63),
       (35,64),(40,66),(42,69),(11,79),(19,80),(19,88),(42,85),(34,74),
       (9,89),(11,91),(11,92),(27,95),(29,98),(14,104),(19,106),(28,114),
       (16,118),(26,119)],lamps=[(18,118),(24,118),(15,111),(28,110),(8,25),(13,23)])
    playground(p)
    seat(p,17,113,"绿荫隔开了远处的车声。坐在长凳上，能听见湿地里的水声。")
    seat(p,37,87,"枝叶垂下来遮住了栈桥。这里适合歇脚。")
    signs(p,(23,115,"１４号道路　｜　向北穿过湿地到香薰市。西北边的荒郊小屋有人讲故事。"),
          (23,98,"前面是湿地。褐色浅泥可以步行，蓝色深潭要冲浪。沿木桥北上不必下水。"),
          (29,87,"西　树果林和蘑菇坡　｜　东　石穴　｜　沿桥向北去香薰市。"),
          (28,72,"西侧的池心有块石头，先在岸边使出冲浪。向北走栈桥就能穿过湿地。"),
          (18,43,"北面的桥通向荒郊小屋。走东岸绕行，可在木台钓鱼。"),
          (17,26,"左边的房子里透着烛光。往北是香薰市。"))
    resident(p,26,109,"schoolkid","玩跷跷板的孩子","我们比赛从第一座木桥跑到最后一座。想绕近道的话，鞋子里准会灌满泥。","left")
    resident(p,15,98,"picnicker","采菇人","北边的蘑菇坡上有棵倒下的树。沿着水岸走就能看见。","right")
    resident(p,31,33,"fisherman","垂钓人","木台到头了。回岸上沿林间小路继续往北，也能去小屋。")
    obstacle(p,37,78,"rock",(37,79))
    grass=patch(p,(15,101,18,104),(21,100,23,103),(26,94,29,99),(10,87,14,90),
        (16,76,19,78),(24,73,28,76),(35,86,39,90),(38,62,40,67),(21,48,25,52),
        (31,38,33,41),(11,31,14,35),(17,21,21,23),(13,14,18,19),(28,105,30,108),
        (30,26,33,30))
    mud=oval(p,(8,74,15,83),(25,83,32,89),(13,86,20,91),(30,68,35,79),(33,79,45,84),
        (32,53,41,65),(11,50,23,58),(12,36,18,43),(26,38,36,44),(18,27,24,32))
    pools(p,mud)
    grass&=p.dry&~p.encounters&(p.road=="")
    for x,y in p.reserved:grass[y,x]=False
    habitat(p,grass)
    reeds(p,(12,59),(15,60),(16,60),(11,66),(12,70),(16,72),(17,72),
          (20,66),(21,66),(21,71),(23,61),(30,62),(29,69),(29,62),
          (27,83),(34,82),(18,95),(16,94),(25,94),(16,40),(25,36),(27,34),(32,32))
    p.bed("iris",(17,117,19,117),(23,117,25,117),(14,108,15,110),(25,15,26,16),
          (34,29,35,31),(6,23,7,24),(21,88,22,89))
    p.linking([(21,122),(21,117),(25,106),(21,98),(21,89),(31,85),(31,78),
               (26,72),(26,56),(20,46),(20,36),(15,29),(10,23),(22,6)])
    p.linking([(17,100),(13,95),(10,85),(13,78),(23,78),(31,85),(41,88),(37,79)])
    p.linking([(37,72),(37,61),(27,57),(18,55),(20,46),(13,41),(15,28),(24,28),(34,34),(28,34)])
    p.sail((23,75),(19,70),(15,67),(8,67),(10,61),(18,61),(23,65),(23,72))



def playground(p):
    """A low seesaw and a sandbox either side of the park entrance."""
    support(p,cells(16,110,19,110)|cells(25,111,27,112))
    def rides(pic):
        d=ImageDraw.Draw(pic)
        u=16*16;v=110*16
        ink="#534354"
        d.ellipse((u-3,v+6,u+64,v+14),fill="#c5a37a")
        d.polygon([(u+21,v+11),(u+32,v-5),(u+42,v+11)],fill="#558798",outline=ink)
        for i in range(4):
            d.line((u,v-10+i,u+63,v+5+i),fill=(ink,"#fde199","#efa553",ink)[i])
        d.ellipse((u+29,v-4,u+34,v+2),fill="#fbc65f",outline=ink)
        for a,b,col,edge in [(u+7,v-10,"#dc5747",1),(u+55,v+1,"#4f77b2",-1)]:
            d.rounded_rectangle((a-7,b-5,a+7,b),2,fill=col,outline=ink)
            d.line((a-5,b-4,a+4,b-4),fill="#ffe9c4")
            a+=10*edge
            d.line((a,b,a,b-10),fill=ink,width=3)
            d.line((a-4,b-11,a+4,b-11),fill="#679a99",width=3)
        i=25*16;j=111*16
        d.rectangle((i,j,i+47,j+31),fill="#c47c4a",outline=ink)
        d.rectangle((i+3,j+2,i+43,j+26),fill="#edbb79",outline="#8e573f")
        d.polygon([(i+9,j+18),(i+16,j+7),(i+25,j+9),(i+31,j+19)],fill="#ffdc97")
        d.line((i+12,j+19,i+31,j+19),fill="#b78153")
        d.line((i+20,j+10,i+20,j-3),fill=ink,width=2)
        d.polygon([(i+20,j-3),(i+28,j-1),(i+20,j+3)],fill="#da5952")
        d.rectangle((i+32,j+13,i+39,j+21),fill="#658fc4",outline=ink)
        for j in range(5):
            a=21*16+5+6*(j%2);b=(106+j)*16+8
            d.ellipse((a,b,a+3,b+5),outline="#c7a676")
    p.depth.append(rides)



@quarter("scary_house",kind="inside")
def bonfire(p):
    pin(p,spawn=(7,15),meet=[(8,8),(5,10),(8,12),(11,10)])
    room(p,(3,6,13,14),(5,14,11,16),(6,17,8,17),tone=3,floor="plank",
         windows=[(4,6,2),(11,6,2)])
    rug(p,(5,8,11,12),pattern=1,tone=5)
    furniture(p,("shelf",3,6,3),("shelf",11,6,3),("seat",4,13,2),("seat",11,13,2),
          ("tea",7,10,3),("green",3,11),("green",13,12),("gallery",13,8))
    support(p,cells(7,6,9,6))
    def hearth(pic):
        d=ImageDraw.Draw(pic)
        l=7*16;v=6*16
        d.rectangle((l,v-23,l+47,v+13),fill="#93645d",outline="#3e354e",width=2)
        for j in range(5):
            for i in range(4):
                a=l+i*10+2+4*(j%2)
                d.rectangle((a,v-22+j*6,a+9,v-17+j*6),fill="#bc775d",outline="#744956")
        d.rectangle((l-2,v-23,l+49,v-18),fill="#efae74",outline="#54313b")
        d.rounded_rectangle((l+11,v-10,l+36,v+12),radius=5,fill="#3a2f44")
        for i in range(5):
            a=l+14+i*4
            d.polygon([(a,v+10),(a+1,v-4+(i%2)*7),(a+5,v+10)],fill="#dd4f34")
            d.line((a+1,v+8,a+2,v+4,a+3,v+8),fill="#ffbf56")
        for q in [(8,10),(3,8),(12,6)]:
            x=q[0]*16+8;y=q[1]*16-2
            d.ellipse((x-5,y+3,x+5,y+6),fill="#7c5345")
            d.line((x,y+4,x,y-3),fill="#fbe894",width=3)
            d.ellipse((x-2,y-8,x+2,y-4),fill="#f3883d")
            d.point((x,y-7),fill="#ffffff")
    p.depth.append(hearth)
    note(p,8,6,"炉火明明燃着，门缝里却有一丝凉意。")
    note(p,13,8,"照片上的人正对着镜头微笑。照片里也挂着一张一模一样的照片。")
    p.linking([(7,16),(6,11),(6,9),(8,9),(12,8),(10,12),(8,15)])


def fallen(p,*groves):
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for l,t,r,b in groves:
            for y in range(t,b+1):
                for x in range(l,r+1):
                    if (x,y)in p.reserved or not p.dry[y,x] or p.wet[y,x] or (x,y) in p.accents:continue
                    h=speckle(x,y,p.salt)
                    if h%6<2 or p.road[y,x] and h%4:continue
                    for i in range(1+h%3):
                        m=speckle(x,y,17+i)
                        a=x*16+4+m%8;c=y*16+4+m//3%9
                        color=("#f7c34e","#d57837","#eb9954")[m%3]
                        d.line((a-3,c+1,a+2,c+1),fill="#9c5846")
                        d.line((a-2,c,a,c-2,a+2,c-1),fill=color,width=2)
                        d.point((a,c-2),fill="#fff2a1")
    p.depth.append(draw)


@quarter("laverre",base="meadow",path="promenade")
def sundown(p):
    # Market, workshops and centre are on the wide southern street.
    # Two narrow bridges cross the fishing stream to the old quarter.
    pin(p,spawn=(38,65),side1=(42,51),side3=(19,75),side8=(15,44))
    for w in p.warps:
        if w["to"]["map"]=="kalos_zone_201":w["trigger"]="step"
    route(p,3,(23,82),(23,72),(46,72),(48,70),(57,70))
    route(p,3,(23,72),(15,72),(13,70),(13,63),(19,57),(26,57),(32,51),(46,51))
    route(p,3,(26,57),(26,45),(26,27))
    route(p,3,(38,72),(38,50))
    route(p,3,(15,44),(26,44))
    route(p,3,(26,32),(29,32),(33,28),(46,28),(50,32),(50,44),(48,46),(48,51),(51,54))
    route(p,3,(38,54),(52,54),(52,70))
    route(p,2,(20,70),(20,72))
    route(p,2,(30,70),(30,72))
    route(p,2,(44,70),(44,72))
    route(p,2,(24,42),(24,44))
    route(p,2,(15,42),(15,44))
    route(p,2,(50,40),(50,42))
    route(p,2,(16,44),(16,51),(20,55),(27,55),k="trail")
    route(p,2,(28,73),(32,77),(39,77),(45,71),k="trail")
    route(p,2,(23,76),(18,76),(15,73),k="trail")
    p.plaza("promenade",(33,49,43,56),(34,69,42,75),(23,41,29,48))
    p.square("promenade",(35,50,41,55),(49,39,51,45),(49,54,53,55),(49,68,55,72),
             (26,43,27,51),(15,42,17,45),(23,70,26,73),(33,53,41,54))
    shelf=oval(p,(9,36,32,57),(20,26,34,43),(23,32,58,57),(38,25,56,44),
              (12,49,35,61),(12,60,54,78),(26,49,46,67),(44,48,56,71))
    shelf|=patch(p,(30,35,46,55),(11,34,27,45),(17,65,48,74),(20,71,26,79),
                 (46,31,55,42),(45,47,55,56),(26,69,57,71))
    shelf&=~oval(p,(19,47,23,52),(31,31,44,36),(20,60,28,65),(15,47,17,49),(11,53,16,60),
                 (40,67,43,71),(53,56,60,65),(44,73,50,81))
    shelf|=ndimage.binary_dilation(p.road!="",iterations=2)
    shelf&=patch(p,(6,26,53,77),(54,33,56,54),(54,69,57,71),(22,78,24,82))
    shelf&=~patch(p,(17,20,24,28),(28,21,32,28),(25,21,27,26))
    shelf|=patch(p,(31,45,45,49),(41,65,47,69),(17,65,23,69),(27,65,33,69),(47,35,53,40))
    stream=oval(p,(16,58,28,64),(34,55,49,64),(43,56,57,63),(9,57,17,64))
    stream|=patch(p,(9,59,55,62))
    stream&=~patch(p,(11,61,17,65),(8,62,12,67),(11,59,13,61),(14,58,19,59))
    stream&=~patch(p,(36,56,40,64),(50,56,54,64),(13,59,17,63))
    stream&=~patch(p,(40,54,50,56),(31,53,44,55),(11,58,34,58),(16,64,49,64))
    shelf|=patch(p,(36,56,40,64),(50,56,54,64),(13,58,17,63))
    layout(p,shelf&~stream,water=stream,forest=~(shelf|stream))
    p.road[~p.dry]=""
    pond(p,stream)
    walkways(p,(37,56,39,64),(51,56,53,64),style="white")
    marker(p,23,82,"down","14")
    marker(p,26,27,"up","factory_gate")
    marker(p,57,70,"right","zone_201")
    runout(p,57,70,"right")
    front(p,"gym_laverre","$belfry",mat="rose",depth=4,width=9)
    p.scenic_zoom=1.07
    p.scenic=[[38,51,11,11,99]]
    front(p,"center_laverre","@clinic",mat="rose")
    for name,form in [(204,"clover"),(206,"couture"),(207,"studio"),(208,"cress"),(209,"berry"),(210,"maple")]:
        front(p,"zone_"+str(name),"$"+form,mat="rose" if name in (204,206) else "cocoa")
    rise(p,25,35,27,36,4,4,"grass")
    rise(p,25,49,27,50,3,3)
    rail(p,"white",(22,29,24,29),(28,29,30,29),(11,42,11,45),(18,41,20,41),(30,41,30,44),
        (31,48,33,48),(43,48,45,48),(47,41,47,43),(53,41,53,43),(55,51,55,53),
        (11,67,11,69),(30,75,33,75),(40,74,42,74),(47,73,50,73),(16,74,18,74),
        (20,78,21,78),(25,78,26,78),(54,68,56,68))
    rail(p,"piling",(19,58,23,58),(29,58,34,58),(44,56,48,56),(41,64,45,64),(21,64,24,64),(29,64,33,64))
    for rect in ((11,46,14,47),(18,53,20,54),(31,46,33,49),(43,46,45,49),
        (31,55,34,56),(41,55,42,55),(47,55,48,55),(16,67,17,68),
        (24,68,26,69),(33,69,35,70),(34,75,35,76),(43,73,45,74),(54,72,55,72),
        (24,38,24,39),(44,30,46,31),(15,42,17,42)):p.bed("rose",rect)
    for rect in ((15,74,17,74),(24,75,26,76),(29,74,31,74),(32,66,35,67),(18,45,21,46),
        (27,52,28,55),(31,39,33,42),(48,42,48,44),(52,41,53,43),(24,31,24,33)):p.bed("mix",rect)
    outdoor_fixtures(p,trees=[(14,50),(11,54),(21,47),(30,39),(32,43),(29,46),(32,51),
         (46,50),(48,47),(47,44),(54,44),(55,46),(54,40),(47,35),(42,31),(35,31),
         (23,34),(30,34),(13,36),(20,39),(24,66),(27,67),(17,67),(14,66),(21,75),
         (28,76),(34,76),(42,77),(46,76),(48,68),(50,66),(35,67),(36,68),(36,76)],
        lamps=[(24,30),(28,30),(21,37),(29,37),(12,43),(21,42),(28,47),(23,55),
            (35,52),(41,52),(36,56),(40,56),(50,56),(54,56),(46,52),(54,42),
            (15,65),(19,71),(32,71),(36,66),(40,66),(49,71),(55,70),(21,74),(25,74)],
        urns=[(35,50),(41,50),(18,70),(22,70),(28,70),(32,70),(42,70),(46,70)])
    signs(p,(21,77,"香薰市　｜　左边是裁衣工坊和时装店。向右过桥就是古树下的道馆。"),
         (36,70,"北　香薰道馆　｜　东　宝可梦中心、１５号道路　｜　西　时装店。"),
         (36,51,"香薰道馆　｜　树根下的门通向香薰之馆。沿河向西，再北上到精灵球工厂。"),
         (24,46,"向北走上台阶就是精灵球工厂。西边有糖果屋，东边沿着河岸去道馆。"),
         (52,44,"树屋咖啡馆　｜　北面林荫道通往工厂，南边过桥回东市。"))
    seat(p,31,56,"金色的叶片落在水面，慢慢地打了个转。")
    seat(p,19,48,"坐在糖果工坊门前，总能闻到一点焦糖香。")
    resident(p,34,73,"beauty","模特","我先到工坊挑布料，再去旁边的店里试穿衣服。","left")
    resident(p,43,56,"fisherman","钓客","水道里下着网，孩子们在桥上看鱼。找一处没有栏杆的河岸就能下竿。","left")
    resident(p,28,33,"clerk","下班的工人","工厂门口摆着一座很大的球。沿着这里往北走就看得到。","right")
    resident(p,47,51,"youngster","小小食客","沿树旁的路往北走，咖啡馆里有热饮。","left")
    fallen(p,(22,34,54,56),(13,64,50,78),(11,40,24,56),(35,28,44,32))
    p.linking([(23,81),(20,70),(30,70),(38,72),(44,70),(56,70),(52,54),(52,40),
               (45,28),(26,33),(26,28),(24,42),(15,42),(15,53),(24,56),(38,50),
               (38,65),(38,72),(23,72)])



@quarter("factory_gate",path="pavers")
def east_yard(p):
    pin(p,spawn=(65,79),meet=[(67,67),(63,68),(61,66),(66,64)])
    route(p,3,(65,84),(65,69),(65,57),(66,56),(66,39))
    route(p,3,(55,44),(78,44))
    route(p,3,(65,70),(55,70),(52,67),(52,59),(58,53),(65,53))
    route(p,2,(55,60),(61,60),(61,66),(65,66),k="trail")
    route(p,3,(65,73),(75,73),(80,68),(80,58),(75,53),(66,53))
    route(p,2,(71,54),(71,64),(76,64),(76,60),(80,60),k="trail")
    p.square("pavers",(60,40,72,45),(61,64,69,70),(62,73,68,76))
    p.plaza("pavers",(61,50,70,56))
    land=oval(p,(53,32,79,49),(58,43,75,80),(48,52,66,75),(67,50,85,76))
    land|=patch(p,(58,31,74,44),(49,56,82,70),(60,65,70,80),(64,80,66,84),(62,74,68,80))
    land|=ndimage.binary_dilation(p.road!="",iterations=2)
    land|=patch(p,(55,35,76,45),(60,51,75,53))
    land&=~patch(p,(35,56,48,72),(83,48,90,80),(48,80,63,87),(67,80,86,90),(58,85,78,92))
    canal=oval(p,(49,45,84,52),(47,46,58,53),(74,43,86,52))&~patch(p,(64,45,68,52))
    canal&=~patch(p,(50,41,76,45),(54,51,61,53),(56,52,80,54))
    layout(p,land&~canal,water=canal,forest=~(land|canal))
    p.decorative=canal
    marker(p,65,84,"down","laverre")
    front(p,"factory","$works",mat="slate")
    walkways(p,(65,45,67,52),k="quay",style="iron")
    rise(p,64,59,66,60,2,3,"stone")
    rail(p,"iron",(56,40,56,43),(76,40,76,43),(56,45,61,45),(71,45,75,45),
         (59,51,61,51),(71,52,74,52),(61,58,63,58),(67,58,69,58),
         (61,71,63,71),(67,71,69,71),(62,77,62,79),(68,77,68,79))
    rail(p,"hedge",(55,55,61,55),(55,56,55,59),(56,62,59,62),(55,64,55,68),
         (56,66,58,66),(61,63,61,65),(58,68,61,68),(49,60,49,65),
         (59,57,59,59),(69,55,69,57),(73,55,73,62),(75,57,78,57),
         (74,63,75,63),(78,62,78,66),(71,66,76,66),(69,62,69,65),(71,68,74,68),
         (73,70,77,70),(60,74,62,74),(68,76,73,76))
    outdoor_fixtures(p,trees=[(57,38),(76,38),(79,40),(53,54),(51,56),(64,55),
        (56,74),(60,77),(70,74),(77,74),(81,70),(77,59),(59,64),(57,57)],
        lamps=[(64,40),(68,40),(59,43),(73,43),(63,45),(69,45),(63,52),
         (69,52),(62,61),(68,61),(62,69),(68,69),(63,75),(67,75),(54,68),(78,68)])
    for a in ((62,40,63,41),(69,40,70,41),(55,42,55,44),(77,42,77,43),(55,71,58,72),
            (62,78,63,79),(67,78,68,79),(72,71,75,71),(62,56,63,57),(67,56,68,57),
            (50,61,50,64),(81,62,81,65),(56,63,57,63),(74,56,78,56)):p.bed("rose",a)
    signs(p,(63,72,"精灵球工厂　｜　沿中间主路直行，过桥后走正门。两旁的花园可以绕回入口。"),
          (68,53,"访客请过桥，在精灵球标志下的正门进厂。左右两侧仅用于装卸。"))
    seat(p,60,72,"人们沿着灌木排成的球形花坛散步。")
    seat(p,74,74,"下班的铃声过后，车间的灯一盏一盏熄灭了。")
    resident(p,54,59,"schoolkid","参观的小孩","我们沿花坛比赛折返。跑到灯柱就转弯，别撞上前面的人！","right")
    resident(p,70,43,"clerk","接待员","进厂后两条传送带都有箭头。走中间的检修步道也能到另一头。","left")
    p.linking([(65,83),(65,72),(65,61),(65,53),(66,47),(66,40),
               (65,53),(54,57),(52,65),(55,70),(65,73),(76,72),(80,59),(71,54)])


doors("factory",("zone_311",5,6,"up"),("zone_312",30,6,"up"))


@quarter("factory",kind="inside")
def conveyor_floor(p):
    # Northbound on the western belt at startup. Reversing both belts
    # swaps the two shortcuts. Staff can always use the centre aisle.
    pin(p,spawn=(16,31),meet=[(17,9),(19,9),(21,9),(16,11)],
        stage={"k_factory_reward":[(17,8),(19,9)]})
    room(p,(3,6,32,28),(6,26,27,31),(12,32,20,34),(15,35,17,36),
         floor="quay",tone=2,windows=[(8,6,3),(14,6,3),(23,6,3)],zoom=1.7)
    p.land[patch(p,(15,11,17,34),(4,12,31,13),(7,25,25,27),(15,7,21,10))]="pavers"
    install(p,("packer",10,8),("conveyor",14,8),("packer",26,8),("packer",5,16),("packer",5,22),
            ("conveyor",13,16),("conveyor",19,16),("conveyor",13,22),("conveyor",19,22),
            ("packer",27,16),("packer",31,16),("packer",27,22),("packer",31,22),
            ("packer",11,30),("packer",22,30))
    furniture(p,("work",17,6,5),("shelf",3,9,3),("shelf",29,9,3),
           ("chart",3,26,3),("desk",27,26,5),("pier",13,32),("pier",19,32),
           ("green",15,33),("green",17,33))
    for x in (9,23):
        for n in (x-1,x+1):
            rail(p,"iron",(n,14,n,24))
    for x in (11,18):
        rail(p,"iron",(x,18,x+3,18),(x,20,x+3,20))
    p.data["rollers"]=[[9,14,24,-1],[23,14,24,1]]
    p.data["roller_panels"]=[[11,26],[21,12]]
    for x,y in p.data["roller_panels"]:
        support(p,{(x,y)})
        note(p,x,y,"传送带换向控制器")
        p.objects[-1]["kalos_roller"]=True
    note(p,4,26,"在红色按钮前按Ａ，传送带便会一起换向。两侧都能看到西线方向。")
    note(p,29,26,"包装检验　｜　封口零件应当居中。合格的货物放到西侧装卸口。")
    note(p,19,6,"生产记录　｜　上午十点，红色外壳生产线停止运行。")
    resident(p,8,27,"clerk","工长","绿箭头朝北，黄箭头朝南。传送带边的按钮能换方向。","right")
    resident(p,6,12,"scientist","维修员","休息室在左上角。沿墙向东走，可以去右上角的会长办公室。","down")
    p.linking([(16,35),(16,26),(9,25),(9,13),(5,7),(16,12),(17,10),(30,7),(23,13),(23,25),(16,26)])


@quarter("zone_312",kind="inside")
def director(p):
    pin(p,spawn=(7,9))
    room(p,(3,4,13,9),(6,10,8,11),floor="teak",tone=2,windows=[(5,4,2),(9,4,2)])
    rug(p,(5,5,10,9),pattern=1,tone=0)
    furniture(p,("green",3,4),("shelf",12,4,2),("gallery",7,4,2),
              ("desk",6,6,4),("seat",6,8,2),("seat",9,8),("work",3,7,2),("green",13,9))
    resident(p,11,6,"scientist","设计员","在工厂屋顶上的大球后面，还有一个小小的检修门。每年都有人上去替它补漆。","left")
    note(p,7,4,"工厂的第一张集体照。会长和工人们一起举着小小的纪念球。")
    note(p,8,6,"生产报表　｜　材料的耐冲击试验已经通过。")
    p.linking([(7,10),(11,7),(8,5),(4,6)])
