extends Node2D
## Only a completed step disturbs powder or sand. The trail belongs to
## this map instance, outside collision and save data. No per-frame poll.

enum { WALK, WHEEL, SKATES, MOUNT }
enum { HARD, SNOW, SAND }
const END:=52
var size:=Vector2i.ZERO
var powder:=PackedByteArray()
var beach:=PackedByteArray()
var trail:={}
var mode:=WALK
var incoming:=Vector2i.ZERO
var next_cell:=Vector2i(-1,-1)
var previous:=WALK

func decode(data:String)->PackedByteArray:
	if data.is_empty():return PackedByteArray()
	return Marshalls.base64_to_raw(data).decompress(ceili(float(size.x*size.y)/8),FileAccess.COMPRESSION_DEFLATE)

func setup(extent:Vector2i,plan:Dictionary)->void:
	size=extent
	powder=decode(plan.get("snow_path",""))
	beach=decode(plan.get("sand_path",""))
	z_index=1

func surface(tile:Vector2i)->int:
	if tile.x<0 or tile.y<0 or tile.x>=size.x or tile.y>=size.y:return HARD
	var i:=tile.x+tile.y*size.x
	var bit:=1<<(i&7)
	if (i>>3)<powder.size() and (powder[i>>3]&bit):return SNOW
	if (i>>3)<beach.size() and (beach[i>>3]&bit):return SAND
	return HARD

func begin_step(field)->void:
	# Latch the vehicle at departure. The player can release the run
	# button during a step or leave the saddle at the next tile.
	mode=WALK
	if preload("res://core/kalos_rides.gd").at(field.map_data,field.player_pos):mode=MOUNT
	elif field.bike:mode=WHEEL
	elif field.running and field.map_data.get("kalos_native",false) and field.taken.get("k_skates",false):mode=SKATES

func finish_step(tile:Vector2i,direction:Vector2i,airborne:bool)->void:
	if airborne or direction.length_squared()!=1:
		incoming=Vector2i.ZERO
		return
	var entry:=direction
	if tile==next_cell and mode==previous and incoming.abs()!=direction.abs() and incoming!=Vector2i.ZERO:
		entry=incoming
	mark(tile,direction,mode,entry)
	incoming=direction
	previous=mode
	next_cell=tile+direction

func mark(tile:Vector2i,direction:Vector2i,kind:=WALK,entry:=Vector2i.ZERO)->void:
	var ground:=surface(tile)
	if ground==HARD or direction.length_squared()!=1:return
	trail.erase(tile)
	trail[tile]=[direction,kind,ground,entry]
	if trail.size()>END:trail.erase(trail.keys()[0])
	queue_redraw()

func _rut(p:Vector2i,a:Vector2i,b:Vector2i,offset:int,ink:Color,edge:Color)->void:
	# The two ends of a bend lie exactly on the adjoining ruts. Take
	# the weight off the inside wheel before turning into the next tile.
	var m:=Vector2i(-a.y,a.x)
	var n:=Vector2i(-b.y,b.x)
	var q:=p-a*8+m*offset
	var r:=p+b*8+n*offset
	var corner:=p+n*offset if a==b else p+(n+m)*offset
	var start:=Vector2(q)
	var end:=Vector2(r)
	var path:=PackedVector2Array([start])
	if a!=b:
		for j in range(1,6):
			var t:=j/6.
			path.append(start.lerp(corner,t).lerp(Vector2(corner).lerp(end,t),t))
	path.append(end)
	var rim:=path.duplicate()
	for j in rim.size():
		rim[j]+=Vector2(m).lerp(n,j/float(rim.size()-1))
	draw_polyline(rim,edge)
	draw_polyline(path,ink)
	if offset==0 and a==b:
		for j in [-5,1,7]:
			draw_rect(Rect2(p+j*b-n,Vector2.ONE),Color(ink,ink.a*.6))

func _press(q:Vector2i,v:Vector2i,outer:Vector2i,large:bool,ink:Color,edge:Color)->void:
	# A sole leaves a toe, arch and heel. A heavy mount depresses the
	# whole pad, with two shallow toe marks on either side of it.
	if large:
		draw_rect(Rect2(q-Vector2i(1,2),Vector2(3,5)),ink)
		for i in [-1,1]:
			draw_rect(Rect2(q+Vector2i(2*i,-1),Vector2(1,3)),ink)
			draw_rect(Rect2(q+v*3+outer*i,Vector2.ONE),ink)
		draw_rect(Rect2(q-v-outer,Vector2.ONE),ink)
		draw_rect(Rect2(q+Vector2i(-1,3),Vector2(3,1)),edge)
		draw_rect(Rect2(q+Vector2i(-2,2),Vector2.ONE),edge)
	else:
		if v.y!=0:
			draw_rect(Rect2(q-Vector2i(1,0)-v,Vector2(3,1)),ink)
			draw_rect(Rect2(q-Vector2i(1,0),Vector2(3,1)),ink)
		else:
			draw_rect(Rect2(q-Vector2i(0,1)-v,Vector2(1,3)),ink)
			draw_rect(Rect2(q-Vector2i(0,1),Vector2(1,3)),ink)
		for c in [q+v,q+v+outer,q-3*v,q-3*v-outer]:
			draw_rect(Rect2(c,Vector2.ONE),ink)
		for c in [q-2*v,q-2*v-outer,q+v-outer]:
			draw_rect(Rect2(c,Vector2.ONE),edge)

func _draw()->void:
	var index:=0
	for tile:Vector2i in trail:
		var age:=trail.size()-index
		var row:Array=trail[tile]
		var v:Vector2i=row[0]
		var p:=tile*16+Vector2i(8,8)
		var dim:=clampf(float(END-age+1)/32.,0.1,1.)*(.77 if (tile.x+tile.y)%3==0 else .93)
		var ink:=Color(0.32,0.5,0.65,0.55*dim)
		var edge:=Color(0.97,1.,1.,0.90*dim)
		if row[2]==SAND:
			ink=Color(0.60,0.35,0.16,0.54*dim)
			edge=Color(1.,0.94,0.71,0.85*dim)
		match row[1]:
			WHEEL:_rut(p,row[3],v,0,ink,edge)
			SKATES:
				_rut(p,row[3],v,-2,ink,edge)
				_rut(p,row[3],v,2,ink,edge)
			_:
				var big:bool=row[1]==MOUNT
				var span:=4 if big else 2
				for side in [-1,1]:
					var foot:Vector2i=row[3] if side==-1 and row[3]!=Vector2i.ZERO else v
					var normal:=Vector2i(-foot.y,foot.x)*int(side)
					var q:Vector2i=p+(4*side if big else 4*side+1)*foot+span*normal
					if big and foot!=v:q-=foot
					_press(q,foot,normal,big,ink,edge)
		index+=1
