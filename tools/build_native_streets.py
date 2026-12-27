#!/usr/bin/env python3
"""Build pedestrian layers from local geometry. No source checkout or game ROM is needed."""
from argparse import ArgumentParser
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw

from fieldcraft.native import BUILDERS,atlas_indices
from fieldcraft.plan import ROOT,write_json,pack,sprite
import fieldcraft.sinnoh
import fieldcraft.outlook
import fieldcraft.matrix_links
import fieldcraft.perimeter
import fieldcraft.springs
import fieldcraft.nursery
import fieldcraft.fontaines
import fieldcraft.depots
import fieldcraft.mainstreet
import fieldcraft.parterre
import fieldcraft.tarmac
import fieldcraft.galleria
import fieldcraft.windworks
import fieldcraft.sinnoh_paths
import fieldcraft.lakes
import fieldcraft.parks
import fieldcraft.caverns
import fieldcraft.vaults
import fieldcraft.adits
import fieldcraft.fuego
import fieldcraft.chateau
import fieldcraft.summits
import fieldcraft.passes
import fieldcraft.coronet
import fieldcraft.rift
import fieldcraft.interiors
import fieldcraft.clinics
import fieldcraft.gatehouses
import fieldcraft.domestic
import fieldcraft.cottages
import fieldcraft.flats
import fieldcraft.emporium
import fieldcraft.broadcast
import fieldcraft.lakeside
import fieldcraft.community
import fieldcraft.switchboard
import fieldcraft.manor
import fieldcraft.memorial
import fieldcraft.ballroom
import fieldcraft.galactic
import fieldcraft.gymnasia
import fieldcraft.tidepool
import fieldcraft.armatures
import fieldcraft.gantry
import fieldcraft.dojo
import fieldcraft.snowcourse
import fieldcraft.laurels
import fieldcraft.lodging
import fieldcraft.podium
import fieldcraft.monuments
import fieldcraft.corners
import fieldcraft.wetland
import fieldcraft.urban
import fieldcraft.terraces
import fieldcraft.districts
import fieldcraft.entrances
import fieldcraft.east_unova
import fieldcraft.studio
import fieldcraft.moorings
import fieldcraft.headwaters
import fieldcraft.family
import fieldcraft.offices
import fieldcraft.neighborhoods
import fieldcraft.academy
import fieldcraft.courts
import fieldcraft.platforms
import fieldcraft.hive
import fieldcraft.liner
import fieldcraft.join_avenue
import fieldcraft.soundstage
import fieldcraft.palace
import fieldcraft.frigate
import fieldcraft.seals
import fieldcraft.crags
import fieldcraft.chiffon
import fieldcraft.arrondissements
import fieldcraft.parfum
import fieldcraft.pavillon
import fieldcraft.calanques
import fieldcraft.maisons
import fieldcraft.arenas
import fieldcraft.geosenge
import fieldcraft.mirrors
import fieldcraft.granite
import fieldcraft.cableway
import fieldcraft.fen
import fieldcraft.prism
import fieldcraft.bracken
import fieldcraft.snowline
import fieldcraft.gnomon
import fieldcraft.ignition
import fieldcraft.sidings
import fieldcraft.boreal
import fieldcraft.escarpment
import fieldcraft.coronation
import fieldcraft.kiloude
import fieldcraft.richissime
import fieldcraft.galerie
import fieldcraft.backstreets
import fieldcraft.atelier
import fieldcraft.brasserie
import fieldcraft.passages
import fieldcraft.photographie
import fieldcraft.cafes
import fieldcraft.mansard
import fieldcraft.quays
import fieldcraft.spokes
import fieldcraft.avenues
import fieldcraft.airstrip
import fieldcraft.east_coast
import fieldcraft.colonnade
import fieldcraft.pinnacle
import fieldcraft.seaside
import fieldcraft.promenades
import fieldcraft.reef
import fieldcraft.oceanarium
import fieldcraft.riverways
import fieldcraft.habitation
import fieldcraft.meadows
import fieldcraft.causeway
import fieldcraft.trailers
import fieldcraft.highlands
import fieldcraft.fenland
import fieldcraft.tubeline
import fieldcraft.mall
import fieldcraft.strength
import fieldcraft.galleries
import fieldcraft.sanctuary
import fieldcraft.pastures
import fieldcraft.hollows
import fieldcraft.passport
import fieldcraft.ascent
import fieldcraft.centers
import fieldcraft.twins
import fieldcraft.foothills
import fieldcraft.crater
import fieldcraft.tidepools
import fieldcraft.crossroads
import fieldcraft.riptide
import fieldcraft.pinwheel
import fieldcraft.skyway
import fieldcraft.coldchain
import fieldcraft.foundry
import fieldcraft.sluice
import fieldcraft.relic
import fieldcraft.funfair
import fieldcraft.railway
import fieldcraft.grandstand
import fieldcraft.sandstone
import fieldcraft.sunken
import fieldcraft.liberty
import fieldcraft.peal
import fieldcraft.polarity
import fieldcraft.hill_house
import fieldcraft.quarry
import fieldcraft.harvest
import fieldcraft.dreamworks
import fieldcraft.caldera
import fieldcraft.moonhouse
import fieldcraft.preserve
import fieldcraft.unova_grottos


def picture(p,pic,grid=False):
    out=Image.new("RGBA",pic.size,"#1d2633")
    bank=sprite("res://assets/"+("platinum_native" if p.region=="sinnoh" else "unova")+"/tiles.png")
    def tilemap(k):
        layer=atlas_indices(p.art,k)
        for y,x in zip(*np.nonzero(layer)):
            i=int(layer[y,x])
            u,v=i%16*16,i//16*16
            out.alpha_composite(bank.crop((u,v,u+16,v+16)),(int(x)*16,int(y)*16))
    tilemap("t")
    if "scene" in p.art:
        key,x,y=p.art["scene"]
        layer=sprite(key)
        if p.region=="kalos":layer=layer.resize(out.size,Image.Resampling.NEAREST)
        out.alpha_composite(layer,(x,y))
    out.alpha_composite(pic)
    for key,x,y,(ax,ay) in sorted(p.props,key=lambda r:r[2]):
        prop=sprite(key)
        if key in p.art.get("shadow_models",()):
            data=np.array(prop)
            data[(data[:,:,:3].max(2)==0)&(data[:,:,3]==255)]=(30,39,60,79)
            prop=Image.fromarray(data)
        out.alpha_composite(prop,(x*16+8-ax,y*16+16-ay))
    tilemap("a")
    out=out.convert("RGB")
    if grid:
        pen=ImageDraw.Draw(out,"RGBA")
        for batch,color in [(p.ports,"#ffd229"),(p.guests,"#e34d90"),({p.spawn},"#e5fafe")]:
            for x,y in batch:pen.rectangle((x*16+1,y*16+1,x*16+14,y*16+14),outline=color,width=2)
        for x in range(0,p.w,2):pen.text((x*16,1),str(x),stroke_width=1,stroke_fill="black")
        for y in range(0,p.h,2):pen.text((1,y*16),str(y),stroke_width=1,stroke_fill="black")
    return out


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("ids",nargs="*")
    ap.add_argument("--preview",type=Path)
    ap.add_argument("--grid",action="store_true")
    args=ap.parse_args()
    folder=args.preview or ROOT/"assets/street_layers"
    folder.mkdir(exist_ok=True,parents=True)
    if not args.preview:
        from fieldcraft import furnishings, bungalows, frontage, civic, marina, sills
        furnishings.create()
        bungalows.create()
        frontage.create()
        fieldcraft.depots.create()
        fieldcraft.mainstreet.create()
        fieldcraft.parterre.create()
        fieldcraft.tarmac.create()
        fieldcraft.galleria.create()
        fieldcraft.windworks.create()
        from fieldcraft import turbines
        turbines.create()
        sills.create()
        fieldcraft.monuments.create()
        fieldcraft.springs.create()
        fieldcraft.nursery.create()
        fieldcraft.fontaines.create()
        civic.create()
        marina.create()
        fieldcraft.sinnoh.midway.create()
        fieldcraft.sinnoh.oreyard.create()
        from fieldcraft import mercantile
        mercantile.create()
        fieldcraft.sinnoh.metropolis.create()
        fieldcraft.sinnoh.pageant.create()
        fieldcraft.sinnoh.shipyard.create()
        fieldcraft.parks.companions.create()
        fieldcraft.sinnoh.pastoral.create()
        fieldcraft.sinnoh.breakwater.create()
        fieldcraft.sinnoh.porches.create()
        fieldcraft.urban.create()
        fieldcraft.terraces.create()
        fieldcraft.studio.create()
        fieldcraft.colonnade.create()
        fieldcraft.moorings.create()
        fieldcraft.airstrip.create()
        fieldcraft.seaside.create()
        fieldcraft.oceanarium.create()
        fieldcraft.riverways.create()
        fieldcraft.causeway.create()
        fieldcraft.trailers.create()
        fieldcraft.highlands.create()
        fieldcraft.tubeline.create()
        fieldcraft.skyway.create()
        fieldcraft.coldchain.create()
        fieldcraft.mall.create()
        fieldcraft.hollows.create()
        fieldcraft.funfair.create()
        fieldcraft.join_avenue.create()
        fieldcraft.sandstone.create()
        fieldcraft.peal.create()
        fieldcraft.caldera.create()
        fieldcraft.family.create()
        fieldcraft.galactic.create()
        if not args.ids or "sinnoh_"+fieldcraft.gymnasia.STAGE in args.ids:fieldcraft.gymnasia.legacy()
        fieldcraft.mansard.create()
        fieldcraft.corners.create()
        fieldcraft.wetland.create()
        if not args.ids:fieldcraft.strength.prepare()
        if not args.ids or set(args.ids)&{"b2_ranch_lodge","b2_windmill_home","b2_trail_hut"}:
            fieldcraft.pastures.seed_rooms()
    variants=[]
    changes=[]
    failures=roads=0
    for key in args.ids or BUILDERS:
        f,make=BUILDERS[key]
        doc=json.loads(f.read_bytes())
        p=make(doc)
        p.prepare()
        if p.problems:
            failures+=len(p.problems)
            print(key,p.problems[:10])
        roads+=len(p.network)
        if p.indoor:p.art["indoor_light"]=True
        else:p.art.pop("indoor_light",None)
        fieldcraft.matrix_links.align(p)
        layer=p.draw_layer()
        fieldcraft.unova_grottos.fit(p,layer)
        if not args.preview and "wetland_stop" in p.art:
            fieldcraft.wetland.preview(p,layer,picture)
        rim=fieldcraft.outlook.frame(p)
        rim.extend(fieldcraft.perimeter.margin(p,layer))
        for tag,graphic in getattr(p,"room_layers",{}).items():
            if args.preview:graphic.save(folder/tag)
            else:variants.append((folder/tag,graphic))
        if "underlay" in p.art.get("overpass",{}):
            overpass=p.art["overpass"]
            if overpass.get("galleries"):vault=p.gallery_floor
            elif overpass.get("creek"):vault=fieldcraft.highlands.waterline(p)
            elif overpass.get("stacked_actors"):vault=fieldcraft.trailers.vault(p)
            else:vault=fieldcraft.riverways.vault(p)
            name=folder/(key+"-vault.png")
            if args.preview:vault.save(name)
            else:variants.append((name,vault))
        for name,patch in getattr(p,"town_views",{}).items():
            if args.preview:
                phase=name.rsplit("-",1)[1][:-4]
                appearance=layer.copy()
                appearance.alpha_composite(patch,tuple(p.art["monument"][phase]["overlay"][1:]))
                picture(p,appearance).save(folder/name)
                if phase=="stones":layer=appearance
            else:variants.append((folder/name,patch))
        for sport,view in getattr(p,"gallery_views",{}).items():
            out=folder/(key+"-pitch%d.png"%sport)
            if args.preview:view.save(out)
            else:variants.append((out,view))
        if "unova_runoff" in doc:
            drained=fieldcraft.sluice.drained(p,layer)
            out=folder/(key+"-low.png")
            if args.preview:drained.save(out)
            else:variants.append((out,drained))
        if "ocean_glass" in p.art:
            glass=fieldcraft.oceanarium.glass(p)
            if args.preview:layer.alpha_composite(glass)
            else:variants.append((folder/(key+"_glass.png"),glass))
        if "siege_layer" in p.art:
            ice=fieldcraft.east_coast.ice_fields(p)
            if args.preview:
                frozen=layer.copy()
                frozen.alpha_composite(ice)
                picture(p,frozen).save(folder/(key+"-ice.png"))
            else:variants.append((folder/(key+"-ice.png"),ice))
        if key in fieldcraft.pastures.LEAVES:
            autumn=fieldcraft.pastures.autumn(p,layer)
            doc["unova_foliage"]=[["res://assets/street_layers/"+key+"-leaves.png",0,0]]
            if args.preview:picture(p,Image.alpha_composite(layer,autumn)).save(folder/(key+"-autumn.png"))
            else:variants.append((folder/(key+"-leaves.png"),autumn))
        if "unova_drifts" in doc:
            snow=fieldcraft.quarry.snow(p,layer) if p.art.get('quarry') else fieldcraft.airstrip.winter(p,layer)
            if args.preview:
                winter=layer.copy()
                winter.alpha_composite(snow)
                for i,(_,x,y) in enumerate(doc["unova_drifts"]["layers"][1:]):
                    winter.alpha_composite(fieldcraft.airstrip.drift(i),(x,y))
                picture(p,winter).save(folder/(key+"-snow.png"))
            else:variants.append((folder/(key+"-snow.png"),snow))
        if args.preview:
            picture(p,layer).save(folder/(key+".png"))
            if args.grid:picture(p,layer,True).save(folder/(key+"-grid.png"))
        else:
            bounds=layer.getbbox()
            assert bounds is not None,key
            filename=folder/(key+".png")
            if p.art.get("rift",{}).get("folded") or layer.getchannel("A").getextrema()==(255,255) and (not p.art.get("overpass") or "underlay" in p.art["overpass"]):
                p.art["street_backdrop"]=True
            else:p.art.pop("street_backdrop",None)
            if p.region=="kalos" and p.art.get("street_backdrop") and p.art.get("camera_bounds"):
                # Trim the unused margins of large projected grids. Preserve the
                # original world coordinates and a full screen of overscan on
                # small rooms. The renderer uses these same pixel offsets.
                x,y,r,b=p.art["camera_bounds"]
                if r-x>=640:bounds=(max(0,x-32),bounds[1],min(r+32,layer.width),bounds[3])
                if b-y>=448:bounds=(bounds[0],max(0,y-32),bounds[2],min(b+32,layer.height))
            p.art["street_layer"]=["res://assets/street_layers/"+key+".png",*bounds[:2]]
            if p.additions:p.art["street_props"]=p.additions
            else:p.art.pop("street_props",None)
            doc["footpaths"]=pack(np.packbits(p.paths,bitorder="little").tobytes())
            doc["pedestrian_routes"]=p.road_requests
            if p.voyages:doc["sea_routes"]=p.voyages
            else:doc.pop("sea_routes",None)
            street=layer.crop(bounds)
            # Long bridges exceed the size of a portable 2D texture.
            # Match pixel origins exactly on both sides of every page.
            p.art.pop("street_pages",None)
            if max(street.size)>4096:
                pages=[]
                for y in range(0,street.height,2048):
                    for x in range(0,street.width,2048):
                        tile=street.crop((x,y,min(street.width,x+2048),min(street.height,y+2048)))
                        if x==y==0:
                            first=tile
                        elif tile.getbbox():
                            name=key+f"-page-{x//2048}-{y//2048}.png"
                            pages.append(["res://assets/street_layers/"+name,bounds[0]+x,bounds[1]+y])
                            variants.append((folder/name,tile))
                p.art["street_pages"]=pages
                street=first
            for part,tile,page in rim:
                variants.append((folder/part,tile))
                p.art.setdefault("street_pages",[]).append(page)
            changes.append((filename,street,f,doc))
    print(f"{len(args.ids or BUILDERS)} native maps, {roads} path tiles, {failures} issues")
    if failures:raise SystemExit(1)
    if not args.preview:fieldcraft.sinnoh.porches.entrances(changes)
    for filename,variant in variants:variant.save(filename)
    for filename,layer,f,doc in changes:
        layer.save(filename)
        write_json(f,doc)
    if not args.preview:
        fieldcraft.kalos.coordinate_exits(args.ids or BUILDERS)
    if not args.preview and not args.ids:
        from fieldcraft.thresholds import assemble
        assemble()
        from build_unova_atlas import publish
        publish()


if __name__=="__main__":
    main()
