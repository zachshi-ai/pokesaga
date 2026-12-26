extends Node2D
## The room behind the partition is a view, not another collision map.
## Read the normal pickup flag. Both silhouettes are temporary scenery.
const Cast:=preload("res://core/sinnoh_cast.gd")
static var sighting:Callable
static var clock:Callable
var world
var room:Dictionary
var elapsed:=0.
var screen_tick:=-1
var gaze:=0
var echo:Sprite2D
var reflection:Sprite2D
var flag:=""
var anchor:=Vector2.ZERO
var west:=false
var departing_at:=-1.

static func night()->bool:
	var hour:int=clock.call() if clock.is_valid() else Time.get_time_dict_from_system().hour
	return hour>=20 or hour<4

static func enter(w,data:Dictionary)->void:
	# A rebuild (for instance on taking a pickup) must not roll another visit.
	if w.has_meta("chateau_visitor"):w.remove_meta("chateau_visitor")
	if not data.has("platinum_atmosphere"):return
	var seen:bool=sighting.call() if sighting.is_valid() else Time.get_ticks_usec()%4==0
	w.set_meta("chateau_visitor",seen)

func figure(row:Dictionary,face:String)->Sprite2D:
	var actor:=Sprite2D.new()
	Cast.draw(actor,Cast.character(row),face)
	actor.position=Vector2(int(row.at[0])*16+8,int(row.at[1])*16)
	add_child(actor)
	return actor

func setup(w)->void:
	name="OldHouse"
	world=w
	room=w.map_data.platinum_atmosphere
	for row in w.map_data.platinum_glimpses:
		if row.local_id.begins_with("LOCALID_ITEM_"):
			reflection=figure(row,"down")
			flag="s_pick_"+row.source_script
			reflection.modulate=Color(0.72,0.72,0.84)
		elif world.get_meta("chateau_visitor",false):
			west=row.local_id=="LOCALID_OLD_MAN"
			echo=figure(row,"down")
			anchor=echo.position
			echo.modulate=Color(0.73,0.88,1,0.64)
	_process(0.)

func _process(dt:float)->void:
	if not is_instance_valid(world):return
	elapsed+=dt
	if is_instance_valid(reflection):reflection.visible=not world.taken.get(flag,false)
	if is_instance_valid(echo):
		if departing_at<0 and elapsed>0.35 and world.player_pos.y<(11 if west else 7):
			departing_at=elapsed
			if west:Cast.draw(echo,"old_man","left")
		var t:=0. if departing_at<0 else clampf((elapsed-departing_at)/(3.1 if west else 1.45),0.,1.)
		echo.position=anchor+(Vector2(-159,0) if west else Vector2(0,31))*t
		echo.position=(echo.position+Vector2(0,-2.+sin(elapsed*4.)*1.3)).round()
		echo.modulate.a=0.66*clampf((1.-t)*3.,0.,1.)
		if t>=1.:
			world.set_meta("chateau_visitor",false)
			echo.queue_free()
			echo=null
	if room.has("screen"):
		var tick:=floori(elapsed*8.)
		if tick!=screen_tick:
			screen_tick=tick
			queue_redraw()
	if room.has("eyes"):
		var angle:=clampi(int(world.player_pos.x)-13,-1,1)
		if angle!=gaze:
			gaze=angle
			queue_redraw()

func _draw()->void:
	if room.has("screen"):
		var a:Array=room.screen
		var point:=Vector2(a[0],a[1])
		draw_rect(Rect2(point,Vector2(a[2],a[3])),Color("b7cbda"))
		for y in 13:
			for i in 4:
				var u:=posmod(13*y+17*i+(1+y*i)*screen_tick,22)
				draw_rect(Rect2(point+Vector2(u,y),Vector2(2,1)),Color("7893af" if (y+i)%3==0 else "eff9ec"))
	if room.has("eyes"):
		for dx in [-3,3]:
			var p:=Vector2(room.eyes[0]+dx+gaze,room.eyes[1])
			draw_rect(Rect2(p-Vector2(1,0),Vector2(3,2)),Color("bf3544"))
			draw_rect(Rect2(p,Vector2.ONE),Color("ffb994"))
