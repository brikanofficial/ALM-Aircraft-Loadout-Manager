# TASK 3.4.8: forward mounts go to the top row (layout only)

3.4.7 is INSTALLED (my changes on top of your 3.4.6: RowGrid mirrored-pair own-half rule, lower rows may reach past the top
row (only when no span inside fits), grid shifted to column 0; RowGridTests updated (ThirdRow empty, Crossing list, new
boxed-in test); 178 tests). Keep them. Build and test only; do NOT install (I will).

User: "F-14, move the L3 and R3 stations to the top row, do the same for other airframes that have forward mounts on the
second row, to have more consistency with station position on an airframe."
- Rule (generator layout, alm2/layout.py): a side slot whose station is more than 0.5 m FORWARD of its pylon (pos_m z larger)
  is not a side slot: it becomes its own top-row station, placed by lateral position (x) among the top row; on an x tie
  put it on the outboard side of the pylon (left for L, right for R, before the pylon for a centre station).
  Slots behind or level with their pylon stay side slots, so the second row holds the rear mounts.
- Scan of the installed sheets: 18 slots on 10 aircraft qualify (all >= 1.21 m forward): F-14A, F-14B, IRIAF F-14A
  (Left 3 / Right 3 out of the Left 2 / Right 2 groups), IRIAF F-4E (Centre 1 out of Centre 2), S-61D-4, SH-3 / SH-3 '91,
  Mirage 2000D (Right 1), Gripen E (Right 1 group's Right 2) ... list them all in the report.
  Expected F-14 top row: L6 L5 L4 L3 L2 C1 R2 R3 R4 R5 R6, second row: L1 under L2, C2 under C1, R1 under R2 (I shapes).
- Station ids, names, options, blocking and checksums stay as they are; only layout.row changes. Saved loadouts unaffected.
- Regenerate the sheets (format revision stays 10), update the RowGrid tests' expected F-14A placement, run all tests,
  report the changed sheets and the new manifest hash. Plugin change only if needed (then 3.4.8).
