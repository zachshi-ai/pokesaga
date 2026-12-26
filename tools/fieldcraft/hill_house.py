"""The house on the north shelf above Driftveil's market. Keep the main
porch open at every story phase and put the visitors on its two sides."""
from PIL import ImageDraw
from .districts import support,local,rail
from .east_unova import neighbors
from .plan import cells
from .habitation import each,init,exhibit,trim_room,PALETTES,carpet,furnish,footprints,doormat


def terrace(p):
    later=p.region=="b2"
    if not later:
        # All three old exits went *behind* the north wall. Only the
        # cellar's pre-repair floor plan has this obsolete inbound mark.
        p.arrivals=set(p.arrivals)
        p.arrivals.discard((37,10))
        enclave=cells(35,8,38,9)|{(36,10),(37,10)}
        support(p,enclave)
        p.data["street_relocations"]=[[a,[37,12]]for a in sorted(enclave)]
    else:
        support(p,{(32,9),(32,10)})
        p.data.setdefault("unova_staging",{})["u2_rood"]={
            "story":[36,13],"guest1":[39,13],"lines":{"guest1":"我来看看这些家伙有没有真心照顾伙伴。罗德就在左边。"}}
    # The south half of the last terrain row is a painted cliff.
    # Fit a low rail here, move the observer to the existing bench.
    old=(39 if later else 38,15)
    for npc in p.npcs+p.data["unova_cast"]:
        if tuple(npc["at"])==old:
            npc["at"]=[41,13]
        if npc["at"]==[41,13] and "lines" in npc:
            npc["name"]="看护员" if later else "码头工"
            npc["facing"]="left"
            npc["lines"]=["罗德在照顾找不到主人的伙伴。上面的房间要轻声走。" if later else
                          "从石阶下去往西走就是市场。要往港口走，到了路口往南拐。"]
    p.reserved.discard(old);p.guests.discard(old)
    p.reserved.add((41,13));p.guests.add((41,13))
    rail(p,"fence",(33,15,42,15))
    p.data["street_plan"]=1
    p.data["street_actors"]=sorted(p.guests)
    p.keep[12:18,20:40]=False
    p.land[12:18,20:40]="lawn"
    p.road[12:18,20:40]=""
    p.lane(2,(21,17),(21,16),(25,16),(25,14),(31,14),(32,13),(37,13),k="trail")
    if later:
        p.keep[13:16,16:20]=False
        p.land[13:16,16:20]="lawn"
        p.lane(2,(16,14),(21,14),(21,16),k="trail")
    p.lane(3,(21,17),(21,18),k="trail")
    p.square("quay",(35,12,39,13))
    p.keep[12:15,40:44]=False
    p.bed("iris",(39,14,40,14),(42,12,42,14))
    p.linking([(32,14),(35,13),(37,12),(37,14),(38,14)])
    def hill(pic):
        from .peal import lamp
        d=ImageDraw.Draw(pic)
        for i in range(7):
            y=171+i*3
            d.rectangle((36*16+5-i,y,39*16-6+i,y+2),fill="#786662")
            d.line((36*16+6-i,y,39*16-7+i,y),fill="#f5e6c6")
        for x in [35,39]:lamp(d,x*16+8,191)
    p.depth.append(hill)


def green_baize(d,x,y):
    u=x*16;v=y*16
    d.rounded_rectangle((u-1,v-5,u+63,v+30),5,fill="#704332",outline="#402b36",width=2)
    d.rounded_rectangle((u+2,v-2,u+60,v+25),3,fill="#368466",outline="#bb8561",width=2)
    for a in [u+4,u+31,u+58]:
        for b in [v,v+23]:
            d.ellipse((a-2,b-2,a+2,b+2),fill="#241c33")
    for a,b,c in [(15,10,"#fff7db"),(42,12,"#efb43c"),(45,10,"#cc6754"),(45,14,"#263047"),(48,13,"#6cabd2")]:
        d.ellipse((u+a-2,v+b-2,u+a+2,v+b+2),fill=c,outline="#30313d")
        d.point((u+a-1,v+b-1),fill="white")
    d.line((u+2,v+13,u+13,v+11),fill="#ffe7a1",width=2)


@each([104],[])
def reading_club(p):
    p.data["name"]="帆巴市·山坡俱乐部"
    for w in p.warps:
        w["to"].update(at=[37,12],facing="down")
    theme=PALETTES[1]
    group=[("books",1,7,3),("books",6,7,3),("books",9,7,4),("leaf",13,7,1),
           ("sofa",2,8,3),("tea",2,10,3),("leaf",1,11,2),("leaf",13,12,1),
           ("tea",9,13,3),("sofa",2,16,3),("books",10,16,3),("leaf",1,17,1),("leaf",13,17,2)]
    wall=footprints(group)|cells(9,8,12,9)
    # Keep the former pool player's identity, but put their feet on the
    # south side of the table instead of standing on the green cloth.
    for actor in p.npcs:
        if actor["at"]==[11,9]:actor["at"]=[11,10]
    init(p,(7,16),(0,4,15,20),cells(1,7,13,17)|cells(6,18,8,18),wall=wall,
        anchors=[(7,11),(6,11),(8,11),(4,13),(11,14),(7,15)])
    neighbors(p,{(11,10):("球手","轻一点，先瞄准右边的底袋。"),
                 (2,11):("棋友","那边在打球，这边安静。我等朋友来下棋。"),
                 (2,14):("退休船员","傍晚爬上这个坡，就能看到货船进港。"),
                 (13,14):("常客","道馆在这栋房子东边，沿坡道下去再向东走。"),
                 (9,11):("工人","市场北边这条路很陡。夜里认准两盏灯，就知道到门口了。"),
                 (5,9):("读者","北面的木架上，整整一排都是航海日志。")})
    exhibit(p,6,7,"翻旧的航海日志里夹着一张帆巴吊桥通车那天的剪报。")
    exhibit(p,10,9,"木条上刻着小字。打完一局，请把球杆放回架上。")
    def paint(pic):
        d=trim_room(pic,1,7,13,17,theme,windows=[(4,2),(10,3)])
        carpet(d,(1,8,5,11),theme,1)
        carpet(d,(8,12,12,14),theme,2)
        furnish(d,theme,group)
        green_baize(d,9,8)
        doormat(d,6,18,3,theme)
    p.depth.append(paint)
    p.linking([(6,17),(7,16),(3,12),(6,8),(10,10),(13,15),(8,17)])


@each([],[104])
def refuge(p):
    p.data["name"]="帆巴市·罗德的安置所"
    theme=PALETTES[2]
    group=[("books",1,5,4),("leaf",5,5,1),("books",10,5,4),("bed",4,6),
           ("bed",10,6),("tea",2,9,2),("tea",11,9,2),("leaf",1,6,2),
           ("sofa",2,15,3),("books",10,15,3),("leaf",13,15,2),
           ("tea",5,18,2),("leaf",13,18,1),("tea",10,20,3),("sofa",5,22,3),
           ("books",2,23,2),("leaf",1,24,1),("leaf",13,24,2)]
    floor=cells(1,5,13,10)|cells(6,11,8,13)|cells(1,14,13,24)|cells(6,25,8,25)
    init(p,(7,24),(0,1,15,27),floor,wall=footprints(group),
        anchors=[(7,7),(6,8),(9,8),(7,18),(8,17),(7,20)])
    local(p,4,17,"照料员","有人走远了，伙伴还会在门口等。我们先帮它们记下名字和家的方向。",22)
    local(p,3,7,"值班员","楼上是休息室，刚睡着的小家伙怕生。",64,"right")
    exhibit(p,6,18,"一本领养登记簿。最后一页夹着一小撮黑色绒毛。")
    exhibit(p,10,5,"每只伙伴都有自己的观察卡。要让它们自己决定，愿不愿意和新朋友出发。")
    def paint(pic):
        from .karst import steps
        d=trim_room(pic,1,5,13,24,theme,windows=[(3,3),(9,2)])
        for a,b in [(0,5),(9,14)]:
            d.rectangle((16*a,175,(b+1)*16-1,223),fill="#27233b")
            d.rectangle((16*a,192,(b+1)*16-1,223),fill=theme[1],outline="#342e45")
            d.line((16*a,193,(b+1)*16-1,193),fill=theme[0],width=3)
            d.line((16*a,216,(b+1)*16-1,216),fill=theme[3],width=2)
        steps(d,6,11,8,13)
        carpet(d,(4,16,9,20),theme,1)
        carpet(d,(6,6,8,9),theme,2)
        furnish(d,theme,group)
        doormat(d,6,25,3,theme)
    p.depth.append(paint)
    p.linking([(6,24),(7,19),(5,16),(10,18),(7,13),(7,8),(10,8),(8,24)])
