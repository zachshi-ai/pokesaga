"""Walking the eastern towns. Gardens, windmill and civic turnouts."""
from math import sin,cos,pi
import numpy as np
from PIL import Image,ImageDraw
from .boulevard import color_codes
from .tiles import speckle,surface,rail
from .groves import floret
from .districts import notice
from .civic import glass
from .frontage import lamp
from .relic import start

VIEWS={
    "nuvema":(1.66,[[14,14,12,11,38,1.34],[9,5,10,10,39,1.37],[14,22,14,10,18,1.37]]),
    "striaton":(1.63,[[45,13,15,10,43,1.24],[15,15,17,13,16,1.26],
                       [37,16,10,11,24,1.36],[55,20,11,12,26,1.37]]),
    "nacrene":(1.58,[[29,22,11,9,44,1.36],[50,11,12,9,42,1.29],[16,9,13,8,41,1.38]]),
    "floccesy":(1.57,[[11,43,14,13,59,1.19],[17,36,14,10,12,1.23],
                       [19,23,14,12,41,1.17],[9,55,13,12,39,1.35],[24,55,13,12,43,1.26]]),
    "film":(1.52,[[31,52,13,13,39,1.17],[31,29,15,15,22,1.12],[19,22,12,12,55,1.16],[44,20,13,13,48,1.13]]),
    "virbank":(1.52,[[18,10,12,12,44,1.24],[35,10,15,11,37,1.21],[37,30,16,11,37,1.14],
                      [12,29,14,10,41,1.25],[50,29,13,11,47,1.3]]),
    "pwt":(1.51,[[37,19,17,14,96,1.01],[37,39,12,14,18,1.21],[16,21,10,13,32,1.32]])}

def prepare(p):
    key=p.id[3:]
    if key in ("black_city","white_forest"):
        from .district_walks import prepare as districts
        districts(p)
    if key in ("driftveil","nimbasa","lacunosa","opelucid"):
        from .station_approach import prepare as walk
        walk(p)
    if key in ("mistralton","icirrus","lentimas","undella","humilau"):
        from .airside import prepare as outskirts
        outskirts(p)
    if key not in VIEWS:return
    zoom,views=VIEWS[key]
    before=p.art.get("field_framing",{}).get("views",[])
    if key not in ("nuvema","striaton","nacrene"):before=[]
    p.art["field_framing"]={"zoom":zoom,"views":views+before}
    if key=="nuvema":
        # The first meeting with the guide still starts one step to the east.
        # Trim the returns, retaining the broad landing in front of the home.
        p.verge("lawn",(8,7,8,11),(10,7,10,7),(8,4,8,4),(13,17,13,19),
               (12,6,15,6),(13,22,13,22),(20,7,20,9),(22,10,22,12),(6,14,7,14))
        p.bed("mix",(8,10,8,11),(20,7,20,8),(13,17,13,17))
        p.depth.append(headland)
    elif key=="nacrene":
        for person in p.npcs:
            if person.get("local_id")=="unova_ambient_7" and person.get("at") in ([55,10],[56,11]):
                if person["at"]==[55,10]:
                    assert p.dry[11,56] and (56,11) not in (p.reserved | p.arrivals)
                    for group in (p.guests,p.reserved):
                        group.discard((55,10));group.add((56,11))
                person.update(at=[56,11],facing="left",name="染坊的小帮手",unova_gfx=21)
        p.depth.append(sidings)
    elif key=="striaton":
        p.depth.append(academy)
    elif key=="virbank":
        # Two friends finishing a race deliberately face one another.
        for person in p.npcs:
            if person.get("local_id")=="unova_ambient_17" and person["at"]==[62,29]:
                person["unova_gfx"]=21
        p.depth.append(port)
    elif key=="film":
        p.depth.append(lambda pic:courtyard(pic,p))
    elif key=="pwt":
        start(p,(37,19))
        from .invitational import pavilion
        p.depth.append(pavilion)
    elif key=="floccesy":
        # The original bitmap mixed the flower rows with the sails.
        # The spinning radius stays inside the old impermeable mill yard.
        assert p.fixed[33:42,7:16].all()
        p.art.update(unova_marks="windmill",turbines=[[184,572,51]],sail_row=40)
        p.lane(2,(7,43),(14,43),(17,43))
        p.lane(2,(17,39),(23,39),(26,39))
        p.linking([(14,43),(17,45),(17,39),(23,39)])
        notice(p,14,42,"算木风车　风从山坡上吹下来。东边在晒谷子，沿北坡往上走能到磨坊之家。")
        notice(p,23,35,"收成日记　今天风大，麦子晾得特别快。装好最后一筐就送去西边磨粉。")
        p.lane(1,(23,36),(23,39))
        p.linking([(23,36),(22,39)])
        p.depth.append(mill)


def board(d,x,y,r,b):
    d.rectangle((x,y,r,b),fill="#985134",outline="#613b35")
    d.line((x+1,y+1,r-1,y+1),fill="#ebbb71")
    d.line((x+1,b-1,r-1,b-1),fill="#743f31")


def mill(pic):
    d=ImageDraw.Draw(pic)
    for y in range(33,45):
        for x in range(6,16):
            ground="fern" if y<=41 and x>6 else ("trail" if x==6 or y>=43 else "lawn")
            pic.paste(surface(ground,speckle(x,y,253)%8),(x*16,y*16))
    for i in range(16,19):
        for j in range(30,40):
            pic.paste(surface("trail",speckle(i,j,77)%8),(i*16,j*16))
    for i in (15,16,17,18):
        for j in (28,29):
            pic.paste(surface("trail",speckle(i,j,311)%8),(i*16,j*16))
    d.line((254,506,254,527),fill="#bc874e",width=3)
    d.line((305,506,305,527),fill="#bc874e",width=3)
    for u in (253,304):
        for v in (503,525):
            board(d,u-2,v,u+4,v+7)
            d.line((u-1,v+2,u+2,v+2),fill="#ffeca7")
    # Pairs of lavender rows stop short of the front fence.
    for j in range(9):
        v=534+j*14
        for k in range(11):
            u=112+13*k
            if 143<=u<=207 and 547<=v<=631:continue
            n=speckle(k,j,808)
            pic.alpha_composite(floret(1 if n%8 else 3,n%4),(u,v-4))
    for i in range(7,16):
        piece=rail("fence",10 if i not in (7,15) else 2 if i==7 else 8,i%6)
        pic.alpha_composite(piece,(i*16,656))
    for i in (7,9,12,15):
        if i!=9:pic.alpha_composite(floret(2 if i%2 else 0,1),(i*16,672))
    # The old recess beside the east field is a real drying rack.
    for j in range(33,39):
        for i in range(19,27):
            pic.paste(surface("lawn",speckle(i,j)%8),(i*16,j*16))
            if j in (36,37,38) and i in (19,25,26) and (j+i)%3:
                pic.alpha_composite(floret(3,1),(i*16,j*16))
    board(d,335,555,416,574)
    for x in range(338,411,8):
        n=speckle(x,319)
        for k in range(4):
            u=x+k*2;v=540+n%3+k
            d.line((u+1,v+18,u-1,v),fill="#d5a348",width=2)
            d.line((u,v+15,u-3,v+3),fill="#f0d967")
            d.line((u,v+4,u+3,v+1),fill="#f7e08b")
        d.line((x-1,556,x+6,556),fill="#925134",width=2)
    for i in range(21,26):
        u=i*16+8
        board(d,u-2,550,u+2,575)
        d.line((u,552,u,572),fill="#f0c575")
    board(d,334,558,417,562)
    # The stone tower has a shuttered grain chute and a drying gallery.
    u=184
    d.ellipse((142,627,229,646),fill="#315c57")
    d.ellipse((149,622,221,642),fill="#484248")
    for j in range(80):
        r=20+j//6;v=558+j
        d.line((u-r,v,u+r,v),fill="#66403d")
        for left,right,c in ((-r+2,-r+7,"#d09a70"),(-r+8,r-11,"#f7d59d"),(r-10,r-4,"#c48a63"),(r-3,r-2,"#995b48")):
            d.line((u+left,v,u+right,v),fill=c)
        if j%6==5:d.line((u-r+2,v,u+r-2,v),fill="#dda672")
        if j%6 in (0,1):
            for a in range(u-r+6,u+r-6,13):d.point((a+j%3,v),fill="#edc08f")
    for v in (583,631):board(d,149 if v>610 else 156,v,219 if v>610 else 212,v+5)
    for i in (-1,1):
        x=u+i*21
        glass(d,x-5,605,11,14,lit=True)
        board(d,x-7,618,x+7,621)
        lamp(d,u+i*14,625)
    board(d,152,591,216,597)
    for x in (157,211):d.line((x,597,x+(8 if x<180 else -8),605),fill="#885143",width=3)
    board(d,174,611,194,636)
    for x in (177,181,185,189):d.line((x,613,x,634),fill="#d38d51")
    d.line((176,633,191,615),fill="#75402f",width=3)
    d.rectangle((181,623,187,627),fill="#f3bf72",outline="#704139")
    for x in range(154,216,6):
        d.line((x,582,x,593),fill="#733b32",width=2)
        d.line((x,582,x,591),fill="#f3c08c")
    board(d,150,580,218,584)
    # Slates with a narrow brass ridge and weather vane, clear of the blades.
    for j in range(34):
        y=531+j;r=4+round(28*sin(pi*j/66))
        d.line((u-r,y,u+r,y),fill="#312f4b")
        for l,r2,c in [(-r+2,r-2,"#485a7c"),(-r+3,r//2,"#6a8d9c"),(-r+5,-r//3,"#96b2ae")]:
            if l<=r2:d.line((u+l,y,u+r2,y),fill=c)
        if j%5==4:d.line((u-r+1,y,u+r-1,y),fill="#3e475e")
    board(d,151,562,217,567)
    d.line((u,513,u,533),fill="#68463e",width=3)
    d.line((u,514,u,531),fill="#edb85b")
    d.polygon([(u+1,515),(u+14,519),(u+1,523)],fill="#d46347",outline="#6c373c")
    d.ellipse((180,526,188,534),fill="#f0be63",outline="#47394c")


def fill(pic,k,a,b,c,d):
    for j in range(b,d+1):
        for i in range(a,c+1):
            pic.paste(surface(k,speckle(i,j,973)%8),(16*i,j*16))


def headland(pic):
    soften(pic)
    stepping_stones(pic)


def soften(pic,amount=1.):
    # Only small parts of the sand edge spill into the grass. Unbroken
    # paths to the pier, the laboratory steps and the two exits survive.
    from scipy.ndimage import distance_transform_edt as span
    code=color_codes(pic)
    sand=np.isin(code,[0xdecd83,0xd5b46a,0xeee6a4,0xcebd73])
    bank=span(sand)
    y,x=np.indices(bank.shape)
    rim=4.5+4.*np.sin(x*.08+y*.05)+2.4*np.sin(x*.23-y*.14)+np.cos(y*.35)
    edge=sand&(bank<=rim*amount)&(span(~np.isin(code,[0x73c5a4,0xa4d5c5,0x459876,0x41b483,0x99d78d]))<=9)
    edge[:50,:]=False
    mat=Image.new("RGB",pic.size)
    fill(mat,"lawn",0,0,pic.width//16-1,pic.height//16-1)
    pic.paste(mat,(0,0),Image.fromarray(edge))
    d=ImageDraw.Draw(pic)
    for j,i in zip(*(edge&((((x*53+y*17)%13)==3)|((x+y*2)%43==2))).nonzero()):
        d.line((i,j,i-1,j-2),fill="#54a876")
        d.point((i,j-2),fill="#9de484")


def stepping_stones(pic):
    d=ImageDraw.Draw(pic)
    # The narrow home branch has three half-worn flagstones.
    for i,j in ((231,211),(227,219),(238,216),(139,359),(134,368),(314,359),(311,369),(143,90),(155,88),(158,96)):
        d.rounded_rectangle((i-4,j-2,i+5,j+3),2,fill="#e5d7aa",outline="#bc995c")
        d.line((i-2,j-1,i+3,j-1),fill="#fff2c3")
    for i,j,n in ((94,151,2),(112,135,3),(201,262,0),(318,142,3),(338,248,0),(108,379,1),(325,364,0)):
        pic.alpha_composite(floret(n,(i+j)%3),(i,j))


def inlay(d,u,v,r,col):
    for a,tone in ((r,"#766565"),(r-1,"#fff3cc"),(r-3,col)):
        d.polygon([(u-a,v),(u,v+a),(u+a,v),(u,v-a)],fill=tone)
    d.point((u-1,v-1),fill="#ffe9ba")


def curb(d,x1,x2,y,openings,accent="#d8a357"):
    # A flush channel next to the pedestrian lane, with gaps for doors.
    for i in range(x1,x2+1):
        if any(l<=i<=r for l,r in openings):continue
        u=i*16
        d.rectangle((u,y,u+15,y+4),fill="#7e7273")
        d.rectangle((u+1,y,u+14,y+3),fill=accent)
        d.line((u+1,y,u+14,y),fill="#fff2c3")
        if i%4==2:d.line((u+3,y+2,u+5,y+2),fill="#fff2c3")


def academy(pic):
    d=ImageDraw.Draw(pic)
    for y,gaps in [(195,[(37,39),(44,46),(51,53)]),(252,[(35,37),(43,47),(50,52)])]:
        curb(d,31,57,y,gaps)
    for u in (38*16+8,52*16+8):
        for v in (187,261):
            for i in range(-2,3):
                a=u+7*i
                d.rectangle((a-1,v-7,a+2,v+5),fill="#d5c49f",outline="#9a917b")
                d.line((a,v-7,a,v+5),fill="#fff2ce",width=2)
    for j in (201,247):
        for i in (34,41,49,55):inlay(d,i*16+8,j,5,"#4e8f94")
    for x,y in ((33,18),(34,24),(56,24),(45,26)):
        pic.alpha_composite(floret(1+(x+y)%3,1),(16*x+2,y*16))


def sidings(pic):
    d=ImageDraw.Draw(pic)
    # A shallow red brick gutter reflects the warehouses and runs level
    # along the platform. Leave crossings in front of each north lane.
    curb(d,10,58,365,[(25,27),(28,30),(40,42),(45,47),(52,54)],"#cd886a")
    curb(d,10,57,395,[(15,17),(25,27),(41,44),(54,56)],"#bba079")
    for x in (16,26,42,55):
        for u in range(16*x-17,16*x+21,6):
            d.line((u,396,u+2,402),fill="#f5dfaf",width=2)
    for u in (18,23,33,38,48,53):
        inlay(d,u*16+8,376,5,"#ac7860")
    # Windflowers amongst gravel above the sleepers.
    for x in (11,19,29,31,47,50,58):
        for i in (0,3,4,8,14):
            u=16*x+i
            d.line((u,414,u-1,412-i%4),fill="#5e8460")
            if i%4==0:d.line((u-1,411-i%4,u,411-i%4),fill="#ffdc75")


def port(pic):
    # Retain the western loading frame, the guard rail, the industrial
    # crane and the clinic steps. The old wall shadow bisected the apron.
    fill(pic,"quay",14,4,22,8)
    # Preserve the rope bollards where the west canal joins the wharf.
    for j in (8,9):
        pic.paste(surface("quay",j%8),(13*16,j*16))
    fill(pic,"pavers",14,9,22,9)
    fill(pic,"pavers",14,3,22,3)
    d=ImageDraw.Draw(pic)
    curb(d,14,22,155,[(17,20)],"#eeb354")
    for j in (163,173):
        for u in (310,346):d.line((u,j,u+3,j+1),fill="#fce29a",width=2)
    for x in (18,20,36):
        y=9 if x!=36 else 28
        u=x*16+8;v=y*16+7
        for dx in (-4,0,4):d.line((u+dx-1,v-4,u+dx-1,v+4),fill="#f9efd0",width=2)
    for i in range(8):
        u=302+6*i
        d.line((u,206,u+2,202),fill="#e2aa4e",width=2)


def courtyard(pic,p):
    from .studio import star
    from .windbreaks import shape
    # Replant the two raised gardens. Use a colour mask for the exposed
    # turf so neither the railings nor the entrance arch are flattened.
    mosaic=Image.new("RGBA",pic.size)
    fill(mosaic,"lawn",0,48,63,63)
    from .tiles import sprite
    uri,u,v=p.art["scene"]
    lower=Image.new("RGBA",(1024,256))
    lower.alpha_composite(sprite(uri),(u,v-768))
    lower.alpha_composite(pic.crop((0,768,1024,1024)))
    ids=color_codes(lower)
    ground=np.isin(ids,[0xb4ff83,0xb6fb75,0x89d57c,0xb7e4a0,0x76ca65])
    pic.paste(mosaic.crop((0,768,1024,1024)),(0,768),Image.fromarray(ground))
    for x1,x2 in ((8,27),(35,55)):
        fill(pic,"lawn",x1,54,x2,58)
    for x1,x2 in ((14,26),(36,49)):
        fill(pic,"lawn",x1,52,x2,53)
    d=ImageDraw.Draw(pic)
    for root in (240,768):
        # Five gold and red flower tips per side echo the theatre paving.
        for i in range(2):
            x=root+i*119-39
            y=906-i*19
            d.ellipse((x-42,y-31,x+41,y+34),fill="#62976c",outline="#4b7659",width=2)
            d.ellipse((x-39,y-31,x+39,y+29),fill="#6db07b",outline="#f1e7a8",width=2)
            for a in range(10):
                rad=24 if a%2==0 else 13
                u=round(x+rad*sin(pi*a/5))
                v=round(y-rad*cos(pi*a/5))
                pic.alpha_composite(floret(2 if a%2 else 3,a%4),(u-8,v-8))
            star(d,x,y,10,"#ffe091","#895c45")
        for j in range(3):
            for u in (root-122+j*29,root+108+j*28):
                if not 50<u<975 or 420<u<584:continue
                pic.alpha_composite(shape(("linden","beech","alder")[j],j%2,32,42-j*3),(u-16,928+speckle(u,j)%11))
    for j in (0,1):
        for x in (378,624):
            for i in range(5):
                u=x+i*11+(j%2)*5;v=845+94*j+round(sin(i*1.4)*3)
                pic.alpha_composite(floret(0 if i%3 else 3,i%4),(u,v))
    for u in (434,576):
        for y in (862,908,950):
            d.ellipse((u-7,y-3,u+8,y+3),fill="#447163")
            d.rectangle((u-3,y-19,u+3,y),fill="#3c4c5c")
            d.line((u-1,y-17,u-1,y-2),fill="#f1c668")
            lamp(d,u,y-19)
    # Fit a film strip around the jewel at the gate.
    for u in (470,522):
        d.rectangle((u,725,u+13,760),fill="#534759",outline="#ffc768")
        for j in range(727,757,6):
            for v in (u+2,u+10):d.rectangle((v,j,v+1,j+3),fill="#ffe4ac")
        d.rectangle((u+5,728,u+7,757),fill="#b74c41")
    star(d,503,739,16,"#ffdf85","#9f5e36")
