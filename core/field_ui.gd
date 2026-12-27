extends RefCounted
## Shared controls for the touch menus. All sizes are in the 480 × 320 design viewport.

const Party := preload("res://core/party.gd")
const DexArt := preload("res://core/dex_art.gd")
const FingerScroll := preload("res://core/finger_scroll.gd")
const INK := Color("#193e3c")
const MUTED := Color("#506761")
const PAPER := Color("#f4f2e7")
const CARD := Color("#fffef5")
const LINE := Color("#c8d7c6")
const GREEN := Color("#216c60")
const PALE := Color("#dcebd9")
const ORANGE := Color("#e87a49")
const SUN := Color("#f6ce76")
const SYMBOLS:=preload("res://assets/ui/field/trail_icons.png")
const COMMANDS:={"图鉴":0,"队伍":1,"背包":2,"电脑":3,"工具":4,"存档":5,"设置":6,
	"退出菜单":7,"返回":7,"地区转移":8,"骑行":9,"秘传":10,"修改器":11,
	"融合":12,"快捷道具":14}
const PARTY_PANEL := preload("res://assets/emerald/ui/party_panel.png")

static func box(fill: Color, border: Color = LINE, radius: int = 6) -> StyleBoxFlat:
	var bg := StyleBoxFlat.new()
	bg.bg_color = fill
	bg.border_color = border
	bg.set_border_width_all(1)
	bg.set_corner_radius_all(radius)
	bg.content_margin_left = 7
	bg.content_margin_right = 7
	bg.content_margin_top = 2
	bg.content_margin_bottom = 2
	return bg

static func style_button(btn: Button, active := false) -> void:
	btn.add_theme_stylebox_override("normal", box(GREEN if active else CARD, GREEN if active else LINE))
	btn.add_theme_stylebox_override("hover", box(Color("#2d786a") if active else PALE, GREEN))
	btn.add_theme_stylebox_override("pressed", box(INK, INK))
	btn.add_theme_stylebox_override("disabled", box(Color("#e5e7dc"), LINE))
	var focus := box(Color.TRANSPARENT, ORANGE)
	focus.set_border_width_all(2)
	btn.add_theme_stylebox_override("focus",focus)
	btn.add_theme_color_override("font_color", CARD if active else INK)
	btn.add_theme_color_override("font_hover_color", CARD if active else INK)
	btn.add_theme_color_override("font_focus_color", CARD if active else INK)
	btn.add_theme_color_override("font_hover_pressed_color",CARD)
	btn.add_theme_color_override("font_pressed_color", CARD)
	btn.add_theme_color_override("font_disabled_color", MUTED)
	btn.add_theme_font_size_override("font_size", 13)
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	btn.action_mode = BaseButton.ACTION_MODE_BUTTON_RELEASE

static func label(value: String, fs := 13, color := INK) -> Label:
	var l := Label.new()
	l.text = value
	l.add_theme_font_size_override("font_size", fs)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	return l

static func button(value: String, fn: Callable, active := false) -> Button:
	var b := Button.new()
	b.text = value
	b.custom_minimum_size = Vector2(0,36)
	style_button(b, active)
	if fn.is_valid():
		b.pressed.connect(fn)
	return b

static func place(parent: Control, child: Control, x: float, y: float, w: float, h: float) -> void:
	# A free-standing, wrapped Label initially measures at zero width.
	# Leave layout-driven lists free to grow, but honour an absolute
	# label's rectangle before the engine computes its first line breaks.
	if child is Label and child.autowrap_mode!=TextServer.AUTOWRAP_OFF:
		child.clip_text=true
	parent.add_child(child)
	child.position = Vector2(x,y)
	child.size = Vector2(w,h)

static func sheet(parent: Control, fill := PAPER) -> ColorRect:
	var panel := ColorRect.new()
	panel.color = fill
	panel.set_meta("menu_sheet",true)
	parent.add_child(panel)
	panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	return panel

static func art(path: String) -> TextureRect:
	var t := TextureRect.new()
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if not path.is_empty() and ResourceLoader.exists(path):
		t.texture = load(path)
	return t

const STOCK := ["美味之水","劲爽汽水","柠檬汁","元气粉","万能粉","元气根"]

const SUPPLY_ICONS:=["伽勒豆蔻手环","伽勒豆蔻花环","破裂的茶壶","存储碟（一般）","碧草面具",
	"命中强化","防御强化","特攻强化","速度强化","要害攻击","能力防守"]

static func inventory_icon(key: String, names: Dictionary) -> TextureRect:
	var v := art("")
	v.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var i := STOCK.find(key)
	var slot := int(names.get(key,-1))
	var region := AtlasTexture.new()
	if i>=0:
		region.atlas = preload("res://assets/street_layers/furnishings/stock.png")
		region.region = Rect2(i*24,0,24,24)
	elif slot>=0:
		region.atlas = preload("res://assets/ui/field/bag_icons.png")
		region.region = Rect2((slot%16)*24,floori(slot/16.0)*24,24,24)
	elif key in SUPPLY_ICONS:
		region.atlas=preload("res://assets/street_layers/furnishings/galar_stock.png")
		region.region=Rect2(SUPPLY_ICONS.find(key)*24,0,24,24)
	else:return v
	v.texture = region
	return v

static func portrait(id: int, form := "") -> TextureRect:
	var t := art("")
	t.texture = DexArt.texture(id, form, false)
	if t.texture == null:
		t.texture = load(Data.sprite_path(id, form))
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return t

static func member_portrait(mon: Dictionary) -> TextureRect:
	var id := int(mon.get("species_id",0))
	var form := preload("res://core/dex_catalog.gd").appearance(mon)
	if Party.shiny_kind(mon)=="none":
		return portrait(id, form)
	var t := art("")
	t.texture = DexArt.texture(id, form, true)
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	return t

static func glyph(index:int)->TextureRect:
	var tile:=AtlasTexture.new()
	tile.atlas=SYMBOLS
	tile.region=Rect2i(index*20,0,20,20)
	var icon:=art("")
	icon.texture=tile
	icon.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	return icon

static func center(parent:Control,value:String,fs:int,color:Color,x:float,y:float,w:float,h:float)->Label:
	var line:=label(value,fs,color)
	line.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	line.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	place(parent,line,x,y,w,h)
	return line

static func header(parent: Control, title: String, meta: String, back: Callable, symbol:=-1) -> void:
	var band := ColorRect.new()
	band.name="Heading"
	band.color = CARD
	place(parent,band,0,0,parent.size.x,47)
	var tab := ColorRect.new()
	tab.color = GREEN
	tab.mouse_filter=Control.MOUSE_FILTER_IGNORE
	place(band,tab,0,44,parent.size.x,3)
	var flag:=ColorRect.new()
	flag.color=SUN
	flag.mouse_filter=Control.MOUSE_FILTER_IGNORE
	place(tab,flag,8,0,64,3)
	var back_btn := button("‹ 返回",back)
	back_btn.name="Return"
	back_btn.accessibility_name="返回上一页"
	place(band,back_btn,8,4,64,36)
	var offset:=82
	if symbol>=0:
		place(band,glyph(symbol),offset,12,20,20)
		offset+=26
	var extra := label(meta,12,MUTED)
	extra.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	extra.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	var span:=mini(199,ceili(extra.get_theme_font("font").get_string_size(meta,HORIZONTAL_ALIGNMENT_LEFT,-1,12).x)+2) if meta else 0
	place(band,extra,parent.size.x-11-span,4,span,36)
	var heading:=label(title,19)
	heading.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	var length:=parent.size.x-offset-span-19.
	if heading.get_theme_font("font").get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,19).x>length:
		heading.add_theme_font_size_override("font_size",16)
	place(band,heading,offset,2,length,40)

static func search(parent:Control,hint:String,x:float,y:float,w:float,h:=38)->LineEdit:
	var field:=LineEdit.new()
	field.placeholder_text=hint
	field.accessibility_name=hint
	field.clear_button_enabled=true
	field.add_theme_font_size_override("font_size",14)
	field.add_theme_color_override("font_color",INK)
	field.add_theme_color_override("font_placeholder_color",MUTED)
	field.add_theme_color_override("caret_color",GREEN)
	field.add_theme_color_override("clear_button_color",GREEN)
	field.add_theme_color_override("clear_button_color_pressed",INK)
	field.add_theme_stylebox_override("normal",box(CARD))
	field.add_theme_stylebox_override("focus",box(Color.TRANSPARENT,GREEN))
	place(parent,field,x,y,w,h)
	field.text_submitted.connect(func(_s):
		field.release_focus()
		if DisplayServer.has_feature(DisplayServer.FEATURE_VIRTUAL_KEYBOARD):DisplayServer.virtual_keyboard_hide())
	return field

static func scroll(parent: Control, pos: Vector2, extent: Vector2) -> ScrollContainer:
	var sc := FingerScroll.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.scroll_deadzone = 7
	sc.follow_focus = true
	place(parent,sc,pos.x,pos.y,extent.x,extent.y)
	return sc

static func clear(parent: Node) -> void:
	for c in parent.get_children():
		parent.remove_child(c)
		c.queue_free()

static func wrapped(value: String, fs := 13, color := INK) -> Label:
	var l := label(value,fs,color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l

static func party_panel(parent: Control, x: float, y: float, w: float, h: float) -> TextureRect:
	var t := TextureRect.new()
	t.texture = PARTY_PANEL
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	place(parent,t,x,y,w,h)
	return t

static func meter(parent: Control, x: float, y: float, w: float, value: float) -> void:
	var track := ColorRect.new()
	track.color = LINE
	track.mouse_filter = Control.MOUSE_FILTER_IGNORE
	place(parent,track,x,y,w,4)
	var level := ColorRect.new()
	level.color = GREEN if value > 0.5 else (Color("#dcaa43") if value > 0.2 else ORANGE)
	level.mouse_filter = Control.MOUSE_FILTER_IGNORE
	place(track,level,0,0,clampf(value,0,1)*w,4)

static func list_box(sc: ScrollContainer, gap := 5) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation",gap)
	sc.add_child(v)
	return v
