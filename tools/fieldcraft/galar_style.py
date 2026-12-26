"""Street clothing, changing stalls and local hair salons."""
from .country_rooms import house,screen,bundle,warm
from .galar_rooms import interior
from .habitation import INK,WOOD,PALE,GOLD,clock,register,wood
from .shops import DENIM,JADE,BAMBOO,COIN,RUBY,PEARL,PLUM
from .maisons import mirror


def booth(d,x,y,theme):
    u=x*16+8;v=y*16+10
    dark,mid,lit=theme[1:4]
    d.rectangle((u-21,v-35,u+21,v+2),dark,INK)
    d.rectangle((u-19,v-30,u+19,v+1),INK)
    d.polygon(((u-14,v-6),(u+14,v-6),(u+18,v),(u-18,v)),fill=lit)
    for side in [-1,1]:
        for j in range(4):
            a=side*(3+4*j)
            d.rectangle((u+min(a,a+side*4),v-30,u+max(a,a+side*4),v-6+j%2),mid)
            d.line((u+a,v-27,u+a,v-7+j%2),lit)
        d.rectangle((u-23,v-35,u+23,v-30),lit,INK)
        d.line((u-21,v-34,u+21,v-34),PALE)
        a=u+side*21
        d.rectangle((a-2,v-29,a+2,v+3),WOOD,INK)
        d.point((a,v-18),GOLD)


def clothing(d,x,y,colors):
    u=x*16+8;v=y*16
    d.ellipse((u-29,v+9,u+29,v+14),"#866758")
    d.line((u-29,v+11,u-29,v-15,u+29,v-15,u+29,v+11),INK,3)
    d.line((u-29,v-15,u+29,v-15),GOLD,2)
    for i,color in enumerate(colors):
        a=u-17+17*i
        d.line((a,v-14,a,v-10),INK)
        d.polygon(((a-2,v-10),(a-8,v-6),(a-6,v),(a-5,v-2),(a-6,v+9),(a+6,v+9),
                   (a+5,v-2),(a+6,v),(a+8,v-6),(a+2,v-10)),color,INK)
        d.line((a-2,v-9,a,v-6,a+2,v-9),PALE)
        d.line((a-4,v+6,a+4,v+6),GOLD if i==2 else PALE)
        if i==0:
            for j in (1,4):d.line((a-4,v+j,a+4,v+j),PALE)
        if i==2:d.line((a,v-5,a,v+5),INK)


def checkout(r,x,y,n=4):
    r.block(x-1,y,x+n-2,y,counter=True)
    r.paint(register,x-1,y,n,"till",r.theme)
    r.p.points((x,y+1))


def clothes(p,theme,door,till,fit,display,mirrors,colors,floor="plank"):
    r=house(p,None,door,theme,[(2,2),(8,2),(p.w-5,2)],floor)
    p.people((till[0],till[1]-1),fit)
    p.npcs[1]["gfx"]="galar_fitting_mark"
    checkout(r,*till)
    x,y=fit
    r.mat((x-1,y+1,x+1,y+2),1,theme)
    r.block(x-1,y-1,x+1,y-1)
    r.block(x-1,y,x-1,y)
    r.block(x+1,y,x+1,y)
    r.paint(booth,x,y,theme)
    p.points((x,y+1),(10,6))
    for x,y in mirrors:
        r.block(x,max(3,y-1),x,y)
        r.paint(mirror,x,y)
        r.read(x,y,"照照镜子，看看衣服合不合身。",galar_closet=True)
    for i,(x,y) in enumerate(display):
        r.block(x-2,y,x+2,y)
        r.paint(clothing,x,y,colors[i:]+colors[:i])
        r.read(x,y,"三款上装都有试穿图。在收银台挑选，买过的款式可以去试衣间更换。")
    return r


@interior("galar_wedgehurst_boutique_room",19,14)
def wool(p):
    r=clothes(p,JADE,8,(14,6),(4,4),[(5,9)],[(8,3)],["#345678","#598861","#c18150"])
    bundle(r,12,3,["#598861","#c18150","#345678"])
    r.couch(12,10,4)
    r.plants((1,3),(17,4),(10,8),(2,11),kind=2)
    p.visitor(15,9,"等妹妹的女孩","lass","橙色那件帽子够大，淋雨的时候很管用。","left")


@interior("galar_motostoke_boutique_room",22,16)
def sport(p):
    r=clothes(p,RUBY,10,(5,6),(16,4),[(5,10),(15,10)],[(12,4),(19,11)],
              ["#486c89","#ae5158","#c18150"],"teak")
    bundle(r,3,3,["#486c89","#ae5158","#c18150"])
    r.wares(7,3,2,"seals")
    r.couch(3,13,4)
    r.couch(15,13,3)
    r.plants((1,6),(9,9),(19,4),(13,7))
    p.visitor(8,11,"棒球迷","youngster","选好颜色再穿去比赛，一眼就能从观众席里认出队友。","left")


@interior("galar_hammerlocke_boutique_room",23,15)
def teams(p):
    r=clothes(p,PLUM,10,(11,5),(4,4),[(5,9),(17,9)],[(7,4),(15,4)],
              ["#7596ad","#628d58","#bd6551"],"limestone")
    bundle(r,17,4,["#7596ad","#628d58","#bd6551"])
    r.plants((1,3),(20,6),(8,11),(13,11),kind=2)
    r.couch(3,12,4)
    r.couch(16,12,4)
    p.visitor(15,7,"应援团员","pokefan_m","让上衣配上队伍的颜色，看比赛就更起劲了。","right")


@interior("galar_circhester_boutique_room",22,15)
def coats(p):
    r=clothes(p,COIN,11,(15,7),(12,4),[(5,6),(6,11)],[(9,4),(18,10)],
              ["#ac8468","#62616a","#777488"],"teak")
    warm(r,4)
    r.plants((1,3),(2,9),(20,5),(14,11))
    bundle(r,16,3,["#ac8468","#62616a","#777488"])
    r.couch(15,12,4)
    p.visitor(8,7,"滑雪客","picnicker","壁炉边可真暖和。下回真该穿件厚点的外套。","left")


@interior("galar_wyndon_boutique_room",26,16)
def racing(p):
    r=clothes(p,DENIM,12,(19,6),(4,4),[(6,9),(17,10),(12,4)],[(8,4),(22,10)],
              ["#c8ac60","#b77867","#bb8096"],"promenade")
    r.mat((9,7,13,10),2,COIN)
    bundle(r,17,3,["#c8ac60","#b77867","#bb8096"])
    r.couch(10,9,3)
    r.couch(18,13,4)
    r.plants((1,4),(6,12),(23,5),(15,12),kind=2)
    p.visitor(4,11,"机车手","cooltrainer_m","赶在比赛前把外套洗好了。我可不想满身油味地上看台。","up")
    p.visitor(12,8,"时装编辑","beauty","今年流行的淡紫色，和舞姿镇的灯光很像。","right")


def bottle_row(d,x,y,n):
    for i in range(n*2):
        a=x*16+4+i*8;v=y*16+5
        c=("#7cc7cd","#bf6993","#d9cd98","#97b368")[i%4]
        d.rounded_rectangle((a-3,v-9,a+3,v+1),2,c,INK)
        d.rectangle((a-2,v-11,a+2,v-9),GOLD,INK)
        d.line((a-1,v-7,a-1,v-3),PALE)
        d.line((a-2,v-3,a+2,v-3),PALE,width=2)


def chair(d,x,y,tone):
    a=x*16+8;v=y*16
    d.ellipse((a-10,v+4,a+10,v+14),"#797985",INK)
    d.rectangle((a-2,v-7,a+2,v+9),"#c5d0db",INK)
    d.rounded_rectangle((a-10,v-8,a+10,v+4),3,tone[2],INK)
    for dx in (-11,8):
        d.rectangle((a+dx,v-9,a+dx+3,v+3),tone[1],INK)
        d.line((a+dx+1,v-8,a+dx+1,v+1),GOLD)
    d.rounded_rectangle((a-9,v-13,a+9,v-2),2,tone[2],INK)
    d.line((a-7,v-11,a+7,v-11),tone[3],2)
    d.rounded_rectangle((a-6,v-16,a+6,v-12),1,tone[1],INK)


def basin(d,x,y):
    u=x*16+8;v=y*16
    d.rectangle((u-9,v-5,u+9,v+13),"#6198a6",INK)
    d.ellipse((u-14,v-9,u+14,v+9),"#ece6cb",INK)
    d.ellipse((u-10,v-6,u+10,v+5),"#739eb7",INK)
    d.line((u-8,v-5,u-8,v-14,u,v-14,u,v-10),INK,4)
    d.line((u-8,v-5,u-8,v-14,u,v-14,u,v-10),PALE,2)
    d.line((u-3,v+8,u+3,v+8),INK,3)


def salon(p,theme,door,people,mirrors,basins,floor):
    r=house(p,None,door,theme,[(2,2),(p.w-6,3)],floor)
    p.people(*people)
    p.npcs[1]["gfx"]="beauty"
    p.points((10,6))
    for x in mirrors:
        r.block(x,3,x+2,3)
        r.paint(register,x,3,3,"desk",r.theme)
        r.paint(mirror,x+1,3)
        r.paint(bottle_row,x,3,1)
        r.block(x+1,5,x+1,5)
        r.paint(chair,x+1,5,r.theme)
        r.read(x+1,5,"镜台旁放着发色样本。",styling=True)
    for x,y in basins:
        r.block(x,y,x,y)
        r.paint(basin,x,y)
        r.read(x,y,"洗发池边叠着干净的毛巾，闻起来有淡淡的青草香。")
    return r


def lotions(r,x,y,n):
    r.desk(x,y,n,1,service=False)
    r.paint(bottle_row,x,y,n)


@interior("galar_motostoke_salon_room",20,14)
def copper(p):
    r=salon(p,RUBY,8,[(12,5,"left"),(4,9,"right")],[6,10,14],[(2,5),(4,5)],"teak")
    r.mat((2,8,6,11),1,COIN)
    r.couch(2,10,4)
    r.couch(10,8,4)
    lotions(r,14,11,3)
    r.plants((1,3),(18,3),(17,8),(7,7))


@interior("galar_hammerlocke_salon_room",22,15)
def stone(p):
    r=salon(p,PLUM,10,[(7,5,"left"),(15,10,"up")],[1,5,9],[(15,4),(18,4)],"limestone")
    r.mat((13,8,19,12),2,PEARL)
    r.couch(14,11,4)
    r.couch(3,9,4)
    lotions(r,2,12,4)
    r.wares(15,8,3,"blooms")
    r.plants((13,3),(18,7),(8,10),(20,11),kind=2)


@interior("galar_circhester_salon_room",21,14)
def cedar(p):
    r=salon(p,BAMBOO,7,[(10,5,"right"),(5,7,"up")],[10,15],[(16,10)],"teak")
    warm(r,4)
    r.mat((2,5,6,9),3,COIN)
    r.couch(3,8,4)
    bundle(r,12,11,["#e6ae5f","#ea8872"])
    lotions(r,11,8,4)
    r.plants((1,6),(8,3),(19,6),(18,11))


@interior("galar_wyndon_salon_room",24,15)
def chrome(p):
    r=salon(p,DENIM,11,[(14,5,"right"),(5,9,"left")],[6,10,14,18],[(2,4),(3,6)],"promenade")
    r.mat((2,8,7,11),1,JADE)
    r.couch(3,10,4)
    r.couch(15,9,4)
    r.appliance(9,9,2,"gallery")
    lotions(r,16,12,4)
    r.plants((1,8),(8,10),(19,8),(22,4),kind=1)
