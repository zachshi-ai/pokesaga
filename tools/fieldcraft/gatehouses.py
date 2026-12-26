"""Sinnoh gatehouses. Keep the event screens exactly across the walking
band, with a separate waiting bay at each side. A door is only as wide as
its trigger. Cycling lanes and the six Frontier booths are functional.
"""
from .clinics import BLUE,OCHRE,MINT,RED,bank,village
from .habitation import (INK,DARK,PALE,GOLD,trim_room,leaf,track,console,sofa,clock,carpet,
                         casement,wood,table,doormat)
from .interiors import hall,indoor,layout,aisle,light,open_book
from .neighbours import station

CROSS="route_208_gate_to_hearthome_city route_209_gate_to_hearthome_city route_213_gate_to_pastoria_city route_215_gate_to_veilstone_city route_218_gate_to_canalave_city route_218_gate_to_jubilife_city route_222_gate_to_sunyshore_city route_228_gate_to_route_226"
THROUGH="hearthome_city_east_gate_to_amity_square hearthome_city_west_gate_to_amity_square route_206_cycling_road_north_gate route_206_cycling_road_south_gate route_212_gate_to_hearthome_city route_214_gate_to_veilstone_city route_225_gate_to_fight_area"
TONES={208:RED,209:RED,213:MINT,215:OCHRE,218:BLUE,222:BLUE,228:OCHRE,212:RED,214:OCHRE,225:MINT}


def bore(d,x,y,width,theme):
    a=x*16;z=a+width*16-1;t=y*16
    d.rectangle((a-4,t-31,z+4,t+1),fill=theme[1],outline=INK)
    d.rectangle((a,t-28,z,t),fill="#3f4253",outline=INK)
    for i in (a-4,z+1):
        d.rectangle((i,t-26,i+3,t+2),fill=theme[2],outline=INK)
        d.line((i+1,t-25,i+1,t),fill=theme[3])
    for y in (t-5,t-10,t-15,t-20):
        d.line((a,y,z,y),fill="#867464",width=2)
        d.line((a,y,z,y),fill="#baa27a")
    for xx in (a-3,z+3):d.line((xx,t-24,xx,t-19),fill=GOLD,width=2)
    d.rectangle((a,t,z,t+15),fill=theme[2])
    for v in (t+4,t+9):d.line(((a+z)//2-5,v+3,(a+z)//2,v,(a+z)//2+5,v+3),fill=PALE,width=2)


def direction(d,left,top,w,theme,mark):
    # White direction arrow on an enamel backboard. Never placed over
    # a display or in the floor, where it could be mistaken for a warp.
    u=left*16+1;v=top*16-26;a=u+w*16-3
    d.rectangle((u,v,a,v+17),fill=theme[2],outline=INK)
    d.rectangle((u+2,v+2,a-2,v+15),outline=theme[3])
    x=(a+u)//2
    for dx in (-1,1):
        d.line((x+dx*8,v+8,x+dx*4,v+5),fill=PALE,width=2)
        d.line((x+dx*8,v+8,x+dx*4,v+11),fill=PALE,width=2)
    if mark=="cycle":
        for s in (-1,1):d.ellipse((x+s*12-4,v+5,x+s*12+4,v+13),outline=PALE,width=2)
        d.line((x-12,v+9,x-6,v+5,x+5,v+9,x+12,v+9,x+9,v+4),fill=GOLD)
    else:d.rectangle((x-2,v+6,x+2,v+10),fill=GOLD,outline=INK)


def cross_plan(key,doc):
    n=int(key.split("_")[2])
    # The 209 rival checks the full width of column 5, rows 5..9.
    # The eastern scientist checks column 7. No bypass behind a window.
    blocks=[(4,4,7,4),(1,4),(10,4),(4,10,7,10),(1,10),(10,10)]
    move={}
    if key.endswith("to_jubilife_city"):move={"POLICEMAN":(7,5),"FISHERMAN":(3,9)}
    if key.endswith("to_canalave_city"):move={"SCIENTIST_M":(5,6)}
    if n==208:move={"MIDDLE_AGED_WOMAN":(3,5),"CLEFAIRY":(4,5)}
    if n==213:move={"SCHOOL_KID_F":(4,9)}
    if n==215:move={"RUIN_MANIAC":(8,9)}
    if n==222:move={"POKEFAN_M":(8,9)}
    if n==228:move={"SCHOOL_KID_F":(3,9),"ACE_TRAINER_F":(7,5)}
    layout(doc,[(1,4,10,10)],blocks,spawn=(2 if doc["spawn"][0]==1 else 9,7),move=move)


@hall(CROSS,survey=cross_plan)
def gate(p):
    indoor(p,box=(0,27,192,190))
    n=int(p.id.split("_")[2])
    theme=TONES[n]
    aisle(p,[(1,7),(6,7),(10,7),(9,9),(6,9),(2,8),(2,6),(6,5),(9,5)])
    def paint(pic):
        d=trim_room(pic,1,4,10,10,theme,windows=((1,3),(8,3)))
        direction(d,4,4,4,theme,"road")
        leaf(d,1,4);leaf(d,10,4)
        if n in (208,222,218):
            console(d,4,4,2,"chart" if n!=208 else "gallery")
            console(d,6,4,2,"tank" if n==218 else "work")
        else:
            sofa(d,4,4,4,theme)
        leaf(d,1,10);leaf(d,10,10)
        if n in (213,215,228):
            sofa(d,4,10,1,theme)
            sofa(d,7,10,1,theme)
            table(d,5,10,6,10,1)
        else:sofa(d,4,10,4,theme)
        track(d,1,7,10,7,theme)
        for u in (6,176):
            d.rectangle((u,110,u+9,129),fill=DARK)
            for y in (107,126):
                d.rectangle((u,y,u+9,y+5),fill=theme[1],outline=INK)
                d.line((u+1,y+1,u+8,y+1),fill=GOLD)
    p.depth.append(paint)


def tall_plan(key,doc):
    if "cycling" in key:
        left,right=(5,9) if "north" in key else (4,10)
        # Staff walk around the near end. Riders stay on the track.
        layout(doc,[(2,3,12,12),(6,2,8,2)],
               [(2,3,left-1,3),(right+1,3,12,3),(2,11,left-1,12),(right+1,11,12,12),
                (2,6),(2,7),(12,6),(12,7),(left,12),(right,12)],
               [(left,3,left,9),(right,3,right,9)],spawn=(7,3))
        return
    if "amity" in key:
        layout(doc,[(2,3,8,12),(5,2)],
               [(2,3,4,3),(8,3),(2,6,2,8),(8,6,8,8),(2,12,3,12),(8,12)],[(6,4,7,4)])
        return
    # Two vestibules with room for a small queue, joined by a three-wide,
    # north-south corridor. Leave the 212 TV pair's cells intact.
    layout(doc,[(1,3,9,12),(5,2)],
           [(1,3,3,3),(7,3,9,3),(1,6,3,9),(7,6,9,9),(1,12,3,12),(7,12,9,12)],
           spawn=(5,11) if "225" in key else (5,3))


@hall(THROUGH,survey=tall_plan)
def arch(p):
    indoor(p,box=(1,0,239 if "cycling" in p.id else 176,222))
    ride="cycling" in p.id;amity="amity" in p.id
    north="north" in p.id
    theme=(MINT if north else BLUE) if ride else (MINT if "west" in p.id else RED) if amity else TONES[int(p.id.split("_")[2])]
    x=7 if ride else 5
    aisle(p,[(x,2),(x,7),(x,12)])
    if ride:
        left,right=(5,9) if north else (4,10)
        aisle(p,[(6,2),(6,7),(6,12),(8,12),(8,7),(8,2)])
    elif amity:
        aisle(p,[(5,11),(3,8),(5,5),(6,5),(5,3)])
    else:
        aisle(p,[(5,4),(2,4),(8,4),(5,8),(8,11),(2,11)])
    def paint(pic):
        if ride:
            d=trim_room(pic,2,3,12,12,theme,windows=((2,3),(10,3)))
            carpet(d,(6,2,8,12),theme)
            for z in (left,right):rail_counter(d,z,3,9,theme)
            for z in (2,11):
                console(d,z,3,2,"chart" if north else "gallery")
                if north:leaf(d,4 if z==2 else 10,3)
                table(d,z,11,z+1,11,0)
                sofa(d,z,12,2,theme)
            for z in (2,12):
                wood(d,z*16+1,95,z*16+14,126)
                light(d,z*16+7,102)
                open_book(d,z*16+8,110)
            for v in (74,165):wheel(d,120,v)
            for z in (left,right):leaf(d,z,12)
            bore(d,6,2,3,theme)
            doormat(d,6,12,3,theme)
            return
        if amity:
            d=trim_room(pic,2,3,8,12,theme,windows=((2,3),(6,3)))
            carpet(d,(5,2,5,11),theme)
            sofa(d,2,3,3,theme)
            bank(d,6,7,4,theme,screens=(7,))
            leaf(d,8,3);leaf(d,8,12)
            sofa(d,2,12,2,theme)
            for a in (2,8):
                for b in (6,7,8):leaf(d,a,b,1)
            for y in (6,9):
                # Animal trail leading towards the actual companion choice.
                for j in range(3):
                    v=16*y+j*10;u=85+4*(j%2)
                    d.ellipse((u-2,v,u+2,v+3),fill=PALE)
                    for k in range(3):d.point((u-3+3*k,v-1-(k%2)),PALE)
        else:
            d=trim_room(pic,1,3,9,12,theme,windows=((1,3),(7,3)))
            carpet(d,(5,2,5,11),theme)
            for a in (1,7):
                sofa(d,a,3,3,theme)
                sofa(d,a,12,3,theme)
                wood(d,a*16,95,(a+3)*16-1,158)
                for b in (6,8):
                    for offset in range(3):leaf(d,a+offset,b,1 if b==6 else 0)
                table(d,a,9,a+2,9,1 if a==1 else 3)
        bore(d,5,2,1,theme)
        doormat(d,5,12,1,theme)
    p.depth.append(paint)


def wheel(d,u,v):
    for off in (-9,9):d.ellipse((u+off-5,v-4,u+off+5,v+6),outline=PALE,width=2)
    d.line((u-9,v+1,u-3,v-5,u+7,v-5,u+9,v+1,u+5,v-10,u+9,v-10),fill=GOLD)
    d.line((u-9,v+1,u,v+1,u-5,v-8,u-7,v-8,u-3,v-8),fill=PALE)


def rail_counter(d,x,t,b,theme,frontier=False):
    a=x*16;top=16*t;end=(b+1)*16-1
    d.rectangle((a,top,a+15,end),fill=theme[1],outline=INK)
    d.rectangle((a+2,top+1,a+13,end-5),fill=theme[3],outline=theme[2])
    for y in range(t,b+1):
        v=y*16
        d.line((a+2,v,a+13,v),fill=theme[1])
        d.line((a+4,v+1,a+4,v+10),fill=PALE)
        if y==7 or (frontier and y in (13,15,17)):
            d.rectangle((a+2,v+2,a+13,v+10),fill=BLUE[1],outline=INK)
            d.rectangle((a+4,v+3,a+11,v+7),fill="#7ec0bd")
            d.line((a+6,v+5,a+9,v+5),fill=PALE)
            d.line((a+4,v+11,a+11,v+11),fill=INK,width=2)


def six_desks(key,doc):
    layout(doc,[(1,3,13,20),(6,2,8,2)],
        [(1,3,2,3),(12,3,13,3),(1,7,4,8),(10,7,13,8),
         (1,10,3,18),(11,10,13,18),(1,20,4,20),(10,20,13,20),(5,10),(9,10)],
        [(6,12,6,18),(8,12,8,18)])


@hall("battle_frontier_gate_to_fight_area",survey=six_desks)
def frontier(p):
    indoor(p,box=(1,0,239,348))
    aisle(p,[(7,2),(7,6),(7,13),(7,15),(7,17),(7,20)],
            [(6,20),(5,19),(4,12),(5,9),(2,4),(6,4),(10,6),(12,5),(9,11),(10,16),(8,20)])
    def paint(pic):
        d=trim_room(pic,1,3,13,20,OCHRE,windows=((1,4),(10,4)))
        carpet(d,(6,2,8,19),RED,2)
        for x in (1,12):console(d,x,3,2,"gallery" if x==1 else "chart")
        for x in (1,10):
            sofa(d,x,8,4,MINT)
            for i in range(4):leaf(d,x+i,7,i%2)
            sofa(d,x,20,4,BLUE)
        for x in (5,9):leaf(d,x,10)
        for x in (1,11):
            a=x*16
            wood(d,a,155,a+47,303)
            for y in (11,13,15,17):
                colour=(MINT,BLUE,OCHRE,RED)[(y-11)//2]
                console(d,x,y,3,"tv" if y!=11 else "work")
                d.rectangle((a+1,16*y+9,a+46,16*y+13),fill=colour[2],outline=INK)
                d.line((a+12,16*y+11,a+35,16*y+11),fill=colour[3])
        for x in (6,8):rail_counter(d,x,12,18,BLUE if x==6 else MINT,True)
        bore(d,6,2,3,OCHRE)
        doormat(d,6,20,3,RED)
    p.depth.append(paint)
