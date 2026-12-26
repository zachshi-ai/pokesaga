extends SceneTree
## Repeat a request while a phone is waiting for the first field frame.
const Save = preload("res://core/save_game.gd")
var game
var failed := false

func _initialize() -> void:
	run.call_deferred()

func check(ok: bool, why: String) -> void:
	if not ok:
		failed = true
		push_error("TITLE TOUCH " + why)

func tap(p: Vector2) -> void:
	for down in [true,false]:
		var e := InputEventScreenTouch.new()
		e.position = p
		e.index = 1
		e.pressed = down
		root.push_input(e, true)

func run() -> void:
	Save.use_test_slot()
	check(Save.new_game(), "create isolated file")
	var prior := Save.existing()
	prior.money = 7428
	prior.facing = "down"
	check(Save.save(prior), "persist before continue")
	game = load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.story_on = false
	game._start_from_title(false,true)
	check(game._title_busy and game.title_screen.continue_button.text.contains("读取"), "visible feedback")
	game._start_from_title(true,true)
	tap(Vector2(102,278))
	check(not is_instance_valid(game.title_screen.confirmation), "no second action on title")
	for i in 4:
		await process_frame
		if not is_instance_valid(game.title_screen):break
	check(game._title_busy and is_instance_valid(game.world) and game.world.visible,"field frame behind guard")
	check(game.save_data.money == 7428 and Save.existing().money == 7428,"duplicate new game ignored")
	var at: Vector2i = game.world.player_pos
	var face: String = game.world.facing
	tap(Vector2(105,220))
	tap(Vector2(82,274))
	tap(Vector2(437,21))
	check(game.held_dir == "" and game._field_fingers.is_empty() and not game.world.walking and game.panel_open == 0,"no queued input")
	await process_frame
	await process_frame
	check(not game._title_busy and game.world.player_pos == at and game.world.facing == face, "no motion or turn")
	tap(Vector2(105,220))
	check(game.world.walking or game.world.facing == "right", "next deliberate tap works")
	check(game.held_dir == "" and not game.run_held, "no latched control")
	if not failed:print("TITLE TOUCH PASS continue, duplicate launch, arrows, START, next deliberate tap")
	quit(1 if failed else 0)
