"""Finish scenery where the native field sheets form an L.

The collision data continues through the unstamped quadrants. These are
scenery beyond the retaining wall, the head of a river or offshore reefs.
No exits, collectibles or accessible land lead into the background.
"""
import numpy as np
from PIL import Image, ImageDraw
from . import marina
from .bungalows import uri
from .tiles import speckle,sprite,surface
from .boulevard import texture

def dale(pic,seed):
    """Forest under the south wall. The hillside has two shelves and a
    steeper drop where the water from the east bank drains into it."""
    d=ImageDraw.Draw(pic)
    width,height=pic.size
    for x in range(0,width,16):
        for y in range(0,height,16):
            pic.paste(surface("fern",speckle(x,y,seed)%8),(x,y))
    for x,y in [(0,0),(16,16),(34,32)]:
        c=[(x,height+1),(x,y+52),(x+3,y+46),(x+16,y+39),(x+16,y+24),
           (x+26,y+16),(x+56,y+16),(x+64,y+11),(x+64,y),(width,y)]
        a=("#533945","#694a50","#6d5555")[x%3]
        d.line(c,fill=a,width=6)
        d.line([(u+2,v+2) for u,v in c],fill="#986662",width=4)
        d.line([(u+1,v+1) for u,v in c],fill="#c68b76")
        if x==0:d.polygon(c+[(width,-5),(-4,-5),(-4,height)],fill="#a26c66")
    # Use the same soft rose stone under the town walls, shaded lower
    # down the two steps. Bedrock never opens onto a painted path.
    for y in range(0,height,6):
        inset=28+(16 if y>=152 else 0)+(16 if y>352 else 0)
        for x in range(0,width,9):
            if y>30 and x>=inset:continue
            n=speckle(x,y,seed)
            if x==0 or y<8:
                d.rectangle((x,y,x+8,y+5),fill="#825951")
            elif x<=14 or y<17:
                d.rectangle((x,y,x+8,y+5),fill="#b47e70" if n%4 else "#b98775")
            else:
                d.rectangle((x,y,x+8,y+5),fill="#976968" if n%2 else "#a6776b")
            if n%3:d.line((x+2,y+2,x+5,y+2,x+6,y+3),fill="#d1997d" if n%2 else "#855559")
            if n%6==0:d.point((x+4,y+4),fill="#734a51")
    for x,y in [(0,0),(18,18)]:
        for i in range(0,height,16):
            d.line((x,i+1,x+2,i+7,x+2,i+14,x,i+15),fill="#6f4a49",width=2)
            d.line((i,y,i+9,y+2,i+13,y+1,i+16,y),fill="#653f41",width=2)
    # A lower watercourse bends toward the unplayable valley. Its source
    # lies directly below the town pond. The outfall stays below the wall.
    stream=[(392,29),(392,57),(386,67),(386,83),(359,111),(358,144),
            (333,169),(332,190),(292,230),(292,259),(255,294),
            (255,335),(215,373),(215,423),(185,468),(185,518)]
    for pen,colour in [(62,"#639865"),(52,"#456f66"),(48,"#364e69"),(45,"#7ac1c7"),(40,"#529ecc")]:
        d.line(stream,fill=colour,width=pen,joint="curve")
    for i,(x,y) in enumerate(stream[:-1]):
        if i%3!=1:marina.riprap(d,x+19*(1 if i%2 else -1),y)
        d.arc((x-13,y-1,x+11,y+7),21,137,fill="#c1e2dc")
    for j in range(12,46,2):
        col=("#548bbb","#88c2df","#acdbe9")[(j//2)%3]
        d.line((366+j,5,366+j,37+j%7),fill=col,width=2)
        d.line((366+j,9+j%11,366+j,14+j%11),fill="#ebfcf3")
    for u in range(380,419,5):
        d.arc((u-5,34,u+3,42),6,172,fill="#fbffe8",width=2)
    for j in range(43,height+14,28):
        for i in range(43+(j//28%2)*13,width+8,30):
            r=speckle(i//7,j//4,seed)
            if i<36+(16 if j>=152 else 0)+(16 if j>352 else 0):continue
            if min((i-x)**2+(j-y)**2 for x,y in stream)<48**2:continue
            kind=(i//60+j//70)%3 if r%4 else r%3
            pic.alpha_composite(sprite(uri("yard_maple"+str(kind))),(i-16,j-10+(r//6)%4))
    for i in range(48,321,31):
        d.line((i,37,i+6,37),fill="#93cd7e",width=2)


def source(pic,seed):
    # The angler's stream is open water until the north rim of the
    # existing grid. Continue the brook above low falls and stepping rocks.
    pic.paste(Image.fromarray(texture("garden",512,512,seed)))
    d=ImageDraw.Draw(pic)
    points=[(244,-10),(244,68),(283,107),(284,147),(312,175),(312,247),
            (358,287),(358,331),(396,368),(396,396),(422,419),(422,446),(448,470),(448,513)]
    for size,colour in [(70,"#456849"),(65,"#80545e"),(60,"#b17f72"),(56,"#94d4d8"),(52,"#478abe")]:
        d.line(points,fill=colour,width=size,joint="curve")
    for u,v in points[1:-1]:
        for j in (0,11,19):
            d.line((u-6+(j*3)%10,v+j,u+5,v+j),fill="#82cfe0")
        if v%2:marina.riprap(d,u-11,v-4)
    for v in range(10,510,30):
        for i in range(0,530,30):
            q=speckle(i,v,seed)
            x=i+(v//30)%2*15
            if min((u-x)**2+(j-v)**2 for u,j in points)<43**2 or (v>465 and x>=399 and x<=493):continue
            kind=q%3 if q%6==0 else (x//71+v//76)%3
            pic.alpha_composite(sprite(uri("yard_maple"+str(kind))),(x-16,v-20+q%4))
    for u in (409,486):
        d.line((u,475,u,509),fill="#614242",width=4)
    for x in range(415,481):
        v=484+speckle(x,0,13)%4
        d.line((x,v,x,511),fill=("#74bce4","#9fd9ed","#5aa3d3")[(x//2+x//13)%3])
        if x%4:d.line((x,v+4,x,v+11),fill="#e0fcfb")
    for x in range(418,480,5):
        d.arc((x-5,502,x+4,511),0,175,fill="#f7fdee",width=2)
    for x,y in [(410,482),(426,480),(451,473),(467,476),(490,484)]:marina.riprap(d,x,y)


def reef(pic,seed,north,tile):
    # Continue the sea beyond the map on both sides. A broken line of
    # white water and rocks marks the non-navigable reef edge.
    y,x=np.indices((512,512))
    n=np.hypot(x-(420 if north else 83),y-(435 if north else 122))
    bend=np.sin(x/11)+np.cos(y/15)
    wave=np.round(y+np.sin(x/8)*3+np.cos(y/13)*2)
    color=np.empty((512,512,3),np.uint8)
    color[:]=(49,101,167)
    color[n<270+bend*24]=(54,108,176)
    rim=np.minimum(511-x,511-y) if north else np.minimum(x,y)
    color[rim<31+7*bend]=(65,130,194)
    color[(wave%17==1)&((x+3*y)%37<16)]=(122,201,229)
    color[(np.round(wave+9)%23==2)&((x+2*y)%29<8)]=(78,145,201)
    pic.paste(Image.fromarray(color))
    d=ImageDraw.Draw(pic)
    for j in range(16,512,32):
        for u,v in ((j,16),(16,j)):
            if u==v and j==16:continue
            if north:u,v=512-u,512-v
            w=speckle(u,v,seed)
            pic.alpha_composite(tile,(u-16,v-17))
            if w%5==0:
                marina.riprap(d,u-26 if north else u+26,v-21 if north else v+21)
    pic.alpha_composite(tile,(480,479) if north else (0,0))
    for u,v in ((375,272),(413,220),(129,139),(227,289)):
        for dx,dy in [(-12,-6),(14,-3),(0,11)]:marina.riprap(d,u+dx,v+dy)


def extend(p):
    key=p.id[7:]
    rock=None
    if key=="224":
        # The reef shares its edge with the existing offshore rocks.
        # Extract one of those stamps from this map's own baked shore.
        uri0,_,_=p.art["scene"]
        stamp=np.array(sprite(uri0).crop((464,984,496,1017)))
        assert stamp[16,16,3]
        water=(stamp[:,:,2]>175)&(stamp[:,:,0]<128)
        stamp[water,3]=0
        rock=Image.fromarray(stamp)
    boxes={"eterna":[(32,32,dale)],"209":[(0,0,source)],
           "224":[(0,0,lambda im,s:reef(im,s,True,rock)),
                  (32,64,lambda im,s:reef(im,s,False,rock))]}
    def backdrop(im):
        for x,y,paint in boxes.get(key,[]):
            if not np.all(p.fixed[y:y+32,x:x+32]) or np.any(p.wet[y:y+32,x:x+32]):
                raise ValueError((p.id,"accessible hinterland",x,y))
            bg=Image.new("RGBA",(512,512))
            paint(bg,p.salt)
            assert bg.getchannel("A").getextrema()==(255,255)
            im.paste(bg,(x*16,y*16))
        # Small gaps under crowns, where neighbouring sheets meet.
        for i,j,n in {"203":[(32,31,1)],"route_204_north":[(28,31,4)],
                      "227":[(0,32,7)]}.get(key,[]):
            for x in range(i,i+n):
                assert p.fixed[j,x]
                im.paste(surface("lawn",speckle(x,j,p.salt)%8),(x*16,j*16))
        if key=="209":
            d=ImageDraw.Draw(im)
            for u in range(416,480):
                n=speckle(u,4,133)%5
                d.line((u,511,u,514+n),fill="#76bfe2")
                d.point((u,512),fill="#d0eff1" if n<3 else "#76bfe2")
            d.line((416,511,416,516),fill="#835250",width=2)
            d.line((480,511,480,516),fill="#835250",width=2)
        if key=="224" and p.data.get("platinum_flower")=="closed":
            im.paste(surface("sea",3),(384,1008))
            marina.riprap(ImageDraw.Draw(im),392,1016)
    p.depth.append(backdrop)
