extends Control
## 对话框：原版 GBA 那种贴在屏幕下方的窗口。
## 一次可以排队几句，按 A / 点窗口往下翻；带「是 / 否」时可以就地选。
## 只负责显示与选值，治疗、购买这些后果都回给调用方。

signal closed
signal answered(yes: bool)

const INK := Color(0.05, 0.08, 0.13, 0.97)
const MINT := Color(0.42, 0.80, 0.72)
const CREAM := Color(0.96, 0.97, 0.94)
const DIM := Color(0.62, 0.68, 0.70)

var lines: Array = []
var index := 0
var speaker := ""
var ask_mode := false
var ask_yes := "是"
var ask_no := "否"
var body: Label
var hint: Label
var box: Panel
var btn_yes: Button
var btn_no: Button
var _speaker_label: Label = null
var _chars := 0
var _full := ""
var _typing := false
var speed:=1
var _typed:=0.
var segments:Array[String]=[]
var segment:=0
var plate_panel:Panel

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build()

func _build() -> void:

	box = Panel.new()
	box.position = Vector2(8, size.y - 130)
	box.size = Vector2(size.x - 16, 92)
	# 用原版的窗口九宫格：绿宝石那种深蓝底 + 白边 + 圆角，
	# 自己画矩形永远不像，直接贴原图
	box.add_theme_stylebox_override("panel", _window_style(3))
	box.mouse_filter = Control.MOUSE_FILTER_STOP
	box.gui_input.connect(_on_input)
	add_child(box)

	# 名牌：压在对话框上沿的一小块，比单纯一行字更像原版
	plate_panel = Panel.new()
	plate_panel.position = Vector2(14, -14)
	plate_panel.size = Vector2(84, 26)
	plate_panel.add_theme_stylebox_override("panel", _window_style(1))
	plate_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(plate_panel)

	var name_plate := Label.new()
	_speaker_label = name_plate
	name_plate.position = Vector2(0, 3)
	name_plate.size = Vector2(84, 20)
	name_plate.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	name_plate.add_theme_font_size_override("font_size", 12)
	name_plate.add_theme_color_override("font_color", Color(0.18, 0.24, 0.45))
	name_plate.text = speaker
	name_plate.name = "Speaker"
	name_plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate_panel.add_child(name_plate)

	body = Label.new()
	body.position = Vector2(19, 15)
	body.mouse_filter=Control.MOUSE_FILTER_IGNORE
	body.size = Vector2(box.size.x - 40, 60)
	body.autowrap_mode = TextServer.AUTOWRAP_OFF
	body.add_theme_font_size_override("font_size", 15)
	body.add_theme_constant_override("line_spacing", 0)
	body.add_theme_color_override("font_color", Color(0.10, 0.13, 0.22))
	box.add_child(body)

	hint = Label.new()
	hint.position = Vector2(box.size.x - 34, box.size.y - 26)
	hint.size = Vector2(24, 18)
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.text = "▼"
	hint.mouse_filter=Control.MOUSE_FILTER_IGNORE
	hint.add_theme_font_size_override("font_size", 13)
	hint.add_theme_color_override("font_color", Color(0.25, 0.30, 0.45))
	box.add_child(hint)

	btn_yes = _mk_button(ask_yes, Vector2(17, 0))
	btn_yes.pressed.connect(func() -> void: _pick(true))
	btn_no = _mk_button(ask_no, Vector2(235, 0))
	btn_no.pressed.connect(func() -> void: _pick(false))
	btn_yes.visible = false
	btn_no.visible = false

## 原版窗口贴图做成九宫格；8 像素切边和游戏里一致
func _window_style(variant := 2) -> StyleBox:
	var path := "res://assets/ui/window_%d.png" % variant
	if not ResourceLoader.exists(path):
		var f := StyleBoxFlat.new()
		f.bg_color = INK
		f.set_corner_radius_all(8)
		return f
	var st := StyleBoxTexture.new()
	st.texture = load(path)
	st.texture_margin_left = 8
	st.texture_margin_top = 8
	st.texture_margin_right = 8
	st.texture_margin_bottom = 8
	st.content_margin_left = 12
	st.content_margin_top = 10
	st.content_margin_right = 12
	st.content_margin_bottom = 10
	# 像素风不许插值，否则边角会糊
	st.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	return st

func _mk_button(txt: String, pos: Vector2) -> Button:
	var ui:=preload("res://core/field_ui.gd")
	var b:=ui.button(txt,Callable())
	b.add_theme_font_size_override("font_size",14)
	b.position=pos
	b.size=Vector2(211,39)
	var border:=ui.box(Color.TRANSPARENT,ui.GREEN,5)
	border.set_border_width_all(3)
	b.add_theme_stylebox_override("focus",border)
	b.add_theme_stylebox_override("hover",ui.box(Color("#d6efdb"),ui.GREEN))
	box.add_child(b)
	return b

## lines 里的每一项要么是字符串，要么是 {"who": "护士", "text": "……"}
func setup(p_lines: Array, p_speaker := "") -> void:
	modulate = Color(1, 1, 1, 0)
	create_tween().tween_property(self, "modulate", Color(1, 1, 1, 1), 0.12)
	lines = p_lines
	speaker = p_speaker
	index = 0
	if _speaker_label:
		_speaker_label.text = speaker
	_show_line()

## 末尾追加一个「是 / 否」，选完发 answered
func ask(yes_text := "是", no_text := "否") -> void:
	ask_mode = true
	ask_yes = yes_text
	ask_no = no_text
	btn_yes.text = ask_yes
	btn_no.text = ask_no
	for b in [btn_yes,btn_no]:
		var px:float=b.get_theme_font("font").get_string_size(b.text,HORIZONTAL_ALIGNMENT_LEFT,-1,14).x
		if px>190:b.add_theme_font_size_override("font_size",12)
	_sync_box()

# Fit pages with the actual theme font. Keep the original lines and their
# speaker indices intact for scripts and the following yes/no callback.
func _paginate(text:String)->void:
	var font:=body.get_theme_font("font")
	var rows:Array[String]=[]
	for paragraph in text.split("\n"):
		var raw:=""
		for ch in paragraph:
			if not raw.is_empty() and font.get_string_size(raw+ch,HORIZONTAL_ALIGNMENT_LEFT,-1,15).x>394.:
				if ch in "。，！？、；：）》」】…" and raw.length()>1:
					rows.append(raw.left(-1))
					raw=raw.right(1)
				else:
					rows.append(raw)
					raw=""
			raw+=ch
		rows.append(raw)
	segments.clear()
	for first in range(0,rows.size(),3):
		segments.append("\n".join(rows.slice(first,mini(first+3,rows.size()))))
	if not segments:segments.append("")

func _sync_box()->void:
	var ask_here:=ask_mode and index>=lines.size() and segment+1==segments.size()
	var rows:=_full.count("\n")+1
	var line_height:=ceili(body.get_theme_font("font").get_height(15))
	var text_height:=maxi(2,rows)*line_height+3
	var tall:=text_height+32+(44 if ask_here else 0)
	# Reset label minimum before switching from a full page to a short one.
	box.size=Vector2(464,tall)
	box.position=Vector2(8,size.y-tall-8)
	body.size=Vector2(408,text_height)
	hint.position=Vector2(426,tall-32)
	plate_panel.visible=not speaker.is_empty()
	var width:=clampf(_speaker_label.get_theme_font("font").get_string_size(speaker,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x+26.,84.,388.)
	plate_panel.size.x=width
	_speaker_label.size.x=width
	btn_yes.position.y=tall-51
	btn_no.position.y=tall-51
	btn_yes.visible=ask_here and not _typing
	btn_no.visible=btn_yes.visible
	hint.visible=not ask_here and not _typing

func _show_segment()->void:
	_full=segments[segment]
	_chars=0
	_typed=0.
	_typing=speed!=2 and not _full.is_empty()
	body.text=_full
	body.visible_characters=0 if _typing else -1
	_sync_box()

func _finish_typing()->void:
	_typing=false
	_chars=_full.length()
	body.visible_characters=-1
	_sync_box()

func _show_line() -> void:
	if index >= lines.size():
		_close()
		return
	var raw = lines[index]
	var txt := ""
	if raw is Dictionary:
		var d: Dictionary = raw
		txt = String(d.get("text", ""))
		if d.has("who"):
			speaker = String(d["who"])
			if _speaker_label:
				_speaker_label.text = speaker
	else:
		txt = String(raw)
	_paginate(txt)
	index+=1
	segment=0
	_show_segment()

## A 键 / 点窗口：先把这句显示完，再翻下一句
func advance() -> void:
	# 正在逐字显示时，按 A 先把这句放完（哪怕是最后一句、正在等选择）
	if _typing:
		_finish_typing()
		return
	if segment+1<segments.size():
		segment+=1
		_show_segment()
		return
	if ask_mode and index >= lines.size():
		return
	if index < lines.size():
		_show_line()
	else:
		_close()

func is_waiting_answer() -> bool:
	return ask_mode and index >= lines.size() and not _typing and segment+1==segments.size()

func _pick(yes: bool) -> void:
	if not ask_mode:
		return
	ask_mode = false
	answered.emit(yes)
	_close()

func _on_input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:
		advance()

var _blink := 0.0

func _process(delta: float) -> void:
	# 右下角的小三角闪一下，提示可以继续
	_blink += delta
	if hint and hint.visible:
		hint.modulate = Color(1, 1, 1, 0.45 + 0.55 * absf(sin(_blink * 3.2)))
	if _typing:
		_typed+=delta*(38. if speed==0 else 112.)
		_chars=mini(floori(_typed),_full.length())
		body.visible_characters=_chars
		if _chars>=_full.length():_finish_typing()

func _close() -> void:
	if is_queued_for_deletion():return
	hide()
	closed.emit()
	queue_free()

func show_portrait(picture: Texture2D) -> void:
	if picture==null:return
	var portrait:=TextureRect.new()
	portrait.texture=picture
	portrait.position=Vector2(12,-78)
	portrait.size=Vector2(64,64)
	portrait.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	portrait.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
	box.add_child(portrait)
