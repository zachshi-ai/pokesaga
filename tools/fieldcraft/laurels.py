"""The six League galleries and their approaches. The north gate,
southern step and every dialogue lane retain the campaign coordinates.
"""
from PIL import ImageDraw
from .interiors import hall,indoor,layout
from .armatures import rim
from .plan import cells
from .gymnasia import sign_exit
from .vaults import jewel
from .tiles import speckle

PREFIX="pokemon_league_"
MEMBERS=("aaron","bertha","flint","lucian","champion")
FAME=PREFIX+"hall_of_fame"
PARADE=PREFIX+"hallway_to_hall_of_fame"
ROOMS={PREFIX+v+"_room":i for i,v in enumerate(MEMBERS)}
LIFTS={PREFIX+"elevator_to_"+v+"_room":i for i,v in enumerate(MEMBERS)}
NIGHT="#101934";PIT="#1c2648";SHADE="#25395b";WALL="#425778"
STEEL="#6885a1";SLATE="#8faab3";MIST="#c0d4cb";IVORY="#fff4d5"
BRONZE="#89503b";BRASS="#c28445";SUN="#ffd983";HONEY="#ffeeab"
BANDS=[("#164346","#2b705e","#65ac76","#c0e586"),
       ("#583b40","#925540","#c68555","#ffd47e"),
       ("#59263f","#a23839","#e66737","#ffbd45"),
       ("#382550","#624381","#956fc1","#e7a4ff"),
       ("#183458","#24577c","#408eab","#81e0db"),
       ("#48273c","#8a3951","#c25457","#ff9470")]


def landings(k,m):
    k=k.removeprefix("sinnoh_")
    if k in LIFTS:
        end=23 if LIFTS[k]==4 else 15
        ground=[(4,2),(1,3,7,4),(3,5,5,end-3),(1,end-2,7,end-1),(4,end)]
        m["platinum_lift"]={"center":[4,(end+2)//2],"stops":[5,end-3],"accent":BANDS[LIFTS[k]][1]}
        layout(m,ground,spawn=(4,end-1))
    elif k in ROOMS:
        if k.endswith("champion_room"):
            layout(m,[(8,2),(7,3,9,17),(6,6,10,10),(5,7,11,9),(8,18)],spawn=(8,17))
        else:
            ground=[(8,2),(4,3,12,10),(3,4,13,9),(2,5,14,8),(7,11,9,11)]
            layout(m,ground,desks=("LOCALID_ENTRANCE_DOOR",),spawn=(8,10))
    elif k==PARADE:
        layout(m,[(5,2),(3,3,7,22),(2,5,8,7),(2,19,8,21),(5,23)],spawn=(5,21))
    elif k==FAME:
        layout(m,[(5,3,11,14),(3,4,13,13),(1,6,15,11),(8,15)],
               [(8,3,8,4),(3,6,3,7),(13,6,13,7),(3,11,3,12),(13,11,13,12)],spawn=(8,14))
    else:raise ValueError(k)


def pillar(d,u,v,palette):
    dark,mid,bright,high=palette
    d.ellipse((u-11,v-5,u+11,v+4),fill=NIGHT)
    for j in (0,4,23,27):
        w=9 if j in (0,27)else 7
        d.rectangle((u-w,v-j-5,u+w,v-j),fill=BRASS,outline=NIGHT)
        d.line((u-w+1,v-j-4,u+w-1,v-j-4),fill=SUN)
        d.line((u-w+2,v-j-1,u+w-2,v-j-1),fill=BRONZE)
    d.rectangle((u-6,v-24,u+6,v-9),fill=mid,outline=NIGHT)
    for x,c in ((-4,bright),(-3,high),(0,bright),(4,dark)):
        d.line((u+x,v-23,u+x,v-10),fill=c)
    jewel(d,u,v-27,high)


def crest(d,u,v,n,lit=True):
    dark,c,fill,hi=BANDS[n]
    if not lit:dark,c,fill,hi=PIT,SHADE,WALL,STEEL
    d.regular_polygon((u,v,11),8,fill=dark,outline=BRASS if lit else NIGHT)
    d.regular_polygon((u,v,9),8,fill=c,outline=SUN if lit else WALL)
    if n==0:
        for i in (-1,1):
            d.ellipse((u+i*4-3,v-5,u+i*4+3,v+2),fill=hi,outline=dark)
            d.ellipse((u+i*3-2,v+1,u+i*3+2,v+5),fill=fill,outline=dark)
        d.line((u,v-4,u,v+5),fill=dark,width=2)
    if n==1:
        d.polygon([(u-7,v+4),(u-2,v-5),(u+5,v-2),(u+7,v+4)],fill=hi,outline=dark)
        d.line((u-2,v-4,u+1,v+3,u+5,v-1),fill=fill,width=2)
    if n==2:
        d.polygon([(u-5,v+2),(u-4,v-4),(u-2,v-2),(u+1,v-7),(u+6,v+2),(u+2,v+6),(u-3,v+5)],fill=hi,outline=dark)
        d.polygon([(u-2,v+3),(u,v-1),(u+2,v+3),(u,v+5)],fill=fill)
    if n==3:
        d.arc((u-6,v-6,u+6,v+6),130,458,fill=hi,width=2)
        d.arc((u-3,v-3,u+3,v+3),0,258,fill=hi,width=2)
    if n>=4:
        d.polygon([(u-6,v),(u,v-7),(u+6,v),(u,v+7)],fill=hi,outline=dark)
        d.polygon([(u-3,v),(u,v+5),(u+3,v)],fill=fill)


def arch(d,x,n):
    u=x*16+8;v=32
    dark,c,fill,hi=BANDS[n]
    d.rounded_rectangle((u-17,v-23,u+16,v+15),11,fill=BRASS,outline=NIGHT,width=2)
    d.rounded_rectangle((u-14,v-20,u+13,v+11),9,fill=fill,outline=HONEY)
    d.rounded_rectangle((u-10,v-16,u+9,v+11),6,fill=NIGHT,outline=dark,width=2)
    d.rectangle((u-9,v,u+8,v+15),fill=PIT)
    d.line((u-8,v+14,u+7,v+14),fill=hi)
    d.line((u-5,v+10,u,v+6,u+4,v+10),fill=SUN,width=2)
    crest(d,u,v-17,n)
    for i in (u-14,u+13):
        d.rectangle((i-3,v-4,i+3,v+15),fill=c,outline=dark)
        d.line((i-1,v-3,i-1,v+14),fill=fill)
        d.line((i-2,v+10,i+2,v+10),fill=SUN,width=2)


def marble(d,zone,palette):
    dark,c,hi,light=palette
    for x,y in sorted(zone):
        u=x*16;v=y*16
        d.rectangle((u,v,u+15,v+15),fill=SLATE,outline="#7f96a6")
        d.line((u+1,v+14,u+1,v+1,u+14,v+1),fill=MIST)
        if speckle(x,y,32)%5==1:
            d.line((u+4,v+8,u+8,v+4),fill="#a3b8bd")
            d.line((u+6,v+10,u+11,v+5),fill="#a3b8bd")
        if (x,y+1)not in zone:
            d.rectangle((u,v+16,u+15,v+20),fill=dark,outline=NIGHT)
            d.line((u+1,v+17,u+14,v+17),fill=hi)
    for x,y in sorted(zone):rim(d,x,y,zone,dark,SUN)


def walk(m):
    return {(x,y)for y,row in enumerate(m["physics"]["collision"])for x,b in enumerate(row)if not b}


def runner(d,x,top,btm,n,width=11):
    u=x*16+8;v=top*16;b=(btm+1)*16-1
    dark,c,fill,hi=BANDS[n]
    d.rectangle((u-width,v,u+width-1,b),fill=c,outline=dark)
    for a in (u-width+2,u+width-3):
        d.line((a,v+1,a,b-1),fill=SUN,width=2)
        for j in range(v+4,b,7):d.line((a,j,a+1,j),fill=BRASS)
    for y in range(v+9,b-5,16):
        d.line((u-4,y,u,y-3,u+4,y),fill=fill,width=2)


def starfield(pic,l,t,r,b):
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,pic.width-1,pic.height-1),fill=NIGHT)
    d.rounded_rectangle((l,t,r,b),11,fill=PIT,outline=SHADE,width=2)
    for y in range(t+6,b-3,9):
        for x in range(l+8,r-9,13):
            z=speckle(x,y,76)
            if z%7:continue
            u=x+z%10
            d.point((u,y),fill=STEEL)
            if z%3==2:d.line((u-1,y,u+1,y),fill=MIST);d.line((u,y-1,u,y+1),fill=MIST)
    return d

def rail(d,u,v,b,c):
    d.rectangle((u-4,v,u+4,b),fill=SHADE,outline=NIGHT)
    d.line((u-2,v,u-2,b),fill=STEEL)
    d.line((u+1,v,u+1,b),fill=BRASS)
    for y in range(v+10,b,22):
        d.rectangle((u-5,y-4,u+5,y+4),fill=WALL,outline=NIGHT)
        d.line((u-3,y-2,u+3,y-2),fill=STEEL)
        d.line((u-1,y,u+1,y),fill=c,width=2)


def well(pic,p,n):
    end=23 if n==4 else 15
    band=BANDS[n]
    d=starfield(pic,3,5,140,end*16+20)
    for a in (42,102):rail(d,a,78,(end-2)*16,band[3])
    for y in range(90,(end-2)*16-3,27):
        d.line((51,y,72,y-7,93,y),fill=SHADE,width=3)
        d.line((53,y-2,72,y-8,91,y-2),fill=WALL)
    for i in range(5):
        u=19 if i%2==0 else 125;v=98+i*22
        if n==4:v+=i*26
        crest(d,u,v,i,i<=n)
    pads=walk(p.data)-cells(3,5,5,end-3)
    marble(d,pads,band)
    for y in (3,end-2):
        for x in (1,2,6,7):
            u=x*16;v=y*16
            d.rectangle((u+4,v+5,u+11,v+9),fill=band[0],outline=NIGHT)
            d.line((u+5,v+7,u+10,v+7),fill=band[3])
        runner(d,4,y,y+1,n,15)
    for y in (4,end-2):
        v=y*16+(13 if y==4 else 0)
        d.line((49,v,94,v),fill=band[2],width=3)
        for u in range(51,94,8):d.line((u,v,u+2,v),fill=SUN)
    arch(d,4,n)
    sign_exit(d,4,end,band[0])


def abutment(d,u,v,n):
    dark,c,hi,glint=BANDS[n]
    d.ellipse((u-12,v-4,u+12,v+4),fill=NIGHT)
    d.rectangle((u-8,v-11,u+8,v+2),fill=c,outline=NIGHT)
    d.line((u-5,v-8,u+4,v-8),fill=glint,width=2)
    d.line((u-5,v-3,u+4,v-3),fill=BRASS)
    if n==0:
        for i,j in ((-6,-15),(6,-15),(0,-22),(0,-14)):
            a=u+i;b=v+j
            d.ellipse((a-6,b-7,a+6,b+5),fill=c,outline=dark)
            d.arc((a-5,b-6,a+5,b+2),195,314,fill=glint,width=2)
            d.line((a-3,b,a+2,b-4),fill=hi,width=2)
    elif n==1:
        for i,j in ((-5,-19),(4,-22),(0,-15)):
            a=u+i;b=v+j
            d.polygon(((a-7,b+3),(a-5,b-5),(a+3,b-7),(a+6,b),(a+6,b+4)),fill=c,outline=dark)
            d.line((a-4,b-4,a+2,b-6,a+4,b-2),fill=glint,width=2)
            d.line((a-5,b,a,b+2,a+5,b+1),fill=hi,width=2)
    elif n==2:
        d.polygon(((u-7,v-16),(u-6,v-25),(u-3,v-22),(u+2,v-33),(u+8,v-16),
                   (u+4,v-11),(u-3,v-11)),fill=hi,outline=dark)
        d.polygon(((u-4,v-16),(u+1,v-23),(u+4,v-16),(u,v-11)),fill=glint)
        d.line((u-8,v-11,u+8,v-11),fill=SUN,width=2)
    else:
        for r,colour in ((10,dark),(9,c),(7,hi),(5,glint)):
            d.ellipse((u-r,v-21-r,u+r,v-21+r),fill=colour)
        d.arc((u-14,v-26,u+14,v-15),0,200,fill=HONEY,width=2)
        d.rectangle((u-4,v-26,u-2,v-24),fill=IVORY)


def rosette(d,u,v,r,n):
    dark,c,hi,glint=BANDS[n]
    for w,col in ((r,NIGHT),(r-2,BRASS),(r-4,HONEY),(r-5,dark),(r-8,hi),(r-10,c)):
        d.ellipse((u-w,v-w,u+w,v+w),fill=col)
    for j in range(0,360,45):
        d.arc((u-r+7,v-r+7,u+r-7,v+r-7),j+8,j+36,fill=glint,width=2)
    d.line((u-r+6,v,u+r-6,v),fill=dark,width=4)
    d.line((u-r+7,v,u+r-7,v),fill=hi,width=2)
    crest(d,u,v,n)


def chamber(pic,p,n):
    d=starfield(pic,6,5,265,206)
    band=BANDS[n]
    for a in (22,249):
        rail(d,a,38,168,band[3])
    for u in (61,94,178,211):
        d.rectangle((u-9,8,u+9,38),fill=band[0],outline=NIGHT)
        d.line((u,10,u,35),fill=band[1],width=13)
        d.polygon(((u-8,38),(u,44),(u+8,38)),fill=BRASS)
        crest(d,u,24,n)
    marble(d,walk(p.data),band)
    runner(d,8,3,10,n,15)
    for u in (54,216):
        for j in range(4):
            d.rectangle((u,85+j*13,u+3,91+j*13),fill=band[2],outline=band[0])
    rosette(d,136,116,35,n)
    for u,v in ((37,60),(234,60),(38,169),(233,169)):
        abutment(d,u,v,n)
    arch(d,8,n)
    sign_exit(d,8,11,band[1],2)


def summit(pic,p):
    d=starfield(pic,11,5,260,313)
    band=BANDS[4]
    for u in (33,57,215,239):rail(d,u,39,286,band[3])
    for i in range(4):
        for u in (75,197):
            y=272-i*35
            pillar(d,u,y,band)
            crest(d,u,y-25,i)
    for u in (76,196):pillar(d,u,69,band)
    marble(d,walk(p.data),band)
    runner(d,8,3,17,4,17)
    rosette(d,136,134,37,4)
    for i in (0,1):
        for j in (4,9):
            crest(d,40+192*i,16*j,3 if i else 1)
    arch(d,8,4)
    sign_exit(d,8,18,band[1],2)


def procession(pic,p):
    d=starfield(pic,4,4,171,392)
    marble(d,walk(p.data),BANDS[5])
    runner(d,5,3,22,5,18)
    for j,n in enumerate((4,3,2,1,0)):
        y=j*37+144
        for u in (30,146):
            pillar(d,u,y,BANDS[n])
            crest(d,u,y-25,n)
    for u in (20,156):
        for v in (107,333):abutment(d,u,v,5)
    arch(d,5,5)
    sign_exit(d,5,23,BANDS[5][1],2)


def record(pic,p):
    d=starfield(pic,3,4,267,260)
    marble(d,walk(p.data),BANDS[5])
    runner(d,8,6,14,5,18)
    rosette(d,136,158,40,5)
    for k,v in enumerate((107,192)):
        for i,u in enumerate((56,216)):
            pillar(d,u,v+7,BANDS[2*k+i])
            crest(d,u,v-19,2*k+i)
    # Six crystal stations on each side of the central reader for a party
    # of up to twelve. The reader is usable from the painted gold sill.
    for u in (104,168):
        d.rectangle((u-22,20,u+22,46),fill=SHADE,outline=BRASS)
        for j in range(6):
            a=u-17+j*7
            d.rounded_rectangle((a-2,23,a+2,43),1,fill=NIGHT)
            d.rectangle((a-1,26+j%3*2,a+1,40),fill=BANDS[j][2])
            d.line((a-1,28+j%3*2,a-1,36),fill=IVORY)
    d.rounded_rectangle((125,22,146,78),4,fill=STEEL,outline=NIGHT,width=2)
    d.rectangle((128,24,143,48),fill=NIGHT,outline=IVORY)
    crest(d,136,35,4)
    d.rectangle((128,54,143,65),fill=PIT,outline=SUN)
    d.line((131,58,140,58),fill=BANDS[0][3],width=2)
    d.line((130,72,141,72),fill=SUN,width=2)
    sign_exit(d,8,15,BANDS[5][1],2)


@hall(" ".join([*ROOMS,*LIFTS,FAME,PARADE]),survey=landings)
def league(p):
    key=p.id.removeprefix("sinnoh_")
    if key in LIFTS:
        n=LIFTS[key];b=23 if n==4 else 15
        indoor(p,box=(0,0,144,b*16+24))
        p.linking([(4,b-1),(4,3),(4,2),(4,b-1)])
        p.depth.append(lambda pic:well(pic,p,n))
    elif key==PARADE:
        indoor(p,box=(0,0,176,400))
        p.linking([(5,21),(5,6),(5,2),(5,21)])
        p.depth.append(lambda pic:procession(pic,p))
    elif key==FAME:
        indoor(p,box=(0,0,272,265))
        p.linking([(8,14),(8,7),(8,5),(10,5),(12,7),(12,13),(4,13),(4,5),(8,14)])
        p.depth.append(lambda pic:record(pic,p))
    elif ROOMS[key]==4:
        indoor(p,box=(0,0,272,320))
        p.linking([(8,17),(8,14),(8,12),(9,11),(8,8),(8,2),(8,8),(7,11),(8,17)])
        p.depth.append(lambda pic:summit(pic,p))
    else:
        indoor(p,box=(0,0,272,214))
        p.linking([(8,10),(8,6),(4,4),(8,3),(12,4),(11,9),(8,10)])
        p.depth.append(lambda pic:chamber(pic,p,ROOMS[key]))
