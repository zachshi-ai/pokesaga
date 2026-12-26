extends "res://tools/test_unova_trails.gd"
## For each alternate placement independently, route from a real incoming
## landing. Gated board states (Strength and Cut) have separate action tests.
## Perform the actual steps, use A and check both the bag and event receipt.
var claims:={}
var measures:={}
var errors:=0
var hidden_count:=0
var locations:=0
var rooms:=0
var alias_count:=0
var roots:={}
var dry_starts:=0
var file:FileAccess
var subset:PackedStringArray
var flags:Dictionary

func reject(item:Dictionary,why:String)->void:
	var record=[era,current,item.flag,item.unova_item,item.at,why]
	if errors<8:print("SUPPLY ",record)
	errors+=1
	if file:file.store_line(JSON.stringify(record))

func setup_field(m:Dictionary)->void:
	current=m.id
	world.taken=flags
	world.load_map(m)
	world.refresh_story_actors(flags)
	world.running=true
	world.diving=m.has("unova_shaft")
	world.finish_walk()
	# A reusable test fixture for the already-solved position of each board.
	for row in world.objects:
		if row.kind in ["boulder","rock","cut"]:flags[world._object_key(row)]=true
	for group in m.physics.get("strength_pits",[]):world.fill_hole(vec(group[0]))
	world._draw_objects()

func vertical(p:Vector2i,z:int)->int:
	if world.overpass.is_empty():return 0
	var h:int=world.elevation_at(p)
	return z if h==15 else h

func graph(m:Dictionary)->Dictionary:
	var links:={}
	var queue:Array[Vector3i]=[]
	var starts:Array=roots.get(m.id,[]).duplicate()
	if starts.is_empty():
		dry_starts+=1
		print("NO INBOUND SERVICE ",m.id)
		errors+=1
	for p in starts:
		world.player_pos=p
		world.last_elevation=vertical(p,4)
		world.surfing=world.is_water(p)
		if world.is_blocked(p) or world._blocked_by_object(p) or world.is_waterfall(p):continue
		var here:=Vector3i(p.x,p.y,world.last_elevation)
		if links.has(here):continue
		links[here]=[]
		queue.append(here)
	var n:=0
	while n<queue.size():
		var pos:=queue[n]
		n+=1
		var p:=Vector2i(pos.x,pos.y)
		world.player_pos=p
		world.last_elevation=pos.z
		var wet:bool=world.is_water(p)
		var nextlevel:int=vertical(p,pos.z)
		for d in DIR:
			var q:Vector2i=p+d
			var target:=Vector3i(q.x,q.y,vertical(q,nextlevel))
			if links.has(target) and not m.has("unova_cold_floor"):continue
			world.surfing=wet or world.is_water(q)
			var gate:Dictionary=world._warp_from(p,d)
			var climb:=false
			if not gate.is_empty():
				if not str(gate.get("source_warp","")).begins_with("ledge_"):continue
				q=vec(gate.to.at)
				if not world.can_enter(q,d,true):continue
			elif d==Vector2i.UP and wet and world.is_waterfall(q):
				if world.is_waterfall(p):continue
				q=world.waterfall_landing(p)
				if q==p:continue
				climb=true
			elif not world.can_step(d):continue
			elif world.hop_wanted(d):q=world.jump_landing(d)
			if m.has("unova_cold_floor"):
				while world.is_ice(q) and world.can_enter(q+d,d):q+=d
			var edge:Dictionary=world.warp_at(q)
			if not edge.is_empty() and edge.get("trigger","step") not in world.WARP_DIR:
				if edge.to.map!=m.id or edge.get("trigger","step")!="step":continue
				q=vec(edge.to.at)
				if world.is_blocked(q):continue
				var landing:Dictionary=world.warp_at(q)
				if not landing.is_empty():
					# Motion ends at the opposite platform. It only sends
					# the rider back after stepping off and on again.
					if not str(edge.get("source_warp","")).begins_with("mechanism_"):continue
					if landing.get("source_warp","")!=edge.source_warp or landing.to.at!=edge.at:continue
			target=Vector3i(q.x,q.y,vertical(q,nextlevel))
			if links.has(target):continue
			links[target]=[pos,d,climb]
			queue.append(target)
	return links

func approach(graph_map:Dictionary,pt:Vector2i)->Array:
	for shift in [Vector2i.ZERO,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP]:
		var p:Vector2i=pt+shift
		if shift!=Vector2i.ZERO and not world._npc_at(pt).is_empty():continue
		for z in [0,4,2,3,1,6,8]:
			var code:=Vector3i(p.x,p.y,z)
			if not graph_map.has(code):continue
			return [code,Vector2i.UP if shift==Vector2i.ZERO else -shift]
	return []

func replay(links:Dictionary,goal:Vector3i)->String:
	var key:=goal
	var route:=[]
	while links[key].size()>0:
		var r:Array=links[key]
		var pt:=Vector2i(key.x,key.y)
		route.push_front([pt,r[1],r[2]])
		if world.map_data.has("unova_cold_floor"):
			while pt-r[1]!=Vector2i(r[0].x,r[0].y):
				pt-=r[1]
				route.push_front([pt,r[1],false])
		key=r[0]
	var origin:=Vector2i(key.x,key.y)
	world.warp_to(origin)
	world.last_elevation=key.z
	world.finish_walk()
	world.surfing=world.is_water(origin)
	for row in route:
		var d:Vector2i=row[1]
		world.facing=DIR[d]
		if row[2]:
			if not game._use_waterfall():return "climb "+str(row[0])
			game._close_all_dialogs()
		elif not world.surfing and world.is_water(world.player_pos+d):
			world.toggle_surf()
		elif not world.step(d):return "step "+str(row[0])
		world.tick_walk(1.)
		steps+=1
		if game._escort_active:
			for frame in 240:
				if not game._escort_active:break
				await process_frame
			if game._escort_active:return "ride did not land"
		if current!=world.map_data.id:return "wrong map "+str(world.map_data.id)
		if world.player_pos!=row[0]:return "landed "+str(world.player_pos)+" wanted "+str(row[0])
	return ""

func claim(item:Dictionary,links:Dictionary)->void:
	var pt:=vec(item.at)
	var leg:=approach(links,pt)
	if leg.is_empty():
		var why:="unreachable"
		if not world._npc_at(pt).is_empty():why+=" npc"
		if world.is_blocked(pt):why+=" solid"
		reject(item,why+" size="+str(links.size()))
		return
	var err:=await replay(links,leg[0])
	if not err.is_empty():
		reject(item,err)
		return
	if claims.has(item.flag):
		if not world.object_at(pt).is_empty():reject(item,"already claimed but still visible");return
		alias_count+=1
		# Alternate map of the same room: replay as an independent first
		# visit, then restore the ordinary claimed state via the action.
		flags.erase(item.flag)
		world._draw_objects()
	if world.object_at(pt).get("flag","")!=item.flag:
		reject(item,"object "+str(world.object_at(pt)).left(72))
		return
	var code:String=item.unova_item
	var label:String=load("res://core/unova_side.gd").item_name(code)
	var tm:=code.begins_with("TM") or code.begins_with("HM")
	if tm:label=Field.machine_name(game,int(code.substr(2)),code.begins_with("HM"))
	var before:int=game._bag_count(label)
	var due:=maxi(1,before) if tm else before+int(item.count)
	world.facing=DIR[leg[1]]
	game._on_action()
	game._close_all_dialogs()
	if not flags.get(item.flag,false):
		reject(item,"no A at "+str(world.player_pos)+" "+world.last_event)
		return
	if game._bag_count(label)!=due:reject(item,"bag "+label+" "+str(game._bag_count(label))+" wanted "+str(due));return
	if world.object_at(pt).get("flag","")==item.flag:reject(item,"stale");return
	claims[item.flag]=true
	gathered+=1
	if item.kind=="unova_hidden":hidden_count+=1

func check_maps(period:String)->void:
	era=period
	db.set_unova_era(era)
	var late:=era=="b2"
	flags.merge({"u1_started":true,"u1_ghetsis":true,"u2_started":late,"u2_champion":late,
		"u1_surf":true,"u1_hm_3":true,"u1_hm_4":true,"u1_hm_5":true,
		"u2_surf":late,"u2_hm_3":late,"u2_hm_4":late,"u2_hm_5":late},true)
	var list:=[]
	roots.clear()
	var counts:={}
	var floor_events:={}
	for filename in DirAccess.get_files_at("res://content/unova_native/"+era):
		if not filename.ends_with(".json"):continue
		var m:Dictionary=db.load_unova_map(filename.get_basename(),era)
		if not m.get("unova_technical",false):
			for actor in m.get("unova_cast",[]):
				var script:=int(actor.get("script",0))
				if int(actor.get("model",0))==110 and script>=7000 and script<8000:
					floor_events["u_%s_pick_%d"%[era,script]]=m.id
		var tagged:=false
		for w in m.get("warps",[]):
			if w.to.map==m.id or not w.to.has("at"):continue
			var targets:=[w.to]
			if w.to.has("unova_phase_exit"):targets.append(w.to.unova_phase_exit.target)
			for destination in targets:
				var entries:Array=roots.get_or_add(destination.map,[])
				var cell:=vec(destination.at)
				if not cell in entries:entries.append(cell)
		for item in m.get("objects",[]):
			if item.has("unova_item"):
				tagged=true
				counts[item.flag]=true
		if tagged and not m.get("unova_technical",false) and (subset.is_empty() or era+"/"+m.id in subset):list.append(m.id)
	# The nature reserve is reached exclusively by the licensed flight.
	# Follow the same destination and landing as UnovaSideQuests, never
	# grant an arbitrary starting tile to a disconnected room.
	for travel in load("res://core/unova_side.gd").book():
		if travel.era!=era or travel.type not in ["boat","nature_flight"]:continue
		var m:Dictionary=db.load_unova_map(travel.destination,era)
		var entries:Array=roots.get_or_add(m.id,[])
		if entries.is_empty():entries.append(vec(m.spawn))
	var expected:={}
	for rows in load("res://core/unova_side.gd").data().pickups[era].values():
		for row in rows:expected["u_%s_pick_%d"%[era,row[2]]]=true
	for key in floor_events:
		if not expected.has(key):print("NO REWARD ",key," in ",floor_events[key]);errors+=1
	for name in expected:
		if not counts.has(name):print("NO ADDRESS ",name);errors+=1
	for mid in list:
		var m:Dictionary=db.load_map("unova",mid)
		if m.is_empty() or m.id!=mid:
			print("missing room ",era,"/",mid);errors+=1;continue
		setup_field(m)
		var links:=graph(m)
		rooms+=1
		var jobs:Array=world.objects.filter(func(o):return o.has("unova_item"))
		# A visible ball takes priority over a hidden object in the
		# adjacent wall. Pick it up before investigating that wall.
		jobs.sort_custom(func(a,b):return a.kind=="item" and b.kind=="unova_hidden")
		for item in jobs:
			locations+=1
			await claim(item,links)
		await process_frame
		if rooms%25==0:
			if file:file.flush()
			print("SURVEY ",era," ",rooms," ",gathered," ",errors)
	if subset.is_empty():
		for name in expected:
			if not claims.has(name):print("UNCLAIMED ",name);errors+=1

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty():
		file=FileAccess.open(args[0],FileAccess.WRITE)
		subset=args.slice(1)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[15,57,70,127])]
	world=game.world
	flags=game._flags()
	await check_maps("bw")
	await check_maps("b2")
	Save.clear_test_slot()
	if file:file.close()
	if subset.is_empty() and claims.size()!=1055:errors+=1
	print("UNOVA SUPPLIES ","PASS" if errors==0 else "FAIL"," rooms=",rooms," steps=",steps,
		" placements=",locations," collected=",gathered," hidden=",hidden_count," distinct=",claims.size(),
		" aliases=",alias_count," spawn_only=",dry_starts," errors=",errors)
	quit(0 if errors==0 else 1)
