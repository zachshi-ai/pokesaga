extends Node
## The camera stops at the last row of map art. In the corners the
## walking sprite can end up directly under a touch control. Leave the
## hit boxes alone and soften only the controls covering that sprite.
var host
var pads:Array[Control]=[]
var last:=Rect2()
var affected:=false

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

func _process(_delta:float)->void:
	if not host.touch_layer.visible:return
	var actor:Sprite2D=host.world._player_sprite
	if not is_instance_valid(actor) or not actor.visible:return
	var area:=actor.get_global_transform_with_canvas()*actor.get_rect()
	if area==last and not affected:return
	last=area
	if area.position.x>184. and area.end.x<302. and area.position.y>89.:
		if affected:
			for pad in pads:pad.modulate.a=1.
		affected=false
		return
	affected=false
	var centre:=area.get_center()
	var span:=area.size/2.
	for pad in pads:
		var shape:=pad.get_global_rect()
		var gap:float
		if pad is Label or pad.name=="StartKey":
			var offset:Vector2=(shape.get_center()-centre).abs()-shape.size/2.-span
			gap=maxf(offset.x,offset.y)
		else:
			var p:=shape.get_center()
			gap=p.distance_to(p.clamp(area.position,area.end))-shape.size.x/2.
		var opacity:=lerpf(.16,1.,smoothstep(-3.,27.,gap))
		if opacity<1.:affected=true
		if not is_equal_approx(pad.modulate.a,opacity):pad.modulate.a=opacity
