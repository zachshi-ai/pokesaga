extends Node2D
## Coloured platform lamps, ticket interlocks and stage lighting. A
## moving cart follows the pixel samples used to lay the underlying rail.
const LIGHTS=[Color("52ded1"),Color("ff7068"),Color("6acbff"),Color("db8bff"),Color("8fff9f")]
const INK:=Color("23213d")
const WHITE:=Color("fff3be")
var host
var mode:=""
var frame:=0
var lamp:=0
var clock:=0.
var illuminated:=0
var _previous:=-1
const HUB:=Vector2(872,120)
const RADIUS:=78.
const CABINS:=10
var angle:=0.
var boarding:=false
var passenger:=-1
var companion:Texture2D
var turns:=0

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	if mode in ["car","lift","dragon","lily"]:
		z_index=920
		set_process(false)

func _process(dt:float)->void:
	if not is_instance_valid(host) or boarding:return
	if mode=="wheel":angle=fposmod(angle+dt*TAU/32.,TAU)
	clock=fmod(clock+dt,480.)
	frame=floori(clock*10.)
	if frame==_previous:return
	_previous=frame
	queue_redraw()

func rectangle(x:float,y:float,w:float,h:float,c:Color)->void:
	draw_rect(Rect2(roundf(x),roundf(y),w,h),c)

func car()->void:
	var paint:Color=LIGHTS[lamp]
	rectangle(-13,-4,26,12,INK)
	rectangle(-11,7,5,4,INK)
	rectangle(6,7,5,4,INK)
	rectangle(-10,8,3,2,WHITE)
	rectangle(7,8,3,2,WHITE)
	rectangle(-12,0,24,7,paint.darkened(.45))
	rectangle(-11,1,22,4,paint)
	rectangle(-3,2,6,2,WHITE)
	rectangle(-8,6,16,1,INK)
	for left in [-12,8]:
		rectangle(left,-6,4,8,INK)
		rectangle(left+1,-5,2,6,paint)
		rectangle(left,-4,4,2,WHITE)

func platforms()->void:
	for row in host.map_data.unova_mechanisms:
		if not row.has("rail_px"):continue
		var available:bool=not row.has("switch_at") or host.taken.get("unova_bw_gym_nimbasa_switch_%d"%int(row.index),false)
		var color:Color=LIGHTS[int(row.lamp)]
		if available:illuminated+=1
		for end in ["from","to"]:
			var cell:Array=row[end]
			var u:=int(cell[0])*16
			var v:=int(cell[1])*16
			var lit:bool=end=="to" or available
			rectangle(u+1,v+11,14,4,INK)
			rectangle(u+2,v+12,12,2,color if lit else Color("6d6577"))
			if lit:rectangle(u+2+posmod(frame,10),v+12,2,2,WHITE)
			else:
				rectangle(u+5,v+4,6,5,INK)
				rectangle(u+6,v+6,4,2,WHITE)
		if row.has("switch_at"):
			var a:Array=row.switch_at
			var p:=Vector2(int(a[0])*16+8,int(a[1])*16+8)
			if available:
				draw_polyline(PackedVector2Array([p+Vector2(-4,-1),p+Vector2(-1,2),p+Vector2(4,-3)]),WHITE,2.)
			else:draw_arc(p,6.0+float(frame%5)/2.,0.,TAU,12,color,1.)
		var route:Array=row.rail_px
		if available and route.size()>20:
			var n:=posmod(frame*2,route.size())
			if n>=4 and n<route.size()-3:
				rectangle(int(route[n][0])-1,int(route[n][1])-1,3,3,WHITE)

func stage_lights()->void:
	var complete:bool=host.taken.get("u2_badge_4",false)
	for i in 3:
		var y:float=float(50-i*15)*16.+8.
		var ready:bool=complete or host.taken.get("u2_trainer_%d"%(207+i),false)
		var c:Color=LIGHTS[i+1]
		if ready:illuminated+=1
		for sign_x in [-1.,1.]:
			var u:float=248.+54.*sign_x
			var v:=y-47.
			draw_colored_polygon(PackedVector2Array([Vector2(u-4,v),Vector2(u+4,v),Vector2(265,y+5),Vector2(231,y+5)]),
				Color(c,.19 if ready else .06))
			rectangle(u-8,v-6,16,12,INK)
			rectangle(u-6,v-5,12,6,Color("9294aa"))
			rectangle(u-5,v+1,10,4,c if ready else c.darkened(.55))
			for j in range(1,15):
				var lit:=ready or posmod(j+frame,7)==0
				rectangle(248+sign_x*25-2,y+102-j*16,4,6,INK)
				rectangle(248+sign_x*25-1,y+103-j*16,2,4,c if lit else c.darkened(.6))
			for j in range(i+1):
				rectangle(248+sign_x*36-2,y-4*(i+1)+j*7,5,5,c)
		if ready:draw_arc(Vector2(248,y),18.,0.,TAU,40,WHITE,2.)
	for i in 3:
		var k:Color=LIGHTS[i+1]
		for x in [183,287]:
			rectangle(x,18+i*10,24,6,INK)
			rectangle(x+1,19+i*10,22,4,k if complete or host.taken.get("u2_trainer_%d"%(207+i),false) else k.darkened(.65))
	if illuminated==3:
		draw_arc(Vector2(248,82),31.,0,TAU,64,LIGHTS[4],2.)
		for j in range(10):
			var v:=Vector2.from_angle(j*TAU/10.+float(frame%60)*TAU/60.)*30.
			rectangle(247+v.x,81+v.y,3,3,WHITE)

func _draw()->void:
	illuminated=0
	if mode=="car":car();return
	if mode=="lift":
		rectangle(-12,1,24,9,INK)
		rectangle(-10,3,20,5,Color("efb759"))
		for i in [-10,-4,2,8]:rectangle(i,4,2,3,INK)
		for i in [-11,8]:
			rectangle(i,-5,3,12,INK)
			rectangle(i,-5,3,3,WHITE)
		return
	if mode=="lily":
		draw_circle(Vector2(0,3),13,Color("194959"))
		draw_circle(Vector2(0,2),12,Color("43a467"))
		draw_arc(Vector2(0,2),11,.15,3.15,12,Color("bade76"),2.)
		draw_line(Vector2(2,4),Vector2(10,-4),Color("256653"),2.)
		for i in [-16,15]:rectangle(i,4,3,2,WHITE)
		return
	if mode=="dragon":
		rectangle(-14,1,28,9,INK)
		rectangle(-12,2,24,6,Color("9d5662"))
		rectangle(-9,3,18,2,WHITE)
		for i in [-14,11]:rectangle(i,-5,3,12,Color("ebba6c"))
		return
	if not is_instance_valid(host):return
	if mode=="wheel":observation()
	elif mode=="runway":stage_lights()
	elif mode in ["heritage","coaster"]:platforms()


func cabin_point(i:int)->Vector2:
	return HUB+(Vector2.from_angle(angle+TAU*i/CABINS)*RADIUS).round()

func observation()->void:
	# Near and far rings, with trusses that keep their attachment points
	# on the same two rings while the cabins hang vertically.
	for depth:Vector2 in [Vector2(4,-3),Vector2.ZERO]:
		for a in CABINS:
			var vec:=cabin_point(a)-HUB
			var joint:=HUB+depth
			var end:=joint+vec
			var before:=cabin_point((a+1)%CABINS)+depth
			draw_line(joint,end,INK,4.)
			draw_line(joint,end,LIGHTS[a%5] if depth.is_zero_approx() else Color("796097"),2.)
			draw_line(joint+vec*.43,before,INK,2.)
			draw_line(joint+vec*.43,before,Color("b6b3c3"))
		for r in [74.,61.,32.]:
			draw_arc(HUB+depth,r,0,TAU,72,INK,5.)
			draw_arc(HUB+depth,r,0,TAU,72,Color("eea44e") if depth.is_zero_approx() else Color("8661a6"),3.)
			draw_arc(HUB+depth,r-1.,0,TAU,72,WHITE)
	for i in 5*CABINS:
		var point:=HUB+Vector2.from_angle(angle+TAU*i/(5*CABINS))*68.
		rectangle(point.x-2,point.y-2,4,4,INK)
		rectangle(point.x-1,point.y-1,2,2,WHITE if posmod(i+frame/2,4)!=0 else LIGHTS[i%5])
	draw_circle(HUB,19.,INK)
	draw_circle(HUB,17.,Color("c05673"))
	draw_circle(HUB,14.,WHITE)
	draw_circle(HUB,12.,Color("915f92"))
	var star:=PackedVector2Array()
	for i in 10:
		star.append(HUB+(Vector2.from_angle(-PI/2+i*PI/5+angle)*(12. if i%2==0 else 5.)).round())
	draw_colored_polygon(star,Color("ffd752"))
	for i in CABINS:
		var pos:=cabin_point(i)
		var u:=pos.x
		var v:=pos.y+6
		var c:Color=LIGHTS[i%5]
		draw_circle(pos,4,INK)
		rectangle(u-2,v-7,4,7,c)
		rectangle(u-11,v,22,17,INK)
		rectangle(u-9,v-2,18,21,INK)
		rectangle(u-8,v-1,16,19,c.darkened(.35))
		rectangle(u-10,v+1,20,14,c)
		rectangle(u-8,v+2,16,12,INK)
		rectangle(u-8,v+3,16,8,Color("37759d"))
		rectangle(u-8,v+4,16,3,Color("97dbe5"))
		rectangle(u-7,v+3,2,7,WHITE)
		if i==passenger:
			# Front frame of the equipped sprite, in the window. Position
			# remains the actual landing tile for the entire trip.
			var sheet:Texture2D=host._player_sprite.texture
			var width:=floorf(sheet.get_width()/9.)
			draw_texture_rect_region(sheet,Rect2(u-(10 if companion else 6),v+1,12,13),
				Rect2(0,0,width,minf(sheet.get_height(),width+2.)))
			if companion:
				draw_texture_rect_region(companion,Rect2(u-1,v+1,11,13),Rect2(0,5,companion.get_width(),20))
		else:rectangle(u-1,v+2,2,11,INK)
		rectangle(u-10,v+13,20,2,c)
		rectangle(u-7,v+15,14,1,WHITE)
		rectangle(u-9,v,18,2,WHITE)
		if i==passenger:
			draw_arc(pos+Vector2(0,14),17.,0,TAU,32,WHITE,2.)

static func board(g,accompanied:="")->void:
	if g._escort_active:return
	for ground in g.world._tile_nodes:
		var wheel=ground.get_node_or_null("Fairground")
		if is_instance_valid(wheel) and wheel.mode=="wheel":
			await wheel.circle(g,accompanied)
			return

func circle(g,accompanied:String)->void:
	g._escort_active=true
	boarding=true
	g.held_dir=""
	g.run_held=false
	g.panel_open+=1
	g._set_hud_visible(false)
	host.warp_to(host.player_pos)
	var anchor:Vector2=host.cam.position
	var zoom:Vector2=host.cam.zoom
	var nearest:=posmod(roundi((PI/2-angle)*CABINS/TAU),CABINS)
	var platform:=PI/2.-TAU*nearest/CABINS
	var start_angle:=angle
	var distant:=Vector2.ONE*1.15/scale.x
	var vista:Array=host.map_data.hoenn_art.get("wheel_panorama",[])
	var centre:=transform*(HUB+Vector2(0,23))
	g.snd.play_sfx("door")
	var camera:=func(amount:float):
		host.cam.zoom=zoom.lerp(distant,amount)
		host.cam.position=anchor.lerp(centre,amount)
	var enter:Tween=create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	enter.tween_method(func(t:float):
		camera.call(t)
		angle=lerp_angle(start_angle,platform,t)
		queue_redraw(),0.,1.,.6)
	await enter.finished
	passenger=nearest
	var hidden:=[host._player_sprite,host._player_shadow]
	if not accompanied.is_empty():
		for node in host._npc_nodes:
			if node.visible and node.get_meta("fair_rider","")==accompanied:
				hidden.append(node)
				if node.texture.get_height()>16:companion=node.texture
	for node in hidden:node.hide()
	var ride:Tween=create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	ride.tween_method(func(t:float):
		angle=platform+t*TAU
		if not vista.is_empty():
			# Widen the view as the occupied cabin rises. Interpolate
			# visible distance so the gondola stays inside the frame.
			var high:=smoothstep(0.06,0.46,minf(t,1.-t))
			host.cam.zoom=Vector2.ONE/lerpf(1./distant.x,1./float(vista[2]),high)
			host.cam.position=centre.lerp(Vector2(vista[0],vista[1]),high)
		queue_redraw(),0.,1.,5.4)
	await ride.finished
	for node in hidden:
		if is_instance_valid(node):node.show()
	passenger=-1
	companion=null
	queue_redraw()
	var leave:Tween=create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	leave.tween_method(camera,1.,0.,.6)
	await leave.finished
	turns+=1
	host.cam.zoom=zoom
	host._sync_player()
	boarding=false
	g.panel_open-=1
	g._escort_active=false
	g._set_hud_visible(true)
