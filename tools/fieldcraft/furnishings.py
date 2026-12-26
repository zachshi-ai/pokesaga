"""Small field objects. Each token is anchored to one interaction cell.

These drawings live with existing Emerald field props. They have their own
contact shadow and never get the two-foot ellipse reserved for people.
"""
from PIL import Image,ImageDraw
from .tiles import ROOT, sprite

FIELD=ROOT/"assets/emerald/field"
INK="#41425a"
WOOD="#a5704e"
SHADE="#774f43"
LIT="#e4b579"
PAPER="#fff0bc"
GOLD="#e8af4a"
STEEL="#636e85"
GLASS="#71cfde"


def canvas(height=18, width=16):
    pic=Image.new("RGBA",(width,height))
    d=ImageDraw.Draw(pic)
    d.ellipse((1,height-4,width-2,height-1),fill=(51,45,59,93))
    return pic,d


def mooring_post():
    pic,d=canvas(12)
    d.ellipse((1,5,14,10),fill=INK)
    d.ellipse((2,5,13,8),fill="#8a7766")
    d.rectangle((5,3,10,7),fill=INK)
    d.line((6,3,6,7),fill="#9597a0")
    d.rectangle((3,2,12,4),fill=INK)
    d.ellipse((3,0,12,3),outline=INK,fill="#acbcca")
    d.line((6,1,9,1),fill="#f8f6ce")
    d.line((4,6,7,5),fill="#deb980")
    return pic


def mailbox():
    pic,d=canvas(20)
    d.rectangle((6,9,9,18),fill=INK)
    d.rectangle((7,11,8,17),fill=WOOD)
    d.line((7,14,7,17),fill=LIT)
    d.rounded_rectangle((1,3,14,13),radius=2,fill="#924453",outline=INK)
    d.rounded_rectangle((1,3,11,12),radius=2,fill="#e35d50",outline=INK)
    d.rectangle((3,2,10,4),fill="#c64d4c",outline=INK)
    d.line((3,4,10,4),fill="#ffa275")
    d.line((2,5,2,10),fill="#f38362")
    d.line((3,7,9,7),fill=INK,width=2)
    d.line((5,10,8,10),fill=PAPER)
    d.rectangle((12,1,13,8),fill=INK)
    d.rectangle((12,0,15,4),fill=GOLD,outline=INK)
    return pic


def soil(stage):
    pic,d=canvas(22)
    d.ellipse((0,11,15,20),fill="#764b40",outline="#674d41")
    d.ellipse((1,11,14,18),fill="#ae7550",outline="#d59a66")
    for x,y in ((2,15),(7,16),(10,13),(12,15),(5,13)):
        d.line((x,y,x+1,y),fill=SHADE)
        d.point((x,y+1),fill=LIT)
    if stage=="soil":return pic
    d.line((8,15,8,6),fill="#5b5637",width=2)
    d.line((8,14,8,7),fill="#a5b34d")
    for x,y in ([(2,8),(8,6)] if stage=="seed" else [(1,7),(8,7),(3,3),(7,1)]):
        d.ellipse((x,y,x+6,y+5),fill="#328849",outline="#304e43")
        d.ellipse((x+1,y+1,x+5,y+3),fill="#65b449")
        d.line((x+1,y+2,x+3,y+1),fill="#b7d962")
    if stage=="ripe":
        for x,y in ((3,6),(9,4),(7,9)):
            d.ellipse((x,y,x+4,y+4),fill="#c54642",outline="#634251")
            d.line((x+1,y+1,x+2,y+1),fill="#ffe587")
    return pic


def gate():
    pic,d=canvas(23)
    d.rectangle((0,0,15,21),fill="#764551",outline=INK)
    for x in (1,8):
        d.rectangle((x,2,x+6,19),fill="#904450",outline="#593444")
        d.line((x+1,3,x+5,3),fill="#d5785a")
        d.rectangle((x+1,5,x+5,16),outline="#aa5553")
    for y in (1,17):
        d.rectangle((0,y,15,y+2),fill=GOLD,outline=SHADE)
        d.line((2,y+1,12,y+1),fill=PAPER)
    d.polygon(((7,6),(12,10),(7,14),(3,10)),fill=GOLD,outline=SHADE)
    d.line((7,9,7,11),fill=INK,width=2)
    return pic


def snowball():
    pic,d=canvas(16)
    d.ellipse((0,0,15,14),fill="#7da3bf",outline="#456583")
    d.ellipse((1,1,13,11),fill="#bfdbed")
    d.ellipse((2,1,11,8),fill="#ecfafd")
    d.line((3,4,5,2,7,2),fill="white")
    d.line((7,11,9,10),fill="#9cc1da")
    d.point((12,7),fill="#93b7d7")
    return pic


def book(green=False):
    pic,d=canvas(13)
    d.polygon([(0,4),(3,0),(14,0),(15,8),(12,12),(0,11)],fill=INK)
    d.rectangle((1,6,12,10),fill="#c59060")
    d.rectangle((2,7,11,9),fill=PAPER)
    d.polygon([(1,5),(4,1),(13,1),(12,7),(1,7)],fill="#439557" if green else "#b14e43",outline=SHADE)
    d.line((4,3,10,3),fill=PAPER)
    d.line((5,4,9,4),fill=GOLD)
    d.line((9,8,9,11),fill="#b9514d")
    return pic


def message():
    pic,d=canvas(17)
    d.polygon([(5,4),(8,4),(8,7),(11,9),(11,14),(3,14),(3,8),(5,7)],fill=GLASS,outline=INK)
    d.polygon([(4,9),(9,8),(10,11),(5,13)],fill=PAPER,outline=WOOD)
    d.line((4,8,4,10),fill="white")
    d.rectangle((5,2,8,5),fill=GLASS,outline=INK)
    d.line((6,1,7,1),fill=SHADE)
    d.line((6,2,7,2),fill=LIT)
    d.line((12,3,12,7),fill="#ffffbe")
    d.line((10,5,14,5),fill="#fffdd2")
    return pic


def panel(kind):
    pic,d=canvas(16)
    d.rectangle((0,2,15,14),fill="#485366",outline=INK)
    d.rectangle((1,1,14,12),fill="#858ba0",outline=INK)
    d.rectangle((2,2,13,11),fill="#c5c6cc")
    d.rectangle((3,3,12,10),fill=STEEL)
    if kind=="dial":
        d.arc((4,3,11,10),45,315,fill=PAPER,width=2)
        d.polygon([(7,6),(12,3),(12,7)],fill=GOLD)
    elif kind=="prism":
        for x,y,c in ((4,4,"#fd8376"),(8,4,GLASS),(4,7,GOLD),(8,7,"#9ade71")):
            d.rectangle((x,y,x+2,y+2),fill=c)
    elif kind=="button":
        for x,c in ((3,"#f46b66"),(8,"#5eaafa")):
            d.ellipse((x,4,x+4,9),fill=c)
            d.line((x+1,5,x+2,5),fill=PAPER)
    else:
        d.polygon([(7,3),(12,7),(7,10),(3,7)],fill="#9c82ce",outline="#bdeefd")
        d.rectangle((6,6,8,7),fill="#f9f9fe")
    return pic


def artifact(kind):
    pic,d=canvas(18)
    if kind in ("clue","puddle"):
        if kind=="puddle":d.ellipse((1,10,14,16),fill="#80c7da",outline="#55768d")
        for x,y,r in [(7,7,5),(12,11,2),(3,12,2)]:
            d.line((x-r,y,x+r,y),fill="#fffdda")
            d.line((x,y-r,x,y+r),fill="#fffdda")
            d.rectangle((x-1,y-1,x+1,y+1),fill=GOLD)
    elif kind=="fragment":
        d.ellipse((0,11,15,16),fill="#443845")
        d.polygon([(1,13),(3,6),(8,3),(10,10),(7,14)],fill="#b29b84",outline=INK)
        d.line((4,7,8,4,9,8),fill=PAPER)
        d.line((4,8,6,10,8,9),fill="#716268")
        d.polygon([(8,14),(11,9),(14,10),(15,13)],fill="#947e6b",outline=INK)
        d.point((12,10),fill=GOLD)
    elif kind=="horn":
        d.rectangle((7,4,9,16),fill=STEEL,outline=INK)
        d.polygon([(0,1),(9,4),(14,4),(14,9),(9,9),(0,12)],fill="#aabac8",outline=INK)
        d.ellipse((0,1,5,12),fill="#606879",outline=INK)
        d.line((2,4,2,7),fill=GOLD)
        d.line((7,5,11,5),fill=PAPER)
    else:
        d.rectangle((0,1,15,16),fill="#867573",outline=INK)
        d.rectangle((1,1,13,14),fill="#b29b84")
        for y in (1,6,11):
            d.line((1,y,14,y),fill="#786762")
            d.line((1,y+1,12,y+1),fill="#d2b898")
            x=9 if y==6 else 5
            d.line((x,y,x,y+4),fill="#786762")
        if kind=="relief":
            d.ellipse((2,2,13,14),fill="#786762",outline=PAPER)
            d.polygon(((3,10),(6,6),(8,8),(10,6),(12,10)),fill=LIT)
            d.point((8,4),fill=GOLD)
    return pic


def glass():
    """A recessed pair of doors in the 20 px shop threshold."""
    pic=Image.new("RGBA",(20,20))
    d=ImageDraw.Draw(pic)
    d.rectangle((0,0,19,19),fill="#385675")
    d.rectangle((1,1,18,17),fill="#406792")
    d.line((1,2,18,2),fill="#83b7d8")
    for x in (2,10):
        d.rectangle((x,4,x+7,16),fill="#75b1c9",outline="#354f75")
        d.polygon([(x+1,7),(x+3,5),(x+6,5),(x+1,10)],fill="#abd6df")
        d.line((x+1,12,x+6,7),fill="#8dc4d4")
        d.line((x+1,14,x+6,14),fill="#5485a8")
    d.line((8,10,8,12),fill=PAPER)
    d.line((11,10,11,12),fill=PAPER)
    d.line((0,18,19,18),fill="#c2cad5")
    return pic


def create():
    objects={"bollard":mooring_post(),"glass":glass(),"mailbox":mailbox(),"berry_soil":soil("soil"),"berry_seed":soil("seed"),
        "berry_ripe":soil("ripe"),"gate":gate(),"snowball":snowball(),
        "book":book(),"green_book":book(True),"bottle":message()}
    objects.update({k:panel(k) for k in ["prism","button","dial","warp"]})
    objects.update({k:artifact(k) for k in ["clue","puddle","horn","relief","wall","fragment"]})
    for n in (769,771):
        # Reuse the owner's existing party art. Trim transparent margins
        # so a single interaction cell is not taller than its neighbours.
        im=sprite("res://assets/party/%d.png"%n)
        im=im.crop(im.getbbox())
        im.thumbnail((22,22),Image.Resampling.NEAREST)
        objects["mon_"+str(n)]=im
    for key,pic in objects.items():
        pic.save(FIELD/("field_"+key+".png"), optimize=True)


if __name__=="__main__":
    create()
