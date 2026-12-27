extends RefCounted
## Route hints call the same read-only campaign checks as the destination.
## Never call a transition or advance a quest from the atlas.
const Journey := preload("res://core/region_journey.gd")
const Ship := preload("res://core/unova_ship.gd")
const DECK_PORTS := ["unova_pwt","unova_21","unova_giant","unova_b2_zone_238"]
const HOMETOWNS := {"kanto":"真新镇","johto":"若叶镇","hoenn":"未白镇","sinnoh":"双叶镇",
	"unova":"鹿子镇","kalos":"朝香镇","alola":"好奥乐市郊","galar":"化朗镇"}

static func owner(area:Dictionary,room:String,flags:Dictionary,entrance:String)->String:
	if room=="unova_b2_zone_518" and not entrance.is_empty():
		room=entrance
	if room in area.get("ship",[]):
		return DECK_PORTS[Ship.dock(flags)]
	if room!=entrance or room.is_empty():
		return area.get("indoor",{}).get(room,"")
	return area.get("indoor",{}).get(room,room)

static func landing(key:String,area:Dictionary,flags:Dictionary,chapters:Dictionary)->String:
	if key in Journey.HOMES and not chapters.has(key):
		return "首次到达　"+str(HOMETOWNS[key])
	if key=="alola" and not flags.get("a_visited_"+str(area.hub.map),false):
		return "到达　好奥乐市郊·家中"
	if key=="galar" and not flags.get("g_starter",0):return "到达　化朗镇·家中"
	if key=="kalos" and not flags.get("k_dressed",false):return "到达　朝香镇·家中"
	var here: String=area.name
	for p in area.locations:
		if p.map==area.hub.map:
			here=p.name
			if p.at==area.hub.at:break
	return "到达　"+here

static func restrictions_for(key:String,area:Dictionary,flags:Dictionary)->Dictionary:
	var result:={}
	if key not in ["sinnoh","unova","kalos","alola"]:return result
	var campaign=load("res://core/"+key+"_campaign.gd")
	# A first arrival activates this chapter before the player can walk.
	# Simulate that flag in the preview without writing to the actual save.
	if key=="sinnoh" and not flags.get("s_started",false):
		flags=flags.merged({"s_started":true},true)
	for origin in area.steps:
		var blocked:={}
		for end in area.steps[origin]:
			var prev:String=origin
			for door in area.steps[origin][end]:
				var message:String=campaign.gate(door.merged({"region":key}),flags,{"id":prev,"region":key})
				if message.is_empty() and key=="sinnoh":
					message=_shore(prev,door.map,flags)
				if not message.is_empty():
					blocked[end]={"map":door.map,"message":message}
					break
				prev=door.map
		if not blocked.is_empty():result[origin]=blocked
	return result

# These crossings are NPC scripts and alternate layouts, absent from the main
# gate table. Check the direction so that return trips are not sealed.
static func _shore(origin:String,mid:String,flags:Dictionary)->String:
	match mid:
		"sinnoh_fullmoon_island":
			if not flags.get("s_sailor_son",false):return "先去水脉市看看水手生病的孩子。"
		"sinnoh_newmoon_island":
			if not flags.get("s_member_card",false) or not flags.get("s_son_cured",false):return "先帮水手的孩子康复，再带会员卡到水脉市旅馆。"
		"sinnoh_fight":
			if origin=="sinnoh_snowpoint" and not flags.get("s_champion",false):return "进入名人堂后，雪峰市的船才会前往对战区。"
		"sinnoh_seabreak_path","sinnoh_flower_paradise":
			if not flags.get("s_flower_path",false):return "海面挡住去路。先带大木的信去224号道路。"
		"sinnoh_temple":
			if not (flags.get("s_champion",false) and flags.get("s_national_dex",false)):return "进入名人堂并拿到全国图鉴后，才能登上雪峰神殿。"
		"sinnoh_distortion_world_1f":
			if flags.get("s_giratina",false):return "枪之柱的裂缝已经合拢了。"
			if not flags.get("s_distortion",false):return "先在枪之柱追上竹兰。"
	return ""
