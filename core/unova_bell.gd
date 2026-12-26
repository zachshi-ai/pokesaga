extends RefCounted
## The hanger is part of the roof. Only the bell swings. During the
## first visit the event owns the queue, later visits are voluntary.
static func ring(g,story:bool=false)->void:
	var w=g.world
	var index:int=w.npcs.find_custom(func(n):return n.get("role","")=="belfry")
	if index>=0 and not g._escort_active:
		var bell:Sprite2D=w._npc_nodes[index*2+1]
		g._escort_active=true
		var rest:=bell.position
		var pivot:=Vector2(0,-19)
		bell.position+=pivot
		bell.offset-=pivot
		var tween:Tween=w.create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		tween.tween_property(bell,"rotation",-.34,.16)
		tween.tween_callback(g.snd.play_sfx.bind("note_c_high"))
		for angle in [.3,-.22,.14,-.07,.03,0.]:
			tween.tween_property(bell,"rotation",angle,.195)
		await tween.finished
		if is_instance_valid(bell):
			bell.position=rest
			bell.offset+=pivot
		g._escort_active=false
	if story:g._story_step()
	else:g._dialog(["钟声越过回廊，飘向远处的群山。"])
