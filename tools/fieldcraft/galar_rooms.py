"""Galar: room dimensions, thresholds and shared furnishings."""
from .plan import Plan
from .towns import TOWNS
from .ohana import House
from .habitation import doormat
from .domestic import stock
from .clinics import shelf


def interior(mid,w,h,floor="plank",*,spawn=None):
    """Give rooms sharing a donor floor their own scene, collision and doors."""
    def add(fn):
        def build(data):
            data["size"]=[w,h]
            if spawn:data["spawn"]=list(spawn)
            data["hoenn_art"]["scene"]=[f"res://assets/street_layers/rooms/{mid}.png",0,0]
            data.pop("art_props",None)
            p=Plan(mid,data,"wall",floor,"iron")
            p.indoor=True
            fn(p)
            return p
        if mid in TOWNS:raise ValueError(("two room plans",mid))
        TOWNS[mid]=build
        return fn
    return add


class Room(House):
    def entry(self,x,y,*,target=None,home=True):
        """Preserve a directional doorstep: a stationary player on the
        mat can still move sideways. Only a step out of the house exits.
        """
        p=self.p
        if target is None:target=p.warps[0]["to"]["map"]
        doors=[w for w in p.warps if w["to"]["map"]==target]
        if not doors or any(w.get("trigger")!="down" for w in doors):
            raise ValueError((p.id,"not a south doorway",target))
        for j,w in enumerate(doors):
            w["at"]=[x+j,y]
            p.doorsteps.add((x+j,y-1))
        p.square(p.path,(x,y-1,x+len(doors)-1,y))
        self.paint(doormat,x,y,len(doors),self.theme)
        point=(x+len(doors)//2,y-1)
        p.exits[target]=(point,"up")
        if home:
            p.spawn=point
            p.data["spawn"]=list(point)

    def wares(self,x,y,w,kind):
        self.block(x,y,x+w-1,y)
        self.paint(stock,x,y,w,kind)

    def sundries(self,x,y,w):
        self.block(x,y,x+w-1,y)
        self.paint(shelf,x,y,w,self.p.salt+x+19*y)
