extends "res://tools/test_menu_tour.gd"
## Walk the surrounding pop-ups: delivery computer, HM, field dialogue,
## move teaching, shop, destination index, title and restart protection.
func field()->void:
	var dlg=game._dialog(["欢迎回来，最近去过哪里？","大家都在等你。"],"妈妈")
	for frame in 20:await process_frame
	await photo("01-message")
	dlg.advance()
	for frame in 28:await process_frame
	await photo("02-next")
	dlg.advance()
	await frames()
	dlg=game._dialog(["想让现在的伙伴们先休息一下吗？你可以在各个地区的电脑中取回它们，队伍里有空位时也能直接带上新遇到的伙伴。"],"寄存系统")
	dlg.ask("寄存并出发","维持原队伍")
	for frame in 66:await process_frame
	await photo("03-question")
	await back()
	game._open_shop()
	await photo("04-shop")
	await press("进化材料产地")
	await photo("05-origins")
	await back()
	if failed:return
	game._pick("让哪只宝可梦使用伤药？",game.save_data.party.map(func(m):return m.name+"    Lv.%d   HP %d / %d"%[m.level,m.hp,m.max_hp]),func(_i):pass)
	await photo("06-picker")
	await back()
	game._open_fusion()
	await photo("07-fusion")
	await back()
	game._open_bag()
	await frames()
	game._use_bag_item(root.get_node("Data").REGION_TRANSFER_ITEM)
	await photo("08-atlas")
	await press("神奥")
	await photo("09-depart")
	await back()
	await back()
	await back()
	if failed:return
	game._open_hm()
	for tick in 20:await process_frame
	await photo("10-hm")
	await back()

func run()->void:
	await open_game()
	await back()
	if not failed:await field()
	if not failed:
		expect(game.panel_open==0 and game.world.player_pos==origin,"field return")
		game._show_title()
		await photo("11-continue")
		await touch(game.title_screen.new_button,"new game")
		await photo("12-confirm")
		await touch(game.title_screen.cancel_button,"keep save")
		await touch(game.title_screen.continue_button,"continue")
		await photo("13-resume")
		expect(game.save_data.party.size()==12 and game.world.player_pos==origin,"keep current party")
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("MENU ROUTES ","FAIL" if failed else "PASS"," views=",stops," clicks=",touches)
	quit(int(failed))
