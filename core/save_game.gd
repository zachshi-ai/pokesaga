extends RefCounted
## 存档：单档跨地区。一个文件装下位置、队伍、图鉴标记、各地区进度。
## 用 JSON 起步，字段稳定后可以换成二进制，但结构不变。

const PATH := "user://save.json"
const VERSION := 3
const Journey := preload("res://core/region_journey.gd")
static var slot := PATH

static func use_test_slot() -> void:
	slot = "user://selftest-%s-%s.json" % [OS.get_process_id(), Time.get_ticks_usec()]

static func clear_test_slot() -> void:
	if slot != PATH:
		for suffix in ["", ".previous", ".tmp", ".previous.tmp", ".unreadable", ".unreadable.tmp", ".controls"]:
			if FileAccess.file_exists(slot + suffix):
				DirAccess.remove_absolute(ProjectSettings.globalize_path(slot + suffix))
	slot = PATH


static func empty() -> Dictionary:
	return {
		"version": VERSION,
		# 新档落在关都·真新镇的出生点（和 content/regions/kanto/region.json 的 start 一致）。
		"region": "kanto",
		"map": "pallet_town_players_house_2f",
		"pos": [3, 6],
		"party": [],
		"money": 3000,
		"badges": [],
		"defeated": {},
		"flags": {},
		"dex_seen": [],
		"dex_caught": [],
		"dex_variants": {},
		"play_time": 0.0,
	}

static func save(data: Dictionary, keep_previous:=false) -> bool:
	data["version"] = VERSION
	var temp_path := slot + ".tmp"
	var file := FileAccess.open(temp_path, FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify(data, "\t"))
	file.flush()
	var error := file.get_error()
	file.close()
	if error != OK:
		return false
	if keep_previous and not _backup():return false
	return DirAccess.rename_absolute(ProjectSettings.globalize_path(temp_path), ProjectSettings.globalize_path(slot)) == OK

## The byte-for-byte copy is made before replacing the single active
## save. A broken current file cannot displace a readable previous one.
static func _backup() -> bool:
	if FileAccess.file_exists(slot):
		var path := ProjectSettings.globalize_path(slot)
		var backup:=path+(".unreadable" if existing().is_empty() and not previous().is_empty() else ".previous")
		if DirAccess.copy_absolute(path, backup + ".tmp") != OK:return false
		if DirAccess.rename_absolute(backup+".tmp",backup)!=OK:return false
	return true

static func new_game() -> bool:
	var fresh := empty()
	fresh["origin"] = "kanto"
	Journey.migrate(fresh)
	return save(fresh,true)

## Used by the title screen. An invalid save stays on disk until the player confirms replacement.
static func existing() -> Dictionary:
	return read_slot(slot)

static func previous()->Dictionary:
	return read_slot(slot+".previous")

static func read_slot(path:String)->Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {}
	var parsed = JSON.parse_string(f.get_as_text())
	f.close()
	if not parsed is Dictionary or not parsed.get("region") is String or not parsed.get("map") is String:
		return {}
	var base := empty()
	base.merge(parsed, true)
	if not parsed.has("pos"):
		base["pos"] = []
	return base

static func load_game() -> Dictionary:
	var data := existing()
	return empty() if data.is_empty() else data
