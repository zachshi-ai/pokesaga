"""Legible connection points on the outer mountain and woodland routes.

Treads, portal lintels and lighting are arranged relative to an existing
threshold, with its actual interaction direction. None are new walk cells.
"""
from PIL import ImageDraw
from .bungalows import EDGE,IVORY,GOLD
TUNNELS={
    "valor":((32,32,"up","rose"),), "lake_valor_drained":((32,32,"up","rose"),),
    "verity":((32,32,"up","slate"),), "acuity":((32,32,"up","snow"),),
    "203":((54,13,"right","coal"),),"204":((11,1,"up","rose"),),
    "route_204_north":((20,26,"up","rose"),),
    "206":((22,31,"up","slate"),(11,35,"up","limestone")),
    "207":((53,8,"right","rose"),(60,13,"right","rose")),
    "208":((8,20,"left","rose"),),"211":((28,20,"right","rose"),),
    "route_211_east":((3,15,"left","rose"),),
    "214":((9,30,"left","limestone"),),"216":((87,19,"right","snow"),),
    "224":((14,80,"left","royal"),),"228":((17,20,"up","coal"),),
    "stark":((14,7,"up","coal"),), "spring":((31,16,"up","slate"),),
    "iron_island":((21,9,"up","slate"),(7,9,"right","slate")),
    "oreburgh":((2,13,"left","coal"),),
    "league":((18,53,"up","royal",3),(21,37,"right","royal",3))
}
WOODS={"205":(14,5,"up"),"route_205_north":(3,12,"left"),"spring_path":(26,41,"up"),
    "valor_lakefront":(45,24,"left"),"fullmoon_island":(21,12,"up"),
    "verity_lakefront":(48,43,"up"),"acuity_lakefront":(20,37,"up")}
WOODS["floaroma"]=(2,33,"up")
STONE={
    "coal":("#362f39","#57454b","#785854","#ae7a5e","#d9ab79"),
    "rose":("#412f40","#66444c","#986360","#bc8675","#f0be94"),
    "limestone":("#453847","#68535a","#977966","#c89e7a","#eed9a8"),
    "slate":("#373244","#524657","#736070","#99818a","#cfa792"),
    "snow":("#364764","#4e6687","#6e93ae","#a9c8ce","#f2ffff"),
    "royal":("#343a58","#535875","#797e97","#aab3be","#f7d797")}
INK="#211d2e"


def lantern(d,x,y,tone):
    d.rectangle((x-3,y-4,x+3,y+5),fill="#955839",outline=INK)
    d.rectangle((x-2,y-2,x+2,y+2),fill=GOLD if tone!="snow" else "#83dbff")
    d.rectangle((x-1,y-2,x+1,y+1),fill="#ffffd5")
    d.line((x-2,y-5,x+2,y-5),fill="#fcb86a")
    d.line((x-2,y+4,x+1,y+4),fill="#e98b58")


def stair(d,u,y,span,col):
    ink,shade,body,light,rim=col
    for j in range(3):
        x=u-j
        v=y+4*j
        d.rectangle((x,v,u+span-1+j,v+3),fill=light,outline=shade)
        d.line((x+1,v,u+span-2+j,v),fill=rim)
        d.line((x+1,v+2,u+span-2+j,v+2),fill=body)
        for i in range(x+8+6*(j%2),u+span-1,14):d.point((i,v+1),fill=shade)


def arch(im,x,y,tone,n,shallow=False,hidden=False):
    col=STONE[tone]
    ink,shade,body,light,rim=col
    d=ImageDraw.Draw(im)
    a=x*16;b=a+16*n
    u=(a+b)//2
    h=17 if shallow else 39 if n>1 else 26
    floor=16*y+6
    t=floor-h
    r=4 if n==1 else 8
    cap=4 if shallow else 8
    # Narrow rock shelf on 204/228. Their upper rim is also a path.
    for s,dx,dy,c in [(8,0,4,ink),(7,0,1,body),(6,-1,0,light),(4,0,1,shade),(2,0,0,ink),(0,0,0,INK)]:
        l=a-s+dx;right=b-1+s+dx
        top=t+cap-(s*cap//8)+dy
        d.polygon([(l,floor+1),(l,top+r+2),(a+1-s//2,top+2),(u-3,top),(u+3,top),
                   (b-2+s//2,top+2),(right,top+r+2),(right,floor+1)],fill=c)
    if not hidden:
        for i,anchor in ((-1,a-4),(1,b+3)):
            for v in range(floor-5,t+r+2,-6):
                d.rectangle((anchor-3,v-3,anchor+3,v+2),fill=body if i==1 else light,outline=ink)
                d.line((anchor-2,v-2,anchor+2,v-2),fill=rim)
                d.point((anchor,v),fill=shade)
            d.rectangle((anchor-4,floor-3,anchor+4,floor+2),fill=body,outline=ink)
            d.line((anchor-3,floor-2,anchor+3,floor-2),fill=rim)
            if not shallow:lantern(d,anchor,floor-11,tone)
            d.line((u+6*i,t+1,u+4*i,t+6),fill=ink)
        d.polygon([(u-4,t),(u-2,t+7),(u+2,t+7),(u+4,t)],fill=GOLD if tone=="royal" else rim,outline=ink)
        d.line((u-2,t+1,u+1,t+1),fill=IVORY)
    for i in range(4):
        v=floor-2*i
        d.line((a+i,v,b-1-i,v),fill=shade if i==0 else ink)
    if not hidden:
        stair(d,a,floor-3,n*16,col)
    else:
        d.line((a,floor+1,a+16,floor+1),fill=shade,width=2)
        d.point((a+5,floor),fill=rim)
        d.line((a+12,floor+2,a+14,floor+2),fill=light)


def profile(im,x,y,side,tone,count):
    # An angled recess opens off the east or west wall. The steps become
    # narrower in the distance. A player on the trigger can't hide them.
    s=1 if side=="right" else -1
    a=x*16+(16 if s==1 else 0)
    b=y*16
    col=STONE[tone]
    ink,shade,body,light,rim=col
    d=ImageDraw.Draw(im)
    h=16*count
    def poly(points,c,border=None):
        d.polygon([(a+s*u,b+v) for u,v in points],fill=c,outline=border)
    poly([(0,-4),(5,-11),(15,-17),(21,-17),(29,-10),(30,h-10),(20,h-3),
          (10,h+3),(0,h+4)],shade,ink)
    poly([(1,-3),(6,-10),(15,-15),(20,-15),(27,-10),(27,h-12),
          (20,h-5),(10,h+1),(1,h+2)],body)
    poly([(1,-2),(6,-9),(16,-15),(21,-14),(25,-11),(17,-10),(4,-1)],light)
    poly([(2,0),(9,-7),(17,-10),(23,-8),(23,h-10),(8,h-1),(2,h)],INK,ink)
    for i in range(5):
        u=i*4
        poly([(u,-i),(u+4,-1-i),(u+4,h-i-2),(u,h-i)],
             [rim,light,body,shade,ink][i],shade if i<3 else ink)
        d.line((a+u*s,b+2-i,a+u*s,b+h-3-i),fill=[rim,light,body,shade,ink][i])
        if count==3 and i<4:
            for j in range(1,3):d.line((a+u*s,b-i+j*16,a+(u+3)*s,b-i+j*16-1),fill=shade)
    for j in range(-7,h-5,7):
        u=a+s*26;v=b+j
        d.rectangle((u-3,v-3,u+3,v+3),fill=body,outline=ink)
        d.line((u-2,v-2,u+2,v-2),fill=rim)
    for i in range(count):
        v=b+i*16+7
        # The lower tread and glow remain visible from either direction.
        d.line([(a+s*6,v-4),(a+s*10,v-1),(a+s*6,v+2)],fill=shade,width=3)
        d.line([(a+s*6,v-5),(a+s*10,v-2),(a+s*6,v+1)],fill=IVORY,width=2)
    d.line((a+s*4,b-8,a+s*15,b-15),fill=rim,width=2)
    d.line((a+s*3,b+h+2,a+s*10,b+h+2,a+s*20,b+h-4),fill=light)
    lantern(d,a+s*20,b-10,tone)
    if count==3:lantern(d,a+s*25,b+h-11,tone)


def bower(im,x,y,side,winter,bloom):
    # A continuous path, canopied and cooler than the foreground.
    # The timber posts sit either side of both active cells.
    d=ImageDraw.Draw(im)
    a,b=x*16,y*16
    col=("#738eab","#a3c1da","#b8d4e2","#daebf1") if winter else ("#395441","#5a6d4e","#978754","#d3b465")
    if side=="up":
        for i,c in enumerate(col):
            dx=3-i
            d.rectangle((a+dx,b-15+i*5,a+31-dx,b-9+i*5),fill=c)
        posts=[(a-1,b+5),(a+32,b+5)]
        for i in (5,21):
            d.line((a+i,b-5,a+i+4,b-8,a+i+8,b-5),fill=IVORY,width=2)
    else:
        for i,c in enumerate(col):
            dy=3-i
            d.rectangle((a-15+i*5,b+dy,a-9+i*5,b+31-dy),fill=c)
        posts=[(a-1,b-2),(a-1,b+33)]
        for i in (5,21):
            d.line((a-6,b+i,a-9,b+i+4,a-6,b+i+8),fill=IVORY,width=2)
    for u,v in posts:
        d.rectangle((u-3,v-15,u+3,v),fill="#9b6147",outline="#513e40")
        d.line((u-2,v-13,u-2,v-1),fill="#e6af6a")
        d.ellipse((u-4,v-17,u+4,v-12),fill="#fbdd9e",outline="#624135")
        d.rectangle((u-3,v-10,u+3,v-7),fill="#c95145" if not bloom else "#d96991")
        d.line((u-3,v-6,u+3,v-6),fill=IVORY)
        if winter:d.line((u-3,v-17,u+3,v-17),fill="#fbfff7",width=2)


def endpoints(p,im):
    key=p.id[7:].removesuffix("_open")
    for x,y,side,c,*span in TUNNELS.get(key,()):
        n=span[0] if span else 1
        for i in range(n):
            pos=[x+i,y] if side=="up" else [x,y+i]
            assert any(w["at"]==pos and w["trigger"]==side for w in p.warps),(p.id,pos)
        if side=="up":
            arch(im,x,y,c,n,key in ("route_204_north","228"),key=="206" and x==11)
        else:profile(im,x,y,side,c,n)
    if key in WOODS:
        x,y,side=WOODS[key]
        for i in range(2):
            pos=[x+i,y] if side=="up" else [x,y+i]
            assert any(w["at"]==pos and w["trigger"]==side for w in p.warps),(p.id,pos)
        bower(im,x,y,side,key=="acuity_lakefront",key=="floaroma")
    if key in ("204","212"):
        from .outlook import top_landmark
        top_landmark(im,key,0)
    if key=="213":
        d=ImageDraw.Draw(im)
        stair(d,66*16,13*16+4,16,STONE["slate"])
        for x in (1051,1076):lantern(d,x,216,"rose")
        d.line([(1060,218),(1064,221),(1068,218)],fill=IVORY,width=2)
    if key=="225":
        from .switchback import plate
        d=ImageDraw.Draw(im)
        stair(d,352,1501,32,STONE["limestone"])
        d.rectangle((338,1514,397,1535),fill="#29465d",outline=EDGE)
        for x in (341,350,385,394):
            d.rectangle((x-3,1505,x+3,1536),fill="#b99070",outline=EDGE)
            d.line((x-2,1506,x-2,1536),fill="#ebd0a4")
        for x in (345,389):lantern(d,x,1503,"royal")
        for j in (0,1):plate(d,333,1521+j*8,402)
        for u in (360,376):d.line((u-3,1514,u,1517,u+3,1514),fill=GOLD,width=2)
