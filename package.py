"""Build or check a minimal, offline standalone ZIP. No game or SDK calls."""
import argparse
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
import trio_installer as ti

ROOT = Path(__file__).resolve().parent
RUNTIME = ("install.py", "trio_installer.py", "tools/capture.py", "README.md", "package.py")
DOCUMENTATION = {
    "movement": ("docs/screens/movement.jpg", "docs/screens/cache.jpg", "docs/screens/maps.jpg"),
    "museum": ("docs/screens/exhibit.jpg", "docs/screens/trophies.jpg",
               "projects/vsem_museum/catalogue.md"),
}


def members(kind):
    return ["release.json"] + [v for k, v in ti.layout(kind).items() if k.endswith(".vpk")]


def check(kind, path):
    with ti.reader(ti.absolute(path)) as stream, zipfile.ZipFile(stream) as z:
        expected = set(RUNTIME + DOCUMENTATION[kind]) | {"compiled/" + n for n in members(kind)}
        ti.require(set(ti.zip_names(z)) == expected, "Unexpected or missing ZIP members")
        for name in RUNTIME + DOCUMENTATION[kind]:
            with z.open(name) as f:
                ti.require(ti.hash_stream(f) == ti.hash_file(ROOT / name), f"Wrong runtime: {name}")
        return ti.release(kind, lambda n: z.open("compiled/" + n))[0]


def pack(kind, source, path):
    source = ti.canonical(source, True)
    path = ti.absolute(path)
    ti.release(kind, lambda n: ti.reader(source / n))
    ti.require(not ti.inspect(path), "Output already exists")
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for name in RUNTIME + DOCUMENTATION[kind]:
            ti.require(ti.inspect(ROOT / name), f"Missing package file: {name}")
            z.write(ROOT / name, name)
        for name in members(kind):
            z.write(source / name, "compiled/" + name)
    return check(kind, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "compiled")
    task = parser.add_mutually_exclusive_group(required=True)
    task.add_argument("--check", type=Path)
    task.add_argument("--out", type=Path)
    args = parser.parse_args()
    component = "museum"
    doc = check(component, args.check) if args.check else pack(component, args.source, args.out)
    print("Verified", component, doc["version"], doc["build_id"])
