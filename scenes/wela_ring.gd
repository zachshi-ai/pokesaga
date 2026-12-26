extends Control
## Two views of the actual summit. Both keep the same beat so the
## changed pose is visible at any point in the cycle, with no timer.
const Cast=preload("res://core/alola_cast.gd")
const UI=preload("res://core/field_ui.gd")
const Ground=preload("res://assets/alola/maps/wela_den.png")
const FIRE=Color("#fcbb64")
const CREAM=Color("#fff1d1")
const GROUND=Rect2(45*16+8-184,39*16+8-106,368,212)

var figures:Array[Sprite2D]=[]
var poses:Array=[]
var rhythm:=0.
var beat:=-1

static func layout(page:Control,head:Label,vp:Vector2,n:int,choices:Array,choose:Callable,ultra:bool)->void:
	page.get_child(0).color=Color("#302332")
	head.add_theme_color_override("font_color",CREAM)
	head.add_theme_font_size_override("font_size",17)
	head.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	var w:=floorf((vp.x-42)/2)
	var h:=minf(150,vp.y-168)
	for j in 2:
		var stand=load("res://scenes/wela_ring.gd").new()
		stand.name="Wela"+str(j)
		UI.place(page,stand,16+j*(w+10),50,w,h)
		stand.lineup(n,j,ultra)
	var span:=floorf((vp.x-48)/3)
	for j in 3:
		var button:=UI.button(choices[j],choose.bind(j))
		button.add_theme_font_size_override("font_size",16)
		button.add_theme_stylebox_override("normal",UI.box(CREAM,FIRE,5))
		UI.place(page,button,16+j*(span+8),60+h,span,48)
	var suffix:=UI.label("第 %d 场  /  3     维拉火山公园"%[n+1],13,FIRE)
	UI.place(page,suffix,22,vp.y-44,vp.x-129,32)

func add_dancer(who:String,place:Vector2,face:String,hot:=false)->void:
	var s:=Sprite2D.new()
	s.scale=Vector2.ONE*(2.15 if hot else 1.75)
	s.centered=true
	s.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(s)
	figures.append(s)
	poses.append([who,place,face,hot])

func lineup(n:int,j:int,ultra:bool)->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter=MOUSE_FILTER_IGNORE
	var ribbon:=UI.label("起舞" if not j else "变阵",14,FIRE)
	ribbon.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	UI.place(self,ribbon,0,0,size.x,25)
	if n==2:
		var rear:="嘎啦嘎啦" if ultra else "焰后蜥"
		add_dancer(rear,Vector2(size.x/2,29+(size.y-28)*.45),"down",j==1)
	for k in 3:
		var who:="嘎啦嘎啦"
		var face:="down"
		if j and n==0 and k==1:face="right"
		if j and n==1 and k==2:who="登山男大卫"
		add_dancer(who,Vector2(size.x*(k+.85)/3.7,size.y-18),face)
	_process(0.)

func _process(dt:float)->void:
	rhythm=fmod(rhythm+dt,1.6)
	var frame:=int(rhythm*10)
	if frame==beat:return
	beat=frame
	for j in figures.size():
		var row:Array=poses[j]
		var sprite:=figures[j]
		var hot:bool=row[3]
		var step:=beat%8
		Cast.draw(sprite,row[0],row[2],[0,1,1,0,0,2,2,0][step])
		# The island monster atlas shares its front frame in several
		# direction slots. The reversal has to change the visible silhouette.
		sprite.flip_h=row[2]=="right"
		var hop:=int([0,2,4,2,0,2,4,2][step])
		sprite.position=Vector2(row[1]).round()-Vector2(0,28+(hop*4 if hot else hop))
		if sprite.flip_h:sprite.position.y-=10
	queue_redraw()

func _draw()->void:
	var stage:=Rect2(0,27,size.x,size.y-27)
	draw_texture_rect_region(Ground,stage,GROUND)
	draw_rect(stage,Color("#503039",.15))
	draw_rect(stage,Color("#da804c"),false,2.)
	for j in figures.size():
		var pt:Vector2=poses[j][1]
		draw_set_transform(pt,0,Vector2(1.,.28))
		draw_circle(Vector2.ZERO,19.,Color("#351427",.42))
		if poses[j][3]:
			draw_arc(Vector2.ZERO,23+beat%4,0,TAU,32,FIRE,3.)
		draw_set_transform(Vector2.ZERO)
		if poses[j][3]:
			for side in [-1,1]:
				var u:=figures[j].position+Vector2(29*side,-3)
				for k in 3:
					draw_line(u+Vector2(0,k*6),u+Vector2(7*side,k*8-5),FIRE,2.)
