extends "res://tools/test_unova_stations.gd"
## Enter each cave on foot. Never seed a landing on another shore.
var caves:=0

func through(x:int,y:int,dir:Vector2i,to:String,tx:int,ty:int)->void:
	if not seek(x,y,true):return
	leave(dir,to,tx,ty)
	if world.surfing:report("stairs on water")
	game._refresh_hud()

func shore(x:int,y:int,key:String)->void:
	if not seek(x,y,true):return
	game.toast.hide()
	game._refresh_hud()
	await photo(key)
	resume()

func well(late:bool)->void:
	load_walk("3",Vector2i(8,10))
	leave(L,"wellspring",29,5)
	await shore(24,6,"entrance")
	take_loot(27,10 if late else 9)
	take_loot(3,11)
	if not late:take_loot(17,24)
	through(26,23,R,zone(325),3,58)
	await shore(15,43,"water")
	take_loot(27,53)
	take_loot(15,39)
	take_loot(25,33)
	take_loot(16 if late else 17,3)
	await shore(13,9,"banks")
	through(3,58,L,"wellspring",26,23)
	through(29,5,R,"3",8,10)
	caves+=1

func training()->void:
	load_walk("9",Vector2i(26,27))
	through(26,26,U,zone(352),12,24)
	await shore(14,20,"stairs")
	through(15,18,R,zone(353),6,28)
	take_loot(15,23)
	take_loot(10,3)
	through(9,18,L,zone(354),12,26)
	await shore(11,15,"ridge")
	take_loot(26,24)
	take_loot(11,34)
	take_loot(4,36)
	take_loot(44,40)
	take_loot(59,48)
	await shore(25,16,"rim")
	through(12,26,R,zone(353),9,18)
	through(6,28,L,zone(352),15,18)
	through(12,24,D,"9",26,27)
	caves+=1

func caves_at(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_starter":495,"u1_wellspring":true,
		"u1_dream_mist":true,"u1_light_stone":true,"u1_route3":true,
		"u1_hm_3":true,"u1_badge_8":true,"u2_started":late,"u2_starter":501,
		"u2_hm_3":late,"u2_champion":late},true)
	game.toast.hide()
	await well(late)
	if not late and issues.is_empty():await training()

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
	await caves_at(false)
	if issues.is_empty():await caves_at(true)
	Save.clear_test_slot()
	if caves!=3 or gathered!=20 or transitions!=14 or afloat<=0:report("incomplete")
	print("UNOVA CRAGS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" caves=",caves," on water=",afloat," pickups=",gathered," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
