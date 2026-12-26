extends "res://tools/galar_visit.gd"
## Isolated inspection of tower doors, the mural and the scroll prompts.
## The expansion journey replays the ten actual trainer battles.
var pages:=0
var denied:=0
var returns:=0
var scrolls:=0
var deferred:=0

func challenge(pos:Vector2i)->bool:
	if not walk(pos):return false
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	await process_frame
	return true

func test(style:String)->void:
	var flow:=style=="water"
	var start:="armor_water_tower" if flow else "armor_towers"
	var prefix:="armor_"+style+"_floor_"
	var version:="shield" if flow else "sword"
	var code:="dlc_"+style
	var f:Dictionary=game._flags()
	f.clear()
	var pupil:Dictionary=load("res://core/galar_expansion.gd").mon(891,45)
	pupil.moves=[33,43,67,68]
	pupil.pp=[9,7,6,5]
	pupil.armor_kubfu=true
	game.save_data.party=[pupil]
	enter(start,{"g_started":true,"g_version":version,"g_starter":813,"dlc_pass":true,
		"dlc_dojo":true,"dlc_tower_choice":true,"dlc_tower":style})
	for i in range(1,6):
		var id:=prefix+str(i)
		if not door(id,Vector2i.UP):return
		if not read_at(2,8,str(i)+"层"):return
		pages+=1
		if not face(Vector2i(8,5),"role",code+str(i)):return
		if not store_here():return
		if i==1 or i==5:await photo(style+str(i))
		if i<5:
			var next:Dictionary=world.map_data.warps[1].to
			game._do_warp(next)
			if world.map_data.id!=id or not game.toast.text.contains("先通过"):issue("skipped floor");return
			denied+=1
			game.toast.hide()
		elif not world._npc_at(Vector2i(8,3)).is_empty():issue("early scroll")
		scene({code+str(i):true})
		clear_at(8,5)
	if not door(prefix+"4",Vector2i.DOWN):return
	if not door(prefix+"5",Vector2i.UP):return
	if not face(Vector2i(8,3),"role",code+"_scroll"):return
	await photo(style+"-read")
	if not await challenge(Vector2i(8,4)) or not choose("稍后再读"):return
	await process_frame
	if not store_here():return
	if game._flags().get("dlc_urshifu",false) or game.save_data.party[0].species_id!=891:issue("evolved on cancel");return
	deferred+=1
	if not await challenge(Vector2i(8,4)) or not choose("一起读卷轴"):return
	await process_frame
	await photo(style+"-choice")
	if not choose("稍后再读"):return
	await process_frame
	if game._flags().get(code+"_scroll",false) or game.save_data.party[0].moves[2]!=67:issue("learned on cancel");return
	deferred+=1
	if not await challenge(Vector2i(8,4)) or not choose("一起读卷轴"):return
	await process_frame
	if not choose("忘记「%s」"%db.move_of(67).name):return
	await process_frame
	game._close_all_dialogs()
	if not store_here():return
	var target:="URSHIFU_RAPID_STRIKE" if flow else ""
	var mv:=746 if flow else 745
	pupil=game.save_data.party[0]
	if int(pupil.species_id)!=892 or pupil.form!=target or not game._flags().get("dlc_urshifu",false):issue("evolution")
	if Array(pupil.moves).map(func(t):return int(t))!=[33,43,mv,68] or pupil.pp[2]!=db.move_of(mv).pp or pupil.pp[0]!=9:issue("moves "+str(pupil.moves))
	if load("res://core/dex_variants.gd").status(game.save_data.dex_variants,892,target)!=2:issue("dex "+str(target))
	clear_at(8,3)
	scrolls+=1
	game._flags().erase(code+"_scroll")
	if not store_here():return
	clear_at(8,3)
	for i in range(4,0,-1):
		if not door(prefix+str(i),Vector2i.DOWN):return
	if not door(start,Vector2i.DOWN):return
	returns+=1

func run()->void:
	await begin("galar")
	for style in ["dark","water"]:
		await test(style)
		if problems:break
	if pages!=10 or denied!=8 or deferred!=4 or scrolls!=2 or returns!=2 or saved!=16 or transitions!=24:issue("coverage")
	print("TOWER STYLES ","PASS" if not problems else "FAIL"," steps=",steps," trips=",transitions," trainers=",pages," denied=",denied,
		" scrolls=",scrolls," postpone=",deferred," saves=",saved," issues=",problems)
	await done()
