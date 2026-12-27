extends Control
## Stir by circling the bowl with a finger, or use the large direction buttons.
signal finished(seconds: float, mistakes: int)
signal cancelled
const UI:=preload("res://core/field_ui.gd")
const CENTER := Vector2(240,144)
const WOOD:=Color("#613b37")
const CLAY:=Color("#f8ddb1")
var turns:Array[Button]=[]
var remaining:Label
var percent:Label
var elapsed:=0.0
var last_stir:=0.0
var revolutions:=0.0
var mistakes:=0
var last_angle:=0.0
var dragging:=false
var direction:=1
var switch_at:=4.0
var next_check:=3.0
var swirl:=0.0
var active:=false
var info:Label

func start(ingredient:String="树果") -> void:
	active=true
	mouse_filter=Control.MOUSE_FILTER_STOP
	var exit:=UI.button("收回树果",handle_back)
	exit.name="Return"
	UI.place(self,exit,10,7,86,36)
	UI.center(self,"宝芬料理屋",20,UI.CARD,127,5,226,36)
	var name_tag:=UI.center(self,ingredient,14,CLAY,353,6,115,36)
	name_tag.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	UI.center(self,"剩余时间",13,WOOD,16,91,114,22)
	remaining=UI.center(self,"65 秒",21,WOOD,16,110,114,37)
	UI.center(self,"完成度",13,WOOD,350,91,114,22)
	percent=UI.center(self,"0%",21,WOOD,350,110,114,37)
	info=UI.center(self,"",15,UI.CARD,0,231,480,26)
	for i in 2:
		var sign_dir := 1 if i==1 else -1
		var b:=UI.button("顺时针 ↻" if i==1 else "↺ 逆时针",stir.bind(sign_dir*0.7))
		UI.place(self,b,14+i*230,261,222,49)
		turns.append(b)
	update_turn()

func update_turn()->void:
	info.text="沿碗边%s画圈，或连点下方绿键"%("顺时针" if direction==1 else "逆时针")
	for i in turns.size():
		UI.style_button(turns[i],i==(1 if direction==1 else 0))
		turns[i].add_theme_font_size_override("font_size",17)
	queue_redraw()

func handle_back()->void:
	if not active:return
	active=false
	cancelled.emit()

func _gui_input(event: InputEvent) -> void:
	var pos: Vector2
	if event is InputEventMouseButton or event is InputEventScreenTouch:
		pos=event.position
		dragging=event.pressed and pos.distance_to(CENTER)<90
		if dragging:last_angle=(pos-CENTER).angle()
	elif dragging and (event is InputEventMouseMotion or event is InputEventScreenDrag):
		pos=event.position
		if pos.distance_to(CENTER)<18 or pos.distance_to(CENTER)>96:return
		var angle: float=(pos-CENTER).angle()
		stir(wrapf(angle-last_angle,-PI,PI));last_angle=angle

func stir(delta: float) -> void:
	if not active or absf(delta)<0.012:return
	swirl+=delta
	if signf(delta)==signi(direction):
		revolutions+=minf(absf(delta),0.9)/TAU
	else:
		if elapsed-last_stir>0.22:mistakes+=1
	last_stir=elapsed
	queue_redraw()

func _process(dt: float) -> void:
	if not active:return
	elapsed+=dt
	if elapsed>=next_check:
		if elapsed-last_stir>2.6:mistakes+=1
		next_check+=3.0
	if revolutions>=switch_at:
		direction=-direction;switch_at+=3.0
		update_turn()
	percent.text="%d%%"%mini(100,int(revolutions*100/13))
	remaining.text="%d 秒"%maxi(0,ceili(65-elapsed))
	if revolutions>=13 or elapsed>=65:
		active=false
		finished.emit(clampf(elapsed,25,65),mistakes)

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),WOOD)
	for y in range(50,229,20):
		draw_rect(Rect2(0,y,480,19),Color("#b8754b") if y%40==10 else Color("#ba7a54"))
		for x in range((y*11)%103-28,480,104):draw_rect(Rect2(x,y+8,38,2),Color("#ab704a"))
	for x in [16,350]:
		draw_style_box(UI.box(CLAY,WOOD,7),Rect2(x,81,114,75))
	for x in [35,379]:
		for i in 4:
			draw_rect(Rect2(x+i*17,170+(i%2)*5,12,6),Color("#854737"))
			draw_rect(Rect2(x+i*17,170+(i%2)*5,12,3),CLAY)
	draw_circle(CENTER+Vector2(0,4),80,WOOD)
	draw_circle(CENTER,79,Color("#d19a6f"))
	draw_circle(CENTER,74,Color("#f6e2c6"))
	draw_circle(CENTER,64,Color("#ac6356").lerp(Color("#e5b67e"),clampf(revolutions/13.0,0,1)))
	for i in 5:
		draw_arc(CENTER,18+i*9,swirl+i*0.75,swirl+i*0.75+2.65,28,Color("#f2d3a2"),3)
	var tip:=CENTER+Vector2.from_angle(swirl)*40
	var p:=tip+Vector2(35,-37)
	draw_circle(tip,9,Color("#7d4b39"))
	draw_line(tip,p,Color("#7d4b39"),9,true)
	draw_line(tip,p,Color("#e39c65"),4,true)
	draw_arc(CENTER,69,-PI*.5,TAU*clampf(revolutions/13.,0.,1.)-PI*.5,72,UI.GREEN,4)
	for i in 7:
		var a: float=i*TAU/7.-PI*.5
		var at:=CENTER+Vector2.from_angle(a)*50.
		draw_polyline(PackedVector2Array([at+Vector2(-5,-6*direction).rotated(a),at,at+Vector2(5,-6*direction).rotated(a)]),UI.CARD,2.)
