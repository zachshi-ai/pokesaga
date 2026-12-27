extends "res://tools/test_box_moves.gd"

func tour()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await frames()
	game.title_screen.new_button.pressed.emit()
	await frames()
	game._open_world_atlas(true)
	var panel=screen()
	var original:String=game.world.map_data.id
	await press("定位当前地区")
	if not expect(panel.place_id=="kanto_main","upstairs locator"):return
	await photo("01-home")
	await back()
	await type_in(panel.filter,"神奥")
	await press("神奥")
	await type_in(panel.filter,"水脉图书馆")
	await photo("02-filter")
	if not expect(panel.row_index==["sinnoh_library"],"library floors by address"):return
	await press("水脉图书馆")
	await photo("03-library")
	if not expect(panel.query=="水脉图书馆" and panel.place_id=="sinnoh_library","selection"):return
	var details=find_button(panel,"路线 ·")
	if not is_instance_valid(details):details=find_button(panel,"未通行")
	await touch(details,"route detail")
	if not expect(is_instance_valid(panel.street_notice),"sheet"):return
	await photo("04-steps")
	if not expect(panel.obstruction.contains("阿驯"),"first chapter gate"):return
	await press("路线向下翻页")
	await photo("04b-page")
	await press("路线向上翻页")
	var route_list:ScrollContainer=panel.street_notice.find_children("*","ScrollContainer",true,false)[0]
	await slide_scroll(route_list,138)
	await photo("05-steps")
	await back()
	if not expect(panel.query=="水脉图书馆" and not is_instance_valid(panel.street_notice),"sheet back"):return
	await press("＋")
	await press("＋")
	await photo("06-zoom")
	await type_in(panel.filter,"对战区")
	await press("对战区")
	await photo("07-snow")
	await press("未通行")
	await photo("08-closed")
	key(KEY_Z)
	await frames()
	if not expect(not is_instance_valid(panel.street_notice) and panel.chart.zoom==2.0,"keyboard notice and zoom"):return
	await type_in(panel.filter,"不存在的城镇")
	await photo("09-empty")
	await press("清空搜索")
	if not expect(panel.row_index.size()==panel.regions.sinnoh.locations.size(),"clear filter"):return
	await back()
	if not expect(panel.query=="神奥" and panel.region_id=="","world search return"):return
	await type_in(panel.filter,"卡洛斯")
	await press("卡洛斯")
	await photo("10-metropolis")
	await type_in(panel.filter,"比翼市道馆")
	await press("比翼市道馆")
	await photo("11-station")
	if not expect(panel.place_id=="kalos_coumarine_hill","wrong district"):return
	await press("未通行")
	await photo("12-why")
	await press("返回地图")
	await back()
	await type_in(panel.filter,"阿罗拉")
	await press("阿罗拉")
	await type_in(panel.filter,"图书馆")
	await press("马利埃图书馆")
	await photo("13-malie")
	if not expect(panel.place_id=="alola_malie","malie library"):return
	await back()
	await press("定位当前地区")
	if not expect(panel.place_id=="kanto_main","current region"):return
	await back()
	await back()
	expect(game.panel_open==0 and game.world.map_data.id==original and game.save_data.chapters.size()==1,"preview traveled or altered story")

func run()->void:
	await tour()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("COMPASS ",("FAIL" if failed else "PASS")," screens=",stops," clicks=",touches)
	quit(1 if failed else 0)
