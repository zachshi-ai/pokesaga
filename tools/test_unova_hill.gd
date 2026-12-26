extends "res://tools/test_unova_stations.gd"
## A former room returned to the strip behind the house. Cross all three
## threshold cells and walk back down to the market on every attempt.
var rescues:=0
var porches:=0
var gifts:=0

func tour_house(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	var flags:Dictionary=game._flags()
	flags.merge({"u1_started":true,"u1_starter":495,"u1_badge_4":true,"u1_bridge":true,"u1_release":true,"u1_ghetsis":late,
		"u2_started":late,"u2_starter":501 if late else 0,"u2_badge_4":late,"u2_charles":late},true)
	load_walk("driftveil",Vector2i(21,21))
	seek(37,14)
	if late:
		person(36,13,"u2_rood")
		person(39,13,"u2_rood_guest1")
		await photo("guests")
		progress("u2_rood")
		if not world._npc_at(Vector2i(39,13)).is_empty():report("guest did not leave")
	else:
		for point in [Vector2i(35,8),Vector2i(38,9),Vector2i(37,10)]:
			var target:Vector2i=world.street_landing(point,false)
			world.warp_to(target)
			if world.is_blocked(target) or not world.warp_at(target).is_empty() or target!=Vector2i(37,12) or not seek(21,21):
				report("stuck after legacy load "+str(point)+" -> "+str(target));return
			rescues+=1
	read_at(40,13,"right")
	for x in range(6,9):
		seek(37,13)
		if x==6:await photo("north")
		var y:=24 if late else 17
		pass_at(37,12,U,104,6,y)
		if x==6:
			if late:
				if not present(7,18,"b2_rood"):return
				seek(7,19)
				await photo("care")
				act("up")
				if not game._flags().get("us_b2_rood",false) or not game.save_data.party.any(func(m):
					return m.get("species_id",0)==570 and m.get("ot","")=="N"):report("missing gift");return
				gifts+=1
				resume()
				act("up")
				if game.save_data.party.filter(func(m):return m.get("species_id",0)==570).size()!=1:report("duplicate gift");return
				read_at(6,19,"up")
				read_at(3,8,"up")
				read_at(9,5,"right")
				seek(7,8)
				await photo("beds")
			else:
				read_at(6,8,"up")
				read_at(10,10,"up")
				seek(7,11)
				await photo("hall")
				resume()
		pass_at(x,y,D,"driftveil",37,12)
		if not issues.is_empty():return
		if world.facing!="down":report("wrong facing");return
		if x==7:resume()
		seek(21,21)
		porches+=1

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
	await tour_house(false)
	if issues.is_empty():await tour_house(true)
	Save.clear_test_slot()
	if porches!=6 or rescues!=3 or gifts!=1:report("incomplete")
	print("UNOVA HILL ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" porches=",porches," rescued=",rescues," gifts=",gifts," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
