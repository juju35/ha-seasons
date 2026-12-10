#!/usr/bin/env python3
"""Check the blueprint: valid YAML, every input used, and the period it picks on known dates.

The `period` template is rendered with Jinja2 for a set of dates — seasons boundaries, Easter
(computed, checked against known Easter Sundays), Valentine's Day, St Patrick's Day, Halloween,
Christmas, New Year, birthdays — with stand-ins
for the few Home Assistant helpers it uses (`today_at`, `regex_replace`, `bool`).

    pip install pyyaml jinja2
    python scripts/check_blueprint.py
"""

from __future__ import annotations

import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import jinja2
import yaml

ROOT = Path(__file__).resolve().parent.parent
BLUEPRINT = ROOT / "blueprints" / "automation" / "juju35" / "ha-seasons.yaml"
THEMES = ROOT / "themes" / "seasons.yaml"


class Loader(yaml.SafeLoader):
    pass


Loader.add_constructor("!input", lambda loader, node: {"__input__": loader.construct_scalar(node)})


def inputs(section: dict) -> dict:
    out = {}
    for key, value in section.items():
        if "input" in value:
            out.update(inputs(value["input"]))
        else:
            out[key] = value
    return out


def render(template: str, day: date, **variables) -> str:
    env = jinja2.Environment(extensions=["jinja2.ext.do"])
    env.filters["regex_replace"] = lambda s, find, repl="": re.sub(find, repl, s)
    env.filters["bool"] = lambda v: v if isinstance(v, bool) else str(v).lower() in ("true", "1", "yes", "on")
    env.globals["today_at"] = lambda _t: datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    return env.from_string(template).render(**variables).strip()


# (date, expected period) with every special period on, birthday 03-14 (and 1990-09-02).
CASES = [
    (date(2027, 3, 19), "Winter"), (date(2027, 3, 20), "Spring"), (date(2027, 6, 20), "Spring"),
    (date(2027, 6, 21), "Summer"), (date(2027, 9, 22), "Summer"), (date(2027, 9, 23), "Autumn"),
    (date(2027, 11, 30), "Autumn"), (date(2027, 12, 1), "Christmas"), (date(2027, 12, 30), "Christmas"),
    (date(2027, 12, 31), "New Year"), (date(2028, 1, 1), "New Year"), (date(2028, 1, 2), "Winter"),
    # Easter Sundays: 2026-04-05, 2027-03-28, 2028-04-16, 2030-04-21
    (date(2026, 4, 4), "Easter"), (date(2026, 4, 5), "Easter"), (date(2026, 4, 6), "Easter"),
    (date(2026, 4, 7), "Spring"), (date(2026, 4, 3), "Spring"),
    (date(2027, 3, 27), "Easter"), (date(2027, 3, 29), "Easter"), (date(2027, 3, 30), "Spring"),
    (date(2028, 4, 16), "Easter"), (date(2030, 4, 21), "Easter"),
    # Valentine's Day, St Patrick's Day, Halloween week
    (date(2027, 2, 13), "Winter"), (date(2027, 2, 14), "Valentine"), (date(2027, 2, 15), "Winter"),
    (date(2027, 3, 16), "Winter"), (date(2027, 3, 17), "St Patrick"), (date(2027, 3, 18), "Winter"),
    (date(2027, 10, 23), "Autumn"), (date(2027, 10, 24), "Halloween"), (date(2027, 10, 31), "Halloween"),
    (date(2027, 11, 1), "Autumn"),
    # birthdays take precedence over everything
    (date(2027, 3, 14), "Birthday"), (date(2027, 9, 2), "Birthday"),
]
BIRTHDAY_FIRST = [(date(2027, 2, 14), "Birthday"), (date(2027, 3, 17), "Birthday"), (date(2027, 10, 31), "Birthday")]


def main() -> int:
    errors = []
    data = yaml.load(BLUEPRINT.read_text(), Loader=Loader)
    declared = inputs(data["blueprint"]["input"])
    used = {v["__input__"] for v in data["variables"].values() if isinstance(v, dict) and "__input__" in v}
    for name in sorted(set(declared) - used):
        errors.append(f"input '{name}' is declared but never used")
    for name in sorted(used - set(declared)):
        errors.append(f"!input {name} has no declared input")

    triggers = data.get("triggers", [])
    for wanted in ({"trigger": "homeassistant", "event": "start"}, {"trigger": "event", "event_type": "automation_reloaded"}):
        if not any(all(t.get(k) == v for k, v in wanted.items()) for t in triggers):
            errors.append(f"missing trigger {wanted}")
    if not any(t.get("trigger") == "time" for t in triggers):
        errors.append("missing the midnight time trigger")

    period = next(a["variables"]["period"] for a in data["actions"] if "variables" in a and "period" in a["variables"])
    defaults = {"birthdays": ["03-14", " 1990-09-02 "], "calendar_birthday": False,
                "use_christmas": True, "use_new_year": True, "use_easter": True,
                "use_halloween": True, "use_st_patrick": True, "use_valentine": True}
    for day, want in CASES:
        got = render(period, day, **defaults)
        if got != want:
            errors.append(f"{day}: picks '{got}', expected '{want}'")
    for day, want in BIRTHDAY_FIRST:
        got = render(period, day, **dict(defaults, birthdays=[day.strftime("%m-%d")]))
        if got != want:
            errors.append(f"{day} (birthday): picks '{got}', expected '{want}'")
    # special periods switched off fall back to the season
    off = dict(defaults, use_christmas=False, use_new_year=False, use_easter=False, use_halloween=False,
               use_st_patrick=False, use_valentine=False, birthdays=[])
    for day, want in [(date(2027, 12, 10), "Autumn"), (date(2027, 12, 25), "Winter"),
                      (date(2027, 12, 31), "Winter"), (date(2026, 4, 5), "Spring"),
                      (date(2027, 2, 14), "Winter"), (date(2027, 3, 17), "Winter"), (date(2027, 10, 31), "Autumn")]:
        got = render(period, day, **off)
        if got != want:
            errors.append(f"{day} (special periods off): picks '{got}', expected '{want}'")
    if render(period, date(2027, 7, 1), **dict(defaults, calendar_birthday="True")) != "Birthday":
        errors.append("a birthday found in the calendar does not pick 'Birthday'")

    # every theme the blueprint can pick exists
    themes = set(yaml.safe_load(THEMES.read_text()))
    for p in ("Spring", "Summer", "Autumn", "Winter", "Valentine", "St Patrick", "Easter", "Halloween",
              "Christmas", "New Year", "Birthday"):
        for suffix in ("", " Lite"):
            if f"Seasons {p}{suffix}" not in themes:
                errors.append(f"theme 'Seasons {p}{suffix}' is missing from themes/seasons.yaml")

    for error in errors:
        print(error, file=sys.stderr)
    if not errors:
        print(f"blueprint ok: {len(CASES) + len(BIRTHDAY_FIRST) + 8} dates checked")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
