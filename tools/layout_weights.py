"""Write tests/layout/weights.json: the seconds each layout test takes, which the code-push workflow uses
to deal the tests into shards of about equal time (layout-checks 9.4.3.2; tests/conftest.py).

Run the whole layout check once with every duration printed, then this tool on its output:
    python -X utf8 -m pytest tests/layout --durations=0 -o addopts= -q > layout-run.txt
    python -X utf8 tools/layout_weights.py layout-run.txt
Run it again after adding a batch of layout tests or when the shards drift apart. A test not in the
file counts as the median, so new tests work without it.
"""
import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "tests" / "layout" / "weights.json"
LINE = re.compile(r"^\s*([0-9.]+)s\s+(setup|call|teardown)\s+(tests[/\\]layout[/\\]\S+)")


def weights(text: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for line in text.splitlines():
        m = LINE.match(line)
        if m:
            key = m.group(3).replace("\\", "/")
            out[key] = round(out.get(key, 0.0) + float(m.group(1)), 1)
    return dict(sorted(out.items()))


if __name__ == "__main__":
    found = weights(Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace"))
    if len(found) < 100:
        raise SystemExit(f"only {len(found)} layout tests found in {sys.argv[1]}: was the run made with --durations=0?")
    OUT.write_text(json.dumps(found, indent=0) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(found)} tests, {sum(found.values()) / 60:.0f} minutes in all)")
