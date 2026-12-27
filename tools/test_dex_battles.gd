extends "res://tools/test_start_menu.gd"

func run()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await frames()
	game.title_screen.new_button.pressed.emit()
	await frames()
	var Party=load("res://core/party.gd")
	var Records=load("res://core/dex_variants.gd")
	var Catalog=load("res://core/dex_catalog.gd")
	var Battle=load("res://core/battle.gd")
	var table:Dictionary=game.save_data
	table.dex={"seen":[],"caught":[]}
	table.dex_variants={}
	var female:Dictionary=Party.make(25,50,[45])
	female.sex="female"
	Party.set_shiny_kind(female,"square")
	var regional:Dictionary=Party.make(19,50,[45],"RATTATA_ALOLA")
	regional.sex="female"
	Party.set_shiny_kind(regional,"star")
	table.party=Party.compact([female,regional])
	Records.sync_owned(table,table.party)
	expect(Catalog.appearance(female)=="PIKACHU_FEMALE" and Records.status(table.dex_variants,25,"PIKACHU_FEMALE","square")==2 and Records.status(table.dex_variants,25,"","square")==0,"gender appearance")
	expect(Records.status(table.dex_variants,19,"RATTATA_ALOLA","star")==2,"regional form replaced")
	var count:=0
	for num in Catalog.entry_ids():
		for v in Catalog.variants(num):
			if v.kind!="gender":continue
			var girl:Dictionary=Party.make(int(v.species_id),50,[33],v.form)
			if v.form=="":girl.sex="female"
			expect(girl.sex=="female" and Catalog.appearance(girl)==v.art_key,"female key "+v.key)
			count+=1
	expect(count==102,"sex inventory")
	var rival:Dictionary=Party.make(6,50,[45])
	rival.gmax_factor=true
	var b=Battle.new(192)
	b.variant_seen.connect(game._battle_variant_seen.bind(true))
	b.start([regional.duplicate(true)],[rival])
	b.galar_rules=true
	b.galar_power_spot=true
	b.galar_band=true
	b.galar_ace=6
	b.cur_a().galar_intent=true
	b.run_turn("move:0","move:0")
	expect(b.galar_used.a and b.galar_used.b,"stadium move")
	expect(table.dex_variants.get("19|RATTATA_ALOLA|star||giant",0)==2,"missing regional Dynamax")
	expect(Records.status(table.dex_variants,6,"CHARIZARD_GMAX")==1 and not table.dex_variants.has("6|||giant"),"enemy giant")
	var pair=load("res://core/double_battle.gd").new(192)
	pair.variant_seen.connect(game._battle_variant_seen.bind(true))
	var hero=female.duplicate(true)
	var guest=Party.make(395,50,[45])
	hero.trainer_group="first"
	guest.trainer_group="second"
	pair.start([hero,guest],[Party.make(131,50,[45]),Party.make(777,50,[45])])
	expect(395 in table.dex.seen and 395 not in table.dex.caught,"partner ownership")
	var rental=Battle.new(191)
	rental.variant_seen.connect(game._battle_variant_seen.bind(true,true))
	rental.start([Party.make(448,50,[45])],[Party.make(501,50,[45])])
	expect(448 in table.dex.seen and 448 not in table.dex.caught,"loan ownership")
	var rotate=load("res://core/rotation_battle.gd").new(192)
	rotate.variant_seen.connect(game._battle_variant_seen.bind(true))
	rotate.start([female.duplicate(true)],[Party.make(11,42,[33]),Party.make(14,42,[33]),Party.make(40,42,[33])])
	expect(14 not in table.dex.seen and 40 not in table.dex.seen,"bench sightings")
	rotate.rotate("b",1)
	expect(14 in table.dex.seen and 40 not in table.dex.seen and 14 not in table.dex.caught,"rotation sighting")
	expect(Save.save(table),"save")
	var stored:=Save.load_game()
	Records.restore(stored)
	expect(stored.dex_variants==table.dex_variants,"record altered after restore")
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("DEX BATTLES ", "FAIL" if failed else "PASS"," gender forms=",count," records=",stored.dex_variants.size())
	quit(int(failed))
