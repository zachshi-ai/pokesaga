extends RefCounted
## A mount belongs to the current footing. The saddle is read again
## after a load, a fall, or a warp, never carried to another region.
const STOCK := {
	111:preload("res://assets/party/111.png"),
	672:preload("res://assets/party/672.png"),
	473:preload("res://assets/party/473.png")
}
static var frames: Dictionary

static func at(map: Dictionary,pos: Vector2i) -> int:
	if not map.has("kalos_ride"):return 0
	var grid: Array=map.physics.saddle
	if pos.y<0 or pos.y>=grid.size() or pos.x<0 or pos.x>=grid[pos.y].size():return 0
	return int(map.kalos_ride) if int(grid[pos.y][pos.x]) else 0

static func pixels(t: Texture2D) -> Image:
	var image:=t.get_image()
	if image.is_compressed():image.decompress()
	image.convert(Image.FORMAT_RGBA8)
	return image

static func sheet(id: int,body: Texture2D) -> Texture2D:
	var key: String=str(id)+"/"+body.resource_path
	if frames.has(key):return frames[key]
	var rider:=pixels(body)
	var mount:=pixels(STOCK[id])
	mount=mount.get_region(mount.get_used_rect())
	var width:=32 if id!=672 else 26
	var h:=20 if id==111 else 23
	mount.resize(width,h,Image.INTERPOLATE_NEAREST)
	var sprite:=Image.create(32*9,40,false,Image.FORMAT_RGBA8)
	var saddle:=16 if id==111 else 15
	for i in 9:
		var f:=i if i<3 else (i-3)/2
		var x:=i*32
		var bob:=1 if i in [4,6,8] else 0
		# Shift opposite pairs of hooves on the two passing poses.
		sprite.blend_rect(mount,Rect2i(0,0,width,h-5),Vector2i(x+(32-width)/2,40-h-bob))
		for foot in 2:
			var raised:=int(i>2 and foot==bob)
			var range_x:=foot*width/2
			sprite.blend_rect(mount,Rect2i(range_x,h-5,width/2,5),Vector2i(x+(32-width)/2+range_x,35-raised))
		var top:=5-bob if id==111 else 3-bob
		var offset:=2 if id!=473 else -1
		sprite.blend_rect(rider,Rect2i(f*16,8,16,saddle+3),Vector2i(x+8+offset,top))
		# A strip of saddle leather stops the torso just above the flank.
		sprite.fill_rect(Rect2i(x+12+offset,top+saddle+2,9,2),Color("613f42"))
		sprite.fill_rect(Rect2i(x+14+offset,top+saddle+2,4,1),Color("dba25a"))
	frames[key]=ImageTexture.create_from_image(sprite)
	return frames[key]

static func smash(g,rock: Dictionary) -> bool:
	if not rock.get("kalos_charge",false) or at(g.world.map_data,g.world.player_pos) not in [111,473]:return false
	g.snd.play_sfx("hit")
	g.world.mark_taken(rock)
	g.save_data.flags=g.world.taken
	g._persist()
	g._show_toast("撞碎了拦路的岩石！")
	return true
