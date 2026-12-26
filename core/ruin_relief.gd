extends Node2D
## The door plates, pavement and touch controls share the same ten sockets.
const Puzzle=preload("res://scenes/galar_ruin_lamps.gd")
const GOLD:=Color("#ffce68")
const ROSE:=Color("#fc929e")
var world
var door:=false
var chosen:=-1
var lit:Array=[]

func _ready()->void:
	name="RuinTablets" if door else "RuinLamps"
	sync()

func sync()->void:
	var sid:=int(world.taken.get("dlc_last_giant",0))
	if sid==chosen:return
	chosen=sid
	lit=Puzzle.ELECTRIC if sid==894 else Puzzle.DRAGON if sid==895 else [5]
	queue_redraw()

func _process(_delta:float)->void:
	sync()

func _draw()->void:
	var tint:=ROSE if chosen==895 else GOLD
	for i in Puzzle.SPOTS.size():
		var at:=Vector2(Puzzle.SPOTS[i])
		if door:
			for j in 2:
				var c:Color=GOLD if j==0 else ROSE
				var cell:=Vector2(5+j*55,29)+at*3.0
				if i not in [Puzzle.ELECTRIC,Puzzle.DRAGON][j]:c=Color("#565065")
				draw_rect(Rect2(cell,Vector2(2,2)),c)
			continue
		var pos:=Vector2(8,7)+at*16.
		draw_circle(pos,6,Color("#272538"))
		draw_circle(pos,5,Color("#aaa5aa"))
		draw_circle(pos+Vector2.UP,4,Color("#41455b"))
		draw_circle(pos,3,tint if i in lit else Color("#626072"))
		draw_rect(Rect2(pos+Vector2(-2,-2),Vector2(3,1)),Color("#fff8cb") if i in lit else Color("#888597"))
	if door:
		draw_circle(Vector2(39,38),3,tint)
		draw_rect(Rect2(38,36,2,2),Color("#fff9e4"))
