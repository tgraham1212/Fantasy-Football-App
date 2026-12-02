"""Player bios (player-bios 6.8): Sleeper's details for each fantasy Player, kept as a durable record.

Each refresh already downloads Sleeper's Player list for the injury statuses. At most once in 7 days the
list is cut down to the fantasy positions and the fields below and saved to ``data/players/bios.json``
(``{saved_at, players: {id: bio}}``). A Player who has left the list keeps his bio. The rookie season
is the season of the save minus his years of experience, set the first time it is known and kept after.
For a Player with no bio, the rookie season comes from the first league draft that lists him with zero
years of experience.
"""

from __future__ import annotations

import logging
from datetime import date

from ffapp.espn import FANTASY_POSITIONS
from ffapp.store import Store

log = logging.getLogger(__name__)

SAVE_EVERY_DAYS = 7
BIO_FIELDS = {  # Sleeper player-list field -> saved name
    "birth_date": "birth_date",
    "college": "college",
    "height": "height",
    "weight": "weight",
    "number": "number",
    "team": "team",
    "position": "position",
    "years_exp": "years_exp",
}


def _name(rec: dict) -> str | None:
    return rec.get("full_name") or " ".join(x for x in (rec.get("first_name"), rec.get("last_name")) if x) or None


def _fantasy_position(rec: dict) -> str | None:
    """The Player's fantasy position: Sleeper's position when it is one, else the first of his listed
    fantasy positions (a fullback is listed as FB with a fantasy position of RB)."""
    if rec.get("position") in FANTASY_POSITIONS:
        return rec["position"]
    return next((p for p in rec.get("fantasy_positions") or [] if p in FANTASY_POSITIONS), None)


def bios_from_players(payload: dict) -> dict[str, dict]:
    """``{player_id: bio}`` for the fantasy-position Players in Sleeper's list, each field as Sleeper
    gives it and left out when Sleeper leaves it empty (6.8)."""
    out: dict[str, dict] = {}
    for pid, rec in (payload or {}).items():
        position = _fantasy_position(rec) if isinstance(rec, dict) else None
        if position is None:
            continue
        bio = {name: rec[key] for key, name in BIO_FIELDS.items() if rec.get(key) not in (None, "")}
        bio["position"] = position
        if _name(rec):
            bio["name"] = _name(rec)
        out[str(pid)] = bio
    return out


def merge_bios(stored: dict[str, dict], fresh: dict[str, dict], season: int) -> dict[str, dict]:
    """The stored bios brought up to date: a Player in the new list takes its values, a Player missing
    from it keeps his bio (6.8.2), and a rookie season once set is kept (6.8.1)."""
    out = {pid: dict(bio) for pid, bio in stored.items()}
    for pid, bio in fresh.items():
        merged = dict(bio)
        known = (stored.get(pid) or {}).get("rookie_season")
        if known is not None:
            merged["rookie_season"] = known
        elif isinstance(bio.get("years_exp"), int) and bio["position"] != "DEF":
            merged["rookie_season"] = season - bio["years_exp"]
        out[pid] = merged
    return dict(sorted(out.items()))


def save_bios(store: Store, players_payload: dict | None, season: str | int, today: date) -> str:
    """Save the bios from the Player list the refresh already holds. Returns ``"saved"``, ``"fresh"``
    (saved within the last 7 days, left as they are: 6.8.3) or ``"failed"`` (no usable Player list;
    the stored bios are left unchanged: 6.8.4)."""
    stored = store.read_bios() or {}
    saved_at = stored.get("saved_at")
    if saved_at and (today - date.fromisoformat(saved_at)).days < SAVE_EVERY_DAYS:
        return "fresh"
    fresh = bios_from_players(players_payload) if isinstance(players_payload, dict) else {}
    if not fresh:
        log.warning("bios not saved: the Player list was empty or unreadable")
        return "failed"
    store.write_bios({"saved_at": today.isoformat(), "players": merge_bios(stored.get("players") or {}, fresh, int(season))})
    log.info("bios saved: %d Players", len(fresh))
    return "saved"


def draft_rookie_seasons(drafts: dict[str, list[dict]]) -> dict[str, int]:
    """``{player_id: season}`` from league drafts: the first season a draft lists the Player with zero
    years of experience (6.8.1.1). ``drafts`` is ``{season: [pick, ...]}``, each pick with a ``player``
    of ``id``, ``exp`` and ``pos``."""
    out: dict[str, int] = {}
    for season in sorted(drafts):
        for pick in drafts[season]:
            player = pick.get("player") or {}
            pid = str(player.get("id"))
            if player.get("exp") == 0 and player.get("pos") != "DEF" and pid not in out:
                out[pid] = int(season)
    return out


def rookie_seasons(bios: dict | None, drafts: dict[str, list[dict]] | None = None) -> dict[str, int]:
    """``{player_id: rookie season}``: from the bio where there is one, else from the league drafts. A
    Player in neither has no rookie season and is eligible for no rookie award."""
    out = draft_rookie_seasons(drafts or {})
    for pid, bio in ((bios or {}).get("players") or {}).items():
        if bio.get("rookie_season") is not None:
            out[pid] = int(bio["rookie_season"])
    return out
