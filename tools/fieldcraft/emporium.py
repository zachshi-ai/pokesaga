"""Veilstone shopping arcade. Work from the native landings outwards.
Use the lane beside an escalator, not the bottom step, as its approach.
"""
from .domestic import (Room,residences,INDIGO,PINE,SPICE,GRAPE,BERRY,CREAM,ICE,INK,PALE,
                       GOLD,clock,leaf,wood,pins,light,stock,display)
from .gatehouses import rail_counter
from .flats import doors
from .clinics import bank
from .habitation import register

STORES={}
CORAL=("#fff0c3","#793f4a","#c45a49","#fba274","promenade")
COPPER=("#fff1c3","#68464e","#af6940","#f8c973","promenade")
HARBOR=("#e0f1ed","#365864","#398583","#81caaa","quay")
VIOLET=("#f6e4cf","#69486e","#986183","#eaa5bb","promenade")
STORE="veilstone_store_"


def retail_counters(d,areas,palette):
    for l,t,r,b in areas:
        if l==r and t!=b:
            rail_counter(d,l,t,b,palette)
            for y in range(t,b+1,2):
                a=l*16+3;v=y*16+3
                d.rectangle((a,v,a+9,v+9),fill=palette[0],outline=INK)
                d.line((a+2,v+3,a+7,v+3),fill=palette[1])
                d.line((a+2,v+6,a+6,v+6),fill=palette[2])
        elif t==b:
            bank(d,l,r,t,palette,screens=(l,r) if r-l>2 else (l,))
        else:raise ValueError((l,t,r,b))


def stairs(d,x,left,down):
    side=1 if left else -1
    u=x*16+8
    base=8*16+8
    paint=("#9b4945","#ffc467") if down else ("#346382","#84d6d2")
    for i in range(9):
        a=u+side*(8+3*i)
        b=base-9+(1 if down else -1)*i
        h,j=sorted((a,a+2*side))
        d.rectangle((h,b,j,b+18),fill="#a1b1b3" if not down else "#ad9f88")
        d.line((h,b,j,b),fill=INK)
        d.line((h,b,h,b+17),fill="#465169")
        d.line((h+1,b+2,h+1,b+15),fill="#efe8cd")
    for y in (-10,10):
        z=(u+8*side,base+y,u+34*side,base+y+(9 if down else -9))
        d.line(z,fill=INK,width=5)
        d.line(z,fill=paint[0],width=3)
        d.line(z,fill=paint[1])
    d.rectangle((u-8,base-8,u+7,base+7),fill=paint[0],outline=INK)
    for i in (-4,1):
        d.line((u+i*side,base-4,u+(i+3)*side,base,u+i*side,base+4),fill=PALE,width=2)


def vending(d,x,y):
    u=16*x+1;v=16*y;r=u+29
    d.rounded_rectangle((u,v-15,r,v+14),3,fill="#b74645",outline=INK)
    d.rectangle((u+2,v-13,r-2,v+2),fill="#ffe7bd",outline="#893e45")
    for j in (v-11,v-5):
        for i in range(u+4,r-5,4):
            d.rectangle((i,j,i+2,j+3),fill=("#34979a","#da7b48","#5468ae")[((i-u)//4)%3])
            d.point((i+1,j),PALE)
    d.line((u+6,v+9,r-8,v+9),fill=INK,width=4)
    d.line((u+6,v+8,r-8,v+8),fill="#715c5b")
    d.rectangle((r-5,v+4,r-2,v+8),fill=INK)
    d.point((r-3,v+5),fill="#a1ed89")


def confections(d):
    # From west to east: fresh fruit, iced pastries, baked crackers.
    # The counter to the north has an empty tray, matching the vendor.
    d.rectangle((306,93,317,110),fill="#bc8456",outline=INK)
    d.rectangle((308,95,315,108),fill="#85504a",outline=GOLD)
    for start,y,palette in ((82,192,("#de5464","#8fbe55","#9359b3")),
                            (224,192,("#f79caf","#e59643","#9983d2")),
                            (304,160,("#d38a3f",)*3)):
        d.rounded_rectangle((start,y-3,start+29,y+7),2,fill="#f5ce96",outline="#80444b")
        for i,color in enumerate(palette):
            x=start+i*9+2
            d.ellipse((x,y-3,x+7,y+4),fill=color,outline=INK)
            if start==82:
                d.line((x+2,y-6,x+4,y-3,x+7,y-5),fill="#51895b",width=2)
                d.point((x+2,y),fill=PALE)
            elif start==224:
                d.line((x+1,y,x+3,y+1,x+5,y-1),fill=PALE,width=2)
                d.point((x+4,y-2),fill="#c35a52")
            else:
                d.rectangle((x+2,y,x+5,y+3),fill="#535449")
                d.point((x+3,y-1),fill=PALE)


def shop_floor(code,theme,items,counters,mats,move=None):
    basement=code=="b1f";top=code=="5f"
    # Four blocked sides at the base become a two-flight well and
    # parapet. Each flight has just one public approach.
    right=22 if basement else 20
    bottom=14 if basement else 12
    lobby=14 if basement else 15
    well=(7,7,11 if basement else 10 if top else 12,9)
    def paint(d,p):
        retail_counters(d,counters,theme)
        doors(d,lobby,2,theme)
        pins(d,12 if basement else 13,2)
        a,t,r,b=well
        u=a*16;z=r*16+15
        d.rounded_rectangle((u,112,z,159),4,fill=theme[1],outline=INK)
        d.rectangle((u+3,116,z-3,151),fill="#46425b",outline=INK)
        d.line((u+3,114,z-3,114),fill=theme[3],width=2)
        for i in range(u+4,z-4,6):
            d.line((i,154,i,157),fill=theme[3],width=2)
        d.line((u+3,153,z-3,153),fill=PALE)
        for xx in range(u+4,z-4,12):
            d.rectangle((xx,118,xx+6,121),fill="#697181",outline=INK)
        if not basement:stairs(d,7,True,True)
        if not top:stairs(d,11 if basement else 12,False,False)
        if basement:
            confections(d)
            for x in (7,8):leaf(d,x,9,2)
        if top:
            leaf(d,10,9,1)
            vending(d,5,3)
        if code=="1f":
            pins(d,10,9)
            for v in range(164,186,8):
                d.line((164,v,168,v-3,172,v),fill=PALE,width=2)
    solid=[(x,y) for x in range(well[0],well[2]+1) for y in range(7,10)
           if not (y==8 and ((x==7 and not basement) or (x==well[2] and not top)))]
    room=Room((1,3,right,bottom),theme,items,mats,
        ((1,3),(8,3),(17,3)),(116,29),desks=counters,stands=solid+([(5,3,6,3)] if top else []),
        move=move or {},after=paint,exits=[(10,12,1)] if code=="1f" else [])
    # All stop positions, not just the stairs, are kept clear.
    STORES[STORE+code]=room


shop_floor("1f",CORAL,[
    (1,3,"wares",4),(5,3,"bloom"),(7,3,"wares",2),(9,3,"vials",2),(11,3,"plant"),(18,3,"tv",2),
    (1,5,"plant"),(7,5,"box",2),(11,5,"box",2),(17,5,"wares",3),
    (17,8,"map",2),(20,8,"bloom"),(1,11,"bloom"),(5,10,"sofa",2),(7,12,"plant"),
    (13,12,"box",2),(19,11,"sofa",2)],[(1,6,4,6)],[(1,7,4,8,1),(9,10,11,12,0)])
shop_floor("2f",HARBOR,[
    (1,3,"wares",3),(5,3,"vials",2),(8,3,"tv",2),(10,3,"vials",2),
    (17,3,"case"),(18,3,"wares",3),(5,5,"box",2),(10,5,"wares",2),(15,6,"vials",2),
    (20,6,"plant"),(18,8,"wares",2),(1,11,"sofa",3),(8,12,"box",2),(12,12,"plant"),
    (16,10,"study",2),(19,12,"bench",2)],[(3,4,3,8)],[(4,4,4,8,0),(14,8,17,10,1)])
shop_floor("3f",ICE,[
    (1,3,"rolls",3),(5,3,"books",3),(8,3,"tv",2),(11,3,"pc"),(17,3,"books",3),
    (1,7,"plant"),(4,8,"paper"),(7,5,"box",2),(12,5,"bloom"),(16,5,"pc"),
    (17,7,"press",2),(15,9,"pen",2),(19,9,"plant"),(1,12,"books",4),
    (7,12,"bench",3),(12,12,"box",2),(17,12,"sofa",3)],[(1,5,4,5),(1,10,4,10)],
    [(2,6,3,9,1),(14,8,17,10,2)])
shop_floor("4f",VIOLET,[
    (1,3,"seals",3),(4,3,"case"),(7,3,"gallery",2),(10,3,"seals",2),(17,3,"tank",3),
    (1,7,"rolls",2),(6,5,"box",2),(11,5,"bloom"),(15,6,"case"),(17,7,"sofa",3),
    (1,11,"bloom"),(7,12,"bench",3),(12,12,"box",2),(18,10,"dummy"),(19,10,"dummy")],
    [(4,4,4,6),(1,9,3,9)],[(12,6,16,7,1),(16,8,20,11,3),(2,10,3,11,0)])
shop_floor("5f",COPPER,[
    (1,3,"plant"),(2,3,"sofa",2),(8,3,"box",3),(17,3,"chart",2),(20,3,"bloom"),
    (2,5,"tea",2),(5,6,"box"),(14,6,"sofa",3),(17,6,"bloom"),(13,9,"tea",3),
    (18,9,"tea",2),(20,9,"chair"),(1,10,"plant"),(2,10,"tea",2),(4,10,"chair"),
    (1,12,"bench",3),(7,12,"box",2),(12,12,"box",2),(16,12,"sofa",3)],[],
    [(1,4,4,6,1),(12,7,16,10,2),(17,8,20,10,0)])
shop_floor("b1f",COPPER,[
    (1,3,"berry",3),(5,3,"herbs",2),(8,3,"tank",2),(11,3,"plant"),(17,3,"honey",3),(22,3,"plant"),
    (1,6,"box",2),(6,5,"press",2),(9,5,"rolls",2),(16,6,"bloom"),(21,6,"case"),
    (1,9,"box",2),(5,9,"plant"),(14,8,"berry"),(21,8,"wares",2),(1,11,"berry",2),
    (9,11,"tea",2),(11,11,"chair"),(16,11,"bloom"),(21,11,"stove",2),
    (1,14,"sofa",3),(7,14,"plant"),(9,14,"bench",3),(14,14,"box",2),(19,14,"sofa",3)],
    [(19,5,19,7),(4,12,6,12),(13,12,16,12),(18,10,21,10)],[(3,5,5,7,1),(9,10,11,12,0),(17,8,20,9,1)])

residences(STORES)
