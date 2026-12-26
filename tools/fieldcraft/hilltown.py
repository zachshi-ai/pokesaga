"""Walkable flights and retaining walls around the musicians' court."""
from PIL import ImageDraw
from .tiles import speckle, surface, rail
from .districts import reopen


def mason(d,u,v,w,h,posts=False):
    """A short cap, two courses of stone, and shadow under the cap."""
    d.rectangle((u,v,u+w-1,v+h-1),fill="#716465")
    for j in range(v+h-8,v,-8):
        for i in range(u-8 if (v+h-j)%16==0 else u,u+w,16):
            l=max(i,u);r=min(i+14,u+w-2)
            d.rectangle((l,j,r,j+6),fill=("#b9a189","#c3ab90","#b69b82")[speckle(i,j,317)%3])
            d.line((l,j,r,j),fill="#d7bd9f")
    d.rectangle((u,v,u+w-1,v+4),fill="#efd4a4",outline="#786164")
    d.line((u+1,v+1,u+w-2,v+1),fill="#ffefc6")
    d.line((u+1,v+5,u+w-2,v+5),fill="#84665b",width=2)
    if posts:
        for x in range(u+5,u+w,16):
            d.rectangle((x-2,v+1,x+2,v+h-2),fill="#c8905e",outline="#704e50")
            d.line((x-1,v+2,x-1,v+h-3),fill="#f8cc94")
        for y in (-6,-1):
            d.rectangle((u,v+y,u+w-1,v+y+2),fill="#ffdfb0",outline="#68494c")
        for x in (u+4,u+w-5):
            d.rectangle((x-3,v-9,x+3,v+2),fill="#d09c6d",outline="#70514b")
            d.rectangle((x-2,v-8,x+2,v-5),fill="#ffdf94")


def recitals(pic):
    d=ImageDraw.Draw(pic)
    u,v=16*15+8,16*15
    for r,c in ((29,"#8c837b"),(28,"#ffebbe"),(27,"#92816c"),(26,"#d3bd99"),
                (22,"#867259"),(21,"#f2d9a2"),(20,"#4f787f"),(19,"#729797")):
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    # Two tonic notes share a beam like the two players by the square.
    for dy,c in ((2,"#464858"),(0,"#fff0b7")):
        y=v+dy
        d.polygon([(u-6,y-8),(u+9,y-12),(u+9,y-8),(u-6,y-4)],fill=c)
        for a,b in [(-6,8),(8,5)]:
            d.line((u+a,y+b-16,u+a,y+b-1),fill=c,width=2)
            d.ellipse((u+a-6,y+b-2,u+a+1,y+b+3),fill=c)
    for x,y in [(-24,0),(24,0),(0,24),(0,-24)]:
        d.rectangle((u+x-1,v+y-1,u+x+1,v+y+1),fill="#617c80")


def lift(p):
    # Upper east terrace. Its two-tile flight is the route up to the
    # hearth. The side of the neighbouring house used to look walkable.
    from .verandas import pockets
    p.paving((21,0,31,4),(19,22,19,29))
    pockets(p,"bush",(21,0,31,1))
    pockets(p,"hedge",(31,2,31,10))
    pockets(p,"iron",(19,26,19,28))
    p.keep[2:12,22:32]=False
    p.paving((22,2,31,11),(7,10,20,26))
    p.box("pavers",(25,8,31,11))
    p.square("promenade",(25,8,28,9),(22,3,23,9))
    p.verge("lawn",(25,10,28,10))
    p.bed("mix",(25,10,28,10))
    p.keep[13:24,8:18]=False
    p.keep[23:29,14:20]=False
    # The original platform supports the musical duo. No furniture
    # over any position reserved for the different rally scenes.
    reopen(p,(10,14,10,15),(10,18,10,19))
    p.box("lawn",(8,11,19,21))
    p.plaza("pavers",(11,12,19,20))
    p.square("promenade",(13,12,17,18),(14,16,23,18),(3,24,22,25))
    p.bed("iris",(9,13,9,15),(9,18,9,20),(18,11,19,11))
    p.bed("mix",(11,20,13,20),(17,20,18,20))
    p.bed("rose",(18,12,19,12),(9,12,10,12))
    p.linking([(13,9),(14,14),(17,16),(18,18),(22,18),(23,24),(18,24),(13,25),(7,25)])

    def stone(pic):
        d=ImageDraw.Draw(pic)
        recitals(pic)
        for x in (8,9):
            for y in (16,17):
                if p.fixed[y,x]:pic.alpha_composite(rail("hedge",15,speckle(x,y,0)%7),(x*16,y*16))
        # The west flank runs along the boundary of the lower town.
        for y in range(18,24):
            if p.fixed[y,8]:mason(d,8*16,y*16,16,16)
        for x in range(8,20):
            if p.fixed[23,x]:mason(d,x*16,23*16,16,16)
        mason(d,8*16,22*16+6,11*16,20,True)
        mason(d,14*16,26*16+4,5*16,12,True)
        for x in (22,23):
            for y in range(4,9):
                assert p.dry[y,x]
        # North flight, aligned with the plaza below.
        for j in range(12):
            y=4*16+j*6
            for i,c in enumerate(("#ffedc6","#e4cab0","#e5c6a3","#bd9980","#a78671","#866c65")):
                d.line((22*16,y+i,24*16-1,y+i),fill=c)
        for x in (22*16,24*16-3):
            d.rectangle((x,4*16,x+2,4*16+71),fill="#e4c390",outline="#916e58")
        for y in range(4,11):
            if not p.fixed[y,24]:continue
            pic.paste(surface("lawn",y%7),(384,y*16))
            pic.alpha_composite(rail("hedge",5,y%6),(384,y*16))
        mason(d,24*16,11*16,8*16,16)
        # Cross flight runs east. Both lanes are open along its length.
        for i in range(12):
            x=14*16+i*7
            for j,c in enumerate(("#86695b","#b8926e","#fce2b5","#ecd4ae","#ecd4ae","#e6c298","#d5b48e")):
                d.line((x+j,24*16,x+j,26*16-1),fill=c)
        for y in (24*16,26*16-2):
            d.line((14*16,y,19*16+3,y),fill="#896651",width=2)
        for y in (24,25):
            for x in range(14,19):assert p.dry[y,x]
    p.depth.append(stone)
