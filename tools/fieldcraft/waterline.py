"""Trim projecting cliff art to the real Surf contour.

Only the surveyed shelves below may change. Piers, waterfalls, deep-dive
whirlpools and reef rocks all have their own masks or foreground art.
A two pixel toe on the shoreline never covers a character's landing.
"""
from PIL import Image,ImageDraw
import numpy as np
from scipy import ndimage
from . import tideways,estuaries
from .tiles import sprite
from .boulevard import color_codes


def spans(k,era):
    if k=="1":
        yield (26,43,34,45)
    if k=="4":
        if era=="b2":
            yield (6,100,10,105)
        yield (8,105,13,112)
        yield (11,114,16,119)
    if k=="film":
        yield (57,10,58,23)
        yield (59,8,64,10)
    if k=="driftveil":
        yield (58,21,62,23)
        if era=="bw":
            yield (54,35,57,37)
            yield (68,43,69,44)
        if era=="b2":
            yield (63,5,64,18)
            yield (47,25,58,28)
            yield (43,41,46,43)
            yield (0,55,7,58)
            yield (7,61,14,64)
            yield (21,61,41,64)
            yield (83,58,85,60)
            yield (66,54,69,56)
    if k=="pwt":
        yield (0,13,2,31)
        yield (59,30,60,32)
    if k.endswith("_zone_240"):
        yield (52,29,56,31)
        yield (56,32,57,34)
        yield (21,46,32,48)
        yield (37,52,46,54)
        yield (45,51,49,54)
        yield (49,52,50,53)


def trim(p,im):
    k=p.id[3:]
    windows=list(spans(k,p.region))
    if not windows:return
    # Work in a padded crop. The edge of the image is not a real wall.
    water=np.pad(p.wet,2,mode="edge")
    use_chart=(p.region=="b2" and k in ("driftveil","pwt")) or k.endswith("_zone_240")
    if use_chart:
        n=3 if k in ("driftveil","pwt") else 1
        a,e=tideways.charts(p.region)[n][k]
        grid,x0,y0=tideways.sound(p.region,n)
        w=grid[e-y0:e-y0+p.h+2*estuaries.PAD,a-x0:a-x0+p.w+2*estuaries.PAD]
        levels=estuaries.soundings(p,w)
    else:
        # Sample the repeating bank from this very scene. This keeps
        # the wave phase across all four sides of a repaired cell.
        cols,rows={"bw_1":(4,9),"b2_1":(0,10),"bw_4":(0,26),"b2_4":(0,26),
                   "bw_driftveil":(12,7),"b2_film":(15,3)}[p.id]
        tile=sprite(p.art["scene"][0]).crop((cols*64,rows*64,cols*64+64,rows*64+64))
        assert np.isin(color_codes(tile),tideways.SURFACE).all()
        tile=np.array(tile)
    for l,t,r,b in windows:
        active=p.wet[t:b,l:r]
        assert active.any(),(p.id,l,t)
        for q in p.reserved:
            if l<=q[0]<r and t<=q[1]<b and p.wet[q[1],q[0]]:
                assert q in p.ports,(p.id,l,t,q)
        section=water[t:b+4,l:r+4]
        pixels=np.repeat(np.repeat(section,16,0),16,1)
        dist=ndimage.distance_transform_edt(pixels)
        # Round the foam by a few pixels. Keep even the western
        # passage beside the tournament hall a complete lane.
        rim=ndimage.gaussian_filter(dist,2.1)[32:-32,32:-32]
        live=pixels[32:-32,32:-32]
        rgb=np.array(im.crop((16*l,16*t,16*r,16*b)))
        rows,cols=np.mgrid[:rim.shape[0],:rim.shape[1]]
        u=cols+l*16;v=rows+t*16
        phase=np.sin(v/3.+u/5.)+.54*np.sin(v/9.-u/6.)
        depth=rim+.62*phase
        layer=Image.new("RGBA",(16*(r-l),16*(b-t)))
        if use_chart:
            estuaries.paint(layer,live,levels[16*t:16*b,16*l:16*r],l+a,t+e)
            blue=np.array(layer)
        else:
            blue=tile[v%64,u%64]
        rgb[live]=blue[live]
        for c,limit in (((163,219,237),4),((218,247,240),3),((248,248,227),2)):
            rgb[live&(depth<limit)]=[*c,255]
        rgb[live&(depth<1.5)]=[159,142,100,255]
        im.paste(Image.fromarray(rgb),(l*16,t*16))
    if k=="film":raceway(p,im)
    if k.endswith("_zone_240"):
        stack(p,im,49,51,50,51)
        stack(p,im,47,52,48,53)
    if k=="4":
        if p.region=="b2":
            stack(p,im,7,105,9,105)
            stack(p,im,8,106,9,106)
        else:stack(p,im,9,106,9,106)


def raceway(p,im):
    """The film lot has a short canal between the grove and its sea
    wall. An overdrawn row of trees once hid the full width of the canal."""
    d=ImageDraw.Draw(im)
    assert p.fixed[10:23,58].all() and p.dry[23,57]
    for left in (False,True):
        u=57*16-4 if left else 58*16+4
        d.rectangle((u-3,160,u+3,367),fill="#b9a182",outline="#6d5446")
        for y in range(161,366,11):
            d.line((u-2,y,u+2,y),fill="#f6e2ae")
            d.line((u-2,y+9,u+2,y+9),fill="#694745")
        d.line((u-2,160,u-2,366),fill="#ffefc6")
    for y in (351,356,361):
        d.line((912,y,927,y),fill="#ffeaa6",width=2)
        d.line((912,y+2,927,y+2),fill="#9a7653",width=2)
    for x in (912,927):
        d.line((x,349,x,370),fill="#714639",width=2)



def stack(p,im,l,t,r,b):
    """An isolated rock cluster separated from its parent by a narrow
    channel. Its two ends must remain visible from both approaches."""
    d=ImageDraw.Draw(im)
    for y in range(t,b+1):
        for x in range(l,r+1):
            assert p.fixed[y,x] and not p.wet[y,x]
            u=x*16+7;v=y*16+6
            d.ellipse((u-9,v-4,u+9,v+10),fill="#b2e3e6",outline="#52a9c9")
            d.polygon([(u-8,v+4),(u-6,v-3),(u,v-8),(u+5,v-6),(u+8,v+3),
                       (u+5,v+7),(u-3,v+8)],fill="#525361",outline="#39394e")
            d.polygon([(u-7,v+4),(u-5,v-3),(u,v-7),(u+5,v-1),(u+2,v+3),
                       (u,v+1),(u-3,v+6)],fill="#818295")
            d.polygon([(u-6,v),(u-5,v-3),(u,v-7),(u+4,v-5),(u+2,v),
                       (u-1,v-1),(u-4,v+3)],fill="#b0ab9b")
            d.line((u-4,v-3,u-1,v-5,u+2,v-4),fill="#dbd8bc",width=2)
            d.line((u+3,v+2,u+1,v+4),fill="#434459")
