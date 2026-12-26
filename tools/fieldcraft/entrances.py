"""Paired Unova neighbourhood interiors. Keep every store and service on its own threshold."""
from PIL import ImageDraw
from .districts import district
from .boulevard import finish,disc

NAMES={2:"西街公寓",3:"南街铜铃公寓",4:"南街唱片公寓",5:"钟楼交易厅",
       426:"林间小屋",478:"白色树洞·入口大厅",479:"黑色摩天楼·入口大厅"}

def runner(p,x,y0,y1,width,colors):
    """Hand-bound edge, matching entrance mat and woven diamonds."""
    def lay(pic):
        ink,edge,field,gold,low=colors
        d=ImageDraw.Draw(pic)
        u=x*16+8
        l,r=u-width,u+width-1
        top,bot=y0*16+4,y1*16+12
        for i,k in enumerate([ink,edge,low,gold,field]):
            d.rectangle((l+i,top+i,r-i,bot-i),fill=k)
        for v in range(top+11,bot-7,16):
            for a in (l+4,r-5):
                d.rectangle((a-1,v-1,a+1,v+1),fill=edge)
            if (v-top-11)%32==0:
                d.line([(u-4,v),(u,v-3),(u+4,v),(u,v+3),(u-4,v)],fill=low)
                d.point((u,v),fill=gold)
        for xpos in range(l+2,r-1,3):
            d.line((xpos,bot+1,xpos,bot+2),fill=edge)
    p.depth.append(lay)

MINT=("#235451","#488b72","#6baa82","#faf19e","#549673")
INDIGO=("#34354d","#4e5487","#616dac","#e5ba7a","#495989")
RED=("#5e343c","#a34345","#cd5248","#ffce7a","#b73f44")
AMBER=("#73513e","#a97643","#dfab56","#fff5af","#cd8a47")

def voices(p,rows):
    for actor,(name,line) in zip(p.npcs,rows):
        actor["name"]=name
        actor["lines"]=[line]


@district("bw","bw_zone_2 bw_zone_3 bw_zone_4 bw_zone_5 bw_zone_426",yards=False)
@district("b2","b2_zone_2 b2_zone_5 b2_zone_426 b2_zone_478 b2_zone_479",yards=False)
def rooms(p):
    n=int(p.id.split("_")[-1])
    late=p.region=="b2"
    if n in (426,478):
        p.data.update(unova_technical=False,unova_technical_reason="")
    if n in NAMES:
        name="东街公寓" if late and n==2 else NAMES[n]
        p.data["name"]=("黑色市·" if n<6 else "白色森林·" if n==426 else "")+name
    exits={478:(28,20),479:(27,18)} if late else {2:(11,38),3:(19,46),4:(35,46),5:(27,39)}
    if n in exits:
        for gate in p.warps:
            gate["to"]["at"]=list(exits[n])
    if n in (426,478,479):
        from .reception import cabin,lodge
        if n==426:cabin(p)
        else:lodge(p,n==478)
    edge={2:(14,12),3:(14,12),4:(14,12),426:(12,9),478:(17,14),479:(13,14),5:(27,24)}
    xend,yend=edge[n]
    def frame(pic):
        pen=ImageDraw.Draw(pic)
        void="#202432"
        pen.rectangle(((xend+1)*16,0,pic.width-1,pic.height-1),fill=void)
        pen.rectangle((0,(yend+1)*16,pic.width-1,pic.height-1),fill=void)
        l=min(x for x,y in p.ports)*16
        r=l+47
        if n not in (478,5):
            pen.rectangle((0,yend*16,l-1,(yend+1)*16-1),fill=void)
            pen.rectangle((r+1,yend*16,pic.width-1,(yend+1)*16-1),fill=void)
        color=MINT if n in (426,478) else RED if n in (4,5) else AMBER if n==3 else INDIGO
        y=yend*16
        pen.rectangle((l,y,r,y+15),fill=color[2],outline=color[0])
        for u in (l+8,l+24,l+40):
            pen.line([(u-4,y+6),(u,y+10),(u+4,y+6)],fill=color[3],width=2)
    if n not in (426,478,479):p.depth.append(frame)
    if n in (2,3,4):
        p.lane(3,(7,11),(7,6),k="teak")
        finish(p,{"525252 676658 393939":"teak" if n!=3 else "plank"},finish_walk=False)
        runner(p,7,10,11,17,{2:INDIGO,3:AMBER,4:RED}[n])
        voices(p,[
            ("房东","摩天楼在钟楼北边。顺着中央大街走就能看见。" if late else
             {2:"我喜欢听街上的钟声。听到十二响，就去东边的摊子买午饭。",3:"窗子正对着钟楼。等钟声响起来，我也跟着轻摇两下门铃。",4:"这间屋子里有不少唱片，都是从钟楼的交易厅淘来的。"}[n]),
            ("住户","出了门沿街向北，就能找到宝可梦中心。" if late or n==4 else
                "１５号道路在城市的西南角，记住关口门前的灯就不会迷路。")])
        p.linking([(7,11),(7,6)])
    elif n==5:
        if not late:p.counter((13,19))
        p.lane(3,(13,23),(13,21),(8,21),(8,9),(18,9),(18,21),(13,21),k="slate")
        p.lane(2,(8,16),(4,16),k="slate")
        p.lane(2,(18,16),(23,16),k="slate")
        finish(p,{"abacac acaca4 90989f":"pavers"},cover="abacac acaca4 90989f")
        runner(p,13,21,23,21,RED)
        p.linking([(13,23),(8,21),(8,16),(8,9),(18,9),(18,16),(18,21)])
        voices(p,[("商人","这里一到整点，人就多起来了。"),
            ("钟表匠","每颗齿轮都得严丝合缝。钟慢了，整条街的店铺都会晚开门。"),
            ("店员","绕到柜台的另一边，能看见钟楼的摆锤。"),
            ("顾客","出西南关口之前，记得先去东街的中心。"),("顾客","路灯亮了，我也该回家了。")])
        from .mercantile import timehall
        timehall(p)
    elif n==426:
        voices(p,[("护林人","沿屋旁的路往东走，转上正北的大道就是白色树洞。胜过阿戴克先生后，去找管理员吧。" if late
            else "从林子里往东走，就能到宝可梦中心。再沿林间路往北，就是１４号道路。"),
            ("居民","树下的花开得最早。沿着花丛往西走，可以回到１５号道路。")])
    else:
        voices(p,[("挑战者","管理员等的是战胜过阿戴克先生的训练家。另一边的挑战进度也能带过来。"),
            ("探险者","挑战途中可以选择暂时休息。回到入口找管理员就能继续。")])
