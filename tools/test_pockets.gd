extends "res://tools/test_box_moves.gd"

func show_query(s:String)->void:
	if failed:return
	await type_in(game._bag_ui.query,s)

func take(nm:String)->void:
	if failed:return
	var ui=game._bag_ui
	for b in ui.row_box.get_children():
		if b.accessibility_name.begins_with(nm+"，"):
			await touch(b,nm)
			return
	expect(false,"missing stack "+nm)

func pick(i:int)->void:
	if failed:return
	var targets=screen().find_children("*","Button",true,false)
	if not expect(targets.size()>=13,"targets for 12"):return
	await touch(targets[i],"member "+str(i))

func tour()->void:
	await open_game()
	if failed:return
	var db=root.get_node("Data")
	var party:Array=game.save_data.party
	var target:Dictionary=party[11]
	target.berry=""
	target.status="brn"
	target.hp=10
	target.pp=[1,7,10,7]
	target.pp_bonus={"89":3}
	game._give_item("先制之爪",1,"held")
	game._give_item("太晶碎块·水",2,"tera")
	game._give_item("ＰＰ单项小补剂",2,"medicine")
	game._give_item("樱子果",2,"berry")
	game._give_item("莓莓果",1,"berry")
	for i in range(1,42):game._give_item("招式学习器 %02d"%i,1,"tm")
	await menu("背包")
	if failed:return
	var ui=game._bag_ui
	for b in ui.tab_buttons:
		if not expect(Rect2(0,0,480,320).encloses(b.get_global_rect()),"pocket clipped "+b.text):return
		await touch(b,b.text)
		if not expect(ui.cur_cat==b.get_meta("cat"),"category "+b.text):return
	await photo("10-empty")
	await press("学习器")
	await photo("11-tech")
	for i in 3:await slide_scroll(ui.scroller,175)
	var y:int=ui.scroller.scroll_vertical
	if not expect(y>=420 and game.panel_open==2,"machine swipe used"):return
	await press("药品")
	await press("学习器")
	if not expect(ui.scroller.scroll_vertical==y,"pocket offset not kept"):return
	await photo("12-kept")
	await show_query("飞翔")
	if not expect(ui.row_box.get_child_count()==1,"move search"):return
	await photo("13-move")
	await show_query("hm02")
	if not expect(ui.row_box.get_child_count()==1,"HM search"):return
	await show_query("解除")
	await photo("14-cure")
	await press("原顺序")
	if failed:return
	await show_query("先制")
	await take("先制之爪")
	await photo("15-target")
	await pick(11)
	if not expect(target.held=="QUICK_CLAW" and not game._bag_count("先制之爪"),"equip from bag"):return
	await photo("16-equip")
	await show_query("碎块·水")
	var before:=int(game._bag_count("太晶碎块·水"))
	await take("太晶碎块·水")
	await pick(11)
	await photo("17-consume")
	await back()
	if not expect(game.panel_open==3 and int(game._bag_count("太晶碎块·水"))==before,"returned to player choice"):return
	await pick(11)
	await press("确认使用")
	if not expect(game.panel_open==2 and target.tera_type=="water" and int(game._bag_count("太晶碎块·水"))==before-1,"shard missing"):return
	await take("太晶碎块·水")
	await pick(11)
	if not expect(game.panel_open==2 and int(game._bag_count("太晶碎块·水"))==before-1,"changed to same type"):return
	await show_query("樱子")
	await take("樱子果")
	await press("现在食用")
	await pick(11)
	await photo("18-refused")
	if not expect(target.status=="brn" and game._bag_count("樱子果")==2 and game.toast.visible,"wrong berry"):return
	await show_query("莓莓")
	await take("莓莓果")
	await press("现在食用")
	await pick(11)
	if not expect(not target.has("status") and not game._bag_count("莓莓果"),"state cure"):return
	await show_query("单项")
	await take("ＰＰ单项小补剂")
	await pick(11)
	await photo("19-choose-move")
	await press("地震")
	if not expect(target.pp==[1,7,10,13] and game._bag_count("ＰＰ单项小补剂")==1,"wrong attack"):return
	await press("重要道具")
	await press("设快捷")
	await photo("20-register")
	await press("城镇地图")
	if not expect(game._flags().get("fr_registered_item","")=="城镇地图","registration"):return
	await back()
	await press("工具")
	await photo("21-shortcut")
	await press("城镇地图")
	if not expect(game.panel_open==1 and not is_instance_valid(game.start_menu),"shortcut atlas"):return
	await back()
	if not expect(game.panel_open==0,"return after shortcut"):return
	game._heal_party()
	game._restore_from_save()
	await frames()
	var restored:Dictionary=game.save_data.party[11]
	if not expect(restored.held=="QUICK_CLAW" and restored.tera_type=="water" and int(restored.pp[3])==int(db.move_of(89).pp)+3,"center did not restore boosted PP"):return
	key(KEY_ENTER)
	await frames()
	await menu("背包")
	await press("重要道具")
	await press("设快捷")
	await press("取消快捷道具")
	await back()
	await press("工具")
	expect(find_button(screen(),"城镇地图")==null and game._flags().get("fr_registered_item","")=="","unregister")
	await back()
	await back()

func run()->void:
	await tour()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("POCKETS ",("FAIL" if failed else "PASS")," screens=",stops," clicks=",touches)
	quit(1 if failed else 0)
