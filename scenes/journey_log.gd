extends Control
## A read-only view of the same journey. Opening the record never starts a
## chapter, generates a dex entry or rewrites a champion's original party.
signal closed
const UI:=preload("res://core/field_ui.gd")
const Summary:=preload("res://core/journey_summary.gd")
const TINT:=[Color("#d26b43"),Color("#48858a"),Color("#5e9863"),Color("#6676af"),
	Color("#8b719e"),Color("#467491"),Color("#bf6080"),Color("#bd7d29"),Color("#497594")]
# Pin colour is only a cue. The order and name stay readable in grayscale.
const INKS:={
	"566979":["灰色","矿物","圆石","矿山","石炭","钢之"],
	"2775ab":["蓝色","雨滴","沼泽","海浪","水之","波尼"],
	"a64f28":["橙色","打击","拳击","战斗","格斗之","阿卡拉"],
	"43804c":["绿色","彩虹","森林","植物","草之"],
	"a47112":["金色","电力","白羽","灯塔","伏特","电压","美乐美乐"],
	"b84c75":["粉红","心灵","妖精","精神","妖精之"],
	"b64435":["深红","烈焰","火之"],
	"3b7c8a":["飞翼","冰川","冰河","冰柱","冰山","冰之","喷射"],
	"6a8032":["昆虫","甲虫","虫子"],
	"795085":["魅影","升龙","毒烟","传说","龙之","乌拉乌拉"],
	"87603e":["岩石","震动","岩壁","岩石之","遗迹","天秤"],
	"52566c":["标准","基础","三元","恶之","幽灵之"]
}
var journey:Dictionary
var here:String
var selected:=""
var showing_team:=false

class Slots extends Control:
	var count:int
	var total:int
	var ink:Color
	func _init(amount:int,maximum:int,tone:Color)->void:
		count=amount
		total=maximum
		ink=tone
		mouse_filter=Control.MOUSE_FILTER_IGNORE
	func _draw()->void:
		var span:=floori((size.x+2.)/total)
		for i in total:
			var x:=i*span
			draw_rect(Rect2(x,0,span-2,8),Color("#d2dcd5") if i>=count else ink)
			if i<count:
				draw_rect(Rect2(x,0,span-2,2),ink.lightened(.33))
				draw_rect(Rect2(x,6,span-2,2),ink.darkened(.12))

# Small enamel pins. The digits denote the order earned in this save.
class Pin extends Control:
	var tone:Color
	var stamp:bool
	var shape:int
	func _init(color:Color,is_stamp:bool,ordinal:int)->void:
		tone=color
		stamp=is_stamp
		shape=ordinal%4
		mouse_filter=Control.MOUSE_FILTER_IGNORE
	func _draw()->void:
		var dark:=tone.darkened(.36)
		if stamp:
			draw_circle(Vector2(14,14),13,dark)
			draw_circle(Vector2(14,14),11,tone)
			draw_arc(Vector2(14,14),9,0,TAU,32,tone.lightened(.55),1)
		else:
			var cuts:Array=[[4,2,1,0,0,0,0,0,0,0,0,1,2,4],[1,1,0,0,0,0,0,0,0,1,1,2,4,6],
				[6,4,2,2,0,0,1,1,0,0,2,2,4,6],[2,1,1,2,0,0,0,0,0,0,2,1,1,2]][shape]
			for y in 14:
				var start:int=cuts[y]
				var inside:int=maxi(start+1,maxi(cuts[maxi(0,y-1)],cuts[mini(13,y+1)]))
				draw_rect(Rect2(2*start,2*y,28-4*start,2),dark)
				if y>0 and y<13:
					draw_rect(Rect2(2*inside,2*y,28-4*inside,2),tone)
					draw_rect(Rect2(2*inside,2*y,2,2),tone.lightened(.45))
			draw_rect(Rect2(9,3,10,2),tone.lightened(.55))

func setup(data:Dictionary,region:String)->void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	journey=data
	here=Summary.active(data,region)
	overview(here)

func overview(focus_id:String)->void:
	selected=""
	showing_team=false
	UI.clear(self)
	var p:=UI.sheet(self)
	UI.header(p,"旅程记录","当前  ·  "+Summary.chapter_name(here),handle_back,8)
	var preferred:Button
	var first:Button
	for i in Summary.CHAPTERS.size():
		var id:String=Summary.CHAPTERS[i]
		var here_now:=id==here
		var visited:=Summary.visited(journey,id,here)
		var count:=Summary.marks(journey,id).size()
		var maximum:=Summary.limit(id)
		var name_text:=Summary.chapter_name(id)
		var b:=UI.button("",open_chapter.bind(id),here_now)
		b.name="Chapter_"+id
		b.disabled=not visited
		UI.place(p,b,8+(i%3)*156,55+(i/3)*87,152,81)
		var ink:=UI.CARD if here_now else (UI.INK if visited else UI.MUTED)
		UI.place(b,UI.label(name_text,15,ink),10,4,126,24)
		if not visited:
			b.accessibility_name=name_text+"，尚未启程"
			UI.place(b,UI.label("尚未启程",12,UI.MUTED),10,34,130,24)
			continue
		var score:="%s  %d / %d"%[Summary.unit(id),count,maximum]
		var elected:=not Summary.hall(journey,id).is_empty()
		b.accessibility_name=name_text+"，"+score+("，已入名人堂" if elected else "")
		var stripe:Color=UI.SUN if here_now else TINT[i]
		UI.place(b,Slots.new(count,maximum,stripe),10,34,132,8)
		UI.place(b,UI.label(score,12,ink),10,49,89,24)
		if elected:
			UI.center(b,"名人堂",12,UI.SUN if here_now else UI.GREEN,98,49,49,24)
		if here_now:
			UI.center(b,"此处",11,UI.SUN,110,4,34,24)
		else:
			UI.center(b,Summary.edition(journey,id),11,UI.MUTED,86,4,60,24)
		if id==focus_id:preferred=b
		if first==null:first=b
	if preferred:preferred.grab_focus()
	elif first:first.grab_focus()
	else:p.get_node("Heading/Return").grab_focus()

func open_chapter(id:String,team:=false)->void:
	if id not in Summary.CHAPTERS or not Summary.visited(journey,id,here):return
	selected=id
	var roster:=Summary.hall(journey,id)
	showing_team=team and not roster.is_empty()
	var marks:=Summary.marks(journey,id)
	var edition:=Summary.edition(journey,id)
	var head:=Summary.chapter_name(id)+(" · "+edition if edition!="" else "")
	var subtitle:="首次夺冠的队伍" if showing_team else "按获得顺序排列"
	UI.clear(self)
	var p:=UI.sheet(self)
	UI.header(p,head,subtitle,handle_back,8)
	var progress:=UI.button("%s   %d / %d"%[Summary.unit(id),marks.size(),Summary.limit(id)],open_chapter.bind(id,false),not showing_team)
	var party:=UI.button("名人堂   %d 只"%roster.size() if not roster.is_empty() else "名人堂尚未登记",open_chapter.bind(id,true),showing_team)
	progress.name="Marks"
	party.name="Champions"
	party.disabled=roster.is_empty()
	UI.place(p,progress,8,53,229,40)
	UI.place(p,party,243,53,229,40)
	(party if showing_team else progress).grab_focus()
	if showing_team:_team(p,roster)
	else:_marks(p,id,marks)

func _marks(parent:Control,id:String,marks:Array)->void:
	var maximum:=Summary.limit(id)
	var cols:=maximum/4
	var span:=468/cols
	var tone:Color=TINT[Summary.CHAPTERS.find(id)]
	for i in maximum:
		var acquired:=i<marks.size()
		var slot:=Panel.new()
		slot.name="Award%d"%i
		slot.add_theme_stylebox_override("panel",UI.box(UI.CARD if acquired else Color("#e8ebe2"),UI.LINE))
		UI.place(parent,slot,8+(i%cols)*span,101+(i/cols)*54,span-4,49)
		if not acquired:
			UI.center(slot,"%02d  ·  未获得"%[i+1],12,UI.MUTED,2,0,span-8,49)
			continue
		var text:=str(marks[i])
		var key:=text.trim_suffix("徽章").trim_suffix("大考验印章")
		var ink:=tone
		for hex in INKS:
			if key in INKS[hex]:
				ink=Color(hex)
				break
		var pin:=Pin.new(ink,id=="alola",i)
		UI.place(slot,pin,8,10,28,28)
		UI.center(pin,"%02d"%(i+1),11,Color.WHITE,0,0,28,28)
		var description:=UI.label(text,13 if cols==4 else 15)
		description.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(slot,description,42,0,span-49,49)

func _team(parent:Control,roster:Array)->void:
	var cols:=3 if roster.size()<=9 else 4
	var span:=468/cols
	var rows:=ceili(float(roster.size())/cols)
	var high:=mini(98,216/rows)
	var start:=101+floori((216-rows*high)*.5)
	for i in roster.size():
		var mon:Dictionary=roster[i]
		var slot:=Panel.new()
		slot.name="Member%d"%i
		slot.add_theme_stylebox_override("panel",UI.box(UI.CARD,UI.LINE))
		UI.place(parent,slot,8+(i%cols)*span,start+(i/cols)*high,span-4,high-5)
		var center:=(high-5)/2
		var size_px:=45 if cols==4 else 57
		UI.place(slot,UI.member_portrait(mon),3,center-size_px/2,size_px,size_px)
		var label:=UI.label(str(mon.get("name","")),12 if cols==4 else 14)
		label.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		UI.place(slot,label,size_px+6,center-23,span-size_px-12,23)
		var kind:=str(mon.get("shiny_kind","star" if mon.get("shiny",false) else "none"))
		var shine:="◇ " if kind=="square" else ("★ " if kind=="star" else "")
		UI.place(slot,UI.label(shine+"Lv.%d"%int(mon.get("level",1)),12,UI.GREEN),size_px+6,center,span-size_px-10,21)

func handle_back()->void:
	if is_queued_for_deletion():return
	if selected!="":
		overview(selected)
		return
	hide()
	queue_free()
	closed.emit()
