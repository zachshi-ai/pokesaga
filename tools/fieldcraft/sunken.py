"""Buried halls of the basin. Keep the actual routes, not the bounding
rectangle of the cells. Inlays on the four wings are directional clues."""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage

from .habitation import each
from .relic import start,trails,marker,entry
from .native import coords
from .karst import snug,lip,stair,daylight
from .plan import VECTORS,cells
from .east_unova import neighbors
from .tiles import speckle
from .sandstone import glyph,cornice,INK,DARK,SLATE,BROWN,SHADE,STONE,LIGHT,PALE,TEAL,CYAN,BLUE

VOID="#1b182a"
BRICK="#6f4a48"
FLOOR="#d39b64"
DUST="#edba73"
SUN="#f5964c"
SUN_ROAD="#8c4039"
MOON_ROAD="#345b67"
WALL="#9d664c"
TITLES={
    160:"流沙大厅",161:"落砂层",162:"双井层",163:"回廊层",164:"断阶层",165:"王座大厅",166:"东甬道",
    167:"东十字厅",168:"西十字厅",169:"南庭",170:"北庭",171:"铜灯廊",172:"石鼓廊",173:"断柱廊",
    174:"月影廊",175:"日西廊",176:"日东廊",177:"东转角",178:"太阳东室",179:"西转角",
    180:"太阳西室",181:"祭坛前厅",182:"太阳祭坛",183:"西甬道",184:"旧塔·塔底",
    185:"旧塔·下廊",186:"旧塔·石室",187:"旧塔·藏宝室",188:"旧塔·中廊",189:"旧塔·上廊",190:"旧塔·出口"
}

# Directions lead to the shrine (amber) and to the western tower (jade).
# A dead end in the later period gets no misleading inlay.
FIRE={167:"down",168:"down",169:"down",170:"down",171:"right",172:"right",173:"left",
      174:"left",175:"right",176:"left",177:"left",178:"left",179:"right",180:"right",181:"up"}
MOON={167:"left",168:"left",169:"left",170:"left",171:"left",172:"left",173:"left",
      174:"left",175:"left",176:"right",177:"up",178:"up",179:"up",180:"up",181:"left"}
ROUTES={
    160:[[(24,23),(24,16),(17,17),(8,15),(6,20)],[(24,6),(25,9)]],
    161:[[(25,4),(27,9),(15,11),(9,10)],[(19,19),(23,20),(26,17)]],
    162:[[(12,7),(14,12),(7,16),(8,22),(10,22),(21,16),(23,21)],[(9,7),(9,9)]],
    163:[[(14,5),(14,9),(24,11),(27,9)],[(11,5),(11,8)],[(21,19),(18,26),(12,18),(5,15),(9,23),(14,24)]],
    164:[[(11,6),(13,14),(21,14),(21,19),(26,26)],[(15,21),(10,21)],[(7,6),(7,8)]],
    165:[[(14,26),(14,21),(21,21),(22,18),(7,21),(7,12),(6,7)]],
    166:[[(10,8),(17,8),(26,8),(26,19),(25,23)]],
    182:[[(16,26),(16,19),(16,12),(16,6),(11,12),(21,18)]],
    183:[[(9,8),(9,24),(25,24)]],
    184:[[(9,19),(13,23),(13,25)]],
    185:[[(9,19),(13,16),(16,19),(13,22)]],
    186:[[(9,19),(13,16),(16,19),(13,22)]],
    187:[[(11,14),(15,11),(18,14),(15,17)]],
    188:[[(11,14),(15,11),(18,14),(15,17)]],
    189:[[(11,14),(15,11),(18,14),(15,17)]],
    190:[[(15,20),(12,16),(12,10)],[(19,13),(19,10),(17,9)]],
}


def drain(p,z):
    if z==160:
        # Seven orphan cells north of the first sala belong to the unlit
        # wall above it. They have no door, person or item in either era.
        p.fixed[3:10,19]=True
        p.dry[3:10,19]=p.step[3:10,19]=p.encounters[3:10,19]=False
        p.hard.update(cells(19,3,19,9))
        p.data["physics"]["collision"]=p.fixed.astype(int).tolist()
        p.data["physics"]["grass"]=p.encounters.astype(int).tolist()
        if p.region=="b2":
            # Both galleries survive, but only the west staircase is
            # reachable from the lobby. Restore the sand chutes to the
            # high return gallery. The lower shaft stays sealed.
            for i,x,y,tx,ty in [(2,7,14,11,10),(1,16,15,15,11)]:
                if (x,y) in p.ports:continue
                p.warps.append({"at":[x,y],"trigger":"step","source_warp":"quicksand_"+str(i),
                    "to":{"region":"unova","map":"unova_b2_zone_161","at":[tx,ty],"unova_native":True}})
                p.ports.add((x,y));p.targets.add((x,y));p.reserved.add((x,y))
        neighbors(p,{(9,17):("背包客","深色的沙眼会把你送到下一层，别踩正中。要找楼梯，就在我身后。"),
                     (23,15):("考古队员","从西南的楼梯下到地下一层。想去更深处，得顺着流沙走。"),
                     (21,15):("考古队员","下层的通路塌了。想去上面的高台，踩进沙眼，从下一层东侧的楼梯绕上去。")})
    for w in p.warps:
        if not w["source_warp"].startswith("quicksand_"):continue
        # Two falls used to put the player right on a pickup.
        if z==160 and w["at"]==[7,14]:w["to"]["at"]=[11,10]
        if z==163 and w["at"]==[19,25]:w["to"]["at"]=[25,26]


@lru_cache(None)
def slab(j,polished):
    im=Image.new("RGB",(16,16),"#c38d60" if polished else FLOOR)
    d=ImageDraw.Draw(im)
    if polished:
        d.line((0,15,0,0,15,0),fill="#f6c77a")
        d.line((0,15,15,15,15,0),fill="#a36c54")
        if j%5==0:d.line((7,1,5,4,8,7,7,10),fill="#a57155")
    else:
        if j%4==0:d.line((3,12,8,12,11,11,14,11),fill="#e1ab6b")
        if j%5==0:d.line((2,7,5,6,10,6),fill="#c28b58")
    for a in range(j%6):
        u=(j+11*a)%13+1;v=(j*7+a*5)%13+1
        d.point((u,v),fill=SHADE)
        d.point((u+1,v),fill="#efba70")
    return im


def frieze(d,x,y,band):
    a=x*16;b=y*16
    d.rectangle((a,b,a+15,b+15),fill=BRICK)
    for n in range(3):
        j=b+5*n
        d.rectangle((a,j,a+15,j+3),fill=WALL)
        ix=a+1+7*(n%2)
        d.line((ix,j,ix,j+3),fill=INK)
        d.line((ix+1,j,ix+6,j),fill=SHADE)
    if band:
        d.rectangle((a,b+3,a+15,b+10),fill=INK)
        for j in [0,8]:
            d.line((a+j,b+5,a+3+j,b+8,a+7+j,b+5),fill=LIGHT,width=2)
        d.line((a,b+2,a+15,b+2),fill=STONE)
        d.line((a,b+11,a+15,b+11),fill=STONE)


def wall(pic,p,z):
    depth=ndimage.distance_transform_cdt(p.fixed,metric="chessboard")
    pic.paste(VOID,(0,0,pic.width,pic.height))
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords((depth>0)&(depth<3))):
        u=16*x;v=16*y
        if y+1<p.h and p.dry[y+1,x]:frieze(d,x,y,False)
        elif y+2<p.h and p.dry[y+2,x] and depth[y,x]==2:
            frieze(d,x,y,True)
            d.line((u,v,u+15,v),fill=INK,width=2)
        elif depth[y,x]==1:
            d.rectangle((u,v,u+15,v+15),fill=BRICK,outline="#392b39")
            d.line((u+2,v+13,u+2,v+2,u+13,v+2),fill="#966451")
            d.line((u+12,v+3,u+12,v+13,u+2,v+13),fill=INK)
        else:d.rectangle((u,v,u+15,v+15),fill="#302332",outline="#251e2e")
    for x,y in sorted(coords(p.dry)):
        u=x*16;v=y*16
        polished=z>=165 or z==160 and 23<=x<=25 and y>=19
        pic.paste(slab(speckle(x,y,z)%32,polished),(u,v))
        for i,(dx,dy) in enumerate(VECTORS):
            if not p.inside((x+dx,y+dy)) or p.dry[y+dy,x+dx]:continue
            a=u+8+dx*(8-(dx>0));b=v+8+dy*(8-(dy>0))
            span=((a-8 if not dx else a,b-8 if not dy else b),(a+7 if not dx else a,b+7 if not dy else b))
            for n,c in enumerate(([BRICK,SHADE,"#b57f57"] if dy<0 else [BRICK,"#ab7650"])):
                d.line([(xx-dx*n,yy-dy*n) for xx,yy in span],fill=c)


def whirl(d,x,y):
    # The depression runs out into a few bands of loose sand. Only the
    # dark, one-tile centre is a drop. The rim is safe to walk along.
    u=x*16+8;v=y*16+8
    for h,c in [(27,"#c18b59"),(26,DUST),(21,"#b67343"),(19,"#e8aa59"),(15,SHADE),
                (12,STONE),(9,BROWN),(7,INK),(5,DARK)]:
        k=(h*3+2)//4
        d.ellipse((u-h,v-k,u+h,v+k),fill=c)
    for radius,deg in [(29,15),(24,180),(17,60),(12,215),(7,120)]:
        k=radius*3//4
        d.arc((u-radius,v-k,u+radius,v+k),deg,deg+114,fill=PALE,width=2)
        d.arc((u-radius,v-k+1,u+radius,v+k+1),deg+135,deg+213,fill=BROWN)
    d.line((u-3,v-1,u,v+2,u+3,v-1),fill=LIGHT)


def sun(d,x,y,r=13):
    for i,ink in [(r,INK),(r-1,LIGHT),(r-3,SUN_ROAD),(r*2//3,SUN),(r//3,PALE)]:
        d.ellipse((x-i,y-i,x+i,y+i),fill=ink)
    for dx,dy in VECTORS:
        d.line((x+dx*(r//2),y+dy*(r//2),x+dx*(r-2),y+dy*(r-2)),fill=LIGHT,width=2)


def meridian(d,u,v,face,cyan):
    ax,ay={"left":(-1,0),"up":(0,-1),"down":(0,1),"right":(1,0)}[face]
    def at(a,b):return u+ax*a-ay*b,v+ay*a+ax*b
    ground,hue,glow=(MOON_ROAD,TEAL,CYAN) if cyan else (SUN_ROAD,SUN,PALE)
    for off,width,color in [(0,14,INK),(0,12,hue),(0,10,ground)]:
        d.line([at(off,0),at(34,0)],fill=color,width=width)
    for a in [10,17,24]:
        d.line([at(a-2,-3),at(a+1,0),at(a-2,3)],fill=glow,width=2)
    if cyan:glyph(d,u,v,8)
    else:sun(d,u,v,8)


def plinth(d,x,y,color,mark,broken=False):
    u=x*16;v=y*16
    d.rectangle((u,v,u+31,v+31),fill=BRICK,outline=INK)
    d.rectangle((u+1,v,u+30,v+27),fill=SHADE,outline=INK)
    d.line((u+1,v+28,u+30,v+28),fill=LIGHT)
    for j in [3,22]:
        d.rectangle((u+j,v+7,u+j+6,v+24),fill=STONE,outline=BROWN)
        d.line((u+j+1,v+9,u+j+1,v+22),fill=LIGHT)
    d.rectangle((u+10,v+4,u+21,v+26),fill=color,outline=INK)
    if broken:
        d.polygon([(u,v+8),(u+6,v+3),(u+10,v+6),(u+17,v+1),(u+28,v+3),(u+31,v+10),
                   (u+20,v+15),(u+12,v+12),(u+4,v+14)],fill=STONE,outline=BROWN)
        d.line((u+14,v+5,u+16,v+10,u+10,v+13,u+14,v+16,u+12,v+21),fill=INK)
    else:
        cornice(d,u,v-2,32,color)
        if mark:sun(d,u+16,v+16,7)
        else:glyph(d,u+16,v+16,7)


def gallery(pic,p,z):
    d=ImageDraw.Draw(pic)
    cyan=z in [168,169,172,173,174,179,180]
    accent=MOON_ROAD if cyan else SUN_ROAD
    for i,(x,y) in enumerate([(3,4),(8,4),(3,9),(8,9)]):
        if p.fixed[y:y+2,x:x+2].all():
            plinth(d,x,y,accent,not cyan,(z+i)%5==0)
    if z==181:
        # A single wide stair before the nave, visible from both wings.
        for y in range(35,99,7):
            d.line((5*16,y,8*16-1,y),fill="#964948",width=5)
            d.line((5*16,y-2,8*16-1,y-2),fill=LIGHT)
    def trace(face,moon=False):
        xy={"left":(2,7),"right":(10,7),"up":(6,3),"down":(6,11)}
        x,y=xy[face]
        meridian(d,x*16+8,y*16+8,face,moon)
    sides=set()
    for w in p.warps:
        x,y=w["at"]
        face="right" if x==12 else "left" if x==0 else "up" if y==1 else "down"
        sides.add(face)
        entry(d,x,y,face,STONE,LIGHT)
    if FIRE[z] in sides:trace(FIRE[z])
    if p.region=="bw" and MOON[z] in sides and MOON[z]!=FIRE[z]:trace(MOON[z],True)
    if p.region=="b2" and z==180:
        meridian(d,88,211,"down",True)
        entry(d,5,15,"down",STONE,LIGHT)
    # Broken rings at the meeting of the two paths, with a different
    # number of inset studs for each part of the hall.
    u=6*16+8;v=7*16+8
    for j in range(3):
        h=24-3*j
        d.arc((u-h,v-h,u+h,v+h),30,145,fill=[BRICK,LIGHT,STONE][j])
        d.arc((u-h,v-h,u+h,v+h),210,325,fill=[BRICK,LIGHT,STONE][j])
    imprint(d,z)
    if z in [167,168,181,180]:
        note={
            167:"橙色太阳指向祭坛，青色菱形指向西边的旧塔。先向南，再折向西。",
            168:"往西可由旧塔出去。往南穿过西转角，循太阳的纹路可到祭坛。",
            180:"往东是祭坛。" + ("回旧塔要从北门走。" if p.region=="bw" else "青色菱形通往南面的古代秘道。"),
            181:"踏上北面的阶梯就是太阳祭坛。" + ("向西能回旧塔，向东回王座大厅。" if p.region=="bw" else "西边接古代秘道，东边是尽头的石室。"),
        }[z]
        # A legible engraving, facing a walkable cell inside this room.
        marker(p,3,1 if z==181 else 5,note)


def nave(pic,p):
    d=ImageDraw.Draw(pic)
    u=16*16+8
    d.rectangle((u-24,128,u+23,415),fill=SUN_ROAD,outline=BROWN)
    d.rectangle((u-11,129,u+10,414),fill="#b75c43")
    for x in [15,17]:
        for j in range(9,25,2):glyph(d,x*16+8,j*16,5)
    for j in [10,16,22]:
        d.line((u-22,j*16+2,u+22,j*16+2),fill=LIGHT,width=3)
        sun(d,u,j*16+2,12)
    for x,y in [(12,9),(19,9),(13,15),(18,15),(12,21),(19,21)]:
        if not np.all(p.fixed[y:y+2,x:x+2]):raise ValueError((p.id,"pier",x,y))
        plinth(d,x,y,SUN_ROAD,True)
    cornice(d,13*16,48,7*16,SUN_ROAD)
    sun(d,u,32,16)
    for x in (14,18):glyph(d,x*16+8,43,7)
    for j in range(4):
        d.line((15*16,125-j*4,18*16-1,125-j*4),fill=BROWN,width=4)
        d.line((15*16,123-j*4,18*16-1,123-j*4),fill=LIGHT,width=2)


def mural(pic,p,z):
    d=ImageDraw.Draw(pic)
    if z<=164:deposits(pic,p,z)
    if z==165:
        # Audience hall. Both speakers stay beneath the crest even when
        # approaching from the western tower instead of falling from above.
        d.rectangle((12*16,18*16,19*16-1,27*16),fill=SUN_ROAD,outline=INK)
        for x in [12,18]:
            d.line((x*16+7,18*16,x*16+7,27*16),fill=LIGHT,width=3)
            for j in range(19,27,2):glyph(d,x*16+8,j*16,6)
        sun(d,248,364,25)
        cornice(d,11*16,16*16,9*16,TEAL)
        sun(d,248,16*16,18)
        for x in (12,18):glyph(d,x*16+8,16*16,9)
        # Follow the same amber guide as the rest of the solar procession.
        for offset in (-14,14):
            u,v=112+offset,364-offset
            d.line([u,169,u,v,192,v],fill=BRICK,width=3)
            d.line([u,169,u,v,192,v],fill=LIGHT)
            for y in (185,245,305):sun(d,u,y,5)
        meridian(d,112,265,"down",False)
        meridian(d,140,364,"right",False)
        meridian(d,342,362,"up",False)
    elif z==182:nave(pic,p)
    elif z in [166,183]:
        # Inlaid stripes bend into the side door. They are flush with the
        # slabs. Keep the reader at the turn on a plain, unpatterned square.
        if z==183:
            spine=[(9*16+8,135),(9*16+8,24*16+8),(26*16,24*16+8)]
            for j in (-24,24):
                x,y=spine[1]
                d.line((x+j,135,x+j,y-j,26*16,y-j),fill=BRICK,width=5)
                d.line((x+j,135,x+j,y-j,26*16,y-j),fill=TEAL,width=2)
            for k in (13,17,21):
                glyph(d,16*k,24*16+32,6)
                glyph(d,16*k,24*16-16,6)
            meridian(d,22*16+8,24*16+8,"left",True)
        else:
            for j,x in [(6,28),(9,25)]:
                route=[(12*16,j*16+16),(x*16,j*16+16),(x*16,22*16+8)]
                d.line(route,fill=BRICK,width=5)
                d.line(route,fill=LIGHT,width=2)
                for y in (12,16,20):sun(d,x*16,y*16+8,6)
            meridian(d,26*16+8,17*16+8,"up",False)
            meridian(d,26*16+8,8*16+8,"left",False)
            for k in (16,21):
                sun(d,k*16,7*16,6)
                sun(d,k*16,10*16,6)
        for y in range(10,22,3):
            glyph(d,12*16+8 if z==183 else 24*16+8,16*y,7)
        if z==166:meridian(d,12*16,8*16+8,"left",False)
        else:meridian(d,9*16+8,10*16,"up",True)
    elif 184<=z<=189:
        tower_floor(pic,p,z)
        x,y=((11,19) if z==184 else (12,19) if z<187 else (14,14))
        for j in range(z-183):
            u=16*x+8+(j%3)*9;v=16*y+(j//3)*10
            d.rectangle((u-3,v-3,u+3,v+3),fill=TEAL,outline=INK)
            d.point((u,v),fill=CYAN)
    elif z==190:glyph(d,242,15*16+26,9)
    elif z<=164:
        for w in p.warps:
            if w["source_warp"].startswith("quicksand_"):whirl(d,*w["at"])
    if z not in range(167,182):
        for w in p.warps:
            x,y=w["at"]
            if w["source_warp"].startswith("ledge_"):lip(d,x,y,w["trigger"])
            elif not w["source_warp"].startswith("quicksand_"):
                dest=w["to"]["map"].split("_")[-1]
                if dest=="158":daylight(d,x,y)
                elif (z,x,y) in [(166,9,8),(166,25,24),(183,26,24),(183,9,7),(184,13,26),(182,16,27)]:
                    face={(166,9):"left",(183,26):"right",(183,9):"up"}.get((z,x),"down")
                    entry(d,x,y,face,STONE,LIGHT)
                else:stair(d,x,y, (160 if dest=="relic" else int(dest))<z if z<=165 else int(dest)>z)


@each(["relic",*range(161,191)],["relic",161,175,176,178,180,181,182])
def vault(p):
    z=int(p.data["unova_zone_id"])
    p.data["name"]="古代城·"+TITLES[z]
    drain(p,z)
    if z==160:
        start(p,(24,22),[(15,17),(13,17),(17,17),(10,14),(19,18),(21,17)])
        marker(p,22,21,"沙眼中央通往下一层。沿外圈走可以绕开它。西南角有一段石阶。")
    if z==161:start(p,(13,10))
    if z==165:start(p,(6,7))
    if z==166:start(p,(25,23))
    if z==182:start(p,(16,26))
    if z==183:start(p,(25,24))
    if 184<=z<=189:
        # Keep the return squares and the reading position off the cast list.
        if z==184:start(p,(13,25))
        elif z<187:start(p,(16,19),[(13,17),(11,17),(15,17),(8,20),(17,20),(12,22)])
        else:start(p,(18,14),[(15,12),(13,12),(17,12),(10,15),(19,15),(16,17)])
        line=[
            "一层。石板最下方刻着一条通往地下长廊的细线。西面的阶梯还能向上。",
            "二层。三根石柱曾经支住了悬空的楼板，两侧的石阶仍在。",
            "三层。上方的塔身渐渐变窄。墙上的三道折线带着暗红的颜色。",
            "四层。浮雕里的宝石已经不在了。地面靠南的石砖上还留着划痕。",
            "五层。水纹从砂岩里露了出来，过去的绿洲一定离这里很近。",
            "六层。外面有风沙的声音。西面的台阶通往高处，东面的可以下楼。",
        ][z-184]
        marker(p,11 if z==184 else 13 if z<187 else 15,20 if z<187 else 15,line)
    if z==190:start(p,(19,13))
    if z==161 and p.region=="bw":marker(p,23,16,"东边的沙眼通往双井层。继续往下，请找有深色中心的沙眼。")
    if z==165:marker(p,20,17,"东门通往地下回廊。沿太阳走到祭坛，循青色菱形到旧塔。")
    if z==190:marker(p,14,13,"上面是旧塔的回程阶梯。站在下面够不到，得先从正门进古代城。")
    if 167<=z<=181:
        start(p,(6,8),[(6,6),(5,6),(7,6),(4,8),(8,8),(6,9)])
        links={(0,7):(1,7),(12,7):(11,7),(6,1):(6,2),(6,13):(6,12),(5,15):(5,14)}
        trails(p,[(6,8),(6,3)]+[links[q] for q in sorted(p.ports)])
    else:
        trails(p,*ROUTES[z])
        if z==161 and p.region=="bw":p.linking([(20,4),(19,6)])
    snug(p,pad=(2,4,2,2))
    p.art["field_framing"]={"zoom":1.32 if 167<=z<=181 else 1.5}
    def draw(pic):
        wall(pic,p,z)
        if 167<=z<=181:gallery(pic,p,z)
        else:mural(pic,p,z)
    p.depth.insert(0,draw)


def imprint(d,z):
    # The central mark is on the floor, never a door or switch. Amber
    # and jade passages keep their double arrows even when the other
    # path no longer leads anywhere in the second chapter.
    from math import cos,sin,pi
    u,v=104,120
    group=(z-167)//5; index=(z-167)%5
    hue=[MOON_ROAD,"#764254",SUN_ROAD][group]
    rim=[CYAN,"#f2c6a6",LIGHT][group]
    d.ellipse((u-15,v-15,u+15,v+15),fill=BRICK,outline=SHADE)
    d.ellipse((u-13,v-13,u+13,v+13),fill=hue,outline=rim)
    if group==0:
        d.ellipse((u-7,v-7,u+7,v+7),fill=CYAN)
        d.ellipse((u-4,v-9,u+9,v+4),fill=hue)
    elif group==1:
        d.polygon([(u-8,v),(u,v-8),(u+8,v),(u,v+8)],fill="#c28064",outline=PALE)
        d.ellipse((u-3,v-3,u+3,v+3),fill=hue)
    else:
        sun(d,u,v,8)
    for j in range(5):
        a=(j-2)*pi/7
        x=round(u+19*sin(a));y=round(v-19*cos(a))
        d.rectangle((x-2,y-2,x+2,y+2),fill=hue,outline=BRICK)
        if j<=index:d.rectangle((x-1,y-1,x+1,y+1),fill=rim)


def tower_floor(pic,p,z):
    """Old Tower. Six rooms around the central stair with changing masonry
    and exhibits. Nothing on the circuit moves or covers the old cache."""
    from .railway import number
    from math import sin,cos,pi
    late=z>=187
    i=z-184
    tint=["#ab714e","#ae7753","#965d53","#bd8757","#986558","#835a51"][i]
    accent=[TEAL,"#5f5769","#804554","#a14a36","#446775","#5c4c6c"][i]
    rim=[CYAN,"#c29f96","#f2b794",LIGHT,"#9ad0b8","#e5b69c"][i]
    motifs=[0,2,1,4,5,3]
    l,t=(12,14) if late else (10,19)
    a,b=(l+3)*16,t*16+8
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords(p.dry)):
        if (x,y) in p.ports:continue
        u=x*16;v=y*16
        # Basalt bands against the four walls. An unbroken line is
        # inset into the walking surface, with the stair aprons left open.
        if not p.dry[y-1:y+2,x-1:x+2].all():
            h=speckle(x,y,i)%8
            d.rectangle((u,v,u+15,v+15),fill=tint,outline=SHADE if i%2 else BROWN)
            d.line((u+1,v+1,u+13,v+1),fill=STONE)
            if h<5:d.point((u+6+h,v+3+h),fill=LIGHT)
    if z==184:
        a+=8
        d.rectangle((a-18,b+31,a+18,b+104),fill=accent,outline=BRICK)
        for u in (a-15,a+15):d.line((u,b+32,u,b+101),fill=rim)
        for y in (b+44,b+66,b+88):glyph(d,a,y,5)
        a-=8
    # Distinct corner marks on the mosaic border around the central well.
    for s in (1,-1):
        x=a+69*s
        for w,c in ((7,BROWN),(5,rim),(3,accent)):
            top=40 if late else 56
            d.line((a,b-top,x-16*s,b-top,x,b-top+16,x,b-17),fill=c,width=w)
            d.line((a,b+top,x-16*s,b+top,x,b+top-16,x,b+17),fill=c,width=w)
        for j in range(motifs[i]+1):
            u=a+(j*12-motifs[i]*6)
            if z>184:glyph(d,u,b+top,4)
        d.ellipse((x-8,b-8,x+8,b+8),outline=INK,fill=accent)
        # A little stair glyph, showing the correct rise on the west.
        path=[(x+dx,b+dy*s) for dx,dy in [(-5,-3),(-2,-3),(-2,0),(1,0),(1,3),(5,3)]]
        d.line(path,fill=rim,width=2)
    y0=8*16 if late else 12*16
    for x in (a-44,a+45):
        d.rounded_rectangle((x-14,y0-26,x+14,y0-1),2,fill=BRICK,outline=INK)
        d.rectangle((x-12,y0-25,x+12,y0-5),fill=accent,outline=rim)
        if i==0:glyph(d,x,y0-15,8)
        elif i==1:
            for j in (-6,0,6):d.line((x+j,y0-21,x+j,y0-9),fill=rim,width=3)
        elif i==2:
            for j in (5,1,-3):
                d.line((x-7,y0-12+j,x,y0-17+j,x+7,y0-12+j),fill=rim,width=2)
        elif i==3:
            # A jewel relief on the lintel, away from the hidden item.
            d.polygon([(x-9,y0-17),(x-5,y0-21),(x+5,y0-21),(x+9,y0-17),(x,y0-8)],
                      fill="#54aaab",outline=rim)
            d.line((x-8,y0-17,x+8,y0-17),fill=PALE)
            d.line((x-3,y0-17,x,y0-8,x+3,y0-17),fill=PALE)
        elif i==4:
            for j in (-4,0,4):d.arc((x-8,y0-19+j,x+8,y0-11+j),0,180,fill=rim,width=2)
        else:
            for j in range(6):
                ang=j*pi/3
                d.line((x,y0-15,x+round(8*cos(ang)),y0-15+round(8*sin(ang))),fill=rim,width=2)
    a+=8
    d.rounded_rectangle((a-14,y0-27,a+14,y0-2),4,fill=accent,outline=INK)
    d.rounded_rectangle((a-11,y0-25,a+11,y0-4),3,outline=rim)
    number(d,a,y0-14,i+1,PALE)


def deposits(pic,p,z):
    # Sediment curls up against the wall. Buried foundation tiles and
    # wind-scoured fragments are walkable, with a flat highlight and
    # no dark centre that might be mistaken for an open sinkhole.
    from math import sin
    d=ImageDraw.Draw(pic)
    for x,y in sorted(coords(p.dry)):
        if (x,y) in p.ports:continue
        u=x*16;v=y*16
        k=speckle(x,y,z+11)
        if p.fixed[y-1,x]:
            for i in range(16):
                h=int(7+2*sin((i+u)*.16)+2*sin((i+u)*.033))
                d.line((u+i,v+2,u+i,v+h),fill="#b57f55")
                d.point((u+i,v+h+1),fill="#e3a96b")
        if k%13==0:
            for j in (0,3):
                d.line((u+1,v+10+j,u+6,v+10+j,u+10,v+8+j,u+14,v+8+j),fill="#dfa66a")
                d.line((u+5,v+9+j,u+9,v+7+j),fill="#bb8558")
        if k%33==5:
            d.polygon([(u+2,v+11),(u+4,v+5),(u+8,v+4),(u+14,v+8),(u+12,v+11)],fill="#ba8258")
            d.line((u+3,v+9,u+6,v+5,u+9,v+5),fill="#e3ac73")
    if z==161 and p.region=="b2":
        for i in range(5):
            x=420+(i%2)*13;y=249+i*8
            d.polygon([(x-7,y+3),(x-3,y-5),(x+5,y-3),(x+8,y+3),(x+2,y+6)],fill="#af7d59",outline="#8d5c4d")
            d.line((x-5,y,x-2,y-4,x+4,y-2),fill="#dfac6e")
