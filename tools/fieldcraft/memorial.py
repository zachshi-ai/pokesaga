"""Lost Tower and the old mural. Keep the stone aisles winding around
the original trainer pairs. The stair to the next landing is marked in gold.
"""
from PIL import ImageDraw
from .interiors import indoor,hall
from .caverns import exclude_void
from .domestic import house_calls
from .karst import chamber,daylight,snug
from .vaults import (DARK,INK,BRASS,BONE,GOLD,WALLS,chamber_box,column,
                     jewel,side_arch,brickwork)
from .tiles import speckle

TIERS=["tower",*(f"route_209_lost_tower_{i}f" for i in range(2,6))]


def survey(key,m):
    if key.endswith("4f"):
        # A pair occupies the only two approaches to the recess otherwise.
        m["physics"]["collision"][10][2:4]=[0,0]
    exclude_void(m,single=True)


def marker(d,x,y,tone,z):
    u=x*16;v=y*16
    c=WALLS[tone]
    d.ellipse((u,v+7,u+15,v+15),fill=c[5])
    d.rectangle((u+1,v+8,u+14,v+13),fill=c[2],outline=INK)
    d.line((u+2,v+9,u+13,v+9),fill=c[4])
    d.rounded_rectangle((u+3,v-4,u+12,v+10),3,fill=c[3],outline=INK)
    d.line((u+4,v+6,u+4,v-1,u+6,v-3,u+10,v-3),fill=c[7])
    d.line((u+6,v+1,u+9,v+1),fill=c[1])
    d.line((u+6,v+3,u+8,v+3),fill=c[1])
    if z%5<2:
        d.line((u+10,v+11,u+14,v+7),fill="#37534c",width=3)
        d.line((u+10,v+10,u+13,v+7),fill="#87a556")
        d.rectangle((u+12,v+5,u+15,v+7),fill="#db8394" if z%2 else BONE)
        d.point((u+14,v+6),fill="#fff5df")
    if z%8==3:
        d.line((u+5,v+11,u+5,v+5),fill=BONE,width=2)
        d.ellipse((u+4,v+2,u+6,v+5),fill="#df8043")
        d.line((u+5,v+3,u+5,v+4),fill=BONE)


@hall(" ".join(TIERS),survey=survey)
def ascent(p):
    indoor(p)
    snug(p,pad=(1,3,2,2))
    house_calls(p)
    floor=TIERS.index(p.id[7:])+1
    tone=["olive","ore","ore","ore","royal"][floor-1]
    def interior(pic):
        l,t,r,b=chamber_box(pic,p,tone,depth=floor)
        d=ImageDraw.Draw(pic)
        c=WALLS[tone]
        # A matching group of one to five lights above each landing.
        for i in range(floor):jewel(d,(l+r)//2+12*i-6*(floor-1),t-17,BRASS)
        lo=5 if floor<5 else 7
        hi=10 if floor>1 else 8
        for y in range(3,15):
            for x in range(1,14):
                if not p.fixed[y,x]:continue
                if lo<=x<=hi and y<=4:continue
                marker(d,x,y,tone,speckle(x,y,p.salt))
        brickwork(d,(lo*16,t,(hi+1)*16-1,t+31),c)
        for x in (lo*16+7,(hi+1)*16-8):
            column(d,x,t+32,31,c)
        if floor==5:
            # A recessed memorial niche at the summit.
            jewel(d,136,t+14,c[8])
            d.line((114,99,165,99),fill=GOLD,width=2)
            for s in (32,34):
                d.polygon([(120,147-s),(120+s,147),(120,147+s),(120-s,147)],outline=c[5])
        for w in p.warps:
            facing=w["trigger"]
            x,y=w["at"]
            if facing=="down":daylight(d,x,y)
            else:side_arch(d,x,y,facing,tone,facing=="right")
    p.depth.append(interior)


def alcove(key,m):
    exclude_void(m,single=True)
    for row in m["npcs"]:
        if row["local_id"]=="LOCALID_ELDER":row["at"]=[11,3]
        elif row["local_id"]=="LOCALID_CYRUS":row["at"]=[9,6]


@hall("celestic_town_cave",survey=alcove)
def mural(p):
    indoor(p)
    house_calls(p)
    p.linking([(10,20),(9,12),(3,8),(9,3),(10,3),(14,8),(10,12)])
    def paint(pic):
        d=ImageDraw.Draw(pic)
        daylight(d,10,20)
        c=WALLS["royal"]
        d.rounded_rectangle((120,7,199,45),4,fill=c[2],outline=INK,width=2)
        d.rounded_rectangle((124,10,195,41),3,fill="#866356",outline=c[1])
        for u in (126,192):
            for v in range(14,40,5):d.point((u,v),fill=BRASS)
        paths=[(134,34,144,30,159,35,175,28,189,31),(134,28,142,20,152,23,167,19,177,23,187,14)]
        for path in paths:d.line(path,fill="#604340",width=2)
        for u,v,tint in ((143,31,"#e28575"),(160,16,"#eabe66"),(176,31,"#71b5ca")):
            d.ellipse((u-5,v-5,u+5,v+5),outline="#493533",width=2)
            jewel(d,u,v,tint)
        d.polygon([(160,23),(162,27),(167,28),(163,30),(160,34),(158,30),(153,28),(158,27)],fill=BONE,outline=INK)
        for x in (7,12):column(d,x*16+7,47,38,c)
        for x,y in ((7,6),(11,6),(7,10),(11,10)):
            u=x*16+8;v=y*16
            if p.fixed[y,x]:
                d.rectangle((u-5,v+3,u+5,v+13),fill=c[2],outline=INK)
                jewel(d,u,v+4,GOLD)
    chamber(p,"limestone",{},callback=paint)
