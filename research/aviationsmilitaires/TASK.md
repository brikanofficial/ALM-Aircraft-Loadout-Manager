# Task: match every Sea Power airframe to aviationsmilitaires.net (French)

Root: $HOME/mnt/common--Sea Power/_mod_dev/ALM2  (device shell; 180 s max per call, so work in batches and cache)
Output folder: research/aviationsmilitaires/

## Airframe list
- research/limits.csv: 518 aircraft files -> 229 real variants (`real_type_variant`), with current mtow_kg/confidence.
- build/scan/aircraft.json: 544 entries (`file`, `layer`, `layer_title` = mod name, base game layer is the stock one).
  Add any aircraft file missing from limits.csv (skip non-aircraft/duplicates; say which you skipped in PROGRESS.md).
- Work per real variant, not per file. Keep the list of files and mod names for each variant.

## Site (checked, works)
- robots.txt only disallows /admin/. Be polite: 1 request per second, User-Agent "Mozilla/5.0", cache every page in _cache/ (never refetch a cached page).
- Search: GET https://aviationsmilitaires.net/v3/search/results/?pattern=<query>  (POST is 403). Keep only links /v3/kb/aircraft/show/<id>/<slug>.
- Family page, e.g. /v3/kb/aircraft/show/336/grumman-f-14-tomcat: "Versions" list links variant pages (F-14A, F-14AM, F-14B Bombcat, F-14D...). Its spec table is per version, but no armament list.
- Variant page, e.g. /v3/kb/aircraft/show/5548/grumman-f-14a: strip tags; after "Caractéristiques": "Masse maxi au décollage : 33 724 kg", "Masse à vide : 18 191 kg"; section "Armement": "Nombre de points d'emport : 8", "Charge militaire : 6 500 kg", then lines like "6 × missiles air-air moyenne portée" + next line "AIM-7 Sparrow", "Armement fixe" / "1 × canon" / "General Electric M61A1 Vulcan" / "de 20 mm ... avec 675 coups". Stop at "Sur le forum".
  Numbers use non-breaking spaces as thousands separators and commas as decimals.

## Matching
- found = a page for this exact variant (or the family page when the site has no per-version pages and its spec table has a column for this variant).
- partial = only a sibling variant or only the family page without this variant's own data. Record which page and what is missing.
- not_found = nothing. Record every query tried (designation with/without hyphen, nickname, maker + designation, NATO name, e.g. "Su-24", "Fencer", "Sukhoi Su-24MR"). Fictional/game-only airframes go here with note "fictional".
- Judge each match yourself; do not trust the first search hit.

## Translation (French -> English)
Translate labels and weapon category phrases (missiles air-air courte/moyenne/longue portée = short/medium/long-range air-to-air missiles; missiles air-sol = air-to-surface missiles; missiles antinavires = anti-ship missiles; bombes = bombs; bombes guidées laser = laser-guided bombs; roquettes / paniers de roquettes = rockets / rocket pods; nacelles = pods; réservoirs externes/largables = drop tanks; torpilles = torpedoes; charges de profondeur = depth charges; mines = mines; bouées acoustiques = sonobuoys; canon = gun; coups = rounds). Keep weapon names as written. Keep the raw French too.

## Outputs (CSV, UTF-8)
- found.csv: variant, files (;), mods (;), page_url, page_title, match (variant|family_column), mtow_kg, empty_kg, max_load_kg, hardpoints, armament_en (; separated, "6 x medium-range AAM: AIM-7 Sparrow"), armament_fr, limits_csv_mtow_kg, note
- partial.csv: variant, files, mods, nearest_page_url, nearest_page_title, missing, queries
- not_found.csv: variant, files, mods, queries, note
- PROGRESS.md: what is done, how to resume, counts. Update after every batch.
- Keep scripts in research/aviationsmilitaires/_scripts/.

## Addendum 2026-12-03 07:10 — site unreachable, switch to the Internet Archive
- aviationsmilitaires.net stopped answering (timeouts from every route) after the threaded search pass. Do NOT request the live site again, and never use threads.
- index_wayback.txt = Wayback CDX list of 7,446 archived aircraft pages: https://aviationsmilitaires.net/v3/kb/aircraft/show/<id>/<slug>. Slugs carry maker + designation (e.g. grumman-f-14a, grumman-f-14-tomcat), so match variants OFFLINE against slugs (normalize: lowercase, drop hyphens/spaces; try designation, nickname, NATO name, Russian maker names sukhoi/mikoyan/tupolev/ilyushin/yakovlev/kamov/mil/beriev/antonov).
- Fetch the chosen pages from the archive, sequentially, ~1 request per 2 s: https://web.archive.org/web/2026id_/<original url>  (id_ = raw page; Wayback redirects to the nearest snapshot; follow redirects). Cache in _cache/ as before; cache failures too.
- For families, fetch the family page and read its "Versions" list to pick the variant page, which may also be in the index.
- A variant whose page is not archived: record it in partial.csv or not_found.csv with note "not in archive index" and the live URL if the id/slug is known from a family page.
- The earlier search work (variants.json, searches.json, _scripts/) can be reused; variants.json (251 variants) is the work list.
