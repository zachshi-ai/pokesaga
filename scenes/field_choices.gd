extends RefCounted
## A common question sheet, including the two-column party picker. Story
## scenes with their own art (the fire trial and starter cards) keep their layout.
const UI:=preload("res://core/field_ui.gd")
const Fashion:=preload("res://core/galar_fashion.gd")

static func _row(text:String,fn:Callable,look:Dictionary,member:Dictionary)->Button:
	var btn:=UI.button(text,fn)
	btn.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	btn.custom_minimum_size.y=42
	btn.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	btn.add_theme_font_size_override("font_size",14)
	if not look.is_empty():
		UI.style_button(btn,true)
		Fashion.card(btn,btn.get_theme_stylebox("normal"),look)
	if not member.is_empty():
		btn.custom_minimum_size.y=39
		var size:=12 if btn.get_theme_font("font").get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,13).x>171 else 13
		btn.add_theme_font_size_override("font_size",size)
		btn.alignment=HORIZONTAL_ALIGNMENT_LEFT
		for mode in ["normal","pressed","hover","disabled"]:
			btn.get_theme_stylebox(mode).content_margin_left=44
		UI.place(btn,UI.member_portrait(member),2,1,37,37)
		UI.meter(btn,45,32,158,float(member.get("hp",0))/maxi(1,int(member.get("max_hp",1))))
	return btn

static func layout(veil:ColorRect,head:Label,sc:ScrollContainer,box:Container,options:Array,
		choose:Callable,cancel:Button,looks:Array,members:Array,illustration:bool)->void:
	var title:=head.text
	var vp:=veil.size
	if vp.x<10:vp=Vector2(480,320)
	var compact:=not illustration and members.is_empty() and looks.is_empty() and options.size()<=4
	var margin:=26 if compact else 8
	var width:=vp.x-margin*2
	veil.color=Color(0.025,0.12,0.11,0.62) if compact else UI.PAPER
	var fs:=16
	var head_w:=int(width)-88
	var font:=head.get_theme_font("font")
	var measured:=font.get_multiline_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,head_w,fs).y
	if measured>42:
		fs=14
		measured=font.get_multiline_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,head_w,fs).y
	if measured>86 and members.is_empty():
		var intro:=UI.wrapped(title,14,UI.INK)
		box.add_child(intro)
		box.move_child(intro,0)
		head.text="选择一项"
		measured=25
	var header_h:=maxi(44,ceili(measured)+8)
	var body_h:=vp.y-header_h-16.
	if compact:
		var wanted:=0.
		for caption in options:
			var line:=font.get_multiline_string_size(str(caption),HORIZONTAL_ALIGNMENT_LEFT,width-34,14).y
			wanted+=maxf(46,line+12)+5
		body_h=minf(body_h,maxf(50,wanted)+12)
	var y:=floorf((vp.y-header_h-body_h-8)/2.0)
	if compact:
		var background:=Panel.new()
		background.add_theme_stylebox_override("panel",UI.box(UI.PAPER,UI.GREEN,10))
		UI.place(veil,background,margin-8,y-4,width+16,header_h+body_h+14)
	var rule:=ColorRect.new()
	rule.color=UI.GREEN
	UI.place(veil,rule,margin,y+header_h,width,2)
	var flag:=ColorRect.new()
	flag.color=UI.SUN
	UI.place(rule,flag,0,0,66,2)
	head.position=Vector2(margin+76,y)
	head.size=Vector2(head_w,header_h)
	head.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	head.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	head.add_theme_font_size_override("font_size",fs)
	head.add_theme_color_override("font_color",UI.INK)
	cancel.position=Vector2(margin,y+floori((header_h-36)/2.0))
	cancel.size=Vector2(65,36)
	sc.position=Vector2(margin,y+header_h+7)
	sc.size=Vector2(width,body_h)
	for i in options.size():
		var look:Dictionary=looks[i] if i<looks.size() else {}
		var member:Dictionary=members[i] if i<members.size() else {}
		var btn:=_row(str(options[i]),choose.bind(i),look,member)
		if compact:btn.custom_minimum_size.y=46
		box.add_child(btn)
