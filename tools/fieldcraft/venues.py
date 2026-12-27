"""Original landmark geometry, painted on a 16px grid with doors at (0,0)."""
from PIL import Image,ImageDraw
from .boroughs import (EDGE,IVORY,NIGHT,WHITE,GOLD,ROOFS,FACINGS,wall,glass,sidepost,
                       trough,lintel,balustrade,hip,gable)
from .landmarks import eave,course,pennant,COPPER


def install(p,dest,x,y,half,height,painter):
    # Keep the physical lot stable. Only the roof can project behind it.
    w=(2*half+1)*16
    h=height*16+{"malie_library":27,"aether_entrance":16,"shady_house":10,
                 "royal_dome":8}.get(dest,0)
    frames=[]
    for phase in range({"aether_entrance":8,"royal_dome":8}.get(dest,1)):
        sheet=Image.new("RGBA",(w,h))
        if dest in ("aether_entrance","royal_dome"):
            painter(sheet,w//2,h,phase)
        else:
            painter(sheet,w//2,h)
        key=f"res://assets/street_layers/architecture/venues/{dest}_{phase}.png"
        p.sheets[key]=sheet
        frames.append(key)
    p.props.append([frames[0],x,y-1,[w//2,h]])
    if len(frames)>1:
        p.data["hoenn_art"].setdefault("prop_cycles",{})[frames[0]]=frames


class Facade:
    def __init__(self,image,u,v):
        self.q=ImageDraw.Draw(image)
        self.u,self.v=u,v

    def fill(self,x,y,r,b,color,edge=None):
        self.q.rectangle((self.u+x,self.v+y,self.u+r,self.v+b),color,edge)

    def poly(self,points,color,edge=None):
        self.q.polygon([(self.u+x,self.v+y) for x,y in points],color,edge)

    def oval(self,x,y,r,b,color,edge=None):
        self.q.ellipse((self.u+x,self.v+y,self.u+r,self.v+b),color,edge)


def arena(im,x,y,phase=0):
    """Stepped elliptical roof, four approach colours, ticket windows, raised vestibule."""
    f=Facade(im,x,y)
    b=f.fill
    ink="#364153"
    cream="#f9ecd1"
    trim="#f3b468"
    f.oval(-86,-58,85,-1,"#48485a",ink)
    b(-86,-65,85,-30,"#676b82",ink)
    f.oval(-86,-72,85,-7,"#b45348",ink)
    for i in range(-78,80,12):
        curve=(i*i)//375
        b(i-3,-63,i+3,-13-curve,ink)
        b(i-2,-62,i+2,-16-curve,"#96cddd")
        b(i-1,-61,i,-17-curve,"#cce2e2")
        b(i-2,-29-curve,i+2,-28-curve,"#494764")
    for offset,color in [(0,ink),(3,"#eee3c3"),(6,"#da904d"),(9,ink),(11,"#f9dcc4")]:
        f.oval(-86,-95-offset,85,-25-offset,color,ink)
    f.oval(-83,-107,82,-39,"#bd4448",ink)
    for n in range(12):
        left=-77+13*n
        f.poly([(left,-69),(left+9,-69),(left*2//3+6,-95),(left*2//3,-95)],"#e76352")
    for i in range(3):
        f.oval(-63+5*i,-104+4*i,62-5*i,-55-2*i,["#802f48","#f1a361","#ffc977"][i],ink)
    f.oval(-45,-96,44,-63,"#51627c",ink)
    f.oval(-40,-93,39,-68,"#26465e",ink)
    f.oval(-27,-88,26,-71,"#77aea8",ink)
    f.oval(-24,-86,23,-73,None,"#a0d2c6")
    b(-26,-80,25,-79,"#cde8d9")
    b(-1,-87,0,-72,"#cde8d9")
    f.oval(-7,-83,6,-76,"#4a958e","#ecf6d8")
    # Chase bulbs follow the curvature of the far and near stands.
    from math import cos,sin,tau
    for j in range(48):
        a=tau*j/48
        u=round(58*cos(a))
        v=round(-79+22*sin(a))
        b(u-2,v-1,u+2,v+1,"#983e4c")
        b(u-1,v-1,u+1,v,cream if (phase-j)%8<2 else "#df874a")
    for j in range(0,9):
        u=-38+j*9
        v=-94+u*u//241
        b(u,v,u+5,v+1,"#a6cae4" if (phase-j)%8<2 else "#728da5")
    for u in [-66,-46,46,66]:
        b(u-4,-29,u+4,-10,ink)
        b(u-3,-28,u+3,-11,"#ae7770")
        b(u-2,-25,u,-12,"#d9adb1")
    for u in [-33,33]:
        b(u-13,-37,u+13,-5,"#b5bcca",ink)
        b(u-10,-30,u+10,-13,ink)
        for shift in (-8,1):
            b(u+shift,-28,u+shift+7,-17,"#71a9c8")
            b(u+shift+1,-26,u+shift+3,-20,"#b4e2e7")
        b(u-12,-15,u+12,-12,cream,ink)
    for i,(color,light) in enumerate([("#3b83bc","#63d4ee"),("#faaf39","#ffdd6b"),
                                      ("#c64852","#f4847b"),("#559a5d","#8cce64")]):
        u=-33+22*i
        f.poly([(u-10,-54),(u+10,-54),(u+8,-34),(u,-27),(u-9,-35)],color,ink)
        b(u-7,-52,u+6,-49,light)
        f.poly([(u-4,-42),(u,-47),(u+4,-42),(u,-38)],cream)
    b(-20,-32,20,-2,"#d68a54",ink)
    b(-13,-31,13,-1,ink)
    b(-9,-22,-1,-2,"#46677c")
    b(1,-22,9,-2,"#58718c")
    b(-8,-15,-3,-12,trim)
    b(3,-15,8,-12,trim)
    f.poly([(-27,-27),(-20,-39),(20,-39),(27,-27)],cream,ink)
    b(-27,-27,27,-24,"#a36154",ink)
    f.oval(-14,-51,14,-23,"#d27d40",ink)
    f.oval(-11,-49,11,-26,cream,ink)
    f.poly([(-8,-42),(-3,-38),(0,-45),(4,-38),(9,-42),(6,-33),(-6,-33)],trim,"#955044")
    b(-12,-3,12,0,"#d6c3a9",ink)
    lintel(f.q,x,y-1,COPPER)
    for u in (-78,78):
        b(u-3,-36,u+3,-6,ink)
        b(u-2,-33,u+1,-8,"#cfb48e")
        b(u-4,-39,u+4,-32,trim,ink)
        b(u-2,-37,u+2,-35,cream)
        b(u-4,-6,u+4,-1,"#ad7981",ink)


def mansion(im,x,y):
    """A peeling three-storey house overlooking the flooded lane."""
    f=Facade(im,x,y)
    b=f.fill
    ink="#353344"
    light="#d9c2a3"
    green="#647f78"
    def gable(u,v,w,h):
        f.poly([(u-w,v),(u,v-h),(u+w,v)],"#713d47",ink)
        for j in range(3,h-1,4):
            span=int(w*(h-j)/h)-2
            if span>0:b(u-span,v-j,u+span,v-j,"#a05350")
        for d in (-1,1):
            f.poly([(u+d*w,v+1),(u,v-h),(u,v-h-6),(u+d*(w+3),v-2)],"#d7926d",ink)
        b(u-w,v-1,u+w,v+2,"#714945",ink)
    def pane(u,v,lit=False):
        b(u-7,v-14,u+7,v+2,ink)
        b(u-5,v-12,u+5,v,"#e4ac5e" if lit else "#46536a")
        b(u-5,v-10,u+5,v-9,"#ffdc87" if lit else "#708699")
        b(u-1,v-13,u+1,v+1,ink)
        b(u-8,v+1,u+8,v+3,light,ink)
    for u in [-55,55]:
        b(u-18,-73,u+18,-4,"#b69586",ink)
        b(u-15,-66,u+15,-8,"#c9b29b")
        gable(u,-70,21,21)
        pane(u,-47)
        pane(u,-22)
        b(u-17,-41,u+17,-38,green,ink)
        f.poly([(u-12,-29),(u+11,-21),(u+11,-17),(u-12,-25)],"#b17d5f",ink)
    b(-38,-86,38,-2,"#bc9682",ink)
    for v in (-80,-54,-28):
        b(-38,v,38,v+4,"#97726c",ink)
        b(-37,v,37,v+1,light)
        for u in [-24,0,24]:
            if v<-32 or u:
                pane(u,v+21,v==-80 and u==0)
    for u in (-36,-14,14,36):
        b(u-2,-78,u+2,-4,green,ink)
        b(u-1,-78,u,-4,"#96a898")
    gable(0,-82,43,29)
    f.oval(-7,-102,7,-87,ink,light)
    f.poly([(-3,-96),(3,-96),(0,-89)],"#d68b76")
    b(-13,-29,13,-1,ink)
    b(-9,-24,9,-2,"#534055")
    b(-1,-23,1,-1,ink)
    for u in [-17,17]:
        b(u-3,-25,u+3,-1,"#c69a78",ink)
    gable(0,-25,21,11)
    b(-14,-4,14,-1,"#a1978f",ink)
    b(-8,-3,8,-3,light)
    # Vertical returns, cracks, missing slates and vines stop the three
    # grey storeys reading as one flat vertical strip.
    for u in (-55,55):
        for a in (+1,-1):
            b(u+15*a-1,-68,u+15*a+1,-7,"#907069")
            f.poly([(u+7*a,-68),(u+13*a,-68),(u+13*a,-60)],"#776060")
        b(u-9,-35,u+10,-32,"#94786b",ink)
        b(u-8,-35,u+9,-34,"#b7987d")
    for u,v in ((-14,-91),(7,-101),(22,-88),(-60,-81),(48,-75)):
        f.poly([(u-5,v-2),(u+5,v-4),(u+3,v+2),(u-2,v+3)],"#453744",ink)
        b(u-3,v+2,u+1,v+2,"#98615a")
    for u,v,s in [(-73,-63,1),(65,-39,1),(84,-18,-1),
                  (-30,-26,1),(34,-60,-1),(78,-66,-1),(-81,-26,1)]:
        for j in range(11):
            a=u+s*((j%5)*2+j//3)
            c=v+j+(j%3)*4
            f.oval(a-4,c-4,a+3,c+4,"#38605b",ink)
            b(a-2,c-2,a+1,c,"#668357")
            b(a-1,c-3,a,c-2,"#a1b069")
    b(-2,-14,2,-13,"#dba160")
    for u in (-17,17):
        b(u-3,-25,u+3,-15,ink)
        b(u-2,-24,u+2,-17,"#dda366")
        b(u-2,-24,u,-21,"#ffd998")
    for u in (-87,76):
        b(u,-42,u+10,-5,"#756664",ink)
        for k in range(4):b(u+2,-40+9*k,u+8,-34+9*k,"#917577")
        b(u-1,-44,u+11,-40,"#b7977f",ink)
        b(u-1,-5,u+11,-2,"#655461",ink)


def boarded(p,x,y,hue=0):
    """Vacant homes have the same dry-site requirement as occupied ones."""
    from .plan import cells
    from .tiles import WET,STONE,speckle
    rect=(x-2,y-3,x+2,y)
    extent=cells(*rect)
    for q in sorted(extent):
        if not p.inside(q) or p.base_at(q) in WET|STONE.keys() or q in p.hard:
            p.problems.append(("boarded house needs a dry site",x,y,q,p.base_at(q)))
            break
    # The exposed ground beside the building remains. Never count the
    # foundation itself as a section of street in connectivity checks.
    for u,v in extent:p.road[v,u]=""
    p.shadows.append(rect)
    p.cover.update(extent)
    p.hard.update(extent)
    n=speckle(x,y,p.salt)
    def draw(im):
        f=Facade(im,x*16+8,y*16+16)
        b=f.fill
        ink="#363346"
        shade,mid,light=[("#4b556b","#697e91","#9bb5b5"),("#663b50","#a84e55","#d68468"),
                         ("#38475c","#397477","#77a794")][hue]
        wall,lit=[("#ad9481","#d4b694"),("#8e7980","#b7a098"),("#918c80","#bcb398")][n%3]
        b(-36,-35,35,-1,"#605460",ink)
        b(-34,-31,33,-7,wall,ink)
        b(-33,-26,32,-10,lit)
        for u in (-34,30,-11,8):
            b(u,-30,u+3,-5,shade,ink)
            b(u+1,-23,u+1,-9,mid)
            b(u-1,-8,u+4,-5,mid,ink)
        def shutter(u,t,w,h,turn):
            b(u-w,t,u+w,t+h,mid,ink)
            b(u-w+2,t+2,u+w-2,t+h-2,"#413d52",shade)
            b(u,t+2,u+1,t+h-2,shade)
            if turn:
                b(u-w+2,t+2,u-1,t+6,"#527282")
                b(u-w+3,t+3,u-w+4,t+5,"#a0bcbc")
                b(u+1,t+3,u+w-3,t+4,"#778e9a")
            for a in (-1,1) if not turn else (turn,):
                v=t+h//2+a
                f.poly([(u-w-2,v-3*a),(u+w+2,v+3*a),(u+w+2,v+3*a+4),(u-w-2,v-3*a+4)],
                       "#a56c52",ink)
                for k in (-1,1):b(u+k*w,v+k*a*3+2,u+k*w+1,v+k*a*3+2,"#e4b580")
            b(u-w-1,t+h,u+w+1,t+h+2,wall,ink)
        shutter(-21,-24,8,13,0 if n%5==3 else 1)
        shutter(21,-24,8,13,-1 if n%7 else 0)
        shutter(0,-24,8,19,0)
        b(-38,-34,37,-27,shade,ink)
        b(-37,-33,36,-32,light)
        b(-34,-29,33,-28,mid)
        # Hipped eaves, some missing tiles and a projecting gable on
        # alternating sides. The silhouette fits the 5 by 4 lot exactly.
        skew=(n%5)-2
        f.poly([(-39,-33),(-27+skew,-58),(25+skew,-58),(38,-33)],mid,ink)
        for i in range(5):
            l=-26+skew-i*2;r=25+skew+i*2;v=-57+i*5
            b(l,v,r,v,light)
            b(l,v+3,r,v+4,shade)
            for j in range(l+2+i%2*4,r-2,9):
                b(j,v+1,j,v+3,shade)
                if speckle(j,i,n)%13==0:b(j+1,v+1,j+5,v+3,ink)
        b(-28+skew,-60,26+skew,-56,shade,ink)
        b(-26+skew,-59,24+skew,-58,light)
        turn=-1 if n%2 else 1
        if n%4!=0:
            a=turn*(15 if n%4!=1 else 0)
            f.poly([(a-16,-29),(a,-51),(a+16,-29)],lit,ink)
            f.poly([(a-18,-30),(a,-54),(a+18,-30),(a+14,-30),(a,-48),(a-14,-30)],light,ink)
            b(a-6,-38,a+6,-30,shade,ink)
            for i in (-3,1):b(a+i,-36,a+i+2,-32,ink)
            b(a-14,-30,a+14,-28,mid,ink)
        if n%5:
            u=-23*turn
            b(u-4,-61,u+4,-46,wall,ink)
            b(u-3,-59,u+1,-47,lit)
            for v in (-56,-51):b(u-3,v,u+3,v,wall)
            b(u-6,-63,u+6,-60,shade,ink)
            b(u-4,-62,u+4,-62,light)
        for i in range(3+n%3):
            a=turn*(30-2*i+i%2*4)
            v=-24+3*i
            f.oval(a-3,v-4,a+3,v+1,"#507152","#354e49")
            b(a-2,v-3,a,v-2,"#8e9d60")
    p.feature(draw)


def archive(im,x,y):
    """Two reading galleries under stacked glazed tiles, facing the waterfront."""
    d=ImageDraw.Draw(im)
    roof=("#324354","#31535a","#437970","#6eaaa0","#96d3be")
    timber=("#5e4144","#874b40","#ae5b40","#cc8155","#ecbe87")
    wall(d,(3,y-44,x*2-4,y-3),FACINGS["milk"],wood=True)
    wall(d,(12,y-67,x*2-13,y-43),FACINGS["shell"],wood=True)
    for a in (-1,1):
        for i in (28,39):sidepost(d,x+a*i,y-67,y-50,timber)
    eave(d,x,y-41,56,21,roof)
    wall(d,(16,y-86,x*2-17,y-62),FACINGS["milk"])
    course(d,13,x*2-14,y-63,timber)
    for a in (-1,1):
        for i in range(2):
            cx=x+a*(14+i*17)
            glass(d,cx-6,y-80,12,15,bars=4,lit=i==0)
            balustrade(d,cx-6,y-69,13)
        for u in (4,36):sidepost(d,x+a*u,y-85,y-62,timber)
        for u in (20,40):
            cx=x+a*u
            glass(d,cx-7,y-31,14,17,bars=5)
            trough(d,cx-8,y-12,16,"#d65a52")
        for u in (5,30,50):sidepost(d,x+a*u,y-37,y-3,timber)
    eave(d,x,y-87,45,17,roof)
    for u in (-13,-7,7,13):d.line((x+u,y-101,x+2*u,y-88),fill=roof[1])
    for u in (-16,16):
        d.line((x+u,y-36,x+u,y-29),fill=NIGHT)
        d.ellipse((x+u-4,y-32,x+u+4,y-21),fill="#c74943",outline=EDGE)
        d.line((x+u-1,y-30,x+u-1,y-24),fill="#ff9661",width=2)
        d.line((x+u-1,y-21,x+u+1,y-21),fill=GOLD)
    lintel(d,x,y-1,timber,glassdoor=False)
    course(d,x-23,x+22,y-40,timber)
    d.rectangle((x-16,y-46,x+16,y-30),fill=timber[0],outline=EDGE)
    for a in (-1,1):
        d.polygon([(x,y-42),(x+6*a,y-44),(x+13*a,y-44),(x+13*a,y-34),
                   (x+6*a,y-34),(x,y-32)],fill=IVORY)
        for j in (-41,-38):d.line((x+3*a,y+j+1,x+10*a,y+j),fill="#dfa168")
    d.line((x,y-42,x,y-32),fill=timber[2])


def derelict_market(im,x,y):
    """A bleached shell with a vacant sign and a single unboarded entrance."""
    f=Facade(im,x,y)
    b=f.fill
    ink="#423747"
    wall="#998487"
    sun="#d6b994"
    shade="#6b5563"
    b(-80,-78,80,-2,wall,ink)
    b(-80,-13,80,-3,shade,ink)
    for a in (-78,-42,-18,16,41,74):
        b(a,-74,a+5,-2,sun,ink)
        b(a+3,-74,a+4,-3,wall)
    # Sloping roof, partly rusted. A staggered row of high windows catches light.
    f.poly([(-86,-67),(-76,-98),(76,-98),(86,-67)],"#6b6a75",ink)
    for a in range(-69,71,14):
        k=a//9
        f.poly([(a,-97),(a+4,-97),(a+4+k,-68),(a+k,-68)],"#9f8e88")
    for a in [-52,38]:
        b(a,-102,a+15,-90,"#aca69c",ink)
        b(a+3,-98,a+13,-92,shade)
        for i in range(4,14,3):b(a+i,-98,a+i,-92,"#c8b995")
    b(-87,-70,86,-62,"#814855",ink)
    b(-85,-69,84,-67,"#cb7e64")
    b(-78,-60,78,-43,shade,ink)
    for a in range(-75,76,11):
        b(a,-58,a+8,-46,"#496079",ink)
        if a not in (-64,-31,35,68):
            b(a+1,-57,a+6,-50,"#8b98a6")
            b(a+1,-57,a+3,-52,"#c6b8b1")
    b(-34,-81,34,-48,"#bf866a",ink)
    b(-31,-78,31,-51,"#ded0aa",shade)
    b(-29,-76,29,-53,"#ac534d")
    for a in range(-23,26,7):b(a,-70,a+3,-68,"#874551")
    # Broken wheel and a fading basket symbol on its sign.
    f.poly([(-16,-73),(-12,-73),(-8,-61),(10,-61),(14,-70),(-11,-70)],sun,shade)
    b(-8,-66,9,-65,"#b37d66")
    for a in (-6,7):f.oval(a-2,-60,a+2,-56,sun,ink)
    for a in [-69,-35,22,49]:
        b(a,-34,a+20,-13,ink)
        b(a+1,-33,a+9,-16,"#51556b")
        b(a+11,-33,a+19,-16,"#393853")
        f.poly([(a,-32),(a+21,-22),(a+21,-17),(a,-27)],"#a27158",ink)
        f.poly([(a,-20),(a+20,-30),(a+20,-25),(a,-14)],"#c38d63",ink)
    for a in range(-85,85,10):
        f.poly([(a+2,-43),(a+11,-43),(a+10,-32),(a,-32)],"#a04549" if a%20==15 else "#dfbe8d",shade)
        b(a,-32,a+10,-28,"#854a50" if a%20==15 else "#bd9168",ink)
    b(-19,-34,18,-1,"#655065",ink)
    b(-15,-31,14,-1,"#382e44")
    b(-14,-26,-7,-6,"#526079")
    b(8,-26,13,-6,"#526079")
    b(-12,-24,-11,-13,"#91939b")
    b(-17,-2,16,0,"#b6a097",ink)
    for a in [-77,-45,38,64]:
        for i in range(4):
            f.poly([(a+i*2,-10),(a+i*3-4,-18-i%3*4),(a+i*3+3,-11)],"#59734e",ink)
            b(a+i*2,-11,a+i*2+1,-7,"#91a36a")
