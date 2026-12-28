"""Read the active Steam account's CS2 video fields and current Windows display modes."""

from __future__ import annotations

import ctypes as c
import hashlib
import mmap
import re
import stat
import struct
from pathlib import Path


class GuardError(Exception):
    pass


def check(ok, message):
    if not ok:
        raise GuardError(message)


APP = b"userlocalconfigstore/software/valve/steam/apps/730".split(b"/")
VARS = set(
    b"""
fps_max fps_max_ui fps_max_tools battery_saver engine_low_latency_sleep_after_client_tick
r_fullscreen_gamma r_vsync r_low_latency r_drawtracers_firstperson
r_player_visibility_mode r_csgo_mboit_force_mboit r_csgo_water_effects
r_csgo_water_fancy r_csgo_shadows r_dynamic r_texturefilteringquality
r_particle_timescale r_show_build_info mat_vsync mat_queue_mode
setting.fullscreen setting.nowindowborder setting.defaultres setting.defaultresheight
""".split()
)
VALUE_FLAGS = set(
    b"""
-w -width -h -height -refresh -freq -refreshrate -adapter -monitor -display
-x -y -dxlevel -msaa +fps_max +fps_max_ui +fps_max_tools +r_fullscreen_gamma
+mat_setvideomode +mat_vsync +r_vsync +engine_low_latency_sleep_after_client_tick
""".split()
)
SWITCHES = set(
    b"""
-fullscreen -full -windowed -window -sw -noborder -borderless -startwindowed
-vulkan -dx11 -d3d11 -safe -autoconfig -novid -nojoy -tools -workshop -hammer
-insecure -vconsole -console -allow_third_party_software -high -noaafonts
""".split()
)
NUMBER = re.compile(
    rb"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|true|false", re.IGNORECASE
)
GAME_TOOLS = {
    "cs2.exe",
    "hammer.exe",
    "cs2_workshop_tools.exe",
    "cs2_workshop.exe",
    "csgo.exe",
    "workshopmanager.exe",
    "workshop_manager.exe",
    "vconsole2.exe",
}


PART = re.compile(rb'(?:(?:\\"|")(?:[^"\\]|\\(?!"))*(?:\\"|")|[^\s"]+)')
KNOWN = re.compile(b"|".join(map(re.escape, SWITCHES | VALUE_FLAGS)), re.IGNORECASE)


def launch_fields(raw, start=0, stop=None, *, strict=False):
    """Expose known switches/numeric graphics only. Never record opaque values."""
    # The value comes exclusively from 730/LaunchOptions or the declared test flags.
    parts = PART.finditer(raw, start, len(raw) if stop is None else stop)
    result = []
    pending = 0
    for part in parts:
        first, last = part.span()
        if raw[first : first + 2] == b'\\"' and raw[last - 2 : last] == b'\\"':
            first, last = first + 2, last - 2
        elif raw[first] == 34 and raw[last - 1] == 34:
            first, last = first + 1, last - 1
        if pending and last - first <= 40 and NUMBER.fullmatch(raw, first, last):
            result.append(raw[first:last].decode("ascii"))
            pending -= 1
        elif KNOWN.fullmatch(raw, first, last):
            token = raw[first:last].lower()
            check(not strict or not pending, "Incomplete test display options")
            result.append(token.decode("ascii"))
            pending = 3 if token == b"+mat_setvideomode" else int(token in VALUE_FLAGS)
        else:
            check(
                not strict,
                "Test flags accept only known switches and numeric video parameters",
            )
            pending = 0
    check(not strict or not pending, "Missing numeric test argument")
    return result


# Scan spans in place. Skip unrelated KeyValues, without decoding or copying their values.
TOKEN = re.compile(rb'\s+|//[^\r\n]*|[{}]|"(?:[^"\\]|\\.)*"|[^\s"{}]+')


def pairs(buf):
    at = 3 if buf[:3] == b"\xef\xbb\xbf" else 0
    path = []
    key = None
    while at < len(buf):
        match = TOKEN.match(buf, at)
        check(match, "Malformed KeyValues file")
        end = match.end()
        char = buf[at]
        if char in b" \t\r\n\v\f" or buf[at : at + 2] == b"//":
            at = end
            continue
        if char == ord("{"):
            check(key is not None, "Missing section name")
            path.append(key)
            key = None
        elif char == ord("}"):
            check(path and key is None, "Malformed KeyValues section")
            path.pop()
        else:
            quoted = int(char == 34)
            start, stop = at + quoted, end - quoted
            if key is None:
                key = buf[start:stop].lower() if stop - start < 160 else b"?"
            else:
                yield path, key, start, stop
                key = None
        at = end
    check(not path and key is None, "Incomplete KeyValues file")


def collect(buf, kind, salt):
    fields = {}
    seen_app = False
    for path, key, start, end in pairs(buf):
        if kind == "steam":
            if path != APP:
                continue
            seen_app = True
            if key == b"launchoptions":
                # Single-field, per-session comparison, including changes to opaque arguments.
                # No plaintext or command lines go into the snapshot.
                digest = hashlib.sha256(salt)
                digest.update(memoryview(buf)[start:end])
                check("options" not in fields, "Duplicate CS2 launch options")
                fields["options"] = launch_fields(buf, start, end)
                fields["signature"] = digest.hexdigest()
                continue
            if key not in (b"selectedlaunchoption", b"selectedlaunchoptionindex"):
                continue
        elif kind == "machine":
            if path != [b"config", b"convars"] or key not in VARS:
                continue
        else:
            if len(path) != 1 or not (
                key.startswith(b"setting.")
                or key
                in (
                    b"version",
                    b"vendorid",
                    b"deviceid",
                    b"autoconfig",
                    b"cpu_level",
                    b"gpu_level",
                )
            ):
                continue
            check(
                re.fullmatch(rb"[a-z0-9._-]+", key)
                and not re.search(rb"password|secret|token|keybind|auth", key),
                "Unexpected video field",
            )
        check(
            end - start <= 80 and NUMBER.fullmatch(buf, start, end),
            "Unrecognized numeric video field or launch selector",
        )
        name = key.decode("ascii")
        check(name not in fields, "Duplicate video setting")
        fields[name] = buf[start:end].decode("ascii")
    if kind == "steam":
        check(seen_app, "No app 730 in active user's localconfig.vdf")
        fields.setdefault("options", None)
        fields.setdefault("signature", None)
    if kind in {"video", "backup"}:
        check(
            {"setting.defaultres", "setting.defaultresheight", "setting.fullscreen"}
            <= fields.keys(),
            "Incomplete CS2 video settings",
        )
    return fields


def profile(root, account, salt):
    check(type(account) is int and 0 < account < 2**32, "No active Steam account")
    base = root / "userdata" / str(account)
    cfg = base / "730/local/cfg"
    files = {
        "steam": base / "config/localconfig.vdf",
        "video": cfg / "cs2_video.txt",
        "backup": cfg / "cs2_video.txt.bak",
        "machine": cfg / "cs2_machine_convars.vcfg",
    }
    fields = {}
    for kind, file in files.items():
        check(
            file.resolve() == file,
            "Profile path redirects outside its expected location",
        )
        if not file.exists():
            check(
                kind not in {"steam", "video"},
                "Active CS2 video or launch settings are unavailable",
            )
            fields[kind + ".present"] = False
            continue
        info = file.lstat()
        check(
            stat.S_ISREG(info.st_mode)
            and info.st_size > 0
            and not getattr(info, "st_file_attributes", 0) & 0x400,
            "Unexpected configuration file",
        )
        with (
            file.open("rb") as stream,
            mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as buf,
        ):
            selected = collect(buf, kind, salt)
        if kind != "steam":
            fields[kind + ".present"] = True
            fields[kind + ".readonly"] = bool(
                getattr(info, "st_file_attributes", 0) & 1
            )
        fields.update({kind + "." + k: v for k, v in selected.items()})
    return fields


def modes(paths, modes):
    """Parse active DISPLAYCONFIG_PATH_INFO and DISPLAYCONFIG_MODE_INFO on x64."""
    check(
        len(paths) > 0 and len(paths) % 72 == 0 and len(modes) % 64 == 0,
        "Invalid display structure",
    )
    out = {}
    for i in range(0, len(paths), 72):
        adapter, source, src_idx, _ = struct.unpack_from("<QIII", paths, i)
        gpu, target, tgt_idx, _, rotation, scale, rn, rd, scan, active, _ = (
            struct.unpack_from("<Q10I", paths, i + 20)
        )
        check(
            active and src_idx < len(modes) // 64 and tgt_idx < len(modes) // 64,
            "Display in transition",
        )
        src, tgt = src_idx * 64, tgt_idx * 64
        check(
            struct.unpack_from("<IIQ", modes, src) == (1, source, adapter)
            and struct.unpack_from("<IIQ", modes, tgt) == (2, target, gpu),
            "Unexpected monitor mapping",
        )
        w, h, fmt, x, y = struct.unpack_from("<IIIii", modes, src + 16)
        n, d, px, py = struct.unpack_from("<4I", modes, tgt + 32)
        check(
            w and h and ((rn and rd) or (n and d)),
            "No active resolution or refresh rate",
        )
        name = f"display.{adapter:x}.{source}.{gpu:x}.{target}"
        check(name not in out, "Duplicate display path")
        out[name] = {
            "desktop": [w, h],
            "position": [x, y],
            "pixel_format": fmt,
            "active_signal": [px, py],
            "refresh": [rn, rd],
            "signal_refresh": [n, d],
            "scan": scan,
            "rotation": rotation,
            "scaling": scale,
        }
    return out


def displays():
    user = c.WinDLL("user32", use_last_error=True)
    for _ in range(4):
        np, nm = c.c_uint(), c.c_uint()
        check(
            user.GetDisplayConfigBufferSizes(2, c.byref(np), c.byref(nm)) == 0
            and 0 < np.value <= 512
            and 0 < nm.value <= 2048,
            "Cannot read active displays",
        )
        pp = c.create_string_buffer(72 * np.value)
        mm = c.create_string_buffer(64 * nm.value)
        code = user.QueryDisplayConfig(2, c.byref(np), pp, c.byref(nm), mm, None)
        if code == 122:
            continue
        check(code == 0, "QueryDisplayConfig failed")
        return modes(pp.raw[: np.value * 72], mm.raw[: nm.value * 64])
    raise GuardError("Display layout did not settle")


class Process(c.Structure):
    _fields_ = [
        ("size", c.c_uint32),
        ("refs", c.c_uint32),
        ("pid", c.c_uint32),
        ("heap", c.c_size_t),
        ("module", c.c_uint32),
        ("threads", c.c_uint32),
        ("parent", c.c_uint32),
        ("priority", c.c_int32),
        ("flags", c.c_uint32),
        ("name", c.c_wchar * 260),
    ]


def processes():
    """Only executable names and PIDs, never process command lines."""
    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.CreateToolhelp32Snapshot.restype = c.c_void_p
    handle = c.c_void_p(kernel.CreateToolhelp32Snapshot(2, 0))
    check(
        handle.value not in (None, c.c_void_p(-1).value),
        "Cannot query current processes",
    )
    try:
        entry = Process()
        entry.size = c.sizeof(entry)
        check(
            kernel.Process32FirstW(handle, c.byref(entry)),
            "Cannot enumerate active clients",
        )
        result = {}
        while True:
            name = entry.name.casefold()
            if name in GAME_TOOLS or name == "steam.exe":
                result[entry.pid] = name
            if not kernel.Process32NextW(handle, c.byref(entry)):
                check(c.get_last_error() == 18, "Incomplete process list")
                return result
    finally:
        kernel.CloseHandle(handle)


def active(owned=()):
    import winreg

    with winreg.OpenKey(
        winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam\ActiveProcess"
    ) as current:
        user = winreg.QueryValueEx(current, "ActiveUser")[0]
        pid = winreg.QueryValueEx(current, "pid")[0]
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as steam:
        root = Path(winreg.QueryValueEx(steam, "SteamPath")[0])
    check(
        root.is_absolute() and root.is_dir() and root.resolve() == root,
        "Steam directory unavailable or redirected",
    )
    live = processes()
    check(live.get(pid) == "steam.exe", "No active Steam process")
    existing = {ident for ident, name in live.items() if name in GAME_TOOLS}
    check(
        existing == set(owned)
        and (
            not existing
            or any(
                live[ident] in {"cs2.exe", "hammer.exe", "cs2_workshop_tools.exe"}
                for ident in existing
            )
        ),
        "Unexpected CS2 or editing session. Leave existing sessions untouched.",
    )
    return root, user


def capture(salt, owned=()):
    root, account = active(owned)
    data = profile(root, account, salt)
    data.update(displays())
    check((root, account) == active(owned), "Steam account changed during capture")
    owner = hashlib.sha256(salt + str(account).encode()).hexdigest()
    return {"owner": owner, "fields": data}
