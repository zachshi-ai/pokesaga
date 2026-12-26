extends Node2D
## Energy receiver. Its five-cell base is the same obstruction before
## and after the encounter. Only the chamber inside it powers down.
var world
var powered:=false
var blue:=false
var phase:=-1
var seconds:=0.

func _ready()->void:
	texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	_process(0.)

func _process(delta:float)->void:
	if not is_instance_valid(world):return
	var live:bool=not world.taken.get("k_legend",false)
	var is_x:bool=world.taken.get("k_version","x")=="x"
	seconds=fposmod(seconds+delta,3.)
	var frame:=floori(seconds*8) if live else 0
	if powered==live and blue==is_x and phase==frame:return
	powered=live
	blue=is_x
	phase=frame
	queue_redraw()

func band(l:int,t:int,r:int,b:int,tint:String)->void:
	draw_rect(Rect2(l,t,r-l+1,b-t+1),Color(tint))

func arc_band(y:int,width:int,height:int,tint:String)->void:
	for i in range(-height,height+1):
		var dx:=roundi(width*sqrt(maxf(0.,1.-pow(float(i)/height,2))))
		band(-dx,y+i,dx,y+i,tint)

func _draw()->void:
	var ink:="29253a"
	var cold:="6a6179"
	var hot:=("5fe4ed" if blue else "ff6646") if powered else "615973"
	var deep:=("216697" if blue else "933856") if powered else "49405c"
	var white:=("c8fffe" if blue else "fff181") if powered else "837e93"
	arc_band(-6,41,7,ink)
	for s in [-1,1]:
		var x:int=32*s
		band(x-6,-57,x+6,-8,ink)
		band(x-4,-54,x+4,-9,cold)
		band(x-2,-53,x+2,-13,deep)
		band(x,-51,x+1,-13,hot)
		for h in [-48,-37,-26,-15]:
			band(x-6,h-2,x+6,h+2,ink)
			band(x-4,h-1,x+4,h,cold)
		band(x-5,-59,x+5,-53,ink)
		band(x-3,-57,x+3,-55,white)
	band(-28,-75,28,-12,ink)
	band(-25,-70,25,-16,cold)
	band(-22,-67,22,-19,"332b46")
	band(-20,-66,20,-21,deep)
	band(-17,-66,17,-21,"332e51")
	if powered:
		for i in range(8):
			var y:=-24-posmod(phase*2+3*i,40)
			var x:=-15+posmod(17*i,31)
			band(x,y,x+1,y+2,hot)
		var lift:=roundi(sin(phase*PI/12.)*3.)
		for b in range(-15,16):
			var w:=roundi((15-abs(b))*.78)
			var h:=-44+b+lift
			band(-w,h,w,h,hot)
			band(-w,h,-w/2,h,white)
			band(w/3,h,w-1,h,deep)
		band(-1,-49+lift,2,-40+lift,white)
	for x in [-21,-16,16,20]:
		band(x,-65,x+1,-22,hot if absi(x)==16 else white)
	for y in [-73,-19]:
		arc_band(y+4,30,7,ink)
		arc_band(y,30,7,"847789")
		arc_band(y-2,28,5,"ab9da2")
		arc_band(y-4,23,4,cold)
		for i in range(-2,3):
			band(i*11-3,y+2,i*11+3,y+6,ink)
			band(i*11-2,y+3,i*11+2,y+4,white if phase%5==i+2 else hot)
	arc_band(-78,15,4,ink)
	arc_band(-79,11,2,hot)
	band(-12,-13,12,-3,ink)
	band(-10,-11,10,-6,cold)
	for x in [-7,0,7]:band(x-2,-10,x+2,-8,hot)
