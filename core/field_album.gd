extends RefCounted
## The album is the only part of a journey stored outside the save JSON.
## Never follow an arbitrary path from a photo record or a portable file.
const FOLDER:="user://alola-album/"
const SIZE:=Vector2i(320,184)
const MAX_BYTES:=300000

static func safe_name(key:String)->bool:
	return key.length()<=96 and key.begins_with("photo-") and key.ends_with(".png") and key.trim_suffix(".png").replace("-","_").is_valid_ascii_identifier()

static func read(key:String)->PackedByteArray:
	if not safe_name(key) or not FileAccess.file_exists(FOLDER+key):return PackedByteArray()
	var fd:=FileAccess.open(FOLDER+key,FileAccess.READ)
	if fd==null or fd.get_length()>MAX_BYTES:return PackedByteArray()
	return fd.get_buffer(fd.get_length())

static func picture(bytes:PackedByteArray)->Image:
	if bytes.size()<33 or bytes.size()>MAX_BYTES:return null
	if bytes.slice(0,8)!=PackedByteArray([137,80,78,71,13,10,26,10]):return null
	if bytes.slice(12,24)!=PackedByteArray([73,72,68,82,0,0,1,64,0,0,0,184]):return null
	var img:=Image.new()
	if img.load_png_from_buffer(bytes)!=OK or img.get_size()!=SIZE:return null
	return img
