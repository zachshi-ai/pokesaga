"""The turbine hall and steel mill. Keep equipment off the walkways."""
from functools import lru_cache
from PIL import Image, ImageDraw

from .native import street,coords
from .tiles import speckle
from .neighbours import station
from .caverns import tracks,exclude_void
from .karst import snug

# Read at the centres of the existing pink triangles. The rendering and
# field controller share these local coordinates.
ARROWS={
    "left":[(11, 3), (32, 6), (24, 7), (41, 8), (46, 8), (48, 15), (42, 16), (13, 17), (37, 20), (41, 20), (45, 20), (47, 21), (47, 23), (17, 24), (44, 24), (10, 25), (13, 25), (47, 25)],
    "right":[(30, 3), (36, 4), (41, 4), (4, 9), (41, 11), (18, 13), (30, 13), (6, 17), (15, 22), (20, 22), (43, 22)],
    "up":[(32, 10), (2, 12), (4, 13), (16, 13), (32, 13), (2, 17), (4, 17), (16, 17), (18, 17), (6, 20), (33, 20), (42, 20), (18, 22), (25, 22), (32, 22), (45, 22), (41, 23), (6, 24), (43, 25), (32, 26)],
    "down":[(46, 4), (36, 8), (48, 11), (20, 16), (25, 16), (29, 16), (50, 18), (44, 21), (29, 22)],
}

INK="#292a40"
DARK="#151a2c"
MINT="#7ae0d1"
GOLD="#ffc555"
LIT="#fff2a7"


def survey(key,doc):
    exclude_void(doc,single=True)
    if key.endswith("ironworks_building"):
        installed={str(y*doc["size"][0]+x):d for d,c in ARROWS.items() for x,y in c}
        assert len(installed)==58
        doc["spin_tiles"]=installed


@lru_cache(None)
def plate(i,warm):
    shade,base,light,joint=("#776b6d","#a0948a","#b1a599","#8f817b") if warm else ("#8494a9","#abc6c8","#c7ddda","#9db4c1")
    tile=Image.new("RGBA",(16,16),base)
    d=ImageDraw.Draw(tile)
    d.line((0,15,15,15,15,0),fill=joint)
    d.line((0,15,0,0,14,0),fill=light)
    if warm:
        for v in (2,12):
            d.point((2,v),fill=shade)
            d.point((3,v+1),fill=light)
        if i%4==1:
            d.line((7,8,9,6),fill=joint)
            d.line((7,11,10,8),fill=joint)
    elif i%7==0:d.line((2,8,8,2),fill="#b8d2d3")
    return tile


def shell(pic,p,warm=False):
    pic.paste(DARK,(0,0,pic.width,pic.height))
    d=ImageDraw.Draw(pic)
    for x,y in coords(p.dry):
        u=16*x;v=16*y
        pic.paste(plate(speckle(x,y,119)%12,warm),(u,v))
        if p.fixed[y-1,x]:d.rectangle((u,v,u+15,v+2),fill="#695e64" if warm else "#7c96a4")
        if p.fixed[y,x-1]:d.line((u,v,u,v+15),fill="#7a6864" if warm else "#91a6ae")
    l,t,r,b=(1,2,52,27) if warm else (0,2,23,17)
    dark,shade,mid,lit,glint=("#402d41","#703d43","#bf6046","#df8654","#f5ae68") if warm else ("#253752","#375471","#4d8085","#7fbebb","#cce5d5")
    for y in range(t,b+1):
        for x in range(l,r+1):
            if not p.fixed[y,x]:continue
            u=x*16;v=y*16
            top=y<=t or not p.fixed[y-1,x]
            face=y<b and not p.fixed[y+1,x]
            d.rectangle((u,v,u+15,v+15),fill=shade)
            if face:
                d.rectangle((u,v+10,u+15,v+14),fill=dark)
                d.line((u,v+14,u+15,v+14),fill=mid)
            d.rectangle((u+1,v+(1 if top else 0),u+15,v+(9 if face else 15)),fill=mid)
            if top or face:
                d.rectangle((u,v+1,u+15,v+6),fill=lit)
                d.line((u,v+1,u+15,v+1),fill=glint)
                for s in (2,13):d.point((u+s,v+3),fill=shade)
            if face and x%2==1:
                for s in (5,7,9):d.line((u+s,v+9,u+s,v+12),fill=shade)
    return d


def duct(d,l,t,r,b,hot=False):
    assert l==r or t==b
    dx=int(l!=r);dy=1-dx
    def point(a,v):return (l*16+8+dx*a-dy*v,t*16+8+dy*a+dx*v)
    length=max(r-l,b-t)*16+6
    for n,c in enumerate([INK,"#726376","#a1979b","#e6c4a6","#ba9992","#ac8c85","#886b78","#6b5166",INK] if hot else
                         [INK,"#4b6880","#8aaab3","#deead6","#a2c3c4","#86aeb4","#719296","#506a80",INK]):
        d.line([point(-5,n-4),point(length,n-4)],fill=c)
    for j in sorted(set(range(0,length,24))|{length-3}):
        for a,c in enumerate((INK,"#958695","#d0d0be","#67697a",INK)):
            d.line([point(j+a-2,-5),point(j+a-2,5)],fill=c)


def pad(d,x,y,direction):
    u=x*16;v=y*16
    d.rectangle((u,v,u+15,v+15),fill=INK)
    d.rectangle((u+1,v+1,u+14,v+14),fill=GOLD)
    d.line((u+1,v+13,u+1,v+1,u+14,v+1),fill=LIT)
    d.line((u+1,v+14,u+14,v+14,u+14,v+2),fill="#bb553b")
    dx,dy={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}[direction]
    for a in (-4,1):
        for j,c in ((1,"#803039"),(0,"#b9383c")):
            d.line([(u+8+dx*(a+i)-dy*z,v+7+dy*(a+i)+dx*z+j) for i,z in ((0,-4),(3,0),(0,4))],fill=c,width=2)


def vent(d,x,y):
    u=x*16+8;v=y*16+8
    for r,c in ((14,INK),(13,"#4d5a72"),(11,"#748899"),(10,"#203959"),(9,"#334965")):
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    for i,j in ((1,0),(0,1),(-1,0),(0,-1)):
        def pt(a,b):return u+i*a-j*b,v+j*a+i*b
        d.polygon([pt(1,1),pt(6,-5),pt(9,-1),pt(7,3)],fill="#76b7bb",outline="#b6e1d6")
    d.ellipse((u-3,v-3,u+3,v+3),fill="#ffbb68",outline=INK)


def kiln(d):
    # The old tall stack occluded the walkable north edge and the spin
    # tiles on either side. Contain the entire 3x4 plant in its footprint.
    u=22*16+8;v=17*16
    d.rectangle((u-24,v,u+23,v+63),fill="#422934",outline=INK)
    for a in (-22,17):
        d.rectangle((u+a,v+1,u+a+4,v+62),fill="#c97747",outline=INK)
        for i in range(1,62,9):
            d.line((u+a+1,v+i,u+a+3,v+i+3),fill=GOLD,width=2)
    d.rectangle((u-17,v+9,u+16,v+57),fill="#954941",outline=INK)
    for a in (-15,-10,8,13):
        d.rectangle((u+a,v+11,u+a+2,v+50),fill="#713945",outline="#522e3e")
    for b in (22,27,52):
        d.rectangle((u-18,v+b,u+17,v+b+4),fill="#895151",outline=INK)
        d.line((u-16,v+b+1,u+16,v+b+1),fill="#e1a365")
    for a,b,c in [(18,9,INK),(16,8,"#ba7b5c"),(13,6,"#573944"),(11,4,"#dd5434"),(8,3,"#ffa139"),(5,2,LIT)]:
        d.ellipse((u-a,v+10-b,u+a,v+10+b),fill=c)
    for j in (-14,13):
        d.line((u+j,v+5,u+j,v+13),fill="#eed3a0",width=2)
    d.rounded_rectangle((u-12,v+33,u+12,v+51),radius=5,fill="#452c38",outline="#cc9159",width=2)
    d.rounded_rectangle((u-9,v+37,u+9,v+50),radius=4,fill="#c93929",outline=INK)
    for c,off in [("#f87826",0),("#ffd84b",3),("#fff69b",6)]:
        d.polygon([(u-8,v+48),(u-5,v+39+off),(u-3,v+45),(u+1,v+36+off),(u+4,v+45),
                   (u+7,v+40+off),(u+8,v+48)],fill=c)
    for j in (-8,-3,2,7):d.line((u+j,v+45,u+j,v+50),fill="#6e4140")
    d.rectangle((u-15,v+56,u+14,v+60),fill="#4c3745",outline=INK)
    for i in (-11,-5,1,7):d.line((u+i,v+58,u+i+3,v+58),fill=GOLD)


def exit_grate(d,x,y):
    u=x*16;v=y*16
    d.rectangle((u-5,v+12,u+20,v+20),fill=DARK)
    d.rectangle((u-2,v,u+17,v+15),fill="#984344",outline=INK)
    for i in (4,9):d.line((u+3,v+i,u+8,v+i+3,u+13,v+i),fill=LIT,width=2)


@street("sinnoh","fuego_ironworks_building","basalt","basalt",survey=survey)
def mill(p):
    tracks(p)
    p.retire_sheet('5e0903a4')
    p.indoor=True
    snug(p)
    def floor(pic):
        d=shell(pic,p,True)
        for a in ((2,2,10,2),(23,4,23,6),(32,5,45,5),(18,11,28,11),(35,8,35,15),
                  (10,9,10,15),(5,17,5,24),(17,15,17,20),(19,23,25,23),(32,27,41,27)):
            l,t,r,b=a
            if p.fixed[t:b+1,l:r+1].all():duct(d,*a,hot=True)
        for direction,cells in ARROWS.items():
            for x,y in cells:
                assert p.dry[y,x]
                pad(d,x,y,direction)
        kiln(d)
        exit_grate(d,26,26)
    p.depth.append(floor)
    p.linking([(26,26),(26,24),(25,25)])


@street("sinnoh","valley_windworks_building","quay","quay",survey=survey)
def turbine(p):
    tracks(p)
    p.indoor=True
    snug(p)
    station(p,{"LITTLE_GIRL":(20,3)})
    next(n for n in p.npcs if n["local_id"]=="LOCALID_SCIENTIST_PAPA")["facing"]="left"
    def floor(pic):
        d=shell(pic,p)
        # A narrow service aisle through the lobby and around the generators.
        for l,t,r,b in ((1,14,19,15),(1,4,3,14),(3,6,7,7),(7,4,15,5),(13,6,21,7)):
            for y in range(t,b+1):
                for x in range(l,r+1):
                    if not p.dry[y,x]:continue
                    u=x*16;v=y*16
                    d.rectangle((u,v,u+15,v+15),fill="#76a7b4")
                    d.line((u,v+15,u+15,v+15),fill="#739cad")
        for x in range(5,20):
            for i in range(3):
                d.rectangle((x*16+5+3*i,178,x*16+6+3*i,186),fill="#2d3f5c")
        duct(d,5,13,22,13)
        duct(d,23,5,23,11)
        for x in (7,12,17):vent(d,x,12)
        for x in (19,22):
            u=x*16
            d.rectangle((u,158,u+14,162),fill="#354555",outline=INK)
            d.line((u+3,160,u+8,160),fill=MINT)
        for y in (14*16+2,16*16-3):
            d.line((63,y,318,y),fill="#b0dad4",width=2)
        for x in (5,18):
            u=16*x
            for i in (3,8):
                d.line((u+i+3,14*16+12,u+i,15*16,u+i+3,15*16+4),fill="#d6ebe0",width=2)
        exit_grate(d,12,16)
    p.depth.append(floor)
    p.linking([(12,16),(2,15),(2,8),(5,6),(8,4),(14,5),(19,6),(20,4),(21,8)])
