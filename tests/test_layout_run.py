"""tools/layout_run.py: which layout tests a list of changed files asks for."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import layout_run  # noqa: E402

LAYOUT = Path(__file__).resolve().parent / "layout"


def test_a_page_file_asks_for_its_page():
    groups, files, _ = layout_run.plan(["site/next/managers.css", "site/next/managers-trades.js", "docs/trades.md", "tests/test_trades.py"])
    assert groups == {"managers"} and files == set()
    targets, keep = layout_run.selection(groups, files)
    assert "tests/layout/test_next_manager_trades.py" in targets and "tests/layout/test_layout.py" in targets
    assert "(test_layout and ((next and manager)))" in keep and "test_next_managers" in keep


def test_a_shared_or_unknown_file_asks_for_everything():
    for path in ("site/next/shell.css", "site/next/names.js", "site/styles.css", "site/next/brand-new.js", "src/ffapp/trades.py",
                 "tests/layout/controls.py", "tests/layout/textfit.py", "tests/layout/conftest.py"):
        groups, _, reasons = layout_run.plan(["site/next/managers.css", path])
        assert groups == layout_run.ALL and reasons, path


def test_a_test_file_or_its_states_asks_for_itself():
    groups, files, _ = layout_run.plan(["tests/layout/test_next_week.py", "tests/layout/managers_states.py", "tests/layout/weights.json"])
    assert groups == {"managers"} and files == {"test_next_week.py"}
    targets, keep = layout_run.selection(groups, files)
    assert "tests/layout/test_next_week.py" in targets and "test_next_week" in keep


def test_documents_and_records_ask_for_nothing():
    assert layout_run.plan(["docs/draft.md", "data/odds/x.json", "Calculations.txt", "site/data/dynasty.json"])[:2] == (set(), set())


def test_every_named_test_and_states_file_exists():
    for name, spec in layout_run.GROUPS.items():
        for f in (*spec["tests"], *spec["states"]):
            assert (LAYOUT / f).exists(), (name, f)
