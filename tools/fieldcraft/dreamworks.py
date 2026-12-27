"""Abandoned textile works. The lab is behind the cut tree while the
trainer court and the route to the eastern gate have a public footpath.
The south ramp is a shortcut opened from the basement side.
"""
import numpy as np
from PIL import ImageDraw
from .coldchain import strip
from .districts import rail,notice,guests,local,fixture,support
from .foundry import silo
from .habitation import each,exhibit
from .karst import snug
from .native import coords
from .pastures import grove,patch
from .quays import medallion
from .plan import cells
from .relic import trails,start,entry,marker
from .riverways import mark
from .sluice import brick_halls,beacon,wayplate

COLOR=["#76dcf4","#f7be58","#f9826e"]
from .tiles import speckle,surface

EDGE="#4b434f"
BRICK="#af6352"
RUST="#844d43"
ASH="#a0988c"
PALE="#e2d7ab"
MOSS="#5d8e55"


def derelict(pic,l,t,r,b):
    """A broken, ivy-capped parapet. Every pier sits on solid ground."""
    d=ImageDraw.Draw(pic)
    u=l*16;v=t*16;end=r*16+15;bottom=b*16+15
    for x in range(l,r+1):
        z=speckle(x,t,57)
        a=x*16
        h=bottom-min(bottom-v,15+z%15)
        d.rectangle((a,v,a+15,bottom),fill="#467353")
        d.rectangle((a,h,a+15,bottom),fill=BRICK,outline=RUST)
        for i,y in enumerate(range(bottom-2,h,-5)):
            d.line((a,y,a+15,y),fill=RUST)
            for q in range(2):
                j=a+8*q+i%2*4
                d.line((j,max(y-5,h),j,y),fill=RUST)
                d.line((j+1,max(y-4,h),j+3,max(y-4,h)),fill="#d39068")
        for i,c in enumerate([EDGE,PALE,ASH,EDGE]):
            d.line((a,h+i,a+15,h+i),fill=c)
            d.line((a,bottom-i,a+15,bottom-i),fill=c)
        if z%5==0 and bottom-h>22:
            d.rectangle((a+2,h+5,a+13,bottom-5),fill="#414855",outline=EDGE)
            d.line((a+3,h+6,a+8,h+6),fill="#85b2b7")
            d.line((a+7,h+5,a+7,bottom-6),fill="#927670",width=2)
            d.line((a+3,h+12,a+11,h+12),fill="#6b8a94")
        if z%3!=2:
            j=a+z%9+3
            y0=h-1
            for i in range(2+z%5):
                c=j+(-1 if i%2 else 1)*2
                d.ellipse((c-3,y0-2,c+2,y0+3),fill=MOSS,outline="#345848")
                d.line((c-1,y0-1,c+1,y0-1),fill="#bada71")
                y0+=3
    if end-u>50:
        for a in (u,end-6):
            d.rectangle((a,v,a+6,bottom),fill="#a9a491",outline=EDGE)
            for y in range(v+2,bottom-3,8):
                d.line((a+1,y,a+5,y),fill=PALE)
                d.line((a+1,y+1,a+5,y+1),fill="#736868")


def pit(d,x,y,c,up=False):
    # Distinct paint and step count are shared by the surface shaft
    # and its landing below, with the same outline on either level.
    u=x*16;v=y*16
    d.rectangle((u-1,v-2,u+16,v+16),fill=EDGE)
    for i in range(4):
        j=i if up else 3-i
        a=u+3-j
        b=u+12+j
        d.rectangle((a,v+i*4-1,b,v+i*4+1),fill=ASH)
        d.line((a,v+i*4-1,b,v+i*4-1),fill=PALE)
    for a in [u-1,u+15]:d.line((a,v-2,a,v+12),fill=COLOR[c],width=2)
    for i in range(c+1):
        a=u+8+4*i-2*c
        d.rectangle((a-1,v-3,a+1,v-1),fill=COLOR[c])


@each(["dreamyard"])
def factory(p):
    late=p.region=="b2"
    p.land.fill("lawn")
    p.data["name"]="梦的遗址"
    start(p,(12,27),[(32,27),(30,26),(33,26),(31,28),(34,27),(32,28)])
    land=p.dry.copy()
    # The southern service court can only be entered via the stairs.
    # Keep both sockets and the full width for walking around a rock.
    walls=[(18,19,26,19),(16,20,20,21),(23,20,26,21),(28,19,30,21),
           (18,25,22,25),(24,25,31,25),(31,5,31,18),(18,3,25,4),
           (33,3,39,4),(40,6,44,7),(40,20,45,21),(46,6,49,7),
           (38,26,44,27),(31,29,36,30),(25,29,28,30),
           (14,32,18,33),(22,34,25,35),(26,38,31,39),(36,38,41,39),
           (45,35,47,36),(48,39,52,40),(33,48,39,48),(24,48,25,48)]
    tanks=[(12,20,3,4,2),(42,1,3,5,0),(45,0,3,6,1),(38,22,3,4,1),
           (42,22,3,4,2),(28,33,3,5,0),(31,32,3,6,1),(35,31,3,7,1),
           (38,33,3,5,2),(49,33,4,6,0)]
    stores=[(x,y,x+w-1,y+h-1)for x,y,w,h,c in tanks]
    mark(land,True,(8,26,11,27),(12,25,14,26),(15,26,18,28),(21,22,30,24),
         (26,19,27,21),(19,8,30,18),(18,8,26,15),(32,8,33,11),(33,13,38,19),
         (33,9,38,13),(35,20,37,25),(36,23,37,28),(38,12,41,14),(40,10,54,10),
         (44,8,49,11),(40,12,49,16),(50,11,53,14),(50,15,52,17),
         (19,34,21,37),(12,39,14,43),(14,45,19,46),(20,42,25,47),(22,49,32,50),
         (37,49,50,50),(48,44,51,45),(53,44,54,53),(20,31,21,36),(20,38,21,39),(18,37,19,42),(22,47,23,49),
         (41,40,45,44),(31,51,45,53))
    mark(land,False,*walls,*stores,(41,22,41,24))
    mark(land,True,(23,25,23,26),(27,19,27,23),(31,26,35,28))
    plinth=[(11,24,15,24),(16,25,17,25),(28,29,30,29),(37,29,38,29),(32,25,34,25),
           (19,30,19,34),(22,30,22,33),(41,16,41,17),(36,14,37,15),(22,9,23,10),
           (27,40,29,40),(40,48,42,48),(48,46,49,46),(48,47,49,48),(10,29,13,29)]
    for x,y in p.reserved|p.arrivals:
        if p.inside((x,y)):land[y,x]=True
    for box in walls+stores:
        assert not (cells(*box)&p.reserved),(p.id,box,cells(*box)&p.reserved)
    # Put the dedicated world sign beside the eastern threshold.
    mark(land,True,(56,11,56,11))
    grove(p,land,patch(p),grass=[(18,6,20,12),(20,8,22,10),(26,4,30,8),(27,8,30,9),
          (25,6,27,8),(17,15,20,18),(35,8,38,10),(45,14,47,18),(47,13,49,17),
          (46,19,48,23),(34,40,36,43),(35,42,38,44),(40,40,42,42),(31,51,44,54),
          (34,55,40,56),(48,51,52,53),(12,40,14,43),(15,45,16,46),(23,43,25,46)],
          deep=[(34,51,40,53),(37,53,42,55),(14,42,14,43),(18,7,19,10),
                (28,5,30,7),(46,15,48,16),(46,20,47,22)],
          hardscape=walls+stores+plinth)
    p.rural=True
    snug(p)
    p.data["street_disjoint"]=True
    p.art["field_framing"]={"zoom":1.61}
    p.lane(2,(8,26),(36,26),(36,17),(36,12),(42,12),(42,10),(56,10))
    p.lane(2,(19,27),(19,30))
    p.lane(1,(23,26),(23,24))
    p.lane(2,(23,23),(26,23),(26,20),(27,20),(27,14))
    p.lane(2,(40,12),(40,17),(44,17),(44,12))
    p.lane(2,(20,37),(18,37),(18,42),(18,46),(22,46),(22,49),(33,49),(43,49),
           (48,49),(50,49),(53,49),(53,46))
    p.lane(2,(14,45),(18,45))
    p.lane(2,(34,50),(34,52),(45,52),(45,50))
    p.lane(2,(44,49),(44,45),(40,45),(40,43))
    # A single cracked yard joins the former machine bases. The path
    # fades to loose earth only at the edge of the abandoned works.
    p.lane(2,(21,13),(21,17),(26,17))
    p.lane(2,(39,12),(44,12),(47,10),(52,10))
    p.lane(2,(32,13),(37,13))
    p.lane(2,(32,27),(35,27))
    p.square("trail",(38,43,44,46),(52,46,54,47))
    p.road[25:29,15:38][p.road[25:29,15:38]!=""]="quay"
    p.road[8:26,20:54][p.road[8:26,20:54]!=""]="quay"
    p.square("quay",(20,11,28,14),(21,15,26,16),(23,10,29,12),(23,17,28,17),
             (27,16,28,18),(34,11,38,16),(43,10,47,12),(35,16,36,22),(45,9,49,10),
             (20,31,21,36),(52,10,53,11),(20,37,21,37),(17,26,24,28),(20,29,21,31))
    rail(p,"iron",(11,24,15,24),(28,29,30,29),(37,29,38,29),(32,25,34,25),
         (19,30,19,34),(22,30,22,33),(27,40,29,40),(40,48,42,48),(10,29,13,29))

    p.bed("iris",(20,6,23,8),(15,25,17,26),(28,22,30,24),(23,16,24,18),
          (36,20,38,23),(45,11,48,12),(51,14,53,16),(37,45,40,46),(20,39,22,40))
    p.bed("mix",(9,28,12,28),(21,28,24,29),(31,24,34,24),(32,10,34,12),
          (42,13,43,16),(46,45,49,48),(16,41,18,43),(19,45,21,47),(24,49,28,51))
    medallion(p,56,10,"right")
    # Couple the south tanks with a visibly disused supply main.
    def plant(pic):
        d=ImageDraw.Draw(pic)
        for box in walls:derelict(pic,*box)
        for row in tanks:silo(d,*row)
        for l,r,y in [(28,40,37),(38,44,25),(42,47,5)]:
            u=l*16+5;end=r*16+11;v=y*16+8
            for j,k in enumerate([EDGE,"#ffdd91","#be844e",RUST,EDGE]):
                d.line((u,v+j,end,v+j),fill=k)
            for i in range(u,end,23):
                d.rectangle((i,v-2,i+4,v+6),fill=ASH,outline=EDGE)
                d.line((i+1,v-1,i+3,v-1),fill=PALE)
        for y in range(5,19):
            a=31*16;v=y*16
            d.rectangle((a,v,a+15,v+15),fill=RUST,outline=EDGE)
            d.rectangle((a+2,v,a+12,v+15),fill=ASH)
            d.line((a+4,v,a+4,v+15),fill=PALE)
            if y%3:
                d.rectangle((a,v+10,a+14,v+14),fill=MOSS,outline=EDGE)
                d.line((a+4,v+10,a+11,v+11),fill="#abcd66")
        for x,y in [(20,12),(22,16),(23,10),(25,17),(29,11),(34,16),(37,11),(44,10),
                    (48,9),(32,27),(36,26),(19,28),(35,21),(28,13)]:
            if not p.dry[y,x]:continue
            a=x*16;b=y*16;z=speckle(x,y,51)
            for j in range(3):
                f=a+2+z%10;g=b+3+(z>>7)%11
                d.polygon([(f-2,g),(f,g-3),(f+3,g-2),(f+3,g+1)],fill="#8c7d72",outline="#635e64")
                d.line((f,g-2,f+2,g-2),fill="#e4d3a5")
                z=speckle(z,j,43)
        for x,y in [(22,12),(24,14),(28,11),(37,13),(41,44),(46,10)]:
            a=x*16;b=y*16
            d.line((a,b,a+7,b+5,a+4,b+7,a+12,b+14),fill="#757c74")
            d.line((a+6,b+5,a+9,b+7,a+14,b+7),fill="#828982")
        for x,y,c in [(52,11,0),(52,46,1),(20,38,2)]:pit(d,x,y,c)
        wayplate(d,56,11,PALE,(1,0))
        strip(d,20,31,2)
        entry(d,8,26,"left",glow="#9fede2")
    p.depth.append(plant)
    exhibit(p,38,25,"反应罐的铭牌已经锈蚀。上面还勉强能读出「梦境能源试验」几个字。")
    notice(p,17,25,"梦的遗址　向东去梦烟小径。穿过细树旁的小门，北面就是实验室旧址。")
    notice(p,34,24,"北边的蓝梯和东南的黄梯在地下相通。去西边的旧实验室，要先到后院找红梯。")
    notice(p,22,36,"从这里向北推石头，填平缺口就能回到前院。")
    if not late:
        p.data["unova_staging"]={"u1_monkey":{"story":[32,27]},
          "u1_dream_mist":{"story":[27,12],"guest1":[25,11],"guest2":[29,12],
            "lines":{"guest1":"别来碍事！","guest2":"先去帮白露，之后再来研究梦之烟。"}}}
        guests(p,"u1_dreamyard_cut","u1_dream_mist",[(26,10,20,"down","食梦梦","呜……")])
        mon=p.data["street_visits"][-1]["person"]
        mon.pop("unova_gfx")
        mon.update(field_art="unova_pokemon_517",field_zoom=0.5)
    else:
        local(p,33,27,"遗址看守","有人说，清晨会有一道蓝色影子掠过北边的梯子。",52,"left")
    p.linking([(9,26),(18,27),(23,27),(31,26),(35,26),(36,22),(36,14),
               (44,12),(47,10),(52,10),(56,10)])
    p.linking([(23,25),(23,23),(27,21),(27,14),(22,13),(21,17)])
    p.linking([(20,37),(18,40),(18,42),(18,45),(22,46),(23,49),(32,50),
               (44,49),(48,49),(53,49),(53,46)])


@each([153])
def basement(p):
    p.data["name"]="梦的遗址·地下研究室"
    start(p,(25,4))
    snug(p)
    p.art["field_framing"]={"zoom":1.69}
    p.rural=True
    p.road[p.dry]="slate"
    p.underlay[:,:]=True
    p.data["street_disjoint"]=True
    def halls(pic):
        brick_halls(p,pic)
        d=ImageDraw.Draw(pic)
        for x,y in sorted(coords(p.step&p.dry)):
            pic.paste(surface("lawn",speckle(x,y)%6),(x*16,y*16))
            for i in range(3):
                u=x*16+2+i*5;v=y*16+13-(i%2)*4
                d.line((u-2,v-6,u,v,u+2,v-7),fill="#39774c",width=3)
                d.line((u-2,v-6,u,v,u+2,v-6),fill="#94cd66")
        benches(p,d)
        for x,y,n in [(7,14,2),(11,9,0),(18,9,0),(14,8,2),(22,8,0),(15,16,1),
                      (9,16,2),(23,17,1),(18,25,1),(7,25,1)]:
            if p.fixed[y,x]:beacon(d,x,y,[1,0,3][n])
        for x,y,c in [(26,3,0),(26,27,1),(3,20,2)]:
            pit(d,x,y,c,True)
    p.depth.append(halls)
    marker(p,22,9,"蓝色梯子通东门。往南穿过实验台，沿右侧黄灯走就能到后院。")
    marker(p,7,19,"西侧红色梯子通往断桥下方。楼梯上方的巨石需要用怪力推动。")
    marker(p,22,26,"黄色梯子通后院。回到地面后向西走，绕过生锈的储罐，去找红色的梯子。")
    p.linking([(25,3),(21,4),(20,10),(12,10),(12,14),(12,18),(12,21),(11,26)])
    p.linking([(20,10),(21,14),(24,14),(24,22),(25,27)])
    p.linking([(24,22),(17,22),(15,21),(11,22),(8,24),(4,24)])
    p.linking([(4,20),(5,17),(5,7),(5,3),(6,7),(12,7),(12,3)])


def benches(p,d):
    """Glass, recorders and spools at the old factory below the ruins.
    The grass floor has already been marked out as encounters. Cracks,
    dry straws and shoots meet the floorboards exactly at that boundary."""
    for x,y in sorted(coords(p.step&p.dry)):
        for i,j in ((0,1),(0,-1),(1,0),(-1,0)):
            if not p.dry[y+j,x+i] or p.step[y+j,x+i]:continue
            for t in range(-7,8,2):
                u=x*16+8+7*i+t*j;v=y*16+8+7*j+t*i
                k=speckle(u,v)
                d.line((u-i*2,v-j*2,u+i*(k%4),v+j*(k%4)),fill="#76885b",width=2)
                d.point((u,v-1),fill="#c0db7e")
                if not k%4:d.line((u,v,u-2,v-4),fill="#52775c")
    for index,(x,y,w) in enumerate(((17,5,3),(11,9,4),(12,12,3),(16,12,3),(11,17,1),(16,17,4),(15,25,2))):
        if not p.fixed[y,x:x+w].all():continue
        l=x*16;r=l+16*w-1;v=y*16
        d.rounded_rectangle((l,v-5,r,v+14),2,fill="#495564",outline="#28263c")
        d.rectangle((l+2,v-3,r-2,v+6),fill="#9aa6a6",outline="#363d4c")
        d.line((l+1,v-4,r-1,v-4),fill="#d3c89f")
        for a in range(l+2,r-6,8):
            d.line((a,v+9,a+5,v+9),fill="#232637",width=2)
            d.point((a,v+12),fill="#a67455")
        if index in (2,4):
            for a in range(l+1,r-10,15):
                d.rectangle((a,v-8,a+12,v+2),fill="#484654",outline="#252739")
                d.rectangle((a+2,v-6,a+10,v-1),fill="#4b878c")
                d.line((a+3,v-3,a+5,v-5,a+7,v-2,a+9,v-4),fill="#8ee5d4")
        else:
            for j,a in enumerate(range(l+3,r-4,8)):
                if (j+index)%4==1:continue
                c=("#6899a8","#a88a75","#b68b91")[(j+index)%3]
                d.rectangle((a,v-6,a+5,v+2),fill=c,outline="#333448")
                d.line((a+1,v-5,a+1,v),fill="#bee2cd")
                d.line((a,v-7,a+5,v-7),fill="#d4c3a8")
