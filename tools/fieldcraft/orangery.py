"""Backlot's walled garden. Keep the grass on the accessible side of
the retaining wall. Both record stands can be read from the central walk.
"""
from PIL import ImageDraw
from .borders import daisies
from .sidewalks import round_tree,blossom
from .habitation import exhibit


def gate(_,doc):
    # There are two usable thresholds, both on the north face of the
    # roof. The former fallback tile was inside the ornamental grounds.
    if doc["spawn"]==[14,27]:
        doc.update(platinum_previous_spawn=[14,27],spawn=[14,24])
    assert doc["spawn"]==[14,24]


def record(p):
    for x,key,text in [(12,"current","观察簿的头一页还空着。门边贴了张字条，想听后院的事，就到东边的办公室找我。"),
                       (17,"previous","旧记录那一页还空着。风把夹在里面的花瓣吹到了台阶上。")]:
        exhibit(p,x,22,text)
        p.objects[-1]["estate_record"]=key
    p.depth.append(orangery)


def topiary(d,x,y):
    d.ellipse((x-9,y-5,x+9,y+1),fill="#447559")
    d.polygon([(x-6,y-10),(x+6,y-10),(x+3,y-1),(x-3,y-1)],fill="#c97c52",outline="#66454a")
    d.rectangle((x-7,y-10,x+7,y-7),fill="#f8bd72",outline="#694640")
    d.line((x-5,y-9,x+3,y-9),fill="#fff7b6")
    d.line((x-3,y-6,x-2,y-3),fill="#f6be72")
    d.rectangle((x-1,y-16,x+1,y-10),fill="#6a5134")
    for j,r in enumerate([8,7,5,3]):
        v=y-17-j*6
        d.ellipse((x-r,v-r,x+r,v+4),fill="#397b3d",outline="#244b44")
        d.ellipse((x-r+1,v-r+1,x+r-2,v+1),fill="#7abf58")
        d.line((x-r+2,v-2,x-1,v-r+2),fill="#c7ee75",width=2)


def placard(d,x,y,ink):
    u,v=x*16+8,y*16+6
    d.ellipse((u-7,v+3,u+7,v+9),fill="#4a815e")
    d.rectangle((u-5,v+4,u+5,v+8),fill="#bb8b57",outline="#694a45")
    d.line((u-3,v+6,u+1,v+6),fill="#f2c783")
    d.rounded_rectangle((u-8,v-7,u+7,v+5),2,fill="#9b6748",outline="#513e47")
    d.rectangle((u-7,v-6,u+6,v+3),fill="#f2c583")
    d.rectangle((u-6,v-5,u+5,v+2),fill="#fff5c6")
    d.rectangle((u-5,v-4,u-3,v+1),fill=ink)
    for j in [-4,-2,0]:d.line((u-1,v+j,u+3-(j==0),v+j),fill="#9a735e")


def orangery(pic):
    d=ImageDraw.Draw(pic)
    # Twin lines of clipped trees frame the upper lawn. Low flowers on
    # the inside wall leave the exact top and sides of the grass readable.
    for x in range(158,348,29):
        round_tree(d,x,86,"juniper",3 if x%2 else 1)
    for x in range(158,340,14):daisies(d,x,106,3 if x%4 else 2)
    for u,v,n in [(128,150,3),(370,153,3),(128,254,3),(353,248,1)]:
        for i in range(n):round_tree(d,u,v+28*i,"bay",1 if i%2 else 0)
    for x in [172,193,214,265,286,307]:
        daisies(d,x,316,2 if x in (214,265) else 3)
    for x in [195,284]:
        topiary(d,x,355)
        for y in [382,396,409]:daisies(d,x,y,3)
    placard(d,12,22,"#c65151")
    placard(d,17,22,"#6d7cae")
    # Unreachable tiers step back from the centre. Use generous spacing
    # between the orchard trees outside the wall rather than a solid rim.
    for x,y,n in [(52,89,4),(29,202,3),(470,120,4),(489,237,3)]:
        for i in range(n):round_tree(d,x-7*(i%2),y+i*32,"beech",3 if i%2 else 0)
    for x,y,dx in [(156,384,1),(325,386,-1),(162,450,-1),(319,450,1)]:
        for i in range(3):blossom(d,x+dx*i*6,y-8-i%2*3,1)



def lawn(p):
    # Include the two small clearings in the marked itineraries without
    # turning the other terraces into usable lawns behind the wall.
    from scipy.ndimage import label
    zone,_=label(p.dry)
    field=zone==zone[24,14]
    assert zone[24,14] and not field[27,14]
    assert p.encounters.sum()==109 and field[p.encounters].all()
    return field
