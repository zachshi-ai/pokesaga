extends "res://tools/test_menu_tour.gd"
## Enter a centre, scroll the real inventory by touch, collect the last
## item, equip it, save/reload, remove it, then exercise all item mappings.
var checked:=0
var slides:=0
var pages:=0
var fusions:=0

func dialogs()->void:
	var sample:="前面就是海岸。请在木桥前停步，确认同行伙伴都在队伍中。\n"
	var line:=sample.repeat(4)+"确定现在渡海吗？"
	var dlg=game._dialog([line],"轮渡候船处的工作人员")
	dlg.ask("带上伙伴一起出发","暂时留在岸上")
	# Advance by repeatedly pressing A. An earlier page must never
	# answer the question or change control underneath the dialog.
	var collected:=""
	for page in 9:
		if dlg._typing:game._on_action()
		await frames()
		pages+=1
		collected+=dlg.body.text
		expect(dlg.box.get_global_rect().encloses(dlg.body.get_global_rect()),"question text outside window")
		if page==0:await photo("01-part")
		if dlg.is_waiting_answer():break
		expect(not dlg.btn_yes.visible and not dlg.btn_no.visible,"premature answer")
		game._on_action()
	expect(pages>1 and dlg.is_waiting_answer() and collected.replace("\n","")==line.replace("\n",""),"dialog paging")
	await photo("02-final")
	await touch(dlg.btn_no,"cancel")
	expect(game.panel_open==0 and game._dialogs.is_empty(),"dialog stack")

func check_rows()->void:
	var actor=load("res://core/party.gd")
	var fusion=load("res://core/fusion.gd")
	for pair in fusion.ITEM_FORMS:
		var key:String=pair[0]
		var mon:Dictionary=actor.make(pair[1],52,[33])
		mon.hp=0
		var base_trait:=int(mon.ability)
		mon.held=key
		var base:Array=mon.types.duplicate()
		var expected:String=fusion.form_for_item(pair[1],key)
		fusion.apply_held_form(mon)
		expect(mon.form==expected and expected!="" and mon.hp==0,"appearance "+str(pair))
		var traits:Array=root.get_node("Data").stats_of(pair[1],expected).abilities
		expect(int(mon.ability)>0 and traits.has(mon.ability),"wrong trait "+str(pair))
		mon.held=""
		fusion.apply_held_form(mon,key)
		expect(mon.form=="" and mon.types==base and mon.hp==0 and int(mon.ability)==base_trait,"clear "+str(pair))
		checked+=1

func field()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await frames()
	await touch(game.title_screen.new_button,"new")
	await dialogs()
	if failed:return
	var db=root.get_node("Data")
	var actor=load("res://core/party.gd")
	game.save_data.party=actor.compact([actor.make(645,62,[33]),actor.make(646,53,[33]),actor.make(644,53,[33])])
	game.world.load_map(db.load_map("kanto","viridiancity_pokemoncenter_1f"))
	game.world.finish_walk()
	game._ensure_form_npc()
	key(KEY_ENTER)
	await frames()
	await press("工具")
	await menu("融合")
	await photo("03-recipes")
	if failed:return
	await press("酋雷姆")
	await photo("04-separated")
	expect(actor.occupied(game.save_data.party)==2 and game.save_data.party[1].has("fused_part"),"fusion")
	await press("分离")
	if not expect(actor.occupied(game.save_data.party)==3 and not game.save_data.party[1].has("fused_part"),"unfuse"):return
	fusions+=1
	await press("形态道具台")
	await photo("05-desk")
	if failed:return
	var desk=screen()
	expect(desk.rows.get_child_count()==34,"all forms")
	await press("只看同行")
	await photo("06-party")
	expect(desk.rows.get_child_count()==1,"party matches")
	await press("显示全部")
	for i in 18:
		var prior:int=desk.scroller.scroll_vertical
		await slide_scroll(desk.scroller,153.)
		if prior==desk.scroller.scroll_vertical:break
		slides+=1
	await photo("07-last")
	var last:Button=desk.rows.get_child(-1).find_children("*","Button",true,false)[0]
	if not expect(last.accessibility_name.contains("土地云") and desk.scroller.get_global_rect().encloses(last.get_global_rect()),"last visible"):return
	await touch(last,"take mirror")
	await photo("08-mirror")
	if not expect(game._bag_count("现形镜")==1 and game.panel_open==3,"one mirror"):return
	await back()
	await back()
	await back()
	await menu("队伍")
	if failed:return
	await touch(screen().list.get_child(0),"lead")
	await press("携带物品")
	await photo("09-held")
	await press("现形镜")
	await photo("10-changed")
	var mon:Dictionary=game.save_data.party[0]
	if not expect(mon.form=="LANDORUS_THERIAN" and game._bag_count("现形镜")==0,"equipped"):return
	await back()
	await back()
	await back()
	if not expect(game.panel_open==0,"field depth"):return
	game._restore_from_save()
	await frames()
	mon=game.save_data.party[0]
	if not expect(mon.form=="LANDORUS_THERIAN" and mon.held=="REVEAL_GLASS" and mon.ability_name=="威吓","saved form"):return
	key(KEY_ENTER)
	await frames()
	await menu("队伍")
	await touch(screen().list.get_child(0),"lead")
	await press("携带物品")
	await press("取下当前携带物品")
	await photo("11-cleared")
	expect(mon.form=="" and mon.held=="" and game._bag_count("现形镜")==1,"item returned")
	var before:=JSON.stringify(game.bag_items)
	game._change_held(0,"FLAME_PLATE","火球石板",null)
	expect(mon.held=="" and before==JSON.stringify(game.bag_items),"missing inventory")
	check_rows()

func run()->void:
	await field()
	if checked!=34 or pages<=1 or fusions==0:failed=true
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("FORM COUNTER ","FAIL" if failed else "PASS"," views=",stops," clicks=",touches," combos=",checked," swipes=",slides," pages=",pages)
	quit(int(failed))
