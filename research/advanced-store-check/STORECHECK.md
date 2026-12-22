# storecheck: rack, rail and store placement check for ALM2

Version 18. Python 3.10 or newer, numpy only (matplotlib only for `--report` pictures). It reads ALM2's own data
(`build/scan`, `build/stations`, `build/cache/mesh`, `payload`) through ALM2's own functions and writes JSON. It
changes nothing in ALM2.

Design (approved by Brikan, Dec 20 2026): https://claude.ai/artifact/NyJXNk7ai84izExYdrpQti

## What it checks

Every offered count entry of every station of every built sheet, for every store version, placed exactly as
ALM2 places it, with the airframe parts that entry shows. Geometry is exact (triangle against triangle), not
sampled.

| Kind | Codes | What it means |
| --- | --- | --- |
| clash | `clash-airframe`, `clash-part`, `clash-gear`, `clash-store`, `clash-carrier`, `touch`, `close`, `overlap` | A piece goes into the airframe, a shown part, the gear, another piece of its own arrangement, or sits too deep in what carries it. `overlap`: two loads of different stations cannot be aboard together. |
| floating | `loose`, `floating`, `held-off-mount` | The mount side (lugs, hangers, top of the body) is away from what carries the piece: warn over 2 cm, fail over 5 cm. |
| bay | `bay-wall`, `bay-door`, `bay-door-close`, `bay-store`, `bay-solid`, `bay-no-doors` | Inside bomb bays: walls, the door opening, two bay loads in each other. A bay the model does not hollow out is only noted. |
| size | `size-length`, `size-diameter`, `size-span`, `size-scale`, `size-outlier`, `size-density` | A store model against its reference size, else against the copies of the same weapon and plausible density. Only in `stores.json`. |
| placement | `lugs-off-carrier`, `offset-fore-aft`, `offset-side`, `roll`, `tilt`, `reversed`, `upside-down`, `pivot-*`, `no-lugs` | Lugs found on the model against the rack or rail that carries it; fore-aft, sideways, roll and tilt against a carrier piece. Against a bare airframe these four are notes only. |
| way_out | `path-airframe`, `path-carrier`, `path-store`, `path-touch`, `path-close`, `needs-rail`, `release` | How the piece leaves: a rail-launched store is swept straight forward along its own axis, everything else straight down, against the airframe and everything still aboard in the game's release order. `release`: would hit a load of another station if that is still aboard (warn). |

Levels: `fail`, `warn`, `note`. Actions:

* `not_offered`: a fail on a placement ALM made. The builder should not offer it.
* `conflict`: a relation between two stations (`overlap`, `bay-store`, `release`).
* `listed`: everything else. A placement the game's own loadouts use is never blocked (rule of Dec 18).

An ALM fail is only `listed` (detail `as_stock`) when the game's own load of the same store, on the same kind of
carrier, on the same aircraft, shows the same code against the same kind of thing with a value no better.

Rail or drop comes from the store's own file: a missile with `DropDuration > 0` and an eject speed that is not 0
falls, any other missile and every rocket leaves along its axis, bombs, torpedoes, tanks and the like fall.

## How to run

```
cd ALM2/research/advanced-store-check

# once, and after mods change: how each store leaves (until the scan writes it, see below)
python3 -m storecheck.release --alm2 ../.. --snapshot <base ini snapshot .json.gz> --out out/release.json

# the check
python3 -m storecheck --alm2 ../.. --models cache --release out/release.json --out out --workers 3 [--report]
```

* `--only a,b` checks some aircraft; the summary still covers every aircraft that has a result.
* `--budget SECONDS` stops taking new aircraft after that time; exit code 3 means some are left, run again.
* Nothing is measured twice: a result is kept while the sheet, the scan record, the store scan, the payload
  tables, the release data and the cached models (name, size, time) are unchanged. Use `--force` after a change
  in ALM2's own placement code.
* `--settings FILE` takes a JSON object of limits that differ from `storecheck/settings.py`.
* `--models cache` reads only `build/cache/mesh`; `game` uses ALM2's own model loader; `auto` picks.
* Time on the PC, 3 workers: about 50 minutes of measuring for all 524 aircraft (about 20 minutes on the clock without a time limit per command; the heavy F/A-18 and Su-27 families two at a time on 4 GB).
  Half the aircraft take under 2 s, the heaviest about 75 s. A second run with nothing changed takes about a
  minute.
* Tests: `python3 -m unittest discover -s tests` (280 tests; 6 of `tests.test_adapter` need ALM2 around).

## What it writes (`--out`)

`<aircraft>.json`, one per aircraft:

```
{"aircraft", "version", "file_signature", "signature", "parts", "pieces", "groups", "seconds",
 "counts": {"fail", "warn", "note"},
 "not_offered": [{"group", "station", "entry", "store", "codes": [...], "also": [other versions]}],
 "findings": [row, ...],            # worst first
 "conflicts": [{"code", "a", "b", "station_a", "station_b", "depth_m", "at_least"?}],
 "same_geometry": {group: [stores]},
 "stores": {store: {"features", "owner", "hangs", "ref"}}}
```

A row:

```
{"kind", "level", "code", "station", "option", "entry", "group", "store", "piece", "against", "carrier",
 "value", "unit", "point": [x, y, z] in metres in the aircraft frame, "owner": "stock" | "alm",
 "action": "listed" | "not_offered" | "conflict", "detail": {...}}
```

* `group` names one arrangement: `station|family|x<count>|source|store` (plus `|option id` for a stock option),
  or `station|option|<option id>|store` for a stock option no count entry stands for.
* Versions of a weapon that share one model, one placement and one way of leaving are measured once. The row
  names the first; `not_offered[].also` and `same_geometry` name the others. Block all of them.
* `detail.pieces`: this row stands for that many pieces of the arrangement that show the same thing (the worst
  is given). `detail.as_stock`: the stock piece that excuses an ALM fail. `detail.at_least`: two loads of
  different stations were measured only until they were 3 cm into each other. `detail.beyond_measure`: the gap
  is larger than the 10 cm that is measured. `detail.with`: body, fin, lug or other.
* `conflicts` has every pair of arrangements of two stations that cannot be aboard together; `findings` has one
  row for each pair of stations (the worst pair).

`stores.json`: every store model once, with its measured features (length, diameter, span, lugs, fins), the
aircraft that use it and its size and pivot findings. `storecheck.json`: version, settings, totals by kind and
code, and one line per aircraft. With `--report`: `storecheck.tsv` (every row with a plain sentence),
`storecheck.md` and `pictures/<aircraft>.png` for the worst fail of each aircraft.

## Wiring into `alm2`

1. Add a step `alm2 storecheck` after the sheets are built: call `storecheck.cli.main([...])` or run the module.
2. For every aircraft read `not_offered`: set `offered: false` on the count entry of each `group` (and on the
   stores in `also`), with the `codes` as the reason. Rebuild the sheet files from that.
3. Take `conflicts` with code `overlap` and `bay-store` as the sheet's conflict rows between stations.
4. Keep the result folder between builds; only changed aircraft are measured again.

## What ALM2 should add or change

* **Scan**: write `release` into each store record (`DropDuration`, `DropEjectVelocity`, `EjectVelocity`,
  following `#!alias`). Then `storecheck.release` and `--release` are not needed. `EjectDirection` of a weapon
  system is not used yet.
* **`station_point`, `mirror`, `stock_group` placements**: a store is put with its axis on a point made for
  another store. A thicker store then sits inside the rail or pylon, a thinner one hangs under it. This is nine
  tenths of what the check blocks. Place by the store's own radius and lug height instead (the features are in
  `stores.json`: `diameter_m`, `lugs[].top`), then run the check again.
* **ALM racks**: attachment heights are the store axis for one reference diameter. They should be the rack face
  plus the store's own lug height (`lugs-off-carrier`, `floating` against `alm_rk_*`).
* **Release order on ALM racks**: where `path-store` names two rounds of one ALM rack, an upper round leaves
  before the one under it. Order the attachments bottom first.
* **Rounds on a loaded rack** are placed here as `alm2.geo.instances` does (position + attachment position,
  rotation + attachment rotation). If that is not right on a rotated rack, it is wrong in both.
* **Reference sizes**: `Source(..., refs={store: {"length_m", "diameter_m", "span_m"}})` takes them; nothing
  feeds them yet, so size findings compare the copies of a weapon with each other.
* **Split parts** are not applied; a mount that names an airframe part is only noted (`mount-not-placed`).

## Limits to know

* A round whose box lies 80 % inside its carrier's box counts as enclosed (rocket in a pod): no carrier clash,
  no floating test, the carrier is no obstacle.
* The sweep counts only what a piece runs into; a single-sided skin met from behind is not seen.
* Landing gear fused into the main airframe mesh blocks drops (TSR-2).
* Lugs are found on the model; where a model has none the origin is used and `no-lugs` is noted. Lugs are on the
  top of a model (within 45 degrees of its +y): the game hangs every store by that side.
* Game art does much of what a strict check calls a fault (sway braces through bombs, rack tops in pylons,
  shoulder bombs that clip their neighbour on a straight drop). The limits in `settings.py` were set on what the
  game's own 15,000 placements do; each has a comment with the numbers.

## Changes in version 12 (Dec 21 2026, after the builder's first rerun)

* A round in its tube (a rocket in a pod) is not stopped by what of the airframe reaches into its own pod: a pod sunk
  a little into its pylon has pylon triangles inside it. A hit whose point lies inside the carrier's box does not
  count and the sweep goes on; "passes close" ignores those triangles too. What lies ahead of the pod still counts.
  (usmc_ah-1z, usn_lau-3a_apkws on W1S3 / W1S4.)
* Airframe parts named `bogie` or `undercarr...` are landing gear, whatever ALM2's own list says (`part_cls`): the
  TSR-2's `Left_Bogie` / `Right_Bogie` stopped bomb drops 2.7 m below the wing (66 ALM rows, 70 stock rows).
* The builder's two edits in `adapter_alm2.py` (entries this check blocked are measured again; seated entries name
  their versions in `seat_m`) are part of the package.
* Release order, read in the game's code (decompile 0.9.3-261204b): `WeaponContainer` creates its rounds at
  attachment 0..n-1, keeps `_weapons` ordered by `_attachmentNumber` and `launch()` takes `_weapons[0]` (or the first
  with the requested ammunition); `WeaponSystemHardpoint.launch()` takes the first store in `_weapons` with the
  ammunition asked for, in the order the stores were made. So the first attachment listed leaves first: a rack whose
  attachments are listed bottom first releases bottom first.

## Change in version 13 (Dec 21 2026, decided by Brikan: "allow for now with no warning, just make a note that rails need to be made/applied")

* A rail-launched store hung straight on the airframe (no rack or rail piece carries it) that meets the part it hangs
  on as it slides forward is no longer a fail or a warning. It gets one `note` with the code `needs-rail` (kind
  way_out; `against` = the part, value = the distance slid) and is offered. "The part it hangs on" is the airframe
  part nearest to the store's own origin; where the pylon is fused into `(main)` that is the whole main model.
  Examples: gre_f-4e AIM-9L under the MAU-12 (13.6 cm), usn_a-6e AIM-9P (1.17 m).
* What else of the airframe lies in its way still stops it (`path-airframe`, fail): after a `needs-rail` hit the sweep
  goes on without the triangles of that part.
* The list of launch rails still to be made or applied is every row with code `needs-rail` in `storecheck.tsv`
  (aircraft, station, store, part).

## Change in version 14 (Dec 21 2026, found on the builder's "hangs away from its pylon and clips it" cases)

* Small parts under a model or on its side are no longer taken for its lugs. On 30 game models (AGM-65B/D, AS.34,
  RB 75, BGM-71, AIM-9L/M, FAB-500 M-54, GBU-31(V)1, some pods and tanks) such parts were read as lugs 56 to 180
  degrees from the top, so the store was measured as hanging by its underside: `held-off-mount` or `floating` at
  every height, on the game's own loads as well (usn_agm-65b: 86 of 86 stock arrangements).
* The lugs are chosen as before; a choice more than 45 degrees from the model's +y is dropped whole
  (`features.LUG_TOP_DEG`). The store then counts as having no lugs, hangs by its top, and its `no-lugs` note carries
  `small_parts_at_deg`. No other part becomes a lug in their place (tried: single parts on top of the Mk 83, AIM-7M
  and GBU-31 turned into lugs and made new fore-aft fails). `pivot-roll` remains for lugs turned up to 45 degrees.
* The features of a model have the new key `off_top_deg`; `stores.json` and every aircraft are measured again
  because the version changed.

## Change in version 15 (Dec 21 2026, decided by Brikan: shoulder bombs on a TER or MER leave along their slanted station)

* A dropped round whose own down (the model's -y as placed) is 20 to 60 degrees from straight down leaves along that
  direction: a shoulder round on a TER or MER is pushed off outward and down, as an ejector rack does. Upright stores
  and stores on side stations (90 degrees) still fall straight down. Settings: `DROP_ALONG_STATION` (true),
  `DROP_STATION_DEG` ((20, 60)).
* The order was already followed: within one weapon system a round listed earlier is gone when a later one leaves
  (`rules_path._aboard`). On iaf_f-4e_kurnass W1S7 two M117 the shoulder round was stopped by `TER_Rack_Right`, the
  rack's own lower arm, 6.9 cm straight below its inner flank, not by the bottom bomb.

## Change in version 16 (Dec 21 2026, found on the builder's version 15 rerun)

* A round pushed off a slanted station goes `DROP_PUSH_M` (0.15 m, the stroke of an ejector; 0.30 m still ran TSR-2 rack bombs into the fuselage) along the station and falls straight down from
  there. In version 15 it kept going along the slanted line for ever and ran into the fuselage or a neighbouring
  pylon 0.35 to 0.67 m out (about 20 ALM rack loads on the TSR-2, F-14, Su-24, Su-27). The value of a hit on the
  second leg is the push plus the fall.

## Change in version 17 (Dec 21 2026, Brikan: "check the rest of the blocked bomb racks")

* A dropped round that hangs upright beside the middle of its arrangement (the game's TER on the AV-8B hangs its
  shoulder rounds without a roll) and cannot fall straight down (`path-airframe`, `path-carrier` or `path-store`
  fail) is tried once more pushed outward: 45 degrees out and down for `DROP_PUSH_M`, then straight down. Free that
  way, it leaves and only that way's warnings are reported; blocked both ways, the straight fall is reported. Not in
  bays; "beside the middle" = more than 5 cm to the side of the middle of the dropped rounds of its arrangement.

## Change in version 18 (Dec 22 2026, found on a seating that did not settle; Brikan Dec 21: "the lugs always face the hardpoint")

* New placement finding `upside-down` (fail, value in degrees): a dropped store, not in a bay and not inside a pod,
  whose own top (model +y as placed) is more than `UPSIDE_DOWN_DEG` (100) from up. Rail missiles are left out (the
  upper arm of a Y rail rolls them past a quarter turn).
* Seen on usn_fa-18e W1S5 gbu-16 x1: the place comes from a slot of the game's GBU-53 four-pack that is rolled half a
  turn, so the bomb hung with its top down. Its mount direction then points down, and a seating move "away from the
  carrier" lifts it further into the pylon (body in the pylon 0.137 m, then 0.231, then 0.30, the cap).
