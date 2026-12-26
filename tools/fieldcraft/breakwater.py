"""Veilstone. The high freight compound has its own forecourt, while
the ground-level ring road closes at the quarry gate. Each terrace has
a visible approach at the same width as its walkable flight of steps.
"""
from PIL import Image,ImageDraw
from .bungalows import EDGE,POST,SILL,IVORY,ROOFS,GOLD,hip,uri,FOLDER
from .civic import glass,lamp
from .porches import stones
from .spires import stone
from .hillsides import staircase
from .marina import board,embankment

FLIGHTS=((28,16,18),(50,20,25),(23,39,40),(38,39,40),(11,50,51),
         (18,54,55),(33,50,51),(43,50,51))

def siding():
    im=Image.new("RGBA",(64,80))
    d=ImageDraw.Draw(im)
    stone(im,1,27,62,78,"grey")
    for x in (6,22,38):glass(d,x,41,14,8)
    hip(im,0,8,63,34,ROOFS["teal"],metal=True)
    for x in range(13,49,18):
        d.rectangle((x,13,x+14,20),fill="#497478",outline=EDGE)
        d.line((x,14,x+14,14),fill="#d5d7bc")
        for j in (17,19):d.line((x+2,j,x+12,j),fill=EDGE)
    d.rectangle((10,52,53,76),fill="#668096",outline=EDGE)
    for j in range(54,75,3):
        d.line((11,j,52,j),fill="#a3b5b9")
        d.line((11,j+1,52,j+1),fill="#51617a")
    for x in (8,52):lamp(d,x,52)
    # All roller shutters are shut. Only the warehouse has a passable door.
    for x in range(11,53,6):d.line((x,76,x+2,73),fill=GOLD,width=2)
    return im


def create():
    FOLDER.mkdir(exist_ok=True,parents=True)
    siding().save(FOLDER/"loading_lockup.png",optimize=True)


def freight(p):
    p.retire_sheet("loft.png","e7a72dbe")
    p.art.pop("shadow_models",None)
    for left,foot in ((15,8),(22,8),(26,8),(15,13)):
        row=[uri("loading_lockup"),left+2,foot,[40,80]]
        p.additions.append(row)
        p.props.append(row)
    # The locked stacks occupy the three bays above the loose star piece.
    def paint(im):
        d=ImageDraw.Draw(im)
        for top,color in ((62,"rust"),(94,"rye")):
            for i in (0,1):
                u=305+23*i
                d.rectangle((u,top-18,u+21,top+26),fill=ROOFS[color][2],outline=EDGE)
                d.polygon([(u,top),(u+3,top-17),(u+18,top-17),(u+21,top)],fill=ROOFS[color][3],outline=POST)
                for j in (4,8,12,16):d.line((u+j,top+2,u+j,top+23),fill=ROOFS[color][1],width=2)
                d.line((u+1,top+23,u+20,top+23),fill=EDGE,width=2)
                d.rectangle((u+4,top+5,u+10,top+9),fill=IVORY,outline=POST)
        for u in (304,344,385):
            for v in (148,226):
                d.line((u,v,u,v+15,u+7,v+15),fill=IVORY,width=2)
        # Post at the side of the warehouse. Cover the missing face
        # left by the old fence where it meets the square stairs.
        d.rectangle((511,259,527,285),fill="#839183",outline=EDGE)
        d.rectangle((512,261,526,277),fill="#97b28b",outline="#607865")
        streetlight(d,32,17)
        for u in (608,848):
            # Bolt the dishes to a round plinth matching the size of the
            # blocked base instead of leaving a square black placeholder.
            for i,c in enumerate((EDGE,"#7a8496","#bec7bd","#6e8291","#8397a8")):
                d.ellipse((u-30+i,240+i,u+29-i,303-i),fill=c)
            for a in (-19,19):
                for b in (-19,19):
                    d.ellipse((u+a-2,270+b-2,u+a+2,270+b+2),fill=GOLD,outline=EDGE)
            d.line((u,274,u,299),fill=EDGE,width=2)
        for x in (42,45,48):
            u=x*16+8
            for j in (229,238):
                d.line((u-5,j,u,j-4,u+5,j),fill=IVORY,width=2)
    p.depth.append(paint)


def meteor(d,u,v,shade,gem):
    shape=[(-6,4),(-5,-4),(-1,-8),(4,-6),(7,1),(5,5),(-2,7)]
    d.ellipse((u-7,v-4,u+7,v+7),fill="#5a444c")
    d.polygon([(u+a,v+b) for a,b in shape],fill=shade,outline=EDGE)
    d.line((u-5,v-3,u-1,v-7,u+3,v-5),fill="#dac2ad")
    d.line((u-5,v+1,u-1,v-2,u+4,v,u+5,v+4),fill="#473948",width=2)
    d.line((u-2,v-2,u+1,v-1,u-1,v+4),fill=gem,width=2)
    d.point((u,v-2),fill=IVORY)


def trail(p):
    # Each crater has a stair on its south lip. Approach all four
    # fragments and the hidden item through the same breaks in the rock.
    p.box("lawn",(54,25,63,62),(51,54,56,55))
    p.lane(2,(52,43),(58,43),(59,45),k="trail")
    p.lane(2,(51,50),(59,49),(59,47),k="trail")
    p.lane(2,(46,57),(50,57),(54,59),(59,58),(59,56),k="trail")
    p.square("trail",(59,55,60,55),(57,41,58,42))
    p.bed("rose",(55,27,57,28),(54,32,55,34),(60,36,61,36),(55,45,56,46),(55,51,56,52))
    p.bed("iris",(55,38,55,39),(54,55,55,56),(56,59,58,59))
    def paint(im):
        d=ImageDraw.Draw(im)
        for x,y,c in ((57,40,"#e8cd47"),(59,46,"#bd93ce"),(58,53,"#81ccdb"),(60,52,"#ee8355")):
            meteor(d,x*16+8,y*16+7,"#786477",c)
        for x,y in ((57,42),(59,48),(59,56)):
            staircase(d,x*16+1,y*16+1,x*16+30,y*16+14)
        stones(d,871,932,6,(9,0))
    p.depth.append(paint)


def roads(p):
    p.paving((15,4,29,13),(36,8,54,19),(26,10,32,15),(25,23,31,27),
             (9,31,16,35),(38,23,47,26),(43,31,47,35),(17,43,26,47),
             (32,44,36,47),(42,44,46,47),(15,18,20,18),(9,51,10,54))
    p.box("pavers",(15,4,29,18),(27,10,31,17),(36,7,54,19),
          (9,31,16,39),(38,23,47,26),(32,24,37,27),(32,27,47,30),(36,31,47,38),
          (24,22,33,30),(9,40,12,47),(16,43,27,48),(32,42,47,49))
    # Main city loop. Straight approach to the road house, with a clear
    # three-way junction for the street up to the game corner and shops.
    p.square("quay",(6,22,22,23),(18,22,22,34),(18,32,34,34),(30,32,34,43),
             (18,41,53,43),(49,24,53,54),(24,52,53,54),(24,52,27,58),(10,56,27,58),
             (11,50,13,58),(18,54,20,56),(45,54,47,62),(30,44,30,52))
    # Upper shipping yards and central terraces.
    p.square("quay",(20,19,30,21),(22,17,23,20),(27,15,31,16),(28,17,30,20))
    p.square("pavers",(50,20,52,25),(36,14,54,14),(40,15,50,19))
    p.square("promenade",(24,28,47,29),(36,29,38,36),(36,36,46,37),
             (23,36,25,40),(38,36,40,40),(10,36,15,37),(10,37,11,47),
             (9,48,27,49),(32,48,47,49),(32,47,35,48),(43,47,45,50),
             (33,50,35,51),(43,51,45,51),(12,49,13,49),(39,27,46,28))
    p.lane(2,(29,28),(29,29),k="promenade")
    p.lane(2,(39,27),(39,29),k="promenade")
    p.lane(2,(45,27),(45,29),k="promenade")
    p.lane(2,(44,36),(46,36),k="promenade")
    p.lane(2,(45,53),(45,54))
    p.square("promenade",(25,29,33,30))
    p.square("promenade",(26,23,26,28),(24,27,26,27))
    p.square("promenade",(24,28,47,30),(36,36,47,38))
    # The central descent begins at the clinic forecourt, not the
    # identical-looking wall under the department store.
    p.square("quay",(30,32,34,42))
    p.doors((42,13),(45,13),(48,13),length=1,material="pavers",mat="slate")
    p.doors((29,27),(44,47),(18,47),(24,47),(39,26),(45,26),(45,35),(12,35),
            length=1,material="promenade",mat="slate")
    p.doormat(34,47,"slate")
    p.doormat(29,15,"slate")
    p.linking([(45,36),(39,27),(45,27),(29,28),(6,23),(29,16),
               (42,14),(45,14),(48,14),(34,48),(44,48),(46,61),
               (24,48),(18,48),(12,36)])

def city(p):
    roads(p)
    trail(p)
    freight(p)
    embankment(p)
    def detail(im):
        d=ImageDraw.Draw(im)
        for x,y,b in FLIGHTS:
            staircase(d,x*16-3,y*16,x*16+50,(b+1)*16-1)
    p.depth.append(detail)
    gardens(p)
    p.boundary()

def streetlight(d,x,y):
    u=x*16+8
    v=y*16+14
    d.ellipse((u-6,v-5,u+6,v+1),fill="#7b8272")
    d.rectangle((u-4,v-6,u+4,v),fill="#637887",outline=EDGE)
    d.line((u,v-6,u,v-26),fill=EDGE,width=3)
    d.line((u-1,v-6,u-1,v-20),fill="#93b8bc")
    d.rectangle((u-4,v-28,u+4,v-19),fill="#df9e58",outline=EDGE)
    d.rectangle((u-2,v-27,u+1,v-21),fill=IVORY)
    d.polygon([(u-5,v-28),(u,v-33),(u+5,v-28)],fill="#468288",outline=EDGE)


def gate(d):
    # Looking south, the twin rail ends point at the two real exits.
    # The area on either side stays open to the meteor survey.
    d.rectangle((719,1001,783,1023),fill="#55616c",outline=EDGE)
    for v in (1004,1011,1018):
        d.line((723,v,779,v),fill="#b8bfbb",width=2)
    for u in (709,793):
        d.rectangle((u-8,1006,u+8,1023),fill="#64868a",outline=EDGE)
        d.line((u-6,1009,u-6,1023),fill="#aed3c8",width=3)
        d.rectangle((u-11,1002,u+11,1012),fill="#749ca0",outline=EDGE)
        for a in (-7,5):lamp(d,u+a,1001)
    for u in (738,754):
        d.line((u,985,u+6,989,u+12,985),fill="#fef3ce",width=2)


def rim(d,l,t,r,b):
    for u in range(l+10,r,16):
        for v in (t,b):
            d.line((u-6,v,u+5,v),fill="#607587",width=2)
            d.line((u-6,v+1,u+5,v+1),fill="#e2e2cc")
    for v in range(t+10,b,16):
        for u in (l,r):
            d.line((u,v-6,u,v+5),fill="#607587",width=2)
            d.line((u+1,v-6,u+1,v+5),fill="#e2e2cc")


def gardens(p):
    # Cut a narrow verge out of the five-cell-wide road. All the
    # terraces keep their full stair width. The bend at the stage stays
    # clear for the player and the visiting Gym Leader to pass each other.
    p.verge("garden",(18,24,18,29),(22,24,22,28),(30,35,30,38),(34,35,34,38),
            (49,27,49,33),(53,29,53,32),(53,35,53,39),(49,45,49,49),(53,46,53,49),
            (30,44,30,50),(41,57,43,58),(46,57,46,57))
    p.square("quay",(45,54,47,62))
    p.oval("garden",(6,20,17,27),(31,56,42,61),(15,52,22,55))
    p.box("garden",(19,5,24,9),(15,14,17,16),(36,8,38,12),(52,8,54,12),
          (32,24,37,26),(37,31,41,34),(13,46,16,47),(18,37,19,38),
          (25,36,27,38),(14,41,15,44),(39,45,41,46),(37,51,41,51),
          (20,47,22,47),(24,59,31,61),(39,57,41,59),(28,53,30,54))
    p.bed("mix",(8,20,13,20),(7,25,11,25),(13,24,16,25),(12,28,13,29),
          (15,15,17,15),(36,9,36,11),(54,9,54,12),(18,25,18,26),(22,27,22,28),
          (32,24,33,25),(36,25,37,25),(39,33,40,34),(21,47,22,47),(39,46,40,46),
          (13,47,14,47),(27,47,28,47),(14,41,15,44),(18,52,20,52),(9,53,10,54),
          (46,57,47,59),(31,56,32,56),(41,59,41,61),(45,31,47,31))
    p.bed("iris",(30,35,30,36),(34,36,34,38),(49,27,49,28),(53,30,53,31),
          (53,36,53,38),(49,47,49,48),(53,48,53,49),(7,57,9,58),(18,60,21,60),
          (25,60,28,61),(35,58,38,58),(40,55,41,56))
    # The arcade, prize exchange and gym each fit within a retaining
    # wall. Hedges sit on the coping, never on the face of a staircase.
    curb=((7,19,13,19),(15,18,20,18),(17,31,17,31),
          (24,31,29,31),(33,31,34,31),
          (13,40,16,40),(8,38,8,46),(8,50,10,50),(14,50,20,50),
          (15,52,15,54),(16,54,17,54),(21,54,22,54),(27,39,29,39),
          (23,44,26,44),(36,44,38,44),(41,44,46,44),
          (36,50,42,50),(46,50,48,50),(39,20,48,20),
          (55,19,55,19),(53,23,57,23),(53,24,57,24))
    p.hedge("hedge",*curb)
    poles=((8,19),(8,26),(17,31),(22,40),(29,35),(35,35),(37,40),
           (23,52),(48,45),(53,22),(38,20),(49,20),(10,50),
           (14,50),(32,50),(38,50),(42,50),(46,50),(35,31),(41,32))
    # The entrance to the supply compound and the map at the overlook
    # use different posts. The east guide points to the three dig sites.
    board(p,[(53,24),(54,24)],"帷幕市东郊\n顺着石径往南，三处陨石坑都从南侧的石阶下去。")
    board(p,[(36,50),(37,50)],"向西去道馆，向北上商业街。\n要去 214 号道路，请沿着双灯之间的石阶往南。")
    def finish(im):
        d=ImageDraw.Draw(im)
        gate(d)
        for x,y in poles:
            if not p.fixed[y,x] or (x,y) in p.reserved:raise ValueError(("unanchored lamp",x,y))
            streetlight(d,x,y)
        for x,y in ((53,24),(36,50)):
            u=x*16+16
            v=y*16+12
            for a in (-11,11):d.rectangle((u+a-1,v-14,u+a+1,v),fill=POST,outline=EDGE)
            d.rectangle((u-15,v-22,u+14,v-6),fill="#508492",outline=EDGE)
            d.line((u-13,v-21,u+12,v-21),fill=IVORY)
            for j,w in ((-17,9),(-14,7),(-11,8)):d.line((u-w,v+j,u+w-1,v+j),fill=IVORY)
        rim(d,307,372,347,504)
        rim(d,500,562,536,651)
        rim(d,803,416,835,652)
        rim(d,465,839,705,869)
        # Six polished star insets lead along the commercial terrace.
        for x in (26,29,32,35,39,45):
            u=x*16+8
            v=472
            d.ellipse((u-8,v-8,u+8,v+8),fill="#d9ac6d",outline=POST)
            d.polygon([(u,v-6),(u+2,v-2),(u+6,v),(u+2,v+2),(u,v+6),(u-2,v+2),(u-6,v),(u-2,v-2)],fill=IVORY)
        for a,b,n,di in ((231,412,6,(7,5)),(503,821,5,(0,-8)),(200,875,5,(12,0))):
            stones(d,a,b,n,di)
    p.depth.append(finish)
