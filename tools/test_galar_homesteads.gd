extends "res://tools/galar_visit.gd"
var expansion
const Field=preload("res://core/emerald_field.gd")
const OLD:={
	"galar_2_lakeside_room":[7,6],
	"galar_4_barn_room":[7,6],
	"galar_turffield_barn_room":[5,7],
	"galar_turffield_cottage_room":[3,6],
	"galar_turffield_cottage3_room":[3,6],
	"galar_wedgehurst_cottage_room":[3,6],
	"galar_wedgehurst_cottage3_room":[7,6],
	"galar_motostoke_cottage_room":[3,7],
	"galar_motostoke_works_room":[2,13],
	"galar_hulbury_lighthouse_room":[5,7],
	"galar_hulbury_cottage_room":[3,6],
	"galar_hulbury_cottage3_room":[7,6],
	"galar_wyndon_terrace_room":[5,7],
	"galar_hammerlocke_cottage_room":[3,7],
	"galar_hammerlocke_cottage3_room":[3,6],
	"galar_stow_cottage_room":[5,7],
	"galar_stow_cottage2_room":[3,7],
	"galar_ballonlea_cottage_room":[3,7],
	"galar_ballonlea_cottage2_room":[3,6],
	"galar_ballonlea_cottage3_room":[7,6],
	"galar_circhester_cottage_room":[7,6],
	"crown_freezington_mayor":[5,7],
	"crown_freezington_peony":[7,6]}
var old:=0
var logs:=0
var animations:=0
var hearths:=0
var rooms:={}
var clue_sets:=0

func fire(x:int)->void:
	var lead:Dictionary=game.save_data.party[0]
	lead.hp=1
	if not walk(Vector2i(x,4)):return
	game._on_action()
	if not choose("继续赶路") or lead.hp!=1:issue("rest cancelled");return
	game._on_action()
	if not choose("和伙伴休息") or lead.hp!=lead.max_hp:issue("fire");return
	game._close_all_dialogs()
	hearths+=1

func animate(path:String,count:int)->void:
	for i in 3:await process_frame
	for layer in world.get_children():
		if not layer is Field or layer.is_queued_for_deletion():continue
		for prop in layer.animated:
			if not prop.texture.resource_path.contains(path):continue
			var seen:={}
			for n in count*8:
				await process_frame
				seen[prop.texture.resource_path]=true
			if seen.size()!=count:issue("animation "+path);return
			animations+=count
			return
	issue("missing cycle "+path)

func village()->void:
	if not face(Vector2i(10,4),"role","g_magnolia") or not face(Vector2i(11,3),"name","丹帝"):return
	if not face(Vector2i(8,5),"name","赫普"):return
	scene({"g_magnolia":true,"g_star":true})
	clear_at(11,3)
	if not face(Vector2i(10,4),"role","g_band") or not face(Vector2i(9,5),"name","索妮亚"):return
	if not walk(Vector2i(10,6)):return
	await photo("band")
	scene({"g_band":true})
	clear_at(10,4)
	clear_at(9,5)
	clear_at(8,5)

func mayor()->void:
	scene({"dlc_clues":true})
	if not face(Vector2i(8,3),"role","dlc_crown"):return
	if not read_at(6,4,"雕像"):return
	await photo("carving")
	scene({"dlc_crown":true})
	clear_at(8,3)
	if not read_at(6,4,"木板"):return
	if not walk(Vector2i(8,3)):return
	scene({"dlc_steed":true})
	if not face(Vector2i(5,3),"role","dlc_reins"):return
	if not walk(Vector2i(5,4)):return
	await photo("elder")
	if not read_at(4,12,"鬃毛"):return
	scene({"dlc_reins":true})
	if not read_at(4,12,"松紧"):return
	clear_at(5,3)
	await fire(13)

func headquarters()->void:
	scene({"dlc_lair":true})
	if not face(Vector2i(5,3),"role","dlc_clues"):return
	if not read_at(6,7,"皮欧尼"):return
	await photo("arrival")
	scene({"dlc_clues":true})
	clear_at(5,3)
	if not read_at(6,7,"村长家"):return
	game._give_item("传说笔记",1,"key")
	if not expansion.use(game,"传说笔记") or not str(game._last_dialog_lines()).contains("村长家"):issue("journal");return
	game._close_all_dialogs()
	scene({"dlc_tree":true,"dlc_moltres":true,"dlc_steel":true,"dlc_ice":true})
	if not read_at(6,7,"岩山遗迹"):return
	scene({"dlc_articuno":true,"dlc_split":true,"dlc_king_capture":true})
	if not read_at(6,7,"煦丽草原"):return
	scene({"dlc_zapdos":true})
	if not face(Vector2i(5,3),"role","dlc_report"):return
	if not read_at(6,7,"交给皮欧尼"):return
	scene({"dlc_report":true})
	clear_at(5,3)
	if not read_at(6,7,"目击报告"):return
	scene({"dlc_beast":true})
	if not read_at(6,7,"档案夹"):return
	logs+=7
	if not await panel(Vector2i(15,11),"pc_ui"):return
	await fire(10)
	await animate("beacon_",6)

func check_book()->void:
	var seals:=["dlc_king_capture","dlc_split","dlc_articuno","dlc_zapdos","dlc_moltres"]
	for bits in 32:
		var f:={"dlc_clues":true,"dlc_tree":true}
		for i in 5:
			if bits&(1<<i):f[seals[i]]=true
		var diary:=str(expansion.desk(f,"reports"))
		if diary.contains("村庄调查")==f.has(seals[0]) or diary.contains("遗迹调查")==f.has(seals[1]):
			issue("completed clue "+diary)
		for i in 3:
			if diary.contains(["雪中溪谷","煦丽草原","揖礼原野"][i])==f.has(seals[2+i]):
				issue("wrong bird "+diary)
		clue_sets+=1

func cottage(mid:String)->void:
	var room:Dictionary=db.load_map(mid.get_slice("_",0),mid)
	var town:String=room.warps[0].to.map
	if room.name in rooms or room.name.ends_with("居民家"):issue("label "+room.name)
	rooms[room.name]=true
	game._flags().clear()
	var f:={"g_started":true,"g_version":"sword","g_starter":813,"g_catching":true}
	enter(town,f)
	if not door(mid,Vector2i.UP):return
	if world.street_landing(vec(OLD[mid]),false)!=world.player_pos:issue("old entrance");return
	old+=1
	match mid:
		"galar_2_lakeside_room":await village()
		"crown_freezington_mayor":await mayor()
		"crown_freezington_peony":await headquarters()
		"galar_circhester_cottage_room":await fire(5)
		"galar_hulbury_lighthouse_room":
			if not walk(Vector2i(10,4)):return
			await animate("tide_view",16)
			await animate("tide_lens",16)
		"galar_wyndon_terrace_room":
			if not walk(Vector2i(11,4)):return
			await animate("skyline_view",16)
		"galar_ballonlea_cottage_room","galar_ballonlea_cottage2_room","galar_ballonlea_cottage3_room":
			if not walk(Vector2i(8 if "3_room" in mid else 7,4)):return
			await animate("spore",12)
	if problems:return
	for actor in room.npcs:
		if not face(vec(actor.at),"name",actor.name):return
	if not store_here():return
	if not walk(vec(room.spawn)+Vector2i.UP*2):return
	await photo(mid)
	for i in 2:
		if i and not door(mid,Vector2i.UP):return
		if not walk(vec(room.warps[i].at)+Vector2i.UP):return
		if not go_across(Vector2i.DOWN,town,vec(room.warps[i].to.at)):return

func run()->void:
	await begin("galar")
	expansion=load("res://core/galar_expansion.gd")
	game.save_data.party=[load("res://core/party.gd").make(813,10,[33])]
	check_book()
	for mid in OLD:
		await cottage(mid)
		if problems:break
	if transitions!=92 or saved!=23 or animations!=90 or hearths!=3 or old!=23 or logs!=7 or clue_sets!=32:issue("coverage")
	print("GALAR HOUSEHOLDS ","PASS" if problems.is_empty() else "FAIL"," homes=",rooms.size()," steps=",steps," doors=",transitions,
		" former=",old," saves=",saved," actors=",casts," retired=",retired," frames=",animations,
		" hearths=",hearths," notes=",logs," journal=",clue_sets)
	await done()
