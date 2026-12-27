"""Nursery reception, medicine hatch and view into a real boarding pen."""
from .galar_rooms import Room,interior
from .shops import JADE,BAMBOO,COIN,RUBY,DENIM
from .habitation import wood,INK,PALE,GOLD,clock
from .centers import reception
from .tiles import speckle
from .ohana import cartons


def padded(d,x,y,w,h,gate,farm):
    l=x*16;t=y*16;r=(x+w)*16-1;b=(y+h)*16-1
    mat,fill,dash=("#73ae6b","#9ed06c","#d7e78b") if farm else ("#5caeac","#80cfbb","#bff0ce")
    d.rounded_rectangle((l-3,t-2,r+3,b+1),16,fill=mat,outline=INK,width=2)
    d.rounded_rectangle((l+8,t+7,r-8,b-7),12,fill=fill,outline=dash,width=2)
    for j in range(t+15,b-12,10):
        for i in range(l+15,r-14,9):
            k=speckle(i,j,gate)
            if k%5==1:d.line((i,j,i+2,j+2,i+5,j-1),dash)
            if k%23==1:d.line((i,j+3,i+3,j+3),mat)
    # Keep the travelling lanes clear. Bowls and playthings are on the
    # inside edge of the fence, with a flat paw print on the centre mat.
    a=(l+r)//2;v=(t+b)//2
    shade="#85bf6d" if farm else "#6dc4b4"
    d.ellipse((a-10,v-1,a+10,v+11),fill=shade)
    for dx,dy in ((-12,-2),(-5,-9),(5,-9),(12,-2)):
        d.ellipse((a+dx-3,v+dy-4,a+dx+3,v+dy+3),fill=shade)
    for i,col in enumerate(("#e08b62","#7296b7")):
        x=l+23+18*i;y=t+21
        d.ellipse((x-8,y,x+8,y+6),fill=mat)
        d.pieslice((x-8,y-6,x+8,y+6),0,180,fill=col,outline=INK)
        d.ellipse((x-7,y-3,x+7,y+2),fill="#b17d53" if i==0 else "#8ae1ec",outline=INK)
        for dx in (-3,0,4):d.line((x+dx,y-1,x+dx+1,y-1),PALE)
    x=r-26;y=t+21
    d.ellipse((x-7,y+3,x+11,y+8),fill=mat)
    d.ellipse((x-7,y-7,x+7,y+7),fill="#ffd56b",outline=INK)
    d.arc((x-15,y-7,x+3,y+12),268,374,fill="#c6614f" if farm else "#4570ad",width=4)
    d.line((x-4,y-3,x-2,y-5,x,y-5),PALE,width=2)
    for side in (l+8,r-8):
        wood(d,side-5,t+6,side+5,b-7)
        for j in range(t+16,b-15,16):
            d.rounded_rectangle((side-6,j-5,side+6,j+5),3,"#bf8353",INK)
            d.line((side-4,j-3,side+4,j-3),GOLD)
    for j in (t+6,b-8):
        for i in range(l+7,r,15):
            d.rectangle((i-4,j-7,i+4,j+7),fill="#bf8353",outline=INK)
        wood(d,l+6,j-5,r-7,j+2)
        for i in (l+8,r-8):
            d.ellipse((i-8,j-8,i+8,j+8),fill="#eaaf64",outline=INK,width=2)
            d.ellipse((i-4,j-4,i+4,j+4),fill=GOLD,outline="#8f5943")
    c=gate*16+8
    wood(d,c-18,b-18,c+18,b)
    d.rectangle((c-3,b-23,c+3,b-16),fill=GOLD,outline=INK)
    d.ellipse((c-3,b-7,c+3,b-1),fill="#ffc64a",outline=INK)
    d.polygon(((c-9,b-6),(c-5,b-17),(c+5,b-17),(c+9,b-6)),fill="#ffbd48",outline=INK)
    d.line((c-6,b-8,c-3,b-16,c,b-16),PALE,width=2)
    # Tiny paw marks point to the bell, on the public side of the railing.
    for i in (-13,13):
        for dx,dy,s in [(0,17,3),(-4,12,1),(0,11,1),(4,12,1)]:
            d.ellipse((c+i+dx-s,b+dy-s,c+i+dx+s,b+dy+s),mat)


def playpen(r,x,y,w,h,gate,farm):
    r.block(x,y,x+w-1,y+h-1)
    r.paint(padded,x,y,w,h,gate,farm)
    r.p.data["ranch_pens"]=[dict(at=[gate,y+h-1],bounds=[x+1,y+1,x+w-2,y+h-2],stock=[])]
    r.read(gate,y+h-1,"敲响这里的铜铃，寄放的伙伴会跑过来。",pen_bell=True)
    r.p.points((gate,y+h))


@interior("galar_5_nursery_room",27,19)
def nursery(p):
    theme=BAMBOO
    p.data["hoenn_art"]["field_framing"]={"zoom":1.65}
    r=Room(p,(1,3,25,17),theme,[(5,2),(9,2),(14,3),(21,3)],floor="teak")
    r.entry(6,17)
    r.mat((5,13,8,16),1)
    r.mat((2,7,4,8),2,RUBY)
    r.mat((12,11,23,13),0,theme)
    r.mat((6,4,10,7),2,COIN)
    r.block(1,3,5,4)
    r.block(2,6,4,6,counter=True)
    r.paint(reception,3,5)
    p.people((3,5))
    r.library(7,3,4)
    r.pc(10,11)
    r.desk(4,11,5)
    r.paint(clock,203,29)
    r.plants((1,9),(3,11),(11,7),(12,10),(25,10),(24,3),(9,15),(1,17),(25,17),
             kind=1)
    r.wares(1,13,3,"honey")
    r.wares(13,3,4,"herbs")
    r.couch(14,15,4)
    r.desk(20,15,3,kind=0,service=False)
    r.paint(cartons,20,15,2)
    playpen(r,13,5,11,6,18,True)
    p.visitor(6,10,"寄放屋店员","woman","要让伙伴在这儿住一段时间吗？")
    p.npcs[-1].update(regional_nursery=True)
    r.read(4,11,"寄放伙伴每只５００元，领回免费。等级保持不变。东边软垫上的铜铃可以唤来寄放在本店的伙伴。")
    r.read(9,3,"伙伴们的寄放记录按店保管。在别的地区旅行，也会算进一起走过的步数。")
    p.visitor(17,14,"牧场主","man","要去桥间空地的店也行。别忘了回来这边领你的伙伴。","up")
    p.points((6,12),(3,7),(10,12))


@interior("galar_bridge_nursery_room",27,19)
def field(p):
    p.data["hoenn_art"]["field_framing"]={"zoom":1.65}
    r=Room(p,(1,3,25,17),JADE,[(3,4),(9,4),(15,2),(21,2)],floor="quay")
    r.entry(15,17)
    r.mat((14,13,17,16),1)
    r.mat((20,7,22,8),2,RUBY)
    r.mat((4,12,12,13),0)
    r.mat((16,7,18,9),1,DENIM)
    r.block(19,3,23,4)
    r.block(20,6,22,6,counter=True)
    r.paint(reception,21,5)
    p.people((21,5))
    r.library(14,3,4)
    r.pc(15,11)
    r.desk(17,11,5,1)
    r.desk(22,10,2,0,service=False)
    r.paint(clock,309,27)
    r.plants((1,3),(8,4),(13,6),(13,11),(25,4),(25,11),(13,16),(18,16),(1,17),(25,17))
    r.wares(1,14,3,"berry")
    r.wares(10,3,3,"blooms")
    r.couch(7,16,5)
    r.couch(20,13,4)
    r.desk(20,15,3,kind=0,service=False)
    r.paint(cartons,20,15,2)
    playpen(r,2,5,11,7,8,False)
    p.visitor(19,10,"寄放屋店员","woman","要让伙伴在这儿住一段时间吗？")
    p.npcs[-1].update(regional_nursery=True)
    r.read(2,5,"橙色碗里盛着干粮，旁边的蓝色碗里装的是清水。")
    r.read(21,11,"每只寄放费５００元，领回免费。伙伴在软垫上玩耍时不会升级。按响西侧的铜铃就能见到它们。")
    r.read(15,3,"隔壁贴着手写的字条，提醒店员不要把两家店的记录混在一起。")
    p.visitor(7,14,"寄放屋常客","lass","从桥下跑一圈回来，有时就能听见店里传来好消息。","up")
    p.visitor(16,7,"围裙学徒","schoolkid","看到伙伴们在玩球，我也想一起玩。","left")
    p.points((19,12),(21,7),(15,12))
