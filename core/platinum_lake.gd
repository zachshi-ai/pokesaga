extends RefCounted
## Four reaches of equal size, ordered by row. Cast at the facing tile,
## including while surfing. Determine today's schools independently of
## the combat RNG so reopening a save cannot reroll the fishing spots.
const LAKE:="sinnoh_mt_coronet_b1f"
const REACH:=132
static var clock:Callable

static func waters(map:Dictionary)->Array[Vector2i]:
	var spots:Array[Vector2i]=[]
	if map.get("id","")!=LAKE:return spots
	var grid:Array=map.physics.water
	for y in grid.size():
		for x in grid[y].size():
			if grid[y][x]:spots.append(Vector2i(x,y))
	return spots

static func schools(map:Dictionary,id:int,day:String)->Array[Vector2i]:
	var cells:=waters(map)
	var hot:Array[Vector2i]=[]
	if cells.size()!=4*REACH:return hot
	var daily:=RandomNumberGenerator.new()
	daily.seed=("%d|%s|lake"%[id,day]).hash()
	for n in 4:hot.append(cells[REACH*n+daily.randi_range(0,REACH-1)])
	return hot

static func species(g,at:Vector2i,ordinary:int)->int:
	if g.world.map_data.get("id","")!=LAKE:return ordinary
	var id:=preload("res://core/crystal_wild_events.gd").trainer(g)
	var date:String=clock.call() if clock.is_valid() else Time.get_date_string_from_system()
	if at in schools(g.world.map_data,id,date) and g.rng.randf()<0.5:return 349
	return ordinary
