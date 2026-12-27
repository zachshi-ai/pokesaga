extends "res://tools/test_firered_passages.gd"
## Project the actual walking sprite against the actual button shapes.
## The camera is clipped at both southern corners of the wharf.
var snapshots:=""
var seen:={}
var examined:=0

func survey(mid:String)->void:
	var w=game.world
	var db=root.get_node("Data")
	w.load_map(db.load_map("galar",mid))
	game._set_hud_visible(true)
	game._refresh_hud()
	var guard=game.get_node("FieldButtons")
	var original:={}
	for button in guard.pads:original[button]=button.get_global_rect()
	for edge in [-1,1]:
		for y in range(1,w.tile_size.y-1):
			for col in range(1,mini(7,w.tile_size.x-1)):
				var p:=Vector2i(col if edge<0 else w.tile_size.x-1-col,y)
				if w.is_blocked(p) or w.is_water(p) or not w.warp_at(p).is_empty():continue
				w.warp_to(p)
				w.finish_walk()
				w.cam.force_update_scroll()
				guard._process(0.)
				var actor:Sprite2D=w._player_sprite
				var hero:=actor.get_global_transform_with_canvas()*actor.get_rect()
				examined+=1
				for b in guard.pads:
					if not b is Button:continue
					var hit:Rect2=b.get_global_rect()
					check(hit==original[b] and not b.disabled,"moved or disabled "+b.text)
					if not hero.has_point(hit.get_center()):continue
					check(b.modulate.a<.21 and b.modulate.a>.10,"opaque or invisible "+b.text)
					if seen.has(b.text):continue
					seen[b.text]=true
					if not snapshots.is_empty():
						await process_frame
						await RenderingServer.frame_post_draw
						root.get_texture().get_image().save_png(snapshots+"/"+mid+str(seen.size())+".png")
					if b==game._btn_b:
						touch(4,"run",true)
						check(game.run_held,"faded B lost")
						touch(4,"run",false)
						check(not game.run_held,"held run")
					for item in game._dpad:
						if item.btn==b:check(game._field_key_at(hit.get_center())==item.key,"direction")
	# With automatic scenery fading switched off, no traces of the
	# player's previous corner should remain when the camera centres.
	guard.configure(guard.FIXED)
	w.warp_to(Vector2i(w.tile_size/2))
	w.finish_walk()
	w.cam.force_update_scroll()
	guard._process(0.)
	for button in guard.pads:
		if button is Button:check(is_equal_approx(button.modulate.a,1.),"stale "+button.text)

	guard.configure(guard.AUTO)

func run()->void:
	Save.use_test_slot()
	var args:=OS.get_cmdline_user_args()
	if args and args[0].is_absolute_path():snapshots=args[0]
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"galar")
	game._close_all_dialogs()
	for mid in ["galar_wyndon","galar_hulbury","galar_postwick","galar_1","galar_motostoke",
			"galar_turffield","galar_meetup","galar_stow","galar_spikemuth","galar_circhester","galar_pass_armor_fields"]:
		await survey(mid)
	check(seen.size()==7,"unverified keys "+str(seen.keys()))
	print("FIELD BUTTONS ","FAIL" if failed else "PASS"," controls=",seen.size()," positions=",examined)
	game.queue_free()
	for frame in 5:await process_frame
	Save.clear_test_slot()
	quit(int(failed))
