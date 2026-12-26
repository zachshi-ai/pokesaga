extends "res://tools/test_kalos_parfum.gd"
## Approach the front of each labelled building. Measure the screen in
## actual viewport coordinates, including the camera limits near edges.
var shown:=0
var beside:=0
var faces:=0
var checked_steps:=0
var painted:=0
var records:=[]
var roofs:=0
var panoramas:=0

func check_frame(p:Vector2i,tx:Transform2D,hero:Vector2)->void:
	var art:Dictionary=world.map_data.hoenn_art
	var top:=INF
	var right:=0.
	var left:=0.
	var target:=""
	for row in art.p+art.get("street_props",[]):
		if int(row[1])!=p.x or int(row[2]) not in [p.y,p.y-1]:continue
		var tl:=tx*Vector2(p.x*16+8-int(row[3][0]),(int(row[2])+1)*16-int(row[3][1]))
		if tl.y>=top:continue
		top=tl.y
		left=tl.x
		target=row[0]
		right=left+float(load(target).get_width())*tx.get_scale().x
	if target.is_empty():report("no elevation "+str(p));return
	if hero.y>289.0:report("feet at bottom edge "+str([p,hero]))
	if left<-.5 or right>480.5:report("clipped frontage "+str([p,left,right]))
	if target in art.get("prism_tower",[]):
		# Its 302px summit uses its own reveal in test_kalos_boulevards.
		panoramas+=1
	elif top<1.:report("clipped roof "+str([p,top,target]))
	else:roofs+=1

func inspect_plate(w:Dictionary,signs,at:Vector2i,depth:int)->void:
	var p:=vec(w.at)
	world.warp_to(at)
	world.facing="up"
	world.finish_walk()
	world.cam.force_update_scroll()
	for wait in 2:await process_frame
	if not snapshots.is_empty():await RenderingServer.frame_post_draw
	if signs.nearby.is_empty() or vec(signs.nearby.at)!=p:
		if depth==1:report("different door "+str([p,signs.nearby.get("at")]))
		return
	if snapshots.is_empty():return
	var plate:Rect2=signs.plate
	var tx:Transform2D=signs.get_global_transform_with_canvas()
	var foot:=tx*(Vector2(p*16)+Vector2(8,16 if w.get("trigger","")=="door" else 0))
	var hero:=tx*Vector2(at*16+Vector2i(8,16))
	check_frame(p,tx,hero)
	var z:=tx.get_scale().x
	var head:=Rect2(hero-Vector2(8,28)*z,Vector2(16,28)*z)
	var entry:=Rect2(foot-Vector2(20,84)*z,Vector2(40,84)*z)
	if absf(plate.get_center().x-foot.x)-plate.size.x/2.>=float(signs.half_front(p))*z:beside+=1
	if not plate.has_area() or not root.get_visible_rect().encloses(plate):
		report("label off screen "+str([at,plate]))
	elif plate.intersects(head) or plate.intersects(entry):
		report("obscured "+str([at,plate,head,entry]))
	else:shown+=1
	var photo:Image=root.get_texture().get_image()
	var unit:=Vector2(photo.get_size())/root.get_visible_rect().size
	var crop:=Rect2i(Vector2i(plate.position*unit),Vector2i(plate.size*unit))
	var letters:=0
	for y in range(crop.position.y,crop.end.y):
		for x in range(crop.position.x,crop.end.x):
			var c:=photo.get_pixel(x,y)
			if c.r>.82 and c.g>.84 and c.b>.66:letters+=1
	if letters>=26:painted+=1
	else:report("no letters "+str([p,at,letters]))
	var name:="%s_%d_%d_%d"%[current,p.x,p.y,depth]
	records.append([name,roundi(foot.x),roundi(foot.y),z,roundi(hero.x),roundi(hero.y),letters])
	if photo.save_png(snapshots+"/"+name+".png")!=OK:report("write "+name)

func visit_gate(m:Dictionary)->void:
	current=m.id
	world.load_map(m)
	world.refresh_story_actors(game._flags())
	world.finish_walk()
	game._refresh_hud()
	await process_frame
	var signs=world.find_child("ExitSigns",true,false)
	if signs==null:report("no sign layer");return
	var count:=0
	for w in m.warps:
		var p:=vec(w.at)
		if not signs.door_cells.has(p):continue
		var at:=p+D
		if world.is_blocked(at) or world.is_water(at) or not world.warp_at(at).is_empty():
			report("occupied sill "+str([p,at]))
			continue
		faces+=1
		count+=1
		if not world.is_blocked(at+D) and not world.is_water(at+D) and world.warp_at(at+D).is_empty():
			await inspect_plate(w,signs,at+D,2)
			if world.step(U):
				world.tick_walk(1.)
				if world.player_pos!=at or world.map_data.id!=m.id:report("failed approach "+str(p))
				checked_steps+=1
			else:report("blocked on approach "+str(p))
		await inspect_plate(w,signs,at,1)
	if count!=m.get("kalos_facades",[]).size()+int(m.hoenn_art.get("street_doors",0)):
		report("missing doors "+str(count))

func run()->void:
	db=root.get_node("Data")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	world.taken=game._flags()
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,
		"k_plant":true,"k_power_pass":true,"k_giant":true,"k_prism":true,"k_parade":true},true)
	game.save_data.party=[load("res://core/party.gd").make(130,56,[33,57,127])]
	for rid in ["kalos","alola","galar","armor","crown","aether","ultra"]:
		era=rid
		for mid in db.load_region(rid).map_ids:
			var m:Dictionary=db.load_map(rid,mid)
			if m.has("kalos_facades") or m.get("hoenn_art",{}).has("street_doors"):await visit_gate(m)
	if not snapshots.is_empty():
		var f:=FileAccess.open(snapshots+"/frames.json",FileAccess.WRITE)
		f.store_string(JSON.stringify(records))
		if shown!=painted or painted<faces:report("incomplete caption pass")
		if roofs+panoramas!=shown:report("incomplete roof pass")
	if faces!=329:report("incomplete fronts "+str(faces))
	print("FIELD DIRECTORY ","PASS" if issues.is_empty() else "FAIL"," buildings=",faces," steps=",checked_steps,
		" captions=",shown," outside=",beside," visible=",painted," roofs=",roofs," panoramas=",panoramas," issues=",issues.size())
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	quit(int(not issues.is_empty()))
