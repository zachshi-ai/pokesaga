extends "res://tools/test_box_moves.gd"
## Ordinary counter, purchased in bulk by touching the sheet and cancelled
## by both the sheet button and the field Back key.
func tour()->void:
	await open_game()
	await back()
	if failed:return
	var before:=int(game._bag_count("精灵球"))
	game.save_data.money=4500
	game._open_shop()
	await frames()
	var store=screen()
	await photo("10-store")
	await press("精灵球，")
	await press("＋10")
	await photo("11-eleven")
	await back()
	if not expect(not store.overlay and store.money==4500 and game._bag_count("精灵球")==before,"cancel charged"):return
	await press("精灵球，")
	for i in 3:await press("＋10")
	if not expect(store.amount==22 and store.changes[3].disabled and store.remaining.text.contains("100 元"),"limit"):return
	await press("−10")
	await press("−1")
	var stale=store.purchase
	await press("确认购买")
	if not expect(store.money==2300 and game.save_data.money==2300 and game._bag_count("精灵球")==before+11,"purchase"):return
	await photo("12-paid")
	if is_instance_valid(stale):stale.pressed.emit()
	store.buy_many(0,-1)
	store.buy_many(0,99)
	if not expect(store.money==2300 and game._bag_count("精灵球")==before+11,"duplicate or overdraft"):return
	await press("树果")
	await photo("13-berries")
	await slide_scroll(store.scroller,154)
	var off:int=store.scroller.scroll_vertical
	if not expect(off>100 and not store.overlay,"finger bought item"):return
	await press("进化材料产地")
	if not expect(store.show_catalog and store.rows.get_child_count()==40,"catalog missing items"):return
	await photo("14-area")
	await type_in(store.search,"神奥")
	await photo("15-source")
	for row in store.rows.get_children():
		if not expect(row is Button and row.disabled and row.text=="神奥有售","cannot buy foreign stock"):return
	await press("返回本店货架")
	if not expect(store.search.text=="" and store.scroller.scroll_vertical==off,"catalog position"):return
	await touch(store.filters.back(),"进化口袋")
	if not expect(store.group_filter=="进化" and not store.show_catalog,"local evolution items"):return
	await photo("16-applicable")
	await type_in(store.search,"伊布")
	if not expect(store.rows.get_child_count()>=3,"eligibility preview"):return
	await photo("17-matches")
	await press("返回")
	if not expect(game.panel_open==0,"store closed"):return
	game._restore_from_save()
	await frames()
	if not expect(game.save_data.money==2300 and game._bag_count("精灵球")==before+11,"saved amount"):return
	game._open_shop({"counter_goods":[{"name":"测试学习器","price":550,"category":"tm","owned":false}]})
	await frames()
	store=screen()
	await press("测试学习器")
	if not expect(store.overlay and store.limit==1 and store.changes[3].disabled,"unique order"):return
	await press("取消")
	await press("测试学习器")
	await press("确认购买")
	if not expect(store.money==1750 and game._bag_count("测试学习器")==1 and store.rows.get_child(0).disabled,"owned"):return
	store._buy(0)
	if not expect(store.money==1750 and game._bag_count("测试学习器")==1,"second sale"):return
	await back()
	game._open_shop({"counter_goods":[{"name":"美味之水","price":200,"category":"heal"}]})
	await frames()
	store=screen()
	await press("美味之水")
	game.save_data.money=20
	await press("确认购买")
	expect(game.save_data.money==20 and game._bag_count("美味之水")==0,"balance changed while open")
	await back()

func run()->void:
	await tour()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("TILL ",("FAIL" if failed else "PASS")," screens=",stops," clicks=",touches)
	quit(1 if failed else 0)
