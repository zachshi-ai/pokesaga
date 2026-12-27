extends "res://tools/test_activity_tour.gd"
## Nested photos, lessons, on-stage choices and field overlays all have to
## hand control back to the same live game. No profile or album is reused.
var made_file:=""

func walk()->void:
	var Party=load("res://core/party.gd")
	var member:Dictionary=Party.make(25,32,[33,84,98,45])
	Party.set_shiny_kind(member,"square")
	game.save_data.party=[member]
	var teacher=load("res://core/frlg_sidequests.gd")
	for lesson in ["战斗入门","异常状态","属性相性","捕捉宝可梦"]:
		teacher.teachy_tv(game)
		await press(lesson)
		if failed:return
		var demo=screen()
		demo.fast=true
		for i in 100:
			if demo.proceed.visible:break
			await process_frame
		await photo("tv-"+lesson)
		await touch(demo.proceed,"turn")
		await photo("tv-turn-"+lesson)
		await back()
		field(lesson)
	var hall=load("res://core/contest_hall.gd")
	hall.start(game,member,0,0)
	await photo("show-1")
	await back()
	await photo("show-2")
	await press("继续比赛")
	if failed:return
	for turn in 5:
		var all=screen().find_children("*","Button",true,false)
		for node in all:
			if not node.is_visible_in_tree() or node.disabled or node.text=="离场":continue
			await touch(node,"performance")
			break
		if turn==0:await photo("show-3")
		await press("查看名次" if turn==4 else "下一回合")
		if failed:return
	await photo("show-4")
	await press("领取结果")
	game._close_all_dialogs()
	await frames()
	field("contest")
	game._flags().a_version="ultra_moon"
	game._flags().a_guzma_garden=true
	game._flags().a_roller_rank=3
	var islands=load("res://core/alola_campaign.gd")
	islands._starter(game)
	await photo("dawn")
	await back()
	islands._quiz(game,{"question":"两段舞蹈有哪里不同？","choices":["左边","中间","右边"],"correct":0,"dance":0})
	await photo("dancers")
	await back()
	var club=load("res://core/alola_clubs.gd")
	club.office(game,"roller")
	await press("超级困难")
	await photo("roller-1")
	await touch(screen().find_children("*","Button",true,false)[1],"roller")
	await photo("roller-2")
	await back()
	field("roller")
	club.office(game,"photo")
	await press("和伙伴合照")
	await press("皮卡丘")
	await photo("photo-1")
	await press("姿势")
	await press("侧身")
	await press("背景")
	await press("花园")
	await press("贴纸")
	await photo("photo-2")
	await press("花朵")
	tap(Vector2(123,94))
	await photo("photo-3")
	await press("拍照")
	await photo("photo-4")
	if not expect(game.save_data.get("alola_photos",[]).size()==1,"club album"):return
	made_file="user://alola-album/"+str(game.save_data.alola_photos[0].file)
	await back()
	game._use_bag_item("阿罗拉相册")
	await photo("photo-5")
	await back()
	field("photo")
	for i in 7:
		var copy:Dictionary=game.save_data.alola_photos[0].duplicate()
		if i==6:copy.file="photo-missing-test.png"
		game.save_data.alola_photos.append(copy)
	game._use_bag_item("阿罗拉相册")
	await photo("photo-6")
	await press("全部照片")
	await photo("photo-7")
	await press("下一页")
	await press("第 2 张")
	await photo("photo-8")
	await back()
	expect(screen().grid_page==1,"return to second page")
	await back()
	await back()
	game.save_data.alola_photos.resize(1)
	field("gallery")
	if not expect(await preload("regional_start.gd").enter(game,"johto"),"take regional pass"):return
	game._close_all_dialogs()
	game._do_warp({"region":"johto","map":"johto_ruins_of_alph_kabuto_chamber","hgss":true,"at":[6,7]})
	await frames()
	game.world.facing="up"
	var ruins=load("res://core/crystal_ruins.gd")
	if not expect(ruins.interact(game),"ruins entrance"):return
	await photo("tiles-1")
	await touch(screen().tiles[0],"fragment")
	await photo("tiles-2")
	await touch(screen().tiles[5],"second fragment")
	var expected:Array=screen().order.duplicate()
	await back()
	if not expect(ruins.interact(game),"reopen ruins"):return
	expect(screen().order==expected,"remember fragments")
	await photo("tiles-3")
	await back()
	field("ruins")
	var glass=load("res://scenes/field_glass.gd").new()
	glass.inspect(game,[[6,6,2.,"石板","查看石室内的图案。"],[6,8,2.,"出口","沿石阶返回。"]])
	await photo("glass")
	await press("›")
	await back()
	field("scope")
	if not expect(await preload("regional_start.gd").enter(game,"sinnoh"),"sinnoh pass"):return
	game._close_all_dialogs()
	var m:Dictionary=root.get_node("Data").load_map("sinnoh","sinnoh_marsh")
	game.world.load_map(m)
	game.world.warp_to(Vector2i(int(m.spawn[0]),int(m.spawn[1])))
	await frames()
	game.save_data.s_marsh={"steps":347,"balls":29}
	load("res://scenes/wetland_line.gd").open(game)
	await photo("wetlands")
	await back()
	field("wetlands")

func run()->void:
	await new_game()
	await walk()
	if made_file!="":DirAccess.remove_absolute(ProjectSettings.globalize_path(made_file))
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("STUDIO TOUR ", "FAIL" if failed else "PASS"," views=",stops," clicks=",touches)
	quit(1 if failed else 0)
