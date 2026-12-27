"""Track beds aligned to the three mine surveys, including the portage.
The lamp and the car show the line number at the same trigger on both ends.
Neither the timber nor a sleeper is a collision tile.
"""
import math
from PIL import ImageDraw
from .mine_trim import mining_light
from .relic import entry
from .tiles import speckle

PATHS={
    506:[
        [(16,59),(16,41),(26,41),(26,38),(27,38)],
        [(16,41),(16,34),(7,34),(7,13),(4,13)],
        [(16,28),(10,28),(10,22),(7,22)],
        [(16,7),(16,11),(17,11),(17,23)],
        [(17,13),(19,13)],
        [(24,16),(24,14)],
    ],
    507:[
        [(5,14),(5,13),(16,13),(16,21),(8,21),(8,44),(22,44),(22,45),(23,45)],
        [(15,12),(15,13)],
        [(16,21),(19,21)],
        [(22,44),(22,36),(24,36),(24,27),(25,27),(25,21),(27,21),(27,14)],
        [(8,44),(8,49),(7,49),(7,50)],
    ],
    508:[
        [(15,92),(15,79),(12,79),(12,71),(7,71),(7,35),(9,35),(9,23),(10,23),(10,17),(9,17)],
        [(9,35),(12,35),(12,36),(19,36),(19,35)],
        [(7,48),(14,48)],
        [(20,48),(26,48)],
        [(23,48),(23,43),(24,43),(24,42),(25,42),(25,41),(27,41),(27,40)],
        [(24,56),(27,56)],
        [(23,69),(23,73),(26,73)],
        [(56,84),(56,90),(58,90)],
        [(37,88),(39,88)],
        [(44,89),(47,89),(47,88)],
    ],
}
MOUTHS={
    506:[(16,60,"down"),(3,13,"left")],
    507:[(24,45,"right"),(15,11,"up"),(4,14,"left")],
    508:[(15,93,"down"),(28,56,"right"),(36,88,"left"),(28,40,"right"),(9,16,"up")],
}
INK="#352636"
IRON="#595261"
TRIM="#d1abb0"
OAK="#90543c"
WOOD="#c78756"
LIGHT="#fff3b8"


def links(p):
    # Test the centre of every sleeper, not just the bends.
    blocked={tuple(q) for group in p.data["physics"]["strength_pits"] for q in group}
    blocked.update(tuple(r["at"]) for r in p.objects if r.get("kind")=="boulder")
    paths=PATHS[p.data["unova_zone_id"]]
    for row in paths:
        for (x,y),(i,j) in zip(row,row[1:]):
            assert (i==x)!=(j==y)
            for b in range(min(y,j),max(y,j)+1):
                for a in range(min(x,i),max(x,i)+1):
                    if not p.dry[b,a] or (a,b) in blocked:
                        raise ValueError((p.id,"rails leave clearing",a,b))
    return paths


def curve(path):
    # Round the centre line, then measure sleepers along the arc.
    points=[(a*16+8,b*16+8) for a,b in path]
    source=[points[0]]
    for before,(x,y),after in zip(points,points[1:],points[2:]):
        def toward(pt):
            dx=pt[0]-x;dy=pt[1]-y
            r=7.5/math.hypot(dx,dy)
            return (dx*r,dy*r)
        (a,b),(c,d)=toward(before),toward(after)
        for i in range(11):
            left=(1.-i*.1)**2;right=(i*.1)**2
            source.append((x+a*left+c*right,y+b*left+d*right))
    source.append(points[-1])
    result=[]
    for (x,y),(i,j) in zip(source,source[1:]):
        steps=max(1,round(math.hypot(i-x,j-y)))
        result.extend((x+(i-x)*k/steps,y+(j-y)*k/steps) for k in range(steps))
    result.append(points[-1])
    for i,(x,y) in enumerate(result):
        l,t=result[max(0,i-2)];r,b=result[min(len(result)-1,i+2)]
        m=math.hypot(r-l,b-t)
        yield x,y,(t-b)/m,(r-l)/m


def tracks(d,paths):
    rails=[]
    for path in paths:
        row=list(curve(path))
        for dx in (-4,4):
            rails.append([(round(x+nx*dx),round(y+ny*dx)) for x,y,nx,ny in row])
        d.line([(round(x),round(y)) for x,y,*_ in row],fill="#885e4e",width=11,joint="curve")
        for i,(x,y,a,b) in enumerate(row[::8]):
            def pt(u,v=0):return round(x+a*u-b*v),round(y+b*u+a*v)
            d.line((pt(-6),pt(6)),fill=INK,width=5)
            d.line((pt(-6),pt(6)),fill=OAK if i%3 else "#805040",width=3)
            d.line((pt(-6,1),pt(6,1)),fill=WOOD)
            if i%2==0:d.line((pt(-2),pt(1)),fill="#a4694e")
    for line in rails:
        d.line(line,fill=INK,width=3,joint="curve")
        d.line(line,fill=TRIM,joint="curve")
        for u,v in line[::16]:d.point((u,v),fill=LIGHT)


def passage(p,pic):
    d=ImageDraw.Draw(pic)
    k=p.data["unova_zone_id"]
    paths=links(p)
    tracks(d,paths)
    # Paint the route colour on the last sleepers and a buffer on each
    # dead end, so the cut in front of a movable rock reads as deliberate.
    from .galleries import LINES
    for row in LINES:
        for z,x,y,i,j,_ in row[2:]:
            if z!=k:continue
            dx=i-x;dy=j-y
            for n in (10,15,20,25):
                a=x*16+8+n*dx;b=y*16+8+n*dy
                d.line((a-5*dy,b-5*dx,a+5*dy,b+5*dx),fill=INK,width=3)
                d.line((a-4*dy,b-4*dx,a+4*dy,b+4*dx),fill=row[0],width=2)
    for x,y in {506:[(17,23),(19,13),(16,28)],507:[(19,21),(7,50)],508:[(14,48),(20,48),(39,88),(44,89)]}[k]:
        u=x*16+8;v=y*16+8
        horizontal=(x,y) not in [(17,23),(7,50)]
        dx,dy=(0,1) if horizontal else (1,0)
        d.line((u-dx*6,v-dy*6,u+dx*6,v+dy*6),fill=INK,width=5)
        d.line((u-dx*6,v-dy*6,u+dx*6,v+dy*6),fill=WOOD,width=3)
        for i in (-4,0,4):d.point((u+dx*i,v+dy*i),fill=LIGHT)
    for x,y,face in MOUTHS[k]:
        if (x,y) not in p.ports:raise ValueError((p.id,"missing portal",x,y))
        entry(d,x,y,face,WOOD,LIGHT)
    # Hand-hewn pit props stay on the rock face, not across the travel lane.
    walls=[]
    for j in range(1,p.h-1):
        for i in range(1,p.w-1):
            if p.fixed[j,i] and p.dry[j+1,i] and p.fixed[j,i-1] and p.fixed[j,i+1]:
                walls.append((i,j))
    lit=[]
    for x,y in sorted(walls,key=lambda q:speckle(*q,k)):
        if any(abs(x-a)+abs(y-b)<8 for a,b in lit):continue
        if any(abs(x-a)+abs(y-b)<3 for a,b in p.ports):continue
        lit.append((x,y))
        u=x*16;v=y*16
        for a in (u-5,u+15):
            d.rectangle((a,v-8,a+5,v+15),fill=OAK,outline=INK)
            d.line((a+1,v-6,a+1,v+12),fill=WOOD)
            d.rectangle((a,v+11,a+5,v+15),fill=IRON,outline=INK)
        d.rectangle((u-8,v-9,u+23,v-4),fill=OAK,outline=INK)
        d.line((u-7,v-8,u+22,v-8),fill=WOOD)
        mining_light(d,u+8,v+4,INK,"#ffcd6c",False,0)


def station(d,x,y,color):
    # Wheels and lip sit within the numbered boarding cell.
    u=x*16+8;v=y*16+6
    for a in (u-5,u+5):
        d.ellipse((a-3,v+4,a+3,v+10),fill=IRON,outline=INK)
        d.point((a,v+7),fill=LIGHT)
    d.polygon([(u-11,v-9),(u+10,v-9),(u+7,v+5),(u-8,v+5)],fill=IRON,outline=INK)
    d.rectangle((u-11,v-9,u+10,v-6),fill=color,outline=INK)
    d.line((u-9,v-8,u+8,v-8),fill=LIGHT)
    d.line((u-7,v+3,u+6,v+3),fill=color,width=2)
