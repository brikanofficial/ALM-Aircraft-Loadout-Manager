# REPORT_365: Mirage III / 5 / 50 / Dagger station caps

State: done. Nothing installed. `plugin/dist`, `~/alm2build`, the installed mod and the project's `build/` were not touched. No code change (research data and tests only).

**Outputs**
- Sheets: `~/alm365/build/stations` (manifest `2944b86f6c3460e5e39633b666c9ff19d463aa9d961d2d4d3809cdf2a8ca4014`). The baseline is the ~/alm364 build (the installed sheets).
- `~/alm365/CHANGES.txt`, `~/alm365/diff365.json`.
- Research: `research/rack_research.json` (`~/alm365/scripts/update365.py`; stock maxima in `~/alm365/notes/stockmax.txt`) and `research/RACK_RESEARCH.md` (TASK_365 section; table caps marked with their deciding source).

## 1. New caps
Each cap is the highest of three values, with the 5 % tolerance kept. The three values are in `max_kg_basis`; `max_kg_status` names the one that decided.
- the upper bound of the user's range (user_ai);
- the heaviest stock load on the station or its mirror;
- the heaviest documented store.

Shoulder stations stay single-store and outboard stations stay missiles-only (`racks` []).

| station | fr_mirage_iii, spa_mirage_iii | ch_mirage_v_pantera / vc / vfc | ara_dagger |
|---|---|---|---|
| outboard | 100 -> 250 (upper bound) | 100 -> 250 | 100 -> 250 |
| inboard | 1,300 -> 1,500 (upper bound; full 1,700 L tank about 1,450) | 1,300 -> 1,500 | 1,300 -> 1,500 |
| shoulders | - | 250 -> 500 (upper bound) | 250 -> 500 (upper bound; stock 1,000 lb bomb 460) |
| centreline | 1,100 -> 1,300 (upper bound) | 1,100 -> 1,150 (documented: full 1,300 L tank) | 1,100 -> 1,546 (stock MER x6) |

## 2. Search for real ratings (fr / es / he)
**No published per-station rating was found, so the formula stands.**
- French: fr.wikipedia Mirage 5 and CAEA give 4,000 kg external.
  - traditions-air.fr (3e Escadre fiche) gives the Mirage IIIE "Masse d'emport maximale 1,2 t" (weapons), MTOW 13.7 t.
  - escadrilles.org lists the stores per point (500 / 1,300 / 1,700 L tanks inboard; AS-30 / AS-37 / bomb beam / AN52 ventral; AAMs outboard) without ratings.
- English pages give the Mirage IIIE 4,400 kg on five hardpoints.
- Spanish: es.wikipedia Nesher gives 3,150 kg in total; amilarg gives the Dagger up to 4,200 kg.
- MiGFlug calls 4,200 kg "a paper maximum" and says no Nesher / Dagger / Finger weapons manual has been published.
- Hebrew: Google AI (lead only) says the open literature gives no official per-station limit.

## 3. Totals and the user's reading
Recorded in `total_external_kg` and the pylon notes:
- the totals: 4,000 kg for the Mirage III, 4,200 kg for the Mirage 5 / 50 and Dagger;
- the other published totals found in the search;
- the user's reading that the per-station figures are a total spread over a full load under MTOW, not structural ratings.

The totals are not enforced; MTOW still applies.

## 4. Options added / removed
**None.** 4 sheets changed, in notes only:
- 11 `stock_over_max_kg` notes are gone (ara_dagger 3, ch_mirage_v_pantera 6, ch_mirage_vfc 2).
- One spa_mirage_iii tolerance note now quotes the 1,300 kg cap.

fr_mirage_iii and ch_mirage_vc changed in the research only. No stock load is over a cap any more.

## Tests
- **Generator: 211 OK** (25 modules). New: `test_rack_research_365` (4). Adapted: `test_rack_research_364` (the new cap values and statuses).
- **Plugin: 247 OK** three ways: no sheets, `~/alm365/build/stations`, and the installed sheets.

## Open questions
1. The Chilean Mirage 5 / 50 still use the Nesher / Dagger figures. Their centreline cap is 1,150 kg (1,300 L tank); with the Mirage III set it would be 1,300.
2. The documented-store values for the full 1,700 L tank (about 1,450 kg) and the full 1,300 L tank (about 1,150 kg) are estimates (fuel at about 0.79 kg/L plus the tank). No page gives the full-tank masses.
