extends RefCounted
## Read the same event conditions as the actors. The hall never advances a
## battle, grants a badge or silently opens a lift.
const Campaign=preload("res://core/galar_campaign.gd")
const Later=preload("res://core/galar_later.gd")

static func entry(mid:String,f:Dictionary)->Dictionary:
	Campaign.data()
	for row in Campaign.by_map.get(mid,[]):
		if Campaign.active(row,f):return Later.resolve(row,f)
	return {}

static func read(key:String,f:Dictionary)->String:
	match key:
		"opening":
			if not f.get("g_registration",false):return "道馆挑战报名在左边。带好推荐信，找赫普和彼特之间的联盟接待员。"
			if not f.get("g_marnie",false):return "报名完成。先去含羞苞旅店，开幕式明早在北边的草坪举行。"
			if not f.get("g_ceremony",false):return "开幕式即将开始。沿红毯往北，到场地中间找洛兹。"
			if f.get("g_badge_3",false):return "开幕式已经结束。场地西北角是火之道馆的选手通道，你可以直接回到对战场。"
			return "开幕式已经结束。火之道馆的接待处在右侧，选手通道在场地西北角。"
		"cup":
			if f.get("dlc_star_invite",false):return "明星赛正在接收报名。走到场地中央，找丹帝选择搭档。"
			if f.get("g_champion",false):return "冠军战已结束。奖杯底座上新刻了一行小字。\n本届冠军　小悠"
			var event:=entry("galar_stadium",f)
			if not event.is_empty():
				var title:String={"g_semi_marnie":"半决赛阶段","g_semi_hop":"半决赛阶段","g_final_bede":"赛前特别挑战","g_final_nessa":"决赛阶段","g_final_version":"决赛阶段","g_final_raihan":"决赛阶段","g_dark_day":"冠军战开场","g_champion":"冠军战"}.get(event.id,"下一场")
				return "%s　%s正在场地中央等你。"%[title,event.who]
			if f.get("g_dark_day",false):
				var lead:="冠军战暂停。"
				if not f.get("g_woods_call",false):return lead+"回微寐森林找索妮亚。"
				if not f.get("g_rusted_relic",false):return lead+"往微寐森林深处走，在英雄的石台与赫普会合。"
				if not f.get("g_plant_open",false):return lead+"回拳关市找奥利薇。"
				if not f.get("g_rose",false):return lead+"从拳关城堡东侧的升降机下去，找到洛兹。"
				return lead+"从能源工厂乘北侧的升降机去塔顶。"
			if f.get("g_semi_hop",false):
				if not f.get("g_missing_leon",false):return "半决赛结束。到伦度罗瑟酒店找聂梓。"
				if not f.get("g_staff_3",false):return "请留意宫门市街上的马洛科蒙职员。"
				return "决赛还没有开始。先去洛兹大厦找丹帝。"
			return "请先在宫门市完成报到。"
		"lobby":
			if not f.get("g_tower_doorman",false):return "大厦的工作人员正在大厅中央查验来访者。"
			return "乘北边的观景电梯去会长办公室。东南角的单轨闸机可返回宫门市车站。"
		"lift":
			var passed:=0
			for i in range(1,4):
				if not f.get("g_lift_%d"%i,false):break
				passed+=1
			return "检查已完成　%d / 3\n%s"%[passed,"顶层已到达。请从北门离开。" if passed==3 else "职员还在检查，请先和他们交谈。"]
		"record":
			return "对战塔记录　单打 %d 胜　双打 %d 胜\n报名在西侧，租借队伍和 BP 兑换在东北侧。"%[int(f.get("g_tower_singles",0)),int(f.get("g_tower_doubles",0))]
		"lineup":
			var challenge:Dictionary=f.get("g_tower_run",{})
			if challenge.is_empty():return "请返回大厅报名。"
			var names:=PackedStringArray()
			for mon in challenge.team:names.append(str(mon.name))
			return "%s参赛队伍\n%s\n找场地中央的裁判开始对战。"%["双打" if challenge.mode else "单打","、".join(names)]
		"plant":
			var rule:=Later.gate("galar_energy_plant",f)
			if not str(rule.get("message","")).is_empty():return "地下升降机尚未开放。"+str(rule.message)
			return "升降机可以使用。从东侧小厅进入能源工厂，反应炉旁有通往塔顶的第二部升降机。"
		"reactor":
			if not f.get("g_rose",false):return "过载警报！反应炉旁的红灯正在闪烁。沿检修道绕过炉体，到北面找洛兹。"
			if f.get("g_plant_unlock",false) and not f.get("g_royal_plant",false):return "检测到未经授权的人员进入。反应炉北侧还有人。"
			return "主回路已转入冷却。北侧升降机通往塔顶，南侧通道返回拳关城堡。"
	return ""

static func match_info(mid:String,n:int,f:Dictionary)->String:
	var leader:="亚洛"
	var badge:="草之徽章"
	if n>1:
		var cfg:Dictionary=preload("res://core/galar_league_gyms.gd").section(n,f)
		leader=cfg.leader
		badge=cfg.badge
	var event:=entry(mid,f)
	if not event.is_empty() and str(event.id).begins_with("g_raid_"):
		return "竞技场正在疏散观众。请到中央与%s会合，协助平息极巨化异常。"%event.who
	if f.get("g_badge_%d"%n,false):return "挑战记录　小悠胜\n已获得%s。南门可直接回接待处。"%badge
	var rules:="这座场馆设有能量点，可以使用极巨化。"
	if n==7:rules="地下舞台没有能量点，双方均不能使用极巨化。"
	if n==8:rules="天气双打。请准备两只有战斗力的伙伴。"
	return "第%d馆　%s　%s\n%s"%[n,leader,badge,rules]
