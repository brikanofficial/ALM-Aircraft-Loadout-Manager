# ALM's years against the reference sheets, 2026-12-27 (read only, nothing changed)
Sheets: live copies, Air-to-air rev 121, Air-to-surface 140, Bombs 241, Pods and racks 228, Torpedoes 49, Rockets 58, ASW 41, Sonobuoys 75.
ALM: build\stations of the staged 2.0.8 (with the JSM). One line = weapon + nation + ALM year, with the aircraft it applies to.
A mod store that ALM shows as its own version is left out. matters_on = aircraft where the later of the two years falls after the aircraft's own service start.
alm_years_vs_sheets.tsv holds all groups; the numbered files are the same lines by group.
1 stale read: the row was changed or added after the Dec 19 read. 2 never given a nation year: the Dec 19 read only looked at weapons a
mod's premade options name, so weapons ALM adds as extra versions never got the nation's year. 3 other. 4 a rule explains it.
Not listed: 321 offers where the aircraft's own clearance year is later than the sheet's year; 1,401 lines without a dated operator row.
Rerun: compare_years.py <books.json> <aircraft_nations.json> from the ALM2 folder (both inputs are exports made in the scratch folder).
