extends Node2D
## The street clock, time-gated encounters and the tide all use Alola time.
const Field:=preload("res://core/alola_field.gd")
var world
var h:=-1
var m:=-1
var s:=-1
var timer:=0.0

static func read(flags:Dictionary)->String:
	var hour:=Field.hour(flags)
	var minute:=int(Time.get_time_dict_from_system().minute)
	var period:="白天" if hour>=6 and hour<18 else "夜晚"
	return "阿卡拉岛现在是 %02d:%02d，%s。"%[hour,minute,period]

func _ready()->void:
	name="IslandClock"
	position=Vector2(22,19)
	refresh()

func refresh()->void:
	var now:=Time.get_time_dict_from_system()
	h=Field.hour(world.taken)
	m=now.minute
	s=now.second
	queue_redraw()

func _process(delta:float)->void:
	timer+=delta
	if timer<.25:return
	timer=0.
	refresh()

func hand(f:float,len_px:float,color:Color,width:float)->void:
	var end:=(Vector2.UP.rotated(TAU*f)*len_px).round()
	draw_line(Vector2.ZERO,end,color,width,false)

func _draw()->void:
	hand((h+m/60.)/12.,6.,Color("#283346"),2.)
	hand(m/60.,9.,Color("#303e48"),1.3)
	hand(s/60.,9.,Color("#cb4e49"),1.)
	draw_rect(Rect2(-1,-1,2,2),Color("#705034"))
