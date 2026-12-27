"""Native lake basins. Shore, island and falls use the live movement cells."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from .native import BUILDERS,street
from .tiles import speckle,sprite,surface
from .sinnoh_paths import way,bay,edgework,LAWN,OLD_PATH,EARTH
from .boulevard import finish


def basin(p,hue,*,falls=False):
    # Only actual water, never the entire bounding rectangle of a lake.
    # In the low-water story variants the old rim remains exposed. The
    # central island exists only on the three maps that have a cave warp.
    p.land[p.wet]=hue
    p.reveal_water=True
    p.retire_sheet(*(("95a6a078","ca6207d3") if falls else ("05d302ea","18f214d3")))
    if falls:return
    depth=ndimage.distance_transform_edt(p.wet)
    def margins(im):
        # Quantised, meandering depth contours produce shallows without
        # tracing the square pixel grid. The last four pixels keep the
        # tile-based waterline so a bank is always on the legal side.
        y,x=np.ogrid[:im.height,:im.width]
        pixels=np.array(im)
        field=np.asarray(Image.fromarray(depth.astype(np.float32)).resize(im.size,Image.Resampling.BILINEAR))
        waves=(np.sin(x/31+y/27)+np.cos(y/33)+np.sin(y/7+np.sin(x/17))*.38)
        depth_ink=field+waves*.31
        base=(86,135,188) if hue=="icewater" else (94,156,222)
        plain=(pixels[:,:,:3]==base).all(2)
        if hue=="icewater":inks=[(123,182,212),(103,157,194),(79,127,185),(70,118,168)]
        else:inks=[(117,199,211),(94,177,214),(82,144,211),(72,130,192)]
        for low,high,ink in [(0,1.5,inks[0]),(1.5,2.75,inks[1]),(5,7.5,inks[2]),(7.5,65,inks[3])]:
            pixels[plain & (depth_ink>=low) & (depth_ink<high),:3]=ink
        im.paste(Image.fromarray(pixels))
        d=ImageDraw.Draw(im)
        for y,x in zip(*np.nonzero(p.wet)):
            x,y=int(x),int(y)
            if (x,y) in p.reserved:continue
            r=speckle(x,y,p.salt)
            u,v=x*16+8,y*16+8
            if r%7==2 and depth[y,x]>1:
                c="#bbe6f3" if hue=="icewater" else "#8ad6e9"
                d.line((u-4,v+1,u-1,v+1,u+1,v-1,u+5,v-1),fill=c)
                if r%3==1:d.line((u+3,v-4,u+6,v-4),fill="#f3fcfd")
    p.depth.append(margins)


def shrine(p):
    p.square("marl",(29,33,35,34))
    p.lane(1,(32,33),(32,32),k="marl")
    p.existing((29,32,35,34))
    p.linking([(32,32),(32,34)])


@way("verity_lakefront")
def clearing(p):
    # Low water shares one source warp ID for the two shore tiles.
    # Preserve the column on both the first visit and the return trip.
    for w in p.warps:
        if w["at"] not in ([48,43],[49,43]) or w["trigger"]!="up":continue
        target=w["to"]
        shore=[w["at"][0]-2,54]
        target["at"]=shore
        for phase in target["platinum_alternates"].values():
            phase["at"]=shore.copy()
    p.lane(3,(48,43),(49,52),(50,53),(63,53))
    p.lane(2,(49,48),(56,47),(63,47))
    p.bed("mix",(46,45,47,48),(51,45,53,46),(52,50,54,51),(54,55,56,56),
          (58,49,61,50),(61,54,63,55))
    edgework(p)
    p.linking([(48,43),(49,52),(62,53)])


@way("verity lake_verity_low_water")
def heart(p):
    p.lane(2,(46,54),(46,49),(46,47),(51,47),(52,44),(52,38),(55,38))
    p.lane(2,(46,47),(43,48),(42,48))
    p.lane(2,(46,48),(46,45),(49,43),(50,40))
    p.lane(2,(50,39),(50,36))
    p.lane(2,(19,46),(19,50),(21,50),(21,52),(24,52),(24,54))
    if p.id=="sinnoh_lake_verity_low_water":
        p.base="silt"
        p.box("silt",(16,27,38,41))
        p.oval("marl",(16,28,22,36),(22,35,31,40),(32,37,38,39))
    p.bed("iris",(49,50,51,52),(44,52,45,53),(54,40,55,42),(47,45,48,46),
          (22,50,25,52),(16,48,18,49))
    p.linking([(46,53),(45,48),(52,42),(52,38)])
    basin(p,"water")
    if p.id=="sinnoh_verity":
        shrine(p)
        p.sail((46,53),(32,33),(20,50))


@way("acuity lake_acuity_low_water",base="snow",path="snowpath",snow=True)
def wisdom(p):
    p.lane(2,(14,50),(14,43))
    p.lane(2,(14,47),(19,47),(20,48))
    p.lane(2,(42,17),(42,14),(39,10),(39,8))
    p.lane(2,(41,17),(45,17),(48,19),(49,21))
    p.linking([(15,49),(15,44),(18,47)])
    basin(p,"icewater")
    if p.id=="sinnoh_acuity":
        shrine(p)
        p.sail((15,49),(32,33),(42,17))
    # Keep tall grass readable in the season of the lake, matching Route 217.
    def winter(im):
        from .boulevard import color_codes
        uri,x,y=p.art["scene"]
        bg=Image.new("RGBA",im.size)
        bg.alpha_composite(sprite(uri),(x,y))
        src=color_codes(bg)
        data=np.array(im)
        old=np.isin(src,[int(k,16)for k in LAWN.split()]) & (data[:,:,3]==0)
        data[old]=(226,240,245,255)
        im.paste(Image.fromarray(data))
        for y,x in zip(*np.nonzero(p.encounters)):
            origin=(int(x)*16,int(y)*16)
            im.paste(surface("drift"),origin)
            im.alpha_composite(sprite("res://assets/galar/habitats/snow.png"),origin)
    p.depth.append(winter)


@way("valor")
def resolve(p):
    p.lane(2,(52,10),(41,10),(41,14),(40,15))
    p.lane(2,(43,46),(44,49),(47,51),(51,49),(52,46))
    p.lane(2,(32,50),(32,53),(35,54))
    p.bed("mix",(37,14,39,15),(44,11,46,12),(42,50,44,52),(51,45,53,48))
    p.linking([(52,11),(41,15)])
    basin(p,"water")
    shrine(p)
    p.sail((52,11),(32,33),(44,49),(32,51))


@way("lake_valor_drained",base="marl",path="dirt",yards=False)
def exposed_lakebed(p):
    from .neighbours import station
    # Keep a walking line between the stranded fish and the bank.
    # Three of the last pools are further down the wash.
    station(p,{"MAGIKARP_4":(28,45),"MAGIKARP_7":(18,34),"MAGIKARP_13":(27,39),
               "MAGIKARP_15":(46,33),"MAGIKARP_22":(15,14)})
    p.lane(2,(21,18),(21,15),(19,15),(18,14),(12,14),(12,11),(11,11))
    p.lane(2,(33,33),(33,39),(29,42),(27,45))
    p.lane(1,(36,35),(44,35),(44,34))
    p.lane(2,(52,10),(40,11),(40,15),(34,15),(32,17),(32,20),(22,20),
           (22,26),(19,26),(18,28),(18,32),(26,32),(32,33),(32,32))
    p.lane(2,(34,15),(34,26),(33,33),(38,36),(40,35))
    p.lane(2,(22,20),(18,17),(14,16))
    p.lane(2,(18,32),(20,39),(24,39))
    finish(p,{LAWN:"lawn","958b67":"marl"},cover=LAWN+" 958b67")
    p.depth.append(lambda pic:silt(pic,p))
    p.linking([(52,11),(32,20),(19,32),(32,32)])
    p.linking([(11,11),(12,14),(18,14),(21,15)])


@way("spring",base="marl",path="dirt")
def turnback(p):
    p.lane(2,(12,56),(12,50),(16,50),(16,48),(25,48),(32,48),(32,46))
    p.lane(2,(32,40),(32,38),(30,38),(30,32))
    p.lane(2,(27,17),(36,17))
    p.existing((26,16,37,19),(29,31,32,33))
    p.lane(2,(31,16),(31,18))
    p.bed("iris",(14,52,15,54),(18,49,20,50),(26,46,29,47))
    basin(p,"water")
    p.linking([(13,55),(12,50),(32,46)])
    p.linking([(32,40),(30,32)])
    p.sail((30,32),(31,16))
    from .wooded_lake import crater
    p.depth.append(lambda im:crater(p,im))


def landing(_key,doc):
    # The top landing spans three tiles. Only its centre reaches the
    # actual threshold. Both side tiles are outside the building.
    for x in (14,16):
        assert not doc["physics"]["water"][16][x]
        doc["physics"]["collision"][16][x]=0
    grid=doc["physics"]["collision"]
    # The gardens now close a loop at both ends of each gallery.
    for x in (5,21):
        for j in range(5,16):
            for i in range(x,x+5):
                if j in (5,14,15) or i in (x,x+4):
                    assert not doc["physics"]["water"][j][i]
                    grid[j][i]=0
        grid[15][4 if x==5 else 26]=0
    for a in (10,17):
        for x in range(a,a+4):grid[16][x]=0


@way("league",path="promenade",yards=True,survey=landing)
def falls(p):
    from .monuments import summit,gallery
    p.depth.append(lambda im:summit(p,im))
    gallery(p)
    p.land[53:57,8:24]="sand"
    p.lane(2,(10,55),(19,55),k="sandstone")
    p.square("sandstone",(18,53,20,56))
    p.lane(3,(15,30),(15,38),(21,38))
    p.lane(1,(10,34),(20,34))
    p.lane(1,(10,34),(10,35))
    p.lane(1,(17,37),(17,38))
    p.lane(3,(15,15),(15,19))
    p.lane(2,(6,18),(24,18))
    p.lane(2,(6,18),(6,21))
    p.lane(2,(23,18),(23,21))
    p.bed("iris",(8,20,9,22),(21,20,22,22),(12,35,14,36),(17,39,19,41))
    p.doormat(10,55,"slate")
    p.square("quay",(13,30,17,31),(13,18,17,19))
    p.square("promenade",(5,18,24,18),(14,16,16,17))
    p.bed("iris",(3,16,4,19),(26,16,27,19),(4,22,8,22),(22,22,26,22))
    p.bed("mix",(8,13,9,16),(21,13,22,16),(8,32,9,35),(6,39,9,39))
    p.bed("mix",(13,35,14,37),(17,32,18,34),(12,39,16,40),(18,40,19,40))
    p.square("quay",(15,28,15,29))
    basin(p,"water",falls=True)
    p.linking([(10,55),(19,53),(19,56)])
    p.linking([(21,38),(15,28)])
    p.linking([(15,19),(15,15)])



@way("224",yards=False)
def white_stone(p):
    # The white rock is a stop, not a passage until the letter event.
    p.lane(2,(14,80),(18,80),(18,71),(19,68),(20,51),(33,51),(34,53),
           (46,53),(46,50),(49,50),(49,43),(50,39),(42,39),(42,34),
           (41,30),(38,29),(38,25),(40,24),(39,16),(46,16),(46,12))
    p.lane(2,(20,56),(7,56),(7,53),(10,53),(10,50),(8,50),(8,47),
           (12,47),(12,49),(16,49),(16,47),(18,47),(18,44),(23,44),(23,46),(42,46),(42,43))
    p.lane(2,(42,48),(46,48),(46,52),k="shell")
    p.lane(2,(46,13),(42,13))
    p.lane(2,(42,40),(55,40),(55,45))
    p.bed("iris",(21,58,23,60),(41,44,44,46),(46,37,49,38),(44,14,48,15))
    p.bed("mix",(10,54,14,56),(33,55,36,56),(18,74,21,76))
    soil=LAWN+" "+OLD_PATH
    sand="fff6ee faf7d2 eeeed5"
    finish(p,{soil:"lawn",sand:"sand",EARTH:"marl"},cover=soil+" "+sand+" "+EARTH)
    bay(p)
    from .backcountry import extend
    extend(p)
    p.linking([(14,80),(20,55),(35,53),(42,43),(50,39),(45,13)])
    if p.data["platinum_flower"]=="open":
        p.lane(3,(47,12),(47,0))
        p.existing((46,0,48,11))
        p.linking([(45,13),(47,0)])
        petal_lane(p,47,0,11,256)


def petal_lane(p,x,first,last,offset=0):
    # A continuous worn centre line amid beds that change colour as the
    # path leaves the mainland. Lighter stones break it into short reaches.
    from .tiles import meadow_sprig
    def draw(pic):
        d=ImageDraw.Draw(pic)
        for y in range(first,last+1):
            if not p.dry[y,x]:raise ValueError((p.id,x,y))
            pivot=(y+offset)//32
            v=speckle(x,y+offset,43)
            for dx in (-1,0,1):
                u=(x+dx)*16
                top=y*16
                pic.paste(surface("meadow" if dx else "lawn",v%8),(u,top))
                if dx==0:
                    for j in range(3):
                        a=u+1+((v+j*59)%11)
                        b=top+(v//11+j*5)%15
                        d.line((a,b,a+1,b),fill="#ffc974" if v%3 else "#ffe1e6")
                    continue
                violet=pivot%4 in (0,1)
                if v%10<2:violet=not violet
                flower=meadow_sprig((3531 if violet else 3527)+v%4)
                pic.alpha_composite(flower,(u,top))
                if not (y+offset)%32:
                    d.ellipse((u+4,top+4,u+11,top+11),fill="#f9d595",outline="#c38a5c")
                    d.rectangle((u+7,top+5,u+8,top+10),fill="#fff5c8")
                    d.rectangle((u+5,top+7,u+10,top+8),fill="#fff5c8")
    p.depth.append(draw)


@way("seabreak_path",yards=False)
def petal_bridge(p):
    p.lane(3,(15,255),(15,0))
    p.existing((14,0,16,255))
    p.linking([(15,255),(15,0)])
    bay(p,open_sea=True)
    petal_lane(p,15,0,255)


@way("flower_paradise",yards=False)
def flower_paradise(p):
    p.lane(3,(15,31),(15,12))
    p.lane(2,(15,15),(8,15))
    p.lane(2,(15,15),(18,15),(19,12))
    p.existing((1,0,31,31))
    p.linking([(15,31),(15,12)])
    bay(p)
    petal_lane(p,15,26,31,-32)


for name in ("224","league","seabreak_path"):
    key="sinnoh_"+name
    f,make=BUILDERS[key]
    BUILDERS[key+"_open"]=(f.parent.parent/"flower"/f.name,make)


def silt(pic,p):
    """The drained scene's depression shapes are good. Their solid blue
    interiors, however, describe deep water on an entirely dry walk grid.
    Leave damp rings, salt crust, small glints and cracked earth instead."""
    from .boulevard import color_codes
    scene,l,t=p.art["scene"]
    original=Image.new("RGBA",pic.size)
    original.alpha_composite(sprite(scene),(l,t))
    source=color_codes(original)
    ochre=source==0x5a73bd
    ring=source==0x82addb
    silt=np.zeros((pic.height,pic.width,4),np.uint8)
    # Eroded roads fade across the mud. Use the outline of the worn path,
    # not a second hard-edged pattern on top of the baked scene.
    from .boulevard import texture
    trodden=ndimage.gaussian_filter((p.road!="").astype(float),.58)
    grey=Image.fromarray((trodden*255).astype(np.uint8)).resize(pic.size,Image.Resampling.BILINEAR)
    yy,xx=np.indices(source.shape,dtype=np.int32)
    mask=(source==0x958b67)
    fade=np.clip(np.array(grey)[mask].astype(float)/185,0,1)[:,None]
    sand=texture("marl",pic.width,pic.height,p.salt)[mask].astype(float)
    nose=texture("dirt",pic.width,pic.height,p.salt)[mask].astype(float)
    silt[mask,:3]=(sand+fade*((nose-sand)*.70+np.array((14,10,0)))).clip(0,255)
    silt[mask,3]=255
    edge=ndimage.distance_transform_cdt(ochre)
    cracked=ndimage.binary_dilation(ochre,iterations=5)
    bank=cracked&np.isin(source,[0x85839c,0x95835c,0x615949,0x82addb])
    silt[bank]=(174,130,105,255)
    silt[ring]=(187,140,108,255)
    silt[ochre]=(145,113,98,255)
    silt[edge==1]=(167,120,94,255)
    silt[edge==2]=(161,121,97,255)
    rivulets=ochre & (((xx*7+yy*83+yy//2)%43)<1)
    silt[rivulets]=(177,136,106,255)
    # Patches on ground that the party can walk through read as small,
    # broken films of water, never the continuous edge of a surfing bank.
    deposits=Image.fromarray(silt)
    d=ImageDraw.Draw(deposits)
    for y in range(5,pic.height-6,6):
        for x in range(7,pic.width-12,11):
            z=speckle(x,y,854)
            u=x+z%5
            if edge[y,u]<4:continue
            if z%5==0:
                d.line((u-3,y,u,y+1,u+2,y-1,u+4,y-1),fill="#906557")
                d.line((u,y+2,u+2,y),fill="#deaf7b")
            elif z%3==0 and edge[y,u]>=7:
                d.ellipse((u-5,y-1,u+5,y+2),fill="#76898a")
                d.line((u-2,y+3,u+4,y+3),fill="#bac3a6")
                d.line((u-3,y,u,y),fill="#c8d8ba")
            else:
                d.line((u-1,y,u+2,y),fill="#cb9974" if z%2 else "#a27963")
                if z%4==1:d.point((u-2,y-1),fill="#e6c589")
    pic.alpha_composite(deposits)
