# Ship and ground weapon master list: date research checkpoint

Folder: _mod_dev/ALM2/research/weapons/ship_ground/ (this file). Newest entry at the bottom.

## 2026-12-12 21:15 UTC: new chat started (Brikan: "Continue the Sea Power weapon date research from the handoff")
- NEW_CHAT_HANDOFF.md and the list never reached this folder (it was empty; the wdates_sipri_1212.tar.gz archive the
  ALM checkpoint mentions is missing too). Brikan uploaded the list to chat; it is saved here as
  "Ship and ground weapon master list.xlsx" (556 rows: SAM 161, SSM 106, Torpedoes 120, Rockets 4, ASW 29,
  Countermeasures 38, Guns and shells 98; plus README and Licenses tabs).
- Scope taken from the list's README and the ALM checkpoint (_mod_dev/Aircraft Loadout Editor/CHECKPOINT.md,
  12 Dec ~21:05): (1) re-date the 32 rows marked Yes/Unclear in "Date leans on a platform?" from the weapon's own
  record; (2) sweep the 475 unchecked (blank) rows for platform-tied dates and re-research the ones found;
  (3) asked Brikan whether to add a third pass on weak rows (96 low-confidence rows with a year, 30 researchable
  no-year rows).
- Cloud work dir: /home/claude/wdates (restored from dates/wdates_final_1212.tar.gz) + /home/claude/sg.
  New: RULES3.md (platform re-research rules), make_pbatches.py, in/P01-P04.json (29 items = the 32 flagged rows),
  PROMPTS.md "Third pass" template. Agents: general-purpose, sonnet, background, paced (sleep 20-30 s).
- ~21:12 UTC: P01-P04 launched (P01 Aster + Poliment-Redut 9M96; P02 Fort-M 48N6 + Shtil-1 9M317 + Pantsir-M;
  P03 Sea Cat GWS.24, SY-1A, MTO 85, BrahMos, Otomat Mk2 x2, P-270M; P04 UGM-84N, IRCPS, UGM-96A, Sclar HE,
  SCLAR-H, BAS x2, Bofors m/50, C303/S x2). Outputs: out/P0N.jsonl (resumable: agents skip ids already written).
- Resume: if the cloud dir is gone, unpack sg_work_1212.tar.gz (this folder) to /home/claude, relaunch unfinished
  P batches with the PROMPTS.md "Third pass" template.
- ~21:15 UTC: Brikan answered the scope question with "check new handoff note". No NEW_CHAT_HANDOFF.md exists on the
  PC (the ALM chat's log says it updated the note ~21:25 UTC, but it never left that chat's cloud workspace). Asked
  Brikan to have that chat save it to ship_ground or paste it here. Work continues on the README scope meanwhile.
- ~21:20 UTC: SWEEP DONE (inline, no web): 475 unchecked rows read -> 415 No, 54 Yes, 6 Unclear
  (/home/claude/sg/sweep/sweep_decisions.json). New batches: P05 (Russian Poliment-Redut/9M100/9M317M stores,
  with P01/P02 results as family_findings), P06 (HQ-61, Sea Wolf GWS.26, Aspide Italy, V-601 x2, Sea Dart,
  AS-11 Greece, Teseo Mk2/A), P07 (CANTO, SST-4, Ikara, Type 037 depth charges x2, RBU-1000, MASS, MOSS),
  P08 (guns: PLAN 130/85, KCB 30mm x3, ADEN/GCM 30mm, French 100/20/76, Sea Snake x2, Swedish 120 x2/152),
  P09 (Italian 127/54 x5, 135, 40 Lupo x2, 76/62 Compact x3), P10 (US 5"/38, 5"/54, 5"/62, Phalanx APDS,
  Mk 46 30mm, 16" AP, Mk 75 76mm via row_dates). RULES3.md gained a row_dates section.
- P01 and P02 DONE (Aster 15 2002, Aster 30 2006, 9M96 2019 (9M96D 2019 Unclear), 48N6E2 1997 (low; check the
  1997 "adoption" claim: Russian land S-300PM2 deliveries may only start 2013), 9M317 1998, 9M317M 2016, 57E6 2010).
- Merge script: /home/claude/sg/merge.py <in.xlsx> <out.xlsx> (rewrites P:T, V, X for flagged rows from
  out/P*.jsonl, honors row_dates, shades changed cells, adds sheet "Platform pass 12 Dec", README note;
  report in sg/merge_report.json). Tested on partial results: OK.
- ~21:30 UTC: P01-P09 DONE, P10 (US guns) running. Check-pass fixes in out/PZ_fixes.jsonl (applied last):
  48N6E2 x3 (RG 2018 source + conflict: PM2 adopted 1997, land deliveries from late 2013); SST-4 Germany -> no
  year (never-procured rule, like SST-3/SUT); PLAN 130 mm back to 1971 (P08 used the 1976 定型 = test milestone);
  French 20F2 -> 1983 navy mount (P08 used the Army F1 1972). RULES3.md: guns follow the RULES.md guns rule
  (navy mount unless the round is a distinct type); generic stores keep "first service anywhere". P10 told by message.
  Merge test with P01-P09: 85 changed rows, 43 year changes, check.py 0 problems.
- ~21:40 UTC: ALL BATCHES DONE (P01-P10) + check pass. More fixes in out/PZ_fixes.jsonl: US 30 mm back to 2005
  (Navy fact file over NavWeaps 2004), Mk 75 76 mm 1975 (approved for service use; P10's 1978 was after Pegasus 1977;
  1978 first US-built mount = FOC), per-store bases for the Euromod 30 mm rows.
- WRITTEN to this folder: "Ship and ground weapon master list.xlsx" (updated; original kept as
  "Ship and ground weapon master list_before_platform_pass.xlsx"). 92 rows re-checked (46 year changes); changed
  cells shaded; new sheet "Platform pass 12 Dec" (old -> new, reason); README note; 4 licenses appended.
  Column X now: No 503, Unclear 31, Yes 22 (Yes = no weapon record found, platform date kept, low confidence).
  Verified: no other cell changed (diff vs original), check.py 0 problems.
- OPEN: (1) Brikan's answer on a third pass over weak rows (96 low-confidence + ~30 researchable no-year rows);
  (2) NEW_CHAT_HANDOFF.md never reached the PC; (3) 22 "Yes" rows could get a browser pass on primary sources
  (Hansard, SIPRI register, Chinese gazetteers) if Brikan wants; (4) SST-4 Germany blanked by the never-procured
  rule (Brikan may prefer 1974).
- ~21:50 UTC: Brikan: "convert the spreadsheet back into Claude artifact". DONE: new Claude Sheet
  "Ship and ground weapon master list" https://claude.ai/artifact/QHS4j4cLpdHXfusXuBmif6
  (slug bc8d892f-5ca2-4821-baf9-f8f65c8af9e5, workbook node 005a566d-1ff6), imported from the updated .xlsx
  (importFile, sheet rev 7; all 10 sheets, filled-cell counts equal the file, nothing left out, upload deleted).
  Sheet order: README, the 7 weapon tabs, Licenses, "Platform pass 12 Dec" (moved last; the .xlsx here matches).
  The Claude Sheet is now the working copy; the .xlsx files here are snapshots.
- ~23:30 UTC: NEW_CHAT_HANDOFF.md arrived (ALM chat wrote it to a stray path first). Brikan: read it and run
  apply_guidance_relabel.py on the list when no other write is pending. DONE:
  - .xlsx here: script run (33 rows relabeled: SAM 25 Radio command, SSM 3 Wire guided + 3 Radio command, ASW 2
    Radio command; notes appended; SAM/SSM/ASW re-sorted; README line). Script values-only sort left the platform-pass
    shading on old rows, so the shading was rebuilt by store and the "Platform pass 12 Dec" Row column renumbered
    (14 rows moved). Verified: nothing else changed (store-keyed diff), fills follow their rows.
  - Claude Sheet: import of the 5 changed sheets as tmp_* + copyCells in chunks (one tab per edit is too large for the
    undo record), EXACT check 0 differences on README, SAM, SSM, ASW and Platform pass; tmp sheets deleted; rev 16.
  - Still "Unguided / none" in SAM (not in the script's lists, files presumably without MidCourseCorrection 1/2):
    rfn_9m311 (SA-N-11), wp_sa-19, wp_sa-15, wp_sa-22. Told Brikan; not changed.
- NEXT (handoff): A3 raise low-confidence rows (68 low rows outside the platform pass + ~25 researchable no-year rows);
  B: ALM list 22 platform-leaning items + AM39 B2 Mod 1 (fr_am-39_blk2_mod1), mbda_meteor_mod identity/date, 9M17P FOC.
  Sheet writes need Brikan's yes with the cells named (handoff working rule).
- ~23:35 UTC: apply_guidance_relabel.py was updated on the PC (23:26 UTC) while the run above was in progress: only
  the three ODD notes changed (Tomahawk RGM-109E / UGM-109E and Vulcano: "most likely a deliberate stand-in",
  Brikan). Brought both copies up to the new text: SSM O38 (leo_cal_127mm_vulcano), O93 (usn_rgm-109e),
  O107 (usn_ugm-109e) in the .xlsx and the Claude Sheet (rev 17). Re-running the script now changes nothing.
- ~23:35 UTC: research launched (paced, sonnet, background), outputs in cloud /home/claude/wdates/out/:
  - A01-A03 = handoff section B (ALM list): 22 platform-leaning items + AM39 B2M1, mbda_meteor_mod, 9M17P FOC.
    Inputs in/A0N.json built from the ALM Sheet's current rows (rev 111, alm/current_alm_rows.json).
  - L01-L11 = handoff A3 (ship/ground list): 89 items = 68 low-confidence rows outside the platform pass + 24 no-year
    rows that could still be dated (never-procured / generic rows left out). Rules: RULES4.md.
    Running now: A01-A03, L01-L05; queued: L06-L11.
  - Results go to Brikan as a list of changed cells for a yes before any Sheet write (both Sheets).
- ~23:52 UTC: research results in (cloud /home/claude/wdates/out/). Status:
  - A01-A03 (ALM) done, incl. follow-ups. Year changes proposed: W0324 Greek HVAR 1952->1949; W0544 Greek HVAR rack
    1952->1949 (from contents); W0336/W0337 m/49B 1955->1953 (m/49 family date, B undated: flag); W0543 CC422 2022->2025
    (FOC 2026); W0940 9M17P 1969->1972 (test 1970, FOC 1973 = missile's own series output); W0740 mbda_meteor_mod
    2016->2030 projected (test 2025, FOC 2032); W0182 spa_agm-114m 2002->2015 approx (upper bound, flag; Spain holds
    K/R, never M). Text-only: W0608 ALQ-99 own IOC 1971; W0904 AM39 B2M1 = Block 2 baseline built since 1992 (no own
    record). The rest keep their platform fallback (low).
  - L01-L10 (ship/ground) done, incl. follow-ups; L11 (9 torpedo rows W0390..W0473) was STOPPED by an API safeguard
    flag: not re-run (instruction: don't redo its work); those rows stay as they are. L06 (8 SAM rows) still running.
  - Fixes in out/LZ_fixes.jsonl (W0880 first test cleared; W0914 base SM39 back to 1985; W0895 lean No; W0920 kept 2022).
  - Merge script /home/claude/lpass/lmerge.py (dry run: 24 changed rows: 15 year, 9 confidence). Nothing written to
    either Sheet yet: waiting for Brikan's yes on the named cells.
- ~00:05 UTC Dec 13: ALL research batches in (L06 done; L11 stopped by safeguard, not re-run). Proposal written:
  "Proposed changes 12 Dec.md" here (ship/ground Sheet: 26 rows, cells P:X; ALM Sheet: 13 rows, cells P:V) plus
  8 decisions for Brikan. Work archive: sg_work_1212b.tar.gz (cloud dirs wdates, sg, lpass, relabel).
  Ready to write once Brikan says yes:
  - ship/ground: /home/claude/lpass/after_L.xlsx (lmerge.py output; verified: only the named cells changed) ->
    import changed rows as tmp sheet + copyCells P:X per row, import tab "Low-confidence pass 12 Dec", README line;
    EXACT check; delete tmp; then replace the .xlsx here (keep the old one as backup).
  - ALM: /home/claude/lpass/alm_tmp.xlsx (alm_spec.py; old values = ALM rev 111) -> import tmp_alm + copyCells
    P:V per row; EXACT check; delete tmp. Re-read both Sheets' revisions first (ship/ground rev 17, ALM rev 111).
- ~00:40 UTC Dec 13: Brikan said YES to the whole proposal (defaults on all 8 decisions). WRITTEN and verified:
  - Ship/ground Claude Sheet rev 17 -> 22: import (tmp_lpass + "Low-confidence pass 12 Dec" tab), copyCells P:X for the
    26 rows (2 updates), README A12 line; EXACT check 0 differences on all 26 rows + README; target rows' stores
    re-read and matched; tmp_lpass deleted. The new tab is last (after "Platform pass 12 Dec").
  - ALM Claude Sheet: it had moved to rev 114 (someone else's edits) before the write, so the 13 target rows were
    first compared with the rev-111 values (EXACT pre-check incl. store column: 0 differences), then copyCells P:V
    (rev 117), EXACT post-check 0 differences, no formats brought in, tmp_alm deleted (rev 119).
  - .xlsx here replaced with the merged copy (was byte-identical to after_v2); previous one kept as
    "Ship and ground weapon master list_before_lowconf_pass.xlsx".
  OPEN: L11 (9 torpedo rows, safeguard stop) not researched; browser pass on blocked sources only if Brikan asks;
  ALM Licenses tab still lists license deals for moved weapons (remove only if Brikan asks).
- ~02:20 UTC Dec 13: Brikan uploaded the SIPRI register CSV (export "12 Dec 2026 9:19 PM", 20,069 lines = same data as the
  ALM chat's earlier SIPRI pass, dates/wdates_sipri_1212.tar.gz). Findings: Sky Flash Italy confirmed (1995-97); Spain
  Hellfire: only 2023 orders (32 for MH-60R + MQ-9), none delivered -> 2015 upper bound stays; NEW: Spain Penguin-2 Mod-7
  (20, from Norway, delivered 2004) - the earlier SIPRI pass missed it (searched supplier = United States).
  Brikan said yes (question card): ALM Sheet ASM row 77 (spa_agm-119b) IOC 2003->2004, FOC 2005->2006, P77:Q77 rewritten;
  row 79 (spa_agm-114m) P79:Q79 text updated (SIPRI finding replaces "blocked"). EXACT pre/post checks 0; tmp deleted;
  ALM Sheet rev 177.
  NOTE for Brikan/ALM chat: the ALM Sheet was restructured by another session between rev 119 and 173 (columns now A:S,
  "Year used" removed). Rows whose year was approximate or from contents (m/49B 1955, Spanish Hellfire 2015, Swedish
  load packages) now have a blank IOC; the year survives only in the Date basis text. Told Brikan; not touched.
- ~02:40 UTC Dec 13: Brikan: the ALM restructure is intended; "Sheet format from ALM is to be used". Ship/ground Claude
  Sheet rev 22 -> 28: on the 7 weapon tabs the columns were MOVED (no data deleted) to the ALM order A:S (Country, Guidance,
  Name, Native, NATO, Nickname, Store, Source, Aircraft store, Derived from, Also in game as, Licenses, First test, IOC, FOC,
  Date sources, Date basis, Sources / notes, Game IOC / FOC) + T Launch, U Date leans on a platform? (ship/ground only);
  Introduced, Year from, Year used (rules) sit in V:X as a collapsed column group (auto mode BLOCKED deleting columns,
  same as in the ALM chat). ALM looks: header A1:U1 fill #f3f3f3, not bold, wrap P:R, ALM widths A:S, tables A:U
  (+ Licenses A:J), frozen row 1 + column A. README A14 describes the layout. Platform/low-confidence shading kept.
  .xlsx here re-laid out the same way (openpyxl; 0 value/fill mismatches vs before); previous kept as
  "Ship and ground weapon master list_before_alm_layout.xlsx".
  OPEN: Brikan to decide whether V:X (Introduced, Year from, Year used) get deleted (needs his OK / he can delete them).
- ~02:50 UTC Dec 13: Brikan (question card): delete V:X on all 7 tabs, keep T:U (Launch, Date leans on a platform?).
  Done: Sheet rev 29 (columns V:X deleted, tabs now A:U, tables A:U), README A14 updated (rev 30). .xlsx here updated the
  same way (0 mismatches in the kept columns). The "_before_alm_layout.xlsx" copy still has the deleted columns.
