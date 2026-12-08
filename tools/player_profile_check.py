"""Check the built Player profiles against records built by another path (player-profile 3.9.11.9.1,
3.9.11.10.2). Run after `python -m ffapp build`:

    python -X utf8 tools/player_profile_check.py

For each configured league it prints: the number and size of the profile files; the journey events by
kind and the unrecorded changes by kind (a rise means the stored transactions miss something new); every
stint of the weekly rosters that begins with no journey event (there should be none); and every game in
a record against Managers whose points differ from that week's game line by more than 0.05, the game
line's rounding. A game with no points in the game line is counted on its own: Sleeper credited the
points and no stat line is stored. Exit status 1 when a stint has no event.
"""
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from ffapp.managers import roster_weeks  # noqa: E402
from ffapp.player_journey import ACQUIRED, UNRECORDED, stints_of  # noqa: E402
from ffapp.store import Store  # noqa: E402

STARTS = ACQUIRED + ("opening", "takeover", "joined")
TOLERANCE = 0.0501


def check(store: Store, key: str) -> int:
    folder = ROOT / "site" / "data" / key / "players" / "p"
    files = sorted(folder.glob("*.json"))
    if not files:
        print(f"== {key}: no profile files; run python -m ffapp build")
        return 0
    bodies = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in files}
    size = sum(f.stat().st_size for f in files)
    kinds = collections.Counter(e["k"] for b in bodies.values() for e in b["journey"])
    print(f"== {key}: {len(files)} files, {size / 1e6:.1f} MB, largest {max(f.stat().st_size for f in files) / 1e3:.0f} kB")
    print("   events by kind:", dict(sorted(kinds.items())))
    print("   unrecorded changes:", {k: kinds[k] for k in UNRECORDED if kinds[k]} or "none")

    timeline, held = roster_weeks(store, key)
    orphans = 0
    for pid, runs in stints_of(timeline, held).items():
        events = (bodies.get(pid) or {}).get("journey")
        if events is None:
            continue                                     # on a roster with no WAR record: he has no profile
        for st in runs:
            if not any(e["k"] in STARTS and e.get("m") == st["m"] for e in events):
                orphans += 1
                print("   stint with no event:", pid, bodies[pid]["name"], timeline[st["a"]], st["m"])
    print(f"   stints that begin with no event: {orphans}")

    games, differ, no_line = 0, [], []
    for b in bodies.values():
        for record in b["against"]:
            for g in record["games"]:
                games += 1
                line = next((x for x in (b["seasons"].get(g["s"]) or {}).get("log", []) if x["w"] == g["w"]), None)
                if not line or line.get("pts") is None:
                    if abs(g["pts"]) > TOLERANCE:
                        no_line.append((b["name"], b["position"], g["s"], g["w"], g["pts"]))
                elif abs(line["pts"] - g["pts"]) > TOLERANCE:
                    differ.append((b["name"], b["position"], g["s"], g["w"], g["pts"], line["pts"]))
    print(f"   started games against Managers: {games}; differ from the Game Log by more than 0.05: {len(differ)}; points with no game line: {len(no_line)}")
    for row in differ:
        print("      differs:", row)
    for row in no_line:
        print("      no game line:", row)
    return orphans


if __name__ == "__main__":
    store = Store(ROOT / "data")
    index = json.loads((ROOT / "site" / "data" / "index.json").read_text(encoding="utf-8"))
    sys.exit(1 if sum(check(store, league["key"]) for league in index.get("leagues") or []) else 0)
