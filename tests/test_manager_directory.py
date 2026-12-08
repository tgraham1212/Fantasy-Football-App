"""The Manager directory (manager-history 4.5.13 and below; next-site 9.9.5.2): one block in the
configuration that names and colours a person for every league."""

import dataclasses
import json
import re

import pytest

from ffapp.config import COLOUR_SLOTS, Config, ConfigError, ManagerEntry, league_colours, parse_config
from ffapp.export import export_site, league_export
from ffapp.managers import managers_for_league
from ffapp.store import Store, write_json
from tests.test_export import simulate_weeks, war_payload, war_player

LEAGUES = {"leagues": {"dynasty": {"league_id": "1"}, "redraft": {"league_id": "2"}}}


def _config(managers):
    return parse_config({**LEAGUES, "managers": managers})


def test_directory_is_read():
    """4.5.13: one block keyed by Sleeper user id; a name and a colour for a person, each optional, for every league."""
    config = _config({"75490097898078208": {"name_overwrite": " Tim ", "colour": "h6-light"}, "996990298775420928": {"colour": "h3-light"},
                      "795789754338783232": {}, 740044489435017216: {"name_overwrite": "Nick T"}})
    assert config.managers["75490097898078208"] == ManagerEntry(name="Tim", colour="h6-light")
    assert config.manager_names == {"75490097898078208": "Tim", "740044489435017216": "Nick T"}
    assert config.manager_colours == {"75490097898078208": "h6-light", "996990298775420928": "h3-light"}
    assert config.managers["795789754338783232"] == ManagerEntry() and set(config.leagues) == {"dynasty", "redraft"}      # one block, both leagues
    assert parse_config(LEAGUES).managers == {} and parse_config({**LEAGUES, "managers": None}).manager_names == {}


def test_duplicate_names_rejected():
    """4.5.13.3: two entries with one name, whatever the letter case, are refused and both ids are named."""
    with pytest.raises(ConfigError, match=r"managers\.1 and managers\.2 have the same name_overwrite"):
        _config({"1": {"name_overwrite": "Nick"}, "2": {"name_overwrite": "nick"}})
    assert _config({"1": {"name_overwrite": "Nick L"}, "2": {"name_overwrite": "Nick T"}}).manager_names == {"1": "Nick L", "2": "Nick T"}


@pytest.mark.parametrize("managers, message", [
    ({"abc": {"name_overwrite": "Tim"}}, "Sleeper user ids"),
    ({"1": {"nickname": "Tim"}}, "managers.1 has unknown keys: nickname"),
    ({"1": {"name_overwrite": ""}}, "1 to 20 characters"),
    ({"1": {"name_overwrite": "x" * 21}}, "1 to 20 characters"),
    ({"1": {"name_overwrite": 7}}, "1 to 20 characters"),
    ({"1": {"colour": "blue"}}, "must be one of"),
    ({"1": "Tim"}, "managers.1 must be a mapping"),
])
def test_invalid_entries_rejected(managers, message):
    """4.5.13.4: a bad id, an unknown field, an empty or over-long name and an unknown colour slot are each refused."""
    with pytest.raises(ConfigError, match=message):
        _config(managers)
    assert _config({"1": {"name_overwrite": "x" * 20, "colour": COLOUR_SLOTS[0]}}).manager_names["1"] == "x" * 20


def test_league_colours_block_points_to_the_directory():
    """Design decision 1: the old per-league colours block is refused with a message naming the directory."""
    with pytest.raises(ConfigError, match="colours moved to the managers block"):
        parse_config({"leagues": {"dynasty": {"league_id": "1", "colours": {"1": "h1-light"}}}})


def _two(store):
    """Two users of the stored league whose account names appear nowhere else in the users' details."""
    users = store.read_users("dynasty", "2026")
    blob = json.dumps([{k: v for k, v in u.items() if k not in ("display_name", "sleeper_name")} for u in users])
    return [u for u in users if u["display_name"] and len(u["display_name"]) > 4 and u["display_name"] not in blob][:2]


def test_directory_name_replaces_the_sleeper_name(seeded_store):
    """4.5: a Manager is shown under the directory name; without one, under the Sleeper display name. The account
    name stays beside it, and the stored file is not changed."""
    first, second = _two(seeded_store)
    uid, account = str(first["user_id"]), first["display_name"]
    stored = (seeded_store.season_dir("dynasty", "2026") / "users.json").read_text(encoding="utf-8")
    named = Store(seeded_store.root, names={uid: "Tim"})
    users = {str(u["user_id"]): u for u in named.read_users("dynasty", "2026")}
    assert (users[uid]["display_name"], users[uid]["sleeper_name"]) == ("Tim", account)
    other = users[str(second["user_id"])]
    assert other["display_name"] == other["sleeper_name"] == second["display_name"]             # no directory name: the account name
    assert {str(u["user_id"]): u["display_name"] for u in named.read_season("dynasty", "2026").users}[uid] == "Tim"
    assert managers_for_league(named, "dynasty")[uid].name == "Tim" and managers_for_league(seeded_store, "dynasty")[uid].name == account
    assert named.shown_name(uid, account) == "Tim" and named.shown_name("nobody", "kept") == "kept"
    assert (seeded_store.season_dir("dynasty", "2026") / "users.json").read_text(encoding="utf-8") == stored


def _directory(store, renamed):
    """A configuration naming the given accounts and giving every current Manager of the stored league a slot."""
    current = [str(u["user_id"]) for u in store.read_users("dynasty", "2026")]
    owners = {str(r.get("owner_id")) for r in store.read_rosters("dynasty", "2026") if r.get("owner_id")}
    slots = iter(COLOUR_SLOTS)
    managers = {uid: ManagerEntry(name=renamed.get(uid), colour=next(slots) if uid in owners else None) for uid in sorted(set(current) | owners)}
    return managers


def _built(store, config, out):
    users = store.read_users("dynasty", "2026")
    a, b = str(users[0]["user_id"]), str(users[1]["user_id"])
    write_json(store.root / "war" / "dynasty" / "2024.json", war_payload("2024", {"4217": war_player("George Kittle", a, [a], 1.68), "11604": war_player("Brock Bowers", b, [b], 1.54)}, through_week=14))
    write_json(store.root / "war" / "dynasty" / "2026.json", war_payload("2026", {"11604": war_player("Brock Bowers", b, [a, b], 0.9)}, cut="weekly", through_week=2))
    return export_site(store, config, out)


def test_exports_carry_directory_names(seeded_store, dynasty_config, tmp_path):
    """4.5.13.1: with two accounts renamed, no built file holds either account name outside the field kept for
    it, including names copied from odds records stored before the directory."""
    first, second = _two(seeded_store)
    simulate_weeks(seeded_store, dynasty_config, [0, 1, 2])                    # odds records stored under the account names
    renamed = {str(first["user_id"]): "Zebedee", str(second["user_id"]): "Quillon"}
    config = dataclasses.replace(dynasty_config, managers=_directory(seeded_store, renamed))
    named = Store(seeded_store.root, names=config.manager_names)
    written = _built(named, config, tmp_path / "site-data")
    assert len(written) > 10
    seen = {name: 0 for name in renamed.values()}
    for path in written:
        text = path.read_text(encoding="utf-8")
        for account in (first["display_name"], second["display_name"]):
            left = re.sub(r'"sleeper_name":\s*' + re.escape(json.dumps(account)), "", text)
            assert account not in left, f"{path.name} still holds the account name {account}"
        for name in seen:
            seen[name] += name in text
    assert all(count >= 2 for count in seen.values()), seen                     # and the directory names are what the files hold
    teams = {str(t["user_id"]): t for t in json.loads((tmp_path / "site-data" / "dynasty.json").read_text(encoding="utf-8"))["teams"]}
    assert teams[str(first["user_id"])]["display_name"] == "Zebedee"


def test_sleeper_name_kept(seeded_store, dynasty_config, tmp_path):
    """4.5.13.2: the Manager file holds the Sleeper display name beside the shown name."""
    first, second = _two(seeded_store)
    simulate_weeks(seeded_store, dynasty_config, [0, 1])
    config = dataclasses.replace(dynasty_config, managers=_directory(seeded_store, {str(first["user_id"]): "Derrick"}))
    _built(Store(seeded_store.root, names=config.manager_names), config, tmp_path / "site-data")
    managers = {m["user_id"]: m for m in json.loads((tmp_path / "site-data" / "dynasty" / "managers.json").read_text(encoding="utf-8"))["managers"]}
    one, other = managers[str(first["user_id"])], managers[str(second["user_id"])]
    assert (one["name"], one["sleeper_name"]) == ("Derrick", first["display_name"])
    assert other["name"] == other["sleeper_name"] == second["display_name"]


def test_colours_distinct_within_a_league(seeded_store, dynasty_config):
    """9.9.5.2: two current Managers of one league in one slot, or a current Manager with none, stop the build with
    their names; the same slot for people in different leagues is fine."""
    config = Config(leagues=dynasty_config.leagues, managers={"1": ManagerEntry("Ann", "h1-light"), "2": ManagerEntry("Bob", "h1-light"), "3": ManagerEntry(None, "h2-deep")})
    assert league_colours(config, "dynasty", {"1": "Ann", "3": "Cy"}) == {"1": "h1-light", "3": "h2-deep"}
    assert league_colours(config, "redraft", {"2": "Bob"}) == {"2": "h1-light"}                # the slot Ann has, in another league
    with pytest.raises(ConfigError, match="dynasty: current Managers share a colour: h1-light: Ann, Bob"):
        league_colours(config, "dynasty", {"1": "Ann", "2": "Bob"})
    with pytest.raises(ConfigError, match="dynasty: current Managers with no colour in the managers block: Dee"):
        league_colours(config, "dynasty", {"1": "Ann", "9": "Dee"})
    # the build itself stops
    simulate_weeks(seeded_store, dynasty_config, [0, 1])
    users = [str(r["owner_id"]) for r in seeded_store.read_rosters("dynasty", "2026") if r.get("owner_id")]
    clash = dataclasses.replace(dynasty_config, managers={uid: ManagerEntry(None, "h1-light") for uid in users})
    with pytest.raises(ConfigError, match="share a colour"):
        league_export(seeded_store, clash, "dynasty")
    assert all(t["colour"] is None for t in league_export(seeded_store, dynasty_config, "dynasty")["teams"])      # no directory: every Manager grey
