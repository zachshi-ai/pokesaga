"""Small landmarks for underground junctions, drawn at a 16 px field scale."""
import numpy as np
from PIL import Image,ImageDraw
from .districts import support
from .tiles import speckle

# Each outcrop is two collision cells wide. A taper points towards the
# ceiling, so neither the breakable rock sprite nor the pushable ball is
# used as scenery. Two strata guide visitors between the four cave mouths.
FACETS={
    "calcite":("#47374b","#775064","#9b6c65","#c08f70","#e7bc89","#ffe8a7"),
    "celadon":("#2e4055","#3f5662","#52777f","#70a599","#9fd7af","#d2f5ca"),
    "vein":("#373149","#694555","#97566a","#bc7678","#e7a288","#ffdc96"),
    "glass":("#393054","#4a477b","#6367a0","#85a2c8","#99d7ec","#e3fcff")}


def cone(d,x,y,width,h,swatch,slant):
    rim,back,shade,body,edge,tip=swatch
    top=x+slant
    points=[(x-width,y-1),(x-width+2,y-5),(top-2,y-h+3),(top-1,y-h),
            (top+1,y-h),(x+width-2,y-6),(x+width,y),(x+1,y+3),(x-width+2,y+2)]
    d.polygon(points,fill=back,outline=rim)
    d.polygon([(x-width+2,y-2),(top,y-h+2),(x+width-3,y-3),(x+1,y+1)],
              fill=shade)
    d.polygon([(top,y-h+2),(x-1,y-1),(x-width+3,y-2)],fill=body)
    d.line((x-width+4,y-5,top-1,y-h+3),fill=edge)
    d.line((top-1,y-h+3,top,y-h+1),fill=tip)
    # A broken lip and two deposits along the shadow-facing edge.
    for off in range(5,h-3,6):
        mid=x+round(slant*off/h)
        wing=round(width*(1-off/h))
        d.line((mid-wing+1,y-off-1,mid,y-off,mid+wing-1,y-off-1),fill=shade)
        d.line((mid-wing+1,y-off-2,mid-1,y-off-1),fill=edge)
        d.point((mid+1,y-off),fill=back)


def cluster(d,x,y,kind,seed):
    c=FACETS[kind]
    u=x*16+16
    v=y*16+10
    d.ellipse((u-16,v-5,u+15,v+5),fill=c[1])
    d.ellipse((u-14,v-7,u+14,v+3),fill=c[2],outline=c[0])
    dx=1 if seed%2 else -1
    cone(d,u+7*dx,v-4,6,15+seed%4,c,dx*3)
    cone(d,u-3*dx,v-2,8,23+seed%7,c,-dx*2)
    cone(d,u-10*dx,v,5,11+seed%3,c,-dx*2)
    cone(d,u+4*dx,v+1,6,12+seed%5,c,dx)
    for i in range(9):
        n=speckle(x,y,seed+i)
        tx=u-14+n%26
        ty=v+3-n//128%3
        d.line((tx,ty+1,tx+2,ty+1),fill=c[0])
        d.line((tx+1,ty,tx+2,ty),fill=c[3+n%2])


def light(im,u,v,c,radius):
    y,x=np.mgrid[-radius:radius+1,-radius:radius+1]
    alpha=np.maximum(0,1.-(x*x+1.3*y*y)/(radius**2))
    # Ordered bands retain stone texture and avoid airbrushed light.
    mask=Image.fromarray(np.uint8(8*np.floor(alpha**2*12)))
    im.paste(c,(u-radius,v-radius,u+radius+1,v+radius+1),mask)


def lamp(d,u,v,style):
    rim="#342b3f"
    lit,glass,band=("#ffffcd","#ffb652","#cb6444") if style==0 else ("#e0ffff","#62d4cc","#39788d")
    d.line((u-6,v-10,u+6,v-10),fill=rim,width=6)
    d.line((u-5,v-11,u+5,v-11),fill="#ad7755",width=2)
    for side in [-1,1]:
        d.point((u+side*5,v-11),fill="#ffda97")
        d.line((u+side*4,v-10,u,v-6),fill=rim,width=2)
    d.rounded_rectangle((u-5,v-7,u+5,v+5),2,fill=band,outline=rim)
    d.rectangle((u-3,v-5,u+3,v+2),fill=glass)
    d.rectangle((u-2,v-4,u,v+1),fill=lit)
    d.line((u-4,v-1,u+4,v-1),fill=band)
    d.line((u-3,v+4,u+3,v+4),fill="#e7b678")
    d.point((u,v+6),fill=rim)


def markers(p,rocks,lamps):
    from .underfoot import tracks
    from .plan import cells
    tracks_mask=tracks(p)[2::4,2::4]>0
    for x,y,kind in rocks:
        foot=cells(x,y,x+1,y)
        if not p.dry[y,x:x+2].all() or (p.encounters|tracks_mask)[y,x:x+2].any():
            raise ValueError(("intrusive landmark",p.id,x,y))
        if cells(x,y-1,x+1,y)&(p.reserved|p.cover):
            raise ValueError(("covered landmark",p.id,x,y))
        support(p,foot)
        p.cover.update(cells(x,y-1,x+1,y))
    for x,y,_ in lamps:
        if p.substrate_floor[y,x] or not p.substrate_floor[y+1,x] or p.wet[y,x]:
            raise ValueError(("lamp outside wall",p.id,x,y))
    def paint(im):
        d=ImageDraw.Draw(im)
        for x,y,style in lamps:
            u=x*16+8
            v=y*16+8
            light(im,u,v+5,"#ffc466" if not style else "#5deadf",48)
            lamp(d,u,v,style)
        for x,y,kind in rocks:
            cluster(d,x,y,kind,speckle(x,y,221))
    p.depth.append(paint)


def junction(p):
    markers(p,
        [(20,16,"celadon"),(29,23,"celadon"),(66,28,"celadon"),(65,36,"celadon"),
         (11,35,"calcite"),(18,40,"calcite"),(16,47,"calcite"),(35,47,"calcite"),
         (43,56,"calcite"),(60,47,"calcite")],
        [(17,8,1),(30,20,1),(44,26,1),(70,19,1),(67,32,1),
         (12,32,0),(20,45,0),(35,43,0),(58,45,0)])
