extends "res://tools/test_battle_commands.gd"
## Test decisions at the window's actual command boundary. Explicit move
## indices (recordings and peer decisions) must remain authoritative.
func run()->void:
	root.get_node("Data").load_core_tables()
	combat=load("res://core/battle.gd")
	var hero:Dictionary=combat.make_combatant(143,69,[150])
	var foe:Dictionary=combat.make_combatant(25,32,[33,84,86,98])
	view=load("res://scenes/battle_ui.gd").new()
	root.add_child(view)
	view.setup([hero],[foe],12,[],"练习对象")
	view._process(2.0)
	var engine=view.battle
	foe.pp=[0,4,0,0]
	pick("战斗")
	pick("跃起")
	expect(foe.pp==[0,3,0,0] and not str(view.pending).contains("挣扎"),"trainer played the only live move")
	foe.pp=[3,3,3,3]
	var choices:={}
	for i in 128:choices[engine.opponent_move(false)]=true
	expect(choices.size()==4,"wild can select all four moves")
	foe.disabled={"move":33,"turns":3}
	foe.no_repeat=1
	foe.last_move=98
	foe.taunt=3
	for i in 32:expect(engine.opponent_move(i%2==1)=="move:1","restrictions")
	foe.disabled={}
	foe.no_repeat=0
	foe.taunt=0
	hero.types=["ground"]
	foe.moves=[84,33]
	foe.pp=[5,5]
	for i in 40:expect(engine.opponent_move(true)=="move:1","trainer avoids immunity")
	engine.run_turn("none","move:0")
	expect(foe.pp==[4,5],"explicit action")
	foe.moves=[33,19]
	foe.pp=[5,1]
	engine.run_turn("none","move:1")
	expect(foe.pp==[5,0] and foe.charging.get("move")==19,"charged final PP")
	expect(engine.opponent_move(true)=="move:1","must release")
	engine.run_turn("none",engine.opponent_move(false))
	expect(foe.pp==[5,0] and foe.charging.is_empty() and not foe.semi_invuln,"released without spending another PP")
	var bird:Dictionary=combat.make_combatant(18,39,[33,19])
	bird.pp=[1,1]
	begin([bird])
	pick("战斗")
	pick("飞翔")
	settle()
	pick("战斗")
	await preload("walk_photo.gd").save(self,"last-pp")
	expect(view.move_menu.get_node("Move0").disabled and not view.move_menu.get_node("Move1").disabled,"can release from touchscreen")
	pick("飞翔")
	expect(not bird.semi_invuln and bird.pp==[1,0] and not str(view.pending).contains("挣扎"),"final PP hit")
	view.queue_free()
	for i in 5:await process_frame
	print("OPPONENT CHOICES ","PASS" if failures==0 else "FAIL")
	quit(1 if failures else 0)
