"""Mine workings, interchange platforms and the reservoir portage."""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage

from .tiles import speckle,sprite
from .habitation import each
from .districts import local


def escarpment(p,tones=("#201f2b","#302e36","#433c3d","#5d4e43","#705846","#967053"),keep=(),trim=2):
    """Follow the actual silhouette of the cavern. Keep the ledge at
    walking height and a little more head room above an entrance. No
    stretches of the outdoor atlas beyond the edge of the cliff."""
    rim=ndimage.distance_transform_cdt(p.fixed & ~p.wet,metric="chessboard")
    for l,t,r,b in keep:rim[t:b+1,l:r+1]=0
    def wall(pic):
        uri,x,y=p.art["scene"]
        base=Image.new("RGBA",pic.size)
        base.alpha_composite(sprite(uri),(x,y))
        field=np.asarray(base)
        alpha=field[:,:,3]
        rocks=Image.new("RGBA",pic.size,tones[0])
        d=ImageDraw.Draw(rocks)
        for j in range(p.h):
            for i in range(p.w):
                if not rim[j,i]:continue
                a=i*16;b=j*16
                h=int(rim[j,i])-trim
                key=speckle(i,j,73)
                if h<4:
                    shade=max(0,min(3,3-h))
                    d.rectangle((a,b,a+15,b+15),fill=tones[shade])
                    for k in range(5):
                        u=a+speckle(i,j,k*8)%12
                        v=b+speckle(j,i,k*11)%12
                        d.line((u,v,u+1,v+2,u+4,v+2),fill=tones[shade+1] if k%2 else tones[max(0,shade-1)],width=1+k%2)
                    if h==1 and j<p.h-1 and rim[j+1,i]<=trim:
                        v=b+10+key%4
                        d.line((a,v,a+5,v,a+7,v-2,a+13,v-2,a+15,b+10),fill=tones[4],width=2)
                        if key%9==0:
                            d.line((a+5,v-1,a+8,v-8,a+10,v-9),fill=tones[5],width=2)
        # Only composite solid rock well beyond the rim or where the
        # survey image had transparent holes opening onto outdoor tiles.
        stencil=np.repeat(np.repeat(rim,16,axis=0),16,axis=1)
        exposed=(alpha<230)&(stencil>0)
        mask=np.where(stencil>trim,255,np.where(exposed,255,0)).astype("uint8")
        pic.paste(rocks,(0,0),Image.fromarray(mask))
    p.depth.append(wall)


# Each entry describes a pair of separately numbered platforms. A
# passenger steps OFF the cart on arrival. Walking back to the same
# platform takes the reverse ride. The colour and number match both ways.
LINES=[
    ("#58d2c2","绿", (506,27,38,26,38,"东支洞的北站"),(507,27,14,26,14,"主坑的南岔口")),
    ("#f4b853","橙", (506,16,7,16,8,"蓄水坑西边的高台"),(508,19,35,19,36,"主坑北端")),
    ("#79bcf0","蓝", (506,24,14,24,15,"转车场。往南换紫线"),(508,56,84,56,85,"主坑东北口")),
    ("#d78def","紫", (508,26,73,25,73,"转车场。往北换蓝线"),(508,58,90,57,90,"蓄水坑南岸。下水向北游就到老矿井")),
    ("#f17b6a","红", (508,26,48,25,48,"老矿井。往西钻过隧道能到水边"),(508,47,88,47,89,"蓄水坑的西矿道")),
]


def plate(d,x,y,color,n):
    a=x*16;b=y*16
    d.rounded_rectangle((a-1,b,a+16,b+15),2,fill="#392e38",outline="#221e29")
    for v in (b+2,b+7,b+12):
        d.line((a,v,a+15,v),fill="#9e6c49",width=2)
    for u in (a+1,a+13):
        d.line((u,b+1,u,b+14),fill="#d7d2af",width=2)
    d.rounded_rectangle((a+3,b+1,a+12,b+13),2,fill=color,outline="#403944")
    bits=["010110010010111","111001111100111","111001111001111","101101111001001","111100111001111"][n-1]
    for i,c in enumerate(bits):
        if c=="1":
            u=a+5+2*(i%3);v=b+3+2*(i//3)
            d.rectangle((u,v,u+1,v+1),fill="#282643")


def cart_ports(p):
    markers=[]
    here=p.data["unova_zone_id"]
    for n,(color,tag,a,b) in enumerate(LINES,1):
        for (zone,x,y,u,v,title),(other,_,__,tx,ty,___) in [(a,b),(b,a)]:
            if zone!=here:continue
            warp,=[w for w in p.warps if w["at"]==[x,y] and w.get("source_warp")=="minecart"]
            assert warp["to"]["map"]=="unova_b2_zone_"+str(other)
            assert (u,v) not in p.reserved and p.dry[v,u]
            warp["to"]["at"]=[tx,ty]
            marks=[r for r in p.data["unova_cast"] if r["at"] in [[x+1,y],[x,y-1]] and r["model"]==155]
            crew,=marks
            j,k=crew["at"]
            p.reserved.discard((j,k))
            local(p,j,k,"矿车调度员",f"踩上{tag}色{n}号踏板，矿车会送你去{title}。回来找同一个号码。",155,crew["facing"])
            p.npcs[-1]["unova_local_id"]=crew["local_id"]
            markers.append((x,y,color,n))
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for pos in markers:plate(d,*pos)
    p.depth.append(paint)


@each([], [506,507,508])
def mine(p):
    idx=p.data["unova_zone_id"]-506
    p.data["name"]="菊老大之路·"+["主坑","东支洞","蓄水坑"][idx]
    escarpment(p)
    cart_ports(p)
    # The packed earth is also encounter terrain. Follow the existing
    # rails and rock edges, no outdoor paving inside the galleries.
    p.existing((0,0,p.w-1,p.h-1))
    if idx==0:
        points=[(16,59),(16,42),(26,42),(26,38),(26,42),(16,42),(16,36),(7,33),(7,15),(4,13),(16,13),(16,8)]
        p.lane(3,*points)
        p.lane(3,(16,38),(16,22),(15,22),(15,13),(22,13),(24,15))
        p.linking([(16,8),(16,20)])
        p.linking([(16,59),(26,38),(16,34),(8,33),(4,13)])
    elif idx==1:
        p.lane(3,(5,14),(5,13),(16,13),(15,12),(16,13),(16,21),(23,21),(26,17),(26,14))
        p.lane(3,(23,22),(22,32),(22,45),(8,45),(7,51),(7,56),(6,59))
        # First visit follows the entire lower rail around the pond.
        # The short route above the lake opens after the boulder.
        p.lane(3,(16,21),(8,21),(8,45),(22,45),(22,38),(24,36),(24,31),(26,28),(26,15))
        p.linking([(5,14),(15,12),(8,26),(8,45),(23,45),(22,38),(26,14)])
    else:
        p.lane(3,(15,92),(15,83),(13,78),(11,71),(8,71),(8,49),(8,25),(9,17))
        p.lane(3,(8,35),(13,35),(15,36),(19,36))
        p.lane(3,(8,48),(23,48),(25,48))
        p.lane(3,(22,48),(22,44),(24,41),(27,40))
        p.lane(2,(37,88),(46,88),(47,89))
        p.lane(3,(56,85),(56,90),(57,90))
        p.lane(2,(27,59),(26,56),(27,56),(24,56))
        p.lane(2,(23,69),(23,73),(25,73))
        p.linking([(15,92),(8,71),(8,48),(19,36),(9,17)])
        p.linking([(56,85),(57,90)])
        p.linking([(27,56),(27,59)])
        p.sail((25,73),(23,69),(23,68),(22,63),(22,59),(23,57),(24,57),(27,56))
