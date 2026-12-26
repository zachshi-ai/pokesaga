extends RefCounted
## A suspended punch bag stops on the near side of the tire, even
## when the tire itself is beyond the end of the overhead rail.
static func at(pair:Array)->Vector2i:
	return Vector2i(int(pair[0]),int(pair[1]))

static func index(rows:Array,p:Vector2i)->int:
	for i in rows.size():
		if at(rows[i])==p:return i
	return -1

static func prepare(m:Dictionary,s:Dictionary)->void:
	# A previous edition used hanger coordinates for the feet. A mid-
	# puzzle save from that version can have bags inside the new walls.
	if not s.get("foot_tracks",false):
		s.bags=m.bags.duplicate(true)
		s.tires=m.tires.duplicate(true)
		s.foot_tracks=true

static func next_stop(m:Dictionary,s:Dictionary,i:int,dir:Vector2i)->Dictionary:
	var pos:=at(s.bags[i])
	for r in m.strikes:
		if int(r[0])!=i or Vector2i(r[1],r[2])!=pos or Vector2i(r[3],r[4])!=dir:continue
		var stop:=Vector2i(r[5],r[6])
		var end:=pos
		while true:
			var next:=end+dir
			var stack:=index(s.tires,next)
			if stack>=0:return {"stop":end,"hit":stack}
			if end==stop or index(s.bags,next)>=0:break
			end=next
		if end!=pos:return {"stop":end,"hit":-1}
	return {}

static func draw(parent,m:Dictionary,s:Dictionary,pieces:Dictionary)->void:
	var gym=load("res://core/platinum_gym.gd")
	for tire in s.tires:gym.layer(parent,pieces.tires,at(tire)*16,"wheel")
	for i in s.bags.size():
		var pos:=at(s.bags[i])*16+Vector2i(0,-8)
		var paths:=""
		for dir in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
			if not next_stop(m,s,i,dir).is_empty():paths+={Vector2i.UP:"n",Vector2i.DOWN:"s",Vector2i.LEFT:"w",Vector2i.RIGHT:"e"}[dir]
		gym.layer(parent,pieces["bag"+paths],pos,"bag_"+str(i))

static func punch(w,m:Dictionary,s:Dictionary)->bool:
	var dir:Vector2i=w._dir_vec()
	var pos:Vector2i=w.player_pos+dir
	var i:=index(s.bags,pos)
	if i<0:return false
	var dest:=next_stop(m,s,i,dir)
	if dest.is_empty():return true
	var end:Vector2i=dest.stop
	var broken:Vector2i
	if dest.hit>=0:
		broken=at(s.tires[dest.hit])
		s.tires.remove_at(dest.hit)
	s.bags[i]=[end.x,end.y]
	w._rebuild()
	# Keep gameplay on the discrete grid while the red pad swings along
	# the track. Rebuilding a room also retires any in-flight animation.
	for field in w._tile_nodes:
		if not field.has_method("setup"):continue
		for icon in field.get_children():
			if icon.get_meta("gym_mark","")!="bag_"+str(i):continue
			var finish:Vector2=icon.position
			icon.position=finish+Vector2(pos-end)*16
			var animation:Tween=icon.create_tween()
			var time:=0.095+0.022*pos.distance_to(end)
			animation.tween_property(icon,"position",finish+Vector2(dir)*4,time).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
			animation.tween_property(icon,"position",finish,0.09)
			if dest.hit<0:return true
			var tire:=Sprite2D.new()
			tire.texture=load(w.map_data.hoenn_art.gym_floor.pieces.tires)
			tire.position=Vector2(broken*16+Vector2i(8,8))
			field.add_child(tire)
			var scatter:=tire.create_tween()
			scatter.tween_interval(time)
			scatter.tween_property(tire,"position",tire.position+Vector2(dir)*7+Vector2.UP*5,0.12)
			scatter.parallel().tween_property(tire,"modulate:a",0.0,0.12)
			scatter.tween_callback(tire.queue_free)
			return true
	return true
