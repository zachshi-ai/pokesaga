"""Two distinct promenades. Match the exits encoded by the local walk
scripts. A junction is three shallow entrances, never an opaque roof over
the player. Bridges are fixed to the shoreline beside the path."""
from PIL import Image, ImageDraw
from . import marina, pageant
from .bungalows import FOLDER,uri
from .tiles import speckle,surface

WEST=((17,19),(35,18))
EAST=((15,13),(26,12),(33,10),(41,19),(47,11),(47,37),(52,28))
INK="#644849"
BARK="#8b5441"
GOLD="#e0a45b"
CREAM="#ffebae"
DARK="#483844"
GLADE="#4a8256"
MOSS="#79a754"
LEAF="#bacc69"
BRICK="#a97458"
CLAY="#d59970"
SUN="#f3ca8e"
SHADE="#805957"
PAIRS=[("#206365","#469484","#89cf96","#d8efb8"),("#8b454a","#bf5f4e","#ed9464","#ffdda0")]


def pool(key,doc):
    ph=doc["physics"]
    wet=ph.setdefault("garden_pool",ph["water"])
    assert sum(map(sum,wet))==222
    for j,row in enumerate(wet):
        for i,v in enumerate(row):
            if v:ph["collision"][j][i]=1
    ph["water"]=[[0]*len(row) for row in wet]
    for i in (30,31):
        for j in (24,25):ph["collision"][j][i]=1


def tuft(d,x,y,salt,flower=False):
    for a,b in ((-3,-2),(1,-5),(3,-2),(-1,0)):
        d.ellipse((x+a-3,y+b-4,x+a+2,y+b),fill=GLADE,outline="#406247")
        d.rectangle((x+a-2,y+b-3,x+a+1,y+b-2),fill=MOSS)
        d.line((x+a-1,y+b-4,x+a,y+b-4),fill=LEAF)
    if flower:
        d.ellipse((x-2,y-9,x+2,y-5),fill=("#ef7664","#f6b452","#f3a6ac")[salt%3])
        d.point((x,y-7),fill=CREAM)


def paw(d,x,y,color):
    d.ellipse((x-2,y,x+2,y+2),fill=color)
    for a,b in ((-3,-2),(0,-3),(3,-2)):d.rectangle((x+a-1,y+b-1,x+a,y+b),fill=color)


def stone(d,x,y,w,h,s):
    # Masonry tumbling down from a weathered cap. Avoid bands of
    # identical rectangular bricks that read as another set of stairs.
    d.polygon([(x-2,y+3),(x+1,y),(x+w-4,y),(x+w-1,y+2),(x+w-2,y+h-1),
               (x+w-4,y+h),(x+1,y+h),(x-2,y+h-3)],fill=CLAY if s%5 else "#c08769",outline=SHADE)
    d.line([(x,y+2),(x+2,y+1),(x+w-4,y+1),(x+w-2,y+2)],fill=SUN)
    d.line([(x-1,y+h-3),(x+1,y+h-1),(x+w-4,y+h-1),(x+w-3,y+4)],fill=BRICK)
    d.point((x+2+s%3,y+3),fill=BRICK)


def cavern(color,closed=False):
    # Coordinates of the three striped sills are the centres of the
    # actual north, left and right pads relative to the street landing.
    bg,mid,hi,lip=PAIRS[color]
    im=Image.new("RGBA",(80,82))
    d=ImageDraw.Draw(im)
    d.ellipse((2,56,79,81),fill=(74,55,54,73))
    d.polygon([(1,69),(4,50),(7,39),(15,29),(17,19),(26,12),(41,9),(59,15),(68,33),
               (76,42),(78,71),(70,77),(11,77)],fill=SHADE,outline=INK)
    for row,(y,x,width,n) in enumerate([(11,28,20,2),(17,21,37,3),(24,18,43,4),
                                         (30,13,54,5),(37,10,61,5),(44,7,67,6),
                                         (51,6,69,5),(58,5,71,6),(65,4,73,5)]):
        for j in range(n):
            u=x+width*j//n
            w=x+width*(j+1)//n-u
            stone(d,u,y-(j*3+row)%2,w+1,9,speckle(row,j,3))
    for x,y in ((23,18),(27,15),(38,12),(43,11),(49,12),(56,17),(64,30),(19,30),(14,37),(6,57),(71,54)):
        tuft(d,x,y,x,x%4==3)
    for x,y in ((18,13),(49,5),(64,26)):
        d.line((x+1,y+7,x+1,y+17),fill=GLADE,width=2)
        for i in range(3):
            u=x+[0,2,-2][i]
            d.ellipse((u-2,y+5+i*3,u+2,y+9+i*3),fill=LEAF if i==0 else MOSS,outline=GLADE)
    # A jewel in the keystone identifies the circuit at a glance.
    d.polygon([(40,13),(50,21),(40,31),(30,21)],fill=bg,outline=INK)
    d.polygon([(40,14),(48,21),(40,29),(32,21)],fill=mid,outline=hi)
    paw(d,40,22,lip)
    if not closed:
        d.polygon([(8,59),(19,49),(61,49),(72,59),(69,72),(55,72),(50,81),(30,81),(24,72),(10,72)],
                  fill=BRICK,outline=INK)
        d.polygon([(12,62),(22,51),(57,51),(68,62),(62,69),(51,69),(47,79),(33,79),(29,69),(17,69)],
                  fill="#edbd80")
        for i in range(36):
            x,y=speckle(i,6,color)%31+25,speckle(i,4,color)%12+55
            d.point((x,y),fill=SUN if i%2 else "#cf9060")
        for x,y,dx in [(40,42,0),(20,57,-1),(60,57,1)]:
            d.rounded_rectangle((x-10,y-12,x+10,y+5),8,fill=SUN,outline=INK)
            d.rounded_rectangle((x-8,y-10,x+8,y+6),7,fill=BRICK,outline=SHADE)
            d.rounded_rectangle((x-7,y-8,x+7,y+7),6,fill=DARK,outline=INK)
            d.rectangle((x-7,y,x+7,y+7),fill=DARK)
            d.line((x-7,y+6,x+7,y+6),fill=INK)
            d.line((x-6,y+7,x+6,y+7),fill=BRICK)
            d.rectangle((x-2,y-11,x+2,y-8),fill=hi,outline=bg)
            # Striped lintel and a chevron recessed into the threshold.
            x,y=x-4*dx,y+(2 if dx==0 else 1)
            d.line([(x-3,y+2),(x,y-1),(x+3,y+2)] if not dx else
                   [(x-dx,y-2),(x+2*dx,y),(x-dx,y+2)],fill=lip,width=2)
        for x in (23,56):
            stone(d,x-7,64,17,9,1)
            tuft(d,x+2,69,x,True)
        for x in (23,57):stone(d,x-6,71,15,8,4)
        d.line((32,77,48,77),fill=BRICK)
        d.line((32,76,48,76),fill=CREAM)
    for x in (9,70):tuft(d,x,74,x,True)
    return im


def kiosk(color):
    bg,mid,hi,lip=PAIRS[color]
    im=Image.new("RGBA",(48,60))
    d=ImageDraw.Draw(im)
    d.rectangle((3,22,44,56),fill=INK)
    d.rectangle((7,25,40,53),fill=BRICK)
    for x in (5,40):
        d.rectangle((x-2,20,x+3,55),fill=BARK,outline=INK)
        d.line((x,21,x,51),fill=GOLD)
        d.rectangle((x-3,50,x+4,55),fill=SHADE,outline=INK)
    for y in range(27,53,5):
        d.line((8,y,39,y),fill=SUN)
    d.polygon([(0,20),(6,4),(41,4),(47,20),(46,25),(2,25)],fill=bg,outline=INK)
    d.rounded_rectangle((5,2,42,6),2,fill=mid,outline=bg)
    d.line((6,3,41,3),fill=hi)
    for r in range(7):
        x=r*6+3
        d.polygon([(x+2-(r//2),7),(x+7-r//2,7),(x+6,20),(x,20)],
                  fill=hi if r%2 else mid)
        d.rounded_rectangle((x,18,x+5,24),2,fill=lip if r%2 else hi,outline=bg)
    d.line((2,17,45,17),fill=lip)
    d.ellipse((17,1,30,14),fill=mid,outline=bg)
    paw(d,24,9,CREAM)
    return im


def create():
    for color,style in enumerate(("mint","umber")):
        kiosk(color).save(FOLDER/("garden_booth_"+style+".png"),optimize=True)
        cavern(color).save(FOLDER/("garden_pass_"+style+".png"),optimize=True)
    cavern(1,True).save(FOLDER/"garden_bluff.png",optimize=True)


def trailside(d,x,y,c):
    # A small sign points along the circuit. Its two feet stay in one
    # occupied tile; lettering sits below the head of a walker behind it.
    u,v=x*16+8,y*16+15
    a,b,k,m=PAIRS[c]
    d.ellipse((u-9,v-4,u+9,v),fill=GLADE if y>23 else BRICK)
    for i in (-5,4):
        d.rectangle((u+i-1,v-13,u+i+1,v-1),fill=GOLD,outline=BARK)
    d.rounded_rectangle((u-10,v-18,u+9,v-6),2,fill=a,outline=INK)
    d.rectangle((u-8,v-16,u+7,v-8),fill=k,outline=b)
    paw(d,u,v-11,a)
    d.line((u-10,v-17,u+9,v-17),fill=m)
    tuft(d,u+6,v,1)


def pier(d,x,y,r,b,horizontal=False):
    l=x*16;t=y*16;r=(r+1)*16-1;b=(b+1)*16-1
    # Timber is perpendicular to travel. Support posts run along the
    # water, stopping short of the middle island and its side landing.
    if horizontal:
        for i in range(l,r+1,6):
            d.rectangle((i,t,min(r,i+5),b),fill=GOLD,outline=BARK)
            d.line((i+1,t+1,i+1,b-1),fill=SUN)
            d.point((i+3,t+3),fill=BARK)
            d.point((i+3,b-3),fill=BARK)
        for j in (t-1,b+1):
            d.rectangle((l-1,j-1,r+1,j+1),fill=CLAY,outline=BARK)
            for u in (l+2,(l+r)//2,r-2):post(d,u,j)
    else:
        marina.timber(d,l,t,r,b)
        for u in (l+1,r-1):
            for v in (t+3,b-4):post(d,u,v)


def post(d,x,y):
    d.rectangle((x-2,y-4,x+2,y+1),fill=BARK,outline=INK)
    d.ellipse((x-3,y-6,x+3,y-2),fill=GOLD,outline=BARK)
    d.line((x-1,y-5,x+1,y-5),fill=SUN)


def threshold(im,d,x,side):
    u=x*16
    for j in range(48,53):
        for i in range(x-2,x+2):
            im.paste(surface("lawn",speckle(i,j,7)%8),(i*16,j*16))
    a,b,k,m=PAIRS[side]
    # The walk comes up through the outer two tiles, then narrows to
    # one beside the keeper. Replace the old offset carpet with the
    # actual pair of downward exits.
    l,t=u-16,48*16
    for y in range(4):
        for q in range(-1,3):
            if q not in ((0,1) if y>1 else (0,1,2) if not side else (-1,0,1)):continue
            im.paste(surface("trail",speckle(x+q,y,103)%8),(l+q*16,t+y*16))
    d.rectangle((u-16,809,u+15,831),fill=b,outline=a)
    d.rectangle((u-14,811,u+13,829),outline=k)
    for x0 in (-7,8):
        d.line([(u+x0-3,817),(u+x0,820),(u+x0+3,817)],fill=m,width=2)
    for q in (-1,1):
        v=u+q*24
        tuft(d,v,797,q,True)
        tuft(d,v-3,802,q,True)
        post(d,v,823)
    # Public face of the desk and side ledge, without covering staff.
    i=11 if side==0 else 52
    x,y=16*i,46*16
    dx=-1 if not side else 1
    for j in (-1,0,1):
        d.rectangle((x,y+j*16,x+15,y+15+j*16),fill=BARK,outline=INK)
        d.rectangle((x+1,y+j*16+1,x+14,y+j*16+12),fill=GOLD,outline=CLAY)
        d.line((x+1,y+j*16+2,x+14,y+j*16+2),fill=SUN)
    d.rectangle((x+3,y+2,x+11,y+10),fill=CREAM,outline=BRICK)
    d.line((x+5,y+4,x+9,y+4),fill=CLAY)
    d.line((x+5,y+6,x+8,y+6),fill=CLAY)
    tuft(d,x+8,y-4,side,True)
    # Side bench under the window
    x+=dx*16
    d.rectangle((x-5,y+14,x+20,y+29),fill=b,outline=INK)
    d.line((x-3,y+16,x+18,y+16),fill=k,width=2)
    paw(d,x+8,y+23,m)


def apply(p):
    p.retire_sheet("2b43af02","8b551d35","2f525f0a","7900da9d","5f387813","63c8bb2d")
    marina.embankment(p,town=True)
    def add(name,x,y,cx,cy):
        row=[uri(name),x,y,[cx,cy]]
        p.additions.append(row)
        p.props.append(row)
    for x,y in WEST+EAST:
        assert not p.fixed[y,x] and p.fixed[y,x-1] and p.fixed[y,x+1] and not p.fixed[y-1,x]
        add("garden_pass_"+("mint" if (x,y) in WEST else "umber"),x,y-2,40,50)
    add("garden_bluff",59,20,40,82)
    add("garden_booth_mint",10,45,24,44)
    add("garden_booth_umber",53,45,24,44)
    add("court_jet0",31,26,40,85)
    p.art["prop_cycles"]={uri("court_jet0"):[uri("court_jet%d"%f) for f in range(pageant.FRAMES)]}
    signs={(9,19):"西园 · 绿石窟\n两座小屋相通。进门再向左、向上或向右走一步，都能到另一座小屋。",
           (36,24):"沿湖往西去接待处，向北上石阶去绿石窟。过南面木桥就到湖心岛。",
           (20,31):"绕湖散步时，偶尔回头看看伙伴吧。走满两百步，它或许会捡到小礼物。",
           (21,13):"今天向老爷爷问好了吗？他每天都会带一份礼物来。",
           (39,11):"东园 · 红石窟\n走进这座小屋，直走回到东门。左转去南面的庭院，右转去西边的山谷。",
           (41,11):"上面的山道藏着一枚古钱币。绕到山道右边，留心脚下。"}
    for pos,text in signs.items():marina.board(p,[pos],text)
    def draw(im):
        d=ImageDraw.Draw(im)
        # Two narrow spans interrupted by the real island and an extra
        # bridge from the reception bank. The steps on the knoll remain.
        pier(d,16,41,18,42,True)
        pier(d,35,30,36,37)
        # A single grass promontory under the two root systems.
        for i in (30,31,32,33):
            for j in (30,31):im.paste(surface("lawn",i%8),(i*16,j*16))
        d.line((479,483,479,511,544,511,544,483),fill=GLADE,width=2)
        d.line((480,512,543,512),fill="#a7e3df")
        for u in (485,500,515,528,537):tuft(d,u,510,u,u%3==0)
        for i in (37,38,39,40):
            d.line((i*16,480,i*16+15,480),fill=GLADE,width=2)
        # The far side of the bridge crosses the flowered headland;
        # edge plantings belong beyond the plank surface.
        for i,j in ((37,34),(38,33),(35,38),(36,38),(37,39),(35,39),(36,39)):
            im.paste(surface("lawn",speckle(i,j,15)%8),(i*16,j*16))
        tuft(d,37*16+6,34*16+15,3,True)
        tuft(d,38*16+8,33*16+13,3,False)
        for x,side in ((11,0),(53,1)):
            threshold(im,d,x,side)
            # Blend each booth's entry into the bend in the towpath.
            i=12 if not side else 51
            for j in (45,46,47):
                im.paste(surface("trail",speckle(i,j,72)%8),(i*16,j*16))
        for x,y in signs:trailside(d,x,y,int(y<=13))
        for x,y in WEST+EAST:
            # Small footmarks before every active door on hard-packed dust.
            u,v=x*16+8,(y+1)*16
            for i in range(3):
                q=u+(-3,3,-2)[i]
                d.ellipse((q-1,v+1+i*3,q+1,v+2+i*3),fill="#bf925d")
    p.depth.append(draw)


def waystones(p):
    """Mark the two west spurs and the junction above the east clearing.
    The walking counter already belongs to the active companion."""
    markers={(13,42):"西园 · 木桥　往北走到岔路，往东过桥去湖心。",
             (11,24):"西园 · 花篱　东边的小路通向喷泉，往北登台阶可到绿石窟。",
             (46,28):"东园 · 林边　沿着小路往南回东门，往北去红石窟。"}
    for pt,title in markers.items():
        marina.board(p,{pt},title)
        p.objects[-1]["walk_meter"]=True
    def finish(im):
        d=ImageDraw.Draw(im)
        for x,y in markers:
            u=x*16+8
            v=y*16+13
            dark,cover,lite,cream=PAIRS[int(x>40)]
            if x>40:
                # The east fork sits against a vertical bank. Recess a
                # plaque into the face instead of planting a post on air.
                d.rounded_rectangle((u-7,v-12,u+7,v),2,fill=dark,outline=INK)
                d.rectangle((u-5,v-11,u+6,v-2),fill=cover,outline=SUN)
                for i in [-4,5]:d.point((u+i,v-7),fill=CREAM)
                paw(d,u+1,v-6,cream)
                continue
            d.ellipse((u-8,v-3,u+7,v+1),fill=GLADE)
            d.rounded_rectangle((u-6,v-14,u+5,v),3,fill=BRICK,outline=DARK)
            d.rounded_rectangle((u-7,v-17,u+6,v-4),4,fill=cover,outline=DARK)
            d.line((u-5,v-15,u+3,v-15),fill=lite)
            paw(d,u,v-9,cream)
            d.line((u-4,v-2,u+3,v-2),fill=SUN)
            tuft(d,u-5,v,12,True)
        # The foot of the second rose bed, below the western stairway.
        assert p.fixed[31,13]
        d.rectangle((13*16+4,30*16+9,13*16+10,31*16+11),fill="#c1dad4",outline="#679694")
        d.line((13*16+6,30*16+9,13*16+6,31*16+9),fill="#f3ffea",width=2)
        for i in (2,6,11):
            pageant.roses(d,13*16+i,31*16+7+i%4,"#e89ebc")
    p.depth.append(finish)
