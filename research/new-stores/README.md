# New ALM depth bomb stores: PLAB-250-120 and PLAB-50 (handoff for the builder)

Asked by Brikan (Dec 15 2026, ASW charges thread): "Keep PLAB-100 for now, add PLAB-250-120 and PLAB-50 ... Make the PLAB-250-120 and PLAB-50 if depth bomb currently do not exist."

Check done Dec 15 2026 (read-only, Brikan's PC): no PLAB-250-120 or PLAB-50 store exists in the base game
(StreamingAssets/original/ammunition) or in any installed Workshop mod (find on *plab*, *250-120*, *depth*, *_dc* in every mod's ammunition folder).
The only PLAB store is base-game wp_plab-100, which stays as it is (Brikan: be careful re-identifying a weapon when nothing else can take its place).

Source of truth: the ASW charges reference Sheet (https://claude.ai/artifact/QCdTNQ9AzZqQ26KRQEvTLd), pages PLAB-250-120 and PLAB-50 (revision 23).
Research: ../plab250.json, ../plab250-notes.md, ../plab50.json, ../plab50-notes.md.

## Files here (drafts, not installed)

| File | Based on | Changes from wp_plab-100 |
| --- | --- | --- |
| alm_plab-250-120.ini | wp_plab-100.ini | Mass/AmmoPoints 123, IOCDate 1963, FOCDate 1965, Power 23.4 (sqrt 61 kg x 3), SinkRate 10, MaxDepth 984 ft, launch 330-6560 ft, FAB-250 mesh + its [Measured] block |
| alm_plab-50.ini | wp_plab-100.ini | Mass/AmmoPoints 62, IOCDate 1964, FOCDate 1966, Power 16.7 (estimate), SinkRate 10, MaxDepth 984 ft, launch 330-6560 ft, FAB-100 mesh (same as wp_plab-100) |

Both keep wp_plab-100's other values (proximity fuze 10 m, CEP 20 m, effects, collider). Files use CRLF line ends like the game files.
No separate model exists; FAB-250 is 1.5 m class like PLAB-250-120 (1500 x 240 mm). PLAB-50 size was not found.

## Name lines (language_en/ammunition_names.ini format)

```
alm_plab-250-120=PLAB-250-120,,Depth Bomb,The PLAB-250-120 is a Soviet 123 kg (271 lb) anti-submarine aviation bomb adopted in 1963. A nose hydroacoustic proximity fuze and a tail hydrostatic fuze detonate it near a submarine down to 300 m (984 ft).
alm_plab-50=PLAB-50,,Depth Bomb,The PLAB-50 is a Soviet 62 kg (137 lb) anti-submarine aviation bomb adopted in 1964 with the PLAB-250-120. Its magneto-electric proximity and contact fuzes detonate it near a submarine down to 300 m (984 ft).
```

## Carriers to offer them on (beside wp_plab-100, which stays)

Per-nation first-use years from the Sheet operator rows; ALM's own date logic applies them.

| Store | In-game carriers (unit files) | Nations and years |
| --- | --- | --- |
| alm_plab-250-120 | wp_il-38, wp_ka-25, wp_ka-27 (and the Ulyanovsk copy), wp_mi-14, sov_be12, sov_be12n, sov_mi4m, pol_mi4me, plan_ka-28 | SUN 1963, EGY 1964 (Low), POL 1965, DDR 1979, VNM 1981 (Low), CHN 1999 (Low) |
| alm_plab-50 | wp_il-38, wp_ka-25, wp_ka-27 (and the Ulyanovsk copy), wp_mi-14, sov_be12, sov_be12n, sov_mi4m, pol_mi4me (not plan_ka-28: no evidence) | SUN 1964, EGY 1964 (Low), POL 1965 (Low; confirmed 1981), DDR 1979, VNM 1981 (Low) |

Real loads (for station counts and the geometry check):
- Ka-27PL: 8 x PLAB-250-120 (or a torpedo). Ka-28 export: up to 10 x PLAB-250-120.
- Mi-14PL: 8 x PLAB-250-120 or 12 x PLAB-50-64/65 (DDR and POL confirmed).
- Ka-25PL: 4 x PLAB-250-120 normal load, or up to 8 x PLAB-50-64 (bay cassettes).
- Il-38, Be-12: PLAB-250-120 and PLAB-50 in the bay (counts not found in this pass).
- Mi-4M: 2 x PLAB-250-120 at state tests; PLAB-50 on side racks.
- Mi-4ME (POL museum): PŁAB-250 or PŁAB-50 (counts not given).

## Open points

- One PLAB-50 store serves -64 and -65 (no spec difference found). Explosive mass of PLAB-50 not found: Power 16.7 is an estimate.
- PLAB-250-120 release limits: Polish sources 100-2000 m up to 750 km/h; the Bazalt export catalogue gives 50-8000 m up to 1000 km/h (maybe a 2004 upgrade). The draft uses the Polish figures.
- Nothing here is installed. It waits for the next ALM build and Brikan's go-ahead there.
