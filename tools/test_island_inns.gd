extends "res://tools/island_visit.gd"
## Keep the player on the public floor, including the two trials with dual exits.
var campaign
var side
const HAUS=["tourism_bureau","center_hauoli","ilima_room","photo_hauoli",
	"hauoli_city_hall","hauoli_police","festival_plaza","malasada_shop","hauoli_mall"]
const WINGS={"motel_2":"2","motel_8":"8","motel_13":"13","tide_song":"heahea","aether_house":"15",
	"dimensional_lab":"heahea","zygarde_lab":"16","mina_house":"seafolk","thrifty_mart":"royal",
	"seafolk_restaurant":"seafolk","paniola_salon":"paniola","photo_konikoni":"konikoni"}
const BASE={"a_started":true,"a_version":"ultra_sun","a_starter":722,"a_rotom":true,
	"a_hala":true,"a_credits":true,"as_hypno_open":true,"a_trainer":true}
var staged:=0
var seen:=0
var left_scene:=0
var served:=0
var desks:=0
var rests:=0
var suspects:=0
var lenses:=0
var products:=0

func shop(card:Dictionary)->void:
	if not walk(vec(card.at)+Vector2i.DOWN*2):return
	world.step_interact()
	if world.last_npc.get("name","")!=card.name:issue("clerk "+card.name);return
	game.save_data.money=4000
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("panel "+card.name);return
	var ui=game.menu_layer.get_child(-1)
	if not card.has("counter_goods"):
		if not choose("返回"):return
		desks+=1
	else:
		var last:Dictionary=card.counter_goods[2]
		var nm:String=last.name
		var old:int=game._bag_count(nm)
		await photo("menu"+current)
		if not choose("%d 元"%int(last.price)):return
		if game.save_data.money!=4000 or not ui.overlay:issue("payment before confirmation");return
		ui.purchase.pressed.emit()
		await process_frame
		if game._bag_count(nm)!=old+1 or game.save_data.money!=4000-int(last.price):issue("sale "+nm);return
		if not ui.has_method("handle_back"):issue("no exit");return
		game._on_back()
		await process_frame
		var mon:Dictionary=game.save_data.party[0]
		mon.hp=1
		game._use_bag_item(nm)
		await process_frame
		if not choose(str(mon.name)+"  1/"+str(int(mon.max_hp))):return
		await process_frame
		if game._bag_count(nm)!=old or mon.hp!=mini(mon.max_hp,101 if nm=="哞哞鲜奶" else 81):issue("drink")
		else:served+=1
	if game.panel_open>0:issue("uncleared panel")

func rest(n:Dictionary)->void:
	if not walk(vec(n.at)+Vector2i.DOWN*2):return
	for yes in [false,true]:
		game.save_data.party[0].hp=1
		game._on_action()
		if game._dialogs.is_empty() or not game._dialogs[-1].ask_mode or not str(game._last_dialog_lines()).contains("免费休息"):
			issue("not a motel");return
		game._dialogs[-1]._pick(yes)
		game._close_all_dialogs()
		var mon:Dictionary=game.save_data.party[0]
		if mon.hp!=(mon.max_hp if yes else 1):issue("rest decision")
		else:rests+=1
		await process_frame

func cross_city()->void:
	enter("alola_hauoli",BASE)
	for b in HAUS:
		if not through(b,Vector2i.UP):return
		match b:
			"malasada_shop":
				if not walk(Vector2i(8,7)):return
				var old:int=game._bag_count("大马拉萨达")
				game.save_data.money=750
				game._on_action()
				await process_frame
				if not choose("买一份　350元"):return
				await process_frame
				if game._bag_count("大马拉萨达")!=old+1 or game.save_data.money!=400:issue("bakery")
				else:products+=1
				game._close_all_dialogs()
			"hauoli_police":
				for x in [8,11,14]:
					if not walk(Vector2i(x,8)):return
					world.step_interact()
					if int(world.last_npc.get("field_species",97))!=97 or not str(world.last_npc.get("alola_side","")).begins_with("hypno"):
						issue("suspect "+str(world.last_npc))
					else:suspects+=1
			"photo_hauoli":await studio()
			"hauoli_city_hall":
				for x in [5,20]:
					if not walk(Vector2i(x,8)):return
					world.step_interact()
					if not world.last_npc.has("name"):issue("no clerk")
					else:desks+=1
			"tourism_bureau":
				if not walk(Vector2i(6,7)):return
				world.step_interact()
				if world.last_npc.get("name","")!="旅游服务员":issue("info desk")
				else:desks+=1
			_:
				if not walk(vec(world.map_data.spawn)):return
		await photo(b)
		if not through("hauoli",Vector2i.DOWN):return
		await photo("street-"+b)

func studio()->void:
	if not walk(Vector2i(11,10)):return
	game._on_action()
	await process_frame
	if not choose("翻看相册"):return
	await process_frame
	if game._dialogs.is_empty() or game._bag_count("阿罗拉相册")!=1:issue("album")
	else:lenses+=1
	game._close_all_dialogs()

func visit_wings()->void:
	for b in WINGS:
		enter("alola_"+WINGS[b],BASE)
		if not through(b,Vector2i.UP):return
		if b=="photo_konikoni":await studio()
		for row in world.map_data.npcs:
			if row.get("lodging",false):await rest(row)
			elif row.get("shop",false):await shop(row)
		if not walk(vec(world.map_data.spawn)):return
		await photo(b)
		if not through(WINGS[b],Vector2i.DOWN):return


func staging(v:String)->void:
	for k in WINGS:
		var mid:String="alola_"+k
		var m:Dictionary=db.load_map("alola",mid)
		var flags:={"a_started":true,"a_version":v}
		var page:Array=campaign.events_for(mid,flags)
		for e in page:
			for other in page:flags[other.id]=true
			for req in e.require:flags[req]=true
			flags[e.id]=false
			enter(mid,flags)
			var marks:Array=m.get("alola_staging",{}).get(e.id,[[e.anchor,"down"]])
			if marks.size()!=1+e.get("guests",[]).size():issue("partial cast "+e.id)
			for i in marks.size():
				var id:String=e.id if not i else "%s_guest%d"%[e.id,i]
				var pose:Array=marks[i]
				var spot:=vec(m.alola_anchors[pose[0]])
				if world._npc_at(spot).get("facing","")!=pose[1]:issue("direction "+id)
				if speak(spot,"role",id):staged+=1
			if v=="ultra_sun" and walk(vec(m.spawn)):await photo(e.id)
			world.taken[e.id]=true
			world.refresh_story_actors(world.taken)
			if world.npcs.any(func(n):return n.get("role","")==e.id):issue("remains "+e.id)
			else:left_scene+=1
		side.rows()
		for row in side.by_map.get(mid,[]):
			var f:={"a_started":true,"a_version":v}
			for req in row.require:f[req]=true
			f["as_"+str(row.get("group",row.id))]=false
			for key in row.get("until",[]):f[key]=false
			if not side.eligible(row,f):continue
			enter(mid,f)
			var pos:=vec(side.stage_mark(m,row))
			if speak(pos,"alola_side",row.id):seen+=1
			if v=="sun" and row.id in ["machine","anabel","ub5","eevee"]:await photo(row.id)
			if row.get("repeat",false):continue
			world.taken["as_"+str(row.get("group",row.id))]=true
			world.refresh_story_actors(world.taken)
			if world.npcs.any(func(n):return n.get("alola_side","")==row.id):issue("stays "+row.id)
			else:left_scene+=1

func run()->void:
	campaign=load("res://core/alola_campaign.gd")
	side=load("res://core/alola_side.gd")
	await begin("alola","ultra_sun")
	game.save_data.party=[load("res://core/party.gd").make(722,100,[33])]
	await cross_city()
	await visit_wings()
	for v in ["sun","moon","ultra_sun","ultra_moon"]:await staging(v)
	if transitions!=42 or products!=1 or suspects!=3 or served!=2 or rests!=8 or desks!=4 or lenses!=2 or staged<28 or seen<40:issue("coverage")
	print("ISLAND INTERIORS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" rests=",rests," drinks=",served," desks=",desks," pastry=",products," lenses=",lenses,
		" suspects=",suspects," cast=",staged," side=",seen," retired=",left_scene," issues=",problems.size())
	await done()
