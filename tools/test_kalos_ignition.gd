extends "res://tools/test_kalos_tides.gd"
var pads_used:=0
var lights:=0
func transport(mid:String)->void:
	var row:Array=world.map_data.warps
	for p in row:
		if not p.has("pad_pair"):continue
		var x:int=int(p.at[0])
		var y:int=int(p.at[1])-1
		var a:int=int(p.to.at[0])
		var b:int=int(p.to.at[1])
		way(x,y,D,mid,a,b)
		if not issues.is_empty():return
		var link:Dictionary=world.warp_at(Vector2i(a,b+1))
		if not check(link.get("pad_pair",-1)==p.pad_pair,"wrong station"):return
		if pads_used%7==0:reload_walk()
		pads_used+=1

func tour_labs()->void:
	place("lysandre_cafe",8,5)
	closed_gate(8,5,U)
	update_story("k_cafe_password")
	way(8,5,U,"flare_labs",26,38)
	if not seek(26,34):return
	await shot("chief")
	update_story("k_lysandre_lab")
	closed_gate(34,13,U)
	transport("flare_labs")
	if not seek(4,8):return
	await shot("pads")
	for arr in [[15,"zone_97"],[27,"zone_101"],[39,"zone_98"]]:
		way(arr[0],5,U,arr[1],6,18)
		way(6,18,D,"flare_labs",arr[0],5)
	way(47,19,R,"zone_99",3,11)
	if not seek(8,9):return
	await shot("nurse")
	way(3,11,L,"flare_labs",47,19)
	way(7,19,L,"zone_100",17,11)
	way(17,11,R,"flare_labs",7,19)
	way(41,15,U,"zone_102",26,35)
	transport("zone_102")
	way(27,4,U,"zone_103",6,18)
	way(6,18,D,"zone_102",27,4)
	way(26,35,D,"flare_labs",41,15)
	for key in ["k_lab_aliana","k_lab_celosia","k_lab_bryony","k_lift_key"]:update_story(key)
	way(34,13,U,"flare_labs_b2",7,9)
	if not seek(20,6):return
	await shot("cell")
	closed_gate(36,9,D)
	update_story("k_az_cell")
	way(36,9,D,"flare_labs_b3",12,32)
	if not seek(10,11):return
	await shot("buttons")
	way(12,32,D,"flare_labs_b2",36,9)
	way(7,9,D,"flare_labs",34,13)
	way(26,38,D,"lysandre_cafe",8,5)

func core_labs()->void:
	update_story("k_two_buttons")
	place("zone_342",5,4)
	closed_gate(5,4,U)
	update_story("k_crater_gate")
	way(5,4,U,"flare_hq",18,70)
	if not seek(18,56):return
	await shot("hall")
	closed_gate(7,40,U)
	update_story("k_lysandre_hq")
	way(7,40,U,"zone_340",74,11)
	if not seek(49,35):return
	await shot("team")
	closed_gate(42,33,U)
	update_story("k_hq_pairs")
	way(42,33,U,"flare_hq_control",17,35)
	update_story("k_hq_admins")
	if not seek(17,18):return
	for state in ["x","y","off"]:
		if state=="off":update_story("k_legend")
		else:game._flags().k_version=state
		await process_frame
		await process_frame
		var receiver=world.find_child("Reactor",true,false)
		if not check(is_instance_valid(receiver),"no receiver"):return
		if check(receiver.powered==(state!="off") and receiver.blue==(state=="x"),"power state"):lights+=1
		await shot("core_"+state)
	reload_walk()
	way(17,35,D,"zone_340",42,33)
	way(74,11,R,"flare_hq",7,40)
	way(18,70,D,"zone_342",5,4)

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
	game._flags().merge({"k_starter":656,"k_rules":true,"k_badge_5":true,"k_badge_7":true,"k_broadcast":true,"k_abomasnow":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await tour_labs()
	if issues.is_empty():await core_labs()
	check(closed==6 and pads_used==28 and lights==3,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS IGNITION ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," panels=",pads_used," locks=",closed," power=",lights)
	quit(0 if issues.is_empty() else 1)
