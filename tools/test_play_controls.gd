extends "res://tools/test_menu_tour.gd"
## Left and right hands, fresh/continue, keyboard-only field interaction,
## gamepad walking and cancellation. No writes to the regular user slot.
const Prefs:=preload("res://core/play_options.gd")
var answers:=[]
var physical:=0

func change(name:String)->void:
	if failed:return
	var page=game.settings_page
	expect(is_instance_valid(page),"settings active for "+name)
	if failed:return
	var control:Button=page.find_child(name,true,false)
	await touch(control,name)
	expect(Prefs.read(Save.slot)==game.play_settings,"persist "+name)

func set_key(code:Key,down:bool)->void:
	var e:=InputEventKey.new()
	e.keycode=code
	e.physical_keycode=code
	e.pressed=down
	root.push_input(e,true)
	physical+=1

func set_pad(code:JoyButton,down:bool)->void:
	var e:=InputEventJoypadButton.new()
	e.button_index=code
	e.pressed=down
	root.push_input(e,true)
	physical+=1

func play()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await frames()
	if not expect(not FileAccess.file_exists(Save.slot) and game.play_settings==Prefs.DEFAULTS,"clean startup"):return
	await touch(game.title_screen.settings_button,"settings")
	await photo("01-settings")
	await change("mirror1")
	await change("pad1")
	await change("music0")
	await change("effects1")
	await change("text2")
	await photo("02-edits")
	await change("Guide")
	await photo("03-guide")
	game._notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	await frames()
	if not expect(is_instance_valid(game.settings_page) and not is_instance_valid(game.settings_page.page),"close only help"):return
	key(KEY_X)
	await frames()
	if not expect(game.title_screen.visible and not is_instance_valid(game.settings_page),"X back to title"):return
	await touch(game.title_screen.new_button,"title new")
	await photo("04-left")
	if not expect(game._btn_a.position.x<100 and game._plate.position.x>300 and game._btn_a.modulate.a<=.52,"left reach"):return
	for spec in game._dpad:
		expect(game._field_key_at(spec.btn.get_global_rect().get_center())==spec.key,"mirrored "+spec.key)
	var origin_pos:Vector2i=game.world.player_pos
	set_key(KEY_SHIFT,true)
	set_pad(JOY_BUTTON_DPAD_RIGHT,true)
	expect(game.controls.running() and game.controls.direction()=="right","simultaneous sprint and walk")
	game._guard_warp_input()
	expect(not game.controls.direction() and game.controls.running(),"no extra step across a threshold")
	set_key(KEY_SHIFT,false)
	set_pad(JOY_BUTTON_DPAD_RIGHT,false)
	for frame in 25:await process_frame
	expect(game.world.player_pos==origin_pos+Vector2i.RIGHT and not game.controls.running() and not game.world.walking,"one gesture, exactly one tile")
	key(KEY_ENTER)
	await frames()
	if not expect(game.panel_open==1,"start"):return
	for i in 6:key(KEY_DOWN)
	key(KEY_Z)
	await photo("05-field-settings")
	if not expect(is_instance_valid(game.settings_page),"Z to settings"):return
	await change("Restore")
	expect(Prefs.read(Save.slot)==Prefs.DEFAULTS and game._plate.position.x<100,"defaults")
	await change("text2")
	await change("Title")
	await photo("06-return")
	key(KEY_X)
	await frames()
	await change("Title")
	await press("保存并返回")
	await frames()
	if not expect(is_instance_valid(game.title_screen) and game.panel_open==0,"back at title"):return
	await photo("07-saved")
	var money:int=Save.existing().money
	key(KEY_Z)
	await frames()
	expect(not is_instance_valid(game.title_screen) and game.world.player_pos==origin_pos+Vector2i.RIGHT and game.save_data.money==money,"Z continued from correct slot")
	if failed:return
	key(KEY_ENTER)
	for i in 4:key(KEY_DOWN)
	key(KEY_RIGHT)
	key(KEY_Z)
	await photo("08-shortcut")
	if not expect(game.panel_open==2 and "travel" in screen() and screen().travel,"travel item from START"):return
	key(KEY_X)
	await frames()
	expect(game.start_menu.visible and game.start_menu.tools_open and game.start_menu.rows[game.start_menu.selected].text=="地区转移","return to transfer row")
	key(KEY_LEFT)
	key(KEY_X)
	await frames()
	expect(game.panel_open==0 and game.touch_layer.visible,"back to map")
	game._dialog(["动身前，先看看地图。","出发。"],"旅人")
	await photo("09-talk")
	key(KEY_Z)
	await frames()
	if not game._dialogs.is_empty() and game._dialogs.back().index<2:key(KEY_SPACE)
	expect(not game._dialogs.is_empty() and game._dialogs.back().index==2,"Z next line")
	key(KEY_X)
	await frames()
	var dlg=game._dialog(["现在要继续吗？"],"旅人")
	dlg.ask("继续","稍后")
	dlg.answered.connect(func(value):answers.append(value))
	for frame in 21:await process_frame
	key(KEY_UP)
	await photo("10-yes")
	key(KEY_Z)
	await frames()
	expect(answers==[true] and game.panel_open==0,"one answer, no carry-over")
	if failed:return
	key(KEY_ENTER)
	key(KEY_DOWN)
	key(KEY_DOWN)
	key(KEY_Z)
	await frames()
	if not expect(is_instance_valid(game._bag_ui),"keyboard entered bag"):return
	key(KEY_DOWN)
	await frames()
	expect(is_instance_valid(root.gui_get_focus_owner()) and game._bag_ui.is_ancestor_of(root.gui_get_focus_owner()),"keyboard focus within open sheet")
	key(KEY_DOWN)
	key(KEY_X)
	await frames()
	if not expect(is_instance_valid(game.start_menu) and game.start_menu.visible,"return from bag"):return
	key(KEY_X)
	await frames()
	var held:Rect2=game._btn_b.get_global_rect()
	set_pad(JOY_BUTTON_B,true)
	expect(game.controls.running(),"physical run")
	game._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	expect(not game.controls.running() and held==game._btn_b.get_global_rect(),"lost focus released run")
	set_pad(JOY_BUTTON_B,false)

func run()->void:
	await play()
	if is_instance_valid(game):
		game.queue_free()
		for i in 6:await process_frame
	Save.clear_test_slot()
	print("PLAY CONTROLS ","FAIL" if failed else "PASS"," views=",stops," clicks=",touches," physical=",physical," answers=",answers)
	quit(int(failed))
