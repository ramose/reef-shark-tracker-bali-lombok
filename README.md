# Reef Shark Tracker — Bali & Lombok

A public, no-login tracker page for reef sharks around Bali and Lombok.

There is no live satellite feed for these resident reef sharks — whitetip,
blacktip reef, and grey reef sharks stay in small home ranges, resting in
caves and ledges by day and hunting at night. This page shows the 6 known
hotspots, species profiles, survey evidence, and a spotter's log that lives
only in the open browser tab (nothing is saved server-side).

## Hotspots

1. Shark Point, Gili Trawangan
2. Gili Tepekong / Mimpang / Biaha, off Padang Bai
3. Nusa Penida / Sental
4. Tulamben
5. Jemeluk Bay, Amed
6. Gili Petelu, East Lombok

## Map

- Primary map: HatchMaps tiles
- Backup: OpenFreeMap vector tiles (MapLibre, no API key)
- Last resort: a bundled schematic of Bali, Lombok, Nusa Penida and the
  Gilis drawn into the page itself — needs no network at all

## Real data — weekly GBIF refresh

The page's "Latest sightings" section is real data, not hardcoded copy.
It reads `sightings.json`, which is refreshed every Monday 07:00 WITA by
the GitHub Actions workflow in `.github/workflows/weekly-gbif.yml`:

1. `scripts/update_sightings.py` fetches the GBIF occurrence search for
   whitetip, blacktip reef and grey reef sharks in the Bali–Lombok box
   (lon 114–117, lat −9.5 to −8, with coordinates, no API key).
2. It merges the results into `sightings.json`, deduplicated on GBIF's
   occurrence key, and updates the `last_checked` date, totals and
   per-species counts.
3. The workflow commits `sightings.json` only if it actually changed —
   most weeks there is nothing new, so nothing is committed or deployed.

As of 16 Nov 2026: 169 records — 130 whitetip reef, 31 blacktip reef,
8 grey reef — spanning 26 Mar 2002 to 2 Nov 2026. These are sighting
records, not live tracking.

## Files

- `index.html` — the tracker page (served at the root URL)
- `reef-shark-tracker-bali-lombok.html` — the same page under its full name
- `sightings.json` — the GBIF sighting records the page reads
- `scripts/update_sightings.py` — the weekly fetch/merge script
- `.github/workflows/weekly-gbif.yml` — the weekly schedule
