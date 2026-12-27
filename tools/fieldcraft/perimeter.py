"""The playable rectangle ends on some roads, rather than beyond them.

Continue only the scenery beyond such borders. Gate stairs start on the
two legal lanes. Other ground ends at a visible fence, parapet, reef or
woodland. The extra cells never enter the movement or saved map grid.
"""
from PIL import Image,ImageDraw
from .tiles import rail,speckle,sprite,surface
from .outlook import woodland
from .bungalows import uri

GATES={"208":22,"209":54,"215":22,"226":10,"canalave":50,"jubilife":22}
EDGES={}
for region,group in (
        ("sinnoh","202:E 208:E 209:W 210:E 211:S 212:W 215:E 217:WE 226:E 227:WE "
         "canalave:ESW fight:SW floaroma:W great_marsh_1:WS great_marsh_3:W "
         "great_marsh_4:E great_marsh_6:E jubilife:W resort:WES "
         "route_204_north:ES route_212_south:S survival:S twinleaf:S veilstone:S "
         "225:E 229:S great_marsh_2:S pastoria:E stark:S"),
        ("kalos","aquacorde:EW coumarine:WE shalour:W cyllage:S"),
        ("b2","pwt:WES driftveil:WES humilau:WES floccesy:E lentimas:E virbank:ES aspertia:WS aspertia_lookout:WS 13:S 4:S champion_room:E")):
    EDGES.update({region+"_"+k:faces for k,faces in (s.split(":") for s in group.split())})
for era in ("b2","bw"):
    for k,faces in (s.split(":")for s in "6:W 8:W accumula:E icirrus:ES lacunosa:ES giant:S nacrene:W village:S castelia:E".split()):
        EDGES[era+"_"+k]=faces
    EDGES[era+"_"+era+"_zone_138"]="S"

# The two views of the same concave inlet share an origin and the
# western extent. On the east the shore continues above the return.
INLET={"b2_pwt":"unova_driftveil","b2_driftveil":"unova_pwt"}


def kind(p,side,x,y):
    k=p.id.split("_",1)[1]
    u=min(p.w-1,max(x,0))
    v=min(p.h-1,max(y,0))
    wet=p.wet[v,u]
    if p.region=="sinnoh":
        if k=="217":return "fir"
        if k=="stark" or k=="225" and y<=10:return "basalt"
        if k=="canalave":
            return "boulevard" if side=="W" and 10<=v<=54 else "forest"
        if k=="fight" and (side=="W" and v>=10 or side=="S" and x<=5):return "ocean"
        if k=="route_212_south":
            if 20<=x<=61:return "river"
            if 72<=x<=99:return "marsh"
        if k.startswith("great_marsh"):return "marsh"
        if k=="twinleaf" and wet:return "pond"
        if k in ("226","227") and (k=="226" or side=="E" and y<36 or side=="W" and (y<23 or 32<=y<=47)):
            return "basalt"
        if k=="211":return "river" if wet else "crag"
        if k=="resort" and wet:return "pond"
        if k in ("resort","survival","veilstone"):return "garden"
        return "forest"
    if p.region=="kalos":
        if wet:return "river" if k=="aquacorde" else "sea"
        if k=="aquacorde" and 9<=v<25:return "garden"
        if k=="cyllage":return "crag"
        return "forest"
    if k=="driftveil":
        if side=="W":return "ocean" if y>=55 else "forest"
        if side=="E" and 42<=y<=53:return "viaduct"
        return "ocean"
    if k=="humilau":
        if side=="S":return "ocean"
        if side=="E" and 3<=y<=29:return "pontoon"
        return "ocean" if wet or y<0 else "palm"
    if k=="pwt":return "ocean"
    if k=="virbank":
        if side=="E" and y<28:return "deep"
        return "quay" if side=="S" else "landing"
    if k=="castelia":return "city" if y<15 else "harbour"
    if k=="lentimas":return "crag"
    if k=="6" and 12<=y<=15:return "river"
    if k=="4":return "deep" if x<6 else "crag" if x<23 else "city"
    if k=="13":return "forest" if x<71 else "crag" if x<123 else "palm"
    if k=="champion_room":return "gallery"
    if k.endswith("_zone_138"):return "summit" if 16<=x<=47 else "basalt"
    if k=="lacunosa":return "terrace"
    if k=="accumula" and y>15:return "garden"
    if k in ("aspertia","aspertia_lookout") and x>=27:return "garden"
    if wet:return "river"
    return "forest"


def breaker(d,x,y,n,river=False):
    """Irregular stepping of rocks along a closed, surfable boundary."""
    r=5+n//23%3
    # Stay inside the cell even when another page ends in the middle
    # of the reef. Both scenes then display the same edge pixels.
    u=x+max(r,min(15-r,7+n%5-2))
    v=y+8+n//5%4
    d.ellipse((max(x,u-r-1),v-2,min(x+15,u+r+1),min(y+15,v+4+n%2)),fill="#b2ebda" if river else "#b6eef4")
    d.ellipse((u-r,v-4,u+r,v+3),fill="#306384")
    prong=min(v-y-r,(n//1024)%4)
    d.polygon([(u-r,v),(u+prong-5,v-r),(u+1,v-r-prong),(u+r-1,v-4),(u+r,v+1),(u+1,v+3)],
              fill=(("#6b825c","#728973","#748a76") if river else ("#607588","#6b7b92","#696782"))[n%3],outline="#324859")
    d.line((u-r+2,v-1,u+prong-4,v-r+1,u+1,v-r-prong+1),fill="#c8cbb3",width=2)
    if n%6==1:
        d.line((x+2,y+14,x+8,y+14),fill="#67bbb8")
        d.point((x+11,y+14),fill="#ddffef")
    d.line((u-2,v+1,u+3,v-1),fill="#415866")


BASE={"forest":"fern","fir":"drift","garden":"lawn","harbour":"canal",
      "palm":"sand","marsh":"moss","pond":"pool","river":"canal","sea":"sea",
      "ocean":"sea","deep":"deep","basalt":"crag","crag":"bluff",
      "boulevard":"pavers","summit":"slate","terrace":"promenade",
      "city":"slate","viaduct":"quay","quay":"wall","landing":"slate",
      "pontoon":"sea","gallery":"shadow"}
WALL={"city":"iron","summit":"iron","terrace":"hedge","garden":"hedge",
      "quay":"iron","landing":"iron","boulevard":"hedge","marsh":"fence"}


# Side walls of the chalk gorge, the red canyon and the volcanic shelf
# all have different strata, including the exposed top at the rim.
ROCK={k:("#383445","#504450","#6b5d5c","#897261","#b59c81")
      for k in ("sinnoh_225","sinnoh_226","sinnoh_227","sinnoh_stark")}
ROCK["b2_lentimas"]=("#66404b","#8f5438","#b65f42","#d57362","#ed9572")
ROCK["b2_4"]=("#62414a","#947329","#ab954e","#cd9c52","#e7b676")
ROCK["sinnoh_211"]=("#745051","#a07258","#c89970","#d8ae7e","#eabd92")


def escarpment(d,u,v,stone,n,side,step):
    edge,shade,body,chip,shine=stone
    d.rectangle((u,v,u+15,v+15),fill=body)
    for k in range(1+n%3):
        x=u+2+speckle(u,k,n)%11
        y=v+2+speckle(k,v,n)%11
        d.line((x-1,y,x,y),fill=shade if k%2 else chip)
    if step!=1 and n%6:return
    if side=="S":
        y=v+3+n%4
        if step==1:
            d.rectangle((u,v,u+15,y),fill=shade)
            d.line((u,v,u+15,v),fill=edge)
            d.line((u,y,u+5,y-1,u+13,y+1,u+15,y),fill=chip,width=2)
            d.line((u+2,y,u+7,y-1),fill=shine)
    else:
        x=u+(3+n%5 if side=="E" else 12-n%5)
        if step==1:
            d.rectangle((u if side=="E" else x,v,x if side=="E" else u+15,v+15),fill=shade)
            i=u if side=="E" else u+15
            d.line((i,v,i,v+15),fill=edge)
            d.line((x,v,x+1,v+8,x-1,v+15),fill=chip,width=2)
            d.point((x+1,v+4),fill=shine)
    if n%3==0:
        d.polygon([(u+4,v+12),(u+6,v+8),(u+10,v+7),(u+14,v+11),(u+9,v+13)],
                  fill=shade,outline=edge)
        d.line((u+5,v+11,u+7,v+8,u+10,v+8),fill=shine)


def band(p,side,box,icy):
    l,t,r,b=box
    im=Image.new("RGBA",((r-l)*16,(b-t)*16))
    d=ImageDraw.Draw(im)
    groves={}
    wet=[]
    for y in range(t,b):
        for x in range(l,r):
            u,v=(x-l)*16,(y-t)*16
            a=kind(p,side,x,y)
            gy=y+(64 if p.id=="b2_pwt" else 0)
            n=speckle(x,gy,95 if p.id in INLET or p.id=="b2_humilau" else p.salt)
            m=BASE[a]
            step=max(0,-x,x-p.w+1,y-p.h+1)
            if a=="forest" and icy:m="snow"
            if a=="fir":m="snow"
            if a=="quay" and step>1:m="deep"
            if a in ("summit","terrace") and step>1:m="wall" if a=="summit" else "sandstone"
            if a=="boulevard" and step>1:m="fern"
            if a=="landing" and not y==30:m="deep"
            if a=="gallery":m="promenade" if step==1 and 13<=y<=61 else "shadow"
            if a=="pontoon" and step==1:m="plank"
            im.paste(surface(m,n%8),(u,v))
            if a in ("crag","basalt") and p.id in ROCK:
                escarpment(d,u,v,ROCK[p.id],n,side,step)
            if a in ("forest","fir") or (a=="boulevard" and step>1):
                groves[x,y]=a=="fir" or icy
            if a in ("river","sea","ocean","deep","pond"):
                # The shared 3x3 patch is independent of painter order.
                if p.id in INLET and 64<=gy<=66:
                    if 64<=x<=66:step=1 if x==64 or gy==64 else 2
                    if x<0:step=-x
                if a=="ocean":wet.append((u,v,x,gy,n,step))
                elif step==1 or step==2 and n%7==1:
                    breaker(d,u,v,n,a in ("pond","river"))
            if step==1 and a in WALL and a!="landing":
                im.alpha_composite(rail(WALL[a],10 if side=="S" else 5,n%8),(u,v))
            if step==1 and a=="pontoon":
                im.alpha_composite(rail("piling",5,n%8),(u+3,v))
                d.line((u+15,v,u+15,v+15),fill="#654450",width=2)
            if a=="garden" and step>1 and n%4:
                for j in range(3):
                    i=u+4+(n+5*j)%9
                    z=v+6+n//(j+1)%7
                    d.ellipse((i-3,z-1,i+3,z+3),fill="#4f9b51")
                    d.ellipse((i-2,z-4,i+2,z),fill=("#fff7bc","#ff8762","#c3b0ef")[n//4%3])
                    d.point((i,z-2),fill="#fcce4c")
            if a in ("palm","marsh") and (step==1 or n%3):
                # Salt grass or tall cattails, rooted behind the rail.
                for j in range(5):
                    i=u+3+j*2
                    z=v+13
                    h=4+speckle(i,z,n)%10
                    d.line((i,z,i+j-2,z-h),fill="#346655",width=2)
                    d.line((i+1,z-1,i+j-1,z-h+1),fill="#91b957")
                    if j==2:d.line((i,z-h,i,z-h+2),fill="#ca8845",width=2)
            if a=="gallery" and step==1 and 13<=y<=61:
                for j,c in enumerate(("#88603f","#fce392","#d7ae5a","#7b5948")):
                    d.line((u+j,v,u+j,v+15),fill=c)
                if y%4==1:
                    d.rectangle((u,v+1,u+12,v+13),fill="#e2be6a",outline="#785840")
                    d.polygon([(u+2,v+7),(u+6,v+3),(u+10,v+7),(u+6,v+11)],fill="#fcf3c1")
    from .airstrip import fir
    art=fir(icy) if p.region in ("b2","bw") else sprite("tree") if p.region=="kalos" else None
    if p.id=="sinnoh_217":art=sprite("res://assets/switch_fields/props/snowtree.png")
    for (x,y),snow in groves.items():
        if (y-t)%2 or (x-l+(y-t)//2)%2:continue
        if (x,y+2) not in groves and y+2<b:continue
        if art:
            im.alpha_composite(art,((x-l)*16-8,(y-t)*16))
        else:woodland(im,x-l,y-t,speckle(x,y,p.salt),snow)
    if wet:sea(im,wet,p)
    portals(p,im,side,l,t)
    return im


def sea(im,wet,p):
    import numpy as np
    from .estuaries import paint
    mask=np.zeros((im.height,im.width),bool)
    a,b=wet[0][2]-wet[0][0]//16,wet[0][3]-wet[0][1]//16
    for u,v,*_ in wet:mask[v:v+16,u:u+16]=True
    if p.id in INLET or p.id=="b2_humilau":
        from .tideways import sound
        from .estuaries import PAD,soundings
        from types import SimpleNamespace
        grid,ox,oy=sound("b2",2 if p.id=="b2_humilau" else 3)
        # Include the same off-map padding in both directions of travel.
        # A shallow patch beside a jetty continues behind the breakers.
        grid=np.pad(grid,3,mode="edge")
        x=a-ox+3
        y=b-oy+3
        w,h=im.width//16,im.height//16
        wetmap=grid[y:y+h+2*PAD,x:x+w+2*PAD]
        assert wetmap.shape==(h+2*PAD,w+2*PAD)
        area=SimpleNamespace(w=w,h=h)
        level=np.maximum(soundings(area,wetmap),soundings(area,~wetmap))
    else:level=np.full(mask.shape,5.7,np.float32)
    paint(im,mask,level,a,b)
    d=ImageDraw.Draw(im)
    for u,v,x,y,n,step in wet:
        if p.id=="b2_humilau" and y>=64:
            if y==64 and (x<8 or x>18):breaker(d,u,v,n)
        elif step==1 or (step==2 and n%7==1):breaker(d,u,v,n)


def portals(p,im,side,l,t):
    k=p.id.split("_",1)[1]
    west=side=="W"
    d=ImageDraw.Draw(im)
    if p.region=="sinnoh" and k in GATES and side==("W" if k in ("jubilife","209") else "E"):
        gate=GATES[k]
        lanes=sorted(r["at"][1]for r in p.warps if r["at"][0]==(0 if west else p.w-1)
                     and r["trigger"]==("left" if west else "right"))
        assert lanes==[gate,gate+1],(p.id,lanes)
        y=(gate-t)*16
        x=im.width-128 if west else 0
        d.rectangle((x,y-15,x+127,y+48),fill="#9eae78")
        im.alpha_composite(sprite(uri("crossing")),(x,y-66))
    if k=="castelia" and side=="E":
        # Thumb Pier and Cruise Pier extend over the harbour. The old
        # sign sits just below the boarding cell at each cargo opening.
        for j in [33,60]+([27] if p.region=="bw" else []):
            jetty(im,(j-t)*16)
    if k=="virbank" and side=="E":jetty(im,(30-t)*16)
    if p.id=="b2_13" and side=="S":
        # Continue the route between the two turnstile towers.
        u=(112-l)*16+8
        d.rectangle((u-23,0,u+23,47),fill="#dec990")
        for i in (-1,1):
            x=u+i*18
            d.rectangle((x-6,0,x+6,47),fill="#836752",outline="#4a4458")
            d.rectangle((x-4,2,x+4,47),fill="#d7b577",outline="#f7df9a")
        for v in range(5,48,8):
            d.line((u-10,v,u+11,v),fill="#b89d6a",width=2)
            d.line((u-10,v+2,u+11,v+2),fill="#f7e1a4")


def jetty(im,y):
    d=ImageDraw.Draw(im)
    w=im.width
    for i in range(0,w,16):
        im.paste(surface("teak",i//16),(i,y))
    for z in (y-4,y+17):
        d.line((0,z,w,z),fill="#5a4943",width=5)
        d.line((0,z-1,w,z-1),fill="#e5ba7f",width=2)
        for i in range(6,w,22):
            d.rectangle((i-3,z-7,i+3,z+3),fill="#af7352",outline="#4d4047")
            d.ellipse((i-4,z-9,i+4,z-5),fill="#f8cd8b",outline="#4d4047")


def viaduct(p,layer,rim,t):
    # The final ten pixels of the drawn bridge end in clear water.
    # The actual crossing is a gate at the other end of this span.
    # Carry the last rail, deck and girder past the camera together.
    a=1522
    missing=layer.width-a
    pic=sprite(p.art["scene"][0]).copy()
    pic.alpha_composite(layer)
    # Follow the vanishing angle over the last visible span rather
    # than repeating a rectangular slice across sloping rails.
    tail=Image.new("RGBA",(missing+rim.width,196))
    for i in range(tail.width):
        shift=1+i//18
        # These two columns carry the full deck and the narrow seams.
        # Columns further east already expose the water underneath it.
        u=1521+int(i%4==0)
        tail.paste(pic.crop((u,677,u+1,867)),(i,5-shift))
    pen=ImageDraw.Draw(tail)
    for y in (31,139):
        for i in (10,26,42):
            pen.line((i,y-i//18,i,y+9-i//18),fill="#444452",width=2)
    layer.alpha_composite(tail.crop((0,0,missing,tail.height)),(a,672))
    rim.alpha_composite(tail.crop((missing,0,tail.width,tail.height)),(0,672-t*16))


def margin(p,layer):
    if p.id=="b2_21":
        # The landing is nine water cells wide. Continue the two real
        # rock spurs across the unswimmable water beside it.
        d=ImageDraw.Draw(layer)
        for i in (*range(8),*range(19,32)):
            assert p.fixed[0,i] and not p.wet[0,i]
            breaker(d,16*i,0,speckle(i,64,95))
    if p.id not in EDGES:return []
    directions=EDGES[p.id]
    k=p.id.split("_",1)[1]
    gate=k in GATES and p.region=="sinnoh"
    w,h=p.w,p.h
    bounds=p.art.get("camera_bounds",[0,0,16*w,16*h]).copy()
    if p.id in INLET:p.art["edge_look"]={INLET[p.id]:[3,3]}
    if "W" in directions:bounds[0]=-144 if gate and k in ("jubilife","209") else -48
    if "E" in directions:bounds[2]=16*w+(144 if gate and k not in ("jubilife","209") else 48)
    if "S" in directions:bounds[3]=16*h+48
    p.art["camera_bounds"]=bounds
    l,t=min(0,bounds[0]//16),min(0,bounds[1]//16)
    r=max(w,bounds[2]//16)
    pages=[]
    p.art.pop("frost_pages",None)
    for side in directions:
        # Route 20 already owns the northern trees behind the first
        # step from Floccesy. Never stack another forest over that cap.
        top=0 if p.id=="b2_floccesy" and side=="E" else t
        box={"W":(l,top,0,h),"E":(w,top,r,h),"S":(l,h,r,h+3)}[side]
        im=band(p,side,box,False)
        if p.id in ("b2_aspertia","b2_aspertia_lookout") and side=="W":
            from .lookout_park import ridge
            ridge(im,layer)
        if p.id=="b2_driftveil" and side=="E":viaduct(p,layer,im,t)
        file=p.id+"-rim-band-"+side
        key="res://assets/street_layers/"+file
        pages.append((file+".png",im,[key+".png",16*box[0],16*box[1]]))
        if "unova_drifts" in p.data:
            if not hasattr(p,"room_layers"):p.room_layers={}
            p.room_layers[file+"-snow.png"]=band(p,side,box,True)
            p.art.setdefault("frost_pages",{})[key+".png"]=key+"-snow.png"
    return pages
