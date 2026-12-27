extends RefCounted
## Editing operations shared by the draft and the save transaction.
const Party:=preload("res://core/party.gd")
const Recovery:=preload("res://core/recovery.gd")
const Fusion:=preload("res://core/fusion.gd")
const Growth:=preload("res://core/growth.gd")
const Crystals:=preload("res://core/alola_z.gd")

static func locked(it:Dictionary)->bool:
	var nm:=str(it.get("name",""))
	return nm==Data.REGION_TRANSFER_ITEM or it.get("category","")=="key" or nm.begins_with("秘传学习器") or Crystals.crystal(str(it.get("held","")))

static func catalogue(bag:Array)->Dictionary:
	# Only game items with an actual definition. An arbitrary string
	# must never turn into a plot key or a broken inventory entry.
	var goods:Dictionary={}
	var rows:Array=Data.load_shop().duplicate(true)
	for key in Data.held_items:
		rows.append({"name":Data.item_name(key),"category":"held","held":key})
	for name_text in Recovery.HEAL_TABLE:rows.append({"name":name_text,"category":"heal"})
	for key in Data.berries:rows.append({"name":Data.berry_name(key),"category":"berry","berry":key})
	for nm in Data.tm_map:
		if not nm.begins_with("秘传学习器"):rows.append({"name":nm,"category":"tm"})
	rows.append_array(bag.duplicate(true))
	for it in rows:
		it.erase("price")
		it.merge(Data.field_item_fields(it),true)
		if not locked(it):goods[str(it.name)]=it
	return goods

static func give(bag:Array,it:Dictionary,value:int)->void:
	if value<1 or locked(it):return
	for row in bag:
		if row.get("name","")==it.name:
			row.count=int(row.get("count",0))+value
			return
	var row:=it.duplicate(true)
	row.count=value
	bag.append(row)

static func return_items(m:Dictionary,bag:Array)->void:
	var key:=str(m.get("held",""))
	if key!="" and not Crystals.crystal(key):
		give(bag,{"name":Data.item_name(key),"category":"held","held":key},1)
	var berry:=str(m.get("berry",""))
	if berry!="":
		give(bag,{"name":Data.berry_name(berry),"category":"berry","berry":berry},1)

static func change_species(m:Dictionary,sid:int)->void:
	if m.is_empty() or m.has("fused_part") or int(m.species_id)==sid:return
	var old:Dictionary=Data.species_of(int(m.species_id))
	var next:Dictionary=Data.species_of(sid)
	var was_default:bool=str(m.get("tera_type",""))==str(m.get("types",[""])[0]) and not m.get("tera_changed",false)
	var growth:=str(next.get("growth","medium_fast"))
	if growth!=old.get("growth","medium_fast"):m.exp=Growth.exp_for_level(int(m.level),growth)
	match int(next.get("gender",255)):
		255:m.erase("sex")
		254:m.sex="female"
		0:m.sex="male"
		_:
			if not m.has("sex"):m.sex="male"
	for key in ["before_held_form","before_held_ability","gmax_factor","galar_gmax_key","gmax_active","tera_active","kalos_trim_until"]:m.erase(key)
	Party.evolve(m,sid)
	Party.set_form(m,str(m.form))
	Fusion.apply_held_form(m)
	if was_default and not m.types.is_empty():m.tera_type=m.types[0]

static func assign(m:Dictionary,idx:int,mid:int)->void:
	var moves:Array=m.get_or_add("moves",[])
	if idx<0 or idx>=4 or idx>moves.size():return
	var pp:Array=m.get_or_add("pp",[])
	pp.resize(mini(pp.size(),moves.size()))
	while pp.size()<moves.size():pp.append(Recovery.pp_limit(m,int(moves[pp.size()])))
	if mid==0:
		if moves.size()>1 and idx<moves.size():
			moves.remove_at(idx)
			pp.remove_at(idx)
		return
	if Data.move_of(mid).is_empty():return
	# JSON saves may contain a float-valued move ID. A swap must keep PP.
	var other:=-1
	for i in moves.size():
		if int(moves[i])==mid:other=i
	if other>=0:
		if idx<moves.size() and other!=idx:
			var old:int=int(moves[idx])
			var old_pp:int=int(pp[idx])
			moves[idx]=mid
			pp[idx]=pp[other]
			moves[other]=old
			pp[other]=old_pp
	elif idx==moves.size():
		moves.append(mid)
		pp.append(Recovery.pp_limit(m,mid))
	else:
		moves[idx]=mid
		pp[idx]=Recovery.pp_limit(m,mid)

static func refresh_storage(rows:Variant,edited:Dictionary)->void:
	if edited.is_empty():return
	if rows is Array:
		for row in rows:refresh_storage(row,edited)
	elif rows is Dictionary:
		if rows.has("species_id") and rows.has("level") and rows.has("max_hp"):
			if edited.has(int(rows.species_id)):Party.recalc(rows,true)
			if rows.has("fused_part"):refresh_storage(rows.fused_part,edited)
		else:
			for key in rows:refresh_storage(rows[key],edited)
