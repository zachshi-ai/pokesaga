"""Check the installed edge layers, including winter and the shared inlet."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from fieldcraft.native import local
from fieldcraft.perimeter import EDGES,INLET,GATES
from fieldcraft.plan import ROOT


def raster(row):
    with Image.open(ROOT/row[0][6:]) as pic:
        assert pic.getchannel("A").getextrema()==(255,255),row
        return np.asarray(pic)


def run():
    count=frost=lanes=0
    patches={}
    for key,sides in EDGES.items():
        region,name=key.split("_",1)
        doc=json.loads(local(region,name).read_bytes())
        layout=doc["hoenn_art"]
        width,height=[16*x for x in doc["size"]]
        x,y,r,b=layout["camera_bounds"]
        assert (width,height)==tuple(16*i for i in doc["physics"]["size"])
        for side in sides:
            name0=key+"-rim-band-"+side+".png"
            matches=[a for a in layout["street_pages"] if Path(a[0]).name==name0]
            assert len(matches)==1,key
            row=matches[0]
            patch=raster(row)
            l,t=row[1:]
            box=l,t,l+patch.shape[1],t+patch.shape[0]
            expect={"W":(x,min(y,0),0,height),"E":(width,min(y,0),r,height),
                    "S":(min(x,0),height,max(width,r),b)}[side]
            if key=="b2_floccesy" and side=="E":expect=(width,0,r,height)
            assert box==expect,(key,side,box,expect)
            if "unova_drifts" in doc:
                ice=raster([layout["frost_pages"][row[0]]])
                assert ice.shape==patch.shape and not np.array_equal(ice,patch)
                frost+=1
            if key in INLET:patches[key,side]=patch
            count+=1
        if region=="sinnoh" and name in GATES:
            west=name in ("jubilife","209")
            threshold=sorted(q["at"] for q in doc["warps"] if q["trigger"]==("left" if west else "right")
                             and q["at"][0]==(0 if west else width//16-1))
            assert [v for _,v in threshold]==[GATES[name],GATES[name]+1]
            assert (-x if west else r-width)>=128
            lanes+=len(threshold)
    # The reverse transfer changes draw order. A single unmatched pixel
    # produces a flicker when surfing around the corner.
    south=patches["b2_driftveil","S"]
    for side,x in (("W",0),("E",67*16)):
        other=patches["b2_pwt",side][:48]
        assert np.array_equal(other,south[:,x:x+48]),side
    assert lanes==12 and frost==6
    print(f"FIELD RIMS PASS maps={len(EDGES)} strips={count} winter={frost} gate_lanes={lanes} corners=2")


if __name__=="__main__":run()
