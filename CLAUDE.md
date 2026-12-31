# Repository guide for agents

## Commits
- Write every commit message in **English**, following **Conventional Commits**:
  `type(scope): subject` — types: `feat`, `fix`, `chore`, `docs`, `style`, `refactor`,
  `perf`, `test`, `build`, `ci`, `revert`. Subject in imperative mood, lower case,
  no trailing period, ≤ 72 chars.
- Author identity must be **juju35** (`juju35 <julienstephan29@gmail.com>`), never an assistant identity.
- Messages are checked by **commitlint** (Conventional Commits) via the pre-commit
  `commit-msg` hook; run `pre-commit install` once so the hook is active locally.
- **External contributions**: add the contributor as a commit **co-author** (their GitHub
  noreply address) **only** when they supplied a patch/PR or a translation — never for a
  mere idea or feature issue.
- Keep history clean and linear: small, focused commits, one logical change each.
- `main` is protected by a ruleset: **squash-merge only**, the commit message is the PR
  **title + description** (not the commit list); tags follow a `v*` ruleset.

## Before opening a PR — run the checks locally
CI mirrors these; running them first avoids round-trips:
```sh
pre-commit run -a          # ruff, vulture, build check, blueprint check, screenshots, commitlint
npx --yes jscpd@5.4.2 .
```

## Generated theme
`themes/seasons.yaml` and `scenery/*.svg` are **generated** by `scripts/build_themes.py`: never edit
them by hand. Change the scripts, run `python scripts/build_themes.py`, and commit everything. The scenery lives in `scripts/scenery.py`
(seasons, Valentine's Day, St Patrick's Day, Easter, Halloween), `scripts/birthday.py`, `scripts/interiors.py`
(the rooms of the indoor scenes: walls, floor, window, curtains, table), `scripts/street.py` (façades drawn once and repeated by
`terrace()`, `paving()` in perspective), `scripts/fireworks.py`, `scripts/dragon.py` and `scripts/lunar_street.py` (Lunar New Year), `scripts/houses.py`
(the houses and large trees, placed with `art(name, x, y, scale, dark)`, which also recolors them for the night), `scripts/new_year.py`,
`scripts/beach.py` (the sandcastle of Summer), `scripts/boats.py` (its boats, placed with `art()` too), `scripts/props.py` (what furnishes the scenes — town houses, stalls, instruments, tables, vehicles — placed with `art()`; names in `LAMPLIT` of houses.py only dim at night; `lunar()`, the moon of every night), `scripts/haunted.py` (Halloween: the manor, tombstones and thickets, plus the ghosts, bats and pumpkins that move), `scripts/school.py` (Back To School), `scripts/festivals.py`
(Lunar New Year, Diwali, Ramadan and Eid, Hanukkah, King's Day, Pride, weddings — same helpers and layers), `scripts/holidays.py`
(the calendar holidays, Saint Nicholas to Holi, with `figure()` for people in adult or child proportions) and `scripts/christmas.py` (the Starry Night drawings of
ha-christmas, **copied** on purpose — repos stay independent; keep it in step by hand). The
`build-themes` pre-commit hook and the Validate workflow (`--check`) fail if the YAML is not up to
date, or if a status color, the text, the secondary text or the accent falls below 4.5:1 on a card
or tile over the page gradient or the large shapes of the scenery. Every theme also ships a still
`… Lite` version (no animation) for wall panels and low-power devices: keep both in sync through the
script.

How a scene is built (`scenery.py`):
- **Layers.** Each scene renders as `base` (still landscape), `motion` (only what moves, animated)
  or `all` (everything, still: the Lite themes). The animated themes stack `motion` over `base`, so
  the browser only redraws the small moving layer. Wrap every moving part with `motion()`; it must
  be self-contained (its own `transform`, no parent group) and have a resting position of its own,
  since `all` strips the SMIL animations. A moving part is drawn over the whole landscape: keep it
  where nothing should cover it (sky, foreground) — e.g. only the front row of windows twinkles, and a cloud behind a
  building stays still (`cloud(…, drift=0)`).
  Never animate a large group (a tree crown): it forces a full redraw at every frame.
- **Width.** Scenes span `X0 = -360` to 720: full-width shapes start at `X0` (`ridge()`, `grass()`,
  `stars()` already do), so wide screens show more landscape instead of cropping the top.
- **Evening.** In dark mode the children have gone home; the parents of Mother's and Father's Day and everyone at New Year stay.
- **Crossing.** Whoever travels across a scene (`crossing()`) starts and ends beyond both edges: nobody appears or vanishes on screen. Nobody
  goes back and forth either (a duck or a boat would move backwards). What it passes behind joins the moving layer, drawn after it
  (the anglers of Father's Day, the planters of King's Day), or its outline goes to `behind()`, which cuts the moving part out along it
  (fireworks behind roofs and towers).
- **Phones.** A 390 px wide phone shows about x = 486 to 720: keep the main subject there. `veil()` lays a mist behind the
  cards in portrait only, so section titles stay readable.
- **Level of detail.** No plain shapes: a new object goes to `props.py` (or `houses.py`) with its materials, joints, light and shadow, at the level of the houses.
- **Ids.** Never give a gradient an id that reads as a hex colour (`acb`): the night recolours it. The build fails on a reference declared nowhere in its file.
- **Readability.** Register the large colors a card may sit on with `big()`: the build checks every
  status color, text and accent over them. Christmas uses the colors of `christmas.STARRY_NIGHT`.

**Never embed an image in the YAML**: Home Assistant sends every theme to every browser each time it opens
(an 18 MB file kept the interface from loading, #31), so the build fails above 1 MiB. The theme loads the
scenery from jsDelivr, `…/gh/juju35/ha-seasons@vX.Y.Z/scenery/<theme>-<mode>-<layer>.svg`, where X.Y.Z is the release
in which that file last changed (cached for a year by browsers; an unchanged scene keeps its address). So:
- a change to the scenery always needs a **version bump**: set the version in `CHANGELOG.md` first, then build;
- have the release tags at hand (`git fetch --tags`) when building: the build compares each file with the
  release its address names, and fails if they differ (so does CI);
- **any** bump made while the previous version is still unreleased needs a rebuild too, even without a change to
  the scenery: a skipped version never gets a tag, so its addresses must move to the new one (CI checks it);
- the scenery of a version is only online once that version is **released**: until then `main` shows the gradient
  for the scenes it changed. Do not open those addresses before the release, the CDN could remember the miss.

Keep the scenery light. Prefer one path per color (leaves, grass,
distant trees, windows) and whole-unit coordinates for dense geometry.
`svg()` compacts every scene losslessly (`compact()`, `dots()`, `classes()`: repeated paints become CSS
classes) and writes a drawing of `houses.py` placed several times only once (`reuse()`): keep paint in presentation attributes (`fill`, `stroke`…), not in `style`, so it can be shared.

## Blueprint
`blueprints/automation/juju35/ha-seasons.yaml` picks the theme of the day (`Seasons <Period>`, plus
` Lite` when asked) and calls `frontend.set_theme`. Priority: birthday > wedding > New Year > Saint Nicholas > Saint Lucy > Hanukkah >
Christmas > Easter > Carnival > Mother's Day > Father's Day > Music Day > Bastille Day > Epiphany > Candlemas > May Day >
Thanksgiving > Day of the Dead > Holi > Lunar New Year > Diwali > Halloween > St Patrick > Valentine > King's Day >
Back To School > Oktoberfest > Ramadan > Pride > season (the holidays of `festivals.py` and `holidays.py` are off by default).
Hanukkah, Lunar New Year, Diwali, Ramadan and Holi use the
`*_days` tables of the blueprint (first and last day, 2027 – 2045): extend them before 2045. `scripts/check_blueprint.py` (pre-commit hook `blueprint`, run in CI) renders the
`period` template on known dates (season boundaries, Easter Sundays, Christmas, New Year,
birthdays): add a case for any rule you change. Theme names are an API: renaming one breaks users'
blueprints and profiles.

The theme must not restyle headers: `app-header-*` and `sidebar-*` stay as in ha-neutral, and
ha-dashboard-header banners keep their own look.

## Releasing — how it works here
**No merge publishes a release**, a `feat` or a `fix` included: a release is started by hand only, with the Release
workflow (`gh workflow run release.yml`), when the maintainer asks for it. It publishes the version of `main` if it
has no tag yet. The notes
gather the CHANGELOG sections of every version since the previous tag.
`release-notes.sh` opens them with a call for support (Buy Me a Coffee, a star): never write these in the CHANGELOG.
(a theme repo has no `package.json`). **Never create a tag by hand.**

The `Version consistency` check (validate.yml) requires the top CHANGELOG entry to read
`## X.Y.Z - date`, or the release fails.

## Bumping the version
This is a **THEME** repo. A bump is complete only when **every** file below
carries the new version, updated together in one commit:
1. `CHANGELOG.md` → add a "## X.Y.Z - YYYY-MM-DD" section at the top (`### Features` | `Fixes` | `Performance` | `Maintenance`).
- Bump rule: `fix` → patch, `feat` → minor, breaking change → major.
- **Bump only when what users install changes** (shipped code, translations, assets of the
  release). CI, workflows, tests, screenshots, README, lint config, CLAUDE.md: no bump, no
  CHANGELOG entry, no version in the title (e.g. `ci: …`, `docs: …`, `test: …`, `chore: …`).
- A change that waits for the next version goes under `## Unreleased` at the top of the changelog, without a
  bump; the next bump turns that heading into its own `## X.Y.Z - YYYY-MM-DD` section.
- A bumping PR/commit title carries the version in parentheses, e.g. `feat: new option (X.Y.Z)`.

## README layout
- Header order: H1, then the badge row, then the repo's **own logo** centered under the badges —
  `<p align="center"><img src=".../images/icon.svg" width="120"></p>`.
- Keep the call for support under the logo (the Buy Me a Coffee button and a star, short): the Marketplace hides the badge row.
- **Brand logos**: right after the own logo, a centered `<p align="center">` row of the
  supported brands’ logos
  (`images/*.png|svg`), each linking to the brand site where relevant.
- Keep image `width`/`height` bounded so it doesn't render oversized (HACS/Marketplace).
- The README is consumed by the **homeassistant-projects** showcase site at build — keep its
  structure intact. Keep the **Marketplace** install section (badge/button, "Settings →
  Marketplace → Add from link", `/local/community/` resources) and the **Buy Me a Coffee**
  link; the public description must not mention the author's city.

## Supported integrations
Not applicable — this is a theme repository, it has no `## Supported integrations` section.

## Translations
Not applicable — themes and blueprints have no translatable strings; the blueprint and the README
are in English.

## Screenshots
Rendered by `scripts/screenshots.py` (Playwright, mock dashboard on the still `Lite` version of each
theme and mode, so captures are reproducible), plus one GIF per theme and mode of the animated version
(scenery drawn as inline SVGs whose SMIL clock is paused and stepped frame by frame, so GIFs are
reproducible too; needs ffmpeg). Keep the GIFs light — 560 px wide, 8 fps, 6 s, 96 colors (a theme whose main
animation needs another window sets it in `GIF_TIMING`: Christmas shows Santa's ride over the free sky,
11–27 s; the presentation video of homeassistant-projects plays its 7th second) — and
shown with `loading="lazy"` in the README. Re-run it after any visual change and commit the PNGs and
GIFs; there is no Screenshots workflow in this repo.

No capture that serves no purpose: every file in `screenshots/` is shown in the README, and the README shows only captures the scripts render — `scripts/check_screenshots.py` (pre-commit hook `screenshots-used`, run in CI) fails otherwise. A capture no longer shown is removed from the screenshot list and deleted; a new one is added to the README with its twin. Tests on `screenshots/` flag only orphan files, never a capture just listed and not rendered yet.

## Conventions
- Prefer YAML over UI configuration; keep configurations minimal; test iteratively.
- Keep `ha-*` repos **independent**: no shared/factored code across repos — duplication is fine.
- English-only README; mock/neutral data in any published screenshot.
- Call it the **Marketplace** (Home Assistant 2026.11), not HACS, in docs, issue comments
  and user replies.
- Reply to GitHub issues in the **language of the issue / reporter**, not French by default.
