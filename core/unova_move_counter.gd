extends RefCounted
## All four staff already have local event-bank addresses. The second
## chapter brings them together behind the tournament's outdoor booths.
const Field=preload("res://core/unova_field.gd")
const Services=preload("res://core/hoenn_move_services.gd")
const TITLES={2260:"招式遗忘师",2261:"招式回忆师",2281:"究极招式老师",2282:"誓约招式老师"}
const STARTS=[1,4,7,152,155,158,252,255,258,387,390,393,495,498,501]
const FINISH=[338,307,308]
const PLEDGES=[520,519,518]

static func staff(row:Dictionary,script:int,model:int)->void:
	row.merge({"unova_gfx":model,"name":TITLES[script],"move_desk":script,
		"lines":["欢迎。今天要和哪只伙伴一起练习？"]})

static func talk(g,script:int)->void:
	if script==2260:
		Services.talk(g,"Unova_EventScript_MoveDeleter")
		return
	if script==2261:
		restore_move(g)
		return
	var final_only:=script==2281
	var db=g.get_node("/root/Data")
	var available:=[]
	var choices:=[]
	for i in g.save_data.party.size():
		var mon:Dictionary=g.save_data.party[i]
		if mon.is_empty() or mon.get("is_egg",false):continue
		var species:=int(mon.species_id)
		for j in STARTS.size():
			var stage:int=species-STARTS[j]
			if stage<0 or stage>2 or (final_only and stage!=2):continue
			var move:int=(FINISH if final_only else PLEDGES)[j%3]
			if mon.moves.any(func(m):return int(m)==move):continue
			choices.append([i,move])
			available.append("%s · %s"%[mon.name,db.move_of(move).name])
	if available.is_empty():
		g._dialog(["我教的是历代最初伙伴的最终进化形态。已经学会的招式不用再学。" if final_only else
			"把从关都到合众的初始伙伴或它的进化形态带来吧。我可以教它还没学过的誓约招式。"],TITLES[script])
		return
	available.append("离开")
	g._pick(TITLES[script]+" · 选一位伙伴",available,func(i):
		if i>=choices.size():return
		var seat:int=choices[i][0]
		var move:int=choices[i][1]
		if int(g.save_data.party[seat].get("friendship",0))<255:
			g._dialog(["还要和这位伙伴再亲近些，等它完全信任你了再来吧。"],TITLES[script])
			return
		g._tm_teach_one(move,seat,db.move_of(move).name,true))

static func restore_move(g)->void:
	const SCALE="心之鳞片"
	if g._bag_count(SCALE)==0:
		g._dialog(["带一枚心之鳞片来吧。合众的沙滩和浅滩上有时能找到它。"],TITLES[2261])
		return
	var db=g.get_node("/root/Data")
	Services.choose_mon(g,"帮哪只宝可梦回忆招式？",func(slot):
		var m:Dictionary=g.save_data.party[slot]
		var levels:Array=Field.learnset(int(m.species_id),g._flags())
		if levels.is_empty():levels=db.species_of(int(m.species_id)).get("learnset",[])
		var moves:=[]
		for row in levels:
			var key:=int(row[1])
			if key<=0 or int(row[0])>int(m.level) or key in moves:continue
			if m.moves.any(func(a):return int(a)==key):continue
			moves.append(key)
		if moves.is_empty():
			g._dialog(["这位伙伴暂时没有可以回忆的招式。"],TITLES[2261])
			return
		var names:=moves.map(func(id):return db.move_of(id).name)
		names.append("离开")
		g._pick("用一枚心之鳞片回忆",names,func(i):
			if i>=moves.size():return
			var move:int=moves[i]
			g._tm_teach_one(move,slot,db.move_of(move).name,true,func():g._consume_item(SCALE))))
