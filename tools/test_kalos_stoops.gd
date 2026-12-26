extends "res://tools/test_kalos_parfum.gd"
## From the actual welcome mat, walk to every reclaimed roof corner,
## save, resume and return. Entrances and the final row stay solid.
var facades:=0
var corners:=0
var walls:=0
var streets:=0
var legacy:=0
var bells:=0
var poses:=0

func visit(key:String,m:Dictionary,front:Array)->void:
	var sill:=vec(front)+D
	var l:=int(front[2])
	var t:=int(front[3])
	var r:=int(front[4])
	place(key,sill.x,sill.y)
	if not check(not world.is_blocked(sill) and not world.is_water(sill),"bad doorstep"):return
	var door:Dictionary=world._warp_from(sill,U)
	if not check(door.get("trigger")=="door" and vec(door.at)==sill+U,"door behind wall"):return
	for i in range(l,r+1):
		if not check(world.blocked_by_terrain(Vector2i(i,sill.y-1)),"broken front"):return
		walls+=1
	var reached:=false
	for y in range(t,sill.y):
		for x in range(l,r+1):
			if m.physics.collision[y][x]:continue
			if not seek(x,y):return
			if not check(world.warp_at(world.player_pos).is_empty() and y<sill.y-2,"shortcut at roof"):return
			if not reached:
				await shot(key+"-"+str(sill.x))
				reached=true
			reload_walk()
			if not issues.is_empty():return
			world.finish_walk()
			corners+=1
	if not seek(sill.x,sill.y):return
	var expected:Vector2i=vec(door.to.at)
	var target:Dictionary=db.load_map("kalos",door.to.map)
	if not Rect2i(Vector2i.ZERO,vec(target.size)).has_point(expected) or target.physics.collision[expected.y][expected.x]:
		report("bad interior "+str(door.to));return
	facades+=1

func pasture()->void:
	if not issues.is_empty():return
	place("vaniville",18,11)
	await process_frame
	var animal=world.find_child("Paddock",true,false)
	if not check(is_instance_valid(animal),"no pen"):return
	var stamp:Dictionary=game._flags().duplicate(true)
	animal.set_process(false)
	var seen:={}
	for frame in 650:
		animal._process(1./60.)
		if not check(Rect2(352,271,49,24).has_point(animal.position),"out of pasture"):return
		seen[Vector2i(animal.position)]=true
	poses=seen.size()
	if not check(poses>70,"motionless stock"):return
	for i in [22,23]:
		if not seek(i,14):return
		if not check(not world.can_step(D),"gate open"):return
		action("down")
		if not press("继续赶路"):return
		if not check(not animal.beckoned,"cancel bell"):return
		action("down")
		if not press("喂一把草" if i==22 else "叫它过来"):return
		if not check(animal.beckoned and animal.nibbling==(i==22),"bell choice"):return
		for frame in 90:animal._process(1./60.)
		if not check(animal.greeted and animal.position==Vector2(i*16+8,272),"failed to approach"):return
		if not check(game._flags()==stamp,"changed story"):return
		await shot("pen"+str(i))
		bells+=1
	if not seek(18,11):return
	for row in world.map_data.street_refuges:
		if not check(world.blocked_by_terrain(vec(row)),"empty cell in pen"):return
		game._persist()
		var record:Dictionary=game.save_data.duplicate(true)
		record.pos=[row[0],row[1]]
		if not check(Save.save(record),"old record"):return
		game._restore_from_save()
		world.finish_walk()
		game._close_all_dialogs()
		if not check(world.player_pos==Vector2i(row[2],row[3]) and world.map_data.id==current,"pen refuge"):return
		legacy+=1
		if legacy%6==0:await process_frame
	if not seek(13,2):return
	closed_gate(13,2,U)
	game._flags().k_welcome=true
	change(U,"1",7,13)
	await process_frame
	if not check(not world.find_child("Paddock",true,false),"pen carried to route"):return

func run()->void:
	db=root.get_node("Data")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	era="kalos"
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,
		"k_dex_helpers":true,"k_plant":true,"k_giant":true,"k_prism":true,"k_parade":true},true)
	game.save_data.party=[load("res://core/party.gd").make(130,56,[33,57,127])]
	await pasture()
	for mid in db.load_region(era).map_ids:
		if not issues.is_empty():break
		var m:Dictionary=db.load_map(era,mid)
		if not m.has("kalos_facades"):continue
		for front in m.kalos_facades:
			await visit(mid.trim_prefix("kalos_"),m,front)
			if not issues.is_empty():break
			await process_frame
		if not issues.is_empty():break
		streets+=1
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	if facades!=170 or corners!=121 or saves!=corners or bells!=2 or legacy!=24 or closed!=1:report("incomplete inspection")
	print("KALOS STOOPS ","PASS" if issues.is_empty() else "FAIL"," streets=",streets," facades=",facades,
		" bells=",bells," poses=",poses," legacy=",legacy," wall=",walls," corners=",corners," steps=",steps," reloads=",saves)
	quit(0 if issues.is_empty() else 1)
