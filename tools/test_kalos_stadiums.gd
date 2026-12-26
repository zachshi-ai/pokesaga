extends "res://tools/test_kalos_parfum.gd"
## Isolated-slot geometry exercise. Battle results are supplied here,
## the version journeys play the actual fights and test progression.
const Gyms=preload("res://core/kalos_gyms.gd")
var states:=0
var seams:=0
var spins:=0
var pads_used:={}

func zone_check(goal:Vector2i,expect:bool)->void:
	var previous:Vector2i=world.player_pos
	var reached:={previous:true}
	var queue:=[previous]
	for start in queue:
		world.player_pos=start
		for d in DIR:
			var cell:Vector2i=start+d
			if reached.has(cell) or not world.warp_at(cell).is_empty():continue
			if not world.can_step(d) or world.hop_wanted(d):continue
			queue.append(cell)
			reached[cell]=true
	world.player_pos=previous
	check(reached.has(goal)==expect,"bridge bypass or missing connection "+str(goal))
	states+=1

func roller()->void:
	place("gym_shalour",19,46)
	for n in 5:
		if not seek(19,43-n*4):return
		if n<4:check(not world.can_step(U),"invisible bridge")
		check(Gyms.bridge_spans(world.taken)==n,"span count")
		zone_check(Vector2i(19,24),n==4)
		await shot("bridge"+str(n))
		if n==4:break
		var row:Dictionary=world.npcs.filter(func(person):return person.get("kalos_trainer","")=="k_trainer_%s"%Gyms.SKATERS[n]).front()
		var at:=vec(row.at)+Vector2i({"left":L,"right":R,"down":D}[row.facing])
		if not seek(at.x,at.y):return
		await shot("skater"+str(n))
		update_story(row.kalos_trainer)
		reload_walk()
		if not seek(19,42-n*4):return
		seams+=1
	if not seek(19,24):return
	await shot("korrina")
	reload_walk()
	seek(19,46)

func turn(x:int,y:int,key:String,n:int)->void:
	if not seek(x,y+1):return
	for i in n:
		var prev:=int(world.taken.get("k_ice_turn_"+key,0))
		action("up")
		if not check(world.taken.get("k_ice_turn_"+key,0)==(prev+1)%4,"ice switch "+key):return
		spins+=1

func ice()->void:
	place("gym_snowbelle",19,46)
	var prev:float=world.night
	world.night=1.
	world.apply_light()
	check(world._night_tint.color==Color.WHITE,"indoor lighting")
	world.night=prev
	world.apply_light()
	zone_check(Vector2i(30,37),false)
	if not seek(8,37):return
	action("up")
	check(not world.taken.has("k_ice_turn_pink"),"switch before win")
	update_story("k_trainer_169")
	turn(8,36,"pink",1)
	await shot("pink")
	zone_check(Vector2i(30,37),false)
	turn(8,36,"pink",1)
	zone_check(Vector2i(30,37),true)
	zone_check(Vector2i(19,20),false)
	if not seek(23,36):return
	reload_walk()
	await shot("east")
	update_story("k_trainer_32")
	turn(30,36,"blue",3)
	await shot("blue")
	zone_check(Vector2i(19,20),false)
	turn(8,36,"pink",3)
	zone_check(Vector2i(19,20),true)
	zone_check(Vector2i(19,7),false)
	if not seek(19,30):return
	reload_walk()
	update_story("k_trainer_168")
	turn(8,20,"green",3)
	zone_check(Vector2i(19,7),false)
	update_story("k_trainer_31")
	turn(30,20,"yellow",1)
	zone_check(Vector2i(19,7),true)
	if not seek(19,13):return
	await shot("north")
	reload_walk()
	if not seek(19,7):return
	await shot("ice")
	seek(19,46)

func stitch(index:int,reverse:bool)->void:
	if not issues.is_empty():return
	var n:=2*index-int(not reverse)
	var w:Dictionary=world.map_data.warps[n]
	var peer:Dictionary=world.map_data.warps[2*index-int(reverse)]
	var at:=vec(peer.to.at)
	if not seek(at.x,at.y):return
	var end:=vec(w.to.at)
	change(vec(w.at)-at,"gym_laverre",end.x,end.y)
	pads_used[n]=true

func fairy()->void:
	place("gym_laverre",24,41)
	if not seek(24,39):return
	await shot("silk")
	closed_gate(24,38,U)
	var legs:=[2,-4,-1,1,3,7,-5,5,8,9,-6,6,10,11]
	for n in legs:
		stitch(absi(n),n<0)
		if n==8:reload_walk()
	if not seek(24,7):return
	await shot("valerie")
	for j in legs.size():
		var n:int=legs[-1-j]
		stitch(absi(n),n>0)
	update_story("k_badge_6")
	stitch(12,false)
	reload_walk()
	stitch(12,true)
	seek(24,41)

func walk_gyms()->void:
	place("gym_santalune",7,17)
	way(8,11,U,"gym_santalune_web",24,26)
	if not seek(36,38):return
	await shot("silkpath")
	if not seek(24,6):return
	await shot("web")
	way(24,26,D,"gym_santalune",8,11)
	place("gym_cyllage",19,46)
	if not seek(9,39):return
	await shot("rocks")
	if not seek(31,32) or not seek(20,7):return
	await shot("summit")
	await roller()
	place("gym_coumarine",19,46)
	if not seek(23,31):return
	await shot("fork")
	if not seek(12,36) or not seek(19,7):return
	await shot("canopy")
	await fairy()
	place("gym_anistar",19,46)
	if not seek(6,32) or not seek(26,22):return
	await shot("zodiac")
	if not seek(5,8) or not seek(19,7):return
	await shot("sun")
	await ice()

func run()->void:
	db=root.get_node("Data")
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
	game._flags().merge({"k_starter":656,"k_dressed":true,"k_skates":true,"k_grant_slope":true,
		"k_ring_rival":true,"k_coumarine_rival":true,"k_scary_house":true,"k_marsh_rival":true,
		"k_anistar_rival":true,"k_village":true},true)
	for n in range(1,890):
		if n not in Gyms.SKATERS and n not in [169,32,168,31]:game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,127])]
	await walk_gyms()
	check(pads_used.size()==24 and seams==4 and spins==12 and closed==1 and states==14,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS STADIUMS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" silk=",pads_used.size()," bridge=",seams," ice=",spins," reachability=",states," saves=",saves)
	quit(0 if issues.is_empty() else 1)
