"""Offline installation protocol for the Windows standalone maps (schema 1)."""
from __future__ import annotations

import argparse
import contextlib
import copy
import ctypes
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import sys
import uuid
import zipfile
import zlib
from datetime import datetime, timezone


KINDS = ("movement", "museum")
MAPS = "mirage dust2 inferno ancient anubis nuke cache overpass".split()
MIB = 1 << 20
LIMIT = 512 * MIB
LEGACY = {
    "movement": {
        "1.0.0": "d4aa6e5eee15036a1fd749f33223d2df4a4a393810cf9d7adcc412a9e14158df",
        "1.0.1": "4eb725fb5a2b73c80e5629ec805fb98bb1601cc0ccaf01ad70ddf931d374b4e0",
        "1.0.2": "c672114146ad98d92bf16ae6ba030a8896cbc702b11ca6ca5d76f5201d530afd",
        "1.0.3": "bae6cf6b7d0ad4e3815ef4b3dd9364cda93f1c5ada171a1ac8a90fda1af3ae96",
    },
    "museum": {"1.0.0": "3709a3181809b2656fa8ad623396afe8098dca2420c8ef1531e3804c17b2f265"},
}


class Error(Exception):
    def __init__(self, message, code=4):
        super().__init__(message)
        self.code = code


def require(test, message="Invalid installer document", code=4):
    if not test:
        raise Error(message, code)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                       separators=(",", ":")) + "\n").encode("utf8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(data):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            require(k not in result, "Duplicate JSON key")
            result[k] = v
        return result

    require(0 < len(data) <= MIB, "Invalid JSON length")
    return json.loads(data.decode("utf8"), object_pairs_hook=unique)


def fields(obj, keys):
    require(type(obj) is dict and obj.keys() == set(keys.split()), "Unexpected schema fields")
    if "schema" in obj:
        require(type(obj["schema"]) is int and obj["schema"] == 1, "Unsupported schema")


def token(value, length=64):
    require(type(value) is str and re.fullmatch("[0-9a-f]{%d}" % length, value),
            "Invalid digest or transaction ID")
    return value


def version(value):
    require(type(value) is str and re.fullmatch(r"(?:0|[1-9][0-9]{0,8})(?:\.(?:0|[1-9][0-9]{0,8})){2}", value),
            "Expected version X.Y.Z")
    return tuple(map(int, value.split(".")))


def fingerprint(data):
    return {"size": len(data), "sha256": sha(data)}


def signature(entry):
    if entry is None:
        return None
    require(type(entry["size"]) is int and 0 < entry["size"] <= LIMIT, "Invalid file length")
    return {"size": entry["size"], "sha256": token(entry["sha256"])}


def layout(kind):
    """The only destinations and source names allowed in a new release."""
    require(kind in KINDS)
    name = "vsem_" + kind
    table = {f"store:{kind}/{kind}{suffix}": f"{name}/{name}{suffix}"
             for suffix in (".vpk", "_dir.vpk", "_000.vpk")}
    if kind == "museum":
        table["game:maps/vsem_museum.vpk"] = f"{name}/maps/{name}.vpk"
    for m in MAPS if kind == "movement" else [kind]:
        table[f"game:cfg/vsem_trio/{m}.cfg"] = "launch-v1"
    if kind == "movement":
        table["game:cfg/vsem_trio/movement.cfg"] = "alias-mirage-v1"
    return table


def formats(kind):
    # Append explicit historical layouts here when changing the installed format.
    return [layout(kind)]


def allowed(kind):
    return {k: v for form in formats(kind) for k, v in form.items()}


def cfg(kind, key, store):
    generator = allowed(kind)[key]
    if generator == "alias-mirage-v1":
        return b"exec vsem_trio/mirage\n"
    require(generator == "launch-v1")
    level = "de_" + Path(key.split(":")[1]).stem if kind == "movement" else "vsem_museum"
    ref = (store / kind / (kind + ".vpk")).as_posix()
    require(not re.search(r"""[\s'";|&<>\x00-\x1f\x7f]""", ref), "Unsafe --store path")
    return f"game_type 3\ngame_mode 0\nsv_lan 1\nmap {level} customgamemode={ref}\n".encode("utf8")


def segment(s):
    require(0 < len(s) <= 255 and not s.endswith((" ", "."))
            and not re.search(r'[<>:"/\\|?*\x00-\x1f\x7f]', s)
            and not re.fullmatch(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[0-9¹²³]",
                                 s.split(".")[0].rstrip().upper()), f"Unsafe path component {s!r}")


def absolute(path):
    s = str(path)
    p = Path(path)
    require(not s.startswith(("\\", "//")) and not (p.drive and not p.is_absolute()),
            f"Expected a local path: {p}")
    if not p.is_absolute():
        p = Path.cwd() / p
    for part in p.parts[1:]:
        segment(part)
    require(len(p.parts) > 1 and len(str(p)) <= 1024, "Invalid root")
    return p


def identity(info):
    require(info.st_ino != 0, "No stable file identity")
    return [info.st_dev, info.st_ino]


def inspect(p, directory=False, pins=None):
    """Walk without following a redirect, including dangling Windows junctions."""
    p = absolute(p)
    here = Path(p.anchor)
    for part in p.parts[1:]:
        here /= part
        try:
            info = here.lstat()
        except FileNotFoundError:
            if pins is not None:
                require(str(here) not in pins, f"Parent disappeared: {here}", 3)
            return None
        require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
                f"Redirected path: {here}")
        if here != p or directory:
            require(stat.S_ISDIR(info.st_mode), f"Expected directory: {here}")
            if pins is not None:
                require(pins.setdefault(str(here), identity(info)) == identity(info),
                        f"Directory replaced: {here}", 3)
        else:
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, f"Unsafe file: {p}")
    return info


def canonical(p, must=False):
    p = absolute(p)
    info = inspect(p, True)
    require(info or not must, f"Missing directory: {p}")
    real = p.resolve()
    require(real == p, f"Unexpected canonical path: {p}")
    return real


def overlaps(a, b):
    return a.is_relative_to(b) or b.is_relative_to(a)


@contextlib.contextmanager
def reader(p, pins=None):
    info = inspect(p, pins=pins)
    require(info and 0 < info.st_size <= LIMIT, f"Missing or invalid file: {p}")
    with p.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        require(identity(opened) == identity(info) and opened.st_nlink == 1, f"File changed: {p}", 3)
        yield stream
        end = inspect(p, pins=pins)
        require(end and identity(info) == identity(end) and info.st_size == end.st_size
                and info.st_mtime_ns == end.st_mtime_ns, f"File changed: {p}", 3)


def hash_stream(stream):
    digest = hashlib.sha256()
    count = 0
    while data := stream.read(MIB):
        digest.update(data)
        count += len(data)
        require(count <= LIMIT, "File too large")
    require(count, "Empty file")
    return {"size": count, "sha256": digest.hexdigest()}


def hash_file(p, pins=None):
    with reader(p, pins) as stream:
        return hash_stream(stream)


def check_split(kind, index, payload, files):
    """Check the exact split VPK v2 format produced by tools.vpk.pack_resources."""
    prefix = f"store:{kind}/{kind}"
    require(files[prefix + ".vpk"] == files[prefix + "_dir.vpk"], "VPK aliases differ")
    size = files[prefix + "_000.vpk"]["size"]
    header = index.read(28)
    magic, ver, n, inline, blocks, hashes, trailer = struct.unpack("<7I", header)
    require((magic, ver, inline, hashes, trailer) == (0x55AA1234, 2, 0, 48, 20)
            and 0 < n <= 8*MIB and blocks == 28*((size + MIB - 1)//MIB), "Invalid VPK header")
    tree, table = index.read(n), index.read(blocks)
    md5 = lambda data: hashlib.md5(data).digest()
    pair = md5(tree) + md5(table)
    require(index.read(48) == pair + md5(header + tree + table + pair)
            and index.read(21) == struct.pack("<5I", magic, 1, 0, 0, 0), "Invalid VPK index")
    for i, (archive, offset, length, digest) in enumerate(struct.iter_unpack("<III16s", table)):
        require(archive == 0 and offset == i*MIB and length == min(MIB, size-offset)
                and md5(payload.read(length)) == digest, "Mixed VPK chunks")
    require(not payload.read(1))
    pos = 0
    resources = {}

    def word():
        nonlocal pos
        end = tree.index(b"\0", pos)
        value = tree[pos:end].decode("utf8")
        pos = end + 1
        return value

    while ext := word():
        while folder := word():
            while name := word():
                key = (folder + "/" if folder != " " else "") + name + "." + ext
                crc, preload, archive, offset, length, marker = struct.unpack_from("<IHHIIH", tree, pos)
                pos += 18
                require((preload, archive, marker) == (0, 0, 65535) and key not in resources
                        and offset+length <= size and len(resources) < 50000, "Invalid VPK entry")
                resources[key] = (offset, length, crc)
    require(pos == n)
    script, level = f"scripts/vsem_{kind}.vjs_c", f"maps/vsem_{kind}.vpk"
    require({script, level} <= resources.keys(), "Wrong VPK component")
    payload.seek(0)
    for key, (offset, length, crc) in sorted(resources.items(), key=lambda item: item[1][0]):
        require(payload.tell() == offset)
        seen, tail, checksum, digest = False, b"", 0, hashlib.sha256()
        remaining = length
        while remaining:
            buf = payload.read(min(remaining, MIB))
            require(buf)
            checksum = zlib.crc32(buf, checksum)
            digest.update(buf)
            remaining -= len(buf)
            if key == script and kind == "movement":
                require(b"map_workshop" not in tail + buf, "Workshop MOVEMENT is not a local build")
                seen |= b"exec vsem_trio/" in tail + buf
                tail = buf[-32:]
        require(crc == checksum, "Invalid VPK resource CRC")
        if key == script and kind == "movement":
            require(seen, "Run prepare.py --local before compiling")
        if key == level and kind == "museum":
            require(files["game:maps/vsem_museum.vpk"] == dict(size=length, sha256=digest.hexdigest()),
                    "Museum map differs from its resource pack")
    require(payload.tell() == size)


def manifest(kind, number, files):
    version(number)
    rows = []
    for key, source in layout(kind).items():
        root, path = key.split(":")
        entry = dict(root=root, path=path)
        if path.endswith(".cfg"):
            entry.update(generator=source)
        else:
            entry.update(source=source, **signature(files[key]))
        rows.append(entry)
    obj = dict(schema=1, component=kind, target="local", version=number, files=rows)
    obj["build_id"] = sha(encode(obj))
    return obj


def release(kind, opener, number=None):
    """Rebuild the canonical document from the whitelist before comparing input."""
    raw = None
    if number is None:
        with opener("release.json") as stream:
            raw = stream.read(MIB+1)
        obj = decode(raw)
        fields(obj, "schema component version target build_id files")
        number = obj["version"]
    names = layout(kind)
    files = {}
    for key, src in names.items():
        if key.endswith(".vpk"):
            with opener(src) as stream:
                files[key] = hash_stream(stream)
    prefix = f"store:{kind}/{kind}"
    with opener(names[prefix+".vpk"]) as idx, opener(names[prefix+"_000.vpk"]) as chunk:
        check_split(kind, idx, chunk, files)
    document = manifest(kind, number, files)
    if raw is not None:
        require(raw == encode(document), "release.json does not match this local build")
    return document, files


def write_manifest(kind, source, number):
    source = canonical(source, True)
    doc, _ = release(kind, lambda name: reader(source / name), number)
    require(not inspect(source / "release.json"), "Manifest already exists")
    with (source / "release.json").open("xb") as f:
        f.write(encode(doc))


def zip_names(z):
    seen = set()
    total = 0
    require(0 < len(z.filelist) <= 8192)
    for entry in z.filelist:
        name = entry.filename
        mode = stat.S_IFMT(entry.external_attr >> 16)
        require(name == entry.orig_filename and len(name) <= 512 and not entry.is_dir()
                and mode in (0, stat.S_IFREG) and not entry.external_attr & 0x400
                and entry.compress_type in (0, 8) and not entry.flag_bits & 1
                and name.casefold() not in seen and entry.file_size <= LIMIT, "Unsafe ZIP entry")
        for part in name.split("/"):
            segment(part)
        total += entry.file_size
        require(total <= 2 * LIMIT, "Archive too large")
        seen.add(name.casefold())
    return z.namelist()


def legacy(kind, path, catalog):
    with reader(path) as f:
        digest = hash_stream(f)["sha256"]
        number = next((v for v, h in catalog[kind].items() if h == digest), None)
        require(number, "Unknown legacy ZIP digest")
        with zipfile.ZipFile(f) as z:
            prefix = f"vsem-{kind}-{number}/compiled/"
            names = zip_names(z)
            files = {}
            for key, src in layout(kind).items():
                if key.endswith(".vpk"):
                    require(prefix + src in names, "Incomplete legacy ZIP")
                    with z.open(prefix + src) as stream:
                        files[key] = hash_stream(stream)
        f.seek(0)
        require(hash_stream(f)["sha256"] == digest)
    return manifest(kind, number, files), files


# Pure state validation and planning. A component always acquires/releases a whole set.
def empty(roots):
    return dict(schema=1, generation=0, last_txid=None, roots=roots, packages={}, files={})


def validate_state(state, roots):
    fields(state, "schema generation last_txid roots packages files")
    n = state["generation"]
    require(type(n) is int and 0 <= n < 2**63 and state["roots"] == roots, "Wrong roots or generation")
    if not n:
        require(state == empty(roots))
        return
    token(state["last_txid"], 32)
    packages, files = state["packages"], state["files"]
    require(type(packages) is dict and type(files) is dict)
    expected = {}
    for owner, pkg in packages.items():
        require(owner in {f"{role}:{k}" for k in KINDS for role in ("standalone", "trio")})
        kind = owner.split(":")[1]
        fields(pkg, "version build_id manifest_sha256 paths")
        version(pkg["version"])
        token(pkg["build_id"])
        token(pkg["manifest_sha256"])
        require(any(pkg["paths"] == sorted(form) for form in formats(kind)), "Invalid component paths")
        for key in pkg["paths"]:
            expected.setdefault(key, []).append(owner)
            require(key in files)
            if key.endswith(".cfg"):
                require(signature(files[key]) == fingerprint(cfg(kind, key, Path(roots["store"]))),
                        "Unexpected configuration digest")
        if pkg["paths"] == sorted(layout(kind)):
            doc = manifest(kind, pkg["version"], files)
            require(pkg["build_id"] == doc["build_id"] and pkg["manifest_sha256"] == sha(encode(doc)),
                    "Inconsistent package fingerprint")
    require(expected.keys() == files.keys(), "Unexpected file record")
    for key, owners in expected.items():
        entry = files[key]
        fields(entry, "size sha256 owners origin")
        signature(entry)
        require(entry["owners"] == sorted(owners) and entry["origin"] in ("created", "adopted", "external"),
                f"Ownership mismatch: {key}")


def package(doc, files):
    return dict(version=doc["version"], build_id=doc["build_id"],
                manifest_sha256=sha(encode(doc)), paths=sorted(files))


def plan(kind, operation, old, live, pkg=None, targets=None, ownership=None, role="standalone"):
    owner = role + ":" + kind
    other = ("trio:" if role == "standalone" else "standalone:") + kind
    new = copy.deepcopy(old)
    packages, files = new["packages"], new["files"]
    current = packages.get(owner)
    targets = targets or {}
    adopt = operation == "adopt"
    if adopt:
        require(not current and ownership in ("standalone", "shared", "external"),
                "Already managed or missing ownership confirmation", 3)
        require(other not in packages or ownership == "shared", "Known Trio owner", 3)
    elif operation == "update":
        require(current, "No registered installation to update", 3)
        require(pkg == current or version(pkg["version"]) > version(current["version"]),
                "Downgrade or another build with the same version", 3)
    elif operation == "install":
        require(not current or pkg == current, "Already installed. Use --update for a newer build", 3)
    else:
        require(operation == "remove")
    if other in packages and pkg:
        require(packages[other]["paths"] == pkg["paths"], f"Shared component with {other}", 3)
    keys = set(current["paths"] if current else []) | targets.keys()
    for key in keys:
        prev = files.get(key)
        actual, want = live[key], targets.get(key)
        if prev:
            require(actual == signature(prev), f"LIVE differs from OLD: {key}", 3)
        elif actual is not None and not adopt:
            raise Error(f"UNMANAGED: {key}", 3)
        if adopt:
            require(want is not None and actual == want, f"Legacy file missing or changed: {key}", 3)
        if want is None:
            prev["owners"].remove(owner)
            if not prev["owners"]:
                del files[key]
            continue
        if prev and want != actual:
            require(operation == "update" and prev["owners"] == [owner] and prev["origin"] != "external",
                    f"Cannot replace {key}, owners {prev['owners']} ({prev['origin']})", 3)
        origin = prev["origin"] if prev else ("adopted" if adopt else "created")
        if ownership == "external":
            origin = "external"
        owners = set(prev["owners"] if prev else []) | {owner}
        if ownership == "shared":
            owners.add(other)
        files[key] = dict(**want, owners=sorted(owners), origin=origin)
    if pkg:
        packages[owner] = pkg
        if ownership == "shared":
            packages.setdefault(other, pkg)
    else:
        packages.pop(owner, None)
    return new


def affected(kind, old, new):
    return sorted((old["files"].keys() | new["files"].keys()) & allowed(kind).keys(),
                  key=lambda k: (k.endswith(".cfg"), k))


def actions(kind, old, new, live, reverse=None):
    result = {}
    for key in affected(kind, old, new):
        before = live[key]
        after = signature(new["files"].get(key))
        if reverse is not None:
            after = reverse[key]["before"]
        elif not after and old["files"][key]["origin"] == "external":
            after = before
        action = ("keep" if before == after else "create" if not before else
                  "remove" if not after else "replace")
        result[key] = dict(before=before, after=after, action=action,
                           backup=sha(key.encode())+".bak" if before else None)
    return result


def validate_record(record, roots):
    fields(record, "schema txid utc initiator operation before after ops")
    tx = token(record["txid"], 32)
    require(record["initiator"] in ["standalone:"+k for k in KINDS] + ["trio:"+k for k in KINDS])
    kind = record["initiator"].split(":")[1]
    datetime.strptime(record["utc"], "%Y-%m-%dT%H:%M:%SZ")
    old, new, ops = record["before"], record["after"], record["ops"]
    for state in old, new:
        validate_state(state, roots)
    require(new["last_txid"] == tx and old["generation"]+1 == new["generation"])
    require(record["operation"] in ("install", "adopt", "remove", "update", "rollback"))
    for table in ("files", "packages"):
        def foreign(state):
            return {k: v for k, v in state[table].items()
                    if not (k in allowed(kind) if table == "files" else k.endswith(":"+kind))}
        require(foreign(old) == foreign(new), "Transaction affects another component")
    require(type(ops) is dict and ops and set(ops) == set(affected(kind, old, new)))
    for k, op in ops.items():
        fields(op, "before after action backup meta")
        b, a = op["before"], op["after"]
        require(b == signature(b) and a == signature(a) and (a or b))
        require(op["action"] == ("keep" if b == a else "create" if not b else
                                 "remove" if not a else "replace"))
        require(op["backup"] == (sha(k.encode())+".bak" if b else None))
        if b:
            meta = op["meta"]
            fields(meta, "id mtime mode")
            valid_id(meta["id"])
            require(type(meta["mtime"]) is int and 0 <= meta["mtime"] < 2**63
                    and type(meta["mode"]) is int and 0 <= meta["mode"] <= 0o777)
        else:
            require(op["meta"] is None)
        for state, value in ((old, b), (new, a)):
            require(signature(state["files"][k]) == value if k in state["files"]
                    else value is None or a == b, f"Unrelated backup entry: {k}")
        if k in old["files"] and old["files"][k]["origin"] == "external":
            require(a == b)
    # A valid checksum does not authorize changes of ownership. Replay the pure
    # planner on the two snapshots before accepting an inverse plan.
    operation = record["operation"]
    if operation != "rollback":
        owner = record["initiator"]
        role = owner.split(":")[0]
        pkg = new["packages"].get(owner)
        require(bool(pkg) == (operation != "remove"))
        actual = {k: op["before"] for k, op in ops.items()}
        targets = {k: ops[k]["after"] for k in pkg["paths"]} if pkg else {}
        ownership = None
        if operation == "adopt":
            first = new["files"][pkg["paths"][0]]
            ownership = ("shared" if len(first["owners"]) == 2 else
                         "external" if first["origin"] == "external" else "standalone")
        expected = plan(kind, operation, old, actual, pkg, targets, ownership, role)
        require(expected != old and expected["files"] == new["files"] and
                expected["packages"] == new["packages"], "Invalid ownership transition")
        for k, op in actions(kind, old, new, actual).items():
            require(dict(op, meta=ops[k]["meta"]) == ops[k], "Invalid backup operation")
    return kind


def validate_inverse(rec, previous):
    if rec["operation"] != "rollback":
        return
    require(previous and rec["before"] == previous["after"]
            and previous["initiator"] == rec["initiator"]
            and rec["ops"].keys() == previous["ops"].keys(), "Wrong rollback reference")
    for key in ("files", "packages"):
        require(rec["after"][key] == previous["before"][key], "Wrong rollback snapshot")
    for k, op in rec["ops"].items():
        prior = previous["ops"][k]
        require(op["before"] == prior["after"] and op["after"] == prior["before"],
                "Invalid inverse operation")


def valid_id(value):
    require(type(value) is list and len(value) == 2 and
            all(type(n) is int and 0 <= n < 2**128 for n in value))


# Windows coordination, independent of the extracted release and Windows session.
@contextlib.contextmanager
def mutex(name=r"Global\VSEM.TrioInstaller.v1"):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.restype = ctypes.c_void_p
    # A single machine-wide lock includes overlapping and as-yet nonexistent roots.
    handle = ctypes.c_void_p(kernel.CreateMutexW(None, False, name))
    require(handle.value, "Installer lock unavailable", 5)
    try:
        require(kernel.WaitForSingleObject(handle, 0) in (0, 0x80), "Installer busy", 5)
        try:
            yield
        finally:
            kernel.ReleaseMutex(handle)
    finally:
        kernel.CloseHandle(handle)


def delete_access(path):
    """Check DELETE access and sharing before staging a replacement or removal."""
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateFileW.restype = ctypes.c_void_p
    # DELETE, share read/write/delete, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT
    h = kernel.CreateFileW(str(path), 0x10000, 7, None, 3, 0x200000, None)
    require(h not in (None, ctypes.c_void_p(-1).value), f"Busy or protected: {path}", 5)
    kernel.CloseHandle(ctypes.c_void_p(h))


def registry():
    path = ctypes.create_unicode_buffer(32768)
    require(ctypes.windll.shell32.SHGetFolderPathW(None, 35, None, 0, path) == 0,
            "ProgramData unavailable", 5)
    return Path(path.value) / "VSEM/TrioInstaller"


def principal():
    """Use the Windows token SID, not an environment-supplied user name."""
    kernel, adv = ctypes.windll.kernel32, ctypes.windll.advapi32
    handle = ctypes.c_void_p()
    require(adv.OpenProcessToken(ctypes.c_void_p(-1), 8, ctypes.byref(handle)), "No Windows token", 5)
    try:
        buf, size = ctypes.create_string_buffer(1024), ctypes.c_ulong()
        require(adv.GetTokenInformation(handle, 1, buf, len(buf), ctypes.byref(size)), "No token SID", 5)
        sid = ctypes.c_void_p.from_buffer(buf)
        return sha(ctypes.string_at(sid, adv.GetLengthSid(sid)))
    finally:
        kernel.CloseHandle(handle)


def sealed(data):
    return encode(dict(data, checksum=sha(encode(data))))


def read_json(p, pins):
    with reader(p, pins) as f:
        raw = f.read(MIB+1)
    obj = decode(raw)
    require(type(obj) is dict and obj.pop("checksum", None) == sha(encode(obj)) and raw == sealed(obj),
            f"Damaged record: {p}")
    return obj


def sync_dir(p):
    if os.name != "nt":
        fd = os.open(p, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def publish(src, dest, replace=False):
    if replace:
        os.replace(src, dest)
    else:
        # On Windows rename refuses an existing destination, including a racing creator.
        require(os.name == "nt", "Windows required", 5)
        os.rename(src, dest)
    sync_dir(dest.parent)


def atomic(path, data, pins, expected=None):
    temp = path.with_name("." + uuid.uuid4().hex + ".tmp")
    require(inspect(path.parent, True, pins) and not inspect(temp, pins=pins))
    created = None
    try:
        with temp.open("xb") as f:
            created = identity(os.fstat(f.fileno()))
            f.write(sealed(data))
            f.flush()
            os.fsync(f.fileno())
        require(read_json(temp, pins) == data)
        info = inspect(path, pins=pins)
        require((hash_file(path, pins)["sha256"] if info else None) == expected,
                f"Metadata changed before commit: {path}", 7)
        publish(temp, path, expected is not None)
    finally:
        if created and (info := inspect(temp, pins=pins)) and identity(info) == created:
            temp.unlink()


def snapshot(p, pins):
    info = inspect(p, pins=pins)
    if info is None:
        return None, None
    digest = hash_file(p, pins) if info.st_size else fingerprint(b"")
    require(identity(inspect(p, pins=pins)) == identity(info), f"File replaced: {p}", 3)
    return digest, dict(id=identity(info), mtime=info.st_mtime_ns, mode=stat.S_IMODE(info.st_mode))


def stamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")



def no_pending_steps(j, ops):
    return (j["intent"] is None and not j["undo"] and not j["reverted"]
            and set(j["done"]) == {k for k, op in ops.items() if op["action"] != "keep"}
            and set(j["stage"]) == {k for k, op in ops.items() if op["action"] in ("create", "replace")})


class Session:
    def __init__(self, kind, args, *, active, base=None, user=None, clock=stamp,
                 event=lambda *args: None, catalog=LEGACY, role="standalone"):
        self.kind, self.args = kind, args
        self.active, self.clock, self.event, self.catalog = active, clock, event, catalog
        self.role, self.owner = role, role + ":" + kind
        self.pins = {}
        self.account = self.environment()
        steam, account = self.account
        self.user = sha(encode([user or principal(), account]))
        root = args.game or steam / "steamapps/common/Counter-Strike Global Offensive"
        game = canonical(root / "game/csgo", True)
        store = canonical(args.store or Path.home() / "VSEM/Trio")
        cfg("museum", "game:cfg/vsem_trio/museum.cfg", store)
        self.base = canonical(base or registry())
        self.paths = dict(game=game, store=store)
        runtime = Path(__file__).resolve().parent
        require(not any(overlaps(runtime, p) for p in (*self.paths.values(), self.base)),
                "Extract the installer outside GAME, STORE and the registry", 3)
        self.roots = {k: str(p) for k, p in self.paths.items()}
        require(not overlaps(game, store) and all(not overlaps(x, self.base) for x in self.paths.values()),
                "Overlapping registry, GAME or STORE", 3)
        for p in (*self.paths.values(), self.base):
            inspect(p, True, self.pins)
        self.home = self.base / sha(encode(self.roots))
        self.state = self.home / "state.json"
        self.payload = {}
        self.restore_meta = {}
        self.history = {}
        self.pending = None

    def environment(self):
        try:
            pair = self.active()
            require(pair[1] and getattr(self, "account", pair) == pair, "Steam account changed", 5)
            return pair
        except Exception as e:
            raise Error(f"Unsafe environment: {e}", 5) from e

    def dest(self, key):
        root, path = key.split(":")
        return self.paths[root] / path

    def read_state(self):
        if not inspect(self.state, pins=self.pins):
            return empty(self.roots)
        data = read_json(self.state, self.pins)
        validate_state(data, self.roots)
        require(data["generation"], "Empty state file")
        return data

    def pair(self):
        return dict(schema=1, roots=self.roots, user=self.user,
                    game_id=identity(inspect(self.paths["game"], True, self.pins)))

    def scan(self):
        if not inspect(self.base, True, self.pins):
            return
        for folder in self.base.iterdir():
            require(inspect(folder, True, self.pins))
            token(folder.name)
            if not inspect(folder / "pair.json", pins=self.pins):
                require(all(re.fullmatch(r"\.[0-9a-f]{32}\.tmp", p.name) for p in folder.iterdir()),
                        "Missing registry binding")
                continue
            doc = read_json(folder / "pair.json", self.pins)
            fields(doc, "schema roots user game_id")
            fields(doc["roots"], "game store")
            token(doc["user"])
            valid_id(doc["game_id"])
            require(folder.name == sha(encode(doc["roots"])), "Corrupt registry index")
            if folder == self.home:
                require(doc == self.pair(), "UNMANAGED: different profile or GAME identity", 3)
            else:
                for name in doc["roots"].values():
                    p = absolute(name)
                    require(str(p) == name and not any(overlaps(p, x) for x in self.paths.values()),
                            "GAME or STORE already bound to another installation", 3)
        if not inspect(self.home, True, self.pins):
            return
        for folder in self.home.iterdir():
            if folder.name in ("pair.json", "state.json") or re.fullmatch(r"\.[0-9a-f]{32}\.tmp", folder.name):
                continue
            token(folder.name, 32)
            require(inspect(folder, True, self.pins))
            journal = folder / "journal.json"
            if not inspect(journal, pins=self.pins):
                # A crash before the initial journal cannot have touched any target.
                require(all(re.fullmatch(r"\.[0-9a-f]{32}\.tmp", x.name) for x in folder.iterdir()),
                        "Transaction journal missing", 7)
                continue
            j = read_json(journal, self.pins)
            self.validate_journal(j, folder.name)
            if j["phase"] == "COMMITTED":
                n = j["record"]["after"]["generation"]
                require(n not in self.history, "Conflicting commit records")
                self.history[n] = j
            elif j["phase"] != "ABORTED":
                require(not self.pending, "Multiple pending transactions", 7)
                self.pending = j
        prev, previous = empty(self.roots), None
        for n in sorted(self.history):
            j = self.history[n]
            require(j["record"]["before"] == prev, "Broken transaction history")
            validate_inverse(j["record"], previous)
            previous = j["record"]
            prev = j["record"]["after"]
        if self.pending:
            require(self.pending["record"]["before"] == prev, "Unknown pending state", 7)
            validate_inverse(self.pending["record"], previous)
        else:
            require(prev == self.read_state(), "Missing or inconsistent state")
            if self.history:
                self.check_dirs(self.history[max(self.history)], committed=True)

    def directories(self, keys):
        result = set()
        for key in keys:
            root = self.paths[key.split(":")[0]]
            p = self.dest(key).parent
            while True:
                result.add(str(p))
                if p == root:
                    break
                p = p.parent
            # Include missing ancestors of STORE, up to the drive, for clean aborts.
            if root == self.paths["store"]:
                result.update(str(x) for x in root.parents if x != Path(x.anchor))
        return result

    def validate_journal(self, j, tx):
        fields(j, "schema phase record dirs created stage undo intent done reverted resume")
        record = j["record"]
        kind = validate_record(record, self.roots)
        require(record["txid"] == tx)
        phases = ("PREPARING", "PREPARED", "APPLYING", "VERIFIED", "COMMITTED", "ABORTED")
        require(j["phase"] in (*phases, "NEEDS_RECOVERY") and j["resume"] in phases)
        require(j["phase"] == j["resume"] or j["phase"] == "NEEDS_RECOVERY")
        require(type(j["dirs"]) is dict and set(j["dirs"]) == self.directories(record["ops"]))
        require(type(j["created"]) is dict and j["created"].keys() <= j["dirs"].keys())
        for name, fid in j["dirs"].items():
            if fid is not None:
                valid_id(fid)
            if name in j["created"]:
                require(fid is None)
                valid_id(j["created"][name])
        ops = record["ops"]
        for table in ("stage", "undo"):
            require(type(j[table]) is dict and j[table].keys() <= ops.keys())
            for k, fid in j[table].items():
                require(ops[k]["action"] in (("replace",) if table == "undo" else ("create", "replace")))
                valid_id(fid)
        require(type(j["done"]) is list and len(j["done"]) == len(set(j["done"]))
                and set(j["done"]) <= ops.keys())
        require(type(j["reverted"]) is list and len(j["reverted"]) == len(set(j["reverted"]))
                and set(j["reverted"]) <= ops.keys())
        require(j["intent"] is None or j["intent"] in (*ops, *j["dirs"], "state"))
        if j["phase"] == "COMMITTED":
            require(no_pending_steps(j, ops), "Incomplete committed journal")
        return kind

    def check_dirs(self, j, committed=False):
        for name, original in j["dirs"].items():
            expected = original or j["created"].get(name)
            info = inspect(Path(name), True, self.pins)
            if info:
                require(identity(info) == expected, f"Unknown directory: {name}", 7)
            else:
                require(not original and not committed, f"Missing directory: {name}", 7)

    def backup(self, record, verify=True):
        folder = self.home / record["txid"]
        require(read_json(folder / "backup.json", self.pins) == record, "Backup record changed")
        if verify:
            for k, op in record["ops"].items():
                if op["before"]:
                    require(hash_file(folder / op["backup"], self.pins) == op["before"],
                            f"Damaged backup: {k}")
        return folder

    def inputs(self):
        args = self.args
        if args.adopt:
            doc, data = legacy(self.kind, absolute(args.legacy_zip), self.catalog)
        else:
            source = canonical(args.source, True)
            require(not any(overlaps(source, p) for p in (*self.paths.values(), self.base)),
                    "Source overlaps installation")
            doc, data = release(self.kind, lambda name: reader(source / name, self.pins))
            self.payload = {k: source / layout(self.kind)[k] for k in data}
        for key in layout(self.kind):
            if key.endswith(".cfg"):
                content = cfg(self.kind, key, self.paths["store"])
                self.payload[key] = content
                data[key] = fingerprint(content)
        return package(doc, data), data

    def observe(self, keys):
        live, meta = {}, {}
        for k in sorted(keys):
            live[k], meta[k] = snapshot(self.dest(k), self.pins)
        return live, meta

    def verify(self, state, exceptions=()):
        for k, entry in state["files"].items():
            if k not in exceptions:
                require(snapshot(self.dest(k), self.pins)[0] == signature(entry),
                        f"Missing or modified: {k}", 3)

    def rollback(self, old, live, meta):
        txid = token(self.args.rollback, 32)
        require(old["last_txid"] == txid, "Only the latest transaction can be rolled back", 3)
        prior = self.history[old["generation"]]
        rec = prior["record"]
        require(rec["after"] == old and rec["initiator"] == self.owner, "Wrong rollback owner", 3)
        folder = self.backup(rec)
        for key, op in rec["ops"].items():
            require(live[key] == op["after"], f"Rollback conflict: {key}", 3)
            if op["after"]:
                fid = prior["stage"].get(key) or op["meta"]["id"]
                require(meta[key]["id"] == fid, f"Replaced after commit: {key}", 3)
            if op["before"]:
                self.payload[key] = folder / op["backup"]
                self.restore_meta[key] = op["meta"]
        return copy.deepcopy(rec["before"]), rec["ops"]

    def run(self):
        args = self.args
        print(self.owner, self.roots, "registry", self.home)
        self.scan()
        if self.pending:
            require(args.recover, f"Pending {self.pending['record']['txid']}. Run --recover", 7)
            self.j = self.pending
            self.j_digest = sha(sealed(self.j))
            self.tx = self.home / self.j["record"]["txid"]
            try:
                self.reconcile(args.dry_run)
            except BaseException as e:
                raise Error(f"NEEDS_RECOVERY: {e}", 7) from e
            return
        if args.recover:
            print("No pending transaction")
            return
        old = self.read_state()
        print("Generation", old["generation"], "last", old["last_txid"])
        for owner, pkg in old["packages"].items():
            print(owner, pkg["version"], pkg["build_id"])
        if args.list_backups:
            for n in sorted(self.history):
                r = self.history[n]["record"]
                print(r["txid"], r["utc"], r["initiator"], r["operation"],
                      [s["packages"].get(r["initiator"], {}).get("version") for s in (r["before"], r["after"])],
                      sum(o["before"]["size"] for o in r["ops"].values() if o["before"]), "bytes")
            return
        live, meta = self.observe(allowed(self.kind))
        if args.status or args.verify:
            conflicts = []
            for k, sig in live.items():
                info = old["files"].get(k)
                label = ("UNMANAGED" if not info and sig else "MISSING" if info and not sig else
                         "CHANGED" if signature(info) != sig else "OK" if sig else "absent")
                print(label, k, sig and sig["size"], info and info["owners"], info and info["origin"])
                if label not in ("OK", "absent"):
                    conflicts.append(k)
            require(not conflicts, "Conflicts: " + ", ".join(conflicts), 3)
            if args.verify:
                require(self.owner in old["packages"], "Component is not installed", 3)
            return
        self.verify(old)
        reverse = None
        if args.rollback is not None:
            operation = "rollback"
            new, reverse = self.rollback(old, live, meta)
        else:
            operation = "remove" if args.remove else "update" if args.update else "adopt" if args.adopt else "install"
            if args.remove:
                require(not any(v and k not in old["files"] for k, v in live.items()), "UNMANAGED", 3)
            pkg, targets = (None, {}) if args.remove else self.inputs()
            new = plan(self.kind, operation, old, live, pkg, targets, args.ownership, self.role)
        print(operation, "target", new["packages"].get(self.owner, {}).get("version"))
        if old == new:
            print("No changes")
            return
        ops = actions(self.kind, old, new, live, reverse)
        for k, op in ops.items():
            op["meta"] = meta[k]
            print(op["action"], k, (op["before"] or {}).get("size"), "->",
                  (op["after"] or {}).get("size"), new["files"].get(k, {}).get("owners", []))
        txid = uuid.uuid4().hex
        new.update(generation=old["generation"]+1, last_txid=txid)
        rec = dict(schema=1, operation=operation, txid=txid, utc=self.clock(),
                   initiator=self.owner, before=old, after=new, ops=ops)
        validate_record(rec, self.roots)
        if reverse:
            validate_inverse(rec, self.history[old["generation"]]["record"])
        self.preflight(rec)
        if not args.dry_run:
            self.event("planned", txid)
            self.environment()
            self.transact(rec)
            print("Committed", txid)
            if self.owner in new["packages"]:
                print("exec vsem_trio/" + self.kind)

    def preflight(self, rec):
        volumes = {}

        def reserve(path, size):
            while not inspect(path, True, self.pins):
                path = path.parent
                if path == Path(path.anchor):
                    break
            require(os.access(path, os.W_OK), f"Not writable: {path}", 5)
            item = volumes.setdefault(path.stat().st_dev, [path, 0])
            item[1] += size

        reserve(self.base, 4*MIB)
        for k, op in rec["ops"].items():
            before = (op["before"] or {}).get("size", 0)
            after = (op["after"] or {}).get("size", 0)
            reserve(self.base, before+4096)
            if op["action"] != "keep":
                p = self.dest(k)
                if before:
                    require(os.access(p, os.W_OK), f"Read-only: {p}", 5)
                    delete_access(p)
                reserve(p.parent, before+after+8192)
        for path, required in volumes.values():
            require(shutil.disk_usage(path).free >= required, f"Insufficient free space on {path.drive}", 6)


    def save(self, phase=None, intent=None, initial=False):
        self.j["intent"] = intent
        if phase:
            self.j["phase"] = phase
            if phase != "NEEDS_RECOVERY":
                self.j["resume"] = phase
        atomic(self.tx / "journal.json", self.j, self.pins, None if initial else self.j_digest)
        self.j_digest = sha(sealed(self.j))

    def temp(self, k, suffix):
        p = self.dest(k)
        return p.with_name(f".{p.name}.{self.tx.name}.{suffix}")

    def check_original(self, k, op):
        require(snapshot(self.dest(k), self.pins) == (op["before"], op["meta"]),
                f"Changed since planning: {k}", 3)

    def copy_file(self, k, src, target, expected, table=None, meta=None):
        self.environment()
        require(not inspect(target, pins=self.pins), f"Unexpected file: {target}", 3)
        with (io.BytesIO(src) if isinstance(src, bytes) else reader(src, self.pins)) as source:
            with target.open("xb") as out:
                fid = identity(os.fstat(out.fileno()))
                if table:
                    self.j[table][k] = fid
                    self.save(intent=k)
                while block := source.read(MIB):
                    require(out.write(block) == len(block), "Short write", 6)
                    self.event(table or "backup", k)
                out.flush()
                os.fsync(out.fileno())
        require(identity(inspect(target, pins=self.pins)) == fid and
                hash_file(target, self.pins) == expected, f"Copy verification failed: {k}", 6)
        if meta:
            os.utime(target, ns=(meta["mtime"], meta["mtime"]))
            os.chmod(target, meta["mode"])
        sync_dir(target.parent)

    def transact(self, rec):
        ops = rec["ops"]
        self.tx = self.home / rec["txid"]
        for k, op in ops.items():
            self.check_original(k, op)
        require(self.read_state() == rec["before"], "State changed during planning", 3)
        if not inspect(self.home, True, self.pins):
            self.home.mkdir(parents=True)
        if not inspect(self.home / "pair.json", pins=self.pins):
            atomic(self.home / "pair.json", self.pair(), self.pins)
        require(read_json(self.home / "pair.json", self.pins) == self.pair())
        self.tx.mkdir()
        dirs = {}
        for name in self.directories(ops):
            info = inspect(Path(name), True, self.pins)
            dirs[name] = identity(info) if info else None
        self.j = dict(schema=1, record=rec, dirs=dirs, created={}, stage={}, undo={}, done=[], reverted=[],
                      phase="PREPARING", intent=None, resume="PREPARING")
        self.validate_journal(self.j, rec["txid"])
        self.save(initial=True)
        try:
            self.event("PREPARING", None)
            for k, op in ops.items():
                self.check_original(k, op)
                if op["before"]:
                    self.save(intent=k)
                    self.copy_file(k, self.dest(k), self.tx / op["backup"], op["before"])
            atomic(self.tx / "backup.json", rec, self.pins)
            self.backup(rec)
            for name in sorted(dirs, key=len):
                if dirs[name] is None:
                    self.save(intent=name)
                    self.environment()
                    p = Path(name)
                    require(not inspect(p, True, self.pins), f"Directory appeared: {p}", 3)
                    p.mkdir()
                    self.j["created"][name] = identity(inspect(p, True, self.pins))
                    self.save()
            for k, op in ops.items():
                if op["action"] in ("create", "replace"):
                    self.save(intent=k)
                    self.check_original(k, op)
                    self.copy_file(k, self.payload[k], self.temp(k, "stage"), op["after"],
                                   "stage", self.restore_meta.get(k))
            self.save("PREPARED")
            self.event("PREPARED", None)
            self.check_dirs(self.j, True)
            self.backup(rec)
            for k, op in ops.items():
                self.check_original(k, op)
            self.save("APPLYING")
            for k, op in ops.items():
                if op["action"] == "keep":
                    continue
                self.save(intent=k)
                self.event("before_apply", k)
                self.environment()
                target = self.dest(k)
                if op["action"] == "remove":
                    hold = self.temp(k, "hold")
                    require(not inspect(hold, pins=self.pins))
                    self.check_original(k, op)
                    publish(target, hold)
                else:
                    stage = self.temp(k, "stage")
                    self.match(stage, op["after"], self.j["stage"][k])
                    self.check_original(k, op)
                    publish(stage, target, op["action"] == "replace")
                self.event("after_apply", k)
                self.j["done"].append(k)
                self.save()
            self.event("verify", None)
            self.check_result(rec, True)
            self.backup(rec)
            self.save("VERIFIED", "state")
            self.event("before_state", None)
            self.environment()
            self.check_result(rec, True)
            require(self.read_state() == rec["before"], "State changed", 7)
            prior = sha(sealed(rec["before"])) if rec["before"]["generation"] else None
            atomic(self.state, rec["after"], self.pins, prior)
            self.event("after_state", None)
            self.reconcile(False)
        except BaseException as failure:
            try:
                # MoveFileEx may translate an open destination into ACCESS_DENIED.
                if getattr(failure, "winerror", None) in (5, 32, 33):
                    raise Error(f"File in use: {failure}", 7)
                self.reconcile(False)
            except BaseException as problem:
                try:
                    self.save("NEEDS_RECOVERY", self.j["intent"])
                except BaseException:
                    pass  # The last durable intent still blocks the next transaction.
                raise Error(f"NEEDS_RECOVERY: {problem}. Run --recover", 7) from failure
            if self.j["phase"] != "COMMITTED":
                raise Error(f"Aborted, original files verified: {failure}", 6) from failure

    def match(self, path, sig, fid):
        info = inspect(path, pins=self.pins)
        require(info and identity(info) == fid and hash_file(path, self.pins) == sig,
                f"Unexpected bytes or identity: {path}", 7)

    def check_result(self, rec, after):
        self.verify(rec["after" if after else "before"], rec["ops"])
        for k, op in rec["ops"].items():
            p = self.dest(k)
            expected = op["after" if after else "before"]
            if expected is None:
                require(not inspect(p, pins=self.pins), f"Unexpected file: {k}", 7)
            else:
                fid = (self.j["stage"] if after else self.j["undo"]).get(k)
                if not fid or op["action"] == "keep":
                    fid = op["meta"]["id"]
                self.match(p, expected, fid)

    def classify(self, k, op, committed):
        """Classify an interrupted rename by identities as well as hashes."""
        p = self.dest(k)
        stage, undo, hold = (self.temp(k, suffix) for suffix in ("stage", "undo", "hold"))
        a, b = op["after"], op["before"]
        original = op["meta"]["id"] if b else None
        staged, restored = self.j["stage"].get(k), self.j["undo"].get(k)
        for tmp, fid in ((stage, staged), (undo, restored)):
            info = inspect(tmp, pins=self.pins)
            require(not info or identity(info) == fid, f"Unknown temporary file: {tmp}", 7)
        quarantine = inspect(hold, pins=self.pins)
        if quarantine:
            require(op["action"] == "remove")
            self.match(hold, b, original)
        observed, meta = snapshot(p, self.pins)
        fid = meta and meta["id"]
        if observed == b and (fid == original or (restored and fid == restored)):
            require(not quarantine, f"Both original and quarantine exist: {k}", 7)
            if op["action"] == "create" and self.j["resume"] in ("APPLYING", "VERIFIED"):
                require(inspect(stage, pins=self.pins) or k in self.j["reverted"],
                        f"New file disappeared unexpectedly: {k}", 7)
            applied = False
        elif observed == a and ((a and fid == staged and not inspect(stage, pins=self.pins))
                                or (a is None and (quarantine or committed))):
            applied = True
        else:
            raise Error(f"Unknown, changed or missing file: {k}", 7)
        if committed:
            require(applied or op["action"] == "keep", f"Inconsistent committed path: {k}", 7)
        return applied

    def cleanup_temp(self, k, suffix):
        temp = self.temp(k, suffix)
        info = inspect(temp, pins=self.pins)
        if info:
            self.environment()
            op = self.j["record"]["ops"][k]
            if suffix == "hold":
                self.match(temp, op["before"], op["meta"]["id"])
            else:
                require(identity(inspect(temp, pins=self.pins)) == self.j[suffix].get(k))
            temp.unlink()
            sync_dir(temp.parent)

    def reconcile(self, dry):
        j = self.j
        rec = j["record"]
        self.validate_journal(j, self.tx.name)
        state = self.read_state()
        committed = state == rec["after"]
        require(committed or state == rec["before"], "Unknown state at recovery", 7)
        require(not committed or j["resume"] in ("VERIFIED", "COMMITTED"), "Unexpected commit", 7)
        self.check_dirs(j, committed)
        self.verify(state, rec["ops"])
        if j["resume"] != "PREPARING" or inspect(self.tx / "backup.json", pins=self.pins):
            self.backup(rec)
        order = affected(rec["initiator"].split(":")[1], rec["before"], rec["after"])
        applied = []
        for k in order:
            op = rec["ops"][k]
            if self.classify(k, op, committed):
                require(j["resume"] in ("APPLYING", "VERIFIED", "COMMITTED"))
                applied.append(k)
            if not committed and op["action"] != "keep" and inspect(self.dest(k), pins=self.pins):
                delete_access(self.dest(k))
            for suffix in ("stage", "hold", "undo"):
                p = self.temp(k, suffix)
                if inspect(p, pins=self.pins):
                    delete_access(p)
        print("Finalize" if committed else "Restore", self.tx.name, "applied", applied)
        if dry:
            return
        self.environment()
        for k in reversed(order):
            op = rec["ops"][k]
            if op["action"] == "keep" or (committed and op["action"] != "remove"):
                continue
            self.save(intent=k)
            if k in applied and not committed:
                self.event("undo_start", k)
                p = self.dest(k)
                action = op["action"]
                if action == "replace":
                    self.cleanup_temp(k, "undo")
                    self.copy_file(k, self.tx / op["backup"], self.temp(k, "undo"),
                                   op["before"], "undo", op["meta"])
                self.environment()
                require(self.classify(k, op, False), f"Target changed: {k}", 7)
                if action == "replace":
                    undo = self.temp(k, "undo")
                    self.match(undo, op["before"], j["undo"][k])
                    publish(undo, p, True)
                elif action == "create":
                    publish(p, self.temp(k, "stage"))
                elif action == "remove":
                    publish(self.temp(k, "hold"), p)
                self.event("undo_end", k)
            if not committed and k not in j["reverted"]:
                j["reverted"].append(k)
                self.save(intent=k)
            for suffix in ("stage", "undo", "hold"):
                self.cleanup_temp(k, suffix)
            self.save()
        self.check_result(rec, committed)
        if not committed:
            for name in sorted(j["created"], key=len, reverse=True):
                p = Path(name)
                if info := inspect(p, True, self.pins):
                    require(identity(info) == j["created"][name])
                    if not any(p.iterdir()):
                        self.environment()
                        self.save(intent=name)
                        p.rmdir()
                        self.pins.pop(name, None)
        require(self.read_state() == state, "State changed during recovery", 7)
        self.save("COMMITTED" if committed else "ABORTED")


def main(kind, argv=None, *, active, lock=mutex, **options):
    parser = argparse.ArgumentParser(description="VSEM local " + kind, allow_abbrev=False)
    parser.add_argument("--source", type=Path, default=Path(__file__).absolute().parent / "compiled")
    parser.add_argument("--game", type=Path)
    parser.add_argument("--store", type=Path)
    group = parser.add_mutually_exclusive_group()
    for flag in ("status", "verify", "update", "adopt", "remove", "list-backups", "recover"):
        group.add_argument("--" + flag, action="store_true")
    group.add_argument("--rollback", metavar="TXID")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--legacy-zip", type=Path)
    parser.add_argument("--ownership", choices=("standalone", "shared", "external"))
    args = parser.parse_args(argv)
    if args.adopt != bool(args.legacy_zip) or args.adopt != bool(args.ownership):
        parser.error("--adopt requires --legacy-zip and --ownership together")
    if args.dry_run and (args.status or args.verify or args.list_backups):
        parser.error("This operation is already read-only")
    try:
        with lock():
            Session(kind, args, active=active, **options).run()
        return 0
    except Error as e:
        print(e, file=sys.stderr)
        return e.code
    except (OSError, KeyboardInterrupt) as e:
        print(f"I/O interrupted: {e}", file=sys.stderr)
        return 6
    except (ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError,
            zipfile.BadZipFile, struct.error, zlib.error) as e:
        print(f"Invalid package or state: {e}", file=sys.stderr)
        return 4
