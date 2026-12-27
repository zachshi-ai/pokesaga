extends RefCounted
## The title, modal windows and overworld share the same confirm/back keys.
## Never translate letters while typing in a search box or number field.
const PAD_DIRS:={JOY_BUTTON_DPAD_UP:"up",JOY_BUTTON_DPAD_DOWN:"down",
	JOY_BUTTON_DPAD_LEFT:"left",JOY_BUTTON_DPAD_RIGHT:"right"}
const SIDES:=["ui_left","ui_up","ui_right","ui_down"]
var run_buttons:Dictionary={}
var pad_walk:Dictionary={}

func clear()->void:
	run_buttons.clear()
	pad_walk.clear()

func stop_walking()->void:
	pad_walk.clear()

func running()->bool:
	return not run_buttons.is_empty()

func direction()->String:
	if pad_walk.is_empty():return ""
	return pad_walk.values().back()

static func scope(game)->Control:
	if is_instance_valid(game.settings_page):return game.settings_page
	if is_instance_valid(game.title_screen):
		if is_instance_valid(game.title_screen.storage):return game.title_screen.storage
		if is_instance_valid(game.title_screen.confirmation):return game.title_screen.confirmation
		return game.title_screen
	if is_instance_valid(game.active_battle):return game.active_battle
	if not game._dialogs.is_empty():return game._dialogs.back()
	for i in range(game.menu_layer.get_child_count()-1,-1,-1):
		var child=game.menu_layer.get_child(i)
		if child is Control and child.visible and not child.is_queued_for_deletion():return child
	return null

static func top_panel(view:Control)->Control:
	if not view:return null
	for i in range(view.get_child_count()-1,-1,-1):
		var layer:=view.get_child(i)
		if layer is Control and layer.visible and layer.get_child_count()>0 and layer.has_meta("menu_sheet") and not layer.is_queued_for_deletion():
			return layer
	return view

static func first(panel:Control)->Button:
	var extra: Button
	for item in panel.find_children("*","Button",true,false):
		if not item.is_visible_in_tree() or item.disabled or item.focus_mode==Control.FOCUS_NONE:continue
		if item.name in ["Return","Close"] or item.text in ["返回","取消","关闭","‹ 返回"]:
			if not extra:extra=item
			continue
		return item
	return extra

static func accessible(panel:Control,target:Control)->bool:
	return target and target.is_visible_in_tree() and panel.is_ancestor_of(target) and not target.is_queued_for_deletion()

static func start_focus(panel:Control)->void:
	var choice:=first(panel)
	if choice:choice.grab_focus()

static func nav(game,event:InputEvent,key:int,back:bool,confirm:bool)->bool:
	var focus:Control=game.get_viewport().gui_get_focus_owner()
	if focus is LineEdit:
		if event.is_action_pressed("ui_cancel"):
			focus.release_focus()
			if DisplayServer.has_feature(DisplayServer.FEATURE_VIRTUAL_KEYBOARD):DisplayServer.virtual_keyboard_hide()
			return true
		return false
	if back:
		if is_instance_valid(game.settings_page):
			game.settings_page.handle_back()
		elif is_instance_valid(game.title_screen):
			if is_instance_valid(game.title_screen.confirmation) or is_instance_valid(game.title_screen.storage):
				game.title_screen.handle_back()
		else:game._on_back()
		return true
	var side:=-1
	for i in SIDES.size():
		if event.is_action_pressed(SIDES[i],true):side=i
	if not confirm and side<0:return false
	var window:=scope(game)
	if not window:return false
	if not game._dialogs.is_empty() and window==game._dialogs.back():
		if not window.is_waiting_answer():
			if confirm:game._on_action()
			return true
		if not accessible(window,focus):
			window.btn_no.grab_focus()
			if side<0:return true
			focus=window.btn_no
		if side>=0:
			if side in [SIDE_LEFT,SIDE_TOP]:window.btn_yes.grab_focus()
			else:window.btn_no.grab_focus()
			return true
	var panel:=top_panel(window)
	if not accessible(panel,focus):
		start_focus(panel)
		return true
	if side>=0:
		var next:=focus.find_valid_focus_neighbor(side)
		if not accessible(panel,next):return true
		next.grab_focus()
		return true
	# Enter and Space use the Godot GUI action. Confirm the focused button
	# directly for Z and for controllers that have no OS-level A binding.
	var button_a:bool=event is InputEventJoypadButton and event.button_index==JOY_BUTTON_A
	if key!=KEY_Z and not button_a:return false
	if focus is Button and not focus.disabled:
		if focus.toggle_mode:focus.button_pressed=not focus.button_pressed
		focus.pressed.emit()
	return true

func route(game,event:InputEvent)->bool:
	if not (event is InputEventKey or event is InputEventJoypadButton):return false
	var key:int=event.keycode if event is InputEventKey else KEY_NONE
	var joy:int=event.button_index if event is InputEventJoypadButton else JOY_BUTTON_INVALID
	var token:=str(event.device)+":"+str(joy)+":"+str(key)
	if not event.is_pressed():
		run_buttons.erase(token)
		pad_walk.erase(token)
		return false
	var echo:=event.is_echo()
	var back:bool=key in [KEY_X,KEY_ESCAPE] or event.is_action_pressed("ui_cancel") or joy==JOY_BUTTON_B
	var confirm:bool=key in [KEY_Z,KEY_SPACE,KEY_ENTER,KEY_KP_ENTER] or event.is_action_pressed("ui_accept") or joy==JOY_BUTTON_A
	if game.panel_open>0 or is_instance_valid(game.title_screen) or is_instance_valid(game.active_battle):
		if echo and (back or confirm):return false
		return nav(game,event,key,back,confirm)
	if not is_instance_valid(game.world) or not game.world.visible or echo:return false
	if key in [KEY_ENTER,KEY_KP_ENTER,KEY_ESCAPE] or joy==JOY_BUTTON_START:
		game._toggle_start_menu()
		return true
	if not game.world.pending_warp.is_empty():return true
	if joy in PAD_DIRS:
		var dir:String=PAD_DIRS[joy]
		pad_walk[token]=dir
		game._move(dir)
		return true
	if confirm:
		game._on_action()
		return true
	if key==KEY_SHIFT or joy==JOY_BUTTON_B:
		game.world.seat.stand(game.world)
		run_buttons[token]=true
		return true
	if key==KEY_X:
		game._on_back()
		return true
	return false
