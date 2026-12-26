#!/usr/bin/env python3
"""Walk all eight regions in one save, depositing the party at new regional starts.

Each controller receives only the previous game's unedited JSON. Use --output
for an isolated run directory. After a failed leg, --continue-run validates
the earlier checkpoints and restarts from the last successful crossing.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# Leg, test controller, arguments, last story flag, chapter receiving the party.
STAGES = (
    ("kanto", "kanto_journey", "", "sevii_network_online", ""),
    ("johto", "johto_journey", "--legacy @", "j2_red_defeated", "johto"),
    ("hoenn", "hoenn_journey", "--resume @ --transfer boxed", "h_champion", "hoenn"),
    ("sinnoh", "sinnoh_journey", "--resume @ --transfer boxed", "s_champion", "sinnoh"),
    ("unova", "unova_journey", "--legacy @ --entry-transfer boxed --verify-memory --with-alder --transfer carried", "u2_champion", "unova"),
    ("kalos", "kalos_journey", "--legacy @ --version x --transfer boxed --opowers", "k_parade", "kalos"),
    ("alola", "alola_journey", "--legacy @ --version ultra_moon --transfer boxed --legends --title-defense --return-gift", "a_credits", "alola"),
    ("galar", "galar_journey", "--resume @ --version sword --transfer boxed --starter 炎兔儿 --route-trainers", "g_badge_1", "galar"),
    ("wyndon", "galar_continuation", "--resume @ --version sword --route-trainers", "g_hop_final", ""),
    ("armor", "galar_expansion_journey", "--resume @ --region armor --stop-at dlc_mustard --tower dark", "dlc_mustard", ""),
    ("crown", "galar_expansion_journey", "--resume @ --region crown --stop-at dlc_beast --giant dragon --forks RLR", "dlc_beast", ""),
    ("star", "galar_expansion_journey", "--resume @ --region star --stop-at dlc_star_wins", "dlc_star_wins", ""),
)


def pc(data):
    return [m for b in data.get("boxes", []) for m in b["mons"] if m]


def party(data):
    return [m for m in data.get("party", []) if m]


def verify(index, old, now):
    label, _, _, _, chapter = STAGES[index]
    for _, _, _, flag, _ in STAGES[:index+1]:
        assert now["flags"].get(flag), (label, "lost story milestone", flag)
    assert now["origin"] == "kanto" and now["chapters"]["kanto"] == "origin"
    assert 0 < len(party(now)) <= 12
    if chapter:
        assert now["chapters"][chapter] == "boxed"
        # Compare the full individual records, including held items, PP and forms.
        # Some PCs contain holes. Match by content, preserving duplicate counts.
        remaining = pc(now)
        for partner in pc(old) + party(old):
            assert partner in remaining, (label, "lost or changed stored partner", partner.get("name"))
            remaining.remove(partner)
    for region, mode in old.get("chapters", {}).items():
        assert now["chapters"].get(region) == mode, (label, "chapter", region)
    for region, records in old.get("hall_of_fame", {}).items():
        assert now["hall_of_fame"].get(region) == records, (label, "Hall of Fame", region)
    for region, badges in old.get("regional_badges", {}).items():
        assert set(badges) <= set(now["regional_badges"].get(region, [])), (label, "badges", region)
    for field in ("seen", "caught"):
        assert set(old.get("dex", {}).get(field, [])) <= set(now["dex"][field]), (label, field)
    assert old.get("dex_variants", {}).keys() <= now.get("dex_variants", {}).keys(), (label, "variant")
    print(label, "PASS", now["map"], "party", len(party(now)), "boxed", len(pc(now)),
          "caught", len(now["dex"]["caught"]), "records", len(now["dex_variants"]), flush=True)


def play(args, folder):
    source = ["--godot", args.godot]
    if args.pack:
        source.extend(["--pack", str(args.pack.resolve())])
    prev = None
    old = {}
    reuse = args.continue_run
    for index, (label, script, options, flag, chapter) in enumerate(STAGES):
        result = folder / (label + ".json")
        if reuse and result.exists():
            now = json.loads(result.read_bytes())
            verify(index, old, now)
        else:
            reuse = False
            if result.exists():
                raise FileExistsError(result)
            workspace = folder / (label + "-stages")
            workspace.mkdir(exist_ok=True)
            env = dict(os.environ, POKESAGA_CHECKPOINT_DIR=str(workspace))
            if label == "johto":
                env["POKESAGA_JOURNEY_CHECKPOINT"] = str(workspace / "latest.json")
            scratch = workspace / "result.json"
            cmd = [sys.executable, "-u", str(ROOT / "tools" / ("test_" + script + ".py")),
                   *source, *(str(prev) if item == "@" else item for item in options.split()),
                   "--result-save", str(scratch)]
            if index >= 4:
                cmd += ["--checkpoints", str(workspace)]
            log = folder / (label + ".log")
            print("PLAY", label, str(log), flush=True)
            with log.open("wb") as dest:
                status = subprocess.call(cmd, cwd=ROOT, env=env, stdout=dest, stderr=subprocess.STDOUT)
            output = log.read_text(encoding="utf-8", errors="replace")
            if status or any(line.startswith(("SCRIPT ERROR:", "ERROR:")) for line in output.splitlines()):
                raise RuntimeError(f"{label} failed. See {log}\n{output[-1200:]}")
            now = json.loads(scratch.read_bytes())
            verify(index, old, now)
            scratch.replace(result)
        prev, old = result, now
    assert len(old["chapters"]) >= 8 and old["regional_badges"]["galar"]
    print("SHARED SAVE JOURNEY PASS", {k: len(v) for k,v in old["regional_badges"].items() if v})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--pack", type=Path, help="Godot game resources extracted from a study APK")
    parser.add_argument("--output", type=Path, required=True, help="new directory for test saves and logs")
    parser.add_argument("--continue-run", action="store_true", help="resume from verified checkpoints of the same build")
    args = parser.parse_args()
    if not __debug__:
        parser.error("run without -O so save validation is enabled")
    folder = args.output.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if not args.continue_run and any(folder.iterdir()):
        parser.error("choose an empty directory for a new run")
    play(args, folder)


if __name__ == "__main__":
    main()
