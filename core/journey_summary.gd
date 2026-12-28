extends RefCounted
## Read-only labels for a shared journey. They must not influence story gates.
const Journey := preload("res://core/region_journey.gd")
const CHAPTERS := ["kanto","johto","hoenn","sinnoh","unova","unova_bw2","kalos","alola","galar"]
const PARENT := {
	"sevii":"kanto", "frontier":"hoenn", "distortion":"sinnoh", "dream":"unova",
	"aether":"alola", "ultra":"alola", "armor":"galar", "crown":"galar"
}
const VISITS := {"orange":"橘子群岛","hisui":"洗翠","paldea":"帕底亚","blueberry":"蓝莓学园","kitakami":"北上乡"}
const EDITIONS := {"sword":"剑","shield":"盾","x":"X","y":"Y","sun":"太阳","moon":"月亮","ultra_sun":"究极之日","ultra_moon":"究极之月"}

static func active(data:Dictionary, region:String) -> String:
	var id:String = PARENT.get(region,region)
	var flags:Dictionary = data.get("flags",{})
	if id=="unova" and flags.get("u2_started",false) and not flags.get("u1_memory",false):
		return "unova_bw2"
	return id

static func chapter_name(id:String) -> String:
	if id=="unova":return "合众·前篇"
	if id=="unova_bw2":return "合众·两年后"
	return Journey.NAMES.get(id,VISITS.get(id,"旅程"))

static func unit(id:String) -> String:
	return "印章" if id=="alola" else "徽章"

static func limit(id:String) -> int:
	if id=="johto":return 16
	if id=="alola":return 4
	return 8

static func marks(data:Dictionary,id:String) -> Array:
	if data.has("regional_badges"):return data.regional_badges.get(id,[])
	# Match Continue on pre-chapter saves. Never migrate the inspected slot.
	var legacy:Dictionary = {"flags":data.get("flags",{}).duplicate(),"origin":data.get("origin","kanto"),
		"badges":data.get("badges",[])}
	Journey.migrate(legacy)
	return legacy.regional_badges.get(id,[])

static func progress(data:Dictionary,region:String) -> String:
	var id:=active(data,region)
	if id not in CHAPTERS:return chapter_name(id)
	return "%s  ·  %s %d/%d" % [chapter_name(id),unit(id),marks(data,id).size(),limit(id)]

static func edition(data:Dictionary,id:String) -> String:
	var field:String={"kalos":"k_version","alola":"a_version","galar":"g_version"}.get(id,"")
	return EDITIONS.get(data.get("flags",{}).get(field,""),"")

static func hall(data:Dictionary,id:String) -> Array:
	var record=data.get("hall_of_fame",{})
	if not record is Dictionary:return []
	var key:String={"unova":"unova_bw","unova_bw2":"unova_b2"}.get(id,id)
	# Early files kept just the first Unova roster under 'unova'.
	var team=record.get(key,record.get("unova",[]) if id=="unova" else [])
	if not team is Array:return []
	var roster:=[]
	for mon in team:
		if not mon is Dictionary:continue
		var species=mon.get("species_id",0)
		if not (species is float or species is int) or species<1 or species>1025:continue
		roster.append(mon)
		if roster.size()==12:break
	return roster

static func visited(data:Dictionary,id:String,here:String) -> bool:
	if id==here or not marks(data,id).is_empty() or not hall(data,id).is_empty():return true
	if id=="unova_bw2":return data.get("flags",{}).get("u2_started",false)
	return data.get("chapters",{}).has(id) or data.get("origin","kanto")==id
