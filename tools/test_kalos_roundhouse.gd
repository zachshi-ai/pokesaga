extends "res://tools/test_kalos_tides.gd"
const CHAMBERS=["malva","siebold","wikstrom","drasna"]
var archived:=0
var checks:=0
var bouts:=0

func candles(count:int)->void:
	if not issues.is_empty():return
	await process_frame
	var board=world.find_child("ExitSigns",true,false)
	if not check(is_instance_valid(board),"issue board"):return
	board.refresh_league()
	var state:Dictionary=board.won
	if check(state.size()==4 and state.values().count(true)==count,"lamps "+str(state)):checks+=1

func wing(i:int,prefix:String)->void:
	var x:=23 if i<2 else 3
	var y:=31+(i%2)*10
	var hallway:="zone_"+str(247+i)
	way(x,y,R if i<2 else L,hallway,11,83)
	way(11,70,U,"e4_"+CHAMBERS[i],18,24)
	if not seek(18,11):return
	if not check(world._npc_at(Vector2i(18,10)).get("role","")==prefix+CHAMBERS[i],"unavailable elite"):return
	await shot(prefix+CHAMBERS[i])
	update_story(prefix+CHAMBERS[i])
	if not check(world._npc_at(Vector2i(18,10)).is_empty(),"challenge twice"):return
	bouts+=1
	way(18,24,D,hallway,11,70)
	way(11,83,D,"league_hall",x,y)

func repeat()->void:
	update_story("k_champion")
	update_story("k_parade")
	way(25,31,D,"champion_stairs",19,43)
	way(19,63,D,"league_hall",13,26)
	await candles(0)
	closed_gate(13,26,U)
	for i in range(4):
		await wing(i,"k_again_")
		await candles(i+1)
	way(13,26,U,"champion_stairs",19,63)
	way(19,43,U,"champion_room",25,31)
	if not seek(25,17):return
	check(world._npc_at(Vector2i(25,16)).get("role","")=="k_again_champion","rematch unavailable")

func tournament()->void:
	place("zone_328",32,14)
	way(32,14,U,"league",40,102)
	await shot("approach")
	way(31,94,U,"center_league",11,19)
	way(11,19,D,"league",31,94)
	if not seek(40,85):return
	await shot("avenue")
	if not seek(40,41):return
	await shot("castle")
	way(40,39,U,"league_lobby",20,66)
	way(20,49,U,"league_hall",13,46)
	closed_gate(3,41,L)
	way(13,46,D,"league_lobby",20,49)
	collect("k_league",20,58,"up")
	way(20,49,U,"league_hall",13,46)
	await candles(0)
	await wing(1,"k_elite_")
	await candles(1)
	way(13,46,D,"league_lobby",20,49)
	way(20,66,D,"league",40,39)
	way(40,39,U,"league_lobby",20,66)
	way(20,49,U,"league_hall",13,46)
	await candles(0)
	var done:=0
	for i in [2,0,3,1]:
		closed_gate(13,26,U)
		await wing(i,"k_elite_")
		done+=1
		await candles(done)
		if done==2:
			reload_walk()
			await candles(done)
			if not seek(13,36):return
			await shot("hall")
	if not seek(13,28):return
	await shot("gate")
	way(13,26,U,"champion_stairs",19,63)
	way(19,43,U,"champion_room",25,31)
	if not seek(25,21):return
	await shot("diantha")
	if not check(world._npc_at(Vector2i(25,16)).get("role","")=="k_diantha","missing champion"):return
	closed_gate(25,11,U)
	update_story("k_diantha")
	way(25,11,U,"hall_of_fame",14,19)
	if not seek(14,12):return
	await shot("fame")
	game.johto_league.register_team(game.save_data,"kalos")
	reload_walk()
	if not seek(14,11):return
	if check(world.object_at(Vector2i(14,10)).get("league_record",false)
			and game.johto_league.record_lines(game.save_data,"kalos").size()==2,"no team"):archived+=1
	action("up")
	way(14,19,D,"champion_room",25,11)
	await repeat()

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
	game._flags().merge({"k_starter":656,"k_road_rival":true,"k_league_gate":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await tournament()
	check(closed==7 and collected==1 and archived==1 and checks==13 and saves==2 and bouts==9,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS ROUNDHOUSE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," lamps=",checks," rooms=",bouts," refused=",closed," archive=",archived)
	quit(0 if issues.is_empty() else 1)
