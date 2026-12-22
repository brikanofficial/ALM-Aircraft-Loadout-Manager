# Advanced Store Check: results of the full run (version 11, Dec 21 2026)

Run on the PC over everything in `ALM2\build\stations`, with ALM2 as it stood on Dec 20. Output: `out\` beside this
file (`<aircraft>.json` for 524 aircraft, `stores.json`, `storecheck.json`, `storecheck.tsv`, `storecheck.md`).
Nothing in ALM2 was changed: nothing is blocked in the mod until the builder wires the check in.

## Totals

* 524 aircraft, 63,830 pieces placed, 23,789 arrangements, 0 errors. 3,021 s of measuring: median 1.8 s per aircraft,
  nine in ten under 12.7 s, slowest 80 s (raaf_fa-18f).
* 49,111 rows: fail 19,651, warn 19,448, note 10,012. 6,220 pairs of loads that cannot be carried together.
* Store models: 514 looked at, 441 findings on the model itself (no lugs found 313 notes, pivot not at the lugs fore-aft
  68, lugs found on the wrong side 26, size outliers 7, density outliers 3; all but one are game or mod stores).
* **3,118 ALM arrangements on 222 aircraft would no longer be offered.** Game (stock) placements are only listed.

## What would not be offered, by where the placement came from

| source of the placement | not offered | of those with any row |
|---|---|---|
| `station_point` (single store on a point of another load) | 1,696 | 2,342 |
| `mirror` (the same, mirrored) | 731 | 1,653 |
| `stock_group` | 381 | 623 |
| `derived` | 125 | 2,467 |
| `alm_rack` | 108 | 525 |
| `base_container` | 71 | 139 |
| `alm_pylon` | 4 | 10 |
| `bay_subset` | 2 | 182 |

Nine tenths come from the first three: a store put with its axis on a point that was made for another store (a
thinner one, a rail, one side of a twin rack).

Codes in the blocked arrangements (an arrangement can have several): clash-carrier 1,593, path-airframe 1,124,
clash-part 960, floating 640, clash-airframe 201, held-off-mount 167, path-store 131, lugs-off-carrier 81,
offset-fore-aft 39, path-carrier 34, roll 17, clash-store 12, bay-wall 8, bay-door 6, clash-gear 1.
Blocked by one code alone: clash-carrier 690, floating 531, path-airframe 240, clash-part 136, path-store 109,
held-off-mount 50, clash-airframe 39, lugs-off-carrier 14, path-carrier 9.

Most affected aircraft: wp_su-35s 84, usn_fa-18e_blk3 / f_blk3 / f_blk3c 76 each, wp_su-30sm 72, wp_su-27kub 71,
usn_a-6e 67, rcaf_ef-188b 65, rcaf_cf-18 63. Stores most often: usn_mk-82_snakeye 190, usn_mk-83 188, usn_mk-82 170,
wp_fab-250 168, usn_mk-84 115.

## The 6 cm limit for a store body inside what carries it

Depth is measured from the store's skin toward its own axis (version 11). With that measure the game's own loads
show 1,422 arrangements over 6 cm (Mirage 2000 tanks 8.4 cm on 29 aircraft, AIM-9L on the F4D-1 buried to its axis in
its launcher): game art, only listed. ALM arrangements blocked by this code alone: 690, half of them under 8.5 cm,
291 under 8 cm. Looked at with ray traces and pictures (`examples\`): they are real (a Mk-82 pushed 8 cm up around a
narrow centre pylon on the Mirage 5). The limit stays at 4 cm warn / 6 cm fail. To be more lenient put
`{"MOUNT_SINK_M": 0.08}` in a settings file (`--settings`); no code change. Rows over each limit: 6 cm stock 1,378 /
ALM 1,674; 8 cm 854 / 1,230; 10 cm 578 / 943; 12 cm 432 / 760.

## Compared with ALM2's current check

* Count entries ALM2 marks `hit` (110): all 110 are a fail here (clash-airframe 101, clash-carrier 44, floating 39,
  path-airframe 38, ...).
* Entries ALM2 marks `ok` that fail here: path-airframe (ALM 1,412, stock 1,371), clash-carrier (ALM 1,265, stock
  984), clash-part (stock 1,000, ALM 814), path-store (ALM 613, stock 410), held-off-mount (stock 430), floating
  (ALM 352). These are the things ALM2 does not test: the way out, the mount side inside the 75 degree sector,
  shown parts, floating on game points.
* Bay entries ALM2 never measured (`exempt-bay`): ALM 1,265 fail / 54 warn / 276 clean; stock 465 / 35 / 713.
* Sheet conflicts `overlap` (2,444): 2,122 found as the same pair of loads, 239 on the same stations with other
  loads, 81 only as a release conflict, 2 not found. `clearance` (1,034) and `part` (467) have no direct counterpart
  here (500 and 35 not found; the rest as overlap or release). 31 station pairs on 17 aircraft overlap here and have
  no sheet conflict (spa_f-4c 4, swe_a32a 4, fr_m2kd 2, ...).

## Examples (pictures in `examples\`)

1. usn_a-6e, Mk-82 single on the centre station (`station_point`): 22.8 cm inside the fuselage pylon.
2. rcaf_cf-18, Mk-82 single on W1S2 (`station_point`): hangs beside its pylon, not under it (a point made for one
   side of a twin rack).
3. usn_fa-18e_blk3, Mk-83 single on the missile station (`station_point`): 12.6 cm in the launcher, toed out.
4. wp_su-27kub, FAB-500 x2 on an ALM rack: the lower bomb hangs 7.3 cm under the rack.
5. mgp_mirage_5p4, Mk-82 on the centre pylon: 8.0 cm, the borderline case of the 6 cm limit.
6. usn_f4d-1, the game's own AIM-9L: 6.4 cm in its launcher (game art, listed only).
