extends "res://tools/island_route.gd"
## Both halves of the postgame walk start at the ranch.
var contacts:=0
var cabinets:=0
var shifted:=0
var shops:=0
var saved:=0
var sights:=0

func role(id:String)->bool:
	for n in world.npcs:
		if n.get("alola_side","")==id:
			if speak(vec(n.at),"alola_side",id):
				contacts+=1
				return true
			return false
	issue("missing "+id)
	return false

func flag(k:String)->void:
	world.taken[k]=true
	world.refresh_story_actors(world.taken)
	travel=flood(PackedByteArray(),{})

func save_here()->void:
	var at:Vector2i=world.player_pos
	if not game._persist():issue("save");return
	game._restore_from_save()
	if world.map_data.id!=current or at!=world.player_pos:issue("reload");return
	saved+=1
	travel=flood(PackedByteArray(),{})

func front(x:int,id:String)->bool:
	if not walk(Vector2i(x,19)):return false
	world.step_interact()
	if world.last_npc.get("alola_side","")!=id:issue("counter "+id);return false
	cabinets+=1
	game._on_action()
	await process_frame
	if game.panel_open!=1:issue("counter menu "+id);return false
	return true

func entry(v:String)->void:
	for id in ["tree_gate","tree_partner"]:
		if not role(id):return
		game._on_action()
		await process_frame
		if not choose("稍后再来"):return
		await process_frame
	if v=="sun" and walk(Vector2i(22,23)):await photo("welcome")
	flag("as_tree_gate")
	save_here()
	for n in world.npcs:
		if n.get("alola_side","") in ["tree_partner","tree_gate"]:issue("lingering guest");return
	shifted+=1
	if v=="moon" and walk(Vector2i(22,15)):await photo("crown")
	if not await front(12,"tree_desk"):return
	if not choose("离开"):return
	await process_frame
	if v=="sun":await photo("sign-up")
	var offers:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://content/alola_side_bp.json"))
	var prize:Array=offers["usum" if v.begins_with("ultra") else "sm"][0]
	var old:int=game._bag_count(prize[0])
	for extra in [-1,0]:
		game.save_data.bp=int(prize[2])+extra
		if not await front(32,"tree_shop"):return
		if not choose("%s　%d BP"%[prize[0],prize[2]]):return
		await process_frame
		if extra:
			if game.save_data.bp!=int(prize[2])-1 or game._bag_count(prize[0])!=old:issue("balance");return
		elif game.save_data.bp!=0 or game._bag_count(prize[0])!=old+1:issue("exchange");return
		game._close_all_dialogs()
		shops+=1
	save_here()

func round_trip(v:String)->void:
	game._flags().clear()
	enter("alola_ancient_path",{"a_version":v,"a_started":true,"a_hapu":true,"a_flute1":true,"a_starter":722,
		"a_champion":true,"as_ub5":true,"as_cube":true})
	for area in ["poni_grove","poni_plains","poni_meadow","poni_gauntlet","battle_tree","resolution_cave_184"]:check_gate(area,true)
	flag("a_credits")
	if not through("poni_grove",Vector2i.RIGHT):return
	if v.begins_with("ultra"):
		if not role("ultra_balls"):return
		flag("as_ultra_balls")
		if not role("groves0" if v.ends_with("sun") else "grovem0"):return
	else:
		if not role("cell72") or not role("cell73"):return
	if not through("poni_plains",Vector2i.UP):return
	if v=="sun" and walk(Vector2i(66,65)):await photo("grotto")
	if not through("plains_grotto",Vector2i.UP):return
	if v.begins_with("ultra") and not role("kommo"):return
	if v=="ultra_sun":await photo("stone")
	if not through("poni_plains",Vector2i.DOWN):return
	if world.player_pos!=Vector2i(66,64):issue("wrong exit");return
	if not through("poni_meadow",Vector2i.UP):return
	if not speak(Vector2i(22,77),"name","采蜜人"):return
	if v=="sun":await photo("islet")
	if not through("resolution_cave",Vector2i.UP):return
	if not through("resolution_cave_184",Vector2i.UP):return
	if not role("zygarde" if v.begins_with("ultra") else "ub050"):return
	if v in ["moon","ultra_sun"]:await photo("ring"+v)
	sights+=1
	save_here()
	if not through("resolution_cave",Vector2i.DOWN):return
	if not through("poni_meadow",Vector2i.DOWN):return
	if not walk(Vector2i(16,28)):return
	if v=="sun":await photo("iris")
	if not through("poni_plains",Vector2i.DOWN):return
	if not through("poni_coast",Vector2i.UP):return
	if not through("poni_gauntlet",Vector2i.UP):return
	if not role("usumtrade6" if v.begins_with("ultra") else "smtrade4"):return
	if v=="sun":await photo("trade")
	if not through("battle_tree",Vector2i.UP):return
	await entry(v)
	if not through("poni_gauntlet",Vector2i.DOWN):return
	if not walk(Vector2i(69,30)):return
	if v=="moon":await photo("east")
	if not through("poni_coast",Vector2i.DOWN):return
	if not through("poni_plains",Vector2i.DOWN):return
	if not through("poni_grove",Vector2i.DOWN):return
	if not through("ancient_path",Vector2i.LEFT):return

func run()->void:
	await begin("alola","sun")
	game.save_data.party=[load("res://core/party.gd").make(722,51,[33])]
	for v in ["sun","moon","ultra_sun","ultra_moon"]:await round_trip(v)
	if transitions!=72 or locks!=24 or shifted!=4 or contacts!=26 or cabinets!=12 or shops!=8 or saved!=12 or sights!=4:issue("coverage")
	print("PONI TREE ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" gates=",locks," actors=",contacts," retired=",shifted," desks=",cabinets," BP=",shops," saved=",saved,
		" encounters=",sights," issues=",problems.size())
	await done()
