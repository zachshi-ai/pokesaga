"""Three footbridges, a garden walk, and the three-cup spring."""
from math import cos,sin,pi
from PIL import Image,ImageDraw
from .tiles import speckle,surface,rail
from .bungalows import FOLDER,uri
from .districts import support,reopen
from .plan import cells
from .borders import fill,daisies

EDGE="#404357"
WHITE="#eafffd"
GOLD="#ffdaa0"


def trinity(t):
    im=Image.new("RGBA",(80,82))
    d=ImageDraw.Draw(im)
    def oval(x,y,a,b,c,k=None):
        d.ellipse((x-a,y-b,x+a-1,y+b),fill=c,outline=k)
    # Cornerstones read as part of the square base. The water level
    # moves independently of the rim and its four feet.
    def ring(r,dy,ink,edge=None):
        x=40-r;y=45-round(r*.76)+dy
        a=79-x;b=90-y+dy*2
        z=max(8,round(r*.3))
        d.polygon(((x+z,y),(a-z,y),(a,y+z),(a,b-z),(a-z,b),(x+z,b),(x,b-z),(x,y+z)),fill=ink,outline=edge)
    d.rounded_rectangle((0,4,79,81),radius=5,fill="#90776b",outline=EDGE)
    d.rounded_rectangle((1,5,78,79),radius=5,fill="#f2dda8")
    d.rounded_rectangle((3,7,76,77),radius=4,fill="#ac9986")
    for x in (2,66):
        for y in (5,65):
            d.rectangle((x,y,x+11,y+12),fill="#b5825e",outline=EDGE)
            d.rectangle((x,y-2,x+11,y+8),fill="#e9bc7a",outline=EDGE)
            oval(x+6,y+3,4,4,"#589c98",EDGE)
            d.line((x+4,y+2,x+6,y+1),fill="#ddffd6")
    ring(39,4,"#6a676c",EDGE)
    ring(38,2,"#cca87c",EDGE)
    ring(38,-3,"#ffe5ad",EDGE)
    ring(35,-3,"#b9814e")
    ring(34,-3,"#ffe5ad")
    ring(32,-3,"#4a708b",EDGE)
    ring(31,0,"#469cc2")
    ring(29,0,"#51afc6")
    for i in range(30):
        a=i*pi/15
        u=round(40+cos(a)*(21+i%8));v=round(45+sin(a)*(14+i%6))
        d.line((u,v,u+(i+t)%4+1,v),fill=("#7ed1dc","#97e9ed","#c8fff5","#87ccda")[(i+t//2)%4])
    oval(40,47,21,12,"#326e8a")
    for i,(x,y,c,dark) in enumerate(((40,32,"#79c874","#328364"),(24,49,"#e4835a","#ab555d"),(56,49,"#73acdf","#456da8"))):
        # Three independent copper cups share the pool, stairs stay dry.
        oval(x,y,11,6,"#49758d",EDGE)
        oval(x,y-3,9,5,GOLD,EDGE)
        d.rectangle((x-3,y-17,x+2,y-4),fill=dark,outline=EDGE)
        d.line((x-1,y-14,x-1,y-6),fill=GOLD)
        oval(x,y-15,10,6,c,EDGE)
        oval(x,y-18,11,5,GOLD,EDGE)
        oval(x,y-18,9,3,"#57bbd6","#468499")
        for j in (-1,1):
            last=None
            for k in range(17):
                s=k/16
                px=round(x+j*(1+s*(10 if i==0 else 7)))
                py=round(y-18+s*24-s*(1-s)*43)
                if last:
                    d.line((last,(px,py)),fill="#9cedf5",width=2)
                    if (k+i-t)%4<2:d.line((last,(px,py)),fill=WHITE)
                last=(px,py)
            b=(t+2*i+j)%4
            d.arc((px-2-b,py-1,px+2+b,py+1+b//2),0,184,WHITE)
        for k in range(3):
            s=(t+i+k*2)%8
            u=x+(k-1)*3;v=y-19-((8-s)*s)//2
            d.line((u,v,u,v+2),fill=WHITE if k==1 else "#a3f6ff")
    return im


def create():
    for t in range(8):trinity(t).save(FOLDER/f"trinity_{t}.png",optimize=True)


def decking(im,x,y,w,h,across):
    u,v=x*16,y*16
    a=w*16;b=h*16
    road=Image.new("RGBA",(a if across else b,b if across else a))
    d=ImageDraw.Draw(road)
    length,width=road.size
    for i in range(0,length,8):
        d.rectangle((i,0,i+7,width-1),fill=("#d99e69","#e6b075","#dfab6d")[(i//8)%3])
        d.line((i+7,0,i+7,width-1),fill="#835e4b")
        d.line((i,0,i,width-1),fill="#f4cb8d")
        for n in (5,width-6):d.point((i+4,n),fill=EDGE)
        if i%3==1:d.line((i+2,8,i+2,width-10),fill="#bd7e52")
    for j in (1,width-3):
        d.line((0,j,length-1,j),fill="#724946",width=4)
        d.line((0,j,length-1,j),fill="#ffd28d")
        for i in (2,length-4):
            d.rectangle((i-2,j-1,i+2,j+2),fill="#f4db97",outline=EDGE)
    im.alpha_composite(road if across else road.transpose(Image.Transpose.ROTATE_90),(u,v))


def western_park(p):
    # A painter needs a view, never the only gap between the pool
    # and the hedge. Leave the fountain lap and both bridgeheads free.
    if p.region=="b2":
        roster=[(17,(11,22),(8,22),(9,22),"up"),(18,(11,16),(5,16),(5,15),"right")]
    else:roster=[(3,(17,18),(19,16),(18,16),"left")]
    p.data["street_refuges"]=[]
    for n,before,after,next_to,face in roster:
        actor=next(a for a in p.npcs if a.get("local_id")==f"unova_ambient_{n}")
        if actor["at"]==list(before):
            assert after not in p.reserved|p.arrivals and p.dry[after[1],after[0]]
            actor.update(at=list(after),facing=face)
            p.guests.discard(before)
            p.guests.add(after);p.reserved.add(after)
        assert actor["at"]==list(after) and p.dry[next_to[1],next_to[0]]
        p.data["street_refuges"].append([*after,*next_to])
    reopen(p,(20,13,22,13),(20,16,21,16))
    base=cells(12,13,16,17)
    assert base<=p.hard
    support(p,base)
    frames=[uri(f"trinity_{i}")for i in range(8)]
    p.art.setdefault("prop_cycles",{})[frames[0]]=frames
    p.cover.update(base)
    p.additions.append([frames[0],14,17,[40,82]])
    p.props.append(p.additions[-1])
    walks=[(6,15,3,2,True),(18,19,2,3,False),(23,13,4,4,True)]
    for x,y,w,h,across in walks:
        assert p.dry[y:y+h,x:x+w].all()
        p.square("quay",(x,y,x+w-1,y+h-1))
    p.square("trail",(9,22,19,22))
    p.square("quay",(9,15,11,16),(20,13,22,15),(27,13,33,15))
    p.linking([(6,16),(10,16),(11,12),(15,11),(18,13),(31,14),(18,14),(18,21),(9,22)])

    def garden(im):
        d=ImageDraw.Draw(im)
        # Apron joins the two paths between flower beds. Keep all
        # fishable edges, berry and encounter cells untouched.
        for y in range(6,24):
            for x in range(4,30):
                if not p.dry[y,x] or p.step[y,x] or (x,y)in p.support:continue
                tile="lawn"
                if 12<=x<=16 and 12<=y<=18 or 11<=x<=17 and 13<=y<=17:tile="promenade"
                elif 14<=x<=16 and y<12 or 10<=x<=18 and y==11:tile="promenade"
                elif y in (13,14,15) and 18<=x<=29 or 17<=x<=19 and 11<=y<=18 or 20<=x<=22 and y==16:tile="promenade"
                elif 10<=x<=11 and 11<=y<=18 or 10<=x<=17 and y==18:tile="promenade"
                elif 6<=x<=10 and y in (15,16) or y==22 and 10<=x<=19:tile="trail"
                elif p.wet[y-1:y+2,x-1:x+2].any():continue
                im.paste(surface(tile,speckle(x,y,55)%8),(x*16,y*16))
        fill(im,"promenade",12,13,17,18)
        fill(im,"promenade",27,13,30,16)
        for y in (9,10,11,18,19):
            for x in (27,28,29):
                if p.wet[y,x]:continue
                im.paste(surface("lawn",x%7),(16*x,16*y))
                if p.fixed[y,x]:
                    im.alpha_composite(rail("hedge",10,(x+y)%6),(x*16,y*16))
                    if x==28 and y in (11,18):daisies(d,16*x+7,16*y+8,0)
        for x,y in [(9,12),(10,12),(17,10),(21,12),(22,12),(20,17),(21,17)]:
            if p.fixed[y,x] and not p.wet[y,x]:
                im.alpha_composite(rail("hedge",0,(x+y)%6),(16*x,16*y))
        for x,y,w,h,across in walks:decking(im,x,y,w,h,across)
        for x,y,c in [(12,9,0),(13,9,1),(11,10,2),(12,10,1),(17,10,2),(10,8,0),(11,8,0),
                      (9,22,3),(20,22,3),(21,23,2),(11,25,1),(14,25,2),(18,25,1)]:
            if p.dry[y,x] and (x,y)not in p.reserved and not p.step[y,x]:daisies(d,x*16+7,y*16+9,c)
    p.depth.append(garden)
