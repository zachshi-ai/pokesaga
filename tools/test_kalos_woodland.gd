extends "res://tools/test_kalos_tides.gd"
const PORTS={
	2:[107,32,L,92,35], 3:[92,35,R,107,32], 4:[120,43,D,118,55],
	5:[118,55,U,120,43], 6:[82,44,D,82,56], 7:[82,56,U,82,44],
	8:[128,64,R,143,65], 9:[143,65,L,128,64], 10:[119,75,D,117,87],
	11:[117,87,U,119,75], 12:[107,64,L,92,66], 13:[92,66,R,107,64],
	14:[70,69,L,55,68], 15:[55,68,R,70,69], 16:[107,99,L,92,101],
	17:[92,101,R,107,99], 18:[45,76,D,43,88], 19:[43,88,U,81,88],
	20:[33,68,L,45,76], 21:[81,88,U,33,68], 22:[70,99,L,45,76],
	23:[33,101,L,18,96], 24:[70,34,L,55,34], 25:[55,34,R,70,34],
	26:[151,75,D,33,68], 27:[128,99,R,143,99], 28:[143,99,L,128,99],
	29:[18,96,R,33,101], 30:[150,111,D,151,75],
}
var crossed:Dictionary={}
var baskets:=0

func loops(indices:Array)->void:
	for i in indices:
		if not issues.is_empty():return
		var gate:Array=PORTS[i]
		way(gate[0],gate[1],gate[2],"20",gate[3],gate[4])
		if not issues.is_empty():return
		crossed[i]=true

func bins()->void:
	if not seek(62,37):return
	var records:Dictionary=game.save_data.get_or_add("kalos_bins",{})
	records["kalos_lost_hotel:62,36"]="2026-12-10"
	var bin:Dictionary={"kalos_bin":"weekly","at":[62,36]}
	for day in [8,10,10,17]:
		Field.search_bin(game,bin,{"year":2026,"month":12,"day":day,"weekday":2 if day==8 else 4})
		var seen:bool=is_instance_valid(game.active_battle)
		if not check(seen==(day==17 or (day==10 and baskets==0)),"toy collection"):return
		if seen:
			baskets+=1
			game.active_battle.finished.emit("fled")
		game._close_all_dialogs()
	if not seek(59,37):return
	for i in 2:
		action("up")
		if not check(is_instance_valid(game.active_battle)==(i==0),"daily bin"):return
		if i==0:
			game.active_battle.finished.emit("fled")
			game._close_all_dialogs()
			baskets+=1
			reload_walk()

func woods()->void:
	place("zone_224",4,7)
	way(4,7,L,"snowbelle",101,63)
	closed_gate(57,56,U)
	if not seek(57,59):return
	await shot("gym")
	for n in [[227,49,47,11,15],[228,44,68,9,16],[229,40,40,9,16],[230,66,40,9,16],[231,85,48,9,16],[232,73,48,9,16]]:
		way(n[1],n[2],U,"zone_"+str(n[0]),n[3],n[4])
		way(n[3],n[4],D,"snowbelle",n[1],n[2])
	if not seek(74,52):return
	await shot("slope")
	way(22,91,D,"20",124,21)
	collect("k_pick_route20_10",119,39,"up")
	if not seek(108,32):return
	await shot("red")
	loops([2,24,25,3,4,8,9,5,2,6,13,10,27,28,27,30,26])
	reload_walk()
	if not seek(44,71):return
	await shot("oak")
	loops([15,7,6,14,20,18,19,17,11,12,13,10,16,21,18,19,22,18])
	collect("k_pick_route20_5",37,106,"up")
	if not seek(44,107):return
	action("up")
	collect("k_pick_route20_6",44,106,"up")
	loops([23])
	way(15,108,D,"village",75,39)
	if not seek(69,45):return
	await shot("guardian")
	update_story("k_village")
	bins()
	if not seek(45,25,true):return
	closed_gate(45,25,U)
	update_story("k_parade")
	update_story("k_champion")
	way(45,25,U,"unknown_dungeon",16,35)
	reload_walk()
	way(16,35,D,"village",45,25)
	if not seek(42,32):return
	await shot("cove")
	ascend(24,29,24,true)
	if not seek(16,20,true):return
	reload_walk()
	descend(24,24,29)
	if not seek(28,41,true):return
	way(75,39,U,"20",15,108)
	loops([29,19,21,15,7,3])
	way(124,21,U,"snowbelle",22,91)
	way(57,56,U,"gym_snowbelle",19,46)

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
	game._flags().merge({"k_starter":656,"k_bridge_trevor":true,"k_weapon":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await woods()
	check(closed==2 and crossed.size()==29 and collected==3 and climbs==1 and baskets==3 and saves==4,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS WOODLAND ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," pickups=",collected," gates=",closed," ribbons=",crossed.size()," bins=",baskets," falls=",climbs)
	quit(0 if issues.is_empty() else 1)
