extends Control
## An actual field in a temporary viewport. The owning game's overworld,
## its camera and its save position stay together through the whole visit.
const DIRS := {"up":Vector2i.UP, "down":Vector2i.DOWN,
	"left":Vector2i.LEFT, "right":Vector2i.RIGHT}
const INK := Color("#0d2328e6")
const MINT := Color("#9cf5d3")
const GOLD := Color("#ffdc8a")
var game
var field
var port: SubViewport
var title: Button
var action: Button
var leave: Button
var note: Label
var prompt: Label
var buttons := {}
var route: Array[Vector2i] = []
var held := ""
var fingers := {}
var age := 0.0
var note_until := 0.0
var frozen := false
var ended := false
var on_action := Callable()
var on_back := Callable()
var on_step := Callable()
var on_tick := Callable()
var touch_target := Vector2i(-1,-1)

func open(g, title_text: String, leave_text: String) -> void:
	game=g
	g.menu_layer.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	g.panel_open+=1
	g._set_hud_visible(false)
	var holder:=SubViewportContainer.new()
	add_child(holder)
	holder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	holder.mouse_filter=Control.MOUSE_FILTER_IGNORE
	holder.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	port=SubViewport.new()
	port.disable_3d=true
	port.size=Vector2i(480,320)
	port.canvas_item_default_texture_filter=Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	port.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	holder.add_child(port)
	field=load("res://core/world.gd").new()
	port.add_child(field)
	field.taken=g._flags().duplicate()
	title=chip(title_text,Rect2(9,8,152,35))
	leave=chip(leave_text,Rect2(382,8,89,35))
	leave.pressed.connect(handle_back)
	note=caption(Rect2(23,48,434,25),14,GOLD)
	prompt=caption(Rect2(131,283,220,31),13,Color.WHITE)
	for row in g._dpad:
		var key:String=row.key
		var button:Button=g._pad_button(row.btn.text,Vector2(46,46))
		add_child(button)
		button.position=Vector2(12,159)+Vector2(row.off)
		button.action_mode=BaseButton.ACTION_MODE_BUTTON_PRESS
		button.button_down.connect(func():press_dir(key))
		button.button_up.connect(func():release_dir(key))
		buttons[key]=button
	action=g._pad_button("A",Vector2(66,66))
	action.position=Vector2(390,211)
	add_child(action)
	action.pressed.connect(confirm)
	set_meta("choice_back",handle_back)

func chip(value:String,box:Rect2) -> Button:
	var btn:=Button.new()
	btn.text=value
	btn.position=box.position
	btn.size=box.size
	btn.focus_mode=Control.FOCUS_NONE
	btn.add_theme_font_size_override("font_size",14)
	btn.add_theme_color_override("font_color",Color("#f7fff4"))
	for key in ["normal","hover","pressed"]:
		var style:=StyleBoxFlat.new()
		style.bg_color=INK if key=="normal" else Color("#207664")
		style.set_corner_radius_all(10)
		style.set_border_width_all(1)
		style.border_color=Color("#95b9ab9c")
		btn.add_theme_stylebox_override(key,style)
	add_child(btn)
	return btn

func caption(box:Rect2,font:int,ink:Color) -> Label:
	var l:=Label.new()
	l.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size",font)
	l.add_theme_color_override("font_color",ink)
	l.add_theme_color_override("font_outline_color",Color("#0d1821"))
	l.add_theme_constant_override("outline_size",5)
	l.position=box.position
	l.size=box.size
	l.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(l)
	return l

func enter(data:Dictionary, visitors:Array, face:="up") -> void:
	stop()
	field.load_map(data)
	# A service has its own seats. Never copy the full source event
	# actor list, which includes doubles of the player and NPC variants.
	field.npcs=visitors.duplicate(true)
	field._draw_npcs()
	field.facing=face
	field.finish_walk()
	field._sync_player()
	field.cam.force_update_scroll()
	sync()

func message(value:String,seconds:=3.2) -> void:
	note.text=value
	note_until=age+seconds

func ready_for_input() -> bool:
	return not ended and not frozen and visible and is_inside_tree() and game!=null and game.menu_layer.get_child_count()>0 and game.menu_layer.get_child(-1)==self

func stop() -> void:
	held=""
	fingers.clear()
	route.clear()
	touch_target=Vector2i(-1,-1)

func suspend(value:bool) -> void:
	stop()
	frozen=value

func close() -> void:
	if ended:return
	ended=true
	stop()
	hide()
	game.panel_open=maxi(0,game.panel_open-1)
	game._set_hud_visible(true)
	game._guard_warp_input()
	queue_free()

func handle_back() -> void:
	if not ready_for_input():return
	stop()
	if on_back.is_valid():on_back.call()
	else:close()

func confirm() -> void:
	if not ready_for_input() or field.walking:return
	stop()
	if on_action.is_valid():on_action.call()

func press_dir(key:String) -> void:
	if not ready_for_input():return
	stop()
	held=key
	if not field.walking:advance(DIRS[key])

func release_dir(key:String) -> void:
	if held==key:held=""

func advance(direction:Vector2i) -> bool:
	field.running=true
	if field.step(direction):
		return true
	sync()
	return false

func sync() -> void:
	if on_step.is_valid():on_step.call()

func _process(delta:float) -> void:
	if not ready_for_input():return
	age+=delta
	if age>=note_until:note.text=""
	if on_tick.is_valid():on_tick.call(delta)
	if field.walking:
		field.tick_walk(delta)
		if field.walking:return
		sync()
		if not ready_for_input():return
	if held!="":
		advance(DIRS[held])
		return
	for key in game.KEY_MAP:
		if Input.is_physical_key_pressed(key[1]):
			stop()
			advance(DIRS[key[0]])
			return
	if not route.is_empty():
		if not advance(route.pop_front()):stop()
	elif touch_target.x>=0:
		var target:=touch_target
		touch_target=Vector2i(-1,-1)
		var step:Vector2i=target-field.player_pos
		if step in DIRS.values():
			field.facing=DIRS.find_key(step)
			field._sync_player()
			# A tap can change only the facing at a crowded corner.
			# Re-evaluate the target even when no walking step was needed.
			sync()
		confirm()

func _input(event:InputEvent) -> void:
	if not ready_for_input():return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in [KEY_Z,KEY_ENTER,KEY_KP_ENTER,KEY_SPACE]:
			confirm()
			get_viewport().set_input_as_handled()
		elif event.keycode in [KEY_ESCAPE,KEY_X,KEY_BACKSPACE]:
			handle_back()
			get_viewport().set_input_as_handled()
		return
	# Keep the D-pad captured when a thumb slides from one direction
	# to another. Button emulation is used only outside that zone.
	if event is InputEventScreenTouch or event is InputEventScreenDrag:
		var key:=""
		for k in buttons:
			if buttons[k].get_global_rect().has_point(event.position):key=k
		if event is InputEventScreenTouch and not event.pressed:
			if fingers.has(event.index):
				release_dir(fingers[event.index])
				fingers.erase(event.index)
				get_viewport().set_input_as_handled()
		elif key!="" or fingers.has(event.index):
			if key!=fingers.get(event.index,""):
				if key=="":release_dir(fingers[event.index])
				else:press_dir(key)
			fingers[event.index]=key
			get_viewport().set_input_as_handled()

func _gui_input(event:InputEvent) -> void:
	if not ready_for_input():return
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		var world_point:Vector2=port.canvas_transform.affine_inverse()*event.position
		var cell:=Vector2i((world_point/16.0).floor())
		request_path(cell)
		accept_event()

func path_blocked(cell:Vector2i) -> bool:
	return field.blocked_by_terrain(cell) or not field._npc_at(cell).is_empty()

func request_path(target:Vector2i) -> bool:
	# A tap on a wall or a character stops adjacent. Tapping another
	# corner of the screen replaces the previous destination immediately.
	if not ready_for_input():return false
	var start:Vector2i=field.player_pos
	var blocked:bool=path_blocked(target)
	var path:=[start]
	var prev:={start:Vector2i.ZERO}
	var at:=-1
	var dst:=start
	stop()
	while at+1<path.size() and at<1200:
		at+=1
		var c:Vector2i=path[at]
		if (blocked and (target-c) in DIRS.values()) or (not blocked and c==target):
			dst=c
			if blocked:touch_target=target
			while dst!=start:
				route.push_front(prev[dst])
				dst-=Vector2i(prev[dst])
			return true
		for dir in DIRS.values():
			var q:Vector2i=c+dir
			if prev.has(q) or q.x<0 or q.y<0 or q.x>=field.tile_size.x or q.y>=field.tile_size.y:continue
			if path_blocked(q):continue
			prev[q]=dir
			path.append(q)
	message("从这边走不过去",1.2)
	return false
