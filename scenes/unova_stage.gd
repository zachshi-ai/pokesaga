extends TextureRect
## The hall of fame and the musical use their actual activity backgrounds.
## Nothing on this layer owns a warp or a copy of the save.
const Art:=preload("res://core/dex_art.gd")
const BLUE:=Color("#132638")
const IVORY:=Color("#fff2cd")
const MINT:=Color("#8cf7d3")
const POP:=Color("#ffdb7b")
const Field:=preload("res://core/unova_field.gd")
var game
var cast:TextureRect
var intro:=0.0
var pose:=-1

func display(g,era:String,zone:int) -> void:
	game=g
	var data:Dictionary=g.get_node("/root/Data").load_unova_map("unova_%s_zone_%d"%[era,zone],era)
	texture=load(data.hoenn_art.street_layer[0])
	expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	size=Vector2(480,320)
	mouse_filter=Control.MOUSE_FILTER_IGNORE

func dialog_backdrop(dlg) -> void:
	dlg.add_child(self)
	dlg.move_child(self,0)

func caption(value:String,rect:Rect2,pt:int,ink:Color) -> Label:
	var node:=Label.new()
	node.text=value
	node.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	node.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	node.add_theme_font_size_override("font_size",pt)
	node.add_theme_constant_override("outline_size",5)
	node.add_theme_color_override("font_color",ink)
	node.add_theme_color_override("font_outline_color",BLUE)
	node.position=rect.position
	node.size=rect.size
	node.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(node)
	return node

func partner(mon:Dictionary,x:int,y:int,s:int) -> TextureRect:
	var pic:=TextureRect.new()
	pic.position=Vector2(x-s/2,y-s)
	pic.size=Vector2(s,s)
	pic.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.texture=Art.battle_texture(int(mon.species_id),str(mon.get("form","")),bool(mon.get("shiny",false)),false)
	pic.mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_child(pic)
	return pic

func award(g,era:String) -> void:
	display(g,era,145)
	var line:=0
	for mon in g.save_data.party:
		if mon is Dictionary and int(mon.get("species_id",0))>0:
			var x:=90+(line%6)*60
			var y:=113+(line/6)*55
			var pic:=partner(mon,x,y+2,48)
			if mon.get("shiny",false):
				caption("◇" if mon.get("shiny_kind","")=="square" else "★",Rect2(x-25,y-41,14,15),12,POP)
			pic.modulate.a=.0
			var motion:=pic.create_tween()
			motion.tween_interval(line*.055)
			motion.tween_property(pic,"modulate:a",1.0,.13)
			line+=1
	var leader:="阿戴克" if era=="bw" else "艾莉丝"
	var record:="unova_"+era
	var first:bool=not g.save_data.get("hall_of_fame",{}).has(record)
	var count:=int(g._flags().get("u%d_hall_entries"%(1 if era=="bw" else 2),0))+1
	var note:="为你们登记第一次夺冠的队伍。" if first else "第一次夺冠的队伍会一直保存在联赛展柜里。"
	var dlg=g._dialog(["第 %d 次登上合众之巅，同行伙伴 %d 位。%s"%[count,line,note]],leader)
	dialog_backdrop(dlg)
	caption("合众名人堂",Rect2(46,14,125,27),18,IVORY)
	caption("第一篇章" if era=="bw" else "两年之后",Rect2(310,14,122,27),16,IVORY)

func choice_btn(value:String,box:Rect2,ink:Color=IVORY) -> Button:
	var b:=Button.new()
	b.text=value
	b.position=box.position
	b.size=box.size
	b.focus_mode=Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size",16)
	b.add_theme_color_override("font_color",ink)
	for state in ["normal","hover","pressed"]:
		var style:=StyleBoxFlat.new()
		style.set_border_width_all(1)
		style.border_color=Color("#69838c") if state=="normal" else MINT
		style.bg_color=Color("#15253af5") if state=="normal" else Color("#1e6158")
		style.set_corner_radius_all(9)
		b.add_theme_stylebox_override(state,style)
	add_child(b)
	return b

func stop_show() -> void:
	if not visible:return
	hide()
	game.panel_open=maxi(0,game.panel_open-1)
	if game.panel_open==0:game._set_hud_visible(true)
	game._guard_warp_input()
	queue_free()

func choose(number:int,cb:Callable) -> void:
	if not visible:return
	game.snd.play_sfx("select")
	stop_show()
	cb.call(number)

func lead(mon:Dictionary,prop:String,previous:int) -> void:
	cast=partner(mon,240,138,95)
	cast.pivot_offset=Vector2(47,76)
	pose=previous
	caption(prop,Rect2(308,82,91,27),14,POP)
	caption(mon.name,Rect2(68,82,115,27),14,IVORY)

func musical(g,mon:Dictionary,prop:String,previous:int,beat:int,title:String,options:Array,cb:Callable) -> void:
	display(g,Field.era(g._flags()),78)
	g.menu_layer.add_child(self)
	g.panel_open+=1
	g._set_hud_visible(false)
	set_meta("choice_back",stop_show)
	mouse_filter=Control.MOUSE_FILTER_STOP
	lead(mon,prop,previous)
	caption(title,Rect2(50,10,380,29),17,IVORY)
	for i in options.size():
		var b:=choice_btn(options[i],Rect2(25+i%2*219,192+i/2*60,211,52),IVORY)
		b.pressed.connect(choose.bind(i,cb))
	choice_btn("离场",Rect2(390,7,80,34),MINT).pressed.connect(stop_show)
	for i in 3:
		var line:=ColorRect.new()
		line.size=Vector2(34,5)
		line.position=Vector2(184+i*39,161)
		line.color=MINT if i<=beat else BLUE
		line.mouse_filter=Control.MOUSE_FILTER_IGNORE
		add_child(line)

func bow(g,dlg,mon:Dictionary,prop:String,previous:int) -> void:
	display(g,Field.era(g._flags()),78)
	dialog_backdrop(dlg)
	lead(mon,prop,previous)
	caption("谢幕",Rect2(170,9,140,32),18,IVORY)

func _process(delta:float) -> void:
	if cast==null:return
	intro+=delta
	var part:=minf(1.0,intro/.48)
	var t:=sin(PI*part)
	cast.position.y=43-roundi((22 if pose==3 else 6)*t+1.8*sin(intro*5))
	if pose==0:cast.scale=Vector2.ONE*(1+.12*t)
	if pose==1:cast.flip_h=part>.22 and part<.76
	if pose==2:cast.rotation=.16*sin(TAU*part)
