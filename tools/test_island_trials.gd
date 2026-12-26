extends "res://tools/island_route.gd"
## Route 2 and the two versions of the Meadow detour.
func circuit(v:String)->void:
	var ultra:=v.begins_with("ultra")
	enter("alola_2",{"a_started":true,"a_version":v,"a_starter":722,"a_rotom":true,"a_ilima":true})
	check_gate("cavern",false)
	if not through("cavern",Vector2i.UP):return
	for id in ["a_trial_cave","a_den1","a_den2","a_cave_grunt","a_den3"]:
		check_gate("cavern_den",true)
		if not await encounter(id):return
	check_gate("cavern_den",false)
	if not through("cavern_den",Vector2i.UP):return
	if not await encounter("a_normal"):return
	if not through("cavern",Vector2i.DOWN):return
	if ultra:
		if not await encounter("a_recon_den"):return
	elif world.npcs.any(func(n):return n.get("role","")=="a_recon_den"):issue("early recon")
	if not through("2",Vector2i.DOWN):return
	if not await encounter("a_z_lesson"):return
	check_gate("3",false)
	if not through("3",Vector2i.RIGHT):return
	if not through("meadow",Vector2i.LEFT):return
	if not through("melemele_meadow",Vector2i.LEFT):return
	if not await encounter("a_nebby_meadow"):return
	if ultra:
		if world.npcs.any(func(n):return n.get("role","")=="a_get_nebby"):issue("early rescue")
		if not through("seaward_cave",Vector2i.LEFT):return
		if not await encounter("a_recon_cave"):return
	if not await encounter("a_get_nebby","ultra_sun" if ultra else "sun"):return
	if ultra and not through("melemele_meadow",Vector2i.RIGHT):return
	if not through("meadow",Vector2i.RIGHT):return
	if not through("3",Vector2i.RIGHT):return
	if not await encounter("a_route3_hau"):return
	through("2",Vector2i.LEFT)

func run()->void:
	await begin("alola","sun")
	var start:Dictionary=game._flags().duplicate(true)
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		game.save_data.flags=start.duplicate(true)
		await circuit(v)
	if transitions!=44 or locks!=32 or cast_count!=50 or retired!=44:issue("coverage")
	print("ISLAND TRIALS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps,
		" crossings=",transitions," gates=",locks," cast=",cast_count," retired=",retired," issues=",problems.size())
	await done()
