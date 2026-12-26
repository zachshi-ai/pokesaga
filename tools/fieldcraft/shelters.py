"""Walks with an actual destination on the Kalos garden and coast roads.

Where a bed, a resting place or a guest occupies an old standing tile,
record a return tile, crossing only the newly occupied footprint.
"""
from .plan import adjacent
from .tiles import speckle
from .kalos import seat,fixture,place,resident,rail,signs
from PIL import ImageDraw


def refuge(p,change):
    avoid=p.ports|p.guests|p.reserved|p.arrivals|p.pick|set(p.fences)
    if not change:return
    rows=p.data.setdefault("street_refuges",[])
    for x,y in sorted(change):
        # Only address the new bed itself. The other side of an older
        # barrier or another story area is never a potential landing.
        queue=[(x,y)]
        tried=set(queue)
        spots=[]
        for pt in queue:
            for q in adjacent(pt):
                if q in tried or not p.inside(q):continue
                tried.add(q)
                if q in change:queue.append(q);continue
                a,b=q
                if q in avoid or not p.dry[b,a] or p.step[b,a] or q in p.cover:continue
                spots.append((abs(x-a)+abs(y-b),not p.is_lane(q),b<y,a,b))
        if not spots:raise ValueError((p.id,"no landing beside",x,y))
        for _,_,_,a,b in sorted(spots)[:2]:
            rows.append([x,y,a,b])


def garden(p):
    # Both side gardens reach a shaded seat from the skaters' lane.
    # Their ends are aligned, not two bits of paving ending in grass.
    p.scenic_zoom=1.38
    p.scenic=[[61,82,15,12,69]]
    for x,side in ((40,1),(80,-1)):
        p.lane(2,(x+7*side,54),(x,54),(x,53),k="trail")
        seat(p,x,52,"风里有花粉的甜味。轮滑鞋的声音沿着喷泉绕了一整圈。" if side==1 else
             "树篱挡住了风。偶尔有几片花瓣从上面飘来，落到长椅边。")
        place(p,"tree",(x-2,53),(x+4,53),width=2)
        p.bed("mix",(x-3,50,x-2,50),(x+2,50,x+3,50))
        p.bed("iris" if side==1 else "rose",(x-2,51,x+2,51),(x-2,56,x+2,56))
        p.bed("mix",(x-3,54,x-2,55) if side==1 else (x+2,54,x+3,55))
    p.square("promenade",(38,37,40,39),(78,37,82,39))
    p.bed("rose",(36,36,37,39),(83,37,84,39))
    resident(p,43,55,"lass","写生的少女","我在画西园。喷泉水花后面那条石板路，能一直通到城门口。","left")


def glade(p):
    # A curve in the long route opens towards an autumn clearing. The
    # low flowers and leaf litter continue past the end of the rail.
    p.lane(2,(107,28),(111,28),(114,25),k="dirt")
    seat(p,114,24,"落叶积在木椅的缝隙里。合上眼睛，能听见河谷里的水声。")
    place(p,"tree",(114,22),(117,23),(117,25),(111,32),(113,31),width=2)
    rail(p,"fence",(113,23,115,23),(116,26,116,28))
    p.bed("mix",(111,23,112,25),(114,27,115,28),(109,30,110,31),(116,20,117,21))
    resident(p,111,26,"camper","露营的少年","我从荒废旅馆过来的。看见北边的木栅栏就拐向西，别一路跑到１５号道路去了。","up")


def fork(p):
    # The grey roof of the league checkpoint is visible to the west.
    # Leave trainer sight lines along the southern fork unobstructed.
    signs(p,(58,43,"西　徽章检验大门　　东北　流星小屋\n南　沿台阶下到水边"))
    rail(p,"fence",(56,43,57,43))
    p.road[42:44,56:59]=""
    p.bed("iris",(56,42,58,42))


def coast(p):
    # Follow the break between the rails from the city's southern walk.
    # The rock at its mouth is a scripted Rock Smash target.
    city=p.road.copy()
    p.lane(2,(78,110),(78,114),(83,116),(90,116),(92,114),k="trail")
    p.road[city!=""]=city[city!=""]
    place(p,"tree",(85,115),(90,115),width=2)
    seat(p,87,115,"有人用树枝在沙上画了一个赛道，浪刚好洗掉最后那个弯。")
    rail(p,"piling",(84,118,86,118),(89,118,91,118))
    p.bed("iris",(83,114,85,114),(90,117,92,117),(76,114,78,114))
    p.bed("mix",(81,118,83,118),(87,114,90,114))
    resident(p,88,117,"schoolkid","观赛的小孩","上面那条街能回市里。顺着它往东，就能听见车铃响了。","down")


def headland(p):
    # From the quiet east end of the town, a winding sand path to the
    # outer side of the sheltered cove. Keep the western strand open.
    city=p.road.copy()
    p.lane(2,(61,94),(64,94),(67,91),(67,88),(65,86),k="trail")
    p.lane(2,(67,91),(70,91),(72,93),(72,96),(70,99),(69,99),k="trail")
    p.road[city!=""]=city[city!=""]
    place(p,"tree",(61,92),(65,91),(71,94),width=2)
    rail(p,"white",(66,86,68,86),(68,89,68,90))
    p.bed("iris",(59,92,60,93),(62,90,63,91),(68,92,69,93))
    p.bed("mix",(63,87,64,87),(65,88,65,89),(67,93,68,94))
    resident(p,68,87,"tuber","捡贝壳的小孩","海风从塔的方向吹过来时，能在这儿听见钟声。","left")


def shade(p,x,y,style):
    """A striped parasol and low, slatted lounger on a measured patch
    of upper sand. The shore side and both ends are clear for walking."""
    from .districts import support
    from .plan import cells
    pad=cells(x-1,y-1,x+1,y)
    if any(p.road[b,a] or not p.dry[b,a] for a,b in pad):
        raise ValueError((p.id,"beach",x,y))
    support(p,pad)
    p.cover.update(pad)
    def paint(pic):
        d=ImageDraw.Draw(pic)
        a=16*x+8;b=16*y+5
        dark,mid,light=style
        d.ellipse((a-22,b-6,a+22,b+9),fill="#b68b64")
        for i in (0,1):
            u=a-21+i*25
            d.polygon([(u,b+6),(u+5,b-8),(u+17,b-8),(u+14,b+7)],fill="#ffedbd",outline="#955449")
            for j in range(3):
                l=u+4-j
                d.line((l,b-5+4*j,l+11,b-5+4*j),fill="#dd9161",width=2)
            d.rectangle((u+4,b-9,u+16,b-4),fill=light,outline=dark)
            d.line((u+6,b-8,u+14,b-8),fill="#ffffe0")
        d.rectangle((a-1,b-18,a+1,b+4),fill="#eece86",outline="#885150")
        for i in range(6):
            u=a-21+i*7
            d.polygon([(a,b-20),(u,b-10),(u+1,b-7),(u+6,b-7),(u+7,b-10)],
                      fill=mid if i%2==0 else "#ffefa8",outline=dark)
            d.line((u+1,b-10,u+5,b-10),fill=light if i%2==0 else "#ffffff")
            d.line((a,b-19,u+2,b-12),fill=light if i%2==0 else "#fff7d3",width=2)
        d.line((a-2,b-20,a+2,b-20),fill=dark,width=2)
    p.feature(paint)


def shells(p,group):
    """Small broken valves among the wash. Never draw an item ball."""
    def pieces(pic):
        d=ImageDraw.Draw(pic)
        for x,y in group:
            if not p.dry[y,x] or p.road[y,x] or (x,y)in p.reserved|p.cover:continue
            n=speckle(x,y,p.salt)
            a=16*x+5+n%6;b=16*y+7+n%3
            d.ellipse((a-5,b,a+6,b+4),fill="#dba36d")
            d.pieslice((a-5,b-5,a+5,b+7),185,355,fill="#ed9865",outline="#b57460")
            for i in (-3,0,3):
                d.line((a,b,a+i,b-4+int(i!=0)),fill="#fff2bd")
            d.line((a+3,b+4,a+6,b+3),fill="#fffed6")
    p.feature(pieces)


def strand(p):
    from .lookouts import shore
    shore(p)
    shade(p,96,69,("#654a5b","#b35c51","#f18658"))
    shade(p,98,72,("#405175","#4580a0","#60c5bd"))
    resident(p,94,70,"sailor","巡滩人","浅色沙路通往北边的栈桥。沿着浪花走，也能在桥下找到钓鱼的好地方。","left")
    place(p,"rock",(91,85),(96,54))
    shells(p,[(90,53),(89,54),(93,84),(92,83),(96,75),(94,76),(89,67),(94,68)])


def tidepool(p):
    # The museum side of the shoreline has a small dig site.
    # Keep a clear opening to the tide pools.
    rail(p,"fence",(60,48,62,48),(65,48,65,49))
    from .districts import support
    support(p,{(60,49),(61,49)})
    def gear(pic):
        d=ImageDraw.Draw(pic)
        a,b=60*16,49*16
        d.rectangle((a,b+2,a+31,b+15),fill="#ae7450",outline="#654751")
        d.rectangle((a+2,b+3,a+29,b+10),fill="#d4b078",outline="#775443")
        for i in (11,19):
            d.line((a+i,b+3,a+i,b+10),fill="#755744")
        d.line((a+1,b+11,a+30,b+11),fill="#ffe699")
        for i in (4,14,23,25):
            d.ellipse((a+i,b+5,a+i+3,b+8),fill="#896146",outline="#644553")
            d.line((a+i,b+6,a+i+2,b+5),fill="#fff3c6")
    p.feature(gear)
    shells(p,[(61,51),(63,52),(65,52),(67,50)])
    resident(p,63,50,"scientist","海岸调查员","我在等潮水退下去。沙里的贝壳每天都换位置，嵌在岩石里的可不会。","down")


LANDINGS={"4":garden,"8":strand,"16":glade,"21":fork,"ambrette":tidepool,
          "cyllage":coast,"shalour":headland}


def fit(p):
    fn=LANDINGS.get(p.id[6:])
    if not fn:return
    old=p.support|p.guests
    fn(p)
    refuge(p,(p.support|p.guests)-old)
