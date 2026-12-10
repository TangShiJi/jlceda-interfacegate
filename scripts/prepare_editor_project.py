"""Create a named, disposable .eprj3 copy without changing the captured source."""
import argparse
import json
from pathlib import Path
import re
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--projects-root", type=Path, required=True)
    parser.add_argument("--name", required=True, help="new folder name, ASCII letters/digits/hyphens")
    args = parser.parse_args()
    source, root = args.source.resolve(), args.projects_root.resolve()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,70}", args.name):
        parser.error("name must be 1..71 ASCII letters/digits/hyphens")
    manifests = list(source.glob("*.eprj3"))
    if len(manifests) != 1 or not root.is_dir():
        parser.error("source must contain one .eprj3; projects-root must already exist")
    manifest = json.loads(manifests[0].read_text(encoding="utf-8-sig"))
    if manifest.get("format") != "folder":
        parser.error("only folder-format .eprj3 projects are supported")
    dest = root / args.name
    if dest.exists():
        parser.error("destination already exists; choose a new name")
    dest.mkdir()
    # Write the index last, so the editor never indexes the old project name.
    for entry in source.iterdir():
        if entry == manifests[0]:
            continue
        target = dest / entry.name
        if entry.is_dir():
            shutil.copytree(entry, target)
        else:
            shutil.copy2(entry, target)
    manifest["name"] = args.name
    output = dest / (args.name + ".eprj3")
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(output)
    print("Open this copy once in the client to establish its local index before exporting.")


if __name__ == "__main__":
    main()
