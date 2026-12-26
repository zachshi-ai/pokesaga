"""Visible, pushable field stones. A puzzle socket is exactly two by two
tiles. Connected components can join neighbours that touch along a side.
"""
import json
from PIL import Image,ImageDraw
from .plan import ROOT,write_json
from .bungalows import FOLDER


def normalize(doc):
    ph=doc["physics"]
    if not ph.get("strength_pits"):return
    for rock in doc.get("objects",[]):
        if rock["kind"]=="boulder":rock.pop("native_fixture",None)
    holes={(i,j)for r in ph["strength_pits"] for i,j in r}
    if doc["id"].endswith("_zone_334"):
        # Single hole flag inside the solid wall. No adjacent approach,
        # and no fourth boulder. Restore the cliff collision here.
        if (22,23) in holes:
            assert all(ph["collision"][y][x]for x,y in [(21,23),(23,23),(22,22),(22,24)])
            ph["collision"][23][22]=1
            ph["hole"][23][22]=0
            holes.remove((22,23))
    groups=[]
    while holes:
        x,y=min(holes,key=lambda p:(p[1],p[0]))
        batch=[(x+i,y+j) for j in range(2)for i in range(2)]
        if not set(batch)<=holes:raise ValueError((doc["id"],batch))
        holes-=set(batch)
        groups.append([list(pt) for pt in batch])
    if len(groups)!=sum(r["kind"]=="boulder" for r in doc["objects"]):
        raise ValueError((doc["id"],"stone count"))
    ph["strength_pits"]=groups
    # The eastern tunnel has no standing tile below its boulder, the
    # temple stone cannot turn at the balustrade, and a second, painted
    # rock blocked the route across the south terrace. Restore a single
    # shoulder for each push. The rest of the rock walls remain solid.
    repair={"unova_b2_zone_509":(23,19),"unova_b2_zone_594":(50,16),
            "unova_23":(34,24)}.get(doc["id"])
    if repair:
        x,y=repair
        assert not any(ph[key][y][x] for key in ("ledge","hole","water") if key in ph)
        ph["collision"][y][x]=0


def prepare():
    for f in sorted((ROOT/"content/unova_native").glob("*/*.json")):
        doc=json.loads(f.read_bytes())
        if doc.get("physics",{}).get("strength_pits"):
            normalize(doc)
            write_json(f,doc)
    create()


def pit(filled):
    # Full cover under the edge also hides any old dark square at the
    # foot of a sloped ledge. The centre is walkable after the push.
    pic=Image.new("RGBA",(32,32),"#976c4f")
    d=ImageDraw.Draw(pic)
    for y in range(32):
        h=(y*7)%3
        for x in range((y*3)%7,32,7):
            d.line((x,y,min(31,x+h),y),fill="#c29265")
    for n,color in enumerate(["#685044","#ebc28b","#483848","#24253a"]):
        d.rounded_rectangle((n,n,31-n,31-n),5,fill=color)
    for a in range(5,29,5):
        d.line((a,3,a+2,5),fill="#53404a",width=2)
        d.line((a,29,a+1,29),fill="#f9d18a")
    if filled:
        d.rounded_rectangle((2,3,29,29),5,fill="#81756b",outline="#4f4248")
        d.rounded_rectangle((3,2,28,25),6,fill="#bcad95",outline="#e7d1a5")
        d.line([(4,6),(9,3),(22,3)],fill="#faedbb",width=2)
        d.line([(22,23),(27,20),(27,9)],fill="#9a8a7b",width=2)
        for x,y in [(7,13),(19,19),(20,6),(14,7),(12,21),(24,14),(8,19)]:
            d.line((x,y,x+2,y),fill="#9b8370")
            d.point((x,y+1),fill="#dbca9c")
    return pic


def create():
    FOLDER.mkdir(parents=True,exist_ok=True)
    for m in (False,True):
        pit(m).save(FOLDER/("stone_set.png" if m else "stone_socket.png"))
    im=Image.new("RGBA",(22,24))
    d=ImageDraw.Draw(im)
    d.ellipse((0,16,21,23),fill=(35,29,52,108))
    d.polygon([(0,12),(2,6),(7,1),(14,1),(20,6),(21,15),(19,20),(14,22),(5,21),(1,18)],fill="#403343")
    d.polygon([(2,10),(4,5),(8,2),(14,2),(19,7),(20,15),(17,19),(11,20),(4,19),(1,16)],fill="#786356")
    d.polygon([(2,10),(5,5),(11,2),(15,3),(17,8),(14,15),(6,16),(2,14)],fill="#b99869")
    d.polygon([(3,9),(7,3),(13,2),(15,5),(12,9),(6,11)],fill="#e4c48c")
    d.line([(4,8),(7,4),(11,3)],fill="#f9e4ac",width=2)
    d.line([(19,15),(16,18),(10,19),(5,18)],fill="#945f43")
    d.line([(11,14),(14,13),(16,9)],fill="#c8a770")
    d.point((8,12),fill="#8b6954")
    d.line((9,18,13,18),fill="#c1a478")
    im.save(FOLDER/"stone_round.png")


if __name__=="__main__":
    prepare()
