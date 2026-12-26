extends Node2D
## A moving patch of shade marks an ambush strip. Its faint penumbra
## stays on the full encounter area when the wings turn at the far end.
var flights:Array=[]
var elapsed:=0.
var last_tick:=-1
const SHADOW=Color("30203f",.53)
const HAZE=Color("302341",.19)

func _process(delta:float)->void:
	elapsed+=delta
	var tick:=floori(elapsed*10)
	if last_tick!=tick:
		last_tick=tick
		queue_redraw()

func _draw()->void:
	for row in flights:
		var phase:float=elapsed*2.4+float(row[0])*.73
		var center:=Vector2(row[0]*16+row[2]*8,row[1]*16+8)
		draw_set_transform(center,0.,Vector2(float(row[2])*1.3,.73))
		draw_circle(Vector2.ZERO,6.,HAZE)
		var travel:float=sin(phase)*8.*float(row[2]-1)
		var direction:=1. if cos(phase)>0. else -1.
		var spread:=3.+roundf(1.8*sin(phase*4.))
		draw_set_transform((center+Vector2(travel,cos(phase)*2.)).round(),0.,Vector2(direction,1.))
		var silhouette:=PackedVector2Array([Vector2(-7,-2),Vector2(-2,-1),Vector2(-1,-3),
			Vector2(-4,-spread-2),Vector2(3,-4),Vector2(3,-1),Vector2(7,0),Vector2(3,1),
			Vector2(3,4),Vector2(-4,spread+2),Vector2(-1,3),Vector2(-2,1),Vector2(-7,2)])
		draw_colored_polygon(silhouette,SHADOW)
	draw_set_transform(Vector2.ZERO)
