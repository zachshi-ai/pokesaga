"""Optional after-story vignettes for archived event and version-specific sets.

Use the original event actor sheets, including the sepia strips. The lines here
are short conversations for this project. These scenes never enter the campaign
warp graph or hand out a second copy of a story reward.
"""
import math
from .unova_visits import Stop,STEEL,footlight
from .event_halls import GOLD,IVORY,NAVY,BLUE,MINT,gold_post
from .domestic import BERRY,PINE,INDIGO,GRAPE,SPICE,ICE,case,bed,cabinet,table,carpet
from .habitation import casement
from .tiles import speckle


class Page(Stop):
    def __init__(self,n,title,w,h,tone,floor="plank",walls=True):
        super().__init__("b2",n,w,h,(w//2,h-2),floor)
        self.tag=n
        self.tone=tone
        self.more["title"]=title
        if walls:
            self.walls(tone)
            self.mat(w//2,tone)
        # These two sets have outgoing legacy warps to ship decks and ledges.
        # Keep those records separately for inspection and future rebuilds.
        original=self.data.get("facility_room",{}).get("source_warps",self.data["warps"])
        if original:
            assert n in (563,607)
            self.more["source_warps"]=original
            self.data["warps"]=[]

    def desk(self,x,y,w,style):
        self.block(x,y,w)
        table(self.d,x,y,x+w-1,y,style)

    def rug(self,x,y,w,h,style=0):
        carpet(self.d,(x,y,x+w-1,y+h-1),self.tone,style)

    def shelf(self,x,y,w,seed):
        self.block(x,y,w)
        if seed<0:case(self.d,x,y,w,self.tone)
        else:cabinet(self.d,x,y,w,seed)

    def line(self,index,x,y,face,name,words):
        source=self.data["unova_cast"][index]
        self.guest(name,x,y,source["model"],face,"recollection")
        self.actors[-1].update(lines=[words],local_id=source["local_id"])

    def finish(self):
        self.save("memory" if self.tag>=597 else "alternative",1.5 if self.w>15 else 1.75)


def town_pages():
    r=Page(597,"三曜市 · 收店后",19,14,SPICE,"promenade")
    r.shelf(2,2,4,-1)
    r.shelf(13,2,4,3)
    r.rug(7,3,5,10)
    for x in (2,13):
        for y in (7,10):
            r.desk(x,y,4,0)
            r.bench(x,y+1,4,BERRY)
    for x in (1,17):r.plant(x,3)
    r.line(0,7,4,"right","伯特","最后一桌也收干净了。练习赛先从我开始！")
    r.line(1,6,5,"right","天桐","热茶先放一放。今天来了几位没点菜的客人。")
    r.line(2,8,6,"right","寇恩","三个人能互相照应，也会太依赖彼此。我们得各自再去修行。")
    for i,y in enumerate((4,5,6)):
        r.line(i+3,12 if i!=1 else 11,y,"left","蒙面人",["门口没有脚步声。","三个人的动作一模一样。","一眨眼，影子已经到了身后。"][i])
    r.finish()
    r=Page(598,"七宝市 · 博物馆",15,15,BERRY,"teak")
    r.shelf(1,2,5,3)
    r.shelf(9,2,5,4)
    r.rug(3,4,9,7,1)
    r.desk(5,6,5,1)
    r.shelf(1,8,2,-1)
    r.shelf(12,8,2,-1)
    for x in (3,11):
        r.plant(x,12,1)
        gold_post(r,x,4)
    r.line(0,7,5,"down","芦荟","旧骨头上的缺口，跟库房那块拼得上。把两个编号记在一起吧。")
    r.line(1,9,9,"up","菊老大","只顾在地底下掘矿，偶尔也得抬头看看前人留下了什么。")
    r.line(2,5,9,"up","亚堤","我得把它画下来。连背面的小裂纹也不能漏掉。")
    r.finish()
    r=Page(599,"涟漪镇 · 海风",15,12,ICE,"promenade")
    for x in (2,9):casement(r.d,x*16,9,64,ICE)
    r.rug(4,4,7,5)
    r.bench(2,3,3,ICE)
    r.desk(6,6,3,0)
    r.shelf(11,3,3,17)
    r.plant(1,9)
    r.plant(13,9,1)
    r.line(0,5,6,"right","风露","晚霞落到海面上，真像一整条发光的跑道。")
    r.line(1,9,6,"left","小菊儿","下次走秀，试试用海风吹起衣角的样子。")
    r.finish()
    r=Page(600,"算木镇 · 修行",15,15,SPICE,"brick")
    r.shelf(1,3,3,4)
    r.shelf(11,3,3,14)
    r.rug(4,4,7,8,1)
    for x in (2,11):
        for y in (7,10):
            r.bench(x,y,2,SPICE)
    r.line(0,6,5,"right","阿戴克","从冠军的位置走下来，我才有时间看清每个孩子的第一步。")
    r.line(1,9,5,"left","同行的伙伴","它跟着脚步转了一圈，又停在阿戴克身边。")
    r.line(2,7,10,"up","来访者","刚进门的时候还听得到操场上的叫喊声。")
    r.finish()
    r=Page(601,"双龙市 · 接棒",17,13,INDIGO,"slate")
    for x in (3,13):
        for y in (3,6,9):gold_post(r,x,y)
    r.rug(6,3,5,8)
    for x in (1,15):
        for y in (4,7,10):r.plant(x,y)
    d=r.d
    for i,c in enumerate((NAVY,GOLD,INDIGO[1],INDIGO[2])):
        d.polygon([(108+i*3,6+i),(164-i*3,6+i),(164-i*3,33),(136,49-i*3),(108+i*3,33)],fill=c)
    d.line((127,17,136,32,145,17),fill=IVORY,width=4)
    r.line(0,8,6,"down","夏卡","那孩子已经能自己做决定。回来看望我时，记得也去看看她。")
    r.finish()
    r=Page(603,"帆巴市 · 旧居",17,17,PINE,"teak")
    r.fill(1,9,15,15,"quay")
    for x in (2,12):
        for i in (0,2):
            r.block(x+i,3,2,2)
            bed(r.d,x+i,3,PINE)
    for x in (1,10):r.shelf(x,8,6,-1)
    r.rug(5,10,7,5)
    r.desk(6,12,5,1)
    r.line(0,6,13,"up","旧队员","那些伙伴还认得原先的家吗？")
    r.line(1,10,13,"up","旧队员","先把每一位训练家的住址找出来。我们会挨家送回去。")
    r.line(2,8,7,"down","N","把窗户开着吧。想走的，随时都能走。")
    r.finish()
    r=Page(606,"雷文市 · 旧节目单",19,14,GRAPE,"rose")
    r.rug(2,4,15,4,1)
    r.rug(7,7,5,6)
    for x in (2,12):
        r.shelf(x,2,5,-1)
        r.desk(x,10,5,3)
        for i in (0,2,4):
            footlight(r.d,(x+i)*16+8,32)
    for x in (1,17):r.plant(x,8,1)
    r.line(0,9,5,"down","音乐剧团长","有位训练家曾带着伙伴在这里谢幕。节目单有点褪色，掌声还记得清清楚楚。")
    r.finish()


def cave_page():
    r=Page(607,"电气石洞穴 · 微光",21,17,ICE,"basalt",False)
    d=r.d
    d.rectangle((0,0,r.width-1,r.height-1),fill="#182040")
    for y in range(1,16):
        for x in range(1,20):
            k=speckle(x,y)
            n=math.hypot((x-10)*.8,y-8)
            u=x*16;v=y*16
            if n>7.8+min(1,k%3) and not (y>=12 and abs(x-10)<2):
                r.block(x,y)
                continue
            if y==1:r.block(x,y)
            edge=n>6.4 and not (y>=12 and abs(x-10)<2)
            m="#34385e" if edge else "#45577d"
            d.rectangle((u,v,u+15,v+15),fill=m)
            if edge:r.block(x,y)
            for j in range(6):
                t=speckle(j,u,v)
                a=u+t%14;b=v+(t//7)%14
                d.line((a,b,a+1,b),fill="#586f90" if j>3 else "#303858")
    # The rim is solid. Give the whole boundary a lit lip and a dark face
    # so there is no second invisible wall a cell in front of the crystals.
    for y in range(1,16):
        for x in range(1,20):
            if not r.solid[y,x]:continue
            if r.solid[y-1:y+2,x-1:x+2].all():continue
            u=x*16;v=y*16
            b=v+14-speckle(x,y)%4
            d.polygon(((u,b),(u,v+3),(u+4,v),(u+14,v),(u+16,v+3),(u+15,b),(u+8,b+2)),
                      fill="#253359",outline="#18203d")
            d.polygon(((u+1,v+4),(u+4,v),(u+13,v),(u+15,v+3),(u+11,v+7),(u+5,v+6)),
                      fill="#405986")
            d.line((u+2,v+4,u+4,v+1,u+9,v+1),fill="#7a93bb")
            d.line((u+2,v+6,u+3,b-1),fill="#314472",width=2)
            if (x+y)%5==0:d.line((u+10,v+8,u+12,b),fill="#5983ca",width=2)
    for x,y in [(4,5),(6,5),(15,4),(17,8),(3,9),(7,12),(14,13),(11,2)]:
        r.block(x,y)
        u=x*16+8;v=y*16+12
        d.ellipse((u-10,v-4,u+10,v+2),fill="#202842")
        for ox,h in [(-6,12),(5,16),(0,24)]:
            b=u+ox
            d.polygon(((b-5,v-2),(b-5,v-h+4),(b,v-h),(b+4,v-h+5),(b+4,v-2)),fill="#548cda",outline="#333874")
            d.line((b-4,v-4,b-4,v-h+5,b,v-h+2),fill="#9ff8ff",width=2)
            d.line((b+1,v-4,b+1,v-h+7),fill="#4160b8",width=2)
    r.line(0,9,7,"right","N","我听到的声音里，有的愿意出发，有的还想再留一会儿。")
    r.line(1,12,8,"left","旧队员","蓝光一明一暗，脚步声越走越远。")
    r.mat(10)
    r.finish()

def alternate_set():
    # Separate silhouettes and tracks through the sand. Leave a two-cell
    # opening from the entry threshold to the speaker cluster.
    tags=["石墙","旧营地","挖掘现场","避风处","歇脚亭"]
    for i,name in enumerate(tags):
        r=Page(526+i,"4号道路 · "+name,17,13,SPICE,"sandstone")
        d=r.d
        for y in range(2,12):
            for x in range(1,16):
                k=speckle(x,y,i)
                edge=min(x,16-x,12-y)
                if (x in (7,8,9) and y>4) or edge>1+k%4:continue
                u=x*16;v=y*16
                for j in range(24):
                    a=u+speckle(x,j)%16;b=v+speckle(y,j)%14
                    d.line((a,b,min(u+15,a+3),b),fill="#e8c377" if j%4 else "#cd935a")
        # Blown sand progressively buries the broken paving. Keep a clear
        # entrance and a few fragments of the original floor in the centre.
        for b in range(32,192):
            for sign in (1,-1):
                depth=round(9+13*(1+math.sin(b*.072+sign*i))+8*math.sin(b*.15)+abs(b-98)*.23)
                for k in range(depth+6):
                    u=16+k if sign==1 else 255-k
                    v=speckle(u,b)
                    if k>depth and v%7>depth+6-k:continue
                    col="#ffd88b" if k==depth or v%29==0 else "#daa963" if v%18==0 else "#efc479"
                    d.point((u,b),fill=col)
        for x,y in ([(11,9),(6,8),(8,3)] if i==0 else
                    [(12,7),(9,10),(13,9)] if i==1 else
                    [(7,5),(8,5),(6,4),(8,9)] if i==2 else
                    [(4,5),(10,10)] if i==3 else [(10,3),(6,10)]):
            for j in range(4):
                u=x*16+speckle(j,y)%14;v=y*16+speckle(x,j)%12
                d.polygon([(u-2,v+2),(u-2,v),(u,v-2),(u+3,v-1),(u+3,v+2)],fill="#b48a54",outline="#956240")
                d.line((u-1,v,u+1,v-1),fill=IVORY)
        for x in (1,15):
            for y in (4,9):
                if (x+y+i)%3==1:continue
                r.block(x,y)
                a=x*16;b=y*16+11
                d.rectangle((a,b-6,a+15,b+1),fill="#816150",outline=NAVY)
                height=14+speckle(x,y,i)%19
                for j in range(b-7,b-height,-6):
                    d.rectangle((a+2,j-6,a+13,j),fill="#b88c5f",outline="#744e40")
                    d.line((a+3,j-5,a+12,j-5),fill="#ffdb9c")
        r.mat(8,SPICE)
        if i==0:
            r.shelf(1,2,4,1)
            r.desk(10,6,3,1)
            r.line(0,5,6,"right","调查员","这道矮墙一直伸到沙丘底下，别踩着松动的石头。")
            r.line(1,10,7,"down","研究员","把出土的位置画在纸上，再拼起器皿，就能找到从前的街道。")
            r.line(2,6,3,"up","修行者","墙后风小，站稳脚跟容易得多。")
        elif i==1:
            r.block(2,3,2,2)
            bed(d,2,3,BERRY)
            r.rug(6,5,6,4)
            r.bench(11,3,3,BERRY)
            r.line(0,5,4,"right","老练训练家","这里以前是个营地。风沙大的时候，两个人搭一顶帐篷。")
        elif i==2:
            for x in (3,11):r.shelf(x,3,3,-1)
            r.desk(3,8,4,3)
            r.line(0,5,5,"down","工人","脚下的地砖有两种颜色，下面可能还有一层。")
            r.line(2,10,7,"left","少年","我把今天捡到的碎片都摆在桌上了。")
        elif i==3:
            for x in (3,11):r.bench(x,8,3,PINE)
            r.rug(5,3,7,4,1)
            r.line(0,9,5,"left","女训练家","我们沿墙走，一直走到风声小下来的地方。")
            r.line(1,6,5,"right","男训练家","天一放晴就出发。你的鞋里又进沙子了。")
        else:
            r.desk(3,5,7,0)
            r.shelf(2,2,5,-1)
            r.desk(11,8,3,0)
            r.bench(11,9,3,INDIGO)
            r.plant(14,2)
            r.line(0,5,4,"down","服务员","水壶用布盖好，就不会落沙。请坐下来歇歇脚吧。")
        r.finish()
    r=Page(563,"驱逐舰 · 旧前舱",21,15,STEEL,"slate")
    d=r.d
    for x in (1,15):
        r.shelf(x,2,5,-1)
        for y in (4,10):
            r.block(x,y,5,2)
            u=x*16;v=y*16
            d.rounded_rectangle((u,v,u+79,v+31),4,fill=BLUE,outline=NAVY)
            d.rectangle((u+2,v+3,u+77,v+24),fill="#507895",outline="#8dbcb9")
            for k in range(5):
                d.line((u+5+k*15,v+5,u+5+k*15,v+20),fill="#386081",width=3)
        for x0 in range(x,x+5):footlight(d,x0*16+8,39,MINT)
    r.rug(8,3,5,10,1)
    for y in (4,7,10):
        for x in (7,13):gold_post(r,x,y)
    r.line(0,10,10,"up","船上的人","从甲板下来，左右两条通道最后都会在这里会合。")
    r.line(1,9,6,"down","等离子队员","逃生舱的灯灭了，前面的门也锁死了。")
    r.line(2,11,6,"down","等离子队员","别动那块面板，舰桥传来的命令已经停了。")
    r.finish()


def album():
    town_pages()
    cave_page()
    alternate_set()
