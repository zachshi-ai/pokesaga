extends "res://tools/island_visit.gd"
## Walk both branches from Route 2, the meadow and the two-stage cemetery climb.
var stones:=0
var harvests:=0
var tickets:=0
var saved:=0
var calls:=0
const FLAGS={"a_started":true,"a_version":"ultra_sun","a_starter":722,"a_rotom":true,"a_z_lesson":true,"a_hala":true,"a_burnet":true}

func view(x:int,y:int,id:String)->void:
	if walk(Vector2i(x,y)):await photo(id)

func read_stones()->void:
	for row in world.map_data.objects:
		if not row.get("reading",false):continue
		if not walk(vec(row.at)+Vector2i.DOWN):return
		game._on_action()
		if not str(game._last_dialog_lines()).contains(str(row.text).left(6)):issue("tablets "+str(row.at))
		else:stones+=1
		game._close_all_dialogs()

func field()->void:
	enter("alola_2",FLAGS)
	if not through("berry_fields",Vector2i.UP):return
	await view(25,38,"fruit")
	game.save_data.money=800
	var old:int=game._bag_count("橙橙果")
	game._on_action()
	await process_frame
	if not choose("80 元"):return
	if game.save_data.money!=800 or game._bag_count("橙橙果")!=old:issue("charged before confirmation")
	if not choose("确认购买　80 元"):return
	await process_frame
	game._on_back()
	await process_frame
	if game.save_data.money!=720 or game._bag_count("橙橙果")!=old+1:issue("fruit purchase")
	else:tickets+=1
	await view(39,34,"orchard")
	for i in 2:
		game._on_action()
		var need:String="拾到了" if not i else "明天再来"
		if not str(game._last_dialog_lines()).contains(need):issue("harvest "+str(game._last_dialog_lines()))
		else:harvests+=1
		game._close_all_dialogs()
		if not i:
			if not game._persist():issue("save");return
			game._restore_from_save()
			if world.map_data.id!=current or world.player_pos!=Vector2i(39,34):issue("orchard reload")
			else:saved+=1
	if not through("2",Vector2i.DOWN):return
	if not through("cemetery",Vector2i.DOWN):return
	await view(34,14,"arch")
	await view(33,30,"cemetery")
	read_stones()
	through("2",Vector2i.UP)

func summit_walk()->void:
	enter("alola_9",FLAGS)
	if not through("memorial_hill",Vector2i.RIGHT):return
	await view(24,50,"steps")
	read_stones()
	await view(34,18,"summit")
	await view(47,38,"east")
	await view(64,61,"shore")
	if not through("akala_outskirts",Vector2i.RIGHT):return
	if not walk(Vector2i(12,9)):return
	await photo("duel")
	if speak(Vector2i(12,7),"role","a_plumeria"):calls+=1
	world.taken.a_plumeria=true
	world.refresh_story_actors(world.taken)
	if not through("life",Vector2i.UP):return
	await view(12,24,"court")
	if not through("akala_outskirts",Vector2i.DOWN):return
	if not through("memorial_hill",Vector2i.LEFT):return
	through("9",Vector2i.LEFT)


func meadow()->void:
	var sun:=FLAGS.duplicate()
	sun.a_version="sun"
	enter("alola_3",sun)
	if not through("meadow",Vector2i.LEFT):return
	await view(15,10,"map")
	if not through("melemele_meadow",Vector2i.LEFT):return
	if speak(Vector2i(50,27),"role","a_nebby_meadow"):calls+=1
	world.taken.a_nebby_meadow=true
	world.refresh_story_actors(world.taken)
	travel=flood(PackedByteArray(),{})
	if speak(Vector2i(27,29),"role","a_get_nebby"):calls+=1
	await photo("gold")
	await view(26,21,"north")
	await view(38,50,"south")
	if not through("seaward_cave",Vector2i.LEFT):return
	if not through("melemele_meadow",Vector2i.RIGHT):return
	if not through("meadow",Vector2i.RIGHT):return
	if not through("3",Vector2i.RIGHT):return
	if not through("2",Vector2i.LEFT):return
	if not through("3",Vector2i.RIGHT):return
	enter("alola_4",FLAGS)
	if not through("pikachu_valley",Vector2i.RIGHT):return
	await view(15,11,"trailer")
	through("4",Vector2i.LEFT)

func run()->void:
	await begin("alola","ultra_sun")
	game.save_data.party=[load("res://core/party.gd").make(722,30,[33])]
	await field()
	await summit_walk()
	await meadow()
	if transitions!=20 or calls!=3 or stones!=7 or saved!=1 or tickets!=1 or harvests!=2:issue("coverage")
	print("ISLAND GARDENS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" harvests=",harvests," shop=",tickets," saved=",saved," inscriptions=",stones," cast=",calls," issues=",problems.size())
	await done()
