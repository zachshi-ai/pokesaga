"""Wayfinding on the two airfields, the raised walkway and the shore."""
from math import sin
from PIL import ImageDraw
from .streetside import fill,curb,inlay
from .station_approach import crossing
from .tiles import speckle,surface
from .groves import floret

VIEWS={
    "mistralton":(1.52,[[44,50,14,12,37,1.31],[32,47,13,9,12,1.19],
                   [28,41,14,9,58,1.24],[14,14,16,10,83,1.14],[54,52,9,8,41,1.32]]),
    "lentimas":(1.54,[[6,18,13,12,42,1.29],[18,17,10,11,39,1.26],
                     [26,18,12,10,49,1.23],[18,27,11,9,51,1.34]]),
    "icirrus":(1.54,[[24,37,14,10,43,1.25],[39,37,14,10,8,1.24],[37,55,16,12,6,1.22],
                     [50,58,13,10,37,1.27],[9,22,10,10,38,1.23],[25,22,10,10,40,1.23],
                     [13,9,12,10,43,1.26],[23,8,10,10,49,1.22],
                     [57,45,11,9,26,1.36],[28,61,10,9,25,1.33]]),
    "humilau":(1.53,[[8,50,17,11,38,1.23],[15,46,16,10,45,1.24],[23,51,13,8,41,1.25],
                     [26,36,15,14,15,1.2],[9,26,12,12,46,1.3],[27,28,11,9,41,1.22],
                     [11,12,12,12,46,1.29],[4,6,9,8,39,1.26],[29,6,9,8,39,1.32]]),
    "undella":(1.55,[[56,13,14,12,38,1.26],[48,9,12,10,41,1.21],
                     [32,12,15,12,45,1.22],[24,11,9,11,41,1.23],[41,11,9,12,42,1.29]])}


def prepare(p):
    key=p.id[3:]
    late=p.region=="b2"
    zoom,views=VIEWS[key]
    if key=="undella":
        if late:views=views+[[7,13,11,11,20,1.24]]
        else:views=views+[[12,13,16,10,57,1.15]]
    elif key=="icirrus":
        from .windworks import outer_mills
        outer_mills(p)
        from .airstrip import worn
        worn(p,[(24,37),(28,37)],[(38,37),(43,37),(46,37),(50,36)],
              [(17,44),(17,48),(11,48)])
    p.art["field_framing"]={"zoom":zoom,"views":views}
    brush={"mistralton":terminal,"lentimas":red_earth,"icirrus":foothills,
           "humilau":pontoon,"undella":resort}[key]
    p.depth.append(lambda pic:brush(p,pic,late))


def plane(d,x,y,direction="left"):
    # A tile inset, never another boarding point. The solid blue square
    # remains exclusive to the actual takeoff pad under each plane.
    u=x*16+8;v=y*16+8
    d.ellipse((u-11,v-11,u+11,v+11),fill="#b69767",outline="#8f7057")
    d.ellipse((u-9,v-9,u+9,v+9),fill="#709299",outline="#fff5cd")
    pts=[(-7,0),(-6,-1),(-1,-1),(2,-7),(4,-7),(2,-1),(5,-1),(6,-3),(7,-3),
         (7,3),(6,3),(5,1),(2,1),(4,7),(2,7),(-1,1),(-6,1)]
    path=[(u+dx,v+dy) if direction=="left" else (u+dy,v+dx) for dx,dy in pts]
    d.polygon(path,fill="#fff5cc")


def terminal(p,pic,late):
    d=ImageDraw.Draw(pic)
    plane(d,40,50,"up")
    plane(d,39,41)
    # Small stone waymarks running north and west. The airport staff
    # cross the central junction; projections stay under their feet.
    for x,y,dx,dy in [(39,47,0,-1),(39,44,0,-1),(36,41,-1,0),(33,41,-1,0),(26,41,-1,0)]:
        a=x*16+8;b=y*16+8
        for rr in (1,-5):
            u=a+rr*dx;v=b+rr*dy
            pts=[(u+dx*i+dy*j,v+dy*i-dx*j)for i,j in [(-3,-5),(1,0),(-3,5)]]
            d.line(pts,fill="#957747",width=3)
            d.line(pts,fill="#fff7cf",width=1)
    if late:
        crossing(d,31,42,True,3)
    for x,y in [(40,43),(41,43),(45,53),(46,53),(37,46),(47,38),(48,39),(50,40),(51,46),(46,40)]:
        if not p.dry[y,x] or (x,y) in p.reserved|p.guests|p.arrivals|p.cover or p.road[y,x]:continue
        pic.alpha_composite(floret(1 if x%2 else 2,y%4),(16*x,16*y-1))
    # Grove paired with the southern safety beacons. The plants are
    # outside the taxiway and the poles still occupy their original rows.
    for u in (423,495):
        for v in (773,785,797):
            d.rectangle((u-3,v-4,u+3,v+3),fill="#42756b",outline="#28645c")
            d.rectangle((u-2,v-3,u+2,v+1),fill="#f6c958")
            d.line((u-1,v-3,u+1,v-3),fill="#fff2ac")


def red_earth(p,pic,late):
    # A terracotta street in the shadow of the red hill. The limestone
    # shoulder crumbles into sand at the airfield and the eastern end.
    from .station_approach import ground
    from PIL import Image
    import numpy as np
    plane_colours=ground(p,pic)
    d=ImageDraw.Draw(pic)
    # Erase the baked dark cross before laying the new one. The cliff
    # and building edges share these colours but are outside the old bed.
    y,x=np.indices(plane_colours.shape)
    ink=np.isin(plane_colours,[0xb65f42,0xc5743c,0x946645,0xc26b4f,0xde9c62])
    old=((y>=299)&(y<341)&(x>=208)&(x<511))|((x>=344)&(x<395)&(y>=340)&(y<441))
    dry=p.dry.repeat(16,0).repeat(16,1)
    grain=Image.new("RGB",pic.size,"#d57362")
    brush=ImageDraw.Draw(grain)
    for u in range(200,512,3):
        for v in range(297,452,3):
            n=speckle(u,v,44)
            if n%5:continue
            brush.line((u,v,u+2,v-1),fill="#ed9572" if n%3 else "#c26b4f")
    pic.paste(grain,(0,0),Image.fromarray(ink&old&dry))
    for y in range(17,28):
        for x in range(13,31):
            if not p.dry[y,x]:continue
            if not (17<=y<=19 or x in (21,22,23)):continue
            if (x,y) in p.ports or y>=26 and x!=22:continue
            mat=surface("clay",speckle(x,y,616)%8)
            under=surface("sandstone",speckle(x,y,950)%8)
            for dy in range(16):
                for dx in range(16):
                    u=x*16+dx;v=y*16+dy
                    k=speckle(u//2,v//3,9)
                    a=abs(v-299+4*sin(u/18))
                    b=abs(u-359+3*sin(v/18))
                    dist=min(a,b if v>295 else 100)
                    if dist>17+k%6 or u>475+k%13 or v>432+k%6:continue
                    shade=mat.getpixel((dx,dy)) if dist<14+k%4 else under.getpixel((dx,dy))
                    d.point((u,v),fill=shade)
    plane(d,15,18)
    for x in (17,25,28):
        for v in (283,314):
            d.line((x*16,v,x*16+10,v),fill="#f3be87",width=2)
    inlay(d,358,363,7,"#ad5e47")


def foothills(p,pic,late):
    d=ImageDraw.Draw(pic)
    # Clear the half crowns pointing into the trail at the top of the
    # clinic hill. Keep the unpainted bank on the east side of the cliff.
    from .windbreaks import tree
    from .station_approach import ground,replace
    replace(p,pic,ground(p,pic),[(20,25,27,30)],
        "397e54 18a46a 313939 3a9744 69c56c 5dd02e 3e572e 413931","lawn")
    for x in range(21,28):
        for y in range(26,33):
            if p.dry[y,x] and y in (27,28):pic.paste(surface("lawn",speckle(x,y)%8),(x*16,y*16))
            if p.fixed[y,x]:pic.paste(surface("fern",speckle(x,y)%8),(x*16,y*16))
    fill(pic,"lawn",26,26,27,26)
    for x in (25,26):
        leaf=tree(p,x,28,False,height=32)
        pic.alpha_composite(leaf,(x*16,29*16-leaf.height))
    for x in (21,23,25,26):
        leaf=tree(p,x,31,False,height=39)
        pic.alpha_composite(leaf,(x*16,32*16-leaf.height))
    # Stone pads finish the step onto the seasonal bridge, never at
    # the edge of the cliff that opens only when the winter snow piles up.
    for i,j in ((21,37),(24,37),(26,37),(27,37),(42,37),(45,37),(47,37)):
        if p.dry[j,i]:
            for k in (-1,1):
                u=i*16+8+k*4;v=j*16+6+k*2
                d.ellipse((u-5,v-2,u+3,v+2),fill="#c9c0a1",outline="#89897e")
                d.line((u-2,v-2,u+1,v-2),fill="#fff3ce")
    # Short segments of winter-flowering shrubs, where the road is wide.
    for x,y in [(21,39),(22,39),(24,39),(26,39),(27,39),(19,25),(18,28),
                (16,28),(27,24),(21,25),(41,35),(43,35),(42,34)]:
        if (x,y) in p.reserved|p.guests|p.cover or not p.dry[y,x] or p.step[y,x] or p.road[y,x]:continue
        pic.alpha_composite(floret(1,x%5),(x*16,y*16))


def shell(d,u,v,c):
    for i in range(-2,3):
        d.line((u,v+4,u+3*i,v-5+abs(i)),fill="#987459",width=3)
        d.line((u,v+3,u+3*i,v-5+abs(i)),fill=c if i%2 else "#fff1bd")
    d.rectangle((u-2,v+3,u+2,v+4),fill="#df935c")


def pontoon(p,pic,late):
    # Copper shells lead from the clinic to the gym. The three turquoise
    # inlays point north, following the far lane up onto the boardwalk.
    d=ImageDraw.Draw(pic)
    for x,y in ((9,51),(12,51),(15,48),(18,46),(21,46),(24,46),(26,44)):
        u=x*16+8;v=y*16+8
        if not p.dry[y,x]:continue
        if x<17:
            d.ellipse((u-8,v-8,u+8,v+8),fill="#c7a174",outline="#917055")
            shell(d,u,v,"#f2b573")
        else:
            inlay(d,u,v,8,"#508d97")
    for y in (39,37,35):
        u=26*16+8
        v=y*16+8
        d.line((u-4,v+2,u,v-1,u+4,v+2),fill="#603b36",width=3)
        d.line((u-4,v+2,u,v-1,u+4,v+2),fill="#ffdf94",width=1)
    for x in (7,11,23,26):
        u=x*16+8
        for i in (-1,1):d.line((u+i*5,816,u+i*5,823),fill="#fff5bd",width=2)


def resort(p,pic,late):
    d=ImageDraw.Draw(pic)
    # The beach is reached through the breaks in the rail, not through
    # the hedge or by clipping behind the row of warehouse flower boxes.
    for x in ((18,30,48) if late else (31,48)):
        for i in (-1,0,1):
            u=x*16+8+i*11;v=223
            shell(d,u,v,"#ecb06b")
    for x in (46,50):
        u=x*16+8
        for v in (162,181,197):
            if (x,v//16) in p.guests:continue
            d.line((u-2,v-2,u-2,v+3),fill="#cc955b",width=2)
    for x in (52,55,58):inlay(d,x*16+8,216,5,"#498999")
    for x,y in ((29,20),(34,22),(37,20),(43,22),(50,19),(49,21),(46,20)):
        if p.dry[y,x] and (x,y) not in p.reserved|p.guests|p.cover:
            u=x*16+7;v=y*16+8
            for z in (-3,2,4):
                a=u+z*2;b=v+speckle(x+z,y,11)%11-3
                d.line((a-1,b,a+1,b),fill="#e5c88b")
                d.line((a,b-1,a+2,b-1),fill="#fffdf1")
