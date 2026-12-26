extends "res://tools/test_sinnoh_theatre.gd"

const RING:="veilstone_city_gym"
const Boxing=preload("res://core/platinum_boxing.gd")
# A short path to the fourth badge. Then a separate run striking every stack.
const QUICK:=[
	[4,[14,28],[1,0],[19,28],[20,28]],
	[7,[21,27],[0,-1],[21,22],null],
	[3,[9,22],[-1,0],[3,22],null],
	[5,[17,12],[-1,0],[13,12],[12,12]],
	[5,[14,12],[-1,0],[9,12],[8,12]],
	[2,[7,9],[1,0],[11,9],[12,9]]
]
const ALL:=[
	[1,[4,25],[0,-1],[4,14],null],
	[4,[14,28],[1,0],[19,28],[20,28]],
	[7,[21,27],[0,-1],[21,22],null],
	[3,[9,22],[-1,0],[3,22],null],
	[1,[3,14],[1,0],[7,14],[8,14]],
	[3,[3,21],[0,1],[3,22],[3,23]],
	[6,[20,20],[0,-1],[20,14],[20,13]],
	[8,[23,12],[0,1],[23,29],[23,30]],
	[5,[15,12],[1,0],[18,12],[19,12]],
	[5,[19,12],[-1,0],[16,12],null],
	[5,[17,12],[-1,0],[13,12],[12,12]],
	[5,[14,12],[-1,0],[9,12],[8,12]],
	[0,[3,11],[0,1],[3,16],null],
	[0,[2,16],[1,0],[7,16],[8,16]],
	[2,[7,9],[1,0],[11,9],[12,9]],
	[2,[10,9],[1,0],[21,9],[22,9]]
]
var strikes:=0
var stacks:=0
var posters:=0
var punches:={}

func check_ring()->void:
	if not issues.is_empty():return
	var icons:=marks()
	var s:=Gym.state(world)
	for i in s.bags.size():
		var p:=Gym.point(s.bags[i])
		if not world.blocked_by_terrain(p) or icons.get("bag_"+str(i))!=p*16+Vector2i(0,-8):
			report("bag missing at "+str(p))
	for tire in s.tires:
		if not world.blocked_by_terrain(Gym.point(tire)):report("soft wheel")
	for pt in world.map_data.platinum_gym.tires:
		var v:=Gym.point(pt)
		if Boxing.index(s.tires,v)<0 and Boxing.index(s.bags,v)<0 and not world.map_data.physics.collision[v.y][v.x] and world.blocked_by_terrain(v):
			report("wheel did not unblock "+str(v))

func hit(row:Array)->void:
	var stance:=Gym.point(row[1])
	var d:=Gym.point(row[2])
	if not seek(stance.x,stance.y):return
	var s:=Gym.state(world)
	if Boxing.index(s.bags,stance+d)!=row[0]:report("stance "+str(row));return
	var remaining:int=s.tires.size()
	world.facing=DIR[d]
	game._on_action()
	if Gym.point(s.bags[row[0]])!=Gym.point(row[3]):report("bag not moved "+str(row));return
	if row[4]!=null:
		if s.tires.size()!=remaining-1 or Boxing.index(s.tires,Gym.point(row[4]))>=0:report("stack was not hit "+str(row))
		stacks+=1
	elif s.tires.size()!=remaining:report("distant stack moved")
	punches[row[0]]=true
	strikes+=1
	# Seek to the end of the short swing, then check the live rendering.
	for tween in get_processed_tweens():
		if tween.is_valid():tween.custom_step(0.85)
	check_ring()

func challenge(rows:Array)->void:
	load_start("veilstone",12,36)
	crossing(U,RING,12,30)
	check_ring()
	if not issues.is_empty():return
	if not use_at(13,30):return
	expect_message()
	if not seek(3,24):return
	world.facing="right"
	game._on_action()
	if Gym.point(Gym.state(world).bags[1])!=Vector2i(4,24):report("moved against rail")
	for i in rows.size():
		hit(rows[i])
		if not issues.is_empty():return
		if i%3==2:
			var p:Vector2i=world.player_pos
			game._persist()
			game._restore_from_save()
			game._close_all_dialogs()
			world.finish_walk()
			if world.player_pos!=p:report("lost stance")
			check_ring()
			restored+=1
		await process_frame
	for x in [10,12,14]:
		if not use_at(x,3):return
		expect_message()
		posters+=1
	if rows==ALL:
		if not Gym.state(world).tires.is_empty():report("incomplete clearance")
		if not use_at(12,5):return
		check_scene("s_badge_4",true)
	leave(12,30,D,"veilstone",12,36)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	game._flags().merge({"s_solaceon":true,"s_veil_wake":true,"s_badge_3":true},true)
	await challenge(QUICK)
	if issues.is_empty():
		game._flags().erase("pl_gym_sinnoh_"+RING)
		await challenge(ALL)
	if issues.is_empty() and [strikes,punches.size(),stacks,posters,bosses]!=[22,9,15,6,1]:report("incomplete training")
	print("FIGHT SCHOOL ","PASS" if issues.is_empty() else "FAIL"," entries=",transitions," bags=",punches.size()," punches=",strikes,
		" tires=",stacks," posters=",posters," reloads=",restored," battles=",bosses," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
