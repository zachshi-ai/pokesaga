extends "res://tools/test_native_streets.gd"
## Exercise both directions with a real camera, renderer, actors and tiles.
## The game-shell tests separately cover permissions and held touch input.
const AXES := [Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT]
var windows:={}
var edges:=[]
var ties:=0
var seas:=0
var blocked:=0
var changes:=0
var lanes:=0
var corners:=0
var margins:=0

func test_corners(rows:Array)->void:
	# When two different-sized fields meet at an elbow the visible
	# area is L-shaped. Walk along the edge and past the last joined
	# lane, including the part where the second camera fades away.
	for row in rows:
		if row.size()<=7:continue
		corners+=1
		var axis:=int(row[1])%2
		var sign_:int=signi(int(row[7][3]))
		var end:int=int(row[5])-1 if sign_==1 else int(row[4])
		var across:Vector2i=AXES[row[1]]
		for depth in range(0,13):
			for n in range(-8,10):
				var q:=Vector2i.ZERO
				q[axis]=end+n*sign_
				q[1-axis]=0 if across[1-axis]<0 else world.tile_size[1-axis]-1
				q-=depth*across
				if not Rect2i(Vector2i.ZERO,world.tile_size).has_point(q):continue
				if not world.is_water(q) and world.blocked_by_terrain(q):continue
				world.surfing=world.is_water(q)
				world.warp_to(q)
				var cam:Camera2D=world.cam
				var half:=Vector2(240,160)/cam.zoom
				var center:Vector2=cam.position.clamp(Vector2(cam.limit_left,cam.limit_top)+half,Vector2(cam.limit_right,cam.limit_bottom)-half)
				var a:Vector2=Vector2(q)*16.-center+half
				if a.x<-.6 or a.y<11.4 or a.x+16.>half.x*2.+.6 or a.y+16.>half.y*2.+.6:
					report("edge clip "+str(q)+" "+str(a)+" "+str(half))
					return
				margins+=1

func permission(target:Dictionary)->bool:
	return load("res://core/sinnoh_campaign.gd").gate(target,world.taken,world.map_data).is_empty()

func prepare_flags(bloom:bool)->void:
	world.taken=load("res://core/platinum_door_audit.gd").completed_field()
	world.taken.s_flower_path=bloom

func survey(m:Dictionary, bloom:bool)->void:
	current=m.id
	prepare_flags(bloom)
	world.load_map(m)
	var rows:Array=world.map_data.hoenn_art.get("neighbours",[])
	if rows.is_empty():report("missing outdoor joins")
	ties+=rows.size()
	var seen:={}
	for edge in world.map_data.warps:
		if not edge.to.get("connection",false):continue
		var p:=vec(edge.at)
		var dir:Vector2i=DIR.find_key(edge.trigger)
		var q:=vec(edge.to.at)
		var offset:Vector2i=p+dir-q
		var id:=str(edge.to.map)
		var label:String=str(p)+" "+edge.trigger+" -> "+id+" "+str(q)
		world.warp_to(p)
		world.surfing=world.is_water(p)
		world.running=(lanes%2)==1
		if world.surfing:seas+=1
		if not world.seam or world.seam.link.is_empty() or world.seam.link[0]!=id:
			report(label+" no view "+str(world.seam.link if world.seam else []))
			continue
		if world.seam.view.position!=Vector2(offset*16) or world.seam.view.cam!=null:
			report(label+" misregistered or active")
		if world.cam.zoom!=Vector2(2,2):report(label+" zoom")
		if not world.seam.view._npc_at(q).is_empty():report(label+" actor at landing")
		if not world._npc_at(p).is_empty():report(label+" actor at departure")
		var source:=[current,p,dir,bloom]
		var dest:=[id,q,-dir,bloom]
		if windows.has(source):report(label+" duplicate")
		windows[source]=world.cam.position
		edges.append([source,dest,offset])
		seen[[id,dir]]=true
		var start:Vector2=world.cam.position
		emitted={}
		if not world.step(dir):
			report(label+" refused")
			continue
		var gated:bool=not permission(edge.to)
		if gated:blocked+=1
		if world.boundary_stride!=(Vector2.ZERO if gated else Vector2(dir)):report(label+" stride "+str(world.boundary_stride))
		var dur:float=world._step_duration
		if not gated and not is_equal_approx(dur,world.run_dur if world.running else world.walk_dur):report(label+" speed")
		world.tick_walk(dur*.5)
		var displacement:Vector2=Vector2.ZERO if gated else Vector2(dir)*.5
		if not world.walking or world.player_pos!=p or world.render_pos!=Vector2(p)+displacement or not emitted.is_empty():
			report(label+" half step "+str(world.render_pos))
		if not world.cam.position.is_equal_approx(start+displacement*16.):report(label+" discontinuous camera "+str(world.cam.position-start))
		world.tick_walk(dur*.6)
		if world.walking or emitted!=edge.to or world.boundary_stride!=Vector2.ZERO:report(label+" target changed")
		lanes+=1
	if seen.size()!=rows.size():report("unvisited seam")
	test_corners(rows)
	sections+=1

func run()->void:
	db=root.get_node("Data")
	world=load("res://core/world.gd").new()
	root.add_child(world)
	world.warp_ready.connect(func(to):emitted=to)
	era="sinnoh"
	for m_id in db.load_region(era).map_ids:
		var m:Dictionary=db.load_map(era,m_id)
		if not m.get("warps",[]).any(func(e):return e.to.get("connection",false)):continue
		survey(m,false)
		if m.get("platinum_flower","")=="closed" or m_id in ["sinnoh_223","sinnoh_flower_paradise"]:
			survey(m,true)
			changes+=1
		await process_frame
	check_windows()
	if lanes<1004 or ties<116 or changes<5 or corners<18 or margins<460:report("missing crossings")
	print("FIELD SEAMS %s fields=%d links=%d lanes=%d water=%d locked=%d phases=%d corners=%d checks=%d failures=%d"%["PASS" if issues.is_empty() else "FAIL",sections,ties,lanes,seas,blocked,changes,corners,margins,issues.size()])
	world.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))

func check_windows()->void:
	for row in edges:
		var dest:Array=row[1]
		if not windows.has(dest) and dest[3]:dest[3]=false
		if not windows.has(dest):report("missing return "+str(dest))
		else:
			var local:Vector2=windows[dest]+Vector2(row[2])*16.
			var delta:Vector2=local-windows[row[0]]
			if delta!=Vector2(row[0][2]*16):report("jump "+str(row)+" "+str(delta))
