extends RefCounted
## The portable file carries the one shared journey, including local
## photographs. Never include device-specific controls or an old backup.
const Save:=preload("res://core/save_game.gd")
const Party:=preload("res://core/party.gd")
const Album:=preload("res://core/field_album.gd")
const LIMIT:=32*1024*1024
const FORMAT:="PokeSaga/1"

static func problem(why:String)->Dictionary:
	return {"error":why}

static func whole(value,low:int,high:int)->bool:
	return (value is float or value is int) and value>=low and value<=high and value==int(value)

static func members(mons,capacity:int,depth:=0)->bool:
	if depth>3:return false
	if not mons is Array or mons.size()>capacity:return false
	for m in mons:
		if m==null or (m is Dictionary and m.is_empty()):continue
		if not m is Dictionary or not whole(m.get("species_id"),1,1025) or not Data.species.has(int(m.species_id)):return false
		if not whole(m.get("level",1),1,100) or not m.get("form","") is String:return false
		if m.has("fused_part") and not (m.fused_part==null or (m.fused_part is Dictionary and members([m.fused_part],1,depth+1))):return false
		var moves=m.get("moves",[])
		if not moves is Array or moves.size()>4:return false
		for id in moves:
			if not whole(id,1,10000) or not Data.moves.has(int(id)):return false
		if not m.get("pp",[]) is Array:return false
		for v in m.get("pp",[]):
			if not whole(v,0,9999):return false
		for key in ["stats","ivs","evs"]:
			if m.has(key) and not m[key] is Dictionary:return false
	return true

static func check(data)->String:
	if not data is Dictionary or not whole(data.get("version"),1,Save.VERSION):return "这个存档版本无法读取。"
	if not (data.get("play_time",0.) is float or data.get("play_time",0.) is int):return "旅程时间不完整。"
	if not whole(data.get("saved_at",0),0,32503680000):return "存档时间不正确。"
	for key in ["region","map"]:
		var name=data.get(key)
		if not name is String or not name.is_valid_filename() or name.length()>160 or ".." in name:return "存档缺少地图。"
	if not FileAccess.file_exists("res://content/regions/"+data.region+"/region.json"):return "此地区尚未开放。"
	if not data.get("pos") is Array or data.pos.size()!=2 or not data.pos.all(func(v):return whole(v,0,8192)):
		return "存档的落脚点不完整。"
	for key in ["flags","chapters","regional_badges","defeated","dex","dex_variants","species_override"]:
		if not data.get(key,{}) is Dictionary:return "旅程记录不完整。"
	for group in ["seen","caught"]:
		for entries in [data.get("dex",{}).get(group,[]),data.get("dex_"+group,[])]:
			if not entries is Array or not entries.all(func(n):return whole(n,1,1025)):return "图鉴记录不完整。"
	for v in data.get("dex_variants",{}).values():
		if not whole(v,0,2):return "图鉴记录不完整。"
	for badges in data.get("regional_badges",{}).values():
		if not badges is Array:return "徽章记录不完整。"
	for key in ["badges","dex_seen","dex_caught","boxes","bag","alola_photos"]:
		if not data.get(key,[]) is Array:return "背包或收藏记录不完整。"
	if not members(data.get("party"),Party.MAX_SIZE):return "队伍资料不完整。"
	if not members(data.get("box",[]),Party.BOX_COUNT*Party.BOX_SIZE):return "盒子资料不完整。"
	if data.get("boxes",[]).size()>Party.BOX_COUNT:return "盒子数量超过容量。"
	for box in data.get("boxes",[]):
		if not box is Dictionary or not members(box.get("mons",[]),Party.BOX_SIZE):return "盒子资料不完整。"
	for item in data.get("bag",[]):
		if not item is Dictionary or not item.get("name") is String or not whole(item.get("count",1),0,2147483647):return "背包数据不完整。"
	for row in data.get("alola_photos",[]):
		if not row is Dictionary or not Album.safe_name(str(row.get("file",""))) or not row.get("name") is String or not row.get("bg") is String:return "相册索引不完整。"
	var era:String=Data.unova_era
	if data.region=="unova":Data.set_unova_era(preload("res://core/unova_field.gd").era(data.get("flags",{})))
	var current:Dictionary=Data.load_map(data.region,data.map)
	if data.region=="unova":Data.set_unova_era(era)
	if current.is_empty():return "当前版本没有这张地图。"
	return ""

static func pack(data:Dictionary)->Dictionary:
	var why:=check(data)
	if not why.is_empty():return problem(why)
	var files:Array=[]
	var missing:=0
	var bytes_count:=0
	for row in data.get("alola_photos",[]):
		var bytes:=Album.read(str(row.file))
		if not Album.picture(bytes):
			missing+=1
			files.append("")
			continue
		bytes_count+=bytes.size()
		if bytes_count*4/3>LIMIT:return problem("相册过大，无法导出为单个文件。")
		files.append(Marshalls.raw_to_base64(bytes))
	var body:=JSON.stringify({"journey":data,"photos":files})
	var payload:=JSON.stringify({"format":FORMAT,"body":body,"check":body.sha256_text()}).to_utf8_buffer()
	if payload.size()>LIMIT:return problem("存档超过 32 MB，无法导出为单个文件。")
	return {"bytes":payload,"missing":missing}

static func unpack(bytes:PackedByteArray)->Dictionary:
	if bytes.size()>LIMIT:return problem("请选择不超过 32 MB 的存档。")
	var parser:=JSON.new()
	if parser.parse(bytes.get_string_from_utf8())!=OK:return problem("文件损坏或格式不正确，请重新选择。")
	var wrapper=parser.data
	if not wrapper is Dictionary or wrapper.get("format")!=FORMAT or not wrapper.get("body") is String:
		return problem("请选择从游戏标题页导出的 PokeSaga 文件。")
	if wrapper.body.sha256_text()!=wrapper.get("check"):return problem("存档文件不完整，请重新导出。")
	if parser.parse(wrapper.body)!=OK:return problem("存档内容不完整。")
	var copy=parser.data
	if not copy is Dictionary:return problem("存档内容不完整。")
	var why:=check(copy.get("journey"))
	if not why.is_empty():return problem(why)
	if not copy.get("photos") is Array or copy.photos.size()!=copy.journey.get("alola_photos",[]).size():return problem("相册和照片数量不符。")
	var missing:=0
	for i in copy.photos.size():
		var encoded=copy.photos[i]
		if not encoded is String or encoded.length()>4*Album.MAX_BYTES/3+4:return problem("相册中的图片过大。")
		if encoded=="":
			missing+=1
			copy.photos[i]=PackedByteArray()
			continue
		var bytes_in:=Marshalls.base64_to_raw(encoded)
		if not Album.picture(bytes_in):return problem("照片受损，请重新导出。")
		copy.photos[i]=bytes_in
	copy.missing=missing
	return copy

static func read_file(path:String)->Dictionary:
	var file:=FileAccess.open(path,FileAccess.READ)
	if not file:return problem("无法打开所选文件。")
	var length:=file.get_length()
	if length>LIMIT:return problem("请选择不超过 32 MB 的存档。")
	if length<=0:return problem("所选文件是空的。")
	var bytes:=file.get_buffer(length)
	file.close()
	if bytes.size()!=length:return problem("文件没有读完，请重新选择。")
	return unpack(bytes)

static func write_file(path:String,bytes:PackedByteArray)->bool:
	var file:=FileAccess.open(path,FileAccess.WRITE)
	if not file:return false
	var written:=file.store_buffer(bytes)
	file.flush()
	var ok:=written and file.get_error()==OK and file.get_position()==bytes.size()
	file.close()
	return ok

static func install(copy:Dictionary)->bool:
	if copy.has("error") or not copy.has("journey"):return false
	var data:Dictionary=copy.journey.duplicate(true)
	if not check(data).is_empty():return false
	var added:Array[String]=[]
	var ok:=true
	if copy.has("photos") and not copy.photos.is_empty():
		if DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(Album.FOLDER))!=OK:return false
		var stamp:="%d-%d"%[int(Time.get_unix_time_from_system()),Time.get_ticks_usec()]
		for i in copy.photos.size():
			var pic:PackedByteArray=copy.photos[i]
			# Imported metadata cannot select or overwrite a local photograph.
			var key:="photo-copy-%s-%d.png"%[stamp,i]
			var path:=Album.FOLDER+key
			if FileAccess.file_exists(path):
				ok=false
				break
			data.alola_photos[i].file=key
			if pic.is_empty():continue
			added.append(path)
			if not write_file(path,pic):
				ok=false
				break
	if ok and Save.save(data,true):return true
	for path in added:
		if FileAccess.file_exists(path):DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	return false
