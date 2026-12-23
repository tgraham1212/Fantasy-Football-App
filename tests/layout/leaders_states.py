"""The leaders strip's turning state for the layout check (next-site 9.9.12.1).

The strip turns between the week's leaders and the season's only once the current week has kicked off
(9.9.12.1.1). The built leaders file is in that state only from Thursday's kickoff to the week's last game,
so tests that need both lists serve the real file with the week started: the current week's rows when it
has them, otherwise the latest week's rows standing in for them.
"""

from __future__ import annotations

import copy
import json

from tests.layout.controls import LEAGUE
from tests.layout.snapshot import site_data


def built_leaders(league: str = LEAGUE) -> dict:
    return json.loads((site_data() / league / "leaders.json").read_text(encoding="utf-8"))


def turning_leaders(league: str = LEAGUE) -> dict:
    """The league's leaders file with the current week under way."""
    data = copy.deepcopy(built_leaders(league))
    weeks = data.get("weeks") or {}
    assert weeks, "the built leaders file has no week with stats"
    now = str(data["current_week"])
    if now not in weeks:
        weeks[now] = copy.deepcopy(weeks[max(weeks, key=int)])
    data["weeks"], data["started"] = weeks, True
    return data


def route_turning(page, league: str = LEAGUE) -> dict:
    """Serve the turning leaders file to this page from now on; returns it."""
    data = turning_leaders(league)
    page.route(f"**/data/{league}/leaders.json", lambda route: route.fulfill(status=200, json=data))
    return data


def install_turning(page) -> None:
    """A View setup: serve the turning file and reload, so the strip (1000 px and wider) draws both lists."""
    route_turning(page)
    page.reload()
    try:   # a settling aid, as in conftest.open_page: the test's own waits fail it if the page is not ready
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception as exc:
        if "Timeout" not in type(exc).__name__:
            raise
    page.wait_for_timeout(300)
