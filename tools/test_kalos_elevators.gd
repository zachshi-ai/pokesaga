extends "res://tools/test_kalos_coast.gd"
## Quiz battling is covered by the full story run. These trips isolate
## every failed answer and return path after the corresponding battle.
const Gim=preload("res://core/kalos_gyms.gd")
var misses:=0
var correct:=0

func answer(i:int,choice:int)->void:
	if not seek(18,10):return
	var quiz:Dictionary=Gim.QUIZZES[i]
	var key:="k_prism_quiz_%d"%(i+1)
	if not check(world.step(U),"quiz approach"):return
	world.tick_walk(1.)
	if not check(current==world.map_data.id and world.player_pos==Vector2i(18,10),"premature lift"):return
	await shot("quiz%d"%i)
	if not press(quiz.choices[choice]):return
	game._close_all_dialogs()
	if choice==quiz.answer:
		current=Gim.FLOORS[i+1]
		if not check(game._flags().get(key,false) and world.map_data.id==current and world.player_pos==(Vector2i(15,22) if i==3 else Vector2i(18,24)),"lift failed"):return
		correct+=1
		transitions+=1
	else:
		if not check(world.map_data.id==current and not game._flags().get(key,false),"wrong option opened lift"):return
		misses+=1

func visit_lifts()->void:
	place("lumiose_central",60,62)
	way(60,62,U,"tower",20,34)
	closed_gate(20,14,U)
	update_story("k_prism")
	if not seek(20,25):return
	await shot("lobby")
	way(20,14,U,"zone_79",18,24)
	for i in 4:
		if not seek(18,18):return
		await shot("stage"+str(i))
		for j in 3:
			if j!=Gim.QUIZZES[i].answer:await answer(i,j)
		await answer(i,Gim.QUIZZES[i].answer)
		reload_walk()
	if not seek(15,11):return
	await shot("top")
	for j in 2:
		way(15,22,D,"zone_82",18,10)
		for i in range(3,0,-1):way(18,24,D,Gim.FLOORS[i-1].substr(6),18,10)
		way(18,24,D,"tower",20,14)
		if j==1:break
		way(20,14,U,"zone_79",18,24)
		for i in 3:way(18,10,U,Gim.FLOORS[i+1].substr(6),18,24)
		way(18,10,U,"gym_lumiose",15,22)
	for file in range(19,23):
		way(file,34,D,"lumiose_central",60,62)
		if file<22:way(60,62,U,"tower",20,34)
	update_story("k_badge_5")
	place("lysandre_cafe",7,15)
	if not seek(8,8):return
	await shot("cafe")
	closed_gate(8,5,U)
	update_story("k_cafe_password")
	if not seek(8,7):return
	await shot("open")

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
	game._flags().merge({"k_starter":656,"k_dressed":true,"k_rules":true,"k_plant":true,
		"k_badge_4":true,"k_giant":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await visit_lifts()
	check(misses==8 and correct==4 and closed==2 and saves==4,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS ELEVATORS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," denied=",closed," wrong=",misses," correct=",correct)
	quit(0 if issues.is_empty() else 1)
