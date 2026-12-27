extends "res://tools/test_menu_tour.gd"

func type_in(field:LineEdit,q:String)->void:
	if failed:return
	await touch(field,"search")
	field.text=q
	field.text_changed.emit(q)
	key(KEY_ENTER)
	await frames()

func stored_count()->int:
	var total:=0
	for box in game.save_data.boxes:
		for m in box.mons:
			if m is Dictionary and not m.is_empty():total+=1
	return total

func cell(i:int)->void:
	if failed:return
	await touch(screen().contents.get_child(i),"position %d"%i)

func tour()->void:
	await open_game()
	if failed:return
	var P=load("res://core/party.gd")
	var first:Dictionary=game.save_data.boxes[0]
	first.mons.append(P.make(999,72,[15]))
	var extra:Dictionary=P.make(676,19,[15])
	extra["kalos_trim_until"]=int(Time.get_unix_time_from_system())+3600
	game.save_data.party[11]=extra
	await menu("电脑")
	var pc=screen()
	if failed:return
	await photo("10-full")
	await cell(1)
	if not expect(pc.exchange_index==1 and pc.notice.contains("已满") and stored_count()==31,"silent overflow"):return
	await photo("11-swap")
	await back()
	if not expect(pc.exchange_index<0 and game.panel_open==2,"back cancels"):return
	await cell(0)
	await cell(11)
	if not expect(pc.party[11].species_id==70 and first.mons[0].species_id==676 and not first.mons[0].has("kalos_trim_until"),"swap"):return
	await photo("12-exchanged")
	await press("撤销")
	if not expect(pc.party[11].species_id==676 and pc.party[11].has("kalos_trim_until") and pc.boxes[0].mons[0].species_id==70,"undo form"):return
	await press("从队伍存入")
	await cell(7)
	await cell(2)
	if not expect(pc.party[7].species_id==72 and pc.boxes[0].mons[2].species_id==376,"reverse swap"):return
	await press("撤销")
	await press("查找")
	if failed:return
	await photo("13-directory")
	await press("全部")
	if not expect(pc.results.get_child_count()==2,"nonempty"):return
	await photo("14-occupied")
	await type_in(pc.query,"烈咬陆鲨")
	await photo("15-search")
	if not expect(pc.results.get_child_count()==1,"name hit"):return
	await press("前往第199箱")
	await photo("16-direct")
	if not expect(pc.box_index==198 and pc.highlighted==[0] and not pc.showing_party,"direct hit"):return
	await press("整理")
	if failed:return
	await type_in(pc.proposed_name,"山洞的伙伴")
	await photo("17-rename")
	await press("保存名称")
	if not expect(pc.boxes[198].name=="山洞的伙伴","rename"):return
	await press("整理")
	await press("选择要移走")
	await cell(0)
	if failed:return
	await type_in(pc.query,"200")
	await photo("18-destination")
	await press("前往第200箱")
	if not expect(pc.boxes[198].mons[0].is_empty() and pc.boxes[199].mons[0].species_id==445,"cross box"):return
	await press("撤销")
	if not expect(pc.boxes[199].mons.is_empty() and pc.boxes[198].mons[0].species_id==445 and pc.boxes[198].name=="山洞的伙伴","cross undo"):return
	await press("查找")
	if failed:return
	await type_in(pc.query,"#999")
	await press("前往第1箱")
	await photo("19-last")
	var last:Control=pc.contents.get_child(29)
	if not expect(pc.scroller.get_global_rect().encloses(last.get_global_rect()) and pc.highlighted==[29],"last slot offscreen"):return
	await slide_scroll(pc.scroller,-136)
	if not expect(pc.exchange_index<0 and pc.scroller.scroll_vertical>0,"swipe picked member"):return
	await press("上一箱")
	await press("从队伍存入")
	await cell(11)
	if not expect(pc.box_index==199 and pc.boxes[199].mons[0].species_id==676 and pc.party[11].is_empty(),"deposit"):return
	await photo("20-stored")
	await press("从箱子取出")
	await cell(0)
	await back()
	await back()
	if not expect(game.panel_open==0 and stored_count()==31,"PC closed"):return
	game._restore_from_save()
	await frames()
	if not expect(stored_count()==31 and game.save_data.party[11].species_id==676 and not game.save_data.party[11].has("kalos_trim_until") and game.save_data.boxes[198].name=="山洞的伙伴","reload"):return
	game.save_data.party=P.compact([game.save_data.party[0]])
	key(KEY_ENTER)
	await frames()
	await menu("电脑")
	await press("下一箱")
	await press("从队伍存入")
	await cell(0)
	await photo("21-last-chance")
	await press("保留在队伍")
	if not expect(stored_count()==31 and not game.save_data.party[0].is_empty(),"last member cancelled"):return
	await cell(0)
	await press("仍要存入")
	if not expect(stored_count()==32 and game.save_data.party[0].is_empty(),"last member confirmed"):return
	await press("撤销")
	if not expect(stored_count()==31 and not Save.load_game().party[0].is_empty(),"last undo save"):return
	await back()
	await back()

func run()->void:
	await tour()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("BOX MOVES ",("FAIL" if failed else "PASS")," screens=",stops," clicks=",touches)
	quit(1 if failed else 0)
