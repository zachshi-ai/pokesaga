"""Multi-level gyms: the same platform mask drives the artwork, passages
and walking tests. The empty part of a shaft or pool has no walk surface."""
import numpy as np
from PIL import ImageDraw
from scipy import ndimage
from .habitation import each,INK,PALE,GOLD,WOOD,PALETTES,exhibit,doormat
from .academy import inside,doorway
from .courts import tile,unproject,arena
from .family import dress,anchors,dist
from .plan import cells,adjacent
from .relic import start
from .districts import pickups
from .tiles import speckle,surface
from .native import coords
from .pastures import patch

SAND="#efa85c"
LIME="#88efbc"
DARK="#182337"
STEEL="#95afbd"


def relocate(p,row,at,sill,landing,bearing):
    """Place a two-way doorway with a separate receiving tile."""
    p.ports.discard(tuple(row["at"]))
    row["at"]=list(at)
    row["to"].update(at=list(landing),arrival_from=list(sill),facing=bearing)
    row.pop("settled",None)
    p.ports.add(at)


def cable(p,k,a,b):
    assert a not in p.ports and b not in p.ports,(p.id,a,b)
    runs=p.data.setdefault("unova_mechanisms",[])
    n=len(runs)
    runs.append({"from":list(a),"to":list(b),"kind":k,"index":n})
    for q,r in ((a,b),(b,a)):
        p.warps.append(dict(at=list(q),trigger="step",source_warp=f"mechanism_{k}_{n}",
                            to=dict(region="unova",map=p.data["id"],at=list(r),unova_native=True)))
        p.ports.add(q)


def decks(p,spawn,*,mask=None,zoom=1.3,skip=(),reserve=(),box=None):
    if mask is not None:
        p.fixed[:]=~mask
        p.dry=mask
        p.hard=coords(p.fixed)
        p.data["physics"]["collision"]=p.fixed.astype(int).tolist()
    floor=coords(p.dry)
    if not box:
        xs,ys=zip(*floor)
        box=(max(0,min(xs)-2),max(0,min(ys)-3),min(p.w,max(xs)+3),min(p.h,max(ys)+3))
    p.art["camera_bounds"]=[i*16 for i in box]
    p.art["field_framing"]={"zoom":zoom}
    p.data["street_disjoint"]=True
    p.indoor=True
    p.road[p.dry]="slate"
    people={tuple(n["at"]) for n in p.npcs}|set(reserve)|pickups(p.data)
    people.update(tuple(r["at"]) for r in p.data["unova_cast"] if r["at"] and
                  (3000<=r["script"]<4000 or r["script"]==1))
    people-=set(skip)
    arrivals=p.arrivals-p.ports
    if (people|p.ports|arrivals)-floor or people&(p.ports|arrivals):
        raise ValueError((p.id,"position",(people|p.ports|arrivals)-floor,people&(p.ports|arrivals)))
    p.guests=people.copy()
    walk=floor-p.ports-people-coords(p.step)
    start(p,spawn,anchors(p,walk-arrivals-{spawn}))
    if spawn not in walk:raise ValueError(("spawn",spawn))
    # Explicitly approach every ride, on both ends, without crossing
    # another trigger. Use all banks if a launch tile separates them.
    mask=np.zeros_like(p.dry)
    for x,y in walk:mask[y,x]=1
    islands,n=ndimage.label(mask)
    stops=[set() for i in range(n+1)]
    for q in p.ports|people:
        available=set(adjacent(q))&walk
        if not available:raise ValueError((p.id,"no approach",q))
        for x,y in available:
            stops[islands[y,x]].add((x,y))
    for x,y in arrivals|{spawn}:stops[islands[y,x]].add((x,y))
    for i in range(1,n+1):
        area=coords(islands==i)
        if len(area)<2:continue
        choices=stops[i]
        choices.update([min(area),max(area),min(area,key=lambda q:q[::-1]),max(area,key=lambda q:q[::-1])])
        order=[min(choices&arrivals or choices)]
        choices.remove(order[0])
        while choices:
            pt=min(choices,key=lambda q:(dist(order[-1],q),q))
            order.append(pt)
            choices.remove(pt)
        p.linking(order)


def arrow(d,x,y,dx,dy,color,*,size=3):
    for i in range(-size,size+1):
        u,v=x+dy*i-dx*abs(i),y+dx*i-dy*abs(i)
        d.line((u,v,u-dx,v-dy),fill=color)


def cage(d,x,y,up=False):
    u=x*16;v=y*16
    d.rectangle((u-14,v-28,u+29,v+5),fill="#605564",outline=DARK)
    d.rectangle((u-9,v-25,u+24,v+3),fill="#26263c",outline=STEEL)
    for i in range(-8,24,6):
        d.line((u+i,v-22,u+i,v-1),fill="#534458")
        d.line((u+i,v-22,u+i+3,v-19),fill="#72636b")
    for i in (-13,24):
        d.rectangle((u+i,v-29,u+i+5,v+6),fill="#936950",outline=INK)
        d.line((u+i+1,v-28,u+i+1,v+5),fill=SAND)
        for j in (-26,-18,-10,-2):
            d.line((u+i+1,v+j,u+i+4,v+j+2),fill=GOLD,width=2)
    d.rectangle((u-16,v-32,u+31,v-25),fill="#6b7989",outline=DARK)
    d.line((u-15,v-31,u+30,v-31),fill="#dee2cf")
    d.rectangle((u-3,v-36,u+18,v-26),fill=DARK,outline=STEEL)
    arrow(d,u+8,v-33 if up else v-28,0,-1 if up else 1,LIME)
    d.rectangle((u-1,v,u+16,v+15),fill=INK,outline=SAND)
    for j in (5,11):arrow(d,u+8,v+j,0,-1,PALE)


@each([98])
def mining_lobby(p):
    later=p.region=="b2"
    x,y=(11,88) if later else (15,27)
    relocate(p,next(w for w in p.warps if w["source_warp"]=="scripted"),(7,4),(x,y),(x,y-1),"up")
    p.arrivals={(6,14),(7,5)}
    inside(p,9,9,187,"向导","从北边的升降机下井。站上有箭头的黄黑踏板，就能乘吊篮到对面的平台。")
    def draw(pic,d,theme):
        cage(d,7,4)
        # Hooks and helmet rack share the workbench collision.
        for u in (168,182,196):
            d.ellipse((u-6,169,u+5,179),fill=SAND,outline=INK)
            d.line((u-6,177,u+6,177),fill=GOLD,width=2)
            d.rectangle((u-2,170,u+2,174),fill=PALE,outline=INK)
        for u in (70,169):
            d.ellipse((u-8,18,u+8,34),fill=STEEL,outline=INK)
            d.ellipse((u-5,21,u+5,31),fill=DARK,outline=GOLD)
            d.line((u-8,26,u-8,40,u+8,40,u+8,26),fill=INK,width=2)
            d.line((u,26,119,26),fill=STEEL,width=2)
        for i in range(3):
            u=112+i*8
            d.line((u-3,116,u,113,u+3,116),fill=GOLD,width=2)
        for y in [6,8,10,12]:
            for x in (5,9):
                u=x*16+(14 if x==5 else 1)
                d.rectangle((u-1,16*y,u+1,16*y+14),fill=GOLD)
    dress(p,"帆巴市道馆·井口",(1,2,13,14),2,(6,5,8,14),
          [("chart",2,2,3),("exhibit",6,2,3),("exhibit",6,3,3),
           ("leaf",1,2),("drawers",10,2,4),("leaf",1,12),("leaf",13,13),
           ("sofa",2,10,3),("sofa",10,6,3),("work",10,11,3)],
          "安全须知  ·  到站后先走下踏板。想返回时，再原路踏上去。",
          service=[("值班员","下井时请看清脚边的黄色箭头。两条轨道相交的地方不能中途下车。")],
          subjects=[((11,11),"安全帽按大小排好了。每一顶都装有一盏小灯。")],
          details=draw,spawn=(7,13),zoom=1.5)
    p.art["field_framing"]["views"]=[[7,12,9,11,52,1.37]]


def shaft(pic,d):
    d.rectangle((0,0,pic.width,pic.height),fill="#171c2e")
    for y in range(-15,pic.height,17):
        for x in range(-19*(y%2),pic.width,38):
            a=speckle(x,y,1)
            if a%6==0:continue
            v=y+a%3
            d.polygon([(x+1,v+3),(x+8,v),(x+35,v+1),(x+37,v+10),
                       (x+34,v+15),(x+5,v+15),(x,v+12)],fill=["#242337","#28263d","#212237"][a%3])
            d.line((x+3,v+4,x+8,v+1,x+23,v+1),fill="#363148")
            if a%19==0:
                for i,h in ((13,7),(19,9),(25,5)):
                    d.polygon([(x+i-3,v+13),(x+i-2,v+h),(x+i+2,v+h-2),(x+i+3,v+12)],
                              fill="#538184",outline="#233b52")
                    d.line((x+i,v+h,x+i,v+h+2),fill="#95c1b0")
    for x in range(29,pic.width,160):
        d.rectangle((x,0,x+12,pic.height),fill="#373448",outline=DARK)
        for i in (1,9):
            d.line((x+i,0,x+i,pic.height),fill="#53404a",width=2)
        for v in range(2,pic.height,28):
            d.line((x+1,v,x+11,v+12,x+1,v+24),fill="#554251",width=3)
            d.rectangle((x-2,v,x+14,v+4),fill="#464055",outline="#272339")
            if v%5==0:
                d.ellipse((x+2,v-2,x+10,v+6),fill="#9c6347",outline="#663c40")
                d.ellipse((x+4,v,x+8,v+4),fill=GOLD)


def rail(d,a,b):
    x,y=a;u,v=b
    if x==u:
        l,t,r,z=16*x+8,16*min(y,v)+8,16*u+8,16*max(y,v)+8
        for j in range(t,z,9):
            d.rectangle((l-8,j,l+8,j+4),fill="#936151",outline=INK)
        for i in (-5,4):
            d.rectangle((l+i-1,t,l+i+2,z),fill="#5d657a",outline=DARK)
            d.line((l+i,t,l+i,z),fill=STEEL)
    else:
        assert y==v
        l,t,r,z=16*min(x,u)+8,16*y+8,16*max(x,u)+8,16*v+8
        for i in range(l,r,9):
            d.rectangle((i,t-8,i+4,t+8),fill="#936151",outline=INK)
        for j in (-5,4):
            d.rectangle((l,t+j-1,r,t+j+2),fill="#5d657a",outline=DARK)
            d.line((l,t+j,r,t+j),fill=STEEL)


def plate(d,q,r,lit=False):
    u,v=q[0]*16,q[1]*16
    i,j=np.sign(np.array(r)-q).tolist()
    d.rectangle((u,v,u+15,v+15),fill="#523e41",outline=DARK)
    for dx in range(1,14,6):
        for dy in (1,12):
            d.line((u+dx,v+dy+1,u+dx+2,v+dy-1),fill=SAND,width=2)
    d.rectangle((u+2,v+3,u+13,v+12),fill="#453850",outline="#e69947")
    arrow(d,u+8+2*i,v+8+2*j,i,j,LIME if lit else PALE)
    if lit:d.rectangle((u,v,u+15,v+15),outline=LIME)


def balcony(pic,d,mask,kind,colors,*,thick=11):
    """Bevel the continuous contour, including the inside corners."""
    dark,wall,rim,light=colors
    positions=coords(mask)
    for x,y in sorted(positions):
        if (x,y+1) in positions:continue
        u=x*16;v=y*16+16
        d.rectangle((u,v,u+15,v+thick),fill=wall)
        d.line((u,v+thick,u+15,v+thick),fill=dark,width=2)
        d.line((u,v+2,u+15,v+2),fill=rim)
        d.line((u,v+4,u+15,v+4),fill=dark)
        d.line((u,v,u,v+thick),fill=dark)
        if thick>6:
            d.rectangle((u+4,v+4,u+11,v+thick-2),fill=dark,outline=wall)
            d.point((u+6,v+6),fill=rim)
    for x,y in sorted(positions):
        u=x*16;v=y*16
        pic.paste(surface(kind,speckle(x,y,9)%6),(u,v))
        for i,j in [(0,-1),(-1,0),(1,0),(0,1)]:
            if (x+i,y+j) in positions:continue
            for m,c in enumerate((dark,light if j<=0 else rim,wall)):
                a=u+(15 if i>0 else 0)-i*m
                b=v+(15 if j>0 else 0)-j*m
                d.line((a,b,a+15*abs(j),b+15*abs(i)),fill=c)
            a=u+(15 if i>0 else 0)-i*3+abs(j)*3
            b=v+(15 if j>0 else 0)-j*3+abs(i)*3
            d.rectangle((a,b,a+1,b+1),fill=light)


def hoist(p):
    def paint(pic):
        d=ImageDraw.Draw(pic)
        shaft(pic,d)
        balcony(pic,d,p.dry,"quay",(DARK,"#4c596f",STEEL,"#eeedcb"))
        if p.region=="bw":
            arena(d,12,3,18,9,trim="#f8d276",line="#a96b47")
            land=(15,27)
        else:
            arena(d,44,16,48,20,trim="#f8d276",line="#a96b47")
            land=(11,88)
            from .arena_inlays import mine_index
            mine_index(d)
            for i in range(6):
                for j in range(6):
                    if (i,j)==(4,1):continue
                    a=16*(6+10*i)+8;b=16*(7+11*j)+8
                    # Each level carries a matching number of brass rivets.
                    for k in range(6):
                        d.ellipse((a+5*k-14,b-2,a+5*k-11,b+1),
                                  fill=GOLD if k<=5-j else "#485872",outline=WOOD)
            for y in (65,69,75,79,82,85):
                x=6 if y<=69 else 11
                for s in (-1,1):
                    a=x*16+8+s*(33 if y in (75,85) else 15)
                    b=y*16+6
                    d.rectangle((a-5,b-7,a+5,b+9),fill="#92644d",outline=INK)
                    d.rectangle((a-3,b-5,a+3,b+4),fill=GOLD,outline=WOOD)
                    d.rectangle((a-1,b-4,a+1,b+1),fill="#fff6c2")
            for x in (16,46):
                for y in (28,61):
                    a=x*16;b=y*16+50
                    d.rectangle((a-21,b,a+37,b+11),fill="#8e635b",outline=INK)
                    for k in range(0,48,8):
                        d.line((a-16+k,b+7,a-11+k,b+3),fill=GOLD,width=3)
        for row in p.data["unova_mechanisms"]:
            a,b=row["from"],row["to"]
            rail(d,a,b)
            plate(d,a,b,row.get("waylight"))
            plate(d,b,a)
        x,y=land
        a=x*16;b=y*16
        d.rectangle((a-17,b+15,a+32,b+37),fill=INK,outline=DARK)
        for x0 in (a-15,a+26):
            d.rectangle((x0,b+14,x0+4,b+35),fill=SAND,outline=WOOD)
        d.rectangle((a,b,a+15,b+15),fill=INK,outline=GOLD)
        for j in (6,12):arrow(d,a+8,b+j,0,1,PALE)
        d.line((a-6,b+17,a+21,b+17),fill=STEEL,width=3)
        d.rectangle((a-9,b+21,a+24,b+31),fill=DARK,outline=STEEL)
        arrow(d,a+8,b+23,0,-1,LIME)
    p.depth.append(paint)


@each(["bw_gym_driftveil"],["b2_gym_driftveil"])
def mine(p):
    later=p.region=="b2"
    x,y=(11,88) if later else (15,27)
    w=next(w for w in p.warps if w["source_warp"]=="scripted")
    relocate(p,w,(x,y),(7,4),(7,5),"down")
    p.arrivals={(x,y-1)}
    if not later:
        # Three elevations. The five foremen now have their own places:
        # two were projected onto each other and a third lost his footing.
        unproject(p,"lift")
        for row in p.data["unova_cast"]:
            if 3000<=row["script"]<4000:row["at"]=row["source_at"].copy()
        mask=patch(p,(9,21,21,26),(15,27,15,27),(7,15,12,18),(17,15,23,19),
                   (6,9,10,12),(20,9,24,12),(12,3,18,9))
        for a,b in [((10,21),(10,18)),((21,21),(21,19)),((8,15),(8,12)),
                    ((22,15),(22,12)),((12,16),(17,16)),((8,9),(8,6)),
                    ((22,9),(22,6)),((10,6),(12,6)),((20,6),(18,6))]:
            cable(p,"lift",a,b)
        mask|=patch(p,(6,4,10,6),(20,4,24,6))
        p.data["name"]="帆巴市道馆·竖井"
    else:
        mask=patch(p,*[(x1,y1,x1+4,y1+2) for x1 in range(4,56,10) for y1 in range(6,62,11)],
                   (6,64,7,75),(8,74,9,75),(9,71,13,78),(11,79,12,83),(9,84,13,88),
                   (44,16,48,20))
        mask[88,9:14]=False
        mask[88,11]=True
        for a in (16,46):
            for b in (19,52):
                if (a,b) not in p.ports:cable(p,"lift",(a,b),(a,b+9))
        for row in p.data["unova_mechanisms"]:
            if row["index"] in (0,6,12,13,14,15,16,17):
                row["waylight"]=True
        for i,text in enumerate([
            "跟着亮绿边的踏板去找馆主。矿工们还在四条支线尽头留了东西，想去看看吗？",
            "下面的支线用来装矿。找馆主的话，要沿左侧主井向上走。",
            "馆主在左手边的金色擂台！",
            "你看，右边还有好几处矿层。只有最左边的竖井能一直上到顶。",
            "这一层也能横穿。上面还有两条水平巷道。",
            "你已经在最高的一层了。要找菊老大，下一层往东走。",
            "沿主井乘到倒数第二层，转向右手边，经过三座小站，再往前一站就到了。",
            "", "绕过一整层了！回去时可以从西头下井。"]):
            if not text:continue
            row=p.data["unova_cast"][i]
            inside(p,*row["at"],row["model"],"井口向导" if not i else "矿工",text,row["facing"])
        p.data["name"]="帆巴市道馆·运输层"
    decks(p,(x,y-1),mask=mask,zoom=1.27)
    hoist(p)


def shift(q,r):
    return np.sign(np.array(r)-q).tolist()


def mist(pic,d):
    d.rectangle((0,0,pic.width,pic.height),fill="#23314c")
    for y in range(-10,pic.height+95,86):
        for x in range(-23,pic.width+68,96):
            n=speckle(x,y,12)
            if n%7==5:continue
            a=x+n%34+(y//86%2)*30;b=y+n%44
            d.polygon([(a-21,b),(a-18,b-24),(a-2,b-41),(a+9,b-49),(a+26,b-15),(a+27,b)],
                      fill="#293957")
            d.polygon([(a-6,b),(a-2,b-39),(a+10,b-47),(a+14,b-4)],fill="#324263")
            for u,v,r in [(0,1,12),(19,-4,15),(37,1,9),(49,3,6),(64,5,4)]:
                d.ellipse((a+u-r,b+v-r,a+u+r,b+v+r),fill="#364764")
            d.line((a-39,b+8,a+80,b+8),fill="#364764",width=5)
            d.line((a-18,b+12,a+26,b+12),fill="#435875")
            d.line((a+42,b+16,a+73,b+16),fill="#435875")


def crest(d,x,y,body):
    """A carved lintel with two horns protecting the elevated platform."""
    u=x*16+8;v=y*16
    for side in (-1,1):
        def poly(points,c,edge=INK):
            d.polygon([(u+i*side,v+j)for i,j in points],fill=c,outline=edge)
        poly([(7,-11),(20,-28),(21,-37),(25,-35),(26,-26),(16,-7)],GOLD)
        poly([(0,-27),(10,-21),(20,-21),(17,-14),(24,-7),(12,-3),(13,3),(1,7),(0,5)],body)
        poly([(0,-24),(9,-19),(8,-14),(0,-17)],"#f59a65",body)
        poly([(2,-8),(17,-17),(14,-10),(6,-6)],PALE)
        poly([(7,-11),(9,-11),(8,-8)],INK)
        poly([(12,-4),(10,6),(6,-1)],PALE)
    d.rounded_rectangle((u-7,v-6,u+7,v+3),3,fill="#814755",outline=DARK)
    for k in (-4,3):d.rectangle((u+k,v-4,u+k+1,v-2),fill=INK)


def rings(d,x,y,r=10):
    u=x*16+8;v=y*16+8
    for a,c in ((r,INK),(r-1,GOLD),(r-3,WOOD),(r-4,PALE)):
        d.ellipse((u-a,v-a,u+a,v+a),outline=c)
    d.ellipse((u-4,v-4,u+4,v+4),fill="#78debd",outline=INK)


@each(["bw_gym_opelucid"],["b2_gym_opelucid"])
def dragon(p):
    mask=p.dry.copy()
    later=p.region=="b2"
    if later:
        # Pass either embarkation pad on the central spine, with a real
        # waiting area at the fork and handrails along the long ascent.
        mask|=patch(p,(14,20,16,30),(14,31,16,46),(9,18,12,21),
                    (2,13,6,17),(16,13,20,17),(21,45,25,54),(16,46,22,47))
        mask[48:54,15]=False
        mask[17,11]=False
        mask[47,14:16]=True
        inside(p,25,51,187,"向导","沿着龙背向上，在分岔处从右上指向的红踏板去见馆主。","left")
        inside(p,15,20,32,"守台人","下方的朱红色踏板直通东塔。脚边的青色踏板能前往西塔的藏宝台。")
        inside(p,4,13,31,"守台人","这里是西塔。另一头的升降台直通东塔，馆主在那儿等你。")
        landing=(23,54)
    else:
        for x,y in [(14,27),(47,34),(52,48),(52,50)]:mask[y,x]=False
        mask[56,:]=False
        # The shortcut functions as a descent after reaching the dais.
        # A return ticket is only good once the badge has been earned.
        for w in p.warps:
            if w["at"]==[31,50]:
                relocate(p,w,(31,50),(32,5),(32,6),"down")
                w["to"].update(unova_requires=["u1_badge_8"],
                    unova_denied="这是从高台下来的捷径。拿到传说徽章后，就能从这里返回高台。")
            elif w["at"]==[32,5]:
                relocate(p,w,(32,5),(31,50),(31,51),"down")
        p.arrivals={(31,54),(32,6),(31,51),(57,34)}
        p.npcs[0].update(name="巡台人",lines=["龙背在云里绕了个弯。看准脚下的金边，沿着石道前进。"])
        inside(p,33,53,187,"向导","到前面的岔路再转上龙背。中间的传送圆环要等拿到徽章才能用。","left")
        landing=(32,54)
        p.art["unova_marks"]="return_ring"
        mask[47,28]=True
    decks(p,landing,mask=mask,zoom=1.21)
    def paint(pic):
        d=ImageDraw.Draw(pic)
        mist(pic,d)
        balcony(pic,d,mask,"slate",(DARK,"#7c4454","#e79166","#ffcf76"),thick=8)
        if later:
            from .arena_inlays import dragon_rise
            dragon_rise(d)
            for x in (4,18):
                crest(d,x,13,"#489893" if x==4 else "#b85751")
                arena(d,x-2,13,x+2,17,trim=PALE,line=GOLD)
            for y in range(26,46,3):
                a=15*16+8;b=y*16+5
                for i in (0,5):
                    for j,c in ((1,INK),(0,GOLD)):
                        d.line((a-8,b+i+j+5,a,b+i+j,a+8,b+i+j+5),fill=c)
                for s in (-1,1):
                    x=a+s*24
                    d.polygon([(x,b+5),(x+s*11,b-5),(x+s*9,b+5),(x,b+17)],fill="#cc7456",outline=INK)
                    d.line((x+s,b+5,x+s*9,b-3),fill=PALE)
            for row in p.data["unova_mechanisms"]:
                i,j=row["from"],row["to"]
                red=i==[15,23]
                a,b=[tuple(n*16+8 for n in pt) for pt in (i,j)]
                for div in range(1,9):
                    u,v=[x+(y-x)*div//9 for x,y in zip(a,b)]
                    if not mask[v//16,u//16]:
                        d.ellipse((u-1,v-1,u+1,v+1),fill=GOLD if red else LIME)
                for q,r in [(i,j),(j,i)]:
                    u,v=q[0]*16,q[1]*16
                    d.rounded_rectangle((u,v,u+15,v+15),3,fill="#c45448" if red else "#288983",outline=PALE)
                    dx,dy=shift(q,r)
                    if not dx or not dy:arrow(d,u+8+3*dx,v+8+3*dy,dx,dy,PALE)
                    else:
                        x=u+8+3*dx;y=v+8+3*dy
                        d.line((x-dx*5,y,x,y,x,y-dy*5),fill=PALE,width=2)
                        d.line((x,y,x-dx*7,y-dy*7),fill=PALE,width=2)
            doormat(d,22,55,3,PALETTES[0])
        else:
            crest(d,32,5,"#ba5157")
            arena(d,30,6,35,10,trim=PALE,line=GOLD)
            for x,y in [(31,50),(32,5)]:rings(d,x,y,8)
            for x,y in [(25,14),(39,25),(57,29),(31,44),(57,24),(46,46),(8,32)]:
                u=x*16+8;v=y*16+9
                d.ellipse((u-8,v-4,u+8,v+5),outline=GOLD)
            u=56*16;v=34*16
            d.rectangle((u,v,u+15,v+15),fill="#4d344e",outline=INK)
            arrow(d,u+7,v+8,1,0,GOLD);arrow(d,u+13,v+8,1,0,PALE)
            doormat(d,31,55,3,PALETTES[0])
    p.depth.append(paint)


def flower_pad(d,x,y,r=7,flower=True):
    d.ellipse((x-r,y-r+3,x+r,y+r+3),fill="#265575")
    d.ellipse((x-r,y-r+1,x+r,y+r+1),fill="#347559",outline="#284e5c")
    d.pieslice((x-r,y-r,x+r,y+r),-24,301,fill="#6abd68",outline="#256653")
    d.arc((x-r+1,y-r+1,x+r-1,y+r-1),143,283,fill="#c8e983")
    if flower:
        for i,j in [(-4,0),(0,-3),(4,0),(-2,2),(2,2)]:
            d.ellipse((x+i-2,y+j-3,x+i+2,y+j+1),fill="#fff0df",outline="#e785a0")
        d.rectangle((x-1,y-2,x+1,y),fill=GOLD)


@each([],["b2_gym_humilau"])
def lily(p):
    inside(p,17,72,187,"向导","浅色箭头标着睡莲的去向。想回来就先离开叶片，再从木板走上去。","left")
    decks(p,(16,74),zoom=1.29)
    def paint(pic):
        d=ImageDraw.Draw(pic)
        from .arena_inlays import lagoon
        lagoon(p,pic)
        far=~ndimage.binary_dilation(p.dry,iterations=2)
        for x,y in sorted(coords(far)):
            n=speckle(x,y,152)
            if n%19!=0:continue
            flower_pad(d,16*x+8,16*y+8,n%4+6,n%3==1)
            if n%3!=0:flower_pad(d,16*x+20,16*y+14,n%2+4,False)
        for row in p.data["unova_mechanisms"]:
            a,b=[[(j*16+8) for j in row[key]]for key in ("from","to")]
            n=max(abs(a[0]-b[0]),abs(a[1]-b[1]))//8
            for i in range(1,n):
                u,v=[x+(y-x)*i//n for x,y in zip(a,b)]
                d.arc((u-5,v-3,u+5,v+4),3,180,fill="#a0eeed",width=2)
                d.arc((u-6,v-4,u+6,v+3),215,342,fill="#64cfd4")
        balcony(pic,d,p.dry,"plank",("#284f62","#865343","#ffc379",PALE),thick=7)
        arena(d,13,2,19,7,trim="#fff0cd",line="#7c5141")
        for x,y in sorted(coords(p.dry)):
            if (x,y)in p.ports:continue
            u,v=x*16,y*16
            edge=p.fixed[y-1,x] or p.fixed[y+1,x]
            if not edge:continue
            for side in (-1,1):
                if not p.fixed[y,x+side]:continue
                a=u+(1 if side<0 else 14)
                b=v+(3 if p.fixed[y-1,x] else 13)
                d.rectangle((a-3,b-6,a+3,b+2),fill=WOOD,outline=INK)
                d.ellipse((a-4,b-8,a+4,b-3),fill="#fac478",outline=WOOD)
                d.line((a-1,b-6,a+1,b-6),fill=PALE)
        for row in p.data["unova_mechanisms"]:
            for a,b in [("from","to"),("to","from")]:
                x,y=row[a];i,j=shift(row[a],row[b])
                u=x*16+8;v=y*16+8
                flower_pad(d,u,v,11,False)
                if i*j:
                    d.line((u+5*i,v-2*j,u+5*i,v+5*j,u-2*i,v+5*j),fill=PALE,width=2)
                    d.line((u+5*i,v+5*j,u-4*i,v-4*j),fill=PALE,width=2)
                else:arrow(d,u+4*i,v+4*j,i,j,PALE,size=4)
        doormat(d,15,75,3,PALETTES[1])
    p.depth.append(paint)


def propeller(d,x,y,r):
    u=x*16+8;v=y*16+8
    d.ellipse((u-r,v-r,u+r,v+r),fill="#314359",outline=INK,width=2)
    d.ellipse((u-r+3,v-r+3,u+r-3,v+r-3),fill="#243049",outline=STEEL,width=2)
    d.ellipse((u-6,v-6,u+6,v+6),fill="#d86746",outline=INK)
    d.ellipse((u-3,v-3,u+2,v+2),fill=GOLD)


def tube(d,x,y,dx,dy):
    u=x*16+8;v=y*16+8
    d.ellipse((u-9,v-8,u+9,v+10),fill=INK)
    d.ellipse((u-8,v-8,u+8,v+8),fill="#367097",outline=STEEL)
    def body(a,b,w,color):
        d.line((u+dx*a,v+dy*a,u+dx*b,v+dy*b),fill=color,width=w)
    body(-4,11,12,INK)
    body(-4,10,9,"#ab4951")
    body(1,5,9,"#dd7753")
    body(6,10,12,"#f1b554")
    body(10,11,12,INK)
    arrow(d,u+3*dx,v+3*dy,dx,dy,PALE)


@each(["bw_gym_mistralton"],["b2_gym_mistralton"])
def hangar(p):
    later=p.region=="b2"
    mask=p.dry.copy()
    if later:
        # The old wind passage led to a camera spacer behind the wall.
        unproject(p,"wind")
        mask[0,:]=False
        spawn=(11,49)
        inside(p,12,46,187,"向导","鼓风机之间铺了浅色的防滑钢板。沿着钢板走，顺着指示灯转弯。","left")
    else:
        mask[4:10,[9,21]]=False
        spawn=(15,39)
        inside(p,17,37,187,"向导","看炮身上的箭头。起飞后会落在对面的炮台上，先走下来再乘下一座。","left")
    p.art["unova_marks"]="airflow"
    p.art["turbines"]=[]
    decks(p,spawn,mask=mask,zoom=1.23)
    def paint(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width,pic.height),fill="#304464")
        for y in range(0,pic.height,24):
            for x in range(0,pic.width,24):
                d.rectangle((x,y,x+23,y+23),fill="#415975",outline="#324766")
                d.line((x+2,y+1,x+21,y+1),fill="#54708b")
                for j in range(y+5,y+21,4):
                    d.line((x+4,j,x+18,j),fill="#324966",width=2)
                    d.line((x+5,j+2,x+18,j+2),fill="#516681")
        vacant=ndimage.distance_transform_cdt(~mask,metric="chessboard")
        for x,y in [(6,4),(16,4),(5,8),(16,8),(18,20),(19,30),(9,42),(16,43),(4,47),(18,48)] if later else [(15,25),(6,36),(24,38),(9,37),(21,6),(8,21),(25,21)]:
            if vacant[y,x]>=2:
                radius=min(35,int(vacant[y,x])*16-10)
                propeller(d,x,y,radius)
                p.art["turbines"].append([x*16+8,y*16+8,radius])
        balcony(pic,d,mask,"quay",("#202b47","#42608a","#f1ab59","#fce8a3"),thick=6)
        for x,y in sorted(coords(mask)):
            n=speckle(x,y,90)
            if n%4:continue
            for i,j in [(1,0),(-1,0)]:
                if not mask[y,x+i] and (x,y) not in p.ports:
                    u=x*16+8+6*i;v=y*16+8
                    d.rectangle((u-1,v-4,u+1,v+4),fill=DARK)
                    d.line((u,v-2,u,v+2),fill="#89f4df")
        from .arena_inlays import approach
        approach(d,mask,later,p.ports)
        if later:
            arena(d,9,2,13,6,trim=PALE,line="#597d98")
            doormat(d,10,50,3,PALETTES[2])
        else:
            arena(d,11,5,19,9,trim=PALE,line="#597d98")
            for row in p.data["unova_mechanisms"]:
                for a,b in [("from","to"),("to","from")]:
                    i,j=shift(row[a],row[b])
                    tube(d,*row[a],i,j)
            doormat(d,14,40,3,PALETTES[2])
    p.depth.append(paint)
