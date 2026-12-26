"""Veilstone fight school. Separate the overhead gantry from the mats.
Every tire, punch and stop is on the cell under the suspended object.
"""
from PIL import Image, ImageDraw
from .plan import cells
from .interiors import hall,indoor,layout
from .gymnasia import gym_views,trophies,sign_exit
from .habitation import wood,clock
from .armatures import GOLDEN,GLINT,INK,BASE,GRAPHITE,LIT,STEEL

# The side rings communicate through gaps between the ropes. Punches
# span those ropes, walking never does. The west and east service runs can
# each be opened from within for the return trip.
FLOORS=[
    (9,3,15,5),(12,6,12,11),
    (1,7,6,11),(7,8,9,11),(10,9),(11,9),(8,12),
    (1,13,7,22),(2,23),(3,23),(8,22),(8,14),(8,16),
    (9,12,18,16),(8,13),(19,13),(19,12),
    (20,10,23,12),(20,13),(23,13,23,27),
    (19,14,21,15),(20,16,20,20),(21,16,21,20),
    (9,21,21,24),(11,25,21,25),(21,26),
    (3,24,5,27),(1,25,2,27),(1,28,14,30),(15,28),(16,27,23,30)
]
ROPE=[(10,29),(14,29),(10,13),(13,15),(14,22),(16,22),(9,11),(21,19),(19,28)]
# The stop facing a tire is the last rail cell, including the case where
# the punch immediately breaks the tire without moving the bag.
ROUTES=[
    [(3,12),(3,16),(7,16),(8,16)],
    [(4,24),(4,14),(7,14),(8,14)],
    [(8,9),(11,9),(21,9),(22,9)],
    [(8,22),(3,22),(3,23)],
    [(15,28),(19,28),(20,28)],
    [(16,12),(13,12),(9,12),(8,12)],
    [(20,19),(20,14),(20,13)],
    [(21,26),(21,22),(21,18)],
    [(23,13),(23,29),(23,30)],
]
RETURN=[(16,12),(18,12),(19,12)]

# Small landmarks visible from the standing side of each bag. A fixed
# stop at an elbow also lets a player approach the second shot from behind.
def arcs():
    for i,line in enumerate(ROUTES+[RETURN]):
        if i==len(ROUTES):i=5
        for j,((x,y),(a,b))in enumerate(zip(line,line[1:])):
            length=abs(a-x)+abs(b-y);dx=(a-x)//length;dy=(b-y)//length
            if i!=7 and j==len(line)-2:
                if i==3:yield [i,x,y,dx,dy,x,y]
                continue
            yield [i,x,y,dx,dy,a,b]
            if i==5:yield [i,a,b,-dx,-dy,x,y]


def practice(_,m):
    plan=m["platinum_gym"]
    # Suspension points are two cells above their feet. This conversion
    # is idempotent and retains the input for future remapping.
    rails=plan.setdefault("hangers",plan["rails"])
    plan["rails"]=[1]*64+rails[:960]
    plan["strikes"]=list(arcs())
    for i,row in enumerate(ROUTES):
        if list(row[0])!=plan["bags"][i]:raise ValueError(i)
    layout(m,FLOORS,ROPE)
    for i,x,y,dx,dy,a,b in plan["strikes"]:
        if m["physics"]["collision"][y-dy][x-dx]:raise ValueError(("punch behind wall",i,x-dx,y-dy))
        while True:
            if plan["rails"][y*32+x]==1:raise ValueError(("off rail",x,y))
            if x==a and y==b:break
            x+=dx;y+=dy


from .armatures import rim

RUBY="#b74443";SALMON="#fb7b54";RED="#792e42";RUST="#8b5242"
MAT="#45928c";FOAM="#b8efcc";TEAL="#2e6a71";CANVAS="#ffedbb";LEATHER="#d19c5e"


def tire():
    img=Image.new("RGBA",(16,16))
    d=ImageDraw.Draw(img)
    for v in (8,4,0):
        d.ellipse((0,v,15,v+8),fill=BASE,outline=INK)
        d.ellipse((0,v,15,v+5),fill=LIT,outline=INK)
        d.ellipse((4,v+1,11,v+4),fill=INK,outline=GRAPHITE)
        d.line((3,v+2,5,v+1),fill=STEEL)
        for x in (3,7,11):d.line((x,v+5,x+1,v+7),fill=GRAPHITE)
    d.line((8,4,8,14),fill=GOLDEN,width=2)
    return img


def mitt(label):
    pic=Image.new("RGBA",(16,24))
    d=ImageDraw.Draw(pic)
    c,lo,hi=(RUBY,RED,SALMON)if label else (LIT,BASE,STEEL)
    d.ellipse((0,19,15,23),fill=(33,20,38,153))
    d.line((4,6,8,0,12,6),fill=INK,width=2)
    d.line((6,3,8,1,10,3),fill=STEEL)
    d.rounded_rectangle((1,4,14,21),3,fill=lo,outline=INK)
    d.rounded_rectangle((2,5,12,18),2,fill=c)
    d.ellipse((2,4,13,8),fill=hi,outline=lo)
    d.line((3,8,4,8,4,16),fill=hi)
    d.line((3,18,12,18),fill=CANVAS)
    d.line((4,5,7,5),fill=CANVAS)
    if label=="we":
        for x,dx in ((2,1),(13,-1)):
            d.polygon([(x,13),(x+dx*4,9),(x+dx*4,17)],fill=GLINT)
        d.line((5,13,10,13),fill=GLINT,width=2)
    elif label:
        icon=Image.new("RGBA",(9,9));pen=ImageDraw.Draw(icon)
        pen.polygon([(0,4),(4,0),(8,4),(6,4),(6,8),(2,8),(2,4)],fill=GLINT)
        pic.alpha_composite(icon.rotate({"e":270,"w":90,"s":180,"n":0}[label]),(4,9))
    else:d.line((5,12,10,12),fill=STEEL,width=2)
    return pic


def weight_rack(d,u,v):
    wood(d,u-18,v-6,u+18,v+14)
    for i in range(3):
        y=v-5+i*5
        for x in (u-12,u,u+12):
            d.line((x-4,y,x+4,y),fill=INK,width=3)
            d.line((x-2,y,x+2,y),fill=STEEL)
            for a in (x-4,x+3):
                d.rectangle((a,y-2,a+1,y+2),fill=BASE)
                d.point((a,y-2),fill=STEEL)


def poster(d,u,v,variant):
    d.rectangle((u-7,v-10,u+7,v+9),fill=CANVAS,outline=RUST)
    d.rectangle((u-5,v-8,u+5,v+3),fill=(RUBY,MAT,RED)[variant])
    d.ellipse((u-3,v-6,u+3,v-1),fill=CANVAS)
    d.line((u-2,v,u+1,v+1),fill=GLINT,width=2)
    for y in (v+5,v+7):d.line((u-4,y,u+4,y),fill=RUST)


def courts(pic,p):
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width,pic.height),fill=INK)
    for l,t,r,b in ((1,7,23,30),(9,3,15,6)):
        d.rectangle((l*16-6,t*16-25,r*16+21,b*16+20),fill="#693e40",outline=INK,width=2)
        for i in range(l*16,r*16+16,8):d.line((i,t*16-23,i,b*16+18),fill="#794947",width=2)
    ground={(x,y)for y,row in enumerate(p.data["physics"]["collision"])for x,n in enumerate(row)if not n}
    # Tatami for sparring, planks along the main return and the narrow
    # passages. Use the same edge as collision, even along the rope turns.
    mats=set()
    for box in ((1,7,6,11),(1,13,7,22),(9,12,18,16),(9,21,18,24),(9,3,15,5),(20,10,23,12)):
        mats.update(cells(*box))
    for x,y in sorted(ground):
        u=x*16;v=y*16
        if (x,y)in mats:
            c=RUBY if y<6 else MAT;lo=RED if y<6 else TEAL
            d.rectangle((u,v,u+15,v+15),fill=c,outline=lo)
            d.line((u+1,v+1,u+14,v+1),fill=SALMON if y<6 else "#74bba3")
            for j in range(3,15,3):d.line((u+2,v+j,u+13,v+j),fill="#bd4948"if y<6 else "#529e8f")
        else:
            d.rectangle((u,v,u+15,v+15),fill=LEATHER)
            for i in (0,8):
                d.line((u,v+i,u+15,v+i),fill="#ab704e")
                d.line((u,v+i+1,u+15,v+i+1),fill="#ecc476")
                if (x+y+i//8)%3==0:d.line((u+3,v+i+2,u+3,v+i+7),fill="#ac754e")
    for x,y in sorted(ground):
        rim(d,x,y,ground,RUST,CANVAS)
        if (x,y) in mats:rim(d,x,y,mats,TEAL if y>6 else RED,CANVAS)
    # Coloured corner pads, ringside benches and the ropes between mats.
    for x,y in ROPE[2:6]:
        u=x*16+8;v=y*16
        d.rounded_rectangle((u-6,v-2,u+6,v+14),3,fill=RED,outline=INK)
        d.rectangle((u-5,v,u+5,v+10),fill=RUBY)
        d.line((u-4,v+1,u+3,v+1),fill=SALMON,width=2)
        for z in (v+4,v+8):d.line((u-4,z,u+4,z),fill=CANVAS)
    for l,r,j in ((1,6,6),(14,22,6),(9,18,17),(10,17,20),(6,9,25),(6,9,27),(11,18,26)):
        for v,c in ((j*16+3,SALMON),(j*16+7,CANVAS),(j*16+11,TEAL)):
            d.line((l*16+4,v,r*16+11,v),fill=INK,width=3)
            d.line((l*16+4,v,r*16+11,v),fill=c)
        for x in (l*16+4,r*16+11):
            d.rounded_rectangle((x-3,j*16,x+3,j*16+14),2,fill=RUBY,outline=INK)
            d.line((x-1,j*16+2,x-1,j*16+11),fill=SALMON)
    for u,v in ((125,417),(207,297),(257,297),(131,95),(290,87)):
        weight_rack(d,u,v)
    for i,u in enumerate((168,200,232)):poster(d,u,37,i)
    for u in (144,255):d.line((u,26,u,47),fill=GOLDEN,width=3)
    clock(d,57,89)
    for i,line in enumerate(ROUTES+[RETURN]):
        for (x,y),(a,b) in zip(line,line[1:]):
            for w,c in ((5,RUST),(3,INK),(1,GOLDEN)):
                d.line((x*16+8,y*16+8,a*16+8,b*16+8),fill=c,width=w)
        for x,y in line:
            u=x*16+8;v=y*16+8
            d.ellipse((u-3,v-3,u+3,v+3),fill=GOLDEN,outline=INK)
            d.point((u,v),fill=CANVAS)
    trophies(d,p,SALMON)
    sign_exit(d,12,30,RED,2)


@hall("veilstone_city_gym",survey=practice)
def training(p):
    indoor(p,box=(0,13,400,506))
    p.linking([(12,30),(11,29),(9,28),(4,27),(4,25),(8,28),(14,28),(12,30)])
    def render(pic):
        patches={"bag"+k:mitt(k)for k in ("","n","s","w","e","we")}
        patches["tires"]=tire()
        courts(pic,p)
        gym_views(p,[pic],pieces=patches)
    p.depth.append(render)
