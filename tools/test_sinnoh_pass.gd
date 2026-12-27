extends "res://tools/test_stark_summit.gd"
## Every physical crossing is walked on both levels. The second part of
## the test starts outside the cave, with the player's eight local badges.
var crossed:=0
var resumed:=0
var sealed:=0
var waterfalls:=0

func inspect_art(lower:bool,p:Vector2i)->void:
	if world.player_pos!=p or world.below_deck()!=lower or world.open_arch().has_area()!=lower:
		report("render at "+str(world.player_pos)+" layer "+str(world.last_elevation)+" expected lower "+str(lower))

func piers()->void:
	load_start("victory",15,77)
	crossings()

func crossings()->void:
	var arches:Array=world.overpass.arches
	for arch in arches:
		for under in [true,false]:
			if not issues.is_empty():return
			var area:=Rect2i(arch[0],arch[2],int(arch[1])-int(arch[0])+1,int(arch[3])-int(arch[2])+1)
			var across:bool=bool(arch[4])==under
			var step:Vector2i=R if across else D
			var side:Vector2i=D if across else R
			var span:int=area.size.x if across else area.size.y
			var width:int=area.size.y if across else area.size.x
			var walked:=0
			for i in width:
				var start:=area.position-step+side*i
				var end:=start+step*(span+1)
				if world.is_blocked(start) or world.is_blocked(end):continue
				world.warp_to(start)
				world.finish_walk()
				for j in range(1,span+2):
					if not world.step(step):report("cannot cross "+str(start)+" going "+str(step));return
					world.tick_walk(1.)
					steps+=1
					if j>span:break
					inspect_art(under,start+step*j)
					if j==1 and walked==0:
						if not game._persist():report("save under span failed")
						game._restore_from_save()
						game._close_all_dialogs()
						world.finish_walk()
						inspect_art(under,start+step*j)
						resumed+=1
					for s in [-side,side]:
						if not area.has_point(world.player_pos+s):
							if world.can_step(s) or world.step(s):report("walked off bridge at "+str(world.player_pos));return
							sealed+=1
				if world.player_pos!=end:report("wrong exit")
				walked+=1
			if walked==0:report("closed crossing "+str(area))
			crossed+=1

func approach()->void:
	load_start("league",19,53)
	crossing(U,"victory",15,78)
	seek(18,64)
	rock(D,18,69)
	take(8,61,L,"TM41")
	seek(18,69)
	rock(U,18,64)
	take(29,46,L,"MAX_REPEL")
	seek(36,48)
	rock(D,36,53)
	take(10,27,U,"NUGGET",true)
	leave(4,37,L,"victory_road_2f",20,16)

func race()->void:
	if not seek(16,14):return
	ride(U,false)
	world.bike=false
	jump(D,16,14)
	ride(U,true)
	seek(13,10)
	ride(L,false)
	world.bike=false
	take(5,5,L,"MAX_ELIXIR")
	seek(4,6)
	jump(D,4,8)
	smash(8,10,R)
	seek(4,17)
	jump(R,6,17)
	press_rock(8,16,R)
	seek(14,17)
	jump(R,16,17)
	smash(16,16,L)
	seek(16,14)
	ride(U,true)
	seek(13,10)
	ride(L,true)
	world.bike=false
	seek(4,17)
	jump(R,6,17)
	seek(14,17)
	jump(R,16,17)

func recovery()->void:
	press_rock(6,31,D)
	press_rock(6,32,L)
	for x in range(5,8):press_rock(x,33,R)
	reload_at(8,33,Vector2i(9,33))
	if not issues.is_empty():return
	var count:int=game._bag_count(Side.item_name("RARE_CANDY"))
	for title in ["继续尝试","复位巨石"]:
		world.facing="right"
		game._on_action()
		var clicked:=false
		if game.menu_layer.get_child_count()>0:
			for b in game.menu_layer.get_child(-1).find_children("*","Button",true,false):
				if b.text.contains(title):
					b.pressed.emit()
					clicked=true
					break
		if not clicked:report("missing recovery "+title);return
		if title=="继续尝试" and world.player_pos!=Vector2i(8,33):report("moved on cancel")
	if world.player_pos!=Vector2i(8,16) or world.object_at(Vector2i(6,32)).get("kind")!="boulder":report("lost push origin "+str(world.player_pos))
	if Save.load_game().has("sinnoh_pushes") or game._bag_count(Side.item_name("RARE_CANDY"))!=count:report("lost item or kept moves")
	seek(14,17)
	jump(R,16,17)
	press_rock(17,27,D)
	press_rock(17,28,L)
	press_rock(16,28,D)

func quarry()->void:
	smash(16,18,D)
	smash(17,18,D)
	seek(15,21)
	ride(L,true)
	world.bike=false
	take(12,23,L,"RARE_CANDY",true)
	seek(13,20)
	jump(R,15,20)
	press_rock(17,27,D)
	press_rock(17,28,L)
	press_rock(16,28,D)
	recovery()
	press_rock(5,31,D)
	smash(4,34,R)
	press_rock(5,34,U)
	smash(9,35,D)
	press_rock(22,37,R)
	leave(23,26,R,"victory",7,47)
	leave(7,47,L,"victory_road_2f",23,26)
	press_rock(23,36,D)
	press_rock(41,35,U)
	take(44,34,R,"FULL_RESTORE",true)
	seek(35,32)
	ride(U,true)
	seek(35,26)
	ride(U,false)
	world.bike=false
	take(34,23,U,"FULL_RESTORE")
	seek(35,24)
	jump(D,35,26)
	seek(46,18)
	ride(U,true)
	world.bike=false
	take(43,13,U,"TM71")
	seek(46,16)
	jump(D,46,18)
	seek(35,30)
	jump(D,35,32)
	leave(23,26,R,"victory",7,47)
	seek(22,48)
	rock(D,22,53)
	take(36,42,U,"ULTRA_BALL",true)
	leave(42,41,R,"victory_road_b1f",4,39)


func crest(x:int)->void:
	if not seek(x,11,true):return
	world.facing="up"
	if world.can_step(U) or world.step(U):report("walked against the falls")
	for allowed in [false,true]:
		game._flags().s_badge_8=allowed
		if not game._use_waterfall():report("could not climb "+str(world.player_pos))
		game._close_all_dialogs()
		if world.player_pos!=Vector2i(x,9 if allowed else 11) or not world.surfing:report("wrong crest")
	waterfalls+=1

func depths()->void:
	seek(25,35,true)
	take(25,35,L,"HEART_SCALE",true)
	take(34,39,R,"CALCIUM")
	seek(6,46,true)
	leave(6,46,L,"victory",44,48)
	take(43,48,L,"RARE_CANDY")
	leave(44,48,R,"victory_road_b1f",6,46)
	seek(32,16,true)
	take(32,16,R,"ULTRA_BALL")
	crest(25)
	if not seek(13,9,true):return
	for i in 2:
		if not world.step(D):report("downstream")
		world.tick_walk(1.)
	seek(12,18,true)
	take(12,18,R,"TM59")
	crest(13)
	seek(4,24,true)
	take(4,24,R,"MAX_ELIXIR",true)
	leave(3,22,L,"victory",41,24)
	take(14,38,L,"RAZOR_CLAW")
	seek(22,38)
	rock(U,22,33)
	take(21,32,L,"MAX_REVIVE",true)
	leave(4,25,L,"victory_road_2f",20,4)
	press_rock(19,3,L)
	press_rock(19,5,L)
	press_rock(18,5,U)
	take(17,4,L,"TM79")
	leave(20,4,R,"victory",4,25)
	seek(22,33)
	rock(D,22,38)
	take(44,35,D,"ZINC")
	if not seek(45,34):return
	for flag in ["s_national_dex","s_champion",""]:
		game._flags().s_champion=flag=="s_champion"
		game._flags().s_national_dex=flag=="s_national_dex"
		world.refresh_story_actors(game._flags())
		actor(45,33,"LOCALID_COLLECTOR")
		if world.can_step(U) or Side.gate(game,{"map":"sinnoh_victory_road_1f_room_1"})=="":report("early east access")
	seek(38,37)
	rock(U,38,32)
	leave(34,5,L,"league",21,38)

func companion(x:int,with_me:bool)->void:
	if not seek(x,58):return
	if not Side.step(game):report("partner event "+str(world.player_pos))
	game._close_all_dialogs()
	if Side.crossing_on_foot(game)!=with_me:report("wrong group at "+str(x))
	if game._party_can_move("SURF")==with_me:report("surf allowed in group")
	actor(7,58,"" if with_me else "LOCALID_MARLEY")

func east()->void:
	if not issues.is_empty():return
	game._flags().s_champion=true
	game._flags().s_national_dex=true
	crossing(R,"victory",34,5)
	seek(38,32)
	rock(D,38,37)
	actor(45,33)
	leave(45,33,R,"victory_road_1f_room_1",5,20)
	leave(21,10,R,"victory_road_1f_room_2",3,58)
	companion(5,true)
	companion(4,false)
	leave(3,58,L,"victory_road_1f_room_1",21,10)
	leave(21,10,R,"victory_road_1f_room_2",3,58)
	companion(5,true)
	press_rock(6,52,U)
	press_rock(6,51,U)
	for y in [31,28,25]:press_rock(8,y,L)
	press_rock(8,10,U)
	press_rock(8,9,U)
	press_rock(7,7,R)
	press_rock(8,6,U)
	press_rock(8,5,U)
	take(14,3,D,"DUSK_STONE")
	companion(4,false)
	leave(3,58,L,"victory_road_1f_room_1",21,10)
	leave(21,10,R,"victory_road_1f_room_2",3,58)
	companion(5,true)
	press_rock(6,52,U)
	press_rock(6,51,U)
	for y in [31,28,25]:press_rock(6,y,R)
	for y in [10,9,8]:press_rock(8,y,U)
	press_rock(9,7,R)
	press_rock(10,7,R)
	take(14,8,U,"FULL_RESTORE")
	press_rock(20,11,R)
	press_rock(21,11,R)
	take(22,11,U,"HEART_SCALE",true)
	take(31,20,L,"ULTRA_BALL",true)
	take(40,40,D,"RARE_CANDY",true)
	await preload("walk_photo.gd").save(self,"rocks")
	if not seek(53,19):return
	if not Side.step(game):report("no farewell")
	game._close_all_dialogs()
	if not game._flags().get("s_marley_done",false) or not game._party_can_move("SURF"):report("still travelling together")
	take(50,16,U,"HP_UP",true)
	take(44,10,U,"NUGGET")
	leave(56,13,R,"victory_road_1f_room_3",12,16)
	leave(29,16,R,"224",14,80)
	if not seek(43,14):return
	actor(43,13)
	actor(45,12)
	game._flags().s_letter=true
	world.refresh_story_actors(game._flags())
	actor(43,13,"LOCALID_MARLEY")
	actor(45,12,"LOCALID_PROF_OAK")
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("no message")
	game._close_all_dialogs()
	seek(45,13)
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	actor(43,13)
	actor(45,12)
	leave(14,80,L,"victory_road_1f_room_3",29,16)
	leave(12,16,L,"victory_road_1f_room_2",56,13)
	actor(7,58)
	seek(23,46,true)
	await preload("walk_photo.gd").save(self,"lagoon")
	take(23,46,R,"ULTRA_BALL",true)
	seek(27,59,true)
	await preload("walk_photo.gd").save(self,"pool")
	take(27,59,D,"LEFTOVERS")
	seek(5,58,true)
	await preload("walk_photo.gd").save(self,"pools-inlet")
	leave(3,58,L,"victory_road_1f_room_1",21,10)
	leave(5,20,L,"victory",45,34)
	seek(38,37)
	rock(U,38,32)
	leave(34,5,L,"league",21,38)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	piers()
	approach()
	race()
	quarry()
	depths()
	await east()
	if finds!=28 or crossed!=26 or waterfalls!=2:report("incomplete")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("PASS GALLERIES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," arches=",crossed," saves=",resumed,
		" rails=",sealed," ramps=",pads," pushes=",shoves," items=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
