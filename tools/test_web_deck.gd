extends "res://tools/test_menu_tour.gd"
## Exercise controller events as received from the portrait browser deck.
var deck
var signals:=0

func send(tag:String,value:bool)->void:
	signals+=1
	deck.deliver([tag,value])
	Input.flush_buffered_events()

func thumb(tag:String)->void:
	send(tag,true)
	await frames()
	send(tag,false)
	await frames()

func walk(tag:String,goal:Vector2i)->void:
	send(tag,true)
	for frame in 180:
		await process_frame
		if game.world.player_pos==goal:break
	send(tag,false)
	for frame in 24:await process_frame
	expect(game.world.player_pos==goal,"walk "+tag+" got "+str(game.world.player_pos))

func run_deck()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await frames()
	deck=game.web_controls
	send("docked",true)
	await thumb("a")
	if not expect(not is_instance_valid(game.title_screen),"start using only the deck"):return
	var start=game.ui_layer.get_node("StartKey")
	if not expect(not game._btn_a.visible and not start.visible and game._field_key_at(game._btn_b.get_global_rect().get_center()).is_empty(),"no invisible hit targets"):return
	await photo("01-portrait")
	await thumb("start")
	await thumb("down")
	if not expect(game.start_menu.selected==1,"team selected"):return
	await photo("01a-portrait-menu")
	if not expect(not game.start_menu.get_node("StartKey").visible and game.start_menu.row_height>=36,"single start and tall rows"):return
	send("docked",false)
	await photo("01b-landscape-menu")
	if not expect(game.start_menu.get_node("StartKey").visible and game.start_menu.selected==1,"same row on rotation"):return
	send("docked",true)
	await thumb("a")
	if not expect(game.panel_open==2,"team opens"):return
	await photo("02-menu")
	await thumb("b")
	if not expect(game.panel_open==1 and game.start_menu.selected==1,"B closes one level"):return
	await thumb("start")
	if not expect(game.panel_open==0 and not start.visible,"START returns"):return
	send("b",true)
	await walk("right",Vector2i(11,6))
	if failed:return
	await walk("up",Vector2i(11,2))
	if failed:return
	send("left",true)
	for i in 68:await process_frame
	await photo("03-arrival")
	if not expect(game.world.map_data.id=="pallettown_playershouse_1f" and game.world.player_pos==Vector2i(10,2),"held left did not travel another square on next map "+game.world.map_data.id+str(game.world.player_pos)):return
	if not expect(game.controls.direction().is_empty(),"old gesture released"):return
	send("left",false)
	send("b",false)
	send("b",true)
	send("down",true)
	await frames()
	send("docked",false)
	if not expect(game.controls.direction().is_empty() and not game.controls.running() and start.visible and game._btn_a.visible,"rotate and release"):return
	await photo("04-landscape")
	send("down",false)
	send("b",false)
	var count:=0
	var font:Font=ThemeDB.get_default_theme().default_font
	for ch in "筛浏诊厩噜闩筐箔鞍▾ϟ⚔₽↺↻⇠✦✧↘⇄":
		expect(font.has_char(ch.unicode_at(0)),"missing symbol "+ch)
		count+=1
	var screen_layer:=CanvasLayer.new()
	screen_layer.layer=21
	root.add_child(screen_layer)
	var page:=ColorRect.new()
	page.color=Color("#113537")
	screen_layer.add_child(page)
	page.size=Vector2(480,320)
	for i in 3:
		var line:=Label.new()
		page.add_child(line)
		line.text="筛选 浏览器 战斗 ▾ ϟ ⚔ ₽ ↺ ↻ ⇠ ✦ ✧ ↘ ⇄"
		line.position=Vector2(12,35+i*75)
		line.add_theme_font_size_override("font_size",[13,16,21][i])
	await photo("05-letters")
	screen_layer.queue_free()
	print("TEXT glyphs=",count)

func run()->void:
	await run_deck()
	if is_instance_valid(game):
		game.queue_free()
		for i in 6:await process_frame
	Save.clear_test_slot()
	print("WEB DECK ","FAIL" if failed else "PASS"," views=",stops," signals=",signals)
	quit(int(failed))
