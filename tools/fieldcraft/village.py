"""Landmarks along the northern snow road."""
from math import sin,cos,tau
from PIL import Image, ImageDraw
from .street_details import board,IRON,BRASS,SEA,FLINT,REED,BERRY
from .furniture import PREFIX


def equestrian(crowned):
    """A carved horse in profile on a two-course stone base."""
    im,d=board(50,61)
    stone=("#343a50","#536276","#7b939b","#b5c6bd","#eff3dd")
    jade=("#263c4e","#2e5261","#4d7879","#83a296","#bad6ae")
    d.ellipse((1,51,48,60),fill=(19,31,58,105))
    for y,l,h in ((53,2,5),(46,6,7),(42,4,5)):
        d.rectangle((l,y,49-l,y+h),fill=stone[1],outline=stone[0])
        d.rectangle((l+1,y+1,46-l,y+h-1),fill=stone[2])
        d.line((l+2,y+1,46-l,y+1),fill=stone[4])
        d.line((l+2,y+2,l+2,y+h-1),fill=stone[3])
        for x in range(l+7,49-l,13):d.line((x,y+2,x,y+h-1),fill=stone[1])
    d.rectangle((15,47,34,53),fill=BRASS[2],outline=BRASS[0])
    d.line((16,48,33,48),fill=BRASS[4])
    for x in (17,20,23,27,30):d.line((x,50,x+1,50),fill=BRASS[0])
    # Legs, banner tail, haunch, chest and turned neck are separate layers.
    def poly(points,index):
        d.polygon(points,fill=jade[index],outline=jade[0])
    poly([(13,29),(17,29),(16,33),(9,34),(7,40),(4,40),(6,31)],1)
    poly([(27,28),(32,29),(32,32),(38,41),(33,42),(27,34)],1)
    poly([(31,22),(42,22),(46,28),(45,34),(48,37),(44,38),(40,35),(38,29),(33,29)],1)
    d.line((36,23,41,24,44,29,43,33),fill=jade[3],width=2)
    d.line((40,28,42,34,45,36),fill=jade[2])
    poly([(17,20),(25,23),(32,22),(37,25),(37,30),(33,34),(30,42),(24,42),
          (26,39),(29,32),(21,32),(19,35),(21,42),(15,42),(14,34),(12,28)],2)
    d.line((16,32,17,39),fill=jade[3],width=2)
    d.line((32,25,35,27,34,30,30,32,27,39),fill=jade[3],width=2)
    d.line((13,29,16,32,20,30,26,31,29,29),fill=jade[1],width=2)
    poly([(9,17),(10,12),(13,15),(17,13),(21,16),(23,22),(26,24),(22,29),
          (18,26),(14,30),(11,28),(12,21),(9,24),(4,23),(4,20)],2)
    poly([(15,14),(20,14),(25,20),(26,24),(23,23),(23,26),(18,22)],1)
    d.line((10,17,6,21,9,21,13,18,13,25,16,27),fill=jade[3])
    d.line((16,15,19,15,23,20),fill=jade[4])
    d.line((15,21,13,26,16,29),fill=jade[1])
    d.line((17,18,21,20),fill=jade[2])
    d.point((11,18),fill=IRON)
    d.point((10,18),fill=BRASS[4])
    d.line((6,22,7,22),fill=jade[0])
    d.line((13,24,17,25,21,22),fill=BRASS[2],width=2)
    d.rectangle((22,22,31,27),fill=BERRY[1],outline=BERRY[0])
    d.line((23,23,30,23),fill=BRASS[3])
    d.line((24,25,26,27,29,25),fill=BRASS[4])
    d.rectangle((19,18,33,21),fill=jade[1],outline=jade[0])
    d.line((20,19,32,19),fill=jade[3])
    if crowned:
        d.polygon([(16,6),(23,11),(26,3),(30,11),(36,6),(33,18),(19,18)],
                  fill=BRASS[2],outline=BRASS[0])
        d.line((18,9,23,13,26,6,30,13,34,9),fill=BRASS[4])
        d.line((19,15,33,15),fill=BRASS[1],width=2)
        d.line((20,17,32,17),fill=BRASS[4])
        d.polygon([(26,10),(29,14),(26,17),(23,14)],fill=SEA[3],outline=SEA[0])
        d.point((26,12),fill=SEA[4])
        for x,y in ((16,6),(26,3),(36,6)):
            d.ellipse((x-2,y-2,x+2,y+2),fill=BRASS[3],outline=BRASS[0])
            d.point((x-1,y-1),fill=BRASS[4])
    else:
        for x in (22,29):d.rectangle((x,16,x+1,18),fill=jade[0])
        d.line((25,18,28,18),fill=stone[4],width=2)
    return im


def frost_flower(im):
    d=ImageDraw.Draw(im)
    a,b=17*16+8,13*16+4
    for r,c in ((33,"#78879a"),(30,"#e3edec"),(26,"#a4b1b7"),(24,"#e3edec")):
        d.ellipse((a-r,b-r,a+r,b+r),fill=c)
    for i in range(6):
        def pt(x,y):
            u=tau*i/6
            return (a+round(x*cos(u)-y*sin(u)),b+round(x*sin(u)+y*cos(u)))
        for w,c in ((4,"#90a8b4"),(2,"#678397")):
            for v in (-1,1):d.line((pt(0,0),pt(0,20),pt(0,10),pt(v*6,15)),fill=c,width=w)
        x,y=pt(0,28)
        d.ellipse((x-1,y-1,x+1,y+1),fill="#7092ad")
    d.ellipse((a-5,b-5,a+5,b+5),fill="#d6ae72",outline="#926251")
    d.ellipse((a-2,b-2,a+2,b+2),fill="#ffedc4")


def old_square(p):
    from .plan import raw_prop
    # North of the court, split into two aisles around the monument.
    p.lane(2,(18,5),(20,5),(20,12))
    p.square("pavers",(14,8,20,15))
    for x in (15,19):p.install(raw_prop("streetlamp",x,9))
    paths=[PREFIX+"village/"+name+".png" for name in ("horse","crowned")]
    for i,key in enumerate(paths):p.sheets[key]=equestrian(i)
    p.props.append([paths[0],17,9,[25,61]])
    p.cover.update((x,y) for x in range(16,19) for y in range(7,10))
    p.hard.update((x,9) for x in range(16,19))
    p.data["hoenn_art"].pop("crown_plinth",None)
    p.data["hoenn_art"]["story_scenery"]=["dlc_king",*paths]
    p.notice(17,9,"风雪磨平了马背上的鞍座。两枚短木榫之间还留着王冠的压痕。")
    p.objects[-1].update(reading=True,king_plinth=True)
    p.points((17,10),(17,11))
    p.feature(frost_flower)



def cliff(opened):
    from .waymarks import band,SAND,STONE,VERDIGRIS,glint
    im,d=board(110,66)
    ink,umber,clay,ochre,bone=SAND
    d.ellipse((1,54,108,65),fill=(42,30,40,100))
    d.rectangle((0,4,109,60),fill=ink)
    for j in range(7):
        for x in range(1-9*(j%2),108,18):band(d,x,5+8*j,x+18,13+8*j,SAND)
    for x in (1,98):
        band(d,x,7,x+10,55,STONE)
        for i in (15,27,39,51):glint(d,x+5,i,BRASS)
        band(d,x-1,55,x+11,62,STONE)
    band(d,1,2,108,8,STONE)
    for x in range(14,97,8):d.line((x-3,6,x,3,x+3,6),fill=bone,width=2)
    d.rectangle((12,9,97,56),fill=ink)
    if not opened:
        d.rectangle((13,10,96,55),fill=umber)
        for y in range(10,56,8):
            d.line((13,y,96,y),fill="#7e4840")
            for x in range(15+(y//8)%2*9,93,18):d.line((x,y+1,x,y+7),fill="#7b463e")
        for x in range(15,96,6):
            for y in (12,52):d.line((x,y,x+2,y+2,x+4,y),fill=ochre)
        # Inlaid ochre spiral flanked by a sun and a falling star.
        for r,c in ((17,ochre),(15,umber),(12,clay),(10,umber)):
            d.ellipse((54-r,32-r,54+r,32+r),fill=c)
        for i in range(8):
            u=tau*i/8
            d.line((54+round(13*cos(u)),32+round(13*sin(u)),54+round(16*cos(u)),32+round(16*sin(u))),fill=bone,width=2)
        d.line((48,38,57,38,60,35,60,28,51,27,49,30,49,33,55,33,55,30),fill=bone,width=2)
        for x in (26,82):
            d.polygon([(x,17),(x+4,25),(x+10,29),(x+4,33),(x,41),(x-4,33),(x-10,29),(x-4,25)],
                      fill=clay,outline=bone)
            glint(d,x,29,BRASS)
            d.line((x-9,47,x-4,43,x+3,46,x+9,43),fill=ochre,width=2)
        for pts in [(15,15,23,20,22,24),(95,51,86,48,85,44),(44,10,47,15,43,20)]:
            d.line(pts,fill=ink)
    else:
        for x in (23,42,67,86):
            d.ellipse((x-10,12,x+10,31),fill="#584352",outline="#292334")
            d.rectangle((x-10,23,x+10,54),fill="#584352")
            d.line((x-10,25,x-10,51),fill="#302636")
        m=VERDIGRIS
        for x in (42,67):
            d.ellipse((x-4,16,x+4,26),fill=m[2],outline=m[0])
            d.polygon([(x-4,23),(x-8,27),(x-6,36),(x-8,49),(x+7,49),(x+5,36),(x+8,27),(x+3,23)],
                      fill=m[2],outline=m[0])
            d.line((x-2,18,x-2,22,x,23),fill=m[4],width=2)
            d.line((x-7,27,x,33,x+6,26),fill=m[4])
            d.line((x-4,33,x-5,46),fill=m[3],width=2)
            d.line((x-1,33,x-1,47),fill=m[1],width=2)
            d.line((x+3,33,x+5,47),fill=m[1],width=3)
            d.line((x-6,35,x+6,35),fill=BRASS[2])
            d.line((x-5,20,x-5,15,x,18,x+5,15,x+4,20,x-5,20),fill=BRASS[3])
        for x,s in ((22,1),(87,-1)):
            d.polygon([(x-7,47),(x-5,36),(x-8,27),(x-2,30),(x+7,26),(x+6,37),(x+7,48)],
                      fill=m[2],outline=m[0])
            d.line((x-5,30,x-2,35,x+2,35,x+5,30),fill=m[4])
            for v in (-3,3):d.point((x+v,32),fill=IRON)
            d.line((x-3,38,x-4,46),fill=m[3],width=2)
            d.line((x,39,x,47),fill=m[1],width=2)
            if s==1:
                d.line((x-6,39,x+8,33),fill=m[4],width=2)
                d.line((x-6,35,x-3,41),fill=BRASS[3],width=2)
            else:
                d.polygon([(x-6,36),(x+4,36),(x+3,42),(x-1,46),(x-5,42)],
                           fill=m[1],outline=BRASS[3])
        band(d,13,50,96,55,m)
        for i in range(14):
            x=14+6*i;y=52+(i*5)%6
            d.polygon([(x-3,y+2),(x,y-i%4),(x+5,y-1),(x+6,y+3)],fill=clay,outline=ink)
            d.point((x,y),fill=bone)
    band(d,0,58,109,63,STONE)
    band(d,42,56,67,64,BRASS)
    for x in range(45,65,4):d.line((x,59,x+1,61),fill=ink)
    return im


def mural(p):
    from .plan import raw_prop,cells
    p.box("sandstone",(19,10,25,10))
    p.hard.update(cells(19,10,25,10))
    for x in (19,25):p.install(raw_prop("column",x,11))
    paths=[PREFIX+"village/"+name+".png" for name in ("mural","heroes")]
    for i,key in enumerate(paths):p.sheets[key]=cliff(i)
    p.props.append([paths[0],22,10,[55,66]])
    p.cover.update((x,y) for x in range(19,26) for y in range(7,11))
    p.notice(22,10,"砂岩上的星星朝圆盘落去。靠近边缘的地方裂开了几道细缝。")
    p.objects[-1].update(reading=True,stow_tablet=True)
    p.data["hoenn_art"]["story_scenery"]=["g_mural",*paths]
    p.points((22,11),(22,12))


def lantern_walk(p):
    from .plan import raw_prop
    # A continuous two-wide walk circles the water lilies and reconnects
    # with the clinic. Preserve an open slip on the inner east bank.
    p.square("plank",(24,22,30,23),(29,23,30,30),(19,29,30,30),(19,27,20,28))
    p.road[23:25,18:20]="mist"
    p.square("plank",(20,23,24,23))
    p.box("water",(22,25,28,28),(17,31,22,34),(32,20,34,34))
    p.square("mist",(18,26,20,26),(18,27,18,28))

    p.box("plank",(22,31,30,31),(31,21,31,31),(20,24,23,24),(25,24,28,24))
    p.rail("piling",(22,31),(31,31),(31,21))
    p.box("plank",(20,24,28,24))
    p.rail("piling",(20,24),(28,24))
    p.box("plank",(19,31,21,31),(29,21,30,21))
    p.rail("piling",(19,31),(21,31))
    p.rail("piling",(29,21),(30,21))
    p.points(*((29,y) for y in range(22,31)))
    p.points(*((x,29) for x in range(20,30)))
    for x,y in ((31,22),(31,29),(22,31),(25,24)):
        p.install(raw_prop("streetlamp",x,y))
    p.prop("bench",(27,30))
    from .details import reflection
    for x,y in ((25,25),(22,32),(31,32)):reflection(p,x,y)
    p.visitor(30,25,"守灯人","old_man","有两盏灯特别矮？那是蘑菇。天一黑，它们的光也映在水里了。","left")
