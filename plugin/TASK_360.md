# TASK_360 - rack research: racks per operator nation, pylon / rack weight limits, F-4 adapters (research only)

Read-only on code and sheets; write only research/rack_research.json, research/RACK_RESEARCH.md and your own
$HOME/alm360/ work folder. Plugin 3.5.0 + 456 sheets (format revision 11) are installed (REPORT_352.md explains the
rack model: one store type per pylon, count -> carriage direct / adapter / TER / MER). TASK_359 implements the rules
at the same time and will read your JSON. rm not permitted; <= 180 s per device_bash call.

User (2026-12-05 19:06):
1. "really this should go for every bomb rack. If there is a specific pylon/hardpoint weight restriction, it would
   have to be researched."
2. "If the F-4E used the special external adaptor, then it can use the MAU-12 external adaptor, again, research it."
   (Earlier sources: the Special Weapons Adapter bolts into the MAU-12 in place of its ejector, essentially an
   LAU-34; DCS forum post citing the F-4E TOs: it was the only configuration with a TER of 3 bombs AND AIM-9s on the
   inner pylons at the same time, due to clearance. 3rd TFW: single CBU-87 on the SWA with AIM-9 rails fitted.)
3. Kurnass (IAF F-4E) and Spanish F-4C: research whether they used direct MAU-12 carriage / an adapter / TERs.
4. "Only if they used the MER rack, otherwise they would use whatever bomb rack that nations used, be it domestic or
   purchased/imported."

Do:
A. Inventory: from the installed sheets, list every aircraft (sheet id, operator nation from the sheet / layer)
   with bomb-rack pylons (count entries with a `carriage`, rack parts, per-position rack stations) and what each
   pylon carries now (stores, max count, rack). Group variants that share a model and operator.
B. Research per aircraft family and operator nation, citing every source URL (open the page; a search snippet is not
   a source): which multiple bomb racks that nation used on that type (US TER / MER / BRU-41 / BRU-42, Soviet / Russian
   MBD2 / MBD3, French, British, Chinese, Israeli ... or none), their capacity, whether single bombs hung directly on
   the pylon's own rack (e.g. MAU-12, BRU-36, Soviet BD3 / DZU) or on a multiple rack, and any pylon / hardpoint /
   rack weight limits (kg / lb per pylon, per rack station, per TER / MER shoulder). Say plainly when sources are
   thin; mark a value as "assumed" when no source gives it.
C. F-4 adapters: USAF F-4E/D (SWA / MAU-12 external adapter with TER and with single stores, with and without AIM-9),
   Kurnass, Spanish F-4C, IRIAF, ROK, Greek F-4E, USN F-4J / S.
D. Write research/rack_research.json:
   {"_doc": "...", "racks": {"<rack id>": {"name", "nation", "capacity", "max_store_kg"?, "sources": [...]}},
    "aircraft": {"<sheet id>": {"operator", "family", "sources": [...],
       "pylons": {"<sheet station id>": {"single": "direct" | "rack" | "adapter", "racks": ["<rack id>", ...],
                  "max_kg": number | null, "max_kg_source": url | "assumed" | null, "adapter_with_aim9": bool?,
                  "notes": "...", "sources": [...]}}}}}
   using the sheets' station ids, and research/RACK_RESEARCH.md (one short section per family: findings + sources,
   then a table of pylons with single / racks / max kg). Reply with a concise summary (under 350 words): coverage,
   source quality, key findings (F-4E adapter, Kurnass, F-4C, notable nation racks, weight limits found).
