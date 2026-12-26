extends Node2D
## The narrow brass hand sweeps the same local day used for the field
## stones. Paint once a minute and briefly animate the active prism.
var minute:=-1
var lit:=false
var interval:=0.
var phase:=0

static func stone_hour(hour:int=-1)->bool:
	return (int(Time.get_time_dict_from_system().hour) if hour<0 else hour)==20

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	_process(0.)

func _process(delta:float)->void:
	interval-=delta
	if interval>0:return
	var t:=Time.get_time_dict_from_system()
	show_time(t.hour,t.minute)
	interval=.125 if lit else 1.

func show_time(hour:int,part:int)->void:
	var n:=60*hour+part
	if n==minute and not lit:return
	minute=n
	lit=stone_hour(hour)
	phase=(phase+1)%16
	queue_redraw()

func _draw()->void:
	if minute<0:return
	var a:=PI*(1.-minute/1440.)
	var tip:=Vector2(cos(a)*97,sin(a)*55).round()
	var ink:=Color("493354")
	draw_line(Vector2.ZERO,tip,ink,4)
	draw_line(Vector2.ZERO,tip,Color("ffe9a0"),1.6)
	draw_circle(Vector2.ZERO,4,ink)
	draw_circle(Vector2.ZERO,2,Color("ffc475"))
	draw_circle(tip,3,Color("f64d82"))
	if not lit:return
	for i in 5:
		var u:=Vector2(-33+i*16,-62-posmod(phase*4+i*32,76))
		var h:=1+posmod(phase+i*3,5)
		draw_line(u-Vector2(h,0),u+Vector2(h,0),Color("ffe299"),2)
		draw_line(u-Vector2(0,h),u+Vector2(0,h),Color("fff4ca"),2)
	for radius in range(23,6,-4):
		draw_circle(Vector2(0,-29),radius+sin(phase*PI/8.)*3,Color("ffb0a7",.18))
	draw_circle(Vector2(0,-29),6,Color("fff8c9"))
