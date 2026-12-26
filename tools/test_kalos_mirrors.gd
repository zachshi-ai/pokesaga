extends "res://tools/test_kalos_coast.gd"
## Run each phase and its changes in place, then walk every flight
## in both directions. The campaign test handles all combat.
const Glints=preload("res://core/kalos_exit_signs.gd")
var checked_mirrors:=0
var phases:=0

func reflect(x:int,y:int,face:String,key:String)->void:
	if not seek(x,y):return
	world.facing=face
	world._sync_player()
	await process_frame
	await process_frame
	var active:=false
	for node in world._tile_nodes:
		for child in node.get_children():
			if child is Glints and not child.mirror_wall.is_empty():active=true
	if check(active,"missing reflection "+key):checked_mirrors+=1
	await shot(key)

func plaza(tag:String)->void:
	if not seek(76,72):return
	if not check(world.terrain_phase==tag and not world.is_blocked(world.player_pos),"phase "+tag):return
	await shot(tag)
	for x in [70,82]:
		check(world.is_blocked(Vector2i(x,66))==(tag=="weapon"),"petal "+str(x))
	for x in [71,81]:
		check(world.is_blocked(Vector2i(x,68))==(tag=="crater"),"rubble "+str(x))
	way(76,71,U,"crystals",76,69)
	if not seek(76,65):return
	reload_walk()
	check(world.terrain_phase==tag,"overlook save")
	await shot(tag+"_terrace")
	if not seek(63,61) or not seek(74,53) or not seek(89,61):return
	way(76,69,D,"geosenge",76,71)
	if not check(world.terrain_phase==tag,"square return"):return
	phases+=1

func mirrors()->void:
	place("10",37,25)
	way(37,24,U,"geosenge",76,99)
	if not seek(76,94):return
	await shot("arrival")
	await plaza("stones")
	closed_gate(55,53,U)
	if not seek(76,78):return
	await shot("square")
	update_story("k_two_buttons")
	await plaza("weapon")
	closed_gate(55,53,U)
	update_story("k_crater_gate")
	way(55,53,U,"zone_342",5,9)
	way(5,9,D,"geosenge",55,53)
	if not seek(76,72):return
	update_story("k_last_lysandre")
	await plaza("crater")
	update_story("k_weapon")
	way(99,77,R,"11",43,61)
	if not seek(47,57):return
	await shot("peak")
	if not seek(51,52) or not seek(54,71):return
	way(71,58,U,"reflection",20,58)
	await reflect(30,43,"up","glass")
	await reflect(41,56,"right","parallel")
	way(57,72,R,"zone_306",16,53)
	await reflect(23,51,"left","b1")
	way(21,34,D,"zone_307",46,44)
	await reflect(44,43,"up","b2")
	way(31,42,U,"zone_308",21,29)
	await reflect(21,25,"up","b3")
	reload_walk()
	way(21,14,U,"zone_307",31,22)
	way(31,22,U,"zone_308",21,14)
	way(21,29,D,"zone_307",31,42)
	way(46,44,R,"zone_306",21,34)
	way(16,53,L,"reflection",57,72)
	way(65,47,U,"zone_306",24,27)
	way(24,27,U,"reflection",65,47)
	way(20,58,D,"11",71,58)
	way(43,61,L,"geosenge",99,77)
	way(76,99,D,"10",37,24)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/kalos_field.gd")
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
	game._flags().merge({"k_starter":656,"k_dressed":true,"k_rules":true,"k_skates":true,
		"k_stones":true,"k_geosenge":true,"k_korrina_duo":true,"k_badge_2":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,127])]
	await mirrors()
	check(closed==2 and phases==3 and checked_mirrors==5,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS MIRRORS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," blocked=",closed," phases=",phases," mirrors=",checked_mirrors)
	quit(0 if issues.is_empty() else 1)
