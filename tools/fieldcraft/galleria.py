"""Original studies for the studio. The back wall, easels and the
touch-viewable prints are all made from the same six small landscapes."""
from math import sin,pi
from PIL import Image,ImageDraw
from .tiles import speckle
from .bungalows import FOLDER,uri
from .habitation import exhibit

INK="#343247"
PAPER="#ffedc5"
BRIGHT="#fff8de"
W,H=202,78
TITLES=[
    ("港湾初晴","码头灯火"),
    ("春水三叠","秋日喷泉"),
    ("西风起时","飞越红山")]


def sky(d,inks):
    for i,ink in enumerate(inks):
        y=(i*H)//(len(inks)*2)
        d.rectangle((0,y,W-1,H-1),fill=ink)
        for k in range(19):
            a=speckle(i,k,196)%W
            d.line((a,y-1,a+speckle(i,k,34)%8,y-1),fill=ink)


def cloud(d,x,y,n,c):
    for j in range(n):
        r=3+speckle(j,y,n)%6
        a=x+j*5;y1=y-r
        d.ellipse((a-r,y1,a+r,y+2),fill=c)
    d.line((x-10,y+1,x+n*5+9,y+1),fill=c)
    d.line((x-7,y+4,x-2,y+4),fill=c)


def waterside(d,late):
    sky(d,("#3d4c76","#536b94","#967592","#d38887","#ffa66d") if late else
          ("#5f91bc","#70acd2","#8fc6d7","#a3d9df","#e0e6d1"))
    gold="#fcbb5e" if late else "#ffebac"
    d.ellipse((114,18,136,40),fill=gold)
    d.ellipse((116,20,134,38),fill=BRIGHT)
    for x,y,n in [(20,19,5),(88,18,2),(92,31,6),(155,23,8)]:
        cloud(d,x,y,n,"#e4917f" if late else PAPER)
    for a,b in [(97,13),(104,17),(83,21)]:
        d.line((a-3,b-1,a,b+1,a+2,b-1,a+4,b-1),fill=INK)
    # Distant industrial shore behind the sweeping suspension bridge.
    for a in range(0,W,4):
        d.rectangle((a,48-speckle(a,6,12)%14,a+4,48),fill="#775773"if late else "#648da3")
    for j in range(11):
        a=j*8-5
        h=11+speckle(j,27,72)%23+(16 if j in (2,5) else 0)
        t=48-h
        if j in (2,5):t=5+j
        d.rectangle((a+1,t+3,a+11,49),fill=INK)
        d.rectangle((a,t,a+8,49),fill="#70495f" if late else "#4c6e88",outline=INK)
        d.rectangle((a+1,t+1,a+3,t+3),fill=PAPER if j%2 else gold)
        for y in range(t+4,45,4):
            for x in range(a+2,a+8,3):
                if speckle(x,y,1)%4:
                    d.line((x,y,x+1,y),fill=gold if late else "#ace4ed")
    d.rectangle((0,48,W,77),fill="#4a658a" if late else "#418ba8")
    for y in range(49,78):
        for j in range(6):
            a=speckle(y,15*j,333)%W
            c=("#816184","#9496ae","#eb8b6e") if late else ("#63b4ca","#2c6e99","#abe2d5")
            d.line((a,y,a+2+speckle(y,j,15)%16,y),fill=c[(y+j)%3])
        a=speckle(y,6,33)%16
        d.line((118-a//2,y,125+a,y),fill=gold if y%3 else BRIGHT)
    for a in (83,164):
        for i in (-2,2):
            d.rectangle((a+i-1,22,a+i+1,50),fill="#efd09c",outline=INK)
        d.rectangle((a-4,20,a+4,23),fill=INK)
        d.point((a,20),fill="#ff6643")
    for a in range(83,165):
        y=22+round(14*sin(pi*(a-83)/81))
        d.line((a,y,a,y+1),fill=INK)
        if a%6==0:d.line((a,y,a,41),fill=INK)
    d.line((53,42,83,22),fill=INK,width=2)
    d.line((164,22,210,43),fill=INK,width=2)
    d.line((35,42,201,42),fill=INK,width=3)
    d.line((35,41,201,41),fill=gold)
    # White passenger ferry and red pier.
    x=143 if late else 97
    d.polygon(((x-13,55),(x+15,55),(x+9,61),(x-9,61)),fill="#e87454",outline=INK)
    d.rectangle((x-8,51,x+6,55),fill=BRIGHT,outline=INK)
    for i in (-5,-2,1,4):d.point((x+i,53),fill=INK)
    d.line((x-5,50,x-5,46),fill="#cc5f53",width=3)
    d.line((x-26,61,x+13,61),fill=PAPER)
    for a in (3,19,38,58,178,197):
        d.rectangle((a-2,62,a+2,80),fill=INK)
        d.line((a-1,63,a+1,63),fill="#bc8460")
    d.line((0,65,58,65),fill=INK,width=2)
    d.line((178,65,201,65),fill=INK,width=2)
    for a,b in ((17,70),(34,69),(49,67),(182,65)):
        d.line((a,b-19,a,b+9),fill=INK,width=2)
        d.rectangle((a-3,b-22,a+3,b-15),fill=gold,outline=INK)
        d.line((a-1,b-20,a-1,b-18),fill=BRIGHT)
        d.line((a-3,b-23,a+3,b-23),fill=INK)


def trees(d,x,y,g,r,seed):
    for i in range(13):
        v=y-abs(i-6)
        u=x+(speckle(i,x,seed)%(2*r+1))-r
        b=speckle(i,x,4)%6+r//3
        d.ellipse((u-b,v-b-7,u+b,v+b-3),fill=g[0])
        d.ellipse((u-b,v-b-8,u+b-2,v+b-6),fill=g[1])
        d.ellipse((u-b,v-b-8,u+1,v-6),fill=g[2])
        d.line((u-b+2,v-b-8,u-b+4,v-b-8),fill=g[3])


def spring(d,late):
    sky(d,("#5d9abe","#91c7d7","#b6dee1","#fae8ce"))
    g=("#873f44","#bc5733","#dd8940","#f8d368") if late else ("#24575a","#3b8266","#79af58","#c6da65")
    for j in range(0,W,22):
        cloud(d,j,21+speckle(j,57,53)%10,3,PAPER)
    for x in (64,141):
        d.rectangle((x-16,29,x+16,46),fill="#efdcb0",outline=INK)
        d.polygon(((x-20,32),(x-10,23),(x+10,23),(x+20,32)),fill="#536090" if late else "#bf5a4b",outline=INK)
        for u in range(x-12,x+13,5):
            d.rectangle((u,35,u+2,42),fill="#345771")
    d.rectangle((0,44,W,H),fill="#398997")
    for j in range(10):
        x=j*22+2
        if 81<x<126:continue
        trees(d,x,45,g,6,j)
    for x in (17,41,162,185):
        d.polygon(((x-6,56),(x-1,20),(x+16,2),(x+2,27),(x+6,56)),fill="#6c4847",outline=INK)
        trees(d,x,21,g,17,x)
    for j in range(160):
        a=speckle(4,j,55)%W;v=46+speckle(4,j,65)%31
        d.line((a,v,a+speckle(4,j,83)%13,v),fill=("#4fa5ad","#81b8ad","#98d3bc")[j%3])
    for x in (0,136):
        d.rectangle((x,52,x+66,57),fill="#cd895c",outline=INK)
        d.line((x,49,x+64,49),fill=INK)
        for i in range(x+3,x+64,12):
            d.rectangle((i,46,i+2,59),fill="#b06a4f",outline=INK)
            d.point((i+1,47),fill=PAPER)
    d.ellipse((55,51,146,65),fill="#bf8c74",outline=INK)
    d.ellipse((56,50,145,62),fill="#ebd09a")
    d.ellipse((68,46,133,58),fill="#9b735c",outline=INK)
    d.ellipse((67,43,134,55),fill="#ecd084",outline=INK)
    d.ellipse((70,45,131,53),fill="#56bdd0",outline="#627492")
    for x,y,c in ((101,20,"#7acdb7"),(83,34,"#dd6753"),(119,34,"#628cd7")):
        d.rectangle((x-2,y,x+2,49),fill="#eed591",outline=INK)
        d.ellipse((x-10,y-2,x+10,y+5),fill=c,outline=INK)
        d.ellipse((x-11,y-3,x+11,y+1),fill="#a6f3df",outline=INK)
        for sign in (-1,1):
            for i in range(21):
                a=i/20
                u=round(x+sign*(3+a*10));v=round(y-3+(52-y)*a-63*a*(1-a))
                d.line((u,v,u,v+3),fill=BRIGHT)
    for x in range(0,W+10,16):
        if 52<x<144:continue
        y=76+int((x%7)/2)
        trees(d,x,y,g,8,x)
        for i in range(4):
            u=x+speckle(x,i,5)%15;v=y-11+speckle(x,i,6)%12
            d.ellipse((u-1,v-1,u+2,v+2),fill=("#f27579",PAPER,"#ffa43e","#ed6770")[i])

def flight(d,late):
    sky(d,("#526890","#9679a1","#eb9a74","#ffcc7c","#ffe3a7") if late else
          ("#498fc4","#65b5de","#91cde4","#b3e3e3","#fff5c4"))
    cx=42 if late else 163
    d.ellipse((cx-9,10,cx+9,28),fill=BRIGHT)
    for a,b,n in [(3,15,4),(65,23,7),(121,9,4),(169,28,6),(20,34,5)]:
        cloud(d,a,b,n,"#ffcc89" if late else PAPER)
    for j in range(2):
        for x in range(-10,W+20,3):
            h=round((6+10*abs(sin(x*.047+2*j)))+speckle(x,j,42)%4)
            d.rectangle((x,53+j*4-h,x+3,70),
                        fill=(("#b47a71","#78546a") if late else ("#79a499","#4a7974"))[j])
    if late:
        for x,w,h in [(-5,31,27),(17,23,34),(51,45,20),(97,20,26),(125,24,18),(143,30,28),(172,41,40)]:
            for i in range(h):
                k=speckle(i//6,h,4)%4
                f=(i*i)//(h*5)+k
                u,v=x-f,64-h+i
                d.line((u,v,x+w+f,v),fill="#64445a")
                d.line((u+1,v,x+w*2//3+k,v),fill="#bf6358" if i%11 else "#df7854")
                d.line((u+1,v,u+5,v),fill="#f69254")
                if i<2:d.line((u,v,x+w+f,v),fill="#ffb861")
    else:
        for x,w,h in [(2,32,9),(42,24,8),(124,28,12),(156,42,10)]:
            d.rectangle((x,58-h,x+w,59),fill="#8b9c9c",outline=INK)
            d.rectangle((x+1,59-h,x+w-6,58),fill="#ebd4b2")
            d.line((x,58-h,x+w,58-h),fill=BRIGHT,width=2)
            for i in range(x+3,x+w-5,5):d.rectangle((i,61-h,i+2,63-h),fill="#556582")
        d.rectangle((20,26,28,59),fill="#5c7484",outline=INK)
        d.rectangle((21,27,24,58),fill="#f5ccb3")
        d.line((24,18,24,9),fill=INK)
        d.rectangle((23,10,25,12),fill="#e2413c")
        d.polygon(((15,20),(33,20),(30,29),(18,29)),fill="#37587b",outline=INK)
        for i in range(17,31,4):d.line((i,22,i+1,25),fill="#8aefec",width=2)
        d.rectangle((16,18,32,20),fill="#e48160",outline=INK)
    d.rectangle((0,59,W-1,77),fill="#ba6a47" if late else "#79af75")
    d.polygon(((0,62),(201,59),(201,67),(0,72)),fill="#63546a" if late else "#545f75")
    d.line((0,62,201,59),fill="#d4b69c")
    d.line((0,72,201,67),fill=INK)
    for x in range(0,201,22):
        v=67-(x*4)//201
        d.line((x,v,x+11,v),fill=BRIGHT)
    for x in range(0,201,13):
        v=72-(x*5)//201
        d.line((x,v,x,v-2),fill=INK)
        d.line((x,v-3,x+1,v-3),fill="#fff1a1")
    # A white regional jet in a climbing bank. The shaded wing overlaps the ridge.
    a,v=(76,16) if late else (83,22)
    for xa,yb,length in [(-51,8,42),(-23,5,18),(-47,12,29)]:
        d.line((a+xa,v+yb,a+xa+length,v+yb-2),fill=PAPER)
    def shape(ink,points,edge=INK):
        d.polygon([(a+x,v+y) for x,y in points],fill=ink,outline=edge)
    shape("#eee5d0",[(10,3),(0,-10),(4,-11),(25,0)])
    shape("#e05942",[(1,7),(-6,-4),(-2,-5),(8,4)])
    shape("#8394a5",[(0,6),(33,-1),(37,-1),(42,2),(39,5),(10,11),(1,9)])
    shape(BRIGHT,[(1,6),(33,0),(37,0),(40,2),(4,9)],None)
    d.line((a+3,v+9,a+39,v+2),fill="#e97343")
    d.line((a+33,v+1,a+37,v),fill=INK)
    for x in range(9,31,3):d.point((a+x,v+7-(x*2)//11),fill=INK)
    shape("#7591aa",[(17,6),(29,5),(10,21),(5,21)])
    d.line((a+27,v+6,a+8,v+20),fill=PAPER,width=2)
    shape("#f16c41",[(4,21),(8,17),(12,18),(10,21)])
    d.ellipse((a+21,v+9,a+28,v+13),fill="#d86841",outline=INK)
    d.line((a+22,v+10,a+25,v+10),fill=PAPER)


def print_art(i,late):
    art=Image.new("RGBA",(W,H),INK)
    d=ImageDraw.Draw(art)
    (waterside,spring,flight)[i](d,late)
    for j,ink in enumerate([INK,"#fbd580","#a36843","#603b46"]):
        d.rectangle((j,j,W-j-1,H-j-1),outline=ink)
    d.line((1,H-2,W-2,H-2,W-2,1),fill="#c98f54")
    for x in (2,W-3):
        for y in (2,H-3):d.point((x,y),fill=PAPER)
    return art


def create():
    for era in ("bw","b2"):
        for i in range(3):
            print_art(i,era=="b2").save(FOLDER/f"print_{era}_{i}.png")


def workshop(p):
    from .family import dress
    late=p.region=="b2"
    def panels(pic,d,theme):
        def hang(i,x,y,w,h):
            d.rectangle((x-1,y-1,x+w,y+h),fill=INK)
            pic.alpha_composite(print_art(i,late).resize((w,h),Image.Resampling.NEAREST),(x,y))
        hang(0,127,16,50,20)
        for i,a in enumerate((80,192),1):
            for side in (-1,1):
                d.line((a,96,a+side*12,124),fill=INK,width=4)
                d.line((a,96,a+side*12,123),fill="#d28f58",width=2)
            hang(i,a-16,100,32,14)
            d.rectangle((a-18,115,a+17,118),fill="#efa357",outline=INK)
        d.ellipse((215,25,233,37),fill="#faf0ce",outline=INK)
        for i,c in enumerate(("#c73d3e","#f39142","#3a96aa","#323050")):
            u,v=217+4*i,29-2*(i in (1,2))
            d.ellipse((u,v,u+3,v+3),fill=c)
        for i in range(3):
            u=242+i*3
            d.line((244,29,u-4,14),fill=INK,width=2)
            d.line((u-4,14,u-4,17),fill=("#e79751","#8be8cb","#fff4d1")[i],width=2)
        d.rectangle((239,26,249,34),fill="#589292",outline=INK)
        d.line((240,27,248,27),fill=PAPER)
    for actor in p.npcs:
        x,y=actor["at"]
        if (x,y)==(4,2):
            name="画师"
            line=("两年前我画了清晨的港湾。这次，等最后一扇窗亮起来，我才落笔。" if late else
                  "港口的雾八点就散了。我五点就带着画板去桥下等了。")
        elif x<12:
            name="看画的女孩"
            line=("我认得那座喷泉。你看，连落在水里的红叶都画上了。" if late else
                  "我想数数，画里有几道水柱。走到画架前就能看清了。")
        else:
            name="旅客"
            line=("那座红山我见过！坐飞机去山路镇时，就从我窗下掠过。" if late else
                  "吹着海风看飞机起飞，我就知道到了吹寄市。")
        actor.update(name=name,lines=[line])
    dress(p,"飞云市·飞云画室",(2,2,15,11),4 if late else 1,
          [(3,6,7,10),(10,6,14,10),(7,3,10,5)],
          [("gallery",8,2,3),("tea",4,7,2),("tea",11,7,2),("sofa",4,9,3),("sofa",11,9,3),
           ("books",2,2,2),("work",13,2,3),("leaf",2,11),("leaf",15,11)],
          subjects=[((13,2),"墨蓝和赭石挨在一起。画师把调色盘擦得很干净。")],
          windows=[5],details=panels)
    p.data["studio_prints"]=[[a[late],uri(f"print_{p.region}_{i}")] for i,a in enumerate(TITLES)]
    for i,(x,y,n) in enumerate([(8,2,3),(4,7,2),(11,7,2)]):
        for col in range(x,x+n):
            exhibit(p,col,y,TITLES[i][late])
            p.objects[-1]["studio_print"]=i
