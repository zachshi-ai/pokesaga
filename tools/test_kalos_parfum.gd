extends "res://tools/test_kalos_boulevards.gd"
## A field and controls test in a temporary slot. The uninterrupted story
## and battles are exercised separately by test_kalos_journey.py.
const Orchard=preload("res://core/kalos_side_orchard.gd")
var Field
var plots:=0
var gates:=0
var bars:=0
var stages:=0
var harvested:=0

func check(value:bool,what:String)->bool:
	if not value and issues.is_empty():report(what+" at "+str(world.player_pos))
	return value

func press(prefix:String)->bool:
	if not issues.is_empty():return false
	for layer in game.menu_layer.get_children():
		if not layer.visible or layer.is_queued_for_deletion():continue
		for b in layer.find_children("*","Button",true,false):
			if b.is_visible_in_tree() and not b.disabled and b.text.begins_with(prefix):
				b.pressed.emit()
				return true
	return check(false,"missing "+prefix)

func update_story(id:String)->void:
	game._flags()[id]=true
	world.refresh_story_actors(game._flags())
	game._apply_defeated()

func skate()->void:
	place("5",119,63)
	if not seek(102,55):return
	if not check(not world.step(L),"went over rail before skates"):return
	game._flags().k_skates=true
	world.running=false
	check(not world.step(L),"walking over rail")
	world.running=true
	game.run_held=true
	await shot("rink")
	world.npcs.append({"at":[97,55],"name":"试滑员"})
	check(not world.step(L),"occupied landing")
	world.npcs.pop_back()
	world.refresh_story_actors(game._flags())
	for end in [97,102,97,102]:
		var from:Vector2i=world.player_pos
		var dir:Vector2i=L if end==97 else R
		if not check(world.step(dir) and world.jumping and world.player_pos.x==end,"jump"):return
		world.tick_walk(.16)
		if bars==0:await shot("trick")
		check(not world.step(dir),"second input during jump")
		world.tick_walk(1.)
		check(not world.jumping and from.distance_to(world.player_pos)==5.,"ended jump")
		bars+=1
		if bars==2:seek(102,56)
	game.run_held=false
	if not seek(50,69):return
	if not check(not world.can_step(R) and world.object_at(Vector2i(51,69)).get("kind","")=="cut","missing tree"):return
	await shot("tree")
	game.save_data.party[0].moves=[15,57]
	for phase in 3:
		game._flags().k_hm_1=phase!=0
		game._flags().k_badge_1=phase!=1
		action("right")
		if not check(world.can_step(R)==(phase==2),"CUT condition "+str(phase)):return
		gates+=1
	seek(53,70)
	var item:Dictionary=world.object_at(Vector2i(54,70))
	if not check(item.has("kalos_item"),"item behind tree"):return
	action("right")
	check(game._flags().get(str(item.flag),false),"did not get reward")
	reload_walk()
	seek(50,69)
	way(4,110,L,"camphrier",41,34)
	seek(22,33)
	if not snapshots.is_empty():
		for i in 115:await process_frame
	await shot("clock")
	way(4,50,L,"7",201,90)
	closed_gate(170,66,U)
	seek(161,78)
	await shot("bridge")
	check(not world.can_enter(Vector2i(159,78),L),"sleeping guest absent")
	action("up")
	if not check(game._flags().get("k_sleeping",false),"bridge talk"):return
	check(not world.can_enter(Vector2i(159,78),L) and world.npcs.any(func(r):return r.get("role","")=="sleeping_guest"),"sleeping guest disappeared")
	reload_walk()
	check(not world.can_enter(Vector2i(159,78),L),"guest missing after loading")
	way(179,85,D,"berry_fields",27,14)

func row_button(x:int,y:int,t:String)->bool:
	if not seek(x,y+1):return false
	world.facing="up"
	game._on_action()
	return press(t)

func nursery()->void:
	if not seek(29,19):return
	action("up")
	check(game._flags().get("ks_orchard",false),"watering can")
	for i in 36:
		var cell:=vec(world.map_data.kalos_trellis[i])
		if not seek(cell.x,cell.y+1):return
		check(not world.can_step(U),"planted row walkable")
		world.facing="up"
		world.last_npc={}
		world.step_interact()
		if not check(int(world.last_npc.get("kalos_plot",-1))==i,"wrong plot "+str(i)):return
		plots+=1
	if not row_button(31,22,"橙橙果"):return
	game._close_all_dialogs()
	var garden:Dictionary=game.save_data.kalos_garden
	if not check(garden["0"].berry=="oran","direct planting"):return
	if not row_button(31,22,"用莲叶童子喷壶"):return
	game._close_all_dialogs()
	check(garden["0"].water==["播种"],"watering")
	if not row_button(30,22,"2　空地") or not press("桃桃果"):return
	game._close_all_dialogs()
	if not check(garden["1"].berry=="pecha","row menu"):return
	reload_walk()
	garden=game.save_data.kalos_garden
	if not check(garden["0"].water.has("播种") and garden["1"].berry=="pecha","garden not saved"):return
	var now:=int(Time.get_unix_time_from_system())
	var span:=int(Orchard.data().berries.oran[1])*900
	var icons:=["pip","seed","bush","blossoms","ripe"]
	# Advance only the test crops, never the system clock.
	for i in 5:
		garden[str(i)]={"berry":"oran","at":now-i*span,"water":[]}
	world.refresh_orchards()
	for i in 5:
		var tile:Sprite2D=world._orchards[str(i)]
		if check(tile.texture.resource_path.ends_with("_"+icons[i]+".png"),"wrong stage "+tile.texture.resource_path):stages+=1
	seek(32,24)
	await shot("growth")
	var old:int=game._bag_count("橙橙果")
	if not row_button(35,22,"采收"):return
	game._close_all_dialogs()
	harvested=game._bag_count("橙橙果")-old
	check(not garden.has("4") and harvested>0 and world._orchards["4"].texture.resource_path.ends_with("_soil.png"),"harvest")
	reload_walk()
	way(27,14,U,"7",179,85)
	way(170,66,U,"6",41,116)


func avenues()->void:
	if not seek(41,74):return
	await shot("trees")
	for event in [[39,54,"ambush_bush"],[22,47,"rough_terrain"]]:
		var q:=Vector2i(event[0],event[1])
		if not seek(q.x,q.y):return
		var method:String=Field.terrain(world.map_data,q,false)
		check(method==event[2] and not Field.habitat(world.map_data,game._flags(),method).is_empty(),"missing habitat "+method)
	way(41,44,U,"palace_approach",40,153)
	way(17,153,D,"6",17,18)
	seek(18,55)
	way(17,18,U,"palace_approach",17,153)
	way(65,153,D,"6",65,18)
	seek(67,90)
	way(65,18,U,"palace_approach",65,153)
	seek(40,115)
	await shot("front")
	way(40,113,U,"palace",45,26)
	seek(45,20)
	await shot("palace")
	update_story("k_palace")
	way(45,7,U,"parfum_garden",60,125)
	if not seek(58,115):return
	var pond:=Vector2i(57,115)
	check(not world.step(L) and Field.fishing_bank(world.map_data,pond),"pond")
	world.facing="left"
	world.toggle_surf()
	check(not world.surfing and world.player_pos==Vector2i(58,115),"surf in pond")
	for rod in ["破旧钓竿","好钓竿"]:
		game._give_item(rod,1,"key")
		game._flags()["k_"+Field.RODS[rod]]=true
		check(not Field.habitat(world.map_data,game._flags(),Field.RODS[rod]).is_empty(),"rod "+rod)
	game._on_action()
	if not press("返回"):return
	seek(38,92)
	action("up")
	check(game._flags().get("k_hm_1",false) and game._flags().get("ks_hm1",false),"garden machine")
	for moment in [[42,59,"up","watch"],[51,46,"right","lure"],[32,45,"left","block"],[41,33,"right","dog"]]:
		if not seek(moment[0],moment[1]):return
		await shot(moment[3])
		action(moment[2])
		if not check(game._flags().get("k_garden_"+moment[3],false),"missed "+moment[3]):return
		events+=1
	reload_walk()
	way(60,125,D,"palace",45,7)
	way(16,11,L,"zone_293",8,13)
	way(29,13,R,"zone_294",20,17)
	seek(35,17)
	await shot("gallery")
	way(34,15,U,"zone_301",78,106)
	if not seek(78,102):return
	await shot("terrace")
	action("right")
	if not check(game._escort_active,"missed fireworks"):return
	for i in 360:
		if not game._escort_active:break
		if i in [44,78,100,148]:await shot("fireworks"+str(i))
		await process_frame
	game._close_all_dialogs()
	if not check(game._flags().get("k_flute",false) and game._bag_count("宝可梦之笛")==1,"missing flute"):return
	events+=1
	reload_walk()
	way(84,106,D,"zone_294",40,15)
	way(52,17,R,"zone_295",7,13)
	way(28,13,R,"palace",74,11)
	way(45,26,D,"palace_approach",40,113)
	way(40,153,D,"6",41,44)
	way(41,116,D,"7",170,66)
	seek(162,78)
	await shot("flute")
	check(not world.can_enter(Vector2i(159,78),L),"unplayed flute passed")
	# Skip only the battle here. The story journey fights this encounter.
	update_story("k_snorlax")
	way(158,78,L,"7_west",155,78)
	seek(142,75)
	await shot("nursery")
	seek(93,76)
	await shot("painter")
	seek(71,77)
	await shot("chateau")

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
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_diantha_cafe":true,
		"k_korrina_5":true,"k_dance":true,"k_castle":true,"k_badge_3":true,"k_hm_3":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[15,57,127])]
	await skate()
	if issues.is_empty():await nursery()
	if issues.is_empty():await avenues()
	check(events==5 and transitions==23 and closed==1 and bars==4 and gates==3 and plots==36 and stages==5 and saves==6,"incomplete circuit")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS PARFUM ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" rail=",bars," cut=",gates," plots=",plots," stages=",stages," harvested=",harvested," events=",events," saves=",saves)
	quit(0 if issues.is_empty() else 1)
