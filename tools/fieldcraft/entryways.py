"""Frame each facade from its own trigger. The gate can be inside
the wall, on a mat, or one more step away on a boarding platform.
"""
from .tiles import sprite
from . import boroughs


def signs(p,maps):
    for w in p.warps:w.pop("front_tag",None)
    art=p.data["hoenn_art"]
    art.pop("street_doors",None)
    art.pop("shield_front",None)
    art.pop("champion_front",None)
    from .street_details import dress
    dress(p)
    from .aquatics import bath
    bath(p)
    if p.indoor:return
    if not p.buildings:
        # An outdoor altar has no warp tag but still needs its own view.
        # Ease up from the trail over several steps, keeping the player's
        # feet between the two touch clusters throughout the approach.
        sites={
            "crown_tree":(1.40,20,13,10,10,68),
            "crown_peak":(1.60,16,11,9,9,61),
            "crown_ruins":(2.,18,10,7,8,32),
            "armor_honey_island":(1.92,23,18,7,7,29),
            "galar_axew_eye":(2.,23,17,7,7,18),
            "galar_watchtower":(2.,23,15,8,7,22),
        }
        if p.id in sites:
            zoom,*view=sites[p.id]
            art["field_framing"]={"zoom":zoom,"views":[view]}
        return
    views=[]
    for l,t,r,b,site in p.buildings:
        candidates=[w for w in p.warps if l<=w["at"][0]<=r and w["at"][1] in (b,b+1,b+2)]
        if len(candidates)!=1:raise ValueError((p.id,site,"entrances",len(candidates)))
        w=candidates[0]
        x,y=w["at"]
        boroughs.build(p,site,x,(l,t,r,b))
        name=maps[w["to"]["map"]]["name"]
        w["front_tag"]=w.get("alola_label") or name.split("・",1)[-1]
        if site in ("hulbury_hall_room","stow_hall_room","circhester_hall_room"):
            w["front_tag"]=name.split("・",1)[0]
        if p.id=="galar_circhester":
            if site=="circhester_hotel_room":w["front_tag"]="爱奥尼亚西馆 · 餐厅"
            if site=="circhester_hotel1_room":w["front_tag"]="爱奥尼亚东馆"
        height=16*(b-t+1)
        for key,i,j,offset in p.props:
            if j==b and i==x:height=max(height,offset[1])
        views.append([x,y+2,max(6,r-l+4),7,height+16*(y-b)])
    art["street_doors"]=len(views)
    # Keep steering predictable. Camera scale is fixed per town, with
    # a continuous upward pan over the final few tiles before each gate.
    tallest=max(v[4] for v in views)
    # A mat adds a full cell to the view, even when the door itself
    # is drawn at the very bottom of the facade. Leave room for both.
    zoom=min(2.,max(1.48,round(229./(tallest+21),2)),round(252./(tallest+24),2))
    for v in views:v[4]=rise(v[4],zoom)
    if p.id=="alola_konikoni":views.append([24,13,8,8,rise(92,zoom)])
    if p.id=="crown_freezington":views.append([17,11,6,6,rise(65,zoom)])
    if p.id=="galar_stow":views.append([22,13,7,6,rise(88,zoom)])
    art["field_framing"]={"zoom":zoom,"views":views}


def rise(height,zoom):
    # View centres are offset by 8 px from the walking sprite's feet.
    return max(8,min(int(104/zoom),round(height+45-160/zoom)))


def avenue(p):
    framing=p.art["field_framing"]
    heights=[sprite(key).height for x,y,l,t,r,key in p.door_art]
    if "prism_tower" not in p.art:
        framing["zoom"]=min(framing["zoom"],max(1.19,round(244./(max(heights)+33),2)))
    for v,h in zip(framing["views"],heights):
        v[4]=max(v[4],rise(h,framing["zoom"]))
    # Leave a clear strip above a roof at the top edge of a trimmed map.
    if "camera_bounds" in p.art:
        roof=min(16*(door[1]+1)-h for door,h in zip(p.door_art,heights))
        bounds=p.art["camera_bounds"]
        bounds[1]=min(bounds[1],max(0,roof-12))
