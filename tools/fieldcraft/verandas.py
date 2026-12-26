"""Reconcile old solid tiles with their actual ground material.

A removed wall can leave a traversable-looking patch in a plaza.
Reopen level, unobstructed cells. Mark actual level changes with
coping or fences and return park furniture to its existing bases.
"""
from PIL import ImageDraw
from .districts import reopen, support, rail
from .tiles import surface, speckle, sprite
from .habitation import exhibit
from .plan import cells


def rest(p,x,y,width,title,line):
    feet=cells(x,y,x+width-1,y)
    assert feet<=p.hard,(p.id,feet-p.hard)
    support(p,feet)
    for i in range(x,x+width):
        exhibit(p,i,y,line)
        p.objects[-1].update(bridge_seat=True,seat_prompt=title+"  ·  坐下歇一会儿吗？")
    def back(pic):
        d=ImageDraw.Draw(pic)
        l=x*16+2;r=(x+width)*16-3;v=y*16
        d.rounded_rectangle((l-2,v+6,r+2,v+14),radius=4,fill=(28,42,56,109))
        for u in (l+3,r-5):
            d.rectangle((u-1,v-6,u+3,v+12),fill="#688184",outline="#424158")
            d.line((u,v-4,u,v+10),fill="#bed5bc")
        for j in (-6,-2,4,7):
            d.rectangle((l,v+j,r,v+j+3),fill="#aa6546",outline="#68423e")
            d.line((l+1,v+j+1,r-1,v+j+1),fill="#f8cd8c")
            for u in (l+4,r-4):d.point((u,v+j+1),fill="#635453")
        for u in (l,r-3):
            d.rounded_rectangle((u-1,v,u+4,v+8),radius=1,fill="#90a59d",outline="#424158")
            d.line((u,v+1,u+2,v+1),fill="#dedebe")
    p.depth.append(back)


def hall(p):
    # Retire the old painted lamps and one-sided seats by the museum.
    # Both sides of the blue courtyard are open. A visitor can approach
    # each bench from the front, even while the museum party is outside.
    seats=cells(29,8,30,8)|cells(41,8,42,8)
    for x,y in sorted(cells(28,6,44,9)-seats-p.support):
        if p.fixed[y,x]:reopen(p,(x,y,x,y))
    clear(p,(47,9,48,9),(45,6,45,9))
    pockets(p,"hedge",(45,4,45,5))
    p.paving((27,4,45,9))
    p.lane(2,(28,7),(44,7),k="quay")
    p.lane(2,(31,7),(31,12))
    p.lane(2,(43,7),(43,12))
    p.linking([(31,10),(31,7),(33,7),(39,7),(43,7),(43,10)])
    def plaza(pic):
        d=ImageDraw.Draw(pic)
        for y in range(4,10):
            for x in range(27,45):
                tile="quay" if 28<=x<=44 and y>=6 else "sandstone"
                if y==9 and (33<=x<=34 or 38<=x<=39):continue
                pic.paste(surface(tile,speckle(x,y,31)%8),(x*16,y*16))
        # Service yard west of the museum has a rear hedge and a side
        # garden. Close the visual hole where the storage wall ended.
        for y in range(6,10):
            pic.alpha_composite(sprite("tree_compact"),(27*16,y*16-8))
        for x in (28,29,30,31,41,42,43,44):
            u=x*16;v=5*16
            d.rectangle((u,v+6,u+15,v+14),fill="#a28475",outline="#594c52")
            d.line((u,v+7,u+15,v+7),fill="#e7d59b",width=2)
        for x in (28,31,41,44):
            pic.alpha_composite(sprite("streetlamp"),(16*x,64))
        d.line((28*16,6*16,45*16-1,6*16),fill="#95abb2")
        d.line((36*16-6,6*16,37*16+5,6*16),fill="#e2c38a",width=3)
    p.depth.append(plaza)
    rest(p,29,8,2,"博物馆西侧","围墙另一边飘来烘咖啡豆的香味。")
    rest(p,41,8,2,"博物馆东侧","从这里望过去，能看清仓库外墙上的铁楼梯。")


def coast(p):
    # The offshore entrance and the stair meet level sand. The crop
    # of the high ledge starts on row 4. The erratic sits on rows 5–6.
    reopen(p,(43,2,46,3),(83,3,84,4))
    footing=cells(83,5,84,6)
    support(p,footing)
    p.data["street_refuges"]=[[x,y,82,y] for x,y in sorted(footing)]
    p.lane(2,(80,3),(85,3))
    # No passage over either side of the bluff. The only way up
    # remains the short central stair, kept at its surveyed width.
    from .tiles import rail as segment
    def lip(pic):
        d=ImageDraw.Draw(pic)
        for l,r in ((69,73),(77,84)):
            for x in range(l,r+1):
                assert p.fixed[8,x]
                u=x*16
                d.rectangle((u,8*16+10,u+15,8*16+15),fill="#bc8350")
                d.line((u,8*16+11,u+15,8*16+11),fill="#f4cf84")
                links=(8 if x>l else 0)|(2 if x<r else 0)
                pic.alpha_composite(segment("fence",links,x%5),(u,8*16-1))
        d.rectangle((74*16,8*16,77*16-1,10*16+4),fill="#b48868")
        for i in range(12):
            v=8*16+i*3
            d.line((74*16,v,77*16-1,v),fill="#fce3b6")
            d.line((74*16,v+1,77*16-1,v+1),fill="#bf916a")
            d.line((74*16,v+2,77*16-1,v+2),fill="#8e6856")
        # A ghost of the old bench extended one tile below the base.
        for x in range(53,56):pic.paste(surface("lawn",x%7),(x*16,46*16))
    p.depth.append(lip)
    rest(p,53,45,3,"林间桥头","一阵风穿过树梢。北边桥下的水声一下子变响了。")


def install(p):
    from .windworks import install as refit
    key=p.id.split("_",1)[1]
    refit(p,key)
    fittings(p,key)
    corner_plots(p,key)
    if key=="3":
        # The preschooler stands below the climbing frame. Six
        # consecutive cells of empty grass used to hide his approach.
        sandpit(p)
        reopen(p,(57,9,62,9))
        p.lane(3,(59,9),(60,13),(69,13))
        p.linking([(59,9),(60,10),(62,13),(69,13)])
    elif key=="undella":seaside(p)
    elif key=="lacunosa":rampart_gardens(p)
    elif key=="lentimas":
        from .tarmac import mesa
        mesa(p)
    elif key=="mistralton":
        from .tarmac import seaside_airport
        seaside_airport(p)
    elif key=="nacrene":hall(p)
    elif key=="14":coast(p)
    elif key=="accumula":
        rest(p,27,24,3,"广场花园","石阶上飘来两件乐器合奏的声音。")
    elif key=="icirrus":
        thawed_path(p)
        spans=[(23,24),(28,28)] if p.region=="bw" else [(23,28)]
        for l,r in spans:
            assert cells(l,52,r,52)<=p.hard
            rail(p,"fence",(l,52,r,52))


def clear(p,*rects):
    """Remove the disused portions of a specific retired foundation."""
    for rect in rects:
        for x,y in sorted(cells(*rect)-p.support-p.reserved):
            if p.fixed[y,x] and not (p.step[y,x] or p.wet[y,x] or p.encounters[y,x]):
                reopen(p,(x,y,x,y))


def pockets(p,style,*rects):
    # These planting strips and barrier caps are *only* on solid land.
    # Never add a new obstacle or draw over an existing approach.
    from .tiles import rail as segment
    spots=set().union(*(cells(*r)for r in rects))-p.support-p.reserved
    spots={q for q in spots if q in p.hard and not p.wet[q[1],q[0]] and not p.step[q[1],q[0]]}
    if not spots:return
    support(p,spots)
    def paint(pic):
        from .depots import flowerpot
        pot=flowerpot()
        for x,y in sorted(spots,key=lambda q:(q[1],q[0])):
            u=x*16;v=y*16
            links=sum((1<<i)for i,n in enumerate(((x,y-1),(x+1,y),(x,y+1),(x-1,y)))if n in spots)
            if style=="crate":
                d=ImageDraw.Draw(pic)
                d.rectangle((u,v-3,u+15,v+14),fill="#b97a47",outline="#6e4b40")
                d.rectangle((u+1,v-2,u+14,v+1),fill="#edb66c",outline="#94623b")
                d.line((u+2,v+3,u+13,v+12),fill="#ecd191",width=2)
                d.line((u+2,v+12,u+13,v+3),fill="#eab572",width=2)
            elif style=="pot":pic.alpha_composite(pot,(u-1,v-4))
            elif style=="bush":
                pic.paste(surface("lawn",x%5),(u,v))
                pic.alpha_composite(sprite("tree_compact"),(u,v-8))
            else:
                if style=="hedge":pic.paste(surface("lawn",x%5),(u,v))
                pic.alpha_composite(segment(style,links,speckle(x,y,11)%7),(u,v))
    p.depth.append(paint)


def fittings(p,k):
    """Use the same pot scale on the shopping street as at the airport."""
    from .bungalows import uri
    from .plan import footprint
    for rows in p.props,p.additions:
        for i,(n,x,y,_) in enumerate(rows):
            if n=="planter_compact":rows[i]=[uri("gate_pot"),x,y,[9,20]]
    story={
        "nuvema":"坐在岸边等了一会儿，两朵浪花刚好一起拍在岩石上。",
        "striaton":"厨师把一筐新鲜蔬菜推进餐厅，锅子已经烧热了。",
        "undella":"椰子树叶子沙沙作响，风里带着海盐的味道。",
        "aspertia":"走过长长的台阶，抬头就能看到山顶的展望台。",
        "nimbasa":"隔着水道，还能听到远处球场的欢呼声。",
        "bw_zone_31":"道馆外，挑战者正排队往绿色招牌下的侧门走。",
        "b2_zone_31":"道馆外，挑战者正排队往绿色招牌下的侧门走。",
        "bw_zone_34":"宽街两侧都有楼梯，沿大道往北通向喷泉。",
        "b2_zone_34":"宽街两侧都有楼梯，沿大道往北通向喷泉。"}
    if k not in story:return
    for prop in p.additions:
        if not prop[0].endswith("/street/bench.png"):continue
        l,_,r,y=footprint(prop)
        for x in range(l,r+1):
            if not p.fixed[y,x] or any(o["at"]==[x,y] for o in p.objects):continue
            if not any(p.inside(q) and p.dry[q[1],q[0]] and q not in p.ports|p.guests for q in
                       ((x,y+1),(x+1,y),(x-1,y),(x,y-1))):continue
            exhibit(p,x,y,story[k])
            p.objects[-1].update(bridge_seat=True,seat_prompt="要和伙伴们在长椅上歇一会儿吗？")


def corner_plots(p,k):
    if k=="nuvema":
        clear(p,(5,4,8,4),(10,4,12,4),(5,20,5,21),(6,21,7,21),(9,21,11,21),
            (12,12,13,12),(15,12,16,12),(17,21,18,21),(20,21,21,21),(16,16,17,16))
        clear(p,(7,7,7,7),(6,20,6,20))
        p.bed("mix",(6,20,6,20))
        p.lane(2,(8,21),(8,22),(10,22))
        p.lane(2,(19,21),(19,22),(17,22))
    elif k=="striaton":
        from .parterre import western_park
        western_park(p)
        # The restaurant and the school face the same uninterrupted plaza.
        clear(p,(36,10,42,10),(36,11,42,11),(43,11,48,11),(49,10,55,11),
              (55,6,55,9),(57,17,57,23),(54,18,56,18),(54,23,56,23),
              (39,22,41,22),(42,20,43,22),(45,24,48,24),(45,20,48,20))
        pockets(p,"hedge",(41,7,42,9))
        pockets(p,"pot",(41,9,41,9),(42,10,43,10))
        clear(p,(32,19,32,20),(33,19,33,19))
        pockets(p,"bush",(32,18,33,18))
        p.paving((32,19,35,25))
        p.keep[19:26,32:36]=False
        pockets(p,"hedge",(40,18,43,19),(45,18,48,19))
        rest(p,38,26,3,"池边街角","对面的池畔寓所亮着灯，路的尽头能听见水流声。")
        rest(p,45,26,3,"料理教室外","烤箱的香气顺着风从路口那边飘来。")
        pockets(p,"white",(35,26,37,26),(41,26,44,26),(55,26,58,26))
        p.lane(2,(38,11),(39,11),(39,14))
        p.lane(2,(52,11),(52,13))
        p.lane(2,(53,24),(57,24))
    elif k=="floccesy":
        clear(p,(8,16,13,16),(8,17,8,21),(9,21,13,21),
              (14,25,15,27),(8,24,8,27),(24,49,24,53),
              (7,53,11,53),(19,53,23,53),(25,53,29,53))
        clear(p,(11,53,13,53),(16,20,26,20),(7,24,7,27))
        pockets(p,"bush",(21,16,21,19))
        pockets(p,"hedge",(11,53,13,53))
        pockets(p,"hedge",(8,14,12,15))
        pockets(p,"pot",(19,53,19,53),(28,53,28,53))
        pockets(p,"pot",(10,25,10,25),(9,24,9,24))
    elif k=="accumula":
        clear(p,(6,6,13,6),(15,6,19,6),(25,8,29,8),(4,20,7,20),(26,17,30,17))
        pockets(p,"bush",(12,2,13,4))
        pockets(p,"white",(12,5,13,5))
        pockets(p,"white",(8,18,8,23),(2,29,19,29))
        pockets(p,"hedge",(2,30,19,31),(22,12,31,12))
        from .hilltown import lift
        lift(p)
    elif k=="virbank":
        clear(p,(16,8,20,8),(30,8,38,8),(31,28,34,28),(39,28,42,28),
              (48,28,52,28),(6,28,11,28))
        pockets(p,"crate",(29,22,30,23),(29,26,30,27),(39,27,40,27),(30,7,30,7))
        pockets(p,"iron",(29,24,29,25),(43,23,43,27))
    elif k in ("aspertia","aspertia_lookout"):
        if k=="aspertia":
            clear(p,(18,6,19,6),(21,6,24,6),(14,35,18,35),(6,34,9,34),(17,19,18,20))
            clear(p,(18,7,19,7),(18,8,18,18),(19,19,19,19))
            pockets(p,"hedge",(17,6,17,10))
            p.verge("lawn",(18,8,18,18))
            p.bed("iris",(18,8,18,9),(18,15,18,17))
    elif k=="nimbasa":
        pockets(p,"pot",(36,43,36,43),(40,43,40,43))
        pockets(p,"iron",(44,47,46,47))
    elif k=="white_forest":
        pockets(p,"bush",(17,40,22,40),(21,41,22,44))
        clear(p,(16,46,17,46),(19,46,21,46))
        pockets(p,"bush",(56,41,57,41),(10,11,11,11))
    elif k=="black_city":
        clear(p,(40,32,42,36),(46,32,47,36),(48,35,49,35),(43,36,46,36))
        if p.region=="bw":
            clear(p,(49,9,53,9),(53,8,53,8))
        else:
            clear(p,(47,9,52,9))
        pockets(p,"pot",(48,9,48,9),(53,9,53,9))
    elif k=="mistralton":
        # A yellow hatch and wheel chocks mark the real propeller lane.
        def chocks(pic):
            d=ImageDraw.Draw(pic)
            for a,b in ((14,39),(13,38),(15,38),(14,38)):
                if not p.fixed[b,a]:continue
                u,v=16*a,16*b
                d.rectangle((u,v+7,u+15,v+13),fill="#556373",outline="#394359")
                for i in (1,7):
                    d.line((u+i,v+12,u+i+4,v+8),fill="#f5c254",width=3)
        p.depth.append(chocks)
        clear(p,(37,39,37,39),(42,39,43,39),(47,48,47,48),(17,13,17,13))


def seaside(p):
    """The same day at two beaches. Keep the supporting posts and chairs,
    including the two physically solid rows. Open the pale sand in front."""
    late=p.region=="b2"
    lots=(33,41) if late else (34,41)
    for x in lots:
        clear(p,(x-1,18,x+2,20))
        assert cells(x,18,x+1,19)<=p.support
        for i in (x,x+1):
            exhibit(p,i,19,"闭上眼睛，海浪卷走了脚边的沙子。")
            p.objects[-1].update(bridge_seat=True,seat_prompt="要在遮阳伞下听一会儿海浪吗？")
    def mats(pic):
        d=ImageDraw.Draw(pic)
        for x,c in zip(lots,("#cc6e69","#5f8cba")):
            u=x*16
            d.rounded_rectangle((u-1,18*16+7,u+32,319),radius=2,fill="#fff7cf",outline="#ad8a76")
            for v in (18*16+8,19*16+9,19*16+12):
                d.line((u+1,v,u+30,v),fill=c)
    p.depth.append(mats)
    if late:
        # The juice stand, palms and each step occupy their original
        # cells. Nobody has to squeeze through the chairs to reach them.
        clear(p,(28,18,28,21),(33,16,38,16),(36,15,37,15),(31,10,31,10),
              (35,10,35,10),(20,9,21,9),(43,9,43,9),(41,16,45,16))
        clear(p,(29,10,35,10),(30,11,30,11),(22,9,25,9),(37,10,37,10))
        pockets(p,"pot",(36,10,36,10))
        p.square("shell",(29,20,44,21))
        p.linking([(20,21),(30,21),(33,20),(41,20),(44,21),(46,21)])
        pockets(p,"fence",(28,17,28,17),(32,17,32,17),(40,17,40,17),(46,17,46,17))
        pockets(p,"pot",(28,16,28,16),(32,16,32,16))
    else:
        # The old mansion formed a six-cell blind wall over the flower
        # garden and the path to the hidden object at the back of the lot.
        clear(p,(7,11,9,12),(4,11,6,11),(15,11,18,12),(20,3,21,12),(19,4,19,9),
              (23,11,24,11),(26,11,27,11),(30,11,31,11),(33,11,34,11),
              (38,11,39,11),(41,11,42,11),(17,19,18,19))
        clear(p,(46,7,50,7),(47,8,47,8))
        pockets(p,"bush",(50,8,50,8),(51,7,51,8))
        p.lane(2,(20,13),(20,3))
        p.linking([(21,14),(20,11),(20,7),(20,3)])
        p.bed("mix",(19,5,19,7),(19,11,19,12),(4,11,6,11),(8,11,9,12))
        p.square("promenade",(24,11,26,12),(31,11,33,12),(39,11,41,12))
        pockets(p,"bush",(2,2,3,8),(3,2,18,3),(4,4,5,7))
        pockets(p,"hedge",(2,9,2,12),(4,8,5,10),(6,4,18,4),(2,20,3,20),(2,24,3,24))
        pockets(p,"pot",(2,11,5,11),(19,3,19,3),(10,20,11,20))
        pockets(p,"fence",(12,20,21,20),(22,21,26,21),(26,18,26,20),(27,17,27,19))
        pockets(p,"bush",(22,19,23,20),(25,19,25,20),(24,20,24,20))
        p.square("shell",(30,20,43,21))
        p.linking([(31,18),(31,20),(34,20),(37,21),(41,20),(43,20)])


def rampart_gardens(p):
    """Only the dead flower strips below the ramparts are planted.
    At the east stair and the central underpass the height masks win."""
    from .borders import daisies
    beds=[(2,19,4,22),(2,28,4,31),(8,28,10,31),(25,28,27,31)]
    def garden(pic):
        d=ImageDraw.Draw(pic)
        for l,t,r,b in beds:
            assert cells(l,t,r,b)<=p.hard
            for y in range(t,b+1):
                for x in range(l,r+1):
                    pic.paste(surface("lawn",speckle(x,y,3)%7),(16*x,16*y))
            a,v,z,q=16*l,16*t,16*r+15,16*b+15
            for i,ink in enumerate(("#635254","#ad9081","#efd6ac","#74645a")):
                d.rectangle((a+i,v+i,z-i,q-i),outline=ink)
            for x in (l,r):
                for y in (t+1,b-1):
                    daisies(d,x*16+(10 if x==l else 5),y*16+7,1 if b<30 else 2)
            for x in range(l,r+1):
                pic.alpha_composite(segment("hedge",2 if x==l else 8 if x==r else 10,x%6),(16*x,q-15))
            if t==19:pic.alpha_composite(sprite("tree_compact"),((l+1)*16,t*16+10))
    from .tiles import rail as segment
    p.depth.append(garden)
    rest(p,15,30,2,"西边的花台","依稀听见城墙那边传来野生宝可梦的叫声。")
    rest(p,19,30,2,"东边的花台","从这里望过去，东边的石阶一直通到桥上。")


def sandpit(p):
    # The sandpit is a playable clearing next to the slide. Its small
    # red shovel used to occupy a larger invisible 2x2 square.
    foot=cells(54,11,55,12)
    assert foot<=p.hard
    support(p,foot)
    for x,y in sorted(foot):
        exhibit(p,x,y,"用水桶扣出四座沙塔，最高的一座上插着小旗。门口的脚印比掌心还小。")
    def castles(pic):
        d=ImageDraw.Draw(pic)
        u=55*16;v=12*16
        d.ellipse((u-15,v-2,u+15,v+13),fill="#9e815a")
        d.ellipse((u-15,v-5,u+14,v+11),fill="#e4bf77",outline="#bc8e55")
        scorch="#94663f";cream="#fff6bf"
        for x,y,r in ((-7,-4,6),(7,-4,6),(0,0,8),(-10,7,5),(10,7,5)):
            a=u+x;b=v+y
            h=r*2
            d.polygon(((a-r,b),(a+r,b),(a+r-2,b-h),(a-r+2,b-h)),fill="#f2c466",outline=scorch)
            d.line((a+r-3,b-h+1,a+r-1,b),fill="#be8947",width=2)
            d.line((a-r+3,b-h+1,a-r+1,b),fill=cream)
            d.rectangle((a-r+1,b-h-1,a+r-1,b-h+2),fill="#f4d28e",outline=scorch)
            d.line((a-r+2,b-h,a+r-2,b-h),fill=cream)
            d.line((a,b-h+5,a,b-h+7),fill=scorch,width=2)
            if not x:
                d.line((a,b-h,a,b-h-11),fill=scorch)
                d.polygon(((a,b-h-12),(a+10,b-h-9),(a,b-h-6)),fill="#f15341",outline="#9d5044")
        d.rounded_rectangle((u-4,v+1,u+4,v+8),radius=2,fill="#8d5935",outline="#efcc72")
        for j in range(9):
            a=u-19-speckle(0,j,4)%12;b=v+6+speckle(1,j,4)%19
            d.ellipse((a,b,a+1,b+1),fill="#ac895f")
    p.depth.append(castles)


def thawed_path(p):
    # The roadside trees were centres projected into empty walking
    # space above their real roots. Redraw the narrow strip from grass.
    forest=[(15,16),(17,18),(17,20),(15,22)]
    bases=set().union(*(cells(x,y,x+1,y+1) for x,y in forest))
    assert bases<=p.hard
    support(p,bases)
    clear(p,(14,45,15,45),(14,44,14,44))
    def ground(pic):
        from .airstrip import fir
        tree=fir()
        raw=sprite(p.art["scene"][0])
        sod=raw.crop((17*16,14*16,18*16,15*16))
        for x,y in sorted(cells(15,14,18,23)|cells(14,44,15,45)):
            pic.paste(sod,(16*x,16*y))
        for x,y in forest:
            pic.alpha_composite(tree,((x+1)*16-tree.width//2,(y+2)*16-tree.height))
    p.depth.append(ground)
