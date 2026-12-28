extends "res://tools/test_sinnoh_ruins.gd"
## Inspect every standing square using the same collision and directional
## passages as the game, then link the lips into two continuous round trips.
const PREFIX:="sinnoh_distortion_world_"
const FLOORS:=["1f","b1f","b2f","b3f","b4f","b5f","b6f","b7f","giratina_room","turnback_cave_room"]
const PICKUP:="s_pick_VisibleItems_Unused7321_GriseousOrb"
const FIRST:=Vector3i(55,40,0)
const LAST:=Vector3i(116,75,9)
const U:=Vector2i.UP
const D:=Vector2i.DOWN
const R:=Vector2i.RIGHT
const L:=Vector2i.LEFT
var links:={}
var backward:={}
var wants:={}
var covered:={}
var guards:=0
var transits:={}
var boards_checked:=0
var rides:=0
var surf_steps:=0
var lifts:=0
var talks:=0
var pushes:=0
var reloads:=0

func id_at(at:Vector3i)->String:
	return PREFIX+str(FLOORS[at.z])

func position()->Vector3i:
	var p:Vector2i=world.player_pos
	return Vector3i(p.x,p.y,FLOORS.find(str(world.map_data.id).trim_prefix(PREFIX)))

func begin(at:Vector3i)->void:
	load_start("distortion_world_"+str(FLOORS[at.z]),at.x,at.y)

func join(at:Vector3i,face:Vector2i,stop:Vector3i,kind:="")->void:
	links.get_or_add(at,{})[face]=stop
	backward.get_or_add(stop,{})[[at,face]]=at
	if kind!="":wants[[at,face]]=kind

func survey_floor(z:int)->void:
	var name:String="distortion_world_"+str(FLOORS[z])
	var m:Dictionary=db.load_map("sinnoh","sinnoh_"+name)
	load_start(name,m.spawn[0],m.spawn[1])
	if not issues.is_empty():return
	var old:Vector2i=world.player_pos
	var limits:=Rect2i(world.cam.limit_left,world.cam.limit_top,world.cam.limit_right-world.cam.limit_left,world.cam.limit_bottom-world.cam.limit_top)
	for y in world.tile_size.y:
		for x in world.tile_size.x:
			var p:=Vector2i(x,y)
			if world.blocked_by_terrain(p):continue
			var here:=Vector3i(x,y,z)
			if not limits.has_point(p*16+Vector2i(8,8)):report("outside camera "+str(p))
			if not world._npc_at(p).is_empty():
				report("actor in survey "+str(p)+" "+str(world._npc_at(p).get("local_id","")))
				return
			world.player_pos=p
			for d:Vector2i in DIR:
				world.surfing=world.is_water(p)
				var w:Dictionary=world._warp_from(p,d)
				if w.is_empty() and world.is_water(p+d):world.surfing=true
				if not world.can_step(d):continue
				if w.is_empty():
					if world.hop_wanted(d):report("implicit jump "+str(p))
					join(here,d,Vector3i(x+d.x,y+d.y,z))
				else:
					var target:=Vector3i(w.to.at[0],w.to.at[1],FLOORS.find(str(w.to.map).trim_prefix(PREFIX)))
					join(here,d,target,w.mechanism)
					if w.mechanism in world.FLOATING_MOVES:
						world.npcs.append({"at":w.to.at,"local_id":"TEST_STAND"})
						if world.can_step(d) or world.step(d):report("landed on occupied tile "+str(w.at))
						world.npcs.pop_back()
						guards+=1
					elif w.mechanism=="reversed_waterfall":
						world.surfing=false
						if not world._warp_from(p,d).is_empty() or world.can_step(d):report("dry waterfall "+str(p))
			var panel:Dictionary=world.warp_at(p)
			if panel.get("trigger")=="panel":
				var to:Dictionary=panel.to
				join(here,Vector2i.ZERO,Vector3i(to.at[0],to.at[1],FLOORS.find(str(to.map).trim_prefix(PREFIX))),panel.mechanism)
	for w in m.warps:
		var key:=[Vector3i(w.at[0],w.at[1],z),DIR.find_key(w.trigger) if w.trigger!="panel" else Vector2i.ZERO]
		if not wants.has(key):report("missing "+str(key))
		boards_checked+=1
	world.warp_to(old)
	world.surfing=false

func flood(graph:Dictionary)->Dictionary:
	var seen:={FIRST:true,LAST:true}
	var queue:=[FIRST,LAST]
	var i:=0
	while i<queue.size():
		var p:Vector3i=queue[i]
		i+=1
		for t:Vector3i in graph.get(p,{}).values():
			if not seen.has(t):
				seen[t]=true
				queue.append(t)
	return seen

func plan(start:Vector3i,goal:Vector3i,marked:=false,local_only:=false)->Array:
	var chain:={start:null}
	var queue:=[start]
	var idx:=0
	var target:=start
	var finish:=[]
	while idx<queue.size():
		var at:Vector3i=queue[idx]
		idx+=1
		if not marked and at==goal:
			target=at
			break
		for face:Vector2i in links.get(at,{}):
			var k:=[at,face]
			var next:Vector3i=links[at][face]
			if marked and wants.has(k) and not covered.has(k):
				finish=[k]
				target=at
				break
			if chain.has(next):continue
			if local_only and next.z==start.z and not world._npc_at(Vector2i(next.x,next.y)).is_empty():continue
			chain[next]=k
			queue.append(next)
		if not finish.is_empty():break
	if marked and finish.is_empty():return []
	if not marked and target!=goal:
		report("no walk from "+str(start)+" to "+str(goal))
		return []
	while target!=start:
		var k:Array=chain[target]
		finish.push_front(k)
		target=k[0]
	return finish

func stride(k:Array)->void:
	if not issues.is_empty():return
	var from:Vector3i=k[0]
	var face:Vector2i=k[1]
	var to:Vector3i=links[from][face]
	var expected:=Vector2i(to.x,to.y)
	var kind:String=wants.get(k,"")
	if position()!=from:
		report("start "+str(position())+" wanted "+str(from))
		return
	if face==Vector2i.ZERO:
		world.facing="up"
		game._on_action()
		lifts+=1
	else:
		var wet:bool=world.is_water(expected) and from.z==to.z
		world.facing=DIR[face]
		if wet and not world.surfing:
			world.toggle_surf()
			if not world.walking:report("cannot surf "+str(k))
		elif not world.step(face):
			report("no step "+str(k))
			return
		if kind in world.FLOATING_MOVES:
			if world.jumping!=(kind!="floating_ride"):report("jump animation "+str(k))
			if kind=="floating_ride":
				rides+=1
				if not is_instance_valid(world._ride_stone) or not world._ride_stone.visible:report("missing platform")
		steps+=1
	world.tick_walk(1.)
	game._close_all_dialogs()
	current=world.map_data.id
	if world.walking:world.tick_walk(1.)
	if world.is_water(world.player_pos):surf_steps+=1
	if is_instance_valid(world._ride_stone) and world._ride_stone.visible:report("platform left on ground")
	if position()!=to or world.surfing!=world.is_water(world.player_pos):
		report("%s at %s %s -> %s expected %s surfing=%s"%[kind,from,face,position(),to,world.surfing])
	if kind!="":
		covered[k]=true
		transits[kind]=transits.get(kind,0)+1
	if from.z!=to.z:transitions+=1

var rift_views := 0

func circuit(start:Vector3i)->void:
	begin(start)
	for i in wants.size()+1:
		if not issues.is_empty():return
		var route:=plan(position(),start,true)
		if route.is_empty():break
		for k in route:
			stride(k)
			if position().z==3 and rift_views<4 and not world.surfing and steps%7==0:
				rift_views+=1
				await preload("walk_photo.gd").save(self,"causeway-"+str(rift_views))
	if issues.is_empty():
		for k in plan(position(),start):stride(k)

func navigate(x:int,y:int)->bool:
	if not issues.is_empty():return false
	for k in plan(position(),Vector3i(x,y,position().z),false,true):stride(k)
	return issues.is_empty()


func choice(label:String)->void:
	for parent in game.menu_layer.get_children():
		if parent.is_queued_for_deletion() or not parent.visible:continue
		for b in parent.find_children("*","Button",true,false):
			if b.is_visible_in_tree() and b.text==label:
				b.pressed.emit()
				game._close_all_dialogs()
				return
	report("no option "+label+" "+str(world.player_pos))

func portal()->void:
	if not issues.is_empty():return
	begin(FIRST)
	world.facing="up"
	game._on_action()
	choice("返回")
	if not issues.is_empty():return
	if world.map_data.id!="sinnoh_spear_pillar_distorted" or world.player_pos!=Vector2i(31,31):
		report("closed first door "+str(world.map_data.id))
		return
	world.facing="up"
	game._on_action()
	choice("进入")
	if position()!=FIRST:report("rift return")
	transitions+=2

func note_at(x:int,y:int,face:Vector2i,name:String)->void:
	if not navigate(x,y):return
	var target:=Vector2i(x,y)+face
	if world._npc_at(target).get("name","")!=name:
		report("missing "+name+" "+str(target))
		return
	world.facing=DIR[face]
	game._on_action()
	if game._dialogs.is_empty() or (name!="竹兰" and not "沿着岩缝" in str(game._dialogs.back().lines)):report("silent guide "+name)
	game._close_all_dialogs()
	talks+=1

func stone(x:int,y:int,face:Vector2i,goal:="")->void:
	if not navigate(x-face.x,y-face.y):return
	var p:=Vector2i(x,y)
	var key:String=world._npc_at(p).get("local_id","")
	if "BOULDER" not in key:report("missing stone "+str(p))
	world.facing=DIR[face]
	game._on_action()
	game._close_all_dialogs()
	if not world._npc_at(p).is_empty():report("did not move "+str(p))
	if goal!="":
		if not Save.load_game().flags.get("s_"+goal,false):report("unfilled "+goal)
		if Save.load_game().flags.has("s_push_"+key):report("detached stone")
	elif world._npc_at(p+face).get("local_id","")!=key:report("shift failed "+str(p))
	pushes+=1

func stones()->void:
	var f:Dictionary=game._flags()
	f.s_dist_cyrus=true
	begin(Vector3i(78,77,5))
	note_at(87,58,L,"由克希")
	note_at(77,69,U,"艾姆利多")
	note_at(96,66,D,"亚克诺姆")
	stone(86,56,D,"drop_uxie")
	stone(75,68,R,"drop_mesprit")
	stone(98,67,L,"drop_azelf")
	if not navigate(87,67):return
	stride([position(),Vector2i.ZERO])
	note_at(82,61,U,"由克希")
	note_at(69,64,L,"艾姆利多")
	note_at(95,71,R,"亚克诺姆")
	if not navigate(85,86):return
	world.facing="down"
	game._on_action()
	game._close_all_dialogs()
	if position().z!=6:report("premature lower lift")
	for y in range(56,60):
		stone(86,y,D)
		if y==57 and issues.is_empty():
			var before:=position()
			game._persist()
			game._restore_from_save()
			game._close_all_dialogs()
			world.finish_walk()
			if before!=position():report("lost stone position")
	stone(86,60,L,"boulder_uxie")
	for x in range(75,68,-1):stone(x,68,L)
	stone(68,68,U,"boulder_mesprit")
	stone(98,67,L)
	stone(97,67,L)
	stone(96,67,D,"boulder_azelf")
	note_at(85,79,D,"竹兰")
	if not navigate(85,86):return
	stride([position(),Vector2i.ZERO])
	if position().z!=7:report("last lift still locked")

func check_last_platform()->void:
	if not issues.is_empty():return
	var f:Dictionary=game._flags()
	f.s_dist_boss=true
	begin(Vector3i(15,14,8))
	var front:=Vector2i(15,13)
	var actors:Array=world._npc_nodes.filter(func(n):return n.get_meta("sinnoh_identity","")=="giratina_origin")
	if actors.size()!=1 or world._npc_at(front).get("name","")!="骑拉帝纳":
		report("missing or duplicate origin encounter")
		return
	var sprite:Sprite2D=actors.front()
	var cell:AtlasTexture=sprite.texture
	if cell.region.size!=Vector2(32,16) or int(cell.region.position.y)%32!=16:
		report("both wing poses visible at once")
	check_origin()
	f.s_giratina=true
	world.refresh_story_actors(f)
	if world._npc_at(front).get("field_art","")!="sinnoh_rift":report("portal did not replace Giratina")
	f.s_portal=true
	world.refresh_story_actors(f)
	if not world._npc_at(front).is_empty():report("portal remained after exit")

func check_origin()->void:
	var campaign:=load("res://core/sinnoh_campaign.gd")
	var members:=load("res://core/party.gd")
	var variants:=load("res://core/dex_variants.gd")
	var encounter:Dictionary=campaign.event(game,"talk",{"local_id":"DIST_WORLD_MAP_OBJECT_GIRATINA_ROOM_GIRATINA"})
	if encounter.get("id","")!="s_giratina":report("missing Giratina event");return
	var foe:Dictionary=campaign.team(encounter.steps[1].battle,game._flags()).team[0]
	if foe.get("form","")!="GIRATINA_ORIGIN":report("encounter has wrong form");return
	var old:Dictionary=members.make(487,47,[247],foe.form)
	var caught:=old.duplicate(true)
	caught.s_rift_caught=true
	caught.hp=17
	var boxed:=caught.duplicate(true)
	var orb_holder:=caught.duplicate(true)
	orb_holder.held="GRISEOUS_ORB"
	orb_holder.before_held_form=foe.form
	var sample:={"party":[old,caught,orb_holder],"boxes":[{"mons":[null,boxed]}]}
	variants.record(sample,caught,true)
	campaign.leave_rift(sample,id_at(Vector3i(15,14,8)),PREFIX+"b7f")
	if caught.form!=foe.form or variants.status(sample.dex_variants,487)!=0:report("changed before leaving")
	campaign.leave_rift(sample,PREFIX+"b7f","sinnoh_sendoff_spring")
	for mon in [caught,boxed]:
		if mon.form!="" or mon.hp!=17 or mon.has("s_rift_caught"):report("failed to return to altered form")
	if old.form!=foe.form or orb_holder.form!=foe.form or orb_holder.before_held_form!="" or orb_holder.has("s_rift_caught"):
		report("changed a previous or held form")
	if variants.status(sample.dex_variants,487)!=2 or variants.status(sample.dex_variants,487,foe.form)!=2:
		report("missing real transition in dex")

func orb()->void:
	if not issues.is_empty():return
	var f:Dictionary=game._flags()
	f.s_caught_487=true
	f.s_champion=true
	f.s_giratina=true
	f.erase(PICKUP)
	begin(LAST)
	if not navigate(88,55):return
	take(88,55,R,"GRISEOUS_ORB")
	if not world._npc_at(Vector2i(89,55)).is_empty():report("orb remained")
	if not navigate(116,75):return
	world.facing="up"
	game._on_action()
	choice("返回")
	if world.map_data.id!="sinnoh_turnback_cave_giratina_room":report("orb room exit")
	transitions+=1

func old_platforms()->void:
	# These are walkable edges, not automatic transitions. Check both
	# directions on the vertical shaft and the three old-save samples.
	for record in [[Vector3i(62,62,3),L],[Vector3i(106,64,4),R],[Vector3i(87,53,5),D],
			[Vector3i(40,54,1),Vector2i.ZERO],[Vector3i(33,45,2),Vector2i.ZERO]]:
		if not issues.is_empty():return
		var at:Vector3i=record[0]
		begin(at)
		if not links.get(at,{}).has(record[1]):report("no input "+str(record));return
		game._persist()
		var legacy:Dictionary=Save.load_game()
		legacy.erase("street_plan_revision")
		Save.save(legacy)
		game._restore_from_save()
		game._close_all_dialogs()
		world.tick_walk(1.0)
		if position()!=at or world.walking:report("automatic jump "+str(record));return
		reloads+=1
		stride(record)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	var f:Dictionary=game._flags()
	f.merge({"s_spear_tag":true,"s_distortion":true,"s_dist_enter":true,"s_lakes_freed":true},true)
	var cleared:=["s_dist_cyrus","s_dist_lift","s_dist_boss","s_giratina","s_portal","s_drop_uxie","s_boulder_uxie","s_drop_mesprit","s_boulder_mesprit","s_drop_azelf","s_boulder_azelf",PICKUP]
	for key in cleared:f[key]=true
	for z in FLOORS.size():survey_floor(z)
	if issues.is_empty():
		var arriving:=flood(links)
		var returning:=flood(backward)
		for point in links:
			if not arriving.has(point) or not returning.has(point):report("dead end "+str(point))
		await circuit(FIRST)
		await circuit(LAST)
		if covered.size()!=boards_checked:report("unused crossings "+str(boards_checked-covered.size()))
		for key in cleared:f.erase(key)
		portal()
		stones()
		check_last_platform()
		orb()
		old_platforms()
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("RIFT FLOOR ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," cells=",links.size()," lips=",covered.size()," guards=",guards," lifts=",lifts," rides=",rides," water=",surf_steps," people=",talks," pushes=",pushes," items=",finds," crossings=",transitions," reloads=",reloads," ",issues.slice(0,4))
	quit(int(not issues.is_empty()))
