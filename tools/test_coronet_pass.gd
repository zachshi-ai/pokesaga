extends "res://tools/test_sinnoh_pass.gd"
## The mural splits the first visit from the mountain expedition.
## A return from the summit opens a third path through the tunnel.
const SOUTH:="mt_coronet_outside_south"
const NORTH:="mt_coronet_outside_north"
const MURAL:="mt_coronet_2f"
const DUAL:="mt_coronet_4f_rooms_1_and_2"
const SHAFT:="mt_coronet_1f_tunnel_room"
const LINK:="mt_coronet_1f_north_room_1"

func entrance()->void:
	load_start("207",53,8)
	crossing(R,"coronet",4,8)
	take(5,5,L,"ENERGYPOWDER",true)
	take(6,26,R,"REVIVE",true)
	take(14,18,L,"STARDUST",true)
	smash(15,23,R)
	smash(19,23,R)
	smash(23,23,R)
	smash(25,23,U)
	leave(27,20,R,"208",8,20)
	crossing(L,"coronet",27,20)
	seek(27,28,true)
	take(27,28,R,"DAWN_STONE")
	seek(14,9,true)
	take(14,9,L,"PROTEIN")
	seek(27,10)
	rock(U,27,7)
	leave(25,3,R,MURAL,27,48)

func mural()->void:
	if not issues.is_empty():return
	take(24,37,L,"MAX_REPEL")
	take(15,35,R,"RED_SHARD",true)
	for y in range(44,50):press_rock(14,y,D)
	take(13,59,D,"ESCAPE_ROPE")
	take(3,54,D,"TM80")
	leave(2,59,L,"207",60,13)
	crossing(R,MURAL,2,59)
	take(4,31,L,"MAX_REVIVE")
	seek(27,34)
	jump(D,27,36)
	jump(D,27,38)
	jump(D,27,40)
	for y in range(44,50):press_rock(14,y,D)
	seek(27,34)
	if not seek(11,25):return
	Side.step(game)
	actor(10,26)
	actor(6,24)
	actor(8,24)
	actor(7,23,"LOCALID_CAVE_PAINTING")
	if not seek(7,24):return
	if world.step(U):report("passed intact mural")
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("no mural inspection")
	game._close_all_dialogs()
	if not seek(12,25):return
	Side.change(game,"s_lakes_freed")
	actor(7,23)
	actor(6,24,"LOCALID_CAVE_PAINTING_SHARDS_LEFT")
	actor(8,24,"LOCALID_CAVE_PAINTING_SHARDS_RIGHT")
	actor(10,26)
	var old:int=game._bag_count("黑色玻璃哨")
	if not seek(11,25):return
	if not Side.step(game) or game._dialogs.is_empty():report("no investigator");return
	actor(10,26,"LOCALID_LOOKER")
	game._close_all_dialogs()
	actor(10,26)
	if Side.step(game) or game._bag_count("黑色玻璃哨")!=old+1:report("flute missing or repeated")
	game._use_bag_item("黑色玻璃哨")
	if not Save.load_game().flags.get("s_black_flute",false):report("not quiet")
	game._use_bag_item("黑色玻璃哨")
	if Save.load_game().flags.get("s_black_flute",false):report("still quiet")
	leave(7,23,U,MURAL,7,12)
	leave(11,4,R,"mt_coronet_3f",14,26)
	leave(18,26,R,MURAL,21,4)
	take(24,11,R,"STAR_PIECE",true)
	leave(21,4,L,"mt_coronet_3f",18,26)
	take(3,14,D,"MAX_REPEL",true)
	leave(3,29,D,SOUTH,12,35)

func south_face()->void:
	take(30,33,R,"MAX_POTION",true)
	seek(31,23)
	rock(U,31,19)
	rock(U,31,13)
	take(33,13,R,"ENERGY_ROOT",true)
	take(44,11,U,"STAR_PIECE",true)
	seek(31,13)
	rock(D,31,19)
	leave(39,18,U,DUAL,35,24)
	take(37,14,R,"STARDUST",true)
	smash(26,20,U)
	take(26,19,U,"HEAL_POWDER",true)
	smash(30,23,L)
	take(29,23,D,"YELLOW_SHARD",true)
	if not seek(17,16,true):return
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	if world.player_pos!=Vector2i(17,14) or not world.surfing:report("upper fall")
	seek(17,6,true)
	leave(17,6,U,DUAL,59,6)
	take(58,2,L,"ADAMANT_ORB")
	take(60,2,R,"LUSTROUS_ORB")
	take(59,4,U,"STONE_PLATE",true)
	leave(59,6,D,DUAL,17,6)
	if not seek(17,14,true):return
	for i in 2:
		if not world.step(D):report("cannot descend")
		world.tick_walk(1.)
	seek(35,24,true)
	leave(35,24,D,SOUTH,39,18)
	take(14,22,R,"REVIVAL_HERB",true)
	smash(13,32,U)
	take(13,30,U,"BLUE_SHARD",true)
	leave(11,17,U,DUAL,7,25)
	seek(7,17)
	rock(U,7,12)
	smash(7,6,L)
	take(6,6,L,"SUN_STONE",true)
	take(19,4,U,"FULL_HEAL",true)
	take(29,11,D,"MAX_REVIVE",true)
	take(36,9,R,"ULTRA_BALL",true)
	leave(40,10,R,NORTH,42,40)
	smash(43,44,L)
	take(42,44,L,"STAR_PIECE",true)
	seek(45,22)
	rock(U,45,18)
	take(43,18,U,"MOON_STONE",true)
	seek(45,18)
	rock(D,45,22)
	leave(45,28,R,SHAFT,2,58)

func shortcut()->void:
	seek(3,52)
	rock(R,8,52)
	take(19,58,R,"GREEN_SHARD",true)
	take(24,39,U,"RARE_CANDY",true)
	smash(8,23,L)
	take(7,23,L,"GREEN_SHARD",true)
	seek(11,26)
	rock(D,11,29)
	smash(16,30,R)
	take(17,30,R,"STARDUST",true)
	smash(13,33,D)
	smash(14,35,R)
	take(15,35,R,"HEAL_POWDER",true)
	smash(14,37,D)
	seek(11,47)
	rock(D,11,51)
	seek(11,51)
	rock(U,11,47)
	take(15,19,R,"MAX_POTION",true)
	actor(16,14,"LOCALID_GRUNT_M")
	if not seek(16,15):return
	if world.can_step(U) or Side.gate(game,{"map":"sinnoh_"+LINK})=="":report("open bypass to 211")
	seek(11,29)
	rock(U,11,26)
	seek(8,52)
	rock(L,3,52)
	leave(2,58,L,NORTH,45,28)

func ridge()->void:
	seek(45,22)
	rock(L,39,22)
	smash(39,21,U)
	take(33,14,L,"REVIVAL_HERB",true)
	take(32,9,R,"STARDUST",true)
	take(18,12,R,"FULL_RESTORE",true)
	take(11,20,L,"ENERGY_ROOT",true)
	leave(13,19,R,"mt_coronet_4f_room_3",2,3)
	take(10,8,R,"MAX_ELIXIR",true)
	leave(18,8,R,"mt_coronet_5f",21,7)
	take(27,15,D,"FULL_RESTORE",true)
	take(26,23,R,"RARE_CANDY",true)
	leave(13,24,L,"mt_coronet_6f",10,24)
	leave(7,5,U,"spear",31,53)

func return_pass()->void:
	if not issues.is_empty():return
	game._flags().s_dist_boss=true
	game._flags().s_spring=true
	game._flags().s_giratina=true
	crossing(D,"mt_coronet_6f",7,5)
	leave(10,24,R,"mt_coronet_5f",13,24)
	leave(21,7,L,"mt_coronet_4f_room_3",18,8)
	leave(2,3,L,NORTH,13,19)
	seek(39,22)
	rock(R,45,22)
	leave(45,28,R,SHAFT,2,58)
	seek(3,52)
	rock(R,8,52)
	seek(11,51)
	rock(U,11,47)
	smash(14,39,U)
	smash(13,35,U)
	actor(16,14)
	leave(16,13,U,LINK,21,61)
	take(13,60,L,"TM02")
	take(13,59,L,"NUGGET",true)
	press_rock(18,44,U)
	leave(29,35,R,"route_211_east",3,15)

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
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	game._flags().merge({"s_verity_mars":true,"s_coronet_cyrus":true,"s_hq_cyrus":true},true)
	load_start(MURAL,27,48)
	crossings()
	entrance()
	mural()
	south_face()
	shortcut()
	ridge()
	return_pass()
	if finds!=44 or crossed!=4 or resumed!=4:report("missed a summit route")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("CORONET PASS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," arches=",crossed," saves=",resumed,
		" rails=",sealed," rocks=",rocks," climbs=",climbs," pushes=",shoves," items=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
