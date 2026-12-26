extends Node2D
## A map can contain cabins whose original local coordinates must survive
## a save. Show only the occupied cabin, including its walls and door sill.
const SHADE:=Color("171f31")
var host
var views:Array=[]
var window:=Rect2i()

static func room(views:Array,at:Vector2)->Rect2i:
	for r in views:
		var frame:=Rect2i(r[0],r[1],r[2],r[3])
		if frame.has_point(Vector2i(at)):return frame
	return Rect2i()

func _ready()->void:
	z_index=998
	_process(0.)

func _process(_delta:float)->void:
	if not is_instance_valid(host):return
	var pt:Vector2=host.render_pos*16.+Vector2(8,8)
	if window.has_point(Vector2i(pt)):return
	var next:=room(views,pt)
	if next==window:return
	window=next
	queue_redraw()

func _draw()->void:
	if not window.has_area():return
	var w:=window.size.x
	var h:=window.size.y
	var x:=window.position.x
	var y:=window.position.y
	draw_rect(Rect2(x-512,y-384,w+1024,384),SHADE)
	draw_rect(Rect2(x-512,y+h,w+1024,384),SHADE)
	draw_rect(Rect2(x-512,y,512,h),SHADE)
	draw_rect(Rect2(x+w,y,512,h),SHADE)
