extends "res://tools/test_menu_tour.gd"
## Use the real title, a test-only file picker response, the same storage
## codec and the same save/continue path used on each platform.
var local:Array[String]=[]
var path:=""
var length:=0
var desk

func enter()->void:
	await touch(game.title_screen.storage_button,"title copies")
	desk=game.title_screen.storage

func button(text:String)->void:
	await touch(find_button(desk,text),text)

func preview()->void:
	desk.waiting=true
	desk.selected(true,PackedStringArray([path]),0,false)
	await frames()

func inspect_bad(data:Dictionary,why:String)->void:
	var body:=JSON.stringify({"journey":data,"photos":[]})
	var payload:=JSON.stringify({"format":"PokeSaga/1","body":body,"check":body.sha256_text()}).to_utf8_buffer()
	var Copy=load("res://core/travel_copy.gd")
	expect(Copy.unpack(payload).has("error"),"accepted broken "+why)

func transfers()->void:
	var Copy=load("res://core/travel_copy.gd")
	await photo("00-first")
	await enter()
	await photo("01-no-save")
	if failed:return
	expect(find_button(desk,"导出存档").disabled and find_button(desk,"恢复上一份").disabled,"empty desk disables export")
	await back()
	await touch(game.title_screen.new_button,"first start")
	await frames()
	varied_team()
	# Marker in the last slot, plus a real locally composed photograph.
	game.save_data.boxes[199].mons.resize(29)
	game.save_data.boxes[199].mons.fill({})
	game.save_data.boxes[199].mons.append(game.save_data.party[0].duplicate(true))
	game.save_data.flags.s_started=true
	game.save_data.chapters.sinnoh="carried"
	game.save_data.regional_badges.sinnoh=["石炭徽章"]
	game.save_data.play_time=3820
	var photo_ui=load("res://scenes/alola_photo_studio.gd").new()
	game.menu_layer.add_child(photo_ui)
	photo_ui.start(game,game.save_data.party[1])
	photo_ui.shutter()
	photo_ui.queue_free()
	await frames()
	var bytes:=FileAccess.get_file_as_bytes("user://alola-album/"+str(game.save_data.alola_photos[0].file))
	local.append(str(game.save_data.alola_photos[0].file))
	game._show_title()
	await photo("02-title")
	await enter()
	await photo("03-current")
	var raw:=Save.existing()
	var source:=FileAccess.get_file_as_bytes(Save.slot)
	var records:=load("res://core/dex_variants.gd")
	var preview_before:=JSON.stringify(raw)
	var restored=raw.duplicate(true)
	records.restore(restored)
	expect(records.preview_count(raw)==load("res://core/dex_catalog.gd").aggregate(restored.dex.seen+restored.dex.caught).size(),"count includes missing box sightings")
	expect(JSON.stringify(raw)==preview_before,"preview left dex and members untouched")
	var out:Dictionary=Copy.pack(raw)
	if not expect(out.has("bytes") and int(out.missing)==0,"portable photo "+str(out.get("error",""))):return
	length=out.bytes.size()
	path=Save.slot+".transfer"
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():path=args[0].path_join("PokeSaga-fixture.json")
	desk.export_data=out
	desk.waiting=true
	desk.selected(true,PackedStringArray([path]),0,true)
	await photo("04-exported")
	if not expect(FileAccess.get_file_as_bytes(path)==out.bytes,"write transfer"):return
	await preview()
	await photo("05-cancel")
	await back()
	expect(FileAccess.get_file_as_bytes(Save.slot)==source,"cancel changed current file")
	var corrupt:PackedByteArray=out.bytes.duplicate()
	corrupt[corrupt.size()/2]=0
	desk.show_preview(Copy.unpack(corrupt))
	await photo("06-broken")
	expect(desk.preview.is_empty() and FileAccess.get_file_as_bytes(Save.slot)==source,"short or broken file")
	expect(Copy.unpack("[]".to_utf8_buffer()).has("error"),"foreign file")
	for bad in [{"pos":[4]},{"version":99},{"map":"../bad"},{"flags":[]},{"party":[{"level":2,"species_id":-2}]},{"boxes":[{"mons":"bad"}]},{"box":{}},{"dex_seen":[{}]},{"dex_variants":{"bad":[]}},{"party":[{"species_id":6,"fused_part":{"species_id":-1}}]},{"bag":[9]},{"alola_photos":[{"file":"../save.json"}]}]:
		inspect_bad(raw.merged(bad,true),str(bad.keys()[0]))
	await back()
	await touch(game.title_screen.new_button,"new")
	await touch(game.title_screen.confirm_button,"confirm fresh")
	await frames()
	if failed:return
	expect(game.save_data.party.is_empty() and Save.previous().party.size()==12,"automatic previous")
	game.save_data.money=419
	game._persist()
	game._show_title()
	await frames()
	await enter()
	await photo("07-previous-active")
	await button("恢复上一份")
	await photo("08-previous")
	await button("确认恢复")
	await frames()
	expect(Save.existing().party.size()==12 and Save.previous().money==419,"restore")
	await enter()
	await button("恢复上一份")
	await button("确认恢复")
	await frames()
	expect(Save.existing().money==419,"restore reverse")
	await enter()
	await preview()
	await photo("09-transfer")
	await button("确认导入")
	await frames()
	var check:=Save.existing()
	if not expect(check.party.size()==12 and check.flags.s_started and Save.previous().money==419,"imported with backup"):return
	expect(check.dex_variants==raw.dex_variants and check.regional_badges==raw.regional_badges,"exported values differ")
	var new_file:=str(check.alola_photos[0].file)
	if not expect(new_file!=local[0] and new_file.begins_with("photo-copy-"),"unique image path"):return
	local.append(new_file)
	for key in local:expect(FileAccess.get_file_as_bytes("user://alola-album/"+key)==bytes,"full photo")
	await photo("10-restored")
	await touch(game.title_screen.continue_button,"resume")
	await frames()
	expect(game.save_data.boxes[199].mons[29].species_id==6 and game.save_data.party[1].shiny_kind=="square","last box and shine")
	# The loose member in box 199 was placed there without recording its
	# encounter. Normal save migration finds it when Continue is pressed.
	var expected:=raw.duplicate(true)
	load("res://core/dex_variants.gd").restore(expected)
	expect(game.save_data.regional_badges.sinnoh==raw.regional_badges.sinnoh and game.save_data.dex_variants==expected.dex_variants,"badges and dex after migration")
	await touch(game.ui_layer.get_node("StartKey"),"START")
	await menu("队伍")
	await photo("11-team")

func run()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	game.snd.music_on=false
	game.snd.sfx_on=false
	await frames()
	await transfers()
	game.queue_free()
	for i in 6:await process_frame
	for key in local:DirAccess.remove_absolute(ProjectSettings.globalize_path("user://alola-album/"+key))
	if path==Save.slot+".transfer" and FileAccess.file_exists(path):DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	Save.clear_test_slot()
	print("TRAVEL COPY ","FAIL" if failed else "PASS"," bytes=",length," views=",stops," touches=",touches)
	quit(1 if failed else 0)
