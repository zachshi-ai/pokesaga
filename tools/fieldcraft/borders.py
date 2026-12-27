"""Small, hand-surveyed joins between the two halves of Unova roads.

All measurements are local field cells. Draw flush thresholds on walking
lanes, and put posts, retaining walls and vegetation on closed shoulders.
"""
from PIL import Image,ImageDraw
import numpy as np
from .tiles import surface,speckle,sprite
from .boulevard import color_codes


def fill(im,kind,l,t,r,b):
    for j in range(t,b):
        for i in range(l,r):
            im.paste(surface(kind,speckle(i,j,43)%8),(i*16,j*16))


def pierpost(d,u,v):
    d.ellipse((u-5,v-2,u+5,v+2),fill="#704b43")
    d.rectangle((u-3,v-9,u+3,v),fill="#a66449",outline="#613c3b")
    d.line((u-2,v-7,u-2,v-2),fill="#dc9453")
    d.rectangle((u-4,v-11,u+4,v-7),fill="#f2bf7d",outline="#623f3b")
    d.line((u-3,v-10,u+3,v-10),fill="#fff2bd")
    d.point((u,v-9),fill="#a56745")


def cable(d,l,r,y,n=2):
    xs=[l+(r-l)*i//n for i in range(n+1)]
    for x,x1 in zip(xs,xs[1:]):
        for dv,c in ((-5,"#6a4541"),(-6,"#ecce86")):
            yy=y+dv
            d.line((x,yy,x+5,yy+2,(x+x1)//2,yy+3,x1-5,yy+2,x1,yy),fill=c,width=2)
    for x in xs:pierpost(d,x,y)


def risers(d,u,v,w,n):
    for j in range(n):
        d.rectangle((u,v,u+w-1,v+6),fill="#956748",outline="#714538")
        d.rectangle((u+1,v+1,u+w-2,v+3),fill="#dfad72")
        d.line((u+1,v+1,u+w-2,v+1),fill="#ffe3a5")
        d.line((u+1,v+4,u+w-2,v+4),fill="#b67b50")
        v+=7


def shells(d,positions):
    for i,j in positions:
        u=i*16+7;v=j*16+6
        d.arc((u-4,v-4,u+4,v+3),0,170,fill="#c79767",width=2)
        d.arc((u-4,v-4,u+4,v+2),180,345,fill="#f5dbaf",width=2)
        d.line((u-2,v-1,u+2,v-1),fill="#fffbde")
        d.line((u-1,v+1,u+2,v+1),fill="#eca488")
        d.point((u-5,v+6),fill="#dcac65")


def swatch(p,im,i,j,rects):
    key,x,y=p.art["scene"]
    a=i*16-x;b=j*16-y
    tile=sprite(key).crop((a,b,a+16,b+16))
    assert tile.getchannel("A").getextrema()==(255,255)
    for l,t,r,h in rects:
        assert not p.wet[t:h,l:r].any(),(p.id,l,t)
        for row in range(t,h):
            for col in range(l,r):im.paste(tile,(col*16,row*16))


def undella(p,im,d):
    # Old west cul-de-sac. Its original two boulders sat directly on
    # the walkable return lanes. The dead end is a tiny raised overlook.
    if p.region=="bw":
        assert p.dry[26:28,5:10].all() and p.dry[28:32,7].all()
        swatch(p,im,15,26,[(5,28,10,32),(11,28,14,32),(14,29,19,31)])
        fill(im,"plank",5,26,10,28)
        for l,r in ((5,7),(8,10)):
            assert p.fixed[28:30,l:r].all()
            fill(im,"sandstone",l,28,r,30)
            d.line((l*16,448,r*16-1,448),fill="#6d4447",width=2)
            d.line((l*16,477,r*16-1,477),fill="#ad7750",width=3)
            cable(d,l*16+3,r*16-4,454,1)
        risers(d,111,448,18,4)
        cable(d,81,158,415,3)
        for u in (78,161):
            pierpost(d,u,430)
            pierpost(d,u,446)
        # Planks end at the return point of the cross-region jetty.
        # The unbroken sand at x=11 and x=14..18 still goes to route 14.
        assert p.fixed[31,12:14].all() and p.fixed[28,12:14].all()
        fill(im,"teak",12,29,14,32)
        fill(im,"plank",14,29,16,31)
        d.line((192,464,255,464),fill="#86553f",width=2)
        d.line((224,495,255,495),fill="#85533a",width=2)
        d.line((193,491,193,511),fill="#553940",width=2)
        d.line((222,495,222,511),fill="#553940",width=2)
        cable(d,195,220,461,1)
        for u in (194,221):
            pierpost(d,u,506)
            d.rectangle((u-2,498,u+2,500),fill="#ffcb47")
        for v in (485,490):
            d.line((211,v,216,v+4,221,v),fill="#66454a",width=3)
            d.line((211,v-1,216,v+3,221,v-1),fill="#fff4aa",width=2)
        shells(d,[(6,30),(15,28),(17,31)])
        # A two-tile beach at the foot of the eastern terrace had
        # a solid-looking rock painted across both lanes.
        swatch(p,im,15,26,[(53,16,64,18)])
        assert p.dry[16:18,53:64].all()
        cable(d,53*16+4,64*16-5,255,6)
        shells(d,[(55,16),(62,17)])
    else:
        # End the ochre sides before the three-cell passage opens
        # to the beach. No hard colour break along the sector boundary.
        swatch(p,im,16,29,[(6,31,9,32)])
        for j in range(6,9):
            u=j*16
            for a in range(16):
                height=4+speckle(j,a//4,3)%5
                d.line((u+a,496,u+a,496+height),fill="#efd291")
                d.point((u+a,496+height+3),fill="#e4bf81")
        cable(d,53*16+4,64*16-4,255,6)
        shells(d,[(14,30),(12,27)])
    i,j=(15,26) if p.region=="bw" else (16,29)
    fringe(p,im,i,j,[(17,24,19,32)])
    fringe(p,im,i,j,[(48,18,53,21),(48,21,50,24)])
    shells(d,[(17,27),(49,20)])


def sandspit(p,im,d):
    # Beach at the north of Route 17. Finish its sill against the sea
    # in the neighbouring quadrant, including the area below the buoy.
    assert p.dry[32,32:37].all()
    for u in range(512,587):
        v=512+speckle(u//6,32,9)%3
        d.line((u,512,u,v+5),fill="#e8ce84")
        d.line((u,512,u,v+2),fill="#fff3c5")
        d.line((u,512,u,v),fill="#cbf8df")
    shells(d,[(33,33),(35,35)])


def bay(p,im,d):
    assert p.dry[48:50,:8].all()
    if p.region=="bw":
        # The retaining wall turns north here. Neither of the two
        # cells to the west is part of the cliff.
        swatch(p,im,5,43,[(0,48,4,50)])
        fringe(p,im,5,43,[(6,21,11,23),(6,23,8,50)],-32*16)
        shells(d,[(9,21),(7,27),(6,42)])
        # The final rocks of the headland must stay at the end of
        # the bend. They used to appear at x=8, in mid-path.
        for x,y in ((11,21),(12,21)):
            crag(p,d,x,y,False)
        cable(d,4,44,767,2)
    else:
        fill(im,"promenade",0,48,2,50)
        for i in range(2):
            u=32+i*16
            d.rectangle((u,773+i*16,u+11,779+i*16),fill="#e8d3ac",outline="#c6a572")
            d.line((u+1,774+i*16,u+10,774+i*16),fill="#ffefca")
        cable(d,4,44,767,2)
        shells(d,[(5,48)])
    if p.region=="b2":
        # A broad strand wraps the western headland. Follow the
        # rounded edge of the open sand instead of checkerboard dirt.
        shore_sand(p,im,0,15,11,50,128,96)
        escarpment(p,im,d,128,96)
        # Visual back to the tide staff, on the blocked shoulder.
        pierpost(d,40,490)
        sea_arch(p,im,d)


def shore_sand(p,im,l,t,r,b,ox,oy):
    area=(l*16,t*16,r*16,b*16)
    key,x,y=p.art["scene"]
    src=sprite(key).crop((area[0]-x,area[1]-y,area[2]-x,area[3]-y))
    src.alpha_composite(im.crop(area))
    codes=color_codes(src)
    sand=np.isin(codes,[0xdecd83,0xede0a8,0xcebd73,0xd5b46a,0xddd098,0xeee6a4,
                        0xe9d39b,0xf6edba,0xc8b76d,0xcdbc72,0xc0b378])
    from scipy import ndimage
    # Smooth the surveyed path across individual metatile corners.
    # Run on cell coverage first, to avoid blurring a single pixel of
    # the stairs, parapets, flowers, or other art outside the palette.
    road=np.isin(codes,[0xdecd83,0xcebd73,0xd5b46a])
    count=lambda a:a.reshape(b-t,16,r-l,16).mean(axis=(1,3)).astype("float32")
    fields=count(road)
    # The beach follows one diagonal around the bay and divides at the stairs.
    if p.id in ("b2_13","b2_b2_zone_240"):
        for j in range(b-t):
            y=j+t+oy
            if 111<=y<131:
                for i in range(r-l):
                    x=i+l+ox
                    if x>=116:
                        middle=119+2*np.sin(x/5.)
                        fields[j,i]=max(0.,min(1.,2.2-min(abs(y-middle),abs(x-129-2*np.sin(y/6.)))))
    w,h=src.size
    coverage=ndimage.gaussian_filter(fields,.72,mode="nearest")
    blur=np.asarray(Image.fromarray(coverage).resize((w,h),Image.Resampling.BILINEAR))
    yy,xx=np.nonzero(sand)
    x=xx+(l+ox)*16;y=yy+(t+oy)*16
    rng=(x*7+y*53+x*y*3+x*x*5+y*y*9)%113
    compact=blur[yy,xx]>.34+.05*np.sin(x/5+y/6)+.05*np.sin(x/12-y/7)
    out=np.array(im.crop(area))
    out[sand]=[245,228,178,255]
    out[yy[compact],xx[compact]]=[235,210,148,255]
    for pick,c in ((rng<=1,[222,185,121,255]),(rng==9,[255,247,202,255])):
        out[yy[pick],xx[pick]]=c
    im.paste(Image.fromarray(out),area[:2])


def finish(p,im):
    name=p.data["id"][6:]
    d=ImageDraw.Draw(im)
    from .berths import outset
    outset(p,im,d)
    inland(p,im,d,name)
    northern(p,im,d,name)
    market_bend(p,im,d,name)
    ring_walk(p,im,d,name)
    foundry_bridge(p,im,d,name)
    if name=="undella":undella(p,im,d)
    if name=="17":sandspit(p,im,d)
    if name.endswith("_zone_240"):bay(p,im,d)
    if name=="13":
        shore_sand(p,im,0,41,128,128,0,0)
        if p.region=="b2":
            escarpment(p,im,d,0,0)
            shells(d,[(126,113),(123,119),(126,125)])


def coping(d,l,r,y,wide=False):
    """Stone edge flush with both surfaces."""
    for i,c in enumerate(("#615757","#b2a28e","#f2e4be","#c7b8a3","#908679")):
        d.line((l,y+i,r,y+i),fill=c)
    for u in range(l+5,r-2,14 if wide else 9):
        d.line((u,y+1,u,y+4),fill="#706964")
        d.line((u+1,y+1,u+1,y+3),fill="#fff3d4")


def post(d,x,y,gold=False):
    edge="#48424e"
    d.ellipse((x-7,y-3,x+7,y+2),fill="#655a59")
    d.rectangle((x-5,y-15,x+5,y),fill="#7a7c89",outline=edge)
    d.rectangle((x-4,y-12,x+3,y-3),fill="#b7b7b4")
    d.line((x-4,y-12,x-4,y-4),fill="#e2dcbd",width=2)
    d.rectangle((x-7,y-17,x+7,y-12),fill="#9ca1a6",outline=edge)
    d.line((x-5,y-16,x+5,y-16),fill="#eff1da")
    if not gold:return
    d.polygon([(x-4,y-20),(x,y-24),(x+4,y-20),(x,y-16)],
              fill="#e4a04b",outline="#53434b")
    d.point((x-1,y-21),fill="#fff48d")


def daisies(d,x,y,color=0):
    for j in range(5):
        dx,dy=((-5,0),(1,-5),(5,1),(-1,4),(-2,-1))[j]
        u=x+dx;v=y+dy
        d.ellipse((u-3,v-2,u+3,v+3),fill="#4d9a4b",outline="#297044")
        d.line((u-2,v,u,v-1),fill="#b8dd5b")
        if (j+color)%3==0 or j==4:
            petals=["#ff875c","#9f88f6","#fff2b4","#e77bc0"][color]
            d.ellipse((u-2,v-4,u+2,v),fill=petals,outline="#7e5048")
            d.line((u-1,v-3,u+1,v-3),fill="#ffe79a")
            d.point((u,v-2),fill="#ebbc41")


def fan(im,d,x,kind):
    """A shallow fan of broken-in pavement where a trail meets a town.
    Ends taper in full brick courses so there is no isolated half-tile."""
    fill(im,kind,x-1,0,x+2,1)
    u=x*16+8
    for j in range(3):
        a=j*8
        r=21-5*j
        for side in (-1,1):
            i=u+side*r
            width=4 if j==2 else 7
            l=i-width;t=a
            stamp=surface(kind,j%6)
            im.paste(stamp.crop((0,0,2*width+1,7)),(l,t))
        if j==0:coping(d,u-28,u+27,0,True)


def northern(p,im,d,name):
    if name in ("1","2"):
        first=name=="1"
        x=54 if first else 51
        left=52 if first else 48
        assert p.dry[:3,left:left+6].all()
        kind="promenade" if first else "quay"
        # Three walking lanes. Keep the grassy shoulders clear for the
        # rival, and put boundary stones on the flanking forest cells.
        fill(im,"lawn",left,0,left+6,3)
        fill(im,"trail",x-1,0,x+2,3)
        fan(im,d,x,kind)
        for a in [left-1,left+6]:
            assert p.fixed[0,a]
            post(d,a*16+8,15)
            for i in [1,2]:
                daisies(d,a*16+8,16*i+7,(i if first else i+1))
        for u,v in ((x*16+3,23),(x*16+22,32),(x*16-13,26)):
            d.line((u,v,u+3,v),fill="#c5a577")
            d.line((u+1,v+1,u+5,v+1),fill="#f2de98")
        if first:
            # At the southern end the path shifts a single cell on
            # entering Nuvema. Shift within the path, away from trees.
            fill(im,"trail",54,62,56,64)
    if name=="nuvema":
        assert p.dry[0,18:24].all()
        fill(im,"trail",20,0,23,2)
        for i in range(14):
            n=i//3+1
            d.line((319-i,0,319-i,17-n*3),fill="#decd83")
        for a in (17,24):
            daisies(d,a*16+6,9,2)
            daisies(d,a*16+7,27,0)
    if name=="striaton":
        # Free the middle of the vine walk. The four original low bars
        # read like a fence through the middle of the only garden exit.
        assert p.dry[0:6,14:17].all()
        fill(im,"lawn",13,0,18,6)
        fill(im,"trail",14,0,17,2)
        # Continue the fountain paving under the pergola. The far ends
        # of the threshold stay on the same material as Route 3.
        fill(im,"promenade",14,2,17,6)
        for i in (13,17):
            assert p.fixed[2:6,i].all()
            a=16*i+8
            d.rectangle((a-5,38,a+5,95),fill="#a86a42",outline="#5e483a")
            d.line((a-3,38,a-3,95),fill="#ffda81",width=2)
            for j in (38,65,91):
                d.rectangle((a-6,j-5,a+6,j+4),fill="#9b5636",outline="#543d37")
                d.line((a-5,j-4,a+5,j-4),fill="#f7c464",width=2)
                for dx,dy in ((0,-9),(-2,-16),(3,-18)):
                    daisies(d,a+dx,max(37,j+dy),2 if dy==-16 else 1)
        coping(d,224,271,30)
    if name=="7":
        # The left spur at the foot of Twist Mountain ends against the
        # hill. Paint the entire passable row, even its four-cell return.
        assert p.dry[0,40:56].all()
        fill(im,"meadow",40,0,44,1)
        fill(im,"trail",44,0,51,2)
        for a in (40,41,43):
            d.line((a*16+8,9,a*16+12,8),fill="#f9ecc5",width=2)
        for a in (42,43):
            daisies(d,a*16+7,23,2)
        for a in (45,47,49):
            d.line((a*16,4,a*16+10,5),fill="#dfb277",width=2)
        # The route branches. Don't erase the wild grass or plank
        # crossing in the second row, either of which can be stepped on.
        fill(im,"trail",47,2,49,3)
    if name=="6":
        # Below the western stairs there is room for a landing. The
        # eastern flight descends directly into deep encounter grass.
        fill(im,"trail",6,0,9,1)
        risers(d,96,0,48,1)
        for a in (6,8):
            d.line((a*16+6,10,a*16+9,10),fill="#c39766")


def scene(p,im):
    key,x,y=p.art["scene"]
    layer=Image.new("RGBA",im.size)
    layer.alpha_composite(sprite(key),(x,y))
    layer.alpha_composite(im)
    return layer


def trade_road(p,im,d):
    """Match Driftveil's cart path to the cut-stone commercial square.
    Only treat the connected dusty roads. The same brown occurs on
    shingles, quays, the market canopy, and the slopes above the gym.
    """
    from scipy import ndimage
    code=color_codes(scene(p,im))
    labels,_=ndimage.label(np.isin(code,[0x958b67,0x7a7b5e]))
    ids=np.flatnonzero(np.bincount(labels.ravel())[1:]>700)+1
    mask=np.isin(labels,ids)
    if p.region=="b2":
        # The lower square has an intact two-tone diagonal mosaic,
        # with a few pixels of the same pigment at every joint.
        mask[23*16:]=False
    assert mask[21*16+5,4*16+5],p.id
    # Tiny highlights in a paving stone must not start new gutters.
    # Use the silhouette for distance, keep the colour selection for ink.
    inside=ndimage.binary_closing(mask,iterations=4)
    for i in range(4):
        mask|=ndimage.binary_dilation(mask)&np.isin(code,[0xb1ae8f,0x676658,0xac9c73,0x91928c])
    if p.region=="b2":mask[23*16:]=False
    yy,xx=np.nonzero(mask)
    # Worn centre, staggered limestone blocks, recessed gutter.
    light="#e0cfa8"
    x=(xx+8*((yy//10)%2))%16
    y=yy%10
    seed=(xx//16*7+yy//10*11+xx//16*(yy//10))%17
    colors=np.array([list(bytes.fromhex(c)) for c in
        ("af9f80","ab997c","a19477","caba98","897b67","706556","91836c")])
    # The narrow gutter follows the actual radius of bends.
    band=ndimage.distance_transform_edt(inside)[yy,xx]
    tile=np.where(seed<5,1,0)
    tile[(x==1)|(y==1)]=3
    tile[(x==0)|(y==0)]=2
    tile[band<4]=4
    tile[band<2]=6
    tile[band==0]=5
    tile[(band>4)&(band<6)]=3
    out=np.array(im)
    out[yy,xx,:3]=colors[tile]
    out[yy,xx,3]=255
    im.paste(Image.fromarray(out))
    # A flush joint, never a step over the middle of the route.
    fill(im,"trail",0,20,2,23)
    for v in range(320,368):
        u=32+(v//8%2)*6
        d.line((31,v,u,v),fill="#e0c983")
        d.line((u+1,v,u+3,v),fill="#b69b71")
    for i in (6,17,31,39,47):
        v=328
        u=i*16
        if not mask[v-3:v+5,u-5:u+7].all():continue
        d.rectangle((u-6,v-4,u+6,v+4),fill="#54535b",outline=light)
        for j in range(u-4,u+6,3):d.line((j,v-2,j,v+2),fill="#99978a",width=2)
    # A wheel rut rather than an empty strip at the village entrance.
    for i in (0,1):
        for j in (0,1,2):
            u=16*i+4+j*3
            v=326+11*j+2*i
            d.line((u,v,u+3,v+1),fill="#ceaa68")
            d.point((u+1,v+1),fill="#f2dc94")


def market_bend(p,im,d,name):
    if name=="driftveil":trade_road(p,im,d)
    if name=="6":
        assert p.dry[52:55,61:64].all()
        fill(im,"trail",61,52,64,55)
        for v in range(52*16,55*16,10):
            u=991+speckle(v,2,60)%19
            d.line((u,v,u+6,v),fill="#ddba71")
    if name=="nacrene":
        # Two paths separated by a low boundary, including a narrow
        # path behind the museum. A lamp used to overlap the smaller one.
        assert p.fixed[11,:6].all()
        fill(im,"lawn",0,9,3,12)
        fill(im,"trail",0,10,7,11)
        fill(im,"lawn",0,15,3,16)
        fill(im,"promenade",0,12,3,15)
        for y in (9,11):
            for x in range(1,111,11):
                daisies(d,x,y*16+9,0 if y==9 else 2)
        # Offset end pavers continue into the forest track.
        for y in (12,13,14):
            u=4+(y%2)*6
            d.rectangle((0,y*16,u,y*16+15),fill="#d9c882")
            d.line((u+1,y*16,u+1,y*16+15),fill="#a18e72")
        for x in (6,23,39):daisies(d,x,262,1)
    if name=="pinwheel":
        assert p.dry[10,29:32].all()
        fill(im,"trail",29,10,32,11)
        for y in (12,13,14):
            for u in (494,503):
                v=16*y+speckle(u,y,54)%11
                d.line((u,v,u+5,v),fill="#bf9665")
                d.line((u+1,v+1,u+6,v+1),fill="#ebce8e")


def inset(d,u,t,b):
    """A single row of cut kerbstones rotated along a north-south joint."""
    for i,c in enumerate(("#685d5b","#afa598","#ede6c6","#bdbaaa","#878683")):
        d.line((u+i,t,u+i,b),fill=c)
    for v in range(t+6,b-2,12):
        d.line((u+1,v,u+4,v),fill="#78756b")


def ring_walk(p,im,d,name):
    if name=="lacunosa":
        # Open two real breaks in the cobbled ring. Keep the elevated
        # walkway (x=1..26) and its steps on their original levels.
        src=scene(p,im)
        assert p.dry[25:28,:2].all() and p.dry[14:20,28:32].all()
        im.paste(src.crop((64,400,96,448)),(0,400))
        im.paste(src.crop((63,449,80,512)),(0,449))
        d.line((0,447,32,447),fill="#6f7079")
        for y in (14,16,18):
            im.paste(src.crop((29*16,15*16,30*16,17*16)),(31*16,y*16))
        inset(d,506,224,319)
        # The turn just north of the eastern opening is also open.
        # The two sentry posts sit across the boundary on Route 13.
        # West landing narrows from five cells to three. The apron at
        # y=28..29 is how a player reaches the lower service walk.
        inset(d,1,400,479)
        post(d,9,398,True)
        for u in (46,67):daisies(d,u,461,0)
    elif name=="12":
        assert p.dry[25:30,63].all()
        assert p.fixed[28,62]
        fill(im,"trail",62,25,64,28)
        fill(im,"pavers",63,25,64,30)
        inset(d,1005,400,447)
        post(d,1001,461,True)
        for x in (60,61):daisies(d,16*x+7,462,2)
    elif name=="13":
        assert p.dry[14:20,32:35].all()
        fill(im,"pavers",32,14,33,20)
        fill(im,"trail",33,16,35,19)
        fill(im,"meadow",34,14,38,16)
        for u in (34,35,37):daisies(d,u*16+7,225,2)
        for y in (14,15,19):
            v=y*16
            d.rectangle((527,v+3,535,v+9),fill="#c1c3ae",outline="#969487")
            d.line((529,v+4,533,v+4),fill="#e5e3c8")
        for y in (13,20):
            assert p.fixed[y,33]
            post(d,535,y*16+11,True)
        for i in (34,35):daisies(d,i*16+8,20*16+11,1)


def foundry_bridge(p,im,d,name):
    if name=="virbank":
        # This is a road bridge across an open industrial canal.
        # Its former bottom strip remained dark blue above dry lanes.
        assert p.dry[31,4:32].all() and p.dry[31,2]
        fill(im,"slate",4,31,32,32)
        fill(im,"pavers",2,29,3,32)
        fill(im,"pavers",21,30,22,32)
        fill(im,"pavers",28,30,29,32)
        d.line((64,511,511,511),fill="#4a505c")
        for i in (17,18,19):
            d.line((i*16,511,i*16+15,511),fill="#545668")
        # Yellow reflective studs along the kerb facing the piers.
        for i in range(5,32):
            if i in (17,18,19,21,28):continue
            u=i*16+5
            d.rectangle((u,505,u+5,507),fill="#c6975d",outline="#494655")
            d.line((u+1,505,u+4,505),fill="#ffe9a2")
        for u in (367,431):
            d.line((u,490,u,507),fill="#565769")
    elif name=="b2_zone_456":
        for x in (2,21,28):
            assert p.dry[0,x] and p.dry[1,x]
            fill(im,"pavers",x,0,x+1,2)
        assert p.wet[0,23:27].all()
        # The lip of the bridge is flush. Rail posts stand on either
        # abutment, separated from the first usable row of water.
        for i in range(3):
            d.line((359,i,440,i),fill=("#c4b490","#756a5a","#373e54")[i])
        for i in range(4):
            d.line((360,4+i,439,4+i),fill=("#2e475a","#406481","#48789c","#517ca6")[i])
        for x in (22,27):
            u=x*16+8
            d.rectangle((u-6,0,u+6,13),fill="#8c9092",outline="#454452")
            d.rectangle((u-5,1,u+5,9),fill="#c4c7bb",outline="#e9e6d6")
            d.line((u-3,6,u+3,6),fill="#b4633e",width=2)


def track(p,im,path,width):
    """A soft shoulder over grass. Do not touch speed pads, deep
    grasses, the small flowers, water, or single-use objects."""
    from scipy import ndimage
    base=scene(p,im)
    full=Image.new("L",im.size)
    d=ImageDraw.Draw(full)
    d.line([(i*16+8,j*16+8) for i,j in path],fill=255,width=width,joint="curve")
    rect=full.getbbox()
    l,t,r,b=rect
    l=max(0,l-12);t=max(0,t-12);r=min(im.width,r+12);b=min(im.height,b+12)
    area=l,t,r,b
    patch=np.array(im.crop(area))
    depth=ndimage.gaussian_filter(np.asarray(full.crop(area),np.float32),3.)
    y,x=np.indices(depth.shape)
    a=x+l;v=y+t
    sel=p.dry[v//16,a//16]&~p.encounters[v//16,a//16]
    code=color_codes(base.crop(area))
    sel&=np.isin(code,[0x73cda4,0xa4c3c9,0x43a982,0x73c5a4,0xa4d5c5,0x41b483,
                       0x89d57c,0xb4ff83,0xabab79])
    noise=((a//4*17+v//5*53+a//4*(v//3)*5)%97)
    fill=sel&(depth+noise>156)
    patch[fill]=[222,205,131,255]
    patch[fill&(depth+noise<164)]=[171,171,121,255]
    grey=((x*13+v*7+v*v*9)%65)
    patch[fill&(grey==2)]=[238,230,164,255]
    patch[fill&(grey==4)]=[213,180,106,255]
    im.paste(Image.fromarray(patch),(l,t))


def inland(p,im,d,name):
    if name=="icirrus":
        # Continue the two different roads all the way across the seam.
        track(p,im,[(19,-1),(19,2),(19,5),(19,8)],43)
        track(p,im,[(49,31),(49,33),(50,35)],38)
    elif name=="8":
        track(p,im,[(17,29),(17,33)],38)
    elif name=="mistralton":
        track(p,im,[(53,31),(53,37)],38)
    elif name=="7":
        track(p,im,[(21,61),(21,65)],38)
    elif p.id=="b2_reverse":
        # The volcanic town gives way to lighter soil. The eastern toe
        # of this apron passes directly below the first long grass.
        a=np.array(im.crop((0,15*16,9*16,21*16)))
        for y in range(96):
            edge=20+speckle(y//6,3,9)%14
            for x in range(130):
                j=15+y//16;i=x//16
                if p.encounters[j,i] or not p.dry[j,i]:continue
                if not p.is_lane((i,j)) and x>15:continue
                if not 27<=y<79 and x>31:continue
                k=speckle(x//3,y//2,25)
                r=x-edge+int(abs(y-51)*.44)
                if r<0:
                    color=(213,115,98) if k%7>1 else (237,149,114)
                elif r<32 and k%9<7-r//6:
                    color=(230,153,104)
                elif (r<51 and k%13<4) or (r<81 and k%32<2):color=(223,177,104)
                else:continue
                a[y,x]=(*color,255)
        im.paste(Image.fromarray(a),(0,15*16))
    elif p.id=="bw_zone_191":
        assert p.dry[:4,15:20].all()
        fill(im,"pavers",15,0,20,2)
        fill(im,"promenade",16,0,19,2)
        coping(d,240,319,0,True)
        for u in (236,323):post(d,u,23)



def fringe(p,im,i,j,rects,shift=0):
    """Use the walk grid as the high-water line. Around the driftwood,
    stairs and palms only repaint the surveyed parts of the beach."""
    from scipy import ndimage
    l=min(a for a,b,c,d in rects)-1
    r=max(c for a,b,c,d in rects)+1
    t=min(b for a,b,c,d in rects)-1
    b=max(d for a,b,c,d in rects)+1
    W=(r-l)*16
    H=(b-t)*16
    area=(16*l,16*t,16*r,16*b)
    key,x,y=p.art["scene"]
    tile=np.array(sprite(key).crop((16*i-x,16*j-y,16*i-x+16,16*j-y+16)))
    assert tile[:,:,3].min()==255
    wet=np.pad(p.wet,2,mode="edge")[t+2:b+2,l+2:r+2]
    wet=np.repeat(np.repeat(wet,16,0),16,1)
    dist=ndimage.distance_transform_edt(~wet)-ndimage.distance_transform_edt(wet)
    rim=ndimage.gaussian_filter(dist,3.7,mode="nearest")
    yy,xx=np.mgrid[0:H,0:W]
    u=xx+l*16;v=yy+t*16+shift
    wave=rim+1.3*np.sin(u/5+v/7)+.95*np.sin(v/4+u/9)
    band=np.digitize(wave,[-3.5,-1,1,2.8,4,6])
    swatch=["#86d6e2","#abe5e6","#e1f8ed","#fffef2","#fffae7","#fce7bb","#f8efc0"]
    palette=np.array([list(bytes.fromhex(c[1:]))+[255] for c in swatch],np.uint8)
    cells=np.zeros_like(wet)
    for x,y,a,h in rects:
        assert p.dry[y:h,x:a].all(),(p.id,x,y,a,h)
        cells[(y-t)*16:(h-t)*16,(x-l)*16:(a-l)*16]=True
    # The wet rim always stays within five pixels of land. Never crop
    # the hand-placed pillars, a post or reef to the side of the path.
    edit=cells | (wet & (ndimage.distance_transform_edt(~cells)<=5))
    patch=palette[band]
    stripe=wave>5.7
    patch[stripe]=tile[yy[stripe]%16,xx[stripe]%16]
    rng=(u*7+v*53+u*v*3+u*u*5+v*v*9)%113
    patch[stripe & (rng<2)]=[236,216,162,255]
    patch[(wave<1.5)&(rng<7)]=[240,255,237,255]
    view=np.array(im.crop(area))
    view[edit]=patch[edit]
    im.paste(Image.fromarray(view),area[:2])


def sea_arch(p,im,d):
    # On leaving the cave we stand at (14,7). The old scenery still
    # had the opening two tiles below, cut across the landing, and hid
    # a narrow spur on each side underneath the cliff.
    assert p.dry[6,14] and (14,7) in p.arrivals
    fringe(p,im,16,11,[(9,8,19,9),(11,9,20,10),(13,7,18,8),
                      (13,10,20,13)])
    x=14*16+8;y=7*16
    # Fractured sandstone surrounds the mouth, on the blocked part
    # of the rock face. Leave both side lanes clear at foot level.
    for w,h,c in [(22,24,"#755335"),(20,22,"#ab753c"),(17,21,"#d9a85b"),
                  (14,19,"#674436"),(12,18,"#433431"),(9,16,"#302b2e")]:
        d.polygon([(x-w,y-2),(x-w,y-h+5),(x-w+6,y-h),(x+w-6,y-h),
                   (x+w,y-h+5),(x+w,y-2)],fill=c)
    for u,v in ((-19,-19),(-16,-7),(19,-10),(14,-20),(-2,-22)):
        d.line((x+u,y+v,x+u+2,y+v+3),fill="#775336",width=2)
        d.line((x+u-1,y+v,x+u,y+v+2),fill="#f3c973")
    d.rectangle((x-11,y-5,x+11,y-1),fill="#65554b")
    d.line((x-13,y-1,x+12,y-1),fill="#ad8653",width=2)
    for a in (-17,10):
        d.line((x+a,y+2,x+a+6,y+2),fill="#dabb81",width=2)
        d.line((x+a+2,y+1,x+a+5,y+1),fill="#fff3bc")
    # Darken the western pinch and the right-hand spur. A pair of
    # rocks at the tip reads as the end of the ledge above the beach.
    for i,j in ((8,8),(9,9),(10,9),(11,10),(12,10),(19,8),(18,7)):
        crag(p,d,i,j,True)
    for i,j in ((13,7),(18,9),(11,9),(9,8)):
        u=i*16;v=j*16
        d.line((u,v,u+15,v),fill="#bc9457",width=2)
        d.line((u+2,v+2,u+12,v+2),fill="#eac783")
    shells(d,[(18,11),(12,9),(14,12)])


def crag(p,d,x,y,amber):
    assert p.fixed[y,x] and not p.wet[y,x],(p.id,x,y)
    u=x*16+7;v=y*16+5
    c=("#634538","#896332","#ac743c","#d19752","#edc879") if amber else (
        "#4e4144","#745142","#986846","#b7804e","#e8b769")
    d.ellipse((u-9,v+3,u+9,v+10),fill="#93745a")
    d.polygon([(u-8,v+5),(u-6,v-3),(u-2,v-8),(u+5,v-6),(u+8,v+5),(u+3,v+9),(u-4,v+8)],
              fill=c[1],outline=c[0])
    d.polygon([(u-7,v+4),(u-5,v-3),(u-1,v-6),(u+5,v+1),(u,v+7)],fill=c[2])
    d.polygon([(u-6,v+2),(u-5,v-2),(u-1,v-6),(u+4,v-5),(u+3,v),(u-1,v-1),(u-4,v+4)],fill=c[3])
    d.line((u-4,v-3,u-2,v-5,u+1,v-4),fill=c[4],width=2)



def escarpment(p,im,d,ox,oy):
    """One low red sandstone headland spans the Route 13 sector cut.
    Back (offshore) and toe (walkable sand) keep separate silhouettes.
    Coordinates of the toe are the first beach cells in each column."""
    first=118
    toe=[116,116,115,115,113,113,113,111,111,111,
         111,111,111,113,113,114,117,117]
    # The top of the projection follows a wave-cut rock. Narrow at
    # the east and joined to an inland shelf on its opposite side.
    back=[1728,1727,1727,1726,1724,1723,1723,1724,1724,1726,
          1729,1732,1736,1749,1754,1771,1795,1834]
    pen=Image.new("RGBA",(len(toe)*16,10*16))
    v0=107*16
    face=ImageDraw.Draw(pen)
    import math
    for j,floor in enumerate(toe):
        q=first+j-ox
        if 0<=q<p.w:
            assert p.dry[floor-oy,q] and p.fixed[floor-1-oy,q],(p.id,q,floor)
        for i in range(16):
            x=j*16+i
            y=(floor*16-v0)
            near=(i<2 and j>0 and toe[j-1]<floor) or (i>=14 and j<17 and toe[j+1]<floor)
            curve=3 if near else 0
            top=y-22-speckle(x//8,9,13)%4+curve
            b=round(back[j]-v0+(back[min(17,j+1)]-back[j])*i/16)
            b+=round(1.3*math.sin(.22*x)+.7*math.sin(.59*x))
            top=max(b+4,top)
            face.line((x,b-2,x,y-2),fill="#d99f73")
            # A narrow cap, occasional mineral chips and a broken seam.
            face.line((x,b-3,x,b-1),fill="#fff3c1")
            face.line((x,b,x,b+2),fill="#f3c490")
            for dy,c in ((0,"#ffe1a9"),(2,"#edb078"),(4,"#c98255"),
                         (6,"#a75b3e"),(9,"#bc7650"),(15,"#b06744"),
                         (17,"#955338")):
                if top+dy<y-1:face.line((x,top+dy,x,y-2),fill=c)
            face.point((x,y-1),fill="#754134")
            if x>0 and (x*23+floor)%19<2:face.point((x,top+11),fill="#d98c60")
            for v in range(b+4,top-2):
                if speckle(x,v,17)%97==2:face.point((x,v),fill="#ebb882")
    for x in range(4,pen.width-5,11):
        y=toe[x//16]*16-v0
        u=x+speckle(x,2,11)%3
        face.line((u,y-16,u+1,y-12,u-1,y-7),fill="#985139")
        face.line((u+1,y-16,u+2,y-12,u,y-7),fill="#d98b5c")
    for x in (17,40,72,96,116,133,154,192):
        v=back[x//16]-v0+7+speckle(x,1,3)%7
        if v+6>toe[x//16]*16-v0-23:continue
        face.polygon([(x-6,v+3),(x,v-2),(x+6,v+3)],fill="#c4835a")
        face.line((x-4,v,x,v-2,x+3,v),fill="#ffdda2")
    im.alpha_composite(pen,((118-ox)*16,v0-oy*16))
    for x,y in ((121,111),(122,109),(124,109),(133,112)):
        u=(x-ox)*16+6;v=(y-oy)*16-5
        if u<5 or u>im.width-10:continue
        d.ellipse((u-7,v-2,u+7,v+4),fill="#b27654")
        for a,b in ((-6,4),(6,4),(-4,7),(5,7),(0,9)):
            d.line((u,v+1,u+a,v-b),fill="#50784b",width=4)
            d.line((u,v,u+a,v-b),fill="#9fba5d",width=2)
    if not ox:
        # The last patch of dry sand used to be covered by the final
        # water tile at the end of the buoy line. Surf still starts north.
        assert p.dry[107,117] and p.wet[106,117]
        d.rectangle((117*16,107*16,117*16+15,107*16+15),fill="#f5e4b2")
        for a in range(16):
            v=107*16+2+(a//3)%2
            d.line((1872+a,1712,1872+a,v),fill="#90d8e2")
            d.line((1872+a,v,1872+a,v+2),fill="#ffffd2")
        # Red minerals continue into the existing rock on the west,
        # but stop above the one-way drop and its landing.
        for x,y in ((117,108),(116,109),(114,112),(115,112),(113,114)):
            d.rectangle((x*16,y*16,x*16+15,y*16+15),fill="#db9e72")
        for x,y in ((115,113),(116,114),(114,115),(117,113),(118,111)):
            u=x*16;v=y*16
            d.ellipse((u-5,v-1,u+6,v+2),fill="#b57d5c")
            d.polygon([(u-4,v-1),(u+3,v-4),(u+7,v-1)],fill="#ffce91")
        for v in range(108*16,115*16):
            for a,c in ((0,"#d69d70"),(1,"#d09973"),(2,"#daa176")):
                b=118*16-4+speckle(a,v//4,32)%7
                d.line((b,v,b+4,v),fill=c)
    else:
        # A short slip beside the lookout steps. Disembark anywhere
        # along the free side, out of the way of the item on the upper tile.
        assert p.dry[21:23,6:11].all()
        fill(im,"plank",6,21,11,23)
        d.line((96,336,175,336,175,366,128,366),fill="#855339",width=2)
        d.line((97,338,173,338,173,364,128,364),fill="#ffd88e")
        for u in (138,153,168):pierpost(d,u,333)
        d.line((128,370,144,370,150,372,168,372),fill="#e9ffe9")
        for j in (363,367):d.line((138,j,147,j),fill="#f7eac6",width=2)
