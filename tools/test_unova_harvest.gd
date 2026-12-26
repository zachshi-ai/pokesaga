extends "res://tools/test_unova_stations.gd"
## Walk the fields from the waterfall approach. Check the actual
## catalogue control upstairs and outside after the era switch.
var households:=0
var converted:=0
var located:=0
var pins:=0


func locate(key:String)->void:
	if not issues.is_empty():return
	game._open_world_atlas(false)
	var ui=game.menu_layer.get_child(-1)
	if ui.get_script()!=load("res://scenes/world_atlas.gd"):report("no atlas");return
	ui._locate()
	if ui.region_id!="unova" or ui.place_id!="unova_"+key:
		report("atlas shows "+ui.place_id+" on "+current)
	else:located+=1
	ui._finish()

func verify_chart()->void:
	var area:Dictionary=db.travel_regions().unova
	for p in area.locations:
		if str(p.map).begins_with("unova_pass_"):continue
		var floor:Dictionary=db.load_unova_map(p.map,era)
		if floor.is_empty() or p.at!=floor.spawn:report("stale place "+p.map);return
		var x:=int(p.at[0])
		var y:=int(p.at[1])
		if floor.physics.collision[y][x]!=0 or floor.npcs.any(func(n):return n.at==p.at):
			report("pin in wall or person "+p.map+" "+str(p.at));return
		pins+=1

func glass()->void:
	if not issues.is_empty():return
	if not present(24,13,"b2_mirror"):return
	read_at(24,14,"up")
	if game._flags().get("us_b2_mirror",false):report("no companion required")
	var companion:Dictionary=load("res://core/party.gd").make(645,71,[33])
	game.save_data.party=load("res://core/party.gd").compact([game.save_data.party[0],companion])
	read_at(24,14,"up")
	if game._bag_count("现形镜")!=1:report("mirror missing");return
	for form in ["LANDORUS_THERIAN",""]:
		var label:String=game.save_data.party[1].name+"  Lv.71"
		game._use_bag_item("现形镜")
		press(label,"对谁使用现形镜")
		game._close_all_dialogs()
		resume()
		if game.save_data.party[1].get("form","")!=form:report("mirror failed");return
		converted+=1
	read_at(24,14,"up")
	if game._bag_count("现形镜")!=1:report("repeat gift")

func pilgrimage(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_ghetsis":true,"u1_hm_3":true,
		"u2_started":late,"u2_starter":501 if late else 0,"u2_champion":late,"u2_hm_3":late},true)
	verify_chart()
	if not issues.is_empty():return
	load_walk("14",Vector2i(5,38))
	pass_at(5,38,U,376,50,53)
	locate(zone(376))
	read_at(50,52,"left")
	await photo("gate")
	seek(43,42)
	read_at(39,47,"up")
	seek(36,47)
	await photo("farm")
	pass_at(36,47,U,377,4,8)
	locate(zone(376))
	read_at(5,3,"up")
	read_at(3,6,"up")
	await photo("room")
	resume()
	pass_at(6,8,D,376,36,47)
	seek(29,40)
	read_at(29,37,"right")
	await photo("crop")
	seek(14,40)
	seek(15,31)
	read_at(15,31,"right")
	seek(21,29)
	seek(22,18)
	seek(22,14)
	if not issues.is_empty():return
	await photo("court")
	read_at(23,13,"up")
	if late:glass()
	elif present(22,13,"bw_enc_645"):read_at(22,14,"up")
	resume()
	seek(28,12)
	seek(38,10)
	seek(49,17)
	seek(50,21)
	seek(45,25)
	seek(41,31)
	seek(41,40)
	seek(14,46)
	hop(22,51,R)
	seek(29,52)
	await photo("pond")
	seek(41,51)
	pass_at(50,53,D,"14",5,38)
	if not issues.is_empty():return
	load_walk(zone(200),Vector2i(4,60))
	locate("twist")
	load_walk(zone(204),Vector2i(3,9))
	locate("twist")
	load_walk(zone(66),Vector2i(16,35))
	locate(zone(66))
	households+=1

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
	await pilgrimage(false)
	if issues.is_empty():await pilgrimage(true)
	Save.clear_test_slot()
	if households!=2 or converted!=2 or located!=10:report("incomplete")
	print("UNOVA HARVEST ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" tours=",households," pins=",pins," locate=",located," mirror=",converted," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
