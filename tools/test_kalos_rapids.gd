extends "res://tools/test_kalos_falls.gd"
## Every climb lane, including both edges of the wide fall and the
## underground current. Check the controller, save and rendered layers.
var lanes:=0
var frames_seen:=0
var braziers:=0

func animate_at(left:int,top:int,width:int,drop:int)->void:
	var field=world._tile_nodes[0]
	field._process(0.)
	var at:=Vector2(left,top-1)*16.
	var found:=false
	for node in field.animated:
		if node.position!=at:continue
		if node.texture.get_size()!=Vector2(width,drop+2)*16.:
			report("wrong spray bounds");return
		found=true
		var cycle:={}
		for i in range(12):
			field._process(.125)
			cycle[node.texture]=true
			if node.z_index>=world._player_sprite.z_index:report("spray over player")
		if cycle.size()!=12:report("stalled cascade "+str(at))
		frames_seen+=cycle.size()
	if not found:report("missing cascade at "+str(at))

func river(key:String,x:int,y:int,w:int,h:int)->void:
	place(key,x,y+h)
	for i in range(x,x+w):
		if not issues.is_empty():return
		if not seek(i,y+h,true):return
		if world.is_waterfall(Vector2i(i,y-1)) or world.is_waterfall(Vector2i(i,y+h)):
			report("unsafe crest");return
		for j in range(y,y+h):
			if not world.is_waterfall(Vector2i(i,j)):report("hole in cascade "+str([i,j]));return
			if world.is_waterfall(Vector2i(x-1,j)) or world.is_waterfall(Vector2i(x+w,j)):
				report("spill over cliff");return
		ascend(i,y+h,y-1,true)
		if not issues.is_empty():return
		animate_at(x,y,w,h)
		if i in [x,x+w-1]:reload_walk()
		descend(i,y-1,y+h)
		if world.player_pos!=Vector2i(i,y+h) or not world.surfing:report("missed pool")
		lanes+=1
	reload_walk()

func beacons(key:String,count:int)->void:
	if not issues.is_empty():return
	var found:=0
	var m:Dictionary=db.load_map("kalos","kalos_"+key)
	for row in m.hoenn_art.street_props:
		if not "beacon_" in str(row[0]):continue
		var x:=int(row[1])
		var y:=int(row[2])+2
		place(key,x,y+1)
		if not world.blocked_by_terrain(Vector2i(x,y)) or world.is_water(Vector2i(x,y)):
			report("brazier off its plinth "+str([x,y]));return
		var field=world._tile_nodes[0]
		field._process(0.)
		for node in field.animated:
			if node.position!=Vector2(x*16-1,y*16-24):continue
			var frames:={}
			for i in range(6):
				frames[node.texture]=true
				field._process(.125)
			if frames.size()!=6:report("unlit approach")
			found+=1
			braziers+=1
	if found!=count:report(key+" incomplete lighting "+str(found))

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_hm_3":true,"k_badge_3":true,"k_rules":true,"k_dressed":true},true)
	game.save_data.party=[load("res://core/party.gd").make(130,56,[33,57,127])]
	river("22",42,59,4,4)
	river("15",58,56,4,4)
	river("village",22,25,4,4)
	river("couriway",81,34,6,7)
	river("zone_328",47,42,5,5)
	for j in [["victory",8],["zone_322",6],["zone_324",6],["zone_326",8],["zone_328",12]]:
		beacons(j[0],j[1])
		await process_frame
	Save.clear_test_slot()
	if lanes!=23 or climbs!=23 or refused!=69 or saves!=15 or braziers!=40:report("incomplete survey")
	print("KALOS RAPIDS ","PASS" if issues.is_empty() else "FAIL"," lanes=",lanes," frames=",frames_seen,
		" braziers=",braziers," gated=",refused," climbs=",climbs," reloads=",saves," steps=",steps)
	quit(0 if issues.is_empty() else 1)
