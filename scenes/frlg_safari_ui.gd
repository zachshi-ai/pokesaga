extends ColorRect
## The park ball game and the four safari rule sets share this stage, but
## always delegate turns (including B) to the owning encounter.
signal action_chosen(action: String)
const UI:=preload("res://core/field_ui.gd")
const MEADOW:=preload("res://assets/emerald/battle/grass.png")
var info: Label
var moves: Dictionary={}

func setup(mon: Dictionary,status: String, actions := [["ball","扔原野球"],["bait","投食"],["rock","扔石头"],["run","离开"]]) -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	color=UI.PAPER
	var park:=actions.size()==2
	var field:=Control.new()
	field.clip_contents=true
	UI.place(self,field,0,0,480,162 if not park else 212)
	var grass:=UI.art("")
	grass.texture=MEADOW
	grass.stretch_mode=TextureRect.STRETCH_SCALE
	grass.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	var dy:=30 if park else 6
	UI.place(field,grass,0,dy-4,480,224)
	var top:=ColorRect.new()
	top.color=Color("#b2ec90")
	UI.place(field,top,0,0,480,dy)
	UI.place(field,UI.member_portrait(mon),277,dy-12,148,148)
	var plate:=Panel.new()
	plate.add_theme_stylebox_override("panel",UI.box(UI.CARD,UI.GREEN,9))
	UI.place(field,plate,12,dy+13,220,91)
	var kind:String=UI.Party.shiny_kind(mon)
	var shine:String={"square":"方块闪","star":"星星闪"}.get(kind,"")
	UI.place(plate,UI.label("伙伴公园" if park else "原野相遇",13,UI.GREEN),13,4,88,25)
	if not shine.is_empty():
		UI.center(plate,shine,13,Color("#994920"),119,4,93,25)
	var title:=UI.label(str(mon.name),20)
	title.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(plate,title,12,26,196,34)
	UI.place(plate,UI.label("Lv. %d"%mon.level,14,UI.MUTED),14,59,82,25)
	if not shine.is_empty():UI.place(plate,UI.glyph(0),187,61,18,18)
	var ribbon:=ColorRect.new()
	ribbon.color=UI.INK
	UI.place(self,ribbon,0,field.size.y,480,43)
	info=UI.center(ribbon,status,15,UI.CARD,8,0,464,43)
	for i in actions.size():
		var key:=str(actions[i][0])
		var b:=UI.button(actions[i][1],choose.bind(key),key=="ball")
		b.add_theme_font_size_override("font_size",16)
		UI.place(self,b,10+(i%2)*233,field.size.y+50+54*(i/2),227,48)
		moves[key]=b

func choose(key:String)->void:
	if not is_queued_for_deletion() and moves.has(key) and not moves[key].disabled:
		action_chosen.emit(key)

func handle_back()->void:
	choose("run")
