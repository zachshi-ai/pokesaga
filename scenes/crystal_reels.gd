extends ColorRect
signal finished(coins:int)
const REELS:=["025340253412534","032451324513245","032453245312453"]
const SYMBOLS:=["７","精灵球","樱桃","皮卡丘","杰尼龟","海星星"]
const PAY:=[300,50,6,8,10,15]
var stops: Array=[]
const UI:=preload("res://core/field_ui.gd")
const STRIPE:=Color("#f4ca78")
var locked:=0
var bet:=1
var elapsed:=0.0
var stop_button:Button
var art:Array=[]

func setup(size_bet:int,rng:RandomNumberGenerator):
	bet=size_bet
	color=Color("#203639")
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	UI.place(self,UI.label("转轮游戏",19,UI.CARD),15,6,120,32)
	UI.place(self,UI.label("已投 %d 枚 · %s"%[bet,["中线","三横线","五条线"][bet-1]],14,STRIPE),130,6,190,32)
	var settle:=UI.button("全部停下",handle_back)
	settle.name="Return"
	UI.place(self,settle,370,5,98,36)
	var icons:=preload("res://assets/emerald/fr_reel_icons.png")
	for i in [0,-1,4,2,-1,-1]:
		var region:=AtlasTexture.new()
		region.atlas=icons
		region.region=Rect2(0,maxi(i,0)*32,32,32)
		art.append(region)
	art[4]=UI.DexArt.texture(7,"",false)
	art[5]=UI.DexArt.texture(120,"",false)
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	UI.place(self,UI.label("三连奖励",14,STRIPE),330,48,125,23)
	for i in 6:
		UI.place(self,UI.label(SYMBOLS[i],14,UI.CARD),330,74+i*26,82,25)
		var won:=UI.label(str(PAY[i]),15,STRIPE)
		won.horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		UI.place(self,won,417,74+i*26,38,25)
	for i in 3:stops.append(rng.randi_range(0,14))
	stop_button=UI.button("",stop,true)
	stop_button.add_theme_font_size_override("font_size",18)
	UI.place(self,stop_button,11,254,458,54)
	redraw()

func _draw()->void:
	if stops.size()<3:return
	draw_style_box(UI.box(Color("#132829"),STRIPE),Rect2(12,48,294,190))
	for i in 3:
		for j in 3:
			var rect:=Rect2(20+94*i,54+j*59,90,56)
			var active:bool=j==1 or bet>1
			draw_style_box(UI.box(Color("#ffe098") if i<locked else (UI.CARD if active else Color("#afc5b5")),UI.INK,4),rect)
			var id:=symbol(i,j-1)
			var center:=rect.get_center()
			if id==1:
				draw_circle(center,19,UI.INK)
				draw_circle(center,16,Color("#dc5542"))
				draw_colored_polygon(PackedVector2Array([center+Vector2(-16,0),center+Vector2(-11,12),center+Vector2(0,16),center+Vector2(11,12),center+Vector2(16,0)]),UI.CARD)
				draw_line(center-Vector2(18,0),center+Vector2(18,0),UI.INK,4)
				draw_circle(center,8,UI.INK)
				draw_circle(center,5,UI.CARD)
			elif art[id]!=null:
				draw_texture_rect(art[id],Rect2(center-Vector2(24,24),Vector2(48,48)),false)
		draw_rect(Rect2(41+i*94,239,46,4),STRIPE if i<locked else Color("#58716c"))
	for row in ([1] if bet==1 else [0,1,2]):
		var pt:=Vector2(14,82+row*59)
		draw_colored_polygon(PackedVector2Array([pt+Vector2(-6,-7),pt+Vector2(-6,7),pt+Vector2(6,0)]),STRIPE)

func symbol(reel:int,delta:int)->int:
	return int(REELS[reel][posmod(int(stops[reel])+delta,15)])

func redraw():
	stop_button.text="停下第 %d 轮"%mini(3,locked+1)
	stop_button.disabled=locked>=3
	queue_redraw()

func handle_back()->void:
	while locked<3:stop()

func _process(delta:float):
	if locked>=3:return
	elapsed+=delta
	if elapsed<0.10:return
	var ticks:=int(elapsed/0.10)
	elapsed=fmod(elapsed,0.10)
	for i in range(locked,3):stops[i]=posmod(int(stops[i])+ticks,15)
	redraw()

func stop():
	if locked>=3:return
	locked+=1
	redraw()
	if locked<3:return
	var lines:=[[0,0,0]]
	if bet>=2:lines.append_array([[-1,-1,-1],[1,1,1]])
	if bet==3:lines.append_array([[-1,0,1],[1,0,-1]])
	var reward:=0
	for line in lines:
		var first:=symbol(0,line[0])
		if first==symbol(1,line[1]) and first==symbol(2,line[2]):reward=maxi(reward,PAY[first])
	finished.emit(reward)
