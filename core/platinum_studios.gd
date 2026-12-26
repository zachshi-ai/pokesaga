extends RefCounted
## Six player-selected portraits and the five winning costumes on display.
## Store the appearance at the sitting, never a live party reference.
const FR:=preload("res://core/frlg_sidequests.gd")
const Contest:=preload("res://core/sinnoh_contests.gd")
const FRAME:="JubilifeTV2FGallery_Frame"

static func view(g,saved:Dictionary)->void:
	var picture=load("res://scenes/sinnoh_contest_stage.gd").new()
	Contest.open_panel(g,picture)
	picture.finished.connect(func(_done,_won):Contest.close_panel(g,picture))
	picture.show_photo(saved,-1)

static func hang(g,key:String)->void:
	FR.pick_party(g,"给哪位伙伴拍照？",func(mon):return not mon.get("egg",false),func(slot):
		var m:Dictionary=g.save_data.party[slot]
		var album:Dictionary=g.save_data.get_or_add("s_tv_portraits",{})
		var snap:={"species":int(m.species_id),"form":str(m.get("form","")),"shiny":bool(m.get("shiny",false)),
			"name":str(m.name),"date":Time.get_date_string_from_system(),"level":int(m.level),"dress":[]}
		album[key]=snap
		g._persist()
		view(g,snap))

static func frame(g,n:int)->void:
	if n>=6:
		Contest.photo(g,{"source_script":"ContestHallLobby_Frame"+str(n-6)})
		return
	var key:=str(n)
	var album:Dictionary=g.save_data.get("s_tv_portraits",{})
	var title:="伙伴肖像　第 %d 幅"%(n+1)
	if not album.has(key):
		g._pick(title,["拍摄新照片","先留空"],func(i):
			if i==0:hang(g,key))
		return
	var saved:Dictionary=album[key]
	g._pick(title+"　"+str(saved.name),["看照片","换一张","取下照片"],func(i):
		if i==0:view(g,saved)
		else:
			g._pick("将取下%s的照片。"%saved.name,["确定","保留"],func(j):
				if j!=0:return
				if i==1:hang(g,key)
				else:
					album.erase(key)
					g._persist()))

static func records(g,side,script:String)->void:
	var solo:=script.contains("GlobalRankingRoom")
	var output:Array=[]
	var term:=script.get_slice("_",1)
	if solo:
		var save:Dictionary=g.save_data
		match term:
			"RecordMachinePokemon":
				output.append("神奥图鉴已发现 %d 种。孵化了 %d 个蛋。"%[side.regional_seen(g),int(save.get("s_eggs_hatched",0))])
			"RecordMachineBattles":
				var halls:=maxi(int(save.get("s_hall_entries",0)),save.get("sinnoh_hall_history",[]).size())
				output.append("神奥殿堂记录 %d 次。对战咖啡馆出战 %d 次。"%[halls,int(save.get("s_battleground_battles",0))])
			"RecordMachineContests":
				for id in save.get("sinnoh_fashion",{}).get("photos",{}):
					var winner:Dictionary=save.sinnoh_fashion.photos[id]
					output.append("%s组　%s级　%s"%[Contest.CATS[int(id)],Contest.RANKS[int(winner.rank)],winner.name])
	else:
		var rows:Array=[]
		for m in g.save_data.party:
			if not m is Dictionary or m.is_empty() or m.get("egg",false):continue
			var score:int=0
			var text:String
			match term:
				"RecordMachinePokemon":
					score=int(m.get("friendship",70))
					text="亲密度 %d"%score
				"RecordMachineBattles":
					score=int(m.level)
					text="等级 %d"%score
				"RecordMachineContests":
					for r in m.get("sinnoh_ribbons",{}).values():score+=int(r)
					text="大赛奖章 %d 枚"%score
			rows.append([score,"%s　%s"%[m.name,text]])
		rows.sort_custom(func(a,b):return a[0]>b[0])
		for row in rows:output.append(row[1])
	if output.is_empty():output.append("还没有记录。")
	g._dialog(output,"个人旅行记录" if solo else "队伍排行榜")

static func visit(g,side,script:String)->bool:
	if script.begins_with(FRAME):
		frame(g,int(script.trim_prefix(FRAME)))
	elif script.begins_with("JubilifeTV3F") and script.contains("RankingRoom_RecordMachine"):
		records(g,side,script)
	elif script=="JubilifeTV2FGallery_Hiker":
		FR.say(g,"北墙和我旁边的六个相框可以给伙伴拍照，金边的五幅留给华丽大赛优胜者。","摄影师")
	elif script=="JubilifeTV1F_GymGuide":
		FR.say(g,"左边的柜台可以抽奖。拍照上二楼，想看记录就到三楼。","前台")
	else:return false
	return true
