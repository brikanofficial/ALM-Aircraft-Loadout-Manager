# TASK_366 - Per-station loading charts (certified / tested store counts) + chart-first generator

User (2026-12-06 02:31): "work backwards off the heaviest real world equipped store on a pylon to determine max capacity, number of pieces, for a certified/tested weapon, obviously taking into account rail, rack, and space limitations. go for a new research pass per aircraft collecting those per-station counts, plus a generator change so a chart count takes priority over the weight-based count. if a certified/test weapon is heavier, that would be the new max for count based determination."

Standing rules still apply: stock loadouts are a baseline, not a limit; outside physical limits a station takes what the operating nation could muster (TASK_363 inventory rule); nations' own racks preferred (no US racks standing in for other nations' racks on single-store sheets - TASK_364); no naming/label work; never install; never copy other mods' code or assets.

## Research (three agents, one group each)
Lists: research/charts/lists/G1_us_built.txt (137), G2_european_other.txt (148), G3_eastern.txt (100). If a sheet is in the wrong group, note it in your PROGRESS file and leave it for its group. Sheets: _mod_dev/ALM2/build/stations/<id>.json (station ids W1S1..., sides, stock stores, rack groups).
Write ONLY research/charts/<group>.json and research/charts/<group>_PROGRESS.md (keep it current - usage limits). Do not edit rack_research.json, code, tests or sheets.

Per sheet (variants with an identical station layout: "same_as": "<sheet id>" instead of repeating):
- station_map: sheet station id -> real station (number + position).
- For each station, every certified / tested / operationally carried store (bombs, rockets / pods, missiles, torpedoes, depth charges, mines, tanks, pods): store, family, kind, max count, the rack / rail it hangs on, mass each, rack mass if sourced, who was cleared / used it (operator scope), status, source.
- heaviest: the heaviest real-world equipped load on that station (store mass x count + rack mass when sourced; a FULL tank counts) and what it is. This is the station's capacity floor.
- limits: rail / rack / space / clearance notes (adjacent stations blocked, wing-fold, gear clearance, fuel plumbing).
Sources: loading / stores-compatibility charts in flight manuals (NATOPS, -1, -34, AOI, РЛЭ "варианты боевой нагрузки", French "configurations d'emport"), fact sheets, Jane's previews, official air force / navy / maker pages, museum walkarounds and photos clearly showing a load (describe the photo), in the operator's language first and English. Google AI (built-in browser) only as leads.
Status: "sourced" (opened page backs it) | "user_ai" (user-supplied AI answer, only where already recorded in rack_research.json) | "ai_lead" (AI answer only - recorded, never drives counts or capacity). Quotes under 15 words; translation for non-English.

Schema (research/charts/<group>.json):
{"<sheet_id>": {"airframe": "", "operator": "", "same_as": null,
  "station_map": {"W1S1": "Station 2, left outboard wing"},
  "stations": {"W1S1": {
     "cleared": [{"store": "Mk 82 LDGP", "family": "mk-82", "kind": "bomb", "count": 2, "rack": "BRU-33", "mass_each_kg": 241,
                  "rack_mass_kg": null, "operator_scope": "USN", "status": "sourced", "source": "url", "language": "en",
                  "quote": "", "translation": "", "note": ""}],
     "heaviest": {"load_kg": 0, "what": "", "status": "sourced", "source": ""},
     "limits": ""}},
  "searched": ["what was tried"], "summary": ""}}

Browser: load anthropic-skills:built-in-browser first; open your OWN tab and use / close only that tab (other agents share the browser). Prefer WebSearch / WebFetch / parallel-search tools; browser for Google AI and pages they can't render. No sign-ins, forms or captcha solving.
Order: fixed-wing strike / attack types first, then fighters, then MPA / helicopters.

## Implementation (one agent)
In alm2/ (generator), no plugin (C#) change:
1. Load research/charts/*.json (all groups; missing groups = no data), validate the schema, resolve same_as.
2. Station capacity C = max(heaviest sourced / user_ai load, existing sourced rating, heaviest stock load). A heavier certified / tested load raises C.
3. Chart first: for a store family with a sourced / user_ai chart entry on that station, offer counts 1..count on the chart rack (lower counts use the existing carriage switching), even if the weight-based count would be lower. Geometry / clash / space checks still apply; if the model can't draw it, skip and note.
4. No chart entry for the family: weight-based count from C (minus rack mass when known) / store mass, limited by the racks the nation had that fit (TASK_363), rail / rack positions and geometry. Mod stores map by family / type / mass.
5. Missile / rail counts: apply only where ALM already supports more than one of that store at the station; otherwise record only.
6. ai_lead never drives counts or C. Stock stays offered; presets and stations_hash unchanged; unaffected sheets unchanged.
7. Chart data supersedes the Mirage / Dagger formula caps (TASK_365) where present.
8. FORMAT.md section for research/charts; tests with fixtures (chart beats weight, heavier certified load raises C, ai_lead ignored, same_as, missing group).
Build into ~/alm366 with whatever chart files exist at the end, report in plugin/REPORT_366_impl.md, then stop: the lead will resume you to merge the full research and rebuild.
