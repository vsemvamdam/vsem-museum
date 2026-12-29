"""Offline Windows integration tests for the actual local installer."""
import contextlib
import io
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "qa"))
from worker import isolated
import install
import package
import trio_installer as ti
from tools.vpk import pack_resources

KIND = "museum"
PEER = "museum" if KIND == "movement" else "movement"
SIBLING = ROOT.parent / ("vsem-" + PEER)
OWNER = "standalone:" + KIND
SUFFIXES = (".vpk", "_dir.vpk", "_000.vpk")
MAPS = "mirage dust2 inferno ancient anubis nuke cache overpass".split()


def synthetic(source, kind=KIND, version="1.0.9", data=b"A", workshop=False):
    name = "vsem_" + kind
    level = "maps/" + name + ".vpk"
    script = b"cmd('map_workshop 3864785603 de_'+k)" if workshop else b"cmd('exec vsem_trio/'+k)"
    pack_resources({level: b"level" + data, "scripts/" + name + ".vjs_c": script}, name, source / name)
    (source / name / "maps").mkdir()
    (source / name / level).write_bytes(b"level" + data)
    if not workshop:
        ti.write_manifest(kind, source, version)
    return source


def tree(root, exact=True):
    return {str(p.relative_to(root)): (ti.sha(p.read_bytes()), p.stat().st_mtime_ns if exact else 0)
            if p.is_file() else None for p in root.rglob("*")}


def fail_at(point, exception=PermissionError, occurrence=1):
    def fault(name, key):
        nonlocal occurrence
        if name == point:
            occurrence -= 1
            if not occurrence:
                raise exception(key)
    return fault


@unittest.skipUnless(os.name == "nt", "Win32 locks, rename and junctions")
class Installer(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory(prefix="vsemtest-")
        self.addCleanup(td.cleanup)
        self.root = Path(td.name).resolve()
        self.base = self.root / "registry"
        self.game = self.root / "CS2 tree"
        self.stock = self.game / "game/csgo"
        self.store = self.root / "data/Trio"
        self.stock.mkdir(parents=True)
        self.src = synthetic(self.root / "old")
        self.new = synthetic(self.root / "new", version="1.0.10", data=b"B")
        self.guard = self.root / "fixture"
        self.guard.write_bytes(b"untouched")
        self.aim = self.stock / "cfg/vsem_trio/aim.cfg"
        self.aim.parent.mkdir(parents=True)
        self.aim.write_bytes(b"untouched")
        self.auto = self.stock / "cfg/autoexec.cfg"
        self.auto.write_bytes(b"untouched")
        self.cfg = self.aim.with_name(KIND + ".cfg")
        self.chunk = self.store / KIND / (KIND + "_000.vpk")
        self.launch = install.run

    def tearDown(self):
        for p in self.guard, self.aim, self.auto:
            self.assertEqual(p.read_bytes(), b"untouched")

    def call(self, *args, code=0, game=None, store=None, active=None, **services):
        game, store = game or self.game, store or self.store
        for path in [game, store, self.base]:
            self.assertTrue(path.is_relative_to(self.root) or path == getattr(self, "second", None))
        options = ["--game", str(game), "--store", str(store), *map(str, args)]
        services.setdefault("user", "test")
        services.setdefault("lock", lambda: ti.mutex("Local\\VSEM.test." + self.root.name))
        out = io.StringIO()
        with isolated(self.root, getattr(self, "second", self.root)), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = self.launch(options, active=active or (lambda: (self.root, 42)), base=self.base, **services)
        self.assertIn(rc, (code,) if isinstance(code, int) else code, out.getvalue())
        return out.getvalue()

    @property
    def state(self):
        return ti.read_json(next(self.base.glob("*/state.json")), {})

    @property
    def tx(self):
        return self.state["last_txid"]

    def view(self):
        return tree(self.game), tree(self.store), self.state

    def install(self, **kwargs):
        return self.call("--source", self.src, **kwargs)

    def update(self, **kwargs):
        return self.call("--update", "--source", self.new, **kwargs)

    def old_zip(self, suffix=None):
        p = self.root / "legacy.zip"
        with zipfile.ZipFile(p, "w") as z:
            prefix = f"vsem-{KIND}-1.0.9/"
            for k, source in ti.layout(KIND).items():
                if k.endswith(".vpk"):
                    z.write(self.src / source, prefix + "compiled/" + source)
            z.writestr(prefix + "install.py", "raise AssertionError('never run legacy code')")
            if suffix:
                z.writestr(suffix, b"x")
        if suffix and "\\" in suffix:
            # ZipInfo normalizes backslashes on Windows. Alter both headers on disk.
            p.write_bytes(p.read_bytes().replace(b"sub/link", b"sub\\link"))
        self.catalog = {KIND: {"1.0.9": ti.sha(p.read_bytes())}}
        return p

    def unmanaged(self):
        self.archive = self.old_zip()
        for key, source in ti.layout(KIND).items():
            name, rel = key.split(":")
            p = (self.stock if name == "game" else self.store) / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((self.src/source).read_bytes() if key.endswith(".vpk")
                          else ti.cfg(KIND, key, self.store))

    def adopt(self, mode="standalone", *args, **kw):
        return self.call("--adopt", "--legacy-zip", self.archive, "--ownership", mode, *args,
                         catalog=self.catalog, **kw)

    def extract(self, name, source=None):
        output = self.root / (name + ".zip")
        package.pack(KIND, source or self.src, output)
        with zipfile.ZipFile(output) as z:
            readme = z.read("README.md").decode("utf8")
            for link in re.findall(r"\]\(([^)]+)\)", readme):
                if not link.startswith(("https://", "#")):
                    self.assertIn(link, z.namelist())
            z.extractall(self.root / name)
        return self.root / name

    def child(self, path, point, *options, wait=True):
        cmd = [sys.executable, "-IB", str(ROOT/"qa/worker.py"), str(self.root), str(path), point, *options]
        child = subprocess.Popen(cmd, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if not wait:
            return child
        out = child.communicate(timeout=45)[0]
        self.assertEqual(child.returncode, 0 if point == "-" else 81, out.decode(errors="replace"))

    def test_contract_dry_run_noop(self):
        original = tree(self.root)
        self.call("--source", self.src, "--dry-run")
        self.call("--list-backups")
        self.call("--recover", "--dry-run")
        self.assertEqual(original, tree(self.root))
        self.install()
        targets = {self.store / KIND / (KIND + s) for s in SUFFIXES}
        if KIND == "museum":
            targets.add(self.stock / "maps/vsem_museum.vpk")
        for m in (MAPS if KIND == "movement" else ["museum"]):
            fn = self.aim.with_name(m + ".cfg")
            targets.add(fn)
            mapname = "de_"+m if KIND == "movement" else "vsem_museum"
            ref = (self.store / KIND / (KIND+".vpk")).as_posix()
            self.assertEqual(fn.read_bytes(),
                             f"game_type 3\ngame_mode 0\nsv_lan 1\nmap {mapname} customgamemode={ref}\n".encode())
        if KIND == "movement":
            targets.add(self.cfg)
            self.assertEqual(self.cfg.read_bytes(), b"exec vsem_trio/mirage\n")
        self.assertEqual(targets, {p for root in (self.store, self.stock)
                                  for p in root.rglob("*") if p.is_file()} - {self.auto, self.aim})
        self.assertEqual(len(self.state["files"]), 12 if KIND == "movement" else 5)
        snapshot = tree(self.root)
        self.install()
        self.call("--update", "--source", self.new, "--dry-run")
        self.call("--rollback", self.tx, "--dry-run")
        self.call("--remove", "--dry-run")
        self.call("--status")
        self.call("--verify")
        self.assertEqual(snapshot, tree(self.root))
        self.src.rename(self.root / "unavailable")
        self.call("--rollback", self.tx)
        self.assertFalse(self.state["files"])
        self.assertFalse(any(p.exists() for p in targets))

    @unittest.skipUnless((SIBLING / "install.py").exists(), "Sibling checkout not present")
    def test_shared_runtime_registry_and_order(self):
        self.assertEqual((SIBLING / "trio_installer.py").read_bytes(), (ROOT / "trio_installer.py").read_bytes())
        self.assertFalse(set(ti.layout(KIND)) & set(ti.layout(PEER)))
        self.install()
        first = self.tx
        other = runpy.run_path(str(SIBLING / "install.py"))["run"]
        self.launch = other
        self.call("--source", synthetic(self.root/"peer", PEER))
        self.assertEqual(len(self.state["files"]), 17)
        second = self.tx
        self.launch = install.run
        self.call("--rollback", first, code=3)
        self.call("--rollback", second, code=3)
        self.call("--remove")
        self.launch = other
        self.call("--verify")
        self.call("--remove")
        self.assertEqual(self.state["packages"], {})

    def test_update_remove_rollback_without_sources(self):
        self.install()
        v1 = self.view()
        self.call("--source", self.new, code=3)
        self.update()
        v2 = self.view()
        self.assertEqual(v1[2]["generation"] + 1, v2[2]["generation"])
        self.assertEqual(self.state["packages"][OWNER]["version"], "1.0.10")
        self.call("--update", "--source", self.src, code=3)
        self.call("--rollback", v1[2]["last_txid"], code=3)
        self.src.rename(self.root/"absent1")
        self.new.rename(self.root/"absent2")
        self.call("--verify")
        self.call("--rollback", self.tx)
        self.assertEqual(self.view()[:2], v1[:2])
        self.assertEqual(self.state["packages"], v1[2]["packages"])
        self.call("--remove")
        self.assertEqual(self.state["files"], {})
        self.call("--rollback", self.tx)
        self.assertEqual(self.view()[:2], v1[:2])
        self.assertEqual(self.state["generation"], 5)
        self.assertIn(self.tx, self.call("--list-backups"))

    def test_version_only_conflicts_and_changed_live(self):
        self.install()
        prior = self.view()
        self.call("--update", "--source", synthetic(self.root/"same", data=b"B"), code=3)
        self.call("--update", "--source", synthetic(self.root/"metadata", version="1.0.10"))
        self.assertEqual(prior[:2], self.view()[:2])
        self.chunk.write_bytes((self.new / f"vsem_{KIND}/vsem_{KIND}_000.vpk").read_bytes())
        changed = tree(self.root)
        self.call("--update", "--source", synthetic(self.root/"different", version="2.0.0", data=b"B"), code=3)
        self.call("--verify", code=3)
        self.call("--rollback", self.tx, code=3)
        self.call("--remove", code=3)
        self.assertEqual({k:v for k,v in tree(self.root).items() if not k.startswith("different")}, changed)
        self.chunk.unlink()
        self.call("--remove", code=3)

    def test_manifest_attacks(self):
        manifest = self.src / "release.json"
        data = ti.decode(manifest.read_bytes())
        for key, value in [("component", PEER), ("target", "workshop"), ("version", "01.2.3"),
                           ("schema", True), ("files", []), ("example_only", False),
                           ("files", data["files"] + data["files"][:1])]:
            manifest.write_bytes(ti.encode({**data, key:value}))
            self.install(code=4)
        for path in ("../file", "AUX.txt", "bad:ads", "C:/x", "x.", "x ", KIND.upper()+"/x.vpk"):
            doc = ti.decode(ti.encode(data))
            doc["files"][0]["path"] = path
            manifest.write_bytes(ti.encode(doc))
            self.install(code=4)
        manifest.write_bytes(b'{"schema":1,' + ti.encode(data)[1:])
        self.install(code=4)
        manifest.write_bytes(ti.encode(data))
        file = self.src / data["files"][0]["source"]
        file.write_bytes(b"wrong")
        self.install(code=4)
        file.unlink()
        self.install(code=4)
        self.assertFalse(self.base.exists())

    def test_forged_local_label_or_mixed_museum(self):
        workshop = synthetic(self.root/"workshop", workshop=True)
        if KIND == "museum":
            (workshop/"vsem_museum/maps/vsem_museum.vpk").write_bytes(b"unrelated map")
        files = {k: ti.hash_file(workshop / v) for k,v in ti.layout(KIND).items() if k.endswith(".vpk")}
        (workshop/"release.json").write_bytes(ti.encode(ti.manifest(KIND, "1.0.9", files)))
        self.call("--source", workshop, code=4)

    def test_adoption_is_explicit_and_reversible(self):
        self.unmanaged()
        original = tree(self.root)
        self.assertIn("UNMANAGED", self.install(code=3))
        self.call("--remove", code=3)
        self.call("--adopt", "--legacy-zip", self.archive, "--ownership", "standalone", code=4)
        self.adopt("standalone", "--dry-run")
        self.assertEqual(tree(self.root), original)
        before = tree(self.game), tree(self.store)
        self.adopt()
        self.assertEqual(before, self.view()[:2])
        self.assertTrue(all(f["origin"] == "adopted" for f in self.state["files"].values()))
        self.archive.unlink()
        self.call("--rollback", self.tx)
        self.assertFalse(self.state["files"])
        self.assertEqual(before, self.view()[:2])
        self.install(code=3)

    def test_bad_zip_and_partial_legacy(self):
        self.unmanaged()
        for name in ("../escape", "a/AUX.txt", "x:ads", "sub\\link", "/absolute"):
            self.old_zip(name)
            self.adopt(code=4)
        self.old_zip()
        self.cfg.write_bytes(b"user")
        self.adopt(code=3)
        self.cfg.unlink()
        self.adopt(code=3)
        self.assertFalse(self.base.exists())

    def test_shared_legacy(self):
        self.unmanaged()
        self.adopt("shared")
        self.update(code=3)
        self.call("--remove")
        self.assertTrue(self.cfg.exists())
        self.assertEqual(list(self.state["packages"]), ["trio:"+KIND])
        self.adopt("standalone", code=3)
        self.adopt("shared")

    def test_external(self):
        self.unmanaged()
        self.adopt("external")
        self.update(code=3)
        self.call("--remove")
        self.assertTrue(self.cfg.exists())
        self.assertTrue(self.chunk.exists())

    def test_trio_first(self):
        self.install(role="trio")
        self.call("--source", self.new, code=3)
        self.install()
        self.update(code=3)
        self.call("--remove", role="trio")
        self.assertTrue(self.cfg.exists())
        self.call("--remove")
        self.assertFalse(self.cfg.exists())


    def test_roots_environment_and_access(self):
        for suffix in ("with spaces", "x;y", "x'y", "x\"y", "x|y", "x&y", "x\nz", "path.", "CON", "payload:ads"):
            self.install(store=self.root/suffix, code=4)
        self.install(store=self.root, code=3)
        for process in ("CS2", "Hammer", "Steam absent"):
            self.install(active=fail_environment(process), code=5)
        with patch.object(ti.shutil, "disk_usage", return_value=shutil._ntuple_diskusage(0, 0, 0)):
            self.install(code=6)
        self.assertFalse(self.base.exists())
        self.install()
        self.call("--status", store=self.root / "newstore", code=3)
        alternate = self.root / "other"
        (alternate / "game/csgo").mkdir(parents=True)
        self.call("--status", game=alternate, code=3)
        self.call("--status", user="different", code=3)
        self.call("--status", active=lambda: (self.root, 43), code=3)

    def test_windows_sharing_violation(self):
        self.install()
        before = tree(self.root)
        with self.chunk.open("rb"):
            self.update(code=5)
        self.assertEqual(before, tree(self.root))
        locked = []

        def hold(point, key):
            if point == "before_apply" and key.endswith("_000.vpk"):
                locked.append(self.chunk.open("rb"))

        try:
            self.update(code=7, event=hold)
            blocked = tree(self.root)
            self.call("--recover", code=7)
            self.assertEqual(blocked, tree(self.root))
        finally:
            for f in locked:
                f.close()
        self.call("--recover")
        self.call("--verify")
        self.assertEqual(self.state["generation"], 1)

    def test_capture_active_with_synthetic_registry(self):
        import winreg
        from tools import capture
        values = {"ActiveUser": 42, "pid": 7, "SteamPath": str(self.root)}
        with patch.object(winreg, "OpenKey", side_effect=lambda *a: contextlib.nullcontext(None)), \
                patch.object(winreg, "QueryValueEx", side_effect=lambda _, name: (values[name], 0)):
            for processes in ({}, {7:"steam.exe", 8:"cs2.exe"}, {7:"steam.exe", 9:"hammer.exe"}):
                with patch.object(capture, "processes", return_value=processes):
                    self.install(active=capture.active, code=5)
            with patch.object(capture, "processes", return_value={7:"steam.exe"}):
                self.call("--status", active=capture.active)
        self.assertFalse(self.base.exists())

    def test_separate_volume(self):
        import ctypes
        drive = next((Path(f"{c}:/") for c in "DEFGHIJKLMNOPQRSTUVWXYZC"
                      if ctypes.windll.kernel32.GetDriveTypeW(f"{c}:\\") == 3
                      and c != self.root.drive[0].upper()), None)
        if not drive:
            self.skipTest("No second fixed volume")
        try:
            second = tempfile.TemporaryDirectory(prefix="vsemtest-", dir=drive)
        except OSError as e:
            self.skipTest(f"No writable temporary directory on second volume: {e}")
        self.addCleanup(second.cleanup)
        self.second = self.store = Path(second.name)/"Trio"
        self.install()
        self.update()
        self.call("--verify")
        self.call("--remove")
        self.assertFalse(list(self.store.rglob("*.vpk")))

    def test_synthetic_historical_paths(self):
        standard = ti.layout
        previous, current = standard(KIND), standard(KIND)
        previous[f"store:{KIND}/retired.vpk"] = "old.vpk"
        current[f"store:{KIND}/added.vpk"] = "new.vpk"
        layouts = [previous, current]
        with patch.object(ti, "formats", side_effect=lambda k: layouts if k == KIND else [standard(k)]):
            for i, (folder, filename, ver) in enumerate(((self.src, "old.vpk", "1.0.9"),
                                                        (self.new, "new.vpk", "1.0.10"))):
                with patch.object(ti, "layout", return_value=layouts[i]):
                    (folder / filename).write_bytes(b"fixture")
                    (folder / "release.json").unlink()
                    ti.write_manifest(KIND, folder, ver)
                    self.install() if not i else self.update()
            self.assertFalse((self.chunk.parent / "retired.vpk").exists())
            self.assertEqual((self.chunk.parent / "added.vpk").read_bytes(), b"fixture")
            with patch.object(ti, "layout", return_value=current):
                self.call("--rollback", self.tx)
                self.assertTrue((self.chunk.parent / "retired.vpk").exists())
                self.assertFalse((self.chunk.parent / "added.vpk").exists())

    def test_corruption_and_paths(self):
        self.install()
        self.update()
        state = next(self.base.glob("*/state.json"))
        original = state.read_bytes()
        txid = self.tx
        for tx in ("../file", "a"*33, "aB"*16, "f"*31 + ":"):
            self.call("--rollback", tx, code=4)
        for bad in (b'{"schema":2}', b'{"x":0,"x":1}', b"", b"["):
            state.write_bytes(bad)
            self.call("--remove", code=4)
        state.write_bytes(original)
        invalid = self.state
        invalid["files"][next(iter(invalid["files"]))]["owners"] = []
        state.write_bytes(ti.sealed(invalid))
        self.call("--remove", code=4)
        state.write_bytes(original)
        tx = state.parent / txid
        j = tx / "journal.json"
        doc, raw = ti.read_json(j, {}), j.read_bytes()
        doc["record"]["ops"]["store:../fixture"] = next(iter(doc["record"]["ops"].values()))
        j.write_bytes(ti.sealed(doc))
        self.call("--remove", code=4)
        j.write_bytes(raw)
        bak = next(tx.glob("*.bak"))
        bak.write_bytes(b"corrupt")
        self.call("--rollback", txid, code=4)
        self.call("--verify")

    def test_links(self):
        import _winapi
        junction = self.root / "junction"
        _winapi.CreateJunction(str(self.src), str(junction))
        self.call("--source", junction, code=4)
        self.install(store=junction/"store", code=4)
        os.rmdir(junction)
        link = self.root / "link"
        os.link(self.src/"release.json", link)
        self.install(code=4)
        link.unlink()
        self.install()
        os.link(self.chunk, link)
        self.call("--remove", code=4)
        link.unlink()
        self.update()
        bak = next((next(self.base.glob("*/state.json")).parent / self.tx).glob("*.bak"))
        os.link(bak, link)
        self.call("--rollback", self.tx, code=4)
        link.unlink()

    def test_substituted_parent(self):
        self.install()
        parent = self.chunk.parent
        def change(point, key):
            if point == "planned":
                parent.rename(self.root/"saved")
                shutil.copytree(self.root/"saved", parent, copy_function=shutil.copy2)
        self.update(event=change, code=3)
        self.assertEqual(tree(parent), tree(self.root/"saved"))

    def test_unexpected_target(self):
        def appear(point, key):
            if point == "before_apply":
                root, rel = key.split(":")
                p = (self.stock if root == "game" else self.store) / rel
                p.write_bytes((self.src/ti.layout(KIND)[key]).read_bytes())
        self.install(event=appear, code=7)
        before = tree(self.root)
        self.call("--recover", code=7)
        self.install(code=7)
        self.assertEqual(tree(self.root), before)

    def test_missing_new_file_after_rename(self):
        def vanish(name, key):
            if name == "after_apply":
                root, rel = key.split(":")
                ((self.stock if root == "game" else self.store) / rel).unlink()
                raise KeyboardInterrupt()
        self.install(event=vanish, code=7)
        before = tree(self.root)
        self.call("--recover", code=7)
        self.assertEqual(tree(self.root), before)

    def test_metadata_write_failures(self):
        self.install()
        original = self.view()
        publish = ti.publish
        for target in ("journal.json", "backup.json", "state.json"):
            def fail_once(src, dest, replace=False):
                if dest.name == target and not fail_once.failed:
                    fail_once.failed = True
                    raise PermissionError("simulated metadata failure")
                publish(src, dest, replace)
            fail_once.failed = False
            with patch.object(ti, "publish", side_effect=fail_once):
                self.update(code=6)
            self.assertTrue(fail_once.failed)
            self.assertEqual(original, self.view())
            self.call("--verify")

    def test_corrupt_pending_backup_blocks_all_writes(self):
        self.install()
        release = self.extract("crash", self.new)
        self.child(release, "before_state", "--update")
        bak = next(self.base.glob("*/*/*.bak"))
        bak.write_bytes(b"damaged backup")
        before = tree(self.root)
        self.call("--recover", code=7)
        self.call("--remove", code=7)
        self.assertEqual(before, tree(self.root))

    def test_identical_foreign_target_and_single_cfg_conflict(self):
        self.cfg.write_bytes(ti.cfg(KIND, f"game:cfg/vsem_trio/{KIND}.cfg", self.store))
        self.assertIn("UNMANAGED", self.install(code=3))
        self.assertFalse(self.base.exists())
        self.cfg.unlink()
        self.install()
        self.cfg.write_bytes(b"user edit")
        before = tree(self.root)
        self.update(code=3)
        self.call("--rollback", self.tx, code=3)
        self.assertEqual(before, tree(self.root))

    def test_mid_chunk_abort(self):
        big = synthetic(self.root/"big", data=b"x"*(2*ti.MIB))
        def interrupt(point, key):
            if point == "stage" and key.endswith("_000.vpk"):
                raise KeyboardInterrupt
        self.call("--source", big, event=interrupt, code=6)
        self.assertFalse(self.store.exists())
        self.assertFalse(self.cfg.exists())
        self.call("--recover")
        self.install()

    def test_write_failures(self):
        self.install()
        original = self.view()
        for point in ("PREPARING", "backup", "stage", "PREPARED", "before_apply",
                      "after_apply", "verify", "before_state"):
            with self.subTest(point=point):
                self.update(event=fail_at(point), code=6)
                self.assertEqual(self.view(), original)
        self.call("--remove", event=fail_at("after_apply", KeyboardInterrupt, 2), code=6)
        self.assertEqual(self.view(), original)
        self.update(event=fail_at("after_state"))
        self.assertEqual(self.state["generation"], 2)

    def test_hash_failure(self):
        self.install()
        before = self.view()
        def corrupt(point, key):
            if point == "PREPARED":
                next(self.store.rglob("*.stage")).write_bytes(b"wrong")
        self.update(event=corrupt, code=6)
        self.assertEqual(before, self.view())

    def test_recovery_interrupted_again(self):
        self.install()
        original = self.view()
        def stop(name, key):
            if name in ("before_state", "undo_end"):
                raise PermissionError()
        self.update(event=stop, code=7)
        before = tree(self.root)
        self.call("--recover", "--dry-run")
        self.assertEqual(tree(self.root), before)
        self.call("--recover")
        self.call("--recover")
        self.assertEqual(self.view(), original)

    def test_cs2_appears_and_recovery_conflict(self):
        self.install()
        live = False
        def event(point, key):
            nonlocal live
            live |= point == "after_apply"
        def check():
            if live:
                raise PermissionError("CS2")
            return self.root, 42
        self.update(event=event, active=check, code=7)
        self.call("--remove", code=7)
        saved = self.cfg.read_bytes()
        self.cfg.write_bytes(b"hand edit")
        before = tree(self.root)
        self.call("--recover", code=7)
        self.assertEqual(before, tree(self.root))
        self.cfg.write_bytes(saved)
        self.call("--recover")
        self.call("--verify")

    def test_crash_recovery(self):
        self.install()
        original = self.view()
        path = self.extract("new-release", self.new)
        for point in ("before_apply", "after_apply", "before_state", "after_state"):
            self.child(path, point, "--update")
            self.call("--remove", code=7)
            self.call("--recover")
            self.call("--recover")
            if point != "after_state":
                self.assertEqual(self.view(), original)
            else:
                self.assertEqual(self.state["generation"], 2)
                self.assertEqual(self.state["packages"][OWNER]["version"], "1.0.10")
        before = self.view()
        self.child(path, "after_apply", "--remove")
        self.call("--recover")
        self.assertEqual(self.view(), before)

    def test_two_release_processes_and_zip(self):
        a, b = self.extract("a"), self.extract("b")
        before = tree(self.root)
        self.child(a, "-", "--dry-run")
        self.assertEqual(tree(self.root), before)
        running = self.child(a, "busy", wait=False)
        try:
            for _ in range(200):
                if (self.root/"held").is_file():
                    break
                time.sleep(0.05)
            self.assertTrue((self.root/"held").exists())
            self.call("--status", code=5)
        finally:
            running.kill()
            running.communicate(timeout=10)
        self.child(b, "-")
        self.child(a, "-", "--verify")
        self.assertFalse((b/"__pycache__").exists())
        with zipfile.ZipFile(self.root/"a.zip", "a") as z:
            z.writestr("extra", b"unexpected")
        with self.assertRaises(ti.Error):
            package.check(KIND, self.root/"a.zip")


def fail_environment(name):
    def unavailable():
        raise RuntimeError(name)
    return unavailable


if __name__ == "__main__":
    unittest.main()

    def test_standalone_first(self):
        self.install()
        self.install(role="trio")
        self.update(role="trio", code=3)
        self.call("--remove")
        self.assertTrue(self.cfg.exists())
        self.call("--remove", role="trio")
        self.assertFalse(self.cfg.exists())
