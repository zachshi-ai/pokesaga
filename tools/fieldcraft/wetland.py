"""Great Marsh. Six habitats, a continuous timber walk and six platforms.

Use the limits exposed by the actual Safari encounters. A brown pool is a
walkable mudflat. A clear blue one is water. The old stamps used a single
grey block for both bare silt and the ground below clumps of reeds.
"""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from .bungalows import FOLDER,uri
from .tiles import surface,sprite,speckle
from .boulevard import color_codes

AREAS=("great_marsh_1","great_marsh_2","great_marsh_3","great_marsh_4","marsh","great_marsh_6")
LEVELS=(6,6,16,16,10,10)
NAMES=("芦花湾","莲叶池","鹭汀","水杉径","萤草滩","南门")
TINTS=(("#355a59","#479078","#77baa3"),("#7f413c","#ca6340","#ef9551"),
       ("#334d6a","#4d7d98","#76b5be"))
DARK="#303447"
GOLD="#ffc656"
SAND="#ffebaa"
BEAM="#9e6d55"
CEDAR="#7d5044"
WHITE="#fffce4"


def position(n):
    return (30 if n%2 else 5),LEVELS[n-1]


def platform(p,n):
    x,y=position(n)
    assert p.fixed[y,x] and p.dry[y+1,x]
    ticket=next(i for i in p.objects if "QuickTram" in i.get("source_script",""))
    assert ticket["at"]==[x,y]
    p.retire_sheet("41f122d2","bda0caea")
    row=[uri("wetland_stop%d"%n),x,y,[14,35]]
    p.props.append(row)
    p.additions.append(row)
    p.art["wetland_stop"]={"platform":n,"counter":[x,y],"name":NAMES[n-1]}
    # Timber approaches join the path at the level crossing. The upper
    # passages are wider than the ticket posts, so the player can pass.
    left=29 if n%2 else 5
    p.square("plank",(left,y-1,left+1,y+7))
    if n==1:
        p.lane(1,(30,12),(30,16),(25,16),k="plank")
        p.linking([(26,16),(30,16),(30,7)])
    if n==2:
        p.lane(2,(0,12),(6,12),(6,10))
        p.linking([(6,7),(6,12),(0,12)])
    if n==3:
        p.lane(2,(28,23),(30,23),(30,18))
        p.linking([(30,17),(30,23),(31,23)])
    if n==4:
        p.lane(2,(5,23),(5,18))
        p.linking([(5,17),(5,23),(0,23)])
    if n==5:
        p.square("plank",(29,16,31,21))
        p.lane(1,(29,14),(29,20),(31,20))
        p.linking([(30,11),(29,20),(31,20)])
    if n==6:
        # The former canopy sat across the brass end stop, with the
        # brakes and first row of stairs hidden underneath.
        for rows in (p.props,p.art["p"]):
            rows[:]=[r for r in rows if r[1:3] not in ([1,17],[3,17])]
        p.square("plank",(0,18,5,21),(4,16,6,18))
        p.lane(2,(6,14),(6,18),(9,18))
        p.lane(1,(1,20),(1,18),(6,18))
        p.linking([(5,11),(6,18),(8,18),(4,20)])
    # Extra leaves are kept off the two far ends of a single board.
    if n in (2,4):
        p.keep[:,:4]=False
        p.square("plank",(0,y+6,3,y+7))
    p.depth.append(lambda im:land(p,im,n))


def digit(d,x,y,num,ink):
    bits=("111101101101111","010110010010111","111001111100111","111001111001111",
          "101101111001001","111100111001111","111100111101111")
    for i,v in enumerate(bits[num]):
        if v=="1":d.rectangle((x+i%3*2,y+i//3*2,x+i%3*2+1,y+i//3*2+1),fill=ink)


def stop(n):
    # A canopy only on the platform side. The front is directly above
    # the A-button tile. No solid body spills into the passing lane.
    im=Image.new("RGBA",(28,36))
    d=ImageDraw.Draw(im)
    k,m,l=TINTS[(n-1)//2]
    d.ellipse((5,29,25,35),fill=(42,51,54,85))
    d.rectangle((7,11,20,32),fill=CEDAR,outline=DARK)
    d.rectangle((8,13,18,30),fill=BEAM)
    d.rectangle((9,14,17,26),fill=k,outline=DARK)
    d.line((10,15,16,15),fill=l)
    d.rectangle((7,23,20,25),fill=GOLD,outline=CEDAR)
    for a in (9,16):d.line((a,26,a,31),fill=SAND)
    d.line((12,29,15,29),fill=DARK,width=2)
    d.rounded_rectangle((6,1,21,19),radius=3,fill=m,outline=DARK)
    d.line((7,3,20,3),fill=l)
    d.rectangle((7,6,20,18),fill=k)
    digit(d,11,7,n,WHITE)
    for i in range(3):
        x=3+i*3
        y=2-i
        d.rectangle((x,y,27-x,y+1),fill=SAND if i>1 else GOLD)
    d.line((3,4,24,4),fill=DARK)
    d.rectangle((4,20,23,22),fill=GOLD,outline=DARK)
    return im


def car(frame):
    # Twin bogies, a short front cabin, window lights and an arched roof.
    im=Image.new("RGBA",(44,66))
    d=ImageDraw.Draw(im)
    ink="#2d3943"
    d.ellipse((1,43,42,65),fill=(21,37,45,116))
    for x in (4,33):
        for y in (12,47):
            d.rounded_rectangle((x,y,x+6,y+14),radius=2,fill=ink)
            d.line((x+2,y+2+frame%2,x+2,y+9),fill="#73818b")
    d.rounded_rectangle((5,3,38,61),radius=6,fill="#306958",outline=ink,width=2)
    d.rounded_rectangle((6,8,37,57),radius=4,fill="#619c74")
    d.rectangle((8,17,35,43),fill="#387c6d")
    for x in (4,35):
        d.rectangle((x,14,x+4,43),fill="#22605c",outline=ink)
        for y in range(17,41,7):d.line((x+1,y,x+1,y+4),fill="#79aeb1",width=2)
        d.rectangle((x,32,x+4,43),fill="#b76842",outline=ink)
        d.line((x+2,33,x+2,42),fill=GOLD,width=2)
    d.rectangle((7,46,36,54),fill="#f7de91")
    d.line((8,53,35,53),fill="#bd7649")
    for x in (9,23):
        d.rounded_rectangle((x,36,x+11,48),radius=2,fill="#2e475a",outline=ink)
        d.rectangle((x+1,38,x+10,46),fill="#71a9be")
        d.line((x+1,43,x+6,38),fill="#c1ebdd",width=2)
        d.line((x+3,46,x+10,39),fill="#a1d5db")
        d.line((x+1,38,x+10,38),fill="#548090",width=2)
    d.rounded_rectangle((4,0,39,37),radius=6,fill="#742f34",outline=ink)
    d.rounded_rectangle((5,1,37,34),radius=5,fill="#bd5543")
    d.rounded_rectangle((7,1,33,32),radius=4,fill="#df6b4a")
    d.line((8,3,31,3),fill="#ffa570")
    d.line((6,33,36,33),fill="#ffc97d")
    for x in (10,31):
        d.line((x,6,x,29),fill="#98413d")
        d.line((x+1,6,x+1,28),fill="#e68b50")
    d.rounded_rectangle((13,7,29,25),radius=3,fill="#af503f",outline="#87443d")
    for y in range(9,25,3):
        d.line((15,y,27,y),fill="#f59362")
        d.line((15,y+1,27,y+1),fill="#7e393a")
    d.rounded_rectangle((14,30,29,37),radius=2,fill="#ffd569",outline=ink)
    d.line((17,33,25,33),fill=ink,width=2)
    for x in (10,29):
        d.ellipse((x-2,50,x+3,55),fill=GOLD,outline=ink)
        d.rectangle((x,51,x+1,53),fill=WHITE if frame<3 else SAND)
    d.rectangle((10,58,33,61),fill=ink)
    for x in range(11,31,5):d.line((x,60,x+2,58),fill=GOLD,width=2)
    d.rectangle((18,61,25,63),fill="#765557",outline=ink)
    return im


def create():
    FOLDER.mkdir(exist_ok=True,parents=True)
    for n in range(1,7):stop(n).save(FOLDER/("wetland_stop%d.png"%n),optimize=True)
    for f in range(4):car(f).save(FOLDER/("wetland_tram%d.png"%f),optimize=True)


def enlarge(mask):
    return mask.repeat(16,0).repeat(16,1)


def fringe(cells):
    # Distance at half resolution. Pad with the same margin as the
    # adjoining cells; do not squeeze a dark seam into a shared pool.
    plane=np.pad(cells.repeat(8,0).repeat(8,1),10,mode="edge")
    field=ndimage.distance_transform_edt(plane)-ndimage.distance_transform_edt(~plane)
    return field[10:-10,10:-10].repeat(2,0).repeat(2,1)*2


def stalk(d,x,y,k,thin=False):
    stalks=((-5,8),(-2,10),(2,9),(5,7))
    d.ellipse((x-7,y-3,x+6,y+1),fill="#3b6452")
    for i,(a,h) in enumerate(stalks):
        h+=k%4-(4 if thin else 0)
        u=x+a//2
        d.polygon([(u-1,y),(u+a,y-h),(u+2,y-5),(u+1,y)],fill="#739c46",outline="#2e5840")
        d.line((u+a,y-h+1,u,y-2),fill=("#b6d569","#86b757","#a3c962","#89ba5c")[(i+k)%4])
    if k%5 in (1,2):
        u=x+3 if k%2 else x-4
        d.line((u,y-2,u,y-11),fill="#466543")
        d.rectangle((u-1,y-14,u+1,y-10),fill="#ab6339",outline="#754539")
        d.point((u,y-13),fill=GOLD)


def pad(d,x,y,k):
    d.ellipse((x-5,y-3,x+6,y+4),fill="#3a7a80")
    d.ellipse((x-5,y-4,x+6,y+2),fill="#79ac62",outline="#39675d")
    d.arc((x-4,y-3,x+4,y+1),171,332,fill="#ced77d")
    d.line((x,y,x+6,y+1),fill="#32746f")
    if k%3==0:
        for a,b in [(-2,-2),(1,-2),(-1,0),(1,0),(0,-3)]:
            d.line((x+a,y+b-1,x,y-1),fill="#fdc4ce" if k%2 else "#fff7d1",width=2)
        d.point((x,y-1),fill="#eb9845")


def bogs(p,im,n):
    from .boulevard import texture
    scene,u,v=p.art["scene"]
    raw=Image.new("RGBA",im.size)
    raw.alpha_composite(sprite(scene),(u,v))
    c=color_codes(raw)
    source=c.reshape(32,16,32,16).swapaxes(1,2)
    # Mud under the reeds, clumps of grass and the shallow centre of
    # the pond are different materials, with different action rules.
    silt=((source==0x525252)|(source==0x397e54)|(source==0x52627e)).sum((2,3))>49
    stumps=silt&p.fixed&~p.wet
    silt=((silt|p.encounters)&p.dry&~p.paths)|stumps
    mask=enlarge(p.dry&~p.paths|p.wet|stumps)
    z,x=np.indices(mask.shape)
    x=x+512*((n-1)%2)
    y=z+512*((n-1)//2)
    wave=np.sin(x/11+y/8)*1.8+np.cos(x/9-y/15)+np.cos(y/4+x/3)*.45
    depth=fringe(silt)+wave
    mud=depth>0
    ink=np.array(im)
    span=(mud&mask)&~enlarge(p.wet|p.step&~p.encounters)
    delta=(x//2*9+y//3*7+x//5*y//7)%31
    pool=np.sin(y/19+x/25)+np.cos(x/15-y/26)+np.cos(x/5-y/4)*.2
    # Cover the square black corners left by the projection, too.
    lawn=texture("lawn",im.width,im.height,p.salt)
    base=enlarge(silt|p.encounters)
    ink[base,:3]=lawn[base]
    ink[base,3]=255
    ink[span]=[102,152,96,255]
    ink[span&(depth>3)]=[74,129,81,255]
    ink[span&(depth>6)]=[73,110,81,255]
    ink[span&(depth>7)]=[111,111,70,255]
    ink[span&(depth>11+pool*3)]=[112,93,66,255]
    ink[span&(depth>16+pool*4)]=[94,80,63,255]
    ink[span&(depth>9)&(pool>.89)]=[70,104,86,255]
    ink[span&(delta==6)&(depth>5)]=[137,135,89,255]
    ink[span&(delta==7)&(depth>5)]=[80,102,76,255]
    reach=fringe(p.wet)+wave
    wet=enlarge(p.wet)
    old_water=(c==0x8bc0ea)&~wet
    # The scene uses blue as a backing under the shelter trees.
    # Retire the backing, not the trees or the ticket hall itself.
    scrub=old_water&~enlarge(p.wet)
    if n==5:scrub[21*16:24*16,22*16:24*16]=True
    ink[scrub,:3]=lawn[scrub]
    ink[scrub,3]=255
    ink[wet]=[76,111,81,255]
    ink[wet&(reach>1)]=[105,163,135,255]
    ink[wet&(reach>3)]=[129,205,174,255]
    ink[wet&(reach>5)]=[93,184,172,255]
    ink[wet&(reach>10)]=[67,155,164,255]
    ink[wet&(reach>18+pool*3)]=[59,139,159,255]
    glitter=((y+wave.astype(int))%13==0)&((x+y*3)%39<10)
    ink[glitter&wet]=[178,232,207,255]
    ink[glitter&span&(depth>12)&(pool>1.)]=[148,168,118,255]
    # Traces between tussocks, but leave bare patches accessible for
    # spotting items and for the daily surveyor.
    im.paste(Image.fromarray(ink))
    d=ImageDraw.Draw(im)
    for j,i in zip(*np.nonzero(silt|p.wet)):
        a,b=int(i),int(j)
        k=speckle(a,b,n*12)
        u=a*16+8
        v=b*16+10
        if stumps[b,a]:
            # A fallen trunk designates solid ground inside a walkable
            # pool. The size of the root ball follows the blocked tile.
            d.ellipse((u-8,v-6,u+7,v+4),fill="#434b3a")
            d.rectangle((u-6,v-10,u+5,v+1),fill="#7b5940",outline="#4e3e38")
            d.line((u-3,v-6,u-3,v),fill="#b18154",width=2)
            d.ellipse((u-7,v-12,u+6,v-5),fill="#d0a366",outline="#514234")
            d.ellipse((u-4,v-10,u+3,v-7),outline="#955c39")
            d.line((u+5,v-6,u+2,v-8),fill="#54463b")
            stalk(d,u+2,v+5,k,True)
        elif p.encounters[b,a]:
            stalk(d,u-2,v-4,k,True)
            stalk(d,u+2,v+4,k//13)
        elif p.wet[b,a]:
            shore=p.wet[max(0,b-1):b+2,max(0,a-1):a+2].sum()
            if k%4==1 or (shore<=6 and k%3==0):pad(d,u,v-1,k)
            if k%5==1:d.line((u-6,v+4,u+6,v+4),fill="#d1f3e2")
        elif k%3==0:
            for t in range(3):
                r=u-6+speckle(a,b,t)%12;s=v-8+speckle(b,a,t)%9
                d.arc((r-3,s-1,r+3,s+2),10,178,fill="#c1b681")
                d.arc((r-3,s-2,r+3,s+1),200,337,fill="#504834")
        elif k%3==1:
            for a,b in ((-5,2),(-1,0),(3,-3)):
                d.line((u+a,v+b,u+a+2,v+b-4),fill="#96ac58",width=2)


def decking(d,p,n):
    planks=p.paths&~p.encounters
    for v,u in zip(*np.nonzero(planks)):
        i,j=int(u),int(v)
        a,b=i*16,j*16
        k=speckle(i,j,n)
        def board(x,y):
            if not (0<=x<32 and 0<=y<32):
                if x<0 or x>=32:return (i,j) in p.ports
                return (i,j) in p.ports
            return planks[y,x]
        ends=(board(i,j-1),board(i+1,j),board(i,j+1),board(i-1,j))
        row=ends[0]+int(ends[2])>=int(ends[1])+int(ends[3])
        if n in (1,2) and j<=1 and (i>26 if n==1 else i<11):row=False
        if n==5 and i>=29 and 18<=j<=21:row=False
        if i<=5 and n%2==0:row=False
        if i==31 and n%2==1:row=False
        d.rectangle((a,b,a+15,b+15),fill="#704841")
        for t in (0,8):
            l,r,w,h=(a,b+t,15,6) if row else (a+t,b,6,15)
            d.rectangle((l,r,l+w,r+h),fill=("#c08957","#c6915d","#bc8659","#ca9661")[(k//4+t//8)%4])
            d.line((l,r+h,l,r,l+w,r),fill="#e4b779")
            d.line((l+1,r+h,l+w,r+h,l+w,r+1),fill="#a06b50")
            f=(k+t)%6+2
            if row:d.line((l+f,r+3,l+f+4,r+3),fill="#ad7751")
            else:d.line((l+3,r+f,l+3,r+f+4),fill="#ad7751")
        for open_,u,v,du,dv,ix,iy in zip(ends,(0,15,0,0),(0,0,15,0),(15,0,15,0),(0,15,0,15),
                                       (0,-1,0,1),(1,0,-1,0)):
            if open_:continue
            x,y=a+u,b+v
            for shift,c in enumerate(("#65423e","#8e6046","#e3af63")):
                d.line((x,y,x+du,y+dv),fill=c)
                if shift==1:
                    for f in (.2,.8):d.point((x+int(du*f),y+int(dv*f)),fill="#503f3d")
                x+=ix;y+=iy


def railway(im,p,n):
    d=ImageDraw.Draw(im)
    i,j=position(n)
    c=544 if n%2 else 32
    t=0 if n>=3 else 34
    b=511 if n<=4 else 17*16+15
    d.rectangle((c-48,t,c+47,b),fill="#598665",outline="#364c4a")
    d.rectangle((c-32,t,c+31,b),fill="#62645e")
    for v in range(t+1,b,3):
        for u in range(c-46,c+44,6):
            k=speckle(u,v,9)
            if abs(u-c)>32:
                d.line((u,v,u+2,v-1),fill="#82a35f" if k%3 else "#344d37")
                continue
            d.line((u,v,u+k%4,v),fill=("#928e74","#414a51","#737977","#a39c87")[k%4])
    # Ties precede the running lines. Timber crossings lie flush and
    # retain the two steel grooves, so they cannot be mistaken for a wall.
    for v in range(t+4,b,9):
        d.rectangle((c-24,v-2,c+23,v+3),fill="#7a5651",outline="#443a3f")
        d.line((c-23,v-1,c+22,v-1),fill="#a78666")
        d.line((c-19,v+1,c+20,v+1),fill="#66474a")
    for u in (c-13,c+11):
        d.rectangle((u-1,t,u+3,b),fill="#2c3745")
        d.rectangle((u,t,u+2,b),fill="#98a6a6")
        d.line((u,t,u,b),fill="#f2e4ba")
        for v in range(t+3,b,9):
            d.point((u-1,v),fill="#c09f82")
            d.point((u+3,v),fill="#c09f82")
    if n<=2 or n>=5:
        v=t if n<=2 else b-8
        d.rectangle((c-24,v,c+23,v+8),fill=DARK)
        for u in range(c-21,c+20,8):
            d.line((u,v+2,u+4,v+5),fill=GOLD,width=3)
    if n<=4:
        v=(j+6)*16
        for l,r in [(c-48,c-16),(c-9,c+9),(c+16,c+47)]:
            for y in range(v,v+32,8):
                d.rectangle((l,y,r,y+7),fill="#c58654")
                d.line((l,y,r,y),fill="#edbb78")
                d.line((l,y+7,r,y+7),fill="#805449")
            for y in (v,v+30):d.line((l,y,r,y),fill="#553e3f",width=2)
    if n>=5:
        for x in (c-47,c+32):
            for v in range(16*16,18*16,4):
                d.rectangle((x,v,x+14,v+3),fill="#84543e")
                d.line((x,v,x+14,v),fill="#dc9d60")
    # Rail-side fences. Do not overlap the public crossing.
    for x in (c-39,c+39):
        for y0,y1 in ((t+7,(j-2)*16),((j+8)*16+4,b)):
            if y1<=y0:continue
            for u,hue in [(-1,DARK),(1,"#e1c783")]:d.line((x+u,y0,x+u,y1),fill=hue,width=2)
            for y in range(y0+3,y1,23):
                d.rectangle((x-3,y-5,x+3,y+3),fill=BEAM,outline=DARK)
                d.rectangle((x-2,y-4,x+2,y-2),fill=GOLD)
    # The other side is a solid bank between the platform and the reeds.
    # Keep the barrier inside its own column, up to the first passable row.
    u=28 if n%2 else 7
    assert p.fixed[j-2:j+6,u].all() and p.dry[j+6,u]
    center=u*16+8
    x=center+(4 if n%2 else -4)
    first,last=(j-2)*16+3,(j+6)*16-4
    d.line((x,first,x,last),fill="#435947",width=6)
    d.line((x,first,x,last),fill="#b48b58",width=4)
    d.line((x-1,first,x-1,last),fill="#fae2a5")
    for v in range(first,last+1,24):
        d.rectangle((x-3,v-4,x+3,v+4),fill=BEAM,outline=DARK)
        d.rectangle((x-2,v-3,x+2,v-1),fill="#ebc17d")
        d.point((x,v+1),fill=DARK)
        stalk(d,center+(-2 if n%2 else 2),v+1,(v//8+n),thin=True)
    left=(29 if n%2 else 5)*16
    top=(j-1)*16
    end=(j+6)*16
    d.rectangle((left,top,left+31,end-1),fill="#96aca5",outline=DARK)
    for y in range(top+1,end-2,10):
        for x in [left+1,left+16]:
            d.rectangle((x,y,x+14,y+8),fill="#b9c6b9")
            d.line((x,y+8,x,y,x+14,y),fill="#e0e1ca")
    for x in (left+1,left+27):
        d.rectangle((x,top+1,x+3,end-1),fill="#586071",outline=DARK)
        d.line((x+1,top+1,x+1,end-1),fill="#c7ccc2")
        if (x==left+1)==(n%2==1):continue
        for y in range(top+4,end-8,8):d.line((x+2,y,x+2,y+3),fill=GOLD,width=2)
        # Narrow strip between the board and the carriage.
        fence_x=left+32 if n%2 else left-16
        d.rectangle((fence_x,top+1,fence_x+15,end-1),fill="#465461")
        for y in range(top+3,end,9):
            d.rectangle((fence_x+1,y,fence_x+14,y+5),fill="#68777a")
            d.line((fence_x+1,y,fence_x+14,y),fill="#869890")
        gate_y=(j+1)*16
        d.rectangle((fence_x,gate_y,fence_x+15,gate_y+15),fill=BEAM)
        for y in range(gate_y,gate_y+16,4):
            d.line((fence_x,y,fence_x+15,y),fill="#d6a86f")
            d.line((fence_x,y+3,fence_x+15,y+3),fill=CEDAR)
        for y in range(top,end-5,13):
            if gate_y-7<y<gate_y+19:continue
            d.line((fence_x+3,y,fence_x+11,y+7),fill="#ffcb5d",width=2)
        d.ellipse((fence_x+3,top+1,fence_x+12,top+10),fill="#61db88",outline=DARK,width=2)
        d.line((fence_x+6,top+4,fence_x+8,top+4),fill=WHITE)
    for y in range(end-15,end,5):
        d.rectangle((left+4,y,left+27,y+4),fill="#828b93",outline="#4c505e")
        d.line((left+5,y+1,left+26,y+1),fill="#efecd4")
    # Arrow points at the kiosk rather than the track.
    x,y=i*16+8,(j+1)*16+7
    for q,ink in [(1,DARK),(0,WHITE)]:
        d.line((x-4,y+q+1,x,y+q-2,x+4,y+q+1),fill=ink,width=2)


def land(p,im,n):
    bogs(p,im,n)
    d=ImageDraw.Draw(im)
    decking(d,p,n)
    railway(im,p,n)
    if n==4:
        from .parks import timber_steps
        timber_steps(im)
    if n==5:
        # The notice faces the crossing, set in a raised timber box.
        d.rectangle((496,256,511,287),fill="#70483f",outline=DARK)
        for y in range(258,287,6):d.line((497,y,510,y),fill="#c98b57",width=3)
    if n==6:
        # The hall opens to the north. Keep its double exit marked.
        for x in (72,88):
            d.line((x-4,358,x,362,x+4,358),fill=WHITE,width=2)


def preview(p,layer,render):
    # Use small landscape windows from the current field, not an icon
    # sheet. These locations are distinct even before the station labels.
    n=p.art["wetland_stop"]["platform"]
    u,v=((10,8),(22,22),(6,4),(15,10),(18,18),(5,23))[n-1]
    a,b=max(0,u-5)*16,max(0,v-4)*16
    thumb=render(p,layer).crop((a,b,a+160,b+112)).resize((80,56),Image.Resampling.NEAREST)
    thumb.save(FOLDER/("wetland_view%d.png"%n),optimize=True)
