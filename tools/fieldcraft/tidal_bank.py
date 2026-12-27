"""Fixed shore below the elevated span. Never changes the walking/boat lanes."""
from PIL import Image,ImageDraw
from scipy import ndimage
import numpy as np
from .tiles import sprite,speckle


# Plot wet edges first, merging adjacent headlands before drawing terraces.
# The gap to the east of the long deck is the north-south boat route.
BANKS=(
    ((73,274),(78,271),(79,263),(85,259),(85,254),(82,252),(83,248),
     (87,245),(92,245),(93,241),(97,238),(101,239),(102,245),(99,249),
     (99,253),(104,257),(103,261),(99,263),(98,269),(101,271),(102,279),
     (100,283),(95,284),(92,290),(94,293),(100,292),(105,297),(109,296),
     (113,300),(113,305),(108,309),(107,314),(77,314),(75,309),(71,308)),
    ((73,237),(78,233),(83,233),(87,235),(87,239),(85,241),(82,240),
     (79,244),(75,245),(72,242)),
    ((120,265),(124,261),(128,261),(131,258),(136,258),(137,261),(141,263),
     (142,266),(138,268),(137,271),(132,273),(128,270),(122,271),(119,269)),
    ((124,236),(129,234),(131,237),(134,239),(132,243),(128,243),(125,240)),
    ((106,222),(105,228),(102,231),(97,230),(95,227),(99,225),(100,222)),
    ((93,172),(97,169),(101,172),(101,174),(98,176),(97,179),(93,177)),
    ((125,61),(128,58),(132,59),(134,62),(131,65),(131,68),(128,69),(125,66)),
    ((130,185),(135,181),(138,182),(138,185),(142,188),(140,191),
     (136,191),(135,193),(130,193),(128,190)),
    ((98,89),(99,85),(103,83),(105,85),(103,90),(99,91)),
    ((87,284),(95,279),(92,287),(89,291)),
)


def canopy(color,fade):
    spr=sprite("tree").convert("RGBA")
    out=Image.blend(spr,Image.new("RGBA",spr.size,color),fade)
    out.putalpha(spr.getchannel("A"))
    return out


def draw(pic):
    # Four samples per tile keep ledges pixel-stepped at a distance.
    l,t=16*69,16*56
    step=3
    w=(pic.width-l+step-1)//step
    h=(pic.height-t+step-1)//step
    waterline=Image.new("L",(w,h))
    pen=ImageDraw.Draw(waterline)
    for contour in BANKS:
        pts=[]
        for j,(a,b) in enumerate(contour):
            c,d=contour[(j+1)%len(contour)]
            for k in range(4):
                z=speckle(a,b,k+97)
                u=16*a+4*k*(c-a)-l
                v=16*b+4*k*(d-b)-t
                if k:u+=z%11-5;v+=z//11%11-5
                pts.append((u//step,v//step))
        pen.polygon(pts,fill=255)
    mask=np.asarray(waterline)>0
    signed=ndimage.distance_transform_edt(mask)-ndimage.distance_transform_edt(~mask)
    strip=np.zeros((h,w,4),dtype=np.uint8)
    for r,c in ((-4,(96,174,195)),(-2,(128,202,204)),(-1,(186,226,219)),
                (0,(58,91,112)),(1.2,(114,121,116)),(2,(162,146,118)),
                (3,(223,196,148)),(5,(116,170,113)),(9,(83,149,106))):
        strip[signed>=r]=(*c,255)
    ledge=Image.fromarray(strip).resize((w*step,h*step),Image.Resampling.NEAREST)
    pic.paste(ledge,(l,t),ledge)
    d=ImageDraw.Draw(pic)
    for j,i in zip(*np.where((signed>1)&(signed<6))):
        j=int(j);i=int(i)
        u=l+i*step;v=t+j*step
        z=speckle(i,j,674)
        if z%11==0:
            d.line((u-2,v,u+3,v),fill="#cfaa84",width=2)
            d.line((u-1,v-1,u+4,v-1),fill="#fae4b3")
        if z%31==0 and signed[j,i]<3:
            d.polygon([(u-5,v+1),(u-2,v-4),(u+2,v-4),(u+6,v+1),(u+5,v+4),(u-4,v+4)],
                      fill="#71888c",outline="#456579")
            d.line((u-3,v-1,u-1,v-3,u+2,v-3),fill="#bacbbb",width=2)
    crowns=[canopy(color,fade) for color,fade in [("#226478",.3),("#37675f",.22),("#658765",.3),("#85af84",.22)]]
    for j in range(5,h,7):
        for i in range(4,w-4,8):
            z=speckle(i,j,63)
            a=i+(j//7%2)*4+z%3-1;b=j+z//7%3-1
            if not 0<=a<w or b>=h or signed[b,a]<5:continue
            u=l+a*step;v=t+b*step
            if signed[b,a]<8 or speckle(i//16,j//15,9)%8==3 or z%9==0:
                for x,y in ((u,v),(u+5,v+6),(u-6,v+2)):
                    d.line((x-3,y-2,x,y,x+2,y-3),fill="#477a61",width=3)
                    d.line((x-3,y-4,x,y-2,x+2,y-5),fill="#add676",width=2)
                    if z%4==0:d.ellipse((x-2,y-5,x+1,y-2),fill="#e8ca84")
                continue
            s=crowns[z%4]
            pic.paste(s,(u-s.width//2,v-s.height+3),s)
    # Low rocks near the southern bend stay outside both the road and rail.
    for x,y in [(124,247),(121,251),(137,256),(106,234),(94,238),(124,291),(128,287),(131,293),(126,71),(136,197),(101,182)]:
        for dx,dy,r in ((0,0,10),(12,4,6),(-10,8,4)):
            u=x*16+dx;v=y*16+dy
            d.ellipse((u-r-3,v-r//2,u+r+3,v+r//2+4),fill="#83c6cb",outline="#d4e8d7")
            d.polygon([(u-r,v+1),(u-2,v-r),(u+r//2,v-r+2),(u+r,v+1),
                       (u+r-1,v+r//2),(u-r+3,v+r//2)],fill="#6c8391",outline="#41566e")
            d.line((u-r+3,v,u-1,v-r+2,u+r//2,v-r+4),fill="#bfd2c1",width=2)
