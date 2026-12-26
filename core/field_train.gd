extends Node2D
## Local rail service is scenery. Boarding and destination checks remain
## with the station staff. No timer or carriage state enters a save.
const CELL := 16
const PERIOD := 22.0
var plan:Dictionary
var coach:Texture2D
var stamp:Vector2
var minute:=-1
var phase:=0.
var masks:Array[Rect2]=[]
var pieces:Array[Rect2]=[]
var where:=Vector2.ZERO
var vertical:=false
var room:Rect2
var dial:Node2D
var halted:=false

func configure(info:Dictionary)->void:
	name="Platform"
	plan=info
	coach=load(info.service)
	stamp=Vector2(info.clock[0],info.clock[1])
	vertical=info.inbound=="south"
	var q=info.line
	room=Rect2(q[0]*CELL,q[1]*CELL,(q[2]-q[0]+1)*CELL,(q[3]-q[1]+1)*CELL)
	if vertical:room=Rect2(room.position-Vector2(4,0),Vector2(24,room.size.y))
	else:room=Rect2(room.position-Vector2(0,14),Vector2(room.size.x,30))
	if info.underpass.is_empty():masks.append(room)
	else:
		var low:float=info.underpass[0]
		var high:float=info.underpass[1]
		masks.append(Rect2(room.position,Vector2(low-room.position.x,room.size.y)))
		masks.append(Rect2(Vector2(high,room.position.y),Vector2(room.end.x-high,room.size.y)))
	dial=Node2D.new()
	dial.name="Clock"
	dial.position=stamp
	dial.z_index=100+int(info.line[3]+4)*2
	add_child(dial)
	dial.draw.connect(hands)
	sync_clock()
	service(0.)

func sync_clock()->void:
	var now:=Time.get_time_dict_from_system()
	var minutes:=int(now.hour)*60+int(now.minute)
	if minutes!=minute:
		minute=minutes
		dial.queue_redraw()

func hands()->void:
	dial.draw_circle(Vector2.ZERO,6.,Color("fff6de"))
	for i in 4:
		var ray:=(Vector2.UP.rotated(i*TAU/4.)*7).round()
		dial.draw_rect(Rect2(ray,Vector2.ONE),Color("765460"))
	for hand in [60,720]:
		var rad:=float(minute%hand)/float(hand)*TAU
		var ray:=(Vector2.UP.rotated(rad)*(6 if hand==60 else 4)).round()
		dial.draw_line(Vector2.ZERO,ray,Color("353653"),1.)
	dial.draw_rect(Rect2(-1,-1,2,2),Color("c95447"))

func _process(delta:float)->void:
	var before:=floori(phase)
	service(phase+delta)
	if before!=floori(phase):sync_clock()

func service(seconds:float)->void:
	phase=fposmod(seconds,PERIOD)
	# Brake progressively to the buffer, stop, then reverse out.
	var distance:=pow(clampf(maxf(4.-phase,phase-10.)/4.,0.,1.),2.)
	halted=phase>=4. and phase<10.
	var size:=coach.get_size()
	var point:=room.position
	match str(plan.inbound):
		"south":point.y=lerpf(room.end.y-size.y,room.position.y-size.y,distance)
		"east":point.x=lerpf(room.end.x-size.x,room.position.x-size.x,distance)
		"west":point.x=lerpf(room.position.x,room.end.x,distance)
	point=point.round()
	if point==where:return
	where=point
	pieces.clear()
	var box:=Rect2(where,size)
	for mask in masks:
		var visible_part:=mask.intersection(box)
		if visible_part.has_area():pieces.append(visible_part)
	queue_redraw()

func _draw()->void:
	for piece in pieces:
		draw_texture_rect_region(coach,piece,Rect2(piece.position-where,piece.size))
