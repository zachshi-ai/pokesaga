"""Line the promenade with lifeboats, chart cases and numbered berths."""
from PIL import Image
from .habitation import INK, PALE, GOLD, WOOD
from .railway import number
from .keepsakes import SKY, WINE, FIR, ORANGE, CHALK, SLATE
from .workbench import lamp, blueprint
from .hearthpieces import papers
from .concourse import line_map
from .calling_cards import anchor, cargo
from .galleria import print_art


def label(d,x,y,n):
    d.rounded_rectangle((x-10,y-7,x+10,y+7),2,fill="#32425b",outline=GOLD)
    number(d,x-4,y,n//10,CHALK)
    number(d,x+4,y,n%10,CHALK)


def lifeboat(d,x,y):
    def outline(a,b,c,shade,border):
        d.polygon([(x-a,y),(x-a+9,y-b+3),(x-a+19,y-b),(x+a-19,y-b),
            (x+a-9,y-b+3),(x+a,y),(x+a-9,y+c-3),(x+a-19,y+c),(x-a+19,y+c),
            (x-a+9,y+c-3)],fill=shade,outline=border)
    for s in (-20,20):
        d.rectangle((x+s-3,y-17,x+s+4,y+20),fill="#8699ac",outline=INK)
        d.line((x+s-1,y-16,x+s-1,y+18),fill="#d0ddec",width=2)
    outline(41,12,16,"#43536f",INK)
    outline(40,13,12,"#d16642",INK)
    outline(38,11,9,"#da9a65",PALE)
    outline(35,8,6,"#875146",INK)
    for i in (-21,-7,7,21):
        d.rectangle((x+i-3,y-9,x+i+2,y+7),fill="#e4b174",outline=WOOD)
        d.line((x+i-2,y-7,x+i-2,y+5),fill=PALE)


def funnel(d,x,y):
    d.ellipse((x-27,y-4,x+27,y+15),fill="#425371",outline=INK)
    d.rounded_rectangle((x-20,y-24,x+20,y+7),7,fill=WINE,outline=INK)
    d.rectangle((x-19,y-12,x+19,y-6),fill="#ffe1a4")
    d.line((x-13,y-12,x-13,y+3),fill="#f69275",width=3)
    d.ellipse((x-20,y-28,x+20,y-10),fill=INK,outline=INK)
    d.ellipse((x-20,y-31,x+20,y-15),fill="#57647c",outline=INK)
    d.ellipse((x-14,y-28,x+14,y-18),fill="#20243b",outline="#b0c3cb")


def roofs(d,holes):
    # All metalwork sits on the upper surface of a closed compartment.
    for x,y in [(4,4),(11,4)]:
        if x<3 or y<2 or not holes[y-2:y+2,x-3:x+4].all():continue
        a=x*16+8;b=y*16+1
        lifeboat(d,a,b)
    for x,y in ((35,5),(28,5)):
        if holes[y-2:y+2,x-2:x+3].all():funnel(d,x*16+8,y*16+6)
    for x,y in ((3,21),(10,21),(23,21),(35,21),(42,21),(50,25),
                (3,10),(21,10),(39,10),(51,10)):
        if not holes[y-1:y+2,x-1:x+2].all():continue
        u,v=x*16+8,y*16+5
        d.rounded_rectangle((u-12,v-9,u+12,v+11),3,fill=INK)
        d.rounded_rectangle((u-11,v-8,u+11,v+8),3,fill="#93a9c0",outline="#ccdeeb")
        for i in range(-5,7,3):d.line((u-7,v+i,u+7,v+i),fill="#495770",width=2)


def promenade(d):
    # A compass at the end of the gangway, chevrons in the broad aisle.
    x,y=472,392
    for r,c in ((21,INK),(20,GOLD),(18,"#465b79"),(15,"#2f526c")):
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    anchor(d,x,y)
    for u in (98,246,410,532,695,801):
        for s in (-1,1):
            c="#9fb8cd" if s==1 else GOLD
            z=u+s*12
            d.line((z-s*4,259,z+s,264,z-s*4,269),fill=c,width=2)
        d.ellipse((u-2,262,u+2,266),fill=PALE)
    for x in (28,30):
        for y in (20,27):
            d.ellipse((16*x+6,16*y,16*x+10,16*y+4),fill=GOLD,outline=WOOD)


def visitor(d,pic,x,y,i,num):
    u=x*16+8
    v=y*16
    # Working surface in the north-west, clear of the portrait and sill.
    a=u-24;b=v-80
    label(d,u+6,v-96,num)
    if i==0:
        d.rectangle((a-13,b-7,a+13,b+3),fill="#426979",outline=INK)
        for j,c in ((-8,PALE),(0,"#f4ab8b"),(8,"#8cded8")):
            d.pieslice((a+j-4,b-6,a+j+4,b+3),210,330,fill=c)
            d.line((a+j-2,b-5,a+j,b-1,a+j+2,b-5),fill=c)
    elif i==1:
        for j in (-8,0,8):
            d.line((a+j,b+4,a+j+1,b-17,a+j+6,b-15),fill=INK,width=2)
            d.line((a+j,b+3,a+j+1,b-9),fill=GOLD)
            d.ellipse((a+j+2,b-14,a+j+5,b-10),fill=ORANGE,outline=INK)
        d.rectangle((a-13,b,a+13,b+5),fill="#cda879",outline=INK)
    elif i==2:
        d.rectangle((a-10,b-8,a+10,b+4),fill=CHALK,outline=INK)
        for j in (-7,7):
            d.rectangle((a+j-1,b-3,a+j+1,b+3),fill=SKY,outline=SLATE)
            d.line((a+j-1,b-4,a+j+1,b-4),fill=FIR)
        d.ellipse((a-4,b-5,a+3,b+2),fill=WINE,outline=WOOD)
        d.line((a-2,b-2,a,b-1,a+2,b-3),fill=CHALK)
    elif i==3:
        pic.paste(print_art(0,True).resize((26,13),Image.Resampling.NEAREST),(a-13,b-9))
        papers(d,u-24,v-29,ORANGE)
    elif i==4:
        cargo(d,a,b+3)
        d.line((a-5,b,a+5,b),fill=SKY,width=2)
    elif i==5:
        papers(d,a,b+1,WINE,True)
        d.line((a+5,b+4,a+11,b-6),fill=INK,width=2)
    elif i==6:
        line_map(d,a-13,b-10,26,True)
        blueprint(d,u-24,v-29)
    elif i==7:
        for j,c in ((-7,SKY),(2,"#f6afaf")):
            d.polygon([(a+j-4,b-4),(a+j+4,b-4),(a+j,b+5)],fill=GOLD,outline=WOOD)
            d.ellipse((a+j-5,b-12,a+j+5,b-3),fill=c,outline=INK)
            d.ellipse((a+j-4,b-11,a+j,b-9),fill=PALE)
    elif i==8:
        d.rectangle((a-11,b-8,a+10,b+4),fill="#597088",outline=INK)
        d.rectangle((a-7,b-10,a-3,b-8),fill=PALE,outline=INK)
        d.ellipse((a-4,b-7,a+6,b+3),fill=INK,outline=CHALK)
        d.ellipse((a-1,b-5,a+2,b-3),fill=SKY)
    elif i==9:
        line_map(d,a-13,b-10,26)
        papers(d,u-24,v-29,FIR,True)
    elif i==10:
        pic.paste(print_art(0,False).resize((26,13),Image.Resampling.NEAREST),(a-13,b-10))
        for j,c in ((-7,WINE),(0,FIR),(7,SKY)):d.ellipse((a+j-2,b,a+j+2,b+4),fill=c,outline=WOOD)
    elif i==11:
        d.polygon([(a-12,b-3),(a+13,b-3),(a+7,b+3),(a-7,b+3)],fill=ORANGE,outline=INK)
        d.polygon([(a,b-16),(a-9,b-5),(a,b-5)],fill=CHALK,outline=INK)
        d.polygon([(a+2,b-14),(a+8,b-6),(a+2,b-6)],fill=SKY,outline=INK)
    elif i==12:
        lamp(d,a,b+3)
        blueprint(d,u-24,v-29)
    elif i==13:
        for j in (-5,5):
            d.rounded_rectangle((a+j-3,b-9,a+j+3,b+2),2,fill=ORANGE,outline=INK)
            for h in (-6,-3,1):d.line((a+j-2,b+h,a+j+2,b+h),fill=CHALK)
    else:
        lamp(d,u+32,b+6)
