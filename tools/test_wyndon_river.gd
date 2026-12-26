extends "res://tools/test_station_yards.gd"
## Catch the train, leave the station, board at the lit gate and return
## to the same square. Use the same city cache for all three time points.
const Fair=preload("res://core/unova_funfair.gd")
const CITY="galar_wyndon"
var turns:=0

func photo(tag:String)->void:
	if pictures.is_empty():return
	world.cam.force_update_scroll()
	await process_frame
	await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png(pictures+"/"+tag+".png")!=OK:issue("save "+tag)

func press(label:String)->bool:
	for ui in game.menu_layer.get_children():
		if not ui.visible or ui.is_queued_for_deletion():continue
		if not ui.find_children("*","Label",true,false).any(func(l):return l.text.contains("运河两岸")):continue
		for b in ui.find_children("*","Button",true,false):
			if b.is_visible_in_tree() and b.text==label:
				b.pressed.emit()
				return true
	issue("cannot select "+label)
	return false

func follow(a:Vector2i,b:Vector2i)->bool:
	if world.player_pos!=a:issue("left route "+str(a));return false
	var d:Vector2i=(b-a).sign()
	if d.x and d.y:issue("diagonal route");return false
	while world.player_pos!=b:
		if not world.step(d):issue("obstacle "+str(world.player_pos)+" going "+str(d));return false
		steps+=1
		world.tick_walk(1.)
		if not passage.is_empty():issue("unplanned warp");return false
	return true

func quay()->void:
	if not replay(flood(PackedByteArray(),{}),Vector2i(33,20)):return
	var path:=[Vector2i(33,20),Vector2i(33,21),Vector2i(30,21),Vector2i(30,30),Vector2i(33,30)]
	for j in range(1,path.size()):
		if not follow(path[j-1],path[j]):return
	world.facing="up"
	world.finish_walk()
	await photo("landing")
	var wheel=world.find_child("Fairground",true,false)
	if not wheel:issue("missing cabins");return
	var zoom:Vector2=world.cam.zoom
	var at:Vector2i=world.player_pos
	var camera:Vector2=world.cam.position
	game._on_action()
	if not press("先不坐"):return
	if game._escort_active or game.panel_open>0:issue("cancel")
	game._on_action()
	if not press("乘坐一圈"):return
	var sides:=0
	var aboard:=0
	for i in 550:
		await process_frame
		if not game._escort_active:break
		if world.player_pos!=at or world.walking:issue("left dock");return
		frames+=1
		if wheel.passenger<0:continue
		if world._player_sprite.visible or world._player_shadow.visible:issue("left rider");return
		var point:Vector2=wheel.cabin_point(wheel.passenger)
		var arm:Vector2=point-Fair.HUB
		sides|=1<<int(floorf(fposmod(arm.angle(),TAU)*4/TAU))
		aboard+=1
		var screen:Vector2=wheel.get_global_transform_with_canvas()*point
		if not root.get_visible_rect().grow(-8.).has_point(screen):issue("outside view "+str(screen));return
		if aboard==161 and float(world.cam.zoom.x)>.85:issue("no skyline")
		if aboard in [74,161,250]:await photo("flight"+str(aboard))
	if game._escort_active or wheel.turns!=1 or sides!=15:issue("incomplete turn");return
	if at!=world.player_pos or not zoom.is_equal_approx(world.cam.zoom) or not camera.is_equal_approx(world.cam.position):issue("restore")
	if not world._player_sprite.visible or not world._player_shadow.visible:issue("on foot")
	turns+=1
	for j in range(path.size()-1,0,-1):
		if not follow(path[j],path[j-1]):return

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	var args:=OS.get_cmdline_user_args()
	if args and args[0].is_absolute_path():pictures=args[0]
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"galar")
	game._close_all_dialogs()
	world=game.world
	for s in world.warp_ready.get_connections():world.warp_ready.disconnect(s.callable)
	world.warp_ready.connect(emitted)
	world.taken=game._flags()
	current=CITY
	var map:Dictionary=db.load_map("galar",CITY)
	for champ in [false,true,false]:
		world.taken.g_champion=champ
		world.load_map(map)
		world.finish_walk()
		game._refresh_hud()
		await process_frame
		var prior:=flood(PackedByteArray(),{})
		if transitions==0:
			await quay()
			for loc in [Vector2i(24,12),Vector2i(10,26),Vector2i(18,9),Vector2i(12,13),Vector2i(23,6)]:
				if replay(prior,loc):await photo("street"+str(loc.x))
		if not replay(prior,Vector2i(11,6)):continue
		world.facing="up"
		await photo("tower"+str(transitions))
		if not world.step(Vector2i.UP):issue("no door");continue
		world.tick_walk(1.)
		var dest:Dictionary=load("res://core/galar_tower.gd").switch_map(CITY,passage,world.taken)
		if dest.get("map","")!=("galar_battle_tower" if champ else "galar_rose"):issue("wrong door")
		transitions+=1
	if turns!=1 or transitions!=3:issue("coverage")
	print("RIVER ","PASS" if problems.is_empty() else "FAIL"," quay=",turns," frames=",frames," doors=",transitions," steps=",steps," errors=",problems.size())
	game.queue_free()
	for i in 8:await process_frame
	Save.clear_test_slot()
	quit(int(not problems.is_empty()))
