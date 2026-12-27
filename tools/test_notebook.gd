extends "res://tools/test_box_moves.gd"
var ui
var sample:Dictionary

func search_entry(q:String)->void:
	if failed:return
	await type_in(ui.search,q)
	if not expect(ui.matches.size()==1,"unique result "+q):return
	await touch(ui.grid.get_child(0),q)

func tour()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await frames()
	await touch(game.title_screen.new_button)
	await touch(game.ui_layer.get_node("StartKey"))
	await menu("图鉴")
	ui=screen()
	await press("查看全部编号")
	await photo("01-hidden")
	if not expect(ui.matches.size()==1003 and ui.pages==168,"national pagination"):return
	await touch(ui.page_text)
	await photo("02-jump")
	await type_in(ui.chooser.find_children("*","LineEdit",true,false)[0],"168")
	if not expect(ui.page==167 and ui.next_btn.disabled,"last page"):return
	await photo("03-last")
	await touch(ui.grid.get_child(0))
	await photo("04-hidden")
	if not expect(ui.current.is_empty(),"unseen entry"):return
	await back()
	await back()
	varied_team()
	var entries=load("res://core/dex_catalog.gd")
	var records=load("res://core/dex_variants.gd")
	for s in [{"species_id":990},{"species_id":19,"form":"RATTATA_ALOLA","shiny_kind":"square"},
			{"species_id":585,"form":"DEERLING_WINTER"},{"species_id":6,"form":"CHARIZARD_GMAX"},
			{"species_id":666,"form":"SPEWPA_POLAR"},{"species_id":493,"form":"ARCEUS_FIRE"}]:
		records.record(game.save_data,s,false)
	for v in entries.variants(869):
		records.record(game.save_data,{"species_id":869,"form":v.art_key},false)
	for s in ["star","square"]:
		records.record(game.save_data,{"species_id":869,"form":"ALCREMIE_MATCHA_CREAM_RIBBON","shiny_kind":s},true)
	sample=game.save_data.dex_variants.duplicate(true)
	await menu("图鉴")
	ui=screen()
	await touch(ui.filter_button)
	await photo("05-filters")
	await press("太晶化")
	if not expect(ui.matches==[6],"actual tera only"):return
	await touch(ui.grid.get_child(0))
	if not expect(ui.shiny_kind=="none" and ui.tera=="water","water preselected"):return
	await photo("06-tera")
	await press("看背面")
	await photo("07-rear")
	if not expect(ui.rear,"rear"):return
	await press("实遇记录")
	await photo("08-records")
	await press("基础形态　★")
	if not expect(ui.shiny_kind=="star" and ui.tera=="" and not ui.giant,"invented star tera"):return
	await press("战斗状态")
	await press("查看所有实遇")
	await press("基础形态　普通 · 极巨化")
	await photo("09-giant")
	if not expect(ui.giant and ui.current.kind=="base" and ui.shiny_kind=="none","giant"):return
	await press("实遇记录")
	await press("超极巨化")
	await photo("10-gmax")
	if not expect(ui.current.kind=="gmax" and not ui.giant,"separate gigantamax"):return
	await back()
	if not expect(ui.status==10 and ui.matches==[6],"remember filters"):return
	await touch(ui.filter_button)
	await press("已见")
	await search_entry("#990")
	await photo("11-paradox")
	if not expect(ui.entry==232 and ui.options.size()==1 and ui.current.species_id==990 and ui.notebook.caption(232)=="铁辙迹","paradox label"):return
	await back()
	await type_in(ui.search,"顿甲")
	await photo("12-no-parent")
	if not expect(ui.matches.is_empty(),"unseen parent name"):return
	await press("清除筛选")
	await search_entry("冬天")
	await photo("13-winter")
	if not expect(ui.entry==585 and ui.current.art_key=="DEERLING_WINTER","seasons"):return
	await back()
	await search_entry("869")
	await photo("14-dessert")
	if not expect(ui.options.size()==64 and ui.notebook.albums[869].size()==66,"form count"):return
	await press("形态")
	await press("造型")
	await photo("15-decor")
	await type_in(ui.chooser.find_children("*","LineEdit",true,false)[0],"matcha")
	await photo("16-matcha")
	await press("全部")
	await photo("17-categories")
	await back()
	await press("实遇记录")
	await type_in(ui.chooser.find_children("*","LineEdit",true,false)[0],"方块闪")
	await photo("18-square")
	await touch(ui.chooser.find_children("*","GridContainer",true,false)[0].get_child(0))
	await photo("19-ribbon")
	if not expect(ui.shiny_kind=="square" and ui.current.art_key=="ALCREMIE_MATCHA_CREAM_RIBBON","wrong record"):return
	await press("查看种族值")
	await photo("20-stats")
	await back()
	await back()
	await type_in(ui.search,"")
	await touch(ui.region_button)
	await press("阿罗拉")
	await search_entry("#19")
	await photo("21-regional")
	if not expect(ui.gen==7 and ui.entry==19 and ui.shiny_kind=="square","regional first"):return
	await back()
	await back()
	await back()
	expect(game.panel_open==0 and sample==game.save_data.dex_variants,"view updated encounters")

func run()->void:
	await tour()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("NOTEBOOK ",("FAIL" if failed else "PASS")," screens=",stops," clicks=",touches)
	quit(1 if failed else 0)
