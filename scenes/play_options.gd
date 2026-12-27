extends Control
## Shared title/START settings. Preview changes immediately and preserve the
## row that opened a help sheet or the save-and-return confirmation.
const UI:=preload("res://core/field_ui.gd")
const Prefs:=preload("res://core/play_options.gd")
const Save:=preload("res://core/save_game.gd")
const OPTIONS:=[
	["pad","按键显示",["自动避让","轻透","常显"]],
	["mirror","方向键位置",["左手","右手"]],
	["text","对话速度",["舒缓","标准","即显"]],
	["music","音乐",["关闭","轻","中","强"]],
	["effects","音效",["关闭","轻","中","强"]]]
signal closed
var game
var from_title:=false
var notice:Label
var page:Control
var origin:Button
var actions:Dictionary={}

func setup(host,title:bool)->void:
	game=host
	from_title=title
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var paper:=UI.sheet(self)
	UI.header(paper,"游戏设置","",handle_back,6)
	notice=UI.label("",12,UI.GREEN)
	notice.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
	UI.place(paper,notice,209,4,258,36)
	for i in OPTIONS.size():
		var option:Array=OPTIONS[i]
		var key:String=option[0]
		var values:Array=option[2]
		var y:=54+i*42
		UI.place(paper,UI.label(option[1],14),17,y,110,36)
		actions[key]=[]
		var w:=floori(347./values.size())
		for j in values.size():
			var btn:=UI.button(values[j],change.bind(key,j),game.play_settings[key]==j)
			btn.name=key+str(j)
			btn.accessibility_name=option[1]+"，"+values[j]
			UI.place(paper,btn,129+j*w,y,w-5,36)
			actions[key].append(btn)
	var guide:=UI.button("操作说明",help)
	guide.name="Guide"
	UI.place(paper,guide,10,272,133,39)
	var reset:=UI.button("恢复默认",defaults)
	reset.name="Restore"
	UI.place(paper,reset,149,272,128,39)
	var close:=UI.button("返回标题" if title else "保存并返回标题",handle_back if title else confirm_title,true)
	close.name="Title"
	UI.place(paper,close,283,272,187,39)

func change(key:String,value:int)->void:
	game.play_settings[key]=value
	apply()

func defaults()->void:
	game.play_settings=Prefs.DEFAULTS.duplicate()
	apply()

func apply()->void:
	for key in actions:
		for i in actions[key].size():
			UI.style_button(actions[key][i],i==game.play_settings[key])
	Prefs.apply(game,game.play_settings)
	var saved:=Prefs.write(Save.slot,game.play_settings)
	notice.text="设置已保存" if saved else "设备写入失败，仅本次生效"
	notice.add_theme_color_override("font_color",UI.GREEN if saved else Color("#a64224"))
	game.snd.play_sfx("select")

func open_page(title:String,btn:String)->void:
	origin=get_child(0).get_node(btn)
	get_child(0).hide()
	page=UI.sheet(self)
	UI.header(page,title,"",handle_back,6)

func help()->void:
	open_page("操作说明","Guide")
	var notes:=[
		["移动","滑动方向键转弯。键盘用方向键或 WASD。"],
		["确认","A 键交谈、调查或翻页。键盘用 Z 或空格。"],
		["跑步","按住 B 再移动。键盘按住 Shift。部分地区需跑鞋。"],
		["返回","弹窗点返回。键盘用 X 或 Esc，手柄用 B。"],
		["菜单","点 START 或按回车。道具和队伍都在右侧。"],
		["地区转移","在工具里选地区。也可从背包的重要道具进入。"]]
	for i in notes.size():
		var row:=Panel.new()
		row.add_theme_stylebox_override("panel",UI.box(UI.CARD))
		UI.place(page,row,9,53+i*43,462,40)
		UI.place(row,UI.label(notes[i][0],14,UI.GREEN),10,0,78,40)
		UI.place(row,UI.label(notes[i][1],13),84,0,373,40)
	page.get_node("Heading/Return").grab_focus()

func confirm_title()->void:
	open_page("返回标题","Title")
	UI.center(page,"保存本次冒险并返回标题？",19,UI.INK,0,97,480,38)
	UI.center(page,game.world.display_name(),14,UI.MUTED,15,143,450,25)
	var cancel:=UI.button("继续游戏",handle_back,true)
	UI.place(page,cancel,60,195,175,45)
	UI.place(page,UI.button("保存并返回",leave),245,195,175,45)
	cancel.grab_focus()

func leave()->void:
	if not game._manual_save():
		handle_back()
		notice.text="写入失败，请检查可用空间"
		return
	page=null
	handle_back()
	game._close_start_menu()
	game._show_title()

func handle_back()->void:
	if is_instance_valid(page):
		page.hide()
		page.queue_free()
		page=null
		get_child(0).show()
		origin.grab_focus()
		return
	if is_queued_for_deletion():return
	hide()
	closed.emit()
	queue_free()
