"""Distant roofs close the northern skyline above the tower. The
riverside ride stands on its own landing, south of the railway line.
"""
from PIL import Image,ImageDraw
from .boroughs import PREFIX,EDGE,GOLD,IVORY


def skyline(w):
    sky=Image.new("RGBA",(w,96))
    d=ImageDraw.Draw(sky)
    for y,c in enumerate(("#70b8da","#87cce2","#a0deed","#b7ebf1","#c9eee9","#dcefe7")):
        d.rectangle((0,y*9,w,95),fill=c)
    for x,y in ((8,15),(48,29),(103,12),(214,27),(292,7),(341,25),(482,17),(577,20)):
        for i,r in ((0,7),(13,12),(26,8),(39,4)):
            d.ellipse((x+i-r,y-r//2,x+i+r,y+r),fill="#fffced")
        d.rectangle((x-9,y+6,x+46,y+13),fill="#c9edf0")
    for x in range(0,w,9):
        y=32+(x*7%29)
        d.rectangle((x,y,x+9,91),fill="#91c0cc")
        if x%3==0:d.line((x+3,y-8,x+3,y),fill="#91c0cc")
    # Pale dormers on the other bank. Windows use the short dimension
    # of a street window, leaving the full-value palette for foreground.
    for i,x in enumerate(range(-5,w,24)):
        y=(61,54,57,47,61,54,49)[i%7]
        e="#637d9a"
        d.rectangle((x+14,y-10,x+17,y+4),fill="#ce9b89",outline=e)
        d.rectangle((x,y+4,x+24,92),fill=("#c69285","#e7bd96","#d0aa9c")[i%3],outline=e)
        d.polygon(((x-1,y+6),(x+4,y-4),(x+20,y-4),(x+24,y+6)),fill=("#5b8196","#826a87")[i%2],outline=e)
        d.line((x+4,y-3,x+20,y-3),fill="#bad2d4")
        for dx in (4,10,16):
            for v in range(y+10,80,8):
                d.rectangle((x+dx,v,x+dx+3,v+5),fill=e)
                d.line((x+dx+1,v+2,x+dx+2,v+2),fill="#f5dba6")
                d.line((x+dx-1,v+5,x+dx+4,v+5),fill="#ebcfaf")
    d.rectangle((0,80,w,95),fill="#668997")
    for x in range(0,w,10):
        y=76-(x*7%9)
        d.ellipse((x-3,y,x+14,y+17),fill="#477e75",outline="#446775")
        d.ellipse((x,y+2,x+10,y+8),fill="#69a375")
    d.rectangle((0,89,w,95),fill="#50905f")
    d.rectangle((416,84,463,95),fill="#5388b0")
    for x in (412,463):
        d.rectangle((x,83,x+4,95),fill="#8c97aa",outline="#49597a")
    for y in (69,73,79,82,84):
        d.line((395,y,480,y),fill="#515c75" if y in (69,79,84) else "#bb9985",width=2)
    for x in range(395,482,5):d.line((x,70,x,78),fill="#515c75")
    for x in (399,409,468,478):d.rectangle((x,81,x+6,96),fill="#636878",outline="#485069")
    return sky


def trestle(im):
    d=ImageDraw.Draw(im)
    x,y=536,420
    d.ellipse((x-26,467,x+26,478),fill="#828392")
    for side in (-1,1):
        for dx in (0,5):
            for width,c in ((6,EDGE),(4,"#9d5671"),(2,"#ffe4ae")):
                d.line((x,y,x+side*(20-dx),473),fill=c,width=width)
        d.rectangle((x+side*19-5,469,x+side*19+5,477),fill="#6e5768",outline=EDGE)
        d.line((x+side*19-4,471,x+side*19+4,471),fill=GOLD,width=2)
    for i,c in enumerate((EDGE,"#864d65",GOLD,IVORY,EDGE)):
        d.line((x-22,475+i,x+22,475+i),fill=c)
    for i in (-11,11):
        d.rectangle((x+i-2,467,x+i+2,478),fill="#c26758",outline=EDGE)
        d.ellipse((x+i-2,466,x+i+2,470),fill=GOLD,outline=EDGE)


def fit(p):
    art=p.data["hoenn_art"]
    telephone(p)
    top=PREFIX+"city/far_bank.png"
    p.sheets[top]=skyline(p.w*16)
    art["street_pages"]=[[top,0,-96]]
    art["camera_bounds"]=[0,-96,p.w*16,p.h*16]
    frames=[f"res://assets/street_layers/architecture/fount_rose_{i}.png" for i in range(8)]
    p.prop(frames[0],(24,11),size=(3,2))
    art["prop_cycles"]={frames[0]:frames}
    art["funfair"]="wheel"
    art["wheel_mount"]=[536,420,0.58]
    art["wheel_panorama"]=[315,240,0.82]
    p.box("lawn",(29,24,37,33))
    p.square("quay",(30,23,31,23))
    p.square("promenade",(30,24,31,32),(32,28,35,32))
    p.bed("rose",(32,24,35,24),(36,31,37,33))
    p.rail("iron",(29,25),(29,33))
    p.rail("hedge",(30,33),(35,33))
    p.rail("hedge",(32,27),(35,27))
    p.rail("hedge",(35,28),(35,29))
    p.prop("streetlamp",(29,24),(36,24),(36,31))
    p.prop("bench",(33,32))
    p.bed("iris",(37,25,37,26),(36,28,37,28))
    p.feature(trestle)
    p.hard.update((x,y) for x in range(32,35) for y in (28,29))
    p.notice(33,29,"乘坐摩天轮，俯瞰宫门市。")
    p.objects[-1].update(reading=True,wheel_stop=True)
    p.visitor(32,31,"摩天轮管理员","man","站到两盏黄灯中间，面朝摩天轮，就能上车。转到顶上，往西看就是大桥。","up")
    p.points((33,30),(33,31))
    p.points(*((x,y) for x in (30,31) for y in range(20,32)))


def telephone(p):
    # Match the red-and-cream icon on the hotel concierge's directions.
    x,y=9,14
    im=Image.new("RGBA",(20,37))
    d=ImageDraw.Draw(im)
    d.rectangle((2,8,17,36),fill="#b63d42",outline=EDGE)
    d.rectangle((4,13,15,33),fill="#486883",outline="#713541")
    d.rectangle((5,14,14,25),fill="#93d4e2")
    d.line((5,20,11,14),fill="#c9eff0",width=2)
    for i in (18,22,26,30):d.line((4,i,15,i),fill="#b34742")
    d.line((10,13,10,32),fill="#b34742")
    d.line((3,13,3,32),fill="#ff986d")
    d.line((14,24,14,27),fill=GOLD)
    d.polygon(((0,9),(3,4),(6,2),(13,2),(16,4),(19,9)),fill="#e45c4e",outline=EDGE)
    d.rectangle((1,6,18,12),fill=IVORY,outline="#803746")
    d.line((6,10,6,8,13,8,13,10),fill=EDGE,width=2)
    d.line((3,4,15,4),fill="#ffac6c")
    d.line((2,35,17,35),fill="#803746")
    path=PREFIX+"city/phone.png"
    p.sheets[path]=im
    p.props.append([path,x,y,[10,37]])
    p.hard.add((x,y))
    p.cover.update({(x,y-1),(x,y)})
    p.notice(x,y,"宫门市交通问询台。沿广场向东，过桥右转就是车站。单轨列车在站内换乘。")
    p.objects[-1].update(reading=True,city_phone=True)
