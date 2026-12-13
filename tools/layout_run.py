"""Run the browser layout check on this machine as parallel shards, and log how long it took.

The code-push workflow deals tests/layout into 8 shards that run at the same time (LAYOUT_SHARD=k/N,
tests/conftest.py; layout-checks 9.4.3.2). This tool starts shards the same way side by side here, one
process each, so the whole check takes about as long as it does on GitHub and not the two hours of
one test after another. Measured 2026-12-11 on 12 cores: one after another 118 minutes; 4 shards 33;
6 shards 22, every test passing; 6 shards 25 after the leaders strip (2026-12-12), so the default is now 7. Each shard has a temporary folder of its own and starts 15 seconds
after the last.

    python -X utf8 tools/layout_run.py                 the whole check, 7 shards, three browsers
    python -X utf8 tools/layout_run.py --changed       only the tests of the pages whose files changed
    python -X utf8 tools/layout_run.py --group managers    one page's tests, whatever changed
    python -X utf8 tools/layout_run.py --changed --quick   the same in Chromium only (while building)

--changed reads the files that differ from the last commit (or from --since REF) and runs the test
files of their pages plus those pages' rows of the control registry. A shared file (the shell, the
tokens, the name links, the build in src/) or a file the map does not know runs everything. It
leaves out the two whole-site accessibility tests: run the whole check before a push.

Each run writes its shard logs to .layout-runs/<time>/ (not in git) and adds one row to
.layout-runs/times.csv: when, what, shards, tests, minutes, the slowest and fastest shard, failures.
A whole run also writes layout-run.txt there, which tools/layout_weights.py reads.
Up to 40 failed tests run once more, one at a time; a test that passes then is listed as passed on the
second try (several browsers at once can make a page wait too long), and one that fails again fails the run.
Exit code: 0 when every shard passed, 1 otherwise.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / ".layout-runs"
STAGGER_SECONDS = 15         # between shard starts
RETRY_AT_MOST = 40           # failures run once more, one at a time, when there are this many or fewer
TARGET_MINUTES = 20          # the workflow's bound for the whole check (layout-checks 9.4.3.2)
ALL = "all"

# A page's group: the site files that belong to it, its test files, and the words that pick its rows
# of the control registry (tests/layout/test_layout.py ids hold the view or control name).
GROUPS: dict[str, dict] = {
    "managers": {"site": (r"site/managers[^/]*$", r"site/medals\.js$"),
                 "tests": ("test_next_managers.py", "test_next_manager_tabs.py", "test_next_manager_trades.py", "test_next_manager_links.py"),
                 "states": ("managers_states.py",), "registry": (("next", "manager"),)},
    "player": {"site": (r"site/player[.-][^/]*$",),
               "tests": ("test_next_player.py", "test_next_player_tabs.py", "test_next_player_links.py"),
               "states": ("player_states.py",), "registry": (("next", "player"),)},
    "players": {"site": (r"site/players[^/]*$",),
                "tests": ("test_next_players.py", "test_next_player_links.py"),
                "states": (), "registry": (("next", "player"),)},
    "history": {"site": (r"site/history[^/]*$", r"site/(drafts-graded|trades-scored|movement)[^/]*$"),
                "tests": ("test_next_history.py", "test_next_history_drafts.py", "test_next_history_trades.py"),
                "states": ("history_states.py",), "registry": (("next", "history"), ("next", "trades"), ("next", "drafts"))},
    "home": {"site": (r"site/(home[^/]*|index\.html|recap-text\.js)$",),
             "tests": ("test_next_home.py", "test_recap_text.py"),
             "states": ("home_states.py",), "registry": (("next", "home"),)},
    "week": {"site": (r"site/week[^/]*$",),
             "tests": ("test_next_week.py", "test_next_week_final.py"),
             "states": (), "registry": (("next", "week"),)},
    "season": {"site": (r"site/season[^/]*$",),
               "tests": ("test_next_season.py",),
               "states": ("season_states.py",), "registry": (("next", "season"),)},
    # pages outside the tabs (next-gaps): Season's detail pages and the two method pages
    "detail": {"site": (r"site/(schedule|preseason|season-detail|calibration|pick-values|method)[^/]*$",),
               "tests": ("test_next_schedule.py", "test_next_preseason.py", "test_next_method_pages.py"),
               "states": (), "registry": (("next", "schedule"), ("next", "preseason"), ("next", "calibration"), ("next", "pick"))},
    # old addresses (next-cutover): classic hashes and /next/ paths
    "cutover": {"site": (r"site/(forward\.js|404\.html)$",),
                "tests": ("test_cutover.py",),
                "states": (), "registry": ()},
}


def changed_files(since: str | None) -> list[str]:
    """Paths that differ from the last commit (tracked and new), or from ``since``."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    if since:
        return sorted(set(git("diff", "--name-only", since)) | set(git("ls-files", "--others", "--exclude-standard")))
    return sorted(set(git("diff", "--name-only", "HEAD")) | set(git("ls-files", "--others", "--exclude-standard")))


def plan(paths: list[str]) -> tuple[set[str] | str, set[str], list[str]]:
    """What a list of changed paths asks for: (groups or ALL, extra test files, reasons).
    Anything that can touch every page, or that the map does not know, asks for ALL."""
    groups: set[str] = set()
    files: set[str] = set()
    reasons: list[str] = []
    for raw in paths:
        p = raw.replace("\\", "/")
        if p.startswith("tests/layout/"):
            name = p.rsplit("/", 1)[1]
            if name == "weights.json" or name.startswith("__"):
                continue
            if re.fullmatch(r"test_\w+\.py", name):
                files.add(name)
                continue
            owner = [g for g, spec in GROUPS.items() if name in spec["states"]]
            if owner:
                groups.update(owner)
                continue
            return ALL, set(), [f"{p} is shared by every layout test"]
        if p.startswith("src/"):
            return ALL, set(), [f"{p} changes the build, so any page's data may differ (name a page with --group to narrow it)"]
        if not p.startswith("site/") or p.startswith("site/data/"):
            continue                                                         # documents, unit tests, records: not the layout check's business
        owner = [g for g, spec in GROUPS.items() if any(re.search(pattern, p) for pattern in spec["site"])]
        if not owner:
            return ALL, set(), [f"{p} is shared or belongs to no page the map knows"]
        groups.update(owner)
    if groups or files:
        reasons.append("pages: " + (", ".join(sorted(groups)) or "none") + (f"; test files changed: {', '.join(sorted(files))}" if files else ""))
    return groups, files, reasons


def selection(groups: set[str], files: set[str]) -> tuple[list[str], str]:
    """The pytest targets and the -k expression for some groups and extra test files."""
    names = set(files)
    words: set[tuple[str, ...]] = set()
    for g in groups:
        names.update(GROUPS[g]["tests"])
        words.update(GROUPS[g]["registry"])
    names = {n for n in names if (ROOT / "tests" / "layout" / n).exists()}
    targets = sorted(f"tests/layout/{n}" for n in names)
    keep = [n.removesuffix(".py") for n in sorted(names)]
    if words:
        targets.append("tests/layout/test_layout.py")
        rows = " or ".join("(" + " and ".join(w) + ")" for w in sorted(words))
        keep.append(f"(test_layout and ({rows}))" if "test_layout.py" not in names else "test_layout")
    return targets, " or ".join(keep)


def run(targets: list[str], keep: str, shards: int, quick: bool, label: str, note: str) -> int:
    stamp = datetime.now()
    out = RUNS / stamp.strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    if quick:
        keep = f"({keep}) and not webkit and not firefox" if keep else "not webkit and not firefox"
    base = [sys.executable, "-X", "utf8", "-m", "pytest", *targets, "-q", "-o", "addopts=", "--durations=0", "-p", "no:cacheprovider"]
    if keep:
        base += ["-k", keep]
    print(f"{stamp:%H:%M:%S}  {label}: {shards} shards{' (Chromium only)' if quick else ''}; logs in {out}")
    started = time.monotonic()
    running = []
    for k in range(1, shards + 1):
        env = {**os.environ, "LAYOUT_SHARD": f"{k}/{shards}", "PYTHONUTF8": "1"}
        log = (out / f"shard-{k}.txt").open("w", encoding="utf-8", errors="replace")
        # a temporary folder of its own: pytest keeps only its three newest session folders in the shared one,
        # so a fourth process would delete the copy of the site another shard is serving
        cmd = [*base, f"--basetemp={out / f'tmp-{k}'}"]
        running.append((k, subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT), log))
        if k < shards:
            time.sleep(STAGGER_SECONDS)                                      # let this shard copy the site and start its browser first
    took: dict[int, float] = {}
    codes: dict[int, int] = {}
    while len(codes) < shards:
        for k, proc, log in running:
            if k not in codes and proc.poll() is not None:
                codes[k] = proc.returncode
                took[k] = time.monotonic() - started
                log.close()
                shutil.rmtree(out / f"tmp-{k}", ignore_errors=True)
                print(f"  shard {k} of {shards}: {took[k] / 60:5.1f} min, {'passed' if proc.returncode == 0 else 'no tests' if proc.returncode == 5 else 'FAILED'}")
        time.sleep(2)
    shard_wall = time.monotonic() - started
    texts = {k: (out / f"shard-{k}.txt").read_text(encoding="utf-8", errors="replace") for k in took}
    (out / "layout-run.txt").write_text("\n".join(texts[k] for k in sorted(texts)), encoding="utf-8")
    count = lambda word: sum(int(n) for t in texts.values() for n in re.findall(rf"(\d+) {word}\b", t.strip().splitlines()[-1] if t.strip() else ""))
    passed, failed = count("passed"), count("failed") + count("errors?")
    failures = sorted({line.split(" - ")[0] for t in texts.values() for line in t.splitlines() if line.startswith(("FAILED ", "ERROR "))})
    bad = [k for k, code in codes.items() if code not in (0, 5)]
    # A test that fails while several browsers share the machine may only have waited too long for a page.
    # Each failure runs once more with nothing beside it; one that passes then is reported as retried, not hidden.
    retried: list[str] = []
    still = failures
    if failures and len(failures) <= RETRY_AT_MOST:
        ids = [line.split(" ", 1)[1] for line in failures]
        print(f"  running {len(ids)} failed test(s) once more, one at a time")
        again = subprocess.run([sys.executable, "-X", "utf8", "-m", "pytest", *ids, "-q", "-o", "addopts=", "-p", "no:cacheprovider", f"--basetemp={out / 'tmp-retry'}"],
                               cwd=ROOT, env={**os.environ, "PYTHONUTF8": "1"}, capture_output=True, text=True, encoding="utf-8", errors="replace")
        (out / "retry.txt").write_text(again.stdout + again.stderr, encoding="utf-8")
        shutil.rmtree(out / "tmp-retry", ignore_errors=True)
        still = sorted({line.split(" - ")[0] for line in again.stdout.splitlines() if line.startswith(("FAILED ", "ERROR "))})
        if again.returncode not in (0, 1):
            still = failures                                                 # the retry itself did not run
        retried = [f for f in failures if f not in still]
        if not still:
            bad = []
    wall = time.monotonic() - started
    used = [took[k] for k, code in codes.items() if code != 5] or [0.0]
    verdict = "all passed" if not bad and not retried else f"all passed, {len(retried)} only on the second try" if not bad else f"{len(still) or len(bad)} FAILED"
    print(f"{datetime.now():%H:%M:%S}  {passed + failed} tests in {wall / 60:.1f} min (shards {shard_wall / 60:.1f}; slowest {max(used) / 60:.1f}, fastest {min(used) / 60:.1f}); {verdict}")
    for line in still:
        print("  " + line)
    for line in retried:
        print("  passed on the second try: " + line.split(" ", 1)[1])
    if label == "whole check" and not quick:
        over = wall / 60 - TARGET_MINUTES
        print(f"  target {TARGET_MINUTES} min (the GitHub run's bound): {'inside it' if over <= 0 else f'{over:.1f} min over'}")
    times = RUNS / "times.csv"
    new = not times.exists()
    with times.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "start", "what", "browsers", "shards", "tests", "minutes", "slowest_shard_min", "fastest_shard_min", "failed", "retried_ok", "result", "note"])
        w.writerow([f"{stamp:%Y-%m-%d}", f"{stamp:%H:%M}", label, "chromium" if quick else "three", shards, passed + failed, round(wall / 60, 1),
                    round(max(used) / 60, 1), round(min(used) / 60, 1), len(still) if len(failures) <= RETRY_AT_MOST else failed, len(retried), "pass" if not bad else "fail", note])
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run the layout check as parallel shards and log the time.")
    ap.add_argument("--shards", type=int, default=7, help="processes to run side by side (default 7: 6 took 25 minutes once the leaders strip was on every page, 2026-12-12)")
    ap.add_argument("--changed", action="store_true", help="only the tests of the pages whose files changed")
    ap.add_argument("--since", help="with --changed: compare with this commit or branch, not the last commit")
    ap.add_argument("--group", action="append", choices=sorted(GROUPS), help="one page's tests (may be given more than once)")
    ap.add_argument("--quick", action="store_true", help="Chromium only")
    ap.add_argument("--note", default="", help="a note for the times file")
    args = ap.parse_args(argv)
    if args.group:
        targets, keep = selection(set(args.group), set())
        label = "pages: " + ", ".join(sorted(args.group))
    elif args.changed:
        groups, files, reasons = plan(changed_files(args.since))
        for r in reasons:
            print(r)
        if groups == ALL:
            targets, keep, label = ["tests/layout"], "", "whole check"
        elif not groups and not files:
            print("no site or layout test file changed: nothing to run")
            return 0
        else:
            targets, keep = selection(groups, files)
            label = "changed: " + ", ".join(sorted(groups | {f.removesuffix('.py') for f in files}))
    else:
        targets, keep, label = ["tests/layout"], "", "whole check"
    if label != "whole check":
        print("not run here: the whole-site accessibility tests and the other pages; run the whole check before a push")
    return run(targets, keep, max(1, args.shards), args.quick, label, args.note)


if __name__ == "__main__":
    sys.exit(main())
