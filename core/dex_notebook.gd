extends RefCounted
## Build only combinations for which the save contains evidence. A form, a
## sparkle and a transformation cannot be independently multiplied together.
const Catalog := preload("res://core/dex_catalog.gd")
const Records := preload("res://core/dex_variants.gd")
const COLORS := {"none":"普通","star":"★ 星星闪","square":"◇ 方块闪"}
const FILTERS := ["全部编号","已见","已捕获","见过未捕","星星闪","方块闪","地区形态","超级进化",
	"极巨化","超极巨化","太晶化","悖谬种","多种外观","多种属性","花纹颜色","多种造型"]
const REGIONS := ["全国","关都","城都","丰缘","神奥","合众","卡洛斯","阿罗拉","伽勒尔","帕底亚"]
const NUMBERS := [[1,151],[152,251],[252,386],[387,493],[494,649],[650,721],[722,809],[810,905],[906,1025]]
const REGIONAL := {"_ALOLA":7,"_GALAR":8,"_HISUI":8,"_PALDEA":9}
var albums:Dictionary={}
var entries:Dictionary={}
var known:Dictionary={}
var owned:Dictionary={}
var seen_ids:Dictionary={}

func _init(seen:Array,caught:Array,records:Dictionary)->void:
	for id in seen+caught:seen_ids[int(id)]=true
	for id in Catalog.aggregate(caught):owned[id]=true
	var by_form:=Records.index_by_form(records)
	for id in Catalog.aggregate(seen_ids.keys()):
		known[id]=true
		var album:=[]
		var forms:=[]
		for option in Catalog.variants(id):
			var hits:={}
			for alias in Catalog.record_forms(option):
				for sample in by_form.get("%d|%s"%[int(option.species_id),alias],[]):
					var identity:=str(sample.shine)+"|"+str(sample.battle)
					if not hits.has(identity) or int(sample.rank)>int(hits[identity].rank):
						hits[identity]=sample
			if hits.is_empty():continue
			option.observations=hits.values()
			forms.append(option)
			for sample in option.observations:
				var row:={"form":option,"sample":sample,"caption":battle(option,sample.battle)}
				row["tags"]=_tags(row)
				album.append(row)
		entries[id]=forms
		albums[id]=album

static func element(ty:String)->String:
	return "星晶" if ty=="stellar" else Data.type_name(ty)

static func battle(option:Dictionary,value:String)->String:
	if value=="giant":return "极巨化"
	if value!="":return "太晶 · "+element(value)
	if option.kind in ["gmax","mega"]:return Catalog.category(option)
	return "常态"

static func normalized(q:String)->String:
	return q.strip_edges().trim_prefix("#").to_lower().replace(" ","").replace("　","").replace("·","").replace("・","").replace("_","-")

static func _tags(row:Dictionary)->String:
	var tags:Array=[Catalog.category(row.form),str(row.form.label),str(row.form.slug),str(row.caption),str(COLORS[row.sample.shine])]
	if row.sample.shine!="none":tags.append("闪光")
	if row.sample.battle not in ["","giant"]:tags.append("太晶化"+element(row.sample.battle))
	if row.form.kind=="mega":tags.append("mega")
	if row.form.kind=="gmax":tags.append("gmax")
	if row.form.kind=="paradox":tags.append("悖论种")
	return normalized(" / ".join(tags))

func caption(id:int)->String:
	if not known.has(id):return "未发现"
	if not seen_ids.has(id) and not albums[id].is_empty():
		return Catalog.species_name(int(albums[id][0].form.species_id))
	return Catalog.entry_name(id)

static func _range(sid:int,gen:int)->bool:
	if gen==0:return true
	return sid>=NUMBERS[gen-1][0] and sid<=NUMBERS[gen-1][1]

static func in_region(option:Dictionary,gen:int)->bool:
	if _range(int(option.species_id),gen):return true
	if option.kind=="regional":
		for signature in REGIONAL:
			if str(option.art_key).contains(signature):return gen==REGIONAL[signature]
	return false

static func fits(row:Dictionary,mode:int)->bool:
	match mode:
		4:return row.sample.shine=="star"
		5:return row.sample.shine=="square"
		6:return row.form.kind=="regional"
		7:return row.form.kind=="mega"
		8:return row.sample.battle=="giant"
		9:return row.form.kind=="gmax"
		10:return row.sample.battle not in ["","giant"]
		11:return row.form.kind=="paradox"
		13:return row.form.kind=="type"
		14:return row.form.kind in ["color","pattern"]
		15:return row.form.kind in ["style","gender","form","battle"]
	return true

func first(id:int,q:String="",mode:int=1,gen:int=0)->Dictionary:
	if not albums.has(id):return {}
	var term:=normalized(q)
	for row in albums[id]:
		if not fits(row,mode):continue
		if gen and not _range(id,gen) and not in_region(row.form,gen):continue
		if term=="" or (term.is_valid_int() and int(term)==id):return row
		if term.is_valid_int():
			if int(row.form.species_id)==int(term):return row
			continue
		if str(row.tags).contains(term) or Catalog.matches_variant(row.form,term):
			return row
	return {}

func include(id:int,q:String="",mode:int=1,gen:int=0)->bool:
	if mode>0 and not known.has(id):return false
	if mode==2 and not owned.has(id):return false
	if mode==3 and owned.has(id):return false
	if mode==12 and albums.get(id,[]).size()<2:return false
	var term:=normalized(q)
	if mode in [0,1,2,3,12] and _range(id,gen):
		if term.is_empty() or (term.is_valid_int() and int(term)==id):return true
		if seen_ids.has(id) and normalized(Catalog.entry_name(id)).contains(term):return true
	return not first(id,q,mode,gen).is_empty()
