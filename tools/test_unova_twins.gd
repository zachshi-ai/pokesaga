extends "res://tools/test_unova_ascent.gd"
## Cross both halls, all six valley stairs and both sides of each deck.
## Walk to the League, back down to Route 23, then return as champion.
var solutions:=0
var valleys:={}

func roll(x:int,y:int,dir:Vector2i,count:int,seal:=true)->void:
	if not seek(x,y):return
	for i in count:
		if world.object_at(world.player_pos+dir).get("kind")!="boulder":report("lost boulder "+str(world.player_pos+dir));return
		act(DIR[dir])
		if not world.step(dir):report("push failed "+str(world.player_pos));return
		world.tick_walk(1.)
		steps+=1
		rock_moves+=1
	if not seal:return
	if not world.hole_filled(world.player_pos+dir):report("unfilled pit");return
	solutions+=1
	resume()

func junction()->void:
	load_walk("23",Vector2i(75,6))
	leave(U,zone(573),79,57)
	read_at(81,54,"up")
	person(80,47,"u2_waterfall")
	seek(57,49)
	await preload("walk_photo.gd").save(self,"spans")
	seek(31,32)
	await preload("walk_photo.gd").save(self,"checkers")
	read_at(32,18,"up")
	await preload("walk_photo.gd").save(self,"gates")
	for x in [28,36]:
		seek(x,16)
		locked(U)
	pass_at(43,17,U,602,6,18)
	resume()
	leave(D,zone(573),43,17)
	if not seek(79,47):return
	await preload("walk_photo.gd").save(self,"crest")
	progress("u2_waterfall")
	game._flags().u2_hm_5=true
	game._flags().u2_badge_3=false
	for x in [28,36]:
		seek(x,16)
		locked(U)
	game._flags().u2_badge_3=true

func torrent(x:int)->void:
	if not issues.is_empty():return
	seek(x,21,true)
	await preload("walk_photo.gd").save(self,"river"+str(x))
	cross(x,21,true)
	cascade(35,16,10)
	if not issues.is_empty():return
	game.save_data.party[0].moves=[33,57,70,127]
	resume()
	if valleys.is_empty():take_loot(41,11)
	elif world.object_at(Vector2i(41,11)).has("unova_item"):report("duplicate treasure")
	seek(35,10,true)
	await preload("walk_photo.gd").save(self,"cascade"+str(x))
	downstream(16)
	valleys[current]=true

func high_path()->void:
	if not issues.is_empty():return
	if not world.hole_filled(Vector2i(31,7)):
		roll(31,10,U,2)
	pass_at(30,2,U,591,13,29)
	seek(15,21)
	seek(21,19,true)
	await preload("walk_photo.gd").save(self,"echo")
	resume()
	seek(24,6,true)
	pass_at(24,6,D,592,29,22)
	read_at(28,10,"up")
	await preload("walk_photo.gd").save(self,"peak")
	pass_at(44,19,U,593,28,11)
	if not seek(16,16):return
	await preload("walk_photo.gd").save(self,"jump")
	hop(16,16,L)
	if world.player_pos!=Vector2i(14,16) or world.can_step(R):
		report("broken span allows a reverse jump");return
	await preload("walk_photo.gd").save(self,"landing")
	pass_at(12,20,D,592,26,32)
	read_at(34,35,"up")
	if not seek(35,32):return
	if not game._flags().get("u2_champion",false):
		locked(U)
	else:
		leave(U,zone(596),4,22)
		seek(19,7)
		await preload("walk_photo.gd").save(self,"old-pass")
		pass_at(28,6,R,273,8,13)
		leave(L,zone(596),28,6)
		pass_at(4,22,D,592,35,32)
	pass_at(26,32,U,593,12,20)
	pass_at(28,11,D,592,44,19)
	pass_at(16,48,U,590,5,5)
	if not world.hole_filled(Vector2i(27,8)):
		roll(24,8,R,2)
	pass_at(5,5,D,592,16,48)
	pass_at(53,48,U,590,56,5)
	leave(D,zone(592),53,48)
	pass_at(33,2,U,228,22,12)
	if not game._flags().get("u2_rival_road",false):
		person(14,7,"u2_rival_road")
		seek(9,9)
		locked(D)
		seek(15,7)
		progress("u2_rival_road")
	pass_at(9,9,D,VICTORY,36,6)
	pass_at(30,6,U,"league",28,57)
	resume()
	leave(D,VICTORY,30,6)
	pass_at(36,6,U,228,9,9)
	pass_at(22,12,D,592,33,2)
	pass_at(29,22,U,591,24,6)
	pass_at(13,29,D,590,30,2)

func west_hall()->void:
	pass_at(28,16,U,587,50,60)
	leave(D,zone(573),28,16)
	leave(U,zone(587),50,60)
	roll(53,23,U,3)
	pass_at(34,8,U,589,81,26)
	read_at(84,25,"up")
	cross(81,21,false)
	seek(81,19)
	seek(81,24)
	seek(75,21,true)
	await torrent(81)
	seek(30,16,true)
	pass_at(31,8,U,590,30,26)
	leave(D,zone(589),31,8)
	seek(65,25,true)
	pass_at(65,26,D,587,23,6)
	seek(23,11)
	seek(26,36,true)
	cross(27,39,true)
	take_loot(13,59)
	seek(25,36,true)
	cross(27,39,false)
	await preload("walk_photo.gd").save(self,"cross-"+current)
	seek(23,11,true)
	pass_at(23,6,U,589,65,26)
	seek(81,24,true)
	pass_at(57,9,U,590,57,26)
	await high_path()
	pass_at(6,26,D,589,7,8)
	seek(7,23,true)
	pass_at(7,27,D,588,10,4)
	read_at(16,22,"up")
	await preload("walk_photo.gd").save(self,"pair")
	pass_at(17,23,D,587,7,17)
	roll(12,36,R,4,false)
	roll(17,35,D,1)
	cross(27,39,false)
	await preload("walk_photo.gd").save(self,"cross-"+current)
	seek(23,11,true)
	pass_at(23,6,U,589,65,26)
	seek(81,24,true)
	pass_at(81,26,D,587,34,8)
	hop(36,28,D)
	seek(23,11,true)
	pass_at(23,6,U,589,65,26)
	seek(81,24,true)
	pass_at(81,26,D,587,34,8)
	pass_at(50,60,D,573,28,16)
	pass_at(79,57,D,"23",75,6)


func east_hall()->void:
	if not issues.is_empty():return
	game._flags().u2_champion=true
	leave(U,zone(573),79,57)
	hop(51,21,L)
	pass_at(36,16,U,594,50,60)
	leave(D,zone(573),36,16)
	leave(U,zone(594),50,60)
	cross(27,39,false)
	await preload("walk_photo.gd").save(self,"cross-"+current)
	roll(20,40,L,1,false)
	roll(18,41,U,2)
	pass_at(7,17,U,588,21,23)
	pass_at(14,4,U,595,7,27)
	read_at(9,25,"up")
	cross(7,21,false)
	seek(7,18)
	seek(5,25)
	seek(10,21,true)
	await torrent(7)
	seek(30,16,true)
	pass_at(31,8,U,590,27,26)
	leave(D,zone(595),31,8)
	seek(7,18,true)
	pass_at(7,8,U,590,9,26)
	await high_path()
	pass_at(54,26,D,595,57,9)
	seek(65,25,true)
	pass_at(65,26,D,594,23,6)
	seek(23,11)
	cross(27,39,true)
	seek(13,59,true)
	if world.object_at(Vector2i(13,59)).has("unova_item"):report("duplicate cellar pickup")
	seek(23,11,true)
	pass_at(23,6,U,595,65,26)
	seek(81,24,true)
	pass_at(81,26,D,594,34,8)
	roll(50,16,U,2,false)
	roll(49,13,R,3,false)
	roll(53,12,D,5)
	hop(36,28,D)
	pass_at(50,60,D,573,36,16)
	pass_at(79,57,D,"23",75,6)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,75,[33,57,70,127])]
	world=game.world
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_ghetsis":true,
		"u2_hm_3":true,"u2_surf":true,"u2_hm_4":true},true)
	for i in range(1,9):game._flags()["u2_badge_"+str(i)]=true
	await junction()
	await west_hall()
	await east_hall()
	Save.clear_test_slot()
	if gates!=6 or solutions!=6 or valleys.size()!=2 or actors!=2 or drops!=5 or climbs!=2:report("short expedition")
	print("UNOVA TWINS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" gates=",gates," actors=",actors," signs=",signs," jumps=",drops," stones=",rock_moves,
		" solved=",solutions," decks=",decks," channels=",crossings," climbs=",climbs," saves=",restores)
	quit(0 if issues.is_empty() else 1)
