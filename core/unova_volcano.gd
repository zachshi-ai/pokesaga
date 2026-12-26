extends Node2D
## Vents are nominated by the bank survey, never placed on a walking tile.
## Each burst uses the same coordinates as the matching pool in the terrain.
var hot:=false
var points:Array
var last:=-1
var clock:=0.

func setup(pools:Dictionary)->void:
	hot=pools.hot
	points=pools.points

func _process(delta:float)->void:
	clock+=delta
	var tick:=int(clock*12.)
	if tick==last:return
	last=tick
	queue_redraw()

func _draw()->void:
	var bounds:=get_canvas_transform().affine_inverse()*get_viewport_rect()
	bounds=bounds.grow(18.)
	for i in points.size():
		var t:=(last+i*13)%39
		if t>=14:continue
		var at:=Vector2(8+16*points[i][0],8+16*points[i][1])
		if not bounds.has_point(at):continue
		var hue:=Color("ffec85") if hot else Color("a3f5ff")
		var r:=1+mini(t,7)
		var fade:=Color(hue,1.-t/14.)
		draw_line(at+Vector2(-r,-1),at+Vector2(1,-2),fade)
		draw_line(at+Vector2(1,-2),at+Vector2(r,-1),fade)
		draw_line(at+Vector2(-r+2,1),at+Vector2(r-2,1),fade)
		if hot and t<11:
			var mote:=at+Vector2(roundf(sin(i+t*.48)*2.),-3-t)
			draw_rect(Rect2(mote,Vector2(2,2)),hue if t<7 else Color("ec7b39"))
