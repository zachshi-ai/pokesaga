extends "res://tools/test_unova_stations.gd"
## The only two initial positions are outside the maze. Walk every
## reachable wing, every sand fall, all 14 rewards and both shrine doors.
var pits:=0
var caches:=0
var chambers_seen:={}
var paths:=0

func transit(x:int,y:int,d:Vector2i,target,tx:int,ty:int)->void:
	if not issues.is_empty():return
	pass_at(x,y,d,target,tx,ty)
	if not issues.is_empty():return
	var z:=int(world.map_data.unova_zone_id)
	if z>=160 and z<=190:chambers_seen[current+era]=true

func cache_at(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	var item:Dictionary=world.object_at(world.player_pos+d)
	if item.get("kind","")!="unova_hidden":report("no buried find at "+str(world.player_pos+d));return
	act(DIR[d])
	if not game._flags().get(item.flag,false):report("buried find not claimed");return
	caches+=1

func chute(x:int,y:int,n:int,a:int,b:int)->void:
	if not seek(x,y+1):return
	var mouth:Dictionary=world.warp_at(Vector2i(x,y))
	if not str(mouth.get("source_warp","")).begins_with("quicksand"):report("no sand");return
	transit(x,y+1,U,n,a,b)
	if not issues.is_empty():return
	if world.object_at(world.player_pos).has("unova_item") or not world._npc_at(world.player_pos).is_empty():
		report("occupied landing");return
	pits+=1

func lobby(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_badge_3":true,"u1_ghetsis":late,
		"u2_started":late,"u2_starter":501 if late else 0,"u2_badge_5":late,"u2_champion":late},true)
	load_walk(zone(158),Vector2i(82,82))
	seek(82,75)
	await photo("rescue")
	seek(75,49)
	await photo("camp")
	seek(62,34)
	await photo("ruin")
	transit(61,30,U,"relic",24,23)
	read_at(23,21,"left")
	seek(16,17)
	await photo("spirals")
	for left in [true,false]:
		if left:
			chute(7,14,161,11,10)
			cache_at(11,10,L)
			if not late:take_loot(19,11)
		else:chute(16,15,161,15,11)
		transit(25,4,R,"relic",24,6)
		hop(24,9,D)
	if not late and not present(19,18,"bw_museum_fossil"):return
	transit(6,20,R,161,19,19)
	transit(19,19,L,"relic",6,20)
	transit(6,20,R,161,19,19)
	if late:
		take_loot(26,16)
		transit(19,19,L,"relic",6,20)
		transit(24,23,D,158,61,30)
	else:
		read_at(24,16,"left")
		chute(26,16,162,22,17)
		take_loot(16,20)
		take_loot(22,21)
		chute(16,13,163,27,9)
		resume()
		transit(14,5,R,162,9,7)
		hop(9,9,D)
		transit(12,7,R,161,20,4)
		transit(20,4,L,162,12,7)

func buried_palace()->void:
	for fall in [[19,25,25,26],[4,15,13,14],[13,20,21,19],[8,23,15,21]]:
		if not issues.is_empty():return
		chute(11,22,163,21,19)
		if fall[0]==19:
			take_loot(14,24)
			take_loot(3,23)
		chute(fall[0],fall[1],164,fall[2],fall[3])
		if fall[0]==8:break
		if fall[0]==19:
			cache_at(25,26,R)
			take_loot(21,14)
			await photo("fall")
		transit(11,6,R,163,11,5)
		if fall[0]==4:
			transit(11,5,L,164,11,6)
			transit(11,6,R,163,11,5)
		hop(12,5,R)
		transit(14,5,R,162,9,7)
		hop(9,9,D)
	chute(9,21,165,14,26)
	if not issues.is_empty():return
	# Lower court opens to both the player coming down the shaft and a
	# player returning from the shrine. The story cast moves on together.
	game._flags().u1_n_zekrom=true
	world.refresh_story_actors(game._flags())
	if not world.npcs.any(func(n):return n.get("role","")=="u1_castle_stone") or not world.npcs.any(func(n):return n.get("name","")=="魁奇思"):
		report("no audience");return
	seek(15,20)
	await photo("court")
	game._flags().merge({"u1_castle_stone":true,"u1_relic_exit":true,"u1_ghetsis":true,"us_bw_look":true},true)
	world.refresh_story_actors(game._flags())
	if world.npcs.any(func(n):return n.get("role","").begins_with("u1_castle_stone")):report("stale audience");return
	resume()
	read_at(20,18,"up")
	transit(22,18,U,166,25,23)
	seek(26,12)
	await photo("east-turn")
	transit(10,8,L,167,11,7)
	read_at(3,6,"up")
	seek(6,7)
	await photo("fork")


func gallery_path(stops:Array)->void:
	for z in stops:
		if not issues.is_empty():return
		var doors:=world.map_data.warps.filter(func(w):return w.to.map=="unova_"+zone(z)) as Array
		if doors.size()!=1:report("no turn toward "+str(z));return
		var w:Dictionary=doors[0]
		var at:=vec(w.at)
		var dir:=R if at.x==12 else L if at.x==0 else U if at.y==1 else D
		var to:=vec(w.to.at)
		transit(at.x-dir.x,at.y-dir.y,dir,z,to.x,to.y)
		paths+=1

func altar()->void:
	read_at(3,2,"up")
	gallery_path([182])
	if not present(16,4 if era=="bw" else 5,era+"_enc_637"):return
	seek(16,7)
	await photo("altar")
	resume()
	transit(16,26,D,181,6,2)

func old_tower()->void:
	gallery_path([177,170,178,176,181])
	await altar()
	gallery_path([175,180,169,174,170,177,167,171,172,173,168,179,169,179,168,183])
	if not issues.is_empty():return
	if not present(10,24,"bw_sage_ryoku"):return
	seek(10,25)
	await photo("sage")
	transit(9,8,U,184,13,25)
	read_at(11,21,"up")
	await photo("tower1")
	transit(9,19,R,185,16,19)
	read_at(13,21,"up")
	await photo("tower2")
	transit(9,19,R,186,16,19)
	read_at(13,21,"up")
	await photo("tower3")
	transit(9,19,R,187,18,14)
	read_at(15,16,"up")
	await photo("tower4")
	cache_at(14,18,U)
	transit(11,14,R,188,18,14)
	read_at(15,16,"up")
	await photo("tower5")
	transit(11,14,R,189,18,14)
	read_at(15,16,"up")
	await photo("tower6")
	transit(11,14,R,190,19,13)
	take_loot(17,9)
	hop(15,10,L)
	read_at(13,13,"right")
	transit(15,20,D,158,27,32)
	resume()

func breach()->void:
	if not issues.is_empty():return
	load_walk(zone(504),Vector2i(89,6))
	transit(89,5,U,180,5,14)
	read_at(3,6,"up")
	gallery_path([175,181])
	cache_at(6,8,U)
	await altar()
	gallery_path([176,178])
	take_loot(10,2)
	gallery_path([176,181,175,180])
	transit(5,14,D,504,89,5)
	resume()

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
	await lobby(false)
	if issues.is_empty():await buried_palace()
	if issues.is_empty():await old_tower()
	if issues.is_empty():await lobby(true)
	if issues.is_empty():await breach()
	Save.clear_test_slot()
	if pits!=15 or chambers_seen.size()!=39 or gathered+caches!=14:report("incomplete")
	print("UNOVA SUN ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions," rooms=",chambers_seen.size(),
		" halls=",paths," pits=",pits," jumps=",drops," treasure=",gathered," caches=",caches," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
