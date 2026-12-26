extends RefCounted

const SWITCHES := [Vector2i(6,7),Vector2i(6,12),Vector2i(16,7),Vector2i(16,12)]
const DECKS := ["unova_frigate_driftveil","unova_frigate_seaside","unova_frigate_giant","unova_frigate_p2"]

# Black 2's EVENT_WORK_PLASMA_FRIGATE_LOCATION advances at PWT, Route 22,
# the battle against Zinzolin and the ship's post-League visit to P2 Lab.
static func dock(flags: Dictionary) -> int:
	if flags.get("u2_champion",false):return 3
	if flags.get("u2_ship_ice",false):return 2
	if flags.get("u2_mchn",false):return 1
	return 0

static func gate(current: Dictionary,target: Dictionary,flags: Dictionary) -> String:
	var i:=DECKS.find(str(target.get("map","")))
	if i>=0 and i!=dock(flags) and current.get("unova_era","")=="b2":
		return "等离子驱逐舰现在没有停在这里。"
	return ""

static func active_map(map: Dictionary,flags: Dictionary,weekday:=-1) -> Dictionary:
	if not map.get("unova_dynamic_exits",false):return map
	if weekday<0 or weekday>=7:weekday=int(Time.get_date_dict_from_system().weekday)
	var active:=map.duplicate()
	active.warps=[]
	for row in map.warps:
		var target: Dictionary=row.to
		var choices: Dictionary=target.get("unova_dock_returns",{})
		var choice: Dictionary=choices.get(str(dock(flags)),{})
		var fields: Array=target.get("unova_stadium_days",[])
		if fields.size()==7:
			choice=fields[weekday]
			if choice.has("sport"):
				# The notice, usher and pad use the same room even if a
				# visiting player stays in the hall past midnight.
				var today:="今天的练习项目是%s。"%str(choice.sport)
				active.npcs=map.npcs.duplicate(true)
				active.objects=map.objects.duplicate(true)
				for person in active.npcs:
					if person.get("fixtures_board",false):person.lines.push_front(today)
				for board in active.objects:
					if board.get("fixtures_board",false):board.text=today+"\n"+str(board.text)
		active.warps.append(row if choice.is_empty() else row.merged({"to":target.merged(choice,true)},true))
	if map.get("unova_gallery",[]).size()==7:
		active.hoenn_art=map.hoenn_art.merged({"street_layer":map.unova_gallery[weekday]},true)
	if map.has("unova_programs"):
		# The street sign and facade follow the lobby's real circuit.
		# Keep both the scene cache and its trigger rows immutable.
		var art: Dictionary=map.hoenn_art.duplicate()
		var signs: Array=map.objects.duplicate(true)
		var models: Array=art.p.duplicate()
		for i in models.size():
			var model: Array=models[i]
			var week: Array=map.unova_programs.get(model[0],[])
			if week.size()!=7:continue
			var fixture: Array=week[weekday]
			for sign in signs:
				if sign.get("venue","")==model[0]:sign.text=str(fixture[1])+"\n"+str(sign.text)
			var copy: Array=model.duplicate()
			copy[0]=fixture[0]
			models[i]=copy
		art.p=models
		active.hoenn_art=art
		active.objects=signs
	if map.has("unova_berth"):_harbour(map,active,flags)
	return active


# Keep a ship, its boarding lanes and the obstruction in the water on the
# same schedule as the actual deck exit. Never mutate the cached base map.
static func _harbour(map: Dictionary, active: Dictionary, flags: Dictionary) -> void:
	var data: Dictionary=map.unova_berth
	var here:=dock(flags)==int(data.index)
	var art: Dictionary=map.hoenn_art.duplicate()
	var sheets: Array=[]
	var left:=int(data.at[0])
	var top:=int(data.at[1])
	var path:="res://assets/street_layers/architecture/town_"
	if here:
		sheets.append([path+"launch.png",left*16,top*16])
		if not data.blocked.is_empty():
			var physics: Dictionary=map.physics.duplicate()
			physics.collision=map.physics.collision.duplicate(true)
			physics.water=map.physics.water.duplicate(true)
			for tile in data.blocked:
				var x:=int(tile[0])
				var y:=int(tile[1])
				physics.collision[y][x]=1
				physics.water[y][x]=0
			active.physics=physics
	for pos in data.stops:
		var x:=int(pos[0])
		sheets.append([path+"pier_%d_%d.png"%[left-x,int(here)],x*16,int(pos[1])*16-5])
	art.berth_layers=sheets
	active.hoenn_art=art
	active.ship_present=here
