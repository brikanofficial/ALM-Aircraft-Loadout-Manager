# Round 3 review (branch round3, HEAD d4f966d)

Verdicts: Spec compliance: Changes requested (1 Important finding breaks the page rule). Quality: Approved with comments.

Counts: Critical 0, Important 1, Minor 2.

## Verified (PASS)
- Rebuild from r3_01..r3_06 + applied_lines.tsv is byte-identical to out/round3 (all six JSON files and SUMMARY.md); git status clean.
- Independent row-shifting simulator (applies out/round2 first, then out/round3 at its stated base) matches the model: 0 differing pages in 01/02/03/08, glossary designer/operators columns equal, master 0 differing rows. No master row moves (no sorts).
- Limits: master upd1 64 edits/160 cells, upd2 45/82 (base 228 chain); glossary base230 10/11 (assumes master's 2 updates apply first, no sorts: holds); 01: 18 edits, weight 33; 02 upd1 weight 54, upd2 weight 63; 03: 37 edits, weight 46, 264 cells; 08: 27/27/212. All at or under 64 and far under 5,000 cells.
- Master clears: only wp_rbk-250 first test 1970 (ruling 27). No master column C or D (Native) change.
- Rulings 1-3, 8-12, 15-17, 19, 23, 25 land as written in the page diff (AIM-26 CAN gone; France on AIM-9B; AIM-9P-3, Meteor, GBU-49 split_own; Aspide; AGM-65F/G; Kh-31 nine-row move; CSK to Kh-58; KB 44/STABO to Germany with ITA row).

## Important
### I1. Designer rows given a code now duplicate an existing operator row (03 and 08)
Rule: designer row carries the designer's code only when no separate own row exists; an own row exists only where the designer adopted later. Round 3 applies "designer used: yes" designer_dates lines (r3_06) and writes the code plus dates onto the designer row, but leaves the older operator row for the same country and store under the same heading. Result: two rows with the same operator, store and heading, one dated and one undated.
- 03: 1000 lb MC Mk 13 (GBR rows 3/5), BR-250 (ESP 3/5), BR-500 (ESP 3/5), BRPS-250 (ESP 3/4), M117 (USA 3/8), M118 (USA 3/4), SAMP Type 21 and 25 (FRA 3/4), Type 100-2, Type 250-3, Type 500-2, Type 500-3 (CHN 3/4; the second row holds the local designation).
- 08: ALQ-164 (USA 3/5), ALQ-167 (USA 3/5), HF-14, HF-20 x2 (CHN), KKR recon pod (SUN 3/10, same dates on both rows), LAU-3/A, M260, Matra Type 155, RKL-700A, SPS-141, TER (USA, three pairs).
- Baseline had 1 such pair in 03 and 2 in 08; after round 3 there are 13 and 16 (my row-key scan; operator code + heading + operator column).
Fix: either merge (dates onto the one operator row, drop the designer row's code or the extra row; keep local designations such as the Chinese names) or leave the designer row codeless and put the dates on the operator row. Needs a ruling on which, since PLAN.md does not say.

## Minor
- M1. I did not run the round-3 pytest suite myself (code-report says 313 pass). split_own, live_after_round2 and tests were read only partly; no defect found in the paths exercised by the identical rebuild.
- M2. The Type 100-2/Type 250-3 scan showed local-designation cells 航炸100-2/航炸250-3 as "cleared"; this is only a row-alignment effect of I1. The names remain on row 4. No real clear.

## Cannot verify
Live state, network-dependent sources, real Sheets sort behavior. Not fully re-checked: per-line "designer used" text against every code, exact basis/source strings of rulings 18-21, 26, 28-30, master G changes beyond the glossary diff, and a full written-text scan (workflow words, British spellings).

# Re-review (ruling 32, commits 5a9a209 and 85e691e)

I1: ADDRESSED. No new Critical or Important findings.

- Rebuild from the inputs is byte-identical to out/round3 (all 7 files); git status clean.
- Simulator (out/round2 applied first, then out/round3 at the stated base, updates in order) equals the model: 0 differing pages in 01/02/03/08. Second updates apply cleanly on the first update's result.
- Limits (edits, weight, cells): 01 18/33/78; 02 u1 9/54/127, u2 6/63/17; 03 u1 33/63/196, u2 16/31/68; 08 u1 31/64/169, u2 10/19/43; master u1 64/64/160, u2 45/45/82; glossary 10/10/11. All at or under 64 weight. Bases unchanged: 25/25/21/21, master 228, glossary 230.
- Merges: 12 in 03, 14 in 08 (0 in 01/02). Each keeps the designer row's dates and confidence, takes the operator row's local designation (Chinese bombs keep their names), and deletes the operator row. Heading and other operator rows unchanged. Glossary file is byte-identical to the previous build; master G, N/O/P and columns C/D unchanged. The master edit diff is 19 source/basis cells that only append sources (all start with the old text).
- Remaining same-operator duplicate rows under one heading: the 5 named exceptions, the 2 different-store pairs (AGM-114K USA, GBU-12D USA), plus pairs that differ in store (AIM-9B SWE, AIM-9L SWE, Meteor SWE, BRU-61/A USA). All predate round 3 or differ in store.
- Pytest: 315 passed (207 s), run with -p no:cacheprovider; repo status clean.
- Text scan: all 1,309 strings in out/round3 JSON. Two hits, both fine: "Centurion Phase 1" (a program name) and "defence" inside a gov.uk URL. No British spellings, workflow words or notes to a person. One cell says "(see the USA row)" (AIM-9P-3 designer basis, also in master): a cross-reference, not a note to a person.
- "designer used: yes/no" vs code: 51 yes rows all have the code on the designer row; 17 no rows all have none (no mismatches, no flag on a non-designer row).

Minor
- M3. Merged source lists add near-duplicate URLs (http vs https man.fas.org, kchf.ru, a globalsecurity URL with double slashes, in master R39/R89/R96-R105 and the pages). Harmless but untidy.

Not verified: that the designer row's code equals the designer's own country code on every row (checked only the used/no agreement), live state, real Sheets behavior.
