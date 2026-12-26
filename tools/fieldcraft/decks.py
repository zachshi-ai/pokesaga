"""Bridge construction, ground contacts and right of way for field plans."""

from PIL import ImageDraw

from .tiles import WET, BOND


def points(span,start,end):
    x,y,last,v,_=span
    for n in range(y if v else x,last+1):
        for s in range(start,end+1):
            yield (x+s,n) if v else (n,y+s)


def bind(p):
    """Resolve the entire deck after laying out junctions and shop forecourts.

    The three clear files overrule both the underlying trail and rail ends
    from intersecting decks. A path can meet a flank at an explicit opening.
    """
    clear=set()
    for span in p.spans:
        for x,y in points(span,-1,1):
            p.road[y,x]=span[-1]
            p.fences.pop((x,y),None)
            clear.add((x,y))
    for x,y,last,v,k in p.spans:
        for n in range((y if v else x)+1,last):
            for side in (-2,2):
                u,w=(x+side,n) if v else (n,y+side)
                if (u,w) in clear:continue
                p.land[w,u]=k
                if (u,w) in p.fences:
                    p.road[w,u]=""
                elif p.road[w,u] not in BOND:p.road[w,u]=k
    p.deck=clear


def verify(p):
    for span in p.spans:
        through=0
        for s in range(-1,2):
            lane=set(points(span,s,s))
            if lane & (p.hard | p.warpcells | p.interactions):
                p.problems.append(("obstruction on bridge",span,sorted(lane & (p.hard|p.warpcells|p.interactions))))
            if lane <= p.full:through+=1
        if through<2:p.problems.append(("bridge capacity",span,through))
        x,y,last,v,_=span
        for n in ((y if v else x)-1,last+1):
            apron={(x+r,n) if v else (n,y+r) for r in (-1,0,1)}
            if sum(p.is_lane(q) for q in apron & p.full if q not in p.interactions)<2:
                p.problems.append(("unconnected bridge approach",span,n))


def pier(d,x,y,bottom,iron):
    a,b,c=("#40435f","#69738b","#a2abc1") if iron else ("#513747","#815142","#b47c50")
    # Short reflection below the support. No new blocked water cell.
    d.ellipse((x-6,bottom-1,x+7,bottom+2),fill=(30,59,90,96))
    d.rectangle((x-3,y,x+3,bottom),fill=a)
    d.rectangle((x-2,y,x+1,bottom-1),fill=b)
    d.line((x-2,y,x-2,bottom-2),fill=c)
    d.line((x-2,bottom-3,x+2,bottom-3),fill=a)
    d.line((x-4,bottom+1,x+2,bottom+1),fill="#9fede1")
    d.line((x+4,bottom,x+6,bottom),fill="#77cae2")


def trim(p,im):
    """Grain runs across a timber deck; cap rails sit on longitudinal sills."""
    if not p.spans:return
    d=ImageDraw.Draw(im,"RGBA")
    wood={"teak","plank"}
    for x,y,last,v,mat in p.spans:
        timber=mat in wood
        start=y if v else x
        dark,cap,shadow=("#6d4437","#ffd693","#975938") if timber else ("#50506a","#eee6cc","#747685")
        for n in range(start+1,last):
            for s in (-1,1):
                pt=(x+s*2,n) if v else (n,y+s*2)
                if pt not in p.fences:continue
                u,t=pt[0]*16,pt[1]*16
                q=(pt[0]+s,pt[1]) if v else (pt[0],pt[1]+s)
                wet=p.inside(q) and p.terrain(q) in WET
                if v:
                    # A stringer and nail heads under each raised handrail.
                    a=u+(1 if s<0 else 14)
                    d.line((a,t,a,t+15),fill=dark)
                    d.line((a-s,t,a-s,t+15),fill=cap if s<0 else shadow)
                    if wet:
                        d.rectangle((a+s*2 if s>0 else a-4,t,a+5 if s>0 else a-2,t+15),fill=(24,44,82,65 if s<0 else 92))
                        if (n-start)%3==1 or n==last-1:
                            c=a+s*3
                            d.rectangle((c-2,t+5,c+2,t+11),fill=dark)
                            d.line((c-2,t+5,c+2,t+5),fill=shadow)
                            d.line((c-1,t+12,c+2,t+12),fill="#92dbea")
                else:
                    b=t+(1 if s<0 else 14)
                    d.line((u,b,u+15,b),fill=dark)
                    d.line((u,b-s,u+15,b-s),fill=cap if s<0 else shadow)
                    if wet and s>0:
                        d.rectangle((u,t+16,u+15,t+22),fill=(26,51,92,90))
                        if (n-start)%3==1 or n==last-1:
                            pier(d,u+7,t+15,t+23,not timber)
                        d.rectangle((u,t+15,u+15,t+18),fill=dark)
                        d.line((u,t+16,u+15,t+16),fill=shadow)
                        d.point((u+8,t+16),fill=cap)
        if not timber:continue
        for i,sign in [(start,1),(last,-1)]:
            a=i*16+(1 if sign==1 else 14)
            mid=(x if v else y)*16+8
            back=(x,i-sign) if v else (i-sign,y)
            if p.inside(back) and p.terrain(back) in wood:continue
            def xy(t,z):return (mid+t,a+sign*z) if v else (a+sign*z,mid+t)
            for z,c in enumerate((dark,cap,"#bf8554",shadow,dark)):
                d.line([xy(-24,z),xy(23,z)],fill=c)
            for t in (-21,-8,7,20):d.point(xy(t,2),fill=dark)
