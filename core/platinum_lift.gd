extends Node2D
## Three distinct ore lifts share a three-lane track. The stop is inferred
## from player position, including when an older save opens in the shaft.
var world
var fixture:Dictionary
var column:int
var row:int
var shut:=false

static func on_track(f:Dictionary,p:Vector2i)->bool:
	if abs(p.x-int(f.center[0]))>1:return false
	if f.has("stops"):return p.y>=int(f.stops[0]) and p.y<=int(f.stops[1])
	return abs(p.y-int(f.center[1]))<=1

static func locked(f:Dictionary,flags:Dictionary)->bool:
	return f.has("lock") and not flags.get(f.lock,false)

static func allows(f:Dictionary,p:Vector2i,d:Vector2i,flags:Dictionary)->bool:
	if d.x!=0 and (on_track(f,p) or on_track(f,p-d)):return false
	# Old saves on the exit side can still ascend to fight the grunts.
	return not (d==Vector2i.DOWN and p.y==int(f.center[1])-1 and on_track(f,p) and locked(f,flags))

static func drive(w)->Vector2i:
	var f:Dictionary=w.map_data.platinum_lift
	var p:Vector2i=w.player_pos
	if not on_track(f,p):return Vector2i.ZERO
	var d:Vector2i=w.last_dir
	# warp_to deliberately clears momentum. The regular save already
	# carries the direction in which the rider boarded.
	if not d.y:d=w._dir_vec()
	if not d.y:d=Vector2i.UP if p.y<=int(f.center[1]) or locked(f,w.taken) else Vector2i.DOWN
	return d if w.can_step(d) else Vector2i.ZERO

func setup(w)->void:
	world=w
	fixture=w.map_data.platinum_lift
	name="LeagueLift" if fixture.has("stops") else "OreLift"
	column=int(fixture.center[0])
	row=int(fixture.center[1])
	_process(0)

func _process(_delta:float)->void:
	if not is_instance_valid(world):return
	var p:Vector2=world.render_pos
	var limits:Array=fixture.get("stops",[row-1,row+1])
	var stop:=clampf(p.y,float(limits[0]),float(limits[1]))
	# Approach either end from its concourse. Clamp while the rider
	# steps off, so the platform never slides out onto the stone floor.
	position=Vector2((column-1)*16,roundf(stop*16))
	var gate:=locked(fixture,world.taken)
	if gate!=shut:
		shut=gate
		queue_redraw()

func _draw()->void:
	var ink:=Color("252039")
	var brass:=Color("f3b858")
	var bright:=Color("ffe69b")
	draw_rect(Rect2(-1,0,50,17),ink)
	draw_rect(Rect2(1,1,46,14),Color("764b47"))
	for i in 7:
		draw_rect(Rect2(4+6*i,2,5,12),Color("bd7545"))
		draw_rect(Rect2(4+6*i,3,1,10),Color("dc9450"))
	for y in [1,13]:
		draw_rect(Rect2(0,y,48,2),brass)
		draw_rect(Rect2(1,y,46,1),bright)
		for a in 5:draw_rect(Rect2(3+a*10,y,2,1),ink)
	for x in [0,44]:
		draw_rect(Rect2(x-1,-1,6,18),ink)
		draw_rect(Rect2(x,0,4,14),Color("606679"))
		draw_rect(Rect2(x+1,1,1,12),Color("c1c3c8"))
		draw_rect(Rect2(x,1,4,4),Color("ff5541" if shut else "75e9cc"))
		draw_rect(Rect2(x+1,2,2,1),Color.WHITE)
	if fixture.has("accent"):
		var enamel:=Color(str(fixture.accent))
		draw_rect(Rect2(5,3,38,10),ink)
		draw_rect(Rect2(5,4,38,8),enamel)
		for i in 3:
			var x:=12+i*12
			draw_colored_polygon(PackedVector2Array([Vector2(x-3,8),Vector2(x,5),Vector2(x+3,8),Vector2(x,11)]),bright)
	if shut and int(position.y)==(row-1)*16:
		draw_rect(Rect2(1,-2,46,5),ink)
		for x in range(3,44,7):
			draw_line(Vector2(x,-1),Vector2(x+3,2),Color("ff6847"),3)
