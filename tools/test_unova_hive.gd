extends "res://tools/test_unova_stations.gd"
## Check the actual floor plates in two gyms, straight-line skating in
## both chapters, the coloured shuttles and the free return from the loft.
var lamps:=0
var seals_checked:=0
var skated:=0
var shuttles:=0

func phase_test(board:Dictionary,expected:int)->void:
	if not issues.is_empty():return
	await process_frame
	await process_frame
	var art=world.find_child("UnovaMarks",true,false)
	if not art or art.phase!=expected or int(game._flags().get(board.key,0))!=expected:
		report("display or saved state "+str(expected))

func activate_all()->void:
	if not issues.is_empty():return
	var board:Dictionary=world.map_data.unova_panels
	var state:=0
	var y:=int(board.gate[1])
	var start:=int(board.gate[0])
	var id:String=board.key
	for i in board.sensors.size():
		if i==board.sensors.size()-1:
			for x in range(start,start+3):
				if not seek(x,y+1):return
				if world.can_step(U):report("early access");return
				seals_checked+=1
			await photo(id+"-one-left")
		var at:=vec(board.sensors[i])
		if not seek(at.x,at.y):return
		game._after_step()
		state|=(1<<i)
		if i%2==0:resume()
		await phase_test(board,state)
		lamps+=1
		if i==0:await photo(id+"-start")
	for x in range(start,start+3):
		if not seek(x,y+1):return
		if not world.can_step(U):report("frozen gate");return
		seals_checked+=1
	await photo(id+"-open")
	if board.title=="蜜印":
		seek(32,5)
		person(32,4,board.badge)
	else:
		seek(21,15)
		person(21,14,board.badge)

func glide_run(y:int,left:bool)->void:
	var x:=50 if left else 28
	var direction:=L if left else R
	if not seek(x,y):return
	for i in range(22):
		if not world.step(direction):report("ice blocked "+str(world.player_pos));return
		world.tick_walk(1.)
		steps+=1
		if i<21:
			if not world.is_ice(world.player_pos) or world.step(U):
				report("ice turned");return
			skated+=1
	if world.is_ice(world.player_pos) or world.player_pos!=Vector2i(28 if left else 50,y):report("no brake")
	resume()

func hive_tour(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":late,"u1_starter":495,"u1_munna_back":true,
		"u1_skull_back":true,"u1_surf":true,"u2_started":late,"u2_starter":501,"u2_ferry":late,
		"u2_sewers":late,"u2_champion":late},true)
	load_walk(zone(31),Vector2i(24,48))
	var loft:=era+"_gym_castelia"
	if late:
		leave(R,zone(29),15,19)
		game._refresh_hud()
		seek(7,14)
		await photo("cocoon")
		pass_at(4,14,U,loft,15,18)
		resume()
		seek(15,11)
		person(15,10,"u2_badge_3")
		await photo("loft")
		pass_at(10,12,L,29,6,5)
		pass_at(6,5,U,loft,10,12)
		pass_at(15,18,D,29,4,14)
		shuttles+=4
		pass_at(16,19,D,31,24,48)
	else:
		leave(R,loft,31,47)
		game._refresh_hud()
		await activate_all()
		pass_at(32,47,D,31,24,48)
	if not issues.is_empty():return
	load_walk("icirrus",Vector2i(11,8))
	leave(U,zone(114) if late else "bw_gym_icirrus",20,62)
	game._refresh_hud()
	if not late:await activate_all()
	glide_run(48,false)
	await photo("ice")
	glide_run(38,true)
	pass_at(21,62,D,"icirrus",11,8)

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await hive_tour(false)
	if issues.is_empty():await hive_tour(true)
	Save.clear_test_slot()
	if lamps!=10 or seals_checked!=12 or skated!=84 or shuttles!=4:report("incomplete")
	print("UNOVA HIVE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" plates=",lamps," gates=",seals_checked," ice=",skated," shuttles=",shuttles," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
