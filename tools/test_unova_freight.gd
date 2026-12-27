extends "res://tools/test_unova_skyway.gd"
## Lower the drawbridge correctly in both periods. Finish a full visit
## from the east gate through the freezer and back along the same path.
var ice_runs:=0
var shadows:=0
var Plumage

func glide(x:int,y:int,d:Vector2i,finish:Vector2i)->void:
	if not seek(x,y):return
	var steer:=Vector2i(-d.y,d.x)
	if world.auto_step_dir()!=Vector2i.ZERO:report("turn mid-slide");return
	if x==12 and y==4 and (not world.is_ice(world.player_pos) or world.can_step(L)):report("missing crate stop");return
	world.running=ice_runs%2==0
	if not world.step(d):report("no glide at "+str(world.player_pos));return
	for i in range(25):
		world.tick_walk(1.)
		steps+=1
		if world.player_pos==finish:
			if world.auto_step_dir()!=Vector2i.ZERO:report("no brake");return
			ice_runs+=1
			return
		if world.auto_step_dir()!=d:report("stopped at "+str(world.player_pos));return
		if world.step(steer) or world.step(-d):report("steered between cells");return
		if not world.step(world.auto_step_dir()):report("jammed");return
	report("ice ran away")

func plume()->void:
	if not issues.is_empty():return
	var cells:Array=world.map_data.physics.phenomena
	var seen:=0
	for y in cells.size():
		for x in cells[y].length():
			if int(cells[y][x])==3:
				var p:=Vector2i(x,y)
				if world.is_blocked(p) or not world.warp_at(p).is_empty():report("shadow off deck "+str(p));return
				seen+=1
	if seen<1100:report("no shadow habitat");return
	# Generate a normal shadow using the encounter table and collect it
	# through the field callback. Fix only the RNG for a deterministic reward.
	var spot:Dictionary={}
	game.rng.seed=1312
	for i in 350:
		Plumage.step(game)
		spot=game.save_data.get("unova_spot",{})
		if not spot.is_empty():break
	if spot.get("kind")!=3:report("no flight");return
	var at:Vector2i=vec(spot.at)
	if not seek(at.x,at.y):return
	game.rng.seed=187
	var r:=RandomNumberGenerator.new()
	for i in range(1,20):
		r.seed=i
		if r.randi_range(0,99)<80:
			game.rng.seed=i
			break
	var item:String=Plumage.prize(r,3,world.map_data.unova_zone,era)
	var title:String=load("res://core/unova_side.gd").item_name(item)
	var prior:int=game._bag_count(title)
	if not Plumage.step(game) or game._bag_count(title)!=prior+1:report("missing "+title);return
	game._close_all_dialogs()
	if game.save_data.has("unova_spot"):report("shadow left behind");return
	shadows+=1

func over(late:bool)->void:
	load_walk("5",Vector2i(10,15))
	postpone(L)
	progress("u2_charles" if late else "u1_bridge")
	pass_at(10,15,L,"driftveil_bridge",211,44)
	read_at(207,45,"up")
	watch(158,44)
	await preload("walk_photo.gd").save(self,era+"-cable")
	seek(135,47)
	plume()
	seek(127,47)
	await preload("walk_photo.gd").save(self,era+"-middle")
	read_at(132,45,"up")
	watch(97,44)
	read_at(49,45,"up")
	await preload("walk_photo.gd").save(self,era+"-west")
	pass_at(44,44,L,"driftveil",85,47)
	await preload("walk_photo.gd").save(self,era+"-island")

func chilled()->void:
	if not seek(17,63):return
	arrival(D,zone(191),17,0,false)
	read_at(15,8,"down")
	take_loot(42,8)
	take_loot(46,16)
	seek(49,16,true)
	swim(Vector2i(34,27))
	seek(22,21,true)
	take_loot(22,21)
	take_loot(16,15)
	take_loot(4,13)
	read_at(8,25,"down")
	pass_at(4,25,U,192,7,30)
	read_at(3,29,"left")
	take_loot(17,29)
	glide(18,27,U,Vector2i(18,22))
	glide(18,22,D,Vector2i(18,27))
	glide(8,25,U,Vector2i(8,16))
	glide(8,16,D,Vector2i(8,25))
	glide(3,20,R,Vector2i(9,20))
	take_loot(12,21)
	glide(9,20,L,Vector2i(3,20))
	take_loot(3,20)
	read_at(24,11,"right")
	glide(24,12,L,Vector2i(14,12))
	glide(14,12,R,Vector2i(24,12))
	take_loot(20,4)
	glide(17,4,L,Vector2i(12,4))
	glide(12,4,R,Vector2i(17,4))
	resume()
	pass_at(5,8,U,"cold_storage",3,16)
	seek(4,13)
	person(4,12,"u1_freezer")
	person(4,8,"u1_freezer_guest1")
	person(6,13,"u1_freezer_guest2")
	take_loot(2,7)
	resume()
	progress("u1_freezer")
	seek(4,12)
	for v in [Vector2i(4,8),Vector2i(6,13)]:
		if not world._npc_at(v).is_empty():report("guest lingered")
	pass_at(4,16,D,192,5,8)
	if not seek(7,30):return
	leave(D,zone(191),4,25)
	take_loot(42,21)
	seek(19,0)
	arrival(U,"driftveil",19,63,false)

func yard(period:String)->void:
	era=period
	var late:=era=="b2"
	db.set_unova_era(era)
	var prefix:="u2_" if late else "u1_"
	game._flags().merge({"u1_started":true,"u1_ghetsis":late,"u1_ferris":true,
			"u2_started":late,"u2_ferry":late,"u2_plasma_park":late,"u2_colress_4":late,
			"u2_badge_4":late,"u2_champion":late},true)
	for name in ["surf","hm_3","badge_1","badge_2","badge_3","badge_4","badge_6"]:game._flags()[prefix+name]=true
	await over(late)
	if not late and issues.is_empty():chilled()
	pass_at(85,47,R,"driftveil_bridge",44,44)
	pass_at(211,44,R,"5",10,15)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Plumage=load("res://core/unova_phenomena.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,127])]
	world=game.world
	await yard("bw")
	if issues.is_empty():await yard("b2")
	Save.clear_test_slot()
	if watched!=4 or denied!=2 or ice_runs!=10 or shadows!=2 or gathered!=11:report("incomplete")
	print("UNOVA FREIGHT ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" benches=",watched," shadows=",shadows," gates=",denied," cast=",actors,
		" slides=",ice_runs," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
