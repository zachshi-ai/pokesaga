extends "res://tools/test_kalos_tides.gd"
const Resident=preload("res://core/field_neighbours.gd")
var frames:=0
var conversations:=0
func atlas_sample()->void:
	var codes:={}
	for code in Resident.ROLES.values()+Resident.WORK.values():codes[code]=true
	var model:=Sprite2D.new()
	for code in codes:
		for dir in ["up","down","left","right"]:
			model.texture=null
			Resident.face(model,code,dir)
			var tex:Texture2D=model.texture
			if not check(is_instance_valid(tex) and tex.get_width()<=32 and tex.get_height()<=32,"sheet "+code):continue
			var pic:Image=tex.get_image()
			if not check(pic and pic.get_used_rect().get_area()>24,"empty "+code+dir):continue
			if check(model.flip_h==(dir=="right"),"mirror "+code):frames+=1
	model.free()
	var tower=preload("res://core/npc_appearance.gd")
	for face in ["down","up","left","right"]:
		var pic=tower.texture_for({"field_art":"fr_tower_gentleman","facing":face})
		check(pic.get_width()==16 and int(pic.region.position.x)==[0,16,32,32][["down","up","left","right"].find(face)],"pose")
	for i in 3:
		var pic=tower.texture_for({"field_art":"fr_tower_beauty","field_pose":i,"facing":"right"})
		check(pic.get_width()==16 and is_equal_approx(pic.region.position.x,i*16.0),"required pose")

func verify_idle(x:int,y:int,expected:String)->void:
	if not issues.is_empty():return
	var actor:Dictionary=world._npc_at(Vector2i(x,y))
	var i:int=world.npcs.find(actor)
	if not check(i>=0,"not found"):return
	var view:Sprite2D=world._npc_nodes[2*i+1]
	if not check(view.get_meta("neighbour_job","")==expected,"wrong resident "+str(view.get_meta("neighbour_job",""))):return
	var from:Vector2i=world.player_pos
	var original:String=actor.facing
	var initial:Rect2=view.texture.region
	var flipped:=view.flip_h
	var d:=Vector2i(x,y)-from
	world.facing=DIR[d]
	world._check_talk()
	if not check(world.last_npc==actor and actor.facing==original,"NPC sight changed"):return
	if not check(view.texture.region!=initial or view.flip_h!=flipped,"did not turn"):return
	await shot("turn"+str(conversations))
	if not check(world.step(-d),"no return"):return
	world.tick_walk(1.)
	if check(view.texture.region==initial and view.flip_h==flipped,"did not resume"):conversations+=1

func run_faces()->void:
	place(N,79,49)
	atlas_sample()
	await verify_idle(80,49,"COOK")
	place("lumiose_galettes",27,48)
	await verify_idle(27,49,"WOMAN_1")
	place("hotel",36,29)
	await verify_idle(36,30,"GENTLEMAN")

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
	await run_faces()
	check(frames>120 and conversations==3,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS NEIGHBOURS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," poses=",frames," conversations=",conversations)
	quit(0 if issues.is_empty() else 1)
