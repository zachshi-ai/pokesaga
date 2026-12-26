extends "res://tools/test_unova_foothills.gd"
## One walk from the town, through both shore cottages, back through the
## checkpoint, then one uninterrupted swim through the same three bridges.
var seams:=0

func beachcomber(period:String)->void:
	era=period
	var late:=era=="b2"
	var gen:="u2_" if late else "u1_"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":late,
		"u2_shadow":late,"u2_ship_ice":late,"u2_ghetsis":late,"u2_champion":late},true)
	for id in ["hm_1","surf","hm_3","hm_4"]:
		game._flags()[gen+id]=true
	for i in range(1,9):game._flags()[gen+"badge_"+str(i)]=true
	if late:
		game._flags().u2_flight=true
		load_walk(zone(240),Vector2i(5,48))
		for y in range(15,32):
			if not seek(0,y):return
			locked(L)
		game._flags().u2_undella=true
	load_walk("lacunosa",Vector2i(31,17))
	arrival(R,"13",32,17,false)
	read_at(40,17,"down")
	# The rock above the fork is a return shortcut from the far side.
	if late:
		cut_from(42,34,D)
	else:
		cut_from(40,25,D)
		hop(43,30,R)
	pass_at(4,48,U,371,5,8)
	read_at(7,3,"up")
	seek(6,8)
	leave(D,"13",4,48)
	cross(44,54,false)
	cross(47,66,false)
	take_loot(48,72)
	seek(44,50)
	cross(56,66,false)
	pass_at(37,75,U,373,5,8)
	read_at(7,3,"up")
	seek(7,8)
	leave(D,"13",37,75)
	roll(48,95,U,2)
	seek(48,91)
	read_at(60,100,"down")
	cut_from(59,109,D)
	take_loot(63,117)
	hop(109,112,D)
	pass_at(112,126,D,372,4,2)
	pass_at(6,13,D,"undella",48,8)
	leave(U,zone(372),4,13)
	pass_at(5,2,U,"13",112,126)
	if late:
		for y in range(111,128):
			if not seek(127,y):return
			arrival(R,zone(240),0,y-96,false)
			if not seek(5,48):return
			if y==119:resume()
			if not seek(0,y-96):return
			arrival(L,"13",127,y,false)
			seams+=1
	seek(87,97)
	seek(86,94,true)
	for at in [Vector2i(61,67),Vector2i(56,66),Vector2i(52,66),Vector2i(47,66),
			Vector2i(43,66),Vector2i(37,60),Vector2i(49,54),Vector2i(44,54),Vector2i(18,57)]:
		swim(at)
		if at.x in [56,47,44]:cross(at.x,at.y,true)
	seek(16,56,true)
	if world.surfing:report("still riding on sand")
	seek(32,17)
	arrival(L,"lacunosa",31,17,false)
	if not issues.is_empty():return
	# Approach the pit from Giant Chasm and reopen the direct connection.
	load_walk("giant",Vector2i(15,31))
	arrival(D,"13",47,0,false)
	roll(49,15,L,1)
	seek(32,18)
	arrival(L,"lacunosa",31,18,false)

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
	beachcomber("bw")
	if issues.is_empty():beachcomber("b2")
	Save.clear_test_slot()
	if decks!=6 or crossings!=6 or solutions!=4 or drops!=3 or trees!=4 or seams!=17:report("incomplete coast")
	print("UNOVA HEADLANDS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" joints=",seams," ledges=",drops," pushes=",rock_moves," solved=",solutions,
		" cuts=",trees," decks=",decks," channels=",crossings," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
