extends Node2D
## One-way traffic, concealed by the two toll roofs and by the loop ramp.
## Only vehicles near the camera are submitted. None can enter the footway.
var host
var atlas:Texture2D
var elapsed:=0.
var last:=-1
var cars_drawn:=0
var boats_drawn:=0

func _ready()->void:
	atlas=load("res://assets/street_layers/architecture/span_traffic.png")
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST

func _process(delta:float)->void:
	elapsed=fmod(elapsed+delta,4096.)
	var frame:=floori(elapsed*24.)
	if frame==last:return
	last=frame
	queue_redraw()

func lane(x:int,cy:int,heading:int,spacing:int,rate:float,shift:int)->void:
	var drift:=roundi(elapsed*rate)*heading+shift
	var first:=floori(float(cy-240-drift)/spacing)
	var last_index:=ceili(float(cy+240-drift)/spacing)
	for i in range(first,last_index+1):
		var hull:=posmod(i*3+shift,5)
		var y:=i*spacing+drift
		for zone in [Vector2i(0,311),Vector2i(346,4294),Vector2i(4481,4960)]:
			if y<zone.y and y+52>zone.x:
				if piece(x,y,hull,heading,zone):cars_drawn+=1

func piece(x:int,y:int,cell:int,direction:int,bounds:Vector2i)->bool:
	var top:=maxi(y,bounds.x)
	var bottom:=mini(y+52,bounds.y)
	if top>=bottom:return false
	var cut:=top-y+(52 if direction>0 else 0)
	draw_texture_rect_region(atlas,Rect2(x-12,top,24,bottom-top),Rect2(24*cell,cut,24,bottom-top))
	return true

func _draw()->void:
	if not is_instance_valid(host) or not atlas:return
	var cy:=roundi(host.render_pos.y*16.)
	cars_drawn=0
	boats_drawn=0
	lane(1702,cy,1,177,99.,92)
	lane(1732,cy,-1,223,114.,65)
	var phase:=roundi(elapsed*35.)
	var near:=floori(float(cy-phase)/344.)
	for i in range(near-1,near+2):
		var y:=i*344+phase
		if abs(y-cy)>236:continue
		if piece(1949,y,5,1,Vector2i(521,3718)):boats_drawn+=1
