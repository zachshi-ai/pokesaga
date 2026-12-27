"""Flower plots, the day care yard and down-only tracks from the north ridge."""
from math import atan2, cos, hypot, sin
from PIL import Image, ImageDraw
from .bungalows import FOLDER, uri, EDGE, IVORY, SILL, POST, GOLD, ROOFS, hip, window, gable
from .civic import portal
from .porches import stones
from .tiles import speckle


def nursery():
    im=Image.new("RGBA",(100,93))
    d=ImageDraw.Draw(im)
    d.ellipse((2,80,97,92),fill="#265a4863")
    d.rectangle((5,36,94,87),fill="#f4d998",outline=EDGE)
    for v in range(51,86,5):d.line((6,v,93,v),fill="#deb178")
    for u in (5,32,63,91):
        d.rectangle((u,48,u+3,88),fill=SILL,outline=POST)
        d.line((u+2,50,u+2,87),fill=IVORY)
    d.rectangle((5,81,94,88),fill=POST,outline=EDGE)
    d.line((6,82,93,82),fill=SILL)
    hip(im,0,10,99,45,ROOFS["rust"])
    for u in (16,83):
        gable(im,u,40,11,ROOFS["rye"],height=14)
        window(im,u-5,32,11,9)
        window(im,u-6,59,13,14,True,True)
    gable(im,50,47,24,ROOFS["moss"],height=32)
    portal(im,50,90,r=9,h=24,style="moss",open_gate=True)
    # The oval is glazed enamel, with a sprout on the shell.
    d.ellipse((40,26,60,51),fill=POST,outline=EDGE)
    d.ellipse((41,27,59,49),fill="#efd4a1",outline=GOLD)
    d.ellipse((42,28,57,46),fill="#fff5cf")
    d.line((49,36,50,45),fill="#47815c",width=2)
    d.ellipse((44,33,49,38),fill="#91b944",outline="#47815c")
    d.ellipse((50,31,56,36),fill="#79b856",outline="#47815c")
    for u in (6,71):
        d.rectangle((u,80,u+21,86),fill=SILL,outline=POST)
        d.line((u,81,u+21,81),fill=IVORY)
        for v in range(u+1,u+18,6):
            d.ellipse((v,76,v+5,81),fill="#679952",outline="#466747")
            d.rectangle((v+1,76,v+3,78),fill=GOLD)
    return im


def create():
    FOLDER.mkdir(exist_ok=True,parents=True)
    nursery().save(FOLDER/"pasture.png",optimize=True)


# Six planting colours with separate leaf, petal, rim and centre pixels.
PETALS=(
    ("#ac4758","#ef7367","#ffb67e","#fff5a5"),
    ("#c58034","#f6ba4c","#ffed8d","#fff9b4"),
    ("#514f91","#8678c9","#b8a6de","#ffe9a4"),
    ("#96797e","#ffd7c3","#fff2d3","#ffb153"),
    ("#a84771","#e87495","#ffc0bf","#fff7b4"),
    ("#455583","#779adb","#9cd7e4","#fff7ba"),
)


def cluster(d,x,y,tone,h):
    u=x+(h%5)-2
    v=y+(h//5%5)-2
    d.line((u-3,v+3,u+3,v+3),fill="#569068")
    for i,j in ((-3,0),(0,-3),(0,1)):
        d.ellipse((u+i,v+j,u+i+3,v+j+3),fill="#83bb4e",outline="#3e7c52")
    dark,body,highlight,center=PETALS[tone]
    d.ellipse((u-3,v-5,u+3,v+1),fill=dark)
    d.ellipse((u-2,v-5,u+2,v),fill=body)
    d.line((u-1,v-5,u+1,v-5),fill=highlight)
    d.line((u-2,v-4,u-2,v-3),fill=highlight)
    d.line((u,v-3,u,v-2),fill=center)


def flower(im,p):
    d=ImageDraw.Draw(im)
    # The north meadow has its own entrance from the ironworks. Its larger
    # flower can be seen from the slope without suggesting a road across the trees.
    for y in range(2,28):
        for x in range(2,30):
            if p.fixed[y,x] or p.is_lane((x,y)):continue
            for ox,oy in ((5,5),(12,12)):
                u,v=x*16+ox,y*16+oy
                h=speckle(u,v,33)
                dx,dy=(u-250)/191,(v-242)/157
                r=hypot(dx,dy)
                a=atan2(dx,dy)
                petal=.67+.19*cos(6*a)
                if r<.19:tone=1
                elif r<.23:tone=3
                elif r<petal:tone=4 if r<petal-.15 else 0
                elif r<petal+.054:tone=3
                elif r<petal+.19:continue
                elif r<1.43:tone=2 if r<1.16 else 5
                else:tone=1
                if h%7 or r<petal+.054:cluster(d,u,v,tone,h)
    # Planting strips have soft ends and paths between varieties. Keep
    # the story pair, berry plots, all notices and every porch free.
    beds=((9,33,4,2,4),(18,33,6,2,1),(26,35,3,4,0),
          (8,40,3,1.8,3),(3,41,2.6,4.6,2),(12,39,3.3,2,1),
          (21,38,4.8,1.6,4),(27,43,2.4,3.6,3),(15,42,1.7,2,4),
          (7,44,1.6,4,0),(16,47,2.3,2.6,3),(28,49,1.8,2.1,5),
          (23,49,1.9,2.1,1),(2,47,3,3.7,3),(7,49,2.5,2,4),
          (1,56,3,5,4),(6,58,2,2.9,1),(14,54,2.4,1.5,3),
          (17,55,2,2.3,4),(14,52,1.3,2.1,4),(27,52,3,2.4,1),(23,54,2.7,1.5,0),(27,55,2,2,1),
          (15,61,2.7,1.2,5),(20,61,3.4,1.4,3),(27,60,3.6,2,2))
    for y in range(32,62):
        for x in range(30):
            if p.fixed[y,x] or p.is_lane((x,y)) or (x,y) in p.reserved:continue
            for ox,oy in ((5,6),(11,12)):
                u,v=x*16+ox,y*16+oy
                h=speckle(u,v,23)
                for cx,cy,rx,ry,t in beds:
                    r=hypot((x+ox/16-cx)/rx,(y+oy/16-cy)/ry)
                    if r>1+.03*(h%6):continue
                    if r<=.85 or h%3:cluster(d,u,v,t if h%11 else 3,h)
                    break
    for x,y,n in ((55,606,6),(250,606,6),(452,740,4)):
        stones(d,x,y,n,(0,9))


def perfume(p):
    # Two connected ends of the same meadow are separated by an unbroken
    # tree line on this scene. No false path ending against the south hedge.
    p.square("trail",(18,0,23,1),(20,2,21,4),(2,33,3,36))
    p.square('trail',(10,52,11,63),(10,61,12,63),(9,52,31,53))
    p.lane(2,(8,63),(8,60),(11,60))
    p.lane(2,(11,52),(11,47))
    p.lane(2,(12,59),(24,59))
    p.lane(2,(20,59),(20,52))
    p.lane(2,(20,52),(20,43))
    p.lane(2,(24,52),(24,50))
    p.lane(2,(20,45),(24,45),(28,46),(28,48))
    p.lane(2,(2,36),(15,36),(15,40),(17,43),(17,45),(20,45))
    p.lane(2,(5,36),(5,49),(8,52),(10,52))
    p.square('trail',(31,51,31,54),(16,42,16,44),(17,44,21,44),(27,46,29,46))
    p.verge('lawn',(17,46,19,46),(25,46,26,46),(12,50,12,51))
    p.doors((11,46),(24,49),(16,58),(24,58),length=1,mat="rose")
    p.doormat(20,43,"rose")
    p.depth.append(lambda im:flower(im,p))
    p.boundary()
    p.linking([(10,62),(11,47),(20,43),(24,50),(31,52),(24,59),(16,59),(2,33),(3,33)])
    p.linking([(18,0),(20,4),(21,4),(23,0)])

def rainwater(d,u,v,w,h):
    d.rounded_rectangle((u-2,v-2,u+w+1,v+h+1),radius=7,fill="#85ad77",outline="#699563")
    d.rounded_rectangle((u,v,u+w,v+h),radius=6,fill="#75c9d9",outline="#497882")
    d.line((u+4,v+2,u+w-4,v+2),fill="#5aa2bb",width=2)
    for a,b in ((u+w//2,v+5),(u+4,v+h-4),(u+7,v+h//2)):
        d.line((a,b,a+4,b),fill="#d3f6e9")


def shelter(im,u,v,color,wide):
    d=ImageDraw.Draw(im)
    d.rectangle((u+2,v-28,u+wide-2,v),fill="#866754",outline=EDGE)
    for a in (u+4,u+wide-8):
        d.rectangle((a,v-27,a+3,v-2),fill=SILL,outline=POST)
        d.line((a+2,v-23,a+2,v-4),fill=IVORY)
    d.rectangle((u+9,v-20,u+wide-9,v-3),fill="#573f45",outline=POST)
    for a in range(u+9,u+wide-7,8):
        d.arc((a,v-11,a+7,v-4),182,343,fill=GOLD,width=2)
        d.line((a,v-4,a+5,v-4),fill=SILL)
    hip(im,u,v-43,u+wide,v-26,ROOFS[color])
    gable(im,u+wide//2,v-23,11,ROOFS[color],height=10)


def arch(d,x,y):
    # Facing the dark half of this opening travels north. Both standing
    # tiles remain in front of the stone, even under the upper shelf.
    u,v=x*16+8,y*16+2
    d.rounded_rectangle((u-16,v-25,u+15,v+1),radius=6,fill="#805856",outline="#4f4245")
    d.rounded_rectangle((u-12,v-21,u+11,v+1),radius=5,fill="#3c3446",outline=EDGE)
    for i in range(-2,3):
        b=v-26+abs(i)*2
        d.rectangle((u+i*6-3,b,u+i*6+2,b+5),fill="#b4907c",outline="#664b48")
        d.line((u+i*6-2,b+1,u+i*6+1,b+1),fill="#ecd2a6")
    for i in (-15,10):
        for j in (-16,-10,-4):
            d.rectangle((u+i,v+j,u+i+5,v+j+5),fill="#9f7c69",outline="#664b48")
            d.line((u+i+1,v+j+1,u+i+3,v+j+1),fill=SILL)
    for j,col in enumerate(("#856965","#bc9576",IVORY)):
        d.line((u-8,v+j*2-2,u+7,v+j*2-2),fill=col,width=2)


def yard(im,p):
    # There is no player gate into the pens. The drinking pools, shelters
    # and forage are all behind the same fence as the roaming animals.
    d=ImageDraw.Draw(im)
    rainwater(d,93,229,14,14)
    rainwater(d,22,263,59,27)
    rainwater(d,64,419,20,16)
    shelter(im,21,64,"blue",51)
    shelter(im,21,208,"moss",53)
    shelter(im,10,384,"rust",42)
    for x,y,w,h in ((3,5,3,2),(2,9,2,1),(7,13,2,2),(10,17,1,1),
                    (1,25,1,4),(6,27,3,1),(8,29,2,2),(10,25,1,1)):
        for u in range(x*16,(x+w)*16,7):
            for v in range(y*16,(y+h)*16,7):
                b=v+speckle(u,v,4)%4
                d.line((u,b,u+2,b+4,u+4,b-1),fill="#538c52")
                d.line((u+2,b+2,u+2,b-2),fill="#d1d962")
    d.ellipse((113,371,141,398),fill='#77655f',outline=EDGE)
    d.ellipse((116,372,137,393),fill='#998575',outline='#816157')
    d.line((120,381,123,376,132,376),fill='#cba984',width=2)
    arch(d,51,15)
    arch(d,53,12)
    for x,y,n in ((30,1,2),(30,4,3),(32,8,2),(42,7,3),(46,8,5),(47,16,5),
                  (35,9,3),(36,17,2),(40,20,4),(45,21,2),(45,24,2),
                  (32,12,2),(32,15,4),(38,17,2)):
        stones(d,x*16+12,y*16+7,n*2-1,(0,8))
    # Make the return route legible. Stone treads on the low side extend
    # to the last real landing. The continuous shaded face and little
    # downward scallops only appear on one-way jumps.
    for y,row in enumerate(p.data["physics"]["ledge"]):
        for x,ledge in enumerate(row):
            if not ledge:continue
            a=x*16;b=y*16
            for i,c in enumerate(["#839d53","#d6bb86","#ac7d53","#956348","#885142","#65403e"]):
                d.line((a,b+7+i,a+15,b+7+i),fill=c)
            for u in (a+4,a+12):
                d.line((u-3,b+8,u,b+11,u+3,b+8),fill="#f4dd98")
                d.line((u-3,b+10,u,b+13,u+3,b+10),fill="#694642")
            if not p.fixed[y+1,x] and not p.step[y+1,x]:
                stones(d,a+7,b+19,1,(0,6))
    # A red press box and folded newspaper distinguish the office from
    # identical residential wings, without inventing a second doorway.
    d.rectangle((466,248,469,267),fill=SILL,outline=POST)
    d.rounded_rectangle((460,249,474,260),radius=2,fill="#d76750",outline=EDGE)
    d.line((462,254,472,254),fill=EDGE,width=2)
    d.polygon([(462,248),(470,246),(472,253),(464,254)],fill=IVORY,outline=POST)
    d.line((464,249,469,248),fill=EDGE)


def paddock(p):
    p.retire_sheet("eef03638","edb48110")
    row=[uri("pasture"),9,5,[50,94]]
    p.additions.append(row)
    p.props.append(row)
    # Split rail at every turning post follows the collision Z. At the
    # centre, the resident by the animals can be approached from the road.
    rail=((6,3,6,11),(7,11,12,11),(12,12,12,15),(6,16,12,16),(6,17,6,22),
          (7,22,12,22),(12,23,12,31),(12,0,12,3))
    p.paving(*rail,(6,3,11,5),(7,23,8,24))
    p.hedge("white",*rail)
    p.counter((6,19),(8,11),(9,16))
    p.lane(1,(8,8),(8,10),k="trail")
    p.lane(1,(8,19),(7,19),k="trail")
    p.lane(1,(9,18),(9,17),k="trail")
    p.square("trail",(14,0,16,31),(9,6,10,8),(9,7,21,8),(15,18,28,19),
             (8,20,14,21),(8,18,9,20),(14,26,27,27),(28,20,38,21),(37,17,38,18))
    p.lane(2,(38,17),(38,21))
    p.square("trail",(40,12,41,17),(37,17,41,17),(38,18,39,18))
    p.square('trail',(19,9,20,10),(21,10,24,10))
    p.lane(2,(46,0),(46,9),(46,16),(47,19),(47,21),(52,21),(52,16))
    p.square("trail",(30,1,47,1),(30,1,31,2),(40,1,43,2),(46,1,47,2),
             (16,1,31,1),(30,8,31,9),(32,9,36,9),(50,13,53,13),(53,12,53,12),(51,15,51,17))
    p.lane(2,(37,21),(37,27),(44,27))
    p.lane(2,(44,24),(44,27))
    p.square('trail',(40,21,43,22),(40,23,41,24),(44,26,45,27))
    p.paving((20,22,25,22),(20,23,20,23),(25,23,25,23))
    p.hedge('white',(20,22,25,22),(20,23,20,23),(25,23,25,23))
    p.doors((9,5),(21,6),(35,8),(22,16),(27,16),(37,16),(27,25),length=1)
    p.bed("mix",(1,7,3,8),(9,9,10,10),(11,18,12,19),(18,13,19,16),
           (18,23,18,24),(22,12,24,12),(25,7,27,8),(26,28,28,29),(33,23,35,24))
    p.bed("iris",(21,5,24,6),(17,4,18,6),(18,28,19,29),(18,21,19,22),
           (38,9,39,13),(42,20,42,22),(10,24,11,25))
    p.land[23:25,7:9]='lawn'
    p.depth.append(lambda im:yard(im,p))
    p.boundary()
    p.linking([(15,1),(9,6),(21,7),(22,17),(27,17),(27,26),(15,30)])
