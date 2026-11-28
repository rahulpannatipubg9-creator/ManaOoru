#!/usr/bin/env python3
"""Share identical Godot vehicle textures in an exported APK.

The output is unsigned. Run Android's zipalign and apksigner on it before use.
"""

import argparse
from collections import defaultdict
from copy import copy
from hashlib import sha256
from pathlib import Path
import re
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from zipfile import ZipFile

VEHICLE_PREFIX = "assets/assets/models/vehicles/"
IMPORTED_TEXTURE = re.compile(rb'res://(\.godot/imported/[^"\r\n]+\.ctex)"')
SIGNATURE_ENTRY = re.compile(r"META-INF/(?:MANIFEST\.MF|[^/]+\.(?:SF|RSA|DSA|EC))$", re.IGNORECASE)


def find_duplicates(archive, entries):
    candidates = defaultdict(set)
    for name in entries:
        if not name.startswith(VEHICLE_PREFIX) or not name.endswith(".import"):
            continue
        family = name.removeprefix(VEHICLE_PREFIX).split("/", 1)[0]
        for path in IMPORTED_TEXTURE.findall(archive.read(name)):
            target = "assets/" + path.decode("utf-8")
            info = entries.get(target)
            if info is not None:
                candidates[family, info.file_size, info.CRC].add(target)

    replacements = {}
    for matches in candidates.values():
        if len(matches) < 2:
            continue
        originals = {}
        for name in sorted(matches):
            digest = sha256(archive.read(name)).digest()
            original = originals.setdefault(digest, name)
            if original != name:
                replacements[name] = original
    return replacements


def deduplicate(source, destination):
    if source.resolve() == destination.resolve():
        raise ValueError("Input and output APK paths must differ")

    with ZipFile(source) as original:
        entries = {entry.filename: entry for entry in original.infolist()}
        if len(entries) != len(original.infolist()):
            raise ValueError("APK contains repeated ZIP paths")
        replacements = find_duplicates(original, entries)
        # Keep the original resource paths and UIDs. Only the imported payload moves.
        def rewrite_texture(match):
            name = "assets/" + match[1].decode("utf-8")
            if name in replacements:
                canonical = replacements[name].removeprefix("assets/").encode("utf-8")
                return b'res://' + canonical + b'"'
            return match[0]

        with TemporaryDirectory(dir=destination.parent) as temporary:
            draft = Path(temporary) / destination.name
            with ZipFile(draft, "w") as result:
                for name, entry in entries.items():
                    if name in replacements or SIGNATURE_ENTRY.fullmatch(name):
                        continue
                    if name.startswith("assets/") and name.endswith(".import"):
                        data = IMPORTED_TEXTURE.sub(rewrite_texture, original.read(name))
                        result.writestr(copy(entry), data)
                    else:
                        with original.open(entry) as incoming, result.open(copy(entry), "w") as outgoing:
                            copyfileobj(incoming, outgoing, length=1024 * 1024)
            draft.replace(destination)

        duplicate_bytes = sum(entries[name].compress_size for name in replacements)
        print(f"Removed {len(replacements)} duplicate texture payloads ({duplicate_bytes / 1e6:.2f} MB in the input APK).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("unsigned_output", type=Path)
    args = parser.parse_args()
    deduplicate(args.source, args.unsigned_output)


if __name__ == "__main__":
    main()
