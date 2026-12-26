"""Subway catacombs. Keep each drop, water pocket and stone on its own floor."""
import numpy as np
from PIL import ImageDraw
from scipy import ndimage

from .habitation import each,exhibit
from .districts import district,pickups,local
from .native import coords
from .plan import cells
from .karst import chamber,snug,stair,daylight,lip,vein,steps,BEDROCK
from .pastures import patch
from .matrix import PADDING
from .tiles import speckle


def start(p,spot,anchors=None):
    # Leave event-bank placements alone. Update the *fallback* slots
    # and a legacy fly point together when removing an empty matrix cell.
    p.reserved.discard(p.spawn)
    p.spawn=spot
    p.data["spawn"]=list(spot)
    if anchors:
        for q in p.data["unova_anchors"].values():
            p.guests.discard(tuple(q));p.reserved.discard(tuple(q))
        p.data["unova_anchors"]={k:list(q) for k,q in zip(("story","guest1","guest2","side1","side2","side3"),anchors)}
        p.guests.update(anchors)
    p.reserved.update(p.guests|{p.spawn}|p.ports|pickups(p.data))
    p.reserved.update(tuple(row["at"]) for row in p.npcs+p.objects+p.data.get("unova_cast",[]) if len(row.get("at",[]))==2)
    if not p.dry[spot[1],spot[0]] or spot in p.ports|p.guests:raise ValueError((p.id,"spawn",spot))
    p.data["street_plan"]=1
    p.data["street_actors"]=sorted(p.guests)


def blank_cells(p,*rects):
    void=patch(p,*rects)
    if (void & (p.wet|p.step)).any() or coords(void)&(p.arrivals|p.reserved):
        raise ValueError((p.id,"occupied",sorted(coords(void)&(p.arrivals|p.reserved))))
    p.fixed[void]=True
    p.hard.update(coords(void))
    p.dry[void]=False
    p.data["physics"]["collision"]=p.fixed.astype(int).tolist()


def trails(p,*branches):
    p.road[p.dry]="cave"
    for row in branches:p.linking(row)


def tablet(d,x,y,color="#ecd38c"):
    u=x*16+8;v=y*16+9
    d.rectangle((u-7,v-6,u+6,v+5),fill="#634c51",outline="#302134")
    d.line((u-6,v-5,u+5,v-5),fill="#af866b")
    for i in [-2,0,2]:d.line((u-4,v+i,u+(3 if i!=2 else 1),v+i),fill=color)
    for i in [-5,4]:d.point((u+i,v-4),fill="#fff3c1")


def marker(p,x,y,text):
    exhibit(p,x,y,text)
    p.depth.append(lambda pic:tablet(ImageDraw.Draw(pic),x,y))


def entry(d,x,y,face,stone="#90828a",glow="#f8e399"):
    # Stub tunnel inset into the actual side wall. Draw over the
    # non-walkable cell only, with a pale sill on the trigger.
    dx,dy={"up":(0,-1),"left":(-1,0),"right":(1,0),"down":(0,1)}[face]
    u=x*16+8;v=y*16+8
    def pt(a,b):return u+dx*a+dy*b,v+dy*a-dx*b
    for n,c in enumerate(("#201926",stone,"#5d4c5d","#211e2b")):
        h=9-n
        d.polygon([pt(0,-h),pt(13,-h),pt(18-n,-h//2),pt(18-n,h//2),pt(13,h),pt(0,h)],fill=c)
    for j in [-5,-2,1]:
        d.line([pt(j,-6),pt(j,6)],fill=stone,width=2)
        d.line([pt(j+1,-6),pt(j+1,6)],fill=glow)
    for a in [-7,7]:d.line([pt(2,a),pt(8,a)],fill=glow,width=2)


@each([],[503,504,505])
def passage(p):
    name=int(p.data["unova_zone_id"])
    p.data["name"]="古代秘道·"+{503:"飞云段",504:"地底湖",505:"帆巴段"}[name]
    if name==503:
        start(p,(51,59),[(47,38),(45,38),(49,38),(43,38),(52,38),(47,37)])
        blank_cells(p,*PADDING[name])
        trails(p,[(51,60),(53,58),(59,42),(40,37),(58,51),(51,55),(45,47),(38,43),(32,46),
                  (37,52),(25,55),(14,59),(11,55)],
               [(3,21),(15,21),(17,36),(18,47),(10,47),(11,48)],
               [(5,10),(25,10),(25,45)],
               [(4,51),(11,51),(11,53)])
        mouths={(51,61):"down",(2,21):"left",(4,10):"left"}
        clues=[(52,56,"飞云段　东面通往下水道。西边石阶只能往下跳。要去地底湖，须绕到帆巴一侧。"),
               (19,42,"把岩石向右推入凹坑，可以接通通往上层的狭道。")]
        style="shale"
    elif name==504:
        start(p,(25,4),[(49,13),(47,13),(51,13),(45,12),(53,12),(49,11)])
        blank_cells(p,*PADDING[name])
        trails(p,[(25,3),(25,10),(39,13),(58,23),(58,14),(65,15),(33,18),(39,25),(24,25)],
               [(89,5),(90,5)],[(73,6),(72,12),(75,15),(88,10),(82,13),(85,20),
                (79,23),(80,39),(70,46),(90,53)],
               [(92,42),(90,36),(90,40)],[(6,7),(6,23),(9,17)])
        p.sail((6,7),(9,17),(15,17),(23,18),(33,18),(36,24),(23,24))
        mouths={(25,2):"up",(89,4):"up",(93,42):"right",(91,53):"right"}
        clues=[(27,9,"西岸有一条狭长的小径。湖面下很深，要靠冲浪才能到达。"),
               (90,10,"北端通往古代城。将石块向北推入坑内，再向前走。"),
               (79,20,"东南通道能回到飞云市。北边的石门通往古代城。")]
        style="sea"
    else:
        start(p,(17,4))
        trails(p,[(17,3),(17,14),(18,21),(8,24),(26,24),(34,24),(27,19),
                   (40,14),(39,6),(57,6),(47,19),(51,24),(57,27),(44,24)])
        mouths={(17,2):"up",(57,28):"down"}
        clues=[(20,5,"北出口是锦标赛会场。地底湖在东南方，想去古代城也得从那里走。"),
               (43,22,"地上的凹坑挡住了下层直路。从北侧高架绕行，到背后再推。")]
        style="copper"
    def portals(pic):
        d=ImageDraw.Draw(pic)
        for position,face in mouths.items():entry(d,*position,face,BEDROCK[style][5])
    chamber(p,style,{},callback=portals)
    for x,y,note in clues:marker(p,x,y,note)
