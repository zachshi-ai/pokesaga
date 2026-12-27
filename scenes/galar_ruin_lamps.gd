extends Control
## Touch adaptation of the ten switch floor. The reliefs show the two seven-light patterns.
signal solved(species: int)
signal cancelled
const SPOTS: Array[Vector2i]=[Vector2i(2,0),Vector2i(1,1),Vector2i(3,1),Vector2i(0,2),Vector2i(1,2),Vector2i(2,2),Vector2i(3,2),Vector2i(4,2),Vector2i(1,3),Vector2i(3,3)]
const ELECTRIC := [1,2,3,5,7,8,9]
const DRAGON := [0,1,2,4,5,6,8]
var lamps: Array[Button]
var hint: Label

func caption(parent: Control,words: String,at: Vector2,font_size: int)->Label:
	var label:=Label.new()
	label.text=words
	label.position=at
	label.add_theme_font_size_override("font_size",font_size)
	parent.add_child(label)
	return label

func command(words: String,at: Vector2,extent: Vector2)->Button:
	var button:=Button.new()
	button.text=words
	button.position=at
	button.size=extent
	button.add_theme_font_size_override("font_size",15)
	add_child(button)
	return button

var count:Label
const METAL:=Color("#89979f")
const INK:=Color("#172038")
const SUN:=Color("#ffcd6f")
const DUSK:=Color("#ff9a96")
const INSTRUCTION:="照一侧石壁的纹样点亮七盏灯，再检查石像。"

func face(fill:Color,edge:Color,highlight:Color)->StyleBoxFlat:
	var box:=StyleBoxFlat.new()
	box.bg_color=fill
	box.border_color=edge
	box.set_border_width_all(2)
	box.set_corner_radius_all(4)
	box.shadow_size=2
	box.shadow_offset=Vector2(0,2)
	box.shadow_color=highlight
	box.anti_aliasing=false
	return box

func detail(b:Button,on:Color)->void:
	var normal:=face(Color("#303e59"),METAL,INK)
	var down:=face(on,Color("#ffedb8"),Color("#96523c"))
	b.add_theme_stylebox_override("normal",normal)
	b.add_theme_stylebox_override("hover",face(Color("#435675"),Color("#beddeb"),INK))
	b.add_theme_stylebox_override("focus",StyleBoxEmpty.new())
	b.add_theme_stylebox_override("pressed",down)
	b.add_theme_stylebox_override("hover_pressed",down)
	b.add_theme_color_override("font_pressed_color",INK)
	b.add_theme_color_override("font_hover_pressed_color",INK)
	b.add_theme_color_override("font_color",Color("#ebf6e0"))

func _draw()->void:
	draw_rect(Rect2(0,0,480,320),INK)
	for y in range(0,320,12):
		for x in range(-32+(y%24)*2,480,44):
			draw_rect(Rect2(x,y,43,11),Color("#28334b"))
			draw_rect(Rect2(x,y,42,1),Color("#38405a"))
	for frame in [Rect2(8,63,251,212),Rect2(267,63,204,139)]:
		draw_style_box(face(Color("#1e2941"),Color("#758696"),INK),frame)
		for x in [frame.position.x+6,frame.end.x-7]:
			for y in [frame.position.y+6,frame.end.y-7]:
				draw_rect(Rect2(x,y,3,3),SUN)
	for j in 2:
		var origin:=Vector2(289+j*96,117)
		for i in SPOTS.size():
			var where:=origin+Vector2(SPOTS[i])*15.
			var c:Color=(SUN if j==0 else DUSK) if i in [ELECTRIC,DRAGON][j] else Color("#48546a")
			draw_circle(where,6,INK)
			draw_circle(where+Vector2.UP,5,c)
			draw_rect(Rect2(where+Vector2(-2,-4),Vector2(4,1)),c.lightened(.38))
	draw_rect(Rect2(17,285,446,2),Color("#718292"))
	for i in range(5):
		draw_rect(Rect2(186+i*26,283,6,6),SUN if i==2 else METAL)

func refresh_count()->void:
	count.text="点亮 %d / 7"%lamps.filter(func(b):return b.button_pressed).size()
	hint.text=INSTRUCTION

func _ready()->void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	caption(self,"抉择遗迹",Vector2(14,3),22)
	hint=caption(self,INSTRUCTION,Vector2(16,35),14)
	count=caption(self,"",Vector2(372,12),16)
	count.add_theme_color_override("font_color",SUN)
	for i in SPOTS.size():
		var pos:=Vector2(SPOTS[i])
		var b:=command("○",Vector2(17,76)+pos*Vector2(47,47),Vector2(44,44))
		b.name="Lamp"+str(i+1)
		b.add_theme_font_size_override("font_size",22)
		detail(b,SUN)
		b.toggle_mode=true
		b.toggled.connect(func(on):
			b.text="●" if on else "○"
			refresh_count())
		lamps.append(b)
	for j in 2:
		var label:=caption(self,["电纹","龙首"][j],Vector2(302+j*96,78),17)
		label.add_theme_color_override("font_color",SUN if j==0 else DUSK)
	var inspect:=command("检查石像",Vector2(268,213),Vector2(120,54))
	var leave:=command("离开",Vector2(395,213),Vector2(76,54))
	detail(inspect,SUN)
	detail(leave,DUSK)
	inspect.pressed.connect(check)
	leave.pressed.connect(handle_back)
	refresh_count()

func handle_back()->void:
	if not is_queued_for_deletion():cancelled.emit()

func check()->void:
	if is_queued_for_deletion():return
	var lit: Array=[]
	for i in lamps.size():
		if lamps[i].button_pressed:lit.append(i)
	if lit==ELECTRIC:solved.emit(894)
	elif lit==DRAGON:solved.emit(895)
	else:hint.text="石像没有回应。再次触碰亮灯可以熄灭。"

func _unhandled_input(event: InputEvent)->void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		handle_back()
