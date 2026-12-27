"""Keep the last few steps of adjoining outdoor maps on the same surface."""
from PIL import Image,ImageDraw,ImageChops
from .tiles import surface,sprite,speckle


def swatch(im,x,y,material):
    im.paste(surface(material,speckle(x,y)%8),(16*x,16*y))


def lake(p,im):
    # The hotel background ends between two tile rows. The supplied cliff
    # and diamond pavement should continue to the edge without exposing
    # the map's generic base ground. Only close holes in the two layers.
    uri,l,t=p.art["scene"]
    assert (l,t)==(0,0)
    scene=sprite(uri)
    for x in range(32,53):
        at=(x*16,63*16)
        rect=(*at,at[0]+16,at[1]+16)
        source=scene.crop(rect)
        hidden=ImageChops.lighter(source.getchannel("A"),im.crop(rect).getchannel("A"))
        if hidden.getextrema()[0]==255:continue
        if x>=44:
            tile=scene.crop((x*16,62*16,x*16+16,63*16))
        else:
            # Restore the paved avenue from the clean section of the plaza
            # above it. The hedge stops short of the lower crossing.
            a=14+x%2
            tile=scene.crop((a*16,59*16,a*16+16,60*16))
        assert tile.getchannel("A").getextrema()==(255,255)
        im.paste(tile,at,ImageChops.invert(hidden))


def ravine(p,im,west):
    # Two walks meet beside the foundry. The lower walk on row 16 is a
    # narrow switchback. A continuous cliff, not an extra exit, divides it.
    d=ImageDraw.Draw(im)
    origin=-32 if west else 0
    for y,a,b in ((11,-3,4),(12,-3,4),(13,2,3),(14,2,3),(15,2,3),
                  (15,-2,-1),(16,-1,2)):
        for x in range(a,b+1):
            if (x<0)!=west:continue
            u=x-origin
            assert p.dry[y,u] and not p.step[y,u],(p.id,u,y)
            swatch(im,u,y,"dirt")
    if west:return
    # Return wall on the bend. The old scene has a missing corner and
    # a shard of pavement through a rock on this exact 2 x 2 footprint.
    assert p.fixed[13:16,0:2].all()
    for n in range(2):
        for r in (13,14,15):swatch(im,n,r,"dirt")
    # Two angular boulders, the same colour as the mine rocks along
    # the ridge. Their common shadow stays inside the three blocked rows.
    def rock(x,y,n):
        def shape(points,fill):
            d.polygon([(x+i*n//10,y+j*n//10) for i,j in points],fill=fill)
        shape([(-10,-1),(-9,-11),(-6,-16),(1,-19),(7,-16),(10,-8),(9,-2),(3,0)],"#53363f")
        shape([(-8,-3),(-8,-12),(-5,-15),(1,-18),(6,-15),(8,-8),(7,-4),(2,-2)],"#885462")
        shape([(-5,-9),(-3,-15),(1,-18),(5,-15),(3,-10),(1,-7)],"#be7b80")
        shape([(-8,-8),(-8,-11),(-5,-15),(-4,-10)],"#ebbc99")
        shape([(-4,-8),(2,-7),(2,-2),(-3,-3)],"#703b4e")
        shape([(2,-16),(5,-15),(3,-11),(-1,-12)],"#dda284")
        shape([(4,-13),(6,-14),(8,-8),(5,-9)],"#9f6571")
    rock(10,232,10)
    rock(20,246,11)
    rock(8,252,8)
    rock(24,254,5)


def cobbles(p,im):
    # The pavement ends on the first dry column. The grass strip marks
    # a real encounter table, so the approach is intentionally narrow.
    d=ImageDraw.Draw(im)
    for y in range(19,24):
        assert p.dry[y,0] and p.dry[y,1] and not p.step[y,0]
        swatch(im,0,y,"pavers")
        swatch(im,1,y,"dirt")
    for i,col in enumerate(("#796453","#d5c5a4","#f9e5bd","#ad8e6b","#88624c")):
        d.line((12+i,19*16,12+i,24*16-1),fill=col)
    for j in range(19*16,24*16,8):d.line((13,j,15,j),fill="#88624c")


def worn(im,x,y,w,h,material,other,seed):
    # Short irregular patches of grit at a change of grade. Use actual
    # surface pixels on both sides of the transition, never alpha noise.
    for j in range(h):
        for i in range(w):
            pic=surface(material,(i+j)%5).copy()
            ground=surface(other,(i-j)%3)
            for a in range(0,16,2):
                for b in range(0,16,2):
                    n=speckle(x*16+i*16+a,y*16+j*16+b,seed)%17
                    if i*16+a+n>w*8+7:
                        pic.paste(ground.crop((a,b,a+2,b+2)),(a,b))
            im.paste(pic,((x+i)*16,(y+j)*16))


def finish(p,im):
    name=p.id[7:]
    if name=="valor_lakefront":lake(p,im)
    from .lake_edges import GLADES,glade,terraces
    if name in GLADES:glade(p,im,name)
    if name in ("valor_lakefront","213"):terraces(p,im,name)
    if name in ("205","fuego_ironworks_outside"):ravine(p,im,name!="205")
    if name=="211":cobbles(p,im)
    if name=="eterna":
        # East gate on the other side of this kerb.
        for y in range(19,24):
            for x in range(60,64):
                assert p.dry[y,x] and not p.step[y,x]
                swatch(im,x,y,"pavers")
    if name=="207":
        # The quarry rail ends at a six-tile passage through the bank.
        # Keep two raised abutments outside the walk, not across it.
        assert p.dry[31,9:15].all() and p.fixed[31,8] and p.fixed[31,15]
        d=ImageDraw.Draw(im)
        for x in range(9,15):
            for y in (30,31):
                panel=surface("trail",speckle(x,y)%8).copy()
                lo=16*x
                for i in range(0,16,2):
                    cut=16*30+int((abs(16*(x-12)+i)*5)//16)+speckle(lo+i,42)%6
                    t=max(0,cut-16*y)
                    if t<16:im.paste(panel.crop((i,t,i+2,16)),(lo+i,16*y+t))
        for x in (8,15):
            left=16*x+2
            top=16*31-5
            d.rectangle((left,top,left+11,511),fill="#674136",outline="#54393a")
            d.rectangle((left+2,top+3,left+9,510),fill="#a36948")
            for i in (top,top+8,top+14):
                d.rectangle((left+1,i,left+10,i+4),fill="#ba8452",outline="#835543")
                d.line((left+2,i+1,left+9,i+1),fill="#f7d291")
    if name=="225":
        assert p.dry[13:18,30:32].all()
        worn(im,30,13,2,5,"trail","dirt",12)
