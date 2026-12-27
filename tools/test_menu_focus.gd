extends "res://tools/test_menu_tour.gd"
## Returning from a nested page must retain the actual command. Exercise
## keys, controllers, clean and dirty editor exits, rotation, and short taps.
var cycles:=0

func describe()->String:
	var main=game.start_menu
	if not is_instance_valid(main):return "missing menu"
	return "cycle %d, depth %d, visible %s, tools %s, row %s, focus %s, children %s"%[cycles,
		game.panel_open,main.visible,main.tools_open,main.rows[main.selected].text,root.gui_get_focus_owner(),game.menu_layer.get_children()]

func here(name:String)->bool:
	var main=game.start_menu
	return expect(is_instance_valid(main) and main.visible and game.panel_open==1 and main.rows[main.selected].text==name,name+" / "+describe())

func cycle(index:int)->void:
	var style:=index%4
	var delay:=floori(index/4.)%3
	var turn:=floori(index/12.)%2==1
	var fast:=index%5==0
	var button:=index%3
	cycles+=1
	pad(JOY_BUTTON_START)
	if not here("图鉴"):return
	for i in 4:pad(JOY_BUTTON_DPAD_DOWN)
	if not here("工具"):return
	pad(JOY_BUTTON_A)
	if not here("地区转移"):return
	for i in 3:key(KEY_DOWN)
	if not here("修改器"):return
	var menu=game.start_menu
	if turn:game.web_controls.deliver(["docked",not game.web_controls.docked])
	if not here("修改器"):return
	match style:
		0:pad(JOY_BUTTON_A)
		1:key(KEY_Z)
		2:tap(menu.rows[menu.selected].get_global_rect().get_center())
		3:choose("修改器")
	for i in delay:await process_frame
	if not expect(not menu.visible and game.panel_open==2 and screen().has_method("discard_changes"),"editor "+describe()):return
	if turn:game.web_controls.deliver(["docked",not game.web_controls.docked])
	if index%11==5:
		# Simulate a late focus signal from a row that used to own focus.
		menu.rows[0].focus_entered.emit()
	if index%7==2:
		var page=screen()
		page._remember()
		page.bag[0].count+=1
		page._check()
		pad(JOY_BUTTON_B)
		if not expect(page.dirty and is_instance_valid(page.modal),"unfinished draft must ask"):return
		if index%2==0:
			pad(JOY_BUTTON_B)
			if not expect(not is_instance_valid(page.modal) and page.dirty,"B cancels only confirmation"):return
			pad(JOY_BUTTON_B)
		await touch(find_button(page,"放弃修改"),"discard")
	else:
		match button:
			0:pad(JOY_BUTTON_B)
			1:key(KEY_ESCAPE)
			2:game._on_back()
		if fast:key(KEY_X)
	await frames()
	if not here("修改器"):return
	if not expect(root.gui_get_focus_owner()==menu.rows[menu.selected],"focus "+describe()):return
	pad(JOY_BUTTON_B)
	if not here("工具"):return
	pad(JOY_BUTTON_B)
	if not expect(game.panel_open==0 and not is_instance_valid(game.start_menu),"return to field"):return
	await frames()

func run()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await frames()
	await touch(game.title_screen.new_button,"new")
	for i in 72:
		await cycle(i)
		if failed:break
		if i==35:varied_team()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("MENU FOCUS ","FAIL" if failed else "PASS"," cycles=",cycles," clicks=",touches)
	quit(int(failed))
