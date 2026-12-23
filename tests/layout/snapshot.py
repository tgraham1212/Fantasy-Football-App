"""The layout check's frozen data (layout-checks 9.4.6, docs/layout-check.md).

Each test runs against the snapshot of the season phase it names with ``@pytest.mark.phase("playoffs")`` (or a
module's ``pytestmark``), the regular season when it names none (9.4.6.1). A phase's snapshot,
tests/layout/snapshots/<phase>.tar.gz, is the built site data of records pinned in phases.json, made by
``python -m ffapp layout-snapshot <phase>``. The first time a phase is used, the site code is copied, the
snapshot is unpacked into its data folder and the copy is stamped as a deploy stamps it; the check serves that
copy and the tests read their expected values from the same files, so neither depends on the day it runs.

``site_data()`` and ``snapshot_now()`` answer for the current test's phase (set by an autouse fixture in
conftest.py). Code that runs before any test, at import or collection, gets the regular season unless it names
a phase: ``site_data("playoffs")``.
"""

from __future__ import annotations

import atexit
import json
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
SNAPSHOTS = Path(__file__).resolve().parent / "snapshots"
DEFAULT_PHASE = "regular-season"

_current = DEFAULT_PHASE
_data: dict[str, Path] = {}
_copies: dict[str, Path] = {}
_work: Path | None = None


class MissingPhase(LookupError):
    pass


def phases() -> dict[str, dict]:
    return json.loads((SNAPSHOTS / "phases.json").read_text(encoding="utf-8"))


def available() -> set[str]:
    """Phases with pinned records and a snapshot archive."""
    return {name for name, entry in phases().items() if entry.get("records") and (SNAPSHOTS / f"{name}.tar.gz").exists()}


def phase_of(item) -> str:
    """The phase a collected test names (its own marker, else its module's), or the regular season."""
    marker = item.get_closest_marker("phase")
    return marker.args[0] if marker and marker.args else DEFAULT_PHASE


def set_phase(name: str) -> None:
    global _current
    _current = name


def current_phase() -> str:
    return _current


def require(phase: str) -> None:
    if phase not in available():
        known = phases()
        why = "no such phase" if phase not in known else f"no snapshot yet ({known[phase].get('note', 'pending')})"
        raise MissingPhase(f"phase {phase!r}: {why}; phases with a snapshot: {', '.join(sorted(available()))}")


def _workdir() -> Path:
    global _work
    if _work is None:
        _work = Path(tempfile.mkdtemp(prefix="layout-phases-"))
        atexit.register(shutil.rmtree, _work, True)
    return _work


def site_data(phase: str | None = None) -> Path:
    """The data folder the layout check serves for the phase (the current test's by default): the snapshot,
    unpacked once per session."""
    from ffapp.layout_snapshot import extract_archive

    phase = phase or _current
    if phase not in _data:
        require(phase)
        _data[phase] = extract_archive(SNAPSHOTS / f"{phase}.tar.gz", _workdir() / phase / "site" / "data")
    return _data[phase]


def site_copy(phase: str | None = None) -> Path:
    """The stamped copy of the site around the phase's data, made the first time a page of the phase is served."""
    from ffapp.stamp import stamp_site

    phase = phase or _current
    if phase not in _copies:
        dest = site_data(phase).parent
        shutil.copytree(SITE, dest, ignore=shutil.ignore_patterns("__pycache__", "version.json", "data"), dirs_exist_ok=True)
        stamp_site(dest)
        _copies[phase] = dest
    return _copies[phase]


def snapshot_now(phase: str | None = None) -> datetime:
    """The phase's fixed time: the time its records were committed, which its data and the browser's clock share."""
    text = phases()[phase or _current]["now"]
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc)
