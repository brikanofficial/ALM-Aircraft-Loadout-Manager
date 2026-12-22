# TASK_359 - every bomb rack offers its full count; rules for weight limits and nation racks (implementation)

Plugin 3.5.0 + 456 sheets (format revision 11) are installed (REPORT_352.md). TASK_360 researches racks per nation and
pylon weight limits at the same time and writes research/rack_research.json (schema in TASK_360.md D); it may not be
there when you start. TASK_352's parked first attempt in _wip_352_stopped is obsolete: do not use it. Build/test only
into $HOME/alm359/...; never ~/alm2build or plugin/dist; do not install. rm not permitted; <= 180 s per call; full
generator build in chunks.

User (2026-12-05 19:06), answers to REPORT_352's open questions:
1. "Yes. really this should go for every bomb rack. If there is a specific pylon/hardpoint weight restriction, it
   would have to be researched." -> every pylon that can carry a multiple rack offers every bomb it carries at every
   count the rack holds (TER 1-3, MER 1-6, other racks by their capacity), not only the counts stock uses, subject
   to the physical clash checks (rounds vs rounds, rounds vs neighbours, stock-pair exemptions as today) and to a
   per-pylon weight limit where research gives one (store mass x count <= max_kg).
2. F-4E generated TER with AIM-9s: use the external adapter if research confirms the SWA carried TERs (expected: yes,
   the only TER + AIM-9 inner-pylon configuration); without AIM-9s the TER mounts directly on the MAU-12.
3. Kurnass / Spanish F-4C: per research.
4. One bomb on a MER only where that nation used the MER; otherwise the nation's own rack (domestic or imported),
   per research.

Do:
1. Now: the count expansion for every rack (1), generated arrangements checked by the existing geometry / contacts
   steps, presets unchanged, report how many options were added per aircraft and how many were dropped by clashes.
2. Generic support for research/rack_research.json: per-pylon max_kg caps, the single-store rule (direct / rack /
   adapter), allowed racks per pylon (a rack the nation did not use is not generated), adapter_with_aim9; documented
   in FORMAT.md; absent research = today's behaviour (note "rack research missing").
3. When step 1-2 are done, if research/rack_research.json is not there yet, SendMessage the lead ("main") and stop
   with a report; the lead will resume you when it lands. When it is there, apply it, rebuild, test, report.
Tests: generator + plugin (also with ALM2_STATIONS = new sheets). REPORT_359.md + concise reply (sheets changed,
options added / dropped, caps applied, rules from research, test results, what to check in game).
