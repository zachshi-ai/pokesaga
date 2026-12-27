extends "res://tools/test_unova_districts.gd"
## A horizontal deck and a vertical street share ten cells. Try every
## entry direction, stop on the arch and save on both levels in both eras.
var blocked:=0
var resumes:=0

func stride(direction: Vector2i, count: int) -> void:
	for i in count:
		var dest:Vector2i=world.player_pos+direction
		if not world.step(direction):
			report("blocked before "+str(dest))
			return
		world.tick_walk(1.)
		if world.player_pos!=dest or world.walking:report("missed "+str(dest))
		steps+=1

func wall(direction: Vector2i) -> void:
	var origin:Vector2i=world.player_pos
	if world.step(direction) or world.walking or world.player_pos!=origin:report("fell off at "+str(origin))
	else:blocked+=1

func check_level(layer: int) -> void:
	var pos:Vector2i=world.player_pos
	if world.elevation_at(pos)!=15 or world.last_elevation!=layer or world.below_deck()!=(layer==2):
		report("lost layer at "+str(pos))
	var rise:int=0 if layer==2 else 32
	if world._player_sprite.position.y!=pos.y*16-rise or world._player_shadow.position.y!=pos.y*16+14-rise:
		report("feet/shadow "+str(world._player_sprite.position))

func resume_here(layer: int) -> void:
	if not issues.is_empty():return
	var pos:Vector2i=world.player_pos
	check_level(layer)
	if not game._manual_save():report("save")
	world.last_elevation=0
	game._restore_from_save()
	if world.player_pos!=pos or world.map_data.id!=current or db.unova_era!=era:report("bad resume")
	check_level(layer)
	resumes+=1

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,
		"u2_started":late,"u2_champion":late},true)
	db.set_unova_era(era)
	current="unova_lacunosa"
	world.taken=game._flags()
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(14,17))
	world.finish_walk()
	check_level(4)
	for y in [17,18]:
		if not issues.is_empty():return
		world.warp_to(Vector2i(7,y))
		world.running=y==18
		stride(Vector2i.RIGHT,7)
		resume_here(4)
		var field=world._tile_nodes[0]
		if field.bridge.texture.get_size()!=Vector2(80,98) or field.vaulted_floor.texture.get_size()!=Vector2(80,98):
			report("unexpected deck or passage")
		await field_view(era+"-top-"+str(y))
		for x in range(14,17):
			wall(Vector2i.UP if y==17 else Vector2i.DOWN)
			stride(Vector2i.RIGHT,1)
		stride(Vector2i.RIGHT,8)
		stride(Vector2i.LEFT,9)
		for x in range(16,11,-1):
			check_level(4)
			wall(Vector2i.UP if y==17 else Vector2i.DOWN)
			stride(Vector2i.LEFT,1)
		stride(Vector2i.LEFT,4)
	for x in range(12,17):
		if not issues.is_empty():return
		world.warp_to(Vector2i(x,21))
		world.running=x%2==0
		if x==14:await field_view(era+"-arch")
		stride(Vector2i.UP,4)
		if x==14:
			resume_here(2)
			await field_view(era+"-under")
		if x in [12,16]:wall(Vector2i.LEFT if x==12 else Vector2i.RIGHT)
		stride(Vector2i.UP,5)
		stride(Vector2i.DOWN,6)
		check_level(2)
		if x in [12,16]:wall(Vector2i.LEFT if x==12 else Vector2i.RIGHT)
		stride(Vector2i.DOWN,3)
	seek(25,25)
	seek(7,17)
	seek(12,10)
	seek(17,10)
	seek(14,26)
	await field_view(era+"-cobbles")

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	world=game.world
	await tour("bw")
	if issues.is_empty():await tour("b2")
	Save.clear_test_slot()
	if blocked!=40 or resumes!=6:report("incomplete circuit")
	print("UNOVA VIADUCT ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" blocked=",blocked," saves=",resumes)
	quit(0 if issues.is_empty() else 1)
