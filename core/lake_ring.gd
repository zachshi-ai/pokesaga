extends Node2D
## Water around an active island encounter follows the actor's lifetime.
## Pixel steps keep the crest sharp at the field camera's fractional scale.
var frame:=0
var age:=0.0

func _process(delta:float)->void:
	age=fmod(age+delta,1.2)
	var tick:=int(age*10.)
	if tick!=frame:
		frame=tick
		queue_redraw()

func _draw()->void:
	for band in [0,6]:
		var phase:int=(frame+band)%12
		var w:=9+phase
		var h:=4+phase/3
		var ink:=Color("3886b3",.92-phase*.046)
		var foam:=Color("dbffeb",1.-phase*.063)
		for k in range(-w,w+1):
			var height:=roundi(h*sqrt(maxf(0.,1.-float(k*k)/(w*w))))
			for side in [-1,1]:
				if (k+3*w+phase+side*5)%13<2:continue
				var xy:=Vector2(k,side*height-3)
				draw_rect(Rect2(xy+Vector2.DOWN,Vector2(1,2)),ink)
				draw_rect(Rect2(xy,Vector2(1,1)),foam)
	for k in 4:
		var phase:int=(frame+3*k)%12
		var lift:=roundi(5*sin(phase*PI/12.))
		var x:=(7+phase/2)*(1 if k%2 else -1)
		draw_rect(Rect2(x,-4-lift,2,2),Color("b1f2ff"))
