"""Street landmarks with the old three-by-two stone foundations.

The footprint and draw pivot are constant across all eight frames.
Water drops are ballistic. Only the bowl and the apron are solid.
"""
from math import sin,cos,pi
from PIL import Image,ImageDraw
from .tiles import speckle
from .bungalows import FOLDER,uri

# Bronze station clock, three bowls at the old quay, glass spire on
# the island, shell and lily cups throughout the ornamental gardens.
VENUES={
    "aquacorde":("bell",),
    "4":("lily",),
    "santalune":("rose",),
    "lumiose":("sun",),
    "lumiose_central":("prism",),
    "lumiose_north":("vase","vase","bell"),
    "lumiose_north_east":("clock",),
    "lumiose_south_west":("shell","bell"),
    "lumiose_plazas_north":("iris","prism","iris","vase"),
    "lumiose_plazas_south":("shell","rose","sun","rose","shell")}
PALETTE={
    "ivory":("#56485a","#978076","#cca680","#e2c49f","#fff2cd"),
    "jade":("#2e485d","#487176","#5a9997","#88c0a9","#cae8c8"),
    "bronze":("#4e4553","#965943","#c68654","#deab59","#fff5a6"),
    "blue":("#354366","#476594","#819cbf","#b8d1da","#f6f6e4"),
    "berry":("#5d4052","#a5545b","#d47873","#ee9e84","#ffdfa5"),
    "lilac":("#554769","#765d9c","#9072b5","#cba5da","#ffefb5")}
SURFACE=("#2c537e","#387faa","#59b6da","#95e1e6","#e4ffff")


def art(kind,t):
    im=Image.new("RGBA",(48,48))
    d=ImageDraw.Draw(im)
    x=24
    brass=PALETTE["bronze"]
    stone=PALETTE["ivory" if kind in ("vase","sun","rose","shell") else "blue"]
    tone=PALETTE[{"rose":"berry","iris":"lilac","lily":"jade","vase":"blue",
                  "prism":"blue","shell":"berry"}.get(kind,"bronze")]
    d.ellipse((1,24,47,47),fill="#6b6464")
    def ellipse(a,b,w,h,c,e=None):
        d.ellipse((a-w,b-h,a+w-1,b+h),fill=c,outline=e)
    def basin(w,y,h,k):
        # Stepped profile with highlight, shadow and a recessed pool.
        ellipse(x,y+4,w,h,k[1],k[0])
        ellipse(x,y+3,w-1,h,k[2],k[0])
        for a in range(x-w+3,x+w-3,6):
            v=round(h*(1-((a-x)/w)**2)**.5)
            d.line((a,y+v,a,y+v+3),fill=k[1])
        ellipse(x,y,w,h,k[3],k[0])
        d.arc((x-w+1,y-h+1,x+w-2,y+h-1),5,219,fill=k[4],width=2)
        ellipse(x,y-1,w-3,h-2,SURFACE[1],k[1])
        ellipse(x,y,w-4,h-3,SURFACE[2],SURFACE[1])
    basin(24,29,13,stone)
    for i in range(10):
        dy=4 if i%3 else 0
        r=(i+t)%7
        a=10+((i*17+2)%27)
        b=27+dy+i%3
        d.line((a-r//2,b,a+1,b),fill=SURFACE[3+(i%4==0)])
    def stem(y,palette):
        ellipse(x,29,9,4,palette[1],palette[0])
        ellipse(x,28,8,4,palette[3],palette[0])
        d.rectangle((x-4,y,x+3,28),fill=palette[2],outline=palette[0])
        d.line((x-2,y+1,x-2,27),fill=palette[4],width=2)
        d.line((x+2,y+1,x+2,27),fill=palette[1])
        for j in (y+2,25):
            d.rectangle((x-5,j,x+4,j+2),fill=palette[3],outline=palette[0])
    def arc(start,stop,rise,k):
        # Independent jets feed the same basin. Rotate the highlight
        # through paired streams rather than blinking both together.
        sx,sy=start; ex,ey=stop
        def pt(n):
            q=n/16
            return round(sx+(ex-sx)*q),round(sy+(ey-sy)*q-4*rise*q*(1-q))
        d.line([pt(i) for i in range(17)],fill=SURFACE[1],width=3)
        for i in range(16):
            a=(i+k-2*t)%8
            d.line((pt(i),pt(i+1)),fill=SURFACE[4 if a<2 else 2 if a in (3,4,5) else 3],width=1+(a==1))
        q=(k+t)%4
        color=SURFACE[4 if q<2 else 3]
        d.arc((ex-2-q,ey-1-q//2,ex+3+q,ey+2+q//2),5,179,fill=color)
        d.point((ex+q,ey-2-q),fill=color)
        d.point((ex-3,ey-3+q),fill=SURFACE[4])
    if kind in ("iris","rose","lily"):
        stem(15,PALETTE["jade"])
        for i in range(8):
            b=pi*i/4
            a=round(x+8*cos(b));j=round(14+5*sin(b))
            c=round(x+13*cos(b));z=round(14+9*sin(b))
            d.polygon([(x,15),(a+4*sin(b),j-4*cos(b)),(c,z),
                       (a-4*sin(b),j+4*cos(b))],fill=tone[2+(i%2)],outline=tone[0])
            d.line((a,j,c,z),fill=tone[4])
        ellipse(x,14,6,4,brass[3],brass[0])
        ellipse(x,13,3,2,brass[4])
        for side in (-1,1):
            arc((x+side*8,17),(x+side*15,30),7,side)
        arc((x,15),(x,35),3,0)
    elif kind in ("sun","clock","prism"):
        stem(11,brass)
        for side in (-1,1):
            arc((x+side*4,20),(x+side*15,32),10,side*2)
        if kind=="prism":
            for side in (0,-1,1):
                a=x+side*6
                b=21+abs(side)*2
                u=2+abs(side)*7
                d.polygon([(a,b),(a-5,u+7),(a,u),(a+5,u+7)],fill="#3a81a6",outline="#343a62")
                d.polygon([(a,b-3),(a-4,u+7),(a,u+2)],fill="#7dd7dc")
                d.line((a-3,u+7,a,u+2,a+3,u+7),fill="#d5fbff",width=2)
                d.line((a-3,u+7,a+3,u+7),fill="#9dbfec")
                if (side*3+t)%8<2:d.line((a-4,u+6,a+2,u+6),fill="#ffffff")
        else:
            if kind=="sun":
                for i in range(12):
                    a=pi*i/6
                    d.line((24,12,24+round(11*cos(a)),12+round(11*sin(a))),fill=brass[0],width=3)
                    d.line((24,12,24+round(10*cos(a)),12+round(10*sin(a))),fill=brass[3])
            ellipse(x,12,9,9,brass[3],brass[0])
            ellipse(x,12,7,7,brass[4],brass[1])
            if kind=="clock":
                for a,b in ((0,5),(0,-5),(4,0),(-5,0)):
                    d.point((x+a,12+b),fill=brass[1])
                d.line((x-4,10,x,12,x+3,8),fill=stone[0],width=2)
            else:
                ellipse(x,12,5,5,brass[2],brass[1])
                ellipse(x-1,11,4,3,brass[3])
                d.line((20,10,22,8,24,8),fill=brass[4])
    else:
        stem(12,stone)
        if kind=="vase":
            ellipse(x,15,9,9,tone[2],tone[0])
            ellipse(x-2,13,5,6,tone[3])
            d.arc((16,10,30,19),5,175,fill=brass[4],width=2)
            d.rectangle((17,5,30,8),fill=tone[3],outline=tone[0])
            d.line((18,6,28,6),fill=tone[4])
        elif kind=="shell":
            for n in (0,-1,1,-2,2):
                a=x+n*5;j=7+abs(n)*3
                ellipse(a,j,5,5,tone[3],tone[0])
                d.polygon([(a-4,j),(x-3,22),(x+3,22),(a+4,j)],fill=tone[3])
                d.line((a,j-3,x,20),fill=tone[4],width=2)
                d.line((a+2,j-1,x+1,21),fill=tone[1])
            ellipse(x,16,5,5,"#e5f9fc",tone[0])
            ellipse(x-1,14,2,1,"white")
        else:
            basin(14,15,6,tone)
            basin(8,6,4,tone)
            arc((x,6),(x+1,15),5,3)
        for side in (-1,1):
            arc((x+side*4,9 if kind=="vase" else 17),(x+side*14,30),8,side*3)
        arc((x,16),(x,35),4,1)
    return im


def create():
    for style in sorted(set(s for kinds in VENUES.values() for s in kinds)):
        for i in range(8):
            art(style,i).save(FOLDER/f"fount_{style}_{i}.png",optimize=True)


def fit(p):
    theme=VENUES.get(p.id[6:])
    if not theme:return
    bowls=[row for row in p.additions if row[0]=="fountain"]
    if len(theme)>1 and len(bowls)!=len(theme):raise ValueError((p.id,"fountains",len(bowls)))
    for i,row in enumerate(bowls):
        k=theme[i%len(theme)]
        _,x,y,anchor=row
        assert anchor==[24,48]
        frames=[uri(f"fount_{k}_{(phase+speckle(x,y,p.salt))%8}")for phase in range(8)]
        row[0]=frames[0]
        p.art.setdefault("prop_cycles",{})[row[0]]=frames
