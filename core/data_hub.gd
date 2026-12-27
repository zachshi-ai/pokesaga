extends Node
## 数据中枢：所有内容都从 content/ 下的 JSON 读，代码里不写死任何地区、物种、招式。
## 加一个地区 = 加一个目录 + 一份 region.json，内核不需要改动。

const REGION_TRANSFER_ITEM := "地区转移器"
const FIELD_BATTLE_ITEMS := {
	"X_ACCURACY":"命中强化", "X_ATTACK":"力量强化", "X_DEFEND":"防御强化",
	"X_SPECIAL":"特攻强化", "X_SPEED":"速度强化", "DIRE_HIT":"要害攻击", "GUARD_SPEC":"能力防守"
}

var species: Dictionary = {}          # id:int -> 种族数据
var moves: Dictionary = {}            # id:int -> 招式数据
var tm_map: Dictionary = {}           # "招式学习器 01" -> 招式 id
var ability_ids:Dictionary={}
var abilities: Dictionary = {}        # id:int -> 特性（预留）
var items: Dictionary = {}            # id:int -> 道具（预留）
var regions: Dictionary = {}          # region_id:String -> region.json
var types: Dictionary = {}            # 属性克制表 attacker -> {defender: 倍率}
var types_cn: Dictionary = {}         # 属性中文名
var gimmicks: Dictionary = {}         # 战斗变化表：Z 招式 / 极巨招式 / 超极巨专属
var hms: Dictionary = {}              # 秘传学习器 key -> {name, move}
var tera_shards: Dictionary = {}      # 太晶碎块：属性 -> 道具名
var berries: Dictionary = {}          # 树果 key -> 中文名
var held_items: Dictionary = {}       # 携带道具 key -> {name, desc}
var evo_keys_by_name: Dictionary = {}
var evo_items: Dictionary = {}        # 进化道具 key -> 中文名
var held_keys_by_name: Dictionary = {}
var berry_keys_by_name:Dictionary={}
var training_values: Dictionary = {}
var ability_effects: Dictionary = {}  # 特性名 -> 数值化效果（见 content/ability_effects.json）
var gmax_effects: Dictionary = {}     # 超极巨专属招式的附加效果

const CORE_TABLES := {
	"species": "res://content/species.json",
	"moves": "res://content/moves.json",
	"abilities": "res://content/abilities.json",
	"items": "res://content/items.json",
}

func _ready() -> void:
	# Install the bundled CJK font after resources are imported, including standalone UI scenes.
	var theme := ThemeDB.get_default_theme()
	theme.default_font = load("res://assets/fonts/field-sans.otf")
	var symbols:Font = load("res://assets/fonts/field-symbols.ttf")
	theme.default_font.fallbacks = [symbols]
	ThemeDB.fallback_font = theme.default_font

func load_json(path: String) -> Variant:
	if not FileAccess.file_exists(path):
		push_error("数据文件不存在: " + path)
		return null

	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("无法打开: " + path)
		return null

	var parsed = JSON.parse_string(f.get_as_text())
	if parsed == null:
		push_error("JSON 解析失败: " + path)
	return parsed

## 加载全世代通用表。返回是否成功。
func load_core_tables() -> bool:
	var type_table = load_json("res://content/types.json")
	if type_table != null:
		types = type_table

	# 属性中文名与太晶碎块表：界面显示要用，缺了就退回英文 key
	var cn_table = load_json("res://content/types_cn.json")
	if cn_table is Dictionary:
		types_cn = cn_table
	var shard_table = load_json("res://content/tera_shards.json")
	if shard_table is Dictionary:
		tera_shards = shard_table
	var held = load_json("res://content/items.json")
	if held is Array:
		for it in held:
			if it is Dictionary:
				held_items[String((it as Dictionary).get("key", ""))] = it
				held_keys_by_name[str(it.name)] = str(it.key)
	training_values = load_json("res://content/training_values.json")
	var tm_table = load_json("res://content/tm_map.json")
	if tm_table is Dictionary:
		tm_map = tm_table
	var hm_table = load_json("res://content/hms.json")
	if hm_table is Dictionary:
		hms = hm_table
	var berry_table = load_json("res://content/berries.json")
	if berry_table is Dictionary:
		berries = berry_table
		berry_keys_by_name.clear()
		for key in berries:berry_keys_by_name[berry_name(key)]=key

	# 战斗变化表（Z 招式 / 极巨招式 / 超极巨专属）允许缺失，缺了就不给变化
	var ae = load_json("res://content/ability_effects.json")
	if ae is Dictionary:
		ability_effects = ae
	var ev = load_json("res://content/evo_items.json")
	if ev is Dictionary:
		evo_items = ev
		evo_keys_by_name.clear()
		for key in evo_items:
			evo_keys_by_name[evo_items[key]] = key

	var ge = load_json("res://content/gmax_effects.json")
	if ge is Dictionary:
		for k2 in ge.keys():
			gmax_effects[int(str(k2))] = ge[k2]

	var gm = load_json("res://content/gimmicks.json")
	if gm is Dictionary:
		gimmicks = gm

	for key in CORE_TABLES:
		var path: String = CORE_TABLES[key]
		var rows = load_json(path)
		if rows == null:
			# 预留表允许缺失，但物种与招式必须有
			if key == "species" or key == "moves":
				return false
			continue
		var table: Dictionary = {}
		for row in rows:
			table[int(row["id"])] = row
		set(key, table)

	ability_ids.clear()
	for id in abilities:ability_ids[abilities[id].key]=id
	return not species.is_empty() and not moves.is_empty()

var destinations: Dictionary = {}
var world_passages: Array = []
var street_guide: Dictionary = {}

func travel_regions() -> Dictionary:
	if destinations.is_empty():
		var catalog = load_json("res://content/world_destinations.json")
		if catalog is Dictionary:
			destinations = catalog.get("regions", {})
			world_passages = catalog.get("passages", [])
			street_guide = load_json("res://content/street_guide.json")
			for key in destinations:
				if street_guide.has(key):
					destinations[key].merge(street_guide[key],true)
			_refresh_unova_atlas()
	return destinations

var unova_era := "bw"

func set_unova_era(era: String) -> void:
	var selected := "b2" if era in ["b2", "bw2", "b2w2"] else "bw"
	if unova_era != selected:
		unova_era = selected
		regions.erase("unova")
		_refresh_unova_atlas()

func _refresh_unova_atlas() -> void:
	if not destinations.has("unova"):return
	var charts: Dictionary=load_json("res://content/unova_atlas.json")
	for key in charts[unova_era]:
		destinations.unova[key]=charts[unova_era][key]
	destinations.unova.merge(street_guide[unova_era],true)
	destinations.unova.ship = street_guide[unova_era].get("ship",[])


func load_unova_map(map_id: String, era: String) -> Dictionary:
	var path := "res://content/unova_native/%s/%s.json" % [era,map_id]
	if not FileAccess.file_exists(path): return {}
	var mapped: Dictionary = load_json(path)
	mapped.objects = preload("res://core/unova_side.gd").map_objects(mapped)
	return mapped

## 保留完整地图目录，具体地图首次进入时才读入内存。
func load_region(region_id: String) -> Dictionary:
	if regions.has(region_id):
		return regions[region_id]
	var base := "res://content/regions/%s/" % region_id
	var region = load_json(base + "region.json")
	if region == null:
		return {}

	region["id"] = region_id
	region["_base"] = base
	var map_ids: Array = region.get("maps", []).duplicate()
	for file_name in DirAccess.get_files_at(base + "maps"):
		if file_name.ends_with(".json") and not map_ids.has(file_name.get_basename()):
			map_ids.append(file_name.get_basename())
	if region_id=="hoenn":
		var registry: Dictionary=load_json("res://content/hoenn_native/index.json")
		var facilities: Dictionary=preload("res://core/hoenn_field.gd").travel().activities
		region["activity_map_ids"]=facilities.keys()
		for mid in registry.values():
			if not facilities.has(mid) and not map_ids.has(mid): map_ids.append(mid)
	if region_id=="unova":
		map_ids=map_ids.filter(func(mid):return str(mid).begins_with("unova_pass_"))
		for file_name in DirAccess.get_files_at("res://content/unova_native/"+unova_era):
			if file_name.ends_with(".json") and not map_ids.has(file_name.get_basename()): map_ids.append(file_name.get_basename())
	if region_id=="sinnoh":
		for file_name in DirAccess.get_files_at("res://content/platinum_native/maps"):
			if file_name.ends_with(".json") and not map_ids.has(file_name.get_basename()): map_ids.append(file_name.get_basename())
	if region_id=="johto":
		var native: Dictionary = load_json("res://content/hgss/registry.json")
		for mid in native.native:
			if not map_ids.has(mid): map_ids.append(mid)
		for mid in native.merged: map_ids.erase(mid)
	map_ids.sort()
	region["map_ids"] = map_ids
	region["maps"] = {}
	regions[region_id] = region
	return region

func load_map(region_id: String, map_id: String) -> Dictionary:
	if not regions.has(region_id):
		load_region(region_id)
	if not regions.has(region_id):
		return {}

	var region: Dictionary = regions[region_id]
	if region["maps"].has(map_id):
		return region["maps"][map_id]

	if region_id == "unova":
		if map_id=="unova_skyarrow": map_id="unova_skyarrow_bridge"
		var mapped := load_unova_map(map_id,unova_era)
		if not mapped.is_empty():
			region.maps[map_id] = mapped
			return mapped
		if not map_id.begins_with("unova_pass_"):return {}

	var legacy_path := String(region["_base"]) + "maps/" + map_id + ".json"
	var native_path := "res://content/hoenn_native/maps/"+map_id+".json"
	var data_path := native_path if region_id=="hoenn" and FileAccess.file_exists(native_path) else legacy_path
	if region_id=="sinnoh":
		native_path="res://content/platinum_native/maps/"+map_id+".json"
		if FileAccess.file_exists(native_path): data_path=native_path
	var data = load_json(data_path) if FileAccess.file_exists(data_path) else null
	if region_id == "johto" and FileAccess.file_exists("res://content/hgss/maps/"+map_id+".json"):
		data = preload("res://core/hgss_field.gd").install(data if data is Dictionary else {},map_id)
	if data == null:
		return {}

	data["id"] = map_id
	data["region"] = region_id
	if region_id=="unova" and map_id.begins_with("unova_pass_") and unova_era=="bw":
		# The same pier serves two different ports over the two chapters.
		# set_unova_era invalidates this cache, including the sign text.
		const Passages=preload("res://core/world_passages.gd")
		for warp in data.warps:
			var port:=Passages.unova_terminus(data,warp.to,unova_era)
			if port.map!=warp.to.map:
				warp.to=Passages.atlas_return(data,port,load_map(region_id,port.map))
		for obj in data.objects:
			if obj.has("bw_text"):obj.text=obj.bw_text
	if data.get("alola_native",false):
		data.objects.append_array(load("res://core/alola_routes.gd").objects(data))
	if region_id=="kalos" and data.has("kalos_zone"):
		data.objects=load("res://core/kalos_side.gd").map_objects(data).duplicate()
		data.objects.append_array(preload("res://core/kalos_items.gd").objects(data))
		data.objects.append_array(preload("res://core/kalos_hotel.gd").objects(data))
		if data.get("kalos_center",false):
			data.objects.append({"kind":"pc","name":"电脑","at":data.kalos_anchors.pc,"native_fixture":data.has("street_plan")})
	if data.has("platinum_native"): preload("res://core/sinnoh_field.gd").populate(data)
	region["maps"][map_id] = data
	return data

## 种族值可被存档覆盖（修改器改的东西要能存下来），所以留一份原始表做底
var base_species: Dictionary = {}

func snapshot_species() -> void:
	base_species = species.duplicate(true)

## 把存档里的种族值覆盖合并进生效表；没覆盖的保持原始值
func apply_species_overrides(ov: Dictionary) -> void:
	if base_species.is_empty():
		snapshot_species()
	for id in base_species.keys():
		var row: Dictionary = (base_species[id] as Dictionary).duplicate(true)
		var key := str(id)
		if ov.has(key):
			var patch: Dictionary = ov[key]
			var base: Dictionary = row.get("base", {}).duplicate(true)
			for k in base.keys():
				if patch.has(k):
					base[k] = int(patch[k])
			row["base"] = base
			# An edit affects this species in every form. Preserve each
			# form's own values for the five (or fewer) untouched stats.
			for form in row.get("forms",[]):
				if form.has("base"):
					for stat in base:
						if patch.has(stat):form.base[stat]=int(patch[stat])
			if patch.has("catch_rate"):
				row["catch_rate"] = int(patch["catch_rate"])
		species[id] = row

## 商店货架：也走数据，加商品不用改界面
const SHOP_PATH := "res://content/shop.json"

func load_shop(region_id := "") -> Array:
	var rows = load_json(SHOP_PATH)
	if rows == null or not (rows is Array):
		return []
	if region_id.is_empty():
		return rows
	return rows.filter(func(g): return str(g.get("region", region_id)) == region_id)

func species_of(species_id: int) -> Dictionary:
	return species.get(species_id, {})

func move_of(move_id: int) -> Dictionary:
	return moves.get(move_id, {})

## ---------- 形态 ----------
## Mega、极巨化、地区形态都是同一只宝可梦的形态，不是新的图鉴号。
## 取形态就用这里，别自己拼字段。

func forms_of(species_id: int) -> Array:
	var sp: Dictionary = species.get(species_id, {})
	var f = sp.get("forms", [])
	return f if f is Array else []

func form_of(species_id: int, form_key: String) -> Dictionary:
	if form_key == "":
		return {}
	for f in forms_of(species_id):
		if f is Dictionary and String((f as Dictionary).get("key", "")) == form_key:
			return f
	return {}

## 把形态叠在物种上：种类、属性、种族值、立绘都可能是形态自己的
func stats_of(species_id: int, form_key: String = "") -> Dictionary:
	var sp: Dictionary = species.get(species_id, {})
	if sp.is_empty():
		return {}
	var f := form_of(species_id, form_key)
	if f.is_empty():
		return sp
	var out := sp.duplicate(true)
	out["form"] = form_key
	out["types"] = f.get("types", sp.get("types", []))
	out["base"] = f.get("base", sp.get("base", {}))
	var label := String(f.get("label", ""))
	if label != "":
		out["name"] = "%s（%s）" % [String(sp.get("name", "?")), label]
	if not (f.get("abilities", []) as Array).is_empty():
		# Earlier tables store form traits by ID, some additional forms
		# use the ability key. Never turn a key such as LEVITATE into 0.
		var traits:Array=[]
		for ref in f.abilities:
			var id:=int(ability_ids.get(ref,0)) if ref is String and not ref.is_valid_int() else int(ref)
			if abilities.has(id) and not traits.has(id):traits.append(id)
		if not traits.is_empty():out["abilities"]=traits
	return out

## 立绘：形态有自己的图就用形态的
## 队伍/箱子这种小格用游戏里的像素立绘（64x64），大图鉴才用官方画
func party_sprite_path(species_id: int) -> String:
	var p := "res://assets/party/%d.png" % species_id
	if ResourceLoader.exists(p):
		return p
	return sprite_path(species_id)


## 队伍 / 详情界面用的大立绘（官方 artwork，128px），没有就退回像素图
func party_hd_path(species_id: int) -> String:
	var p := "res://assets/party_hd/%d.png" % species_id
	if ResourceLoader.exists(p):
		return p
	return party_sprite_path(species_id)


func sprite_path(species_id: int, form_key: String = "") -> String:
	var f := form_of(species_id, form_key)
	var p := String(f.get("sprite", "")) if not f.is_empty() else ""
	if p != "":
		return p
	return "res://assets/mon/%d.png" % species_id

## 这只在战斗中能变成什么：mega 优先，否则 gmax，没有就空
func battle_form_of(species_id: int, form_key: String = "") -> Dictionary:
	for f in forms_of(species_id):
		if not (f is Dictionary):
			continue
		if String(f.get("kind", "")) in ["mega", "gmax"]:
			return f
	return {}

## ---------------- 战斗中的变化系统 ----------------
## Mega / 超极巨：看形态表；Z 招式与极巨招式：看 gimmicks.json。
## 这三套在原版都是一场战斗只能用其中一种，不能叠加。

## 进化道具的中文名：源码里写 ITEM_FIRE_STONE，界面要显示「火之石」
## 属性中文名：火 / 水 / 草，界面上不显示英文 key
func type_name(key: String) -> String:
	return String(types_cn.get(key, key))

## 树果中文名
## 特性效果：没写的特性返回空字典，调用方靠默认值兜底
func ability_effect(name: String) -> Dictionary:
	var d = ability_effects.get(name, {})
	return d if d is Dictionary else {}

func berry_def(key: String) -> Dictionary:
	var d = berries.get(key.to_lower(), {})
	return d if d is Dictionary else {}

func berry_name(key: String) -> String:
	var d := berry_def(key)
	return String(d.get("name", key))

func item_name(key: String) -> String:
	if preload("res://core/alola_z.gd").crystal(key):return preload("res://core/alola_z.gd").label(self,key)
	if preload("res://core/kalos_mega.gd").STONES.has(key):return load("res://core/kalos_side.gd").stone_name(key)
	if key=="HEART_SCALE":return "心之鳞片"
	if key in ["WEAKNESS_POLICY","SAFETY_GOGGLES"]:
		return str(load("res://core/kalos_side.gd").data().items[key])
	if key.ends_with("_GEM") and not held_items.has(key):return load("res://core/unova_side.gd").item_name(key)
	return String((held_items.get(key, {}) as Dictionary).get("name", key))

func evo_item_name(key: String) -> String:
	return String(evo_items.get(key.replace("ITEM_", ""), key.replace("ITEM_", "")))

## The item ID is shared by map pickups, the shop, bag slots and evolution rules.
func evo_item_key(value: String) -> String:
	var key := value.trim_prefix("ITEM_")
	if key == "UP_GRADE":
		key = "UPGRADE"
	if evo_items.has(key):
		return key
	return str(evo_keys_by_name.get(value, ""))

func bag_evo_key(row: Dictionary) -> String:
	for field in ["evo", "item", "name"]:
		var key := evo_item_key(str(row.get(field, "")))
		if not key.is_empty():
			return key
	return ""

# Some route gifts, cafés and older saves used "medicine" for the same pocket.
func bag_category(key: String) -> String:
	return "heal" if key == "medicine" else key

func field_item_fields(row: Dictionary) -> Dictionary:
	var evo_key := bag_evo_key(row)
	if not evo_key.is_empty():
		return {"name":evo_item_name(evo_key), "category":"evo", "evo":evo_key}
	var name := str(row.get("name", ""))
	var key := str(row.get("item", name)).trim_prefix("ITEM_")
	if berry_keys_by_name.has(name):
		return {"name":name,"category":"berry","berry":berry_keys_by_name[name]}
	if name in tera_shards.values():
		return {"name":name,"category":"tera","tera":tera_shards.find_key(name)}
	if name in ["RageCandyBar","愤怒馒头"] or key=="RAGE_CANDY_BAR":
		return {"name":"愤怒馒头","category":"heal"}
	var machine := ""
	if key.length() == 4 and key.right(2).is_valid_int():
		if key.begins_with("TM"): machine = "招式学习器 " + key.right(2)
		if key.begins_with("HM"): machine = "秘传学习器 " + key.right(2)
	if tm_map.has(name): machine = name
	if tm_map.has(machine): return {"name":machine, "category":"tm"}
	if FIELD_BATTLE_ITEMS.has(key): return {"name":FIELD_BATTLE_ITEMS[key], "category":"battle"}
	if name in FIELD_BATTLE_ITEMS.values(): return {"name":name, "category":"battle"}
	var held := str(row.get("held", key))
	if not held_items.has(held) and held_keys_by_name.has(name):
		held = str(held_keys_by_name[name])
	if held_items.has(held):
		return {"name":item_name(held), "category":"held", "held":held}
	if not name.is_empty() and bag_category(str(row.get("category", ""))) == "heal":
		return {"name":name, "category":"heal"}
	return {}

func normalize_bag(bag: Array) -> Array:
	var result := []
	var stacks := {}
	for old in bag:
		if not old is Dictionary:
			continue
		var fields := field_item_fields(old)
		if fields.is_empty():
			result.append(old)
			continue
		var name := str(fields.name)
		if not stacks.has(name):
			var row: Dictionary = old.duplicate()
			row.merge(fields, true)
			row["count"] = 0
			stacks[name] = row
			result.append(row)
		stacks[name]["count"] += maxi(0, int(old.get("count", 0)))
	return result

## 超极巨专属招式的附加效果；没有就返回空
func gmax_effect(move_id: int) -> Dictionary:
	var e = gmax_effects.get(move_id, {})
	return e if e is Dictionary else {}

## 这个属性能用的 Z 招式（通用那条）
func z_move_for_type(ty: String) -> int:
	return int((gimmicks.get("z_by_type", {}) as Dictionary).get(ty, 0))

## 专属 Z 招式：只有那几只宝可梦有
func z_move_for_species(species_key: String) -> int:
	return int((gimmicks.get("z_exclusive", {}) as Dictionary).get(species_key, 0))

## 这个属性极巨化后的招式
func max_move_for_type(ty: String) -> int:
	return int((gimmicks.get("max_by_type", {}) as Dictionary).get(ty, 0))

## 超极巨专属招式：物种 + 属性
func gmax_move_for(species_key: String, ty: String) -> int:
	var row = (gimmicks.get("gmax_by_species", {}) as Dictionary).get(species_key, {})
	if not (row is Dictionary):
		return 0
	return int((row as Dictionary).get(ty, 0))

## Z 招式威力：按基础招式威力换算
func z_power(base_power: int) -> int:
	for row in gimmicks.get("z_power", []):
		if base_power >= int(row[0]):
			return int(row[1])
	return 100

## 极巨招式威力：先算档位，再按属性区分（格斗/毒偏弱）
func max_power(base_power: int, ty: String) -> int:
	var tier := 1
	for row in gimmicks.get("max_power", {}).get("tier_up", []):
		if base_power >= int(row[0]):
			tier = int(row[1])
			break
	var table: Array = (gimmicks.get("max_power", {}).get("weak", [])
		if ty in ["fighting", "poison"] else gimmicks.get("max_power", {}).get("normal", []))
	if table.is_empty():
		return 100
	return int(table[clampi(tier - 1, 0, table.size() - 1)])

func battle_forms_of(species_id: int) -> Array:
	var out: Array = []
	for f in forms_of(species_id):
		if f is Dictionary and String(f.get("kind", "")) in ["mega", "gmax"]:
			out.append(f)
	return out
