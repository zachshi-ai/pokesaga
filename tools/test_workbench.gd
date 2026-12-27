extends "res://tools/test_box_moves.gd"
## Begin at START. Exercise the actual button and focus paths, including
## replacing a cross-region save after both party and box members change.
func digits(seq:String)->void:
	for digit in seq:await press(digit)

func tour()->void:
	await open_game()
	if failed:return
	var P=load("res://core/party.gd")
	var D=root.get_node("Data")
	var base_hp:=int(D.species_of(6).base.hp)
	var before:Dictionary=P.make(6,65,[52])
	before.hp=1
	before.berry=""
	var mx:=int(before.max_hp)
	game.save_data.boxes[199].mons=[before]
	var m:Dictionary=game.save_data.party[11]
	m.held="LEFTOVERS"
	m.berry=""
	m.pp=[8,5,2,7]
	game.save_data.party[0].effort={"hp":252,"def":252}
	game._persist()
	await press("工具")
	await menu("修改器")
	var ui=screen()
	if not expect(ui.body.get_child_count()>0 and not ui.dirty,"fresh"):return
	await photo("10-grid")
	await touch(ui.body.get_child(0).get_child(11),"12")
	await press("等级 ")
	await photo("11-level")
	if not expect(is_instance_valid(ui.modal),"number pad"):return
	await digits("110")
	if not expect(ui.modal.ok.disabled,"over 100"):return
	await photo("12-bounds")
	await press("退格")
	await press("确定")
	if not expect(int(ui.party[11].level)==11 and m.level==79 and ui.dirty,"draft level"):return
	await press("撤销")
	if not expect(ui.party[11].level==79 and not ui.dirty,"undo level"):return
	await press("招式")
	await press("更换招式 撞击")
	await type_in(ui.filter,"火花")
	await press("0052")
	if not expect(ui.party[11].moves==[52,33,58,89] and ui.party[11].pp==[5,8,2,7],"move slot and PP"):return
	await press("PP   5")
	await press("上限")
	await press("确定")
	await photo("13-move")
	await press("物种")
	var count:=int(ui._stock("吃剩的东西"))
	await press("移除此成员")
	await photo("14-remove")
	await back()
	await press("移除此成员")
	await press("确认移除")
	if not expect(ui.party[11].is_empty() and ui._stock("吃剩的东西")==count+1,"held return"):return
	await photo("15-open-slot")
	await press("＋  添加成员")
	await photo("16-choose")
	await press("1 / 129")
	await press("上限")
	await press("确定")
	await photo("17-last")
	await type_in(ui.filter,"#25")
	await press("0025")
	if not expect(ui.party[11].species_id==25,"new species"):return
	await press("撤销")
	await press("撤销")
	if not expect(ui.party[11].species_id==778 and ui.party[11].held=="LEFTOVERS" and ui._stock("吃剩的东西")==count,"undo removal"):return
	await press("方块闪")
	await press("更换物种")
	await type_in(ui.filter,"洛托姆")
	await press("0479")
	await press("形态")
	await photo("18-rotom")
	await press("加热")
	if not expect(str(ui.party[11].form)=="ROTOM_HEAT","form"):return
	await press("›")
	await press("训练")
	await photo("19-train")
	await press("特攻努力值")
	if not expect(ui.modal.upper==6,"510 limit"):return
	await press("上限")
	await press("确定")
	await press("速度个体值")
	await press("下限")
	await press("确定")
	await photo("20-iv")
	if not expect(ui.party[0].effort.spa==6 and P.effective_iv(ui.party[0],"spe")==0,"effort"):return
	await press("物种")
	await press("编辑种族值")
	await press("体力 ")
	await digits("123")
	await press("确定")
	await photo("21-base")
	if not expect(ui.base_id==6 and ui.overrides["6"].hp==123 and int(D.species_of(6).base.hp)==base_hp,"global leaked"):return
	await back()
	if not expect(ui.slot==0 and ui.section=="物种","return to member"):return
	await back()
	await press("背包")
	await press("＋  添加道具")
	await press("全部")
	await photo("22-categories")
	await press("药品")
	await type_in(ui.filter,"全满药")
	await photo("23-found")
	await press("全满药")
	await digits("2345")
	await press("确定")
	if not expect(ui._stock("全满药")==2345 and game._bag_count("全满药")==0,"stock draft"):return
	await photo("24-items")
	await back()
	await photo("25-guard")
	await back()
	if not expect(ui.dirty and not is_instance_valid(ui.modal) and ui._stock("全满药")==2345,"keep editing"):return
	var old_file:=Save.slot
	Save.slot="user://unavailable-"+str(OS.get_process_id())+"/save.json"
	await touch(ui.save_button,"save failure")
	Save.slot=old_file
	await photo("26-failure")
	if not expect(ui.dirty and game._bag_count("全满药")==0 and before.max_hp==mx and int(D.species_of(6).base.hp)==base_hp,"save failed silently"):return
	await press("知道了")
	await back()
	await press("保存并离开")
	var disk:=Save.load_game()
	if not expect(game.panel_open==1 and game._bag_count("全满药")==2345 and int(D.species_of(6).base.hp)==123,"commit"):return
	var remote:Dictionary=disk.boxes[199].mons[0]
	if not expect(int(remote.hp)==1 and remote.max_hp>mx and disk.party[0].effort.spa==6 and int(disk.party[0].max_hp)==164,"box and party"):return
	if not expect(int(disk.party[11].species_id)==479 and disk.party[11].form=="ROTOM_HEAT" and int(disk.party[11].pp[0])==25 and disk.party[11].shiny_kind=="square","reload identity"):return
	await menu("修改器")
	ui=screen()
	await touch(ui.body.get_child(0).get_child(0),"first")
	await press("物种")
	await press("编辑种族值")
	await press("恢复此物种默认值")
	await back()
	await back()
	await back()
	await press("放弃修改")
	if not expect(int(D.species_of(6).base.hp)==123 and Save.load_game().species_override.has("6"),"discard"):return
	await back()
	await back()

func run()->void:
	await tour()
	game.queue_free()
	for i in 6:await process_frame
	root.get_node("Data").apply_species_overrides({})
	Save.clear_test_slot()
	print("WORKBENCH ",("FAIL" if failed else "PASS")," screens=",stops," clicks=",touches)
	quit(1 if failed else 0)
