"""Five public battle facilities and the Battleground lounge.
Side entrances have three usable threshold cells and the coloured
runner leads to a distinct single and double registration position.
"""
import math
from .interiors import hall,indoor,layout
from .galactic import suites
from .habitation import (
    trim_room,carpet,leaf,clock,console,wood,cabinet,table,sofa,doormat,
    PALE,INK,GOLD,WOOD,
)
from .domestic import PINE,BERRY,SPICE,INDIGO,GRAPE,plant_box
from .centers import monitor
from .clinics import BLUE,OCHRE,MINT,RED,bank
from .emporium import retail_counters
from .laurels import pillar,crest,BANDS,rosette
from .gymnasia import sign_exit

ARCADE,CASTLE,FACTORY,HALL,TOWER,CLUB=("battle_"+v if v!="battleground"else v
    for v in ("arcade","castle","factory","hall","tower","battleground"))
ROYAL=("#eee0cf","#5b415b","#b84b49","#efbe69","quay")
TURQUOISE=("#edede0","#355066","#328886","#89d9bc","promenade")
ORCHID=("#ffdfa9","#683657","#924a74","#e9948c","teak")
PALETTE={ARCADE:GRAPE,CASTLE:ROYAL,FACTORY:MINT,HALL:ORCHID,TOWER:TURQUOISE,CLUB:SPICE}
ROOMS={
    ARCADE:(1,3,21,15),CASTLE:(2,4,21,14),FACTORY:(1,3,25,12),
    HALL:(2,2,25,12),TOWER:(2,4,27,19),CLUB:(1,4,14,11),
}
DESKS={
    ARCADE:[(13,6,15,6)],CASTLE:[(6,9,6,11)],FACTORY:[(20,7,21,7),(23,7,24,7)],
    HALL:[(7,9,7,11)],TOWER:[(10,6,12,6),(14,6,16,6),(18,6,20,6)],CLUB:[],
}
# Shared lobby furniture. Sizes are also the blocked footprints.
SEATS={
    ARCADE:[(3,3,3),(16,14,3)],CASTLE:[(16,12,3),(3,5,3)],FACTORY:[(5,11,3),(12,11,2)],
    HALL:[(11,11,3),(19,11,3)],TOWER:[(3,9,3),(5,15,3),(22,17,3),(25,9,2)],
    CLUB:[(2,5,2),(8,5,2)],
}
PLANTS={
    ARCADE:[(1,3,1),(7,3,2),(20,3,2),(1,15,1),(20,15,2)],
    CASTLE:[(2,4,1),(19,4,2),(3,14,2),(20,14,2)],FACTORY:[],
    HALL:[(2,3,1),(5,3,2),(23,3,2),(2,12,1),(24,12,2)],
    TOWER:[(2,5,2),(26,5,2),(2,19,2),(10,19,2),(19,19,2),(26,19,2)],
    CLUB:[(1,4,1),(13,4,2),(1,11,1),(13,11,2)],
}
PC={ARCADE:(17,5),CASTLE:(7,8),FACTORY:(16,4),HALL:(8,3),TOWER:(22,6)}
SCORE={ARCADE:[(16,5)],CASTLE:[(6,8)],FACTORY:[(22,6)],HALL:[(7,8)],TOWER:[(13,5),(17,5),(21,5)]}
FIXTURES={
    ARCADE:[(4,11,6,12),(16,11,19,11),(9,3,11,3),(14,13)],
    CASTLE:[(9,5,10,6),(17,5,18,6),(10,12,11,13),(15,12),(18,11),(8,4)],
    FACTORY:[(3,4,11,4),(5,5,9,5),(3,10),(9,10),(11,7,14,8),(18,11,20,11),(23,11,24,11)],
    HALL:[(12,3,18,3),(12,6),(18,6),(9,10),(16,10),(21,6,22,6)],
    TOWER:[(4,5,7,5),(8,8),(22,8),(8,16),(22,16),(3,12,5,13),(22,12,23,13),
           (10,10,11,10),(19,10,20,10),(12,18),(18,18)],
    CLUB:[(3,8,4,9),(7,7,8,8),(11,9,12,10),(5,4,7,4),(12,5),(10,4),(8,4,9,4),(11,4,12,4)],
}
MOVES={
    TOWER:{"TEALA":(17,8),"JOGGER":(11,14),"REPORTER":(10,17),"SCHOOL_KID_M_2":(21,11)},
    ARCADE:{"HIKER_1":(8,10),"HIKER_2":(9,11),"WAITRESS":(3,12)},
    CASTLE:{"GENTLEMAN":(9,13)},
    FACTORY:{"YOUNGSTER":(15,5),"SAILOR":(4,11),"POKEMON_BREEDER_F":(4,10)},
    HALL:{"EXPERT_M":(11,4),"SERENA_WINSTON":(18,11),"REPORTER":(23,6)},
}
PANES={ARCADE:((3,3),(14,3)),CASTLE:((5,2),(11,4),(17,2)),FACTORY:((13,2),(20,4)),
       HALL:((4,2),(20,3)),TOWER:((4,4),(14,3),(23,2)),CLUB:((2,2),(9,2))}


def registry(k,doc):
    name=k.removeprefix("sinnoh_")
    fixture=FIXTURES[name].copy()
    fixture.extend((x,y,x+w-1,y) for x,y,w in SEATS[name]+PLANTS[name])
    if name in PC:
        x,y=PC[name]
        fixture.extend([(x,y-1,x,y),*SCORE[name]])
        if name==FACTORY:
            # The rental desk shares the same box interface as the other lobbies.
            obs=doc["objects"]
            obs[:]=[n for n in obs if n["source_script"]!="Platinum_StoragePC"]
            for j in (y-1,y):obs.append({"at":[x,j],"source_script":"Platinum_StoragePC",
                 "source_facing":"BG_EVENT_DIR_ALL","kind":"sign","baked":True})
    layout(doc,[ROOMS[name]],fixture,DESKS[name],move=MOVES.get(name))


def spinner(d,u,v,r):
    colours=("#df6947","#4b83ac","#429980","#875c9f")
    for radius,c in ((r,INK),(r-1,GOLD),(r-4,"#884e4d"),(r-6,PALE)):
        d.ellipse((u-radius,v-radius,u+radius,v+radius),fill=c)
    for i in range(12):
        w=r-7
        d.pieslice((u-w,v-w,u+w,v+w),i*30,(i+1)*30,fill=colours[i%4],outline=INK)
        a=math.tau*(i+.5)/12
        x=u+round(math.cos(a)*(r-11));y=v+round(math.sin(a)*(r-11))
        d.ellipse((x-1,y-1,x+1,y+1),fill=PALE)
    crest(d,u,v,5)
    d.polygon([(u-4,v-r),(u+4,v-r),(u,v-r+8)],fill=PALE,outline=INK)


def record(d,x,y):
    u=x*16;v=y*16-4
    d.rounded_rectangle((u,v-6,u+15,v+17),2,fill="#47627a",outline=INK)
    d.rectangle((u+1,v-4,u+14,v+9),fill="#263454",outline=PALE)
    for i,c in enumerate((GOLD,"#9bdae2","#f79d75")):
        a=v+6-i*2;b=u+3+i*4
        d.rectangle((b,a-3,b+2,v+7),fill=c)
    d.line((u+3,v+12,u+12,v+12),fill=GOLD)


def threshold(d,q,theme):
    l,t,r,b=ROOMS[q]
    y={ARCADE:6,HALL:9,CASTLE:9,FACTORY:7}[q]
    right=q in (HALL,CASTLE)
    u=(r+1)*16-9 if right else l*16+7
    v=y*16+8
    sign=1 if right else -1
    a,z=sorted((u-sign*4,u+sign*13))
    d.rectangle((a,v-24,z,v+23),fill=theme[1],outline=INK)
    d.rectangle((a+1,v-21,z-1,v+20),fill=theme[2])
    for j in (-16,0,16):
        d.line((u,v+j-4,u+sign*4,v+j,u,v+j+4),fill=PALE,width=2)
    for j in (-23,21):d.line((a+1,v+j,z-1,v+j),fill=GOLD,width=2)


def bands(d,n):
    if n==ARCADE:
        carpet(d,(1,5,6,7),GRAPE)
        carpet(d,(10,5,16,7),GRAPE)
        spinner(d,131,104,32)
        carpet(d,(3,10,7,14),PINE,1)
        carpet(d,(14,10,19,14),BERRY,1)
    if n==CASTLE:
        carpet(d,(7,8,21,10),ROYAL,1)
        carpet(d,(3,8,5,11),BERRY)
        carpet(d,(12,4,15,7),ROYAL,2)
        carpet(d,(9,11,12,14),BERRY)
    if n==FACTORY:
        carpet(d,(1,6,10,8),BLUE)
        carpet(d,(15,6,24,8),BLUE)
        carpet(d,(17,10,24,12),MINT)
    if n==HALL:
        carpet(d,(8,8,25,10),ORCHID,1)
        carpet(d,(3,4,7,7),SPICE)
        carpet(d,(12,3,18,6),GRAPE,2)
        carpet(d,(10,10,23,12),BERRY)
    if n==TOWER:
        carpet(d,(13,7,17,19),TURQUOISE,1)
        carpet(d,(8,7,22,9),TURQUOISE)
        rosette(d,248,201,42,4)
        carpet(d,(2,10,7,15),SPICE,3)
        carpet(d,(21,10,26,15),INDIGO,3)
    if n==CLUB:
        carpet(d,(2,7,5,10),PINE,2)
        carpet(d,(6,6,9,9),BERRY,2)
        carpet(d,(10,8,13,11),INDIGO,2)

def tower_detail(d):
    for x,y in ((8,8),(22,8),(8,16),(22,16)):
        pillar(d,x*16+8,y*16+10,BANDS[4])
    console(d,4,5,4,"gallery")
    table(d,3,12,5,13,1)
    table(d,22,12,23,13,2)
    for x in (10,19):
        bank(d,x,x+1,10,TURQUOISE,screens=(x,))
    for x in (12,18):leaf(d,x,18,2)
    for x in range(14,17):sign_exit(d,x,19,TURQUOISE[1])


def booths(d):
    for i,x in enumerate(range(16,20)):
        u=x*16;v=172
        d.rounded_rectangle((u,v-9,u+15,v+18),2,fill=GRAPE[2],outline=INK)
        d.rectangle((u+1,v-8,u+14,v+2),fill="#264661",outline=PALE)
        for j,c in enumerate((GOLD,"#ec6f71","#7dccb2")):
            d.ellipse((u+j*4+2,v-j%2-4,u+4+j*4,v-j%2-1),fill=c)
        d.rectangle((u,v+4,u+15,v+10),fill=GRAPE[3],outline=INK)
        d.rectangle((u+3,v+6,u+5,v+8),fill=INK)
        d.line((u+9,v+7,u+12,v+7),fill=PALE)
    console(d,9,3,3,"tv")
    table(d,4,11,6,12,1)
    leaf(d,14,13,2)


def lab(d):
    for x in (3,6,9):
        console(d,x,4,3,"tank")
    bank(d,5,9,5,MINT,screens=(5,9))
    for x in (3,9):leaf(d,x,10,1)
    a,v=176,112
    d.rounded_rectangle((a,v-1,a+63,v+31),5,fill=MINT[1],outline=INK)
    d.rounded_rectangle((a+2,v+2,a+61,v+26),4,fill="#77afb5",outline=PALE)
    for i in range(6):
        u=a+7+i*10
        d.rectangle((u-3,v+4,u+3,v+24),fill="#548599",outline=INK)
        d.line((u-1,v+5,u-1,v+21),fill="#91cccf")
        if i in (1,3,4):
            d.ellipse((u-4,v+9,u+4,v+17),fill=PALE,outline=INK)
            d.pieslice((u-4,v+9,u+4,v+17),180,360,fill=RED[2],outline=INK)
            d.rectangle((u-1,v+12,u+1,v+14),fill=GOLD,outline=INK)
    for x in (18,23):console(d,x,11,3 if x==18 else 2,"work")


def drapes(d):
    for x in range(12,19):
        u=x*16
        d.rectangle((u,27,u+15,63),fill=ORCHID[1],outline=INK)
        d.line((u+4,31,u+4,60),fill=ORCHID[2],width=4)
        d.line((u+3,31,u+3,58),fill=ORCHID[3])
        d.line((u+1,58,u+14,58),fill=GOLD,width=2)
    for x in (13,15,17):crest(d,x*16+8,42,5)
    for x in (12,18):pillar(d,x*16+8,109,BANDS[5])
    for x in (9,16):leaf(d,x,10,1)
    console(d,21,6,2,"gallery")


def lounge(d):
    # Fit the seat backs and cushions into the same 2x2 furniture
    # footprint. Keep the six guest cells and the access aisles free.
    for i,(x,y,palette) in enumerate([(3,8,PINE),(7,7,BERRY),(11,9,INDIGO)]):
        l,t=x*16,y*16
        for dx in (3,17):
            for v in (t-5,t+20):
                d.rounded_rectangle((l+dx,v,l+dx+11,v+10),2,fill=WOOD,outline=INK)
                d.rounded_rectangle((l+dx+1,v+1,l+dx+10,v+8),2,fill=palette[2],outline=palette[1])
                d.line((l+dx+2,v+2,l+dx+9,v+2),fill=palette[3])
        wood(d,l,t+2,l+30,t+21)
        d.rectangle((l+4,t+4,l+26,t+15),fill=palette[2],outline=palette[1])
        d.line((l+15,t+5,l+15,t+14),fill=PALE)
        for dx,dy in ((8,11),(22,7)):
            d.ellipse((l+dx-2,t+dy-2,l+dx+2,t+dy+2),fill=INK)
            d.line((l+dx-1,t+dy-1,l+dx+1,t+dy-1),fill=GOLD if i else PALE)
            d.point((l+dx,t+dy+1),fill=PALE)
    cabinet(d,5,4,3,9);console(d,8,4,3,"tv");console(d,11,4,2,"tank")
    leaf(d,12,5,2)
    doormat(d,7,11,1,SPICE)


def palace(d):
    for x in (9,17):
        for u in (x*16+8,x*16+23):
            pillar(d,u,107,BANDS[5])
            crest(d,u,79,5)
    table(d,10,12,11,13,0)
    for x,y in ((15,12),(18,11),(8,4)):leaf(d,x,y,2)


DECOR={TOWER:tower_detail,CASTLE:palace,ARCADE:booths,HALL:drapes,CLUB:lounge,FACTORY:lab}


def arrangement(pic,q):
    palette=PALETTE[q]
    d=trim_room(pic,*ROOMS[q],palette,windows=PANES[q])
    bands(d,q)
    for x,y,w in PLANTS[q]:plant_box(d,x,y,w,1)
    for x,y,w in SEATS[q]:sofa(d,x,y,w,palette)
    DECOR[q](d)
    if q in PC:
        retail_counters(d,DESKS[q],palette)
        for x,y in SCORE[q]:record(d,x,y)
        x,y=PC[q]
        monitor(d,x,y)
        if q!=TOWER:threshold(d,q,palette)
    # Mark both service positions on the public side of the bank.
    if q!=CLUB:
        single,multi={CASTLE:((7,9),(7,10)),HALL:((8,9),(8,10)),TOWER:((15,7),(11,7)),
                      FACTORY:((21,8),(23,8)),ARCADE:((14,7),(15,7))}[q]
        for count,(a,b)in enumerate((single,multi),1):
            u=a*16+8;v=b*16+7
            d.rounded_rectangle((u-6,v-5,u+6,v+5),2,fill=palette[1],outline=GOLD)
            for x in ([u]if count==1 else [u-3,u+3]):
                d.ellipse((x-2,v-2,x+2,v+2),fill=PALE)
    x={TOWER:10,CLUB:8,CASTLE:3,ARCADE:9,FACTORY:17,HALL:10}[q]
    clock(d,x*16+7,ROOMS[q][1]*16-17)


@hall(" ".join(ROOMS),survey=registry)
def rooms(p):
    name=p.id.removeprefix("sinnoh_")
    l,t,r,b=ROOMS[name]
    indoor(p,box=(l*16-11,max(t*16-33,0),(r+1)*16+11,(b+1)*16+10))
    suites(p)
    p.depth.append(lambda pic:arrangement(pic,name))
