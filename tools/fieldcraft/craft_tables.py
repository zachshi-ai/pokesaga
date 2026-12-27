"""Small-scale Kalos workpieces. Objects rest on the room's own counters."""
from PIL import ImageDraw
from .habitation import INK,PALE,WOOD,GOLD
from .kalos_crafts import printing

PAPER="#ffedbc"
RIBBON="#c55662"
GLASS="#94dfda"
BLUE="#52728b"
WALNUT="#764440"
BRASS="#eba962"
DARK="#353249"


def sewing(d,a,b):
    # The bolts of cloth sit on the two shelves, with a spool on the spindle.
    for index,co in enumerate(["#578396","#ace0ae","#e08985","#986f98","#6998bf","#d2af5f"]):
        u=a-84+index*7
        for v,c in ((b-8,co),(b+2,co if index%2 else "#e6d1ac")):
            d.rectangle((u,v,u+5,v+7),fill=c,outline=INK)
            d.line((u+1,v+1,u+1,v+5),fill=PAPER)
            d.line((u+1,v+5,u+4,v+5),fill="#a75f67" if index%2 else INK)
    u=a-8
    # Cast iron C-shaped sewing machine with a brass hand wheel.
    d.rectangle((u-14,b-13,u+13,b+5),fill="#edce98")
    d.line((u-13,b+4,u+12,b+4),WOOD)
    d.line((u+3,b-13,u+3,b+2),fill="#d5b180")
    d.line((u-13,b-9,u-5,b-9),PALE)
    d.line((u-13,b-3,u-13,b+4),INK)
    d.line((u+12,b-3,u+12,b+4),INK)
    d.rectangle((u-10,b,u+10,b+3),fill=DARK,outline=INK)
    d.line((u+5,b,u+5,b-9,u-8,b-9,u-8,b-5),fill=DARK,width=5)
    d.line((u+3,b-1,u+3,b-8,u-5,b-8),fill=BRASS)
    d.ellipse((u+5,b-11,u+12,b-4),outline=DARK,width=2)
    d.rectangle((u-4,b-15,u,b-12),fill=RIBBON,outline=INK)
    d.line((u-8,b-4,u-8,b-1),DARK)
    d.line((u-9,b-11,u+5,b-11),PALE)
    # A straw hat with a ribbon on the cutting table.
    v=b+51
    d.rectangle((a-19,v-3,a+18,v+4),fill="#eac2b1")
    d.ellipse((a-10,v-3,a+9,v+4),fill=BRASS,outline=INK)
    d.rounded_rectangle((a-6,v-8,a+5,v),3,fill="#fbd873",outline=WOOD)
    d.line((a-5,v-6,a+1,v-6),PAPER,2)
    d.line((a-5,v-2,a+4,v-2),RIBBON,3)
    d.rectangle((a+2,v-3,a+6,v),fill="#a54a60",outline=INK)
    for x,color in ((a-16,GLASS),(a+14,"#ce7283")):
        d.rectangle((x-2,v-4,x+2,v+3),fill=color,outline=INK)
        d.line((x-1,v-1,x+1,v-1),PALE)


def cutwood(d,a,b):
    # A triangular stack lashed with twine, in a two-tile recess by the door.
    x=a-40;y=b+99
    d.ellipse((x-16,y+1,x+15,y+10),fill="#906147")
    for row in range(3):
        for j in range(3-row):
            u=x-11+4*row+8*j;v=y+6-row*6
            d.polygon([(u-4,v),(u+2,v-6),(u+9,v-6),(u+9,v-1),(u+2,v+4)],fill=WALNUT,outline=INK)
            d.line((u-2,v-3,u+3,v-7,u+8,v-7),fill=BRASS)
            d.ellipse((u-4,v-3,u+3,v+3),fill="#ecaf6e",outline=INK)
            d.arc((u-2,v-2,u+1,v+1),0,270,fill="#a25a41")
    d.line((x-11,y-1,x+2,y-15,x+11,y-4),fill=GOLD,width=2)
    # Tools hang to the right of the fireplace.
    x=a-5;y=b-12
    d.rectangle((x-16,y-6,x+16,y+5),fill="#9f674b",outline=INK)
    for i in (-13,8):
        d.line((x+i,y-2,x+i+4,y+9),fill=INK,width=4)
        d.line((x+i,y-2,x+i+4,y+8),fill=GOLD,width=2)
        d.rectangle((x+i-3,y-4,x+i+4,y),fill="#97b4b8",outline=INK)
    d.line((x-8,y+3,x+4,y-5),fill="#b0ced2",width=4)
    for i in range(4):
        d.point((x-6+3*i,y+5-i*2),INK)
    # A small carved toy engine on the workbench.
    x=a-8;y=b+51
    d.rectangle((x-12,y-3,x+12,y+5),fill="#dbac6a")
    d.rectangle((x-10,y-4,x+10,y+1),fill="#b8744a",outline=INK)
    d.line((x-7,y-3,x+3,y-3),GOLD,2)
    d.rectangle((x+2,y-9,x+8,y-2),fill="#b4643f",outline=INK)
    d.line((x+1,y-9,x+9,y-9),INK,2)
    d.rectangle((x+4,y-7,x+6,y-5),fill=PAPER)
    d.line((x-6,y-8,x-6,y-5),WALNUT,3)
    for j in (-6,0,6):
        d.ellipse((x+j-2,y,x+j+2,y+4),fill=WALNUT,outline=INK)
        d.point((x+j,y+2),PALE)


def sailboat(d,a,b):
    x=a+40
    # Blue print in the back frame. The hull is shown in section below the mast.
    d.rectangle((x-28,b-11,x+26,b+1),fill=BLUE)
    for j in range(-26,27,6):d.line((x+j,b-10,x+j,b),fill="#638c9c")
    d.line((x-21,b-6,x-15,b-1,x+14,b-1,x+21,b-6,x-21,b-6),GLASS,2)
    for i in range(-15,16,6):d.line((x+i,b-5,x+i,b-2),PAPER)
    d.line((x-7,b-10,x-7,b-6,x+8,b-6,x+8,b-10),PALE)
    # A model on the display stand. Keep the sail out of the adjacent NPC cell.
    v=b+66
    d.rectangle((x-13,v-1,x+11,v+5),fill="#66adbb",outline=INK)
    d.polygon([(x-13,v-4),(x+12,v-4),(x+6,v+2),(x-9,v+2)],fill="#b85943",outline=INK)
    d.line((x-10,v-2,x+7,v-2),GOLD)
    d.line((x,v-21,x,v-5),INK,2)
    d.polygon([(x-1,v-18),(x-10,v-6),(x-1,v-6)],fill="#fff5d6",outline=BLUE)
    d.polygon([(x+2,v-16),(x+10,v-6),(x+2,v-6)],fill="#ffdc92",outline=INK)
    d.polygon([(x,v-22),(x+8,v-20),(x,v-18)],fill=RIBBON,outline=WALNUT)
    d.line((x-11,v+4,x-5,v+4,x-3,v+3,x,v+4,x+10,v+4),PALE)


def photo_finish(d,a,b):
    x=a+40;v=b-2
    d.rectangle((x-28,v-9,x+26,v+4),fill="#a9d8c4")
    d.rectangle((x-28,v,x+26,v+4),fill="#bb8261")
    for i in range(2):
        for j in range(4):
            t=x+9+i*4;y=v-10+4*j
            d.rectangle((t,y,t+3,y+3),fill=PALE if (i+j)%2 else DARK)
    for t in (x-12,x-1):d.ellipse((t-3,v-3,t+3,v+3),fill="#eecc8d",outline=INK)
    d.line((x-12,v,x-9,v-4,x-6,v,x-12,v,x-1,v,x-4,v-5),RIBBON)
    d.line((x-8,v-3,x-9,v-5,x-5,v-6),DARK,2)
    d.ellipse((x-6,v-9,x-3,v-6),fill=GOLD,outline=WALNUT)
    for j in (-7,-3,1):d.line((x-23+j%3,v+j,x-17,v+j),PALE)
    x=a-50;v=b+34
    for j in range(2):
        d.rectangle((x-6+j*5,v-3*j,x+2+j*5,v+7-3*j),fill=PALE,outline=WOOD)
        d.rectangle((x-5+j*5,v+1-3*j,x+1+j*5,v+4-3*j),fill=BLUE if j else "#669b74")


def cityplan(d,c,v,width):
    # A circular boulevard joined by five avenues. Mark the river and two destinations.
    half=width//2
    d.rectangle((c-half,v-6,c+half,v+6),fill="#b8bc82",outline=WOOD)
    d.line((c-half+2,v-4,c-4,v-3,c+7,v+3,c+half-1,v+4),fill="#5e9fb0",width=3)
    d.ellipse((c-10,v-5,c+10,v+5),outline=PAPER,width=2)
    for x,y in ((-16,-4),(0,-5),(15,-4),(12,4),(-12,4)):
        d.line((c,v,c+x,v+y),fill=PAPER)
    for x,y in ((0,0),(-9,2),(9,2)):
        d.rectangle((c+x-1,v+y-1,c+x+1,v+y+1),fill=RIBBON,outline=WALNUT)
    if width>50:
        for x in (-25,25):
            d.line((c+x,v+3,c+x,v-3,c+x-2,v),fill=BLUE,width=2)
            d.line((c+x,v-3,c+x+2,v),fill=BLUE)
        d.line((c-10,v+2,c+10,v+2),RIBBON)


def drafting(d):
    cityplan(d,232,60,70)
    # Drafting triangle and compass on the writing board.
    d.rectangle((196,161,235,167),PAPER,WOOD)
    d.line((204,166,213,162,213,166,204,166),fill=BLUE)
    d.line((217,166,220,160,224,166),fill=INK)
    d.ellipse((218,159,221,161),GOLD,WOOD)
    d.line((227,166,232,162),RIBBON,2)
    # Two survey rolls in the secondary rack.
    for x,c in ((136,BLUE),(149,WOOD)):
        d.line((x-4,191,x+3,182),fill=c,width=6)
        d.line((x-4,191,x+3,182),fill=PAPER,width=4)
        d.line((x-2,185,x+1,188),fill=c,width=2)


def pressroom(pic):
    d=ImageDraw.Draw(pic)
    cityplan(d,328,156,38)
    # Offset forms on two worktops and folded papers on the sales counter.
    for a in (104,152,232):
        b=244 if a==104 else 132
        for x,y in ((a+5,b+1),(a+4,b-1),(a+3,b-3)):printing(d,x,y)
        d.rectangle((a+6,b-6,a+11,b-2),fill=BLUE)
    # Platen press and roller at the far wall.
    d.rectangle((164,53,219,71),fill=BLUE,outline=DARK,width=2)
    for v in (56,64):
        d.rectangle((174,v,211,v+4),fill=INK)
        d.line((176,v+1,209,v+1),GLASS,2)
    for x in (169,215):
        d.ellipse((x-4,58,x+4,66),fill=GOLD,outline=INK)
        d.rectangle((x-1,61,x+1,63),fill=WOOD)
    printing(d,192,67)


def apothecary(pic):
    d=ImageDraw.Draw(pic)
    # Labelled drawers replace the free-standing book backs on the north wall.
    for x in range(99,140,11):
        for y in (70,80):
            d.rectangle((x,y,x+9,y+8),fill="#c07e52" if y==70 else "#8b5247",outline=WALNUT)
            d.line((x+1,y+1,x+8,y+1),fill=BRASS)
            d.line((x+3,y+4,x+6,y+4),fill=PAPER,width=2)
    for x,c in ((182,"#c57965"),(216,"#5a9b71")):
        d.rounded_rectangle((x-4,92,x+4,98),2,fill=c,outline=INK)
        d.rectangle((x-2,88,x+2,91),fill=BRASS,outline=INK)
        d.line((x-2,95,x+3,95),PAPER,2)
    d.pieslice((191,86,207,102),0,180,fill="#c1c7b7",outline=DARK)
    d.ellipse((191,91,207,96),fill="#608058",outline=DARK)
    d.line((198,93,206,84),fill=INK,width=4)
    d.line((198,93,206,84),fill=PAPER,width=2)
    for x,y in ((5,6),(9,6),(10,6)):
        u=x*16+8;v=(y-1)*16-23
        d.line((u,v,u,v+10),WALNUT,2)
        for i in (-1,1):
            d.line((u,v+6,u+4*i,v+11),fill="#609357",width=3)
            d.ellipse((u+4*i-2,v+9,u+4*i+2,v+13),GOLD if x!=9 else "#c17953",INK)
        d.line((u-3,v+5,u+3,v+5),fill="#d66844",width=2)


def raffle(d):
    # The five prizes and the mechanical drum share the existing counter.
    for i,c in enumerate(("#e48461","#e7c450","#59ac7e","#5faacb","#9d76c3")):
        x=183+8*i;y=131
        d.rounded_rectangle((x-3,y-3,x+3,y+3),2,fill=c,outline=INK)
        d.line((x-1,y-2,x+1,y-2),fill=PAPER)
    d.rectangle((182,123,204,128),fill=BRASS,outline=INK)
    x=193;y=115
    d.polygon([(x-9,y-4),(x-4,y-9),(x+4,y-9),(x+9,y-4),(x+9,y+4),(x+4,y+9),(x-4,y+9),(x-9,y+4)],
        fill="#cd6354",outline=INK)
    d.ellipse((x-6,y-6,x+6,y+6),fill=GOLD,outline=WALNUT)
    for dx,dy,c in ((-2,0,PALE),(3,-1,BLUE),(1,3,"#5ba166")):
        d.ellipse((x+dx-2,y+dy-2,x+dx+2,y+dy+2),fill=c,outline=WOOD)
    d.line((x+9,y,x+12,y,x+12,y-5,x+15,y-5),INK,2)


def brushes(pic):
    d=ImageDraw.Draw(pic)
    for j,c in enumerate((BLUE,"#619c7b","#d97c63")):
        x=183+8*j;y=195
        d.line((x,y-3,x,y+4),fill=INK,width=3)
        d.line((x,y-3,x,y+3),fill=BRASS)
        d.rounded_rectangle((x-3,y-5-j*2,x+3,y-1),1,fill=c,outline=INK)
        for dx in (-2,0,2):d.line((x+dx,y-4-j*2,x+dx,y-3),PAPER)
    # Folded towels over the left side of the sofa.
    for j in range(3):
        x=69+j;y=131-3*j
        d.rounded_rectangle((x,y,x+9,y+3),1,fill=GLASS if j==1 else PAPER,outline=BLUE)
