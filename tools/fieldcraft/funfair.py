"""Nimbasa. The attraction and the new house share a forecourt.
Station tracks are authored once, in the same units as the plotted rail.
"""
import math
from functools import lru_cache
import numpy as np
from scipy import ndimage
from PIL import Image,ImageDraw

from .districts import district,local,notice,retire,rail,fixture,guests
from .habitation import each,exhibit
from .matrix import PADDING
from .east_unova import neighbors
from .relic import start,blank_cells
from .tiles import speckle,surface
from .plan import cells
from .native import coords

INK="#24223b"
NIGHT="#181930"
STRUT="#464669"
METAL="#858ba6"
WHITE="#f2f4de"
GOLD="#ffcb63"
BULBS=["#52ded1","#ff7068","#6acbff","#db8bff","#8fff9f"]
SHADES=["#287887","#a54757","#5269ac","#8154a0","#447751"]


def stage(d,u,v,r,colors,design):
    for k,c in enumerate([INK,colors[0],colors[1],INK,colors[2]]):
        a=r-k;d.ellipse((u-a,v-a,u+a,v+a),fill=c)
    if r>=21:
        for j in range(12):
            x=round(u+(r-2)*math.cos(j*math.pi/6))
            y=round(v+(r-2)*math.sin(j*math.pi/6))
            d.rectangle((x-1,y-1,x+1,y+1),fill=GOLD if j%2 else WHITE)
    if design==0:
        d.polygon([(u-11,v-1),(u-2,v-13),(u+1,v-4),(u+12,v-6),(u+6,v-1),
            (u+7,v+9),(u-1,v+5),(u-9,v+10),(u-6,v+2)],fill=GOLD,outline=INK)
        d.line((u-1,v-7,u-1,v+4),fill=WHITE,width=2)
    else:
        d.polygon([(u-8,v+3),(u,v-13),(u+8,v+3),(u,v+12)],fill=colors[1],outline=INK)
        d.line((u-5,v+2,u,v-8,u+4,v+1),fill=WHITE,width=2)


def linepath(pts):
    # Round the bends but keep both car positions exactly on their tiles.
    path=[np.array(q,float)*16+8 for q in pts]
    samples=[path[0]]
    for a,b,c in zip(path,path[1:],path[2:]):
        ease=min(34,np.linalg.norm(b-a)*.42,np.linalg.norm(c-b)*.42)
        lo=b+(a-b)*(ease/np.linalg.norm(b-a))
        hi=b+(c-b)*(ease/np.linalg.norm(c-b))
        for t in np.linspace(0,1,11):
            samples.append(lo*(1-t)**2+2*(1-t)*t*b+hi*t*t)
    samples.append(path[-1])
    ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(samples,axis=0),axis=1))]
    ticks=np.linspace(0,ds[-1],math.ceil(ds[-1]/5)+1)
    return np.rint(np.stack([np.interp(ticks,ds,axis)for axis in np.array(samples).T],axis=1)).astype(int).tolist()


def steel(d,route,index):
    p=[tuple(q)for q in route]
    for z in [6,1]:
        glow=SHADES[index] if z==1 else "#121329"
        d.line([(x,y+z) for x,y in p],fill=INK if z==1 else "#101125",width=19,joint="curve")
        d.line([(x,y+z) for x,y in p],fill=glow,width=15,joint="curve")
    pair=[[],[]]
    for i,(x,y) in enumerate(p):
        a,b=p[max(0,i-1)];u,v=p[min(i+1,len(p)-1)]
        s=math.hypot(v-b,u-a)
        x0=round(6*(v-b)/s);y0=round(6*(a-u)/s)
        pair[0].append((x-x0,y-y0))
        pair[1].append((x+x0,y+y0))
        d.line([pair[0][-1],pair[1][-1]],fill=INK,width=3)
        if i%5==0:d.rectangle((x-1,y-1,x+1,y+1),fill=GOLD if i%10==0 else WHITE)
    for pts in pair:
        d.line(pts,fill=METAL,width=3,joint="curve")
        d.line(pts,fill=BULBS[index],width=1,joint="curve")


def lit_pad(d,x,y,index,switch=False):
    u=x*16+8;v=y*16+8
    color=BULBS[index]
    if switch:
        d.rounded_rectangle((u-8,v-8,u+7,v+7),4,fill=METAL,outline=INK,width=2)
        d.ellipse((u-5,v-5,u+4,v+4),fill=color,outline=INK)
        d.line((u-3,v-2,u+1,v-2),fill=WHITE)
    else:
        d.rounded_rectangle((u-8,v-8,u+7,v+7),3,fill=color,outline=INK)
        d.rounded_rectangle((u-6,v-5,u+5,v+4),2,fill=SHADES[index],outline=INK)
        d.line((u-4,v-2,u+2,v-2),fill=WHITE,width=2)
        for i in [-3,2]:d.point((u+i,v+2),fill=GOLD)


NIGHT_RIDES=[
    [(13,44),(9,44),(8,49),(10,54),(19,54),(19,34),(23,30),(27,30),(29,32)],
    [(28,33),(28,26),(35,26),(35,18),(31,16),(31,14),(22,14),(20,17),(17,13),(13,13),(13,15)],
    [(12,16),(6,16),(6,9),(10,5),(21,5),(23,2),(43,2),(49,8),(49,17),(54,22),(54,36),(46,36),(46,40)],
    [(45,41),(42,41),(39,36),(39,31),(44,25),(44,15),(39,12),(29,14),(25,12),(25,8)]]
OLD_RIDES=[
    [(17,39),(17,36),(21,36),(21,39)],
    [(31,41),(33,41),(34,45),(37,45),(38,41),(39,41)],
    [(10,39),(8,36),(8,33),(10,30)],
    [(17,15),(19,14),(21,11)]]


def viaducts(d,p,late):
    # Trusses below each island. They belong to the dark stage floor, behind
    # both active and retired rails. The loading platforms remain unobstructed.
    for x,y,w,color in ((4,43,7,0),(13,46,3,0),(21,43,11,1),(10,31,8,2),
                        (39,44,13,3),(21,12,15,4)):
        l=x*16+6;r=l+w*16-12;t=y*16+4
        h=45 if color!=4 else 34
        lit="#59637e" if late else SHADES[color]
        for a in range(l,r-1,24):
            z=min(a+24,r)
            for top,bottom in [(t,t+h),(t+h,t)]:
                d.line((a,top,z,bottom),fill="#0e1229",width=5)
                d.line((a,top,z,bottom),fill="#333752",width=2)
        for u in (l,r):
            d.rectangle((u-7,t+h-7,u+7,t+h+3),fill="#282a43",outline="#0e1229")
            d.rectangle((u-5,t-12,u+5,t+h),fill="#393a59",outline="#0e1229")
            d.line((u-3,t,u-3,t+h-4),STRUT,2)
            for j in (6,12,18):
                d.line((u-4,t+j,u+4,t+j),fill=lit,width=2)
        d.line((l-6,t+h-4,r+6,t+h-4),INK,5)
        d.line((l,t+h-5,r,t+h-5),STRUT,2)
    # Twin banks of downlights cast pools of colour behind the turntables.
    for x,y,c in ((90,510,0),(256,510,0),(387,396,1),(776,511,3),(526,287,1),
                  (217,89,2),(78,238,2),(290,143,4),(624,96,4)):
        for u in (x-21,x+21):
            d.line((u,y-74,u,y-50),fill="#363755",width=2)
            d.line((u-2,y-74,u+2,y-74),fill="#4e4d6e",width=2)
        d.line((x-22,y-50,x+22,y-50),fill="#373750",width=5)
        for side in (-1,1):
            u=x+side*9
            d.rectangle((u-6,y-54,u+6,y-44),fill="#46456a",outline="#11132a")
            d.rectangle((u-4,y-52,u+4,y-49),fill="#656582")
            d.line((u-5,y-43,u+5,y-43),STRUT if late else BULBS[c],3)
            if late:continue
            # Low contrast, to avoid mistaking lights for ride controls.
            a=u+14*side
            col=("#1d303e","#36223b","#202747","#302449","#283543")[c]
            d.polygon([(u-4,y-41),(u+4,y-41),(a+18,y+10),(a-18,y+10)],fill=col)
            d.ellipse((a-18,y+4,a+18,y+16),fill=col,outline="#343452")


def stations(d):
    # Fixed signs sit outside the platform. Count bars correspond to the
    # four stops; the circular live switch and square car are painted last.
    for c,u,v in ((0,138,622),(1,375,622),(2,176,238),(3,780,638),(4,550,125)):
        x=u-26
        for dx in (-12,12):d.line((u+dx,v-11,u+dx,v+5),METAL,4)
        d.rectangle((x,v-39,x+52,v),fill="#343153",outline=INK,width=2)
        d.rectangle((x+4,v-33,x+48,v-11),fill="#202042",outline=SHADES[c],width=2)
        d.rectangle((x-3,v-41,x+55,v-35),fill=SHADES[c],outline=INK)
        d.line((x-1,v-40,x+54,v-40),fill=BULBS[c],width=2)
        for dx in range(-18,19,6):d.line((u+dx,v-6,u+dx+1,v-6),GOLD,2)
        for dx in (-19,19):
            d.line((u+dx,v-29,u+dx,v-16),STRUT,width=2)
            for j in range(c+1):
                d.line((u+dx-1,v-16-j*3,u+dx+1,v-16-j*3),fill=BULBS[c],width=2)
        path=[(-1,-31),(-9,-20),(-2,-20),(-5,-13),(9,-25),(2,-25),(6,-31)]
        d.polygon([(u+a,v+b) for a,b in path],fill=BULBS[c],outline=INK)
        d.line((u-1,v-30,u-7,v-21),WHITE)
    for x,c in ((74,0),(415,1),(248,2),(650,3),(365,4)):
        y=(621,621,237,638,126)[c]
        d.line((x,y-41,x,y+4),INK,width=6)
        d.line((x,y-41,x,y+4),METAL,width=2)
        d.ellipse((x-6,y-45,x+6,y-32),fill=SHADES[c],outline=INK,width=2)
        d.ellipse((x-4,y-43,x+4,y-37),fill=BULBS[c],outline=WHITE)
    # Inlaid direction lines link the arrivals to the next switch. Do
    # not suggest a route across the holes in the left station.
    for x,y,tone in ((186,351,2),(186,397,2),(465,596,1),(456,159,4)):
        d.line((x-6,y+3,x,y-1,x+6,y+3),fill=SHADES[tone],width=5)
        d.line((x-6,y+2,x,y-2,x+6,y+2),fill=BULBS[tone],width=2)
    for x in (687,699):
        d.line((x-2,672,x+2,677,x-2,682),fill=BULBS[3],width=2)
    for x in (207,242):
        d.line((x,676,x,700),fill=SHADES[0],width=4)
        d.line((x,676,x,700),fill=BULBS[0])
    for x in (188,270):
        d.rectangle((x,641,x+5,661),fill=INK,outline=METAL)
        for y in range(644,661,5):d.line((x+2,y,x+3,y),fill=BULBS[0],width=2)


def dais(pic,p,late):
    # Give each platform a lower lip, fittings and a colour register.
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,p.w*16,p.h*16),fill=NIGHT)
    for x in range(0,p.w*16,32):
        for y in range(0,p.h*16,32):
            d.line((x,y,x+32,y+32),fill="#24253b",width=2)
            d.line((x,y+32,x+32,y),fill="#262943",width=2)
            if speckle(x//32,y//32,41)%5==0:
                d.ellipse((x+13,y+13,x+18,y+18),fill="#4d4d69",outline="#121628")
    viaducts(d,p,late)
    if late:
        # The touring show moved next door. The spare track stays dark.
        for j,track in enumerate(NIGHT_RIDES):
            d.line([tuple(x) for x in linepath(track)],fill="#0f1424",width=15,joint="curve")
            pts=[tuple(x) for x in linepath(track)]
            d.line(pts,fill="#474563",width=10,joint="curve")
            d.line(pts,fill="#292c45",width=5,joint="curve")
            for i,(x,y) in enumerate(pts[::4]):
                d.rectangle((x-1,y-1,x+1,y+1),fill="#666381" if i%3 else "#494e70")
    for r in p.data["unova_mechanisms"]:steel(d,r["rail_px"],r["lamp"])
    labels,_=ndimage.label(p.dry)
    bands={labels[y,x]:n for x,y,n in [(13,44,0),(29,36,1),(12,25,2),(45,42,3),(29,9,4)]}
    for x,y in sorted(coords(p.dry),key=lambda q:q[::-1]):
        v=16*y;u=16*x
        c=bands[labels[y,x]]
        if y+1<p.h and not p.dry[y+1,x]:
            d.rectangle((u,v+13,u+15,v+22),fill=STRUT,outline=INK)
            d.rectangle((u+3,v+17,u+11,v+19),fill=SHADES[c])
            if x%3==1:d.line((u+4,v+17,u+10,v+17),fill=BULBS[c])
        d.rectangle((u,v,u+15,v+15),fill="#6b6580" if late else "#56546f")
        d.line((u,v,u+15,v),fill="#82809a")
        d.line((u,v+1,u,v+15),fill="#646680")
        d.point((u+2,v+3),fill=METAL)
        for i,(dx,dy) in enumerate([(0,-1),(1,0),(0,1),(-1,0)]):
            if p.inside((x+dx,y+dy)) and p.dry[y+dy,x+dx]:continue
            def q(a,b):return [(u+a,v+b),(u+15-b,v+a),(u+15-a,v+15-b),(u+b,v+15-a)][i]
            for k,t in enumerate([INK,SHADES[c],BULBS[c],STRUT]):
                d.line([q(0,k),q(15,k)],fill=t)
            if (x+y)%2==0:d.line([q(6,2),q(9,2)],fill=WHITE)
    if not late:stations(d)
    if late:
        # Low bands guide the visitor from the ticket window to either
        # loading pad. Dark unused track has no lights or arrow heads.
        for color,path in [(0,[(243,668),(280,668),(280,651)]),
                           (2,[(223,668),(168,668),(168,651)]),
                           (3,[(210,453),(210,288),(267,288)]),
                           (1,[(363,660),(373,676),(483,676)])]:
            d.line(path,fill=INK,width=6,joint="curve")
            d.line(path,fill=SHADES[color],width=4,joint="curve")
            d.line(path,fill=BULBS[color],width=1,joint="curve")
        for x,color in ((168,2),(280,0)):
            d.line((x-6,655,x,648,x+6,655),fill=BULBS[color],width=3)
            d.line((x-6,655,x,648,x+6,655),fill=WHITE)
        # Ticket kiosk set back from the platform. Fixed posts and
        # recessed doors never compete with the two active carriage pads.
        for u,v,c in ((230,619,0),(89,619,2),(44*16,41*16,1)):
            d.rounded_rectangle((u-21,v-35,u+21,v+2),4,fill="#313253",outline=INK,width=2)
            d.rectangle((u-18,v-27,u+18,v-7),fill=SHADES[c],outline=METAL)
            for dx in (-13,-5,3,11):
                d.rectangle((u+dx,v-24,u+dx+3,v-11),fill=WHITE,outline=INK)
                d.line((u+dx,v-16,u+dx+2,v-16),fill=GOLD)
            d.rectangle((u-23,v-32,u+23,v-27),fill=SHADES[c],outline=INK)
            d.line((u-21,v-30,u+21,v-30),fill=BULBS[c])
            for dx in (-15,-8,0,8,15):d.rectangle((u+dx,v-4,u+dx+2,v-3),fill=GOLD)
        for u in (410,502):
            d.line((u,144,u,174),fill=SHADES[4],width=5)
            d.line((u,144,u,174),fill=BULBS[4],width=2)
        for v in (153,164):
            d.line((448,v+4,456,v,464,v+4),fill=WHITE,width=2)
    for r in p.data["unova_mechanisms"]:
        # Show the recessed guides, too. The last few feet of the rails
        # run along the loading platform and stop before its control.
        for end in [False,True]:
            run=[]
            for u,v in (reversed(r["rail_px"]) if end else r["rail_px"]):
                run.append((u,v))
                if not p.dry[v//16,u//16]:break
            if len(run)>1:
                d.line(run,fill=INK,width=9,joint="curve")
                d.line(run,fill=SHADES[r["lamp"]],width=6,joint="curve")
                for x,y in run[::2]:d.rectangle((x-1,y-1,x+1,y+1),fill=BULBS[r["lamp"]])
    stage(d,456,108,23,("#598576","#9cd488","#574875"),0)
    for r in p.data["unova_mechanisms"]:
        c=r["lamp"]
        # The rails finish on top of the deck at the marked squares.
        for end in ["from","to"]:lit_pad(d,*r[end],c)
        if r.get("switch_at") and not late:lit_pad(d,*r["switch_at"],c,True)
    d.rounded_rectangle((208,718,255,735),3,fill="#ad4453",outline=INK)
    for u in (211,250):d.line((u,719,u,733),fill=GOLD)
    d.line((224,722,231,727,238,722),fill=WHITE,width=2)


@district("bw","bw_gym_nimbasa",yards=False)
@district("b2","nimbasa_old_gym",yards=False)
def rides(p):
    late=p.region=="b2"
    p.data["name"]="雷文市·旧道馆" if late else "雷文市道馆"
    p.art["camera_bounds"]=[0,0,57*16,56*16]
    p.art["funfair"]="heritage" if late else "coaster"
    if late:
        p.art["field_framing"]={"zoom":1.65,"views":[[14,42,13,10,44,1.31],
            [26,41,11,10,21,1.28],[39,42,11,10,18,1.32],[15,15,10,12,28,1.35]]}
    else:
        p.art["field_framing"]={"zoom":1.55,"views":[[12,42,12,9,34,1.35],[15,17,10,11,25,1.38],
            [29,36,10,8,27,1.38],[45,41,10,10,17,1.40],[28,8,8,6,35,1.42]]}
    start(p,(14,43),[(28,7),(27,7),(29,7),(26,9),(30,9),(28,10)])
    for w in p.warps:
        w["source_warp"]=w.get("source_warp","").replace("mechanism_runway","mechanism_coaster")
    for n,route in enumerate(OLD_RIDES if late else NIGHT_RIDES):
        row=p.data["unova_mechanisms"][n]
        assert row["from"]==list(route[0]) and row["to"]==list(route[-1])
        row.update(kind="coaster",lamp=n,rail_px=linepath(route))
        if late:row.pop("switch_at",None)
    p.road[p.dry]="slate"
    p.linking([(14,44),(12,44),(13,43),(11,41),(5,41),(16,40)])
    p.linking([(29,34),(28,38),(28,41),(22,41)])
    p.linking([(13,17),(10,18),(11,26),(15,29),(16,18)])
    p.linking([(40,42),(45,42),(48,41),(50,43)])
    p.linking([(22,10),(27,10),(34,10),(29,7),(28,6),(26,4)])
    p.reserved.discard((15,43))
    if late:
        local(p,15,43,"工作人员","左边的车去上层，右边的车绕旧站台一圈。小菊儿现在在乐园的东边。",187)
        neighbors(p,{(10,28):("乘客","旧线还在开！沿着蓝边站台往北，换乘紫色小车就能上楼。")})
    else:
        local(p,15,43,"向导","从左边的青色小车出发。踩下圆形按钮，再乘同色小车去下一站。往回坐随时可以。",187)
    p.npcs[-1]["unova_local_id"]=3 if late else 1
    p.depth.append(lambda pic:dais(pic,p,late))


def fan(d,u,v,key,sign=False):
    # Spectators sit below the runway, looking towards its centre.
    hair=["#58455a","#895451","#49436a","#ab7c58","#536480"][key%5]
    coat=["#74658c","#43638b","#885472","#729084","#a07a5a","#6b6698"][(key//3)%6]
    face=["#b78475","#d39678","#e6ac83","#c7917c"][(key//2)%4]
    d.rounded_rectangle((u-6,v+1,u+5,v+9),3,fill=coat,outline=INK)
    d.rectangle((u-4,v-6,u+4,v+3),fill=face,outline=INK)
    d.rounded_rectangle((u-6,v-9,u+5,v-2),3,fill=hair,outline=INK)
    if key%2:d.line((u-4,v-6,u,v-6,u+1,v-7,u+3,v-7),fill=METAL)
    for x in (u-2,u+2):d.line((x,v-1,x,v),fill=INK)
    if sign:
        d.line((u+6,v+6,u+7,v-6),fill=METAL,width=2)
        d.line((u+7,v-4,u+8,v-11),fill=BULBS[key%5],width=2)
    elif key%3==0:
        d.rectangle((u-6,v-8,u+4,v-5),fill=coat,outline=INK)
        d.line((u-5,v-4,u+6,v-4),fill=coat,width=2)


def stage_show(pic,p):
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,p.w*16,p.h*16),fill=NIGHT)
    for row,mark in enumerate([50,35,20]):
        tone=[1,2,3][row]
        for sx in [-1,1]:
            centre=248+sx*118
            v=mark*16+8
            d.rounded_rectangle((centre-56,v-97,centre+56,v+103),9,fill=STRUT,outline=INK,width=4)
            d.rectangle((centre-52,v-92,centre+52,v+99),fill="#2a2a46",outline=SHADES[tone],width=2)
            for band in [-3,-2,-1,0,1,2,3]:
                z=v+band*25
                d.line((centre-49,z+9,centre+48,z+9),fill="#161831",width=4)
                for j in [-2,-1,0,1,2]:
                    seed=speckle(j,mark*sx,band+51)
                    if seed%6:fan(d,centre+19*j,z-3+seed%3,seed%55,seed%6==1)
            for n in [-1,1]:
                y=v+103*n
                d.rectangle((centre-50,y-5,centre+50,y+5),fill=STRUT,outline=INK)
                for x in range(centre-45,centre+48,11):d.ellipse((x-2,y-2,x+2,y+2),fill=BULBS[tone] if x%2 else GOLD)
        for x in [194,302]:
            d.rectangle((x-7,v-108,x+7,v+109),fill=INK,outline=STRUT)
            for i in range(-6,7):
                v0=v+16*i
                d.line((x-6,v0-8,x+6,v0+8),fill=STRUT,width=2)
                d.line((x+6,v0-8,x-6,v0+8),fill=STRUT,width=2)
            for s in [-1,1]:d.line((x+s*6,v-108,x+s*6,v+109),fill=METAL,width=2)
    # Work lights face down at the three trainer marks, opening up
    # into the circular stage in the north and the ticket apron below.
    for y,x in [(1,90),(1,400),(2,49),(2,438)]:
        for i in range(0,4):
            d.line((x+i*6,0,x+i*6,113),fill="#643450" if i%2 else "#97495f",width=6)
        d.line((x-3,106,x+20,106),fill=GOLD,width=2)
    for x,y in sorted(coords(p.dry),key=lambda q:q[::-1]):
        u=x*16;v=y*16
        c=1 if y>=43 else 2 if y>=28 else 3 if y>=13 else 4
        tone="#666887" if (x+y)%2 else "#616783"
        if y<8:tone="#7a7092"
        d.rectangle((u,v,u+15,v+15),fill=tone,outline="#515974")
        d.line((u+1,v+1,u+14,v+1),fill="#9393aa")
        d.line((u+2,v+10,u+9,v+3),fill="#737797")
        if not p.dry[y+1,x]:
            d.rectangle((u,v+13,u+15,v+21),fill=SHADES[c],outline=INK)
            d.line((u,v+14,u+15,v+14),fill=BULBS[c])
        if not p.dry[y-1,x]:d.line((u,v+1,u+15,v+1),fill=GOLD,width=2)
        for sx in [-1,1]:
            if p.dry[y,x+sx]:continue
            a=u if sx==-1 else u+15
            for i,color in enumerate([INK,WHITE,BULBS[c],SHADES[c]]):
                d.line((a-i*sx,v,a-i*sx,v+15),fill=color)
    for x in [120,376]:
        d.rectangle((x-22,4,x+21,27),fill=STRUT,outline=INK)
        for i in range(-2,3):
            u=x+7*i
            d.rectangle((u-2,9,u+2,22),fill="#191833")
            d.rectangle((u-2,14+(i%3),u+2,22),fill=BULBS[i+2])
    for i,y in enumerate([50,35,20]):
        stage(d,248,y*16+8,19,(SHADES[i+1],BULBS[i+1],NIGHT),1)
    stage(d,248,82,32,(SHADES[4],BULBS[4],"#605674"),0)
    for y in [11,26,41,54]:
        v=y*16+8
        for i in (0,5):
            d.line((242,v+2+i,248,v-2+i,254,v+2+i),fill=WHITE,width=2)
    d.rectangle((224,960,271,975),fill="#b64c5b",outline=INK)
    for x in [227,268]:d.line((x,961,x,974),fill=GOLD)
    d.line((241,965,248,970,255,965),fill=WHITE,width=2)


@district("b2","b2_gym_nimbasa",yards=False)
def stage_floor(p):
    # The extra projected cell at (32,2) belonged to a completely
    # empty matrix. There is no receiving platform next to the runway.
    for row in p.data["unova_mechanisms"]:
        assert row["kind"]=="runway" and row["to"]==[32,2]
        for q in (tuple(row["from"]),tuple(row["to"])):
            p.ports.discard(q);p.reserved.discard(q)
    p.arrivals=p.arrivals-{(24,2),(32,2)}
    p.warps[:]=[r for r in p.warps if r["to"]["map"]!=p.data["id"]]
    p.data["unova_mechanisms"]=[]
    p.art["funfair"]="runway"
    p.art["camera_bounds"]=[3*16,0,28*16,63*16]
    start(p,(15,58),[(15,5),(12,5),(18,5),(11,6),(19,6),(15,7)])
    blank_cells(p,*PADDING[63])
    p.road[p.dry]="quay"
    p.reserved.discard((17,58))
    local(p,17,58,"向导","沿伸展台往前走。和红、蓝、紫三盏聚光灯下的模特对战，让整条路亮起来。",187)
    p.npcs[-1]["unova_local_id"]=1
    p.linking([(14,59),(15,59),(16,59),(17,57),(15,51),(14,49),(15,36),(16,34),
               (15,21),(14,19),(15,6),(11,4),(6,2),(24,2),(18,5),(15,5)])
    p.depth.append(lambda pic:stage_show(pic,p))


from .pastures import patch
from .plan import ROOT
from .districts import support,pads
from .riverways import survey,checkpoint
from .sanctuary import grove_edge
from .promenades import fountain
from .skyway import seat


def create():
    # A pink communicator lying screen up. Keep it separate from the
    # background, so that picking it up removes both the art and the hit box.
    art=Image.new("RGBA",(16,16))
    d=ImageDraw.Draw(art)
    d.ellipse((1,9,15,15),fill=(46,49,54,76))
    d.polygon([(2,7),(10,3),(14,9),(7,14),(2,10)],fill="#ad5273",outline=INK)
    d.polygon([(2,7),(10,2),(14,8),(6,12)],fill="#ff92a6",outline=INK)
    d.polygon([(4,7),(9,4),(11,7),(6,10)],fill="#9bf2f3",outline="#4f6292")
    d.line((12,0,12,4),fill="white")
    d.line((10,2,14,2),fill="white")
    d.point((12,9),fill=WHITE)
    art.save(ROOT/"assets/emerald/field/lost_handset.png")


def palace(d,u,v,live):
    """Full proscenium with recessed foyer and a high two-tier marquee."""
    dark,c,light=("#563370","#a35991","#fc9caa") if live else ("#32467b","#3c83ac","#65c6d1")
    body="#d8b38a" if live else "#7cb8b4"
    def r(l,t,w,h,fill,edge=None):
        d.rectangle((u+l,v+t,u+l+w-1,v+t+h-1),fill=fill,outline=edge)
    def bulbs(l,t,w,col):
        for j in range(l,l+w,6):
            r(j-1,t-1,4,4,dark)
            r(j,t,2,2,col if (j-l)%12 else WHITE)
    def pane(x,y,h):
        r(x,y,13,h,INK);r(x+1,y+1,11,h-3,"#285074")
        r(x+1,y+2,11,h//2,"#68aad4")
        r(x+2,y+2,2,h-5,"#a7f4eb");r(x+6,y,1,h,dark)
        r(x-1,y+h-2,15,4,"#e7d6ae",INK)
    # Beam shadow and the pair of set-back side galleries.
    d.rounded_rectangle((u-87,v-10,u+93,v+4),4,fill="#638259")
    for s in (-1,1):
        x=-85 if s<0 else 45
        r(x,-62,41,60,body,INK)
        r(x+1,-21,39,19,"#a68172")
        r(x,-9,41,7,"#66567e",INK)
        r(x+1,-6,39,2,"#8c8393")
        r(x+1,-63,39,23,"#976e68")
        for i in (5,22):
            pane(x+i,-39,24)
        r(x-1,-52,43,6,GOLD,INK)
        r(x-2,-65,45,14,c,INK)
        r(x,-62,41,2,light)
        r(x,-56,41,4,dark)
        bulbs(x+1,-55,41,GOLD)
        if live:
            a=x+19
            for j in (-1,0,1):
                y=-97 if j==0 else -86
                r(a+10*j-5,y,12,-65-y,dark,INK)
                r(a+10*j-3,y+1,4,-66-y,c)
                r(a+10*j-4,y+4,10,4,GOLD,INK)
                r(a+10*j-4,y+11,10,2,light)
                r(a+10*j-1,y-3,3,3,GOLD)
        else:
            d.polygon([(u+x-2,v-65),(u+x+5,v-83),(u+x+35,v-83),(u+x+42,v-65)],fill=dark,outline=INK)
            for j in range(3):
                r(x+6-j*2,-81+5*j,29+4*j,4,c)
                r(x+6-j*2,-81+5*j,29+4*j,1,light)
            r(x+17,-98,2,15,INK)
            d.polygon([(u+x+19,v-98),(u+x+35,v-94),(u+x+19,v-90)],fill="#eb5554",outline=INK)
    r(-48,-78,97,78,"#f2d399",INK)
    r(-47,-65,95,9,dark)
    r(-47,-56,95,5,"#b1826c")
    r(-47,-23,95,20,"#cd9877")
    r(-48,-7,97,6,"#7a5e76",INK)
    r(-47,-6,95,2,"#aaa0a2")
    for s in (-1,1):
        x=29*s
        pane(x-6,-42,29)
        r(x-7,-33,15,2,dark)
        for a in (s*42,s*18):
            r(a-3,-54,7,49,WHITE,INK)
            r(a+1,-52,2,45,"#bf947a")
            r(a-5,-10,11,9,dark,INK);r(a-4,-9,9,3,c)
            r(a-5,-52,11,8,GOLD,INK)
    r(-14,-41,29,41,dark,INK)
    r(-12,-37,25,37,"#111e36",INK)
    for x in (-10,8):
        r(x,-34,3,33,"#2a476e")
        r(x,-31,2,17,"#427696")
    r(-12,-38,25,3,GOLD)
    r(-11,-2,23,3,"#b6abad",INK)
    r(-15,-8,3,7,"#ffe895")
    r(13,-8,3,7,"#ffe895")
    # Lit arch above the lower roof, crease on the raised lip.
    for rad,col in ((56,INK),(54,dark),(51,c),(49,light),(46,c),(35,dark)):
        d.pieslice((u-rad,v-67-rad,u+rad,v-67+rad),180,360,fill=col)
    for n in range(-4,5):
        angle=n*.30
        a=math.sin(angle);b=math.cos(angle)
        d.line((u+round(a*37),v-67-round(b*37),u+round(a*50),v-67-round(b*50)),fill=dark,width=2)
        r(round(a*51)-1,-68-round(b*51),3,3,GOLD)
    r(-57,-77,115,21,dark,INK);r(-55,-76,111,6,c);r(-55,-75,111,2,light)
    r(-56,-61,113,4,GOLD,INK);bulbs(-52,-66,109,"#ffce6d")
    r(-22,-50,45,12,dark,INK)
    for i in range(7):
        r(-20+6*i,-49,5,8,light if i%2==0 else WHITE)
    r(-23,-41,47,3,GOLD,INK)
    stage(d,u,v-78,23,(light,WHITE,dark),int(live))


def plaza_art(p,pic,late):
    d=ImageDraw.Draw(pic)
    palace(d,39*16+8,159,False)
    if late:palace(d,71*16+8,159,True)
    u,v=54*16+8,7*16+8
    # Deep reflecting pool. A clear silhouette against open water reads
    # better through the spokes than an equally bright mass of branches.
    for i,c in enumerate(("#2d4855","#a29787","#e1d4b5","#806b79","#4697ad","#286d91","#2f7498")):
        r=102-2*i
        d.ellipse((u-r,v-r,u+r,v+r-8),fill=c)
    for j in range(90):
        x=speckle(j,132,9)%164-82
        y=speckle(j,113,15)%165-84
        if (abs(x)+6)**2+(abs(y)+5)**2>85**2:continue
        d.line((u+x-4,v+y,u+x+2,v+y),fill="#458aab")
        d.line((u+x,v+y-1,u+x+5,v+y-1),fill="#3980a7")
    for x,y in ((-83,11),(-79,18),(79,-17),(73,-28),(8,-83),(-4,-83)):
        d.ellipse((u+x-6,v+y-3,u+x+6,v+y+3),fill="#449278",outline="#215168")
        d.line((u+x-3,v+y-2,u+x+4,v+y-2),fill="#86c378")
    # Inside the sight line the feet splay out beyond the rotating rim.
    for sign in (-1,1):
        for width,shade in ((13,INK),(10,"#6c6095"),(6,"#aea6b7"),(2,WHITE)):
            d.line((u+3*sign,v,u+59*sign,v+99),fill=shade,width=width)
        x=u+59*sign
        d.rounded_rectangle((x-10,v+86,x+10,v+112),3,fill=STRUT,outline=INK,width=2)
        d.rectangle((x-8,v+91,x+8,v+102),fill="#8c8c9d",outline=INK)
        d.rectangle((x-8,v+93,x+8,v+96),fill=WHITE)
    for k,color in enumerate((INK,"#8f7f99","#e0c8bd",STRUT,"#b3aabe")):
        d.rectangle((u-49,v+93+4*k,u+49,v+96+4*k),fill=color,outline=INK)
    for x in range(-43,44,8):
        d.rectangle((u+x,v+94,u+x+2,v+96),fill=WHITE if x%3 else GOLD)
    for x in (-45,43):
        d.rectangle((u+x-3,v+77,u+x+4,v+106),fill=STRUT,outline=INK)
        d.ellipse((u+x-5,v+74,u+x+6,v+85),fill=GOLD,outline=INK)
    # The raised medallion at the centre of the street show is floor,
    # so the dancers and spectators can actually stand on it.
    if late:
        stage(d,84*16+8,24*16+8,38,("#f8b094",WHITE,"#b45a63"),0)
    for x,y,i in [(16,10,1),(29,15,0),(34,14,2),(44,14,2),(49,17,3),(59,17,3)]+(
            [(65,14,1),(77,14,1),(81,21,4),(87,21,4)] if late else []):
        # Small pennants on a paired support, never across the walkway.
        a=x*16+8;b=y*16+10
        d.ellipse((a-6,b-1,a+7,b+3),fill="#689058")
        d.rectangle((a-2,b-35,a+2,b),fill=STRUT,outline=INK)
        d.line((a-1,b-34,a-1,b-1),fill=WHITE)
        d.rectangle((a-5,b-5,a+5,b),fill="#b4b2bb",outline=INK)
        d.rectangle((a-7,b-35,a+7,b-33),fill=INK)
        d.ellipse((a-3,b-40,a+3,b-34),fill=GOLD,outline=INK)
        d.polygon([(a-6,b-32),(a+6,b-32),(a+6,b-13),(a,b-17),(a-6,b-13)],fill=BULBS[i],outline=INK)
        d.polygon([(a,b-29),(a+4,b-25),(a,b-21),(a-4,b-25)],fill=WHITE,outline=SHADES[i])


@each([64])
def fairground(p):
    late=p.region=="b2"
    p.data["name"]="雷文市·游乐园"
    p.base="lawn"
    p.path="promenade"
    p.kerb=("promenade","lawn")
    p.land.fill("lawn")
    p.art["funfair"]="wheel"
    p.art["field_framing"]={"zoom":1.25,"views":[[39,12,16,12,56],[54,16,14,12,124,1.0]]+([[71,12,16,12,56]] if late else [])}
    p.art["camera_bounds"]=[3*16,0,(94 if late else 64)*16,32*16]
    retire(p,"32eef127","76646096")
    park=patch(p,(9,12,16,12),(10,10,19,16),(14,9,29,20),(17,7,26,18),
               (18,17,27,23),(20,20,34,25),(24,8,34,17),(26,17,47,22),
               (31,10,47,18),(46,12,48,17),(47,15,61,22),(44,21,61,24),
               (47,20,61,26),(36,21,45,24),(38,22,43,25))
    if late:
        park|=patch(p,(60,12,78,19),(65,10,77,15),(62,18,73,25),(67,21,77,26),
                    (75,16,87,23),(80,14,85,18),(78,18,89,26),(80,23,87,28),
                    (76,23,82,26))
    empty=np.zeros_like(park)
    survey(p,~park,empty,empty,empty)
    start(p,(13,12),[(53,16),(48,16),(55,16),(50,19),(38,18),(54,16)])
    grove_edge(p,~park)
    p.land[~park]="fern"
    # The fountain divides the flow. The northern branch reaches the
    # galleries, while the quiet southern loop has seating and viewpoints.
    p.lane(3,(10,12),(17,12),(20,11),(24,11),(29,13),(39,13),(46,17),(54,17))
    p.lane(3,(15,12),(17,15),(20,18),(24,18),(29,13))
    p.plaza("promenade",(17,10,27,19),(34,10,44,16),(48,15,60,20))
    p.square("promenade",(36,10,42,15),(51,15,57,19),(27,21,29,22))
    p.square("promenade",(21,13,23,15))
    p.land[13:16,21:24]="promenade"
    p.lane(2,(22,18),(22,22),(27,23),(32,20),(39,20),(42,19),(46,17))
    p.lane(2,(39,14),(39,20),(40,23),(46,23),(50,24),(58,24),(59,21),(57,18))
    p.square("promenade",(48,24,50,25),(58,23,60,25))
    if late:
        p.lane(3,(55,17),(60,17),(66,14),(71,13),(77,16),(84,16),(84,22))
        p.lane(2,(59,23),(64,22),(69,24),(78,24),(84,24))
        p.lane(2,(71,13),(71,24))
        p.lane(2,(87,18),(84,18))
        p.square("promenade",(68,10,74,14))
        p.plaza("promenade",(66,10,76,16),(79,20,89,28))
    checkpoint(p,9,12,"left",1)
    pads(p,(39,10))
    p.depth.append(lambda pic:coloured_walk(pic,late))
    support(p,cells(31,9,33,9))
    exhibit(p,31,9,"苹果糖车挂着歇业牌。车边的彩砖路绕过喷泉，沿南边的花坛通到摩天轮。")
    p.square("promenade",(28,12,32,14),(44,16,48,17),(37,18,40,20),(47,17,59,18),(53,19,54,20),(40,16,44,19),(36,16,42,17),(45,18,50,19),(31,12,34,14))
    p.bed("iris",(47,23,48,23),(40,21,40,21),(49,22,50,22),(31,10,31,10))
    p.bed("mix",(15,15,16,16),(21,8,22,8),(26,9,26,10),(44,11,46,11),
          (43,18,45,18),(51,21,53,21),(60,21,60,22))
    if late:
        p.bed("mix",(70,16,70,19),(73,16,73,19),(81,19,82,19),(86,19,86,20))
        p.square("promenade",(61,15,65,16),(76,14,78,15),(83,17,85,21),(60,21,61,23))
    fountain(p,22,14)
    support(p,cells(21,13,23,15))
    supports=[(16,10),(29,15),(34,14),(44,14),(49,17),(59,17)]
    if late:
        pads(p,(71,10))
        supports.extend([(65,14),(77,14),(81,21),(87,21)])
    support(p,set(supports))
    for x in (39,71) if late else (39,):
        p.bed("rose",(x-5,10,x-3,10),(x+3,10,x+5,10))
    p.bed("iris",(12,10,14,10),(11,15,13,15),(16,17,17,19),(19,8,20,8),
          (23,8,25,8),(27,18,28,19),(30,17,32,17),(37,23,38,24),
          (47,21,49,21),(54,21,56,21))
    p.bed("rose",(24,20,26,20),(32,15,33,15),(42,16,43,16),
          (35,18,36,18),(51,26,57,26),(50,15,50,16),(58,15,58,16))
    rail(p,"hedge",(15,9,17,9),(27,9,30,9),(26,21,28,21),(31,16,34,16),
         (36,24,37,24),(47,20,49,20),(55,20,57,20))
    rail(p,"white",(21,25,31,25),(39,25,43,25),(48,26,50,26),(58,26,61,26))
    seat(p,19,21,"喷泉的水声盖过了轨道的轰鸣。你坐着歇了一会儿。")
    seat(p,33,19,"突然传来一阵尖叫。过山车已经绕到了屋子后面。")
    seat(p,52,22,"彩色车厢慢慢转过树梢。你数了数，一共有十个。")
    if late:
        seat(p,65,20,"远处的灯光一盏接一盏亮起，又轮到一位模特登场。")
        seat(p,81,16,"两个小孩在练习转圈，刚好转了同样多的圈数。")
        p.bed("iris",(61,12,63,13),(63,18,66,18),(69,16,69,20),
              (74,16,74,20),(80,19,81,20),(87,19,88,20),(82,28,86,28))
        p.bed("rose",(68,25,69,25),(74,22,76,22),(78,18,80,18),(88,23,89,26))
        rail(p,"hedge",(68,17,68,20),(75,17,75,20),(80,14,85,14))
        rail(p,"white",(67,26,76,26),(80,28,81,28),(87,28,87,28))
        notice(p,73,11,"雷文市道馆　电光伸展台\n馆主小菊儿。想看走秀，请从正门进场。")
        p.reserved.discard((83,25))
        local(p,83,25,"小舞者","转到星星的尖角上，右脚一收，停！",8,"right")
        p.npcs[-1]["unova_local_id"]=7
    notice(p,14,11,"雷文游乐园\n东边是过山车和摩天轮。沿着南边的花园散步，也能绕回来。")
    notice(p,37,11,"旧雷文道馆　过山车照常运行。\n新道馆在摩天轮东边。" if late else "雷文市道馆　过山车入口\n每次换车前，记得找找站台旁的开关。")
    notice(p,56,15,"摩天轮　会合点\n请在金色的小灯下等候。")
    p.objects[-1]["wheel_stop"]=True
    for obj in p.objects:
        if obj.get("bridge_seat"):obj["seat_prompt"]="在花园的长椅上坐一会儿吗？"
    local(p,23,9,"园丁","我喜欢从喷泉这边看摩天轮。风一大，水珠里也会映出车厢的颜色。",24)
    neighbors(p,{(28,11):("游客","排队时还笑我胆小，刚下车他就想坐长椅了。"),
        (39,17):("游客","能不能告诉我喷泉在哪？一下车我就分不清方向了。"),
        (32,11):("观众","有人在站台上按了开关。看，灯变色了！"),
        (29,10):("乘客","往东走，过山车还在老地方。"),
        (34,11):("乘客","那边石板上有什么东西亮了一下，好像是个小屏幕。"),
        (67,13):("观众","刚从旧馆过来？这里的灯光会跟着模特一起走。"),
        (76,13):("观众","今天的压轴是小菊儿。我想在前排等她。"),
        (85,25):("小舞者","我们轮流站上那颗星星。再来一遍！")})
    for person in p.npcs:
        if person["at"]==[34,11]:
            person.update(seal="us_b2_phone",sealed=person["lines"][0],
                          lines=["失物找回来了？这边的摩天轮下最适合碰面。"])
    if not late:
        p.data["unova_staging"]={
            "u1_ferris":{"story":[53,16],"guest1":[48,16]}}
        guests(p,"u1_father","u1_ferris",[(46,16,98,"right","等离子队员","快点！那边有训练家过来了！")])
    p.linking([(10,12),(16,12),(22,11),(28,13),(39,11),(39,19),(31,21),(23,22),
               (20,18),(16,12),(48,17),(53,17),(59,24),(49,24),(40,23),(39,14)])
    if late:
        p.linking([(54,17),(70,13),(71,11),(84,16),(84,24),(71,24),(65,22),(59,24)])
    p.depth.append(lambda pic:plaza_art(p,pic,late))

def carousel(d,u,v):
    # An inlaid sun dial around the fountain. Draw before its water jets.
    for r,c,w in ((50,"#a18769",1),(49,"#f4d48c",2),(47,"#dab584",3),(43,"#fff0b8",2),
                  (41,"#a18769",1),(36,"#d5ad78",1)):
        d.ellipse((u-r,v-r,u+r,v+r),outline=c,width=w)
    for j in range(24):
        th=j*math.pi/12
        c=SHADES[j//3%5] if j%3==0 else "#b28b69"
        n=3 if j%3==0 else 1
        x=u+round(math.cos(th)*45);y=v+round(math.sin(th)*45)
        d.polygon([(x-n-1,y),(x,y-n-1),(x+n+1,y),(x,y+n+1)],fill=c,outline="#fce8af")
        if j%3==0:
            x=u+round(math.cos(th)*32);y=v+round(math.sin(th)*32)
            d.ellipse((x-3,y-3,x+3,y+3),fill="#bf9874",outline=WHITE)
            d.line((x-1,y,x+1,y),fill=GOLD)


def handcart(d,u,v):
    d.ellipse((u-23,v-5,u+23,v+2),fill="#50795e")
    d.rectangle((u-22,v-13,u+22,v-6),fill="#d28652",outline=INK)
    for a in (u-20,u+20):
        d.line((a,v-34,a,v-5),fill=INK,width=3)
        d.line((a,v-33,a,v-6),fill=GOLD)
        d.ellipse((a-3,v-20,a+3,v-14),fill=GOLD,outline="#8c4549")
    for a in (u-11,u+10):
        d.line((a,v-28,a,v-3),fill=INK,width=3)
        d.line((a,v-28,a,v-3),fill=GOLD)
    d.rectangle((u-14,v-15,u+13,v-5),fill="#a84d56",outline=INK)
    d.rectangle((u-15,v-15,u+14,v-12),fill="#ffc88a",outline=INK)
    d.line((u-10,v-9,u+10,v-9),fill=GOLD)
    for a in (u-9,u+8):
        d.ellipse((a-4,v-7,a+4,v+1),fill=STRUT,outline=INK)
        d.ellipse((a-2,v-5,a+2,v-1),fill=GOLD,outline=WHITE)
    for i,c in enumerate((GOLD,"#f39092","#aedf9c",GOLD)):
        x=u-8+i*5
        d.ellipse((x-2,v-20-(i%2)*2,x+2,v-16),fill=c,outline="#a04b51")
        d.point((x-1,v-19),fill=WHITE)
    for i in range(7):
        a=u-24+i*7
        d.polygon([(a,v-24),(a+4-i,v-37),(a+10-i,v-37),(a+7,v-24),
                   (a+4,v-21),(a+2,v-21)],fill=WHITE if i%2 else "#e2605c",outline="#814959")
    d.line((u-20,v-37,u+21,v-37),fill=INK)
    d.line((u-18,v-38,u+20,v-38),fill=GOLD)


def coloured_walk(pic,late):
    d=ImageDraw.Draw(pic)
    carousel(d,22*16+8,14*16+8)
    handcart(d,32*16+8,9*16+14)
    for x,y,i in [(39,13,2),(54,17,4)]+([(71,13,3)] if late else []):
        a=x*16+8;b=y*16+8
        d.ellipse((a-16,b-13,a+16,b+13),fill="#d7b887",outline="#bb9566")
        d.ellipse((a-14,b-11,a+14,b+11),fill=SHADES[i],outline=WHITE,width=2)
        if i==4:
            for j in range(6):
                t=j*math.pi/3
                d.line((a,b,a+round(math.cos(t)*10),b+round(math.sin(t)*8)),fill=GOLD,width=2)
        else:
            for j in (-4,4):
                d.line((a+j-3,b+2,a+j,b-2,a+j+3,b+2),fill=GOLD,width=2)
    for x,y in ((25,23),(32,20),(41,20),(64,22),(71,20),(79,24)):
        if not late and x>61:continue
        u=x*16+8;v=y*16+7
        for j,c in enumerate((GOLD,"#86afb4","#cd755e")):
            a=u+j*8-8
            d.polygon([(a-3,v),(a,v-4),(a+3,v),(a,v+4)],fill=c,outline="#c59d7f")
