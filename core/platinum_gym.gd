extends RefCounted
## Platinum's gym overlays alter the walkable map in place. Keep state in the same save.
static func state(w) -> Dictionary:
	return w.taken.get_or_add("pl_gym_"+str(w.map_data.id),{})

static func point(row: Array) -> Vector2i:
	return Vector2i(int(row[0]),int(row[1]))

static func cell(x:int,y:int,tile:int,solid:bool) -> Array:
	return [x,y,tile,0,int(solid)]

static func clock_position(flags:Dictionary)->int:
	if flags.get("s_badge_2",false):return 4
	var step:=0
	for stage in ["s_lass_caroline","s_aroma_lady_jenna","s_aroma_lady_angela"]:
		if not flags.get(stage,false):break
		step+=1
	return step

static func overrides(w) -> Array:
	var m: Dictionary=w.map_data.platinum_gym
	var s:=state(w)
	var a:Dictionary=m.tiles
	var out: Array=[]
	match str(m.kind):
		"water":
			var level:=int(s.get("level",1))
			for t in m.classes:
				var open:bool=int(t[2])==level or (w.taken.get("s_badge_5",false) and m.get("return_lane",[]).has([t[0],t[1]]))
				out.append(cell(t[0],t[1],a.plank if open else a.water,not open))
			for b in m.buttons: out.append(cell(b[0],b[1],a[["yellow","green","blue"][int(b[2])]],false))
		"gear":
			# JSON numbers load as floats. Array.has(int) cannot find
			# a float even when the same number is printed on screen.
			var blocked:=PackedInt32Array(m.states[int(s.get("rotation",0))])
			for i in m.regions.size():
				var r:Array=m.regions[i]
				for y in range(int(r[1]),int(r[1])+int(r[3])):
					for x in range(int(r[0]),int(r[0])+int(r[2])):
						out.append(cell(x,y,a.closed if i in blocked else a.plank,i in blocked))
			for b in m.buttons: out.append(cell(b[0],b[1],a.blue if int(b[2])==1 else a.green if int(b[2])<0 else a.yellow,false))
		"lift":
			var floor_index:=int(s.get("floor",0))
			var grid:Array=m.states[floor_index]
			for i in grid.size():
				var solid:=int(grid[i])!=0
				out.append(cell(i%32,floori(i/32.0),a.closed if solid else a.open,solid))
			for i in m.platforms.size():
				var p:Array=m.platforms[i]
				var off:=3*int(s.get(str(i),p[6]))
				if int(p[off+2])==floor_index:out.append(cell(p[off],p[off+1],a.lift,false))
			w.npcs=preload("res://core/frlg_actors.gd").roster(w.map_data,w.taken).filter(func(n):return int(n.get("elevation",0))==floor_index*10)
			w.objects=w.map_data.get("objects",[]).duplicate(true) if floor_index==0 else []
			for trainer in w.npcs:
				if trainer.has("platinum_trainer") and w.taken.get("s_trainer_"+str(trainer.platinum_trainer),false):trainer.defeated=true
		"clock":
			var step:=clock_position(w.taken)
			for j in 169:
				var block:=int(m.states[step][j])!=0
				out.append(cell(5+j%13,7+floori(j/13.0),a.closed if block else a.plank,block))
			for x in 21:
				if int(m.fountain[step][x]):out.append(cell(x+1,19,a.water,true))
		"bags":
			preload("res://core/platinum_boxing.gd").prepare(m,s)
			var bags:Array=s.bags
			var tires:Array=s.get_or_add("tires",m.tires.duplicate(true))
			for v in tires:out.append(cell(v[0],v[1],a.tires,true))
			for v in bags:out.append(cell(v[0],v[1],a.bag,true))
		"symbols":
			var choice:=int(s.get_or_add("choice",randi()%m.doors.size()))
			# Never bury a clue under a trainer. Migrate affected
			# saves without changing the door they had already drawn.
			if not s.get("clue",[]) in m.clues:s.clue=m.clues.pick_random()
			var clue:Array=s.clue
			out.append(cell(clue[0],clue[1],a[m.doors[choice][2]],false))
			for v in m.doors:out.append(cell(v[0],v[1],a[v[2]],false))
		"snow":
			var broken:Array=s.get("broken",[])
			w.npcs=w.npcs.filter(func(n):return not (n.get("local_id","") in broken))
	return out

static func landed(w) -> void:
	var m:Dictionary=w.map_data.platinum_gym
	var s:=state(w)
	if m.kind in ["water","gear"]:
		for b in m.buttons:
			if point(b)!=w.player_pos:continue
			if m.kind=="water":s.level=int(b[2])
			else:s.rotation=posmod(int(s.get("rotation",0))+int(b[2]),4)
			w._rebuild()
			return
	elif m.kind=="lift":
		for i in m.platforms.size():
			var p:Array=m.platforms[i]
			var side:=int(s.get(str(i),p[6]))
			var off:=3*side
			if Vector2i(int(p[off]),int(p[off+1]))!=w.player_pos or int(p[off+2])!=int(s.get("floor",0)):continue
			s[str(i)]=1-side
			off=3*(1-side)
			var start:Vector2i=w.player_pos
			s.floor=int(p[off+2])
			w.warp_to(Vector2i(int(p[off]),int(p[off+1])))
			w._rebuild()
			if w.get_parent() and w.get_parent().has_method("_apply_defeated"):w.get_parent()._apply_defeated()
			if w.player_pos!=start:ride(w,start,i)
			return

static func ride(w,start:Vector2i,index:int)->void:
	for layer_node in w._tile_nodes:
		if layer_node.get_script()!=preload("res://core/emerald_field.gd"):continue
		for icon in layer_node.get_children():
			if icon.get_meta("gym_mark","")!="lift_"+str(index):continue
			w.lift_pad=icon
			w.walking=true
			w.anim_from=Vector2(start)
			w._step_duration=0.15+start.distance_to(w.player_pos)*0.026
			return

static func interact(w) -> bool:
	var m:Dictionary=w.map_data.platinum_gym
	if m.kind!="bags": return false
	return preload("res://core/platinum_boxing.gd").punch(w,m,state(w))

static func break_snow(w,dir:Vector2i) -> void:
	if dir==Vector2i.ZERO or w.map_data.platinum_gym.kind!="snow" or not w.is_ice(w.player_pos) or w.last_dir!=dir:return
	var p:Vector2i=w.player_pos+dir
	if w._mask_blocks(w.player_pos,-dir) or w._mask_blocks(p,dir):return
	for n in w.npcs:
		if point(n.at)==p and n.get("platinum_gfx","")=="OBJ_EVENT_GFX_SNOWBALL":
			state(w).get_or_add("broken",[]).append(n.local_id)
			w.npcs.erase(n)
			w._rebuild()
			return

static func destination(w,row:Dictionary) -> Dictionary:
	var m:Dictionary=w.map_data.platinum_gym
	if m.kind=="symbols":
		for i in m.doors.size():
			if point(m.doors[i])==point(row.at) and i!=int(state(w).get("choice",0)):
				return {"region":"sinnoh","map":"sinnoh_hearthome_city_gym_entrance_room","at":[4,7],"platinum_native":true}
	return row.to

# The public floor, the mechanism and its moving parts use the same
# movement cells. A state swap happens in the same rebuild as collision.
static func floor_phase(w)->int:
	var s:=state(w)
	match w.map_data.platinum_gym.kind:
		"lift":return int(s.get("floor",0))
		"gear":return int(s.get("rotation",0))
		"clock":return clock_position(w.taken)
		"water":return int(s.get("level",1))+(3 if w.taken.get("s_badge_5",false) else 0)
	return 0

static func layer(parent,asset:String,at:=Vector2i.ZERO,key:="")->void:
	var icon:=Sprite2D.new()
	icon.centered=false
	icon.texture=load(asset)
	icon.position=at
	if not key.is_empty():icon.set_meta("gym_mark",key)
	parent.add_child(icon)

static func draw_floor(parent,w,plan:Dictionary)->void:
	var m:Dictionary=w.map_data.platinum_gym
	var s:=state(w)
	var phase:=floor_phase(w)
	if phase!=int(plan.start):layer(parent,plan.views[phase],Vector2i.ZERO,"phase_%d"%phase)
	match m.kind:
		"symbols":
			var mark:String=m.doors[int(s.choice)][2]
			layer(parent,plan.pieces[mark],point(s.clue)*16,"clue_"+mark)
		"bags":
			preload("res://core/platinum_boxing.gd").draw(parent,m,s,plan.pieces)
		"lift":
			for i in m.platforms.size():
				var spec:Array=m.platforms[i]
				var side:=int(s.get(str(i),spec[6]))
				var off:=side*3
				if int(spec[off+2])!=phase:continue
				var end:=3-off
				var other:=int(spec[end+2])
				var kind:="up" if other>phase else "down"
				if other==phase:
					var delta:=point(spec.slice(end,end+2))-point(spec.slice(off,off+2))
					kind="west" if delta.x<0 else "east" if delta.x>0 else "north" if delta.y<0 else "south"
				layer(parent,plan.pieces[kind],point(spec.slice(off,off+2))*16,"lift_"+str(i))
