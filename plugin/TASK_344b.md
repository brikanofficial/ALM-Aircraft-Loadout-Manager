# TASK 3.4.4: store page and close-up fixes (from the user's first in-game look at 3.4.3)

3.4.3 + sheets rev 10 are INSTALLED. Build plugin 3.4.4. Build and test only; do NOT install.
Screenshot from the user (AV-8B+, L2 group, L1 Guided Bomb page): /mnt/user-data/uploads/6f3b5d00-image.png (cloud workspace).

1. Store page, family row: the family button becomes a LABEL. Different shade (darker, no border highlight on hover),
   not clickable, no hand cursor, no "load the latest version" behaviour anywhere. It keeps icon + designation +
   nickname + "xN". Hover tag: the family name only. Right-click: nothing.
   Reason (user): versions in a family are not the same size (GBU-12 / GBU-12/B / GBU-12D), and the later research of
   carried / certified / proposed / tested ordnance per airframe will be per version.
2. Every version gets its own button, also when the family has only one version (e.g. GBU-24, AGM-154C).
   Click loads that version; versions outside the mission year stay dimmed and inert; the loaded one stays outlined.
   The type page's icon may still show the newest available store of the type (display only).
3. Close-up left column bug (visible in the screenshot): the side slots stack vertically under the main box and the last
   one is clipped (GBU-12D L1 cut off). They must sit SIDE BY SIDE below the main box, as in the approved mock
   (/mnt/user-data/outputs/artifacts/f4750ecf/project/F18SideSlots.dc.html). Cause is probably 2 x 62 + gap 6 = 130 px
   inside a 128 px inner width with wrapping: use a non-wrapping horizontal panel and widen the column (or shrink the
   boxes) so it fits. Nothing in the column may be clipped at the minimum window height (540x340): scale the boxes or
   let the column scroll.
4. Tests for 1-2; TESTPLAN 3.4.4; report the sha256. Keep PROGRESS.md checkpoints.

## 5. Added by the user: split the F-14 Phoenix pallets per station (F-14 ONLY; no generic rollout, no box-blocking change)
- The pallet sub-model (usn_f-14a: [Phoenix_Pallets] Mesh=usn_f-14a_phoenix_pallets, plus _lod1; same for the F-14B and
  IRIAF F-14A) is one mesh with 4 separate islands in both LODs (no shared vertices): left forward, right forward,
  left rear, right rear (cache: build/cache/mesh/base2_aircraft_usn_f-14a_usn_f-14a.npz, pieces 54/55).
- At runtime (no game files changed): split the mesh into its islands, assign each island to the nearest Phoenix
  station (W2S1 L fwd, W2S2 R fwd, W2S3 L rear, W2S4 R rear), and show each island only while ITS station carries a
  store. Hide the original renderer; keep the game's own part state as it is now (drag stays the game's whole-part value).
- Sheets: record the per-station split in the parts entry (next revision only if the format must change); parts_check
  and the geometry check should treat each island as present only with its own station loaded.
- Test: rear Phoenix only -> forward pallets hidden; one Phoenix on L fwd -> only that pallet; stock loadouts look as
  before. Report the island-to-station mapping per F-14 sheet.
- Do NOT change blocking otherwise: the user says a more refined weapon collider will be worked out later.
