"""Promenade deck, embarkation and the passenger compartments."""
from PIL import ImageDraw
from .academy import inside
from .habitation import (each,carpet,doormat,conversation,PALETTES,INK,PALE,WOOD,GOLD,DARK,
                         footprints,furnish)
from .platforms import decks,relocate,balcony,STEEL
from .courts import tile
from .native import coords
from .pastures import patch
from . import nautical

# Crew and passengers face the aisle, with a spare tile for the player.
PASSENGERS=[
    (12,"收藏家","玻璃柜里是从涟漪湾捡来的贝壳。最小的那一个最难找。"),
    (16,"垂钓客","离港时我在船尾看见了好几串水花。"),
    (47,"医生","海上风大，甲板散步回来记得把衣服晾干。"),
    (26,"游客","我总是从右舷看出去，等天箭桥的灯一个接一个亮起来。"),
    (23,"旅人","刚才忘记自己住在哪间了。多亏看到门边的蓝灯。"),
    (42,"记者","我在写游记。从飞云码头上船，这一页就算开头了。"),
    (31,"学生","从甲板回来的时候，我差点把登船口当成另一间客舱。"),
    (19,"老先生","刚离开港口，我就有点想念飞云冰淇淋了。"),
    (24,"摄影师","日落前拍照，玻璃上还映着金色的海。"),
    (53,"乘客","我最喜欢船靠岸前的几分钟，能看到人们在码头挥手。"),
    (21,"画师","左边画船头，右边画船尾，拼在一起才看得出船有多长。"),
    (11,"小乘客","我数了两遍，甲板上有十五扇门！"),
    (17,"探险家","下次想去自由庭园岛，看那座灯塔。"),
    (30,"跑者","沿着蓝色舷窗走，经过大堂再转弯，正好跑一圈。"),
    (32,"乘客","枕边那阵轻轻的嗡嗡声，是从船底传来的。")]


def window(d,u,v):
    for r,c in [(8,INK),(7,GOLD),(6,"#8a6749"),(5,"#387999"),(4,"#7bd4dd")]:
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    d.line((u-3,v,u,v-3),fill="#fff4dd",width=2)
    d.line((u-3,v+3,u+3,v+3),fill="#407cbc")


def cabin_door(d,x,y,color):
    a=x*16+8;b=y*16+15
    d.rounded_rectangle((a-16,b-30,a+16,b-3),4,fill="#efe3bf",outline=INK)
    d.rounded_rectangle((a-11,b-29,a+11,b-1),4,fill=color,outline=INK)
    d.rectangle((a-8,b-26,a+8,b),fill="#21334d",outline=INK)
    for j in (-7,5):
        d.line((a+j,b-24,a+j,b-4),fill="#43658e",width=3)
    d.rectangle((a-7,b-4,a+7,b),fill=color,outline=INK)
    d.line((a-5,b-3,a+5,b-3),fill=PALE)
    d.rectangle((a-4,b-32,a+4,b-29),fill=GOLD,outline=WOOD)


def cabin(pic,d,x,y,parts,theme):
    # Floor spans five tiles. Half walls of adjacent cabins abut exactly.
    u=x*16+8;b=y*16
    d.rectangle((u-48,b-112,u+47,b+15),fill=DARK)
    tile(pic,theme[4],(x-2,y-5,x+2,y-1))
    d.rectangle((u-46,b-111,u+45,b-81),fill=theme[0],outline=INK)
    d.rectangle((u-46,b-110,u+45,b-105),fill=theme[2],outline=theme[1])
    d.line((u-41,b-83,u+40,b-83),fill=theme[1],width=4)
    for a in (u-46,u+40):
        d.rectangle((a,b-110,a+5,b+3),fill=theme[1],outline=INK)
        d.line((a+1,b-109,a+1,b+1),fill=theme[3])
    for a in (u-15,u+28):window(d,a,b-96)
    d.rectangle((u-41,b,u+40,b+4),fill=theme[1],outline=INK)
    carpet(d,(x-1,y-3,x+1,y-1),theme)
    doormat(d,x-1,y,3,theme)
    furnish(d,theme,parts)


@each([52])
def royal(p):
    # The exact same fifteen banks in both eras. The cabin data is
    # multiplexed on the right half, isolated by the room framing.
    rooms=[]
    floor=p.dry.copy()
    floor[:,60:]=False
    floor|=patch(p,(27,11,31,28),(13,15,21,19),(37,15,43,18),(2,15,52,17),
                  (22,11,26,14),(32,11,36,14),(17,5,26,7),(38,5,52,7))
    floor[29,:]=False
    floor[29,29]=True
    p.arrivals={(29,28)}
    views=[]
    for w in p.warps:
        a,b=w["at"]
        if a>62:continue
        if w["source_warp"]=="royal_unova":
            relocate(p,w,(29,29),(19,16),(18,16),"left")
            continue
        returns=[t for t in p.warps if t["at"][0]>62 and t["to"]["at"]==[a,b+1]]
        assert len(returns)==3
        x,y=sorted(tuple(t["at"])for t in returns)[1]
        relocate(p,w,(a,b),(x,y),(x,y-1),"up")
        for t in returns:
            relocate(p,t,tuple(t["at"]),(a,b),(a,b+1),"down")
        p.arrivals.update([(a,b+1),(x,y-1)])
        views.append([(x-2)*16-8,(y-7)*16,96,128])
        n=len(rooms)
        row,=[r for r in p.data["unova_cast"] if r["at"] and abs(r["at"][0]-x)<=2 and y-5<=r["at"][1]<y]
        style=PALETTES[(0,2,3,1,5)[n%5]]
        g,name,text=PASSENGERS[n]
        inside(p,*row["at"],g,name,text)
        parts=[("drawers",x-2,y-5,2),("leaf",x+2,y-5,n%3)]
        if n==14:parts=[("bed",x-2,y-5),("drawers",x+2,y-5,1)]
        if n%3==0:parts.append(("tea",x-2,y-2,2))
        elif n%3==1 and row["at"]!=[x+1,y-3]:parts.append(("sofa",x+1,y-2,2))
        else:parts.append(("sofa",x-2,y-2,2))
        floor[y-5:y,x-2:x+3]=True
        floor[y,x-1:x+2]=True
        for i,j in footprints(parts):
            if [i,j] in (row["at"],[row["at"][0],row["at"][1]+1]):raise ValueError((n,"guest",i,j))
            floor[j,i]=False
        rooms.append((a,b,x,y,parts,style))
    assert len(rooms)==15
    conversation(p,[("事务长","正南方金色的跳板通往飞云市。客舱分布在横廊前后。"),
                    ("水手","向上走到顶就是左舷。"),
                    ("水手","从这里向右走，能回到大堂。"),
                    ("乘务员","想回到甲板，走出房间南边的门就行。"),
                    ("水手","前面的通道绕过发动机房，再通到船头。"),
                    ("乘客","听见海风，我就知道又要出发了。"),
                    ("旅客","站在这里能看见船首破浪。")])
    decks(p,(29,28),mask=floor,box=(0,0,p.w,p.h),zoom=1.41)
    # Number the deck in horizontal rows, nearest gangway first. Keep
    # the same actors in the same cabins and the same physical return points.
    order=sorted(range(15),key=lambda k:(-rooms[k][1],rooms[k][0]))
    p.art["compartments"]=[views[i] for i in order]
    p.data["name"]="皇家合众号"
    def paint(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width,pic.height),fill=DARK)
        tile(pic,"sea",(0,0,62,31))
        d.rounded_rectangle((4,1,872,494),65,fill="#344563",outline="#bbe8ed",width=3)
        d.rounded_rectangle((9,3,867,487),61,fill="#f8dfb6",outline=INK,width=2)
        d.rounded_rectangle((16,10,860,481),57,fill="#e0ad79",outline="#c1845a",width=3)
        route=floor.copy()
        route[:,60:]=False
        holes=~route[:,:54]
        # Enclose staff and store rooms in opaque bulkheads. Nearby
        # cabin portholes always stay on the non-walkable side.
        for y in range(1,29):
            for x in range(2,53):
                if not holes[y,x]:continue
                u=x*16;v=y*16
                d.rectangle((u,v,u+15,v+15),fill="#596e90")
                if holes[y+1,x] and y%2==0:
                    d.line((u,v,u+15,v),fill="#516485")
                    d.line((u,v+2,u+15,v+2),fill="#627799")
                if not holes[y+1,x]:
                    d.rectangle((u,v,u+15,v+15),fill="#f0dab9")
                    d.line((u,v,u+15,v),fill=INK)
                    d.line((u,v+2,u+15,v+2),fill=PALE,width=2)
                    d.line((u,v+13,u+15,v+13),fill="#975845",width=3)
                    if x%2 and holes[y,x-1] and holes[y,x+1] and not any(abs(a-x)<=1 and b==y+1 for a,b,*_ in rooms):window(d,u+8,v+5)
                if not holes[y,x-1] or not holes[y,x+1]:
                    a=u+(1 if not holes[y,x-1] else 14)
                    d.line((a,v,a,v+15),fill="#a9bfd3",width=2)
                if holes[y+1,x] and not holes[y-1,x]:
                    d.line((u,v+10,u+15,v+10),fill=STEEL,width=2)
        # Skylights and capped vents break up each roof, away from
        # the walk plane. No suggestion of a second passable deck.
        for cx,cy in [(15,10),(19,10),(26,21),(32,21),(37,21),(44,10),(47,21),(31,5),(6,20),(50,20)]:
            if not holes[cy-1:cy+2,cx-1:cx+2].all():continue
            a=cx*16+8;b=cy*16+8
            d.rounded_rectangle((a-19,b-15,a+19,b+14),4,fill=INK,outline="#8292ab")
            d.rounded_rectangle((a-17,b-14,a+17,b+10),3,fill="#a9b9c6",outline=INK)
            for k in (-14,-4,6):
                d.rectangle((a+k,b-10,a+k+8,b+8),fill="#3e6885",outline=INK)
                d.line((a+k+1,b-2,a+k+6,b-7),fill="#76b4c4",width=3)
                d.line((a+k+1,b+3,a+k+6,b-2),fill="#72a2b5")
        nautical.roofs(d,holes)
        balcony(pic,d,route,"plank",(INK,"#46557b","#b1cad5",PALE),thick=8)
        carpet(d,(3,15,51,17),PALETTES[2],1)
        carpet(d,(28,19,30,28),PALETTES[0],1)
        nautical.promenade(d)
        for num,i in enumerate(order,1):
            a,b,x,y,parts,theme=rooms[i]
            cabin(pic,d,x,y,parts,theme)
            nautical.visitor(d,pic,x,y,i,num)
            cabin_door(d,a,b,theme[2])
            nautical.label(d,a*16+8,max(8,b*16-19),num)
        for x in (26,32):
            for y in (19,23):
                d.ellipse((x*16+1,y*16-3,x*16+14,y*16+10),fill="#cd5644",outline=INK)
                d.ellipse((x*16+5,y*16+1,x*16+10,y*16+6),fill="#e5f0cf",outline="#9d483e")
        doormat(d,29,29,1,PALETTES[5])
    p.depth.append(paint)
