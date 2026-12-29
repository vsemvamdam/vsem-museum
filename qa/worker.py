"""Subprocess fixture. Only loads a local synthetic release in a temporary tree."""
from pathlib import Path
import contextlib
import os
import sys
import tempfile
import time

_roots = ()


def audit(event, args):
    if not _roots:
        return
    if event == "open" and args[2] & (os.O_CREAT | os.O_TRUNC | os.O_WRONLY | os.O_RDWR):
        paths = args[:1]
    elif event in ("os.remove", "os.rmdir", "os.utime", "os.mkdir", "os.chmod"):
        paths = args[:1]
    elif event in ("os.rename", "os.link", "os.symlink"):
        paths = args[:2]
    else:
        return
    for path in paths:
        if not isinstance(path, int) and not any(Path(path).resolve().is_relative_to(r) for r in _roots):
            raise AssertionError(f"Unexpected write outside fixture: {path}")


sys.addaudithook(audit)


@contextlib.contextmanager
def isolated(*roots):
    global _roots
    _roots = roots
    try:
        yield
    finally:
        _roots = ()


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve(strict=True)
    release = Path(sys.argv[2]).resolve(strict=True)
    point = sys.argv[3]
    if (root.parent != Path(tempfile.gettempdir()).resolve() or not root.name.startswith("vsemtest-")
            or release.parent != root or not (root / "fixture").is_file()
            or sys.argv[4:] not in ([], ["--update"], ["--remove"], ["--verify"], ["--dry-run"])):
        raise RuntimeError("Expected an isolated test tree")
    sys.path.insert(0, str(release))
    with isolated(root):
        import install
        import trio_installer as ti

        def event(name, key):
            if point == "busy" and name == "planned":
                (root / "held").touch()
                time.sleep(60)
            if name == point:
                os._exit(81)

        options = ["--game", str(root / "CS2 tree"), "--store", str(root / "data/Trio")]
        name = "Local\\VSEM.test." + root.name
        raise SystemExit(install.run(options + sys.argv[4:], base=root / "registry", user="test",
                                    lock=lambda: ti.mutex(name), active=lambda: (root, 42), event=event))
