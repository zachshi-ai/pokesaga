"""Kalos streets. Slate mansards, dormer windows and shop awnings.
Draw once at the intended pixel scale, preserving a centred ground door.
"""
from PIL import Image,ImageDraw
from .bungalows import FOLDER, EDGE, IVORY, GOLD, ROOFS, hip, window, chimney, gable

FACINGS={
    "milk":("#f2dba7","#dfbf8e","#bc8e70","#835958","#ffefc9"),
    "shell":("#ffddc4","#eab399","#cb827a","#7e505a","#fff0cf"),
    "limestone":("#efdeb9","#d9c5a8","#af9587","#7a665f","#fff4d7"),
    "ice":("#bddad7","#9cbebe","#78969f","#4c6075","#eef1d1"),
    "copper":("#eda67c","#d58764","#ac6053","#6b4450","#fbd693"),
    "lavender":("#ddc5d5","#c6aabd","#997e92","#5c546f","#ffebce"),
    "jade":("#add395","#8cb791","#678d83","#3b5f68","#f4e7a9"),
    "ink":("#9eabc8","#7889ad","#616d8a","#404564","#ffdea8"),
}


def portal(d,x,y,roof,special=False):
    ink,lo,mid,hi,light=roof
    span=11 if special else 8
    top=y-30 if special else y-26
    d.rounded_rectangle((x-span-3,top,x+span+3,y-3),radius=7,fill="#b28a67",outline="#835957")
    d.rounded_rectangle((x-span-2,top+1,x+span+2,y-3),radius=6,fill=IVORY)
    d.rounded_rectangle((x-span,top+2,x+span,y-1),radius=5,fill="#282d42",outline=EDGE)
    d.line((x-span+4,top+4,x+span-4,top+4),fill=GOLD)
    d.rectangle((x-span+2,top+7,x+span-2,y-2),fill=lo,outline=ink)
    for a,b in [(x-span+3,x-1),(x+1,x+span-3)]:
        d.rectangle((a,top+8,b,y-9),fill="#618ba2")
        d.line((a,top+10,a+2,top+8),fill="#b3d9dc")
        d.line((a,y-11,b,y-11),fill="#719fb3")
        d.line((a,y-5,b,y-5),fill=mid)
        d.point(((a+b)//2,y-7),fill=GOLD)
    d.line((x,top+6,x,y-1),fill=EDGE)
    d.rectangle((x-span-3,y-2,x+span+2,y-1),fill="#696274")
    d.line((x-span-2,y-2,x+span+1,y-2),fill="#dbcaac")


def blind(d,l,r,v,colors):
    ink,lo,mid,hi,tip=colors
    d.rectangle((l,v,r,v+9),fill=EDGE)
    for j in range(l+1,r-1,4):
        light=(j-l)//4%2
        d.rectangle((j,v+1,min(j+3,r-1),v+5),fill="#fff0c9" if light else hi)
        d.line((j,v+1,min(j+3,r-1),v+1),fill="#fffccc" if light else tip)
        d.rectangle((j,v+6,min(j+3,r-1),v+8),fill="#dfa982" if light else lo)
        d.line((j+1,v+9,min(j+2,r-1),v+9),fill="#dfa982" if light else lo)


def balustrade(d,x,y,w):
    d.line((x-2,y+2,x+w+2,y+2),fill="#996b5b",width=3)
    d.line((x-2,y+1,x+w+2,y+1),fill=IVORY,width=2)
    d.line((x,y,x+w,y),fill=EDGE)
    for j in range(x,x+w+1,3):d.line((j,y-5,j,y),fill=EDGE)
    d.line((x-1,y-6,x+w+1,y-6),fill=EDGE)
    d.point((x-1,y-7),fill=GOLD)
    d.point((x+w,y-7),fill=GOLD)


def badge(d,x,y,emblem):
    d.ellipse((x-10,y-10,x+10,y+10),fill="#745157",outline=EDGE)
    d.ellipse((x-9,y-9,x+9,y+9),fill="#e49c57",outline=GOLD)
    d.ellipse((x-7,y-7,x+7,y+7),fill="#405672",outline=IVORY)
    if emblem=="ball":
        d.ellipse((x-5,y-5,x+5,y+5),fill=IVORY,outline=EDGE)
        d.pieslice((x-5,y-5,x+5,y+5),180,360,fill="#ea6661",outline=EDGE)
        d.ellipse((x-2,y-2,x+2,y+2),fill=IVORY,outline=EDGE)
    elif emblem=="academy":
        for a in (-1,1):
            d.polygon([(x+a,y-3),(x+5*a,y-4),(x+5*a,y+2),(x+a,y+4)],fill="#fff4b9")
    elif emblem=="gym":
        for a in (-1,1):
            d.ellipse((x+2*a-3,y-4,x+2*a+3,y+2),fill="#f7ec9c")
            d.ellipse((x+2*a-2,y+1,x+2*a+2,y+4),fill="#79dfc8")
        d.line((x,y-4,x,y+4),fill="#744257",width=2)
    elif emblem=="fossil":
        d.arc((x-5,y-5,x+5,y+5),5,320,fill=GOLD,width=2)
        d.arc((x-2,y-2,x+3,y+3),215,530,fill="#fff5ba",width=2)
    elif emblem=="sea":
        d.polygon([(x-5,y),(x-1,y-4),(x+3,y-2),(x+6,y-4),(x+6,y+3),(x+3,y+2),(x-1,y+3)],fill="#9bedec")
        d.point((x-2,y-1),fill=EDGE)
    elif emblem=="boutique":
        d.line((x-2,y-4,x,y-5,x+2,y-4,x,y-1,x-5,y+3,x+5,y+3,x,y-1),fill="#ffcbc3",width=2)
    elif emblem=="train":
        d.rounded_rectangle((x-4,y-5,x+4,y+3),radius=2,fill="#f28559",outline=IVORY)
        d.rectangle((x-3,y-4,x+3,y-1),fill="#97effa")
        d.line((x,y-4,x,y-1),fill="#476281")
        for a in (-1,1):
            d.point((x+a*2,y+1),fill="white")
            d.line((x+a*2,y+3,x+a*4,y+5),fill=IVORY)
    elif emblem=="cycle":
        for a in (-1,1):d.ellipse((x+a*3-2,y-1,x+a*3+2,y+3),outline="white")
        d.line((x-3,y+1,x-1,y-2,x+2,y-2,x+3,y+1),fill=GOLD)
    elif emblem in ("bistro","bean","juice"):
        if emblem=="bean":
            d.arc((x,y-2,x+5,y+1),-90,120,fill=GOLD,width=2)
            d.rectangle((x-4,y-1,x+2,y+2),fill=IVORY)
            d.line((x-5,y+4,x+4,y+4),fill=GOLD)
            d.line((x-2,y-2,x-1,y-4,x-2,y-5),fill="#ffbfa4")
        elif emblem=="juice":
            d.ellipse((x-4,y-2,x+4,y+5),fill="#ffb064")
            d.polygon([(x,y-1),(x+1,y-5),(x+5,y-4)],fill="#aeec82")
        else:
            d.line((x-3,y-4,x-3,y-1,x-1,y-1,x-1,y-4),fill=IVORY)
            d.line((x-2,y-2,x-2,y+5),fill=IVORY)
            d.line((x+2,y+4,x+2,y-4,x+3,y,x+2,y),fill=GOLD)
    elif emblem=="lens":
        d.ellipse((x-5,y-5,x+1,y+1),fill="#8accd9",outline="#fff0bb")
        d.line((x,y,x+4,y+4),fill=GOLD,width=2)
    elif emblem=="paws":
        for a in [-4,0,4]:d.ellipse((x+a-1,y-4+abs(a)//4,x+a+1,y-2+abs(a)//4),fill=IVORY)
        d.ellipse((x-3,y-1,x+3,y+4),fill="#ffb298")
    elif emblem=="leaf":
        d.ellipse((x-4,y-6,x+4,y+2),fill="#80df9b")
        d.line((x-2,y+5,x+2,y-4),fill=IVORY)
    elif emblem=="ore":
        d.polygon([(x,y-6),(x+4,y-2),(x+2,y+5),(x-3,y+3),(x-5,y-1)],fill="#80d0db",outline="#e6ffff")
        d.line((x,y-4,x-2,y-1,x,y+3),fill="#5791cf")
    elif emblem=="beaker":
        d.polygon([(x-1,y-4),(x+1,y-4),(x+1,y),(x+5,y+4),(x-5,y+4),(x-1,y)],fill="#63d8ca",outline=IVORY)
        d.line((x-3,y-5,x+3,y-5),fill=GOLD)
    elif emblem=="hotel":
        d.line((x-3,y-4,x-3,y+4),fill=IVORY,width=2)
        d.line((x+2,y-4,x+2,y+4),fill=IVORY,width=2)
        d.line((x-3,y,x+2,y),fill=IVORY)
    else:
        d.line((x,y-5,x,y,x+3,y+2),fill=IVORY,width=2)
        d.point((x,y),fill=GOLD)


def terrace(w,h,wall,roof,bands=1,store=None,crest=None,wing=False,*,snow=False):
    main,base,low,shade,edge=FACINGS[wall]
    colors=ROOFS[roof]
    ink,shadow,tile,lit,ridge=colors
    pic=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(pic)
    cx=w//2
    eave=h-38-bands*22
    assert eave>=27,(w,h,bands)
    d.rounded_rectangle((0,h-11,w-1,h-1),radius=5,fill="#34374a52")
    d.rounded_rectangle((2,eave,w-3,h-3),radius=3,fill=main,outline=EDGE)
    d.rectangle((w-11,eave,w-4,h-4),fill=low)
    # Dark quoins give scale even at a distance.
    for y in range(eave+5,h-6,5):
        thick=3 if (y-eave)%10 else 5
        d.line((3,y,3+thick,y),fill=base,width=3)
        d.line((w-4-thick,y,w-4,y),fill=shade,width=3)
        d.line((3,y-2,3+thick,y-2),fill=edge)
        d.line((w-7-thick,y-2,w-5,y-2),fill=base)
    for top in [h-7,*[h-36-i*22 for i in range(bands+1)]]:
        for j,c in enumerate((shade,edge,base,low,shade)):
            d.line((2,top+j,w-3,top+j),fill=c)
        for a in [8,w-12]:
            d.rectangle((a,top,a+3,top+4),fill=edge,outline=low)
    for i in range(bands):
        floor=h-53-22*i
        count=3 if w<=88 else 5 if w<=126 else 6
        for j in range(count):
            x=round(15+j*(w-31)/(count-1))
            window(pic,x-5,floor,11,11,flowers=not i and j%2==0 and store is None)
            if i or j%2==1:balustrade(d,x-8,floor+13,16)
    for x in (5,w-10):
        d.rectangle((x,h-31,x+4,h-7),fill=edge,outline=low)
        d.line((x+1,h-28,x+1,h-9),fill=main)
    if store:
        for a,b in ((10,cx-14),(cx+14,w-11)):
            window(pic,a+2,h-24,b-a-3,14)
            for x in range(a+5,b-3,6):
                d.rectangle((x,h-15,x+2,h-11),fill="#d56f67" if x%5 else "#efe89b")
                d.point((x+1,h-16),fill="#5d996a")
            blind(d,a-2,b+2,h-31,ROOFS[store])
    else:
        for a,b in ((11,cx-14),(cx+14,w-12)):
            x=(a+b)//2
            window(pic,x-5,h-24,11,12,shutter=w>=80,flowers=True)
    portal(d,cx,h,colors,bool(crest))
    for a in (cx-14,cx+14):
        d.rectangle((a-2,h-25,a+2,h-18),fill=edge,outline=EDGE)
        d.line((a,h-23,a,h-20),fill=GOLD)
    hip(pic,0,6,w-1,eave,colors,metal=roof in ("slate","teal","aqua"))
    if snow:
        assert w==80
        # A mantle over the upper roof, broken by two dormers. Let
        # the original tiles and the shop sign show below the snow.
        for i in range(8,w-8):
            drift=round(eave*.38)+((i+3)//6%3)+int(i<18 or i>57)
            inset=max(0,13-min(i,w-i-1))
            cap=4+round(inset*(eave-6)/13)+int((i//8)%4==1)
            if cap>=drift-2:continue
            d.line((i,cap-1,i,drift+1),fill="#8297bc")
            d.line((i,cap,i,drift-1),fill="#c6e3f6")
            d.line((i,cap,i,cap+2),fill="#f4ffff")
            if i%17 in (3,4):d.line((i,drift-2,i,drift+4),fill="#c6e3f6")
        for i in (3,18,28,49,63):
            d.line((i,eave,i+11,eave),fill="#aec8e6",width=3)
            d.line((i,eave-1,i+12,eave-1),fill="#f5ffff",width=2)
            d.polygon([(i+4,eave),(i+6,eave),(i+5,eave+4)],fill="#daf7ff")
            d.line((i,h-6,i+10,h-6),fill="#d4e8ef")
        for i in (2,w-13):
            d.ellipse((i,h-7,i+11,h-2),fill="#edf9ff",outline="#b3c4dd")
    chimney(pic,w-21 if roof in ("rust","teal","rose") else 14,2)
    for pos in ([cx-19,cx+19] if w<90 else [cx-32,cx,cx+32]):
        bottom=eave-3
        d.rectangle((pos-6,bottom-11,pos+6,bottom),fill=base,outline=ink)
        d.polygon([(pos-8,bottom-10),(pos,bottom-18),(pos+8,bottom-10)],fill=ink)
        d.line((pos-7,bottom-11,pos,bottom-18,pos+7,bottom-11),fill=ridge,width=2)
        if snow:d.line((pos-7,bottom-12,pos,bottom-19,pos+7,bottom-12),fill="#edfcff",width=3)
        d.rectangle((pos-4,bottom-9,pos+4,bottom-2),fill="#87b6bf",outline=ink)
        d.line((pos,bottom-8,pos,bottom-2),fill=ink)
        d.line((pos-3,bottom-7,pos-2,bottom-8),fill=IVORY)
    if wing:
        for x in (11,w-12):
            d.rectangle((x-9,eave-5,x+9,h-5),fill=base,outline=shade)
            d.rectangle((x+5,eave-4,x+8,h-6),fill=low)
            for top in range(h-10,eave+5,-23):
                d.line((x-10,top,x+10,top),fill=shade,width=3)
                d.line((x-10,top-1,x+10,top-1),fill=IVORY)
                window(pic,x-3,top-16,7,11)
            d.polygon([(x-11,eave),(x,0),(x+11,eave)],fill=tile,outline=ink)
            d.polygon([(x+3,eave-1),(x,2),(x+9,eave-1)],fill=shadow)
            d.line((x-7,eave-2,x,4),fill=lit)
            for y in range(9,eave,5):
                run=round(y/eave*10)
                d.line((x-run,y,x+run,y),fill=shadow)
            d.rectangle((x-11,eave-1,x+11,eave+3),fill=tile,outline=ink)
            d.line((x-9,eave,x+7,eave),fill=ridge)
            d.rectangle((x-1,0,x+1,2),fill=GOLD)
    if crest:
        badge(d,cx,h-37 if bands==0 else eave-8,crest)
    return pic


PANELS={
    "sage":(80,94,"milk","teal"),
    "cress":(80,97,"ice","blue"),
    "maple":(80,92,"milk","rust"),
    "rue":(80,99,"limestone","slate"),
    "rose":(80,96,"shell","rose"),
    "loire":(80,92,"lavender","slate"),
    "studio":(80,98,"limestone","aqua",1,"teal"),
    "couture":(80,96,"lavender","slate",1,"rose","boutique"),
    "hotel":(112,125,"shell","slate",2,"teal","hotel",True),
    "sea":(112,99,"ice","teal",1,"blue","sea"),
    "safari":(144,121,"jade","moss",2,"rye","leaf",True),
    "railway":(144,135,"milk","teal",2,"rust","train",True),
    "clock":(112,123,"milk","slate",2,None,"clock",True),
    "school":(112,103,"copper","slate",1,None,"academy",True),
    "rink":(144,127,"ice","blue",2,"teal","gym",True),
    "treetop":(144,136,"jade","moss",2,"rust","gym",True),
    "fairy":(144,128,"lavender","rose",2,None,"gym",True),
    "clockface":(144,145,"ink","slate",3,"blue","gym",True),
    "flake":(144,134,"ice","slate",2,"blue","gym",True),
    "crag":(144,121,"limestone","rust",2,None,"gym",True),
    "wheel":(112,104,"jade","blue",1,"rye","cycle"),
    "bugs":(112,106,"jade","teal",1,None,"gym",True),
    "fossil":(112,99,"limestone","rust",1,None,"fossil"),
    "racer":(80,93,"ice","teal",1,"rye","cycle"),
    "cocoa":(80,97,"milk","slate",1,"rust","bean"),
    "mint":(80,96,"ice","teal",1,"teal","bean"),
    "clover":(80,114,"jade","moss",2,"rye","leaf"),
    "jasper":(80,113,"milk","aqua",2,"blue","ore"),
    "capture":(80,114,"shell","rust",2,"rust","ball"),
    "berry":(80,102,"ice","aqua",1,"rose","juice"),
    "tail":(80,96,"shell","rose",1,"teal","paws"),
    "rose_cafe":(80,101,"shell","rust",1,"rust","bean"),
    "argent":(80,122,"limestone","aqua",2,"blue"),
    "creme":(80,115,"milk","slate",2,"rye"),
    "olivier":(80,114,"jade","teal",2,"moss"),
    "cider":(80,122,"copper","rust",2,"rust"),
    "satin":(80,125,"lavender","slate",2,"rose"),
    "brasserie":(112,118,"limestone","slate",2,"teal","bistro"),
    "terrine":(112,129,"ice","blue",2,"rye","bistro",True),
    "oyster":(144,151,"milk","rust",3,"rust","bistro",True),
    "nori":(112,133,"copper","slate",2,"rust","bistro"),
    "secret":(80,111,"ink","rust",2,"rust","bean"),
    "shades":(112,149,"lavender","slate",3,"rose","boutique",True),
    "concierge":(144,168,"limestone","slate",4,"teal","hotel",True),
    "atelier":(112,142,"milk","slate",3,"teal","lens"),
    "azur":(112,146,"ice","aqua",3,"blue"),
    "graphite":(112,155,"limestone","slate",3,"rust"),
    "mint_office":(112,137,"jade","teal",3,"teal"),
    "obelisk":(112,139,"ink","slate",3,"blue","academy",True),
    "research":(144,146,"ice","teal",3,None,"beaker",True),
    "arts":(144,144,"milk","blue",3,None,"academy",True),
    "border":(112,119,"limestone","slate",2,None,"clock"),
}


def create():
    FOLDER.mkdir(exist_ok=True,parents=True)
    orchard()
    coronation().save(FOLDER/"k_coronation.png")
    keep().save(FOLDER/"k_keep.png")
    autumn_gym().save(FOLDER/"k_belfry.png")
    mill().save(FOLDER/"k_mill.png")
    plant().save(FOLDER/"k_works.png")
    from . import switchhouse
    switchhouse.create()
    for theme in ("fort","palace","jouste"):
        manor(theme).save(FOLDER/("k_"+theme+".png"))
    ball_shop().save(FOLDER/"k_mart.png")
    for n,(wall,roof) in enumerate((("limestone","slate"),("milk","teal"),("shell","rust"),("ice","blue"))):
        passage(wall,roof).save(FOLDER/("k_court%d.png"%n))
    for lit in (False,True):prismatic(lit).save(FOLDER/("k_prism"+("_lit" if lit else "")+".png"))
    for name,config in PANELS.items():
        building=precinct(name,config) if name in ("rink","treetop","fairy","clockface","flake") else terrace(*config)
        building.save(FOLDER/("k_"+name+".png"))
        if name in ("sage","maple","cress","couture","rue","loire"):
            terrace(*config,snow=True).save(FOLDER/("k_alpine_"+name+".png"))


def ball_shop():
    # Four-cell footprint. The second cell is the door in both towns.
    pic=Image.new("RGBA",(64,70))
    d=ImageDraw.Draw(pic)
    d.rounded_rectangle((0,60,63,69),radius=5,fill="#3c405548")
    d.rectangle((2,31,61,67),fill="#e4ddbb",outline=EDGE)
    d.rectangle((55,32,60,66),fill="#b09982")
    for x in (3,53):
        d.rectangle((x,37,x+4,64),fill="#fff4cf",outline="#b79c80")
    d.line((2,63,61,63),fill="#978177",width=3)
    d.line((3,63,59,63),fill="#ecd4ad")
    for x in (6,37):
        window(pic,x,47,7 if x==6 else 16,11)
    portal(d,24,70,ROOFS["blue"])
    hip(pic,0,2,63,27,ROOFS["blue"],metal=True)
    blind(d,2,61,34,ROOFS["blue"])
    d.ellipse((14,19,34,39),fill="#ffdd88",outline=EDGE)
    d.ellipse((16,21,32,37),fill="#f8f4e1",outline=EDGE)
    d.pieslice((16,21,32,37),180,360,fill="#e66853",outline=EDGE)
    d.ellipse((21,26,27,32),fill=IVORY,outline=EDGE)
    d.line((20,24,22,23),fill="#ffc993")
    return pic

def prismatic(lit):
    """Sunburst arcade, observation ring and a tapered openwork spire."""
    w,h=208,302
    pic=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(pic)
    u=w//2
    metal="#435675";steel="#637f9a";teal="#4baca9";glass="#2d576e";rim="#232d53"
    deep="#7c584d";sand="#d0a570"
    lights=("#fffba9","#7cfff1","#ffc576","#f9ffdf") if lit else ("#6398ad","#75adbd","#93bbcb","#91b4c7")
    rays=["#76bccf","#82cce1","#a0dbed","#71b2c7"] if lit else ["#58748f","#49788a","#5b8998","#536e89"]
    def bar(a,b,c,e,wd=4):
        d.line((a,b,c,e),fill=rim,width=wd+2)
        d.line((a,b,c,e),fill=steel,width=wd)
        if wd>2:d.line((a-1,b,c-1,e),fill="#b6dae0",width=1)
    def ring(y,span,stories):
        d.rounded_rectangle((u-span,y,u+span-1,y+stories),radius=6,fill=metal,outline=rim,width=2)
        for a in range(u-span+7,u+span-8,7):
            d.rectangle((a,y+3,a+4,y+stories-3),fill=rays[(a//7)%4],outline=rim)
            d.line((a+1,y+5,a+3,y+4),fill=lights[(a//7)%4])
            if stories>14:d.line((a+1,y+7,a+3,y+8),fill=IVORY)
        for i in (y,y+stories-3):
            for j,c in enumerate([rim,sand,GOLD,deep]):
                d.line((u-span-2,i+j,u+span+1,i+j),fill=c)
        for a in (u-span+1,u+span-4):
            d.rectangle((a,y+2,a+2,y+stories-1),fill=IVORY,outline=deep)
    d.rounded_rectangle((0,h-12,w-1,h-1),radius=6,fill="#34374a68")
    # The silhouette is carried by four ribs with an illuminated spine.
    d.line((u,3,u,84),fill=rim,width=5)
    d.line((u-1,3,u-1,84),fill=GOLD,width=2)
    for j in range(5):
        v=77+j*29
        width=(7,10,15,24,36)[j]
        flare=(10,15,24,36,56)[j]
        d.polygon([(u-width,v),(u+width,v),(u+flare,v+29),(u-flare,v+29)],fill=rays[j%4],outline=glass)
        for s in (-1,1):
            for k in range(3):
                d.line((u+s*(width//2),v+k*9,u+s*(width//2),v+k*9+5),fill=lights[j%4],width=2)
            bar(u+s*width,v,u-s*flare,v+29,3)
            bar(u+s*width,v,u+s*flare,v+29,6)
        d.line((u-width-2,v+2,u+width+2,v+2),fill=GOLD,width=2)
    for x in (-1,1):
        bar(u+x*9,44,u+x*7,80,4)
        d.line((u+x*2,14,u+x*9,43),fill=metal,width=3)
    for v,wid in [(17,6),(43,14),(51,17),(73,16)]:
        ring(v,wid,8)
    d.polygon([(u,2),(u-5,10),(u,14),(u+5,10)],fill=lights[1],outline=deep)
    ring(120,25,12)
    ring(140,39,24)
    for i in (-1,1):
        for offset in (0,24):
            bar(u+i*(23-offset//2),163,u+i*(57-offset),223,5)
        bar(u+i*24,176,u+i*57,199,3)
        bar(u+i*49,204,u+i*65,218,4)
        bar(u+i*39,165,u+i*44,199,3)
        d.line((u+i*39,167,u+i*44,196),fill=lights[2],width=2)
    ring(201,60,16)
    # Entrance court. Twin arcades, tower footings and a luminous lens.
    d.rectangle((6,246,201,297),fill=glass,outline=rim,width=2)
    for i in (-1,1):
        for dx in (46,63,80):
            a=u+i*dx
            d.rounded_rectangle((a-8,251,a+8,294),radius=8,fill=metal,outline=IVORY)
            for b in range(258,291,8):
                d.rectangle((a-6,b,a+6,b+6),fill=rays[(b+dx)%4],outline=rim)
                d.line((a-4,b+1,a-4,b+5),fill=lights[dx%4],width=2)
                d.line((a,b+1,a+3,b+1),fill=lights[2])
        for dx in (93,35):
            a=u+i*dx
            d.rectangle((a-4,244,a+4,297),fill=sand,outline=deep)
            d.line((a-2,244,a-2,297),fill=IVORY,width=2)
            d.rectangle((a-5,287,a+5,298),fill=metal,outline=rim)
            d.line((a-5,288,a+5,288),fill=GOLD)
        bar(u+i*56,212,u+i*95,243,8)
        bar(u+i*32,215,u+i*75,243,5)
        bar(u+i*41,220,u+i*31,238,3)
    ring(232,98,16)
    for radius,c in [(36,rim),(34,sand),(32,IVORY),(30,metal),(27,glass)]:
        d.ellipse((u-radius,280-radius,u+radius,280+radius),fill=c)
        d.rectangle((u-radius,280,u+radius,297),fill=c)
    for i in (-1,1):
        d.line((u+i*20,267,u+i*20,290),fill=teal,width=4)
        d.line((u+i*20,267,u+i*20,290),fill=lights[0],width=2)
        for dx in (22,58,75):
            d.ellipse((u+i*dx-3,236,u+i*dx+3,243),fill=lights[0],outline=deep)
    for r,c in [(18,rim),(16,GOLD),(14,deep),(13,IVORY),(11,metal)]:
        d.ellipse((u-r,250-r,u+r,250+r),fill=c)
    for i,pts in enumerate([[(0,-10),(7,-3),(0,0)],[(7,-3),(0,10),(0,0)],[(0,10),(-7,-3),(0,0)],[(-7,-3),(0,-10),(0,0)]]):
        d.polygon([(u+x,250+y)for x,y in pts],fill=lights[i])
    portal(d,u,h,ROOFS["slate"],True)
    d.line((u-5,282,u+5,282),fill=lights[0])
    return pic


def manor(theme):
    """A keep, a country house and a riverside club. Each wing has a
    complete separate roof and its own ground shadow."""
    wall,roof,facade,cover,total,h={
        "fort":("limestone","slate","ice","blue",176,148),
        "palace":("milk","teal","shell","aqua",240,166),
        "jouste":("lavender","slate","limestone","rust",176,138),
    }[theme]
    canvas=Image.new("RGBA",(total,h))
    d=ImageDraw.Draw(canvas)
    extent=(total-80)//2
    colors=ROOFS[roof]
    ink,shade,tile,light,rim=colors
    mid=total//2
    for left in [8,total-extent-8]:
        part=terrace(extent+4,h-47,wall,roof,1)
        # Replace the subsidiary entry with a lit gallery.
        ImageDraw.Draw(part).rectangle((extent//2-16,h-83,extent//2+20,h-50),
            fill=FACINGS[wall][0],outline=FACINGS[wall][2])
        for x in (extent//2-11,extent//2+6):window(part,x,h-73,9,15,True)
        canvas.alpha_composite(part,(left,h-10-part.height))
    main=terrace(96,h-23,facade,cover,2,None,None,False)
    canvas.alpha_composite(main,(mid-48,23))
    eave=h-83
    gable(canvas,mid,eave+8,23,ROOFS[cover],FACINGS[facade][0],24)
    badge(d,mid,eave-1,"clock" if theme=="fort" else "leaf" if theme=="palace" else "gym")
    portal(d,mid,h,ROOFS[cover],True)
    for x in (18,total-19):
        block,lo,low,dark,lit=FACINGS[wall]
        y0=64 if theme=="palace" else 56
        bottom=h-4
        d.rounded_rectangle((x-14,y0,x+14,bottom),radius=4,fill=lo,outline=ink)
        d.rectangle((x-10,y0,x+7,bottom-4),fill=block)
        d.rectangle((x+8,y0,x+12,bottom-4),fill=low)
        for a in range(bottom-8,y0+9,-24):
            d.rectangle((x-15,a,x+15,a+4),fill=lo,outline=dark)
            d.line((x-13,a+1,x+13,a+1),fill=lit)
            if a>y0+17:window(canvas,x-5,a-17,10,13,False,theme=="palace")
        for j in range(10,y0+1):
            rad=round(2+((j-10)/(y0-10))**1.5*16)
            d.line((x-rad,j,x+rad,j),fill=ink)
            d.line((x-rad+1,j,x+rad-1,j),fill=shade if (y0-j)%5==0 else tile)
            d.line((x+rad//3,j,x+rad-1,j),fill=shade)
            d.point((x-rad//2,j),fill=light)
        d.rectangle((x-18,y0,x+18,y0+5),fill=tile,outline=ink)
        d.line((x-16,y0+1,x+15,y0+1),fill=light)
        d.line((x,2,x,11),fill=ink,width=2)
        d.polygon([(x+2,2),(x+13,5),(x+2,8)],fill="#cd554e",outline="#77364a")
        d.ellipse((x-2,9,x+2,13),fill=GOLD,outline=ink)
    return canvas


def orchard():
    """At field scale the fruit, buds and first seed must read separately."""
    for mode in ("pip","bush","blossoms","mulch"):
        out=Image.new("RGBA",(16,22))
        d=ImageDraw.Draw(out)
        for i,c in enumerate(("#533e47","#806255","#ad7453","#dfaa6c")):
            d.ellipse((min(3,i),11+i,15-min(3,i),21-i),fill=c)
        d.line((3,16,6,14,9,14,12,16),fill="#fed680")
        for pt in ((3,17),(8,18),(12,16),(7,13),(4,15)):d.point(pt,fill="#865844")
        if mode=="pip":
            d.ellipse((5,12,9,16),fill="#fff496",outline="#794932")
            d.point((7,13),fill="#fffde7")
        elif mode=="mulch":
            for a,b in ((4,15),(10,14),(7,16)):
                d.line((a,b,a+2,b-1),fill="#775133",width=2)
                d.point((a+1,b-1),fill="#ffe086")
        else:
            d.rectangle((6,8,9,16),fill="#553d45")
            d.line((7,6,7,15),fill="#c38e45")
            for a,b in ((7,10),(4,9),(11,9),(5,6),(10,6),(8,4)):
                d.ellipse((a-4,b-3,a+4,b+3),fill="#214851")
                d.ellipse((a-3,b-2,a+3,b+1),fill="#418248")
                d.line((a-3,b-1,a-1,b-2,a+1,b-2),fill="#abd852",width=2)
                d.point((a-1,b-2),fill="#f5ec75")
            if mode=="blossoms":
                for a,b in ((4,6),(7,10),(11,6),(8,3)):
                    d.ellipse((a-2,b-2,a+2,b+2),fill="#f7c6af",outline="#c46879")
                    d.line((a,b-1,a,b+1),fill="#fff0d7")
                    d.line((a-1,b,a+1,b),fill="#fff0d7")
                    d.point((a,b),fill="#fd9134")
        out.save(FOLDER.parents[1]/"emerald"/"field"/("field_berry_"+mode+".png"))


def rampart(d,x,y,w,h,theme):
    """Rounded keep with staggered masonry and limestone parapets."""
    base,dusk,shade,ink,shine=FACINGS[theme]
    d.rectangle((x-w,y+4,x+w,y+h-4),fill=base,outline=EDGE)
    for j in range(h):
        n=min(j,h-1-j)
        inset=max(0,5-n)*2
        u=x-w+inset;v=x+w-inset
        d.line((u,y+j,v,y+j),fill=base)
        d.line((u,y+j,u+4,y+j),fill=dusk)
        d.line((u+5,y+j,u+8,y+j),fill=shine)
        d.line((v-7,y+j,v,y+j),fill=shade)
        d.line((v-13,y+j,v-8,y+j),fill=dusk)
        d.point((u,y+j),fill=EDGE)
        d.point((v,y+j),fill=EDGE)
        if j%6==0:
            d.line((u+1,y+j,v-2,y+j),fill=dusk)
            for i in range(u+11+(j//6%2)*6,v-10,13):
                d.line((i,y+j,i,y+j+min(5,h-j-1)),fill=dusk)
    for a in (y+1,y+h-8):
        d.rounded_rectangle((x-w-2,a,x+w+2,a+6),radius=2,fill=shade,outline=ink)
        d.line((x-w,a+1,x+w,a+1),fill=shine,width=2)
        d.line((x-w,a+3,x+w,a+3),fill=base)
    for i in range(x-w+4,x+w-1,8):
        d.rectangle((i-3,y-4,i+2,y+1),fill=dusk,outline=ink)
        d.line((i-2,y-3,i+1,y-3),fill=shine)


def keep():
    pic=Image.new("RGBA",(176,187))
    d=ImageDraw.Draw(pic)
    d.ellipse((1,152,174,186),fill="#2536445c")
    for x in (37,139):
        rampart(d,x,68,22,101,"limestone")
        hip(pic,x-25,41,x+25,70,ROOFS["slate"])
        for y in (77,103,128):
            window(pic,x-5,y,11,14)
        d.line((x,43,x,24),fill=EDGE,width=2)
        d.polygon([(x,25),(x+15,27),(x+10,30),(x+15,35),(x,32)],fill="#59b8bb",outline=EDGE)
        d.line((x+2,28,x+8,29),fill=IVORY,width=2)
        d.ellipse((x-2,21,x+2,25),fill=GOLD,outline=EDGE)
    rampart(d,88,30,41,116,"limestone")
    for i in range(26):
        for x in [88+i,88-i]:d.line((x,32-i//6,x,33),fill="#ae8f6d")
    for y in (42,75):
        for x in (63,88,113):
            d.rounded_rectangle((x-6,y-2,x+6,y+17),5,fill="#856c5e",outline=EDGE)
            d.arc((x-5,y-1,x+5,y+10),178,364,fill="#ffefb7",width=2)
            window(pic,x-4,y+4,9,12)
        balustrade(d,56,y+18,64)
    for y in (29,101):
        rampart(d,88,y,45,16,"limestone")
    rampart(d,88,10,32,23,"milk")
    balustrade(d,54,26,68)
    for x in (64,88,112):
        d.line((x,23,x,3),fill=EDGE,width=3)
        d.line((x-1,22,x-1,3),fill="#ce9666")
        d.ellipse((x-3,1,x+3,7),fill=GOLD,outline=EDGE)
        d.ellipse((x-2,2,x+1,4),fill=IVORY)
    for x in (34,142):
        rampart(d,x,112,28,65,"milk")
        hip(pic,x-30,94,x+30,116,ROOFS["teal"])
        for u in (x-13,x+5):
            window(pic,u,134,10,14)
        balustrade(d,x-21,154,42)
    rampart(d,88,114,38,69,"milk")
    hip(pic,49,99,127,122,ROOFS["slate"])
    for u in (61,115):
        d.rectangle((u-7,135,u+7,170),fill="#85596b",outline=EDGE)
        d.rectangle((u-5,136,u+5,166),fill="#478d9f",outline="#fff0ac")
        d.polygon([(u-3,145),(u,141),(u+3,145),(u,151)],fill="#ffe599")
    d.rounded_rectangle((70,139,106,184),radius=14,fill="#7e7168",outline=EDGE,width=2)
    d.arc((71,141,105,172),180,360,fill=IVORY,width=3)
    portal(d,88,185,ROOFS["teal"],True)
    badge(d,88,131,"ore")
    return pic


def precinct(key,shape):
    """Sightline over the front gardens matters more than the trim on
    the ground floor. Give each hall a different roof silhouette."""
    import math
    w,h,wall,roof,*_=shape
    pic=terrace(*shape)
    d=ImageDraw.Draw(pic)
    mid=w//2
    ink,lo,tile,hi,lit=colors=ROOFS[roof]
    def vine(x,v,n):
        for i in range(n):
            a=x+round(3*math.sin(i));b=v+i*4
            d.ellipse((a-4,b-5,a+4,b+3),fill="#426242",outline="#47534b")
            d.ellipse((a-3,b-5,a+1,b-2),fill="#8bb850")
            d.line((a,b+1,a+3,b-2),fill="#69933b",width=2)
            if i%4==0:d.ellipse((a-3,b-1,a,b+2),fill="#efaf93",outline="#b06562")
    def dome(u,v,width,height,glazed=False):
        for j in range(height):
            span=max(1,round(width*math.sqrt(1-((height-j)/height)**2)))
            line=v-height+j
            d.line((u-span,line,u+span,line),fill=ink if j<2 else tile)
            if j>=2:
                d.line((u-span+2,line,u+span-2,line),fill=hi if j<height//4 else tile if j%6 else lo)
                d.line((u+span*2//3,line,u+span-1,line),fill=lo)
                for i in range(-3,4):
                    x=u+round(span*i*.30)
                    if glazed:d.line((x+2,line,x+min(3,span//6),line),fill="#94cfb8")
                    d.point((x-1,line),fill=ink)
                    d.point((x,line),fill=lit if glazed else hi)
        d.rounded_rectangle((u-width,v-1,u+width,v+4),radius=2,fill=lo,outline=EDGE)
        d.line((u-width+2,v,u+width-2,v),fill=IVORY)
        d.ellipse((u-4,v-height-4,u+4,v-height+4),fill=GOLD,outline=EDGE)
    if key=="rink":
        d.rectangle((0,0,w-1,53),fill=(0,0,0,0))
        for a,k in enumerate([ink,lo,tile,IVORY,hi,lo,tile]):
            j=a+1
            d.rounded_rectangle((1+j,10+j,w-2-j,56-j),radius=22-j,fill=k)
        for y in (17,20):
            d.rounded_rectangle((9+y-17,y,134-y+17,66-y),radius=13,outline=lit)
        d.rounded_rectangle((29,21,114,42),radius=10,fill=ink,outline=IVORY,width=2)
        d.rounded_rectangle((31,23,112,40),radius=8,fill="#6094ad")
        for x in range(38,110,6):
            d.line((x,26,x+4,36),fill=hi,width=2)
        for x in (12,124):
            d.line((x,29,x,4),fill=EDGE,width=2)
            d.polygon([(x,4),(x+12,5),(x+9,8),(x+14,12),(x,12)],fill="#db6653",outline=EDGE)
            d.line((x+1,6,x+6,6),fill=IVORY)
        d.rounded_rectangle((13,45,130,56),radius=4,fill=lo,outline=EDGE)
        for i in range(18,124,10):d.line((i,47,i+4,50,i,53),fill=IVORY,width=2)
        badge(d,mid,47,"gym")
    if key=="treetop":
        d.rectangle((0,0,w-1,60),fill=(0,0,0,0))
        hip(pic,1,42,w-2,57,colors)
        dome(mid,55,48,49,True)
        gable(pic,mid,61,24,ROOFS["rust"],height=17)
        badge(d,mid,65,"gym")
        for s in (-1,1):
            for n in range(4):vine(mid+s*(46+n*7),54,8-n)
            vine(mid+s*60,100,7)
    if key=="fairy":
        for x in (21,122):
            rampart(d,x,40,16,71,"lavender")
            for y in (49,78):window(pic,x-5,y,10,14,flowers=True)
            for j in range(32):
                delta=int(20*(j/32)**1.45)+1
                d.line((x-delta,11+j,x+delta,11+j),fill=tile if j%6 else lo)
                d.point((x-delta,11+j),fill=ink)
                d.line((x-delta//2,11+j,x-delta//2+1,11+j),fill=hi)
                d.point((x+delta,11+j),fill=EDGE)
            d.ellipse((x-3,6,x+3,12),fill=GOLD,outline=ink)
            d.line((x-19,42,x+19,42),fill=IVORY,width=2)
            vine(x+6,94,7)
        gable(pic,mid,47,25,colors,wall="#f8d3cb",height=32)
        badge(d,mid,39,"gym")
    if key=="clockface":
        d.rectangle((0,0,w-1,38),fill=(0,0,0,0))
        hip(pic,1,26,w-2,42,colors)
        rampart(d,mid,35,35,66,"ink")
        dome(mid,41,39,35)
        for radius,color in ((25,ink),(23,GOLD),(21,"#625561"),(20,"#445278")):
            d.ellipse((mid-radius,68-radius,mid+radius,68+radius),fill=color,outline=EDGE)
        for i in range(12):
            a=i*math.tau/12
            x=mid+round(math.cos(a)*15);y=68+round(math.sin(a)*15)
            d.rectangle((x-1,y-1,x+1,y+1),fill=IVORY)
        d.line((mid,51,mid,68,mid+9,64),fill=GOLD,width=2)
        badge(d,mid,98,"gym")
    if key=="flake":
        gable(pic,mid,77,53,colors,wall="#e2c7a0",height=67)
        for a in (-1,1):
            d.line((mid-1,4,mid+a*54,71),fill="#e8f7ff",width=5)
            d.line((mid,10,mid+a*52,76),fill="#a0bfd3",width=3)
            for j in range(5,51,5):
                y=8+round(j*1.25)
                d.line((mid+a*j,y,mid+a*j,y+3+j%4),fill="#dafbff",width=2)
            window(pic,mid+22*a-5,57,10,14,shutter=True)
        window(pic,mid-6,37,12,19)
        badge(d,mid,75,"gym")
    return pic


def autumn_gym():
    """An inhabited old tree. Two clock balconies on the boughs;
    the stepped opening between the buttress roots is the only entrance."""
    from .urban import hollow_oak,lamp
    import math
    im=hollow_oak((("#66374a","#a64a45","#d56638","#ea9141","#ffcc6e"),
                   ("#903e4a","#bd5d45","#e88f48","#f2ae47","#ffe981"),
                   ("#73354c","#a4454a","#c44c47","#dd704b","#ffa567")))
    d=ImageDraw.Draw(im)
    for x,y in [(61,111),(179,122),(120,82)]:
        w=19 if x==120 else 16
        d.rectangle((x-w,y-21,x+w,y+2),fill="#dfae79",outline="#5a364d",width=2)
        for i in range(4):
            d.line((x-w+1,y-i*5,x+w-1,y-i*5),fill="#b97555")
        gable(im,x,y-18,w+6,ROOFS["teal"],height=23)
        if x!=120:
            window(im,x-6,y-18,12,16,shutter=True,flowers=True)
        else:
            for r,color in [(16,"#7f4946"),(14,GOLD),(12,"#47707a"),(10,"#fff4d9")]:
                d.ellipse((x-r,y-14-r,x+r,y-14+r),fill=color,outline=EDGE)
            for i in range(8):
                a=i*math.pi/4
                u=x+round(8*math.cos(a));v=y-14+round(8*math.sin(a))
                d.rectangle((u,v,u+1,v+1),fill="#7f4946")
            d.line((x-5,y-17,x,y-14,x+3,y-20),fill="#66404d",width=2)
        for j in [-1,1]:
            d.line((x+j*(w-5),y+1,x+j*(w-11),y+11),fill="#7a4039",width=4)
        balustrade(d,x-w-2,y+4,w*2+4)
    for sign in (-1,1):
        for k in range(3):
            x=120+sign*(35+13*k);y=140+2*k
            d.line((x,y-11,x,y),fill="#af6350")
            d.ellipse((x-2,y,x+3,y+6),fill="#f8bac1",outline=EDGE)
            d.line((x,y+1,x,y+4),fill="#f7e8be")
        lamp(d,120+sign*40,171)
    gable(im,120,173,22,ROOFS["teal"],height=23)
    badge(d,120,162,"gym")
    return im



def plant():
    from .foundry import workshop
    im=Image.new("RGBA",(208,144))
    d=ImageDraw.Draw(im)
    ink="#3a354d"
    for x in (20,38,166,184):
        d.rectangle((x-5,6,x+6,80),fill="#944653",outline=ink)
        d.line((x-2,6,x-2,72),fill="#d46853",width=4)
        for y in (6,27,48):
            d.rectangle((x-6,y,x+6,y+9),fill="#d4c4b7",outline=ink)
            d.line((x-3,y+1,x-3,y+8),fill="#fff4ce",width=3)
        d.rectangle((x-7,3,x+7,7),fill="#635564",outline=ink)
    for col in (0,8):
        workshop(im,col,3,5,6,1)
    workshop(im,4,2,5,7,0)
    d.rectangle((79,107,129,142),fill="#697083",outline=ink)
    d.rectangle((86,106,122,142),fill="#b4af97",outline=ink)
    d.rectangle((90,114,118,142),fill="#38344b",outline="#6a5360")
    d.rectangle((92,115,116,126),fill="#528195",outline=ink)
    d.line((94,116,111,116),fill="#a2dcda",width=2)
    d.line((104,115,104,142),fill=ink,width=2)
    d.rectangle((88,140,120,143),fill="#c8c5ac",outline=ink)
    for x in [81,125]:d.rectangle((x,115,x+2,120),fill="#ffe994")
    globe(d,104,66,31)
    return im


def globe(d,x,y,r):
    ink="#3c364d"
    for radius,red,white in [(r,ink,ink),(r-2,"#9f4552","#8c8d96"),(r-5,"#d65447","#dfdeca")]:
        d.pieslice((x-radius,y-radius,x+radius,y+radius),180,360,fill=red)
        d.pieslice((x-radius,y-radius,x+radius,y+radius),0,180,fill=white)
    d.arc((x-r+7,y-r+7,x+r-7,y+r-7),206,289,fill="#ff9670",width=5)
    d.ellipse((x-r//2-2,y-r//2-1,x-r//2+4,y-r//2+4),fill="#fff2cd")
    d.line((x-r+1,y,x+r-1,y),fill=ink,width=4)
    for a,c in [(9,ink),(7,"#c6c6b5"),(5,"#686173"),(4,"#fff8d3")]:
        d.ellipse((x-a,y-a,x+a,y+a),fill=c)


def mill():
    """Round timber grain mill. Rotating sails are drawn above the eaves
    in game space, independently from the collision at the ground door."""
    im=Image.new("RGBA",(112,147))
    d=ImageDraw.Draw(im)
    ink="#443544"
    # The first two floors widen towards the stone footing.
    d.ellipse((0,132,111,146),fill="#302c4357")
    for y in range(39,144):
        spread=(y-39)//5
        q=25+spread
        d.line((56-q,y,56+q,y),fill=ink)
        for dx,c in [(-q+2,"#906256"),(-q+6,"#d6a979"),(-q+10,"#f1d199"),
                     (-q+13,"#ffeab6"),(9+spread//2,"#f4d698"),(q-11,"#dfab72"),(q-6,"#a4765d")]:
            d.line((56+dx,y,56+q-2,y),fill=c)
    for side in [-1,1]:
        u=56+side*21
        a=56+side*37
        d.line((u,44,a,142),fill=ink,width=6)
        d.line((u,44,a,142),fill="#af6740",width=3)
        d.line((u,45,56,70,u+side*9,93),fill="#9d5940",width=3)
        d.line((56,112,a,139),fill="#a46546",width=3)
        d.line((56,138,a-side*6,109),fill="#a46546",width=3)
        window(im,51+side*23,117,11,13,shutter=True)
        window(im,52+side*13,75,9,12)
    for y,w in [(139,46),(103,41),(97,50),(69,34)]:
        d.rectangle((56-w,y,56+w,y+5),fill=ink)
        d.rectangle((57-w,y+1,55+w,y+3),fill="#955541")
        d.line((57-w,y+1,55+w,y+1),fill="#e29a59")
    for x in range(7,109,7):
        d.rectangle((x,89,x+3,98),fill=ink)
        d.line((x+1,90,x+1,96),fill="#e6a264")
    d.rectangle((5,87,107,90),fill=ink)
    d.line((6,88,106,88),fill="#ffd887")
    portal(d,56,146,ROOFS["rust"],True)
    d.line((56,3,56,17),fill=ink,width=2)
    d.polygon([(56,2),(69,5),(56,8)],fill="#da6042",outline=ink)
    for i in range(6):
        w=6+6*i
        y=10+i*6
        d.polygon([(56-w+4,y),(56+w-4,y),(56+w,y+7),(56-w,y+7)],fill="#a23e3a",outline="#633441")
        d.line((58-w,y+5,56+w-2,y+5),fill="#df6944",width=2)
        d.line((60-w,y+4,56-w//3,y+4),fill="#ffa758",width=2)
    d.rectangle((17,47,95,51),fill=ink)
    d.line((18,48,94,48),fill="#df8b57",width=2)
    d.ellipse((48,49,64,65),fill="#ad6040",outline=ink,width=2)
    return im



def coronation():
    """Six turrets around a ribbed glass roof. The west and east
    galleries recede by a storey. Only the rose porch gives access."""
    from math import sin,cos,pi
    hall=Image.new("RGBA",(304,203))
    d=ImageDraw.Draw(hall)
    wall,shade,low,ink,bright=FACINGS["limestone"]
    dark,purple,lapis,sky,glow=ROOFS["blue"]
    gilt="#ba7444"
    def moulding(l,r,y):
        d.rectangle((l,y,r,y+5),fill=shade,outline=ink)
        d.line((l+1,y+1,r-1,y+1),fill=bright)
        d.line((l+2,y+4,r-1,y+4),fill=low)
        for u in range(l+4,r-2,6):
            d.line((u,y+2,u,y+4),fill=ink)
            d.line((u-1,y+2,u-1,y+3),fill=bright)
    def cornice(l,r,y):
        d.rectangle((l,y,r,y+5),fill=gilt,outline=dark)
        d.rectangle((l+1,y+1,r-1,y+3),fill=GOLD)
        d.line((l+1,y+1,r-1,y+1),fill=IVORY)
    def tower(x,top,bottom,span,scarlet):
        point=top-span*3
        roof=ROOFS["slate"] if scarlet else ROOFS["blue"]
        l=x-span;r=x+span
        d.rectangle((l,top,r,bottom),fill=ink)
        for a,b,c in [(1,span*2-1,low),(2,span+5,shade),(3,span+3,wall),
                       (5,6,bright),(span*2-3,span*2-2,ink)]:
            d.rectangle((l+a,top+1,l+b,bottom-3),fill=c)
        for j in range(bottom-5,top+5,-27):
            moulding(l-2,r+2,j)
            if j>=top+24:
                window(hall,x-4,j-21,9,18,True)
                d.arc((x-6,j-23,x+6,j-12),180,360,fill=low,width=2)
        for j in range(point,top+1):
            a=int(span*((j-point)/(top-point))**1.45)+3
            d.line((x-a,j,x+a,j),fill=roof[0])
            if j%5:d.line((x-a+1,j,x+a-1,j),fill=roof[2])
            d.line((x+a//4,j,x+a-1,j),fill=roof[1])
            d.point((x-a//2,j),fill=roof[4])
            d.point((x-a//2+1,j),fill=roof[3])
            if j%10==4 and a>7:d.line((x-2,j-3,x+1,j),fill=roof[1])
        cornice(l-4,r+4,top-2)
        d.line((x,point-13,x,point+1),fill=dark,width=2)
        d.polygon([(x+1,point-12),(x+16,point-10),(x+10,point-7),(x+15,point-4),(x+1,point-5)],
                  fill="#cf5657" if scarlet else "#77b49d",outline=dark)
        d.line((x+2,point-11,x+9,point-10),fill=GOLD)
        d.ellipse((x-3,point-3,x+3,point+3),fill=GOLD,outline=ink)
    # The wings have no false ground-level entries.
    for x in (89,215):tower(x,79,162,14,True)
    for a in (11,177):
        b=a+116
        d.rectangle((a,118,b,188),fill=wall,outline=ink)
        for y in (128,154,179):
            moulding(a-2,b+2,y)
            if y==128:continue
            for u in range(a+4,b-6,14):
                window(hall,u,y-19,9,17,y==179)
                d.arc((u-3,y-21,u+11,y-9),180,360,fill=low)
        for i in range(33):
            width=(i+5)//2
            y=i+91
            d.line((a+17-width,y,b-18+width,y),fill=dark,width=2)
            d.line((a+20-width,y,b-21+width,y),fill=[purple,lapis,lapis,sky][i%4])
            for u in range(a+29,b-21,17):d.line((u,y,u+1,y),fill=purple)
        cornice(a-1,b,122)
        for x in (a+19,a+50,a+81):
            gable(hall,x,122,9,ROOFS["slate"],wall,14)
            window(hall,x-3,114,7,8,False)
    for x in (20,284):tower(x,116,193,14,False)
    # Ribbed glazed dome with a lantern above the rose window.
    for y in range(28,89):
        r=int(60*(1-((88-y)/65)**2)**.5)
        d.line((151-r,y,153+r,y),fill=dark)
        for i in range(-4,4):
            a=152+round(r*sin(i*pi/8))
            b=152+round(r*sin((i+1)*pi/8))
            d.line((a,y,b-1,y),fill=("#37547a","#527e9e","#70b8c4","#659dbf","#4f8dae","#457ca1","#396592","#374e79")[i+4])
            if b-a>=4:d.line((a+1,y,a+3,y),fill=sky if i>0 else "#a1e4d5")
            if y%10==6:d.line((a,y,b,y),fill=purple)
            d.point((a,y),fill=gilt)
            if b-a>=3:d.point((a+1,y),fill=GOLD)
    d.rectangle((142,18,162,33),fill=shade,outline=ink)
    for i in (144,150,156):window(hall,i,20,5,11,True)
    d.polygon([(140,18),(152,6),(164,18)],fill=sky,outline=dark)
    cornice(139,165,15)
    d.line((152,1,152,10),fill=gilt,width=3)
    d.ellipse((149,2,155,8),fill=GOLD,outline=dark)
    d.rectangle((102,87,202,199),fill=wall,outline=ink)
    moulding(100,204,194)
    cornice(98,206,85)
    for a in (108,179):
        for j in range(2):window(hall,a+9*j,101,8,39,True)
        for j in range(2):window(hall,a+9*j,156,8,30,True)
    moulding(100,204,143)
    for x in (96,208):tower(x,99,199,16,True)
    for i in range(2):
        x=127+50*i
        d.rectangle((x-8,135,x+8,200),fill=shade,outline=ink)
        d.rectangle((x-6,137,x+3,199),fill=wall)
        for j in (-5,-1,3):d.line((x+j,139,x+j,197),fill=bright,width=2)
        for y in (139,191,196):moulding(x-10,x+10,y)
    gable(hall,152,149,43,ROOFS["slate"],wall,47)
    for r,c in ((22,ink),(21,low),(19,bright),(18,gilt),(17,dark)):
        d.ellipse((152-r,125-r,152+r,125+r),fill=c)
    for j in range(12):
        a=pi*j/6
        points=[(round(152+r*cos(a+t)),round(125+r*sin(a+t))) for r,t in [(5,0),(11,-.21),(16,0),(11,.21)]]
        d.polygon(points,fill=["#7adcd8","#99abed","#ed8f98","#ffd177"][j%4],outline=GOLD)
    d.ellipse((147,120,157,130),fill=GOLD,outline=gilt)
    d.arc((134,150,170,184),180,360,fill=ink,width=4)
    d.arc((135,152,169,182),180,360,fill=GOLD,width=3)
    d.rounded_rectangle((137,156,167,201),radius=12,fill=purple,outline=dark)
    portal(d,152,203,ROOFS["slate"],True)
    d.polygon([(152,155),(157,161),(152,167),(147,161)],fill=GOLD,outline=IVORY)
    return hall



def passage(wall,roof):
    """Walk-through arch with squared stone surrounds and a lit vault.
    A paving run in place of a pair of door leaves signals an open court."""
    pic=terrace(80,101,wall,roof)
    d=ImageDraw.Draw(pic)
    main,base,low,shade,edge=FACINGS[wall]
    for i,color in enumerate([shade,edge,base,low,"#333447","#24263a"]):
        d.rounded_rectangle((24+i,66+i,56-i,100+i),14-i,fill=color)
        d.rectangle((24+i,82,56-i,99),fill=color)
    d.rectangle((37,65,43,71),fill=edge,outline=shade)
    for l in (24,52):
        for v in range(82,99,5):
            d.line((l,v,l+4,v),fill=shade)
        d.rectangle((l-1,97,l+5,99),fill=base,outline=shade)
    d.polygon([(30,90),(49,90),(51,100),(29,100)],fill="#84777b")
    d.line((29,96,51,96),fill="#b6a395")
    d.line((30,93,50,93),fill="#a69791")
    d.line((40,93,40,95),fill=shade)
    for x in (19,61):
        d.rectangle((x-2,79,x+2,87),fill=EDGE)
        d.rectangle((x-1,81,x+1,85),fill=GOLD)
        d.line((x,82,x,84),fill=IVORY)
    d.line((36,89,40,85,44,89),fill="#ffe4a0",width=2)
    return pic
