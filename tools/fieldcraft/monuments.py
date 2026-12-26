"""The League approach and the summit ruins.

Draw in whole screen pixels. Anchor stones to the foot of each blocking
cluster, not the origin of the projected model. Keep the dialogue line
above the two central broken columns, even in the alternate scenes.
"""
from math import pi,cos,sin
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
from .bungalows import FOLDER,uri
from .tiles import speckle,surface

OLD={"00f8050a","74c9d4c8","2852eced","cd53bf75","f422be07","98290a6c","a5a2cc7d"}
# Old pivot -> pair of occupied cells at the foot, depth, design.
BASES={
 (24,35):(23,34,2),(39,34):(38,34,3),
 (29,37):(28,36,0),(34,37):(33,36,1),
 (26,38):(25,37,1),(36,38):(36,37,0),
 (24,41):(23,41,4),(39,41):(38,41,5),
 (29,41):(28,41,3),(34,41):(34,41,2),
 (26,44):(27,43,6),(37,44):(34,43,7),
 (24,48):(23,47,3),(39,48):(38,47,2),
 (28,49):(27,49,4),(35,49):(34,49,5)}
HEIGHTS=(32,38,48,52,69,75,18,15)
STONE=["#4e4650","#766059","#977a5e","#bca276","#d0bd89","#e1d39e","#f5e7ae","#fff7cd"]
METAL=["#593943","#95543c","#c7873f","#e6a340","#ffd965","#fff9be"]
BLUE=["#3e3e57","#53617b","#798a95","#aab9b8","#dde2cc","#fff4cf"]


def replace(p,pivot,x,y):
    if pivot=="66e98731":
        assert p.fixed[y,x]
        return [uri("mine_drum"),x,y,[8,16]]
    if pivot=="511fd774" and p.id=="sinnoh_league":
        assert p.fixed[y-1:y+1,x-1:x+1].all()
        return [uri("summit_cup"),x,y,[24,54]]
    if pivot in OLD and p.id.startswith(("sinnoh_spear","sinnoh_hall_of_origin")):
        a,b,i=BASES[x,y]
        assert p.fixed[b,a:a+2].all() and not {(a,b),(a+1,b)}&p.reserved,(p.id,a,b)
        return [uri("sun_column%d"%i),a,b,[9,HEIGHTS[i]]]


def moulding(d,x,y,w,p):
    d.rectangle((x,y,x+w-1,y+4),fill=p[2],outline=p[0])
    d.line((x+1,y+1,x+w-2,y+1),fill=p[-1])
    d.line((x+1,y+2,x+w*2//3,y+2),fill=p[4])
    d.line((x+2,y+3,x+w//2,y+3),fill=p[3])
    for u in (x+4,x+w-6):
        d.line((u,y+2,u,y+3),fill=p[1])


def column(i):
    h=HEIGHTS[i]
    im=Image.new("RGBA",(34,h+1))
    d=ImageDraw.Draw(im)
    p=STONE
    d.ellipse((1,h-7,33,h),fill=(62,47,60,127))
    d.rectangle((2,h-9,31,h-3),fill=p[2],outline=p[0])
    d.rectangle((3,h-8,27,h-5),fill=p[4])
    d.line((11,h-5,11,h-3),fill=p[1])
    moulding(d,1,h-10,32,p)
    moulding(d,3,h-14,28,p)
    if i>=6:
        d.line((21,h-9,19,h-8,16,h-3),fill=p[1])
        for x,y in [(22,h-12),(9,h-11),(12,h-14)]:
            d.polygon([(x-4,y),(x-2,y-3),(x+2,y-4),(x+6,y+1),(x+1,y+2)],fill=p[3],outline=p[1])
            d.line((x-2,y-2,x+2,y-3,x+3,y-2),fill=p[6])
        return im
    y=9 if i>3 else 0
    for a,b,j in ((6,28,0),(7,27,1),(8,25,3),(10,23,5),(11,18,6)):
        d.rectangle((a,y,b,h-15),fill=p[j])
    for x,c in ((9,2),(13,3),(18,3),(23,1),(26,0)):
        d.line((x,y+2,x,h-16),fill=p[c])
        d.line((x+1,y+3,x+1,h-17),fill=p[c+2])
    if i>3:
        moulding(d,4,9,26,p)
        d.rectangle((3,3,30,10),fill=p[2],outline=p[0])
        d.rectangle((4,4,26,8),fill=p[4])
        for a in (6,12,18,24):
            d.rectangle((a,5,a+2,8),fill=p[1])
            d.line((a+3,5,a+3,8),fill=p[6])
        moulding(d,1,0,32,p)
    else:
        # Each break exposes the core and a separate sunlit fracture.
        top=[(6,3),(11,6),(17,4),(20,1),(26,5),(28,4)]
        if i%2:top=[(34-u,v+u%4)for u,v in top[::-1]]
        d.polygon([(6,0),(28,0)]+top[::-1],fill=(0,0,0,0))
        d.polygon(top+[(22,10),(16,8),(12,12),(6,8)],fill=p[4],outline=p[0])
        d.line([(x,y+1)for x,y in top],fill=p[7])
        d.line((8,8,12,11,15,7,19,7),fill=p[2])
        d.line((12,12,14,14,12,18),fill=p[1])
    if h>44:
        for j in range(2):
            y=(19 if i>=4 else 13)+j*16
            if y>=h-19:continue
            d.line((7,y,12,y,15,y+2,21,y+1,27,y+1),fill=p[2])
            d.line((12,y,10,y+4,12,y+8),fill=p[1])
            d.line((8,y+1,11,y+1),fill=p[7])
            d.line((16,y+3,21,y+2),fill=p[7])
        for j in range(8):
            x=7+speckle(i,j,2)%19
            y=h-14-j*2
            d.line((x,y,x+2,y-1),fill=p[2])
            d.point((x+1,y+1),fill=p[6])
    return im


def drum():
    im=Image.new("RGBA",(16,16))
    d=ImageDraw.Draw(im)
    d.ellipse((1,10,15,15),fill=(62,47,60,110))
    d.rounded_rectangle((1,1,14,14),radius=2,fill="#813e42",outline="#392943")
    d.rectangle((2,4,10,12),fill="#c24e39")
    d.line((4,4,4,12),fill="#ec8151")
    for v in (6,11):
        d.line((1,v,14,v),fill="#403149")
        d.line((2,v-1,12,v-1),fill="#b8b4a5")
        d.line((3,v-1,5,v-1),fill="#fff6b8")
    d.ellipse((1,0,14,4),fill="#e08353",outline="#442a45")
    d.line((3,1,8,1),fill="#ffd67d")
    d.line((9,2,11,2),fill="#86383d")
    return im


def trophy():
    im=Image.new("RGBA",(32,54))
    d=ImageDraw.Draw(im)
    p=BLUE
    d.ellipse((0,45,31,53),fill=(46,38,62,117))
    d.rectangle((4,29,27,47),fill=p[1],outline=p[0])
    d.rectangle((5,32,22,45),fill=p[3])
    for a in (7,22):
        d.rectangle((a,31,a+2,46),fill=p[2])
        d.line((a,31,a,46),fill=p[4])
    moulding(d,1,46,30,p)
    moulding(d,3,43,26,p)
    moulding(d,2,27,28,p)
    moulding(d,4,24,24,p)
    d.rectangle((11,33,20,40),fill=METAL[1],outline=p[0])
    for a in (35,37):d.line((13,a,18,a),fill=METAL[4])
    m=METAL
    for a in (1,19):
        d.ellipse((a,5,a+11,17),outline=m[0],width=4)
        d.ellipse((a+1,6,a+10,16),outline=m[3],width=2)
        d.line((a+3,6,a+7,6),fill=m[5])
    d.rectangle((13,13,18,22),fill=m[2],outline=m[0])
    d.line((14,16,14,21),fill=m[5])
    moulding(d,8,20,16,m)
    d.polygon([(6,4),(25,4),(23,13),(19,17),(12,17),(8,13)],fill=m[1],outline=m[0])
    d.polygon([(7,4),(22,4),(21,12),(17,16),(13,16),(9,12)],fill=m[3])
    d.polygon([(9,4),(15,4),(15,15),(11,12)],fill=m[4])
    d.line((10,5,11,10,13,13),fill=m[5],width=2)
    moulding(d,5,1,22,m)
    d.polygon([(16,6),(19,10),(16,14),(13,10)],fill="#599fb7",outline=BLUE[0])
    d.line((15,10,16,8),fill="#c6faf4")
    return im

def plunge(width,frame):
    # The six poses meet on the sharp lip but fall at three different
    # rates. One continuous drawing per spill avoids a 16-pixel repeat.
    w=16*width
    im=Image.new("RGBA",(w,48))
    d=ImageDraw.Draw(im)
    d.rectangle((0,9,w-1,37),fill="#2b6195")
    for x in range(0,w,2):
        k=speckle(x//2,width,6)
        t=9+k%4
        b=36+k//7%4
        c=("#72c9df","#67bddb","#51a2cb","#428cbe","#5999c4","#68c3de","#438fc1","#a4e0e8")[(k//23+x//3)%8]
        d.line((x,t,x,b),fill=c,width=2)
        d.line((x,t+1,x,t+4),fill="#b3f9f6",width=2)
        d.line((x,t+5,x,t+7),fill="#94dbea",width=2)
        for y in range(t+2,b):
            a=(y-t+int(k//43)-(2+k%3)*frame)%12
            if a<3 and k%4<2:
                d.line((x,y,x+1,y),fill="#b1eaf0" if y-t<18 else "#89cbef")
            elif not a and k%7==1:d.point((x,y),fill="#ecfcff")
        d.line((x,b-4,x,b),fill="#9ed8ea",width=2)
        d.line((x,b+1,x,b+4),fill="#60bfdb",width=2)
    for x in range(-2,w+1,5):
        k=speckle(x,width,9)
        t=11+k%2+(frame+k)%6//3
        d.ellipse((x-2,t-3,x+6,t+3),fill="#c9f3f4")
        d.arc((x-2,t-3,x+6,t+4),158,338,fill="#fdfff6",width=2)
        s=(frame+k)%6
        y=35+int(cos(pi*s/3)*2)
        d.ellipse((x-3,y-3,x+6,y+5),fill="#ade8f6")
        d.arc((x-3,y-3,x+6,y+4),164,350,fill="#f5ffff",width=2)
        d.line((x-2,y+6,x+3,y+6),fill="#dfedf9")
        if k%3==0:
            d.line((x-3,5-s//2,x+4,5-s//2),fill="#aae6ee")
            d.line((x,42+s,x+5,42+s),fill="#b9eaf2")
        if k%4!=0:
            y=y-3-int(abs(sin(pi*s/6))*4)
            d.line((x+2,y,x+3,y+1),fill="#ffffff")
    return im


def create():
    FOLDER.mkdir(exist_ok=True,parents=True)
    def save(im,k):im.save(FOLDER/(k+".png"),optimize=True)
    save(drum(),"mine_drum")
    save(trophy(),"summit_cup")
    for i in range(1,9):save(signet(i),"summit_gem%d"%i)
    for i in range(len(HEIGHTS)):save(column(i),"sun_column%d"%i)
    for w in (3,7,11,16):
        for t in range(6):save(plunge(w,t),"torrent_%d_%d"%(w,t))


def spills(p):
    if p.id in ("sinnoh_208","sinnoh_route_210_north"):
        p.retire_sheet("5ea1d488","7477977c")
    elif p.id not in ("sinnoh_league","sinnoh_victory_road_b1f","sinnoh_mt_coronet_4f_rooms_1_and_2"):return
    falls=np.asarray(p.data["physics"]["waterfall"])!=0
    # Paint water anew under the moving foam. The old field models put
    # the whitewater three steps upstream of the climb trigger.
    def scrub(im):
        for row,col in zip(*np.nonzero(ndimage.binary_dilation(falls,structure=np.ones((3,1))))):
            assert p.wet[row,col]
            im.paste(surface("water",speckle(int(col),int(row),p.salt)%8),(int(col)*16,int(row)*16))
    if not p.indoor:p.depth.append(scrub)
    p.art["prop_cycles"]={}
    labels,count=ndimage.label(falls)
    for i in range(1,count+1):
        ys,xs=np.nonzero(labels==i)
        w=int(len(xs))
        assert np.ptp(xs)+1==w and len(set(ys))==1 and w in (3,7,11,16)
        frames=[uri("torrent_%d_%d"%(w,j)) for j in range(6)]
        phase=(2*i)%6
        # Sprite starts in the row immediately above the climb. Its
        # drawing priority stays behind swimmers in all three rows.
        x,y=int(min(xs)),int(ys[0])
        row=[frames[phase],x,y-2,[8,0]]
        p.props.append(row)
        p.additions.append(row)
        p.art["prop_cycles"][frames[phase]]=frames[phase:]+frames[:phase]


def victory_gate(im,u,v,east=False):
    # The upper tunnel mouths east, the lower one south. The carved
    # lintel and lamps are outside the 3-tile transfer band.
    gate=Image.new("RGBA",(80,42))
    d=ImageDraw.Draw(gate)
    p=BLUE
    d.rounded_rectangle((1,1,78,44),radius=12,fill=p[1],outline=p[0],width=2)
    d.rounded_rectangle((10,6,69,48),radius=10,fill=p[2],outline=p[4])
    d.rounded_rectangle((14,11,65,56),radius=10,fill="#252239",outline=p[0],width=2)
    for j in range(3):
        d.line((16,30+j*4,63,30+j*4),fill=("#42354a","#584358","#785b5e")[j],width=4)
        d.line((16,31+j*4,63,31+j*4),fill=("#2f2d43","#393347","#493747")[j])
    for j in range(7):
        x=j*10+5
        d.rectangle((x,4,x+9,12),fill=p[2],outline=p[0])
        d.line((x+1,5,x+8,5),fill=p[4])
        d.line((x+1,6,x+1,10),fill=p[3])
    for x in (2,65):
        moulding(d,x,10,13,p)
        d.rectangle((x+1,14,x+11,39),fill=p[1],outline=p[0])
        d.rectangle((x+2,14,x+8,37),fill=p[3])
        d.line((x+4,17,x+4,36),fill=p[2])
        moulding(d,x,35,13,p)
        d.rectangle((x+3,18,x+10,28),fill=METAL[2],outline=METAL[0])
        d.rectangle((x+4,20,x+8,25),fill=METAL[4])
        d.line((x+5,21,x+5,24),fill=METAL[5])
    d.polygon([(33,2),(46,2),(44,11),(39,15),(35,11)],fill=METAL[3],outline=METAL[0])
    d.polygon([(35,4),(43,4),(42,9),(39,12),(37,9)],fill="#92464a")
    d.line((37,6,39,9,41,6),fill=METAL[5])
    if east:
        gate=gate.transpose(Image.Transpose.ROTATE_270)
        im.alpha_composite(gate,(u,v-40))
    else:im.alpha_composite(gate,(u-40,v))


def summit(p,im):
    from .outcrops import EARTH,strata,clusters
    # Rather than stacking shallow concentric walls, resolve a single
    # wooded bluff. The shore and all four pockets behind the trophies
    # still follow the survey grid, including the hidden plate.
    cliffs=p.fixed&~p.wet
    terraces=[(10,5,20,15),(6,6,7,13),(23,6,24,13),(8,6,8,8),(22,6,22,8),
              (8,50,12,54)]
    for a,b,c,e in terraces:
        for j in range(b,e+1):
            for i in range(a,c+1):
                if not cliffs[j,i]:continue
                im.paste(surface("sand" if j>=50 else "lawn",speckle(i,j,p.salt)%8),(16*i,16*j))
                cliffs[j,i]=False
    for x,y in [(6,17),(25,17),(11,33),(20,33)]:
        cliffs[y-1:y+1,x-1:x+1]=False
        for j in (y-1,y):
            for i in (x-1,x):
                im.paste(surface("lawn",speckle(i,j,p.salt)%8),(16*i,16*j))
    y,x=np.nonzero(np.repeat(np.repeat(cliffs,16,0),16,1))
    palette,rise=strata(cliffs,x,y,0,0,EARTH)
    pixels=np.array(im)
    pixels[y,x,:3]=palette
    pixels[y,x,3]=255
    im.paste(Image.fromarray(pixels))
    high=np.zeros((im.height,im.width),bool)
    high[y,x]=rise>=19
    high[:16*16+1,10*16:21*16]=False
    clusters(im,high,EARTH,p.salt)
    from .tiles import sprite
    # Two quiet rows around the hall, leaving its flags readable.
    for j,cols in [(3,[3,5,7,9,20,22,24,26]),
                   (4,[2,4,6,8,21,23,25,27]),(27,[7,23]),(29,[7,23])]:
        for i in cols:
            if not cliffs[j-1:j+1,i:i+2].all():continue
            tree=sprite("tree")
            im.alpha_composite(tree,((i+1)*16-tree.width//2,(j+1)*16-tree.height))
    d=ImageDraw.Draw(im)
    foundation(im,p)
    # Three-sided step, one actual tipping point at the centre.
    for i in range(5):
        a,b=224-i*2,271+i*2
        y=256+i*4
        d.rectangle((a,y,b,y+3),fill=BLUE[2],outline=BLUE[0])
        d.line((a+2,y+1,b-2,y+1),fill=BLUE[4])
        for m in (a+4,b-6):d.line((m,y+1,m+1,y+2),fill=METAL[3])
    for x in (13,17):moulding(d,x*16+2,270,12,BLUE)
    # A narrow stone boarding point, not a strip of lawn over water.
    d.rectangle((240,448,255,479),fill=BLUE[2],outline=BLUE[0])
    for i in range(5):
        v=448+i*6
        d.rectangle((241,v+1,254,v+4),fill=BLUE[3])
        d.line((241,v+1,254,v+1),fill=BLUE[4])
        d.line((241,v+5,254,v+5),fill=BLUE[1])
    for x in (240,254):d.line((x,450,x,477),fill=BLUE[1],width=2)
    victory_gate(im,312,53*16-42)
    victory_gate(im,22*16,38*16+8,True)


# Short galleries flanking the hall. Read the record in the order of
# the journey, northbound on the west, southbound on the east.
CARVINGS=[(6,13),(6,11),(6,8),(6,6),(24,6),(24,8),(24,11),(24,13)]


def gallery(p):
    p.lane(1,(5,16),(5,5),(9,5),(9,15),(5,15),k="promenade")
    p.lane(1,(25,16),(25,5),(21,5),(21,15),(25,15),k="promenade")
    p.lane(1,(5,15),(4,15),(4,18),(7,18))
    p.lane(1,(25,15),(26,15),(26,18),(24,18))
    p.lane(1,(9,15),(9,17),(15,17),(21,17),(21,15))
    p.bed("iris",(8,9,8,14),(22,9,22,14),(10,16,12,16),(18,16,20,16))
    p.linking([(6,18),(4,16),(5,13),(5,5),(9,5),(9,15),(15,17)])
    p.linking([(24,18),(26,16),(25,13),(25,5),(21,5),(21,15),(15,17)])
    for i,(x,y) in enumerate(CARVINGS,1):
        assert p.fixed[y,x] and p.dry[y,x+(-1 if x<15 else 1)]
        p.objects.append({"at":[x,y],"kind":"league_relief","mark":i,"street_notice":True})


def signet(i):
    gem=Image.new("RGBA",(16,16))
    d=ImageDraw.Draw(gem)
    c=("#ba8459","#6eaf53","#9b70b8","#d98565","#449fd8","#8aa2af","#97dcef","#edd15e")[i-1]
    d.ellipse((1,1,14,14),fill=METAL[1],outline=METAL[0])
    d.ellipse((2,2,13,13),fill=METAL[4],outline=METAL[5])
    d.ellipse((3,3,12,12),fill=c,outline="#61495b")
    pale="#fffbd9"
    if i==1:d.line((4,9,7,5,10,8,8,10,6,9,7,7),fill=pale)
    if i==2:
        d.polygon([(5,9),(6,6),(11,5),(9,9),(5,10)],fill=pale)
        d.line((5,10,9,7),fill="#458968")
    if i==3:
        d.ellipse((5,5,10,10),fill=pale)
        d.ellipse((7,4,11,8),fill=c)
    if i==4:d.ellipse((5,5,10,10),outline=pale,width=2)
    if i==5:
        d.line((4,8,6,6,9,8,11,6),fill=pale)
        d.line((5,10,7,9,9,10),fill=pale)
    if i==6:
        d.line((5,6,10,6,10,9,5,9,5,6),fill=pale)
        d.line((7,6,7,9),fill=pale)
    if i==7:
        for x in (-1,0,1):d.line((7-2*x,5,7+2*x,10),fill="white")
        d.line((4,7,11,7),fill=pale)
    if i==8:d.polygon([(8,4),(5,8),(7,8),(6,11),(10,7),(8,7),(10,4)],fill="#9f5637")
    d.point((4,4),fill="white")
    return gem


def foundation(im,p):
    d=ImageDraw.Draw(im)
    for i in range(10,21):
        for j in (14,15):
            im.paste(surface("promenade",(i+j)%8),(i*16,j*16))
    for x in (160,272):
        moulding(d,x,250,64,BLUE)
        d.rectangle((x,240,x+63,250),fill=BLUE[1])
        for l in range(x,x+64,16):
            d.rectangle((l+1,241,l+15,249),fill=BLUE[2])
            d.line((l+2,242,l+15,242),fill=BLUE[3])
    for i,j in [(8,8),(22,8),(7,7),(23,7),(7,9),(23,9),(7,11),(23,11),(7,13),(23,13)]:
        from .tiles import sprite
        tree=sprite("tree")
        x=i*16+(0 if i<15 else 16)
        im.alpha_composite(tree,(x-tree.width//2,j*16+15-tree.height))
    for i,(x,y) in enumerate(CARVINGS,1):
        a,b=x*16,y*16
        moulding(d,a-1,b-5,18,BLUE)
        d.rectangle((a,b-1,a+15,b+14),fill=BLUE[2],outline=BLUE[0])
        d.line((a+1,b+1,a+1,b+13),fill=BLUE[4])
        d.ellipse((a+1,b+1,a+14,b+14),fill=BLUE[1],outline=BLUE[3])
        moulding(d,a-1,b+12,18,BLUE)
        for r in range((i-1)%4+1):d.line((a+4+2*r,b+14,a+4+2*r,b+15),fill=METAL[3])


def solstice(d,x,y,r,tone,broken=False):
    p=STONE
    for i,c in [(0,p[1]),(1,p[6]),(3,p[3]),(5,p[1]),(6,p[6]),(7,p[5])]:
        a=r-i
        d.ellipse((x-a,y-a,x+a,y+a),fill=c)
    for k in range(12):
        co,si=cos(k*pi/6),sin(k*pi/6)
        def point(a,b=0):return x+round(co*a-si*b),y+round(si*a+co*b)
        if broken and k in (2,7):
            d.line([point(r-12,2),point(r-5,-2),point(r-3,-1),point(r+2,-5)],fill=p[2])
            continue
        edge=r-(9 if k%2==0 else 13)
        if edge>6:
            d.polygon([point(edge),point(4,4),point(5),point(4,-4)],fill=tone if k%2==0 else p[4],outline=p[2])
            d.line([point(edge-2),point(5,-2)],fill=p[7])
        d.line([point(r-4),point(r-3)],fill=tone,width=2)
    d.ellipse((x-6,y-6,x+6,y+6),fill=p[6],outline=p[2])
    d.ellipse((x-3,y-3,x+3,y+3),fill=tone,outline=p[2])


def ruins(p,im):
    from .outcrops import strata,clusters
    from .hillsides import staircase
    # The summit stays visible below the suspended floor. Drawing that
    # floor last gives the central flight an uninterrupted silhouette.
    elevated="origin" in p.id
    cliffs=np.ones((p.h,p.w),bool)
    for a,b,c,e in [(23,14,39,48),(26,10,36,11),(30,12,32,13),(30,49,32,50),(26,51,36,53)]:
        cliffs[b:e+1,a:c+1]=False
    # A separate facade around the outer lip.
    theme=("4c3f4c","694f52","815e51","946757","b4805f","ce9864","ecc38d",
           "af865f","c2996f","d5a978")
    y,x=np.nonzero(np.repeat(np.repeat(cliffs,16,0),16,1))
    palette,rise=strata(cliffs,x,y,0,0,theme)
    pixels=np.array(im)
    pixels[y,x,:3]=palette
    pixels[y,x,3]=255
    im.paste(Image.fromarray(pixels))
    high=np.zeros((im.height,im.width),bool)
    high[y,x]=rise>=19
    clusters(im,high,theme,p.salt)
    # Split ashlar. The tesserae follow the walk, the rubble follows
    # the collision. The central arch and the azure seal remain clear.
    r=STONE
    d=ImageDraw.Draw(im)
    for j in range(10,54):
        for i in range(23,40):
            if cliffs[j,i]:continue
            a,b=i*16,j*16
            k=speckle(i,j,19)
            ink=("#ba9b74","#ceaa7b","#dcb67e","#efcf93") if 30<=i<=32 else ("#b4a677","#ccba88","#d9cc97","#ecddab")
            d.rectangle((a,b,a+15,b+15),fill=ink[0])
            d.rectangle((a+1,b+1,a+15,b+15),fill=ink[1])
            d.rectangle((a+1,b+1,a+14,b+14),fill=ink[2])
            d.line((a+1,b+10,a+1,b+1,a+13,b+1),fill=ink[3])
            if k%7<2:
                d.line((a+4,b+15,a+9,b+10,a+8,b+7,a+11,b+5),fill=ink[0])
                d.line((a+6,b+14,a+9,b+11),fill=ink[3])
            for q in range(k%5):
                l=a+2+speckle(k,q,2)%11
                t=b+2+speckle(k,q,4)%11
                d.point((l,t),fill=ink[3 if q%2 else 1])
    for a,b,c,e in [(368,224,639,783),(416,160,591,191),(416,816,591,863)]:
        for i,n in enumerate((1,2,6,4,3,2)):
            d.rounded_rectangle((a+i,b+i,c-i,e-i),radius=10-i,outline=r[n])
        for u in range(a+8,c-4,12):
            for v in (b+3,e-3):d.rectangle((u,v-1,u+2,v+1),fill=r[1])
    for a in (480,525):
        for j in range(227,780):
            d.line((a,j,a+2,j),fill=r[6] if j%9<7 else r[2])
            d.point((a+1,j),fill=r[3])
    for j in (19,24,31,44):
        for a,b in ((369,479),(528,638)):
            y=j*16+8
            d.rectangle((a,y-3,b,y+3),fill=r[3],outline=r[1])
            for i in range(a+7,b,14):
                d.polygon([(i-3,y),(i,y-2),(i+3,y),(i,y+2)],fill=r[7])
    for j,v in [(19,38),(31,33),(44,29),(52,18)]:
        solstice(d,504,j*16+8,v,"#7ea2b1" if j in (19,52) else "#b98158",j==44)
    # Stones on fixed squares make the two fluted rows legible from the
    # side. Do not place loose stones on either of the story approaches.
    debris=p.fixed
    if elevated:
        from .plan import read
        debris=np.array(read("platinum_native/maps/sinnoh_spear")["physics"]["collision"],bool)
    for j in range(14,50):
        for i in range(23,40):
            if not debris[j,i] or cliffs[j,i]:continue
            for q in range(1+speckle(i,j,18)%3):
                k=speckle(i,j,q+17)
                x=i*16+4+k%8
                y=j*16+4+k//17%9
                h=k%5+2
                d.polygon([(x-h-1,y),(x-h+1,y-4),(x+2,y-h),(x+h,y-1),(x+3,y+3),(x-3,y+2)],
                          fill=r[3],outline=r[1])
                d.line((x-h+1,y-3,x+2,y-h+1,x+h-1,y-1),fill=r[6])
    for i in (24,26,37,39):
        for j in (16,23,29):
            if i in (24,39) and j==29:continue
            if i in (26,37) and j==23:continue
            q=6 if (i+j)%2 else 7
            im.alpha_composite(column(q),(i*16-17,j*16-HEIGHTS[q]+15))
    if elevated:
        # The star dais hangs over the court, high enough to cast both
        # a shadow and a blue haze. Keep the approach above the haze.
        mist=Image.new("RGBA",im.size)
        dm=ImageDraw.Draw(mist)
        for v in range(815):
            dm.line((0,v,im.width-1,v),fill=(143,172,207,min(145,(815-v)//2)))
        dm.rounded_rectangle((446,390,568,572),radius=7,fill=(58,53,74,81))
        im.alpha_composite(mist)
        staircase(d,480,560,527,815,0)
    else:
        staircase(d,480,192,527,223,0)
        staircase(d,480,784,527,815,0)
