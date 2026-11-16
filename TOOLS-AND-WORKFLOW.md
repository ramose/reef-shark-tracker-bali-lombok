# Reef Shark Tracker Bali-Lombok — Tools & Workflow

A simple report on how this website is built, where its data comes from, and how it is kept up to date.

## The website at a glance

- **What it is:** a public, static web page. No logins, no backend, no database, nothing saved server-side.
- **Main file:** `index.html` (about 2.8 MB, self-contained, 7 inlined assets). An identical copy is kept as `reef-shark-tracker-bali-lombok.html`.
- **No build step:** there is no framework, no bundler, and no compilation. Editing the HTML and pushing it is the whole deploy.
- **Page order:** header → Latest sightings → Spotter's log → hotspot map → residents (species) → day on the reef → evidence → footer.

## Tools used

| Area | Tool | What it does |
|---|---|---|
| Page | Plain HTML + CSS + JavaScript | The whole site is one static file. |
| Main map | HatchMaps (primary) → OpenFreeMap via MapLibre GL 4.7.1 (backup) → bundled schematic (last resort) | If a tile service fails, the map falls back to the next one, then to a built-in drawing of Bali, Lombok, Nusa Penida and the Gilis, then to a text list. |
| Latest Sightings map | Leaflet 1.9.4 + OpenFreeMap tiles | Small map under the Latest Sightings table. Tapping a row drops a pin at that sighting's coordinates. |
| Real data | GBIF occurrence API (`api.gbif.org`) | The only live data source. See below. |
| Weekly update | Python script + GitHub Actions | Fetches new GBIF records every Monday and updates `sightings.json`. |
| Hosting / version control | GitHub repo `ramose/reef-shark-tracker-bali-lombok` (public) | Every change is a commit. Vercel import (to get a live URL) is a manual step — the Vercel connector cannot create projects. |
| Building & checking | Muse, `node --check`, `curl`, a local Python HTTP server | JS syntax checks, endpoint checks (200 OK), and serving the page locally to test before pushing. |

## Where the data comes from

The only real data on the page is **GBIF sighting records** — records of sharks people actually saw and reported, not live positions.

- **Source:** GBIF occurrence search, in the Bali–Lombok box: longitude 114–117, latitude −9.5 to −8, only records with coordinates.
- **Species:** whitetip reef shark (taxonKey 2418054), blacktip reef shark (2417981), grey reef shark (2418064).
- **Current snapshot (last checked 16 Nov 2026):** 169 records — 130 whitetip, 31 blacktip, 8 grey reef — spanning 26 Mar 2002 to 2 Nov 2026. Latest dated record: 2 Nov 2026, whitetip.
- **Stored in:** `sightings.json` in the repo. The page fetches this file when it loads and renders the 10 most recent dated sightings, plus the totals.
- **Honest limit:** GBIF gives sighting records, never live shark positions. There is no live satellite feed for individual reef sharks in Bali–Lombok, and the page says so.

Other sections are static content, not data feeds: the 6 hotspots, the species profiles, the day cycle, and the 2023 Gili Petelu survey (87 blacktip encounters). The "Real tracking projects to follow" section (OCEARCH, Project Hiu, Gili Shark Conservation, Blue Corner) is links only — none of them has a public API or live dashboard, so they are not wired into the page.

## The weekly workflow

```
Every Monday 07:00 WITA
        |
GitHub Actions (.github/workflows/weekly-gbif.yml)
        |  runs scripts/update_sightings.py (Python 3.12)
        v
Fetch GBIF (paginated, limit 300/page)
        |  dedupe on GBIF occurrence key, never invents a date
        v
Rewrite sightings.json (only if something changed)
        |  commit back to the repo
        v
Next visitor loads index.html -> page fetches sightings.json
        -> Latest Sightings table + map pins show the new data
```

- **Schedule:** cron `0 23 * * 0` (23:00 UTC Sunday = 07:00 WITA Monday), plus a manual "Run workflow" button in the Actions tab.
- **Script:** `scripts/update_sightings.py` — fetches, dedupes, maps species to common names, keeps year-only dates as `YYYY` and missing dates as null, and reports `changed` or `unchanged` (a second run with no new records correctly reports `unchanged: 169 records`).
- **One manual step remains:** the workflow file must be added through the GitHub web UI (Add file → `.github/workflows/weekly-gbif.yml`, paste the file, commit). The GitHub connection cannot create workflow files — pushing it returns 403.

## The Spotter's log

- **What it is:** a form on the page where a visitor can add a sighting (date, hotspot, species, count).
- **Where the data goes:** nowhere. It only adds a row to the table in that visitor's open browser tab. No upload, no save, no database, no Google Sheet, no GBIF. Refresh or close the tab and it is gone.
- **Why:** the site has no backend, so there is nowhere for a report to go. Making public reports real would need a form with a collection point (e.g. a Google Form / Sheet or a small backend) — a separate change.

## How changes are made

1. Edit the HTML (or `sightings.json` / the script) locally.
2. Test locally: `node --check` for the JavaScript, a local HTTP server to confirm the page serves (200) and `sightings.json` loads, `curl` to confirm Leaflet / OpenFreeMap / GBIF endpoints return 200.
3. Push to GitHub with the GitHub connector, **one file at a time** — a combined push of ~5.5 MB failed with HTTP 413, while single ~2.8 MB files push fine.
4. Verify the push by reading the file back from GitHub (size and commit SHA).
5. The Muse artifact version of the page is a separate copy and is **not** updated by these pushes; the GitHub repo is the current version.
