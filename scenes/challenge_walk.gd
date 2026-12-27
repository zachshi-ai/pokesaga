extends "res://scenes/field_visit.gd"
## Optional route into a registered challenge. The current desk session is
## retained until the player chooses to start the battle or leave the route.
var rooms:Array
var floor_id:=0
var gate:Vector2i
var signpost:Node2D
var done:Callable
var cancel:Callable
var serial:=0
var region_id:String
var final_action:String
var labels:Dictionary
var at_end:=false
var obstacle:=""

class Beacon extends Node2D:
	var age:=0.0
	func _process(dt:float):
		age+=dt
		queue_redraw()
	func _draw():
		var y:=floori(sin(age*4)*2)
		draw_rect(Rect2(-7,4,14,3),Color("#264953"))
		draw_rect(Rect2(-6,4,12,2),Color("#85ffd6"))
		for i in range(2):
			var k:=y-7+i*4
			var p:=PackedVector2Array([Vector2(-4,k-2),Vector2(0,k+1),Vector2(4,k-2)])
			draw_polyline(p,Color("#12534d"),4)
			draw_polyline(p,Color("#98ffe0"),2)

func begin(g,region:String,stops:Array,number:int,complete:Callable,back:Callable,
		action_name:String="开始对战",speakers:Dictionary={}) -> void:
	rooms=stops
	labels=speakers
	region_id=region
	done=complete
	cancel=back
	serial=number
	final_action=action_name
	open(g,"前往赛场","回柜台")
	name="ChallengeWalk"
	title.pressed.connect(follow)
	note.add_theme_font_size_override("font_size",13)
	on_step=where_to
	on_action=use
	on_back=retreat
	visit(0)

func visit(i:int) -> void:
	note.position=Vector2(164,9)
	note.size=Vector2(215,32)
	stop()
	if is_instance_valid(signpost):
		signpost.hide()
		signpost.queue_free()
	floor_id=i
	at_end=floor_id==rooms.size()-1
	var stage:Dictionary=rooms[i]
	var data:Dictionary=game.get_node("/root/Data").load_map(region_id,stage.id)
	var config:Dictionary=data.facility_room
	obstacle=config.get("trail_object","")
	var exits:Array=config.doors
	var which:=posmod(int(stage.get("door",serial-1)),exits.size())
	gate=Vector2i(exits[which][0],exits[which][1])
	var visitors:Array=preload("res://core/frlg_actors.gd").roster(data,game._flags())
	if stage.has("boss") and stage.boss!="":
		for guest in visitors:
			if guest.role.begins_with("ace_trainer"):
				guest.platinum_gfx="OBJ_EVENT_GFX_"+stage.boss
				guest.name=stage.boss_name
				break
	if stage.has("opponent"):
		for person in visitors:
			if person.role=="opponent":person.merge(stage.opponent,true)
	title.text="%s　引路"%stage.title
	leave.text="原路返回" if i>0 else "回柜台"
	enter(data,visitors)
	# Reserve enough clearance above doors and below the lower entrance
	# for the fixed direction and action controls, even at the camera limit.
	var art:Dictionary=data.hoenn_art
	var magnification:float=field.cam.zoom.y
	var bounds:Array=art.camera_bounds
	field.cam.limit_top=mini(field.cam.limit_top,int(bounds[1])-ceili(45.0/magnification))
	field.cam.limit_bottom=maxi(field.cam.limit_bottom,int(bounds[3])+ceili(17.0/magnification))
	field.cam.force_update_scroll()
	signpost=Beacon.new()
	signpost.position=Vector2(gate*16+Vector2i(8,8))
	signpost.z_index=1100
	field.add_child(signpost)
	var line:String=stage.get("hint","")
	if exits.size()>1 and line=="":
		line="第 %d 场　前往左起第 %d 扇门"%[serial,which+1]
	if obstacle=="boulder" and not practice_done():
		line="西侧可练推石，往北迎战"
	message(line,3.2)

func follow() -> void:
	if not ready_for_input():return
	request_path(gate)

func path_blocked(cell:Vector2i) -> bool:
	if super.path_blocked(cell):return true
	if obstacle.is_empty():return false
	return field._blocked_by_object(cell) or field.is_hole(cell) and not field.hole_filled(cell)

func request_path(target:Vector2i) -> bool:
	if target==gate+Vector2i.UP:return super.request_path(gate)
	return super.request_path(target)

func retreat() -> void:
	if floor_id>0:visit(floor_id-1)
	else:leave_route()

func leave_route() -> void:
	close()
	if cancel.is_valid():cancel.call()

func where_to() -> void:
	var pos:Vector2i=field.player_pos
	if is_instance_valid(signpost):signpost.visible=pos!=gate
	if pos.distance_squared_to(gate)<=1:
		prompt.text="A　"+(final_action if at_end else "进入"+str(rooms[floor_id+1].title))
	elif not facing_object().is_empty():
		prompt.text="A　"+("居合斩" if obstacle=="cut" else "推石")
	elif not nearby().is_empty():
		prompt.text="A　交谈"
	else:
		var offset:=gate-pos
		var arrow:="→" if offset.x>0 else "←"
		if absi(offset.y)>=absi(offset.x):arrow="↓" if offset.y>0 else "↑"
		prompt.text="%s　%s"%[arrow,"到绿灯处就位" if at_end else "沿绿灯前进"]

func nearby() -> Dictionary:
	for d in [field._dir_vec(),Vector2i.UP,Vector2i.DOWN,Vector2i.RIGHT,Vector2i.LEFT]:
		var person:Dictionary=field._npc_at(field.player_pos+d)
		if not person.is_empty():return person
	return {}

func facing_object() -> Dictionary:
	if obstacle.is_empty():return {}
	var piece:Dictionary=field.object_ref(field.player_pos+field._dir_vec())
	return piece if piece.get("kind","")==obstacle else {}

func practice_done() -> bool:
	return not field.objects.any(func(o):return o.kind==obstacle and not field.taken.get(field._object_key(o),false))

func practice(piece:Dictionary) -> void:
	var cutter:=obstacle=="cut"
	var skill:="CUT" if cutter else "STRENGTH"
	if not preload("res://core/unova_field.gd").allowed(game,skill):
		message("需要合众的"+("居合斩" if cutter else "怪力")+"，也可以绕行。")
		return
	var key:String=field._object_key(piece)
	if cutter:
		field.taken[key]=true
		field._draw_objects()
	else:
		# Keep the right-hand aisle and the match entrance clear. An
		# unfinished attempt can be reset by walking back one room.
		var push:Vector2i=field._dir_vec()
		var to:Vector2i=field.player_pos+2*push
		if to.x>11 or to.y>12 or not field.push_object(piece,push):
			message("这里推不动。退回上层可重摆。")
			return
		if not piece.get("filled_hole",false):
			message("再往石坑推一步。退回上层可重摆。",1.6)
			sync()
			return
		for pit in field.map_data.physics.strength_pits:
			for at in pit:
				var cell:=Vector2i(at[0],at[1])
				if field.hole_filled(cell):game._flags()[field._hole_key(cell)]=true
	# Commit only cleared obstacles. No temporary coordinates or
	# incomplete pushes enter the overworld save or the tower record.
	game._flags()[key]=true
	var left:int=field.objects.filter(func(o):return not field.taken.get(field._object_key(o),false)).size()
	var cleared:="小路已清理完毕" if cutter else "四个石坑都填平了"
	message(cleared if practice_done() else ("还剩 %d 棵树" if cutter else "还剩 %d 个石坑")%left)
	sync()

func use() -> void:
	if field.player_pos.distance_squared_to(gate)<=1:
		if at_end:
			close()
			if done.is_valid():done.call()
		else:visit(floor_id+1)
		return
	var piece:=facing_object()
	if not piece.is_empty():
		practice(piece)
		return
	var person:=nearby()
	if not person.is_empty():
		var phrase:String=labels.get(person.role,"点左上角引路，跟着绿灯走。")
		note.position=Vector2(12,48)
		note.size=Vector2(456,25)
		message("「%s」 %s"%[person.name,phrase],4.0)
		return
	message("点左上角引路，顺着绿灯走。")
