"""The run's clock: the real UTC time, or a fixed one.

A layout snapshot (layout-checks 9.4.6.2, docs/layout-check.md) is built from records pinned at a past commit
with the clock fixed to that commit's time, so the build chooses the same live week and writes the same made-at
stamps every time. Every place the build reads the time calls ``now()`` (or ``stamp()``) instead of
``datetime.now(timezone.utc)``. Without a fixed time, ``now()`` is the real time.
"""

from __future__ import annotations

import os
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Iterator

ENV = "FFAPP_NOW"   # an ISO time ("2026-12-13T15:34:29Z") that fixes the clock for a whole process

_fixed: datetime | None = None


def _parse(text: str) -> datetime:
    when = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    return (when if when.tzinfo else when.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)


def set_now(when: datetime | None) -> None:
    """Fix the clock at ``when`` (UTC); None returns it to the environment or the real time."""
    global _fixed
    _fixed = None if when is None else (when if when.tzinfo else when.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)


def now() -> datetime:
    """The fixed time if one is set (by ``set_now`` or the FFAPP_NOW environment variable), else the real UTC time."""
    if _fixed is not None:
        return _fixed
    text = os.environ.get(ENV)
    if text:
        return _parse(text)
    return datetime.now(timezone.utc)


def fixed_time() -> datetime | None:
    """The fixed time if one is set, else None (the real clock is running)."""
    if _fixed is not None:
        return _fixed
    text = os.environ.get(ENV)
    return _parse(text) if text else None


def stamp() -> str:
    """``now()`` as the ISO text the site files carry (seconds, with the UTC offset)."""
    return now().isoformat(timespec="seconds")


@contextmanager
def fixed(when: datetime) -> Iterator[datetime]:
    """Fix the clock for the block, then put back what was there before."""
    global _fixed
    before = _fixed
    set_now(when)
    try:
        yield _fixed
    finally:
        _fixed = before
