extends Node2D
## A road above two lower paths. None of the traffic belongs to the
## movement grid. The selected vault opens before the hero goes under it.
const ROOT:="res://assets/street_layers/architecture/town_"
var host
var portals:Array
var sliding:Array=[]
var ink:ShaderMaterial
var open:=0.0
var left:=0.0
var right:=0.0
var elapsed:=0.0

func panel(key:String)->Sprite2D:
	var sprite:=Sprite2D.new()
	sprite.texture=load(ROOT+key+".png")
	sprite.centered=false
	sprite.material=ink
	add_child(sprite)
	return sprite

func setup(w,config:Dictionary)->void:
	host=w
	portals=config.passages
	position=Vector2(0,int(config.top)*16)
	z_index=995
	ink=ShaderMaterial.new()
	ink.shader=preload("res://core/field_viaduct.gdshader")
	panel("throughway")
	for spec in [["coach",102,58,18],["taxi",372,58,18],["saloon",639,78,43],["haul",889,78,43],
			["taxi",805,-62,84],["saloon",514,-62,84],["haul",254,-86,107],["coach",50,-86,107]]:
		var vehicle:=panel(spec[0])
		vehicle.flip_h=spec[2]<0
		vehicle.position.y=spec[3]
		sliding.append([vehicle,float(spec[1]),float(spec[2])])
	_process(0.)

func _process(delta:float)->void:
	if not is_instance_valid(host):return
	var foot:Vector2=host.render_pos*16.0+Vector2(8,12)
	var depth:=foot.y-position.y
	# The renderer culls the nine panels against the actual viewport.
	# A distant player needn't hide an entire viaduct from a wider view.
	elapsed=fmod(elapsed+delta,1120.)
	for row in sliding:row[0].position.x=roundf(fposmod(row[1]+elapsed*row[2],1120.)-60.)
	var opacity:=0.0
	for span in portals:
		var a:=float(span[0])*16.
		var b:=float(span[1]+1)*16.
		if foot.x<a or foot.x>=b:continue
		left=a-4.
		right=b+4.
		opacity=smoothstep(-30.,3.,depth)*(1.0-smoothstep(168.,202.,depth))
		break
	open=opacity
	ink.set_shader_parameter("opening",Vector2(left,right)+Vector2.ONE*global_position.x)
	ink.set_shader_parameter("entering",open)
