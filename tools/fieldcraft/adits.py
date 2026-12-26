"""Working mine, abandoned tunnel and underground portages in Sinnoh."""
from PIL import ImageDraw
from .tiles import speckle
from .native import street
from .karst import chamber,daylight,tooth,vein,stair
from .vaults import side_arch,lintel,WALLS,INK,GOLD,BONE
from .caverns import tracks,drops,exclude_void


def gallery_survey(k,doc):
    k=k.removeprefix('sinnoh_')
    if k=="oreburgh_gate_b1f":
        exclude_void(doc,exclude=[(52,3)])
        # Two opposed pairs. The landing is also the approach from the
        # other side. Short and long clearances use the same bicycle.
        doc["platinum_ramps"]=[[x,11,a,11] for x,a in [(36,32),(32,36),(26,24),(24,26)]]
    if k=="oreburgh_mine_b2f":
        exclude_void(doc,single=True)
    if k=="ravaged_path":
        exclude_void(doc,exclude=[(0,0),(29,18),(0,27)])


def bridge_lip(d,x,y,sign,short):
    u=x*16+8;v=y*16+8
    def dot(a,b):return (u+a*sign,v+b)
    stop=15 if short else 22
    for a in range(5,stop+1):
        d.line([dot(a,-7),dot(a,7)],fill=("#7d4b3c","#ae6941","#e19946")[(a-5)*3//(stop-4)])
    for b in (-7,6):
        d.line([dot(5,b),dot(stop,b)],fill="#552e38",width=2)
        d.line([dot(6,b-1),dot(stop-1,b-1)],fill="#f0ad58")
        for i in (6,stop-1):d.point(dot(i,b),fill=BONE)
    for a in ([8] if short else [8,14]):
        for off,ink in [(1,INK),(0,BONE)]:
            d.line([dot(a,-4+off),dot(a+4,off),dot(a,4+off)],fill=ink,width=2)
    for b in (-3,3):
        d.line([dot(-5,b),dot(4,b)],fill="#835743",width=2)
        for a in (-4,-1,2):d.point(dot(a,b),fill="#f0b75c")


@street("sinnoh","gate oreburgh_gate_b1f ravaged_path","cave","cave",survey=gallery_survey)
def galleries(p):
    tracks(p)
    if p.id.endswith("ravaged_path"):
        chamber(p,"jade",{},flights=[(10,19,11,20)])
        def fault(pic):
            d=ImageDraw.Draw(pic)
            for a in ((19,50),(28,44)):daylight(d,*a)
            drops(d,p)
            for a in ((16,39),(5,36),(11,32),(22,11),(25,5),(18,9),(4,6),(15,23)):
                if p.fixed[a[1],a[0]] and not p.wet[a[1],a[0]]:vein(d,*a,"jade",2)
        p.depth.append(fault)
        p.linking([(19,50),(19,44),(18,40)])
        p.linking([(23,43),(28,44)])
        p.sail((9,37),(9,28),(7,26))
        p.sail((9,37),(18,26),(22,22),(28,14),(28,6))
    elif p.id.endswith("_b1f"):
        chamber(p,"copper",{})
        def ramps(pic):
            d=ImageDraw.Draw(pic)
            side_arch(d,48,4,"left","rust",True)
            drops(d,p)
            for x,y,a,b in p.data["platinum_ramps"]:
                bridge_lip(d,x,y,1 if a>x else -1,abs(a-x)<4)
        p.depth.append(ramps)
        for line in [
            [(48,4),(50,10),(50,13),(51,19)],[(56,11),(59,13)],[(55,7),(58,8)],
            [(36,11),(36,13),(37,19)],[(32,11),(26,11)],[(24,11),(23,14),(24,17)],
            [(7,12),(9,13),(7,18)],[(13,18),(9,19)],
        ]:p.linking(line)
        p.sail((51,19),(36,22),(23,22),(14,19),(13,19))
        p.sail((36,19),(28,20),(25,19),(24,16),(19,16),(13,16))
    else:
        chamber(p,"copper",{},flights=[(11,14,12,16)])
        def termini(pic):
            d=ImageDraw.Draw(pic)
            for x,y,facing in ((4,22,"left"),(27,22,"right"),(20,5,"right")):
                side_arch(d,x,y,facing,"rust",False,steps=4 if y==5 else 1)
        p.depth.append(termini)
        p.linking([(4,22),(7,21),(11,22),(11,12),(12,22),(24,22),(27,22)])
        p.linking([(11,10),(11,6),(20,5)])


def beam(d,left,right,y,*,open_center=False):
    """Battered pit props with diagonal bracing and bolted collars."""
    l=left*16+4;r=right*16+12;b=y*16+13;t=b-34
    for x,i in ((l,1),(r,-1)):
        for shift,color,w in [(0,INK,7),(-1,"#905237",5),(-2,"#dda15f",2)]:
            d.line((x,t+18+shift,x+i*19,t+shift),fill=color,width=w)
        d.rectangle((x-4,t,x+4,b),fill="#723c34",outline=INK)
        d.rectangle((x-3,t+4,x+1,b-3),fill="#ae633a")
        d.line((x-3,t+6,x-3,b-4),fill="#e9aa67")
        for y0 in (t+4,b-5):
            d.rectangle((x-5,y0,x+5,y0+4),fill="#656079",outline=INK)
            d.line((x-4,y0+1,x+3,y0+1),fill="#b6b4b8")
            d.point((x,y0+2),fill=BONE)
    if open_center:
        for u in (l,r):
            d.rectangle((u-6,t-4,u+6,t+2),fill="#985436",outline=INK)
            d.line((u-5,t-3,u+5,t-3),fill="#e0ac73")
            d.rectangle((u-3,t+4,u+3,t+12),fill="#d06135",outline=INK)
            d.rectangle((u-2,t+6,u+2,t+10),fill=GOLD)
            d.line((u-1,t+6,u-1,t+9),fill=BONE,width=2)
        return
    d.rectangle((l-6,t-4,r+6,t+2),fill="#9f593e",outline=INK)
    d.line((l-5,t-3,r+5,t-3),fill="#ebb478")
    for x in range(l+5,r,16):d.line((x,t,x+6,t),fill="#673741")
    for x in (l+8,r-8):
        d.rectangle((x-3,t+3,x+3,t+11),fill="#cc6743",outline=INK)
        d.rectangle((x-2,t+5,x+2,t+9),fill=GOLD)
        d.line((x-1,t+5,x-1,t+8),fill=BONE,width=2)


def belt(d,x,top,bottom):
    a=x*16
    for b in range(top*16,(bottom+1)*16,8):
        d.rectangle((a,b,a+15,b+7),fill="#474459",outline=INK)
        d.line((a+2,b+1,a+13,b+1),fill="#858495")
        for t in (a,a+14):d.line((t,b,t,b+7),fill="#c58753",width=2)
        d.point((a+1,b+2),fill="#fff3a5")
        if speckle(x,b,93)%6<2:
            d.polygon([(a+4,b+2),(a+10,b+1),(a+13,b+5),(a+9,b+7),(a+3,b+5)],fill="#302536",outline="#1d1b2b")
            d.line((a+5,b+2,a+9,b+2),fill="#58637b")


def skip(d,u,v):
    # A loaded tipping bucket on a suspended cable over the drop.
    d.ellipse((u-12,v+11,u+12,v+15),fill="#100f22")
    for i in (-10,10):
        d.line((u,v-23,u+i,v-4),fill=INK,width=3)
        d.line((u,v-23,u+i,v-4),fill="#a4afc0")
    d.rectangle((u-9,v-5,u+9,v+1),fill="#252537")
    for i in (-7,1,5):
        d.polygon([(u+i-4,v-2),(u+i-2,v-8),(u+i+2,v-6),(u+i+4,v-2)],fill="#40435a",outline=INK)
        d.line((u+i-3,v-6,u+i,v-8),fill="#8894a5")
    d.polygon([(u-11,v-4),(u+11,v-4),(u+8,v+9),(u-8,v+9)],fill="#945341",outline=INK)
    for j in (-3,3):
        d.line((u-9,v+j,u+8,v+j),fill="#c17d56",width=2)
    for i in (-6,6):
        d.rectangle((u+i-1,v-4,u+i+1,v+8),fill="#53536b",outline=INK)
        d.point((u+i,v+4),fill="#ece6c4")
    d.rectangle((u-4,v-27,u+4,v-22),fill="#656b82",outline=INK)
    d.line((u-3,v-26,u+2,v-26),fill="#ede4c2")


def seam(d,l,t,r,b):
    d.rounded_rectangle((l,t,r,b),radius=15,fill="#1b192b",outline="#312239",width=3)
    for j in range(7,b-t-6,8):
        for i in range(7,r-l-6,10):
            z=speckle(i,j,534)
            a=l+i+(z%5)-1;v=t+j+z//5%4
            if min(i,j,r-l-i,b-t-j)>18+z%22:continue
            pts=[(a-5,v+1),(a-3,v-4),(a,v-6),(a+6,v-4),(a+7,v+1),(a,v+4)]
            d.polygon(pts,fill="#343244" if z%3 else "#45465d",outline="#231c2b")
            d.line(pts[1:4],fill="#677186" if z%7==1 else "#535369")
            if z%11==2:d.line((a-3,v-4,a+1,v-5),fill="#afb5c0")
    for step in (0,50):
        pts=[(l+21+i,t+21+step+int((i/(r-l-42))*(1-i/(r-l-42))*18)) for i in range(r-l-40)]
        d.line(pts,fill="#120e20",width=4)
        d.line(pts,fill="#686479")
        skip(d,l+(88 if step else 205),t+49+step)
        for x,i in ((l+19,1),(r-19,-1)):
            d.rectangle((x-3,t+step+13,x+3,t+step+35),fill="#8c473c",outline=INK)
            d.line((x-2,t+step+14,x-2,t+step+34),fill="#d79459")
            d.ellipse((x-6,t+step+15,x+6,t+step+27),fill="#606173",outline=INK)
            d.ellipse((x-3,t+step+18,x+3,t+step+24),fill="#e1ad69",outline=INK)
    for a in range(l+11,r-9,32):
        d.rectangle((a,t+2,a+4,t+8),fill="#b37343",outline=INK)
    d.line((l+10,t+3,r-10,t+3),fill="#f6c65d",width=2)


@street("sinnoh","mine oreburgh_mine_b2f","cave","cave",survey=gallery_survey)
def colliery(p):
    tracks(p)
    if p.id.endswith("_b2f"):
        p.retire_sheet("3862d56c")
        chamber(p,"iron",{})
        def shaft(pic):
            d=ImageDraw.Draw(pic)
            seam(d,6*16+4,18*16+4,26*16-4,27*16-5)
            for row in [(12,18,6),(12,18,12),(1,6,23),(25,30,24)]:
                beam(d,*row,open_center=True)
            drops(d,p)
            lintel(d,15,1,True,WALLS["rust"])
        p.depth.append(shaft)
        p.linking([(15,1),(16,14),(15,17),(2,18)])
        p.linking([(15,17),(28,17),(29,22),(27,28),(18,29),(5,28),(2,20)])
    else:
        chamber(p,"iron",{},flights=[(5,7,8,9),(11,7,13,9),(16,7,19,9),
            (7,11,8,13),(10,11,14,13),(16,11,17,13),(10,15,14,17),(11,19,13,20)])
        def headframe(pic):
            d=ImageDraw.Draw(pic)
            for x in (9,15):belt(d,x,0,24)
            for y in range(7,18):
                for x in (9,15):
                    # The cross-gallery runs over the belt on level planks.
                    for xx in (x*16,x*16+8):
                        d.rectangle((xx,y*16,xx+7,y*16+15),fill="#a7694a",outline="#684134")
                        d.line((xx+1,y*16+1,xx+1,y*16+14),fill="#ebba7b")
            for y in (1,21):
                b=y*16
                d.rectangle((174,b-1,225,b+15),fill="#261c32",outline=INK)
                for j in (1,5,9,13):
                    shade="#c58147" if y==1 else "#865243"
                    d.rectangle((176,b+j,223,b+j+2),fill=shade)
                    d.line((176,b+j,223,b+j),fill="#ffda86" if y==1 else "#e9ae67")
                for a in (184,200,216):
                    s=1 if y==1 else -1
                    for dy,c,w in [(1,INK,4),(0,BONE,2)]:
                        d.line((a-5,b+8+2*s+dy,a,b+8-3*s+dy,a+5,b+8+2*s+dy),fill=c,width=w)
                beam(d,10,14,y+1)
        p.depth.append(headframe)
        p.linking([(11,1),(12,6),(7,5),(18,4),(13,1),(12,21),(11,21),(13,21)])

IRON_PASSAGES={
    "1f":([[(6,8),(4,3),(8,3)]],[]),
    "b1f_left_room":([[(15,3),(2,3),(2,11),(6,14),(9,14),(5,7),(7,9)]],[(6,13,7,14)]),
    "b1f_right_room":([[(2,3),(2,9),(3,17),(7,8),(15,5),(16,2),(21,14),
            (18,7),(16,13),(16,16),(21,21),(10,21),(8,20),(11,18),(11,21),
            (11,25),(6,26),(16,26)]],[(6,7,7,8),(11,15,12,17),(18,10,19,12)]),
    "b2f_right_room":([[(2,3),(15,3),(15,5),(7,8),(7,11),(1,17),(6,17),(12,18)]],
            [(6,11,7,12),(1,14,2,15)]),
    "b2f_left_room":([[(38,3),(35,2),(9,4),(1,22),(5,17),(14,26),(17,20),(35,18),
            (38,14),(33,40),(29,28),(21,37),(15,31),(25,36),(21,41),(19,42)],
            [(19,46),(14,48)]],[(13,4,14,6),(14,13,15,15),(1,8,2,10),
            (24,35,25,36),(36,23,37,25),(10,29,11,31)]),
    "b3f":([[(14,15),(9,13),(9,9),(14,8),(14,1),(2,5)]],[]),
}


def wrought(pic,p,k):
    d=ImageDraw.Draw(pic)
    for w in p.warps:
        x,y=w["at"];face=w["trigger"]
        if face=="up":lintel(d,x,y,True,WALLS["ore"])
        elif face=="down":daylight(d,x,y)
        else:
            up=(k.startswith("b1f") and y==3) or (k.startswith("b2f") and y==3) or k=="b3f"
            side_arch(d,x,y,face,"ore",up)
    if k=="b2f_left_room":
        # The old horizontal cable crossed multiple rooms and even appeared
        # under NPCs. Leave braces and light markers on the gallery walls.
        for x,y in [(29,8),(3,13),(6,15),(13,20),(17,18),(35,24),(32,31),(24,35),(16,38),(22,44)]:
            if p.fixed[y,x]:vein(d,x,y,"slate",3)
    f=p.data.get("platinum_lift")
    if not f:return
    x,y=f["center"]
    l=x*16-16;r=l+47;t=(y-1)*16;b=t+47
    d.rectangle((l,t,r,b),fill="#1d1c2e",outline="#343045")
    for a in range(t+4,b,8):
        d.rectangle((l+3,a,r-3,a+2),fill="#363344")
        d.line((l+6,a,r-6,a),fill="#48465f")
    for u,s in ((l,1),(r,-1)):
        for i,c in enumerate((INK,"#b9c3c5","#676e83","#44435d",INK,"#c19663","#e6c680",INK)):
            d.line((u+i*s,t,u+i*s,b),fill=c)
        for v in (t,b):
            d.ellipse((u-4,v-4,u+4,v+4),fill="#818597",outline=INK)
            d.ellipse((u-2,v-2,u+2,v+2),fill="#bf784d",outline=INK)
            d.point((u,v),fill="#ffeca9")
    for v in (t-3,b+1):
        d.rectangle((l+5,v,r-5,v+2),fill=INK)
        for a in range(l+7,r-6,7):
            d.line((a,v+2,a+2,v),fill="#ffc757",width=3)


def island_works(k,d):
    exclude_void(d,single=True)
    for event in d["coord_events"]:
        if not event["source_script"].endswith("_PlatformLift"):continue
        x,y=event["at"]
        assert not any(d["physics"]["collision"][j][i] for i in range(x-1,x+2) for j in range(y-2,y+3))
        d["platinum_lift"]={"center":[x,y]}
        if k.endswith("_b2f_left_room"):d["platinum_lift"]["lock"]="s_iron_won"
        for j in range(y-1,y+2):
            d["physics"]["grass"][j][x-1:x+2]=[0]*3


@street("sinnoh"," ".join("iron_island_"+k for k in IRON_PASSAGES),"cave","cave",survey=island_works)
def island_gallery(p):
    k=p.id.removeprefix("sinnoh_iron_island_")
    tracks(p)
    lines,flights=IRON_PASSAGES[k]
    if p.data.get("platinum_lift"):
        p.retire_sheet("33bb0ad7","e2e34381")
    chamber(p,"slate",{},flights=flights,callback=lambda pic:wrought(pic,p,k))
    for line in lines:p.linking(line)
