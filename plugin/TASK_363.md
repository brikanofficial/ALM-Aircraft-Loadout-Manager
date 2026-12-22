# TASK_363 - "what the nation could muster" rack rule + F-1 limit + H-6N + more sources

Context: read plugin/REPORT_362.md, REPORT_361.md, TASK_361/362.md (conventions, research JSON schema incl. status sourced/user_ai/assumed + ai_lead, rackrules.py / counts.py, FORMAT.md 3e). Build into ~/alm363 from the current project state. Never install, never touch plugin/dist, ~/alm2build, the installed mod or the project's build/. rm is not permitted in connected folders.

## User decisions (2026-12-05 23:40)
- Stock loadouts are a BASELINE, not the rule or the limit.
- Outside physical limits, the limit for a station is whatever the operating nation could muster for that station: racks / adapters the nation had (domestic or imported, for this type or for other aircraft) that physically fit that station. Documented use on that exact pylon is NOT required.
- No naming work (no BD3-USK / rack / rail labels) for now. No plugin change.
- Keep: Argentine A-4 wing TER, Kurnass outboard MER, Chile / ROK F-5E MER.

## A. Apply the rule
1. Per operator, an inventory of racks / adapters it had (TER, MER, twin / tandem, VER, BRU-33, MAU-12 / SUU adapters, French RPK / Alkan, Soviet BD3 / MBD3, Chinese domestic, etc.), with sources (any language). An inventory entry needs evidence the nation had it, not that it flew on this type.
2. Physical limits per station decide where an inventory rack may go: pylon / station weight rating (researched; 5 % tolerance as before), suspension standard (NATO 14 in / 30 in lugs vs Soviet 250 mm etc. - a rack must be able to hang from that pylon, or an adapter the nation had must exist), the existing geometry / clash / gear checks, and store limits of the rack itself.
3. Re-evaluate every rule that was dropped or narrowed only because use on that pylon / by that operator was not documented (TASK_359-362: e.g. CF-18 MER, C-130 wing bombs, Kurnass adapter, F-4 / Mirage / A-4 / F-5 variants, Chinese types, RAAF). For each: inventory evidence, physical check, result. Apply.
4. Stock options stay offered; presets and stations_hash unchanged; unaffected aircraft unchanged.

## B. F-1 external load (user question: "Is this what the airframe was hard limited to in real life?")
Is 2,721 kg / 6,000 lb a hard real-world limit (structural / flight manual / T.O.) or only a published typical max? Japanese sources first (JASDF / 防衛庁 documents, 航空ファン, 世界の傑作機, Mitsubishi, T-2 / F-1 manuals), English second. Report with sources and a clear answer; do NOT implement a cap.

## C. H-6N vs H-6K
Find the differences (refuelling probe, bomb bay / ventral recess for the large missile or drone, avionics) and specifically whether the wing hardpoints and wing racks are the same. Chinese sources first. If the wing stations are the same, apply the H-6K rules with those sources; if they differ, research the H-6N's own.

## D. Initiative on the rest
Everything still user_ai, ai_lead or assumed: look for more sources - documents, manuals, Google Books / Scribd previews, defence-press archives, museum pages, photos that clearly show a rack on that aircraft (describe the photo as the evidence), in the operators' languages and in English. Google AI (built-in browser, AI Mode via udm=50 after first typing a query on google.com) is fine for leads; cite opened pages.

## Rules
- Load anthropic-skills:built-in-browser before the first browser step; built-in browser first, Claude in Chrome second. No sign-ins, no forms, don't solve Google's "unusual traffic" check.
- Cite pages you opened, with language + translation. AI-only stays ai_lead.
- Tests: generator (ALM2_BUILD=~/alm363/build) and plugin (no sheets / new sheets / installed sheets) pass; add tests for the new rule.
- Keep a progress note in plugin/REPORT_363.md as you go (usage limits).

Deliver: plugin/REPORT_363.md (rule changes per aircraft with evidence, options added / removed, F-1 answer, H-6N answer, source counts, open questions), ~/alm363/build/stations, ~/alm363/CHANGES.txt.
