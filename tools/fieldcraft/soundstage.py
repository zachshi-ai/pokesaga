"""The studio complex. Reception, soundstage, projection and dressing rooms."""
from .academy import inside,doorway
from .habitation import each,INK,WOOD,PALE,GOLD
from .family import dress
from .platforms import arrow
from .tiles import speckle


def side_door(d,x,y,east):
    u=x*16;v=y*16
    d.rectangle((u-2,v-7,u+17,v+16),fill=INK)
    for h in (v-7,v+15):d.line((u-1,h,u+16,h),fill=GOLD,width=2)
    for w in (u+4,u+11):arrow(d,w,v+5,1 if east else -1,0,PALE)


def camera(d,x,y,right=True):
    a=x*16+8;b=y*16
    for offset in (0,7,-7):
        d.line((a,b-4,a+offset,b+14),fill=INK,width=3)
        d.line((a,b-3,a+offset,b+11),fill="#a6bcc6")
    for u in (a-6,a+6):
        d.ellipse((u-6,b-20,u+6,b-8),fill="#73809b",outline=INK)
        d.ellipse((u-3,b-17,u+3,b-11),fill=INK)
        d.point((u,b-16),fill=PALE)
    d.rectangle((a-10,b-12,a+10,b+1),fill="#485870",outline=INK)
    d.rectangle((a-7,b-9,a+3,b-6),fill="#82bac7")
    s=1 if right else -1
    d.polygon([(a+i*s,b+j) for i,j in [(9,-7),(16,-12),(16,1),(9,-3)]],fill="#889eaf",outline=INK)
    d.rectangle((a-6,b-4,a-4,b-2),fill="#ed6e51")


def screen(d,l,y,w,green=False):
    a=l*16;b=y*16+14;r=a+16*w
    d.rectangle((a-2,b-59,r+1,b),fill=INK,outline="#1c2a44")
    d.rectangle((a+3,b-54,r-3,b-6),fill="#54af78" if green else "#454a7f",outline=PALE)
    if green:
        for x in range(a+11,r-8,24):
            for v in (b-45,b-16):
                d.line((x-2,v,x+2,v),fill="#acf0a1")
                d.line((x,v-2,x,v+2),fill="#acf0a1")
    else:
        for v,c in [(b-39,"#7e7aad"),(b-33,"#e17b78"),(b-25,"#ffbc7a")]:
            d.rectangle((a+4,v,r-4,b-7),fill=c)
        d.ellipse((r-44,b-42,r-19,b-17),fill="#ffed9a")
        for i in range(a+4,r-14,11):
            n=speckle(i,y,4)
            v=b-15-n%19
            d.rectangle((i,v,i+10,b-7),fill="#27395b" if n%2 else "#2f4b67")
            for j in range(v+2,b-9,6):
                d.rectangle((i+2,j,i+3,j+2),fill=GOLD)
                if j%3:d.rectangle((i+6,j,i+7,j+2),fill="#9ababb")
        d.line((a+4,b-8,r-4,b-8),fill="#567897",width=3)
    for x in (a-2,r-10):
        d.rectangle((x,b-57,x+10,b),fill="#84374d",outline=INK)
        d.line((x+3,b-56,x+3,b-2),fill="#d9605f",width=3)
        d.line((x+1,b-12,x+9,b-12),fill=GOLD,width=2)
    d.line((a+1,b-3,r-1,b-3),fill=GOLD,width=2)


def star(d,x,y):
    u=x*16+8;v=y*16+8
    d.polygon([(u+i,v+j)for i,j in [(0,-7),(2,-2),(8,-2),(4,2),(5,7),(0,4),(-5,7),(-4,2),(-8,-2),(-2,-2)]],
              fill=GOLD,outline=WOOD)


@each([],[567])
def filming(p):
    p.data["unova_staging"]={"u2_studio":{"story":[15,9],"guest1":[13,9]}}
    p.data["unova_anchors"]["side1"]=[20,13]
    def set_dressing(pic,d,theme):
        from .hearthpieces import papers
        screen(d,11,6,9,True)
        clapper(d,119,67)
        papers(d,380,162,"#8f5366",True)
        for x in (6,23):
            u=x*16+11
            for i in (-5,5):
                d.ellipse((u+i-5,16,u+i+5,26),fill=INK,outline=GOLD)
                for j,k in ((-2,0),(2,0),(0,2),(0,-2)):d.point((u+i+j,21+k),fill=PALE)
        for x in (10,20):camera(d,x,10,x<15)
        for x in (13,15,17):star(d,x,9)
        for x in (10,20):
            u=x*16+8
            d.rectangle((u-4,35,u+4,110),fill="#465672",outline=INK)
            for y in (44,64,84):
                d.ellipse((u-7,y-7,u+7,y+7),fill="#f5ce74",outline=INK)
                d.ellipse((u-5,y-5,u+5,y+5),fill=PALE)
    dress(p,"宝可坞·摄影棚",(6,3,24,16),2,[(11,7,19,11),(14,12,16,16),(19,12,21,15)],
          [("work",6,4,3),("books",21,3,4),("drawers",22,5,3),
           ("exhibit",10,3,11),("sofa",6,12,3),
           ("sofa",22,11,3),("leaf",6,7),("leaf",24,14),("register",22,10,3)]+
          [("exhibit",10,y,11)for y in (4,5,6)]+[("exhibit",x,10) for x in (10,20)],
          "场记  ·  演员站在星标位置。第一次来先找哈奇库，之后到右手边找制片人挑剧本。",
          skip={(12,5)},service=[("场务","这条走道留给进出摄影棚的演员。"),
          ("摄影师","从这台取景器里看，绿色的墙可以变成一片海。"),
          ("助理","场记板上写着下一场戏的名字。"),("剪辑师","好结局会在影库里留下记录。")],
          details=set_dressing,spawn=(15,15),windows=[],zoom=1.56)
    assert p.data["unova_anchors"]["side1"]==[20,13]


@each([],[568])
def lobby(p):
    def reception(pic,d,theme):
        side_door(d,1,6,False)
        doorway(d,14,11)
        costumes(d,7,14,4)
        clapper(d,351,240)
        for x in (11,17):
            for y in (9,10):
                u=x*16+8;v=y*16+8
                d.ellipse((u-9,v-9,u+9,v+9),fill=INK,outline=GOLD)
                star(d,x,y)
        for x in (13,15):
            for y in (13,15,17,19):star(d,x,y)
    dress(p,"宝可坞·摄影楼",(2,3,26,20),3,[(13,12,15,20),(3,5,9,7),(19,13,23,17)],
          [("gallery",16,3,4),("exhibit",7,14,4),("drawers",3,3,4),("tv",8,3,2),("books",21,3,4),
           ("sofa",4,9,4),("leaf",2,11),("sofa",3,18,4),("leaf",7,18),
           ("gallery",10,10,9),("books",10,9,9),("register",20,7,5),("leaf",25,7),
           ("work",20,15,4),("sofa",20,19,4),("leaf",24,19)],
          "大厅公告  ·  星星地毯尽头是摄影棚。西门是专属更衣室，所有影片取得好结局后开放。",
          service=[("护卫","西侧是更衣室。"),("服装师","演员从这里领走戏服。"),
                   ("助理","制片人在里面的摄影棚。"),("接待员","取景完成后，去隔壁的放映厅看记录吧。"),
                   ("导演","正门进来，沿地上的星星就能到摄影棚。"),("道具师","机械道具也要留出足够的过道。")],
          subjects=[((8,14),"戏服按明天的场次排好了。服装师把每件衣服的尺寸都缝在领口里。")],
          extra={(1,6)},details=reception,spawn=(14,18),zoom=1.51)
    assert p.dry[5,2] and not p.dry[5,1] and not p.dry[7,1]


@each([],[586])
def wardrobe(p):
    def dressing(pic,d,theme):
        side_door(d,18,16,True)
        for x in (6,10,14):
            a=x*16+8
            d.rectangle((a-19,65,a+19,103),fill=INK,outline=GOLD)
            d.rectangle((a-15,69,a+15,97),fill="#8fbcd3")
            d.line((a-13,92,a+7,72),fill="#bfebe9",width=3)
            for i in range(-15,17,6):
                d.ellipse((a+i-1,65,a+i+1,67),fill=PALE)
                d.ellipse((a+i-1,99,a+i+1,101),fill=PALE)
        for x in (6,10,14):
            star(d,x,8)
            u=16*x+8
            for j,tone in enumerate(("#a76580","#d09772","#7dacb3")):
                a=u-10+10*j
                d.rectangle((a-3,96,a+3,103),fill=tone,outline=INK)
                d.rectangle((a-2,94,a+2,96),fill="#fcdcb3",outline=INK)
        costumes(d,15,13,3)
    dress(p,"宝可坞·专属更衣室",(3,5,17,17),3,[(6,9,14,13),(15,14,17,17)],
          [("exhibit",5,5,11),("exhibit",5,6,11),("leaf",3,5),("leaf",17,5),
           ("drawers",3,11,2),("exhibit",15,13,3),("sofa",5,15,4),("books",16,10,2),("leaf",4,15)],
          subjects=[((6,6),"左边镜框上夹着第一部作品的存根。"),((10,6),"灯泡下方贴着字条。辛苦了，每一个镜头都值得。"),((14,6),"化妆师把粉扑和油彩摆成一排。"),((16,13),"压轴戏穿过的戏服。袖子上还留着一点舞台的金粉。")],service=[
          ("化妆师","卸妆之后别忘了带上自己的东西。"),("服装师","专属的戏服已经预备好了。")],
          extra={(18,16)},details=dressing,spawn=(16,16),zoom=1.62)


@each([],[574])
def theater(p):
    def projection(pic,d,theme):
        screen(d,9,6,13)
        from .railway import number
        for side in (3,27):frame_counter(d,side,29)
        for j,y in enumerate((10,14,18,23)):
            for x in (10 if j==0 else 8,22):
                u=x*16+8
                d.rectangle((u-5,y*16-5,u+5,y*16+7),fill="#622f43",outline=GOLD)
                number(d,u+1,y*16+2,j+1,PALE)
        for x in (7,23):
            u=x*16+8
            for y in (4,6):
                d.rectangle((u-12,y*16-13,u+12,y*16+15),fill="#363952",outline=INK,width=2)
                for r,c in ((9,INK),(7,"#6f7b9b"),(4,"#272f4c"),(2,"#98aaba")):
                    d.ellipse((u-r,y*16+1-r,u+r,y*16+1+r),fill=c)
        for x in (14,16):
            for y in range(9,26,3):star(d,x,y)
        for side in (3,26):
            for j in (6,12,18,25):
                u=side*16+8;v=j*16
                d.rounded_rectangle((u-20,v-34,u+20,v+10),3,fill=INK,outline=GOLD)
                d.rectangle((u-17,v-32,u+17,v+6),fill=["#555893","#427568","#9f573d","#3d728d"][j%5-1])
                d.rectangle((u-11,v-22,u+11,v),fill=INK)
                star(d,side,j-1)
                for h in (v-29,v+3):d.line((u-12,h,u+10,h),fill=PALE,width=2)
        for x in (10,19):camera(d,x,22,x<15)
    for x,y,gfx,who,line in [
        (9,9,76,"放映员","要看看上映记录吗？"),(10,20,48,"观众","这部电影里有我认识的人。"),
        (7,16,22,"观众","前排的座位能看清更多细节。"),(21,20,29,"影迷","下一部打算拍什么故事？"),
        (22,13,153,"观众","我专门挑了个靠边的位置。"),(9,25,51,"观众","这场看完我还想再看一次。"),
        (13,15,30,"影迷","我在等那部续集。"),(29,11,19,"影迷","海报和银幕上的颜色真不一样。"),
        (18,17,20,"观众","散场后一起去海边走走吧。"),(18,26,20,"观众","放映员在靠近银幕的左手边。"),
        (27,5,19,"影迷","海报上的金星画得真大。"),(23,24,98,"检票员","慢走，欢迎再来。")]:
        inside(p,x,y,gfx,who,line)
        if x==9 and y==9:p.npcs[-1]["film_archive"]=True
    seats=[("sofa",x+cut,y,5-cut)for x in [8,18]for y in (10,14,18,23)
           for cut in (2 if (x,y)==(8,10) else 0,)]
    signs=[("exhibit",x,y,3)for x in (2,25)for y in (6,12,18,25)]
    dress(p,"宝可坞·放映厅",(1,3,29,30),("#e7d3b3","#644651","#a64952","#f6bd81","plank"),
          [(14,7,16,30),(6,27,24,29),(5,7,6,26),(24,7,25,24)],
          [("exhibit",7,y,17)for y in (3,4,5,6)]+[("leaf",1,3),("leaf",29,3),
          ("register",7,8,3),("exhibit",10,22),("exhibit",19,22),("leaf",5,28),("leaf",25,28),
          ("register",2,29,3),("register",26,29,3)]+seats+signs,
          service=[("影迷","这里还有空位，坐前排还是后排？"),("观众","那位参演的船长来自立涌市。")],
          skip={(1,3),(2,3),(20,6),(15,4),(4,8),(17,22),(11,28),(8,6),(29,16),(1,12),(1,21),(28,22)},
          details=projection,windows=[],spawn=(15,29),zoom=1.42)

def costumes(d,x,y,n):
    # Leave the hanger at eye height with its caster inside the collision row.
    a=x*16+2;b=y*16+10;end=a+16*n-5
    d.rounded_rectangle((a-2,b-4,end+2,b+3),2,fill="#754e4a",outline=INK)
    d.line((a,b-30,end,b-30),fill=INK,width=3)
    d.line((a,b-30,end,b-30),fill="#f8d596")
    for u in (a,end):
        d.line((u,b-31,u,b-1),fill=INK,width=3)
        d.line((u,b-31,u,b-2),fill="#9f8080")
        d.ellipse((u-2,b,u+2,b+4),fill=INK)
    for i,c in enumerate(["#2f768d","#8d6399","#bc604d","#e4ad57"][:n]):
        u=a+6+i*16
        d.line((u-2,b-28,u-1,b-32,u+2,b-31,u,b-25),fill=INK)
        d.polygon([(u-7,b-21),(u-1,b-26),(u+3,b-26),(u+8,b-22),(u+6,b-15),
                   (u+4,b-16),(u+6,b-5),(u-5,b-5),(u-3,b-16),(u-6,b-15)],fill=c,outline=INK)
        d.line((u-2,b-25,u+1,b-21,u+4,b-25),fill=PALE,width=2)
        d.line((u-2,b-14,u+4,b-14),fill=GOLD,width=2)
        d.line((u+2,b-12,u+2,b-7),fill=PALE)


def clapper(d,u,v):
    d.rectangle((u-9,v-6,u+9,v+5),fill=INK,outline="#724644")
    for i in range(-9,7,5):
        d.line((u+i,v-5,u+i+2,v-3),fill=PALE,width=2)
    for y in (v-1,v+2):d.line((u-5,y,u+6,y),fill="#d6dcee")
    d.line((u+1,v,u+1,v+4),fill=PALE)


def frame_counter(d,x,y):
    u=x*16+6;v=y*16-3
    for i in (-1,1):
        d.rectangle((u-7+8*i,v-3,u+7+8*i,v+5),fill="#c06455",outline=INK)
        for j in range(3):d.ellipse((u+8*i+j*4-6,v-6,u+8*i+j*4-1,v),fill=PALE,outline=WOOD)
        d.line((u+8*i-6,v+1,u+8*i+5,v+1),fill=GOLD)
