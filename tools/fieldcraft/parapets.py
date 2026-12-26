"""Retaining walls have a face, a coping and a darker return.

Keep the rendering on the cells that actually stop movement. Tall
factories occupy the deep lots behind town. Aqueducts and freestanding
piers need only a stone lip. One wall can be both, as the street turns.
"""
from PIL import ImageDraw
from .tiles import speckle,WET

FIRE=("#423644","#693f42","#944d43","#bc6b51","#e99360","#ffcb80")
OLD=("#493c4d","#694855","#8b5250","#ac6c55","#ca865c","#ffbd74")
PIER=("#38364c","#545166","#737889","#908e96","#b9babd","#efe7cb")
CITY=("#37334c","#464561","#626681","#8087a2","#aaaebf","#ebe2cb")
COAST=("#30394b","#535264","#716577","#957677","#c8927a","#ffc88f")
LICHEN=("#303844","#405157","#566a6b","#798985","#a0ad9b","#dfd692")
GLAZE=("#303448","#474961","#656d83","#909bb0","#c3dade","#f3ffff")
COPING=("#343349","#464156","#5b5871","#888799","#b6b4b5","#f8ddad")
RUIN={"galar_watchtower","galar_giant_mirror","galar_weald_altar"}
FOUNDRY={"galar_motostoke","galar_spikemuth","galar_tower_summit","galar_outskirts"}
FORT={"galar_hammer_hills","galar_hammerlocke"}
SEA={"alola_po","alola_17"}


def garage_roof(d,u,v,x,y,c,seed):
    """Standing seams run perpendicular to the gutter."""
    d.rectangle((u,v,u+15,v+15),fill=c[2])
    for a in (u+2,u+11):
        d.line((a,v,a,v+15),fill=c[1])
        d.line((a+1,v,a+1,v+15),fill=c[3])
    if y%2:
        d.line((u,v+12,u+15,v+12),fill=c[1])
        d.line((u+2,v+13,u+10,v+13),fill=c[3])
    if (x+2*(y//3))%4==0 and y%3==1:
        d.rectangle((u+1,v+3,u+14,v+12),fill=c[1],outline=c[0])
        d.line((u+2,v+4,u+13,v+4),fill=c[4])
        for i in (6,8,10):
            d.line((u+3,v+i,u+12,v+i),fill=c[3])
    if seed%6==3:d.line((u+5,v+5,u+6,v+5),fill=c[3])


def cap(d,u,v,c,back=False):
    if back:
        rows=(0,4,3,3,1,0)
    else:
        rows=(0,4,3,3,2,0)
    for j,i in enumerate(rows):d.line((u,v+j,u+15,v+j),fill=c[i])
    d.line((u+9,v+1,u+9,v+4),fill=c[2])
    d.line((u+10,v+1,u+10,v+3),fill=c[4])


def masonry(d,u,v,c,rise):
    d.rectangle((u,v,u+15,v+15),fill=c[1])
    for j in range(0,16,4):
        i=u+(10 if j%8 else 2)
        d.line((u,v+j,u+15,v+j),fill=c[3])
        d.line((u,v+j+1,u+15,v+j+1),fill=c[3 if rise else 2],width=2)
        for a in (i,i-8 if i>u+8 else i+8):
            d.line((a,v+j,a,v+j+2),fill=c[1])
            d.line((a+1,v+j,a+4,v+j),fill=c[4])
    if not rise:
        d.line((u,v+11,u+15,v+11),fill=c[0])
        d.line((u,v+12,u+15,v+12),fill=c[3])
        d.line((u,v+13,u+15,v+13),fill=c[2])
        d.line((u,v+14,u+15,v+14),fill=c[1])
        d.line((u,v+15,u+15,v+15),fill=c[0])


def mullion(d,x,y,c,t):
    d.rectangle((x-4,y,x+4,y+t),fill=c[2],outline=c[0])
    d.line((x-3,y+1,x-3,y+t-1),fill=c[4])
    d.line((x+2,y+2,x+2,y+t-2),fill=c[1],width=2)
    for j in range(5,t-4,6):
        d.line((x-3,y+j,x+3,y+j),fill=c[1])
        d.line((x-3,y+j+1,x,y+j+1),fill=c[3])
    for j in (0,t-4):
        d.rectangle((x-5,y+j,x+5,y+j+4),fill=c[2],outline=c[0])
        d.line((x-4,y+j+1,x+4,y+j+1),fill=c[4])
        d.line((x-4,y+j+2,x+3,y+j+2),fill=c[3])


def recess(d,u,v,c,golden,vent):
    d.rounded_rectangle((u+1,v-6,u+14,v+9),radius=5,fill=c[2],outline=c[0])
    d.rounded_rectangle((u+3,v-4,u+12,v+8),radius=4,fill=c[0],outline=c[1])
    for x in (u+4,u+9):
        d.rectangle((x,v-1,x+2,v+6),fill="#ffc369" if golden else "#437493")
        d.line((x,v,x,v+4),fill="#fff2a8" if golden else "#81b4be")
    for j in (2,5) if vent else (2,):
        d.line((u+4,v+j,u+11,v+j),fill=c[0],width=2 if vent else 1)
    d.line((u+2,v+9,u+13,v+9),fill=c[4])
    d.line((u+6,v-5,u+9,v-5),fill=c[4],width=2)


def render(p,im):
    if p.indoor:return
    import numpy as np
    walls=np.isin(p.land,("wall","brickwall")) & (p.road=="")
    if not walls.any():return
    d=ImageDraw.Draw(im,"RGBA")
    def present(x,y):
        return 0<=x<p.w and 0<=y<p.h and walls[y,x]
    factory=p.id in FOUNDRY
    ruin=p.id in RUIN
    frost=p.id.startswith("crown_")
    coast=p.id in SEA
    city=p.id in FORT
    for j,i in zip(*np.nonzero(walls)):
        x,y=int(i),int(j)
        v=16*y;u=16*x
        left=not present(x-1,y)
        right=not present(x+1,y)
        north=not present(x,y-1)
        south=not present(x,y+1)
        tall=south and not north
        brick=p.land[y,x]=="brickwall"
        c=GLAZE if frost else LICHEN if ruin else (COAST if coast else OLD if city else FIRE) if brick else CITY if city or factory else PIER
        trim=COPING if factory or coast else GLAZE if frost else c
        seed=speckle(x,y,p.salt)
        if p.h-1-y<2 and factory and y>0 and present(x,p.h-1):
            garage_roof(d,u,v,x,y,trim,seed)
            if north:cap(d,u,v,trim,True)
        elif south or not present(x,y+2):
            masonry(d,u,v,c,not south)
            if not south or north:
                cap(d,u,v,trim)
                d.line((u,v+6,u+15,v+6),fill=c[1])
            if south:
                if factory and tall and not left and not right and x%4 in (1,2):
                    recess(d,u,v,c,seed%5<2,p.id=="galar_tower_summit")
                if not ruin:
                    if tall and (left or right or x%6==2) or north and (left or right):
                        mullion(d,u+(5 if left else 10 if right else 8),v-(16 if tall else 0),trim,31 if tall else 15)
                if y+1<p.h and p.terrain((x,y+1)) not in WET:
                    d.rectangle((u,v+16,u+15,v+19),fill=(31,26,57,66))
                    d.line((u,v+20,u+15,v+20),fill=(34,29,50,34))
                if ruin or coast:
                    if seed%3==0:
                        for a in range(2,15,3):
                            for b in range((seed+a)%9):
                                d.line((u+a,v+b,u+a+2,v+b+1),fill=("#436158","#548359","#74ac56","#afc765")[(seed+b*5+a)%4])
                if city and tall and x%4==0:
                    d.polygon([(u+3,v-9),(u+12,v-9),(u+12,v+3),(u+7,v+9),(u+3,v+3)],fill="#67508b",outline=c[0])
                    d.line((u+6,v-7,u+6,v+3,u+8,v+4,u+10,v+1),fill="#f2bf73")
        else:
            garage_roof(d,u,v,x,y,trim if factory else c,seed)
            if north or (p.id in FORT and y%4==1):cap(d,u,v,trim,True)
        if left:
            d.line((u,v,u,v+15),fill=c[0])
            d.line((u+1,v+1,u+1,v+15),fill=c[4])
        if right:
            d.line((u+13,v+1,u+13,v+15),fill=c[1],width=2)
            d.line((u+15,v,u+15,v+15),fill=c[0])
    if p.id in LOTS or p.id in FORT:lots(p,im,walls)



# x span, y span and ridge colour. These are back buildings seen over
# the retaining wall, never a row of inaccessible front doors.
LOTS={
    "galar_motostoke":[(0,0,8,3,"rust"),(11,0,17,2,"slate"),(21,0,26,3,"rust"),(28,0,34,2,"teal")],
    "galar_spikemuth":[(0,0,4,3,"plum"),(8,0,15,4,"night"),(26,0,32,3,"wine"),(35,0,42,4,"plum"),
                       (0,25,5,30,"night"),(8,26,15,30,"wine"),(27,26,33,30,"night"),(38,26,42,30,"plum")],
}
GUTTER={"plum":("#30304a","#51395a","#794766","#9d5d75","#d68180"),
        "wine":("#48263f","#69364d","#934353","#b05862","#ffb78b"),
        "night":("#2d2b45","#383459","#4f5277","#726b95","#c5a5ac"),
        "rust":("#503140","#85423f","#b8583e","#db7451","#f6ac6c")}


def skylight(d,l,t,r,b,c):
    tilt=4
    d.rectangle((l-1,t+tilt,r+2,b+4),fill=c[1],outline=c[0])
    d.polygon([(l,t+tilt),(l+tilt,t),(r,t),(r,b),(l,b)],fill="#6e93ac",outline=c[0])
    for i in range(l+1,r):
        for j in range(t+1 if i>l+tilt else t+tilt,b):
            if (i+j)%17 in (0,1,5):d.point((i,j),fill="#88cec7")
    d.line((l+2,t+tilt,l+4,t+1,r-1,t+1),fill="#d2d9be")
    for x in range(l+7,r-3,7):
        d.line((x,t,x,b),fill=c[0],width=2)
        d.line((x+1,t+2,x+1,b-1),fill=c[3])
    d.line((l,b+1,r,b+1),fill=c[4])


def trunk(d,x,t,b,c):
    d.rectangle((x-8,t,x+8,b),fill=c[1],outline=c[0])
    d.rectangle((x-7,t+1,x+4,b-1),fill=c[2])
    d.line((x-6,t+1,x-6,b-1),fill=c[3],width=3)
    d.line((x-4,t+1,x-4,b-1),fill=c[4])
    for j in range(t,b-5,21):
        d.rectangle((x-10,j,x+10,j+5),fill=c[2],outline=c[0])
        d.line((x-9,j+1,x+7,j+1),fill=c[4])
        for i in (-7,6):
            d.line((x+i,j+2,x+i,j+4),fill=c[1],width=2)
            d.point((x+i,j+2),fill=c[4])


def lots(p,im,walls):
    from .bungalows import hip,ROOFS,chimney
    from .waymarks import loop
    d=ImageDraw.Draw(im)
    for i,(l,t,r,b,name) in enumerate(LOTS.get(p.id,())):
        if not walls[t:b+1,l:r+1].all():raise ValueError(("yard on street",p.id,l,t,r,b))
        c=GUTTER[name] if name in GUTTER else ROOFS[name]
        x,z=l*16+3,r*16+13
        y=t*16+5
        h=(b+1)*16-9
        if t>0:
            # These extend in front of the camera at the southern boundary.
            y+=i%2*11;h+=18
        else:y-=4+8*(i%2)
        hip(im,x,y,z,h,c,metal=i%3==0)
        if z-x>=90:
            for u in range(x+18,z-29,36):
                skylight(d,u,y+14,u+22,min(h-6,y+28),c)
        if i%3 and t>0:
            chimney(im,z-19,y+8)
            if i%3==2:chimney(im,z-32,y+8)
        if i%2==0:
            for u in (x+5,z-7):
                d.line((u,h-16,u,h+4),fill=c[0],width=2)
                d.line((u+1,h-15,u+1,h+1),fill=c[3])
    if p.id in LOTS:
        steel=ROOFS["slate"]
        copper=("#422c42","#855044","#aa6751","#de9461","#ffd789")
        steam=[(1,5,12),(37,6,14),(19,0,3)] if p.id=="galar_motostoke" else [
                (1,5,21),(40,7,24),(6,0,4),(35,26,30)]
        for i,(x,t,b) in enumerate(steam):
            assert walls[t:b+1,x-1:x+2].all(),(p.id,x,t,b)
            for offset,c in ((-8,copper),(10,steel)):
                trunk(d,16*x+8+offset,t*16,(b+1)*16-3,c)
            for y in range(t,b,5):
                u=x*16+8;v=y*16+14
                d.rectangle((u-20,v-3,u+20,v+4),fill=steel[2],outline=steel[0])
                d.line((u-19,v-2,u+19,v-2),fill=steel[4])
                loop(d,u,v,9,ROOFS["rust"])
                d.ellipse((u-3,v-3,u+3,v+3),fill=copper[3],outline=steel[0])
                for s in (-1,1):
                    d.line((u+s*3,v,u+s*7,v),fill=copper[2],width=2)
        if p.id=="galar_spikemuth":
            for x in (2,41):
                d.line((16*x+5,14*16,16*x+5,19*16),fill="#37244d",width=4)
                d.line((16*x+5,14*16,16*x+5,19*16),fill="#e26c9c",width=2)
    if p.id in FORT:
        for x,y in ((3,0),(13,0),(23,0),(37,0)) if p.id.endswith("locke") else ((5,0),(16,0),(30,0),(41,0)):
            if not walls[y:y+4,x-2:x+3].all():continue
            # Broad bastions and battlements break the outline on both sides of the gate.
            c=CITY
            l=x*16-22;r=x*16+37
            d.rectangle((l,1,r,61),fill=c[1],outline=c[0])
            for j in range(6):
                v=3+j*9
                d.rectangle((l+2,v,r-2,v+7),fill=c[2])
                d.rectangle((l+3,v,r-10,v+7),fill=c[3])
                d.line((l+4,v,r-11,v),fill=c[4])
                for u in range(l+5+9*(j%2),r-2,18):d.line((u,v,u,v+7),fill=c[1])
            for u in (l+12,r-21):
                d.rounded_rectangle((u,23,u+7,42),radius=3,fill=c[0],outline=c[1])
                d.line((u+1,43,u+7,43),fill=c[4])
            for j in (9,54):
                d.rectangle((l-3,j,r+3,j+8),fill=c[2],outline=c[0])
                d.line((l-2,j+2,r+2,j+2),fill=c[4],width=2)
            for u in range(l-3,r,17):
                d.rectangle((u,0,u+12,9),fill=c[3],outline=c[0])
                d.line((u+2,2,u+11,2),fill=c[4],width=2)
