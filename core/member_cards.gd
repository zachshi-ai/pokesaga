extends RefCounted
## Identical slot positions for the field party, battle bench, PC and editor.
const UI:=preload("res://core/field_ui.gd")
const Party:=preload("res://core/party.gd")
const STATUS:={"psn":"中毒","tox":"剧毒","par":"麻痹","brn":"灼伤","frz":"冰冻","slp":"睡眠","cfu":"混乱","inf":"着迷"}
const ALERT:=Color("#9e3929")
const MARK:={"star":"★","square":"◇"}

static func title(m:Dictionary,separate_form:=false)->String:
	return str(MARK.get(Party.shiny_kind(m),""))+preload("res://core/dex_catalog.gd").member_name(m,separate_form)

static func condition(m:Dictionary)->String:
	if int(m.get("hp",0))<=0:return "濒死"
	return str(STATUS.get(str(m.get("status","")),""))

static func life(m:Dictionary)->String:
	return "%d / %d"%[int(m.get("hp",0)),maxi(1,int(m.get("max_hp",1)))]

static func grid(parent:Control,pos:Vector2,extent:Vector2)->GridContainer:
	var slots:=GridContainer.new()
	slots.columns=3
	slots.add_theme_constant_override("h_separation",5)
	slots.add_theme_constant_override("v_separation",4)
	UI.place(parent,slots,pos.x,pos.y,extent.x,extent.y)
	return slots

static func slot(parent:Control,m:Dictionary,i:int,fn:Callable,flag:="",height:=61,highlight:=false)->Button:
	var b:=UI.button("",fn)
	b.name="Slot%02d"%(i+1)
	b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	b.size_flags_vertical=Control.SIZE_EXPAND_FILL
	b.custom_minimum_size=Vector2(0,height)
	parent.add_child(b)
	var tag:="%02d"%(i+1)
	if m.is_empty():
		b.disabled=true
		b.text=tag+"　空位"
		return b
	var hp:=int(m.get("hp",0))
	var top:=maxi(1,int(m.get("max_hp",1)))
	var condition_text:=condition(m)
	var mark:=flag if flag!="" else condition_text
	var bg:=UI.CARD
	if hp<=0:bg=Color("#f2e7df")
	if flag!="":bg=Color("#fff4d8")
	if highlight:bg=UI.PALE
	b.add_theme_stylebox_override("normal",UI.box(bg,UI.GREEN if highlight else (UI.SUN if flag!="" else UI.LINE)))
	b.add_theme_stylebox_override("pressed",UI.box(Color("#ffd991"),UI.ORANGE))
	b.add_theme_stylebox_override("hover",UI.box(Color("#eef5de"),UI.GREEN))
	b.accessibility_name="%s %s 等级%d %s 体力%s %s"%[title(m),tag,int(m.get("level",1)),mark,life(m),condition_text]
	var large:=height>=56
	var thumb_size:=46 if large else 38
	UI.place(b,UI.member_portrait(m),2,(height-thumb_size)/2.,thumb_size,thumb_size)
	var x:=thumb_size+3
	var line:=UI.label(title(m),13 if large else 12)
	line.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(b,line,x,1,143-x,21 if large else 19)
	UI.place(b,UI.label("%s   Lv.%d"%[tag,int(m.get("level",1))],11,UI.MUTED),x,21 if large else 19,68,17)
	var detail:=UI.label(mark,11,UI.GREEN if flag!="" else ALERT)
	detail.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	detail.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(b,detail,108,21 if large else 19,35,17)
	if large:
		UI.meter(b,x,40,91,float(hp)/top)
		UI.place(b,UI.label(life(m),10,ALERT if hp<=0 else UI.MUTED),x,44,96,15)
	else:
		UI.meter(b,x,height-8,95,float(hp)/top)
	return b
