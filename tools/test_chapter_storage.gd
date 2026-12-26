extends "res://tools/galar_visit.gd"
## Shared slot. Actual travel and START inputs, scoped story milestones for the
## before/after comparisons. The journey runs cover obtaining each partner.
const TRIP=preload("res://tools/regional_start.gd")
const ARRIVALS=[
	["sinnoh","s",387,"x"],["unova","u1",495,"x"],["unova","u2",498,"x"],
	["kalos","k",650,"y"],["alola","a",722,"ultra_moon"]]
var opened:=0
var locked:=0
var storage:=[]
var matches:=0

func via_start(blocked:bool,tag:="")->bool:
	game._toggle_start_menu()
	await process_frame
	if not choose("电脑"):return false
	await process_frame
	if game.panel_open!=2 or game.start_menu.visible:issue("stack");return false
	if blocked:
		if game._dialogs.is_empty():issue("direct PC");return false
		locked+=1
	else:
		if not game.menu_layer.get_child(-1).get_script().resource_path.ends_with("pc_ui.gd"):issue("PC denial");return false
		opened+=1
	if not tag.is_empty():await photo(tag)
	game._on_back()
	for _i in 3:await process_frame
	if not game.start_menu.visible or game.panel_open!=1:issue("return to START");return false
	game._close_start_menu()
	await process_frame
	return true

func check_boxes()->bool:
	var actual:=[]
	for box in game.save_data.boxes:
		for item in box.mons:
			if item is Dictionary and not item.is_empty():actual.append(JSON.stringify(item,"",true))
	if actual!=storage:
		for i in mini(actual.size(),storage.size()):
			var a:Dictionary=JSON.parse_string(actual[i])
			var before:Dictionary=JSON.parse_string(storage[i])
			if a!=before:
				for k in a.keys()+before.keys():
					if not a.has(k) or not before.has(k) or a[k]!=before[k]:issue("field "+str([k,a.get(k),before.get(k)]));return false
				issue("partner %d"%i);return false
			if not matches and not i and actual[i]!=storage[i]:
				print("Numeric normalization: ",storage[i].left(85)," => ",actual[i].left(85))
		if actual.size()!=storage.size():issue("wrong box "+str([actual.size(),storage.size()]));return false
	matches+=1
	return true

func chapter(entry:Array)->void:
	var region:String=entry[0]
	var era:String=entry[1]
	for m in game.save_data.party:
		if m is Dictionary and not m.is_empty():storage.append(JSON.stringify(m,"",true))
	if era=="u2":
		game._flags().u1_ghetsis=true
		game._choose_unova_sequel()
		if not choose("寄存队伍，重新组队"):return
	elif not await TRIP.enter(game,region,"boxed",entry[3]):issue("arrival "+region);return
	await process_frame
	game._close_all_dialogs()
	current=world.map_data.id
	if world.map_data.region!=region or not game._flags().get(era+"_started",false) or game._has_party():issue("era "+era);return
	if not check_boxes() or not await via_start(true,era+"_lock"):return
	game._flags()[era+"_starter"]=entry[2]
	game.save_data.party=[load("res://core/party.gd").make(int(entry[2]),5,[33])]
	game._persist()
	game._restore_from_save()
	saved+=1
	await process_frame
	game._close_all_dialogs()
	if not await via_start(false,era+"_pc"):return
	check_boxes()

func run()->void:
	await begin("galar")
	var member:Dictionary=load("res://core/party.gd").make(813,15,[33,45,52,98])
	member.held="LEFTOVERS"
	member.pp[1]=2
	member.shiny=true
	member.shiny_kind="square"
	game.save_data.party=[member]
	enter("galar_player_home",{"g_started":true,"g_version":"sword"})
	if await via_start(true,"before"):
		game._flags().g_starter=813
		await via_start(false)
	if problems:await done();return
	for mid in ["galar_gym_3_mission","galar_gym_4_pitch","galar_turffield_mission","galar_battle_tower_field"]:
		enter(mid,{})
		if not await via_start(true):break
	enter("galar_wedgehurst_center_lab",{})
	if not problems:
		if not game._in_pokemon_center():issue("center")
		game._toggle_start_menu()
		if choose("工具") and choose("融合"):
			if "牵绊缰绳" not in str(game._last_dialog_lines()):issue("early fusion")
			game._on_back()
			for j in 3:await process_frame
			game._close_start_menu()
			await process_frame
	for entry in ARRIVALS:
		if not problems:await chapter(entry)
	if storage.size()!=5 or matches!=10 or opened!=6 or locked!=10 or saved!=5:issue("coverage")
	print("CHAPTER STORAGE ","PASS" if not problems else "FAIL"," locked=",locked," ready=",opened," preserved=",storage.size()," checks=",matches," loads=",saved)
	await done()
