"""Drive the installed study APK on a disposable landscape Android emulator using adb.
The fixture temporarily adds sightings to an existing debug save. The original is
backed up in --output and restored when the run exits. Screenshots stay in --output.
"""
import argparse
import io
import json
import subprocess
import time
from pathlib import Path

from PIL import Image

PACKAGE = "com.stepx.pokesaga.study"
ACTIVITY = PACKAGE + "/com.godot.game.GodotAppLauncher"
ROOT = Path(__file__).resolve().parents[1]


def run(adb_path, serial, out):
    if not serial.startswith("emulator-"):
        raise ValueError("Select a disposable Android Emulator by serial")
    out.mkdir(parents=True, exist_ok=True)
    def adb(*args, input=None):
        return subprocess.run([adb_path, "-s", serial, *args], input=input, capture_output=True, check=True).stdout

    def capture():
        return Image.open(io.BytesIO(adb("exec-out","screencap","-p"))).convert("RGB")

    width, height = capture().size
    if width < height:
        raise ValueError("Open the game in landscape before running this test")
    scale = min(width / 480, height / 320)
    left = (width - 480 * scale) / 2
    top = (height - 320 * scale) / 2

    def pixel(x, y):
        return round(left + x * scale), round(top + y * scale)

    def tap(x,y):
        sx, sy = pixel(x, y)
        adb("shell","input","swipe",str(sx),str(sy),str(sx),str(sy),"92")
        time.sleep(.42)

    def wait_screen(name, ready):
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            frame = capture()
            if ready(frame):
                time.sleep(.65)
                return
            time.sleep(.25)
        frame.save(out / ("missing-" + name + ".png"))
        raise RuntimeError("Screen did not appear: " + name)

    def arrival():
        adb("shell","am","start","-W","-n",ACTIVITY)
        wait_screen("title", lambda im: im.getpixel(pixel(49, 219))[0] > 220 and
                    im.getpixel(pixel(49, 219))[2] < 175 and im.getpixel(pixel(425, 11))[2] > 105)

    def has_start_button(im):
        # Wait for the first rendered field. The title discards queued touches
        # while a large save is loading, so a fixed delay can miss START.
        icon = im.crop((*pixel(402, 9), *pixel(452, 33)))
        values = list(icon.getdata())
        return (sum(min(rgb) > 224 for rgb in values) > len(values) * .035 and
                sum(r < 70 and 42 < g < 99 and 38 < b < 96 for r,g,b in values) > len(values) * .55)

    def write_save(raw):
        adb("shell","am","force-stop",PACKAGE)
        adb("shell",f"run-as {PACKAGE} sh -c 'cat > files/save.json'",input=raw)

    atlas = json.loads((ROOT / "content/dex_art.json").read_text())
    def portrait(sid, key, shiny, filename):
        im = capture()
        im.save(out / (filename + ".png"))
        slot = atlas[str(sid)][key]
        page = Image.open(ROOT / ("assets/dex/%s_%d.png" % ("shiny" if shiny else "normal",slot//256))).convert("RGBA")
        x, y = slot%16*64, slot%256//16*64
        chip = page.crop((x,y,x+64,y+64))
        colors = {px[:3] for px in chip.getdata() if px[3] > 200}
        box = (*pixel(16, 72), *pixel(180, 225))
        shown = set(im.crop(box).getdata())
        matched = len(colors & shown) / len(colors)
        if matched < .76:
            raise AssertionError(f"{filename}: expected atlas colours {matched:.0%}")

    def lookup(query, first=False):
        if not first:
            tap(37,23)  # return to results
            tap(456,72)  # clear the previous query
        tap(280,72)
        adb("shell","input","text",query)
        adb("shell","input","keyevent","66")
        tap(70,133)

    raw = adb("exec-out","run-as",PACKAGE,"cat","files/save.json")
    (out / "save-before-test.json").write_bytes(raw)
    save = json.loads(raw)
    seen = save.setdefault("dex",{}).setdefault("seen",[])
    seen.extend([990,666,869,201,493,1017])
    samples = save.setdefault("dex_variants", {})
    cake = "ALCREMIE_MATCHA_CREAM_RIBBON"
    for sid, form, shine in [(990,"","none"),(666,"VIVILLON_ICY_SNOW","none"),(666,"SPEWPA_POLAR","none"),
                             (493,"ARCEUS_FIRE","none"),(201,"UNOWN_F","none"),(869,"","none"),
                             (869,cake,"none"),(869,cake,"star"),(869,cake,"square")]:
        samples[f"{sid}|{form}|{shine}|"] = 1
    try:
        write_save(json.dumps(save,ensure_ascii=False).encode())
        arrival()
        tap(102,219)  # Continue from the title into the prepared save.
        wait_screen("field", has_start_button)
        tap(435,22)  # Open the field START menu.
        tap(393,72)  # Select Pokédex, its first row.
        lookup("990",True)
        portrait(990,"",False,"01-paradox-990-under-0232")
        lookup("vivillon-icy-snow")
        portrait(666,"VIVILLON_ICY_SNOW",False,"02-vivillon-icy-snow")
        lookup("vivillon-polar")
        portrait(666,"SPEWPA_POLAR",False,"03-vivillon-polar")
        lookup("arceus-fire")
        portrait(493,"ARCEUS_FIRE",False,"04-arceus-fire")
        lookup("unown-f")
        portrait(201,"UNOWN_F",False,"05-unown-F")
        lookup("869")
        portrait(869,"ALCREMIE_VANILLA_CREAM_STRAWBERRY",False,"06-alcremie-vanilla")
        lookup("alcremie-matcha-cream-ribbon-sweet")
        portrait(869,"ALCREMIE_MATCHA_CREAM_RIBBON",False,"07-alcremie-matcha-ribbon")
        tap(320,150)
        tap(350,75)
        portrait(869,"ALCREMIE_MATCHA_CREAM_RIBBON",True,"08-alcremie-star")
        tap(320,150)
        tap(110,218)
        portrait(869,"ALCREMIE_MATCHA_CREAM_RIBBON",True,"09-alcremie-square")
    finally:
        write_save(raw)
        if adb("exec-out","run-as",PACKAGE,"cat","files/save.json") != raw:
            raise RuntimeError("Failed to restore the test slot")
        arrival()
    print("ANDROID DEX PASS: 9 screenshots; original QA save restored")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--adb",default="adb")
    cli.add_argument("--serial",required=True)
    cli.add_argument("--output",type=Path,required=True)
    opt = cli.parse_args()
    run(opt.adb,opt.serial,opt.output)
