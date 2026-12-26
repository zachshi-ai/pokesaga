"""A load-bearing plan for the two ends of the same flight.

Every aircraft is drawn along its parked axis. At the terminal both
passenger lanes and the gate crew are north of the wing. In Lentimas
the short taxiway ends one tile south of the cockpit.
"""
from PIL import Image,ImageDraw
from .tiles import surface,sprite,speckle,rail
from .plan import cells
from .bungalows import FOLDER,uri

INK="#34394d"
GOLD="#ffc763"
MILK="#fcf9de"


def craft(w,h,tail=False):
    """Parked cargo plane. Leading edge lights, paired engines and skid marks."""
    im=Image.new("RGBA",(w,h))
    pen=ImageDraw.Draw(im)
    c=w//2
    wide=h==144
    dark,blue,paint=("#763e44","#bc6a31","#f3a636") if tail else ("#27426b","#3b6fa2","#5da0c7")
    lower,silver="#929ba5","#d4dee0"
    def part(x,y,a,b,col,out=INK,r=2):
        pen.rounded_rectangle((c+x,y,c+a,b),radius=r,fill=col,outline=out)
    def line(x,y,a,b,col,k=1):
        pen.line((c+x,y,c+a,b),fill=col,width=k)
    def poly(seq,col,out=None):
        pen.polygon([(c+x,y)for x,y in seq],fill=col,outline=out)
    start,stop=(64,90) if wide else (h-64,h-36)
    for side in (-1,1):
        def fin(points,col,outline=None):
            poly([(side*(x+1)-(1 if side>0 else 0),y) for x,y in points],col,outline)
        tip=c-3
        shoulder=stop-8
        fin([(0,start),(tip,start+5),(tip,stop),(1,stop)],(26,37,54,102))
        fin([(0,start-3),(tip-3,start),(tip,start+4),(tip,stop-6),(9,stop-3),(0,stop-5)],lower,INK)
        fin([(0,start-2),(tip-3,start+1),(tip-2,stop-11),(0,stop-10)],silver)
        fin([(9,stop-8),(tip-2,stop-11),(tip-2,stop-8),(7,stop-5)],"#faf8e7")
        fin([(tip-10,start+1),(tip-1,start+2),(tip-1,stop-6),(tip-10,stop-7)],blue,dark)
        fin([(tip-9,start+2),(tip-2,start+3),(tip-2,start+7),(tip-9,start+6)],paint)
        line(side*(tip-1),stop-8,side*(tip-4),stop-8,"#ee593e" if side<0 else "#6cd990",2)
        if not wide:
            for i in range(2):
                x=side*(tip-14-i*4)
                line(x,start+3,x,stop-10,"#93b2b9")
        # Horizontal stabiliser fits in the tail gate. The rear cone
        # does not extend onto the adjacent service strip.
        span=21 if wide else 16
        fin([(3,7),(span-2,10),(span,16),(5,18)],blue,dark)
        fin([(4,8),(span-3,11),(span-2,13),(6,14)],paint)
        line(side*(span-2),13,side*(span-5),13,GOLD)
        engine=side*(19 if wide else 25)
        part(engine-6,start+3,engine+5,stop-2,lower,r=5)
        part(engine-5,start+5,engine+4,stop-4,blue,dark,4)
        line(engine-3,start+6,engine-3,stop-8,paint,2)
        part(engine-6,stop-8,engine+5,stop-2,MILK,dark,3)
        part(engine-4,stop-6,engine+3,stop-3,"#474359",None)
    radius=17 if wide else 12
    # Shadow, segmented aluminium shell and a blue stripe to the tail.
    part(-radius+1,start-8,radius+1,h-1,(37,42,51,102),None,radius)
    poly([(-4,6),(4,6),(radius,start+2),(-radius,start+2)],lower,INK)
    poly([(-3,8),(2,8),(radius-4,start+2),(-radius+1,start+2)],silver)
    part(-radius,start-6,radius-1,h-4,lower,INK,radius-1)
    part(-radius+1,start-7,radius-3,h-8,silver,None,radius-2)
    part(-radius+3,start-5,1,h-10,"#fcfae8",None,6)
    for i in (start+4,h-30):line(-radius+2,i,radius-3,i,"#b2bbbf")
    for i in (-1,1):
        x=i*(radius-2)
        line(i*4,11,x,start+5,blue,2)
        line(x,start+4,x,h-24,blue,2)
        line(x-i,start+6,x-i,h-24,paint)
        for j in range(start+6,h-29,7):
            part(i*(radius-5)-1,j,i*(radius-5)+1,j+3,"#436482",dark,1)
    # Split, glazed cockpit, with a bright nose and two amber lamps.
    v=h-20
    for i in (-1,1):
        fin_pts=[(i*x,y)for x,y in ((1,v-2),(radius-5,v-4),(radius-4,v+2),(6,v+5),(1,v+5))]
        poly(fin_pts,"#2e5a74",INK)
        line(i*2,v,i*(radius-6),v-2,"#79bfd0",2)
        line(i*2,v+1,i*4,v,"#c7f5ef")
        part(i*(radius-4)-2,h-12,i*(radius-4)+1,h-10,GOLD,dark,1)
    line(-4,h-8,4,h-8,MILK)
    part(-4,2,3,start-9,blue,dark,3)
    line(-2,5,-2,start-12,paint,2)
    part(-4,16,3,21,GOLD,dark,1)
    line(-2,4,1,4,"#fff099",2)
    return im


def sock(t):
    im=Image.new("RGBA",(48,48))
    d=ImageDraw.Draw(im)
    d.ellipse((5,41,27,47),fill=(55,38,54,109))
    d.rectangle((1,38,14,46),fill="#b48057",outline=INK)
    d.rectangle((2,37,13,42),fill="#e0b881",outline=INK)
    d.rectangle((6,6,9,41),fill="#e4e4cf",outline=INK)
    d.line((7,9,7,39),fill="#d0ede9")
    d.ellipse((4,2,11,9),fill="#f2b643",outline=INK)
    d.line((8,9,15,3),fill=INK)
    d.line((8,9,15,18),fill=INK)
    bend=(0,1,3,5,5,4,2,0)
    def tip(k):
        return 14+k*5,9+(1+k)*bend[(t-k)%8]//6
    for k in range(6):
        x,y=tip(k);a,b=tip(k+1)
        d.polygon(((x,y-7+k),(a,b-6+k),(a,b+6-k),(x,y+7-k)),fill="#ed603c" if k%2==0 else "#f8efd7",outline="#7e503c")
        d.line((x+1,y-5+k,a-1,b-4+k),fill="#ffb788"if k%2==0 else "#fffde4")
    d.ellipse((12,2,17,17),fill="#914335",outline=INK)
    d.arc((12,3,17,16),90,232,fill=GOLD,width=2)
    return im


def create():
    for phase in range(8):sock(phase).save(FOLDER/f"windsock_{phase}.png",optimize=True)


def beam(d,x,y,bright):
    d.rounded_rectangle((x-3,y-3,x+4,y+4),radius=2,fill="#636174",outline="#3e4254")
    d.rectangle((x-1,y-1,x+2,y+2),fill="#fbd259" if bright else "#ef8960")
    d.line((x-1,y-1,x+2,y-1),fill=MILK)


def yard(pic,p,x,y,plane):
    d=ImageDraw.Draw(pic)
    # Recessed tarmac under the narrow rear cone, with anchor points
    # visible on both sides of the tail. Never mask a boarding square.
    if (x,y)==(25,47):
        for i in range(25,34):
            for j in (49,51):
                a,b=i*16,j*16
                if not p.fixed[j,i]:continue
                d.rectangle((a,b,a+15,b+15),fill="#9bb698")
                edge=b+(0 if j==49 else 14)
                if i in (29,30):continue
                d.line((a,edge,a+15,edge),fill="#ebd786",width=2)
                if i in (26,28,31,33):
                    h=b+(3 if j==49 else 9)
                    d.rectangle((a+2,h,a+12,h+4),fill="#cf883b",outline="#604548")
                    d.line((a+4,h+1,a+9,h+1),fill="#ffe29e")
    # Braces only on the stationary ground that holds the aircraft.
    for j in range(plane.height//16):
        for i in range(plane.width//16):
            rect=(16*i,16*j,16*i+16,16*j+16)
            u,v=(x+i)*16,(y+j)*16
            if p.fixed[y+j,x+i]:
                if not plane.crop(rect).getchannel("A").point(lambda a:255 if a>128 else 0).getbbox():
                    d.rectangle((u+1,v+5,u+14,v+13),fill="#566374",outline=INK)
                    for a in (2,9):
                        d.line((u+a,v+11,u+a+3,v+6),fill=GOLD,width=2)
    pic.alpha_composite(plane,(16*x,16*y))


def seaside_airport(p):
    """Green apron below the passenger terminal and the small training plane."""
    from .districts import support
    support(p,cells(29,47,30,48)|cells(29,52,30,53))
    p.data["street_refuges"]=([ [51,49,50,49] ] if p.region=="b2" else [])+[
        [29,47,28,47],[30,47,31,47],[30,52,30,54],[29,53,28,53],[30,53,30,54]]
    p.square("trail",(23,45,32,46),(31,47,32,47),(31,52,32,54))
    p.linking([(24,46),(26,45),(31,45),(32,47)])
    def patch(pic):
        source,a,b=p.art["scene"]
        # Only replace the two old silhouettes. Sample the actual apron
        # on this map; no paint on the boarding symbol or the taxiway.
        def grass(i,j):
            u,v=16*i-a,16*j-b
            return sprite(source).crop((u,v,u+16,v+16))
        tile=grass(26,46)
        for y in range(44,56):
            for x in range(25,34):
                if p.region=='b2' and (x in (31,32) and y<49):continue
                pic.paste(tile,(x*16,y*16))
        # High wing aircraft are parked in opposite orientations in
        # the two airports. Leave the paths around both tips unobstructed.
        d=ImageDraw.Draw(pic)
        for i in (24,34):
            for j in (48,52):beam(d,i*16+8,j*16+7,True)
        plane=craft(112,144).transpose(Image.Transpose.ROTATE_90)
        yard(pic,p,25,47,plane)
        if p.region!="b2":return
        for y in range(31,40):
            for x in range(10,19):
                pic.paste(tile,(x*16,y*16))
        d.line((232,16*31,232,16*40-2),fill="#e5f3ca",width=4)
        for i in (-1,1):
            for y in (34,37):
                beam(d,232+i*64,y*16+5,False)
        yard(pic,p,11,32,craft(112,128,True))
    p.depth.append(patch)


def mesa(p):
    from .verandas import pockets,clear
    from .districts import fixture
    from .habitation import exhibit
    series=[uri(f"windsock_{i}")for i in range(8)]
    p.art.setdefault("prop_cycles",{})[series[0]]=series
    fixture(p,series[0],13,10,anchor=[8,48],width=1)
    exhibit(p,13,10,"红白相间的风向袋一直往东飘。驾驶员一抬头，就能看出西边来风了。")
    clear(p,(2,2,2,2),(1,18,1,19),(1,23,1,23),(8,2,9,3),(13,21,13,26),(14,22,14,25),
          (15,16,16,16),(20,16,20,16),(29,16,29,16),
          (15,21,20,21),(15,22,15,22),(15,13,15,13),(13,8,15,9),
          (16,26,17,26),(19,26,20,26),(18,29,18,29))
    # Bring back the west taxiway, serving the boarding ramp rather
    # than letting cargo trucks enter across the touchdown line.
    p.square("trail",(11,17,14,19),(6,18,12,19),(10,10,12,18),(11,20,14,25))
    p.linking([(6,18),(12,18),(12,23),(13,23),(14,23),(14,20),(18,18),(31,18)])
    def paint(pic):
        d=ImageDraw.Draw(pic)
        source,a,b=p.art["scene"]
        def chip(i,j):
            u,v=i*16-a,j*16-b
            return sprite(source).crop((u,v,u+16,v+16))
        # The plane is a real obstacle. The crew may stand at the
        # wingtip. The lit blue boarding mark is still on (6,17).
        for y in range(1,31):
            for x in range(1,13):
                if x>10 and (y<=2 or y>20):continue
                if y==17 and x==6 or x==12 and y==20:continue
                if y==1 and x<=2:continue
                if x>=10 and y in (19,20):continue
                pic.paste(chip(5+(x+2*y)%4,21+(x+y)%6),(x*16,y*16))
        # Move loose rocks out of the take-off strip and mark the
        # northern boundary on solid ground with a full-width fence.
        for x in range(1,11):
            pic.alpha_composite(rail("fence",10,x%7),(x*16,0))
        if p.fixed[4,12]:pic.alpha_composite(rail("fence",3,1),(12*16,64))
        x0=16;x1=13*16-1
        # A clean step under the north fence, clear runway to the east.
        for i in (1,2):pic.alpha_composite(rail("fence",10,0),(i*16,16))
        for x in (11,12):
            if p.fixed[2,x]:pic.alpha_composite(rail("fence",10,0),(16*x,32))
        for x in (x0+20,x1-20):
            for y in range(40,489,8):
                if x==x1-20 and (248<y<339 or y<85):continue
                d.line((x,y,x,y+6),fill="#d6b773",width=2)
            for i,y in enumerate(range(62,487,52)):
                if x==x1-20 and (247<y<351 or y<85):continue
                beam(d,x,y,i%2==0)
        for j in (54,82,110,138,346,374,402,430,458):
            d.rectangle((110,j,113,j+14),fill="#e2ceb0")
        for x in range(55,180,13):
            d.rectangle((x,465,x+5,484),fill="#e4d4b3")
        for x in (44,66,143,165):
            d.rectangle((x,292,x+12,301),fill="#655d4d",outline="#bea46c")
            d.rectangle((x+1,293,x+11,300),fill="#f1d895")
        # Side entrance from town with a full level opening.
        for y in (273,316):d.line((143,y,226,y),fill="#ffcf83",width=2)
        for x in range(187,223,7):
            d.rectangle((x,279,x+2,310),fill="#edd7ac")
        for y in (17,18,19):
            for i in range(0,9):
                d.point((218+speckle(i,y,3)%14,16*y+i),fill="#ffd39b")
        yard(pic,p,4,10,craft(96,112))
        for y in (17,20):
            beam(d,211,16*y+3,True)
    # Runway paint is below the boarding sign drawn by airstrip.board.
    p.depth.insert(0,paint)
    pockets(p,"fence",(13,11,13,15),(13,27,13,29),(14,28,14,28))
    pockets(p,"crate",(15,14,15,15),(14,15,14,15),(15,23,15,24))
    pockets(p,"iron",(25,21,29,21))
    pockets(p,"pot",(21,25,21,25),(23,16,24,16),(29,16,29,16))
    cliff_yards(p)


def basalt(d,x,y,a,b):
    u=x*16+8;v=y*16+15
    outline=[(u-a,v-2),(u-a+1,v-b//2),(u-3,v-b),(u+2,v-b+1),
             (u+a-2,v-b//2),(u+a,v-3),(u+4,v),(u-4,v)]
    d.polygon(outline,fill="#9b5342",outline="#5c3940")
    d.polygon([(u-a+2,v-3),(u-3,v-b+1),(u+1,v-b+2),(u-1,v-5)],fill="#cf8152")
    d.line([(u-4,v-b+5),(u-2,v-b+2),(u+1,v-b+3)],fill="#eabc77")
    d.line((u,v-4,u+3,v-b//2),fill="#7f4540")
    d.point((u+4,v-4),fill="#e49c55")


def agave(d,x,y,tone):
    u=x*16+7;v=y*16+11
    d.ellipse((u-6,v-1,u+7,v+3),fill="#945443")
    for side in (-1,1):
        for a,b in ((2,12),(7,8),(8,3)):
            d.polygon([(u,v),(u+side*(a-3),v-b//2),(u+side*a,v-b),(u+side*(a-1),v-3)],fill="#597640",outline="#4a4936")
            d.line((u+side,v-1,u+side*(a-1),v-b+3),fill="#a4be62")
    d.line((u,v,u,v-10),fill="#d7d56d")
    if tone:
        d.rounded_rectangle((u-2,v-13,u+2,v-9),radius=2,fill="#ec6334",outline="#924430")
        d.rectangle((u-1,v-13,u+1,v-12),fill=GOLD)


def cliff_yards(p):
    # A low kiln-brick parapet on the southern drop and xeric plantings.
    def foliage(pic):
        from .hilltown import mason
        d=ImageDraw.Draw(pic)
        for x,y in sorted(cells(24,27,30,28)|cells(13,27,15,29)|cells(13,10,15,14)|
                          cells(20,29,23,29)|cells(13,30,28,30)):
            if (x,y)in p.support or not p.fixed[y,x] or (x,y)in p.reserved:continue
            if y in (27,29) and x>=19 or y==30 and x<20:
                mason(d,x*16,y*16+5,16,11)
                if (x+y)%4==2:agave(d,x,y,True)
            elif y==28 and x in (24,26,28) or x==14 and y in (12,14):
                agave(d,x,y,False)
            elif y<30 and (x,y)!=(15,11):basalt(d,x,y,7,8+(x+y)%6)
        for x,y in ((20,28),(19,28),(14,21),(18,20),(16,20)):
            if p.dry[y,x] and (x,y)not in p.guests:
                u,v=x*16,y*16
                for a,b in ((1,8),(6,7),(9,11)):
                    d.line((u+a,v+b,u+a+2,v+b),fill="#c26b4f")
                    d.line((u+a,v+b-1,u+a+1,v+b-1),fill="#f3b37d")
    p.depth.append(foliage)
