"""Player actions in the Magma Hideout. Each boulder must be pushed before walking."""
from hoenn_field_route import cavern_plan, machine


def prepare(player, event):
    # Native collision starts with each Elite Four door closed. Mirror only the
    # metatiles the preceding victory actually opened before planning the walk.
    for field in player.routes.fields.values():
        door=field.data.get("mechanisms",{}).get("league_exit")
        if door and door["flag"] in player.state["flags"]:
            for x,y,_,_,blocked in door["open"]:
                field.grid["collision"][y*field.w+x]=blocked
    player.routes.edges.cache_clear()
    # The space centre partner battle uses the first three slots. Visit
    # the local nurse after the gym or grunts if that group is exhausted.
    if event["id"] in ("h_space_stairs", "h_space") and any(
            m[3] * 2 < m[4] for m in player.state["party"][:3]):
        center = "em_mossdeep_city_pokemon_center_1f"
        nurse = next(n for n in player.routes.fields[center].data["npcs"] if n.get("heal") or n["name"] == "护士")
        player.use_at(center, nurse["at"])
        assert all(m[3] == m[4] for m in player.state["party"]), ("Mossdeep clinic", player.pos)
    if event["id"] != "h_magma_tabitha":
        return
    machine(player,70)
    first="em_magma_hideout_1f"
    player.enter(first)
    field=player.routes.fields[first]
    goal=(25,34)
    path=cavern_plan(field,player.pos[1:],goal,player.routes.occupied.get(first,()))
    for kind,key,cell in path:
        if kind=="push":
            player.do("face",dir=key)
        player.do("walk",legs=[[key,(first,*cell)]])
        assert player.pos==(first,*cell),("Magma Hideout",kind,key,cell,player.pos,player.state["dialog"])
    door=field.doors[goal]["to"]
    player.do("walk",legs=[["d",(door["map"],*door["at"])]])
    assert player.pos[0]==door["map"],("Magma Hideout stairs",player.pos)
