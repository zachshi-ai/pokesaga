extends "res://tools/test_sinnoh_towns.gd"
## Two real touch IDs. Walk a grid join, let go on either side, and check
## that neither held run nor its release steals the direction pointer.
var fingersteps:=0
var callbacks:=0
var locked_routes:=0
var restarts:=0

func finger(i:int,key:String,down:bool)->void:
	var t:=InputEventScreenTouch.new()
	t.index=i
	t.pressed=down
	t.position=game._btn_b.get_global_rect().get_center()
	for d in game._dpad:
		if d.key==key:t.position=d.btn.get_global_rect().get_center()
	if not game._handle_field_touch(t):report("missed finger "+key+" "+str(down)+" "+str(t.position))
	callbacks+=1

func touch_join(d:Vector2i,name:String,x:int,y:int,letgo:bool)->void:
	if not issues.is_empty():return
	var old:Vector2i=world.player_pos
	var center:Vector2=world.cam.position
	var origin:=current
	game._set_hud_visible(true)
	finger(5,"run",true)
	game._process(.001)
	finger(2,DIR[d],true)
	if world.boundary_stride!=Vector2(d):report("wrong stride at "+str(old)+" "+str(world.pending_warp))
	if not world.running or world._step_duration!=world.run_dur:report("run lost")
	if letgo:finger(5,"run",false)
	for j in range(1,8):
		game._process(world.run_dur/8.)
		if world.player_pos!=old or world.map_data.id!=origin or world.render_pos!=Vector2(old)+Vector2(d)*j/8.:
			report("in flight "+str(j)+" "+str(world.player_pos)+" "+str(world.render_pos))
		if world.cam.position!=center+Vector2(d)*j*2.:report("jerk "+str(world.cam.position-center))
		frames+=1
	game._process(world.run_dur*.2)
	current=world.map_data.id
	if current!=("sinnoh_" if era=="sinnoh" else "unova_")+name or world.player_pos!=Vector2i(x,y) or world.walking:report("wrong landing "+current+" "+str(world.player_pos))
	if game.held_dir!=DIR[d] or game.run_held==letgo:report("release lost "+str(game._field_fingers))
	finger(2,DIR[d],false)
	if not letgo:
		if not game.run_held:report("run released by direction")
		finger(5,"run",false)
	game._process(.02)
	if world.walking or game.run_held or game.held_dir!="" or not game._field_fingers.is_empty():report("drift on release")
	fingersteps+=1

func stay()->void:
	if not issues.is_empty():return
	var here:Vector2i=world.player_pos
	var view:Vector2=world.cam.position
	game._persist()
	game._restore_from_save()
	game._close_all_dialogs()
	if world.map_data.id!=current or world.player_pos!=here or world.render_pos!=Vector2(here) or world.cam.position!=view:
		report("seam on restore "+current+" "+str(here)+" -> "+world.map_data.id+" "+str(world.player_pos))
	restarts+=1

func strand()->void:
	# The party has the field moves. Neither the lower strand nor the
	# promenade may bypass the report to Rowan. The reef stays closed.
	game._flags().erase("s_reported")
	load_start("valor_lakefront",58,54)
	for y in [59,60]:
		if not seek(63,y):return
		var here:Vector2i=world.player_pos
		if not world.step(R) or world.boundary_stride!=Vector2.ZERO:report("beach ran through lock")
		world.tick_walk(1.)
		if game._dialogs.is_empty() or world.map_data.id!=current or world.player_pos!=here:
			report("beach bypassed Rowan")
		else:locked_routes+=1
		game._close_all_dialogs()
		if not seek(58,54):return
	game._flags().s_reported=true
	world.refresh_story_actors(game._flags())
	for y in [59,60]:
		if not seek(63,y):return
		stay()
		touch_join(R,"222",0,y-32,false)
		if not seek(13,28):return
		if world.can_step(D) or not world.is_water(Vector2i(13,29)):report("water outside breakwater")
		if not seek(11,22):return
		if not seek(0,y-32):return
		stay()
		touch_join(L,"valor_lakefront",63,y,true)
		if not seek(58,54):return

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	game._flags().s_running=true
	load_start("sandgem",27,0)
	var lock:Vector2i=world.player_pos
	if not world.step(U) or world.boundary_stride!=Vector2.ZERO:report("premature stride")
	world.tick_walk(1.)
	if game._dialogs.is_empty() or world.player_pos!=lock or world.map_data.id!=current:report("skipped visit home")
	else:locked_routes+=1
	game._close_all_dialogs()
	game._flags().merge(load("res://core/platinum_door_audit.gd").completed_field(),true)
	strand()
	for item in [["sandgem",27,0,U,"202",27,31],["twinleaf",15,0,U,"201",15,31],
			["201",63,13,R,"sandgem",0,13],["201",0,21,L,"verity_lakefront",63,53],
			["202",13,0,U,"jubilife",45,63],["207",17,0,U,"206",17,127],
			["216",17,0,U,"217",17,127],["205",0,85,L,"floaroma",31,53],
			["213",81,0,U,"valor_lakefront",49,63]]:
		var src:String=item[0]
		var dest:String=item[4]
		load_start(src,item[1],item[2])
		stay()
		touch_join(item[3],dest,item[5],item[6],false)
		stay()
		touch_join(-item[3],src,item[1],item[2],true)
		await process_frame
	if issues.is_empty() and [fingersteps,locked_routes,restarts]!=[22,3,22]:report("incomplete transfers")
	print("SINNOH TOUCH SEAMS %s transfers=%d frames=%d actions=%d locks=%d saves=%d failures=%d"%["PASS" if issues.is_empty() else "FAIL",fingersteps,frames,callbacks,locked_routes,restarts,issues.size()])
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
