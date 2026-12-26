"""White Forest and Black City. The same challenge, two different hosts."""
from .habitation import (INK,PALE,GOLD,PALETTES,init,exhibit,carpet,doormat,
    trim_room,footprints,furnish,clock)
from .plan import cells
from .tiles import speckle
from .skyhall import jewel


def interior(p,box,space,items):
    floor=cells(*space)|p.ports
    fixed=footprints(items)
    assert fixed<=floor and not fixed&p.ports
    init(p,p.spawn,box,floor,wall=fixed)
    assert not fixed&p.guests
    p.art["field_framing"]={"zoom":1.9}


def cabin(p):
    theme=PALETTES[1]
    late=p.region=="b2"
    # The ranger retains a clear sight line to both guest chairs. The
    # other period has a field microscope where the tea set used to be.
    items=[("leaf",1,3,2),("books",6,3,2),("stove",9,3),("leaf",11,3),
           ("desk",2,6,2),("tea",8,6,1),("sofa",1,8,2),("leaf",11,8,1),
           ("gallery" if not late else "work",10,5,2)]
    interior(p,(1,0,12,11),(1,3,11,8),items)
    p.linking([(6,8),(6,4),(10,4),(5,4),(3,5),(4,6),(9,7)])
    exhibit(p,2,6,"日期旁边画着一朵又一朵小花。护林人每天从同一棵树开始记录花期。")
    exhibit(p,10,5,"林间小屋的旧照片，镜头前是一群孩子。" if not late else
                    "两年前的树苗已经长到窗台那么高了。图纸上写着今年的移栽计划。")
    def draw(pic):
        d=trim_room(pic,1,3,11,8,theme,windows=((2,3),(9,2)))
        carpet(d,(4,5,9,7),theme,1)
        clock(d,127,29)
        furnish(d,theme,items)
        doormat(d,5,9,3,theme)
    p.depth.append(draw)


def boughs(d,origin):
    """The viewer stands inside the trunk, looking up through its branches."""
    x,y=origin
    # A cross section of the living trunk behind the balustrade.
    # Cool distant trees, a streak of sunshine and two warm split limbs.
    d.rectangle((x-74,y-32,x+74,y+30),fill="#4b3940",outline=INK,width=3)
    for rx,ry,c in [(69,34,"#9b6246"),(66,32,"#d9a267"),(63,31,"#694642"),
                    (58,29,"#305b59"),(55,27,"#477658"),(51,25,"#99c775"),
                    (47,24,"#c8e994"),(40,22,"#e2f8c0")]:
        d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=c)
    d.ellipse((x+2,y-14,x+18,y+2),fill="#fff7b0",outline="#ffdf87")
    d.line((x-15,y-6,x+4,y-6),fill="#fffbd3",width=2)
    d.line((x+14,y-3,x+31,y-3),fill="#f9f9bf")
    for i in range(19):
        u=x-36+i*4
        v=y+7-speckle(i,4,41)%10
        for j in range(4):
            d.line((u-j,v+j*2,u+j,v+j*2),fill="#91c684",width=2)
        d.line((u,v+7,u,v+11),fill="#8fc18a")
    for i,col in enumerate(("#96c876","#619c6c","#386663","#264651")):
        d.line((x-34,y+9+i*3,x-4,y+11+i*3,x+34,y+8+i*3),fill=col,width=4)
    for s in (-1,1):
        for t,c in [(16,"#462d38"),(13,"#804635"),(9,"#b97543"),(5,"#e6ab5e"),(2,"#ffd592")]:
            def limb(*points,w=t):
                d.line([(x+u*s,y+v) for u,v in points],fill=c,width=w,joint="curve")
            limb((77,-22),(66,-9),(57,13),(42,21),(26,25),(21,28))
            limb((55,14),(44,13),(31,1),(27,-11),(31,-25),w=max(t-5,1))
            limb((55,16),(61,24),(91,27),(98,33),w=max(t-4,1))
            limb((33,4),(23,0),(16,-9),w=max(t//3,1))
            limb((30,-3),(42,-10),(44,-19),w=max(t//2,1))
    for i in range(100):
        u=x-50+speckle(i,0,49)%100
        v=y-24+speckle(i,12,17)%37
        if abs(u-x)-(v-y)<35 or (abs(u-x)>39 and v>y-4):continue
        d.ellipse((u-5,v-3,u+5,v+3),fill="#68ae5c" if i%2 else "#a2ce5e",outline="#398158")
        d.line((u-2,v-2,u+1,v-2),fill="#e3ef8a")
    for u in range(x-40,x+41,16):
        d.rectangle((u-2,y+17,u+2,y+29),fill="#8e5343",outline=INK)
        d.rectangle((u-3,y+16,u+3,y+19),fill=GOLD,outline=INK)
    d.rectangle((x-43,y+20,x+43,y+24),fill="#b87847",outline=INK)
    d.line((x-42,y+21,x+42,y+21),fill=GOLD)
    for k in range(32):
        a=x+speckle(9,k,19)%192-96;b=y+speckle(1,k,54)%42-14
        if abs(a-x)<53:continue
        d.ellipse((a-6,b-4,a+6,b+4),fill="#579352",outline="#2c5d48")
        d.line((a-3,b,a+2,b-2),fill="#b4d360")
    for u in (x-55,x+55):
        d.line((u,y-6,u,y+15),fill="#76514c",width=2)
        d.ellipse((u-4,y+12,u+4,y+21),fill=GOLD,outline=INK)
        d.line((u-1,y+14,u-1,y+17),fill=PALE,width=2)


def tapestry(d,x,y,hollow):
    # Repeat the silhouette above the desk on the long central runner.
    lit="#daef8c" if hollow else "#ffe481"
    shadow="#25555b" if hollow else "#833348"
    for inset in [0,2]:
        color=shadow if inset==0 else lit
        if hollow:
            d.line((x,y+22-inset,x,y-12-inset),fill=color,width=3)
        for s in (-1,1):
            for i in range(3):
                u=x+(21-i*4)*s
                v=y-7-i*8-inset
                if hollow:
                    d.line((x,y+13-i*9-inset,u,v+7),fill=color,width=2)
                    d.polygon([(u-8*s,v+8),(u-7*s,v+1),(u+s,v-4),(u,v+4)],outline=color)
                    d.line((x,y+19-inset,x+14*s,y+24-inset),fill=color,width=2)
                else:
                    v+=13
                    t=14-i*4
                    d.line((x,v,x+t*s,v+2,x+(t+2)*s,v+4,x,v+3),fill=color)
                    d.line((x+(t-2)*s,v+4,x+(t-2)*s,v+9),fill=color,width=2)
                    if i==0:
                        d.line((x,y+17-inset,x+s*17,y+17-inset,x+s*19,y+19-inset,x,y+19-inset),fill=color)
                        d.line((x+8*s,y+22-inset,x,y+25-inset),fill=color,width=2)
            d.line((x,y-9-inset,x+s*4,y-19-inset,x,y-27-inset),fill=color,width=2)
            for side in (-1,1):
                a=x+27*s;b=y+40*side-inset
                d.line((a-10*s,b,a,b,a,b-10*side),fill=color)
                d.line((a-7*s,b-3*side,a-3*s,b-3*side,a-3*s,b-7*side),fill=color)


def skyline(d,x,y):
    d.rectangle((x-100,y-30,x+100,y+20),fill="#1c2544",outline=INK)
    for i in range(12):
        u=x-97+i*16
        k=speckle(i,34,5)
        d.point((u+4,y-22+k%7),fill="#c6ecff")
        for j in range(2):
            v=y-17+k%11+14*j
            d.rectangle((u,v,u+14,y+19),fill=["#4e6484","#282b47"][j])
            for b in range(v+3,y+16,6):
                for a in range(u+2,u+13,4):
                    if speckle(a,b)%3:d.line((a,b,a,b+2),fill=GOLD if j else "#7db3c6",width=2)
    for u in range(x-100,x+101,20):
        d.line((u,y-29,u,y+20),fill=INK,width=2)
        d.line((u+1,y-28,u+1,y+20),fill="#7386a8")
    for v in [y-28,y+19]:
        d.line((x-101,v,x+101,v),fill=INK,width=5)
        d.line((x-101,v-1,x+101,v-1),fill=GOLD)
    d.polygon([(x-20,y-27),(x+20,y-27),(x+13,y+6),(x,y+18),(x-13,y+6)],fill="#273354",outline="#f4a14f")
    for i,w in enumerate((9,7,5,3)):
        t=y+4-6*i
        d.rectangle((x-w,t-5,x+w,t),fill="#cf5548",outline=INK)
        d.line((x-w,t-4,x+w,t-4),fill=GOLD)
    d.line((x,y-24,x,y-19),fill=PALE,width=2)
    jewel(d,x,y+10,4)


def lodge(p,hollow):
    theme=("#cf9958","#553841","#368477","#d5ea7e","teak") if hollow else PALETTES[6]
    row=12 if hollow else 11
    col=5 if hollow else 4
    items=[("leaf",1,4,2),("leaf",13,4,1),
           ("leaf",1,13,1),("leaf",13,13,2),("register",2,row,col-2),
           ("desk",col-1,row-1,1),("books",1,7,2),("work",11,5,2),
           ("sofa",11,8,3),("tea",12,10,2)]
    if hollow:items.extend([("leaf",4,5,2),("tank",2,5,2),("books",2,10,2)])
    else:items.extend([("gallery",2,5,2),("leaf",3,8,1),("books",10,13,2)])
    interior(p,(0,0,15,16),(1,4,13,13),items)
    p.art["field_framing"]={"zoom":1.69}
    assert (col,row) not in footprints(items)
    p.linking([(7,13),(7,8),(6,12),(col+1,row),(9,7),(8,5),(11,6),(10,10)])
    exhibit(p,11,5,"树干上的洞越往上越窄。每层的门旁，都刻着把守者的名字。" if hollow else
                    "这是一张高楼的剖面图。前台可以接着白色树洞里暂停的挑战。")
    exhibit(p,2,row,"打赢阿戴克后，请找柜台旁的管理员登记。挑战中可以选择暂时休息。")
    def draw(pic):
        d=trim_room(pic,1,4,13,13,theme)
        if hollow:boughs(d,(120,34))
        else:skyline(d,120,38)
        carpet(d,(5,6,9,12),theme)
        tapestry(d,120,152,hollow)
        carpet(d,(11,9,13,10),theme,2)
        for x in (4,10):
            u=16*x+8
            for y in (6,8,10):
                jewel(d,u,y*16+8,4 if hollow else 5)
        furnish(d,theme,sorted(items,key=lambda q:q[2]))
        doormat(d,6,14,3,theme)
    p.depth.append(draw)
