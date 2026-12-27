#!/usr/bin/env python3
"""Draw the small field menu symbols on a native 20 px grid."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1]/'assets/ui/field/trail_icons.png'
EDGE,DEEP,STEEL,PALE,IVORY='#223b47','#415968','#7ca1a6','#bddaca','#fff9d9'
LEAF,MINT,PINE='#4ab78b','#bbed9c','#187568'
RED,ROSE,RUST='#ff8063','#ffc890','#a54347'
BLUE,ICE,SEA='#6ca9e6','#c2f7ec','#4d618e'
GOLD,LIGHT,OCHRE='#eda947','#ffea86','#a46044'


def symbols():
    cells=[]
    def fresh():
        nonlocal d
        cells.append(Image.new('RGBA',(20,20)))
        d=ImageDraw.Draw(cells[-1])
    def box(coords,fill,r=1,stroke=EDGE):
        d.rounded_rectangle(coords,r,fill,stroke)
    def gem(x,y,r,c,lit=IVORY):
        d.ellipse((x-r,y-r,x+r,y+r),c,EDGE)
        d.point((x-1,y-1),lit)
    def line(*coords,col=EDGE):d.line(coords,col)

    d=None
    # Pocket catalogue. Latch on the right, with an inset glass lens.
    fresh()
    box((3,1,15,18),RUST,2)
    box((3,1,15,16),RED,2)
    line(5,3,5,14,col=ROSE)
    gem(8,6,3,BLUE);line(7,7,9,7,col=SEA)
    box((13,9,17,12),GOLD)
    for y in (12,14):line(7,y,10,y,col=RUST)
    # Trio
    fresh()
    for x,y,c in [(5,7,BLUE),(14,7,LEAF),(10,11,RED)]:
        gem(x,y,4,c)
        line(x-2,y+2,x+2,y+2,col=IVORY)
        line(x-3,y,x+3,y);d.point((x,y),IVORY)
    # Travel pack
    fresh()
    box((7,1,12,6),PINE)
    for x in (1,14):box((x,9,x+4,16),GOLD)
    box((3,4,16,18),PINE,3)
    box((4,4,15,16),LEAF,2,None)
    box((3,3,16,10),LEAF,2)
    line(5,5,13,5,col=MINT)
    box((8,8,11,12),LIGHT)
    line(6,14,13,14,col=PINE)
    # Computer
    fresh()
    box((2,13,17,17),STEEL)
    box((2,2,17,14),PALE,2)
    box((4,4,15,11),SEA)
    box((5,5,14,9),BLUE,0,None)
    line(6,8,9,5,col=ICE);line(9,8,12,5,col=ICE)
    line(5,16,14,16);d.point((14,13),PINE)
    # Toolkit
    fresh()
    box((6,2,13,8),LIGHT);box((8,4,11,7),IVORY)
    box((1,6,18,17),OCHRE,2)
    box((1,6,18,11),GOLD,2)
    line(3,8,16,8,col=LIGHT)
    for x in (4,12):box((x,10,x+3,13),PALE)
    # Save
    fresh()
    box((3,1,16,18),SEA)
    box((4,3,15,16),BLUE,1,None)
    box((6,1,14,7),STEEL);line(11,3,11,5,12,5,12,3)
    box((5,10,14,18),IVORY)
    line(7,13,12,13,col=STEEL);line(7,15,11,15,col=STEEL)
    # Sliders
    fresh()
    for x,y,c in [(4,7,GOLD),(10,12,BLUE),(16,5,LEAF)]:
        box((x-1,2,x+1,17),PALE)
        box((x-3,y-2,x+3,y+2),c)
        line(x-1,y-1,x+1,y-1,col=IVORY)
    # Return
    fresh()
    d.polygon([(9,2),(1,9),(9,16),(9,12),(13,12),(15,14),(15,17),(18,16),
               (18,10),(15,7),(9,7)],LEAF,EDGE)
    line(4,9,8,6,col=MINT);line(9,9,14,9,col=MINT)
    # Compass
    fresh()
    gem(10,3,2,GOLD)
    gem(10,10,8,GOLD);gem(10,10,6,ICE)
    d.polygon([(6,14),(9,9),(14,6),(11,11)],SEA,EDGE)
    line(10,10,14,6,col=RED);d.point((10,10),IVORY)
    # Bicycle
    fresh()
    for x in (5,15):gem(x,13,4,STEEL);gem(x,13,3,IVORY)
    line(5,13,8,7,14,7,10,13,5,13,col=RUST)
    line(10,13,7,5,col=RED);line(5,5,8,5)
    line(15,13,12,4,16,4)
    # Field manual
    fresh()
    box((1,4,18,16),PINE)
    for x in (1,10):
        box((x,3,x+8,14),IVORY)
        line(x+2,6,x+5,6,col=GOLD)
        for y in (9,11):line(x+2,y,x+5,y,col=STEEL)
    # Pencil
    fresh()
    d.polygon([(2,17),(4,11),(13,2),(17,3),(18,6),(8,16)],GOLD,EDGE)
    line(5,12,8,15);line(6,11,12,5,col=LIGHT)
    line(11,5,15,9);line(13,4,16,7,col=RED)
    d.polygon([(2,17),(3,14),(5,16)],EDGE)
    # Paired gems
    fresh()
    for x,y,c in [(7,8,BLUE),(12,11,RED)]:
        d.polygon([(x,y-6),(x+5,y),(x,y+6),(x-5,y)],c,EDGE)
        line(x-2,y,x,y-3,col=IVORY)
    # Local activities
    fresh()
    box((3,2,16,17),RUST)
    box((4,2,15,15),RED,0,None)
    line(5,4,14,4,col=ROSE)
    d.polygon([(10,5),(11,8),(14,8),(12,10),(13,13),(10,11),(7,13),(8,10),(6,8),(9,8)],LIGHT)
    # Registered tool
    fresh()
    gem(9,9,7,PINE);gem(9,9,5,LEAF)
    d.polygon([(8,4),(12,4),(10,8),(13,8),(7,15),(9,10),(6,10)],LIGHT)
    # Chest
    fresh()
    box((2,5,17,17),OCHRE,2);box((2,4,17,10),GOLD,2)
    line(4,6,15,6,col=LIGHT)
    for x in (4,14):line(x,11,x,15,col=GOLD)
    box((8,9,11,13),LIGHT)
    # Three cuts in a copper shield, and a shoe kicking up dust.
    fresh()
    d.polygon([(2,3),(9,1),(17,3),(17,9),(14,15),(9,18),(4,15),(2,9)],RUST,EDGE)
    d.polygon([(3,4),(9,2),(16,4),(16,9),(13,14),(9,16),(5,14),(3,9)],RED)
    for x in (4,7,10):
        line(x,12,x+4,5,col=OCHRE)
        line(x+1,12,x+5,5,col=LIGHT)
    fresh()
    line(2,8,5,8,col=SEA)
    line(1,11,3,11,col=SEA)
    d.polygon([(4,14),(8,5),(13,6),(12,10),(17,12),(18,15),(17,16),(4,16)],BLUE,EDGE)
    line(6,14,16,14,col=IVORY)
    line(8,7,11,8,col=ICE)
    line(8,9,11,10,col=IVORY)
    return cells


if __name__=='__main__':
    art=symbols()
    strip=Image.new("RGBA",(20*len(art),20))
    for i,cell in enumerate(art):strip.paste(cell,(20*i,0))
    strip.save(OUT)
