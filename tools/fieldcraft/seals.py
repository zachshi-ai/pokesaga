"""Underground gates. Draw the survey ring and build every physical
entrance from the same profile as the inscriptions and key selector."""
import numpy as np
from PIL import ImageDraw
from .habitation import each,exhibit,GOLD,INK,PALE
from .native import coords
from .quarry import circuit
from .platforms import relocate
from .pastures import patch
from .relic import start,marker,entry,trails
from .plan import cells
from .karst import chamber,BEDROCK,steps,vein
from .peal import arch,lamp
from .sanctuary import column
from .tiles import speckle,surface

HALLS={
    609:(7,"日照石廊","limestone",[],""),
    610:(11,"月影石廊","sea",[],""),
    611:(15,"岩山之间","iron",["us_b2_ruin_switch"],"岩门纹丝不动。两座石廊的尽头刻着机关方位。"),
    612:(19,"冰山之间","glacier",["us_b2_ruin_switch","us_b2_icekey"],"先打开岩门。黑色市的钥匙共享研究员保管着冰山钥匙。"),
    613:(23,"黑金之间","slate",["us_b2_ruin_switch","us_b2_enc_377","us_b2_ironkey"],
         "解开岩山之间的封印后，调查圆环左边的石碑领取铁钥匙。"),
}


def mask_floor(p,base):
    p.dry=base
    p.fixed=~base
    p.hard=coords(p.fixed)
    p.step=base.copy()
    p.encounters=base.copy()
    p.data["physics"].update(collision=p.fixed.astype(int).tolist(),grass=base.astype(int).tolist(),
                             phenomena=["".join(row) for row in np.where(base,"2","0")])


def ring(d,u,v,r,theme):
    palette=BEDROCK[theme]
    for i in range(5):
        a=r-i
        d.ellipse((u-a,v-a,u+a,v+a),outline=[palette[2],palette[4],palette[8],palette[3],palette[2]][i])
    d.ellipse((u-5,v-5,u+5,v+5),fill=palette[3],outline=palette[8])
    d.rectangle((u-1,v-1,u+1,v+1),fill=PALE)
    for x,y in [(u-r,v),(u+r,v),(u,v-r),(u,v+r)]:
        d.polygon([(x,y-4),(x+4,y),(x,y+4),(x-4,y)],fill=palette[8],outline=INK)


def crest(d,x,y,zone):
    u=x*16+8;v=y*16
    _,_,theme,_,_=HALLS[zone]
    hue=BEDROCK[theme][8]
    d.ellipse((u-10,v-10,u+10,v+10),fill=INK,outline=hue)
    if zone in (609,610):
        d.ellipse((u-5,v-5,u+5,v+5),fill=hue)
        if zone==610:d.ellipse((u-2,v-7,u+7,v+3),fill=INK)
        else:
            for s in (-7,7):
                d.point((u+s,v),fill=PALE)
                d.point((u,v+s),fill=PALE)
    if zone==611:d.polygon([(u-6,v+4),(u-4,v-2),(u,v-6),(u+6,v+4)],fill=hue)
    if zone==612:
        for dx,dy in [(0,6),(5,3),(-5,3)]:d.line((u-dx,v-dy,u+dx,v+dy),fill=hue,width=2)
    if zone==613:
        d.rectangle((u-5,v-5,u+5,v+5),fill=hue,outline=PALE)
        d.rectangle((u-2,v-2,u+2,v+2),fill=INK)


@each([],[565])
def ring_hall(p):
    p.data["name"]="地下遗迹·圆环大厅"
    p.art["unova_marks"]="ruins"
    floor=patch(p,(5,3,25,13),(4,8,26,11),(9,14,21,15),(14,16,16,25),(12,25,16,27),(11,26,11,26))
    pillars={(x,y)for x in (6,10,20,24) for y in (7,13)}|{(9,10),(21,10)}
    for x,y in pillars:floor[y,x]=False
    # Previously these five synthetic triggers bypassed both the
    # buried switch and the two keys. Land clear in both directions.
    for row in p.warps:
        if row["source_warp"]!="ruins_chamber":continue
        zone=int(row["to"]["map"].split("_")[-1])
        x,_,_,flags,text=HALLS[zone]
        relocate(p,row,(x,2),(15,60),(15,59),"up")
        row["to"].update(unova_requires=["u2_champion",*flags],unova_denied=text or "在合众联盟获胜后，这里才会开放。")
        if flags:row["ruin_key"]=HALLS[zone][1]
        floor[2,x]=True
    mask_floor(p,floor)
    start(p,(15,7),[(14,8),(16,8),(14,10),(12,5),(7,9),(23,9)])
    trails(p,[(12,26),(15,23),(15,15),(11,12),(5,10),(7,3),(11,3),(12,6),(15,5),
              (15,3),(19,3),(23,3),(25,9),(24,11),(15,11),(15,5)])
    def paint(pic):
        d=ImageDraw.Draw(pic)
        for x,y in sorted(coords(p.dry)):
            if 3<=y<=15 or (y>=16 and x in (14,15,16)):
                pic.paste(surface("promenade",speckle(x,y,5)%7),(16*x,16*y))
        d.rectangle((5*16+5,3*16+6,26*16-6,14*16-4),outline="#986955",width=2)
        d.rectangle((5*16+8,3*16+9,26*16-9,14*16-7),outline="#fff0be")
        for zone,(x,_,theme,_,_) in HALLS.items():
            # Two tiles of matching inlay at each of the five thresholds.
            u=16*x+8
            for j in (-9,9):
                d.line((u+j,50,u+j,67),fill=BEDROCK[theme][2],width=3)
                d.line((u+j,50,u+j,67),fill=BEDROCK[theme][8])
                d.polygon([(u+j-3,68),(u+j,64),(u+j+3,68),(u+j,72)],
                          fill=BEDROCK[theme][8],outline=BEDROCK[theme][3])
            arch(d,16*x+8,2*16+11,False)
            crest(d,x,1,zone)
        for x,y in sorted(pillars):column(d,x*16+8,y*16+9,27,True)
        # Hairline cuts follow the edges beyond the concealed switch.
        # The counting path remains completely clear of extra marks.
        for x in (11,19):
            u=x*16+8
            for v in (139,183):
                for r,c in ((18,"#9a765d"),(16,"#fff2c8"),(11,"#ae8766")):
                    d.polygon([(u-r,v),(u,v-r),(u+r,v),(u,v+r)],outline=c,width=1)
                d.ellipse((u-6,v-6,u+6,v+6),fill="#c1986d",outline="#7e5848")
                d.arc((u-5,v-5,u+5,v+5),160,315,fill="#ffe8ac",width=2)
        ring(d,15*16+8,5*16+8,28,"limestone")
        # Small corners in the paving make individual steps countable.
        for i in range(6,12):
            u=15*16+8;v=i*16+8
            d.line((u-6,v+5,u-6,v+6,u-4,v+6),fill="#956952")
        for x in range(16,25):
            u=x*16+8;v=11*16+8
            d.line((u+5,v+6,u+6,v+6,u+6,v+4),fill="#956952")
        for y in (16,22):steps(d,14,y,16,y)
        for x in (13,17):
            for y in (18,23):lamp(d,x*16+8,y*16+10)
        entry(d,11,26,"left")
    chamber(p,"limestone",{},callback=paint)
    marker(p,10,13,"北壁由西向东依次刻着太阳、月亮、岩石、冰晶和钢铁。日月两廊各藏有半句碑文。")
    marker(p,20,13,"圆环左边的石碑能引导持有钥匙的人。开启机关后，也可以直接从北壁进入各殿。")
    p.art["field_framing"]={"zoom":1.52,"views":[[15,6,12,8,12,1.08]]}


@each([],list(HALLS))
def crypt(p):
    n=p.data["unova_zone_id"]
    x,title,theme,_,_=HALLS[n]
    p.data["name"]="地下遗迹·"+title
    for row in p.warps:
        if row["source_warp"]=="ruins_chamber":
            relocate(p,row,(15,60),(x,2),(x,3),"down")
    # The return stele stands beyond the short route, away from the
    # visitor. Keep the main event and both direct approaches clear.
    start(p,(15,58),[(14,40),(15,40),(16,40),(13,39),(18,19 if n>=611 else 39),(15,38)])
    p.data["street_disjoint"]=True
    p.guests.add((15,14))
    circuit(p)
    p.linking([(15,59),(15,52),(5,52),(5,41),(12,40),(15,39),(15,34),(15,28)])
    p.linking([(15,59),(15,52),(25,52),(24,40),(16,40)])
    def draw(pic):
        d=ImageDraw.Draw(pic)
        hue=BEDROCK[theme]
        # The first threshold previews the chamber even with the hue
        # removed. Match the shape from the hall and the final dais.
        for a in (13,17):
            if p.fixed[56,a]:crest(d,a,56,n)
        for j in (44,46,48,50):
            for x0 in (5,25):
                if not p.dry[j,x0]:continue
                x=x0*16+8;v=j*16+7
                for step in (-5,5):
                    d.polygon([(x+step-2,v),(x+step,v-3),(x+step+2,v),(x+step,v+3)],
                              fill=hue[5],outline=hue[4])
        # A matching floor inlay runs from the fork past both stairways.
        # Stop at lips; stepping off a ledge has to remain legible.
        for a,b in sorted(coords(p.dry)):
            if (a,b) in p.ports:continue
            if (a==15 and (29<=b<=39 or 53<=b<=58)) or b in (40,52) and 5<=a<=25:
                for i in (-6,6):
                    u=a*16+8;v=b*16+8
                    if b in (40,52):d.line((u-8,v+i,u+7,v+i),fill=hue[3])
                    else:d.line((u+i,v-8,u+i,v+7),fill=hue[3])
        for u,v in [(5,40),(25,40),(15,32),(15,52)]:
            ring(d,u*16+8,v*16+8,14,theme)
        for i in [13,17]:
            for j in (36,38):
                if p.fixed[j,i]:column(d,i*16+8,j*16+8,18,n%2==0)
        for j in (45,49):
            for i in (8,22):
                if p.fixed[j,i]:
                    column(d,i*16+8,j*16+10,25,n%2==0)
                    lamp(d,i*16+8,j*16+10)
        if n>=611:
            u=15*16+8;v=14*16+8
            # Three different floor plans around the same central encounter:
            # ochre triangles, an ice rosette and stepped steel corners.
            for i in range(8):
                a=np.pi*i/4
                x=u+round(37*np.cos(a));y=v+round(37*np.sin(a))
                if n==611:
                    d.polygon([(x-5,y+4),(x,y-5),(x+5,y+4)],fill=hue[4],outline=hue[2])
                    d.line((x-2,y+2,x,y-2,x+2,y+2),fill=hue[8])
                elif n==612:
                    for s,t in [(0,6),(5,3),(-5,3)]:
                        d.line((x-s,y-t,x+s,y+t),fill=hue[3],width=3)
                        d.line((x-s,y-t,x+s,y+t),fill=hue[8])
                else:
                    d.rectangle((x-4,y-4,x+4,y+4),fill=hue[4],outline=hue[2])
                    d.rectangle((x-2,y-2,x+2,y+2),fill=hue[8],outline=hue[3])
            ring(d,u,v,31,theme)
            ring(d,u,v,42,theme)
            for a,b in [(11,13),(19,13),(11,15),(19,15),(11,17),(19,17),(13,12),(17,12),(13,18),(17,18)]:
                if p.fixed[b,a]:
                    column(d,a*16+8,b*16+8,16,n==612)
                    d.ellipse((a*16+2,b*16-11,a*16+13,b*16-5),fill=hue[8],outline=hue[3])
            crest(d,15,10,n)
        else:
            # Emphasise the north inscription without painting over the
            # movable stones or giving away the hidden switch to the south.
            for j in (-1,1):
                x=15*16+8+j*13
                d.line((x,24*16-8,x,24*16+9),fill=hue[2],width=3)
                d.line((x,24*16-8,x,24*16+9),fill=hue[8])
            crest(d,15,24,n)
    chamber(p,theme,{},flights=[(14,30,16,30),(14,34,16,34)],callback=draw)
    if n==609:
        marker(p,17,24,"太阳底下，圆环的影子正对南方。从圆心起向南数六步……")
        p.linking([(15,28),(17,25),(6,25)])
    elif n==610:
        marker(p,16,24,"……向东再数九步。停在那块石板上，按下脚边的机关。")
        p.linking([(15,28),(16,25),(24,25)])
    else:
        p.linking([(15,28),(15,19),(15,15),(12,14),(15,11),(18,14),(16,19)])
    p.art["field_framing"]={"zoom":1.58,"views":[[15,15 if n>610 else 25,9,9,16,1.32]]}
