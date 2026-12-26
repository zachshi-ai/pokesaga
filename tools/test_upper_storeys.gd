extends "res://tools/galar_visit.gd"
const Field=preload("res://core/emerald_field.gd")
const BASE={"g_version":"sword","g_started":true,"g_starter":813,"g_staff_3":true,
	"g_train_wyndon":true,"g_badge_1":true,"g_badge_8":true,"g_wyndon_arrival":true}
var old:=0
var denied:=0
var bought:=0
var used:=0
var checks:=0
var returns:=0
var frames:=0

func legacy(before:Vector2i,now:Vector2i)->void:
	if world.street_landing(before,false)!=now:issue("old landing "+str(before))
	else:old+=1

func lift_windows()->void:
	# Sampling the live lift can span several frames. An older field may
	# finish queue_free while the snapshot of the child list is in use.
	for layer in world.get_children():
		if not is_instance_valid(layer) or not layer is Field or layer.is_queued_for_deletion():continue
		for show in layer.animated:
			if not show.texture.resource_path.contains("/lift"):continue
			var seen:={}
			for j in 98:
				seen[show.texture.resource_path]=true
				await process_frame
			frames+=seen.size()

func badge(role:String,at:Vector2i)->bool:
	if world._npc_at(at).get("role","")!=role:
		issue("unexpected staff at "+str(at))
		return false
	casts+=1
	return true

func refuse(mid:String)->void:
	for w in world.map_data.warps:
		if w.to.map!=mid:continue
		game._do_warp(w.to)
		if world.map_data.id!=current:issue("unlocked "+mid);return
		game._close_all_dialogs()
		denied+=1
		return
	issue("gate "+mid)

func highrise()->void:
	game._flags().clear()
	enter("galar_wyndon",BASE)
	if not door("rose",Vector2i.UP):return
	legacy(Vector2i(11,17),world.player_pos)
	if not read_at(11,14,"工作人员"):return
	if not badge("g_tower_doorman",Vector2i(11,9)):return
	if not walk(Vector2i(12,10)):return
	await photo("arrival")
	refuse("galar_rose_lift")
	scene({"g_tower_doorman":true})
	clear_at(11,9)
	if not door("rose_lift",Vector2i.UP):return
	legacy(Vector2i(9,12),world.player_pos)
	for i in range(3):
		var key:="g_lift_%d"%(i+1)
		if not badge(key,Vector2i(8,7)):return
		if not walk(Vector2i(9,8)):return
		if i==0:
			await photo("glass")
			await lift_windows()
		if not read_at(14,8,str(i)+" / 3"):return
		refuse("galar_rose_suite")
		if not store_here():return
		scene({key:true})
		checks+=1
	if not read_at(14,8,"顶层") or world.terrain_phase!="g_lift_3":issue("indicator");return
	for x in [6,8,10]:clear_at(x,7 if x==8 else 8)
	if not door("rose_suite",Vector2i.UP):return
	legacy(Vector2i(11,14),world.player_pos)
	if not badge("g_oleana",Vector2i(10,6)):return
	if not walk(Vector2i(11,8)):return
	await photo("overlook")
	if not read_at(12,6,"一千年"):return
	scene({"g_oleana":true})
	clear_at(10,6)
	if not door("rose_lift",Vector2i.DOWN):return
	legacy(Vector2i(9,3),world.player_pos)
	if not door("rose",Vector2i.DOWN):return
	legacy(Vector2i(11,3),world.player_pos)
	if not door("wyndon",Vector2i.DOWN):return

func monorail(champ:bool)->void:
	var id:="galar_battle_tower" if champ else "galar_rose"
	enter("galar_wyndon_station_room",BASE.merged({"g_champion":champ}))
	if not walk(Vector2i(20,8)):return
	world.facing="up"
	game._on_action()
	if not choose("前往"+("对战塔" if champ else "洛兹大厦")):return
	if world.map_data.id!=id or world.player_pos!=Vector2i(23,13):issue("outbound rail "+str([world.map_data.id,world.player_pos,game._last_dialog_lines()]));return
	current=id
	if champ:await photo("platform")
	if not store_here():return
	for x in [21,25,23]:
		if not walk(Vector2i(x,13)):return
		world.facing="up"
		game._on_action()
		if x!=23:
			if not choose("留在这里") or world.map_data.id!=id:issue("cancel");return
		elif not choose("前往宫门市车站"):return
	if world.map_data.id!="galar_wyndon_station_room" or world.player_pos!=Vector2i(20,8):
		issue("inbound rail");return
	returns+=1

func cash(cost:int,nm:String)->bool:
	var bp:int=game.save_data.battle_points
	var count:int=game._bag_count(nm)
	if not walk(Vector2i(24,8)):return false
	world.facing="up"
	game._on_action()
	if not choose(nm+"　%d BP"%cost):return false
	if bp<cost:
		if not str(game._last_dialog_lines()).contains("不足") or bp!=game.save_data.battle_points or game._bag_count(nm)!=count:
			issue("negative BP");return false
		game._close_all_dialogs()
		denied+=1
		return true
	if game.save_data.battle_points!=bp-cost or game._bag_count(nm)!=count+1:issue("buy "+nm);return false
	bought+=1
	return true

func use(nm:String,label:String)->bool:
	var ui=game._bag_ui
	var start:int=game._bag_count(nm)
	for btn in ui.row_box.get_children():
		if btn.is_queued_for_deletion():continue
		for row in btn.get_children():
			if row is Label and row.text==nm:
				btn.pressed.emit()
				if not choose(label):return false
				if game._bag_count(nm)!=start-1:issue("not consumed");return false
				used+=1
				return true
	issue("no "+nm+" in medicine")
	return false

func challenge()->void:
	var id:="galar_battle_tower"
	game._flags().clear()
	enter("galar_wyndon",BASE.merged({"g_champion":true,"g_tower_singles":3,"g_tower_doubles":1}))
	if not walk(Vector2i(11,6)):return
	passage={}
	if not world.step(Vector2i.UP):issue("front");return
	world.tick_walk(1.)
	steps+=1
	if passage.get("map")!="galar_rose":issue("wrong address");return
	game._do_warp(passage)
	current=id
	passage={}
	world.finish_walk()
	if world.map_data.id!=id or world.player_pos!=Vector2i(14,16):issue("wrong building");return
	refuse("galar_battle_tower_field")
	if not read_at(11,13,"单打 3 胜"):return
	if not walk(Vector2i(14,9)):return
	await photo("tower")
	game.save_data.party=[load("res://core/party.gd").make(813,10,[33])]
	game.save_data.battle_points=22
	if not cash(20,"神奇糖果") or not cash(20,"神奇糖果") or not cash(2,"攻击增强剂"):return
	if not store_here() or game.save_data.battle_points!=0:issue("points");return
	game._open_bag()
	await process_frame
	await photo("bag")
	var lead:String=game.save_data.party[0].name
	if not use("攻击增强剂",lead+"  攻击 +0"):return
	await process_frame
	if not use("神奇糖果",lead+"  Lv10"):return
	await process_frame
	game._bag_ui.handle_back()
	var m:Dictionary=game.save_data.party[0]
	if m.level!=11 or m.plus.atk!=5:issue("medicine effects");return
	scene({"g_tower_run":{"mode":0,"team":[m]}})
	if not door("battle_tower_field",Vector2i.UP):return
	legacy(Vector2i(12,16),world.player_pos)
	if not read_at(9,17,lead):return
	if not walk(Vector2i(12,10)):return
	await photo("referee")
	if not door(id,Vector2i.DOWN):return
	if not door("wyndon",Vector2i.DOWN):return
	checks+=1

func run()->void:
	await begin("galar")
	await highrise()
	game._give_item("单轨列车钥匙",1,"key")
	for champion in [false,true]:
		if not problems:await monorail(champion)
	if not problems:await challenge()
	if saved!=6 or bought!=2 or used!=2 or denied!=6 or checks!=4 or frames!=24 or old!=6 or returns!=2:issue("coverage")
	print("UPPER STOREYS ","PASS" if not problems else "FAIL"," steps=",steps," doors=",transitions," cast=",casts,
		" retired=",retired," stops=",checks," saves=",saved," denied=",denied," rail=",returns," old=",old," frames=",frames,
		" redeemed=",bought," used=",used," problems=",problems)
	await done()
