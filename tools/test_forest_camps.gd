extends "res://tools/field_visit.gd"
## Enter each tent by its mat. A shared camp never bypasses the kit event.
const FIELDS=["galar_3","galar_6","galar_9","galar_10","galar_wild_south","galar_wild_lake",
	"galar_dusty","galar_lake_out","armor_desert","armor_challenge_beach","alola_ulaula_beach"]
var saves:=0
var stops:=0
var closed:=0
var bays:=0
var cooked:=0

func rest()->void:
	for i in 3:await process_frame

func touch(mat:Vector2i,tag:String)->bool:
	if not walk(mat):return false
	if world.is_blocked(mat) or world.tile_at(mat)==11 or world.surfing:issue("unclear camp "+tag);return false
	await rest()
	if not tag.is_empty():await photo(tag)
	game._on_action()
	await rest()
	return true

func visit(mid:String,kit:bool)->void:
	enter(mid,{"g_started":true,"g_version":"sword","g_badge_1":true,"a_nihilego":true,"a_started":true,"a_version":"ultra_sun"})
	var i:=0
	for o in world.map_data.objects:
		if not o.get("camp_shelter",false):continue
		i+=1
		var beach:bool=mid.begins_with("alola_")
		var mat:=vec(o.at)+Vector2i.DOWN
		var who:Dictionary=game.save_data.party[0]
		who.hp=1
		who.pp[0]=0
		var berry:Dictionary=game._first_berry_in_bag()
		var count:int=game._bag_count(berry.name)
		if not await touch(mat,mid+str(i) if kit or beach else ""):return
		if beach:
			if not choose("离开"):return
		elif not kit:
			if not str(game._last_dialog_lines()).contains("露营组合") or game._bag_count("露营组合")>0:issue("kit bypass "+str([game._last_dialog_lines(),game._bag_count("露营组合"),world.facing,world.last_obj]))
			game._close_all_dialogs()
			await rest()
			closed+=1
			continue
		else:
			if not choose("收起帐篷"):return
		if who.hp!=1 or who.pp[0]!=0 or game._bag_count(berry.name)!=count:issue("cancel")
		await rest()
		if not await touch(mat,""):return
		if beach:
			if not choose("休息"):return
			bays+=1
		else:
			if not choose("用"+str(berry.name)+"煮咖喱"):return
			cooked+=1
		await rest()
		game._close_all_dialogs()
		if game._bag_count(berry.name)!=count-(0 if beach else 1):issue("cost")
		game._restore_from_save()
		await rest()
		if game._bag_count(berry.name)!=count-(0 if beach else 1):issue("restored cost")
		who=game.save_data.party[0]
		if world.player_pos!=mat or who.hp!=who.max_hp or who.pp[0]<1:issue("position or cure "+str([world.player_pos,mat]))
		saves+=1
		stops+=1
	if i not in [1,2]:issue("no station")

func run()->void:
	await begin("galar")
	game.save_data.party=[load("res://core/party.gd").make(810,15,[33,45])]
	game._give_item("樱子果",25,"berry")
	for mid in FIELDS:
		if not mid.begins_with("alola_"):await visit(mid,false)
	game._give_bag_item("露营组合","key")
	for mid in FIELDS:
		if not mid.begins_with("alola_"):await visit(mid,true)
	game.queue_free()
	await rest()
	await begin("alola","ultra_sun")
	game.save_data.party=[load("res://core/party.gd").make(722,15,[33,45])]
	game._give_item("樱子果",5,"berry")
	await visit("alola_ulaula_beach",true)
	if closed!=11 or saves!=13 or cooked!=11 or bays!=2:issue("coverage")
	print("FOREST CAMPS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," camps=",stops," cooks=",cooked,
		" beach=",bays," saved=",saves," denied=",closed," errors=",problems.size())
	await done()
