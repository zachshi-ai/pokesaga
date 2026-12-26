extends RefCounted

static var levels: Dictionary

static func learnset(species: int, form := "") -> Array:
	if levels.is_empty():
		levels = JSON.parse_string(FileAccess.get_file_as_string("res://content/galar_moves.json"))
	return levels.get(form, levels.get(str(species), []))

static func moves_for(species: int, level: int, form := "") -> Array:
	return load("res://core/encounter.gd").moves_for(species, level, learnset(species, form))

# The centre advisor is available even when the party comes from another
# region. Only level-up moves in the local table are offered for free.
static func recall_options(mon:Dictionary)->Array[int]:
	var moves:Array[int]=[]
	for row in learnset(int(mon.species_id),mon.get("form","")):
		var mv:=int(row[1])
		if mv<=0 or mv in moves or int(row[0])>int(mon.level):continue
		if not mon.moves.any(func(v):return int(v)==mv):moves.append(mv)
	return moves

static func advisor(g)->void:
	var services=load("res://core/hoenn_move_services.gd")
	g._pick("招式老师　中心的服务都是免费的",["回忆招式","遗忘招式","评定名字"],func(i):
		if i==1:
			services.talk(g,"Galar_EventScript_MoveDeleter")
			return
		if i==2:
			services.talk(g,"Galar_EventScript_NameRater")
			return
		services.choose_mon(g,"让哪位伙伴回忆招式？",func(slot):
			var mon:Dictionary=g.save_data.party[slot]
			var options:=recall_options(mon)
			if options.is_empty():
				g._dialog(["这里没有它现在能回忆的其他招式。"],"招式老师")
				return
			var db=g.get_node("/root/Data")
			var names:=options.map(func(id):return db.move_of(id).name)
			g._pick("选择要回忆的招式",names,func(j):
				g._tm_teach_one(options[j],slot,names[j],true))))
