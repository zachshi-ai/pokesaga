extends "res://tools/test_unova_skyway.gd"
## Step onto all eight platforms, test the mechanical interlocks,
## sample every ride in both directions and get back to the same fair.
var Gym
var trips:=0
var frames_on_rails:=0
var locks:=0
var stage_checks:=0
var colors:=0
var snapshots:=""

func shoot(tag:String)->void:
	if snapshots.is_empty():return
	await RenderingServer.frame_post_draw
	var view:=root.get_texture().get_image()
	if view.save_png(snapshots+"/"+tag+".png")!=OK:report("could not save "+tag)

func station(n:int,back:bool,approach:Vector2i,locked:=false)->void:
	if not issues.is_empty():return
	var row:Dictionary=world.map_data.unova_mechanisms[n]
	var entrance:=vec(row.to if back else row.from)
	var target:=vec(row.from if back else row.to)
	if not seek(approach.x,approach.y):return
	if not world.step(entrance-approach):report("boarding at "+str(entrance));return
	world.tick_walk(1.)
	if locked:
		if game._escort_active or world.player_pos!=entrance or game._dialogs.is_empty():
			report("unlocked ride "+str(n));return
		game._close_all_dialogs()
		locks+=1
		return
	if not game._escort_active:report("cart did not leave");return
	var before:=frames_on_rails
	var line:PackedVector2Array=[]
	for xy in row.rail_px:line.append(Vector2(xy[0],xy[1]))
	if back:line.reverse()
	var cursor:=0
	var prior:=Vector2(entrance)
	var photo:=false
	while game._escort_active and frames_on_rails-before<320:
		await process_frame
		if world.map_data.id!=current or world.render_pos.distance_to(prior)>2.15:
			report("ride jumped "+str(prior)+" to "+str(world.render_pos));return
		prior=world.render_pos
		var px:Vector2=prior*16.+Vector2(8,8)
		while cursor+1<line.size() and px.distance_to(line[cursor+1])<px.distance_to(line[cursor]):
			cursor+=1
		if px.distance_to(line[cursor])>4.:report("left rail "+str(px));return
		if not photo and not back and cursor*3>line.size():
			photo=true
			await shoot(era+"-car-"+str(n))
		frames_on_rails+=1
	if world.player_pos!=target or world.walking or game._escort_active or game.panel_open>0 or world.jump_lift>0 or frames_on_rails-before<9:
		report("bad arrival "+str(world.player_pos));return
	trips+=1

func light(n:int)->void:
	if not issues.is_empty():return
	var row:Dictionary=world.map_data.unova_mechanisms[n]
	var pt:=vec(row.switch_at)
	if not seek(pt.x,pt.y):return
	Gym.step(game)
	if not game._flags().get(Gym.flag(world.map_data,row),false):report("dark button "+str(pt));return
	colors+=1
	resume()
	if not game._flags().get(Gym.flag(world.map_data,row),false):report("lost button "+str(pt))

func kiosk(tag:String)->void:
	read_at(31,10,"up")
	if not seek(24,15):return
	if not is_equal_approx(world.cam.zoom.x,1.25):report("wrong fountain scale")
	await shoot(tag+"-fountain")
	if not seek(32,12):return
	await shoot(tag+"-apples")
	if not seek(54,18):return
	await shoot(tag+"-wheel")
	if world.cam.zoom.x>1.02:report("wheel clipped")
	if not seek(54,17):return
	await shoot(tag+"-wheel-meeting")
	if not seek(37,13):return
	if not is_equal_approx(world.cam.zoom.x,1.25):report("wheel zoom remained")

func original()->void:
	era="bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_badge_3":true,"u1_father":true,"u1_ferris":true},true)
	load_walk(zone(64),Vector2i(39,11))
	await kiosk("bw")
	if not seek(39,11):return
	leave(U,"bw_gym_nimbasa",14,44)
	read_at(15,44,"up")
	await station(0,false,Vector2i(14,44))
	await station(1,false,Vector2i(28,34),true)
	light(1)
	await station(1,false,Vector2i(29,33))
	await station(2,false,Vector2i(12,17),true)
	light(2)
	await station(2,false,Vector2i(13,16))
	await station(3,false,Vector2i(45,42),true)
	light(3)
	await station(3,false,Vector2i(46,41))
	seek(28,5)
	person(28,4,"u1_badge_4")
	resume()
	await station(3,true,Vector2i(25,9))
	await station(2,true,Vector2i(46,41))
	await station(1,true,Vector2i(13,16))
	await station(0,true,Vector2i(29,33))
	pass_at(14,44,D,64,39,11)


func return_visit()->void:
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_ghetsis":true,"u2_started":true,"u2_badge_3":true,"u2_colress_4":true},true)
	load_walk(zone(64),Vector2i(71,11))
	await kiosk("b2")
	if not seek(71,11):return
	postpone(U)
	pass_at(39,11,U,"nimbasa_old_gym",13,44)
	await shoot("old-station")
	await station(0,false,Vector2i(17,40))
	await station(1,false,Vector2i(30,41))
	seek(48,43)
	resume()
	await station(1,true,Vector2i(40,41))
	await station(0,true,Vector2i(21,40))
	await station(2,false,Vector2i(10,40))
	await station(3,false,Vector2i(17,16))
	person(28,5,"u2_old_gym")
	seek(28,6)
	progress("u2_old_gym")
	await station(3,true,Vector2i(22,11))
	await station(2,true,Vector2i(11,30))
	pass_at(13,44,D,64,39,11)
	pass_at(71,11,U,"b2_gym_nimbasa",14,59)
	if not issues.is_empty():return
	if not world.is_blocked(Vector2i(32,2)) or not world.map_data.unova_mechanisms.is_empty():
		report("false runway lift")
	for i in 3:
		var y:=50-i*15
		var at:=Vector2i(15,y)
		if not seek(15,y+1):return
		var id:="u2_trainer_"+str(207+i)
		if world._npc_at(at).get("unova_trainer","")!=id or Gym.message("u2_badge_4",game._flags()).is_empty():
			report("no challenge "+id);return
		await shoot("stage-"+str(i))
		progress(id)
		seek(14,y-2)
		resume()
		stage_checks+=1
	seek(15,5)
	await shoot("footlights")
	person(15,4,"u2_badge_4")
	if not Gym.message("u2_badge_4",game._flags()).is_empty():report("not cleared")
	seek(6,2)
	seek(24,2)
	pass_at(16,59,D,64,71,11)

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Gym=load("res://core/unova_gyms.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await original()
	if issues.is_empty():await return_visit()
	Save.clear_test_slot()
	if trips!=16 or colors!=3 or locks!=3 or stage_checks!=3 or denied!=1:report("incomplete")
	print("UNOVA COASTER ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" trips=",trips," frames=",frames_on_rails," locks=",locks," lights=",colors,
		" runway=",stage_checks," cast=",actors," saves=",restores)
	game.queue_free()
	for frame in range(5):await process_frame
	quit(0 if issues.is_empty() else 1)
