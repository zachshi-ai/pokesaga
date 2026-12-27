extends "res://tools/test_unova_stations.gd"
## Two continuous crossings from Route 7, plus the intermediate loop.
## Push all three stones from the actual south doorway, then walk back.
const Snow=preload("res://core/unova_seasons.gd")
var peaks:=0
var snow_steps:=0
var pushes:=0
var candies:=0
var pockets:=0

func region_candy(sid:int,result:int,held:="")->void:
	if not issues.is_empty():return
	var mon:Dictionary=load("res://core/party.gd").make(sid,16,[33])
	mon.held=held
	var slot:=1
	game.save_data.party=load("res://core/party.gd").compact([game.save_data.party[0],mon])
	game._give_item("神奇糖果",1,"candy")
	var old:int=game._bag_count("神奇糖果")
	game._candy_one(slot)
	var got:Dictionary=game.save_data.party[slot]
	game.save_data.party[slot]={}
	if int(got.species_id)!=result or got.level!=17 or game._bag_count("神奇糖果")!=old-1:
		report("growth "+str(sid)+" -> "+str(got.species_id)+" in "+current+" lv"+str(got.level)+" bag "+str(old)+"->"+str(game._bag_count("神奇糖果"))+" held "+held)
	game._close_all_dialogs()
	candies+=1

func drifts()->void:
	if not issues.is_empty():return
	var clean:Dictionary=db.load_map("unova",current)
	if not clean.has("unova_drifts"):report("missing winter");return
	var winter:=Snow.apply(clean,4)
	var spring:=Snow.apply(clean,5)
	if spring.hoenn_art.has("snow_layers") or not winter.hoenn_art.has("snow_layers"):report("snow")
	for index in clean.unova_drifts.steps.size():
		var r:Array=clean.unova_drifts.steps[index]
		var safe:=vec(clean.unova_drifts.landings[index])
		for x in range(r[0],r[2]+1):
			for y in range(r[1],r[3]+1):
				var pt:=Vector2i(x,y)
				if Snow.thaw(spring,pt)!=safe or Snow.thaw(winter,pt)!=pt or int(spring.physics.collision[safe.y][safe.x])!=0 or int(spring.physics.collision[y][x])!=1:
					report("unstable footing "+str(pt));return
				snow_steps+=1
	var old:Vector2i=world.player_pos
	world.load_map(winter)
	world.refresh_story_actors(game._flags())
	world.warp_to(old)
	world.finish_walk()
	seek(18,47)
	await photo("snow")
	seek(23,47)
	seek(23,42)
	seek(22,43)
	seek(23,47)
	seek(old.x,old.y)
	world.load_map(spring)
	world.refresh_story_actors(game._flags())
	world.warp_to(old)
	world.finish_walk()
	if seek(15,47) and world.can_step(R):report("dry shortcut")

func shove_line(b:Vector2i,line:String)->void:
	for symbol in line:
		var d:Vector2i={"u":U,"d":D,"r":R,"l":L}[symbol]
		if not seek(b.x-d.x,b.y-d.y):return
		if world.object_at(b).get("kind")!="boulder":report("missing rock "+str(b));return
		act(DIR[d])
		if not world.step(d):report("stone jam "+str(b));return
		world.tick_walk(1.)
		if world.player_pos!=b:report("displaced");return
		b+=d
		steps+=1
		pushes+=1
	if not world.hole_filled(b):report("unfilled "+str(b));return
	resume()

func seal()->void:
	pass_at(13,6,U,509,15,28)
	read_at(16,27,"right")
	await photo("seal")
	shove_line(Vector2i(8,21),"uruurrrrr")
	shove_line(Vector2i(15,20),"dd")
	shove_line(Vector2i(23,18),"uuuullllllll")
	if not issues.is_empty():return
	present(14,5,"b2_enc_486")
	read_at(11,5,"up")
	read_at(15,2,"up")
	read_at(19,5,"up")
	read_at(14,6,"up")
	await photo("giant")
	pass_at(15,28,D,203,13,6)

func sample(x:int,y:int)->void:
	if not issues.is_empty():return
	var at:=Vector2i(x,y)
	var item:Dictionary=world.object_at(at)
	if not item.has("unova_item"):report("no supply "+str(at));return
	if not seek(x,y):return
	act("up")
	if not game._flags().get(item.flag,false):report("not taken "+str(at))
	else:pockets+=1

func trailhead()->void:
	load_walk("7",Vector2i(44,0))
	arrival(U,"twist",12,31,false)
	read_at(21,21,"up")
	read_at(17,26,"up")
	seek(15,22)
	await photo("head")
	pass_at(12,11,U,200,4,60)
	read_at(5,59,"right")
	pass_at(16,48,R,199,14,47)
	read_at(14,46,"left")

func long_path(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_ghetsis":true,
		"u1_skull_back":true,"u1_surf":true,"u1_badge_5":true,"u1_badge_6":true,"u2_frigate_port":late,"u1_hm_4":not late,"u2_started":late,"u2_starter":501 if late else 0,
		"u2_champion":late,"u2_hm_4":late,"u2_ghetsis":late},true)
	await trailhead()
	await drifts()
	region_candy(133,133)
	seek(14,12)
	read_at(19,12,"up")
	seek(27,12)
	await photo("bridge")
	seek(39,12)
	seek(43,9)
	await photo("outer")
	pass_at(43,9,U,200,22,16)
	pass_at(7,6,U,201,27,10)
	read_at(50,23,"up")
	hop(53,24,R)
	pass_at(56,28,D,199,43,15)
	pass_at(43,15,U,201,56,28)
	pass_at(56,10,U,202,42,5)
	read_at(59,15,"down")
	pass_at(60,14,R,"icirrus",11,48)
	resume()
	if not issues.is_empty():return
	await trailhead()
	read_at(32,52,"up")
	sample(40,49)
	pass_at(33,53,D,200,36,51)
	read_at(37,52,"right")
	pass_at(49,48,U,199,48,50)
	seek(44,50)
	pass_at(48,50,D,200,49,48)
	pass_at(54,36,L,199,54,38)
	read_at(48,17,"right")
	# The old middle galleries form the long return to the east slope.
	pass_at(48,18,R,200,35,4)
	pass_at(48,17,D,201,59,41)
	pass_at(47,53,L,199,45,42)
	pass_at(18,42,L,201,28,59)
	pass_at(25,42,R,199,15,25)
	pass_at(33,20,U,201,21,28)
	pass_at(21,28,D,199,33,20)
	pass_at(22,16,U,201,7,28)
	pass_at(7,6,U,202,24,11)
	pass_at(7,25,D,199,23,22)
	pass_at(23,22,U,202,7,25)
	pass_at(24,11,D,201,7,6)
	pass_at(7,28,D,199,22,16)
	pass_at(15,25,L,201,25,42)
	read_at(24,43,"down")
	pass_at(28,59,R,199,18,42)
	pass_at(45,42,R,201,47,53)
	pass_at(59,41,U,200,48,17)
	pass_at(35,4,L,199,48,18)
	seek(47,23)
	seek(47,27)
	await photo("east")
	pass_at(43,33,R,202,50,48)
	sample(58,48)
	pass_at(50,48,L,199,43,33)
	hop(47,25,L)
	seek(32,33)
	await photo("bottom")
	pass_at(21,31,U,204,3,9)
	read_at(4,3,"up")
	if not issues.is_empty():return
	game.save_data.party[0].hp=1
	action_from(3,7)
	press("和伙伴休息","要在矿工")
	if game.save_data.party[0].hp<=1:report("rest failed")
	game._close_all_dialogs()
	await photo("warmth")
	pass_at(3,9,D,199,21,31)
	read_at(26,37,"up")
	pass_at(25,37,U,202,4,60)
	pass_at(21,50,U,203,7,25)
	read_at(11,12,"right")
	await photo("ice")
	region_candy(133,133,"EVERSTONE")
	region_candy(133,471)
	resume()
	if late:await seal()
	pass_at(7,25,D,202,21,50)
	pass_at(4,60,D,199,25,37)
	pass_at(40,23,U,202,50,28)
	pass_at(60,14,R,"icirrus",11,48)
	resume()
	if not issues.is_empty():return
	load_walk(zone(155),Vector2i(19,56))
	read_at(22,51,"up")
	await photo("moss")
	region_candy(133,470)
	load_walk(zone(195),Vector2i(7,59))
	region_candy(82,462)
	region_candy(299,476)
	peaks+=1

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await long_path(false)
	if issues.is_empty():await long_path(true)
	Save.clear_test_slot()
	if peaks!=2 or pockets!=4 or candies!=12 or pushes!=23 or snow_steps!=30:report("incomplete")
	print("UNOVA QUARRY ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" crossings=",peaks*2," pockets=",pockets," growth=",candies," pushes=",pushes," thaw=",snow_steps," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
