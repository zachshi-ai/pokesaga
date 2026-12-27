"""City views on the high terrace and the natural stair descent."""
import json
from math import sin
from PIL import Image,ImageDraw
from .tiles import speckle
from .native import BUILDERS


def town_plane(p):
    # Rebuild the same setting from its city plan, even when only the
    # narrative plane was requested. Both maps use identical coordinates.
    # The stage keeps its own actors, portals, collision and story masks.
    path,make=BUILDERS["b2_aspertia"]
    town=make(json.loads(path.read_bytes()))
    town.prepare()
    if town.problems:raise ValueError(town.problems)
    p.art["camera_bounds"]=town.art.get("camera_bounds",[0,0,town.w*16,town.h*16])
    p.art["scene"]=town.art["scene"]
    p.art["p"]=town.art["p"]
    p.props=town.props[:]
    p.additions=town.additions[:]
    p.depth.append(lambda pic:pic.paste(town.draw_layer()))

    # Pressing down along any part of the upper tread returns to the
    # same spot on the next step. The binoculars still work both ways.
    for x in range(4,7):
        if (x,10) in p.ports:continue
        assert p.dry[10,x] and town.dry[11,x]
        p.warps.append({"at":[x,10],"trigger":"down","source_warp":"lookout_descent",
                        "to":{"region":"unova","map":"unova_aspertia","at":[x,11],"unova_native":True}})
        p.ports.add((x,10))
        p.reserved.add((x,10))


def panorama(pic,exit_open):
    # North of the paving is a separate, miniature landscape. No building
    # silhouettes or doors overlap the walkable footprint of the summit.
    sky=Image.new("RGB",(128,80),"#80c9db")
    d=ImageDraw.Draw(sky)
    for y,c in [(9,"#98d5e0"),(18,"#b1dfe0"),(23,"#cce9de"),(26,"#f6efcd")]:
        d.rectangle((0,y,127,79),fill=c)
    for x,y,w in ((6,12,25),(42,15,14),(57,9,17),(86,16,32),(8,21,26)):
        d.line((x,y,x+w,y),fill="#f3f6db",width=2)
        d.line((x+1,y-2,x+w//2,y-2),fill="#fffbe5")
        d.line((x+w//4,y-3,x+w//2-1,y-3),fill="#fffbe5")
    for i in range(3):
        line=["#86afbb","#729da6","#5a9289"][i]
        sun=["#b1c7c1","#93b5aa","#7aa581"][i]
        for x in range(128):
            t=int(27+7*i+sin(x/8+i*2)*3+sin(x/4+i)*2+sin(x/14+i*2)*2)
            d.line((x,t,x,53),fill=line)
            d.line((x,t,x,t+(x+i)%3),fill=sun)
    d.polygon([(0,43),(42,46),(54,45),(100,46),(127,44),(127,79),(0,79)],fill="#83ae77")
    for x in range(128):
        n=speckle(8,x)
        y=int(sin(x/13)*2+49)
        d.line((x,y,x,y+2+n%3),fill="#71c2cc")
        d.point((x,y),fill="#bcdfc8")
        if n%5==0:d.point((x,y+2),fill="#e4efc9")
    # Small bridge and warm roofs. Their scale puts the valley well
    # behind the large masonry of the balustrade.
    for x in range(37,78,6):
        d.line((x,47,x,51),fill="#627e82")
    d.line((35,47,80,47),fill="#576d77",width=2)
    d.line((35,46,80,46),fill="#e7d4a2")
    for x,y in [(5,38),(11,40),(16,41),(50,38),(58,43),(72,40),(89,41),(96,39),(100,42)]:
        d.rectangle((x,y,x+3,y+5),fill="#b5b99b",outline="#63808a")
        d.line((x,y,x+3,y),fill="#cd815d",width=2)
        d.point((x+1,y+2),fill="#edf2c1")
    for i in range(2):
        for x in range(0,133,4):
            t=55+4*i+speckle(i,x)%4
            d.ellipse((x-6,t-3,x+3,t+6),fill=("#56896a","#436f56")[i])
            d.arc((x-6,t-3,x+3,t+3),180,340,fill=("#a4c567","#83b666")[i])
    d.rectangle((0,63,128,79),fill="#637583")
    for x in range(1,128,9):
        d.rectangle((x,66,x+4,76),fill="#4e7062")
        d.line((x+4,65,x+4,74),fill="#dad1a9")
    for y,c in [(62,"#53596d"),(63,"#fff4c9"),(64,"#dfcfac"),(65,"#aaa293"),
                (75,"#c6bca6"),(76,"#ecdeb4"),(77,"#7d8082"),(78,"#dac8a3"),(79,"#aea396")]:
        d.line((0,y,128,y),fill=c)
    for x in range(5,129,28):
        d.rectangle((x-3,60,x+3,77),fill="#c0b8a5",outline="#666474")
        d.rectangle((x-4,57,x+4,62),outline="#6c6973",fill="#ebd7ae")
        d.line((x-3,58,x+3,58),fill="#fff6da")
        d.line((x-2,63,x-2,74),fill="#fff4c9")
    if exit_open:
        # Aligned with the northbound world passage at (5, 5).
        for y in range(58,80):
            r=3+(y-58)//3
            d.line((88-r,y,88+r,y),fill="#7a6e69")
            d.line((89-r,y,87+r,y),fill="#e7cc9e" if y%4 else "#ac896a")
        for y in (68,73):
            d.line((84,y+2,88,y-1,92,y+2),fill="#fff8d0",width=2)
    pic.paste(sky,(0,0))
    from .windbreaks import shape
    for i,x in enumerate((124,117,121,111)):
        tree=shape("cedar",i%2,25,45)
        pic.alpha_composite(tree,(x,4+i*9))
    # Replace the old unmarked pot and block of darker paving. Neither
    # is solid in the plan. A low sun inlay runs through both planes.
    d=ImageDraw.Draw(pic)
    for y in range(5,10):
        for x in range(1,7):
            a=x*16;b=y*16
            d.rectangle((a,b,a+15,b+15),fill="#cdc6b2")
            d.rounded_rectangle((a+1,b+1,a+15,b+14),2,fill="#e8dfc7")
            d.line((a+2,b+1,a+13,b+1),fill="#fff4d5")
    for x in (13,115):
        d.line((x,78,x,157),fill="#967e67",width=3)
        d.line((x+1,80,x+1,156),fill="#ffecbd")
    for r,c in [(21,"#baa583"),(20,"#f9ebbd"),(18,"#b1a282"),(17,"#95b4ab")]:
        d.ellipse((64-r,119-r,64+r,119+r),fill=c)
    d.polygon([(49,123),(59,110),(64,117),(69,112),(79,123)],fill="#587a83")
    d.line((52,119,59,110,64,117,69,112,76,120),fill="#fff2cf",width=2)
    for y in (125,128):d.line((57,y,71,y),fill="#deedcd")
    d.ellipse((64,106,68,110),fill="#ffe98f")
    if not exit_open:
        for u in (72,88,104):
            for y in (165,170):
                d.line((u-4,y-2,u,y+1,u+4,y-2),fill="#7c725e",width=3)
                d.line((u-4,y-3,u,y,u+4,y-3),fill="#fffae3",width=2)


def school_yard(pic):
    # The clay practice court shows behind the school roof.
    d=ImageDraw.Draw(pic)
    d.rectangle((66,414,173,470),fill="#b77956",outline="#815b53")
    for y in range(415,461):
        for salt in range(3):
            x=68+speckle(y,salt+209)%101
            d.line((x,y,x+1,y),fill="#d39164")
    d.rectangle((74,419,165,459),outline="#efce94",width=2)
    d.line((120,419,120,459),fill="#efce94")
    d.ellipse((109,426,131,448),outline="#efce94")
    for x in range(66,174,15):
        d.line((x,449,x,460),fill="#765b4b",width=3)
        d.line((x,449,x,458),fill="#fbe5bb")
    d.line((66,452,172,452),fill="#775346",width=3)
    d.line((66,451,172,451),fill="#edd094")


def avenue(pic):
    # At the foot of the school, two planted lanes meet a short garden
    # walk. Join each front door to a paved threshold, including its sill.
    d=ImageDraw.Draw(pic)
    for x in (6,15):
        u=x*16+8
        d.rectangle((u-7,919,u+6,925),fill="#9c674d",outline="#775944")
        d.line((u-6,920,u+5,920),fill="#f3d490")
        d.line((u-6,924,u+5,924),fill="#d59f66")
    # Three identical chevrons on the landing indicate which fork climbs.
    for x in (214,223,232):
        d.line((x,365,x+3,361,x+6,365),fill="#92765a",width=2)
        d.line((x,364,x+3,360,x+6,364),fill="#f4e2aa")
    for x in (338,355):
        d.line((x,387,x,489),fill="#baa87f")
        d.line((x+1,387,x+1,489),fill="#f4d59b")
        for y in range(394,489,23):
            d.polygon(((x-3,y),(x,y-4),(x+3,y),(x,y+4)),outline="#ac966d",fill="#e6c995")


def orchestra(pic):
    # Paving inlaid with two short staves. The audience stands on the
    # same level as the front of the square. Nothing blocks the cutscene.
    d=ImageDraw.Draw(pic)
    for start,end,y in ((65,135,134),(161,256,134),(279,327,134),(276,353,278)):
        for dy in (-5,0,5):
            d.line((start,y+dy,end,y+dy),fill="#ad956d")
            d.line((start,y+dy+1,end,y+dy+1),fill="#f5da9e")
        for x in (start,end):
            d.ellipse((x-3,y-3,x+3,y+3),fill="#f7deb7",outline="#b49162")
        for x in range(start+10,end-5,14):
            d.polygon(((x-4,y),(x,y-3),(x+4,y),(x,y+3)),fill="#f7dfab",outline="#b39169")


def ridge(pic,layer):
    """Turn the corner above the western slope without adding walk cells."""
    from .windbreaks import shape
    # Match the actual sky bands through the first row of evergreens.
    d=ImageDraw.Draw(pic)
    for y in range(78):
        color=layer.getpixel((0,y))
        if color[3]:
            d.line((0,y,47,y),fill=color)
    for x in range(48):
        t=int(27+5*sin((x-48)/8)+sin((x-48)/4)*2)
        h=int(42+sin((x-48)/4)*3)
        d.line((x,t,x,46),fill="#86afbb")
        d.line((x,t,x,t+x%3),fill="#b1c7c1")
        d.line((x,t+7,x,46),fill="#729da6")
        d.line((x,h,x,46),fill="#5a9289")
    d.line((3,16,28,16),fill="#f3f6db",width=2)
    d.line((7,14,21,14),fill="#fffbe5",width=2)
    d.rectangle((0,62,47,169),fill="#527b59")
    for h in (53,78,102,126,150):
        for x in (-18,8,30):
            v=h+speckle(x,h,36)%8
            c=shape("cedar" if x!=8 else "beech",v%2,31,43)
            pic.alpha_composite(c,(x,v-15))
