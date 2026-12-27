extends Node
## Portrait browser touch deck. Feed the same events as a controller so the
## existing dialogue, focus and warp guards stay in charge of the game.
const BUTTONS:={"up":JOY_BUTTON_DPAD_UP,"down":JOY_BUTTON_DPAD_DOWN,
	"left":JOY_BUTTON_DPAD_LEFT,"right":JOY_BUTTON_DPAD_RIGHT,
	"a":JOY_BUTTON_A,"b":JOY_BUTTON_B,"start":JOY_BUTTON_START}
var callback
var bridge
var docked:=false

func attach(game)->void:
	name="BrowserControls"
	game.add_child(self)
	if not OS.has_feature("web"):return
	bridge=JavaScriptBridge.get_interface("PokeSagaFiles")
	if bridge!=null:callback=JavaScriptBridge.create_callback(deliver)

func ready_title()->void:
	if bridge!=null:
		bridge.ready(OS.is_userfs_persistent(),callback,get_parent().play_settings.mirror==1)

func mirror(flip:bool)->void:
	if bridge!=null:bridge.mirror(flip)

func deliver(args:Array)->void:
	if args.size()!=2 or not is_inside_tree():return
	var key:=str(args[0])
	var pressed:=bool(args[1])
	var game=get_parent()
	if key=="docked":
		if docked==pressed:return
		docked=pressed
		game.controls.clear()
		game._field_fingers.clear()
		game.held_dir=""
		game.run_held=false
		for c in game.touch_layer.get_children():
			if c is Control:c.visible=not docked
		game.ui_layer.get_node("StartKey").visible=game.touch_layer.visible and not docked
		if is_instance_valid(game.start_menu):game.start_menu.set_docked(docked)
		return
	if not BUTTONS.has(key) or (pressed and not docked):return
	var event:=InputEventJoypadButton.new()
	event.device=15
	event.button_index=BUTTONS[key]
	event.pressed=pressed
	Input.parse_input_event(event)
