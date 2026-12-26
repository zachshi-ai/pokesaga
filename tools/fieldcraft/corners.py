"""Scenic returns at the inside corner of an L shaped junction.

The end of a field is not always the end of the view. Two adjacent
addresses use the same piece of scenery, in their own local coordinates.
It has no collision or actors. Do not paint a way into the backing.
"""
from PIL import Image,ImageDraw
import numpy as np
from .bungalows import uri,FOLDER
from .tiles import speckle,sprite,surface

# In the first field's coordinates. A square touches both bank edges.
# The last sign specifies which end of their common interval it extends.
SPAN=20
RETURNS={
    ("216","217"):(32,-20,1,"ice"),
    ("220","219"):(32,-20,1,"tide"),
    ("sunyshore","223"):(32,-20,1,"tide"),
    ("league","224"):(32,32,1,"shelf"),
    ("224","seabreak_path"):(12,-20,-1,"west_reef"),
    ("229","resort"):(12,32,-1,"grove"),
    ("210","215"):(32,64,1,"ridge"),
    ("valor_lakefront","222"):(64,12,-1,"coast"),
    ("205","fuego_ironworks_outside"):(-20,32,1,"floaroma")}


def support(key,other,ox,oy):
    for (first,second),(u,v,side,style) in RETURNS.items():
        if (key,other)==(first,second):return [[uri("horizon_"+style),u,v,side]]
        if (key,other)==(second,first):return [[uri("horizon_"+style),u+ox,v+oy,side]]
    return []


def reef(im,style):
    # Continue the very same reef from 224 over both edges of the
    # returning shore. Keep the native rock and the rim of foam.
    from .plan import read
    path=read("platinum_native/maps/sinnoh_224")["hoenn_art"]["scene"][0]
    stamp=np.array(sprite(path).crop((464,984,496,1017)))
    stamp[(stamp[:,:,2]>175)&(stamp[:,:,0]<128),3]=0
    rock=Image.fromarray(stamp)
    def outcrop(u,v):im.alpha_composite(rock,(u-16,v-17))
    w=im.width
    xx=style=="west_reef"
    yy=style in ("tide","west_reef")
    y,x=np.indices((w,w))
    a=(w-1-x)if xx else x
    b=(w-1-y)if yy else y
    n=np.hypot(a,b)
    ridge=np.sin(x/11)+np.cos(y/15)
    gap=np.minimum(a,b)
    c=np.full((w,w,3),(54,110,175),np.uint8)
    wave=np.rint(y+np.sin(x/9+y/26)+np.cos(x/22+y/11)).astype(int)
    c[n<190+18*ridge]=(59,124,185)
    c[gap<58+ridge*9]=(67,140,195)
    c[gap<26+ridge*6]=(76,156,202)
    c[gap<11+ridge*2]=(96,183,205)
    c[(wave%17==0)&((x+y*3)%47<14)]=(118,205,219)
    c[(wave%17==3)&((x+y*3)%47<4)]=(110,186,222)
    im.paste(Image.fromarray(c))
    for j in range(16,w,32):
        k=speckle(j,7,8)
        for a,b in [(16+k%6,j),(j,16+k%5)] if j!=16 else [(16,16)]:
            outcrop(w-a if xx else a,w-b if yy else b)
            if k%5==1 and j>16:
                a+=18
                b+=19
                outcrop(w-a if xx else a,w-b if yy else b)
    for j in range(4):
        u=152+speckle(8,j,42)%112
        v=73+speckle(5,j,9)%142
        outcrop(u,v)
        outcrop(u-27,v+10)


def ridge(im,style):
    from .outcrops import strata,clusters,EARTH,ICE
    hill=np.ones((SPAN,SPAN),bool)
    ice=style=="ice"
    ground=ICE if ice else EARTH
    # Snow blows across the southern return. A thin ledge faces the pass.
    if ice:hill[-1,:]=False
    else:hill[:,0]=False
    y,x=np.indices((im.height,im.width))
    rgb,rise=strata(hill,x,y,0,0,ground)
    im.paste(Image.fromarray(rgb))
    if ice:
        d=ImageDraw.Draw(im)
        for j in range(im.width):
            k=302+speckle(j//4,17,11)%4
            d.line((j,k,j,319),fill="#9fb5c8")
            d.line((j,k+2,j,315),fill="#6b849d")
            d.line((j,315,j,319),fill="#445d7a")
            if j%14<=2:d.line((j,k+3,j,312),fill="#57667f")
    clusters(im,rise>=19,ground,104)


def create():
    FOLDER.mkdir(exist_ok=True,parents=True)
    for style in sorted({t[-1] for t in RETURNS.values()}):
        im=Image.new("RGBA",(SPAN*16,SPAN*16))
        if style in ("tide","shelf","west_reef"):reef(im,style)
        elif style in ("ice","ridge"):ridge(im,style)
        elif style=="floaroma":
            # The third side of the junction is the actual town.
            from .native import BUILDERS
            import json
            from build_native_streets import picture
            f,make=BUILDERS["sinnoh_floaroma"]
            p=make(json.loads(f.read_bytes()))
            p.prepare()
            im.paste(picture(p,p.draw_layer()),(im.width-p.w*16,0))
        else:
            for y in range(SPAN):
                for x in range(SPAN):im.paste(surface("lawn",speckle(x,y,3)%8),(x*16,y*16))
            for v in range(5,im.height+41,26):
                for u in range(4,im.width+24,29):
                    k=speckle(u,v,5)
                    kind="tree" if k%3==1 else uri("yard_maple%d"%(k%3))
                    im.alpha_composite(sprite(kind),(u-20+k%8,v-32+k%6))
        assert im.getchannel("A").getextrema()==(255,255)
        im.save(FOLDER/("horizon_"+style+".png"),optimize=True)


def overlook(p,south):
    from .marina import board
    # The return is a four-step turn above the trees. Three guide posts
    # and their knotted rope make the rim distinct from ordinary snow.
    marker=(37,6) if south else (28,123)
    board(p,{marker},("北坡观景环线　上石阶往西，沿红绳绕一圈回到这里。去雪峰市请走山脚的雪道。"
                     if south else "西边林间的脚印通往雪峰市。这里是山脊，沿红绳往南回到２１６号道路。"))
    def paint(im):
        # Remove the remains of the old dividing cliff in the two
        # openings but keep the entire wall under the snow lip.
        from scipy import ndimage
        d=ImageDraw.Draw(im)
        # Displaced powder, boot prints and the same short diagonal
        # line of posts all meet in this strip across the address seam.
        base=0 if south else 124
        w,h=(14,7) if south else (4,4)
        clear=p.dry[base:base+h,28:28+w].copy()
        if south:clear[-1,:]=False
        ramp=np.pad((p.road[base:base+h,28:28+w]=="snowpath").astype(float),1,"edge")
        ramp=ndimage.zoom(ramp,16,order=1)[16:-16,16:-16]
        y,x=np.indices(ramp.shape)
        yy=y+(0 if south else -64)
        ridge=ramp+np.sin(x/15+yy/7)*.11+np.cos(x/7-yy/11)*.08
        out=np.array(im.crop((448,16*base,448+16*w,16*(base+h))))
        visible=clear.repeat(16,0).repeat(16,1)
        out[visible]=(225,238,246,255)
        out[visible&(ridge>.36)]=(207,230,243,255)
        out[visible&(ridge>.46)]=(185,214,234,255)
        gloss=(x//9+np.rint(yy)+np.rint(np.sin(x/7))+x//2)%57
        out[visible&(gloss==2)&(x%19<11)]=(236,249,251,255)
        im.paste(Image.fromarray(out),(448,16*base))
        for j,i in zip(*np.nonzero(clear)):
            i,j=int(i+28),int(j+base)
            if not p.road[j,i] or (i+j)%3==0:continue
            u,v=i*16+7,j*16+8
            for a,b in ((-2,-3),(2,3)):
                d.ellipse((u+a-1,v+b-1,u+a+1,v+b+1),fill="#8fadc2")
                d.point((u+a,v+b+2),fill="#e5faff")
        # One thin non-walkable rib separates the two openings.
        for j in ([0,1] if south else [127]):
            a=480;b=j*16
            d.rectangle((a,b,a+15,b+15),fill="#70869f")
            for i in range(3):
                u=a+2+4*i
                d.line((u,b,u-1,b+6,u+2,b+10,u,b+15),fill="#9ab5c3",width=2)
            for u in (a,a+15):d.line((u,b,u,b+15),fill="#465e79")
        if not south:
            d.rectangle((480,2032,495,2035),fill="#b7d1e3")
            d.line((482,2032,493,2032),fill="white")
        else:d.line((480,31,495,31),fill="#435673",width=2)
        def post(a,b):
            d.ellipse((a-4,b-2,a+7,b+2),fill="#859fb9")
            d.rectangle((a-2,b-13,a+2,b),fill="#a16a4e",outline="#4d3c4a")
            d.rectangle((a-1,b-12,a,b-3),fill="#c18c64")
            d.rectangle((a-2,b-12,a+2,b-9),fill="#c74437")
            d.line((a-2,b-13,a+2,b-13),fill="white")
        def rope(chain):
            for (a,b),(u,v) in zip(chain,chain[1:]):
                for off,ink in [(0,"#91493e"),(-1,"#f39663")]:
                    d.line((a,b-8+off,(a+u)//2,(b+v)//2-5+off,u,v-8+off),fill=ink)
            for a,b in chain:post(a,b)
        if south:
            rope([(i*16+6,86)for i in (29,31,33,34)])
            rope([(440,j)for j in (16,38,60)])
            rope([(i*16+8,65)for i in (41,43)])
        else:
            rope([(440,j)for j in (1992,2017,2038)])
            rope([(i*16+8,1983)for i in (29,30,31)])
        a,b=marker[0]*16+8,marker[1]*16+11
        post(a,b)
        d.rectangle((a-8,b-16,a+7,b-5),fill="#965149",outline="#573846")
        d.rectangle((a-7,b-15,a+6,b-7),fill="#b57453")
        d.line((a-6,b-13,a-3,b-10,a,b-13,a+3,b-10,a+5,b-12),fill="#ffedbd")
        d.line((a-7,b-16,a+6,b-16),fill="#fffdf8",width=2)
    p.rim_posts=paint
