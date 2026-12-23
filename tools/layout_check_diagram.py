"""Draw docs/images/layout-check/diagram.svg: where the layout check's data comes from, where the snapshots
are stored, how a snapshot is made, what the check serves and where the check runs.

Run after changing a phase, the snapshot command, what the check serves or where the check runs:
    python -X utf8 tools/layout_check_diagram.py
The wording here must match docs/layout-check.md. The drawing code is shared with tools/roster_war_diagram.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster_war_diagram as base  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "images" / "layout-check" / "diagram.svg"

SOURCES = [
    ("Pinned Records", "", "", ["data/ at each phase's commit,", "taken from git history"], False),
    ("Fixed Time", "", "", ["The moment just after the", "records' commit"], False),
    ("Today's Code", "", "", ["The build and the site code", "of the commit under test"], False),
]

STORED = [
    ("Phase List", "", "tests/layout/snapshots/", ["phases.json: commit, fixed", "time and note per phase"], False),
    ("Phase Snapshots", "", "tests/layout/snapshots/", ["<phase>.tar.gz: the built site", "data, about 5 MB each"], False),
]

CALCS = [
    ("Extract", "", "", ["git archive <commit> data", "into a temporary folder"], True),
    ("Build", "", "", ["ffapp build with the clock fixed", "(FFAPP_NOW); seed from league,", "season and week"], True),
    ("Archive", "", "", ["Names sorted, times zeroed,", "fixed owner: same files,", "same bytes"], False),
    ("Structure Check", "", "", ["Today's build of the same records:", "same files and key paths?"], True),
]

OUTPUTS = [
    ("Site Copy per Phase", "", "", ["Site code + the phase's snapshot", "as site/data, stamped as a", "deploy stamps it"], True),
    ("Local Server per Phase", "", "", ["Started on first use; browser", "clock fixed to the phase's time"], True),
]

FEATURES = [
    ("Layout Check", ["Every page, width and browser;", "axe-core, WCAG 2.2 AA"]),
    ("Site Deploy", ["8 shards + unit job; deploys", "only when both pass"]),
    ("site-deployed Branch", ["The code cold and hot runs use"]),
]

RUNS = [
    ("Snapshot", "python -m ffapp layout-snapshot <phase> [--pin <commit>] writes tests/layout/snapshots/<phase>.tar.gz"),
    ("Check", "python -m ffapp layout-snapshot <phase> --check (in CI: tests/test_layout_snapshots.py, unit job)"),
    ("Layout", "python -X utf8 tools/layout_run.py locally; 8 shards in the Site deploy (.github/workflows/site.yml)"),
]

COLS = [
    ("1. WHERE IT COMES FROM", "Records, a moment and the code", "g1", 270),
    ("2. WHERE IT IS STORED", "Checked in; replaced only by a rebuild", "g2", 270),
    ("3. HOW A SNAPSHOT IS MADE", "In this order; the check reruns 1-2", "g3", 290),
    ("4. WHAT THE CHECK SERVES", "Made per test session, then deleted", "g4", 300),
    ("5. WHERE IT IS USED", "The check, the deploy, the live runs", "g5", 280),
]


def build():
    base.SOURCES, base.STORED, base.CALCS, base.OUTPUTS, base.FEATURES, base.RUNS, base.COLS = SOURCES, STORED, CALCS, OUTPUTS, FEATURES, RUNS, COLS
    svg = base.build()
    return (svg.replace("HOW WAR BY ROSTER IS MADE", "HOW THE LAYOUT CHECK GETS ITS DATA").replace('"rw-t"', '"lc-t"')
            .replace("How WAR by roster is made: its sources, where the data is stored, the calculations in order, the roster WAR file and the pages that read it",
                     "How the layout check gets its data: pinned records, the frozen build, the archive, the served copy and the checks that read it")
            .replace(">Record: committed to git, kept forever<", ">Kept in git<")
            .replace(">Rebuilt by each run (build cache, deployed site or relay), never committed<", ">Made during a run, then thrown away<")
            .replace(">Calc N = section N of Calculations.txt<", ">No calculation: Calculations.txt is unchanged<"))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT}")
