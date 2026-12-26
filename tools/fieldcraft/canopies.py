"""Five different street ends. Directional signs are attached to the
front of each north gate, never placed on a landing or a walking lane."""
from PIL import ImageDraw
from .urban import STONE,block
from .depots import cornice,column,clock
from .tiles import speckle
from .habitation import exhibit
from .districts import support
from .borders import daisies


NOTES={
    31:"道馆街　北边通中央广场。往南走，东侧的绿招牌是道馆，西侧有栋写字楼。",
    32:"北街　穿过钟楼就是４号道路的关口。南边是中央广场。东侧有名片交换所和对战沙龙。",
    33:"时尚街　北边是中央广场，东边的调色盘是飞云画室。南边的两条小路都能到海滨。",
    34:"飞云街　北边是中央广场。西侧有访客中心，东侧是海风公寓。沿街往南就到港口。",
    35:"窄巷　穿过拱门到中央广场。小巷咖啡馆在东边，认准招牌上的咖啡杯。"}
THEMES={
    # Skyline, shopfronts, gatekeeper's tower, roof shade, body & reflection
    31:("cream","red","teal","#345a52","#459665","#a7cf71"),
    32:("red","sand","sand","#74404d","#b75343","#ffc67b"),
    33:("sand","cream","ice","#854259","#d56a82","#ffbec2"),
    34:("teal","indigo","cream","#2d526e","#458895","#9fdfdb"),
    35:("indigo","grey","red","#643736","#a15a41","#ed975b")}
PALE="#ffecbf"
INK="#37354c"
BRASS="#efb553"


def token(d,x,y,n,r=9):
    """Landmarks visible over the arched doors from a few steps back."""
    _,_,_,dark,accent,light=THEMES[n]
    def box(a,b,c,e,col,edge=None):
        d.rectangle((x+a,y+b,x+c,y+e),fill=col,outline=edge)
    def circ(a,b,c,e,col,edge=None):
        d.ellipse((x+a,y+b,x+c,y+e),fill=col,outline=edge)
    if n==31:
        for a,b in ((-5,2),(5,2),(0,-5)):
            d.polygon([(x+a+i,y+b+j) for i,j in ((-4,-2),(0,-5),(4,-2),(4,2),(0,5),(-4,2))],
                      fill=BRASS,outline=INK)
            d.line((x+a-2,y+b,x+a,y+b-2,x+a+2,y+b),fill=PALE,width=2)
    if n==32:
        clock(d,x,y,r,(INK,dark,accent,BRASS,PALE))
    if n==33:
        circ(-10,-8,9,8,PALE,INK)
        circ(3,1,10,9,dark)
        for a,b,c in ((-5,3,"#399b94"),(-6,-2,"#c75171"),(0,-5,"#e6a526"),(5,-3,"#4269af")):
            circ(a-2,b-2,a+1,b+1,c)
        d.line((x-1,y+7,x+9,y-5),fill="#744339",width=2)
        circ(7,-7,10,-3,"#ba423b")
    if n==34:
        # Two curved gull wings against the blue harbour shield.
        d.line((x-5,y+7,x-5,y-5,x+6,y-2,x-5,y+1),fill=BRASS,width=2)
        d.polygon([(x-3,y-5),(x+6,y-2),(x-3,y+1)],fill=PALE)
        d.polygon([(x-10,y+3),(x+10,y+3),(x+6,y+7),(x-7,y+7)],fill=PALE)
        d.line((x-10,y+9,x+6,y+9),fill=light)
    if n==35:
        circ(2,-2,10,5,dark,PALE)
        box(-9,-3,6,4,PALE)
        circ(-9,-3,6,7,PALE)
        circ(-8,-4,5,0,"#522f35",BRASS)
        d.line((x-10,y+8,x+8,y+8),fill=BRASS,width=2)
        for a in (-5,0):d.line((x+a,y-5,x+a-1,y-7,x+a+1,y-10),fill=light)


def striped(d,x,y,w,dark,accent,light):
    for i in range(-w,w,8):
        left=x+i
        d.polygon(((left+2,y),(left+9,y),(left+7,y+8),(left,y+8)),
                  fill=accent if (i//8)%2 else PALE,outline=dark)
        d.rounded_rectangle((left,y+7,left+7,y+12),radius=3,
            fill=light if (i//8)%2 else PALE,outline=dark)


def arcade(im,l,r,bottom,n,seed):
    """A line of lit shop windows with low planters. No false doors."""
    _,_,tone,dark,accent,light=THEMES[n]
    wall,high,low,edge,_=STONE[tone]
    d=ImageDraw.Draw(im)
    if r-l<8:return
    d.rectangle((l,bottom-72,r,bottom),fill=wall,outline=edge)
    d.rectangle((l,bottom-68,r,bottom-61),fill=accent,outline=INK)
    d.line((l+1,bottom-66,r-1,bottom-66),fill=light,width=2)
    for y in (bottom-48,bottom-11):
        d.line((l,y,r,y),fill=edge,width=2)
        d.line((l,y+2,r,y+2),fill=high)
    for a in range(l+10,r-13,24):
        b=bottom-18
        d.rectangle((a-2,b-24,a+19,b+1),fill=high,outline=edge)
        d.rectangle((a,b-22,a+17,b),fill="#386182",outline=INK)
        for j in (0,9):
            color="#f1b765" if speckle(a,j,seed)%4==0 else "#649faf"
            d.rectangle((a+j+1,b-18,a+j+7,b-1),fill=color)
            d.line((a+j+1,b-11,a+j+6,b-16),fill=high,width=2)
            d.line((a+j+1,b-5,a+j+7,b-5),fill=edge)
        if n==33:striped(d,a+8,b-27,8,dark,accent,light)
        else:
            d.rectangle((a-2,b-27,a+19,b-21),fill=accent,outline=dark)
            d.line((a,b-25,a+17,b-25),fill=light)
    # The sill itself is one cell deep and solid. Cropped windows and
    # planted troughs stop at the ends of the covered walk.
    d.rectangle((l,bottom-8,r,bottom),fill=low,outline=edge)
    for x in range(l+8,r-9,40):
        y=bottom-6
        d.rectangle((x-5,y-5,min(x+17,r-1),y+4),fill="#b7734d",outline=INK)
        d.line((x-4,y-3,min(x+15,r-1),y-3),fill="#ffcc86",width=2)
        daisies(d,x+2,y-6,seed%4)
        if x+16<r:daisies(d,x+10,y-6,n%4)


def arch(im,tx,ty,n):
    x=tx*16+8
    v=(ty+1)*16-1
    _,_,tone,dark,accent,light=THEMES[n]
    wall,high,low,edge,_=STONE[tone]
    stone=edge,low,wall,high,PALE
    d=ImageDraw.Draw(im)
    def rect(a,b,c,e,color,border=None):
        d.rectangle((x+a,v+b,x+c,v+e),fill=color,outline=border)
    def vault(half,top,ink):
        d.ellipse((x-half,v+top,x+half,v+top+2*half),fill=ink)
        rect(-half,top+half,half,-1,ink)
    # Copper roof on the arch and, on North Street, a taller clock tower.
    height=148 if n==32 else 119 if n in (31,33) else 128
    rect(-43,-height+23,43,0,wall,edge)
    for side in (-1,1):
        column(d,x+side*38,v-height+27,v-1,stone,7)
    d.polygon(((x-46,v-height+25),(x-27,v-height),(x+27,v-height),(x+46,v-height+25)),
              fill=accent,outline=INK)
    for j in range(4,24,4):
        w=28+j*3//4
        rect(-w,-height+j,w,-height+j+1,dark)
        rect(-w+1,-height+j+2,w-1,-height+j+2,light)
    rect(-29,-height-2,29,-height+2,light,INK)
    cornice(d,x-46,x+46,v-height+24,stone)
    for i in (-1,1):
        u=x+25*i
        d.rounded_rectangle((u-6,v-height+34,u+6,v-72),radius=5,fill="#2b505e",outline=INK)
        d.line((u-3,v-height+36,u-3,v-75),fill="#94ccd0",width=2)
    if n==32:clock(d,x,v-95,24,stone)
    else:
        y=v-82 if n in (31,33) else v-86
        for r,c in ((18,edge),(17,high),(15,dark),(13,accent),(11,dark)):
            d.ellipse((x-r,y-r,x+r,y+r),fill=c)
        token(d,x,y,n)
    cornice(d,x-44,x+44,v-66,stone)
    vault(28,-58,edge)
    vault(26,-56,low)
    vault(23,-53,PALE)
    vault(20,-50,edge)
    vault(17,-48,"#323a50")
    vault(13,-44,"#19273c")
    for i in (-1,1):
        u=x+23*i
        column(d,u,v-32,v,stone,9)
        u=x+31*i
        d.rounded_rectangle((u-4,v-46,u+4,v-30),radius=3,fill=dark,outline=INK)
        d.rectangle((u-2,v-42,u+2,v-34),fill="#ffdd88")
        d.line((u-1,v-41,u-1,v-37),fill=PALE)
    if n==33:
        striped(d,x,v-61,32,dark,accent,light)
    for j in range(3):
        rect(-9-j*3,-15+j*5,9+j*3,-11+j*5,("#837065","#ad9181","#d6ba8d")[j],edge)
    rect(25,-22,39,-6,INK)
    rect(26,-21,38,-7,PALE,BRASS)
    for j in (0,4,8):rect(28,-18+j,36-(j//2),-17+j,edge)


def skyline(p,im,west,east,top):
    """Build back from one actual doorway. The north ends of these
    streets used to be a large opaque strip with one slot cut out."""
    n=int(p.id[-2:])
    (tx,ty),=[q for q in p.ports if q[1]==top]
    l=(west+1)*16;r=east*16-1
    v=(ty+1)*16-1
    d=ImageDraw.Draw(im)
    d.rectangle((l,0,r,v),fill="#566272")
    # Overlap the next row, leaving visible rooftops above the cornice.
    for depth in range(0,top*16,96):
        cols=max(2,round((r-l)/98))
        for i in range(cols):
            a=l+round(i*(r-l+1)/cols)
            b=l+round((i+1)*(r-l+1)/cols)-1
            roof=speckle(i,depth,n)
            h=124+7*(roof%5)
            style=THEMES[n][(i+depth//96)%3]
            building=block(b-a+1,h,style,shop=False,vents=True,hotel=roof%3==0)
            im.alpha_composite(building,(a,min(depth+92,v-67)-h))
    arcade(im,l,r,v,n,p.salt)
    arch(im,tx,ty,n)


def directories(p,top):
    n=int(p.id[-2:])
    (x,y),=[q for q in p.ports if q[1]==top]
    assert p.fixed[y,x+2] and p.dry[y+1,x+2]
    support(p,{(x+2,y)})
    exhibit(p,x+2,y,NOTES[n])
    p.lane(1,(x,y+1),(x+2,y+1))


def side_lobby(pic,x,y,side,color,n):
    """A projecting two-storey bay, facing the little cross-street."""
    from PIL import Image
    from .studio import star
    h=97
    w=min(87,16*x-1 if side<0 else pic.width-(x+1)*16)
    if w<53:raise ValueError(("no facade",n,x))
    im=Image.new("RGBA",(w,h+3))
    d=ImageDraw.Draw(im)
    wall,high,low,edge,_=STONE[THEMES[n][2]]
    d.rectangle((1,17,w-2,h),fill=wall,outline=edge)
    d.polygon(((0,21),(6,1),(w-8,1),(w-1,21)),fill=color,outline=edge)
    for j in (4,9,14):d.line((6,j,w-9,j),fill=low,width=2)
    for u in range(11,w-10,17):
        d.rectangle((u,24,u+12,44),fill=low,outline=edge)
        d.rectangle((u+1,25,u+11,43),fill="#5d92a4")
        d.line((u+2,34,u+9,26),fill="#c3e1da",width=2)
        d.line((u+6,25,u+6,43),fill=edge)
        d.line((u,36,u+12,36),fill=edge)
        if u>=28:
            d.rectangle((u,65,u+12,84),fill="#5986a0",outline=edge)
            d.line((u+2,75,u+9,68),fill="#cde2dd",width=2)
            d.line((u+2,70,u+10,70),fill=edge)
            d.line((u+6,66,u+6,84),fill=edge)
    stone=edge,low,wall,high,PALE
    for u in [4,w-6]:column(d,u,23,h-1,stone)
    for v in [19,45,h-6]:cornice(d,1,w-2,v,stone)
    if n in (33,35):striped(d,w//2,51,32,edge,color,high)
    else:
        d.rectangle((1,51,w-1,60),fill=color,outline=INK)
        d.line((2,53,w-2,53),fill=PALE)
    # Side reveal and the actual threshold at the very edge of the bay.
    d.rectangle((0,62,24,h-1),fill=low,outline=INK)
    d.rectangle((0,64,20,h-2),fill="#243044",outline=INK)
    for i in (1,10):
        d.polygon([(i,65),(i+7,68),(i+7,91),(i,95)],fill="#4c7491",outline=INK)
        d.line((i+1,75,i+6,69),fill="#b7ebdc",width=2)
        d.line((i+5,81,i+5,86),fill=BRASS,width=2)
    d.rectangle((0,92,21,96),fill="#dfbc8d",outline=INK)
    if side<0:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    near=x*16 if side<0 else x*16+16
    pic.alpha_composite(im,(near-w if side<0 else near,(y+1)*16-h))
    d=ImageDraw.Draw(pic)
    a=near+side*11;b=16*y-37
    d.rectangle((a-14,b-14,a+14,b+14),fill=INK,outline=edge)
    d.rectangle((a-12,b-12,a+12,b+12),fill=color,outline=PALE)
    if side>0 and n!=32:
        token(d,a,b,n)
    elif n==32 and y==36:
        for i in (0,4):
            d.rectangle((a-9+i,b-7+i,a+5+i,b+2+i),fill=PALE,outline=INK)
            d.line((a-3+i,b-3+i,a+2+i,b-3+i),fill=color)
    elif side<0 and n==34:
        d.ellipse((a-2,b-9,a+2,b-5),fill=PALE)
        d.rectangle((a-2,b-2,a+2,b+7),fill=PALE)
        d.line((a-5,b+7,a+5,b+7),fill=PALE,width=2)
    else:star(d,a,b,9,BRASS,PALE)
