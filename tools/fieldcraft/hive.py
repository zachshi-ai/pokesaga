"""Honeycomb, silk exhibition and skating galleries. The plate art and
the live interlocks refer to a single list of positions on the floor."""
import numpy as np
from scipy import ndimage
from PIL import ImageDraw
from .platforms import decks,relocate,balcony
from .habitation import each,exhibit,doormat,PALETTES,INK,WOOD,GOLD,PALE
from .academy import inside
from .courts import arena,tile
from .coldchain import slick
from .pastures import patch
from .native import coords
from .tiles import speckle
from .plan import cells


def locks(p,lit,badge,key,word,points,gate):
    if lit:
        p.art["unova_marks"]="panels"
        p.data["unova_panels"]={"badge":badge,"key":key,"title":word,
                                "sensors":[list(q) for q in points],"gate":list(gate)}


def hexagon(d,x,y,r,fill,edge):
    d.polygon([(x-r,y),(x-r//2,y-r),(x+r//2,y-r),(x+r,y),(x+r//2,y+r),(x-r//2,y+r)],
              fill=fill,outline=edge)


@each(["bw_gym_castelia"],[])
def honey(p):
    locations=[(32,33),(26,29),(20,25),(26,21),(38,21),(38,29),(32,17)]
    inside(p,34,45,187,"向导","沿着巢室的边走，踩亮七枚蜜印。中央的连廊可以在两边来回穿行。","left")
    inside(p,20,28,54,"画师","我的身后有一枚蜜印，别漏掉了。","right")
    inside(p,38,24,54,"画师","左右各有一条小路，蜂巢里还藏着几位画师。","left")
    mask=p.dry.copy()
    # The six surrounding chambers have symmetrical vestibules, joined
    # by the original switches. Clear isolated obstructions on door axes.
    mask|=patch(p,(25,19,27,22),(37,19,39,22),(19,22,21,27),(43,22,45,27),
                 (25,28,27,31),(37,28,39,31),(31,32,33,35),(31,16,33,19),
                 (23,30,24,31),(40,30,41,31),(23,22,24,23),(40,22,41,23),
                 (29,7,35,8),(28,43,36,47))
    decks(p,(32,46),mask=mask,zoom=1.24)
    p.data["name"]="飞云市道馆·蜜巢"
    locks(p,True,"u1_badge_3","u1_honeycomb","蜜印",locations,(31,14,33))
    p.road_requests=[]
    p.linking([(31,47),(32,42),(32,33),(26,33),(26,29),(20,29),(20,25),
               (20,21),(26,21),(26,17),(26,23),(32,22),(38,21),(38,17),
               (44,21),(44,29),(38,29),(38,33),(32,33),(32,28),(32,23),
               (32,17),(32,14),(32,5),(29,6),(35,6),(32,46)])
    def paint(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width,pic.height),fill="#613642")
        for x in range(-18,pic.width+28,30):
            for y in range((x//30)%2*18,pic.height+18,36):
                n=speckle(x,y,7)
                hexagon(d,x,y,19,"#915147","#a85842")
                hexagon(d,x,y,16,"#753942","#4a3543")
                hexagon(d,x,y,14,("#643642","#663540","#773f42")[n%3],"#653341")
                d.line((x-7,y+13,x+6,y+13),fill="#a95242")
                if n%7==0:
                    d.ellipse((x-8,y+2,x+8,y+12),fill="#bb6a39")
                    d.line((x-4,y+5,x+3,y+5),fill=GOLD)
        balcony(pic,d,mask,"sandstone",("#5d3545","#a45238","#ffcf52","#fff9a5"),thick=8)
        for x,y in [(32,13),(26,17),(38,17),(20,21),(32,21),(44,21),
                    (20,29),(32,29),(44,29),(26,33),(38,33),(32,37)]:
            u=x*16+8;v=y*16+8
            a=23 if x==32 and y in (13,37) else 33
            for r,c in [(a,"#994d36"),(a-2,"#ffdc73"),(a-6,"#b46f41")]:
                hexagon(d,u,v,r,None,c)
            hexagon(d,u,v,7,"#dc9748",GOLD)
        for x,y in locations:
            u=x*16+8;v=y*16+8
            for s in (-1,1):
                for c in (-1,1):
                    d.line((u+11*s,v+7*c,u+14*s,v+9*c),fill="#9a4e38",width=3)
                    d.point((u+14*s,v+9*c),fill="#fff3a7")
            hexagon(d,u,v,12,"#7e5439",PALE)
            hexagon(d,u,v,10,"#b16942",INK)
        arena(d,29,4,35,8,trim="#ffefaa",line="#ad583c")
        for x in (28,36):
            for y in (43,45,47):
                hexagon(d,x*16+8,y*16+8,7,"#ba7e50",PALE)
        doormat(d,31,48,3,PALETTES[5])
    p.depth.append(paint)


def silk(d,x,y,shade,light):
    u=x*16+8;v=y*16+10
    d.ellipse((u-21,v-7,u+21,v+5),fill="#34415a")
    d.ellipse((u-20,v-35,u+20,v+2),fill=shade,outline=INK,width=2)
    for x1,y1,x2,y2 in [(-18,-14,15,-28),(-16,-22,18,-12),(-14,-26,15,-11),(-16,-10,9,-32),(-12,-30,16,-17)]:
        d.line((u+x1,v+y1,u+x2,v+y2),fill=light,width=2)
    d.ellipse((u-12,v-21,u+12,v+2),fill=INK,outline=light,width=2)
    d.ellipse((u-9,v-18,u+9,v+1),fill="#283348",outline=shade)
    d.rectangle((u-7,v-4,u+7,v+4),fill=shade,outline=INK)
    for j in (-3,0,3):d.line((u-5,v+j,u+5,v+j),fill=light)
    d.line((u,v-34,u,v-46),fill=light,width=3)


def dye(d,x,y,r,c):
    # Stained-glass rosettes on dye spools.
    u=x*16+8;v=y*16+8
    for dx,dy in [(0,1),(-1,-1),(1,-1),(-1,1),(1,1),(0,-1)]:
        a=u+dx*r;b=v+dy*(r if not dx else r*2//3)
        d.ellipse((a-r,b-r+2,a+r,b+r+3),fill="#623957",outline=INK)
        d.ellipse((a-r,b-r,a+r,b+r),fill=c,outline=INK)
        d.arc((a-r+1,b-r+1,a+r-1,b+r-1),195,300,fill=PALE,width=2)
        d.arc((a-r+1,b-r,a+r-1,b+r-1),8,116,fill="#954b64")
        d.line((a+1,b+1,u,v),fill="#904a53")
    d.ellipse((u-r-1,v-r-1,u+r+1,v+r+1),fill="#fbb64b",outline=WOOD)
    d.ellipse((u-r+2,v-r+1,u,v-1),fill="#fff9aa")
    for i in range(-r+3,r,3):d.point((u+i,v+2),fill=WOOD)


@each([],[29,"b2_gym_castelia"])
def gallery(p):
    loft=int(p.data["unova_zone_id"])==488
    # Two separate shuttles connect the hall and atelier. A trip in
    # either direction ends on a free square beside the correct pod.
    channels=[((4,13),(4,14),(15,19),(15,18),"#c87187","#ffe6dd"),
              ((6,4),(6,5),(9,12),(10,12),"#5da6a0","#d9fbd3")]
    pads=[]
    for a,b,c,e,shade,light in channels:
        at,landing,sill,target=(c,e,a,b) if loft else (a,b,c,e)
        w=next(w for w in p.warps if w["at"]==list(at))
        relocate(p,w,at,sill,target,"down" if loft else ("right" if at==a else "up"))
        pads.append((at,shade,light))
    p.arrivals={(15,18),(10,12)} if loft else {(4,14),(6,5),(15,19)}
    if loft:
        p.data["name"]="飞云市道馆·画室"
        mask=patch(p,(9,8,21,17),(11,7,19,8),(10,18,20,18),(15,19,15,19))
        mask[8:12,9:11]=False
        mask[8:12,20:22]=False
        seed=(15,17)
    else:
        p.data["name"]="飞云市道馆·茧廊"
        mask=patch(p,(10,15,21,19),(15,20,17,20),(3,12,9,16),(8,13,12,15),
                   (4,3,9,7),(7,6,9,12),(9,5,17,7),(13,3,18,8),
                   (14,8,16,11),(17,9,24,11),(22,8,28,15),(20,14,26,16),
                   (25,1,30,6),(26,6,28,7))
        mask[3:4,4:8]=False
        mask[12,3:6]=False
        seed=(16,18)
        p.npcs[0].update(name="调色师",lines=["这里向北通往调色台，向左就能顺着栈道回到前厅。"])
        inside(p,19,18,187,"向导","向左是两只茧，分别通到画室的南边和西边。右手边绕过去还能遇到其他画师。","left")
    decks(p,seed,mask=mask,zoom=1.28,reserve={(15,10)} if loft else ())
    def paint(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width,pic.height),fill="#293554")
        for i in range(-pic.height,pic.width+pic.height,38):
            for s in (-1,1):
                d.line((i,0,i+s*pic.height,pic.height),fill="#40506a")
                d.line((i-3,0,i+s*pic.height-3,pic.height),fill="#34415f",width=2)
        from .arena_inlays import guide_silk
        guide_silk(d,loft)
        far=ndimage.distance_transform_cdt(~mask,metric="chessboard")
        for x,y in sorted(coords(far>=2)):
            n=speckle(x,y,12)
            if n%31==0 and x%4 in (0,1):
                dye(d,x,y,5+n%3,["#de7b71","#cb88ba","#7ac2b2"][n%3])
        balcony(pic,d,mask,"teak",(INK,"#855660","#e9b07c",PALE),thick=8)
        if loft:
            arena(d,12,8,18,15,horiz=False,trim=PALE,line="#885768")
            for x in (12,15,18):dye(d,x,6,8,"#e97779" if x!=15 else "#5aa78b")
            for x,y,c in [(19,15,"#897bb8"),(21,16,"#4897a1"),(11,17,"#bd648a")]:
                d.ellipse((x*16+1,y*16+3,x*16+13,y*16+10),fill=c)
                d.ellipse((x*16-2,y*16+11,x*16+2,y*16+14),fill=c)
        else:
            for x,y,r,c in [(14,6,17,"#d56371"),(25,11,21,"#4395a4"),(27,4,18,"#8c6cad"),(16,17,22,"#edcc62")]:
                u=x*16+8;v=y*16+8
                d.ellipse((u-r,v-r,u+r,v+r),fill=c,outline=INK)
                d.ellipse((u-r+2,v-r+2,u+r-2,v+r-2),outline=PALE)
                dye(d,x,y,5,c)
            doormat(d,15,20,3,PALETTES[3])
        for q,c,light in pads:silk(d,*q,c,light)
    p.depth.append(paint)


def frost_crystals(d,u,v,blue):
    for i,j,h in [(-7,3,12),(7,4,16),(0,2,24)]:
        a=u+i;b=v+j
        d.polygon([(a-5,b),(a-6,b-h+5),(a,b-h),(a+5,b-h+6),(a+4,b+1)],
                  fill=blue,outline="#223e6b")
        d.line((a-4,b-h+6,a-1,b-h+3,a-1,b-6),fill="#97ebfa",width=2)
        d.line((a,b-h+3,a+3,b-h+6),fill="#f9ffff")
    d.line((u-11,v+4,u+10,v+4),fill="#8adeda")


@each(["bw_gym_icirrus"],[114])
def ice_rink(p):
    later=p.region=="b2"
    # One indoor gleam on the long straight had been encoded as both
    # rustling grass and a fishing phenomenon, with no encounter table.
    if not later:
        assert not p.data.get("unova_encounter")
        p.data["physics"].pop("grass",None)
        p.data["physics"].pop("phenomena",None)
        p.encounters[:]=False
        p.step[:]=False
    marks=[(22,54),(59,43),(21,33)]
    inside(p,22,61,187,"向导" if not later else "场务",
           "下方、东边、上方各有一片雪花。踏亮三片雪花，就能去北边挑战馆主。亮蓝色是冰，踏上去便不能转弯。" if not later else
           "现在这里作为滑冰场开放。先选滑道，再对准另一头的防滑条冲出去吧。","left")
    if later:
        inside(p,21,14,91,"哈奇库","台上和冰场上都一样，要看准方向、踩准节拍。")
        inside(p,61,43,47,"教练","从两条长滑道来回练习，停下时要留出一步距离。")
        inside(p,17,30,46,"学员","西边有一条沿墙的小路，慢慢走也能回到入口。")
    # Widen the footing at the ends of both express lanes. Keep all of
    # the brakes, switch centres and six trainer positions off the ice.
    mask=p.dry|patch(p,(13,22,27,23),(24,24,26,24),(13,26,27,27),
                     (18,29,24,41),(24,37,27,42),(17,46,26,52),(17,53,25,59),
                     (19,59,24,61),(50,35,65,51),(26,47,51,49),
                     (25,29,25,29),(16,36,17,38),(14,58,14,58),(26,53,26,57))
    decks(p,(21,62),mask=mask,zoom=1.19)
    ice=patch(p,(29,37,49,39),(29,47,49,49),(13,43,15,50),(18,47,24,51),
              (15,26,26,28),(21,35,22,39),(52,40,55,46),(60,46,62,48),
              (18,54,19,58),(24,32,26,35))
    assert not (ice & ~mask).any() and not coords(ice)&(p.guests-{tuple(a)for a in p.data["unova_anchors"].values()}|p.ports|p.arrivals)
    # Use braking strips even in the now-public rink.
    p.data["name"]="雪花市·滑冰场" if later else "雪花市道馆·冰场"
    p.data["physics"]["slide"]=np.where(ice,255,0).tolist()
    p.data["unova_cold_floor"]=True
    locks(p,not later,"u1_badge_7","u1_snowflakes","雪花",marks,(20,19,22))
    p.road_requests=[]
    p.linking([(20,62),(22,54),(26,48),(28,48),(50,48),(59,43),(58,37),
               (50,38),(28,38),(21,33),(14,29),(16,23),(21,20),(21,19),
               (21,15),(16,22),(10,22),(6,36),(5,43),(10,59),(21,61)])
    def paint(pic):
        d=ImageDraw.Draw(pic)
        tile(pic,"icewater",(0,0,p.w-1,p.h-1))
        far=ndimage.distance_transform_cdt(~mask,metric="chessboard")
        near=np.zeros_like(mask)
        for x,y in sorted(coords(far>1)):
            n=speckle(x,y,52)
            if n%27 or near[y,x]:continue
            u=x*16+8;v=y*16+8
            d.ellipse((u-17,v-4,u+16,v+7),fill="#6395b9",outline="#87cadd")
            frost_crystals(d,u,v,"#5aacd9" if n%3==0 else "#719bd2")
            if far[y,x]>3:
                frost_crystals(d,u+19,v+9,"#548ec7")
                if n%2:frost_crystals(d,u-18,v+5,"#5d9dbf")
            near[y-1:y+3,x-1:x+4]=True
        balcony(pic,d,mask,"frost",("#2d4563","#5583a6","#a8e1fa","#fcfdeb"),thick=8)
        for x,y,w,h in [(50,35,65,51),(14,26,26,39),(17,52,25,59)]:
            u=x*16+4;v=y*16+4;a=w*16+11;b=h*16+11
            if not mask[y:h+1,x:w+1].all():continue
            d.rounded_rectangle((u,v,a,b),7,outline="#85a1ba",width=2)
            d.rounded_rectangle((u+2,v+2,a-2,b-2),6,outline="#fffddc")
        for i,(x,y) in enumerate(((21,33),(59,43),(22,54))):
            u=x*16+8;v=y*16+8
            for rad in (29,32,37):
                edge=("#707fbc","#5f989c","#6689af")[i]
                d.ellipse((u-rad,v-rad,u+rad,v+rad),outline="#f4ffff" if rad==32 else edge,width=2)
            for j in (0,90,180,270):
                d.arc((u-36,v-36,u+36,v+36),j-12,j+12,fill=edge,width=5)
                d.arc((u-35,v-35,u+35,v+35),j-6,j+6,fill="#ffe19f",width=2)
        slick(pic,ice)
        for x,y in sorted(coords(ice)):
            for i,j in ((-1,0),(1,0),(0,1),(0,-1)):
                if ice[y+j,x+i] or not mask[y+j,x+i]:continue
                u=x*16+8+i*10;v=y*16+8+j*10
                for t in [-6,0,6]:
                    a=u+t*j;b=v+t*i
                    d.line((a-i,b-j,a+i*2,b+j*2),fill="#476988",width=2)
        for x,y in marks:
            u=x*16+8;v=y*16+8
            for r,c in [(18,INK),(16,"#5f87b7"),(13,"#d8f9ff"),(11,"#5075ad")]:
                d.ellipse((u-r,v-r,u+r,v+r),fill=c)
            for i,j in ((7,0),(4,5),(-4,5),(0,7)):
                d.line((u-i,v-j,u+i,v+j),fill=PALE,width=2)
        for x in (18,24):frost_crystals(d,x*16+8,15*16,"#7faef2")
        arena(d,19,13,23,16,trim="#446890",line="#ffffff")
        doormat(d,20,63,3,PALETTES[2])
    p.depth.append(paint)
