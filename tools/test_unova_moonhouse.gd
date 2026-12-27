extends "res://tools/test_unova_stations.gd"
## Follow both cellar stairwells from the yard. Check the two balcony
## visits and the feather on the same save, then use the real bridge
## approach to check the item gate and cancellation.
var wings:=0
var guests_gone:=0

func glimpse(x:int,y:int,taken:bool)->void:
	if not issues.is_empty():return
	var girl:Dictionary=world._npc_at(Vector2i(x,y))
	if taken:
		if not girl.is_empty():report("repeated apparition")
		else:guests_gone+=1
		return
	if not girl.get("apparition",false):report("no guide "+str(girl).left(82));return
	read_at(x,y+1,"up")

func wing(x:int,y:int,room:int,parent:int,main:=false)->void:
	pass_at(x,y,U if y==14 else D,room,6,12)
	if not seek(7,8):return
	await photo("room"+str(room))
	read_at(7,10 if room==570 else 4,"up")
	if main and not game._flags().get("us_b2_lunar",false):
		for item in world.objects:
			if item.has("unova_item"):
				seek(item.at[0],item.at[1])
				act("up")
				if not game._flags().get(item.flag,false):report("missing item");return
				collected+=1
	resume()
	pass_at(8,12,D,parent,x,y)
	wings+=1

func bridge(taken:bool)->void:
	load_walk(zone(263),Vector2i(15,31))
	var key:String=load("res://core/unova_side.gd").item_name("LUNAR_WING")
	if not taken:
		if not world._npc_at(Vector2i(130,31)).is_empty():report("early encounter")
		return
	if not seek(130,32):return
	if not present(130,31,"b2_enc_488"):return
	await photo("moon")
	action_from(130,32)
	press("暂时离开","克雷色利亚")
	if game._bag_count(key)!=1:report("cancel consumed the wing")
	game._consume_item(key)
	action_from(130,32)
	if game._dialogs.is_empty():report("flag accepted without wing")
	game._close_all_dialogs()
	load("res://core/unova_side.gd").give(game,"LUNAR_WING",1)
	resume()

func mansion(taken:bool)->void:
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,
		"u2_starter":501,"u2_badge_6":true,"u2_flight":true},true)
	if not taken:await bridge(false)
	load_walk("reverse",Vector2i(0,18))
	seek(43,18)
	await photo("outside")
	pass_at(43,17,U,462,17,30)
	read_at(16,29,"left")
	seek(17,23)
	await photo("foyer")
	read_at(29,15,"up")
	read_at(7,15,"up")
	pass_at(7,20,L,510,2,15)
	read_at(15,9,"up")
	seek(11,10)
	await photo("west")
	pass_at(29,15,L,511,29,20)
	seek(18,27)
	await photo("second-moon")
	glimpse(21,16,taken)
	seek(23,18)
	await photo("balcony"+str(taken))
	await wing(23,19,570,511)
	await wing(13,19,569,511,true)
	pass_at(7,20,L,512,2,15)
	read_at(15,9,"up")
	seek(19,12)
	await photo("east")
	pass_at(29,15,L,514,29,20)
	seek(18,27)
	await photo("third-moon")
	seek(18,22)
	await photo("open")
	glimpse(18,16,taken)
	await wing(11,14,571,514)
	await wing(25,14,572,514,true)
	pass_at(18,13,U,513,6,12)
	read_at(4,4,"up")
	var key:String=load("res://core/unova_side.gd").item_name("LUNAR_WING")
	if not seek(7,6):return
	await photo("girl"+str(taken))
	if not taken:
		if not present(7,5,"b2_lunar"):return
		act("up")
		if not game._flags().get("us_b2_lunar",false):report("no gift")
		resume()
	glimpse(7,5,true)
	if game._bag_count(key)!=1:report("wrong wing count");return
	pass_at(6,12,D,514,18,13)
	glimpse(18,16,true)
	resume()
	pass_at(18,30,D,"reverse",43,17)
	if taken:await bridge(true)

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
	await mansion(false)
	if issues.is_empty():await mansion(true)
	Save.clear_test_slot()
	if wings!=8 or guests_gone!=6 or collected!=2:report("incomplete")
	print("UNOVA MOONHOUSE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" rooms=",wings," cleared=",guests_gone," loot=",collected," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
