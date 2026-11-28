#!/usr/bin/env python3
"""Reimport smaller Android textures and apply them to an exported APK.

Run after exporting the APK. Align and sign the unsigned output before use.
"""

import argparse
from copy import copy
from hashlib import md5
from pathlib import Path
import re
from shutil import copyfile, copyfileobj
from struct import pack_into, unpack_from
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEXTURE_LIMITS = {
    "assets/models/characters/rahul/rahul_texture_normal.webp": 1024,
    "assets/models/characters/virat/virat_geometry_normal.png": 2048,
    "assets/models/weapons/ak47_normal.jpg": 1024,
    "assets/models/weapons/ak47_diffuse.png": 1024,
}
GROUND_ATLASES = (
    "assets/textures/ground/ground_albedo.jpg",
    "assets/textures/ground/ground_normal.jpg",
    "assets/textures/ground/ground_arm.jpg",
)
GROUND_TILE_SIZE = 512
GROUND_TILE_COUNT = 7
IMPORT_PATH = re.compile(rb'^path(?:\.\w+)?="res://([^"]+)"', re.MULTILINE)
APK_SIGNATURE = re.compile(r"META-INF/(?:MANIFEST\.MF|[^/]+\.(?:SF|RSA|DSA|EC))$", re.IGNORECASE)


def resize_ground_atlas(source, destination):
    # Resize each layer separately so neighboring tiles never bleed into each other.
    with Image.open(source) as image:
        tile_size = image.width
        if image.height != tile_size * GROUND_TILE_COUNT:
            raise ValueError(f"Expected {GROUND_TILE_COUNT} square layers in {source}")
        atlas = Image.new("RGB", (GROUND_TILE_SIZE, GROUND_TILE_SIZE * GROUND_TILE_COUNT))
        for index in range(GROUND_TILE_COUNT):
            tile = image.crop((0, index * tile_size, tile_size, (index + 1) * tile_size))
            tile = tile.resize((GROUND_TILE_SIZE, GROUND_TILE_SIZE), Image.Resampling.LANCZOS)
            atlas.paste(tile, (0, index * GROUND_TILE_SIZE))
        atlas.save(destination, quality=96, subsampling=0)


def import_textures(project, godot):
    (project / "project.godot").write_text(
        'config_version=5\n\n[application]\nconfig/name="Mana Ooru Android textures"\n'
        '\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n'
        'textures/vram_compression/import_etc2_astc=true\n'
    )
    for name in (*TEXTURE_LIMITS, *GROUND_ATLASES):
        source = PROJECT_ROOT / name
        destination = project / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        settings = source.with_suffix(source.suffix + ".import").read_text()
        if name in TEXTURE_LIMITS:
            copyfile(source, destination)
            settings, changes = re.subn(
                r"^process/size_limit=.*$", f"process/size_limit={TEXTURE_LIMITS[name]}",
                settings, flags=re.MULTILINE,
            )
            if changes != 1:
                raise ValueError(f"Missing size limit in import settings for {name}")
        else:
            if f"slices/vertical={GROUND_TILE_COUNT}" not in settings:
                raise ValueError(f"Unexpected array import settings for {name}")
            resize_ground_atlas(source, destination)
        destination.with_suffix(destination.suffix + ".import").write_text(settings)

    subprocess.run([godot, "--headless", "--path", str(project), "--editor", "--import"], check=True)


def update_sparse_pack(index, replacements):
    """Refresh the Godot 4.7 sparse-pack directory for replaced APK assets."""
    index = bytearray(index)
    flags, = unpack_from("<I", index, 20)
    if index[:8] != b"GDPC\x04\x00\x00\x00" or not flags & 4 or flags & 1:
        raise ValueError("Unsupported Godot sparse-pack directory format")
    position, = unpack_from("<Q", index, 32)
    count, = unpack_from("<I", index, position)
    position += 4
    pending = set(replacements)
    for _ in range(count):
        name_size, = unpack_from("<I", index, position)
        position += 4
        name = index[position:position + name_size].rstrip(b"\0").decode().removeprefix("res://")
        position += name_size
        apk_name = "assets/" + name
        if apk_name in pending:
            data = replacements[apk_name].read_bytes()
            pack_into("<Q16s", index, position + 8, len(data), md5(data, usedforsecurity=False).digest())
            pending.remove(apk_name)
        position += 36  # Offset, size, MD5, and file flags.
    if pending:
        raise ValueError(f"Replacement assets missing from Godot sparse pack: {sorted(pending)}")
    return index


def optimize_apk(source, destination, godot):
    if source.resolve() == destination.resolve():
        raise ValueError("Input and output APK paths must differ")

    with TemporaryDirectory(dir=destination.parent) as temporary:
        staging = Path(temporary)
        project = staging / "import"
        project.mkdir()
        import_textures(project, godot)
        draft = staging / destination.name
        with ZipFile(source) as original, ZipFile(draft, "w") as result:
            names = set(original.namelist())
            replacements = {}
            for name in (*TEXTURE_LIMITS, *GROUND_ATLASES):
                paths = IMPORT_PATH.findall(original.read(f"assets/{name}.import"))
                paths = [path.decode("utf-8") for path in paths if "assets/" + path.decode("utf-8") in names]
                if len(paths) != 1:
                    raise ValueError(f"Expected one packaged texture payload for {name}")
                path = paths[0]
                # Import under the same source path, so compiled scenes and resource UIDs still resolve.
                settings = (project / (name + ".import")).read_bytes()
                if path.encode("utf-8") not in IMPORT_PATH.findall(settings) or not (project / path).is_file():
                    raise ValueError(f"Godot did not produce the expected texture payload for {name}")
                replacements["assets/" + path] = project / path

            sparse_pack = "assets/assets.sparsepck"
            for entry in original.infolist():
                if APK_SIGNATURE.fullmatch(entry.filename):
                    continue
                if entry.filename == sparse_pack:
                    index = update_sparse_pack(original.read(entry), replacements)
                    result.writestr(copy(entry), index)
                    continue
                replacement = replacements.get(entry.filename)
                if replacement is not None:
                    result.writestr(copy(entry), replacement.read_bytes())
                else:
                    with original.open(entry) as incoming, result.open(copy(entry), "w") as outgoing:
                        copyfileobj(incoming, outgoing, length=1024 * 1024)

        with ZipFile(source) as original, ZipFile(draft) as result:
            saved = sum(original.getinfo(path).compress_size - result.getinfo(path).compress_size for path in replacements)
            if saved <= 0:
                raise ValueError("The Android texture replacements did not reduce APK size")
        draft.replace(destination)
    print(f"Replaced {len(replacements)} textures, saving {saved / 1e6:.2f} MB of packaged texture data.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("unsigned_output", type=Path)
    parser.add_argument("--godot", default="godot")
    options = parser.parse_args()
    optimize_apk(options.source, options.unsigned_output, options.godot)
