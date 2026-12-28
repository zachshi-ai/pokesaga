extends Control
## The field menu keeps the map visible behind Emerald's original window frame.
signal chosen(command: String)
signal closed

const UI := preload("res://core/field_ui.gd")
const FRAME := preload("res://assets/emerald/ui/menu_frame.png")
const MAIN := ["图鉴", "队伍", "背包", "电脑", "工具", "存档", "设置", "退出菜单"]
const TOOLS := ["骑行", "秘传"]
const INK := Color("#30483e")
const PAPER := Color("#fffee9")
const WINDOW_X := 307
const WINDOW_Y := 42
const WINDOW_WIDTH := 166
var row_height:=32
var docked:=false
var can_travel:=false
var riding:=false
var local_ride:=false
var badge_line:Label
var journey_key:Button
var address:Label
var coordinates:Label
var summary:PanelContainer
var current:ColorRect

var has_fusion := false
var unova_memory := false
var kalos_invert := false
var kalos_opowers := false
var alola_pelago := false
var alola_editions := false
var registered:=""
var tools_open := false
var selected := 0
var pending_command:=""
var rows: Array[Button] = []
var frame: NinePatchRect
var cursor: Polygon2D

static func start_key(callback: Callable) -> Button:
	var key := UI.button("START", callback)
	key.name = "StartKey"
	key.focus_mode = Control.FOCUS_NONE
	key.add_theme_font_size_override("font_size", 14)
	for state in ["normal", "hover", "pressed"]:
		var fill := Color("#234943e8") if state == "normal" else Color("#366752")
		var style := UI.box(fill, Color("#bad9ae"), 5)
		style.set_border_width_all(2)
		key.add_theme_stylebox_override(state, style)
		key.add_theme_color_override("font_color" if state == "normal" else "font_" + state + "_color", PAPER)
	key.position = Vector2(400, 4)
	key.size = Vector2(70, 36)
	return key

func set_docked(on:bool)->void:
	if on==docked:return
	docked=on
	if is_visible_in_tree():_populate(selected)

func setup(in_center:bool, external_pad:=false) -> void:
	docked=external_pad
	has_fusion = in_center
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var outside := Button.new()
	outside.name = "MapOutside"
	outside.flat = true
	outside.focus_mode = Control.FOCUS_NONE
	for state in ["normal", "hover", "pressed"]:
		outside.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	add_child(outside)
	outside.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	outside.pressed.connect(func(): closed.emit())
	add_child(start_key(func(): closed.emit()))
	frame = NinePatchRect.new()
	frame.name = "MenuFrame"
	frame.texture = FRAME
	frame.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	frame.axis_stretch_horizontal = NinePatchRect.AXIS_STRETCH_MODE_TILE
	frame.axis_stretch_vertical = NinePatchRect.AXIS_STRETCH_MODE_TILE
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		frame.set_patch_margin(side, 8)
	frame.mouse_filter = Control.MOUSE_FILTER_STOP
	frame.position = Vector2(WINDOW_X, WINDOW_Y)
	add_child(frame)
	cursor = Polygon2D.new()
	cursor.color = INK
	cursor.polygon = PackedVector2Array([Vector2(0,0), Vector2(3,0), Vector2(3,2),
		Vector2(5,2), Vector2(5,4), Vector2(7,4), Vector2(7,6), Vector2(5,6),
		Vector2(5,8), Vector2(3,8), Vector2(3,10), Vector2(0,10)])
	cursor.z_index = 1
	frame.add_child(cursor)
	current=ColorRect.new()
	current.color=Color("#d9efe0")
	current.mouse_filter=Control.MOUSE_FILTER_IGNORE
	frame.add_child(current)
	_populate(0)

func show_field_status(location: String, cell: Vector2i, money: int, progress: String) -> void:
	if not summary:
		summary=PanelContainer.new()
		summary.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var slab:=UI.box(Color("#163f39ea"),Color("#b6d5bc"),4)
		slab.content_margin_left=11
		slab.content_margin_right=67
		slab.content_margin_top=6
		slab.content_margin_bottom=6
		summary.add_theme_stylebox_override("panel",slab)
		add_child(summary)
		var lines:=VBoxContainer.new()
		lines.mouse_filter=Control.MOUSE_FILTER_IGNORE
		lines.add_theme_constant_override("separation",1)
		summary.add_child(lines)
		var top:=HBoxContainer.new()
		top.mouse_filter=Control.MOUSE_FILTER_IGNORE
		top.add_theme_constant_override("separation",6)
		lines.add_child(top)
		address=UI.label("",14,PAPER)
		address.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		address.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		coordinates=UI.label("",11,Color("#d9f0de"))
		badge_line=UI.label("",12,Color("#fbe99b"))
		top.add_child(address)
		top.add_child(coordinates)
		lines.add_child(badge_line)
		journey_key=UI.button("旅程 ›",func():chosen.emit("旅程"),true)
		journey_key.name="Journey"
		journey_key.focus_mode=Control.FOCUS_NONE
		journey_key.accessibility_name="查看旅程、徽章和名人堂"
		add_child(journey_key)
	address.text=location
	badge_line.text="%s   ¥%d"%[progress,money]
	# The two Unova captions can coincide with a seven-digit balance.
	var font:=badge_line.get_theme_font("font")
	var width:=font.get_string_size(badge_line.text,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x
	var height_px:=11 if width>206 else 12
	badge_line.add_theme_font_size_override("font_size",height_px)
	badge_line.clip_text=true
	width=font.get_string_size(badge_line.text,HORIZONTAL_ALIGNMENT_LEFT,-1,height_px).x
	coordinates.text="(%d, %d)"%[cell.x,cell.y]
	var top_width:=address.get_theme_font("font").get_string_size(location,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x+coordinates.get_minimum_size().x+6
	summary.custom_minimum_size=Vector2(clampf(maxf(width,top_width)+82.,235.,288.),56.)
	summary.reset_size()
	summary.position=Vector2(8,312-summary.size.y)
	journey_key.position=summary.position+Vector2(summary.size.x-62,6)
	journey_key.size=Vector2(56,summary.size.y-12)

func _populate(focus_row: int) -> void:
	for b in rows:
		frame.remove_child(b)
		b.queue_free()
	rows.clear()
	var labels: Array = TOOLS.duplicate() if tools_open else MAIN
	if tools_open:
		if can_travel:labels.push_front("地区转移")
		if local_ride:labels.erase("骑行")
		if unova_memory: labels.append("回忆链接")
		if kalos_opowers:labels.append("Ｏ力量")
		if alola_pelago:labels.append("宝可度假地")
		if alola_editions:labels.append("阿罗拉版本")
		if kalos_invert:labels.append("倒转掌机")
		if registered!="":labels.append("快捷道具")
		if has_fusion:
			labels.append("融合")
		labels.append("修改器")
		labels.append("返回")
	get_node("StartKey").visible=not docked
	frame.position.y=4 if docked else WINDOW_Y
	row_height=mini(42,floori(296.0/labels.size())) if docked else mini(36,floori(254.0/labels.size()))
	frame.size = Vector2(WINDOW_WIDTH, 16 + labels.size() * row_height)
	current.size=Vector2(WINDOW_WIDTH-16,row_height-2)
	for i in labels.size():
		var b := Button.new()
		b.text = labels[i]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.accessibility_name=b.text
		if b.text=="骑行" and riding:b.accessibility_name="下车"
		if b.text=="秘传" and local_ride:b.accessibility_name="骑行宝可梦"
		if b.text=="快捷道具":b.accessibility_name=registered
		b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		b.add_theme_font_size_override("font_size", 16)
		for state in ["normal", "hover", "pressed", "focus"]:
			var style := StyleBoxFlat.new()
			style.bg_color = Color.TRANSPARENT if state in ["normal", "focus"] else Color("#dfefdc")
			style.content_margin_left = 45
			b.add_theme_stylebox_override(state, style)
		for color in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
			b.add_theme_color_override(color, INK)
		b.focus_entered.connect(_show_cursor.bind(i))
		b.pressed.connect(_activate.bind(i))
		rows.append(b)
		UI.place(frame, b, 8, 8 + i * row_height, WINDOW_WIDTH - 16, row_height)
		UI.place(b,UI.glyph(UI.COMMANDS.get(b.text,13)),17,(row_height-20)*.5,20,20)
		if b.text in ["工具","设置"]:
			UI.center(b,"›",19,UI.GREEN,125,0,18,row_height)
		if b.text=="骑行" and riding:
			UI.center(b,"下车",12,UI.GREEN,96,0,46,row_height)
		if b.text=="秘传" and local_ride:
			UI.center(b,"骑行",12,UI.GREEN,96,0,46,row_height)
		if b.text=="快捷道具":
			b.clip_text=true
			b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
			b.add_theme_font_size_override("font_size",12)
			b.text=""
			b.set_meta("command","快捷道具")
			var name_tag:=UI.label(registered,13,INK)
			name_tag.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
			UI.place(b,name_tag,45,0,102,row_height)
	_focus(focus_row)

func _show_cursor(index: int) -> void:
	selected = index
	cursor.position = Vector2(14, 8 + index * row_height + (row_height - 10) * .5)
	current.position=Vector2(8,9+index*row_height)

func _focus(index: int) -> void:
	_show_cursor(wrapi(index, 0, rows.size()))
	rows[selected].grab_focus()

func resume() -> void:
	# Focus may move during a deferred close or while rotating the display.
	# Also, registering a shortcut can add a row before the next one opens.
	var previous:=pending_command if pending_command!="" else str(rows[selected].get_meta("command",rows[selected].text))
	pending_command=""
	show()
	_populate(mini(selected,rows.size()-1))
	for i in rows.size():
		if rows[i].get_meta("command",rows[i].text)==previous:
			_focus(i)
			break

func _activate(index: int) -> void:
	_show_cursor(index)
	var command: String = rows[index].get_meta("command",rows[index].text)
	match command:
		"工具":
			tools_open = true
			_populate(0)
		"返回", "退出菜单":
			handle_back()
		_:
			pending_command=command
			chosen.emit(command)

func handle_back() -> void:
	if tools_open:
		tools_open = false
		_populate(MAIN.find("工具"))
	else:
		closed.emit()

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree() or not (event is InputEventKey or event is InputEventJoypadButton) or not event.is_pressed():
		return
	var key: int = event.keycode if event is InputEventKey else KEY_NONE
	var pad: int = event.button_index if event is InputEventJoypadButton else JOY_BUTTON_INVALID
	if event.is_action_pressed("ui_up", true) or key == KEY_W or pad == JOY_BUTTON_DPAD_UP:
		_focus(selected - 1)
	elif event.is_action_pressed("ui_down", true) or key == KEY_S or pad == JOY_BUTTON_DPAD_DOWN:
		_focus(selected + 1)
	elif event.is_action_pressed("ui_left") or key==KEY_A or pad==JOY_BUTTON_DPAD_LEFT:
		if tools_open:handle_back()
		elif not event.is_echo():chosen.emit("旅程")
	elif not tools_open and rows[selected].text=="工具" and (event.is_action_pressed("ui_right") or key==KEY_D):
		_activate(selected)
	elif event.is_echo():
		return
	elif event.is_action_pressed("ui_cancel") or key == KEY_X or pad == JOY_BUTTON_B:
		handle_back()
	elif pad == JOY_BUTTON_START:
		closed.emit()
	elif event.is_action_pressed("ui_accept") or key == KEY_Z or pad == JOY_BUTTON_A:
		_activate(selected)
	else:
		return
	get_viewport().set_input_as_handled()
