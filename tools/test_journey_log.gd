extends "res://tools/test_menu_tour.gd"
## Run with --script res://tools/test_journey_log.gd. Optional screenshot
## folder goes after --. Never open or modify the player's own slot.
const Summary:=preload("res://core/journey_summary.gd")

func check_totals()->void:
	var old:={"origin":"johto","flags":{"j_gear":true,"j2_badge_brock":true},"badges":["飞翼徽章","灰色徽章"]}
	var snapshot:=JSON.stringify(old)
	expect(Summary.progress(old,"johto")=="城都  ·  徽章 2/16","legacy regional progress")
	expect(Summary.marks(old,"kanto").is_empty(),"Johto rematches must not grant Kanto badges")
	expect(snapshot==JSON.stringify(old),"legacy preview changed the file")
	var copy:={"flags":{"u2_started":true},"regional_badges":{"unova":["基础徽章"],"unova_bw2":["基础徽章","毒烟徽章"]}}
	expect(Summary.progress(copy,"unova")=="合众·两年后  ·  徽章 2/8","active sequel")
	copy.flags.u1_memory=true
	expect(Summary.progress(copy,"unova")=="合众·前篇  ·  徽章 1/8","active memory")
	for pair in Summary.PARENT:
		expect(Summary.active(copy,pair)==Summary.PARENT[pair],"subregion "+pair)
	var dex:={"dex":{"seen":[1,2],"caught":[2]},"dex_caught":[2],"dex_seen":[3,3],
		"party":[{"species_id":4,"fused_part":{"species_id":2}}],"boxes":[{"mons":[{"species_id":5}]}]}
	expect(load("res://core/dex_variants.gd").preview_totals(dex)=={"seen":5,"caught":3},"split seen and owned records")

func button_in(view:Control,key_name:String)->Control:
	return view.find_child(key_name,true,false) as Control

func run()->void:
	check_totals()
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	game.snd.music_on=false
	game.snd.sfx_on=false
	await frames()
	await touch(game.title_screen.new_button,"new game")
	var start:Vector2i=game.world.player_pos
	await touch(game.ui_layer.get_node("StartKey"),"START")
	await photo("01-start")
	var menu=game.start_menu
	expect(not menu.summary.get_global_rect().intersects(menu.frame.get_global_rect()),"status clear of menu")
	menu.show_field_status("梦境小屋·起居室",Vector2i(7,10),1305528,"合众·两年后  ·  徽章 8/8")
	await frames()
	var line:Label=menu.badge_line
	var length:=line.get_theme_font("font").get_string_size(line.text,HORIZONTAL_ALIGNMENT_LEFT,-1,line.get_theme_font_size("font_size")).x
	expect(length<=line.size.x and menu.summary.get_global_rect().end.x<menu.frame.position.x,"long region with seven-digit balance")
	game._start_details(false)
	await touch(menu.journey_key,"旅程")
	if not expect(game.panel_open==2 and screen().has_method("overview"),"opening journal"):
		finish()
		return
	var ledger=screen()
	expect(not button_in(ledger,"Chapter_kanto").disabled and button_in(ledger,"Chapter_unova_bw2").disabled,"unvisited chapters")
	await photo("02-new")
	await touch(button_in(ledger,"Chapter_kanto"))
	expect(button_in(ledger,"Champions").disabled,"no champion before first league")
	await photo("03-undiscovered")
	await back()
	await back()
	expect(menu.visible and menu.selected==0 and game.panel_open==1,"return to same start row")
	await back()
	varied_team()
	var data:Dictionary=game.save_data
	data.regional_badges.kanto=load("res://core/region_journey.gd").KANTO.duplicate()
	data.regional_badges.johto=load("res://core/region_journey.gd").JOHTO+data.regional_badges.kanto
	data.regional_badges.alola=["美乐美乐大考验印章","阿卡拉大考验印章","乌拉乌拉大考验印章","波尼大考验印章"]
	data.flags.a_version="ultra_moon"
	data.hall_of_fame={"kanto":data.party.duplicate(true),"unova_bw":[data.party[0]],"unova_b2":[data.party[1]]}
	expect(Summary.hall(data,"unova")[0].species_id!=Summary.hall(data,"unova_bw2")[0].species_id,"distinct Unova rosters")
	var observed:=JSON.stringify([data.regional_badges,data.hall_of_fame,data.dex,data.dex_variants,data.flags])
	key(KEY_ENTER)
	await frames()
	key(KEY_DOWN)
	key(KEY_LEFT)
	await frames()
	if not expect(game.panel_open==2,"keyboard left shortcut"):
		finish()
		return
	ledger=screen()
	await photo("04-overview")
	for id in ["johto","alola","kanto"]:
		await touch(button_in(ledger,"Chapter_"+id))
		expect(ledger.selected==id and not ledger.showing_team,"record "+id)
		await photo("05-"+id)
		if id=="kanto":
			await touch(button_in(ledger,"Champions"))
			expect(ledger.showing_team and button_in(ledger,"Member11")!=null,"twelfth champion visible")
			await photo("06-party")
		await back()
		expect(ledger.selected=="" and root.gui_get_focus_owner()==button_in(ledger,"Chapter_"+id),"return to chapter "+id)
	await back()
	expect(game.start_menu.visible and game.start_menu.selected==1,"preserve previous menu item")
	pad(JOY_BUTTON_DPAD_LEFT)
	await frames()
	expect(screen().has_method("overview"),"controller left shortcut")
	pad(JOY_BUTTON_A)
	await frames()
	expect(screen().get("selected")=="kanto","controller opens current chapter")
	pad(JOY_BUTTON_B)
	await frames()
	pad(JOY_BUTTON_B)
	await frames()
	expect(game.start_menu.visible and game.panel_open==1,"back on controller")
	expect(observed==JSON.stringify([data.regional_badges,data.hall_of_fame,data.dex,data.dex_variants,data.flags]),"journal must be read-only")
	expect(game.world.player_pos==start,"no movement under record")
	await back()
	game.queue_free()
	await frames()
	Save.clear_test_slot()
	print("JOURNEY LOG ","FAIL" if failed else "PASS"," views=",stops," taps=",touches)
	quit(int(failed))
