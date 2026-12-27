"""Lay the two Route 4 cuttings into the same sand as the Desert gate.

Everything upright here has a footing outside the walkable grid. Old stacks of
rail and sleepers are still visible below the eastern construction yard.
"""
from PIL import ImageDraw
from .tiles import speckle,surface
from .sandstone import grit,agave,boulder,bluff,post,rope
from functools import lru_cache

DARK="#443747"
BLUE="#496581"
PAINT="#719aad"
LIME="#ffdf92"
SHELL="#fff2d4"
RUST="#b2714c"
RED="#d15d42"
DUST="#c98b4f"


def marker(d,x,y,glyph):
    """Blue square for the settlement, ochre diamonds towards the ruins."""
    u=x*16+8;v=y*16+14
    d.ellipse((u-7,v-4,u+8,v+1),fill="#9f6645")
    d.rectangle((u-3,v-22,u+3,v),fill=BLUE,outline=DARK)
    d.line((u-1,v-11,u-1,v-1),fill=SHELL)
    d.rectangle((u-7,v-22,u+7,v-10),fill=DARK)
    d.rectangle((u-6,v-21,u+6,v-12),fill=RUST if glyph=="sand" else BLUE,outline=LIME if glyph=="sand" else PAINT)
    if glyph=="sand":
        d.line((u-4,v-14,u-1,v-19,u+1,v-16,u+3,v-18,u+4,v-14,u-4,v-14),fill=LIME)
        d.point((u+3,v-19),fill=SHELL)
    else:
        for dx,h in [(-3,5),(0,7),(3,4)]:d.rectangle((u+dx-1,v-13-h,u+dx,v-14),fill=SHELL)


def truss(d,u,v,tone):
    # Steel being unloaded for the houses built in the second chapter.
    d.polygon([(u,v),(u+55,v),(u+63,v-4),(u+7,v-4)],fill=PAINT,outline=DARK)
    d.rectangle((u,v,u+55,v+9),outline=DARK,fill=BLUE)
    for x in range(u+1,u+51,9):
        d.line((x,v+1,x+4,v+7,x+9,v+1),fill=tone)
    d.line((u+1,v+8,u+54,v+8),fill=PAINT)
    d.line((u+56,v,u+62,v-3,u+62,v+5,u+56,v+9),fill=DARK)
    for i in (8,43):
        d.line((u+i+5,v-3,u+i,v,u+i,v+8),fill=LIME,width=2)


def stack(d,x,y,n):
    u=x*16;v=y*16
    d.polygon([(u-2,v),(u+68,v-7),(u+68,v+6),(u+55,v+15),(u,v+15)],fill="#af783f")
    for i in range(n):
        truss(d,u,v-i*10,("#b1ced8","#cac7b9")[i%2])


def screen(d,x,y):
    u=x*16;v=y*16
    d.line((u+3,v+3,u+3,v+15),fill=DARK,width=3)
    d.line((u+2,v+3,u+2,v+14),fill=SHELL)
    d.line((u+1,v+13,u+5,v+13),fill=RUST)
    d.rectangle((u,v,u+15,v+8),outline=DARK,fill=SHELL)
    for i in (1,8):
        d.polygon([(u+i,v+7),(u+i+4,v+1),(u+i+7,v+1),(u+i+3,v+7)],fill=RED)
    d.rectangle((u+2,v-3,u+5,v),fill=LIME,outline=DARK)


def trench(p,pic,late):
    d=ImageDraw.Draw(pic)
    sand=lru_cache(maxsize=None)(grit)
    # There is a second, real matrix above the west path. Its live edge
    # owns the northern rows. Keep a continuation in the background of
    # this field for wide camera views outside the seam.
    def line(y):
        x=17+max(0,min(3,25-y))
        return x-2,x+2
    def stone(x,y):
        if y<32 and x<32:
            a,b=line(y)
            return not a<=x<=b
        return bool(p.fixed[y,x]) if y>=0 else True
    for y in range(38):
        for x in range(39):
            u,v=x*16,y*16
            z=speckle(x,y,24)
            if not stone(x,y):
                if y<32:pic.paste(surface("sandstone",z%8),(u,v))
                continue
            # Separate stepped lips; exposed faces stay on the last solid tile.
            front=(y<37 and not stone(x,y+1))
            side=(x>0 and not stone(x-1,y) or not stone(x+1,y))
            pic.paste(sand(3,z%31),(u,v))
            if front or side:
                bluff(d,u,v,z,front)
            elif z%5:
                for k in (0,8):
                    t=v+k+3+(x//4+y+(k//8))%3
                    d.line((u,t,u+6,t,u+9,t-1,u+15,t-1),fill="#d08d51")
                    d.line((u+6,t+1,u+10,t,u+15,t),fill="#f3b463")
            if not side and (z%47==1 or (y in [31,33,36] and z%6==0)):
                (agave if z%3 else boulder)(d,u+7,v+13,z)
    for l,r,y,h in [(1,12,23,24),(1,6,29,20),(3,9,34,25),(24,34,25,27),
                     (29,35,31,20),(25,31,36,31),(33,38,17,29),(35,38,9,19)]:
        rise(d,l,r,y,h)
    sides(d,15*16-1,28,37,True)
    sides(d,20*16,28,37,False)
    if not late:
        # Keep an uninterrupted fenced storage yard on solid cells.
        for y in range(17,38):
            for x in range(47,64):
                if not p.fixed[y,x]:continue
                pic.paste(sand(0,speckle(x,y)%16),(16*x,16*y))
        for y in range(52,110):
            for x in range(53,64):
                assert p.fixed[y,x]
                pic.paste(sand(0,speckle(x,y)%16),(16*x,16*y))
        sides(d,40*16-1,18,37,True)
        for l,r,y in [(38,39,26),(36,39,34)]:rise(d,l,r,y)
        for x in (53,60):
            for y in (65,73,85,99):boulder(d,x*16+7,y*16+13,x)
    else:
        sides(d,40*16-1,11,37,True)
    forecourt(p,pic,late,sand,d)
    # Reveal the step between the two palettes along the edge of the road.
    for x in (12,22):
        post(d,x,33,18 if x==12 else 12,False)
        agave(d,16*x+13,33*16+15,x)
    for x in (14,20):
        assert p.fixed[35,x]
        marker(d,x,35,"sand")
    # Wind-blown sand from the adjacent map obscures the upper two
    # brick courses. Keep the width of all five northbound lanes.
    for x in range(15*16,20*16):
        h=4+speckle(x//12,2)%9+speckle(x//4,6)%6
        top=32*16
        d.line((x,top,x,top+h),fill="#edc482")
        if x%4==1:d.point((x,top+h+1),fill="#f7d99a")
        if x%5==0:d.point((x,top+h+4),fill="#f2c482")
    entry=43 if late else 40
    for x in (entry-1,entry+7):
        assert p.fixed[36,x]
        marker(d,x,36,"city")
    for x in (15,19,entry,entry+6):
        for y in (38,41,44,47):
            # Low non-blocking guide lights remain inside the cutaway.
            u=x*16+(2 if x in (15,entry) else 9)
            v=y*16+10
            d.rectangle((u,v,u+4,v+3),fill=DARK)
            d.line((u+1,v+1,u+3,v+1),fill=LIME if x<25 else "#9ce5ec")
    if late:
        rope(d,39,41,31,True)
        for x,y in ((39,22),(40,22),(41,29),(39,35)):
            assert p.fixed[y,x]
            (agave if x%2 else boulder)(d,x*16+7,y*16+13,x)
        return
    yard(p,pic,sand,d)
    for x,y,n in [(53,23,2),(51,31,3),(56,34,2),(56,59,2),(56,69,3),(56,76,1),
                  (56,86,3),(56,96,1),(56,107,2)]:
        assert p.fixed[y-2:y+1,x:x+5].all()
        stack(d,x,y,n)
    for x,y in ((49,28),(49,32),(51,25),(54,54),(52,87),(53,107),(53,115)):
        assert p.fixed[y,x:x+3].all()
        for i in range(3):screen(d,x+i,y)
    for x,y in ((51,36),(38,27),(39,33),(47,30),(53,35),(54,56),(52,92),(52,101),(55,111)):
        assert p.fixed[y,x]
        agave(d,x*16+7,y*16+13,x)


def rise(d,left,right,y,height=22):
    # Horizontal courses of sandstone with a flat, wind-abraded top.
    u=left*16;end=(right+1)*16-1;v=y*16+14
    d.rectangle((u,v-height,end,v),fill="#ba7152",outline="#71423e")
    d.line((u,v-1,end,v-1),fill="#874749",width=2)
    for x in range(u,end-9,12):
        z=speckle(x,v,3)
        a=v-height+3+z%5
        d.line((x,a,x+1,v-6,x+6,v-3,min(x+12,end),v-5),fill="#854847",width=2)
        d.line((x+2,a+2,x+3,v-7,x+6,v-5),fill="#e6995b")
        d.line((x+4,a+3,x+6,a+3),fill=RUST)
    d.rectangle((u+1,v-height,end-1,v-height+4),fill="#efa95e")
    for j in range(left,right+1):
        bluff(d,j*16,v-height-8,speckle(j,y),False)
    for x in (u+1,end-3):
        d.line((x,v-height,x,v-6),fill=RUST,width=2)


def sides(d,u,t,b,left):
    # Cut exposed faces into the two sides of the road, up to the exact
    # extent of the walkable tiles. Leave the foot of the embankment solid.
    v=t*16
    direction=-1 if left else 1
    def xy(a,k):return (u+a*direction,v+k)
    for y in range(t,b+1):
        z=speckle(u,y,23)
        v=y*16
        for x in range(10):
            d.line([xy(x,0),xy(x,15)],fill="#8e5346" if x<4 else "#c27a4d")
        d.line([xy(0,0),xy(0,15)],fill="#683d44")
        d.line([xy(9,0),xy(10,5),xy(7,10),xy(10,15)],fill="#ffe19a",width=2)
        d.line([xy(6,0),xy(8,6),xy(6,10),xy(7,15)],fill="#ac6141")
        d.line([xy(1,6+z%3),xy(4,6+z%3),xy(8,4+z%3)],fill="#7f4841")
        d.line([xy(3,7+z%3),xy(6,6+z%3)],fill="#eea867")
        if z%6==2:agave(d,*xy(17,11),z)


def garden(d,x,y,w):
    u=x*16;v=y*16;r=u+16*w-1
    d.rounded_rectangle((u,v,r,v+15),3,fill="#664555",outline=DARK)
    d.rounded_rectangle((u,v,r,v+11),3,fill="#437065",outline="#354c54")
    for i in range(u+3,r-2,6):
        d.ellipse((i-2,v-3,i+3,v+6),outline="#36615b",fill="#6eac70")
        d.line((i-1,v-1,i+1,v-2),fill="#c3d878")
        d.line((i-1,v+5,i+1,v+2),fill="#cdd57a",width=2)
        if i%4:
            d.line((i-2,v+1,i+2,v+1),fill=SHELL,width=2)
            d.line((i,v-1,i,v+3),fill=LIME)
    d.rectangle((u,v+10,r,v+12),fill="#d8ac83",outline="#765159")


def forecourt(p,pic,late,sand,d):
    threshold=10 if late else 9
    # Erase the old arch baked into the plaza image. The clock façade lives
    # in a separate sorted layer and is centred on the doorway at column 45.
    for y in range(16 if late else 18):
        for x in range(39,64):
            z=speckle(x,y,9)
            u=x*16;v=y*16
            if not p.fixed[y,x] or x in range(45,48) and y>=threshold:
                pic.paste(surface("quay" if y<=threshold+3 and 45<=x<=47 else "promenade",z%8),(u,v))
            else:pic.paste(sand(3,z%31),(u,v))
    if late:
        for y in (12,13):
            for x in (44,48):
                assert p.fixed[y,x]
                garden(d,x,y,1)
        for x in (40,48):
            garden(d,x,11,5)
            for i in (0,2,4):agave(d,(x+i)*16+8,11*16-5,i)
        sides(d,40*16-1,11,15,True)
        sides(d,53*16,11,15,False)
        for x in (44,48):
            for y in (10,11):garden(d,x,y,1)
        for x in (40,49):
            rise(d,x,x+3,9,26)
        rise(d,53,63,15,18)
        rise(d,56,63,9,27)
        for x in (54,56,61):
            agave(d,x*16+8,14*16-6,x)
        garden(d,49,15,1)
    else:
        for x in (39,48):
            rise(d,x,x+5,9,26)
        rise(d,50,63,16,22)
        for x in (43,48):garden(d,x,10,2)
        for x in (42,50):agave(d,x*16+6,10*16+11,x)
        sides(d,43*16-1,11,17,True)
        sides(d,50*16,11,16,False)
        rise(d,39,42,17,21)
        for j in range(18,26):
            for i in range(40,50):
                if not p.dry[j,i]:continue
                k="sandstone" if j>=20 and i<=46 else "promenade"
                pic.paste(surface(k,speckle(i,j)%8),(i*16,j*16))
        rise(d,59,63,23,22)
        rise(d,60,63,30,26)
        for x in (53,55,58):agave(d,x*16+7,18*16,x)
        for j in range(25,38):
            u=47*16+3;v=j*16
            d.rectangle((u,v,u+6,v+15),fill="#815352",outline=DARK)
            d.line((u+1,v,u+1,v+15),fill=LIME)
            d.line((u+1,v+2,u+5,v+6),fill=DARK,width=2)
            if j%3==0:
                d.rectangle((u-2,v-5,u+8,v+7),fill=BLUE,outline=DARK)
                d.line((u,v-3,u+5,v-3),fill=PAINT)
    u=45*16;v=threshold*16
    d.rectangle((u,v,u+15,v+9),fill=BLUE,outline=DARK)
    d.line((u+3,v+7,u+7,v+3,u+12,v+7),fill=LIME,width=2)
    for i in (1,4,7):
        d.line((u,v+9+i,u+47,v+9+i),fill=BLUE)
        d.line((u,v+10+i,u+47,v+10+i),fill=SHELL)


def yard(p,pic,sand,d):
    """Temporary boundary follows the stepped excavation. All uprights
    stand on closed ground including the recess above the workmen."""
    last=None
    for y in range(52,116):
        x=1+int(p.dry[y].nonzero()[0][-1])
        # The doorway at the south end has a paved apron, not a fence.
        for i in range(x,64 if y<111 else 57):
            if y==52 and i<=50:continue
            if y>111 and i>=56:continue
            assert p.fixed[y,i]
            pic.paste(sand(0,speckle(i,y)%16),(i*16,y*16))
        u=x*16;v=y*16
        if last is not None and last!=u:
            high=v-2 if u>last else v+2
            for i in (0,4):
                d.line((last+5,high+i,u+5,high+i),fill=BLUE,width=3)
                d.line((last+5,high+i-1,u+5,high+i-1),fill=LIME)
        last=u
        d.rectangle((u+2,v,u+8,v+15),fill=BLUE)
        d.line((u+3,v,u+3,v+15),fill=SHELL)
        d.line((u+7,v,u+7,v+15),fill=DARK)
        d.line((u+9,v,u+10,v+15),fill=DUST)
        if y%2==0:
            d.rectangle((u,v-7,u+10,v+6),outline=DARK,fill=RUST)
            d.rectangle((u+1,v-5,u+9,v+2),outline=LIME,fill=RED)
            d.line((u+2,v-4,u+8,v-4),fill=SHELL)
        # Wheel ruts and paired pallets in the fenced section only.
        for i in (60,61):
            if y>=111:break
            for k in range(2):
                z=speckle(i,y,k)
                for j in (0,5,10):
                    a=i*16+k*6-6
                    d.line((a,v+j,a+3,v+j+2),fill="#cc9b62" if z%2 else "#e4b96e")
                    d.line((a+3,v+j+3,a+5,v+j+2),fill="#ffeba0")
    for x,y in [(54,62),(58,63),(54,70),(56,81),(54,89),(55,97),(57,101)]:
        for j in range(2):
            u=x*16+j*17;v=y*16
            d.rectangle((u+1,v+2,u+17,v+17),fill=DUST)
            d.rectangle((u,v-4,u+15,v+15),fill=RUST,outline=DARK)
            d.rectangle((u+2,v,u+13,v+13),fill="#845044",outline=LIME)
            d.line((u+3,v+2,u+12,v+11),fill=LIME)
            d.line((u+3,v+11,u+12,v+2),fill=LIME)
            d.line((u+2,v-3,u+13,v-3),fill=LIME)
