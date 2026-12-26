extends Node2D
## Shimmer sits on a solid facet. Draw the web on the threshold rather
## than inserting an actor on the arrival square of a returning player.
var host
var shards:Array
var gate:=Vector2.ZERO
var thread:=0.
var elapsed:=0.
var phase:=-1
const CYAN:=Color("93eeff")
const WHITE:=Color("fffbde")

func setup(w,plan:Dictionary)->void:
	host=w
	shards=plan.charge_shards
	if plan.has("silk_screen"):
		var cell:Array=plan.silk_screen
		gate=Vector2(cell[0],cell[1])*16+Vector2(8,-5)
		thread=0. if w.taken.get("u1_web",false) else 1.

func _process(delta:float)->void:
	elapsed+=delta
	if not gate.is_zero_approx() and thread>0. and host.taken.get("u1_web",false):
		thread=maxf(0.,thread-delta*3.5)
		queue_redraw()
	var f:=int(elapsed*10.)
	if f!=phase:
		phase=f
		queue_redraw()

func _draw()->void:
	for i in shards.size():
		var a:Array=shards[i]
		var k:=(phase+i*7)%31
		if k>=7:continue
		var u:=Vector2(a[0]*16+7,a[1]*16+18-a[2])
		var radius:=float(4-absi(3-k))
		for side in [Vector2.RIGHT,Vector2.DOWN]:
			draw_line(u-side*radius,u+side*radius,CYAN,1.)
		draw_rect(Rect2(u-Vector2.ONE,Vector2(2,2)),WHITE)
	if thread<=0.:return
	var prev:=Vector2.RIGHT*thread
	for i in range(1,11):
		var t:=i*TAU/10.
		var spoke:=Vector2(cos(t),sin(t))*thread
		draw_line(gate,gate+spoke*16,WHITE)
		for j in [5.,10.,15.]:
			var middle:Vector2=gate+(prev+spoke)*(.42*j)
			var tint:=WHITE if j!=10. else CYAN
			draw_line(gate+prev*j,middle,tint)
			draw_line(gate+spoke*j,middle,tint)
		prev=spoke
