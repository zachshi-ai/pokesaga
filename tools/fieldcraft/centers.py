"""Field stations. Make the service line visible at the same coordinates
as the nurse, shop, box and map. The gallery has two clear stairways."""
from PIL import Image,ImageDraw
from .habitation import (each,init,carpet,trim_room,leaf,sofa,console,clock,casement,exhibit,
                         cabinet,doormat,backdrop,INK,PALE,GOLD)
from .districts import retire
from .east_unova import neighbors
from .plan import cells
from .tiles import sprite,surface
from .karst import steps

REGULAR=[1,8,20,41,65,99,109,115,122,146,398,407,413,425]
BOTH=REGULAR+[435,443,454,460,472,602]
WARM=("#fff1b9","#844346","#db5347","#ffb379","promenade")
COOL=("#d2ede7","#44556f","#437b9b","#93d8e1","frost")
CITY={
    1:("黑色市","挑战摩天楼前，先检查一下背包里的补给。"),
    8:("三曜市","出了城往东就是梦的遗址。树枝后面有一条路。"),
    20:("七宝市","我喜欢在博物馆的展柜前画速写，特别是那些远古化石。"),
    41:("飞云市","城里有五座码头。上船前先看栈桥边的招牌，省得跑错。"),
    65:("雷文市","我和朋友约在摩天轮下见面。待会儿想去体育场看看。"),
    99:("帆巴市","市场有些摊位在里边。走到头，再回身看看。"),
    109:("吹寄市","今天的风往哪吹，去机场看看风向标就知道了。"),
    115:("雪花市","冬天雪积得深，有些平时上不去的台地，踩着雪就能走过去。"),
    122:("双龙市","我小时候总爱沿着城墙走一圈，再从东边去大桥。"),
    146:("合众联盟","进了联盟就得连战。去右边的柜台看看有没有落下的补给。"),
    398:("唐草镇","站在护士正对面的红毯上，按一下Ａ就能请她照顾队伍。"),
    407:("笼目镇","天一黑我就回城了。去巨人洞窟的路上可别迷了方向。"),
    413:("涟漪镇","我从海底遗迹回来，第一件事就是来这里让队伍休息。"),
    425:("白色森林","树洞里有好几条岔路。走错了，就沿着刚才的路退回来。"),
    435:("桧扇市","从这里往北去算木镇。出城记得看看背包里还有多少球。"),
    443:("算木镇","在牧场找不到同行的人，可以沿着水边绕到树丛背后。"),
    454:("立涌市","南边的工业区有不少岔路。码头在海边，跟着路牌走。"),
    460:("山路镇","听说反转山里温差很大。多带点回复药总没坏处。"),
    472:("青海波市","木栈桥下面也是路。换个角度看看，有时能游到屋子背面。"),
    602:("冠军之路","走黑石门进西侧水厅，走白石门进东侧水厅。两边都能到山顶。"),
}


def terminal(p,at,kind):
    x,y=at
    assert p.fixed[y,x] and p.dry[y+1,x]
    p.objects.append({"kind":kind,"at":[x,y],"native_fixture":True,"street_notice":True})


def monitor(d,x,y,blue=True):
    u=x*16;v=y*16
    d.rounded_rectangle((u-1,v-10,u+16,v+15),2,fill="#607083",outline=INK)
    d.rectangle((u,v-9,u+15,v+5),fill="#bacbc9",outline=INK)
    d.rectangle((u+2,v-7,u+13,v+2),fill="#4f95b2" if blue else "#588559",outline=INK)
    d.line((u+4,v-2,u+8,v-6),fill="#a8ebdf",width=2)
    d.line((u+7,v,u+10,v-3),fill="#8cdccc")
    d.rectangle((u+2,v+6,u+13,v+9),fill="#e8ebd8",outline=INK)
    d.line((u+4,v+7,u+11,v+7),fill="#95abad")
    d.rectangle((u+4,v+12,u+11,v+13),fill=INK)
    d.point((u+13,v+11),fill="#9fff87")


def reception(d,x,y):
    """The lip lies one tile south of the nurse's standing tile."""
    u=x*16+8;v=y*16
    d.rounded_rectangle((u-40,v-27,u+39,v-2),6,fill="#a44b48",outline=INK,width=2)
    d.rounded_rectangle((u-38,v-26,u+37,v-4),5,fill="#ff8561",outline="#ffe7a5",width=2)
    d.line((u-34,v-21,u+33,v-21),fill="#ffb37c",width=2)
    d.rectangle((u-36,v-15,u+35,v-4),fill="#9d4743")
    for side in (-1,1):
        a=u+side*26
        d.rounded_rectangle((a-9,v-18,a+9,v-3),3,fill="#e5d0a4",outline=INK)
        d.rectangle((a-7,v-16,a+7,v-10),fill="#447685",outline=INK)
        d.line((a-6,v-13,a-3,v-13,a,v-15,a+2,v-12,a+6,v-12),fill="#a4f8de")
        for dx in (-5,0,5):
            d.ellipse((a+dx-2,v-9,a+dx+2,v-5),fill="#e85750",outline="#804345")
            d.point((a+dx,v-8),fill="#fff8bc")
    d.ellipse((u-11,v-32,u+11,v-10),fill="#fff2dd",outline=INK,width=2)
    d.pieslice((u-10,v-31,u+10,v-11),180,360,fill="#df574b")
    d.line((u-10,v-21,u+10,v-21),fill=INK,width=2)
    d.ellipse((u-4,v-25,u+4,v-17),fill="#fffcda",outline=INK,width=2)
    d.rounded_rectangle((u-25,v+14,u+24,v+30),4,fill="#ba4841",outline=INK)
    d.rounded_rectangle((u-24,v+14,u+23,v+23),3,fill="#ffd49d",outline=INK)
    d.line((u-21,v+16,u+20,v+16),fill="#fff6be",width=2)
    d.line((u-20,v+26,u+19,v+26),fill="#ff9e6a")
    d.rectangle((u+12,v+9,u+19,v+17),fill="#796268",outline=INK)
    d.rectangle((u+13,v+10,u+18,v+13),fill="#87ced1")


def cabinet_shop(d,x,y):
    """Clerks stand inside a short till on the left edge of their shop."""
    a=x*16+8;b=y*16
    d.rounded_rectangle((a-10,b-20,a+34,b+46),3,fill="#435571",outline=INK)
    d.rectangle((a-9,b-19,a+32,b+45),fill="#96bfd3")
    for j in range(3):
        left=a-9 if j==0 else a+9;v=b-17+j*22
        d.rectangle((left,v,a+31,v+16),fill="#cce1dc",outline="#49607d")
        for i in range(left+3,a+29,6):
            for off in (2,9):
                shade=("#6ea4cb","#d7705c","#79be8e","#e2b345")[(i//6+off+j)%4]
                d.rectangle((i,v+off+1,i+3,v+off+4),fill=shade,outline="#535571")
                d.line((i+1,v+off,i+2,v+off),fill="#694954")
                d.line((i+1,v+off+2,i+2,v+off+2),fill="#fff1cc")
    for i in (b,b+32):
        d.rounded_rectangle((a-9,i-5,a+8,i+15),3,fill="#567ca1",outline=INK)
        d.rectangle((a-8,i-3,a+7,i+13),fill="#6c9bc1",outline="#afdada")
        d.rectangle((a-9,i+8,a+8,i+14),fill="#f3e6b3",outline=INK)
        d.line((a-8,i+13,a+7,i+13),fill="#ce9362")


def center_floor(p,pic,full,cool,zone):
    d=trim_room(pic,1,4 if full else 9,13,18,COOL if cool else WARM,
                floor="promenade",windows=[(2,2),(11,2)])
    carpet(d,(6,12,8,18),WARM,0)
    # A round woven medallion aligns the service queue with the till.
    u=7*16+8;v=15*16+7
    for r,c in ((17,"#ff9c79"),(16,"#ac3e36"),(14,"#e17158")):
        d.ellipse((u-r,v-r,u+r,v+r),fill=c)
    d.pieslice((u-12,v-12,u+12,v+12),0,180,fill="#ffc78b")
    d.line((u-14,v,u+14,v),fill="#ac3e36",width=2)
    d.ellipse((u-5,v-5,u+5,v+5),fill="#ffb57d",outline="#ac3e36",width=2)
    if full:
        for x in (2,11):steps(d,x,8,x+1,9)
        for a,c in ((1,1),(4,4),(10,10),(13,13)):
            d.rectangle((a*16,128,c*16+15,159),fill="#835e4e",outline=INK)
            for v in (129,139,149):d.line((a*16+1,v,c*16+14,v),fill=GOLD,width=2)
        cabinet(d,3,4,3,zone)
        cabinet(d,9,4,3,zone+5)
        console(d,6,4,3,"gallery" if not cool else "tank")
        for i in (1,13):leaf(d,i,4,1)
        sofa(d,8,7,2,COOL)
        clock(d,120,41)
        for a,b in ((67,104),(136,172)):
            for k in range(a,b,8):
                d.rectangle((k,126,k+3,136),fill=PALE,outline="#9f624a")
            d.rectangle((a-2,125,b+2,128),fill="#f0b271",outline="#854748")
    reception(d,7,10)
    cabinet_shop(d,11,16)
    monitor(d,3,10)
    console(d,11,10,2,"chart")
    sofa(d,1,17,2,COOL if cool else WARM)
    leaf(d,1,18)
    leaf(d,13,14,1)
    leaf(d,3,17,2)
    # A low side counter faces the aisle at x=10.
    d.rectangle((172,244,178,302),fill="#815742",outline=INK)
    d.rectangle((172,242,177,299),fill="#e1b774",outline="#956043")
    for i in (258,290):
        d.rectangle((171,i,177,i+5),fill="#6c7f98",outline=INK)
        d.line((172,i+2,175,i+2),fill="#a9f7fb")
    doormat(d,6,19,3,WARM)


@each(REGULAR,BOTH)
def centre(p):
    zone=p.data["unova_zone_id"]
    town,hint=CITY[zone]
    if zone==146:retire(p,"officecounter","carebench","bookshelf","pc")
    assert not p.art["p"],(p.id,p.art["p"])
    p.data.update(unova_technical=False,unova_technical_reason="")
    p.data["name"]=town+"·宝可梦中心"
    full=zone not in (146,602)
    cool=zone in (115,413,443,472,602,425)
    floor=cells(1,4 if full else 10,13,18)|cells(6,19,8,19)
    fittings=(cells(6,11,8,11)|cells(5,8,9,9)|cells(11,10,12,10)|{(3,10),(13,14),(3,17),(1,18)}
        |cells(1,17,2,17)|cells(11,15,13,15)|cells(12,16,13,18)|{(11,17)})
    if full:
        fittings|=cells(1,4,13,4)|cells(8,7,9,7)
        for x in (1,4,10,13):fittings|=cells(x,8,x,9)
    init(p,(7,12),(0,1 if full else 6,15,21),floor,wall=fittings)
    # Only the nurse speaks across a counter. The two shop attendants
    # stand beside the open aisle, so their approach is one tile closer.
    counter=p.fixed.copy()
    counter[:,:]=False
    counter[11,7]=True
    p.data["physics"]["counter"]=counter.astype(int).tolist()
    p.depth.append(lambda pic:center_floor(p,pic,full,cool,zone))
    terminal(p,(3,10),"pc")
    for i in (11,12):terminal(p,(i,10),"wall_map")
    if full:
        for i in [3,4,5]:exhibit(p,i,4,hint)
        for i in [6,7,8]:exhibit(p,i,4,"上层休息区。下楼后，红色柜台可以帮忙恢复体力，左边是寄存电脑，右边是地图和商店。")
        for i in [9,10,11]:exhibit(p,i,4,"柜子里按地区摆着旅行手册，封面上还有上一位读者留下的折角。")
    lines=[hint,"入口左边的电脑能调整随行队伍。先寄存好伙伴，换队就方便了。","右边的两位店员卖的东西各有不同，出发前可以都问问。"]
    visitors=[a for a in p.npcs if a.get("unova_gfx")!=77]
    for i,n in enumerate(visitors):
        if n.get("unova_gfx")==130:continue
        n["name"]="旅行者" if i==0 else "训练家"
        n["lines"]=[lines[i%len(lines)]]
    p.linking([(6,18),(7,17),(7,12),(3,11),(10,12),(12,12),(10,16),(10,18),(8,18)])
    if full:p.linking([(2,11),(2,7),(4,5),(7,5),(10,5),(12,6),(12,8),(10,10)])
