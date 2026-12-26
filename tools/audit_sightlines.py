#!/usr/bin/env python3
"""Check the sight line at an NPC's face before the player comes close.

The hero can fade foreground art when standing behind it. A guide or a
guard on a threshold has to be visible even from farther away. Combine
props exactly at their anchors and compare only objects in front of the
evaluated tile. This is a conservative art check, not a playthrough.
"""
import argparse
from collections import defaultdict,Counter
from functools import lru_cache
import json
from pathlib import Path
import numpy as np
from fieldcraft.plan import actors,read
from fieldcraft.tiles import sprite,ROOT


REGIONS={
    "sinnoh":["platinum_native/maps","platinum_native/flower","regions/distortion/maps"],
    "bw":["unova_native/bw"],"b2":["unova_native/b2"],
    "kalos":["regions/kalos/maps"],
    "alola":["regions/alola/maps","regions/aether/maps","regions/ultra/maps"],
    "galar":["regions/galar/maps","regions/armor/maps","regions/crown/maps"]}
CATALOG=read("emerald_fields")


@lru_cache(None)
def opacity(key,shade):
    a=np.array(sprite(key))
    if shade:a[a[:,:,:3].max(2)==0,3]=0
    return a[:,:,3]


def locate(m,art,cast):
    check=defaultdict(dict)
    def mark(at,kind,identity):
        if not at:return
        x,y=map(int,at)
        if 0<=x<m["size"][0] and 0<=y<m["size"][1]:
            check[y][x,kind]=identity
    for n in m.get("npcs",[]):
        if n.get("native_fixture"):continue
        mark(n.get("at"),"actor",n.get("local_id") or n.get("name") or n.get("id","npc"))
    for x,y in actors()[m["id"]]:mark((x,y),"actor","cast")
    for pos,who in cast.items():mark(pos,"actor",who)
    for n in m.get("warps",[]):
        x,y=n["at"]
        mark((x,y+int(n.get("trigger")=="door")),"access",n.get("trigger","step"))
    mark(m.get("spawn"),"entry","spawn")
    return check


def test(m,casts):
    art=m.get("hoenn_art") or CATALOG["maps"].get(m["region"]+"/"+m["id"],{})
    check=locate(m,art,casts)
    covers={}
    for name,x,y,*custom in art.get("p",[])+art.get("street_props",[]):
        dx,dy=custom[0] if custom else CATALOG["anchors"][name]
        if dy<=16:continue
        left=16*x+8-dx
        top=16*y+16-dy
        mask=opacity(name,name in art.get("shadow_models",[]))
        h,w=mask.shape
        for j in range(max(0,top//16),min(y,(top+h+24)//16+1)):
            if j not in check:continue
            for (i,kind),who in check[j].items():
                # Twelve pixels across, from just below the cap to the waist.
                x1=16*i+2-left
                y1=16*j-5-top
                if x1>=w or x1+12<=0 or y1>=h or y1+16<=0:continue
                src=mask[max(0,y1):y1+16,max(0,x1):x1+12]
                if not np.any(src):continue
                pos=(i,j,kind,who)
                dst,parts=covers.setdefault(pos,(np.zeros((16,12),np.uint8),[]))
                a,b=max(0,-x1),max(0,-y1)
                hh,ww=src.shape
                field=dst[b:b+hh,a:a+ww]
                np.maximum(src,field,out=field)
                if src.max()>=160:parts.append([Path(name).stem,x,y])
    counts=Counter(k for row in check.values() for x,k in row)
    results=[]
    for spot,(patch,parts) in covers.items():
        covered=round(float((patch>=160).mean())*100)
        if covered>=20:results.append([m["id"],*spot,covered,parts])
    return counts,results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report",type=Path)
    parser.add_argument("--cast",action="append",default=[],type=Path,
                        help="JSON audit from test_field_contacts.gd")
    parser.add_argument("--regions",nargs="+",choices=REGIONS,default=list(REGIONS))
    args=parser.parse_args()
    casts=defaultdict(dict)
    for path in args.cast:
        for key,mid,stage,at,person,name,_,_ in json.loads(path.read_bytes()):
            if person not in ("sign","panel","poster","console"):
                casts[key,mid][tuple(at)]=person or name
    audit={}
    for key in args.regions:
        result=[]
        total=Counter()
        for folder in REGIONS[key]:
            for path in sorted((ROOT/"content"/folder).glob("*.json")):
                m=json.loads(path.read_bytes())
                if not m.get("size") or m.get("platinum_technical") or m.get("unova_technical"):continue
                m.setdefault("id",path.stem)
                m.setdefault("region",path.stem.split("_",1)[0])
                counts,hits=test(m,casts[key,m["id"]])
                total["maps"]+=1
                total.update(counts)
                result.extend(hits)
        audit[key]=dict(counts=dict(total),hits=result)
        print(key,dict(total),"50%+",dict(Counter(row[3] for row in result if row[5]>=50)))
    args.report.write_text(json.dumps(audit,ensure_ascii=False)+"\n")


if __name__=="__main__":main()
