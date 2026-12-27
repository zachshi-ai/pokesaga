"""Street furniture and civic buildings drawn at their actual map footprint."""
from PIL import Image, ImageDraw
from .bungalows import FOLDER,EDGE,IVORY,GOLD,ROOFS,POST,window,draw as home
from .frontage import lamp,watch
from .tiles import speckle

# body, light edge, shadow, dark cornice, entrance
STONE={
    "indigo":("#85899e","#c3cbd2","#686b80","#434666","#4c6b9c"),
    "grey":("#9aa8b5","#e0e4d6","#798397","#405264","#517d83"),
    "sand":("#dbb385","#ffe6bd","#a9836d","#704d54","#b5544a"),
    "red":("#bd7760","#eca475","#8c574c","#623e4b","#43677c"),
    "teal":("#81a7a0","#bbd8c6","#597985","#384966","#367581"),
    "ice":("#bad5d4","#e2f2f2","#84a9b2","#496280","#6291a7"),
    "cream":("#e8cea7","#fff3cf","#b99781","#564954","#63834f")
}


def block(w,h,color,*,shop=True,clock=False,hotel=False,vents=True,doors=None):
    # Back of a block remains windowed. No dark, door-like hole where
    # there is no warp. A setback roof keeps the parapet out of the pavement.
    im=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(im)
    body,light,shade,ink,trim=STONE[color]
    cx=w//2
    d.rounded_rectangle((1,h-10,w-1,h-1),radius=4,fill=(27,29,49,93))
    top=6 if not clock else 13
    depth=min(28,h//4)
    eave=top+depth
    d.rectangle((2,eave,w-3,h-3),fill=body,outline=ink)
    d.rectangle((w-11,eave,w-4,h-3),fill=shade,outline=ink)
    def belt(y,x=1,end=w-2):
        d.rectangle((x,y,end,y+4),fill=shade,outline=ink)
        d.line((x+1,y+1,end-1,y+1),fill=light)
        d.line((x+1,y+3,end-1,y+3),fill=ink)
    for x in [4,w-10]:
        d.rectangle((x,eave,x+5,h-5),fill=shade,outline=ink)
        d.line((x+1,eave,x+1,h-6),fill=light)
        for y in range(h-8,eave,-6):d.line((x+1,y,x+4,y),fill=ink)
    for sx in range(10,w-10,12):
        d.line((sx,eave,sx,h-8),fill=shade)
        d.line((sx+1,eave,sx+1,h-8),fill=light)
    belt(h-8,2,w-3)
    def glass(x,y,b,t,sun):
        d.rectangle((x-2,y-2,x+b+1,y+t+1),fill=shade,outline=light)
        d.rectangle((x-1,y-1,x+b,y+t),fill="#466079",outline=ink)
        d.rectangle((x,y+2,x+b-1,y+t-1),fill="#6393a5" if not sun else "#ebb468")
        d.line((x+1,y+5,x+4,y+2),fill="#a7d6d4" if not sun else IVORY,width=2)
        d.line((x,y+t-2,x+b-1,y+t-2),fill="#52708d" if not sun else "#bd8062")
        d.line((x+b//2,y,x+b//2,y+t-1),fill=ink)
        if t>10:d.line((x,y+5,x+b-1,y+5),fill=ink)
        d.line((x-2,y+t+2,x+b+1,y+t+2),fill=ink)
    columns=max(1,(w-16)//17)
    span=(w-22)/columns
    entrances=(doors or [cx]) if shop else []
    height=h-26-eave
    floors=max(0,height//20)
    for j in range(floors):
        t=h-26-round((j+1)*height/floors)
        for c in range(columns):
            x=round(11+(c+.5)*span)
            if clock and abs(x-cx)<11 and j==floors-1:continue
            glass(x-5,t+6,10,min(13,max(8,height//floors-10)),speckle(c,j,h)%5==0)
        if j%2==0 or hotel:belt(t)
    for c in range(columns):
        x=round(11+(c+.5)*span)
        if all(abs(x-a)>=20 for a in entrances):glass(x-6,h-21,12,11,False)
    # A metal-faced roof with its own parapet, water tank & air vents.
    d.polygon([(1,eave),(6,top),(w-7,top),(w-2,eave)],fill=shade,outline=ink)
    d.polygon([(6,eave-4),(10,top+4),(w-11,top+4),(w-7,eave-4)],fill=body,outline=ink)
    d.line((7,top+1,w-8,top+1),fill=light,width=2)
    d.line((7,top+2,3,eave-1),fill=light,width=2)
    for q in range(14,w-9,13):
        d.line((q,top+6,q,eave-5),fill=shade)
        d.line((q+1,top+6,q+1,eave-5),fill=light)
    if vents:
        d.rectangle((w-31,top-3,w-15,top+10),fill=shade,outline=ink)
        d.rectangle((w-31,top-3,w-15,top+2),fill=light,outline=ink)
        for y in (top+4,top+6,top+8):
            d.line((w-28,y,w-18,y),fill=ink)
        d.rectangle((12,top+7,22,top+14),fill=ink,outline=shade)
        d.ellipse((14,top+6,21,top+12),fill=body,outline=light)
        d.point((17,top+9),fill=ink)
    belt(eave)
    if clock:
        d.rectangle((cx-14,top+7,cx+14,eave+20),fill=shade,outline=ink)
        d.rectangle((cx-11,top+9,cx+11,eave+19),fill=body,outline=ink)
        d.polygon([(cx-17,top+9),(cx,top-7),(cx+17,top+9)],fill=trim,outline=ink)
        d.line((cx-14,top+8,cx,top-5,cx+12,top+7),fill=light)
        watch(im,cx,eave+7,ROOFS["blue"])
        belt(eave+18,cx-13,cx+13)
    if hotel:
        d.rectangle((w-11,eave+5,w-2,eave+45),fill=trim,outline=ink)
        for t in range(eave+10,eave+44,8):
            d.polygon([(w-7,t-3),(w-4,t),(w-7,t+3),(w-10,t)],fill=GOLD,outline=IVORY)
    for a in entrances:
        d.rectangle((a-12,h-23,a+11,h-2),fill=shade,outline=ink)
        d.rectangle((a-9,h-21,a+8,h-2),fill="#222d47",outline=ink)
        for u in (a-8,a+1):
            d.rectangle((u,h-20,u+6,h-4),fill="#466786",outline=ink)
            d.line((u+1,h-15,u+4,h-18),fill="#98c3d3",width=2)
            d.line((a-2 if u<a else a+2,h-11,a-2 if u<a else a+2,h-9),fill=GOLD)
        d.rectangle((a-11,h-3,a+10,h-1),fill="#78747a")
        d.line((a-11,h-3,a+10,h-3),fill=IVORY)
        d.polygon([(a-16,h-21),(a-12,h-28),(a+12,h-28),(a+16,h-21)],fill=trim,outline=ink)
        d.line((a-13,h-22,a+13,h-22),fill=light)
        d.line((a-15,h-20,a+15,h-20),fill=ink)
        for x in (a-14,a+14):lamp(d,x,h-14)
    return im


def create():
    FOLDER.mkdir(parents=True,exist_ok=True)
    clinic(80,74).save(FOLDER/"town_clinic.png")
    clinic(64,64).save(FOLDER/"town_neighborhood.png")
    hollow_oak().save(FOLDER/"town_oak.png")
    beacon_tower().save(FOLDER/"town_beacon_tower.png")
    signal_lab().save(FOLDER/"town_signal_lab.png")
    for name,w,h,color,tags in [
        ("coal",80,106,"grey",""),("brass",80,99,"sand",""),("vinyl",80,102,"indigo","hotel"),
        ("exchange",144,120,"indigo","clock"),("bank",112,149,"grey","hotel"),
        ("storefront",80,80,"red",""),("watchhouse",80,91,"teal","clock"),
        ("river_club",96,89,"cream",""),("tram_works",96,91,"sand",""),
        ("arc",96,127,"ice","hotel"),("loft_red",80,117,"red","hotel"),
        ("ice_mall",112,174,"ice","clock"),("glasshouse",96,147,"teal","hotel"),
        ("museum_annex",80,120,"sand","clock"),("westwing",80,111,"grey","back"),
        ("rowan",80,95,"red","back"),("skyline",80,152,"teal","back"),
        ("factory",112,80,"grey","back"),("river_tower",64,110,"sand","back"),
        ("rooftops",96,99,"indigo","back")
    ]:
        block(w,h,color,shop=tags!="back",clock=tags=="clock",hotel=tags=="hotel").save(FOLDER/("town_"+name+".png"))
    for key,model,w,h,color in [
        ("island_lodge","club",72,64,"moss"),("forest","club",80,80,"moss"),("harvest","ranch",80,78,"rust"),
        ("mill","isle",80,77,"rye"),("surf","club",80,76,"aqua"),
        ("tavern","park",80,74,"rye"),("hot_springs","hotel",96,96,"rust"),
        ("beacon","bloom",80,98,"teal"),("salon","sun",64,74,"rose"),
        ("terrace","villa",96,93,"slate")
    ]:
        im=home(model,w,h,w//2,h-3,color)
        d=ImageDraw.Draw(im)
        d.rectangle((w//2-6,h-23,w//2+5,h-5),fill="#564041",outline=EDGE)
        d.rectangle((w//2-5,h-22,w//2+4,h-14),fill="#82b5bf")
        d.line((w//2-4,h-18,w//2-1,h-21),fill=IVORY)
        d.line((w//2,h-22,w//2,h-14),fill=EDGE)
        d.line((w//2-3,h-11,w//2-3,h-10),fill=GOLD,width=2)
        im.save(FOLDER/("town_"+key+".png"))


def clinic(w,h):
    """Small neighbourhood healing hall. Recessed doors clear the pavement."""
    pic=block(w,h,"ice",vents=False)
    d=ImageDraw.Draw(pic)
    cx=w//2
    dark,coral,bright,shadow="#643c53","#e95843","#ffc984","#ae3d42"
    y=h-32
    d.rectangle((0,0,w-1,y-5),fill=(0,0,0,0))
    roof=[(0,y-6),(0,y-19),(6,y-26),(cx-12,2),(cx+11,2),(w-7,y-26),
          (w-1,y-19),(w-1,y-6),(w-6,y-1),(5,y-1)]
    d.polygon(roof,fill=coral,outline=dark)
    d.line((2,y-7,w-3,y-7),fill=shadow,width=5)
    d.line((5,y-3,w-6,y-3),fill=bright)
    d.line((1,y-19,7,y-25,cx-12,3,cx+11,3,w-8,y-25),fill=bright,width=2)
    for i in range(4):
        for sign in (1,-1):
            u=cx+sign*(6+i*7)
            t=4+round((y-28)*max(0,abs(u-cx)-11)/(cx-18))
            d.line((u,t,u+sign*2,y-10),fill=shadow,width=2)
            d.line((u-sign,t+1,u+sign,y-10),fill="#ff9663")
    d.rectangle((3,y,w-4,y+3),fill="#467bab",outline=EDGE)
    d.ellipse((cx-11,y-17,cx+10,y+4),fill=shadow,outline=dark)
    d.ellipse((cx-9,y-15,cx+8,y+2),fill=IVORY,outline=bright)
    # White medical crest and two illuminated panes.
    for dx,dy in [(-4,-3),(0,-3)]:
        d.rectangle((cx+dx,y-7+dy,cx+dx+3,y-4+dy),fill="#ca4643")
    d.polygon([(cx-5,y-8),(cx+4,y-8),(cx-1,y-2)],fill="#ca4643")
    d.point((cx,y-10),fill=IVORY)
    for a in (cx-17,cx+17):
        d.line((a-3,y+3,a+3,y+3),fill=IVORY)
    return pic

def hollow_oak(foliage=None):
    """A live trunk with buttress roots around the actual 16px opening."""
    im=Image.new("RGBA",(240,214))
    d=ImageDraw.Draw(im)
    moss="#33524a"
    bark=["#452f39","#65423c","#855141","#a66548","#c08759","#e4ac69"]
    def wood(path,width):
        for thickness,col,offset in ((width,bark[0],0),(width-4,bark[2],0),
            (max(1,width//2),bark[3],-width//9),(max(1,width//5),bark[4],-width//6)):
            d.line([(x+offset,y) for x,y in path],fill=col,width=thickness,joint="curve")
    d.ellipse((37,172,204,213),fill=(41,73,46,116))
    for j in (-1,1):
        wood([(120,144),(120+j*44,123),(120+j*73,77)],28)
        wood([(120,139),(120+j*24,86),(120+j*26,36)],24)
        wood([(120,126),(120+j*32,144),(120+j*56,131),(120+j*82,92)],15)
    trunk=[(72,197),(87,153),(93,93),(144,88),(150,150),(170,198)]
    d.polygon(trunk,fill=bark[1],outline=bark[0])
    for n in range(12):
        x=91+n*5
        j=speckle(n,0,7)
        d.line((x,101,x+j%7-4,144,x+2,152,x+(n-6)*3,195),fill=bark[2+n%3],width=5)
        d.line((x+1,130,x+j%7-3,147,x+4,151),fill=bark[1],width=2)
    for s in (-1,1):
        for f in (67,49,34):
            x=120+s*(f//3)
            wood([(x,149),(x+s*8,177),(120+s*(f-11),190),(120+s*f,207-f//5)],14)
    d.ellipse((97,160,143,207),fill=bark[1],outline=bark[0])
    d.rounded_rectangle((102,166,138,223),radius=17,fill=bark[0],outline=bark[3],width=2)
    d.rounded_rectangle((106,172,134,226),radius=14,fill="#263340",outline="#4e3a3f",width=3)
    for i in range(4):
        y=198+4*i
        d.rectangle((108-i*2,y,132+i*2,y+3),fill="#66514e")
        d.line((108-i*2,y,132+i*2,y),fill="#d5b780")
        d.line((108-i*2,y+1,132+i*2,y+1),fill="#ae9063")
    for side in (-1,1):lamp(d,120+side*25,184)
    import random
    rng=random.Random(8107)
    def crown(cx,y,r,level):
        palettes=(("#244947","#2f6c52","#498954","#70aa55","#aace6a"),
                  ("#284d47","#3b744d","#579b50","#84b959","#c8de74"),
                  ("#204746","#2c6860","#398568","#6eab70","#a9cb71"))
        col=(foliage or palettes)[level]
        lobes=[]
        for off in range(-r,r+1,7):
            h=int((1-(off/r)**2)**.5*r*.87)+5
            lobes.extend([(cx+off,y-h+7,rng.randint(6,11)),(cx+off,y+h-7,rng.randint(6,11))])
        for dz,c in ((2,col[0]),(0,col[1])):
            d.ellipse((cx-r,y-r+dz,cx+r,y+r+dz),fill=c)
            for x,v,j in lobes:d.ellipse((x-j,v-j+dz,x+j,v+j+dz),fill=c)
        for t in range(4):
            for _ in range(r*4):
                x=rng.randint(-r-2,r+2)
                h=rng.randint(-r-2,r+2)
                if x*x+h*h>(r+2)**2:continue
                bright=(h+x*.35)/r
                idx=1+(bright<.37)+(bright<-.24)
                if rng.random()<.26:idx-=1
                if bright<-.62 and rng.random()<.44:idx=4
                x+=cx
                h+=y-3
                d.polygon([(x-4,h-1),(x-1,h-1),(x+1,h-3),(x+5,h-4),(x+3,h),(x,h+2)],fill=col[idx])
                if rng.random()<.22:d.line((x-2,h,x,h+2,x+4,h-2),fill=col[max(0,idx-1)])
    for row in ((39,94,26,2),(197,99,25,0),(169,71,36,0),(69,63,33,0),
                 (64,112,31,1),(179,116,31,2),(120,114,34,0),(121,47,35,1),
                 (91,82,30,0),(151,79,32,1),(124,79,24,2)):
        crown(*row)
    for x,y in ((84,132),(148,118),(155,131),(55,128)):
        for j in range(21):
            u=x+j//3%2*2
            d.point((u,y+j),fill=moss)
            if j%4==0:d.line((u,y+j,u+(-4 if j%8 else 4),y+j+3),fill="#59943d",width=2)
    return im


def beacon_tower():
    im=Image.new("RGBA",(208,250))
    d=ImageDraw.Draw(im)
    for j in (-1,1):
        x=104+j*68
        im.alpha_composite(block(64,137,"grey",shop=False),(x-32,110))
        d.rectangle((x-27,102,x+27,112),fill="#505176",outline=EDGE)
        d.line((x-25,104,x+25,104),fill="#76d1d8",width=2)
    im.alpha_composite(block(96,198,"indigo",hotel=True),(56,52))
    d.rectangle((59,49,148,83),fill="#414567",outline=EDGE)
    for i in range(4):
        x,y=60+8*i,62-i*12
        d.rectangle((x,y,207-x,y+14),fill="#5f6687",outline="#393954")
        d.line((x+1,y+2,206-x,y+2),fill="#9bdbee",width=2)
        for j in range(x+4,205-x,5):d.line((j,y+6,j,y+10),fill="#363553",width=2)
    d.polygon([(100,28),(103,2),(105,2),(108,28)],fill="#a6bfda",outline="#535473")
    d.ellipse((101,2,106,7),fill="#e5745c",outline="#773c59")
    watch(im,104,77,ROOFS["blue"])
    return im


def signal_lab():
    """A five-tile coastal laboratory. Mast, dish and roof garden lie
    over the rear wall. The one door has a centre line at pixel 40."""
    im=Image.new("RGBA",(80,98))
    d=ImageDraw.Draw(im)
    deep="#303950";ink="#3e5364";moss="#507b77";sea="#347081";cyan="#65b9c3"
    snow="#faf5d0";body="#bccdca";bright="#e6e8d9";dim="#859caa"
    def box(l,t,r,b,c,o=None):d.rectangle((l,t,r,b),fill=c,outline=o)
    # Two rustproof air stacks stand behind the control floor.
    for x,h in ((5,20),(13,24)):
        box(x,h,x+7,53,dim,deep)
        box(x+2,h+1,x+4,43,bright)
        box(x-1,h-1,x+8,h+3,ink,deep)
        box(x,h,x+7,h+1,body)
    box(71,6,73,46,ink,deep)
    box(72,9,72,31,bright)
    for y in (11,16,21):box(67,y,77,y+1,deep)
    d.ellipse((70,3,74,7),fill="#ec7054",outline=deep)
    d.point((72,4),fill=snow)
    # Set-back top floor, cooling vents and a shallow receiver bowl.
    box(20,19,67,55,body,deep)
    box(21,20,22,52,bright)
    box(63,20,66,54,dim)
    box(18,16,68,25,ink,deep)
    box(19,17,67,22,dim)
    box(20,17,66,18,bright)
    for x in range(23,64,7):box(x,21,x+3,23,moss)
    d.line((30,17,28,11,24,14,24,17),fill=deep,width=3)
    d.pieslice((14,-11,39,15),15,158,fill=dim,outline=deep,width=2)
    d.polygon([(16,2),(38,5),(32,9),(24,8)],fill=bright,outline=snow)
    d.line((28,10,33,2),fill=deep,width=2)
    d.ellipse((31,0,35,4),fill=GOLD,outline=deep)
    def bank(l,t,count,h):
        box(l-2,t-2,l+8*count+1,t+h+2,ink,deep)
        for i in range(count):
            x=l+i*8
            box(x,t,x+6,t+h,sea)
            box(x,t+1,x+5,t+h-3,cyan)
            d.line((x,t+5,x+4,t+1),fill="#ace3d7",width=2)
            d.line((x+2,t+6,x+5,t+3),fill=bright)
            box(x-1,t+h+1,x+6,t+h+1,snow)
    bank(26,31,3,11)
    for y in (30,33,36,39,42):
        box(53,y,62,y+1,deep)
        box(53,y,59,y,dim)
    # Front awning. Continuous highlight is aligned above the door.
    box(2,55,77,96,dim,deep)
    box(4,59,74,91,body,ink)
    box(6,62,72,86,bright)
    for y in range(67,88,5):box(5,y,73,y,body)
    for sx in (4,72):
        box(sx,59,sx+3,93,ink,deep)
        box(sx+1,61,sx+2,90,dim)
    box(0,49,79,61,ink,deep)
    for y,c in ((50,body),(51,bright),(52,cyan),(54,sea),(56,moss),(58,deep)):
        box(1,y,78,y+1,c)
    for x in range(2,79,9):box(x,53,x+1,57,ink)
    for x in (11,54):
        bank(x,68,2,10)
        box(x-2,84,x+16,88,ink,deep)
        for i in range(4):box(x+i*4,85,x+i*4+1,87,dim)
        box(x-2,92,x+16,94,body)
    box(29,67,50,96,dim,deep)
    box(31,68,48,95,ink,deep)
    for x in (33,40):
        box(x,70,x+6,94,sea,deep)
        box(x+1,72,x+5,79,cyan)
        d.line((x+1,76,x+4,73),fill=bright)
        box(x+1,87,x+5,93,dim)
    box(29,95,50,97,body,deep)
    box(25,52,54,65,bright,deep)
    box(27,54,52,63,ink)
    for i,c in enumerate(("#ffe478","#db6969","#84cfed","#9d77c8")):
        u=29+i*6
        box(u,56,u+3,61,c)
        box(u,56,u+2,57,snow)
    return im
