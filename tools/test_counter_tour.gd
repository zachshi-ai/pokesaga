extends "res://tools/test_activity_tour.gd"
## Real Joyful Game Corner, battle, powder and blender entries. No network
## connection is made in this walk. The paired-process suite covers ENet.
func walk()->void:
	var Party=load("res://core/party.gd")
	var side=load("res://core/frlg_sidequests.gd")
	game.save_data.party=[Party.make(25,30,[33]),Party.make(85,35,[33])]
	for k in ["jump","dodrio"]:
		side.joyful(game,k)
		await frames()
		if not expect(screen()!=null,k):return
		await touch(screen().find_children("*","Button",true,false)[0],"pick partner")
		await photo(k+"-1")
		await press("与工作人员")
		await photo(k+"-2")
		if failed:return
		await touch(screen().arena.buttons.get_child(0),"start")
		for i in 30:await process_frame
		await photo(k+"-3")
		if k=="dodrio":await back()
		else:await press("结束")
		await photo(k+"-4")
		await back()
		field(k)
	side.interact(game,{"at":[10,2],"side":["link_battle","通信对战接待员"],"side_flag":""})
	await frames()
	await touch(screen().find_children("*","Button",true,false)[0],"pick fighter")
	await photo("link-1")
	await press("加入房间")
	await photo("link-2")
	await press("连接")
	await photo("link-3")
	await back()
	if not expect(is_instance_valid(screen()) and screen().phase=="menu","address B returns to room menu"):return
	await press("与工作人员")
	await photo("link-4")
	await press("撞击")
	await photo("link-5")
	await back()
	await photo("link-6")
	await press("继续对战")
	await press("认输")
	await press("确认认输")
	await photo("link-7")
	await back()
	field("link")
	expect(game._flags().get("fr_link_wins",0)==0 and game.save_data.party[0].hp==game.save_data.party[0].max_hp,"practice isolated")
	game._give_item("粉末瓶",1,"key")
	game._give_bag_item("橙橙果","berry","","oran")
	load("res://core/berry_powder.gd").club(game)
	await press("橙橙果")
	await photo("powder-1")
	await press("与工作人员")
	await press("按下压杆")
	await photo("powder-2")
	await back()
	field("press")
	if failed:return
	var Hoenn=load("res://core/hoenn_items.gd")
	game._flags()[Hoenn.flag_for("ITEM_POKEBLOCK_CASE")]=true
	for n in [3,0]:
		Hoenn.pokeblock(game,true,n)
		await press("橙橙果")
		if n==0:
			await photo("wheel-0")
			await press("和大厅训练家")
		await photo("wheel-"+str(n+1))
		await press("搅拌")
		await back()
		field("mix")
	expect(game._bag_count("橙橙果")==1,"return all berries")

func run()->void:
	await new_game()
	await walk()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("COUNTER TOUR ", "FAIL" if failed else "PASS"," views=",stops," clicks=",touches)
	quit(1 if failed else 0)
