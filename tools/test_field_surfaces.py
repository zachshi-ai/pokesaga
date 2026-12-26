"""Hard floors meet without corners of background grass cutting through the join."""
from fieldcraft.plan import Plan
from fieldcraft.tiles import BOND, surface


def pavement_corner(floor, walk):
    doc={"size":[4,4],"spawn":[0,0],"warps":[],"npcs":[],"objects":[],"hoenn_art":{"p":[]}}
    p=Plan("join",doc,base="lawn",cast=set())
    p.reserved=set()
    p.box(floor,(0,0,3,3))
    # A plaza inset into a street. Four convex and four concave corners.
    p.square(walk,(1,1,2,2))
    colors={v for mat in (floor,walk) for i in range(8) for v in surface(mat,i).getdata()}
    stray=set(p.render().getdata())-colors
    if stray:raise AssertionError(("leaking corner",floor,walk,sorted(stray)[:3]))
    p.road[:,:]=walk
    p.road[1:3,1:3]=""
    stray=set(p.render().getdata())-colors
    if stray:raise AssertionError(("leaking island",floor,walk,sorted(stray)[:3]))
    p.road[:,:]=""
    p.square(walk,(1,1,2,2))
    # The loose paving of an outer corner surrounded by real grass
    # still keeps its transition and does not consume neighbouring cells.
    p.land[:,:]="lawn"
    grass=set(v for i in range(8) for v in surface("lawn",i).getdata())
    picture=p.render()
    if picture.getpixel((16,16)) not in grass or picture.getpixel((15,15)) not in grass:
        raise AssertionError(("lost verge",walk))


def main():
    for floor in BOND:
        for walk in BOND:pavement_corner(floor,walk)
    print("PAVING PASS",len(BOND)**2,"joins with grass verges")


if __name__=="__main__":
    main()
