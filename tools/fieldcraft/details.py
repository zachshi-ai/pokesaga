"""Small architectural details drawn on the walkable surface, at native resolution."""
from PIL import ImageDraw
from .plan import cells


def railtrack(p,x,y,end):
    def draw(im):
        q=ImageDraw.Draw(im)
        a,b=x*16,(end+1)*16-1
        top=y*16
        q.rectangle((a,top,b,top+15),fill="#8c7a6d")
        for u in range(a+2,b-1,8):
            q.rectangle((u,top+1,u+3,top+14),fill="#644840")
            q.line((u,top+1,u,top+13),fill="#b38663")
        for v in (top+3,top+11):
            q.rectangle((a,v,b,v+2),fill="#414157")
            q.line((a,v,b,v),fill="#cdd3db")
            for u in range(a+3,b,8):
                q.point((u,v+1),fill="#948980")
    p.feature(draw)


def court(p,l,t,r,b):
    p.box("court",(l,t,r,b))
    def draw(im):
        pen=ImageDraw.Draw(im)
        x,y=(l+r+1)*8,(t+b+1)*8
        color="#fff4d4"
        pen.rectangle((l*16+3,t*16+3,r*16+12,b*16+12),outline=color,width=2)
        pen.line((x,t*16+4,x,b*16+12),fill=color,width=2)
        pen.ellipse((x-11,y-11,x+11,y+11),outline=color,width=2)
        for a in (l*16+4,r*16+1):
            pen.rectangle((a,y-14,a+11,y+14),outline=color,width=1)
    p.feature(draw)


def stairs(p,l,t,r,b,*,across=False):
    p.flights.append((l,t,r,b,int(across)))
    p.landings.update(cells(l-1,t,r+1,b) if across else cells(l,t-1,r,b+1))
    p.square("pavers",(l,t,r,b))
    from .risers import flight
    p.feature(lambda im:flight(p,im,l,t,r,b,across))


def harbor(p,*points):
    p.prop("sail",*points)


def mosaic(p,x,y,color="#bd8d66",radius=19):
    # Inlaid compass rose for a junction or a court.
    def draw(im):
        px,py=x*16+8,y*16+8
        q=ImageDraw.Draw(im)
        for r,c in ((radius+3,"#fff0cb"),(radius,color),(radius-4,"#fff0cb")):
            q.ellipse((px-r,py-r,px+r,py+r),outline=c,width=2)
        for u,v in ((0,1),(0,-1),(1,0),(-1,0)):
            q.polygon([(px+u*(radius-1),py+v*(radius-1)),(px+v*5,py+u*5),(px-v*5,py-u*5)],fill=color)
        q.ellipse((px-4,py-4,px+4,py+4),fill="#fff0cb",outline=color)
    p.feature(draw)


def crossing(p,x,y,end,vertical=False,style="piling",surface=None):
    """Three usable files and two handrails; stop the rail before the landing."""
    mat=surface or ("plank" if vertical else "teak")
    p.spans.append((x,y,end,int(vertical),mat))
    if vertical:
        p.square(mat,(x-1,y,x+1,end))
        for u in [x-2,x+2]:
            p.box(mat,(u,y+1,u,end-1))
            p.rail(style,(u,y+1),(u,end-1))
    else:
        p.square(mat,(x,y-1,end,y+1))
        for v in [y-2,y+2]:
            p.box(mat,(x+1,v,end-1,v))
            p.rail(style,(x+1,v),(end-1,v))


def wetland(p,*points):
    for i,(x,y) in enumerate(points):
        if i%3==0:
            p.prop("lilies",(x,y),solid=False)
        else:
            p.prop("reed",(x,y),solid=False)


def reflection(p,x,y):
    def shade(im):
        q=ImageDraw.Draw(im,"RGBA")
        for i in range(24):
            u=x*16+8+(0,0,1,2,2,1,0,-1,-1,-2,-1)[i%11]
            ridge=i in (2,6,13,18,19,22)
            w=8 if ridge else 6
            if i not in (8,9,14,17,21):
                q.line((u-w,y*16+i,u+w,y*16+i),fill=(55,75,120,125-i*4))
            if ridge:
                q.line((u-1,y*16+i,u+6,y*16+i),fill=(192,218,255,130))
    p.feature(shade)


def inlay(p,x,y,kind):
    """Local stone/metal insets with an open centre for the player's silhouette."""
    import math
    def draw(im):
        a,b=x*16+8,y*16+8
        q=ImageDraw.Draw(im)
        def circle(u,v,r,**kw):
            q.ellipse((a+u-r,b+v-r,a+u+r,b+v+r),**kw)
        def line(coords,c,w=1):
            q.line([(a+u,b+v) for u,v in coords],fill=c,width=w)
        def poly(coords,c,edge=None):
            q.polygon([(a+u,b+v) for u,v in coords],fill=c,outline=edge)
        if kind=="forge":
            # The teeth alternate with the copper rivets on the lower plate.
            circle(0,1,28,fill="#736565",outline="#5c595c")
            circle(0,0,27,fill="#a16c54",outline="#ffd599",width=2)
            circle(0,0,22,fill="#71565b",outline="#624951")
            for i in range(12):
                theta=math.pi*i/6
                x1,y1=math.cos(theta),math.sin(theta)
                poly([(round(r*x1-d*y1),round(r*y1+d*x1)) for r,d in [(17,-3),(22,-3),(22,3),(17,3)]],"#e9a370")
                circle(round(25*x1),round(25*y1),1,fill="#ffdaad")
            circle(0,0,18,fill="#e9a370")
            circle(0,0,13,fill="#7d5d59",outline="#ffcf8e")
            circle(0,0,6,fill="#cb8c65",outline="#efb879")
        elif kind=="rampart":
            navy,gold,ivory="#606781","#c29563","#fff3ca"
            crest=[(-24,-22),(24,-22),(24,4),(18,14),(0,24),(-18,14),(-24,4)]
            poly(crest,navy,gold)
            line([(-21,-19),(21,-19),(21,3),(16,12),(0,20),(-16,12),(-21,3),(-21,-19)],ivory,2)
            for u in (-11,0,11):
                v=-14 if u==0 else -10
                poly([(u-4,7),(u-4,v),(u-2,v),(u-2,v+2),(u+2,v+2),(u+2,v),(u+4,v),(u+4,7)],gold)
                line([(u-3,v+3),(u-3,5)],ivory)
                line([(u,v+6),(u,v+8)],navy,2)
            line([(-15,7),(15,7)],ivory,2)
            poly([(-4,9),(4,9),(0,14)],gold)
        elif kind=="petal":
            for i in range(6):
                u,v=round(13*math.cos(i*math.pi/3)),round(13*math.sin(i*math.pi/3))
                circle(u,v,8,fill="#c487ac" if i%2 else "#a88fce",outline="#f3cede",width=2)
            circle(0,0,11,fill="#775c84",outline="#f7dca5",width=2)
            circle(0,0,5,fill="#f3ce7e")
        elif kind=="record":
            for r,c in [(22,"#9b685b"),(21,"#ffd394"),(20,"#523d59"),(16,"#705378"),(15,"#604761"),(12,"#786184"),(11,"#5d4b6f"),(8,"#f28685"),(6,"#d46a67"),(3,"#ffdca1")]:
                circle(0,0,r,fill=c)
            for s in (-1,1):
                poly([(s*u,s*v) for u,v in [(12,-15),(16,-11),(9,-6),(7,-9)]],"#c4a8b9")
        elif kind=="sound":
            for i,h in enumerate([4,8,5,13,7,9,15,4,10,4,7,12,9]):
                u=(i-6)*4
                line([(u,-h),(u,h)],"#895363",4)
                line([(u,-h+2),(u,h-2)],"#ffcea4",2)
            line([(-29,0),(28,0)],"#f6d59a")
        elif kind=="sun":
            for i in range(10):
                t=i*math.pi/5
                poly([(round(r*math.cos(t+v)),round(r*math.sin(t+v))) for r,v in [(14,-.17),(25,0),(14,.17)]],"#b57951","#986041")
            circle(0,0,13,fill="#cc8f5a",outline="#915539",width=2)
            line([(5,-6),(-5,-6),(-7,-2),(-7,5),(5,5),(5,0),(-2,0)],"#ffdf9e",2)
        else:raise ValueError(kind)
    p.feature(draw)


def flowerbox(p,x,y,width,petals="#ff8f90"):
    """A low, solid curb bed in a plaza. No grass square pasted over stone."""
    p.hard.update(cells(x,y,x+width-1,y))
    p.cover.update(cells(x,y,x+width-1,y))
    def draw(im):
        q=ImageDraw.Draw(im)
        a,b=x*16+1,y*16
        end=a+16*width-3
        for u,v,u1,v1,c in [(a,b+8,end,b+15,"#5d5664"),(a+1,b+8,end-1,b+13,"#bf8762"),
                            (a,b+6,end,b+9,"#7c6359"),(a+1,b+7,end-1,b+8,"#ffe4aa"),
                            (a+2,b+2,end-2,b+6,"#355448")]:
            q.rectangle((u,v,u1,v1),fill=c)
        for u in range(a+5,end-1,8):
            q.ellipse((u-4,b-3,u+3,b+5),fill="#428357",outline="#315951")
            q.line((u-3,b+1,u-1,b+2,u+2,b-1),fill="#96cd60",width=2)
            q.rectangle((u-1,b-3,u+1,b+1),fill=petals)
            q.rectangle((u-2,b-2,u+2,b),fill=petals)
            q.point((u,b-1),fill="#fff0a0")
    p.feature(draw)


def slip(p,dest,at,label,length=4,material=None):
    """Dry return landing, end board, paired buoys. Always leave the centre clear."""
    x,y=at
    dx=1 if x==0 else -1 if x==p.w-1 else 0
    dy=1 if y==0 else -1 if y==p.h-1 else 0
    k=material or ("plank" if dy else "teak")
    p.exit(dest,at,length=length,kind=k)
    def here(d,w=0):
        return (x+dx*d-dy*w,y+dy*d+dx*w)
    pts=[here(d,w) for d in (length-2,length-1) for w in (-2,2)]
    p.square(k,(min(u for u,v in pts),min(v for u,v in pts),max(u for u,v in pts),max(v for u,v in pts)))
    p.notice(*here(length-2,2),label)
    p.prop("buoy",here(length+1,-2),here(length+1,2),size=(1,1))


def farm_shed(p,x,y):
    """A roofed loading bay. The trough and bundled hay make it visibly closed."""
    box=cells(x-2,y-3,x+2,y)
    p.cover.update(box)
    p.hard.update(box)
    def draw(im):
        q=ImageDraw.Draw(im)
        u,v=x*16-32,y*16+16
        def rect(x1,y1,x2,y2,c):
            q.rectangle((u+x1,v+y1,u+x2,v+y2),fill=c)
        rect(4,-40,75,-1,"#493941")
        rect(7,-29,71,-5,"#644840")
        for post in (4,37,70):
            rect(post,-30,post+5,-1,"#4c3b3b")
            rect(post+1,-27,post+4,-3,"#c28552")
            rect(post+1,-26,post+2,-5,"#ffcb79")
        for i,j in [(46,-15),(53,-19),(61,-16),(16,-17),(24,-15)]:
            rect(i,j,i+7,-6,"#9e593d")
            rect(i,j+1,i+6,-8,"#efad41")
            rect(i,j+1,i+4,j+2,"#ffe894")
            rect(i+2,j+1,i+3,-8,"#c18835")
        for j in (-12,-6):
            rect(8,j,71,j+4,"#564140")
            rect(8,j+1,71,j+3,"#c18758")
            rect(9,j+1,70,j+1,"#f8cc80")
        rect(1,-33,78,-26,"#42373a")
        rect(1,-30,78,-29,"#ad6544")
        for j in range(30):
            dx=10-j//3
            rect(dx,-62+j,79-dx,-62+j,"#543541")
            shade=("#793d3d","#ae5041","#cd6248","#de7652","#cf5f42","#bc503d","#a8413a")[j%7]
            rect(dx+2,-62+j,77-dx,-62+j,shade)
        for i in range(4):
            rect(4+i*2,-35-i*7,75-i*2,-35-i*7,"#ffb277")
        rect(10,-63,69,-61,"#78413b")
        rect(11,-63,68,-63,"#f6ba7d")
    p.feature(draw)


def vegetable_rows(p,*rects):
    """Short ridged beds distinguish planted vegetables from encounter grass."""
    for rect in rects:
        locs=cells(*rect)
        p.hard.update(locs)
        p.cover.update(locs)
    def draw(im):
        q=ImageDraw.Draw(im)
        for a,b,r,d in rects:
            x0,y0,x1,y1=a*16,b*16,(r+1)*16-1,(d+1)*16-1
            q.rounded_rectangle((x0,y0,x1,y1),radius=5,fill="#965036",outline="#693b38")
            for y in range(y0+6,y1,16):
                q.line((x0+2,y+4,x1-2,y+4),fill="#c98752",width=4)
                for x in range(x0+7,x1-4,13):
                    q.ellipse((x-4,y,x+4,y+6),fill="#f2b66b",outline="#713c3d")
                    for u in (-4,3):
                        q.ellipse((x+u-3,y-4,x+u+3,y+1),fill="#5db34a",outline="#2b6537")
                        q.line((x+u-1,y-3,x+u+1,y-3),fill="#bbdc52")
                    q.rectangle((x-1,y-5,x+1,y),fill="#96d552")
    p.feature(draw)
