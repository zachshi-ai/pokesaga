extends "res://tools/test_unova_stations.gd"
## Manager and individual counters share the same records and daily limit.
var recruited:=0
var served:=0
var last_day:=0
var visited_lots:=0
var Activities

func look_at_stall(i:int)->void:
	var spot:=vec(world.map_data.avenue_lots[i])
	if not seek(spot.x,spot.y+1):return
	world.facing="up"
	game._on_action()

func via_manager()->void:
	if not present(12,38,"b2_avenue"):return
	action_from(12,39)

func check_signs()->void:
	if not issues.is_empty():return
	await process_frame
	await process_frame
	var art=world.find_child("UnovaMarks",true,false)
	if not art or art.phase!=int(game._flags().get("us_avenue_open",0)):report("shutter mismatch");return
	var rows:Array=world.npcs.filter(func(n):return n.has("avenue_lot"))
	if rows.size()!=game.save_data.get("unova_avenue",{}).size():report("missing shopkeeper");return
	for n in rows:
		var stall:=vec(world.map_data.avenue_lots[n.avenue_lot])
		if vec(n.at)!=stall+U or not world.is_desk(stall):report("misplaced staff");return
		visited_lots+=1

func market_tour()->void:
	Activities=load("res://core/unova_side_activities.gd")
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_starter":501,
		"u2_badge_3":true,"u2_colress_4":true},true)
	game.save_data.money=10000
	load_walk("4",Vector2i(45,11))
	leave(U,zone(490),11,77)
	game.toast.hide()
	game._refresh_hud()
	pass_at(11,70,L,491,7,12)
	read_at(6,3,"up")
	if not world.is_desk(Vector2i(6,5)) or world._npc_at(Vector2i(6,4)).get("name","")!="事务员":report("office counter")
	read_at(6,6,"up")
	await photo("office")
	pass_at(8,12,D,490,11,70)
	seek(15,59)
	await photo("vacant")
	look_at_stall(1)
	press("离开","市场 · 空铺面")
	await check_signs()
	if not game.save_data.get("unova_avenue",{}).is_empty():report("cancelled invitation");return
	for i in 8:
		if not issues.is_empty():return
		var label:String=Activities.SHOPS[i]
		if i%2==0:
			via_manager()
			press("邀请路人开店","加盟大道")
			press(label,"邀请哪位店主")
		else:
			look_at_stall(i)
			press("邀请店主入驻",label+" · 空铺面")
		game._close_all_dialogs()
		if not game.save_data.get("unova_avenue",{}).has(label):report("shop missing "+label);return
		recruited+=1
		if i==0 or i==7:
			# Simulate a legacy save without the derived signage flag.
			game._flags().erase("us_avenue_open")
			resume()
		await check_signs()
		if i==0 or i%2==1:
			seek(15,int(world.map_data.avenue_lots[i][1])+1)
			await photo("entry"+str(i))
		var balance:=int(game.save_data.money)
		if i==2:game.save_data.party[0].hp=6
		if i==7:game.save_data.unova_egg_steps=1000
		look_at_stall(i)
		press("使用",label+" ·")
		if i in [2,3,6]:
			var mon:Dictionary=game.save_data.party[0]
			press("%s  Lv.%d"%[mon.name,mon.level],"选择伙伴")
		game._close_all_dialogs()
		if int(game.save_data.money)!=balance-(0 if i==0 else 200) or game.save_data.unova_avenue[label].day!=Time.get_date_string_from_system():report("fee or receipt "+label);return
		if i==2 and game.save_data.party[0].hp!=game.save_data.party[0].max_hp:report("not healed");return
		if i==7 and game.save_data.unova_egg_steps!=500:report("egg progress");return
		served+=1
		if i==3:resume()
		via_manager()
		press(label,"加盟大道")
		if game._dialogs.is_empty() or int(game.save_data.money)!=balance-(0 if i==0 else 200):report("redeemed twice");return
		game._close_all_dialogs()
		last_day+=1
	seek(15,38)
	await photo("manager")
	pass_at(15,10,U,"nimbasa",45,62)
	pass_at(45,62,D,490,12,10)
	await check_signs()
	pass_at(14,77,D,"4",45,11)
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
	await market_tour()
	Save.clear_test_slot()
	if recruited!=8 or served!=8 or last_day!=8:report("incomplete")
	print("UNOVA AVENUE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" tenants=",recruited," services=",served," reuse_checks=",last_day," signage=",visited_lots," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
