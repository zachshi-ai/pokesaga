#!/usr/bin/env python3
"""Package the Web Study client for a local preview or authenticated delivery.

Godot 4.7.2 web_nothreads_release. For a private site use --guarded and
protect "/", "/resource-map" and every "/bits/" request at the server.
--asset-origin optionally adds a second, ciphertext-only transport. This
client does not grant or enforce access. --single is only for local previews.
"""
import argparse
import base64
import concurrent.futures
import gzip
import hashlib
import json
from pathlib import Path
import re

TEMPLATES = Path(__file__).resolve().parent / "web"
BLOCK = 6 * 1024 * 1024


def patch(source, old, new):
    if source.count(old) != 1:
        raise ValueError("Unexpected template, check the loader around " + old[:55])
    return source.replace(old, new)


def loader(raw, guarded=False):
    src = (raw / "index.js").read_text()
    # WASM is in the shell. Pass the PCK to preloadFile as an ArrayBuffer.
    # Let MEMFS take ownership to avoid another full copy on small devices.
    src = patch(src, "return fetch(file).then(function (response) {",
                "return window.Stage.asset(file).then(function (response) {")
    src = patch(src, "FS.writeFile(path,new Uint8Array(buffer))",
                'FS.writeFile(path,new Uint8Array(buffer),{canOwn:path==="index.pck" && buffer instanceof ArrayBuffer})')
    for suffix in ("audio.worklet.js", "audio.position.worklet.js"):
        text = (raw / ("index." + suffix)).read_text()
        src = patch(src, 'return `${loadPath}.' + suffix + '`;',
                    "return window.Stage.worklet(" + json.dumps(suffix) + "," + json.dumps(text) + ");")
    if guarded:
        # Godot normally updates both after the page title has already been set.
        src = patch(src, "document.title=GodotRuntime.parseString(p_data)", "return")
        src = patch(src, "function _godot_js_display_window_icon_set(p_ptr,p_len){",
                    "function _godot_js_display_window_icon_set(p_ptr,p_len){return;")
    # Local HTML files and sibling sites can share one browser origin.
    # Keep this game's single save out of other engines' /userfs databases.
    src = patch(src, "IDBFS.indexedDB().open(name,IDBFS.DB_VERSION)",
                'IDBFS.indexedDB().open("PokeSagaStudy:"+name,IDBFS.DB_VERSION)')
    # Make failed IndexedDB writes visible even after a successful mount.
    src = patch(src, "GodotFS._syncing=false;resolve(error)",
                "GodotFS._syncing=false;window.Stage.synced(error);resolve(error)")
    return src.replace("</script", "<\\/script")


def compress(raw_path, out_dir, offset):
    with raw_path.open("rb") as source:
        source.seek(offset)
        raw = source.read(BLOCK)
    payload = gzip.compress(raw, compresslevel=7, mtime=0)
    key = hashlib.sha256(payload).hexdigest()
    chunk = out_dir / (key + ".bin")
    if not chunk.exists() or hashlib.sha256(chunk.read_bytes()).hexdigest() != key:
        chunk.write_bytes(payload)
    return dict(key=key, offset=offset, length=len(raw), size=len(payload))


def player_script(guarded, asset_origin=None):
    script = (TEMPLATES / "player.js").read_text()
    if not asset_origin:
        return script
    label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    if (not guarded or len(asset_origin) > len("https://") + 253 or
            not re.fullmatch(r"https://(?:" + label + r"\.)+[a-z]{2,63}", asset_origin)):
        raise ValueError("A sealed asset origin needs a guarded player and a bare HTTPS hostname.")
    transport = (TEMPLATES / "sealed_parts.js").read_text()
    return transport + "\nwindow.StudyData.assetOrigin=" + json.dumps(asset_origin) + ";\n" + script


def assemble(raw, site, single, jobs=3, guarded=False, asset_origin=None):
    if guarded and single:
        raise ValueError("The guarded player requires the reverse proxy.")
    root = TEMPLATES.parent.parent
    for output in (site, single):
        if output and (output.resolve().is_relative_to(root) or output.resolve() == raw.resolve()):
            raise ValueError("Choose an output path outside the project and the raw export.")
    html = (TEMPLATES / "player.html").read_text()
    if guarded:
        # Use the same neutral title and icon even in a signed-in browser history.
        html = re.sub(r"<title>.*?</title>", "<title>访问验证</title>", html)
        html = patch(html, "data:image/png;base64,@@FAVICON@@", "data:,")
        html = patch(html, "</main>", (TEMPLATES / "lock.html").read_text() + "</main>")
    else:
        html = patch(html, "@@FAVICON@@", base64.b64encode((raw / "index.icon.png").read_bytes()).decode())
    html = patch(html, "@@SHELL@@", player_script(guarded, asset_origin))
    html = patch(html, "@@STYLE@@", (TEMPLATES / "player.css").read_text())
    html = patch(html, "@@GODOT@@", loader(raw, guarded))
    presets = (root / "export_presets.cfg").read_text()
    version = re.search(r'\nversion/name="([^"]+)"', presets.split('name="Android Study"')[1])[1]
    html = patch(html, "@@VERSION@@", version)
    bits = site / "bits"
    bits.mkdir(exist_ok=True, parents=True)
    bundle = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        for ext in ("wasm", "pck"):
            path = raw / ("index." + ext)
            length = path.stat().st_size
            results = [pool.submit(compress, path, bits, offset) for offset in range(0, length, BLOCK)]
            bundle[ext] = {"length": length, "parts": [r.result() for r in results]}
            packed = sum(p["size"] for p in bundle[ext]["parts"])
            print(ext, length, "=>", packed, "bytes")
    for ext, spec in bundle.items():
        with (raw / ("index." + ext)).open("rb") as original:
            for n, part in enumerate(spec["parts"]):
                payload = (bits / (part["key"] + ".bin")).read_bytes()
                if gzip.decompress(payload) != original.read(part["length"]):
                    raise ValueError(f"Bad {ext} chunk {n}")
            if original.read(1):
                raise ValueError("Truncated bundle")
    html = patch(html, "@@BUNDLE@@", json.dumps(bundle, separators=(",", ":")))
    (site / "index.html").write_text(patch(patch(html, "@@SINGLE@@", "false"), "@@BITS@@", ""))
    (site / ".nojekyll").touch()
    print(site / "index.html", flush=True)
    if not single:
        return
    single.parent.mkdir(exist_ok=True, parents=True)
    head, tail = patch(html, "@@SINGLE@@", "true").split("@@BITS@@")
    with single.open("wb") as fp:
        fp.write(head.encode())
        for ext, info in bundle.items():
            for n, part in enumerate(info["parts"]):
                path = bits / (part["key"] + ".bin")
                fp.write(b'<script type="application/octet-stream">')
                fp.write(base64.b64encode(path.read_bytes()))
                fp.write(f'</script><script>Stage.inline("{ext}",{n},document.currentScript)</script>\n'.encode())
        fp.write(tail.encode())
    print(single, single.stat().st_size)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("raw", type=Path, help="Godot Web Study export with index.js, index.wasm, index.pck, etc.")
    cli.add_argument("site", type=Path, help="target directory for a static site")
    cli.add_argument("--single", type=Path, help="also produce one standalone HTML")
    cli.add_argument("--guarded", action="store_true", help="expect a session-checking reverse proxy on every request")
    cli.add_argument("--asset-origin", help="optional HTTPS host for sealed objects, requires --guarded")
    cli.add_argument("--jobs", type=int, default=3)
    args = cli.parse_args()
    assemble(args.raw, args.site, args.single, args.jobs, args.guarded, args.asset_origin)
