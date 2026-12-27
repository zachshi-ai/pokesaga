"""Each forest shelter shares one encounter room but has a real, visible
opening and a climate that follows its parent route."""
import json
from functools import lru_cache
from PIL import Image,ImageDraw
import numpy as np
from .native import street
from .tiles import sprite,surface,speckle,ROOT

# Index in the existing encounters table -> trunk or fissure. The station
# on the north branch of Pinwheel Forest faces east.
MOUTHS=[
    (59,12,"grove"), (53,8,"pine"), (22,9,"grove"), (37,39,"grove"),
    (57,7,"grove"), (10,33,"grove"), (37,41,"bay"), (59,13,"bay"),
    (24,7,"grove"), (30,57,"pine"), (43,3,"rock"), (101,71,"rock"),
    (47,29,"shrine"), (35,8,"shrine"), (61,54,"bay"), (52,41,"rock"),
    (56,37,"pine"), (31,31,"pine"), (15,25,"pine"), (12,36,"bay"),
]


@lru_cache(None)
def registration():
    entries=json.loads((ROOT/"content/unova_side_items.json").read_text())["grottos"]
    assert len(entries)==len(MOUTHS)
    return [row[0] for row in entries]


def fit(p,image):
    if p.region!="b2":return
    markers={}
    for index,zone in enumerate(registration()):
        if zone!=p.data.get("unova_zone"):continue
        x,y,terrain=MOUTHS[index]
        a,b=(x-1,y) if index==14 else (x,y+1)
        if not p.fixed[y,x] or p.wet[y,x] or not p.dry[b,a] or (a,b) in p.ports:
            raise ValueError((p.id,index,"unusable hollow",x,y,a,b))
        markers[str(index)]=[x,y]
        arch(image,x*16+8,y*16+16,terrain,index==14)
    if markers:p.data["unova_hollows"]=markers


BARK=("#172d32","#483638","#78503e","#ac704a","#d19e60","#f2c97d")
LEAVES={
    "grove":("#244b34","#348349","#6ab84c","#b2df60"),
    "pine":("#173b39","#246c51","#45a973","#87ce83"),
    "bay":("#23413d","#227958","#6cbf68","#b4e472"),
    "rock":("#34363f","#65754e","#839950","#c1c982"),
    "shrine":("#233b34","#597832","#99b53e","#e4cb5c"),
}


def bud(d,x,y,c):
    d.line((x-1,y+1,x+1,y+1),fill=c[0])
    d.rectangle((x-1,y-1,x+1,y),fill=c[2])
    d.point((x,y-1),fill=c[-1])


def leaves(d,u,v,c):
    for row,offset in enumerate((2,0,-2)):
        w=3 if row!=1 else 5
        d.line((u-w,v+offset+1,u+w,v+offset+1),fill=c[0],width=2)
        for i in range(-w,w+1,3):
            x=u+i
            y=v+offset+(speckle(x,v,171)%2)
            d.line((x-1,y-2,x+1,y),fill=c[1+(row!=0)],width=2)
            d.point((x-1,y-1),fill=c[3 if row else 2])


def arch(image,u,v,terrain,side=False):
    # The gap ends at the first legal tile in front. Repeat the ochre
    # buds on the inside of the return passage.
    c=LEAVES[terrain]
    b=BARK if terrain!="rock" else ("#2e2d38","#563e39","#825347","#ae745a","#ca906b","#ebbd82")
    d=ImageDraw.Draw(image)
    if side:
        d.ellipse((u-8,v-16,u+16,v),fill=b[0])
        d.rectangle((u-8,v-11,u+6,v-2),fill="#132332")
        for a in (u+3,u+10):leaves(d,a,v-16,c)
        leaves(d,u+6,v-5,c)
        d.line((u-7,v-2,u-4,v-4,u,v-4),fill=b[3],width=2)
        bud(d,u-6,v-12,BARK)
        return
    for r,color in ((11,b[0]),(10,b[2]),(8,b[1]),(7,"#17232d")):
        d.ellipse((u-r,v-2*r+2,u+r,v),fill=color)
        d.rectangle((u-r,v-r,u+r,v-1),fill=color)
    for sign in (-1,1):
        def line(coords,col,w=1):
            d.line([(u+sign*x,v-y)for x,y in coords],fill=col,width=w)
        line([(3,18),(7,16),(10,10),(10,5),(13,1)],b[0],4)
        line([(5,17),(9,12),(10,5),(13,1)],b[3],2)
        line([(8,12),(9,9),(9,7)],b[4])
        line([(5,13),(6,11),(7,7),(7,2),(9,0)],b[1])
        if terrain!="rock":
            line([(5,16),(4,12),(5,10)],c[1])
            line([(3,16),(4,15),(4,14)],c[3])
            leaves(d,u+sign*9,v-17,c)
        else:
            line([(5,16),(8,14),(10,11),(11,8)],b[5],2)
        leaves(d,u+sign*12,v-4,c)
    if terrain!="rock":leaves(d,u,v-19,c)
    else:d.line((u-5,v-16,u,v-18,u+5,v-16),fill=b[4],width=2)
    for i in (-3,0,3):bud(d,u+i,v-15+(i==0),BARK)
    for dx,dy in ((-3,1),(2,3),(-1,5)):
        d.line((u+dx,v+dy,u+dx+2,v+dy-1),fill=b[2])
        d.point((u+dx+1,v+dy-1),fill=b[5])

# The tile under the player never changes with the parent route. Keep
# the old encounter, south exit and entrance, and open a verge partway
# up the old one-tile tunnel. A floor border follows the actual grid.
@street("b2","b2_zone_518")
def shelter(p):
    p.reserved.discard(p.spawn)
    p.spawn=(15,23)
    p.data["spawn"]=list(p.spawn)
    p.reserved.add(p.spawn)
    rows=[(13,17),(11,19),(11,19),(10,19),(10,19),(11,20),(11,20),
          (11,19),(11,19),(12,18),(12,17),(12,17),(13,17),(13,18),
          (13,18),(12,17),(12,16),(13,16),(14,16),(14,16),(15,15)]
    floor=np.zeros((32,32),bool)
    for y,(a,b) in enumerate(rows,7):floor[y,a:b+1]=True
    p.data["physics"]["collision"]=(~floor).astype(int).tolist()
    p.data.update(street_plan=1,allow_cycling=False)
    p.dry=p.visit=floor
    p.hard={(x,y) for y,x in zip(*np.nonzero(~floor))}
    p.fixed=~floor
    p.linking([(15,23),(15,15),(12,12),(15,9),(18,12),(15,13),(15,25)])
    p.art["shelter_types"]=[row[2] for row in MOUTHS]
    p.art["shelter_layers"]={}
    p.room_layers={}
    for kind in LEAVES:
        canvas=chamber(floor,kind)
        if kind=="grove":
            p.substrate=lambda _,base,canvas=canvas:canvas
        else:
            file=p.id+"-"+kind+".png"
            p.room_layers[file]=canvas
            p.art["shelter_layers"][kind]=["res://assets/street_layers/"+file,0,0]


@lru_cache(None)
def canopy(kind,compact):
    im=sprite("tree_compact" if compact else "tree")
    buf=np.array(im)
    leaves=LEAVES[kind]
    # Sample the project's normal crown at the same scale as the town.
    for src,dest in zip(("395200","398b31","83c562","b4ff83"),leaves):
        mask=np.all(np.asarray(im)[:,:,:3]==list(bytes.fromhex(src)),axis=2)
        buf[mask,:3]=list(bytes.fromhex(dest[1:]))
    return Image.fromarray(buf)


def forest(im,floor,kind):
    unused=~floor
    trees=[]
    for y in range(31,0,-1):
        for x in range(y%4//2,31):
            area=unused[y-1:y+1,x:x+2]
            if area.all():
                trees.append((y,x,False))
                area[:]=False
    for y,x in zip(*np.nonzero(unused)):trees.append((int(y),int(x),True))
    for y,x,compact in sorted(trees):
        seed=speckle(x,y,27)
        tree=canopy(kind if seed%8 else "pine",compact)
        # Crop only the canopy above a walkable cell, never the trunk.
        across=1 if compact else 2
        top=y+1-across
        if top>0 and floor[top-1,x:x+across].any():
            tile=tree.crop((0,0,tree.width,tree.height-2))
            pos=(16*x,top*16-5)
            im.alpha_composite(tile,pos)
        else:
            im.alpha_composite(tree,(x*16,(y+1)*16-tree.height))

def shade_edge(im,floor):
    # Fade the wood away in stepped rings past the last walkable row.
    from scipy.ndimage import distance_transform_edt
    d=distance_transform_edt(~floor)
    level=np.array([0,0,32,74,115,157,190,206,222,235,241,247,251],np.uint8)
    shade=Image.new("RGBA",im.size,"#10222b")
    mask=Image.fromarray(level[np.clip(d.astype(int),0,len(level)-1)]).resize(im.size,Image.Resampling.NEAREST)
    shade.putalpha(mask)
    im.alpha_composite(shade)


def boulder(d,x,y,large=False):
    r=14 if large else 9
    d.ellipse((x-r,y-7,x+r,y+2),fill="#263939")
    pts=[(-9,0),(-12,-7),(-6,-17),(3,-19),(11,-12),(10,-3),(6,0)]
    d.polygon([(x+u*r//12,y+v*r//12)for u,v in pts],fill="#786465",outline="#3c3640")
    d.polygon([(x-r+3,y-7),(x-5,y-r-2),(x+3,y-r-3),(x+7,y-9),(x+3,y-6)],fill="#b6917b")
    d.line((x-6,y-r+1,x-4,y-r-2,x+2,y-r-2),fill="#eec89a",width=2)
    d.line((x,y-5,x+4,y-3,x+8,y-5),fill="#554950")


def chamber(floor,kind):
    image=Image.new("RGBA",(512,512),"#194436")
    d=ImageDraw.Draw(image)
    meadow,trail={
        "grove":("lawn","trail"),"pine":("fern","dirt"),"bay":("lawn","shell"),
        "rock":("moss","marl"),"shrine":("garden","dirt")}[kind]
    for y,x in zip(*np.nonzero(floor)):
        image.paste(surface(meadow,speckle(int(x),int(y))%8),(16*int(x),16*int(y)))
    # Worn tracks follow the outer bend under the canopy. Broken patches
    # of bare ground branch towards the clearing. No ring around the actor.
    cx,cy=248,200
    trail_mask=Image.new("L",image.size)
    pen=ImageDraw.Draw(trail_mask)
    mode=list(LEAVES).index(kind)
    sections=[
        [(247,430),(247,397),(236,380),(235,367),(240,362)],
        [(244,362),(253,349),(255,317),(247,294),(232,287)],
        [(231,287),(214,269),(209,246),(217,233)],
        [(219,232),(236,220),(251,218),(263,217),(273,210)],
    ]
    for j,chain in enumerate(sections):
        if j in (1,2,3) and kind in ("pine","shrine"):
            chain=[(2*cx-x,y) for x,y in chain]
        if j==0 and kind in ("pine","shrine"):
            chain=[(247,430),(247,392),(254,380),(255,368),(251,360)]
        for pos,(a,b) in enumerate(zip(chain,chain[1:])):
            w=max(4,25-j*4+speckle(j,pos,mode)%7-7)
            pen.line([a,b],fill=255,width=w)
            r=w//2
            pen.ellipse((a[0]-r,a[1]-r,a[0]+r,a[1]+r),fill=255)
    for i in range(240):
        x=185+speckle(i,85)%130
        y=139+speckle(i,10)%284
        if not trail_mask.getpixel((x,y)):continue
        a,b=speckle(i,mode)%7,speckle(mode,i)%6
        pen.ellipse((x-a,y-b,x+a,y+b),fill=(0 if i%4==0 else 255))
    path=Image.new("RGBA",image.size)
    for y in range(7,28):
        for x in range(9,22):
            path.paste(surface(trail,speckle(x,y)%8),(16*x,16*y))
    buf=np.array(trail_mask)
    buf[~np.kron(floor,np.ones((16,16),bool))]=0
    from scipy.ndimage import maximum_filter
    fringe=(maximum_filter(buf,7)>0)&(buf==0)
    ys,xs=np.where(fringe)
    for x,y in zip(xs,ys):
        if speckle(int(x),int(y),1)%5<3:d.point((int(x),int(y)),fill=LEAVES[kind][2])
    image.paste(path,(0,0),Image.fromarray(buf))
    forest(image,floor,kind)
    c=LEAVES[kind]
    # Plants gather against the roots, away from the walking line.
    for y,x in zip(*np.nonzero(floor)):
        i,j=int(x),int(y)
        for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
            if floor[j+dy,i+dx]:continue
            s=speckle(i,j,mode)
            u,v=16*i+8+dx*7,16*j+7+dy*7
            if s%5!=1:leaves(d,u,v,c)
            if kind in ("grove","shrine","bay") and s%5==2:
                for n in range(3):bud(d,u-5+n*4,v-s%3-n,("#414235","","#d28547","#ffed82"))
            if kind=="rock" and (dx or dy==-1) and s%2 and j<25:boulder(d,u+8*dx,v+6*dy)
    # Keep the central floor legible under the encounter or the item ball.
    for dy in (-10,4,12):
        for dx in (-20,-12,11,19):
            if dy==4 and abs(dx)<14:continue
            d.line((cx+dx-3,cy+dy-2,cx+dx,cy+dy+1,cx+dx+3,cy+dy-3),fill=c[1],width=2)
            d.point((cx+dx+2,cy+dy-3),fill=c[3])
    for y,x in zip(*np.nonzero(floor)):
        i,j=int(x),int(y)
        for z in range(speckle(i,j,89)%5):
            a=i*16+speckle(i,j,z+205)%14
            b=j*16+speckle(j,i,z+315)%16
            if not buf[b,a]:continue
            d.line((a,b,a+1,b),fill="#deb075" if kind!="rock" else "#996d50")
            d.point((a+1,b-1),fill="#ffebae")
    for i in (-1,1):
        if kind=="pine":
            for x,y in [(77,133),(80,226),(39,310),(24,383)]:
                px=cx+i*x
                d.ellipse((px-4,y-4,px+3,y+3),fill="#6a4935",outline="#3c312d")
                for a in range(-2,3,3):d.line((px-2,y+a,px,y+a+1,px+1,y+a),fill="#e89952")
        for y in (260,336):
            x=cx+i*12
            d.line((x,y+2,x+i*3,y,x+i*5,y),fill="#8e6435")
            d.line((x,y+1,x+i*3,y-1,x+i*5,y-1),fill="#fbc960")
    if kind=="bay":
        tidal_stream(image,floor)
    if kind in ("grove","pine"):
        mother_tree(image,kind)
    if kind=="pine":
        for x,y in ((163,128),(322,145),(305,345),(197,317),(129,204),(164,270)):
            pine(image,x,y)
    if kind=="shrine":
        for u,v in [(208,116),(288,118),(173,261),(330,243)]:
            for w,y,h,col in [(14,0,6,"#647961"),(9,6,23,"#899581"),(13,29,5,"#758572"),(6,34,4,"#c5bf8c")]:
                d.rectangle((u-w,v-y-h,u+w,v-y),fill=col,outline="#394747")
                d.line((u-w+2,v-y-h+1,u+w-1,v-y-h+1),fill="#e2d697")
            d.polygon([(u,v-25),(u+5,v-19),(u,v-13),(u-5,v-19)],fill="#445d50")
            leaves(d,u-5,v-32,c)
    if kind=="rock":
        for i in range(13):boulder(d,160+i*14,120-speckle(i,13)%14,i%3!=0)
        rubble(image)
    for i in (-1,1):
        for j in range(3):bud(d,cx+i*(9+j*2),410+j*2,BARK)
    for dy in (410,416):
        d.line([(cx-5,dy+2),(cx,dy+5),(cx+5,dy+2)],fill="#694c3a",width=2)
        d.line([(cx-5,dy),(cx,dy+3),(cx+5,dy)],fill="#fff1b2",width=2)
    undergrowth(image,kind,floor,buf)
    shade_edge(image,floor)
    return image

def tidal_stream(im,floor):
    # One watercourse disappears under the northern trees on either
    # side. Build the stepped lip before the flanking tree roots.
    line=[(20,289),(76,279),(129,260),(147,238),(134,188),(155,127),(188,92),
          (258,74),(327,95),(343,130),(342,155),(365,196),(369,220),
          (338,245),(316,266),(325,310),(350,347),(370,377),(398,411),(449,419),(477,459)]
    from scipy.ndimage import distance_transform_edt
    mask=Image.new("L",im.size)
    p=ImageDraw.Draw(mask)
    p.line(line,fill=255,width=14)
    for i,(u,v) in enumerate(line):
        w=15+speckle(i,221)%16
        p.ellipse((u-w,v-w,u+w,v+w),fill=255)
    # Join rounded bends to the thinner channel.
    p.line(line,fill=255,width=31,joint="curve")
    solid=~np.kron(floor,np.ones((16,16),bool))
    shore=(np.asarray(mask)>0)&(distance_transform_edt(solid)>5)
    level=distance_transform_edt(shore)
    d=ImageDraw.Draw(im)
    for limit,ink in [(0,"#244636"),(3,"#897050"),(6,"#e0ba74"),(9,"#90d5c3"),(12,"#359daf"),(20,"#287999")]:
        im.paste(ink,(0,0,512,512),Image.fromarray(level>limit))
    for n in range(240):
        x,y=45+speckle(n,42)%400,40+speckle(n,164)%360
        if level[y,x]<14:continue
        d.line((x-4,y+1,x,y+1,x+3,y),fill="#85d1d9")
        d.point((x+5,y),fill="#b1f9dd")
    for x,y in [(165,137),(152,166),(161,213),(135,283),(186,121),(319,121),
                (333,170),(343,189),(375,233),(337,286),(337,310),(380,359)]:
        boulder(d,x,y)
        leaves(d,x+4,y+2,LEAVES["bay"])
    for u,v in ((94,283),(48,284),(102,245),(181,93),(257,77),(351,364),(404,404),(366,391)):
        im.alpha_composite(canopy("bay",False),(u-15,v-26))


def mother_tree(im,kind):
    c=LEAVES[kind]
    d=ImageDraw.Draw(im)
    u,v=247,115
    for s in (-1,1):
        def limb(coords,thickness):
            for space,col in ((0,BARK[0]),(2,BARK[1]),(5,BARK[2]),(8,BARK[3])):
                width=thickness-space
                if width<=0:break
                pts=[(u+s*x-space//4,v+y-space//4) for x,y in coords]
                d.line(pts,fill=col,width=width,joint="curve")
        limb([(6,-50),(4,-25),(7,-5),(20,3),(37,2),(51,-2)],17)
        limb([(5,-27),(25,-42),(44,-44)],10)
        limb([(8,-7),(16,4),(25,4),(31,11),(43,10),(47,14)],6)
        limb([(4,-19),(4,-4),(6,2),(6,9)],7)
        for i,j in ((4,-37),(21,-31),(36,-34),(52,-37),(39,-51),(16,-54)):
            im.alpha_composite(canopy(kind,False),(u+s*i-16,v+j-35))
        for width in (15,32,48):
            x=u+s*width
            h=v-17-speckle(width,s)%18
            d.line([(x,v-42),(x-2,h-5),(x,h)],fill=c[1],width=2)
            for k in range(v-40,h,6):d.line((x-2,k,x+2,k+2),fill=c[2],width=2)
            bud(d,x,h,("#50422f","","#df7954","#ffe274"))
        leaves(d,u+s*21,v-2,c)
    d.line((u-1,v-32,u-1,v-11,u-5,v-6),fill=BARK[1],width=2)
    d.line((u,v-21,u,v-10,u+2,v-8),fill=BARK[4])


def pine(im,x,y):
    d=ImageDraw.Draw(im)
    d.ellipse((x-13,y-5,x+13,y+1),fill="#214442")
    d.rectangle((x-3,y-12,x+3,y),fill="#93623f",outline="#412d2e")
    for j in range(4):
        z=y-7-j*8
        w=15-2*j
        for offset,col in [(2,"#162e33"),(0,"#205342"),(-3,"#287d54"),(-6,"#49aa6a"),(-8,"#8bcd74")]:
            span=w+min(offset,0)//3
            curve=[(x+i,z+offset-abs(i)//3+int((i+j)%5<2))for i in range(-span,span+1)]
            d.polygon([(x,z-19),*curve],fill=col)


def rubble(im):
    d=ImageDraw.Draw(im)
    for u,v in ((175,146),(326,137),(153,221),(316,273),(204,322),(286,406)):
        for x,y in ((-6,2),(3,-2),(8,1)):
            dy=speckle(x,v,11)%11+10
            d.polygon([(u+x-4,v+y),(u+x-6,v+y-dy+6),(u+x-3,v+y-dy),(u+x+3,v+y-dy+4),(u+x+4,v+y)],
                      fill="#7089a5",outline="#423c58")
            d.line((u+x-2,v+y-dy+2,u+x-4,v+y-dy+6,u+x-2,v+y-1),fill="#b5f4f0",width=2)
        boulder(d,u-6,v+4)


def undergrowth(im,kind,floor,track):
    # At the field camera's 15 x 10 field of view the distant tree line
    # is only just visible. Show the nearby ground cover and let the player
    # see the unoccupied centre without obscuring a creature or a pickup.
    mode=list(LEAVES).index(kind)
    grass=LEAVES[kind]
    pale,deep={
        "grove":("#d8f288","#226949"),"pine":("#c1e692","#134c4d"),
        "bay":("#ffeda1","#1b7561"),"shrine":("#f3e279","#486639"),
        "rock":("#e1d890","#4d553a")}[kind]
    mask=Image.new("L",im.size)
    shadow=ImageDraw.Draw(mask)
    for j,(cx,cy,w,h) in enumerate([(220,135,48,22),(181,204,20,34),(288,199,23,21),
                                    (302,236,17,10),(248,280,30,9),(225,339,14,33),
                                    (253,368,19,13)]):
        for k in range(42):
            x=cx+speckle(j,k,4)%(w*2)-w
            y=cy+speckle(k,j,17)%(h*2)-h
            size=4+speckle(j,k,95)%14
            shadow.ellipse((x-size,y-size//2,x+size,y+size//2),fill=25+speckle(k,j)%27)
    region=np.kron(floor,np.ones((16,16),bool))
    intensity=np.asarray(mask)
    shade=np.where(region,intensity,0).astype(np.uint8)
    im.paste(deep,(0,0,512,512),Image.fromarray(shade))
    d=ImageDraw.Draw(im)
    for j in range(400):
        x=162+speckle(j,13,mode)%169
        y=121+speckle(77,j,mode)%268
        if not region[y,x] or track[y,x] or ((x-248)**2+(y-196)**2<25**2):continue
        if not shade[y,x] and j%6:continue
        if j%7:
            for k in range(speckle(j,55)%3+1):
                u=x+k*3
                v=y+speckle(j,k)%4
                d.line((u-2,v-1,u,v+1,u+2,v-2),fill=grass[1])
                d.point((u+2,v-2),fill=pale)
        else:
            d.line((x,y,x+3,y-2,x+5,y-2),fill=deep)
            d.line((x+1,y-1,x+4,y-3),fill=grass[3])
    # Clusters of flowers at different depths. Keep the paths free.
    highlights={
        "grove":("#c05053","#fffaa4"),"pine":("#a94632","#ff9e51"),
        "bay":("#b37548","#fff4ab"),"shrine":("#d46847","#ffdad3"),
        "rock":("#766458","#d9c3a0")}[kind]
    for j,(cx,cy) in enumerate([(194,161),(221,147),(302,154),(298,232),(192,207),(230,272),(263,332),(228,374)]):
        for k in range(4+j%4):
            x=cx+speckle(j,k,80)%19-9
            y=cy+speckle(j,k,88)%13-6
            if not region[y,x] or track[y,x]:continue
            d.line((x-3,y-1,x,y+1,x+3,y-2),fill=deep,width=2)
            d.rectangle((x-2,y-3,x+2,y-1),fill=highlights[0])
            d.line((x-1,y-4,x+1,y-4),fill=highlights[1])
            if kind not in ("pine","rock"):
                d.point((x,y-2),fill="#fffadd")
                d.point((x+1,y-2),fill="#fffadd")
    # Mark the search patch even when the roll is an invisible item.
    for side in (-1,1):
        for j in range(6):
            x=248+side*(14+j*2)
            y=196-abs(3-j)*2
            d.line((x-3,y-3,x,y+1,x+3,y-4),fill=deep,width=2)
            d.line((x-2,y-4,x,y-1,x+2,y-5),fill=grass[2],width=2)
            d.point((x+1,y-5),fill=pale)
    if kind in ("rock","shrine"):
        for j,(x,y) in enumerate([(232,164),(219,176),(202,183),(206,192),(193,207),(280,168),(275,155),(271,265),(278,278)]):
            r=4+speckle(j,7)%4
            d.ellipse((x-r,y-2,x+r,y+4),fill=deep)
            d.ellipse((x-r,y-3,x+r,y+2),fill="#a9957c",outline="#716451")
            d.line((x-3,y-2,x+2,y-2,x+4,y-1),fill="#e3ce99")
