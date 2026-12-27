extends "res://tools/test_unova_twins.gd"
## Two trips across the same river. First by foot, then along the full
## length of the channel with a disembarkation on the lodge island.
var trees:=0

func cut_from(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	var at:Vector2i=world.player_pos+d
	if world.object_at(at).get("kind")!="cut" or world.can_step(d):report("no thicket "+str(at));return
	act(DIR[d])
	if not world.can_step(d):report("did not cut at "+str(at));return
	trees+=1

func timber_path()->void:
	load_walk("humilau",Vector2i(0,13))
	arrival(L,"22",63,13,false)
	read_at(56,12,"up")
	person(34,10,"u2_mchn")
	seek(34,11)
	progress("u2_mchn")
	read_at(32,11,"down")
	seek(21,11)
	seek(20,20)
	hop(13,26,R)
	seek(38,18)
	roll(42,23,R,2)
	seek(42,25)
	seek(32,29,true)
	seek(42,25,true)
	hop(29,19,D)
	hop(33,23,R)
	seek(6,8)
	leave(L,zone(231),61,12)
	leave(R,"22",6,8)
	seek(63,14)
	arrival(R,"humilau",0,14,false)

func swim(to:Vector2i)->void:
	if not issues.is_empty():return
	if not world.surfing:report("no surf at "+str(world.player_pos));return
	var mask:=road()
	mask.fill(0)
	# While riding under a span, arrival on top of it is not a shortcut.
	if not go(to,mask,true):return
	if not world.surfing or world.player_pos!=to:report("surf interrupted "+str(to))

func cataracts()->void:
	if not issues.is_empty():return
	game._flags().u2_ship_ice=true
	game._flags().u2_ghetsis=true
	game._flags().us_b2_lakes=true
	load_walk(zone(231),Vector2i(2,22))
	leave(L,"23",119,74)
	pass_at(118,68,U,476,5,8)
	read_at(2,4,"up")
	read_at(8,5,"up")
	read_at(6,6,"up")
	seek(5,8)
	leave(D,"23",118,68)
	read_at(115,69,"up")
	cut_from(113,79,D)
	take_loot(111,82)
	seek(108,78,true)
	for point in [Vector2i(109,70),Vector2i(115,49),Vector2i(108,34),Vector2i(106,23)]:
		swim(point)
		cross(point.x,point.y,true)
	swim(Vector2i(119,20))
	seek(120,20,true)
	pass_at(123,20,U,477,5,8)
	read_at(9,6,"up")
	seek(5,8)
	leave(D,"23",123,20)
	resume()
	seek(113,20,true)
	read_at(111,19,"left")
	cross(105,23,false)
	cross(108,34,false)
	cross(115,49,false)
	seek(117,69)
	cross(108,70,false)
	cut_from(102,59,L)
	hop(100,51,R)
	cross(115,49,false)
	seek(118,30)
	cross(105,23,false)
	take_loot(123,14)
	read_at(78,13,"up")
	pass_at(75,6,U,573,79,57)
	leave(D,"23",75,6)

func quarry()->void:
	cut_from(62,12,L)
	read_at(46,18,"up")
	roll(43,18,D,1)
	if not seek(15,21,true):return
	seek(27,27,true)
	roll(33,29,R,2)
	take_loot(36,31)
	roll(36,19,D,1,false)
	roll(37,21,L,2)
	roll(44,24,L,2,false)
	roll(41,25,U,2)
	roll(45,31,R,8)
	roll(31,24,R,12,false)
	roll(44,23,D,4)
	cut_from(49,11,U)
	take_loot(41,0)
	cut_from(33,12,L)
	cut_from(11,12,L)
	hop(14,19,D)
	pass_at(119,74,R,231,2,22)
	resume()

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70]),load("res://core/party.gd").make(503,69,[15,33])]
	world=game.world
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_shadow":true,
		"u2_hm_3":true,"u2_surf":true,"u2_hm_4":true,"u2_hm_1":true},true)
	for i in range(1,9):game._flags()["u2_badge_"+str(i)]=true
	timber_path()
	cataracts()
	quarry()
	Save.clear_test_slot()
	if actors!=1 or solutions!=7 or drops!=5 or trees!=6 or crossings!=4:report("incomplete field trip")
	print("UNOVA FOOTHILLS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" actors=",actors," ledges=",drops," stones=",rock_moves," solved=",solutions,
		" cuts=",trees," decks=",decks," tunnels=",crossings," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
