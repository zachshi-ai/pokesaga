"""Original mountain league gates and balcony mosaics on a 16 px grid."""
from PIL import Image,ImageDraw
from .bungalows import FOLDER
from .tiles import speckle

INK="#32304d"
DEEP="#484264"
MID="#726285"
GRAY="#9b90a6"
SAND="#d9b888"
GOLD="#d99042"
METAL="#855747"
IVORY="#ffedc3"
LIGHT="#f8cc6d"
WALL="#e7ca9b"
SHADE="#a27764"
HUES={
    "shauntal":("#4f3b70","#946ab8","#d69afa"),
    "grimsley":("#5f3c56","#bf5168","#ff9d76"),
    "caitlin":("#345670","#529eb7","#9aebef"),
    "marshal":("#75453a","#dc8046","#ffe476"),
    "league":("#2c4a68","#4e82a1","#9ad5cf")
}


def cornice(d,l,r,y,shade=METAL):
    for n,color in enumerate([INK,IVORY,SAND,shade,INK]):
        a=1 if n in (0,4) else 0
        d.line((l+a,y+n,r-a,y+n),fill=color)
    for u in range(l+3,r-2,7):
        d.line((u,y+2,u,y+3),fill=shade)
        d.point((u+1,y+2),fill=LIGHT)


def pillar(d,u,y,h,slim=False):
    r=3 if slim else 5
    d.rectangle((u-r,y,u+r,y+h),fill=SHADE,outline=INK)
    d.rectangle((u-r+1,y+4,u+r-2,y+h-3),fill=WALL)
    d.line((u-r+1,y+3,u-r+1,y+h-4),fill=IVORY)
    for x in range(u-r+3,u+r-1,3):
        d.line((x,y+6,x,y+h-7),fill=SAND)
        d.line((x+1,y+6,x+1,y+h-7),fill=IVORY)
    for t in (y-2,y+h-2):cornice(d,u-r-2,u+r+2,t)
    d.line((u-r,y+3,u+r,y+3),fill=SHADE)
    d.line((u-r,y+h-3,u+r,y+h-3),fill=IVORY)


def arch(d,x,bottom,w,h,*,entry=False):
    left,right=x-w//2,x+w//2-1
    top=bottom-h
    for j,c in enumerate([INK,IVORY,SAND,METAL,DEEP,INK] if entry else [INK,SHADE,IVORY,INK]):
        a=left+j
        b=right-j
        r=w//2-j
        d.ellipse((a,top+j,b,top+j+2*r-1),fill=c)
        d.rectangle((a,top+j+r-1,b,bottom),fill=c)
    if entry:
        for t,c in enumerate(["#4c415d","#675574","#958391","#c9ad8b"]):
            y=bottom-12+t*3
            d.rectangle((left+6,y,right-6,y+2),fill=c)
            d.line((left+6,y,right-6,y),fill=SAND)
        for a in (left+2,right-2):
            d.line((a,top+w//2+2,a,bottom-2),fill=GOLD)
        d.polygon([(x-4,top-1),(x+3,top-1),(x+2,top+6),(x-3,top+6)],fill=LIGHT,outline=METAL)
        return
    d.rectangle((left+4,top+7,right-4,bottom-2),fill="#5486a4")
    d.line((left+4,top+10,left+7,top+7),fill="#93d9e2")
    d.line((x,top+4,x,bottom-1),fill=INK)
    d.line((left+3,top+14,right-3,top+14),fill=INK)
    cornice(d,left-1,right+1,bottom+1)


def pennant(d,u,t,h,theme):
    dark,mid,gem=HUES[theme]
    d.polygon([(u-5,t),(u+5,t),(u+5,t+h-6),(u,t+h),(u-5,t+h-6)],fill=dark,outline=INK)
    d.polygon([(u-3,t),(u+2,t),(u+2,t+h-7),(u,t+h-4),(u-3,t+h-7)],fill=mid)
    d.line((u-5,t+3,u+5,t+3),fill=GOLD)
    d.polygon([(u,t+6),(u+3,t+11),(u,t+16),(u-3,t+11)],fill=gem)
    d.line((u-7,t,u+7,t),fill=LIGHT)


def dome(d,u,y,r,theme):
    dark,mid,gem=HUES[theme]
    d.ellipse((u-r,y-2*r+6,u+r,y+6),fill=dark,outline=INK)
    d.ellipse((u-r+2,y-2*r+8,u+r-6,y+3),fill=mid,outline=gem)
    for shift in [-.8,-.4,0,.4,.8]:
        bend=round(r*shift)
        points=[(u,y-2*r+4),(u+bend//2,y-2*r+9),(u+bend,y-r),(u+bend,y)]
        d.line(points,fill=dark,width=3)
        d.line(points,fill=GOLD)
        d.line([(i-1,j)for i,j in points],fill=LIGHT)
    for t in (y-r+1,y-4):
        d.line((u-r+1,t,u+r-2,t),fill=INK,width=2)
        d.line((u-r+1,t,u+r-2,t),fill=SAND)
    d.rectangle((u-4,y-2*r+3,u+4,y-2*r+9),fill=GOLD,outline=INK)
    d.polygon([(u,y-2*r-6),(u+3,y-2*r+1),(u,y-2*r+5),(u-3,y-2*r+1)],fill=LIGHT,outline=METAL)
    d.point((u-1,y-2*r),fill=IVORY)
    cornice(d,u-r-3,u+r+3,y)


def doorway(theme):
    # A circular gem, a different crest and a matching pair of banners
    # distinguish the four branches even in the narrow phone viewport.
    im=Image.new("RGBA",(80,86))
    d=ImageDraw.Draw(im)
    dark,mid,gem=HUES[theme]
    d.ellipse((2,72,78,85),fill=(30,28,60,113))
    d.rectangle((6,28,73,81),fill=dark,outline=INK)
    d.rectangle((7,28,62,78),fill=mid)
    d.polygon([(2,29),(11,10),(68,10),(77,29)],fill=dark,outline=INK)
    for y in range(14,29,4):d.line((18-y//2,y,61+y//2,y),fill=mid)
    cornice(d,2,77,28)
    for a in (10,70):
        pillar(d,a,34,46)
        pennant(d,a+10 if a<40 else a-10,36,25,theme)
    arch(d,40,83,30,44,entry=True)
    d.polygon([(18,31),(40,5),(62,31)],fill=GOLD,outline=INK)
    d.polygon([(22,29),(40,8),(58,29)],fill=dark,outline=IVORY)
    d.ellipse((30,12,50,32),fill=mid,outline=METAL)
    d.ellipse((32,14,48,30),fill=dark,outline=LIGHT)
    if theme=="marshal":
        d.polygon([(35,24),(37,18),(39,20),(40,15),(45,23),(42,27),(38,27)],fill=gem)
    elif theme=="grimsley":
        d.polygon([(40,16),(44,21),(43,24),(40,23),(41,26),(38,26),(39,23),(36,24),(35,21)],fill=gem)
    elif theme=="shauntal":
        d.ellipse((35,17,45,27),fill=gem)
        d.ellipse((39,15,46,24),fill=dark)
    else:
        d.polygon([(40,16),(42,20),(46,22),(42,24),(40,28),(38,24),(34,22),(38,20)],fill=gem)
    return im


def summit():
    im=Image.new("RGBA",(240,194))
    d=ImageDraw.Draw(im)
    d.ellipse((0,168,239,193),fill=(51,44,69,104))
    d.rectangle((8,85,231,186),fill=SHADE,outline=INK)
    d.rectangle((9,85,230,175),fill=WALL)
    for j in range(88,175,6):
        d.line((10,j,229,j),fill=SAND)
        for x in range(12+((j//6)%2)*7,230,14):d.line((x,j,x,j+5),fill=SAND)
    # Two side towers, each with an open gallery and tall nave windows.
    for u in (39,201):
        dome(d,u,91,26,"league")
        for x in (u-23,u+23):
            pillar(d,x,97,84)
        for x in (u-9,u+9):arch(d,x,169,15,45)
        for x in (u-12,u,u+12):
            d.rounded_rectangle((x-4,100,x+4,112),radius=4,fill=DEEP,outline=METAL)
            d.line((x-2,103,x-2,108),fill=LIGHT,width=2)
        cornice(d,u-26,u+26,115)
        cornice(d,u-29,u+29,182)
    d.rectangle((71,66,169,189),fill=SHADE,outline=INK)
    d.rectangle((72,66,165,189),fill=MID)
    dome(d,120,86,39,"league")
    for u in (74,166):
        d.rectangle((u-6,60,u+6,117),fill=GOLD,outline=INK)
        dome(d,u,76,9,"league")
        d.line((u-3,82,u-3,116),fill=IVORY,width=2)
    for i in range(6):
        u=85+14*i
        d.rectangle((u-4,93,u+4,112),fill=DEEP,outline=INK)
        d.line((u-1,95,u-1,107),fill=LIGHT,width=2)
    cornice(d,61,179,112)
    for u in (70,89,151,170):
        pillar(d,u,119,66)
    for u in (79,160):
        pennant(d,u,121,36,"league")
    arch(d,120,192,42,61,entry=True)
    d.polygon([(75,117),(120,82),(165,117)],fill=GOLD,outline=INK)
    d.polygon([(81,115),(120,86),(159,115)],fill=DEEP,outline=IVORY)
    for x in range(90,152,7):d.line((x,114,x,112-((31-abs(x-120))//4)),fill=LIGHT)
    d.ellipse((105,91,135,121),fill=INK,outline=GOLD,width=2)
    for i,j,k in [(-6,0,"shauntal"),(0,-6,"grimsley"),(6,0,"marshal"),(0,6,"caitlin")]:
        u,v=120+i,106+j
        d.polygon([(u-4,v),(u,v-4),(u+4,v),(u,v+4)],fill=HUES[k][2],outline=IVORY)
    return im


def create():
    summit().save(FOLDER/"town_summit.png")
    for theme in ("shauntal","grimsley","caitlin","marshal"):
        doorway(theme).save(FOLDER/("town_gate_"+theme+".png"))
