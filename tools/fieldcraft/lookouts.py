"""Working viewing platforms. Each lens points to a real location in
the loaded map. Only the deck is solid and every front tile can be used.
"""
from PIL import ImageDraw
from .plan import cells
from .tiles import speckle

INK="#453c50"
WOOD="#845043"
PLANK="#bc7654"
LIGHT="#ffd78c"
METAL="#53697e"
PEARL="#fff8cf"


def scope(d,x,y):
    d.ellipse((x-9,y-4,x+10,y+2),fill="#794d48")
    d.ellipse((x-8,y-6,x+8,y),fill="#acb3a8",outline=INK)
    d.line((x-5,y-4,x+2,y-4),fill=PEARL)
    d.rectangle((x-3,y-18,x+3,y-3),fill=METAL,outline=INK)
    d.line((x-2,y-17,x-2,y-5),fill="#b7dfd6")
    d.rectangle((x-6,y-18,x+6,y-14),fill="#7c94aa",outline=INK)
    for a in (x-5,x+5):
        d.rounded_rectangle((a-4,y-26,a+4,y-15),2,fill=METAL,outline=INK)
        d.line((a-2,y-25,a-2,y-20),fill="#badcd9",width=2)
        d.ellipse((a-5,y-22,a+5,y-12),fill=INK)
        d.ellipse((a-4,y-21,a+4,y-13),fill="#77d3e4",outline="#375671")
        d.line((a-2,y-17,a+1,y-19),fill="#effffe",width=2)
        d.point((a+1,y-15),fill="#40849d")


def buoy(d,u,v):
    d.ellipse((u-7,v-7,u+7,v+7),fill="#653e3e",outline=INK)
    d.ellipse((u-6,v-7,u+6,v+5),fill=PEARL,outline="#9f6044")
    for a in range(0,360,90):
        d.pieslice((u-6,v-7,u+6,v+5),a-23,a+23,fill="#e65a42")
    d.ellipse((u-3,v-4,u+3,v+2),fill=PLANK,outline=WOOD)


def deck(pic,x,y,coast=True):
    d=ImageDraw.Draw(pic)
    u=x*16+8;v=y*16+15
    d.rounded_rectangle((u-24,v-20,u+23,v),3,fill=WOOD,outline=INK)
    for i in range(5):
        j=v-22+i*4
        d.rectangle((u-23,j,u+22,j+2),fill=PLANK if i%2 else "#ce895b")
        d.line((u-23,j,u+22,j),fill="#e5ad74")
        for a in (-20,20):d.point((u+a,j+1),fill=WOOD)
    for i in (-21,20):
        d.rectangle((u+i-2,v-30,u+i+2,v-1),fill="#bc7956",outline=INK)
        d.rectangle((u+i-3,v-31,u+i+3,v-27),fill=LIGHT,outline=WOOD)
        d.line((u+i-1,v-25,u+i-1,v-4),fill=LIGHT)
    for j in (-27,-21):
        d.rectangle((u-21,v+j,u+20,v+j+4),fill=PLANK,outline=WOOD)
        d.line((u-20,v+j+1,u+19,v+j+1),fill=LIGHT)
    d.line((u-22,v-4,u+22,v-4),fill=LIGHT)
    if coast:
        d.line((u-19,v-28,u-19,v-44),fill=INK,width=3)
        d.line((u-19,v-29,u-19,v-44),fill=LIGHT)
        d.polygon([(u-18,v-44),(u-3,v-40),(u-18,v-34)],fill="#fd6346",outline="#993f45")
        d.polygon([(u-17,v-42),(u-8,v-40),(u-17,v-39)],fill="#fff595")
        buoy(d,u-15,v-12)
        for i in (12,16,20):
            d.line((u+i,v-20,u+i,v-6),fill=LIGHT,width=2)
            d.line((u+i,v-14,u+i,v-12),fill="#de5144",width=2)
    scope(d,u,v-6)


def tower(p,x,y,views,coast=True):
    from .districts import support
    from .marina import board
    pad=cells(x-1,y-1,x+1,y)
    if any(not p.dry[j,i] or p.road[j,i] or p.step[j,i] or (i,j) in p.reserved|p.cover
           for i,j in pad):raise ValueError((p.id,"sightline",x,y))
    support(p,pad)
    p.cover.update(pad)
    board(p,cells(x-1,y,x+1,y),"转动镜筒，可以望见远处的路。")
    for o in p.objects[-3:]:o["lookout"]=views
    p.depth.append(lambda im:deck(im,x,y,coast))


def shore(p):
    """The red pennant is visible from both piers. The clear gap in
    the landing faces inland so a walker can join the southbound path."""
    from .kalos import resident
    tower(p,88,28,[(70,56,2.0,"西南　离岸浅滩","从西岸下水，向西南的红白航标冲浪。"),
                   (88,21,2.0,"北　木栈桥","北桥尽头往东，沿浅色沙路北上到遥香市。"),
                   (92,41,1.8,"南　钓鱼栈桥","走到桥的边沿，面向海水就能下竿。"),
                   (95,70,1.8,"南　遮阳伞","红伞旁有巡滩人。再往南就是古香镇水族馆。")])
    p.lane(2,(88,29),(91,29),(94,28),k="shell")
    resident(p,90,28,"fisherman","补网的渔夫","往西南看，能望见红白航标吧？退潮后，那一带常冲上来心形的鳞片。","down")
    p.lane(2,(92,21),(94,21),k="shell")
    p.lane(2,(96,40),(99,40),k="shell")
    shoal(p)



def shoal(p):
    from .districts import support
    from .marina import board
    # The right hand marker overlooks side12. Leave both north and
    # south landing tiles clear, and keep the stone on its west side.
    x,y=71,55
    assert p.data["kalos_anchors"]["side12"]==[x-1,y+1]
    support(p,{(x,y)})
    board(p,{(x,y)},"航标西南角的沙子里，隐约有一点粉红色的光。")
    p.objects[-1]["scale_beacon"]=True
    def paint(im):
        d=ImageDraw.Draw(im)
        a=x*16+8;b=y*16+14
        d.ellipse((a-8,b-4,a+10,b+1),fill="#b38856")
        d.rounded_rectangle((a-7,b-9,a+7,b-1),2,fill=METAL,outline=INK)
        d.line((a-5,b-3,a+5,b-3),fill="#b0c7bd")
        d.rectangle((a-4,b-28,a+4,b-6),fill="#ed6d4e",outline=WOOD)
        for v in (b-24,b-15):
            d.rectangle((a-3,v,a+3,v+4),fill=PEARL)
        d.rounded_rectangle((a-6,b-32,a+6,b-24),2,fill=METAL,outline=INK)
        d.rectangle((a-3,b-30,a+3,b-26),fill="#ffbb54")
        d.line((a-2,b-29,a+1,b-29),fill=PEARL)
        d.rectangle((a-5,b-34,a+5,b-32),fill="#d8523d",outline=WOOD)
        d.line((a-4,b-33,a+4,b-33),fill="#ff9764")
        # Strands of washed up seaweed on the lee side.
        for x0,y0 in ((68,56),(69,57),(72,57),(71,58),(72,56)):
            u=x0*16+7;v=y0*16+9
            n=speckle(x0,y0,11)
            for j in range(3):
                t=u-4+4*j
                k=v-2+(n//(j+1))%5
                d.line((t,k,t-3,k-3,t+2,k-4),fill="#83945b",width=2)
                d.point((t-2,k-3),fill="#dce27a")
    p.depth.append(paint)
