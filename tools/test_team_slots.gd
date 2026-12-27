extends "res://tools/test_menu_tour.gd"

func on_team(i:int)->void:
	if failed:return
	await touch(screen().list.get_child(i),"slot "+str(i+1))

func all_inside(grid:Control)->void:
	for btn in grid.get_children():
		expect(Rect2(0,0,480,320).encloses(btn.get_global_rect()),"slot partly clipped "+str(btn.name))

func tour_team()->void:
	await open_game()
	if failed:return
	var members:Array=game.save_data.party
	members[3].hp=0
	members[1].status="brn"
	members[11].hp_text="0/1"
	members[11].hp=17
	members[11].pp_bonus={"89":3}
	members[11].pp[3]=11
	members[11].effort_ribbon=true
	members[11].artist_ribbon=true
	members[11].sinnoh_ribbons={"0":4,"3":3}
	game._give_bag_item("太晶碎块·水","tera","","","water",2)
	var water:int=game._bag_count("太晶碎块·水")
	await menu("队伍")
	if failed:return
	all_inside(screen().list)
	await photo("10-grid")
	await on_team(11)
	await photo("11-last")
	if failed:return
	expect(screen().detail.find_children("*","Label",true,false).any(func(n):return n.text.begins_with("HP   17 /")),"old hp_text")
	await press("特性")
	await photo("12-ability")
	await back()
	await press("招式")
	await photo("13-moves")
	if failed:return
	expect(screen().detail.find_children("*","Label",true,false).any(func(n):return "PP 11 / 13" in n.text),"PP Up")
	await press("地震")
	await photo("14-move")
	await press("与第一个招式调换")
	expect(members[11].moves[0]==89 and members[11].pp[0]==11 and members[11].pp[3]==35,"PP pair")
	await press("成长")
	await photo("15-growth")
	await press("下一只")
	if failed:return
	expect(screen().selected==0 and screen().tab==2,"wrap tab")
	await press("上一只")
	await press("太晶属性")
	await press("太晶碎块·水")
	await photo("16-confirm")
	await back()
	if failed:return
	expect(game._bag_count("太晶碎块·水")==water and screen().chooser.visible,"cancel spent")
	await press("太晶碎块·水")
	await press("确认使用")
	if failed:return
	expect(game._bag_count("太晶碎块·水")==water-1 and screen().selected==11 and screen().tab==2 and screen().party[11].tera_type=="water","changed detail")
	await back()
	await press("调换位置")
	await on_team(11)
	await photo("17-swap")
	await on_team(3)
	if failed:return
	expect(screen().party[3].species_id==778 and screen().party[11].species_id==143,"manual swap")
	await press("调换位置")
	await on_team(0)
	await back()
	if not expect(game.panel_open==2 and not screen().arranging,"cancel order"):return
	await on_team(3)
	await press("设为首发")
	if not expect(game.panel_open==2 and screen().party[0].species_id==778,"lead"):return
	await on_team(1)
	await press("道具进化")
	await photo("18-needed")
	await back()
	await back()
	await back()
	await back()
	if not expect(game.panel_open==0,"close party"):return
	game._restore_from_save()
	await frames()
	members=game.save_data.party
	expect(members[0].moves[0]==89 and members[0].pp[0]==11 and members[0].hp==17 and members[0].tera_type=="water" and members[11].hp==0,"rehydrate")
	key(KEY_ENTER)
	await frames()
	await menu("队伍")
	await photo("19-resume")
	await back()

func run()->void:
	await tour_team()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("TEAM SLOTS ",("FAIL" if failed else "PASS")," screens=",stops," clicks=",touches)
	quit(1 if failed else 0)
