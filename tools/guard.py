"""CS2 video comparison only. Never starts or stops a game or writes user settings."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import secrets
import sys
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from capture import GuardError, capture, check, launch_fields

STORE = Path(__file__).resolve().parents[1] / "private/cs-guard"
TARGETS = ("cs2", "tools", "hammer")
OUTCOMES = ("normal", "interrupted", "cancelled")
SESSION = re.compile(r"[0-9a-f]{24}")


def now():
    return datetime.now(UTC).isoformat()


def encode(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=True, indent=2).encode("ascii")


def freeze(path, payload):
    """Create new evidence only, entirely below the private directory."""
    temporary = path.with_suffix(".writing")
    with temporary.open("xb") as writer:
        writer.write(encode(payload) + b"\n")
    check(not path.exists(), "Record already exists")
    temporary.rename(path)


@contextmanager
def locked():
    import msvcrt

    for folder in (STORE.parent, STORE):
        folder.mkdir(exist_ok=True)
        check(
            folder.resolve() == folder and folder.is_dir(),
            "Unexpected private directory",
        )
    lock = STORE / "guard.lock"
    check(lock.resolve() == lock, "Unexpected guard lock")
    with lock.open("a+b") as handle:
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        try:
            yield
        finally:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


def diff(original, current, session):
    changes = []
    for field in sorted(original.keys() | current.keys()):
        if field in original and field in current and original[field] == current[field]:
            continue
        row = {
            "field": field,
            "before": original.get(field, "<absent>"),
            "after": current.get(field, "<absent>"),
        }
        ticket = hashlib.sha256(encode([session, row])).hexdigest()[:16]
        if field == "steam.signature":
            row.update(before="<private>", after="<changed>")
        changes.append({**row, "ticket": ticket})
    return changes


class Guard:
    def __init__(self, store=STORE, reader=capture, pause=time.sleep):
        self.store = store
        self.reader = reader
        self.pause = pause

    def pending(self):
        result = []
        for path in self.store.glob("*.before.json"):
            session = path.name.split(".")[0]
            check(
                SESSION.fullmatch(session) and path.resolve() == path,
                "Invalid local session record",
            )
            if not (self.store / (session + ".closed.json")).exists():
                result.append(session)
        return sorted(result)

    def stable(self, salt, delay, owned=()):
        args = (salt, owned) if owned else (salt,)
        first = self.reader(*args)
        self.pause(delay)
        second = self.reader(*args)
        check(
            first == second,
            "Profile, account or display changed while observing. Check again.",
        )
        return second

    def before(self, target, graphics=""):
        check(
            target in TARGETS and not self.pending(),
            "Unknown target or an unfinished session. Run pending.",
        )
        args = launch_fields(graphics.encode(), strict=True)
        session = secrets.token_hex(12)
        data = self.stable(bytes.fromhex(session), 0.3)
        record = {
            "session": session,
            "utc": now(),
            "target": target,
            "test_display_flags": args,
            **data,
        }
        freeze(self.store / (session + ".before.json"), record)
        return {
            "session": session,
            "target": target,
            "utc": record["utc"],
            "test_display_flags": args,
            "state": "saved_before_single_launch",
        }

    def inside(self, session, target, owned, graphics=""):
        check(
            SESSION.fullmatch(session)
            and self.pending() == [session]
            and target in TARGETS
            and owned
            and len(set(owned)) == len(owned)
            and all(type(pid) is int and pid > 0 for pid in owned),
            "Use only the current Tools session and its confirmed test process IDs",
        )
        base = json.loads((self.store / (session + ".before.json")).read_bytes())
        check(
            base["session"] == session and base["target"] in ("tools", "hammer"),
            "Nested snapshots require the original Tools or Hammer launch",
        )
        args = launch_fields(graphics.encode(), strict=True)
        data = self.stable(bytes.fromhex(session), 0.3, owned)
        check(
            data["owner"] == base["owner"],
            "The active account differs from the original account",
        )
        record = {
            "session": session,
            "utc": now(),
            "target": target,
            "test_display_flags": args,
            "declared_test_pids": owned,
            **data,
        }
        filename = session + f".inside.{time.time_ns()}.json"
        freeze(self.store / filename, record)
        return {
            "session": session,
            "target": target,
            "snapshot": filename,
            "state": "saved_before_nested_launch",
        }

    def compare(self, session, outcome=None, manual=()):
        check(
            SESSION.fullmatch(session) and self.pending() == [session],
            "Specify exactly the current open session ID",
        )
        check(
            outcome in (*OUTCOMES, None) and (outcome or not manual),
            "Invalid exit information",
        )
        base = json.loads((self.store / (session + ".before.json")).read_bytes())
        check(
            base["session"] == session and base["target"] in TARGETS,
            "Mismatched local session",
        )
        current = self.stable(bytes.fromhex(session), 2.0)
        check(
            current["owner"] == base["owner"],
            "The active account differs from the original account",
        )
        changes = diff(base["fields"], current["fields"], session)
        approved = set(manual)
        tickets = {row["ticket"] for row in changes}
        check(
            approved <= tickets and len(approved) == len(manual),
            "Unrecognized, duplicate or stale manual adjustment",
        )
        # A manual exception must refer to a delta actually recorded by an earlier check.
        if approved:
            reports = sorted(self.store.glob(session + ".check.*.json"))
            check(
                reports and reports[-1].resolve() == reports[-1],
                "Inspect the current differences first",
            )
            prior = json.loads(reports[-1].read_bytes())
            check(
                prior["session"] == session and prior["changes"] == changes,
                "Differences changed. Inspect again before preserving them.",
            )
        closed = bool(outcome and tickets == approved)
        nested = []
        for path in sorted(self.store.glob(session + ".inside.*.json")):
            check(path.resolve() == path, "Invalid nested record")
            child = json.loads(path.read_bytes())
            check(
                child["session"] == session and child["owner"] == base["owner"],
                "Mismatched nested record",
            )
            nested.append(
                {
                    "snapshot": path.name,
                    "target": child["target"],
                    "changes_at_nested_start": diff(
                        base["fields"], child["fields"], session
                    ),
                }
            )
        record = {
            "session": session,
            "utc": now(),
            "target": base["target"],
            "operator_exit_report": outcome,
            "manual_exceptions": sorted(approved),
            "changes": changes,
            "nested": nested,
            "closed": closed,
            "current": current,
        }
        report = self.store / (session + f".check.{time.time_ns()}.json")
        freeze(report, record)
        if closed:
            freeze(
                self.store / (session + ".closed.json"),
                {
                    "session": session,
                    "utc": record["utc"],
                    "check": report.name,
                    "exit": outcome,
                    "manual_exceptions": sorted(approved),
                },
            )
        return {key: value for key, value in record.items() if key != "current"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    steps = parser.add_subparsers(dest="step", required=True)
    steps.add_parser(
        "pending", help="Show open session IDs, no access to Steam or display data"
    )
    pre = steps.add_parser("before")
    pre.add_argument("target", choices=TARGETS)
    pre.add_argument(
        "--graphics",
        default="",
        help="Only test video options, e.g. --graphics='-windowed -w 1280 -h 720'",
    )
    nested = steps.add_parser(
        "inside", help="Before a nested launch inside this task's own Tools session"
    )
    nested.add_argument("session")
    nested.add_argument("target", choices=TARGETS)
    nested.add_argument("--own-pid", action="append", type=int, required=True)
    nested.add_argument("--graphics", default="")
    inspect = steps.add_parser("compare")
    inspect.add_argument("session")
    post = steps.add_parser("after")
    post.add_argument("session")
    post.add_argument("--exit", required=True, choices=OUTCOMES)
    post.add_argument(
        "--manual",
        action="append",
        default=[],
        metavar="TICKET",
        help="Preserve exactly one previously reviewed manual user change",
    )
    args = parser.parse_args()
    with locked():
        job = Guard()
        if args.step == "pending":
            result = {"open": job.pending()}
        elif args.step == "before":
            result = job.before(args.target, args.graphics)
        elif args.step == "inside":
            result = job.inside(args.session, args.target, args.own_pid, args.graphics)
        elif args.step == "compare":
            result = job.compare(args.session)
        else:
            result = job.compare(args.session, args.exit, args.manual)
        print(encode(result).decode("ascii"))
        return (
            2
            if args.step in ("compare", "after")
            and result["changes"]
            and not result["closed"]
            else 0
        )


if __name__ == "__main__":
    try:
        sys.exit(main())
    except GuardError as exc:
        print("NOT VERIFIED.", str(exc), file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError, TypeError, KeyError):
        print(
            "NOT VERIFIED. Cannot read required profile, screen, client or private record.",
            file=sys.stderr,
        )
        sys.exit(1)
