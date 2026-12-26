extends "res://tools/test_kalos_tides.gd"
const Lodge=preload("res://core/kalos_hotel.gd")
var jobs:=0
var work:=0
var gifts:=0
func check_room(zone:int,pending:int)->bool:
	var points:int=0
	for obj in Lodge.objects(world.map_data):
		if Lodge.visible(world.map_data,obj,game._flags()):points+=1
	return check(int(world.map_data.kalos_zone)==zone and points==pending,"wrong glints "+str(points))

func workplace(task:int)->void:
	if not seek(36,32):return
	action("up")
	if not press(Lodge.JOBS[task]):return
	game._close_all_dialogs()
	var shift=game.save_data.get("kalos_hotel_shift",{})
	if not check(shift.get("job",0)==task,"no shift"):return
	var n=136+int(shift.floor)
	var wallet:int=game.save_data.money
	for i in range(136,n+1):
		if i==136:way(47,28,R,"zone_136",19,8)
		else:way(27,8,R,"zone_"+str(i),19,8)
		if not check_room(i,3 if i==n else 0):return
	var targets:Array=[[10,16],[36,16],[10,32]] if task==1 else [[21,8],[33,30],[9,23]]
	if task==2:
		if not seek(21,8):return
		game.run_held=true
		game._move("up")
		world.tick_walk(1.0)
		game.run_held=false
		if not check(shift.scuffed.size()==1,"no penalty"):return
		reload_walk()
	for i in range(3):
		if not seek(targets[i][0],targets[i][1]):return
		if i==0:await shot("task"+str(task))
		action("up")
		if not check_room(n,2-i):return
		if i<2:
			reload_walk()
			if not check_room(n,2-i):return
			action("up")
			if not check(game.save_data.get("kalos_hotel_shift",{}).get("done",[]).size()==i+1,"repeated station"):return
		work+=1
	if not check(not game.save_data.has("kalos_hotel_shift"),"unfinished"):return
	if not check(game.save_data.money==wallet+(50000 if task==1 else 5000),"pay "+str(game.save_data.money-wallet)):return
	for i in range(n,135,-1):
		if i>136:way(19,8,L,"zone_"+str(i-1),27,8)
		else:way(19,8,L,"hotel",47,28)
	jobs+=1

func machine(id:int,x:int,y:int,face:String)->void:
	if not seek(x,y):return
	var item:String=load("res://core/kalos_field.gd").machine_name(game,id,false)
	for i in 2:
		action(face)
		if not check(game._flags().get("ks_tm"+str(id),false) and game._bag_count(item)==1,"gift "+str(id)):return
		if i==0:reload_walk()
	gifts+=1

func trek()->void:
	place(E,97,64)
	way(97,64,U,"hotel",36,40)
	game.save_data.kalos_hotel_perfect=30
	if not seek(36,34):return
	await shot("hotel")
	for task in [1,2]:await workplace(task)
	way(47,28,R,"zone_136",19,8)
	for i in [137,138,139]:
		way(27,8,R,"zone_"+str(i),9 if i==139 else 19,20 if i==139 else 8)
	machine(49,29,12,"up")
	await shot("suite")
	way(9,20,L,"zone_138",27,8)
	way(19,8,L,"zone_137",27,8)
	way(19,8,L,"zone_136",27,8)
	way(19,8,L,"hotel",47,28)
	way(36,40,D,E,97,64)
	place("zone_161",14,14)
	machine(44,21,12,"up")
	machine(88,22,11,"up")
	await shot("couple")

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
	game._flags().merge({"k_starter":656,"k_plant":true,"k_prism":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await trek()
	check(jobs==2 and work==6 and gifts==3,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS HOSPITALITY ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," jobs=",jobs," stations=",work," gifts=",gifts)
	quit(0 if issues.is_empty() else 1)
