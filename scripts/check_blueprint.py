#!/usr/bin/env python3
"""Check the blueprint: valid YAML, every input used, and the period it picks on known dates.

The `period` template is rendered with Jinja2 for a set of dates — seasons boundaries, Easter
(computed, checked against known Easter Sundays), Valentine's Day, St Patrick's Day, Halloween,
Christmas, New Year, birthdays, and the optional holidays (wedding anniversaries, Lunar New Year,
Diwali, Ramadan and Eid, Hanukkah, King's Day, Pride) and the calendar holidays (Saint Nicholas,
Saint Lucy, Epiphany, Candlemas, Carnival, May Day, Mother's and Father's Days, Fête de la Musique,
Bastille Day, back to school, Oktoberfest, Thanksgiving, Day of the Dead, Holi) — with stand-ins
for the few Home Assistant helpers it uses (`today_at`, `regex_replace`, `bool`).

    pip install pyyaml jinja2
    python scripts/check_blueprint.py
"""

from __future__ import annotations

import re
import sys
from datetime import date, datetime, timedelta, timezone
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
    env.globals["timedelta"] = timedelta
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
# the optional holidays, all switched on, with a wedding anniversary on 06-21
HOLIDAYS = [
    (date(2027, 6, 21), "Wedding"), (date(2027, 6, 20), "Pride"), (date(2027, 6, 1), "Pride"), (date(2027, 7, 1), "Summer"),
    # Lunar New Year 2027-02-06 (eve to the third day), 2028-01-26
    (date(2027, 2, 4), "Winter"), (date(2027, 2, 5), "Lunar New Year"), (date(2027, 2, 8), "Lunar New Year"),
    (date(2028, 1, 26), "Lunar New Year"),
    # Ramadan 2027-02-08, Eid al-Fitr 2027-03-09 (+2 days); Valentine's and St Patrick's Days win their day
    (date(2027, 2, 9), "Ramadan"), (date(2027, 2, 14), "Valentine"), (date(2027, 3, 11), "Ramadan"),
    (date(2027, 3, 12), "Winter"), (date(2027, 2, 8), "Lunar New Year"),
    # a Ramadan across the year end: 2030-12-26 to 2031-01-26 (Hanukkah, Christmas and New Year win their days)
    (date(2030, 12, 26), "Hanukkah"), (date(2030, 12, 31), "New Year"), (date(2031, 1, 2), "Ramadan"), (date(2031, 1, 15), "Ramadan"),
    # Diwali 2027-10-29 (Dhanteras 27 to Bhai Dooj 31), over Halloween; 2031-11-14
    (date(2027, 10, 26), "Halloween"), (date(2027, 10, 27), "Diwali"), (date(2027, 11, 1), "Autumn"), (date(2027, 10, 31), "Diwali"),
    (date(2031, 11, 14), "Diwali"),
    # Hanukkah: first candle 2027-12-24 (over Christmas), 2028-12-12
    (date(2027, 12, 23), "Christmas"), (date(2027, 12, 24), "Hanukkah"), (date(2027, 12, 30), "Hanukkah"),
    (date(2027, 12, 31), "New Year"), (date(2028, 12, 12), "Hanukkah"), (date(2028, 12, 20), "Christmas"),
    # King's Day: 27 April, or 26 April when the 27th is a Sunday (2025, 2031, 2036)
    (date(2027, 4, 27), "Kings Day"), (date(2027, 4, 26), "Spring"), (date(2031, 4, 26), "Kings Day"),
    (date(2031, 4, 27), "Spring"), (date(2036, 4, 26), "Kings Day"),
]
# the calendar holidays, all switched on (Mother's Day in France, Father's Day on the third Sunday of
# June, back to school on 09-02), next to the defaults
CALENDAR = [
    (date(2027, 12, 6), "Saint Nicholas"), (date(2027, 12, 5), "Christmas"), (date(2027, 12, 13), "Saint Lucy"),
    (date(2028, 1, 6), "Epiphany"), (date(2028, 2, 2), "Candlemas"), (date(2028, 5, 1), "May Day"),
    # Mardi Gras: 2027-02-09 (Easter 03-28), 2028-02-29 (Easter 04-16)
    (date(2027, 2, 9), "Carnival"), (date(2027, 2, 10), "Winter"), (date(2028, 2, 29), "Carnival"),
    # Mother's Day in France: last Sunday of May, first Sunday of June when that is Whit Sunday
    # (2027-05-30; 2028: Pentecost 06-04, so 05-28; 2042: Pentecost 05-25, so 06-01)
    (date(2027, 5, 30), "Mothers Day"), (date(2028, 5, 28), "Mothers Day"), (date(2042, 6, 1), "Mothers Day"),
    (date(2042, 5, 25), "Spring"),
    # Father's Day: third Sunday of June (2027-06-20, 2028-06-18); Fête de la Musique 21 June over summer
    (date(2027, 6, 20), "Fathers Day"), (date(2028, 6, 18), "Fathers Day"), (date(2027, 6, 21), "Music Day"),
    (date(2027, 7, 14), "Bastille Day"), (date(2027, 9, 2), "Back To School"),
    # Oktoberfest: 2026-09-19 to 10-04, 2027-09-18 to 10-03 (extended to 3 October), 2029-09-22 to 10-07
    (date(2026, 9, 19), "Oktoberfest"), (date(2026, 10, 4), "Oktoberfest"), (date(2026, 10, 5), "Autumn"),
    (date(2027, 9, 17), "Summer"), (date(2027, 9, 18), "Oktoberfest"), (date(2027, 10, 3), "Oktoberfest"),
    (date(2029, 9, 22), "Oktoberfest"), (date(2029, 10, 7), "Oktoberfest"), (date(2029, 10, 8), "Autumn"),
    # Thanksgiving: fourth Thursday of November (2027-11-25, 2028-11-23)
    (date(2027, 11, 25), "Thanksgiving"), (date(2027, 11, 24), "Autumn"), (date(2028, 11, 23), "Thanksgiving"),
    (date(2027, 11, 1), "Day Of The Dead"), (date(2027, 11, 2), "Day Of The Dead"), (date(2027, 11, 3), "Autumn"),
    # Holi 2027-03-22, 2030-03-20
    (date(2027, 3, 22), "Holi"), (date(2030, 3, 20), "Holi"), (date(2027, 3, 24), "Spring"),
]
# the other rules of Mother's and Father's Days
MOTHERS_FATHERS = [
    ("second_sunday_may", "saint_joseph", date(2027, 5, 9), "Mothers Day"), ("second_sunday_may", "saint_joseph", date(2027, 5, 30), "Spring"),
    ("mothering_sunday", "saint_joseph", date(2027, 3, 7), "Mothers Day"), ("mothering_sunday", "saint_joseph", date(2027, 3, 19), "Fathers Day"),
    ("off", "off", date(2027, 5, 30), "Spring"), ("off", "off", date(2027, 6, 20), "Spring"),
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
    tables = {k: v for k, v in data["variables"].items() if k.endswith("_days")}
    for name, ranges in tables.items():
        years = sorted({int(a[:4]) for a, _b in ranges})
        if years[0] > 2027 or years[-1] < 2045 or any(not a <= b for a, b in ranges):
            errors.append(f"{name}: expected ordered ranges covering 2027 – 2045")
    defaults = {"birthdays": ["03-14", " 1990-09-02 "], "calendar_birthday": False, "weddings": [],
                "use_christmas": True, "use_new_year": True, "use_easter": True,
                "use_halloween": True, "use_st_patrick": True, "use_valentine": True,
                "use_lunar_new_year": False, "use_diwali": False, "use_ramadan": False,
                "use_hanukkah": False, "use_kings_day": False, "use_pride": False,
                "use_saint_nicholas": False, "use_saint_lucy": False, "use_epiphany": False, "use_candlemas": False,
                "use_carnival": False, "use_may_day": False, "mothers_day": "off", "fathers_day": "off",
                "use_music_day": False, "use_bastille_day": False, "back_to_school": "", "use_oktoberfest": False,
                "use_thanksgiving": False, "use_day_of_the_dead": False, "use_holi": False, **tables}
    for day, want in CASES:
        got = render(period, day, **defaults)
        if got != want:
            errors.append(f"{day}: picks '{got}', expected '{want}'")
    holidays = dict(defaults, weddings=[" 2011-06-21"], use_lunar_new_year=True, use_diwali=True, use_ramadan=True,
                    use_hanukkah=True, use_kings_day=True, use_pride=True)
    for day, want in HOLIDAYS:
        got = render(period, day, **holidays)
        if got != want:
            errors.append(f"{day} (holidays on): picks '{got}', expected '{want}'")
    calendar = dict(defaults, birthdays=["03-14"], use_saint_nicholas=True, use_saint_lucy=True, use_epiphany=True,
                    use_candlemas=True, use_carnival=True, use_may_day=True, mothers_day="france",
                    fathers_day="third_sunday_june", use_music_day=True, use_bastille_day=True, back_to_school="09-02",
                    use_oktoberfest=True, use_thanksgiving=True, use_day_of_the_dead=True, use_holi=True)
    for day, want in CALENDAR:
        got = render(period, day, **calendar)
        if got != want:
            errors.append(f"{day} (calendar holidays on): picks '{got}', expected '{want}'")
    for mothers, fathers, day, want in MOTHERS_FATHERS:
        got = render(period, day, **dict(calendar, mothers_day=mothers, fathers_day=fathers))
        if got != want:
            errors.append(f"{day} (mother's day {mothers}, father's day {fathers}): picks '{got}', expected '{want}'")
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
              "Christmas", "New Year", "Birthday", "Lunar New Year", "Diwali", "Ramadan", "Hanukkah", "Kings Day",
              "Pride", "Wedding", "Saint Nicholas", "Saint Lucy", "Epiphany", "Candlemas", "Carnival", "May Day",
              "Mothers Day", "Fathers Day", "Music Day", "Bastille Day", "Back To School", "Oktoberfest",
              "Thanksgiving", "Day Of The Dead", "Holi"):
        for suffix in ("", " Lite"):
            if f"Seasons {p}{suffix}" not in themes:
                errors.append(f"theme 'Seasons {p}{suffix}' is missing from themes/seasons.yaml")

    for error in errors:
        print(error, file=sys.stderr)
    if not errors:
        print(f"blueprint ok: {len(CASES) + len(HOLIDAYS) + len(CALENDAR) + len(MOTHERS_FATHERS) + len(BIRTHDAY_FIRST) + 8} dates checked")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
