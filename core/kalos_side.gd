extends RefCounted
## Optional field events in Kalos share the same inventory and party as every other region.
const Party := preload("res://core/party.gd")
const Dex := preload("res://core/dex_variants.gd")
const FR := preload("res://core/frlg_sidequests.gd")
const Quest := preload("res://core/kalos_side_quests.gd")
const Maison := preload("res://core/kalos_side_maison.gd")
const Nursery := preload("res://core/kalos_side_nursery.gd")
static var archive: Dictionary
static var by_map: Dictionary
static var by_id: Dictionary

static func data() -> Dictionary:
	if archive.is_empty():
		archive=JSON.parse_string(FileAccess.get_file_as_string("res://content/kalos_side.json"))
		for row in archive.events:
			for location in row.get("hiding_places",[row.map]):
				by_map.get_or_add(str(location),[]).append(row)
			by_id[str(row.id)]=row
	return archive

static func stone_name(key: String) -> String:
	return str(data().stones.get(key,""))

static func give_stone(g,key: String) -> void:
	var label:=stone_name(key)
	if label!="":g._give_bag_item(label,"held",key)

static func version(flags: Dictionary) -> String:
	return str(flags.get("k_version","x")).to_lower()

# If the hour rolls over while waiting in a field, the glint changes
# without re-entering. Defer spawning under a stationary character.
static func refresh_glints(g)->void:
	if not g._flags().get("ks_sundial",false):return
	var m:Dictionary=g.world.map_data
	for row in by_map.get(str(m.id),[]):
		if row.action!="dusk":continue
		var show:=eligible(row,g._flags())
		if show==g.world.npcs.any(func(n):return n.get("kalos_side","")==row.id):continue
		var loc:Array=m.kalos_anchors[row.anchor]
		if show and g.world.player_pos==Vector2i(loc[0],loc[1]):continue
		g.world.refresh_story_actors(g._flags())
		g._apply_defeated()
		break

static func eligible(row: Dictionary,flags: Dictionary,hour: int=-1) -> bool:
	for f in row.requires:
		if not flags.get(f,false):return false
	for f in row.until:
		if flags.get(f,false):return false
	if row.get("version","")!="" and row.version!=version(flags):return false
	if row.action=="dusk":return preload("res://core/kalos_sundial.gd").stone_hour(hour)
	return true

static func roster_mon(g,id: int,level: int) -> Dictionary:
	return Party.make(id,level,preload("res://core/kalos_field.gd").moves_for(id,level))

static func mark(g,key: String) -> void:
	g._flags()[key]=true
	g.world.refresh_story_actors(g._flags())
	g._persist()

static func save_event(g,row: Dictionary) -> void:
	mark(g,"ks_"+str(row.id))

static func kanto_gift(g,done: Callable) -> void:
	if g._flags().get("ks_kanto_gift",false):
		done.call()
		return
	var options:=["妙蛙种子","小火龙","杰尼龟"]
	g._pick("布拉塔诺博士 · 想和谁一起旅行？",options,func(i):
		if i<0 or i>=3:return
		if not g._flags().get("ks_kanto_gift",false):
			var id:=int([1,4,7][i])
			var key:=str(["VENUSAURITE","CHARIZARDITE_"+version(g._flags()).to_upper(),"BLASTOISINITE"][i])
			g._store_mon(roster_mon(g,id,10))
			give_stone(g,key)
			g._flags().ks_kanto_species=id
			mark(g,"ks_kanto_gift")
			g._show_toast("收下了%s和%s。"%[options[i],stone_name(key)])
		done.call(),func():preload("res://core/hoenn_campaign.gd").abort_event(g))

static func decorate(m: Dictionary,flags: Dictionary,npcs: Array) -> Array:
	if not str(m.get("id","")).begins_with("kalos_"):return npcs
	data()
	var result:=npcs.duplicate()
	var anchors: Dictionary=m.get("kalos_anchors",{})
	var occupied: Array=[]
	for n in result:occupied.append(n.get("at",[]))
	for row in by_map.get(str(m.id),[]):
		if not eligible(row,flags):continue
		if row.has("hiding_places") and row.hiding_places[posmod(int(flags.get("ks_mimi_hide",0)),row.hiding_places.size())]!=m.id:continue
		var at: Array=anchors.get(str(row.anchor),[])
		if at.is_empty():continue
		if occupied.has(at):
			for i in range(12,0,-1):
				var candidate: Array=anchors.get("side%d"%i,[])
				if not candidate.is_empty() and not occupied.has(candidate):
					at=candidate
					break
		if occupied.has(at):continue
		occupied.append(at)
		var actor:={"at":at,"name":row.name,"role":"kalos_side_"+str(row.id),"kalos_side":row.id,"gfx":row.gfx,"facing":"down"}
		if (str(row.gfx).begins_with("kalos_") or str(row.gfx).begins_with("fr_")) and ResourceLoader.exists("res://assets/npc/%s.png"%row.gfx):actor.field_art=row.gfx
		var cast: Dictionary=data().get("cast",{})
		if cast.has(row.name):actor.field_art=cast[row.name]
		if row.action=="wild_berry":actor.unova_prop="berry_tree"
		if row.id=="bird":
			var id:=Quest.bird_id(flags)
			actor.field_art={144:"fr_side_articuno",145:"fr_side_zapdos",146:"fr_side_moltres"}[id]
			actor.name={144:"急冻鸟",145:"闪电鸟",146:"火焰鸟"}[id]
		result.append(actor)
	for i in m.get("kalos_trellis",[]).size():
		result.append({"at":m.kalos_trellis[i],"kalos_plot":i,"orchard":str(i),"local_id":"trellis_%d"%i,
			"field_prop":"field_berry_soil","name":"第%d垄 · 第%d株"%[floori(i/6.0)+1,i%6+1],"facing":"down"})
	return result

static func map_objects(m: Dictionary) -> Array:
	var originals: Array=m.get("objects",[])
	if m.get("id","")!="kalos_8":return originals
	var all:=originals.duplicate()
	for i in 3:
		var at: Array=m.get("kalos_anchors",{}).get(["side10","side11","side12"][i],[])
		if at.size()==2:all.append({"kind":"hidden" if i>0 else "item","at":at,"flag":"ks_heart_scale_%d"%i,"kalos_item":["心之鳞片","other"],"requires_moves":["SURF"] if i==2 else []})
	return all

static func object_action(_g,_o: Dictionary) -> bool:
	return false

static func talk(g,npc: Dictionary) -> bool:
	if npc.has("lumiose_trade"):
		preload("res://core/kalos_markets.gd").talk(g,npc.lumiose_trade)
		return true
	if npc.has("kiloude_duty"):
		preload("res://core/kalos_kiloude.gd").talk(g,npc)
		return true
	if preload("res://core/kalos_wheels.gd").talk(g,npc):return true
	if npc.get("kalos_meteor",false):
		var ready:=func(mon:Dictionary):
			return "dragon" in mon.get("types",[]) and int(mon.get("friendship",70))>=255 and not FR.knows(mon,434) and not mon.get("egg",false)
		if not g.save_data.party.any(func(m):return m is Dictionary and ready.call(m)):
			g._dialog(["流星群的威力源于信任。带一只亲密度达到最高、还不会这招的龙属性伙伴来找我吧。"],npc.name)
		else:
			FR.pick_party(g,"让哪只伙伴学习流星群？",ready,func(slot):g._tm_teach_one(434,slot,Data.move_of(434).name,true))
		return true
	if npc.get("kalos_caps",false):
		preload("res://core/kalos_side_city.gd").boutique(g,false)
		return true
	if npc.get("home_rest",false):
		g._heal_party()
		g._persist()
		g._dialog([npc.lines[0],"大家都恢复精神了。路上小心！"],npc.name)
		return true
	if npc.has("kalos_plot"):
		if g._flags().get("ks_orchard",false):
			preload("res://core/kalos_side_orchard.gd").plot(g,int(npc.kalos_plot),g.save_data.get_or_add("kalos_garden",{}))
		else:g._dialog(["北门旁的园主人正拿着喷壶，先跟他打个招呼吧。"])
		return true
	var id:=str(npc.get("kalos_side",""))
	if id=="":return false
	data()
	var row: Dictionary=by_id.get(id,{})
	if row.is_empty() or not eligible(row,g._flags()):return true
	match str(row.action):
		"recall","delete":preload("res://core/kalos_side_machines.gd").reminder(g,row.action=="delete")
		"skater":preload("res://core/kalos_side_city.gd").learn(g,row)
		"galette":preload("res://core/kalos_side_city.gd").galette(g)
		"boutique":preload("res://core/kalos_side_city.gd").boutique(g,row.couture)
		"coupon":
			g._give_item("折价券",1,"other")
			save_event(g,row)
			g._dialog(["这是当年配信的折价券。在服装店结账时使用，就能以半价买下选中的商品。"],row.name)
		"inver":preload("res://core/kalos_side_city.gd").inverse(g)
		"maison":Maison.open(g)
		"bp":Maison.exchange(g)
		"chateau":Maison.chateau(g)
		"daycare":Nursery.open(g)
		"safari":preload("res://core/kalos_side_explore.gd").safari(g)
		"orchard","plot","compost","wild_berry":preload("res://core/kalos_side_orchard.gd").interact(g,row)
		_:Quest.interact(g,row)
	return true

static func use_item(g,name: String) -> bool:
	if str(g.world.map_data.get("region",""))!="kalos":return false
	return Quest.use_item(g,name)

static func step(g) -> bool:
	preload("res://core/kalos_wheels.gd").step(g)
	if Nursery.step(g) or preload("res://core/kalos_side_explore.gd").step(g):return true
	return Quest.roam(g)
