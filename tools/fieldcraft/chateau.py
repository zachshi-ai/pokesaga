"""Old Chateau. Each bedroom has its own collision and exit. Adjacent
rooms, seen through the cutaway, reuse the exact same furnishings."""
from PIL import Image,ImageDraw
import numpy as np

from .native import street
from .tiles import speckle,surface
from .caverns import tracks,exclude_void
from .karst import snug
from .habitation import wood,table,cabinet,sofa,console,carpet,clock,leaf,INK

NIGHT="#181727"
OAK="#583c43"
DUST="#957054"
ROSE="#92475b"
TRIM="#eac077"
SEAM="#372940"
THEME=("#907075",OAK,ROSE,"#daa36a","teak")
MIST=("#767485","#463753","#536382","#83adb1","teak")

BEDS=["old_chateau_back_"+k+"_room" for k in ["west","middle_west","middle","middle_east","east"]]
CENTERS=(4,11,19,27,34)
LOCAL=(4,11,12,13,10)
WINGS="old_chateau old_chateau_side_rooms old_chateau_dining_area old_chateau_corridor"


def survey(key,d):
    name=key.removeprefix("sinnoh_")
    # Matrix neighbours have a second event record in the viewing room.
    # Keep it solely as scenery, sharing the pickup flag with the real one.
    visible=[]
    glimpses=[]
    props=d.get("platinum_glimpses",[])+d["npcs"]
    for n in props:
        kind=n["local_id"]
        if kind in ("LOCALID_OLD_MAN","LOCALID_TWIN") or (name in (BEDS[1],BEDS[3]) and kind.startswith("LOCALID_ITEM_")):
            glimpses.append(n)
        else:visible.append(n)
    d["npcs"]=visible
    if glimpses:d["platinum_glimpses"]=glimpses
    if glimpses:
        d["platinum_atmosphere"]={"peek":bool(glimpses)}
        if name==BEDS[1]:d["platinum_atmosphere"]["screen"]=[180,37,24,13]
        if name==BEDS[3]:d["platinum_atmosphere"]["eyes"]=[216,35]
    if name=="old_chateau":
        d["spawn"]=[9,14]
        block=np.zeros((32,32),int)
        block[5,9]=2  # upper balcony doesn't drop into dining-room door
        d["physics"]["dirblock"]=block.tolist()
    exclude_void(d,single=True)


def timber(pic,left,top,right,bottom):
    d=ImageDraw.Draw(pic)
    a,b=16*left,16*top;r=(right+1)*16-1;v=(bottom+1)*16-1
    d.rectangle((a-8,b-32,r+8,v+7),fill=SEAM,outline="#0d1323",width=2)
    d.rectangle((a,b-27,r,b-3),fill="#796075",outline=OAK)
    for x in range(a,r,8):
        d.line((x,b-26,x,b-11),fill="#947388")
        d.polygon([(x+2,b-20),(x+4,b-23),(x+6,b-20),(x+4,b-17)],fill="#69526a")
    d.rectangle((a,b-10,r,b-1),fill=OAK,outline=SEAM)
    for x in range(a,r,16):
        d.rectangle((x+1,b-9,x+14,b-4),outline=DUST)
    d.line((a,b-29,r,b-29),fill=DUST,width=2)
    d.line((a,b-3,r,b-3),fill="#b48660")
    for x in (a-6,r+2):
        d.rectangle((x,b-27,x+4,v+1),fill=OAK,outline=SEAM)
        d.line((x+1,b-25,x+1,v),fill="#956849")
    d.line((a,v+3,r,v+3),fill=DUST,width=2)
    for y in range(top,bottom+1):
        for x in range(left,right+1):
            pic.paste(surface("teak",speckle(x,y,256)%8),(16*x,16*y))
    return d


def moon(d,x,y,w=2):
    u=16*x+2;v=16*y-27;a=u+16*w-5
    d.rounded_rectangle((u-1,v-1,a+1,v+19),4,fill=SEAM,outline=DUST)
    d.rectangle((u+3,v+2,a-3,v+16),fill="#43547a")
    for i in range(u+6,a-7,7):d.line((i,v+14,i+6,v+6),fill="#6684a5",width=2)
    for i in range(u+9,a-3,9):d.line((i,v+1,i,v+17),fill=OAK,width=2)
    d.line((u+3,v+8,a-3,v+8),fill=OAK)
    for i,s in ((u,1),(a,-1)):
        d.polygon([(i,v),(i+s*7,v),(i+s*6,v+6),(i+s*3,v+10),(i+s*5,v+18),(i,v+18)],fill=ROSE,outline=OAK)
        d.line((i,v+11,i+s*4,v+11),fill=TRIM)
    d.line((u,v+18,a,v+18),fill=DUST,width=2)


def candle(d,u,v):
    d.ellipse((u-4,v-1,u+4,v+1),fill=OAK,outline=INK)
    d.rectangle((u-2,v-7,u+2,v-1),fill="#f5d593",outline=SEAM)
    d.polygon([(u,v-14),(u+2,v-10),(u,v-7),(u-2,v-10)],fill="#ff8745")
    d.line((u,v-11,u,v-9),fill="#fff1ae")


def hearth(d,x,y,wide=2):
    u=x*16;v=y*16+14;a=u+16*wide-1
    d.rectangle((u,v-21,a,v),fill="#88655b",outline=INK)
    for j in range(3):
        d.line((u+1,v-6*j-3,a-1,v-6*j-3),fill=OAK)
        for i in range(u+6+5*(j%2),a,11):d.line((i,v-6*j-3,i,v-6*j-8),fill=OAK)
    d.rounded_rectangle((u+6,v-15,a-6,v),3,fill=NIGHT,outline=SEAM)
    for i in range(u+8,a-6,4):d.ellipse((i,v-3,i+4,v),fill="#685459")
    wood(d,u-2,v-24,a+2,v-18,DUST)
    candle(d,u+4,v-24)


def web(d,u,v,s=1):
    for i in (4,8,12):
        d.line([(u+s*i,v),(u+s*(i-2),v+2),(u+s*(i-3),v+i-3),(u+s*2,v+i-2),(u,v+i)],fill="#b9a59e")
    d.line((u,v,u+14*s,v+13),fill="#c3b7ab")


def passage(d,x,y,face):
    u=x*16;v=y*16
    dx,dy={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}[face]
    if face=="up":
        d.rectangle((u-5,v-14,u+20,v+14),fill=OAK,outline=SEAM)
        d.rectangle((u-2,v-10,u+17,v+15),fill=NIGHT,outline=INK)
        d.line((u-4,v-13,u+18,v-13),fill=TRIM)
        for s in (-5,17):d.rectangle((u+s,v-2,u+s+3,v+13),fill=DUST,outline=SEAM)
    elif face=="down":
        d.rectangle((u-3,v+4,u+18,v+24),fill=NIGHT)
    else:
        l=u-10 if dx<0 else u+8
        d.rectangle((l,v-2,l+16,v+16),fill=NIGHT)
        for a in (-4,15):d.rectangle((l,v+a,l+15,v+a+3),fill=OAK,outline=INK)
    d.rectangle((u,v+1,u+15,v+14),fill="#733e52",outline=SEAM)
    for j,c in ((1,INK),(0,TRIM)):
        d.line([(u+8+dx*a-dy*b,v+8+dy*a+dx*b+j)for a,b in ((-2,-4),(2,0),(-2,4))],fill=c,width=2)


def portrait(d,x):
    u=x*16+8;v=3*16
    d.rectangle((u-12,v-23,u+12,v+5),fill=DUST,outline=SEAM)
    d.rectangle((u-10,v-21,u+10,v+3),fill="#392d46",outline=TRIM)
    d.ellipse((u-6,v-18,u+6,v-5),fill="#53405c")
    d.polygon([(u-8,v+1),(u-5,v-6),(u,v-3),(u+5,v-6),(u+8,v+1)],fill="#251f34")
    d.line((u-4,v-14,u-1,v-13),fill=NIGHT,width=2)
    d.line((u+1,v-13,u+4,v-14),fill=NIGHT,width=2)
    wood(d,u-8,v+6,u+8,v+13,DUST)


def bedroom(pic,index,x,adjacent):
    l=x-(2,3,4,2,2)[index];r=x+(2,2,4,3,3)[index]
    d=timber(pic,l,3,r,7)
    if index==0:
        cabinet(d,x-2,3,3,4)
        cabinet(d,x-2,5,1,18)
        cabinet(d,x-2,7,1,7)
        carpet(d,(x,4,x+2,6),MIST,2)
    elif index==1:
        sofa(d,x-3,3,1,THEME)
        console(d,x,3,2,"tv")
        d.rectangle((x*16+4,37,x*16+27,49),fill="#93adc2",outline=INK)
        carpet(d,(x-1,4,x+1,6),MIST,1)
        table(d,x-2,6,x-2,6,1)
        candle(d,(x-2)*16+8,99)
    elif index==2:
        carpet(d,(x-2,4,x+2,6),THEME,3)
        moon(d,x-1,3,3)
        for i in (-2,2):
            table(d,x+i,3,x+i,3,1)
            candle(d,(x+i)*16+8,52)
            table(d,x+i,5,x+i,5,2)
        for i in (-4,4):cabinet(d,x+i,3,1,70+i)
        leaf(d,x-4,7)
    elif index==3:
        portrait(d,x)
        cabinet(d,x+2,3,1,63)
        table(d,x+2,5,x+2,5,3)
        carpet(d,(x-2,4,x+1,6),MIST,1)
        leaf(d,x+3,7)
    else:
        moon(d,x+1,3)
        carpet(d,(x-1,4,x+2,6),THEME,2)
        clock(d,(x-1)*16+4,31)
    web(d,l*16,20)
    if adjacent:
        dim=Image.new("RGBA",(16*(r-l+1),112),(24,23,41,88))
        pic.alpha_composite(dim,(l*16,16))
    else:passage(d,x,7,"down")


def rail(d,u,t,r):
    for i in range(u+2,r-1,6):
        d.rectangle((i,t+2,i+2,t+10),fill=DUST,outline=SEAM)
    for j in (0,9):
        d.rectangle((u,t+j,r,t+j+3),fill=DUST,outline=SEAM)
        d.line((u+1,t+j+1,r-1,t+j+1),fill="#d79a66")
    for i in (u+2,r-2):
        d.rectangle((i-2,t-2,i+2,t+12),fill=OAK,outline=SEAM)
        d.ellipse((i-3,t-4,i+3,t+1),fill="#ad7559",outline=INK)
        d.line((i-2,t-3,i,t-3),fill=TRIM)


def foyer(pic):
    d=timber(pic,1,3,17,15)
    carpet(d,(7,6,11,14),THEME,1)
    moon(d,4,3,3)
    moon(d,12,3,3)
    for l,r in ((4,8),(10,14)):
        d.rectangle((16*l,80,16*r+15,94),fill=OAK,outline=SEAM)
        rail(d,l*16,74,(r+1)*16-1)
    for col in (4,14):
        u=16*col
        d.rectangle((u,83,u+15,155),fill=DUST,outline=INK)
        for j in range(3):
            d.rectangle((u+3,88+21*j,u+12,106+21*j),fill=OAK,outline="#b5895e")
        candle(d,u+8,104)
    # Gallery landings connect only by the two side stairs. The dining
    # door is underneath the balcony. No step down from the upper floor.
    for s in (-1,1):
        for i in range(3):
            x=9+s*(5-i)
            a=x*16
            # Slanted side flights share a free tread on row ten.
            for b in (0,8):
                u=a+(b if s==-1 else 8-b)
                v=151+i*4+b//4
                d.rectangle((u,v,u+7,179),fill="#b78053",outline=OAK)
                d.rectangle((u,v,u+7,v+15),fill="#ebc08a",outline="#774748")
                d.line((u+(1 if s<0 else 6),v+1,u+(1 if s<0 else 6),v+14),fill="#ffe2a0")
                d.line((u,v+1,u+7,v+1),fill=DUST)
        u=64 if s<0 else 239
        for rise in (0,20):
            for j in range(0,48,6):
                a=u-s*j;v=141+j//4+rise
                d.rectangle((a-1,v,a+1,v+9),fill=DUST,outline=SEAM)
            d.line((u,141+rise,u-46*s,152+rise),fill=SEAM,width=5)
            d.line((u,140+rise,u-46*s,151+rise),fill="#ce8756",width=2)
            for a,v in ((u,141+rise),(u-45*s,152+rise)):
                d.rectangle((a-2,v,a+2,v+11),fill=OAK,outline=INK)
                d.ellipse((a-3,v-4,a+3,v+2),fill=TRIM,outline=SEAM)
        for x in ((1,2,3,4,5,6) if s<0 else (12,13,14,15,16,17)):
            d.rectangle((x*16,178,x*16+15,191),fill=OAK,outline=SEAM)
            d.line((x*16+3,182,x*16+13,182),fill=DUST)
        leaf(d,1 if s<0 else 17,12)
    for u in (123,178):
        d.line((u,111,u,207),fill="#b46759")
        for v in range(115,211,12):
            d.polygon([(u-2,v),(u,v-2),(u+2,v),(u,v+2)],fill=TRIM)
    for i in (23,18,12):
        d.polygon([(152-i,161),(152,161-i),(152+i,161),(152,161+i)],outline="#ca8b6c")
    for u,v in ((152,155),(146,161),(158,161),(152,167)):d.ellipse((u-2,v-2,u+2,v+2),fill="#c68b62",outline="#753546")
    u=7*16;v=6*16
    d.rectangle((u,v+3,u+15,v+14),fill="#655668",outline=INK)
    d.rectangle((u,v+4,u+15,v+7),fill="#aa8990",outline=INK)
    d.polygon([(u+3,v+3),(u+6,v-4),(u+1,v-7),(u+5,v-12),(u+9,v-9),(u+11,v-14),(u+14,v-3),(u+10,v+3)],fill="#827181",outline=SEAM)
    d.line((u+3,v-7,u+5,v-10,u+9,v-7),fill="#c5aab0")
    d.point((u+6,v-7),fill=TRIM)
    web(d,80,94)
    web(d,223,94,-1)


def corridor(pic):
    d=timber(pic,1,3,37,5)
    carpet(d,(2,4,36,5),THEME,1)
    for i in (1,7,15,23,31,37):leaf(d,i,3)
    for i in (9,13,17,21,25,29):
        moon(d,i,3,1)
    for i in (2,10,16,24,32):web(d,i*16,20)


def dining(pic):
    d=timber(pic,1,3,37,11)
    for x in (10,16,21,27):moon(d,x,3,3)
    for i,x in enumerate((7,34)):
        for j in range(3):cabinet(d,x,4+j*2,1,40+j)
        table(d,x,9,x,9,2)
        web(d,16*x,22)
    console(d,1,3,4,"stove")
    cabinet(d,6,3,1,42)
    for y in (5,7,9):table(d,2,y,4,y,3 if y==7 else 0)
    table(d,1,11,3,11)
    leaf(d,6,7)
    for x in (8,33):leaf(d,x,3)
    for x in (36,37):
        cabinet(d,x,3,1,35)
        cabinet(d,x,5,1,37)
        table(d,x,7,x,7,2)
    table(d,37,8,37,8,3)
    a=12*16;z=30*16-1
    for x in range(13,29,3):
        u=x*16+8
        for v in (78,132):
            d.rounded_rectangle((u-7,v,u+7,v+11),3,fill=OAK,outline=SEAM)
            d.rectangle((u-4,v+2,u+4,v+9),fill=ROSE)
            d.line((u-4,v+2,u+4,v+2),fill=DUST)
    wood(d,a,83,z,135,DUST)
    d.rectangle((a+3,86,z-3,133),fill="#e7cbad",outline=SEAM)
    d.rectangle((a+6,101,z-6,116),fill=ROSE,outline=OAK)
    for x in range(a+11,z-12,16):d.polygon([(x,104),(x+4,108),(x,112),(x-4,108)],outline="#cb8774")
    for x in range(13,29,3):
        u=x*16+8
        for v in (92,127):
            d.ellipse((u-8,v-5,u+7,v+4),fill="#fff0d4",outline="#79624f")
            d.ellipse((u-5,v-3,u+4,v+2),outline="#cfb98a")
            d.line((u+11,v-5,u+11,v+4),fill="#727188",width=2)
            d.ellipse((u+6,v-7,u+10,v-4),fill="#8e5160",outline=OAK)
        candle(d,u+10,108)
    for x in (19,25):
        d.ellipse((x*16-4,102,x*16+6,111),fill=OAK,outline=INK)
        d.ellipse((x*16-2,99,x*16+4,105),fill="#b98763",outline=INK)
    carpet(d,(11,9,30,10),THEME,1)


def libraries(pic):
    d=timber(pic,1,3,7,8)
    carpet(d,(3,4,6,7),MIST,1)
    cabinet(d,1,3,2,42)
    cabinet(d,2,5,1,41)
    moon(d,4,3,2)
    for x in (1,2,4):cabinet(d,x,8,1,34+x)
    for x in (1,7):table(d,x,7,x,7)
    table(d,7,8,7,8,2)
    d=timber(pic,24,3,30,8)
    carpet(d,(24,4,26,7),MIST,1)
    cabinet(d,26,3,5,75)
    for y in (5,6,7):
        if y==5:cabinet(d,27,y,4,51)
        else:table(d,27,y,30,y,3 if y==7 else 2)
    cabinet(d,30,8,1,35)
    web(d,31*16-1,44,-1)


@street("sinnoh",WINGS+" "+" ".join(BEDS),"teak","teak",survey=survey)
def house(p):
    tracks(p)
    p.indoor=True
    models={r[0].split("/")[-1][:8] for r in p.art["p"]+p.art.get("water_sources",[])}
    if models:p.retire_sheet(*models)
    name=p.id.removeprefix("sinnoh_")
    snug(p,pad=(3,4,3,3))
    if name in BEDS:
        i=BEDS.index(name)
        p.art["camera_bounds"]=[0,0,(15 if i in (0,4) else 25)*16,10*16]
        def landing(pic):
            pic.paste(NIGHT,(0,0,pic.width,pic.height))
            for pos in (i-1,i+1,i):
                if 0<=pos<5:bedroom(pic,pos,LOCAL[i]+CENTERS[pos]-CENTERS[i],pos!=i)
        p.depth.append(landing)
        p.linking([(LOCAL[i],7),(LOCAL[i],6),(LOCAL[i]+int(i==4),4)])
        return
    if name.endswith("_side_rooms"):
        layout=libraries
        p.linking([(7,5),(4,5),(3,3)])
        p.linking([(24,5),(26,4),(29,8)])
    elif name.endswith("_dining_area"):
        layout=dining
        p.linking([(19,11),(3,10),(6,4),(11,4),(31,4),(35,6)])
    elif name.endswith("_corridor"):
        layout=corridor
        p.linking([(19,5)]+[(x,2)for x in CENTERS])
    else:
        layout=foyer
        p.linking([(9,15),(9,5),(3,10),(1,6),(9,2),(17,6),(15,10),(9,12)])
    def floor(pic):
        pic.paste(NIGHT,(0,0,pic.width,pic.height))
        layout(pic)
        d=ImageDraw.Draw(pic)
        for w in p.warps:passage(d,*w["at"],w["trigger"])
    p.depth.append(floor)
