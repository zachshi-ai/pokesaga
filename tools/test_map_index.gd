extends "res://tools/test_menu_tour.gd"
## Render all destinations, including both states of the two-year journey.
func run()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await frames()
	game.title_screen.new_button.pressed.emit()
	await frames()
	var db=root.get_node("Data")
	game._open_world_atlas(true)
	await photo("00-world")
	var atlas=screen()
	for r in db.travel_regions():
		atlas._select_region(r)
		await photo(r)
		if not expect(atlas.chart.art!=null and atlas.chart.points.size()==atlas.regions[r].locations.size(),"missing pins "+r):break
		if r=="unova":
			db.set_unova_era("b2")
			atlas._select_region(r)
			await photo("unova2")
			db.set_unova_era("bw")
		atlas.handle_back()
		await frames()
	await back()
	expect(game.panel_open==0,"map index exit")
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("MAP INDEX ",("FAIL" if failed else "PASS")," screens=",stops)
	quit(1 if failed else 0)
