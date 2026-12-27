extends Node
## Keep hit boxes stable. A moving camera changes which physical button
## covers a doorway, collectible or actor, even if the hero is centred.
const SCREEN:=Rect2(-6,-12,492,346)
const AUTO:=0
const LIGHT:=1
const FIXED:=2
var host
var pads:Array[Control]=[]
var last:=Rect2()
var camera:=Transform2D.IDENTITY
var refresh_in:=0.0
var mode:=AUTO
var subjects:Array[Rect2]=[]
var targets: Array[Vector2] = []
var known_map: Dictionary = {}

func attach(game)->void:
	host=game
	name="FieldButtons"
	process_priority=90
	for control in game.touch_layer.get_children():
		if control is Control:pads.append(control)
	pads.append(game.ui_layer.get_node("StartKey"))
	pads.append(game.name_label)
	pads.append(game.hint_label)
	game.add_child(self)

func configure(value:int)->void:
	mode=value
	refresh_in=0.

func scan(world)->void:
	# Only silhouettes you can actually see. Check the current actor sprites,
	# not the whole script roster, which includes characters who left town.
	subjects.clear()
	for i in range(1,world._npc_nodes.size(),2):
		var npc:Sprite2D=world._npc_nodes[i]
		if npc.visible and npc.texture:
			var bounds:=npc.get_global_transform_with_canvas()*npc.get_rect()
			if bounds.intersects(SCREEN):subjects.append(bounds.grow(-1.))
	for node in world._obj_nodes:
		if node is Sprite2D and node.texture and node.visible:
			var bounds:Rect2=node.get_global_transform_with_canvas()*node.get_rect()
			if bounds.intersects(SCREEN):subjects.append(bounds)
	if not is_same(known_map,world.map_data):
		known_map=world.map_data
		targets.clear()
		for gate in known_map.get("warps",[]):
			var loc:Array=gate.get("at",[])
			if loc.size()==2:targets.append(Vector2(loc[0],loc[1])*16.)
		for signpost in world.objects:
			if signpost.get("kind","") not in ["sign","wall_map"]:continue
			var loc:Array=signpost.get("at",[])
			if loc.size()==2:targets.append(Vector2(loc[0],loc[1])*16.)
	for pos in targets:
		var square:=camera*Rect2(pos+Vector2(2,-2),Vector2(12,16))
		if square.intersects(SCREEN):subjects.append(square)

static func clearance(shape:Rect2,area:Rect2,round_key:bool)->float:
	if round_key:
		var p:=shape.get_center()
		return p.distance_to(p.clamp(area.position,area.end))-shape.size.x/2.
	var offset:Vector2=(shape.get_center()-area.get_center()).abs()-(shape.size+area.size)/2.
	return maxf(offset.x,offset.y)

func _process(delta:float)->void:
	if not host.touch_layer.visible:return
	var actor:Sprite2D=host.world._player_sprite
	if not is_instance_valid(actor) or not actor.visible:return
	var area:=actor.get_global_transform_with_canvas()*actor.get_rect()
	var projection:Transform2D=host.world.get_global_transform_with_canvas()
	refresh_in-=delta
	if area==last and projection==camera and refresh_in>0. and delta>0.:return
	camera=projection
	last=area
	refresh_in=.11
	if mode!=FIXED:scan(host.world)
	for pad in pads:
		var shape:=pad.get_global_rect()
		var round_key:=not pad is Label and pad.name!="StartKey"
		var gap:=clearance(shape,area,round_key)
		var alpha:=lerpf(.16,1.,smoothstep(-3.,27.,gap))
		if round_key:
			var idle:=.51 if mode==LIGHT else .89 if mode==AUTO else 1.
			if pad is Panel:idle*=.65
			if mode!=FIXED:
				var distance:=15.
				for subject in subjects:
					distance=minf(distance,clearance(shape,subject,true))
					if distance<=-3.:break
				idle=lerpf(.25 if pad is Button else .12,idle,smoothstep(-3.,13.,distance))
			alpha=minf(alpha,idle)
		if not is_equal_approx(pad.modulate.a,alpha):pad.modulate.a=alpha
