"""Join Avenue. Eight physical stall fronts use the existing shop records."""
from PIL import ImageDraw
from .academy import inside
from .habitation import each,PALETTES,INK,WOOD,PALE,GOLD,conversation,exhibit,carpet,leaf,casement
from .courts import tile,bench
from .family import dress
from .platforms import decks,arrow
from .pastures import patch

# Register centres, ordered like the existing invitation menu.
UNITS=[(8,58,46),(22,58,48),(8,46,16),(22,46,30),
       (8,30,31),(22,30,18),(8,18,22),(22,18,47)]
COLORS=["#b95654","#5280a5","#c77a4b","#795473","#58914b","#89634b","#bf688b","#488e88"]
DARK="#273243"
FRAME="#527181"


def badge(d,u,v,n,c):
    d.rounded_rectangle((u-11,v-10,u+11,v+10),5,fill=INK,outline=GOLD)
    d.rounded_rectangle((u-9,v-8,u+9,v+8),4,fill=c)
    if n==0:
        d.ellipse((u-6,v-6,u+6,v+6),fill=GOLD,outline=PALE)
        d.line((u-1,v-4,u+3,v,u-1,v+4,u-4,v,u-1,v-4),fill="#c97a43")
    elif n==1:
        d.arc((u-5,v-6,u+5,v+5),180,360,fill=PALE,width=2)
        d.polygon([(u-7,v-2),(u+7,v-2),(u+4,v+5),(u-4,v+5)],fill=GOLD,outline=WOOD)
        for j in (-3,0,3):d.line((u+j,v,u+j,v+3),fill=PALE)
    elif n==2:
        d.ellipse((u-6,v+1,u+6,v+5),fill=WOOD)
        d.pieslice((u-7,v-3,u+7,v+4),0,180,fill=PALE)
        for i in (-3,1,5):d.line((u+i,v-1,u+i-2,v-3,u+i,v-6),fill=PALE)
    elif n==3:
        d.rectangle((u-7,v-1,u+7,v+1),fill=INK)
        for i in (-6,4):d.rectangle((u+i,v-5,u+i+2,v+5),fill=PALE)
    elif n==4:
        for i,j in [(0,-4),(4,0),(0,4),(-4,0)]:
            d.ellipse((u+i-3,v+j-3,u+i+3,v+j+3),fill="#ffabbd",outline=INK)
        d.ellipse((u-2,v-2,u+2,v+2),fill=GOLD)
    elif n==5:
        d.rounded_rectangle((u-7,v-5,u+7,v+5),3,fill="#dc884c",outline=INK)
        d.line((u-6,v,u+6,v),fill=WOOD,width=2)
        d.rectangle((u-2,v-1,u+2,v+2),fill=GOLD)
    elif n==6:
        d.ellipse((u-6,v-7,u+6,v+4),fill="#a3def1",outline=PALE,width=2)
        d.line((u,v+3,u,v+7),fill=PALE,width=3)
        d.line((u-3,v,u,v-3),fill="white")
    else:
        d.ellipse((u-5,v-7,u+5,v+6),fill=PALE,outline=INK)
        d.ellipse((u-3,v-4,u,v-1),fill="#6e9652")
        d.ellipse((u+1,v,u+4,v+3),fill="#6e9652")


def wares(d,x,y,n):
    # Each shop keeps its emblem, but the wares on either side of the till
    # also identify it when the lintel is above the camera.
    if n==0:
        d.ellipse((x-7,y-16,x+7,y-2),fill="#b65147",outline=INK)
        d.ellipse((x-5,y-14,x+5,y-4),fill=PALE,outline=WOOD)
        for a,b in [(2,-11),(-3,-8),(2,-6)]:d.ellipse((x+a-1,y+b-1,x+a+1,y+b+1),fill="#ce5144")
        d.rectangle((x-7,y-3,x+7,y-1),fill=GOLD,outline=INK)
    elif n==1:
        d.rectangle((x-7,y-8,x+7,y-1),fill="#c27a4b",outline=INK)
        d.line((x-6,y-4,x+6,y-4),fill=GOLD)
        for i,c in enumerate(("#8db04a","#e26c4b","#86bb55")):
            a=x-5+i*5
            d.ellipse((a-2,y-11-i%2,a+2,y-6),fill=c,outline=WOOD)
            d.line((a,y-11,a+1,y-14),fill="#405638")
    elif n==2:
        from .keepsakes import cup
        cup(d,x-2,y-3)
        d.line((x-6,y-1,x+5,y-1),fill=PALE,width=2)
    elif n==3:
        for offset in (-10,-4):
            d.rectangle((x-7,y+offset,x+7,y+offset+1),fill=PALE,outline=INK)
            for a in (x-6,x+3):d.rectangle((a,y+offset-2,a+3,y+offset+3),fill="#706781",outline=INK)
    elif n==4:
        from .workbench import pot
        pot(d,x,y-1,"#ed99a7",9)
        for i,c in ((-3,GOLD),(3,"#eb8597"),(0,PALE)):
            a=x+i;b=y-14+(1 if i else 0)
            d.line((x,y-8,a,b),fill="#529543",width=2)
            d.ellipse((a-3,b-3,a+2,b+2),fill=c,outline=WOOD)
            d.point((a,b),fill=GOLD)
    elif n==5:
        d.rounded_rectangle((x-7,y-11,x+7,y-1),3,fill="#a87043",outline=INK)
        d.line((x-6,y-6,x+6,y-6),fill=INK)
        for a in (x-4,x+4):d.line((a,y-10,a,y-2),fill="#fca75f",width=2)
        d.rectangle((x-1,y-7,x+1,y-4),fill=GOLD,outline=WOOD)
    elif n==6:
        d.rectangle((x-4,y-3,x+4,y-1),fill="#963c51",outline=INK)
        d.ellipse((x-6,y-16,x+6,y-3),fill="#a3d6f2",outline=INK,width=2)
        d.line((x-3,y-8,x+1,y-12),fill=PALE,width=2)
    else:
        d.ellipse((x-6,y-14,x+5,y-1),fill=PALE,outline=WOOD)
        d.ellipse((x-4,y-10,x-1,y-7),fill="#63a467")
        d.ellipse((x,y-7,x+3,y-4),fill="#72aa5c")
        d.arc((x-7,y-9,x+6,y),0,180,fill="#ac7241",width=3)


def create():
    # Keep the displays on the same event layer as the shopkeeper.
    # Closing a stall also clears the stock, including after a save reload.
    from PIL import Image
    from .tiles import ROOT
    strip=Image.new("RGBA",(8*64,20))
    d=ImageDraw.Draw(strip)
    for i in range(8):
        x=i*64+32
        wares(d,x+21,18,i)
        if i in (0,1,3,4,6,7):wares(d,x-20,18,i)
    strip.save(ROOT/"assets/unova/stall_stock.png",optimize=True)


def directory(pic,d,theme):
    # Read from the street end (south) upward. The four rows of shop
    # colours are in the same order as the physical booths.
    from .hearthpieces import papers
    from .concourse import panel
    d.rectangle((99,20,172,35),fill=INK,outline=WOOD)
    for i,c in enumerate(COLORS):
        u=101+(i%2)*36;v=31-(i//2)*3
        d.rectangle((u,v,u+33,v+1),fill=c)
        d.point((u+3,v),fill=PALE)
        d.line((u+9,v,u+17,v),fill=PALE)
    panel(d,141,74,26)
    papers(d,123,84,COLORS[0],True)
    papers(d,175,84,COLORS[1])
    for i,c in enumerate(COLORS):
        u=112+(i%2)*48;v=162-(i//2)*15
        d.rounded_rectangle((u-6,v-4,u+6,v+4),2,fill=c,outline=PALE)
    d.line((136,103,136,184),fill=PALE,width=2)
    arrow(d,136,102,0,-1,GOLD)


def booth(d,x,y,n):
    color=COLORS[n]
    u=x*16+8;v=y*16
    d.rectangle((u-54,v-64,u+54,v-32),fill="#946445",outline=INK)
    for x0 in range(u-44,u+45,9):
        d.rectangle((x0,v-51,x0+6,v-35),fill="#e9bc8d",outline="#ae7853")
        for j in (v-47,v-40):
            d.rectangle((x0+1,j,x0+5,j+3),fill=["#90b960","#78a9c4",color][(x0+j)%3])
    d.polygon([(u-50,v-79),(u+50,v-79),(u+56,v-57),(u-56,v-57)],fill=INK)
    for i in range(11):
        col=color if i%2==0 else "#ffe6b6"
        a=u-55+i*10
        d.polygon([(u-48+i*9,v-77),(u-39+i*9,v-77),(a+9,v-59),(a,v-59)],fill=col)
        d.rounded_rectangle((a,v-61,a+9,v-54),3,fill=col,outline=INK)
    d.line((u-49,v-78,u+50,v-78),fill=PALE)
    if n in (1,3,5,6):
        d.rectangle((u-53,v-74,u+53,v-61),fill=color,outline=INK)
        d.line((u-52,v-72,u+52,v-72),fill=PALE)
        for x0 in (u-43,u-27,u+27,u+43):
            d.polygon([(x0-4,v-67),(x0,v-70),(x0+4,v-67),(x0,v-64)],fill=GOLD)
    badge(d,u,v-70,n,color)
    d.rectangle((u-40,v-5,u+39,v+15),fill=WOOD,outline=INK)
    d.rectangle((u-38,v+3,u+37,v+12),fill=color,outline=INK)
    d.line((u-36,v+13,u+35,v+13),fill=PALE)
    d.rectangle((u-41,v-5,u+40,v+2),fill="#dea870",outline=INK)
    d.line((u-39,v-4,u+38,v-4),fill=PALE)
    for a in (-32,):
        d.rectangle((u+a-5,v-14,u+a+5,v-3),fill="#6888a6",outline=INK)
        d.rectangle((u+a-3,v-12,u+a+3,v-9),fill="#96eada")
        d.line((u+a-3,v-6,u+a+3,v-6),fill=GOLD)


@each([],[490])
def arcade(p):
    # The north / south concourse is straight. Each pair of counters
    # has its own queue and seating outside the through lane.
    floor=patch(p,(5,10,25,64),(11,65,20,73),(11,74,17,77))
    for q in p.ports:floor[q[1],q[0]]=True
    people=[(12,68),(18,69),(19,71),(12,72)]
    for row,loc in zip(p.npcs,people):
        row["at"]=list(loc)
        next(r for r in p.data["unova_cast"] if r["local_id"]==row["unova_local_id"])["at"]=list(loc)
    conversation(p,[("接待员","北边通往雷文市。经过四排铺面，一直向前就到了。"),
                    ("店员","亮绿灯的店铺已经开张。每天都能来用一次服务。"),
                    ("接待员","往南出门就是四号道路。"),
                    ("引导员","左边是办公室。沿大道走到中庭能见到经理，或者到空柜台前直接邀请店主。")])
    for i,(x,y,_) in enumerate(UNITS):
        floor[y-5:y-1,x-3:x+4]=False
        floor[y,x-2:x+3]=False
    benches=[(x,y) for x in (6,22) for y in (22,34,50,62)]
    plants=[(x,y) for x in (5,11,19,25) for y in (12,22,34,50,62)]
    for a,b in benches:floor[b,a:a+3]=False
    for a,b in plants:floor[b,a]=False
    floor[37:40,6:11]=False
    floor[37:40,20:25]=False
    inside(p,9,24,26,"顾客","我想去北面照一照镜子，一会儿再来买花。")
    inside(p,18,38,47,"常客","推荐店铺的事可以找那边的经理商量。","left")
    inside(p,20,52,11,"小客人","吃饱了才能好好锻炼！","right")
    inside(p,10,20,22,"妈妈","孵化所今天可以帮忙照看宝可梦的蛋。")
    p.data["unova_anchors"]["side1"]=[12,38]
    reserved={(x,y-1)for x,y,_ in UNITS}|{(12,38)}
    decks(p,(15,77),mask=floor,zoom=1.21,reserve=reserved)
    p.data["name"]="加盟大道"
    p.data["unova_anchors"]["side1"]=[12,38]
    p.data["avenue_lots"]=[list(a) for a in UNITS]
    p.art["unova_marks"]="stalls"
    p.road_requests=[]
    p.linking([(11,77),(11,70),(15,70),(15,64)]+
              [(x,y+1)for x,y,_ in UNITS[:4]]+[(15,38),(12,39)]+
              [(x,y+1)for x,y,_ in UNITS[4:]]+[(12,10),(18,10),(15,10),(15,77)])
    for i,(x,y,_) in enumerate(UNITS):
        for u in range(x-2,x+3):
            exhibit(p,u,y,"加盟大道·柜台")
            p.objects[-1]["avenue_lot"]=i
    def paint(pic):
        d=ImageDraw.Draw(pic)
        d.rectangle((0,0,pic.width,pic.height),fill="#172433")
        for rect in [(5,10,25,64),(11,65,20,73),(11,74,17,77)]:
            l,t,r,b=rect
            d.rectangle((l*16-11,t*16,r*16+26,b*16+24),fill=FRAME,outline=INK,width=2)
            tile(pic,"promenade",rect)
            for x in (l*16-9,r*16+18):
                d.rectangle((x,t*16,x+6,b*16+16),fill="#63a1a0",outline=INK)
                for y in range(t*16+12,b*16+12,32):
                    d.line((x,y,x+6,y),fill=PALE,width=3)
        # Inlaid centre paving stays unbroken between both termini.
        tile(pic,"quay",(13,10,17,77))
        for a in (13*16,18*16-3):
            for i,c in enumerate((INK,GOLD,"#516b7a")):
                d.line((a+i,160,a+i,1247),fill=c)
        for y in (13,25,38,51,65,74):
            u=248;v=16*y+8
            for r,c in [(29,FRAME),(27,PALE),(25,"#649ba4"),(22,"#508584")]:
                d.ellipse((u-r,v-r,u+r,v+r),fill=c)
            for s in (-1,1):
                d.polygon([(u,v+21*s),(u-10,v+4*s),(u,v+9*s),(u+10,v+4*s)],fill=PALE)
            d.ellipse((u-5,v-5,u+5,v+5),fill=GOLD,outline=WOOD)
        for i,(x,y,_) in enumerate(UNITS):
            theme=(PALE,WOOD,COLORS[i],PALE,"teak")
            carpet(d,(x-2,y+1,x+2,y+2),theme)
            booth(d,x,y,i)
        for x,y in benches:bench(d,x,y,3,"#9a705a")
        for x,y in plants:leaf(d,x,y,1+(x+y)%3)
        for x in [6,20]:
            u=x*16;v=37*16
            d.rounded_rectangle((u,v,u+79,v+47),9,fill="#e7c7a2",outline=INK)
            d.rounded_rectangle((u+4,v+4,u+75,v+40),9,fill="#468aaa",outline=FRAME)
            for k in (11,21,31):
                d.arc((u+10,v+k-5,u+68,v+k+4),1,180,fill="#91e3ed",width=2)
            for i in (-1,1):
                d.line((u+40,v+29,u+40+i*2,v+4,u+40+i*10,v-2,u+40+i*16,v+5),fill="#bdebea",width=3)
        for a,b,r,dy in [(12,9,18,-1),(11,78,17,1)]:
            tile(pic,"quay",(a,b,r,b))
            for x in range(a+1,r,2):arrow(d,x*16+8,b*16+8+dy*2,0,dy,PALE)
        for x in (5,19):casement(d,x*16,126,112,PALETTES[2])
        # Delineate the office corridor from the northbound queue.
        for y in (67,70,73):
            arrow(d,16*15+8,16*y+8,0,-1,PALE)
            if y==70:arrow(d,16*14+7,16*y+8,-1,0,GOLD)
        for y in (67,73):
            for x in (11,20):
                d.line((x*16+1,y*16+5,x*16+11,y*16+5),fill=WOOD,width=2)
                d.line((x*16+1,y*16+4,x*16+11,y*16+4),fill=GOLD)
        u=160;v=1120
        d.rectangle((u-4,v-8,u+15,v+17),fill=INK,outline=WOOD)
        d.rectangle((u,v-7,u+5,v+16),fill="#48586e")
        for j in (v-7,v+14):d.line((u-4,j,u+15,j),fill=GOLD,width=3)
        for j in (4,10):arrow(d,u+j,v+6,-1,0,PALE)
    p.depth.append(paint)


@each([],[491])
def administration(p):
    # Station the clerk behind the desk, clear of the entrance.
    for group in (p.npcs,p.data["unova_cast"]):
        clerk=next(r for r in group if r.get("unova_gfx",r.get("model"))==76)
        clerk.update(at=[6,4],facing="down")
    p.data["service_counters"]=[[6,5]]
    dress(p,"加盟大道·事务所",(1,2,15,12),1,(6,6,10,12),
          [("chart",6,2,5),("books",1,2,4),("drawers",12,2,4),("register",5,5,7),
           ("sofa",2,9,3),("sofa",12,9,3),("leaf",1,6),("leaf",15,6)],
          "由南向北，西侧是抽奖店、餐厅、花店、美容院。东侧是市场、道场、古董店、孵化所。",
          spawn=(8,12),details=directory,zoom=1.59,
          service=[("事务员","中庭西侧的经理负责招募和推荐。空铺位也能直接邀请店主。")])
