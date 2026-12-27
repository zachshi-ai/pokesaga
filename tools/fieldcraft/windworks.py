"""The last projected models on the north and west coasts.

Choose the line of the actual footings before composing each sprite.
The loading bay, windmill, lighthouse and glasshouses share no doors.
"""
from math import sin,cos,pi
from PIL import Image,ImageDraw
from .tiles import sprite,surface,speckle
from .bungalows import FOLDER,uri
from .districts import retire,support,fixture
from .plan import cells
from .habitation import exhibit

INK="#35344b"
LIGHT="#fff4cc"
BRASS="#f4b254"
SEA="#46829b"
GLASS="#9de2e7"
FACES={"4":("9691961a","dc2167aa"),"nimbasa":("fc780894",),
       "icirrus":("06b137d6",),"driftveil":("5ed1ccce",),
       "mistralton":("23b0dc27","1e5c8682")}


def install(p,key):
    if key not in FACES:return
    if p.region=="b2" and key=="driftveil":return
    retire(p,*FACES[key])
    if key=="4":works(p)
    if key=="nimbasa":southern_pass(p)
    if key=="mistralton":gardens(p)
    if key=="icirrus":
        animate(p,"windmill",34,41,5,3)
        for i in range(33,36):exhibit(p,i,41,"叶片正转。贴着池边走时，也能听见石磨转动的声音。")
    if key=="driftveil":
        landing(p)
        animate(p,"lantern_tower",59,29,3,3)
        exhibit(p,59,29,"灯窗里一阵一阵地亮起来。海风顺着梯级往上吹。")


def create():
    for t in range(16):
        light(t).save(FOLDER/f"lantern_tower_{t:02d}.png")
        windmill(t).save(FOLDER/f"windmill_{t:02d}.png")
        for east in (False,True):
            name="reed_mill" if east else "ridge_mill"
            tower(t,east).save(FOLDER/f"{name}_{t:02d}.png",optimize=True)


def light(t):
    # The lamp sweeps within its own glass housing, never across the
    # neighbouring water. The red sash also distinguishes it from a clinic.
    im=Image.new("RGBA",(56,105))
    d=ImageDraw.Draw(im)
    d.ellipse((4,86,51,103),fill="#845f51",outline=INK)
    d.ellipse((5,81,50,99),fill="#bb9477",outline=INK)
    for v in range(33,91):
        r=12+(v-33)//10
        red=47<=v<58 or 71<=v<82
        ramp=("#93364a","#ce4852","#f98964") if red else ("#878288","#d2c2ad",LIGHT)
        d.line((27-r,v,28+r,v),fill=INK)
        d.line((28-r,v,27+r,v),fill=ramp[0])
        d.line((28-r,v,20+r,v),fill=ramp[1])
        d.line((29-r,v,13+r,v),fill=ramp[2])
    for x,y in [(32,65),(20,42),(24,87)]:
        d.rounded_rectangle((x-4,y-5,x+4,y+4),2,fill="#355670",outline=INK)
        d.line((x-3,y,x+2,y-4),fill=GLASS,width=2)
        d.rectangle((x-5,y+4,x+5,y+5),fill=INK)
    d.ellipse((6,26,49,38),fill=SEA,outline=INK)
    d.rectangle((6,28,49,32),fill="#527089",outline=INK)
    d.line((7,30,48,30),fill=GLASS)
    d.rectangle((14,12,41,31),fill="#3e536b",outline=INK)
    for i in range(3):
        x=16+8*i
        d.rectangle((x,14,x+6,28),fill=SEA)
        d.line((x,20,x+5,15),fill=GLASS)
    x=17+round(21*(1+sin(t*pi/8))/2)
    for j in range(3):
        r=6-2*j
        d.ellipse((max(15,x-r),21-r,min(40,x+r),21+r),fill=(BRASS,"#fff3a2","#ffffff")[j])
    for a in (15,23,31,39):d.line((a,13,a,29),fill=INK)
    d.line((28,2,28,9),fill=INK,width=2)
    d.ellipse((26,0,30,4),fill=BRASS,outline=INK)
    d.polygon(((10,14),(27,5),(44,14)),fill="#c34949",outline=INK)
    d.line((16,12,26,7),fill="#ff9b66",width=2)
    for x in range(7,52,8):
        d.line((x,24,x,32),fill=INK,width=2)
    d.line((6,24,49,24),fill=LIGHT)
    d.line((6,32,49,32),fill=INK)
    return im


def windmill(t):
    im=Image.new("RGBA",(80,56))
    d=ImageDraw.Draw(im)
    # North of the wetland, the mill sits across a three-deep stone
    # floor. Leave only a small overhang above the back edge.
    d.rounded_rectangle((1,40,78,55),5,fill="#4f7265",outline=INK)
    for i in range(3):
        for x in range(4+(i%2)*3,70,11):
            y=40+i*4
            d.rectangle((x,y,x+10,y+4),fill="#ad9381",outline="#674b48")
            d.line((x+1,y+1,x+8,y+1),fill="#e9cfa6")
    d.rectangle((6,20,72,41),fill="#ffdfa3",outline=INK)
    for x in (8,21,49,57,69):d.line((x,23,x,41),fill="#8b5441",width=3)
    for x in (15,63):
        d.rectangle((x-4,29,x+4,38),fill=SEA,outline=INK)
        d.line((x-2,33,x+2,30),fill=GLASS,width=2)
    d.polygon(((1,25),(9,12),(69,12),(78,25)),fill="#af4b4b",outline=INK)
    for j in range(3):
        d.line((10-j*2,13+j*4,68+j*2,13+j*4),fill="#fa9963",width=2)
    d.line((2,25,77,25),fill=INK,width=2)
    d.polygon(((18,46),(26,13),(52,13),(61,46)),fill="#fee7b1",outline=INK)
    d.polygon(((48,15),(52,15),(60,45),(51,45)),fill="#bd8061")
    d.polygon(((18,15),(39,4),(60,15)),fill="#ce644f",outline=INK)
    d.line((23,17,55,17),fill="#975549",width=2)
    for a in (25,52):
        d.line((a,32,a,40),fill="#9a7662",width=4)
    d.rectangle((20,42,59,45),fill="#735649",outline=INK)
    for k in range(4):
        phase=pi/2*(t/16.+k)
        def spoke(a,b):return round(39+a*cos(phase)-b*sin(phase)),round(25+a*sin(phase)+b*cos(phase))
        d.polygon([spoke(a,b) for a,b in [(5,0),(7,-5),(22,-7),(23,0)]],fill=LIGHT,outline=INK)
        d.line((spoke(0,0),spoke(24,0)),fill=INK,width=2)
        d.line((spoke(5,-1),spoke(22,-1)),fill=BRASS)
        for z in (10,14,18):d.line((spoke(z,-1),spoke(z,-5)),fill="#b98454")
    d.ellipse((34,20,44,30),fill="#91704c",outline=INK)
    d.ellipse((36,22,42,28),fill=BRASS,outline=INK)
    d.point((38,24),fill=LIGHT)
    return im


def animate(p,key,x,y,w,h):
    frames=[uri(f"{key}_{j:02d}")for j in range(16)]
    p.art.setdefault("prop_cycles",{})[frames[0]]=frames
    foot=cells(x-w//2,y+1-h,x+w//2,y)
    masonry(p,x,y,w,h)
    assert foot<=p.hard and foot.isdisjoint(p.reserved),(p.id,foot-p.hard,foot&p.reserved)
    fixture(p,frames[0],x,y,width=w,depth=h,anchor=[sprite(frames[0]).width//2,sprite(frames[0]).height])


def gardens(p):
    """The central service path and five side paths have room for one
    person each. Low glass keeps a gardener visible from either side."""
    from .districts import pickups
    hatches=pickups(p.data)
    styles=[
        ("#27735b","#78bc53","#aeeb77","#fa6770","红果刚熟。棚顶一开，风就把果子的香味送到跑道边。"),
        ("#287c78","#54ab80","#c3ec74","#ffe998","黄花朝着东面开。工人用小刷子给它们授粉。"),
        ("#3c7283","#67b6a4","#abe5aa","#bea2ef","一行淡紫色的花，叶片上还沾着水。"),
        ("#307957","#82af53","#c5e876","#ff9f4c","瓜藤顺着竹架往上爬，几只圆瓜用绳网兜住了。"),
        ("#387353","#67a14c","#e4ea80","#f9fada","白花刚开，旁边的水管还在往下滴水。"),
        ("#296878","#62aea3","#aff096","#ee8fc4","粉色的花苞还没打开。有人把遮阳帘卷到了一边。")]
    for i,(_,_,_,_,line) in enumerate(styles):
        x,y=6+9*(i%2),76+5*(i//2)
        bed=cells(x,y,x+7,y+3)
        assert bed<=p.hard
        support(p,bed-hatches)
        # Inspect from either end and from the middle of each aisle.
        # Keep explanatory labels off the item panels in both eras.
        face=x+4 if y==86 else x+3
        flank=y+1 if i==3 else y+2
        for spot in [(x+3,y),(x+4,y),(face,y+3),(face+1,y+3),(x,y+2),(x+7,flank)]:
            assert spot not in hatches
            exhibit(p,*spot,line)
    def grow(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(cells(5,75,23,90)|cells(14,72,14,74)):
            if (x,y) in p.hard:continue
            u=x*16;v=y*16
            pic.paste(surface("trail",speckle(x,y,21)%7),(u,v))
            if x in (5,14,23):
                if y%5==0:
                    d.ellipse((u+3,v+4,u+11,v+12),fill="#cab685",outline="#9c885e")
                    d.line((u+5,v+6,u+9,v+6),fill=LIGHT)
        for i,(dark,leaf,lime,hue,_)in enumerate(styles):
            x=6+9*(i%2);y=76+5*(i//2)
            l=x*16;t=y*16;r=l+127;b=t+63
            d.rounded_rectangle((l,t,r,b),radius=4,fill="#536879",outline=INK)
            d.rectangle((l+2,t+5,r-2,b-10),fill="#619ca4",outline=INK)
            d.rectangle((l+3,t+26,r-3,t+48),fill="#428d83",outline=INK)
            d.rectangle((l+2,b-12,r-2,b-2),fill="#a88562",outline=INK)
            d.line((l+3,b-9,r-3,b-9),fill="#d4a776",width=2)
            for j in (0,1):
                for k in range(11):
                    seed=speckle(i,j,k)
                    u=l+10+k*11;v=t+20+j*26-seed%6
                    d.ellipse((u-6,v-4,u+6,v+6),fill=dark)
                    d.ellipse((u-5,v-5,u+4,v+2),fill=leaf)
                    d.line((u-4,v,u-1,v-4,u+3,v-4),fill=lime,width=2)
                    if seed%4:
                        d.ellipse((u-2,v-3,u+3,v+2),fill=hue)
                        d.line((u,v-1,u+1,v-1),fill=LIGHT)
            # The skylights are tilted glass. The back stays flush with
            # the collision line so a player walking behind is visible.
            for k in range(8):
                u=l+4+k*15
                d.line((u,t+12,u+6,t+6),fill=GLASS,width=2)
                d.line((u+8,t+34,u+12,t+30),fill=GLASS,width=2)
                d.line((u+12,t+35,u+13,t+34),fill=LIGHT)
            for u in range(l+3,r,24):
                d.line((u,t+2,u,t+46,u+1,b-2),fill=INK,width=5)
                d.line((u,t+2,u,t+46,u+1,b-2),fill="#94b8b9",width=3)
                d.line((u-1,t+3,u-1,t+46),fill="#e5f6d9")
            for v in (t+1,t+24,t+49):
                d.rectangle((l+1,v,r-1,v+4),fill="#6690a1",outline=INK)
                d.line((l+2,v+1,r-2,v+1),fill="#cef7ed")
            for a in (l+28,l+77):
                d.rectangle((a,t+4,a+19,t+10),fill="#617889",outline=INK)
                d.line((a+1,t+8,a+17,t+8),fill=GLASS)
                d.line((a,t+4,a+19,t+4),fill=LIGHT)
            d.rectangle((l+50,b-10,l+73,b-1),fill="#e8d8a8",outline=INK)
            for j in range(i+1):
                d.rectangle((l+54+j*3,b-8,l+55+j*3,b-4),fill=dark)
        for x,y in sorted(hatches):
            if y not in (81,83,89):continue
            u=x*16+8;v=y*16+8
            d.rounded_rectangle((u-6,v-5,u+6,v+5),radius=2,fill="#9d7560",outline=INK)
            d.line((u-4,v-3,u+4,v-3),fill="#e2ad67",width=2)
            d.line((u-4,v,u+4,v),fill="#5c493a")
            d.rectangle((u-2,v-1,u+2,v+2),fill=BRASS,outline=INK)
        # A windbreak shelters the far side of the training strip. The
        # chain-link fence is raised along the last solid column only.
        from .nursery import crown
        for y in range(4,72):
            assert cells(0,y,4,y)<=p.hard
            for x in range(5):
                pic.paste(surface("lawn",speckle(x,y,72)%7),(x*16,y*16))
        for y in range(5,72,2):
            for x in (0,2):
                kind=("juniper","spruce","bay")[speckle(x,y,68)%3]
                tree=crown(kind)
                pic.alpha_composite(tree,(x*16+(32-tree.width)//2,(y+1)*16-tree.height))
        for y in range(4,72):
            v=16*y
            d.rectangle((64,v,79,v+15),fill="#82918d")
            for j in range(4):
                u=67+j*3
                d.line((u,v,u,v+15),fill="#505e70")
                d.line((u+1,v,u+1,v+15),fill="#ceddd4")
            if not y%3:
                d.rectangle((65,v+1,79,v+9),fill="#8198a7",outline=INK)
                d.line((66,v+3,78,v+3),fill=LIGHT,width=2)
            if y%12==3:
                d.ellipse((66,v,78,v+12),fill="#b8794d",outline=INK)
                d.ellipse((68,v+1,76,v+8),fill="#fff590",outline="#bf7f46")
                d.ellipse((69,v+2,74,v+5),fill=LIGHT)
    p.depth.append(grow)


def southern_pass(p):
    late=p.region=="b2"
    # Carry the central two-colour floor and its brass border down the
    # stairs. Signs and gateposts take only the solid tiles beside the exit.
    base=cells(43,63,49,63)-{(45,63)}
    assert base<=p.hard and (45,63) in p.ports
    support(p,base)
    exhibit(p,46,63,("加盟大道北口　穿过大道，南边是４号道路。" if late else
                     "雷文市南口　下一个关口通往４号道路。请当心沙尘。"))
    def draw(pic):
        from .studio import star
        d=ImageDraw.Draw(pic)
        red,bright=("#a7374a","#ee6b51") if late else ("#236580","#4eadbb")
        for x,y in sorted(cells(43,57,49,63)):
            u=x*16;v=y*16
            pic.paste(surface("quay" if x in (43,49) else "promenade",speckle(x,y,1)%8),(u,v))
        for x in (44,49):
            a=x*16-2
            d.rectangle((a-2,57*16,a+2,63*16-1),fill=BRASS,outline="#907564")
            d.line((a-1,57*16,a-1,63*16-1),fill=LIGHT)
        for i in (0,1):
            a=43*16+5+i*6*16;v=16*63
            for j in range(3):
                b=v-14-j*32
                d.rectangle((a-3,b-3,a+3,b+3),fill=INK)
                d.rectangle((a-2,b-2,a+2,b+2),fill=BRASS)
                d.point((a-1,b-1),fill=LIGHT)
        d.ellipse((46*16-8,59*16-7,46*16+22,59*16+23),fill=red,outline=INK)
        d.ellipse((46*16-6,59*16-5,46*16+20,59*16+21),outline=LIGHT)
        star(d,46*16+7,59*16+8,11,BRASS,LIGHT)
        v=63*16
        for l,r in ((43*16,45*16-1),(46*16,50*16-1)):
            d.rectangle((l,v,r,v+15),fill=red,outline=INK)
            d.line((l,v+4,r,v+4),fill=bright,width=4)
            d.line((l,v+2,r,v+2),fill=LIGHT)
            for a in range(l+7,r-1,16):
                d.line((a-3,v+8,a+4,v+8),fill=BRASS,width=2)
        for a in (44*16+7,46*16+8):
            d.rounded_rectangle((a-7,v-1,a+7,v+15),radius=2,fill=bright,outline=INK)
            d.rectangle((a-5,v-6,a+5,v+8),fill=BRASS,outline=INK)
            d.rectangle((a-6,v-7,a+6,v+1),fill=red,outline=INK)
            d.line((a-4,v-5,a+4,v-5),fill=LIGHT)
        for i in range(3):
            d.line((45*16+i*5,v-4,45*16+4+i*5,v-4),fill="#d09561",width=3)
        # Overwriting the previous threshold also removes its off-centre
        # lower edge. Restore the indicator inside the actual last tile.
        for u in [45*16]:
            d.rectangle((u,v,u+15,v+15),fill=red,outline=INK)
            for b in (4,9):d.line((u+4,v+b,u+8,v+b+3,u+11,v+b),fill=LIGHT,width=2)
        d.rectangle((46*16+1,v+1,46*16+14,v+12),fill=INK,outline=LIGHT)
        d.line((46*16+3,v+5,46*16+12,v+5),fill=LIGHT)
        d.line((46*16+3,v+8,46*16+9,v+8),fill=LIGHT)
    p.depth.append(draw)


def masonry(p,x,y,w,h):
    def stone(pic):
        from .borders import daisies
        d=ImageDraw.Draw(pic)
        l=(x-w//2)*16;r=(x+1+w//2)*16-1;t=(y+1-h)*16;b=(y+1)*16-1
        d.rectangle((l,t,r,b),fill="#826c5c")
        for j in range(t,b-2,6):
            for u in range(l-(6 if j%12 else 0),r,12):
                a=max(u,l);z=min(u+11,r)
                d.rectangle((a,j,z,min(j+5,b)),fill="#a28f7f",outline="#745d55")
                if z>a+2:d.line((a+1,j+1,z-1,j+1),fill="#e3d3ad")
        if w==5:
            for i in [l+7,r-7]:daisies(d,i,t+9,2)
    p.depth.append(stone)


def steel(d,l,t,r,b,late):
    """A bolted steel shell. All scaffolding ends behind the barriers."""
    frame,cross=("#4f6075","#abc8c0") if late else ("#725258","#d8a86c")
    d.rectangle((l,t,r,b),fill="#877361",outline=INK)
    if late:
        for v in range(t,b-1,7):
            d.line((l+1,v,r-1,v),fill="#fba770")
            for x in range(l+(8 if (v-t)%2 else 2),r-11,13):
                d.rectangle((x,v+1,x+11,min(v+5,b-1)),fill="#bd6650")
    else:
        for x in range(l+2,r-11,13):
            d.rectangle((x,t+2,x+8,b-2),fill="#65576a")
            d.line((x+2,t+2,x+2,b-2),fill="#867e87")
    for v in range(t,b-21,26):
        for x in range(l,r-21,26):
            if not late or (x-l)//26==0:
                d.line((x+1,v+1,x+23,v+23),fill=INK,width=4)
                d.line((x+23,v+1,x+1,v+23),fill=INK,width=4)
                for i,j in ((1,23),(23,1)):d.line((x+i,v+1,x+j,v+23),fill=cross,width=2)
            else:
                d.rectangle((x+4,v+5,x+19,v+19),fill="#6bb3b6",outline=INK)
                d.line((x+7,v+13,x+14,v+7),fill=LIGHT,width=2)
                d.line((x+12,v+6,x+12,v+19),fill=INK)
                d.line((x+4,v+20,x+20,v+20),fill=LIGHT)
    for u in list(range(l,r-9,26))+[r-5]:
        d.rectangle((u,t,u+5,b),fill=frame,outline=INK)
        d.line((u+1,t+1,u+1,b-1),fill=cross)
    for v in list(range(t,b-9,26))+[b-6]:
        d.rectangle((l,v,r,v+6),fill=frame,outline=INK)
        d.line((l+1,v+1,r-1,v+1),fill=cross)
        for x in range(l+3,r-1,13):d.point((x,v+3),fill=LIGHT)
    if late:
        d.rectangle((l-1,t-1,r+1,t+11),fill="#697b8b",outline=INK)
        for x in range(l+3,r-2,7):
            d.line((x,t+1,x,t+8),fill="#c2cecf",width=2)
        d.line((l,t+10,r,t+10),fill=BRASS)
    else:
        for x in range(l,r-9,13):
            d.rectangle((x,t,x+7,t+4),fill=BRASS,outline=INK)


def works(p):
    from .districts import reopen
    late=p.region=="b2"
    # Reconnect the isolated tile on the edge of the service road.
    reopen(p,(20,62,20,62))
    p.lane(1,(20,60),(20,63))
    cells_used=cells(6,57,21,92)|{(9,56),(11,56)}
    area=cells_used&p.hard-p.support-p.reserved
    assert not any(p.wet[y,x] or p.step[y,x] for x,y in area)
    support(p,area)
    for x,y,line in [
        (14,60,"工区西口　吊臂已经移到了铁架上方，办公室留在桥下。" if late else
               "工区西口　桥墩要先打桩，脚下有石灰线的地方请绕行。"),
        (12,80,"西区第二期　窗框已经装好。沿右边一直往南就能走出工地。" if late else
               "西区第一期　沿着立柱右边走，前面有堆起来的钢管。"),
        (18 if late else 16,73 if late else 70,
               "工程通告　东边的大路已经通车。穿过工区时，请走黄黑护栏外侧。" if late else
               "工程通告　南边在铺路，出工地后要往东走。")]:
        assert (x,y) in area
        exhibit(p,x,y,line)
    def site(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(area):
            u=x*16;v=y*16
            pic.paste(surface("slate",(x+2*y)%6),(u,v))
            if (x*3+y)%13==1:
                d.rectangle((u+1,v+2,u+14,v+13),fill="#889196",outline=INK)
                for i in range(3):
                    d.line((u+3,v+5+i*3,u+12,v+5+i*3),fill="#4b495e")
        # An angled timber apron over the same strip of sand as the
        # control shed, with its entrance at the original walk trigger.
        for y in (62,63):
            pic.paste(surface("sand",2),(20*16,y*16))
        def structure(l,t,r,b,finished):
            assert cells(l,t,r,b)<=area
            steel(d,l*16+5,t*16+5,16*r+10,16*b+10,finished)
        structure(14,58,19,63,late)
        structure(9,64,14,70,late)
        structure(15,64,20,70,False)
        for j in range(3):
            structure(7,72+j*6,12,77+j*6,late and j!=1)
        # Staged deliveries on the hard strips, no fake doors.
        for l,r,v in [(10,13,62),(13,17,74),(16,21,76),(9,12,90),(12,16,91)]+(
                        [(13,18,72),(13,17,71)] if late else []):
            assert cells(l,v,r,v)<=area
            a=l*16+4;b=(r+1)*16-4;t=v*16+2
            for off in (0,5,10):
                d.rectangle((a,t+off,b,t+off+3),fill="#b58b64",outline=INK)
                d.line((a+2,t+off+1,b-1,t+off+1),fill="#f0c885")
            for x in (a+7,b-7):
                d.rectangle((x-1,t,x+1,t+13),fill="#473750")
        # A rolled safety net, pipe stillages and two hoists break up
        # the elevation without extending past the fence.
        for x,y in [(6,58),(6,66),(6,88)]:
            u=x*16+2;v=y*16
            assert cells(x,y,x+1 if y<72 else x,y+2)<=area
            for j in range(3):
                a=u+j*5
                d.rectangle((a,v,a+4,v+37),fill="#839794",outline=INK)
                d.line((a+1,v+2,a+1,v+34),fill=LIGHT)
            for t in (v+5,v+29):
                d.rectangle((u-1,t,u+15,t+4),fill="#a57042",outline=INK)
        for a,b,color in [(7,80,"#447b99"),(8,85,"#35958c")]:
            u=a*16+6;v=b*16+5
            d.rectangle((u,v,u+39,v+24),fill=color,outline=INK)
            d.line((u,v+1,u+39,v+1),fill=GLASS,width=2)
            for dx in range(4,38,8):
                d.line((u+dx,v+2,u+dx+2,v+21),fill=INK)
                d.line((u+dx+1,v+2,u+dx+3,v+17),fill=GLASS)
            d.line((u,v+20,u+39,v+20),fill=BRASS)
        # Tower, trolley, suspended tackle. The boom has a horizontal
        # clearance entirely inside the site's closed rectangular yard.
        u=16*(12 if late else 9)+5;v=16*65
        for y in range(v,v+77,15):
            d.rectangle((u,y,u+15,y+15),fill="#594b54",outline=INK)
            d.line((u+2,y+2,u+13,y+13),fill="#efac44",width=3)
            d.line((u+13,y+2,u+2,y+13),fill="#f7d070",width=2)
        for x in (u,u+15):d.line((x,v,x,v+89),fill=BRASS,width=3)
        a=16*8+8;b=16*21+5
        d.rectangle((a,v,b,v+11),fill="#725162",outline=INK)
        for x in range(a+2,b-12,12):
            d.line((x,v+9,x+5,v+2,x+11,v+9),fill=BRASS,width=2)
        d.line((a,v,b,v),fill="#ffe579",width=2)
        d.line((a,v+11,b,v+11),fill="#d68445",width=2)
        d.rectangle((a-3,v-4,a+20,v+16),fill="#bb6653",outline=INK)
        for x in range(a+1,a+20,4):d.line((x,v,x,v+12),fill="#873c3b",width=2)
        d.rectangle((u-4,v-5,u+24,v+22),fill=BRASS,outline=INK)
        d.rectangle((u-1,v-1,u+20,v+12),fill=SEA,outline=INK)
        d.line((u+6,v+1,u+6,v+11),fill=INK,width=3)
        d.line((u+10,v+8,u+17,v+1),fill=GLASS,width=2)
        x=b-(44 if late else 19)
        d.rectangle((x-7,v+5,x+7,v+14),fill=BRASS,outline=INK)
        for dx in (-2,2):d.line((x+dx,v+14,x+dx,v+54),fill=INK,width=2)
        d.rectangle((x-4,v+52,x+4,v+59),fill=BRASS,outline=INK)
        d.arc((x-2,v+58,x+6,v+67),-10,249,fill=INK,width=2)
        # Border only the actual traversable edges of the lot.
        for x,y in sorted(area):
            for dx,dy in [(0,-1),(0,1),(-1,0),(1,0)]:
                if not p.dry[y+dy,x+dx]:continue
                u=x*16+int(dx>0)*15;v=y*16+int(dy>0)*15
                for j in range(16):
                    a=u+abs(dy)*j;b=v+abs(dx)*j
                    for k in range(6):
                        c=INK if k in (0,5) or (j+k)%8<4 else "#f6c353"
                        d.point((a-dx*k,b-dy*k),fill=c)
        for x,y in [(14,60),(12,80),(18,73) if late else (16,70)]:
            u=x*16;v=y*16
            d.rectangle((u,v-3,u+15,v+13),fill="#80584c",outline=INK)
            d.rectangle((u+1,v-1,u+14,v+10),fill=LIGHT,outline=INK)
            d.line((u+4,v+3,u+11,v+3),fill="#c05248",width=2)
            d.line((u+4,v+7,u+9,v+7),fill=INK)
    p.depth.append(site)


def landing(p):
    """Link the two beaches around the lighthouse by the upper ledge,
    retaining the row of cliff below the Water Stone and the south reef."""
    from .districts import reopen
    from .promenades import stairs
    from .tiles import rail
    reopen(p,(58,30,58,30),(58,31,61,32),(60,33,60,33))
    p.lane(2,(28,30),(33,30),(33,27),(36,27),(41,28),(43,28),(43,30))
    p.linking([(29,30),(33,27),(35,27),(43,30)])
    for actor in p.npcs:
        if actor["at"]==[42,30] and actor.get("name")=="老矿工":
            actor["lines"]=["往西走就是市场。你要是会冲浪，朝东边的灯塔游，在小岛西侧的木阶下上岸。"]
    p.lane(1,(54,32),(55,32),(55,30),(59,30),(60,30),(60,34),(62,34))
    p.linking([(54,32),(55,32),(55,30),(57,30),(59,30),(60,34),(62,34)])
    p.sail((43,30),(44,30),(50,30),(53,32),(54,32))
    p.sail((62,34),(62,35),(62,37),(64,37),(64,38),(64,40))
    def terrace(pic):
        d=ImageDraw.Draw(pic)
        # Worn sand from the city stair to the two short embarkation steps.
        for x,y in [(38,27),(39,27),(40,28),(41,28),(42,28),(43,28),(43,29)]:
            for j in range(4):
                u=x*16+speckle(x,y,j)%12;v=y*16+2+speckle(y,j,x)%11
                d.line((u,v,u+3,v),fill="#ab8e60")
                d.line((u,v+1,u+2,v+1),fill="#efd491")
        for x,y in [(43,30),(54,32)]:
            u=x*16;v=y*16
            for a in (0,5,10):
                d.rectangle((u+a,v,u+a+5,v+15),fill="#c18c55",outline="#79564c")
                d.line((u+a+1,v+2,u+a+1,v+13),fill="#f5cd86")
            for a in (1,12):
                for b in (2,12):d.point((u+a,v+b),fill=INK)
        for x in (58,59,61):
            links=(8 if x==59 else 0)|(2 if x==58 else 0)
            pic.alpha_composite(rail("fence",links,1),(x*16,33*16))
        # Make the one-tile inlets legible. They lie on top of a sand
        # patch in the source drawing, right at the Surf switch.
        sea=sprite(p.art["scene"][0])
        for x in (55,62):
            assert p.wet[35,x]
            u=x*16;v=35*16
            pic.paste(sea.crop((46*16,31*16,47*16,32*16)),(u,v))
            d.line((u,v+14,u,v+3,u+4,v,u+11,v,u+15,v+3,u+15,v+13),fill="#d9ecf5",width=2)
            d.line((u+4,v+4,u+11,v+4),fill=GLASS)
        # Reflective markers at the little quay and offshore breakers.
        for x,y in [(53,29),(55,28),(56,27),(56,36),(58,36),(61,36),(59,36)]:
            if not p.fixed[y,x] or p.wet[y,x]:continue
            u=x*16+8;v=y*16+8
            d.arc((u-7,v,u+6,v+5),0,175,fill=LIGHT)
            d.ellipse((u-4,v-3,u+4,v+2),fill="#a04d44",outline=INK)
            d.line((u-2,v-1,u+2,v-1),fill=LIGHT)
            d.line((u,v-6,u,v-3),fill=INK,width=2)
            d.point((u,v-6),fill=BRASS)
    p.depth.append(terrace)
    stairs(p,60,60,33,33)

def tower(t,east):
    """Two five-cell round towers. A narrow shoulder and a dark foot
    leave the wet meadow level readable even when the roof covers a cell."""
    from .civic import glass
    pic=Image.new("RGBA",(80,101))
    d=ImageDraw.Draw(pic)
    u=39
    roof=("#386279","#4e8a9c","#88bcc1") if east else ("#94404a","#c9604b","#ee905e")
    d.ellipse((2,86,77,100),fill="#437362")
    d.ellipse((7,82,72,98),fill="#4a4349")
    for v in range(30,96):
        r=17+(v-30)//6
        d.line((u-r,v,u+r,v),fill="#463945")
        for a,b,c in ((-r+2,-r+6,"#c78c60"),(-r+7,r-10,"#f8d6a3"),(r-9,r-6,"#c58156"),(r-5,r-2,"#90554a")):
            d.line((u+a,v,u+b,v),fill=c)
        if v%5==0:
            d.line((u-r+1,v,u+r-1,v),fill="#ba825c")
        elif v%5==1:
            for i in range(4):
                x=round(u-r*.82+i*r*.43)
                d.line((x,v,x+4,v),fill="#fce1b5")
    for h,r in ((57,24),(90,28)):
        d.rectangle((u-r,h,u+r,h+6),fill="#875040",outline=INK)
        d.line((u-r+1,h+1,u+r-1,h+1),fill="#edaf6a")
    for x in (23,55):
        glass(d,x-4,71,10,14,lit=not east)
        d.rectangle((x-6,85,x+7,88),fill="#8c5b42",outline=INK)
        d.line((x-5,86,x+6,86),fill="#dd9958")
    # Only a high shutter for grain, no false street door.
    glass(d,32,71,15,18)
    for x in (31,46):d.rectangle((x-3,71,x+2,89),fill=roof[1],outline=INK)
    for x in range(14,67,5):
        d.line((x,52,x,63),fill="#785142",width=3)
        d.line((x-1,52,x-1,60),fill="#f4cf84")
    for h in (50,61):
        d.rectangle((10,h,69,h+4),fill="#955339",outline=INK)
        d.line((11,h+1,68,h+1),fill="#ffc978")
    for j in range(25):
        r=3+round(22*sin(.5*pi*j/24));y=9+j
        d.line((u-r,y,u+r,y),fill=INK)
        for a,b,c in ((-r+2,r-2,roof[0]),(-r+3,r//2,roof[1]),(-r+5,-r//3,roof[2])):
            if a<b:d.line((u+a,y,u+b,y),fill=c)
        if j%5==4:d.line((u-r+2,y,u+r-2,y),fill=INK)
    d.rectangle((12,32,66,36),fill=roof[0],outline=INK)
    d.line((14,33,64,33),fill=LIGHT)
    d.line((u,1,u,9),fill=INK,width=2)
    d.polygon([(u+1,1),(u+13,4),(u+1,7)],fill="#b55447",outline=INK)
    d.ellipse((u-4,7,u+4,12),fill=BRASS,outline=INK)
    for i in range(4):
        a=pi/2*(i+(t+(4 if east else 0))/16.)
        def at(h,w):
            return round(u+cos(a)*h-sin(a)*w),round(43+sin(a)*h+cos(a)*w)
        d.polygon([at(10,0),at(12,-6),at(36,-9),at(37,0)],fill=LIGHT,outline="#754136")
        for k in (15,19,23,27,31,35):
            d.line((at(k,-1),at(k,-5-k//11)),fill="#c48345")
        d.line((at(3,0),at(38,0)),fill=INK,width=3)
        d.line((at(3,0),at(38,0)),fill="#ad6954")
    for r,c in ((6,INK),(5,"#925d3e"),(3,BRASS)):
        d.ellipse((u-r,43-r,u+r,43+r),fill=c)
    d.point((38,42),fill=LIGHT)
    return pic


def outer_mills(p):
    for x,y,key,phrase in [
        (57,44,"reed_mill","苇塘风车　风带着水汽。木叶片慢慢转，给水道送来清水。"),
        (28,61,"ridge_mill","山脊风车　积雪封住西坡前，最后一批麦子就要磨完了。")]:
        cycle=[uri(f"{key}_{i:02d}") for i in range(16)]
        assert cells(x-2,y-4,x+2,y)<=p.hard
        p.art.setdefault("prop_cycles",{})[cycle[0]]=cycle
        fixture(p,cycle[0],x,y,width=5,depth=5,anchor=[40,101])
        for i in range(-1,2):
            exhibit(p,x+i,y,phrase)
            exhibit(p,x-2,y-2+i,phrase)
    def gardens(pic):
        from .groves import floret
        from .station_approach import ground,replace
        from .streetside import fill
        # The two old projections extended behind the stair and into the
        # lower verge. Remove their palette, not the whole stair rectangle.
        colors=ground(p,pic)
        replace(p,pic,colors,[(54,39,60,45),(25,54,30,61)],
                "676658 615949 d5d3ae 7a7b5e 958b67 413931 b49c83 393918 414139 3e572e b1ae8f ac9c73 bebd87","lawn")
        fill(pic,"lawn",26,55,29,56)
        # Restore the narrow cliff lip beside the west sail and the
        # diagonal under the stair. Both start at a half-cell boundary.
        ink=ImageDraw.Draw(pic)
        ink.line((458,876,501,893),fill="#a74e39",width=3)
        ink.line((458,875,501,892),fill="#e99772")
        source=sprite(p.art["scene"][0])
        lip=source.crop((496,953,506,969))
        for v in (927,942):pic.paste(lip,(496,v))
        for x,y in ((57,44),(28,61)):
            for v in range(y-4,y+1):
                for u in range(x-2,x+3):
                    pic.paste(surface("lawn",speckle(u,v)%7),(16*u,16*v))
            for a,b in ((-2,-1),(-2,-3),(2,-2),(2,0)):
                pic.alpha_composite(floret(3 if a<0 else 1,2),((x+a)*16,(y+b)*16))
    p.depth.append(gardens)
