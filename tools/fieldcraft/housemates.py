"""Ambient companion slots in the supplied room data, independent of quests."""
# Include only unflagged residents. Cutscenes, trainers, gifts and shop
# interactions are handled by their existing event scripts.
INDOORS={
    (10,307):("哈约克","它竖起耳朵，认真听着梦境仪器发出的细微声响。"),
    (123,318):("牙牙","牙牙在模仿地毯上的龙形图纹。"),
    (396,305):("研究所的伙伴","它踮起脚，想看清试管中的样品。"),
    (469,320):("泥巴鱼","它藏在海图下面，发出细小的噼啪声。"),
    (470,321):("功夫鼬","它指了指门外的栈桥，已经等不及去散步了。"),
    (476,312):("差不多娃娃","它把耳边的触角伸过来，听了听你的心跳。"),
    (476,318):("牙牙","它在木地板上磨了磨小小的牙。"),
    (521,306):("小约克","它从床边跑过来，鼻尖还沾着一点沙。"),
    (543,128):("探探鼠","它直起身子，盯着来来往往的电梯。"),
    (546,318):("牙牙","它想爬上床，好看看窗外的吊桥。"),
    (548,311):("冷水猴","它把一颗灰扑扑的石头冲洗得亮晶晶。"),
    (548,320):("泥巴鱼","地板上还留着一小片湿湿的印子。"),
    (549,314):("宝可梦","它趴在地板上看店家整理行李。"),
    (477,322):("宝可梦","它伏在旅行者的行李旁，眯着眼打了个盹。"),
}


def slots(p):
    if p.region!="b2":return set()
    return {tuple(r["at"]) for r in p.data.get("unova_cast",[]) if r.get("at")
            and (p.data.get("unova_zone_id"),r["model"]) in INDOORS
            and not r.get("flag",0) and 0<r.get("script",0)<100}


def fill(p):
    if p.region!="b2":return
    zone=p.data.get("unova_zone_id")
    for src in p.data.get("unova_cast",[]):
        key=(zone,src["model"])
        if key not in INDOORS or src.get("flag",0) or not 0<src.get("script",0)<100:continue
        if not src.get("at"):continue
        pos=tuple(src["at"])
        x,y=pos
        if any(r.get("unova_local_id")==src["local_id"] for r in p.npcs):continue
        if pos in p.ports|p.arrivals|{p.spawn}|p.guests or not p.dry[y,x] or p.step[y,x]:
            raise ValueError((p.id,"partner needs clearance",pos))
        if any(o.get("at")==list(pos) for o in p.objects):raise ValueError((p.id,"partner over item",pos))
        name,line=INDOORS[key]
        p.npcs.append(dict(at=[x,y],name=name,lines=[line],facing=src.get("facing","down"),
                 unova_gfx=src["model"],unova_local_id=src["local_id"],street_resident=True,
                 local_id="room_partner_"+str(src["local_id"]),room_partner=True))
        p.guests.add(pos)
        p.reserved.add(pos)
        p.data["street_actors"]=sorted(p.guests)
