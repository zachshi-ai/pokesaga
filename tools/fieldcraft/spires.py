"""Sinnoh skyline, tied to the actual openings and visible floors of each venue."""
from math import sqrt,cos,sin,pi
from PIL import Image,ImageDraw
from .civic import (COLORS,STONE,EDGE,IVORY,GOLD,POST,SILL,BEAM,hip,gable,
                    glass,brickwork,portal,watch,window,star,lamp,sliding,
                    symbol,panel,frost,bloom)


def band(d,left,y,right,colors,n=5):
    dark,lo,mid,bright,hi=colors
    for j,c in enumerate((dark,hi,bright,mid,lo,dark)[:n-1]+(dark,)):
        d.line((left,y+j,right,y+j),fill=c)


def stone(p,l,t,r,b,color,block=12):
    d=ImageDraw.Draw(p)
    mid,light,shade,ink,trim=STONE[color]
    d.rectangle((l,t,r,b),fill=mid,outline=ink)
    for y in range(t+2,b-5,6):
        d.line((l+1,y,r-1,y),fill=shade)
        for x in range(l+2+block*((y//6)%2)//2,r-1,block):
            d.line((x,y+1,x,y+5),fill=shade)
            if x<r-4:d.point((x+1,y+1),fill=light)
    d.line((l+1,t+1,l+1,b-2),fill=light,width=2)
    d.line((r-2,t+1,r-2,b-2),fill=shade,width=3)
    for x in (l+4,r-5):
        d.line((x,t+1,x,b-3),fill=ink)
        d.line((x+1,t+1,x+1,b-3),fill=light)
    d.rectangle((l,b-5,r,b),fill=shade,outline=ink)
    d.line((l+1,b-4,r-1,b-4),fill=light)


def vault(p,cx,y,rise,r,style="blue",glasshouse=False):
    d=ImageDraw.Draw(p)
    colors=COLORS[style]
    dark,lo,body,hi,cap=colors
    for i in range(-r,r+1):
        u=cx+i
        k=sqrt(max(0,1-(i/r)**2))
        a=y-round(rise*k)
        c=lo if i>r*.48 or i<-r*.86 else body if i>0 or i<-r*.65 else hi
        d.line((u,a,u,y),fill=c)
        d.point((u,a),fill=EDGE)
        if abs(i)<r-1:d.point((u,a+1),fill=cap if i<r//3 else hi)
    for s in range(-4,5):
        x0,y0=cx,y-rise
        for v in range(rise):
            x=cx+round(r*(s/5)*sqrt(max(0,1-(1-v/rise)**2)))
            z=y-rise+v
            d.line((x0,y0,x,z),fill=dark if glasshouse else lo)
            d.line((x0+1,y0,x+1,z),fill=IVORY if glasshouse else cap)
            x0,y0=x,z
    if glasshouse:
        for v in range(8,rise-1,8):
            half=round(r*sqrt(1-(1-v/rise)**2))-2
            d.line((cx-half,y-rise+v,cx+half,y-rise+v),fill=lo)
    band(d,cx-r,y,cx+r,colors)
    d.rectangle((cx-5,y-rise-3,cx+5,y-rise+1),fill=lo,outline=dark)
    d.line((cx-4,y-rise-2,cx+4,y-rise-2),fill=cap)


def vane(d,x,y,style="rust"):
    dark,lo,mid,hi,cap=COLORS[style]
    d.line((x,y-18,x,y),fill=EDGE,width=2)
    d.polygon([(x+1,y-16),(x+9,y-16),(x+15,y-14),(x+11,y-11),(x+14,y-8),
               (x+9,y-10),(x+1,y-10)],fill=mid,outline=dark)
    d.line((x+2,y-15,x+8,y-15),fill=cap)
    d.point((x+4,y-13),fill=IVORY)
    d.ellipse((x-1,y-19,x+2,y-16),fill=GOLD,outline=POST)


def spire(p,x,y,r,h,color):
    dark,lo,mid,hi,cap=COLORS[color]
    d=ImageDraw.Draw(p)
    d.polygon([(x-r,y),(x,y-h),(x+r,y)],fill=lo,outline=dark)
    d.polygon([(x-r+2,y-1),(x,y-h+2),(x+1,y-1)],fill=mid)
    d.line((x-r+2,y-2,x,y-h+2),fill=hi,width=2)
    for t in range(8,h,6):
        span=max(1,int(r*t/h)-2)
        d.line((x-span,y-h+t,x+span,y-h+t),fill=lo)
        d.line((x-span,y-h+t+1,x-1,y-h+t+1),fill=hi)
    d.line((x-1,y-h+6,x-1,y-1),fill=cap)
    band(d,x-r-1,y,x+r+1,COLORS[color])
    d.ellipse((x-2,y-h-4,x+2,y-h),fill=GOLD,outline=POST)


def lancet(d,x,y,r,h,color,lit=False):
    dark,lo,mid,hi,cap=COLORS[color]
    d.rounded_rectangle((x-r-2,y-h-2,x+r+2,y+1),radius=r+1,fill=lo,outline=dark)
    d.rectangle((x-r-2,y-9,x+r+2,y),fill=lo,outline=dark)
    d.rounded_rectangle((x-r,y-h,x+r,y),radius=r,fill="#deb564" if lit else "#639fb8",outline=dark)
    d.line((x,y-h+1,x,y),fill=dark)
    for i in range(0,h-5,6):
        d.line((x-r,y-i,x+r,y-i),fill=lo)
        if i%12==0:d.line((x-r+1,y-i-4,x-2,y-i-4),fill=IVORY if lit else "#bae4de")
    d.rectangle((x-r-3,y,x+r+3,y+2),fill=IVORY,outline=dark)


def steps(d,x,y,r,count,tone="grey"):
    mid,light,shade,ink,_=STONE[tone]
    b=y+count*4
    d.rectangle((x-r-3,y,x+r+2,b),fill=ink)
    for j in range(count):
        v=y+j*4
        for i,c in enumerate((light,mid,shade,ink)):
            d.line((x-r,v+i,x+r-1,v+i),fill=c)
    for u in (x-r-2,x+r):
        d.line((u,y,u,b),fill=mid,width=2)
        d.rectangle((u-2,b-5,u+3,b),fill=shade,outline=ink)
        d.line((u-1,b-4,u+2,b-4),fill=light)


def museum(p):
    d=ImageDraw.Draw(p)
    # The east wing reaches six cells farther south than the entrance.
    # Do not fill this whole L-shaped site with a rectangular hall.
    stone(p,4,64,193,130,"cream")
    hip(p,1,31,195,68,COLORS["slate"])
    for x in (18,38,98,118):
        lancet(d,x,114,6,26,"slate")
        window(p,x-5,76,10,9)
    stone(p,142,95,199,228,"sand")
    hip(p,139,69,202,100,COLORS["teal"],metal=True)
    # Glazed roof over the fossil gallery. Ground floor has no entry.
    d.rectangle((149,108,192,192),fill="#364e6a",outline="#654a47")
    for i in range(3):
        for j in range(5):
            glass(d,151+i*14,110+16*j,13,14)
    band(d,141,192,200,COLORS["teal"])
    for x in (155,169,183):window(p,x,203,9,12)
    stone(p,43,45,93,140,"cream")
    vault(p,68,51,29,28,"teal",True)
    d.rectangle((47,61,89,105),fill="#997557",outline=EDGE)
    d.rectangle((49,63,87,103),fill="#dfbb84",outline=IVORY)
    # Worked ammonite over the threshold.
    for v in range(170):
        t=.075*v
        u=round(68+.085*v*cos(t))
        z=round(82+.086*v*sin(t))
        d.ellipse((u-2,z-2,u+2,z+2),fill="#856353")
    for v in range(0,170,2):
        t=.075*v
        d.point((round(68+.085*v*cos(t)),round(81+.086*v*sin(t))),fill=IVORY)
    portal(p,68,139,r=11,h=25,style="teal")
    for x in (42,89):
        d.rectangle((x,71,x+5,137),fill="#dbb985",outline=POST)
        d.line((x+1,72,x+1,136),fill=IVORY)
    steps(d,68,140,12,2,"cream")


def school(p):
    d=ImageDraw.Draw(p)
    brickwork(p,(6,49,135,98),"#f1d9aa")
    hip(p,1,16,139,51,COLORS["rust"])
    for x in (13,33,53):
        window(p,x,66,14,15,flowers=True)
    d.rectangle((5,90,81,98),fill="#b56d53",outline=POST)
    d.line((6,91,80,91),fill="#ffdc9a")
    for x in (18,46):
        gable(p,x,48,12,COLORS["rust"],height=14)
    stone(p,77,36,129,104,"cream")
    hip(p,73,10,134,42,COLORS["rust"])
    gable(p,103,44,25,COLORS["rust"])
    watch(p,103,37,COLORS["rust"])
    portal(p,103,105,r=11,h=26,style="rust")
    # Open book over the school porch.
    panel(d,103,59,15,"rust")
    for s in (-1,1):
        d.polygon([(103,56),(103+s*7,54),(103+s*7,62),(103,63)],fill=IVORY,outline=SILL)
        d.line((103+s*2,57,103+s*5,56),fill=POST)
        d.line((103+s*2,60,103+s*5,59),fill=POST)


def memorial(p):
    d=ImageDraw.Draw(p)
    for j in range(4):
        y=42+j*30
        l=10-2*j
        stone(p,l,y,48-l,y+29,"grey")
        for x in (17,31):
            lancet(d,x,y+22,3,15,"slate",j==1)
        band(d,l-2,y,50-l,COLORS["slate"])
    spire(p,24,43,16,35,"slate")
    stone(p,2,133,45,166,"grey")
    hip(p,1,119,46,136,COLORS["slate"])
    portal(p,24,166,r=9,h=20,style="lilac")


def offices(p,name,w,h):
    d=ImageDraw.Draw(p)
    old=name=="watches"
    tower=name in ("terminal","studio","cylinder")
    color={"watches":"cream","studio":"grey","cylinder":"grey",
           "terminal":"teal","mill":"sand","wind_station":"red","furnace":"indigo"}[name]
    style={"watches":"teal","studio":"blue","cylinder":"slate",
           "terminal":"teal","mill":"rust","wind_station":"moss","furnace":"rust"}[name]
    base,top={"watches":(171,48),"studio":(202,73),"cylinder":(203,46),
              "terminal":(310,100),"mill":(108,42),"wind_station":(160,74),"furnace":(232,124)}[name]
    roof=COLORS[style]
    cx=w//2
    end=w-9
    stone(p,7,top,end,base,color)
    hip(p,2,top-31,end+5,top,roof,metal=True)
    if tower:
        # Set back the upper floors and return the edge piers in shadow.
        inset=18 if name!="cylinder" else 14
        for x in (7,w-19):
            stone(p,x,top,x+10,base,color)
        stone(p,inset,top-8,w-inset-1,base-2,color)
        band(d,inset-3,top-8,w-inset+2,roof)
    left=22 if tower else 12
    n=max(1,(w-2*left)//18)
    gap=(w-2*left)/n
    cutoff=base-(5 if name in ("cylinder","mill") else 30)
    floors=max(1,(cutoff-top-6)//20)
    for j in range(floors):
        y=top+6+round((cutoff-top-6)*j/floors)
        for i in range(n):
            x=round(left+gap*(i+.5))
            glass(d,x-6,y+3,13,13,lit=(j*11+i*7)%13==4)
        if j>0:band(d,left-3,y-3,w-left+2,roof,4)
    band(d,6,cutoff,w-7,roof)
    if old:
        for x in (22,119):vane(d,x,29)
        stone(p,53,30,91,123,color)
        hip(p,49,8,95,36,roof)
        gable(p,72,38,20,roof)
        d.ellipse((55,39,89,73),fill=IVORY,outline=POST)
        for i in range(12):
            x=round(72+14*cos(i*pi/6))
            y=round(56+14*sin(i*pi/6))
            d.rectangle((x-1,y-1,x+1,y+1),fill=POST)
        d.line((63,48,72,56,84,53),fill=EDGE,width=2)
        d.ellipse((70,54,74,58),fill=GOLD,outline=POST)
        for x in (62,81):lancet(d,x,115,5,28,style)
        for x in (40,104):
            portal(p,x,174,r=10,h=20,style=style,open_gate=False)
        glass(d,64,151,16,14)
    elif name=="studio":
        # Outside the broadcasting house the illuminated strip and aerial
        # remain visible when the main doors are above the camera.
        stone(p,33,33,109,126,"indigo")
        hip(p,30,17,112,45,roof,metal=True)
        for x in (42,101):
            d.line((x,8,x,31),fill=EDGE,width=3)
            for v in (9,15,21):d.line((x-6,v,x+6,v),fill=IVORY,width=2)
            d.rectangle((x-1,3,x+1,7),fill="#e55345")
        d.rectangle((35,51,107,108),fill="#485068",outline=EDGE)
        d.rounded_rectangle((40,55,102,103),radius=8,fill="#3b4658",outline="#e4d5b6",width=2)
        for i,c in enumerate(["#d47662","#e8b961","#88aa62","#558890","#776098"]):
            d.rectangle((46+i*10,60,55+i*10,94),fill=c)
        d.polygon([(65,66),(65,88),(83,77)],fill=IVORY,outline=EDGE)
        for i in range(8):
            d.rectangle((40+i*8,114,43+i*8,118),fill=GOLD if i%3==0 else "#ef896d")
        for x in (35,89):glass(d,x,183,17,12)
        portal(p,71,207,r=14,h=30,style=style,open_gate=False)
        panel(d,71,156,21,style)
        for j,c in enumerate(("#f3ce7a","#ea6c63","#d6f1d7")):
            d.ellipse((53+j*13,152,61+j*13,160),fill=c)
    elif name=="terminal":
        stone(p,34,50,122,190,"ice")
        hip(p,30,30,126,63,roof,metal=True)
        vault(p,77,63,41,37,"blue",True)
        d.line((77,3,77,20),fill=EDGE,width=2)
        d.ellipse((74,2,80,8),fill=GOLD,outline=EDGE)
        for x in (48,68,88):
            glass(d,x,73,17,109)
        for y in range(90,184,15):band(d,36,y,120,roof,4)
        for x in (30,49,114):glass(d,x,291,15,13)
        portal(p,85,313,r=12,h=27,style="blue")
        d.ellipse((66,241,104,279),fill="#466a99",outline=EDGE)
        d.ellipse((68,243,102,277),fill="#5fb2bf",outline=IVORY)
        d.ellipse((77,243,93,277),outline=IVORY)
        d.line((68,260,102,260),fill=IVORY)
        d.arc((61,248,109,270),350,175,fill=GOLD,width=2)
        star(d,105,266)
    elif name=="cylinder":
        vault(p,cx,35,21,26,"slate",True)
    elif name=="mill":
        for x in (19,51,81):
            d.rectangle((x-5,4,x+6,27),fill="#95584d",outline=EDGE)
            d.rectangle((x-6,3,x+7,10),fill="#a7967d",outline=EDGE)
            d.line((x-4,5,x+5,5),fill=IVORY)
            for i in (14,21):d.line((x-4,i,x+5,i),fill=POST)
    elif name=="wind_station":
        vault(p,cx,69,37,37,"aqua",True)
        for x in (17,92):
            d.line((x,14,x,63),fill=EDGE,width=4)
            d.rectangle((x-3,20,x+3,25),fill="#c95551",outline=POST)
            for i in range(29,57,7):d.line((x-3,i,x+3,i),fill=SILL,width=2)
            d.ellipse((x-3,10,x+3,16),fill=GOLD,outline=EDGE)
        for x in (18,81):glass(d,x,137,13,15)
        portal(p,cx,162,r=10,h=21,style="moss",open_gate=False)
        panel(d,cx,115,13,style)
        for i in range(3):
            a=i*2*pi/3
            d.polygon([(cx,115),(cx+round(9*cos(a)),115+round(7*sin(a))),
                       (cx+round(6*cos(a+.6)),115+round(7*sin(a+.6)))],fill=IVORY)
        d.ellipse((cx-1,114,cx+1,116),fill=GOLD)
    else:
        # Ironworks. All three thresholds use the same open rolling door.
        for x in (42,122,210):
            stone(p,x-23,43,x+23,134,"indigo")
            for y in (62,83,105):glass(d,x-17,y,35,14)
            spire(p,x,46,26,30,"slate")
            band(d,x-25,120,x+25,COLORS["rust"])
            for u in (x-16,x+16):d.line((u,52,u,119),fill=EDGE,width=2)
        for x in (19,48,174,204):glass(d,x,211,23,13,True)
        portal(p,122,235,r=26,h=29,style="rust")
        d.line((96,211,147,211),fill=GOLD,width=4)
        for x in range(98,145,7):d.line((x,209,x+4,213),fill=EDGE,width=2)


def reserve(p,back):
    """The observatory has a north and a south threshold. On the marsh
    side its stairs must point into the park at y=22, never into the trees."""
    d=ImageDraw.Draw(p)
    if back:
        for u in (12,76):
            stone(p,u,14,u+8,131,"cream")
        steps(d,48,20,17,5,"sand")
        d.rectangle((31,41,65,62),fill="#353b4b",outline=EDGE)
        band(d,30,41,66,COLORS["teal"],4)
        stone(p,9,105,93,130,"cream")
        for x in (15,34,53,72):glass(d,x,109,14,13)
        hip(p,4,61,98,101,COLORS["moss"])
        vault(p,51,85,27,37,"teal",True)
        return
    stone(p,6,64,97,119,"cream")
    hip(p,3,46,99,73,COLORS["moss"])
    vault(p,51,59,40,41,"teal",True)
    for x in (14,73):window(p,x,83,13,19)
    portal(p,48,119,r=16,h=27,style="moss")
    steps(d,48,119,17,3,"sand")
    # Telescope along the entrance parapet.
    d.line((43,78,56,72),fill=EDGE,width=5)
    d.line((43,77,56,71),fill=GOLD,width=2)
    d.line((54,69,57,75),fill=POST,width=3)
    d.line((44,85,49,75,54,85),fill=POST,width=2)


def headquarters(p,command):
    d=ImageDraw.Draw(p)
    x=120 if command else 57
    y=199 if command else 161
    color="indigo"
    if command:
        stone(p,19,93,221,189,"grey")
        hip(p,17,62,223,99,COLORS["slate"],True)
        # The left service walk and its pickup start just outside column 39.
        for u in (19,180):
            stone(p,u,54,u+41,192,"indigo")
            hip(p,u-3,26,u+44,60,COLORS["slate"],True)
            for v in (74,101,128,155):glass(d,u+7,v,28,17)
            for v in (66,92,119,146,173):band(d,u-1,v,u+42,COLORS["slate"])
            for a in (u+11,u+27):
                d.line((a,12,a,43),fill=EDGE,width=3)
                d.line((a,19,a,36),fill="#becbd8")
                d.rectangle((a-1,10,a+1,13),fill="#f46a55")
    radius=58 if command else 42
    stone(p,x-radius,y-128,x+radius,y-1,color)
    vault(p,x,y-126,radius-4,radius+5,"slate",True)
    for j in range(3):
        y0=y-115+25*j
        glass(d,x-radius+10,y0,2*radius-19,17)
        band(d,x-radius-1,y0+19,x+radius+1,COLORS["slate"])
    stone(p,x-17,y-135,x+17,y-68,"grey")
    band(d,x-20,y-137,x+20,COLORS["rye"])
    for a in (x-9,x,x+9):d.line((a,y-132,a,y-69),fill="#566276",width=3)
    d.ellipse((x-21,y-111,x+21,y-69),fill="#304561",outline=EDGE)
    d.ellipse((x-18,y-108,x+18,y-72),outline=GOLD)
    d.arc((x-24,y-100,x+24,y-81),165,356,fill=IVORY,width=2)
    d.arc((x-24,y-100,x+24,y-81),350,175,fill=GOLD,width=2)
    star(d,x,y-90)
    if command:
        stone(p,52,y-48,188,y-3,color)
        band(d,50,y-47,190,COLORS["rye"])
        for u in (96,144):lancet(d,u,y-9,4,23,"slate")
    else:
        for u in (x-30,x+30):lancet(d,u,y-9,5,26,"slate")
    for u in ([72,120,168] if command else [57]):
        portal(p,u,y,r=10,h=20,style="slate",open_gate=False)
        d.line((u-11,y-23,u+11,y-23),fill=GOLD)


def ceremonies(p,chapel):
    d=ImageDraw.Draw(p)
    cx=54 if chapel else 86
    y=122 if chapel else 160
    roof="blue" if chapel else "rose"
    color="ice" if chapel else "cream"
    if chapel:
        stone(p,5,48,102,114,color)
        hip(p,3,24,104,51,COLORS["blue"])
        vault(p,cx,43,36,29,"blue")
        for x in (16,92):
            stone(p,x-10,60,x+10,118,"grey")
            spire(p,x,61,12,31,"slate")
            lancet(d,x,109,5,33,"blue",True)
        stone(p,33,57,75,122,color)
        gable(p,cx,59,24,COLORS["slate"],height=23)
        for x in (28,80):lancet(d,x,106,3,29,"blue")
        d.ellipse((40,60,68,88),fill=IVORY,outline=POST)
        d.ellipse((42,62,66,86),fill="#5387ac",outline=EDGE)
        for i in range(8):
            a=i*pi/4
            x,y0=54+round(9*cos(a)),74+round(9*sin(a))
            d.line((54,74,x,y0),fill=GOLD,width=2)
        d.ellipse((50,70,58,78),fill=IVORY,outline=POST)
    else:
        stone(p,8,76,163,142,color)
        hip(p,3,42,168,88,COLORS[roof])
        for x in (16,142):
            vane(d,x,54)
        for x in (19,38,55,117,133,153):
            lancet(d,x,131,6,26,roof,True)
        stone(p,61,66,111,160,"cream")
        vault(p,cx,81,55,59,"rose",True)
        for x in (31,64,108,141):
            d.rectangle((x-2,88,x+2,140),fill=SILL,outline=POST)
            d.line((x-1,90,x-1,138),fill=IVORY)
            lamp(d,x,101)
        d.ellipse((68,91,104,127),fill="#cc6a7b",outline="#884459")
        d.ellipse((70,93,102,125),outline=IVORY)
        for u in (-8,0,8):
            bloom(d,cx+u,108+(3 if u else 0),"#fffab7" if not u else "#fc8d98")
        d.polygon([(cx-22,93),(cx+22,93),(cx+16,99),(cx-16,99)],fill=GOLD,outline=POST)
        vane(d,cx,25,"rose")
    portal(p,cx,y,r=10 if chapel else 12,h=22 if chapel else 18,style=roof,open_gate=chapel)


def temple(p):
    d=ImageDraw.Draw(p)
    stone(p,6,86,167,140,"ice")
    hip(p,1,51,172,88,COLORS["aqua"])
    stone(p,16,37,158,77,"grey")
    hip(p,12,13,162,42,COLORS["slate"])
    for x in range(28,152,25):
        lancet(d,x,70,7,15,"aqua")
    frost(d,6,89,165)
    for x in (14,31,48,111,128,145):
        d.rectangle((x-4,91,x+5,146),fill="#9ebccd",outline=EDGE)
        d.line((x-3,94,x-3,137),fill="#def3f4",width=3)
        d.line((x+3,94,x+3,137),fill="#7998b3",width=2)
        for y in (94,137):
            d.rectangle((x-6,y,x+7,y+8),fill="#a3bdd6",outline=EDGE)
            frost(d,x-7,y,x+8)
    gable(p,80,88,29,COLORS["slate"],wall="#d7e8ef",height=19)
    symbol(d,80,78,"ice",*COLORS["aqua"][:3])
    portal(p,80,134,r=15,h=31,style="slate")
    steps(d,80,134,17,3,"ice")


def summit(p):
    d=ImageDraw.Draw(p)
    stone(p,8,125,174,199,"grey")
    hip(p,5,93,178,126,COLORS["slate"])
    for x in (30,146):
        stone(p,x-17,79,x+17,198,"cream")
        spire(p,x,79,23,55,"rust")
        for y in (117,154,188):lancet(d,x,y,8,22,"slate",y==154)
        for y in (86,122,159):band(d,x-21,y,x+20,COLORS["slate"])
        vane(d,x,21,"rust")
    stone(p,50,87,126,207,"cream")
    for x in (54,122):
        stone(p,x-7,98,x+7,202,"grey")
        spire(p,x,100,10,31,"slate")
        lancet(d,x,176,4,45,"slate")
    hip(p,61,34,115,98,COLORS["rust"])
    gable(p,88,104,36,COLORS["rust"],height=35)
    for x in (69,107):
        lancet(d,x,154,4,41,"slate",True)
    d.ellipse((69,102,107,140),fill="#617b97",outline=EDGE)
    d.ellipse((71,104,105,138),outline=IVORY,width=2)
    for i in range(8):
        u,v=88+round(12*cos(i*pi/4)),121+round(12*sin(i*pi/4))
        d.ellipse((u-2,v-2,u+2,v+2),fill=GOLD,outline=POST)
    star(d,88,121)
    d.line((88,33,88,15),fill=EDGE,width=2)
    vane(d,88,22,"blue")
    band(d,49,193,128,COLORS["slate"])
    portal(p,88,205,r=13,h=34,style="slate")
    for x in (56,120):
        d.polygon([(x-5,117),(x+5,117),(x+5,159),(x,166),(x-5,159)],
                  fill="#b84845",outline=EDGE)
        d.line((x,154,x,162),fill=GOLD)
        star(d,x,128)


def lighthouse(p):
    d=ImageDraw.Draw(p)
    stone(p,7,136,92,181,"cream")
    hip(p,4,111,95,145,COLORS["teal"])
    for x in (16,72):window(p,x,156,14,15)
    for j in range(5):
        y=50+21*j
        radius=15+j*2
        stone(p,48-radius,y,48+radius,y+26,"red" if j%2 else "cream")
        d.rectangle((45,y+6,51,y+15),fill="#526787",outline=EDGE)
        d.line((46,y+14,49,y+14),fill=IVORY)
    d.rectangle((30,22,66,54),fill="#345067",outline=EDGE)
    glass(d,32,24,33,23,True)
    vault(p,48,25,17,21,"rust")
    for x in range(22,75,6):
        d.line((x,41,x,54),fill=EDGE,width=2)
    d.line((21,42,75,42),fill=EDGE)
    d.line((21,41,75,41),fill=IVORY)
    band(d,19,52,77,COLORS["slate"])
    portal(p,48,187,r=11,h=22,style="rust")


def shape(name,w,h):
    p=Image.new("RGBA",(w,h))
    if name=="school":school(p)
    elif name=="museum":museum(p)
    elif name=="memorial":memorial(p)
    elif name=="temple":temple(p)
    elif name=="summit":summit(p)
    elif name=="lighthouse":lighthouse(p)
    elif name.startswith("reserve_view"):reserve(p,name.endswith("_back"))
    elif name in ("contest","chapel"):ceremonies(p,name=="chapel")
    elif name in ("observatory","command"):headquarters(p,name=="command")
    else:offices(p,name,w,h)
    return p
