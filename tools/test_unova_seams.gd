extends "res://tools/test_field_seams.gd"
## Both ends of all surveyed matrix passages, including notches inside
## a larger canvas and the lanes on both sides of the western pier.
var story

func permission(target:Dictionary)->bool:
	return story.gate(target,world.taken,world.map_data).is_empty()

func prepare_flags(complete:bool)->void:
	var late:=era=="b2"
	world.taken={"u1_started":true,"u2_started":late,"u1_ghetsis":late or complete,"u2_champion":late and complete}
	if complete:
		for rule in story.data().gates["2" if late else "1"].values():
			for flag in rule.get("require",[]):
				if flag is String:world.taken[flag]=true

func test_corners(rows:Array)->void:
	for row in rows:
		var d:int=int(row[1])
		if int(row[7].line)!=[0,world.tile_size.x-1,world.tile_size.y-1,0][d]:corners+=1

	test_rim(rows)

func test_rim(rows:Array)->void:
	var spots:={}
	for side in range(4):
		var across:Vector2i=AXES[side]
		var axis:int=side%2
		for i in range(world.tile_size[axis]):
			var q:=Vector2i.ZERO
			q[axis]=i
			q[1-axis]=0 if across[1-axis]<0 else world.tile_size[1-axis]-1
			spots[q]=true
	for row in rows:
		var side:=int(row[1])
		var across:Vector2i=AXES[side]
		var axis:int=side%2
		for band in row[6]:
			for edge in band:
				for depth in range(12):
					for gap in range(-7,8):
						var q:=Vector2i.ZERO
						q[axis]=int(edge)+gap
						q[1-axis]=int(row[7].line)
						q-=depth*across
						if Rect2i(Vector2i.ZERO,world.tile_size).has_point(q):spots[q]=true
	var clipped:=false
	for q:Vector2i in spots:
		if not world.is_water(q) and world.blocked_by_terrain(q):continue
		world.surfing=world.is_water(q)
		world.warp_to(q)
		var cam:Camera2D=world.cam
		var half:=Vector2(240,160)/cam.zoom
		var center:Vector2=cam.position.clamp(Vector2(cam.limit_left,cam.limit_top)+half,Vector2(cam.limit_right,cam.limit_bottom)-half)
		var a:Vector2=Vector2(q)*16.-center+half
		if world.surfing and current in ["unova_pwt","unova_driftveil","unova_humilau"] and era=="b2":
			if a.x<12. or a.x+28.>2.*half.x or a.y+28.>2.*half.y:
				if not clipped:report("surf mount outside window "+current+str(q)+str(a)+str(half))
				clipped=true
		if a.x<-.6 or a.y<11.4 or a.x+16.>half.x*2.+.6 or a.y+16.>half.y*2.+.6:
			if not clipped:report("edge clip "+era+" "+str(q)+" "+str(a)+" "+str(half))
			clipped=true
		margins+=1

func run()->void:
	db=root.get_node("Data")
	story=load("res://core/unova_campaign.gd")
	world=load("res://core/world.gd").new()
	root.add_child(world)
	world.warp_ready.connect(func(to):emitted=to)
	for chapter in ["bw","b2"]:
		era=chapter
		db.set_unova_era(era)
		for m_id in db.load_region("unova").map_ids:
			var m:Dictionary=db.load_map("unova",m_id)
			if m.is_empty():continue
			var route:bool=false
			for e in m.get("warps",[]):
				if e.get("source_warp","")!="matrix":continue
				route=true
				if not e.to.get("connection",false):report("no join "+m_id)
				if bool(e.to.get("surf_arrival",false))!=bool(e.to.get("sea_connection",false)):report("wrong water "+m_id)
			if not route:
				if m_id in ["unova_23","unova_16","unova_village"]:
					current=m.id
					world.load_map(m)
					test_rim([])
					await process_frame
				continue
			survey(m,false)
			await process_frame
			survey(m,true)
			await process_frame
		check_windows()
		windows.clear()
		edges.clear()
	if sections!=142 or lanes!=2192 or ties!=200 or blocked==0:report("incomplete")
	print("UNOVA SEAMS %s fields=%d links=%d lanes=%d water=%d locked=%d corners=%d windows=%d failures=%d"%["PASS" if issues.is_empty() else "FAIL",sections,ties,lanes,seas,blocked,corners,margins,issues.size()])
	world.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
