extends "res://tools/island_visit.gd"
## Circle the mountain in both directions, including the surf-only returns.
const FLAGS={"a_started":true,"a_version":"sun","a_starter":722,"a_rotom":true,"a_hala":true,
	"a_hapu":true,"a_credits":true,"as_cube":true,"as_ub_complete":true,"a_ride_lapras":true}
var guests:=0
var swimmers:=0
var prizes:=0
var saved:=0

func reward(shore:Vector2i,reef:Vector2i,pearl:Vector2i)->void:
	if travel.has(pearl):issue("dry shortcut");return
	if not walk(shore):return
	game._flags().a_ride_sharpedo=false
	if not swim_to(reef+Vector2i.RIGHT):return
	game._on_action()
	if world.object_at(reef).is_empty() or world.step(Vector2i.LEFT):issue("reef open too early");return
	game._close_all_dialogs()
	await photo(current+"-reef")
	game._flags().a_ride_sharpedo=true
	game._on_action()
	if not world.object_at(reef).is_empty():issue("rock still present");return
	if not swim_to(pearl):return
	var old:int=game._bag_count("大珍珠")
	game._on_action()
	if game._bag_count("大珍珠")!=old+1 or world.surfing:issue("pickup");return
	prizes+=1
	game._close_all_dialogs()
	await photo(current+"-isle")
	if not swim_to(shore) or world.surfing:issue("beached");return
	if not game._persist():issue("save");return
	game._restore_from_save()
	if world.player_pos!=shore or not world.object_at(reef).is_empty() or not world.object_at(pearl).is_empty():
		issue("reef progress lost")
	else:saved+=1

func side(x:int,y:int,id:String)->void:
	if speak(Vector2i(x,y),"alola_side",id):
		guests+=1
		await photo(id)

func caldera()->void:
	enter("alola_hauoli_outskirts",FLAGS)
	if not through("hill",Vector2i.UP):return
	await side(46,26,"necrozma")
	await side(76,22,"fly")
	if not through("farthest_hollow",Vector2i.UP):return
	for at in [Vector2i(57,123),Vector2i(61,87),Vector2i(59,70),Vector2i(62,37),Vector2i(76,47),Vector2i(39,53),Vector2i(39,78),Vector2i(74,112)]:
		if walk(at):await photo("hollow"+str(at.x)+"-"+str(at.y))
	if not through("hill",Vector2i.DOWN):return
	if not through("melemele_sea",Vector2i.DOWN):return
	for row in world.npcs:
		if not row.has("alola_trainer"):continue
		if speak(vec(row.at),"alola_trainer",row.alola_trainer):
			swimmers+=1
			await photo("swim"+str(swimmers))
	await reward(Vector2i(99,61),Vector2i(88,61),Vector2i(72,61))
	if not through("hauoli_outskirts",Vector2i.UP):return
	if not through("melemele_sea",Vector2i.DOWN):return
	if not through("hill",Vector2i.UP):return
	if not through("hauoli_outskirts",Vector2i.DOWN):return

func bay(v:String)->void:
	var f:=FLAGS.duplicate()
	f.a_version=v
	enter("alola_seaward_cave",f)
	if not through("kalae_bay",Vector2i.DOWN):return
	if v=="sun":
		await side(11,77,"cell12")
		await reward(Vector2i(75,60),Vector2i(64,60),Vector2i(49,60))
	else:await side(23,50,"bottle0")
	if not through("seaward_cave",Vector2i.UP):return
	if walk(Vector2i(21,53)):await photo("cave")

func run()->void:
	await begin("alola","sun")
	await caldera()
	await bay("sun")
	await bay("ultra_moon")
	if transitions!=12 or guests!=4 or swimmers!=6 or prizes!=2 or saved!=2:issue("coverage")
	print("ISLAND CAPES ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" guests=",guests," swimmers=",swimmers," rewards=",prizes," saved=",saved," issues=",problems.size())
	await done()
