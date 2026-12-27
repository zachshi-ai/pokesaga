"""Two mountain towns: public stairs, archaeological terraces, one-way lips."""
import numpy as np
from scipy import ndimage
from PIL import ImageDraw
from .tiles import surface,speckle
from .porches import route_marker,stones
from .bungalows import POST,EDGE,SILL,IVORY,GOLD,hip,gable,ROOFS
from .spires import band,stone
from .civic import portal
from . import marina


def staircase(d,l,t,r,b,east=False):
    # Mark the going of each flight *across* the direction of travel.
    lo,hi="#687171","#e7dec3"
    d.rectangle((l,t,r,b),fill=lo)
    if east:
        for i in range(l+1,r-2,5):
            d.line((i,t,i,b),fill=hi)
            d.line((i+1,t,i+1,b),fill="#aeaea0",width=2)
        for v in (t,b-3):band(d,l,v,r,ROOFS["rye"],4)
    else:
        for v in range(t+1,b-2,5):
            d.line((l,v,r,v),fill=hi)
            d.line((l,v+1,r,v+1),fill="#b9b194",width=2)
        for u in (l,r-3):
            d.rectangle((u,t,u+3,b),fill=SILL,outline=POST)
            for v in (t,b-5):d.rectangle((u-1,v,u+4,v+5),fill=IVORY,outline=POST)


def votive(d,x,y):
    d.ellipse((x-7,y-3,x+6,y),fill="#6d7760")
    d.rectangle((x-3,y-16,x+3,y-3),fill="#9eab9e",outline=EDGE)
    d.rectangle((x-6,y-5,x+6,y-1),fill="#abafa6",outline=EDGE)
    d.rectangle((x-6,y-19,x+5,y-10),fill=GOLD,outline=EDGE)
    for i in (-3,1):d.line((x+i,y-18,x+i,y-11),fill=IVORY,width=2)
    d.polygon([(x-8,y-18),(x-1,y-25),(x+7,y-18),(x+6,y-16),(x-7,y-16)],
              fill="#648380",outline=EDGE)
    d.line((x-3,y-22,x,y-24,x+3,y-22),fill="#d5d6b5")
    d.rectangle((x-1,y-28,x+1,y-24),fill=POST)


def shrine(im):
    # A closed offering box is distinct from the real cave entrance above.
    d=ImageDraw.Draw(im)
    for j in range(3):
        v=268-4*j
        d.rectangle((224+j*2,v,271-j*2,v+4),fill="#aca893",outline=EDGE)
        d.line((226+j*2,v+1,268-j*2,v+1),fill=IVORY)
    for u in (229,263):
        d.rectangle((u,233,u+4,259),fill="#ac5251",outline="#723c43")
        d.line((u+1,234,u+1,256),fill=GOLD)
    d.rectangle((234,234,262,252),fill="#7b4244",outline=EDGE)
    d.rectangle((235,247,260,259),fill="#91604b",outline=EDGE)
    for i in range(237,260,4):d.line((i,248,i,251),fill=IVORY)
    d.line((235,253,260,253),fill=SILL,width=2)
    d.rectangle((244,255,251,258),fill=GOLD,outline=POST)
    hip(im,221,216,274,232,ROOFS["rust"])
    gable(im,248,229,18,ROOFS["rust"],height=20)
    for x in (239,248,257):
        d.polygon([(x,238),(x+2,241),(x,245),(x-2,241)],fill=IVORY)
    d.line((229,237,248,240,267,237),fill=SILL,width=2)


def sanctuary(p):
    p.retire_sheet("bf9ac02a")
    p.paving((0,0,31,31))
    p.land[p.fixed]="bank"
    p.box("lawn",(1,1,4,4),(12,1,18,4),(24,1,27,4),
          (5,22,8,26),(22,22,26,26),(13,14,17,17))
    p.box("moss",(14,14,16,17))
    p.box("marl",(11,8,19,9))
    p.box("lawn",(11,13,12,14),(18,13,19,14),(10,19,11,20),(19,19,20,20))
    p.hedge("hedge",(5,10,5,14),(25,10,25,14),(5,18,5,22),(25,18,25,22))
    p.hedge("fence",(5,15,5,17),(25,15,25,17))
    p.hedge("fence",(7,22,10,22),(20,22,23,22))
    # Do not paint false links to the upper ring. The two narrow stairs
    # connect the inner paths to alcoves behind the retaining wall.
    p.square("trail",(0,15,4,17),(2,5,3,25),(2,5,26,6),
             (25,5,26,14),(26,14,27,28),(27,17,31,19),
             (16,25,17,29),(3,28,7,29),(4,29,17,30),(16,27,27,28),
             (3,25,4,28),(6,27,7,28),(15,4,16,5),(19,1,19,5),(19,1,22,2))
    p.square("trail",(14,9,16,13),(11,13,19,13),(10,14,11,18),
             (19,14,20,18),(6,15,11,17),(19,15,24,17),(11,18,19,19),
             (14,20,16,26),(11,10,19,10),(14,14,16,17),(21,21,24,21),
             (6,11,6,21),(7,11,9,11),(24,11,24,21))
    p.square("quartz",(13,10,17,11),(13,22,17,24),(13,18,17,19))
    p.square("pavers",(6,15,7,17),(23,15,24,17))
    p.doors((2,3),(15,3),(25,3),(6,26),(24,26))
    p.bed("mix",(1,8,1,10),(7,7,8,7),(22,7,24,8),(4,27,5,28),
          (9,13,10,14),(20,13,21,14),(11,20,12,21),(18,20,19,21),(20,25,21,26),
          (4,20,4,21),(27,11,27,12),(8,21,9,21),(22,21,23,21))
    p.boundary()
    p.square("trail",(0,14,1,18),(30,16,31,20))
    marina.embankment(p,town=True)
    marina.board(p,{(14,17),(15,17),(16,17)},
        "供奉的石盒里有几片磨圆的石头。\n沿石阶往北，两块石刻中间是通往遗迹的入口。")
    def finish(im):
        d=ImageDraw.Draw(im)
        staircase(d,96,240,127,287,True)
        staircase(d,368,240,399,287,True)
        staircase(d,208,368,287,399)
        # Both inscriptions remain visible, and every carved panel still
        # accepts A on the adjacent walk. Only the centre tile leads inside.
        stone(im,224,115,271,159,"grey")
        band(d,223,115,272,ROOFS["teal"])
        portal(im,248,158,8,23,"slate")
        shrine(im)
        stones(d,248,313,4,(0,9),"#d6ad7d")
        stones(d,120,436,3,(0,8))
        for x,y in ((12,23),(18,23),(7,14),(23,14)):
            assert p.fixed[y,x]
            votive(d,x*16+8,y*16+14)
    p.depth.append(finish)
    p.linking([(2,4),(15,4),(25,4),(3,16),(6,27),(24,27),(31,18),(15,9),
               (6,16),(9,11),(24,16),(22,21),(19,1)])


def mountainside(p):
    # Preserve the two separated approaches on Route 226. Small isolated
    # background cells behind the cliff belong to the upper forest.
    floor,_=ndimage.label(p.dry)
    live=np.isin(floor,[floor[3,31],floor[18,31],floor[23,7]])
    p.paving((0,0,31,31))
    p.land[~live]="bank"
    p.box("lawn",(9,15,16,18),(17,16,25,18),(14,2,18,5),
          (6,23,15,23),(5,26,10,27),(12,25,17,28))
    p.box("lawn",(6,18,6,18))
    p.box("garden",(11,8,20,9),(7,20,10,21),(19,29,21,31))
    p.box("lawn",(9,19,28,21),(19,22,29,23))
    p.square("dirt",(19,3,31,4),(19,5,20,7),(13,6,20,7),(12,3,13,7),(10,3,13,4),
             (0,15,2,16),(2,16,7,17),(6,17,8,19),(8,19,26,20),(26,18,31,19),
             (26,15,27,19),(23,15,27,15),(26,21,27,25),(25,24,26,26),
             (24,26,25,27),(23,27,23,29),(12,29,23,29),(12,30,21,30),(8,28,13,29),
             (6,26,9,27),(6,23,15,23),(6,24,7,24))
    for x,y in ((12,18),(15,28),(16,5),(19,18),(23,18)):p.doormat(x,y+1)
    p.bed("mix",(4,16,5,17),(7,20,9,21),(13,8,16,8),(18,8,19,9),
          (21,5,21,6),(22,22,24,23),(28,20,29,21),(15,24,16,24))
    p.square("dirt",(0,13,1,17),(31,17,31,19))
    p.square("lawn",(6,21,16,21))
    p.hedge("fence",(12,10,20,10),(22,6,22,7))
    p.boundary()
    marina.board(p,{(16,22)},"南坡　往下跳两次可到南边的民宅。\n回程请绕东边的山路。\n北边高台上的屋子要从２２６号水路上方进入。")
    def finish(im):
        d=ImageDraw.Draw(im)
        for l,r,y in ((6,15,22),(6,7,25)):
            a,b,v=l*16,r*16+15,16*y
            d.rectangle((a,v,b,v+15),fill="#b8875b")
            d.line((a,v,b,v),fill="#589447",width=4)
            for u in range(a,b,8):
                d.polygon([(u,v+2),(u+8,v+2),(u+7,v+9),(u+3,v+13),(u,v+9)],fill="#daac73",outline="#8b5942")
                d.line((u+1,v+3,u+6,v+3),fill="#ffe5a3")
            d.line((a,v+14,b,v+14),fill="#70473d",width=2)
            for x in range(l,r,2):
                u=x*16+15
                d.line((u-4,v+4,u,v+9,u+4,v+4),fill=IVORY,width=2)
        # The south-facing bank below the upper terrace must read as a
        # vertical drop even at phone scale.
        from .oreyard import terrace
        # Extend the bank to the actual collision at the edge of the
        # two split-level trails. The private garden ends at the fence.
        from .sidewalks import round_tree
        from .borders import daisies
        for x in (11,21):
            assert p.fixed[7:11,x].all()
            for y in (8,10):round_tree(d,16*x+(4 if x==11 else 12),16*y-4,"beech",4)
        for x in (153,170,190,312,333):
            daisies(d,x,200,2)
        terrace(im,149,212,345,236)
        terrace(im,357,216,437,235)
        for x,y in ((6,9),(19,13),(25,10),(8,12),(20,27),(27,12),(30,14),(18,24),(5,29)):
            if not p.fixed[y,x:x+2].all():continue
            from .relief import ledge
            ledge(d,x*16,y*16+9,"bank",speckle(x,y)%5)
        route_marker(d,264,365)
        from .volcanic_rim import hills
        hills(p,im)
    p.depth.append(finish)
    p.linking([(0,15),(12,20),(19,19),(23,19),(23,15),(15,29),(31,18),(9,27)])
    p.linking([(16,6),(31,3),(10,4)])
    p.linking([(6,24),(15,23)])
