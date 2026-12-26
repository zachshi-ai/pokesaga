extends Node2D
## Foam in the local tide, drawn below the rider. A still arrow on the
## underlying tile always shows the allowed direction between frames.
var host
var lanes:Array
var frame:=0
var elapsed:=0.0
const FROTH:=Color("dbfff8")
const WAVE:=Color("8bdaeb")

func setup(world,segments:Array)->void:
	host=world
	lanes=segments

func _process(delta:float)->void:
	elapsed+=delta
	if elapsed<0.10:return
	elapsed=fmod(elapsed,0.10)
	frame=(frame+1)%16
	queue_redraw()

func _draw()->void:
	if not is_instance_valid(host):return
	var here:Vector2i=host.player_pos
	for mark in lanes:
		var pos:=Vector2i(int(mark[0]),int(mark[1]))
		if absi(here.x-pos.x)>22 or absi(here.y-pos.y)>16:continue
		var flow:=Vector2(int(mark[2]),int(mark[3]))
		var normal:=Vector2(flow.y,-flow.x)
		var center:=Vector2(pos)*16.0+Vector2(8,8)
		for side in [-1,1]:
			var phase:=(frame*2+pos.x*3+pos.y*7+(8 if side<0 else 0))%24
			var point:Vector2=center+normal*6.0*side+flow*(phase-12)
			draw_line(point-3*flow,point,WAVE,1.0)
			draw_rect(Rect2(point,Vector2(2,1)),FROTH)
