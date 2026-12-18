"""Create, verify or restore a snapshot of CSV tables without a cloud account."""
import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

def tables(folder):
    files = sorted(folder.glob("*.csv"))
    if not files or any(path.is_symlink() or not path.is_file() for path in files):
        raise ValueError("Expected regular CSV files directly inside the source directory.")
    return files

def manifest(folder):
    result = {}
    for file in tables(folder):
        checksum = hashlib.sha256()
        with file.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1 << 20), b""):
                checksum.update(chunk)
        result[file.name] = checksum.hexdigest()
    return result

def verify(folder):
    expected = json.loads((folder / "manifest.json").read_text())
    if manifest(folder) != expected:
        raise ValueError("Snapshot contents differ from the SHA-256 manifest.")

def copy_snapshot(source, target, restore):
    if target.exists() or target.is_symlink():
        raise ValueError("Choose a new destination directory.")
    if restore:
        verify(source)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        stage = Path(temp) / "snapshot"
        stage.mkdir()
        for file in tables(source):
            shutil.copyfile(file, stage / file.name)
        if restore:
            if manifest(stage) != json.loads((source / "manifest.json").read_text()):
                raise ValueError("Restored files failed verification.")
        else:
            (stage / "manifest.json").write_text(json.dumps(manifest(stage), indent=2) + "\n")
        stage.rename(target)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("create", "verify", "restore"):
        command = commands.add_parser(action)
        command.add_argument("source", type=Path)
        if action != "verify":
            command.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "verify":
            verify(args.source)
        else:
            copy_snapshot(args.source, args.destination, args.action == "restore")
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
    print(args.action + " complete")

if __name__ == "__main__":
    main()
