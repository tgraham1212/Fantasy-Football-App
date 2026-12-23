"""Layout snapshots: the built site data of a season phase, frozen for the browser layout check.

layout-checks 9.4.6 to 9.4.6.3, docs/layout-check.md. Each phase in tests/layout/snapshots/phases.json pins a
commit of the stored records (``data/``) and that commit's time. ``make`` extracts those records with
``git archive``, runs ``ffapp build`` on them in a separate process with the clock fixed to the phase's time
(``FFAPP_NOW``, ffapp.clock), and writes the built site data as ``<phase>.tar.gz``: names sorted, times zeroed,
so the same code writes the same bytes. ``check`` builds the same way and compares the key structure of every
file with the checked-in snapshot, so a snapshot the code has moved past is caught where the change is pushed.
"""

from __future__ import annotations

import gzip
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SNAPSHOTS = Path("tests") / "layout" / "snapshots"
PHASES_FILE = SNAPSHOTS / "phases.json"
REBUILD = "python -m ffapp layout-snapshot {phase}"
MAX_KEYS = 10   # keys named per file in a failure


class SnapshotError(RuntimeError):
    pass


# -- the phase list --------------------------------------------------------------------------------------

def load_phases(root: Path) -> dict[str, dict]:
    return json.loads((root / PHASES_FILE).read_text(encoding="utf-8"))


def save_phases(root: Path, phases: dict[str, dict]) -> None:
    (root / PHASES_FILE).write_text(json.dumps(phases, indent=2) + "\n", encoding="utf-8", newline="\n")


def archive_path(root: Path, phase: str) -> Path:
    return root / SNAPSHOTS / f"{phase}.tar.gz"


def phase_entry(root: Path, phase: str) -> dict:
    phases = load_phases(root)
    if phase not in phases:
        raise SnapshotError(f"no phase {phase!r} in {PHASES_FILE} (phases: {', '.join(phases)})")
    entry = phases[phase]
    if not entry.get("records") or not entry.get("now"):
        raise SnapshotError(f"phase {phase!r} has no pinned records yet: pin a commit with --pin <commit>")
    return entry


def pin(root: Path, phase: str, commit: str, note: str | None = None) -> dict:
    """Record ``commit`` (resolved to its full hash) and its commit time as the phase's records."""
    sha = _git(root, "rev-parse", "--verify", f"{commit}^{{commit}}").strip()
    when = datetime.fromisoformat(_git(root, "show", "-s", "--format=%cI", sha).strip()).astimezone(timezone.utc)
    phases = load_phases(root)
    entry = dict(phases.get(phase) or {})
    entry.update(records=sha, now=when.strftime("%Y-%m-%dT%H:%M:%SZ"))
    if note:
        entry["note"] = note
    phases[phase] = entry
    save_phases(root, phases)
    return entry


def has_commit(root: Path, sha: str) -> bool:
    return subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=root, capture_output=True).returncode == 0


# -- the archive -----------------------------------------------------------------------------------------

def write_archive(src: Path, dest: Path) -> Path:
    """Write every file under ``src`` into a gzip tar at ``dest``: sorted names, no times, a fixed owner."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for path in sorted(p for p in src.rglob("*") if p.is_file()):
            data = path.read_bytes()
            info = tarfile.TarInfo(path.relative_to(src).as_posix())
            info.size, info.mtime, info.mode = len(data), 0, 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tar.addfile(info, io.BytesIO(data))
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "wb") as out, gzip.GzipFile(filename="", mode="wb", fileobj=out, mtime=0, compresslevel=9) as gz:
        gz.write(buf.getvalue())
    return dest


def extract_archive(archive: Path, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive, "r:gz") as tar:
        tar.extractall(dest, filter="data")
    return dest


# -- building a phase ------------------------------------------------------------------------------------

def _git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if done.returncode != 0:
        raise SnapshotError(f"git {' '.join(args)}: {done.stderr.strip()}")
    return done.stdout


def build_phase(root: Path, entry: dict, work: Path) -> Path:
    """Build the site data of the phase's pinned records into ``work/site-data``; returns that folder."""
    sha = entry["records"]
    if not has_commit(root, sha):
        raise SnapshotError(f"records commit {sha[:10]} is not in this clone (git fetch origin {sha})")
    records = work / "records"
    records.mkdir(parents=True)
    archive = subprocess.Popen(["git", "archive", sha, "data"], cwd=root, stdout=subprocess.PIPE)
    with tarfile.open(fileobj=archive.stdout, mode="r|") as tar:
        tar.extractall(records, filter="data")
    if archive.wait() != 0:
        raise SnapshotError(f"git archive {sha[:10]} data failed")
    site_data = work / "site-data"
    env = {**os.environ, "FFAPP_NOW": entry["now"], "PYTHONHASHSEED": "0"}
    cmd = [sys.executable, "-X", "utf8", "-m", "ffapp", "--config", str(root / "config" / "leagues.yaml"),
           "--data", str(records / "data"), "--site-data", str(site_data), "build"]
    done = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, encoding="utf-8")
    if done.returncode != 0:
        tail = "\n".join((done.stdout + done.stderr).strip().splitlines()[-20:])
        raise SnapshotError(f"the build of records {sha[:10]} failed (exit {done.returncode}):\n{tail}")
    return site_data


def make(root: Path, phase: str) -> Path:
    """Build the phase from its pinned records and write its snapshot archive."""
    entry = phase_entry(root, phase)
    with tempfile.TemporaryDirectory(prefix=f"snapshot-{phase}-") as tmp:
        site_data = build_phase(root, entry, Path(tmp))
        return write_archive(site_data, archive_path(root, phase))


# -- the structure check ---------------------------------------------------------------------------------

def structure(value, prefix: str = "") -> set[str]:
    """Every key path in a JSON value, list positions folded into ``[]``."""
    paths: set[str] = set()
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            paths.add(path)
            paths |= structure(child, path)
    elif isinstance(value, list):
        path = f"{prefix}[]"
        paths.add(path)
        for child in value:
            paths |= structure(child, path)
    return paths


def _files(tree: Path) -> dict[str, Path]:
    return {p.relative_to(tree).as_posix(): p for p in tree.rglob("*") if p.is_file()}


def compare_trees(snapshot: Path, built: Path, phase: str) -> list[str]:
    """One line per difference in key structure between the snapshot and a fresh build: phase | file | keys."""
    old, new = _files(snapshot), _files(built)
    problems = [f"{phase} | {name} | only in the snapshot" for name in sorted(set(old) - set(new))]
    problems += [f"{phase} | {name} | only in the new build" for name in sorted(set(new) - set(old))]
    for name in sorted(set(old) & set(new)):
        if not name.endswith(".json"):
            continue
        a = structure(json.loads(old[name].read_text(encoding="utf-8")))
        b = structure(json.loads(new[name].read_text(encoding="utf-8")))
        if a == b:
            continue
        added, removed = sorted(b - a), sorted(a - b)
        parts = []
        if added:
            parts.append("new keys " + ", ".join(added[:MAX_KEYS]) + (" ..." if len(added) > MAX_KEYS else ""))
        if removed:
            parts.append("gone keys " + ", ".join(removed[:MAX_KEYS]) + (" ..." if len(removed) > MAX_KEYS else ""))
        problems.append(f"{phase} | {name} | {'; '.join(parts)}")
    return problems


def check(root: Path, phase: str) -> list[str]:
    """Build the phase afresh and compare its structure with the checked-in snapshot."""
    entry = phase_entry(root, phase)
    archive = archive_path(root, phase)
    if not archive.exists():
        return [f"{phase} | {archive.name} | no snapshot: run {REBUILD.format(phase=phase)}"]
    with tempfile.TemporaryDirectory(prefix=f"snapshot-check-{phase}-") as tmp:
        built = build_phase(root, entry, Path(tmp) / "build")
        frozen = extract_archive(archive, Path(tmp) / "snapshot")
        return compare_trees(frozen, built, phase)


def run(args) -> int:
    """The layout-snapshot command."""
    root = Path(args.root).resolve()
    try:
        if args.pin:
            entry = pin(root, args.phase, args.pin, args.note)
            print(f"pinned {args.phase}: records {entry['records'][:10]} at {entry['now']}")
        if args.check:
            problems = check(root, args.phase)
            for line in problems:
                print(line)
            if problems:
                print(f"the snapshot is out of step with the code: run {REBUILD.format(phase=args.phase)}")
                return 1
            print(f"{args.phase}: snapshot in step with the code")
            return 0
        path = make(root, args.phase)
    except SnapshotError as exc:
        print(f"layout-snapshot: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {path.relative_to(root).as_posix()} ({path.stat().st_size / 1e6:.1f} MB)")
    return 0

