extends ColorRect
## A bounded amount entry. Typed digits replace the proposed value on the
## first stroke. Invalid values stay visible and cannot be committed.
const UI:=preload("res://core/field_ui.gd")
var lower:int
var upper:int
var result:Callable
var display:Label
var explain:Label
var ok:Button
var digits:=""
var fresh:=true
var original:int

func setup(caption:String,value:int,low:int,high:int,callback:Callable,back:Callable)->void:
	original=value
	lower=low
	upper=high
	result=callback
	digits=str(value)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	color=Color("#0c313395")
	mouse_filter=Control.MOUSE_FILTER_STOP
	set_meta("menu_sheet",true)
	var card:=Panel.new()
	card.add_theme_stylebox_override("panel",UI.box(UI.PAPER,UI.LINE,10))
	UI.place(self,card,26,29,428,262)
	var head:=UI.label(caption,17)
	head.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	UI.place(card,head,13,3,394,39)
	UI.place(card,UI.button("取消",back),12,207,87,42)
	ok=UI.button("确定",_accept,true)
	UI.place(card,ok,104,207,96,42)
	var slab:=Panel.new()
	slab.add_theme_stylebox_override("panel",UI.box(UI.CARD,UI.GREEN))
	UI.place(card,slab,12,46,188,67)
	display=UI.center(slab,digits,26,UI.INK,0,1,188,37)
	explain=UI.center(slab,"",12,UI.MUTED,0,37,188,24)
	for i in 2:
		var bound:=high if i else low
		var x:=109 if i else 12
		UI.place(card,UI.button(("上限 " if i else "下限 ")+str(bound),_set_amount.bind(bound)),x,118,91,39)
		UI.place(card,UI.button("＋ 1" if i else "− 1",_nudge.bind(1 if i else -1)),x,162,91,39)
	var keys:=["1","2","3","4","5","6","7","8","9","清空","0","退格"]
	for i in keys.size():
		var key:=UI.button(keys[i],_digit.bind(keys[i]))
		key.add_theme_font_size_override("font_size",18 if keys[i].length()==1 else 13)
		UI.place(card,key,215+68*(i%3),46+52*(i/3),64,47)
	_refresh()
	ok.grab_focus()

func _set_amount(value:int)->void:
	digits=str(clampi(value,lower,upper))
	fresh=true
	_refresh()

func _nudge(by:int)->void:
	_set_amount(int(digits)+by)

func _digit(digit:String)->void:
	if digit=="清空":digits=""
	elif digit=="退格":digits=digits.left(-1)
	else:
		if fresh or digits=="0":digits=""
		if digits.length()<str(upper).length():digits+=digit
	fresh=false
	_refresh()

func _refresh()->void:
	display.text=digits if digits!="" else "—"
	ok.disabled=digits=="" or int(digits)<lower or int(digits)>upper
	explain.text=("范围 %d 至 %d" if ok.disabled else "原值 "+str(original)+"    ·    %d 至 %d")%[lower,upper]
	explain.add_theme_color_override("font_color",Color("#a13c2d") if ok.disabled else UI.MUTED)

func _accept()->void:
	if not ok.disabled:result.call(int(digits))

func _input(event:InputEvent)->void:
	if not is_visible_in_tree() or not event is InputEventKey or not event.pressed:return
	if event.keycode==KEY_BACKSPACE:_digit("退格")
	elif event.keycode==KEY_DELETE:_digit("清空")
	elif event.keycode>=KEY_0 and event.keycode<=KEY_9:_digit(str(event.keycode-KEY_0))
	elif event.keycode>=KEY_KP_0 and event.keycode<=KEY_KP_9:_digit(str(event.keycode-KEY_KP_0))
	else:return
	get_viewport().set_input_as_handled()
