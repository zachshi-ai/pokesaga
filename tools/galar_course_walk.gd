extends "res://tools/test_world_walks.gd"
class GymVisit extends Node:
	var world
	var run_held := false
	var held_dir := ""
	var panel_open := 0
	func _flags() -> Dictionary:return world.taken
	func _persist() -> void:pass
	func _show_toast(_s: String) -> void:pass

var gym:GymVisit

func ride_cups(map: Dictionary) -> bool:
	world.taken.erase("g_gym_4_field")
	for i in map.galar_facility.cups.size():
		var seat:Dictionary=map.galar_facility.cups[i]
		var at:=vec(seat.at)
		if not walk(at+Vector2i.LEFT):return false
		for j in int(seat.goal):
			preload("res://core/galar_league_gyms.gd").cup(gym,map.galar_facility,i)
		if not walk(at+Vector2i.DOWN):return false
		preload("res://core/galar_league_gyms.gd").cup(gym,map.galar_facility,i)
		while gym.panel_open:await process_frame
		if world.player_pos!=vec(seat.landing):return false
	return true
