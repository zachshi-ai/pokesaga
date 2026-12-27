extends "res://tools/test_kalos_parfum.gd"
## Exercise the movement code with the type of ground changing under
## the player's feet. No trail is archived, even when the bike is kept.
const Prints=preload("res://core/field_tracks.gd")
var footfalls:=0
var bends:=0
var hard:=0
var pauses:=0

func trace(key:String,x:int,y:int,mode:int,soil:int,course:String)->void:
	if not issues.is_empty():return
	place(key,x,y)
	world.running=mode==Prints.SKATES
	world.bike=mode==Prints.WHEEL
	game._flags().k_skates=true
	var layer=world.track_layer
	if not check(layer!=null and layer.trail.is_empty(),"stale trail"):return
	var prev:=Vector2i.ZERO
	for letter in course:
		var dir:Vector2i={"u":U,"l":L,"r":R,"d":D}[letter]
		var tile:Vector2i=world.player_pos
		var size:int=layer.trail.size()
		if not check(layer.surface(tile)==soil,"wrong soil "+key+str(tile)):return
		if not check(world.step(dir),"no step "+key+str(tile)):return
		world.tick_walk(.01)
		if not check(world.walking and layer.trail.size()==size,"premature mark"):return
		var run:bool=world.running
		world.running=false
		world.tick_walk(1.)
		world.running=run
		if not check(world.player_pos==tile+dir,"displaced"):return
		if soil==Prints.HARD:
			if not check(layer.trail.is_empty(),"printed on stone"):return
			hard+=1
			continue
		if not check(layer.trail.has(tile),"no print "+key+str(tile)):return
		var row:Array=layer.trail[tile]
		if not check(row[0]==dir and row[1]==mode and row[2]==soil,"mark "+str(row)):return
		if prev!=Vector2i.ZERO and prev.abs()!=dir.abs():
			if not check(row[3]==prev,"broken turn "+str(row)):return
			bends+=1
		prev=dir
		footfalls+=1
		if game.panel_open:game._close_all_dialogs()
	await shot("path_"+key+str(mode))
	var total:int=layer.trail.size()
	var at:Vector2i=world.player_pos
	# Force acceleration after a slow frame, with and without rendering.
	world.running=true
	if world.step(U if key=="17" else D):
		if not check(world.walk_timer<=world._step_duration*.5,"overran next stride"):return
		world.tick_walk(.01)
		world.warp_to(at)
		if not check(layer.trail.size()==total and at==world.player_pos,"cancelled mark"):return
		pauses+=1
	world.bike=false
	world.running=false
	reload_walk()
	if not check(world.track_layer!=null and world.track_layer.trail.is_empty(),"saved trail"):return

func run()->void:
	db=root.get_node("Data")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,
		"k_ride":true,"k_badge_7":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,76,[15,57,127])]
	game.save_data.js_repel=500
	await trace("8",88,57,Prints.WALK,Prints.SAND,"rrrrrrrdddl")
	await trace("8",89,60,Prints.WHEEL,Prints.SAND,"ruuurrrrrdd")
	await trace("8",89,60,Prints.SKATES,Prints.SAND,"ruuurrrrrdd")
	# The new fir occupies columns 27 and 28. Walk around its west side.
	await trace("snowbelle",26,69,Prints.WALK,Prints.SNOW,"uurrrrrdddl")
	for x in [27,28]:
		var tree:=Vector2i(x,69)
		check(world.is_blocked(tree) and world.track_layer.surface(tree)==Prints.HARD,"fir should not accept steps or footprints")
	await trace("17",47,65,Prints.MOUNT,Prints.SNOW,"rrrrrddddrr")
	await trace("9",33,52,Prints.MOUNT,Prints.HARD,"rrrdrr")
	check(saves==6 and footfalls==55 and hard==6 and bends>=12 and pauses==6,"incomplete trail")
	print("FIELD TRACKS ","PASS" if issues.is_empty() else "FAIL"," prints=",footfalls," bends=",bends,
		" hard=",hard," cancelled=",pauses," saves=",saves," ",issues)
	game.queue_free()
	for frame in 12:await process_frame
	Save.clear_test_slot()
	quit(int(not issues.is_empty()))
