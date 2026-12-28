extends RefCounted
## A read-only page for the current pair and field. No team details from
## an opposing bench, hidden held items or commands for future turns.
const UI:=preload("res://core/field_ui.gd")
const Cards:=preload("res://core/member_cards.gd")
const Recovery:=preload("res://core/recovery.gd")
const STAGES:={"atk":"攻击","def":"防御","spa":"特攻","spd":"特防","spe":"速度","acc":"命中","eva":"闪避"}
const NAMES:={"rain":"雨天","sun":"晴天","sandstorm":"沙暴","snow":"下雪","fog":"浓雾","hail":"冰雹",
	"electric":"电气场地","grassy":"青草场地","psychic":"精神场地","misty":"薄雾场地",
	"light_screen":"光墙","reflect":"反射壁","aurora_veil":"极光幕","tailwind":"顺风",
	"spikes":"撒菱","toxic_spikes":"毒菱","stealth_rock":"隐形岩","steel_rocks":"钢刺","sticky_web":"黏网"}
const SECTIONS:=["场上状态","招式详情","回合记录"]
var history:Array=[]
var focus:Control
var page:=0
var content:VBoxContainer
var sc:ScrollContainer
var tabs:Array=[]
var view

func append(turn:int,text:String)->void:
	if text.strip_edges()=="":return
	history.append([turn,text])
	if history.size()>240:history.pop_front()

func open(source,section:=0)->void:
	view=source
	focus=view.get_viewport().gui_get_focus_owner()
	var sheet:Control=view._book("BattleReport","战况","第 %d 回合"%(view.battle.completed_turns+1),16)
	tabs.clear()
	for i in SECTIONS.size():
		var b:=UI.button(SECTIONS[i],select.bind(i))
		UI.place(sheet,b,8+i*156,52,151,37)
		tabs.append(b)
	sc=UI.scroll(sheet,Vector2(8,95),Vector2(464,218))
	content=UI.list_box(sc,6)
	select(section)
	tabs[page].grab_focus()

func close()->void:
	view._close_sheet()
	if is_instance_valid(focus) and focus.is_visible_in_tree():focus.grab_focus()
	tabs.clear()

func _entry(caption:String,desc:String,color:=UI.INK)->void:
	var card:=PanelContainer.new()
	card.add_theme_stylebox_override("panel",UI.box(UI.CARD))
	var wrap:=VBoxContainer.new()
	wrap.add_theme_constant_override("separation",0)
	wrap.add_child(UI.wrapped(caption,14,color))
	if not desc.is_empty():wrap.add_child(UI.wrapped(desc,12,UI.MUTED))
	card.add_child(wrap)
	content.add_child(card)

func select(i:int)->void:
	page=i
	sc.scroll_vertical=0
	UI.clear(content)
	for k in tabs.size():UI.style_button(tabs[k],k==i)
	var battle=view.battle
	if i==0:
		for side in ["a","b"]:
			var members:Array=view.report_members(side)
			for j in members.size():
				var label:="我方" if side=="a" else "对手"
				if members.size()>1:label+=" %d"%(j+1)
				_side(side,members[j],label,members.size()>1)
		var f=battle.field
		var effects:PackedStringArray=[]
		for pair in [[f.weather,f.weather_turns],[f.terrain,f.terrain_turns],["重力",f.gravity_turns],["戏法空间",f.trick_room_turns]]:
			if pair[0]!="":
				if pair[1]>0:effects.append(str(NAMES.get(pair[0],pair[0]))+" %d 回合"%pair[1])
				elif pair[0] in [f.weather,f.terrain]:effects.append(str(NAMES.get(pair[0],pair[0])))
		_entry("天气与场地","   ·   ".join(effects) if effects else "无特殊效果")
	elif i==1:
		var m:Dictionary=battle.cur_a()
		for j in m.moves.size():
			var id:=int(m.moves[j])
			var shown:Dictionary=view._display_move(m,id)
			var power:=int(shown.get("power",0))
			var accuracy:=int(shown.get("accuracy",0))
			var attack_type:=Data.type_name(str(shown.get("type","normal")))
			var desc:=str(shown.get("desc","")).replace("\n","")
			var lead:="%s   ·   %s   ·   威力 %s   ·   命中 %s   ·   PP %d/%d"%[shown.get("name","招式"),attack_type,str(power) if power else "—","%d%%"%accuracy if accuracy else "—",int(m.pp[j]),Recovery.pp_limit(m,id)]
			_entry(lead,desc)
		if m.moves.is_empty():_entry("挣扎","没有可用招式。")
	else:
		var turn:=-1
		var lines:PackedStringArray=[]
		for j in range(history.size()-1,-1,-1):
			var event:Array=history[j]
			if event[0]!=turn:
				if turn>=0:_entry("第 %d 回合"%turn,"\n".join(lines),UI.GREEN)
				turn=int(event[0])
				lines=[]
			lines.insert(0,event[1])
		if turn>=0:_entry(("第 %d 回合"%turn) if turn else "开场","\n".join(lines),UI.GREEN)
		else:_entry("还没有出招","在这里查看本场最近的战斗消息。")

func _side(side:String,m:Dictionary,label:String,compact:bool)->void:
	var types:PackedStringArray=[]
	for key in m.get("types",[]):types.append(Data.type_name(key))
	var title:="%s   %s   ·   %s   ·   HP %s  %s"%[label,view._display_name(m),"／".join(types),Cards.life(m),Cards.condition(m)]
	var stats:PackedStringArray=[]
	for k in STAGES:
		var stage:=int(m.stages.get(k,0))
		if stage:stats.append(STAGES[k]+" %+d"%stage)
	if stats.is_empty() and not compact:stats.append("能力未变化")
	var effects:PackedStringArray=[]
	if m.get("trapped",false):effects.append("无法换人")
	if m.has("galar_turns"):effects.append("极巨化 %d 回合"%int(m.galar_turns))
	if m.get("tera_active",false):effects.append("太晶化")
	var f=view.battle.field
	for k in f.screens[side]:
		var n:=int(f.screens[side][k])
		if n>0:effects.append(str(NAMES.get(k,k))+" %d 回合"%n)
	for k in f.hazards[side]:
		var n:=int(f.hazards[side][k])
		if n>0:effects.append(str(NAMES.get(k,k))+(" %d 层"%n if k in ["spikes","toxic_spikes"] else ""))
	var info:="    ".join(stats)
	if effects:info+=("\n" if not info.is_empty() else "")+"    ".join(effects)
	_entry(title,info,UI.GREEN if side=="a" else Cards.ALERT)
