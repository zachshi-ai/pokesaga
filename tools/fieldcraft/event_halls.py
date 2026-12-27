"""Non-overworld rooms shared by the service panels and the field viewer.

Coordinates are in movement cells. Everything that stands in an aisle
is included in the same collision mask used to validate the return path.
"""
from pathlib import Path
import json
from collections import deque

import numpy as np
from PIL import Image, ImageDraw

from .habitation import leaf, sofa
from .domestic import INDIGO, BERRY, PINE
from .plan import pack, write_json
from .tiles import ROOT, surface, speckle

OUT=ROOT/"assets/visits"
NAVY="#22283d";BLUE="#374760";GOLD="#e7b057";IVORY="#fff2b8";MINT="#85ecd5"


class Room:
    """A local instance retains the original file and regional ID.
    It is opened by an activity, never from the normal road network."""
    def __init__(self,mid,w,h,spawn,era="sinnoh",origin=(0,0),surface_name="quay"):
        folder="platinum_native/maps" if era=="sinnoh" else "unova_native/"+era
        self.file=ROOT/"content"/folder/(mid+".json")
        self.data=json.loads(self.file.read_bytes())
        self.mid=mid
        self.spawn=spawn
        self.ox,self.oy=origin
        self.w,self.h=w,h
        self.width=w*16
        self.height=h*16
        self.floor=Image.new("RGBA",(self.width,self.height),NAVY)
        self.d=ImageDraw.Draw(self.floor)
        self.painter=surface_name
        sx,sy=self.data["size"]
        assert self.ox+w<=sx and self.oy+h<=sy,(mid,sx,sy)
        self.solid=np.ones((sy,sx),np.uint8)
        self.doors=[]
        self.actors=[]
        self.more={}
        self.mechanics={}
        self.fill(1,2,w-2,h-2)

    def coord(self,x,y):
        return [x+self.ox,y+self.oy]

    def fill(self,l,t,r,b,material=None):
        for y in range(t,b+1):
            for x in range(l,r+1):
                self.solid[y+self.oy,x+self.ox]=0
                self.floor.paste(surface(material or self.painter,speckle(x,y)%8),(x*16,y*16))

    def block(self,x,y,w=1,h=1):
        u,v=self.coord(x,y)
        self.solid[v:v+h,u:u+w]=1

    def plant(self,x,y,kind=0):
        self.block(x,y)
        leaf(self.d,x,y,kind)

    def bench(self,x,y,w,colors=INDIGO):
        self.block(x,y,w)
        sofa(self.d,x,y,w,colors)

    def actor(self,name,x,y,gfx,face="down",flag=""):
        row=dict(name=name,at=self.coord(x,y),platinum_gfx="OBJ_EVENT_GFX_"+gfx,
                 facing=face,role=gfx.lower())
        if flag:row["after"]=flag
        self.actors.append(row)

    def walls(self,tone=INDIGO):
        d=self.d;w=self.width;h=self.height
        _,rim,wall,glow,_=tone
        d.rectangle((6,3,w-7,31),fill=rim,outline=NAVY)
        for u in range(9,w-16,16):
            d.rectangle((u,9,u+14,24),fill=wall,outline=rim)
            d.line((u+1,10,u+12,10),fill=glow)
            d.line((u+1,21,u+12,21),fill=rim)
            if (u//16)%4==1:
                d.rectangle((u+2,12,u+11,19),fill=NAVY,outline=glow)
                d.line((u+4,14,u+9,14),fill=MINT,width=2)
        for y,k in ((5,glow),(6,wall),(23,rim),(24,GOLD),(25,IVORY),(28,wall),(30,NAVY)):
            d.line((8,y,w-10,y),fill=k)
        for x in (6,w-16):
            d.rectangle((x,3,x+9,h-8),fill=wall,outline=NAVY)
            d.line((x+2,4,x+2,h-10),fill=glow)
            d.line((x+7,4,x+7,h-10),fill=rim)
            for y in range(7,h-12,32):
                d.rectangle((x-1,y,x+10,y+4),fill=GOLD,outline=rim)
                d.line((x+1,y+1,x+7,y+1),fill=IVORY)
        d.rectangle((9,h-16,w-10,h-7),fill=rim,outline=NAVY)
        for y,k in ((h-15,glow),(h-12,wall),(h-10,GOLD)):
            d.line((11,y,w-12,y),fill=k)

    def portal(self,x,number=0,tone=INDIGO):
        self.doors.append(self.coord(x,2))
        a=x*16+8;d=self.d
        d.rectangle((a-14,1,a+14,31),outline=NAVY,fill=tone[1])
        d.line((a-12,3,a+12,3),fill=tone[3])
        d.rectangle((a-10,10,a+10,29),outline=NAVY,fill="#30344e")
        for u in (a-9,a+1):
            d.rectangle((u,11,u+8,28),fill="#96a7ae",outline="#627185")
            d.line((u+1,12,u+1,26),fill="#d4ded4")
            d.line((u+1,23,u+6,23),fill="#758293")
            d.line((u+2,15,u+6,15),fill="#46677c",width=3)
        for i in range(max(1,number)):
            u=a-2*(max(1,number)-1)+4*i
            d.rectangle((u-1,6,u+1,7),fill=IVORY)
        d.line((a-12,30,a+12,30),fill=GOLD,width=2)
        d.line((a-10,31,a+10,31),fill=IVORY)
        d.rectangle((a-8,32,a+7,39),fill=tone[2],outline=tone[1])
        d.line((a-4,37,a,34,a+4,37),fill=IVORY,width=2)

    def mat(self,x,tone=INDIGO):
        a=x*16+8;b=self.height-19;d=self.d
        d.rectangle((a-10,b-8,a+9,b+7),fill=tone[1],outline=NAVY)
        d.rectangle((a-8,b-7,a+7,b+5),fill=tone[2],outline=tone[3])
        for y in (b-4,b):
            d.line((a-4,y,a,y+3,a+4,y),fill=IVORY,width=1)

    def save(self,kind,zoom=2):
        w,h=self.data["size"]
        fname=self.mid+".png"
        path=OUT/fname
        path.parent.mkdir(parents=True,exist_ok=True)
        self.floor.save(path,optimize=True)
        name="res://assets/visits/"+fname
        x,y=self.ox*16,self.oy*16
        self.data["hoenn_art"]={"s":[w,h],"t":pack(bytes(w*h*2)),"p":[],
            "biome":"hall","street_layer":[name,x,y],"camera_bounds":[x,y,x+self.width,y+self.height],
            "field_framing":{"zoom":zoom}}
        self.data["physics"]={"size":[w,h],"collision":self.solid.tolist(),**self.mechanics}
        start=self.coord(*self.spawn)
        self.data["spawn"]=start
        self.data["facility_room"]=dict(kind=kind,doors=self.doors,cast=self.actors,**self.more)
        if self.data["warps"]:raise ValueError((self.mid,"unexpected overworld exit"))
        avoid={tuple(r["at"]) for r in self.actors}
        assert len(avoid)==len(self.actors) and tuple(start) not in avoid
        seen={tuple(start)}
        todo=deque(seen)
        assert not self.solid[start[1],start[0]]
        while todo:
            i,j=todo.popleft()
            for v,u in ((j-1,i),(j+1,i),(j,i+1),(j,i-1)):
                if self.solid[v,u] or (u,v) in seen or (u,v) in avoid:continue
                seen.add((u,v))
                todo.append((u,v))
        for gate in self.doors:
            if tuple(gate) not in seen:raise ValueError((self.mid,"no route to",gate))
        for i,j in avoid:
            assert not self.solid[j,i] and set(((i-1,j),(i+1,j),(i,j+1),(i,j-1)))&seen,(self.mid,i,j)
        write_json(self.file,self.data)
        print(self.mid,len(seen),"accessible",len(self.actors),"places",len(self.doors),"gates")


def gold_post(room,x,y):
    room.block(x,y)
    d=room.d;u=x*16+8;v=y*16+11
    d.ellipse((u-7,v-4,u+7,v+2),fill=BLUE)
    d.rectangle((u-4,v-20,u+4,v-1),fill="#bbb8ad",outline=NAVY)
    d.line((u-2,v-15,u-2,v-3),fill=IVORY,width=2)
    for j in (-23,-6):
        d.rounded_rectangle((u-6,v+j,u+6,v+j+6),2,fill=GOLD,outline=BLUE)
        d.line((u-4,v+j+2,u+4,v+j+2),fill=IVORY)
    d.ellipse((u-5,v-28,u+5,v-20),fill=GOLD,outline=NAVY)
    d.ellipse((u-3,v-27,u+2,v-23),fill=IVORY)


def rug(room,box,color):
    x,y,a,b=box
    d=room.d
    for j,fill in enumerate((NAVY,GOLD,color[1],color[2],color[2])):
        d.rounded_rectangle((x+j,y+j,a-j,b-j),max(0,5-j),outline=fill)
    d.rectangle((x+5,y+5,a-5,b-5),fill=color[2])
    for k in range(x+8,a-7,10):
        for v in (y+3,b-3):d.point((k,v),fill=color[3])


def elevator():
    r=Room("sinnoh_battle_tower_elevator",9,9,(4,7),surface_name="teak")
    r.walls()
    r.portal(4)
    rug(r,(32,52,111,121),BERRY)
    r.mat(4,BERRY)
    for x in (1,7):
        r.plant(x,2,1)
        r.plant(x,7)
    r.actor("引导员",6,4,"TEALA","left")
    d=r.d
    d.rounded_rectangle((100,13,116,30),2,fill=BLUE,outline=NAVY)
    for i in range(6):
        u,v=103+i%3*4,16+i//3*6
        d.rectangle((u,v,u+2,v+2),fill=MINT if i<3 else IVORY)
    d.ellipse((58,70,86,98),outline=GOLD,width=2)
    d.polygon([(72,73),(66,90),(72,85),(78,90)],fill=IVORY)
    r.save("lift",2)


def lobby():
    r=Room("sinnoh_battle_tower_battle_salon",17,14,(8,12))
    r.walls(PINE)
    rug(r,(119,39,152,196),PINE)
    r.portal(8,1,PINE)
    r.mat(8,PINE)
    r.actor("接待员",9,3,"TEALA","left")
    for x in (1,15):
        for y in (2,7,12):r.plant(x,y,1)
    for x in (2,12):
        for y in (4,9):
            r.bench(x,y,3,PINE)
            r.plant(x+3,y)
    for x in (6,10):
        gold_post(r,x,7)
    for name,gfx,flag,x,y in [
        ("芽米","CHERYL","s_forest_exit",13,10),("迷露","MIRA","s_mira_done",4,6),
        ("亚玄","RILEY","s_iron_won",11,7),("米依","MARLEY","s_marley_done",2,10),
        ("麦可","BUCK","s_charon_arrested",7,9)]:
        r.actor(name,x,y,gfx,"left" if x>8 else "right",flag)
    r.save("salon",1.5)


def corridor(multi):
    r=Room("sinnoh_battle_tower_corridor"+("_multi" if multi else ""),19 if multi else 23,
           10,(9,8) if multi else (11,8))
    theme=PINE if multi else INDIGO
    r.walls(theme)
    rug(r,(22,67,r.width-22,94),theme)
    for i,x in enumerate([4,14] if multi else [3,7,11,15,19]):
        r.portal(x,i+1,theme)
        r.d.line((x*16+8,42,x*16+8,66),fill=theme[3],width=2)
        if i%2:r.actor("引导员",x+1,3,"TEALA","left")
    for x in range(5,r.w-4,4):gold_post(r,x,7)
    r.mat(r.spawn[0],theme)
    for x in (1,r.w-2):
        r.plant(x,2)
        r.plant(x,8,1)
    r.save("gallery",1.5 if multi else 1.25)


def arena(multi):
    r=Room("sinnoh_battle_tower_"+("multi_" if multi else "")+"battle_room",17 if multi else 15,
           13, (8 if multi else 7,11))
    theme=PINE if multi else INDIGO
    r.walls(theme)
    cx=r.width//2;cy=108
    d=r.d
    rug(r,(43,67,r.width-44,149),theme)
    d.line((47,cy,r.width-48,cy),fill=IVORY,width=2)
    for radius,ink in [(26,IVORY),(22,theme[3]),(12,IVORY),(8,theme[3])]:
        d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),outline=ink,width=2)
    for x in (1,r.w-2):
        for y in (3,10):gold_post(r,x,y)
        r.actor("裁判",x,6,"TEALA","right" if x==1 else "left")
    r.actor("对战塔训练家",r.w//2-int(multi),3,"ACE_TRAINER_F")
    if multi:r.actor("对战塔训练家",r.w//2+1,3,"ACE_TRAINER_M")
    r.doors=[r.coord(r.w//2,8)]
    r.mat(r.w//2,theme)
    r.save("arena",1.5)


def tower():
    elevator()
    lobby()
    for pairs in (False,True):
        corridor(pairs)
        arena(pairs)


def stage():
    r=Room("sinnoh_contest_hall_stage_ongoing_contest",30,17,(15,9),origin=(14,0),surface_name="teak")
    d=r.d
    d.rectangle((0,0,479,152),fill="#262943")
    # A single view of the proscenium is also used by the performance
    # controls. Keep the centre free for the four active contestants.
    for v in range(9,87,5):
        k=v//5
        d.rectangle((14,v,465,v+4),fill=("#283453","#2c3c5a","#344662","#435672")[min(3,k//4)])
    for x in range(24,460,15):
        y=12+speckle(x,3)%39
        d.point((x,y),fill=GOLD)
        if x%4==0:
            d.line((x-2,y,x+2,y),fill=IVORY)
            d.line((x,y-2,x,y+2),fill="#fff6e3")
    cross=Image.new("RGBA",r.floor.size)
    c=ImageDraw.Draw(cross)
    for i,(u,v) in enumerate([(66,139),(148,197),(330,283),(412,341)]):
        c.polygon([(u-4,5),(u+4,5),(v+36,80),(v-34,80)],fill=[(255,202,127,62),(136,236,213,43)][i%2])
    r.floor.alpha_composite(cross)
    for x in range(30,451,30):
        d.rectangle((x-5,2,x+5,13),fill=NAVY,outline="#131f35")
        d.ellipse((x-3,10,x+3,15),fill=IVORY if x%60 else MINT,outline=GOLD)
    for j in range(3):
        v=70+j*7
        d.rounded_rectangle((26-j*5,v,453+j*5,127+j*8),9,outline=NAVY,fill="#762944")
        d.line((30,v+2,450,v+2),fill=GOLD,width=2)
    d.rounded_rectangle((15,76,464,126),6,fill="#bd6359",outline=GOLD,width=2)
    for x in range(22,459,9):
        d.line((x,79,x,122),fill="#b25250")
        d.point((x+1,81),fill=GOLD)
    for a,b,color in [(79,119,"#edac67"),(81,117,"#f3d087"),(83,115,"#f9e6ac")]:
        d.ellipse((120,a,360,b),fill=color,outline="#c58049")
    d.ellipse((206,87,274,111),outline="#eab969",width=2)
    for sign in [-1,1]:
        def at(x):return 239+sign*(239-x)
        for i in range(7):
            u=at(i*10+7)
            d.polygon([(u-7,0),(u+7,0),(at(i*3+16)+6,61),
                       (at(i*5+12)+5,99),(at(i*5+12)-7,101),(at(i*3+16)-5,62)],
                      fill="#7e2945" if i%2 else "#aa4357",outline="#652443")
            d.line((u,0,at(i*3+16),54),fill="#cf5666",width=2)
        a,b=sorted([at(8),at(38)])
        d.rectangle((a,55,b,60),fill=GOLD,outline=NAVY)
        d.line((a,56,b,56),fill=IVORY)
        for x in (at(58),at(98)):
            d.rectangle((x-8,56,x+8,97),fill="#202339",outline="#627288")
            for y in (65,86):
                d.ellipse((x-6,y-6,x+6,y+5),fill=NAVY,outline="#a1a8a4")
                d.ellipse((x-2,y-2,x+2,y+2),fill=GOLD)
        for x in range(8,214,10):
            u=at(x)
            d.ellipse((u-2,129,u+3,133),fill=IVORY,outline="#be895a")
    for j in range(6):
        y=125+j*5
        d.rectangle((213-j,y,268+j,y+4),fill="#bc7255",outline="#692f40")
        d.line((214-j,y+1,267+j,y+1),fill=IVORY)
    # Seat aisles are aligned with the stairs. Reserved NPC slots are
    # separate from the live UI's four entrants.
    for i in (1,5,9,14,16,20,24,28):
        r.plant(i,15)
    for i in range(4):r.actor("参赛者",9+4*i,5,["LASS","ACE_TRAINER_M","BEAUTY","YOUNGSTER"][i])
    r.actor("主持人",6,7,"GENTLEMAN","right")
    rug(r,(220,155,260,254),BERRY)
    original=r.data["npcs"][6:]
    for i,guest in enumerate(original):
        x=(3,5,7,9,11,18,20,22,24,26)[i%10]
        y=11+i//10*2
        # Keep the aisle free in front of the stage.
        if y==15:x=(3,7,11,18,26)[i-20]
        u,v=x*16+8,y*16+9
        d.rounded_rectangle((u-9,v-6,u+9,v+5),3,fill="#8c394a",outline=NAVY)
        d.line((u-7,v+3,u+7,v+3),fill=GOLD)
        r.actor("观众",x,y,guest["platinum_gfx"].removeprefix("OBJ_EVENT_GFX_"),"up")
    r.more["stage_clip"]=[0,0,480,130]
    r.save("contest",1.5)
