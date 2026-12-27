extends "res://tools/test_start_menu.gd"
## Screens from a real field game. All input uses the window. The varied
## party, observations and full boxes are isolated from the player's save.
const Photo:=preload("res://tools/walk_photo.gd")
var stops:=0
var touches:=0
var origin:=Vector2i.ZERO

func photo(label:String)->void:
	if failed:return
	await frames()
	await Photo.save(self,label)
	stops+=1
	print("VIEW ",label," depth=",game.panel_open)

func touch(control:Control,what:String="")->void:
	if failed:return
	await frames()
	if not expect(is_instance_valid(control) and control.is_visible_in_tree(),"not shown "+what):return
	var point:=control.get_global_rect().get_center()
	if not expect(Rect2(0,0,480,320).has_point(point),"outside "+what+" "+str(point)):return
	if control is BaseButton and not expect(not control.disabled,"disabled "+what):return
	tap(point)
	touches+=1
	await frames()

func screen():
	return game.menu_layer.get_child(-1) if game.menu_layer.get_child_count() else null

func find_button(parent:Node,caption:String)->Control:
	if not is_instance_valid(parent):return null
	var matches:=parent.find_children("*","Button",true,false)
	matches.reverse()
	for b in matches:
		if b.is_visible_in_tree() and (b.text.strip_edges().begins_with(caption) or b.accessibility_name.begins_with(caption)):
			return b
	return null

func press(caption:String)->void:
	if failed:return
	await touch(find_button(screen(),caption),caption)

func back()->void:
	if failed:return
	key(KEY_ESCAPE)
	await frames()

func menu(page:String)->void:
	if failed:return
	await press(page)
	if not expect(game.panel_open==2,"open "+page):return
	await frames()

func slide_scroll(sc:ScrollContainer,by:float,thumb:=4)->void:
	var rect:=sc.get_global_rect()
	var distance:=minf(rect.size.y-20.,absf(by))*signf(by)
	var start:=rect.get_center()+Vector2(0.,distance/2.)
	for i in 7:
		if i in [0,6]:
			var ev:=InputEventScreenTouch.new()
			ev.index=thumb
			ev.position=start if i==0 else start-Vector2(0.,distance)
			ev.pressed=i==0
			root.push_input(ev,true)
		else:
			var drag:=InputEventScreenDrag.new()
			drag.index=thumb
			drag.position=start-Vector2(0.,distance*i*.2)
			drag.relative=Vector2(0.,-distance*.2)
			root.push_input(drag,true)
		await process_frame
	await frames()

func varied_team()->void:
	var Party=load("res://core/party.gd")
	var Records=load("res://core/dex_variants.gd")
	var team: Array=[]
	for sid in [6,25,133,143,149,248,282,376,448,497,658,778]:
		var mon:Dictionary=Party.make(sid,35+team.size()*4,[33,52,58,89])
		if team.size()%3!=0:
			mon.hp=0 if team.size()==3 else int(mon.max_hp*(0.06*team.size()))
			mon.hp_text="%d/%d"%[mon.hp,mon.max_hp]
		if sid in [25,658]:Party.set_shiny_kind(mon,"square")
		if sid in [6,282]:Party.set_shiny_kind(mon,"star")
		team.append(mon)
	game.save_data.party=team
	Records.sync_owned(game.save_data,team)
	for shiny in ["none","square"]:
		Records.record(game.save_data,{"species_id":6,"shiny_kind":shiny},false)
	Records.record(game.save_data,{"species_id":6,"form":"CHARIZARD_MEGA_X"},false)
	Records.record(game.save_data,{"species_id":6,"tera_type":"water","tera_active":true},false)
	Records.record(game.save_data,{"species_id":6,"dynamax_active":true},false)
	for sid in [648,774,803,1017]:
		Records.record(game.save_data,{"species_id":sid},false)
	for pair in [["伤药","heal"],["解毒药","heal"],["好伤药","heal"],["万灵药","heal"],
		["精灵球","ball"],["大师球","ball"],["秘传学习器 02","tm"],["火之石","evo"],
		["太晶碎块·火","tera"],["奇异甜食","heal"],["自行车","key"],["城镇地图","key"]]:
		game._give_item(pair[0],17,pair[1])
	var mons: Array=[]
	for sid in range(70,99):
		mons.append(Party.make(sid,sid,[33]))
	game.save_data.boxes=[{"name":"海边的伙伴","mons":mons}]
	for i in range(1,200):game.save_data.boxes.append({"name":"箱子 %d"%(i+1),"mons":[]})
	game.save_data.boxes[198].mons=[Party.make(445,88,[52])]
	game.save_data.money=172035
	Records.sync_owned(game.save_data,mons)
	game._persist()

func open_game()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	game.snd.music_on=false
	game.snd.sfx_on=false
	await photo("00-title")
	await touch(game.title_screen.new_button,"new game")
	origin=game.world.player_pos
	await photo("01-room")
	await touch(game.ui_layer.get_node("StartKey"),"START")
	await photo("02-start")
	await menu("图鉴")
	await photo("03-empty-dex")
	await back()
	await menu("队伍")
	await photo("04-empty-party")
	await back()
	await menu("背包")
	await photo("05-first-bag")
	await back()
	await menu("电脑")
	await photo("06-first-pc")
	await back()
	await press("工具")
	await photo("07-first-tools")
	await back()
	await back()
	if not expect(game.panel_open==0 and game.world.player_pos==origin,"start and close"):return
	varied_team()
	key(KEY_ENTER)
	await photo("08-play")

func dex()->void:
	if failed:return
	await menu("图鉴")
	await photo("10-dex")
	if failed:return
	var page=screen()
	await touch(page.region_button,"region")
	await photo("11-regions")
	await back()
	await touch(page.grid.get_child(0),"first entry")
	await photo("12-entry")
	for item in [["形态","13-form"],["闪光","14-rarity"],["战斗状态","15-battle"],["查看种族值","16-stats"]]:
		await press(item[0])
		await photo(item[1])
		await back()
	await back()
	await back()
	expect(is_instance_valid(game.start_menu) and game.start_menu.visible,"dex stack")

func party()->void:
	if failed:return
	await menu("队伍")
	await photo("20-party")
	if failed:return
	var page=screen()
	await touch(page.list.get_child(1),"second")
	await photo("21-detail")
	await press("携带物品")
	await photo("22-held")
	await back()
	await back()
	await back()
	expect(is_instance_valid(game.start_menu) and game.start_menu.visible,"party stack")

func bag()->void:
	if failed:return
	await menu("背包")
	await photo("30-bag")
	await press("重要道具")
	await photo("31-key")
	if failed:return
	var page=screen()
	await touch(page.row_box.get_child(0),"transfer")
	await photo("32-atlas")
	await back()
	await back()
	expect(is_instance_valid(game.start_menu) and game.start_menu.visible,"bag stack")

func computer()->void:
	if failed:return
	await menu("电脑")
	await photo("40-box")
	await press("从队伍存入")
	await photo("41-deposit")
	await back()
	expect(is_instance_valid(game.start_menu) and game.start_menu.visible,"pc stack")

func edit()->void:
	if failed:return
	await press("工具")
	await photo("50-tools")
	await menu("修改器")
	await photo("51-team-editor")
	if failed:return
	var page=screen()
	await touch(page.body.get_child(0).get_child(0),"first editor")
	await photo("52-attributes")
	await press("招式")
	await photo("53-moves")
	await press("物种")
	await photo("54-species")
	await press("更换物种")
	await photo("55-chooser")
	await back()
	await back()
	await press("背包")
	await photo("56-bag")
	await press("＋  添加道具")
	await photo("57-item-picker")
	await back()
	await press("种族值")
	await photo("58-base")
	await back()
	await back()
	await back()
	expect(game.panel_open==0 and game.world.player_pos==origin,"editor stack")

func run()->void:
	await open_game()
	await dex()
	await party()
	await bag()
	await computer()
	await edit()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("MENU TOUR ", "FAIL" if failed else "PASS"," views=",stops," clicks=",touches)
	quit(1 if failed else 0)
