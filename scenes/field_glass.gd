extends Control
## The telescope borrows the viewport, never the player, map or journey.
## Keeping the walking camera in place also preserves its edge clamps.

var game
var points:Array
var lens:Camera2D
var index:=0
var title:Label
var caption:Label
const INK:=Color("#182d3a")
const FOAM:=Color("#fff7db")
const BRASS:=Color("#fed080")
const GREEN:=Color("#55cebc")

func key(label:String,rect:Rect2,callback:Callable)->Button:
	var button:=Button.new()
	button.text=label
	button.position=rect.position
	button.size=rect.size
	button.focus_mode=Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size",14 if label=="返回" else 23)
	for style in ["normal","hover","pressed"]:
		var plate:=StyleBoxFlat.new()
		plate.bg_color=Color("#26796f") if style=="pressed" else Color("#214554")
		plate.border_color=BRASS if style=="pressed" else Color("#598489")
		plate.set_border_width_all(1)
		plate.set_corner_radius_all(6)
		button.add_theme_stylebox_override(style,plate)
		button.add_theme_color_override("font_color",FOAM)
	button.pressed.connect(callback)
	add_child(button)
	return button

func line(y:int,sz:int,tint:Color)->Label:
	var label:=Label.new()
	label.size=Vector2(size.x-120,23)
	label.position=Vector2(60,y)
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size",sz)
	label.add_theme_color_override("font_color",tint)
	label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(label)
	return label

func inspect(owner_game,views:Array)->void:
	game=owner_game
	name="FieldGlass"
	points=views
	game.menu_layer.add_child(self)
	game.panel_open+=1
	game._set_hud_visible(false)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	lens=Camera2D.new()
	game.world.add_child(lens)
	lens.make_current()
	var bottom:=int(size.y)-52
	title=line(bottom-2,15,BRASS)
	caption=line(bottom+21,13,FOAM)
	key("返回",Rect2(size.x-67,8,59,38),handle_back)
	key("‹",Rect2(8,bottom,44,44),turn.bind(-1)).name="Previous"
	key("›",Rect2(size.x-52,bottom,44,44),turn.bind(1)).name="Next"
	turn(0)

func turn(delta:int)->void:
	if not visible or not is_instance_valid(lens):return
	if delta:game.snd.play_sfx("select")
	index=posmod(index+delta,points.size())
	var point:Array=points[index]
	var zoom:=float(point[2])
	game.world.set_meta("lookout_cell",Vector2i(point[0],point[1]))
	lens.zoom=Vector2.ONE*zoom
	lens.position=((Vector2(point[0],point[1])*16.+Vector2(8,8))*zoom+Vector2(0,25)).round()/zoom
	lens.force_update_scroll()
	title.text=point[3]
	caption.text=point[4]
	queue_redraw()

func _draw()->void:
	# Finder marks leave the entire centre open, even on short screens.
	var frame:=Vector2(size.x,size.y-60)
	draw_rect(Rect2(0,frame.y,size.x,60),INK)
	draw_rect(Rect2(0,frame.y,size.x,2),GREEN)
	for x in [0.,frame.x]:
		for y in [0.,frame.y]:
			var v:=Vector2(x,y)
			var dx:=Vector2.RIGHT if x==0 else Vector2.LEFT
			var dy:=Vector2.DOWN if y==0 else Vector2.UP
			draw_colored_polygon([v,v+dx*65.,v+dx*24.+dy*21.,v+dy*60.],Color(INK,.75))
			draw_colored_polygon([v,v+dx*44.,v+dx*15.+dy*14.,v+dy*44.],INK)
	var off:=int((size.x-15*points.size())*.5)
	draw_rect(Rect2(off-8,0,points.size()*15+15,18),INK)
	for i in points.size():
		draw_rect(Rect2(off+i*15+2,6,10,5),BRASS if i==index else Color("#567885"))

func _input(event:InputEvent)->void:
	if not visible or not event.is_pressed() or event.is_echo():return
	if event.is_action_pressed("ui_left"):
		turn(-1)
	elif event.is_action_pressed("ui_right") or event.is_action_pressed("ui_accept"):
		turn(1)
	else:return
	get_viewport().set_input_as_handled()

func release_lens()->void:
	if game.world.has_meta("lookout_cell"):game.world.remove_meta("lookout_cell")
	if not is_instance_valid(lens):return
	lens.enabled=false
	lens.queue_free()
	lens=null
	if is_instance_valid(game.world.cam):game.world.cam.make_current()

func handle_back()->void:
	if not visible:return
	hide()
	game.snd.play_sfx("select")
	release_lens()
	game.panel_open=maxi(game.panel_open-1,0)
	game._set_hud_visible(game.panel_open==0)
	queue_free()

func _exit_tree()->void:
	if is_instance_valid(game) and is_instance_valid(game.world):release_lens()
