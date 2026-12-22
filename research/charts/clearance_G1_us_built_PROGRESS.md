# clearance_G1_us_built PROGRESS (TASK_366 phase 4)

Output: research/charts/clearance_G1_us_built.json. Scripts: ~/clr_g1 (put.py merges a batch json; prog.py rewrites this note; notes.md = hand notes).
Order: cleared_from_unknown -> document -> aircraft_stock (spot-check).

Filled: 211 of 296. By status: {'sourced': 211}

## Hand notes
- SCHEMA (coordinator, Dec 2026): never-cleared pairs are written as {"never": true, source, status, ...} (no cleared_from); "until": YEAR added where a store left the operator's use. The 'Left out on purpose' lists below are now written as never-entries, EXCEPT the RAAF Hornet agm-88/agm-65 (conflicting/undated) and the two Italian unknowns, which stay out.
- mk-50 family = Mk 50 torpedo (1991), but A-4 and P-3C SAC charts list the Mk 50 *mine* (Mk 50/53 mines). Chart-to-family mismatch: A-4 never carried a Mk 50 torpedo. Do NOT add mk-50 from these charts (left out on purpose).
- Multi-operator keys: one year per key; the year is for the earliest/main operator, other operators noted.
- Left out on purpose (no clearance/use found for that operator; the default would wrongly add them - recommend suppressing):
  - CF-18A Hornet|agm-84, CF-18A Hornet|agm-88: Canada never bought Harpoon or HARM for the CF-18 (not in RCAF weapon lists, CBC 2011, Wikipedia CF-18).
  - EF-188B (fictional)|agm-84, |agm-88: fictional airframe; RCAF never had them. If the what-if is meant to carry HARM, use the US Hornet years (HARM 1983-86, Harpoon c.1985-87).
  - F/A-18A (AF-18A) Hornet|agm-88, F/A-18A HUG Hornet|agm-88: RAAF HARM is listed only for Growler/Super Hornet; Jane's 1991 lists HARM for the RAAF Hornet but no use found.
  - F/A-18A (AF-18A) Hornet|agm-65, F/A-18A HUG Hornet|agm-65: RAAF Hornet Maverick existed (Wikipedia RAAF weapons list) but no date found.
  - F-4C Phantom II (Spain C.12)|agm-45, agm-62, agm-65, gbu-10, gbu-12: no evidence the EdA F-4C carried ARMs, Walleye, Maverick or LGBs (sources mention only AIM-7E/AIM-9B, gun pod, bombs, rockets).
  - F-5A Freedom Fighter|agm-65: Maverick was tested on the F-5E only; no F-5A clearance.
  - F-111C|m-117, F-111C (AUP)|m-117: RAAF used Mk 82/Mk 84 (RAAF, Kopp 1984); M117 became B-52-only after Vietnam (Osprey). No RAAF M117 use found.
  - AV-8B Harrier II Plus|bme-330 (Italy MM): BME-330 is a Spanish weapon; no Italian use.
  - A-4 family |mk-50 (all A-4 keys) and P-3C/P-3/P-3B/CP-140/EP-140B |mk-50 where the chart store is the Mk 50 MINE: family mismatch (game mk-50 = Mk 50 torpedo). P-3C Orion|mk-50 (USN) is handled separately (real Mk 50 torpedo use).
- More left out on purpose (operator never had it / no evidence):
  - A-4P (A-4B) Skyhawk (Argentine FAA)|mk-81, mk-83, mk-84: FAA bomb inventory in 1982 was British 1000 lb (Mk 17), Spanish BR-250/BRP and US 500 lb low-drag; no Mk 81/83/84 found (Poder Aereo 2017, Wikipedia ORBAT, USMC CSC paper). The Navy A-4Q did have the full Mk 80 set (filled, 1972).
  - A-4G Skyhawk|agm-12, agm-45, mk-84; A-4 (ADF/RAN)|agm-12, agm-45, mk-84: RAN A-4G could not launch guided air-to-ground weapons; bombs listed only up to 1,000 lb (Wikipedia A-4G, FAAAA).
  - A-4G/K Skyhawk, A-4K Kahu, A-4K Skyhawk (RNZAF)|agm-12, agm-45: no RNZAF Bullpup or Shrike (RNZAF weapons list: AIM-9, AGM-65 from 1986, Mk 82, Mk 83). |mk-81, mk-84 for these RNZAF keys: not in RNZAF lists either (Kahu loads: Mk 82, Mk 83, GBU-16, AGM-65, CRV-7) - unknown/likely never.
  - P-3 Orion|agm-12 (Chile P-3A from 1993, RAAF AP-3C) and P-3B Orion|agm-12 (Argentina 1997): Bullpup long retired before these operators got the type.
  - CP-140 Aurora (AIMP)|agm-12, EP-140B|agm-12: no Bullpup on the CP-140.
  - P-3 Orion|mk-50, P-3B Orion|mk-50, CP-140 Aurora|mk-50, CP-140 Aurora (AIMP)|mk-50, EP-140B|mk-50: chart store is the Mk 50 mine; the Mk 50 torpedo was never exported (de.wikipedia).
  - HH-60H Rescue Hawk|mk-54:torpedo: CSAR/SOF helicopter without ASW fit; no torpedoes.
  - MH-60R Seahawk (RAN)|agm-119 and SH-60K (JMSDF)|agm-119: neither carries Penguin (RAN MH-60R: Hellfire, Mk 54; SH-60K: Hellfire II, Mk 46/Type 97/Type 12 torpedoes).
  - S-70B-2 Seahawk (RAN)|mk-54:torpedo: main weapon Mk 46 (Sea Power Centre); no Mk 54.
  - SH-60B Block I (Spain)|mk-54:torpedo: Spanish SH-60B armament Mk 46, Penguin, Hellfire; Mk 54 comes with the MH-60R (from 2026).
  - P-8A Poseidon (RNZAF)|agm-158: no LRASM/JASSM for RNZAF; LRASM on P-8A is RAAF only (fired at RIMPAC 2026).
  - F-35B Lightning II|usn_jsm: JSM does not fit the F-35B bay; no F-35B integration planned.
- Unknown (no year found): S-2F Tracker (Italy AMI)|mk-46; SH-3D (Agusta) (Italy MM)|mk-54:airdepthcharge.
- Notable corrections (real clearance later than the default): F-14A bombs 1972->1991, F-14B 1960->1990; F-15A Mk82 1972->1976, F-15C 1976->1979; F-15K 1977->2005; Chile F-16 Block 50 1999->2006 and MLU stays 2006; legacy Hornet Maverick 1975/1985->1991; Super Hornet bombs 1977->2001, JSOW/JDAM 2002, GBU-24 1983->2003; CF-18 GBU-10/Mk84 1977->1999, Mk83 2011, Maverick 2011; EF-18 GBU-10 1977->1993; Kurnass LGBs 1977->1980; AV-8B+ LGBs 1977->2001, Mk82/83 1960->1993; AH-1W AIM-9 1970->1986; A-4H Bullpup 1971->1973; A-4Q bombs 1970->1972; F-35A JSM/JASSM 2025/2014->2027, F-35C LRASM/JASSM 2014->2027, F-35C Blk4 JSM 2025->2027, F-35A GBU-12 (ROK) 2010->2019, F-35B GBU-31 2010->2018; P-3C Mk50 1991->1992.
- STATUS: research pass complete (Dec 2026). Remaining unfilled pairs are deliberate (see lists above) or aircraft_stock pairs not spot-checked (their stock year stands).
- Open: MH-60S Knighthawk|agm-114 stock 1994 predates the MH-60S (Armed Helo Hellfire c.2007) - airframe year likely governs; not researched.

## Not yet filled (first_in_service): 6
F/A-18A (AF-18A) Hornet|agm-65, F/A-18A (AF-18A) Hornet|agm-88, F/A-18A HUG Hornet|agm-65, F/A-18A HUG Hornet|agm-88, S-2F Tracker|mk-46, SH-3D (Agusta)|mk-54:airdepthcharge

## Not yet filled (document): 0


## Not yet filled (aircraft_stock): 85
A-4 (ADF/RAN)|aim-9, A-4E Skyhawk|agm-12, A-4E Skyhawk|aim-9, A-4E Skyhawk|mk-83, A-4F Skyhawk|mk-83, A-4H Ayit|aim-9, A-4K Kahu|mk-83, A-4K Skyhawk|aim-9, A-4P (A-4B) Skyhawk|mk-82, A-4Q Skyhawk|mk-82, A-6E TRAM Intruder|agm-45, A-6E TRAM Intruder|gbu-12, A-6E TRAM Intruder|mk-82, A-6E TRAM Intruder|mk-83, A-7E Corsair II|agm-88, A-7E Corsair II|walleye-2, AV-8B (EAV-8B) Harrier II|gbu-12, AV-8B (EAV-8B) Harrier II|mk-82, AV-8B+ Harrier II Plus|mk-82, AV-8S Matador|mk-82, B-52G Stratofortress|mk-84, CF-18A Hornet|aim-7, CF-18A Hornet|mk-82, CP-140 Aurora (AIMP)|mk-46, CP-140 Aurora|mk-46, EF-18A (C.15) Hornet|agm-88, EF-18A (C.15) Hornet|mk-84, EF-18M (C.15M) Hornet|agm-88, EF-18M (C.15M) Hornet|mk-84, F-111C (AUP)|agm-142, F-111C (AUP)|gbu-15, F-111C (AUP)|mk-82, F-111C|gbu-15, F-111C|mk-82, F-14A Tomcat|aim-54, F-14A Tomcat|aim-7, F-14B Tomcat|aim-54, F-14B Tomcat|aim-7, F-35A Block 4|aim-120, F-35A Block 4|gbu-31, F-35A Lightning II|aim-120, F-35A Lightning II|gbu-31, F-35B Lightning II|aim-120, F-35C Block 4|gbu-31, F-35C Lightning II|gbu-31, F-4C Phantom II|aim-9, F-4D Phantom II|agm-45, F-4D Phantom II|aim-9, F-4D Phantom II|bl-755, F-4D Phantom II|m-117, F-4E Kurnass|agm-45, F-4E Kurnass|aim-9, F-4E Phantom II|agm-45, F-4E Phantom II|aim-9, F-4E Phantom II|bl-755, F-4E Phantom II|gbu-10, F-4E Phantom II|mk-82, F-4J Phantom II|aim-9, F-4J Phantom II|mk-82, F-4J Phantom II|mk-83, F/A-18A (AF-18A) Hornet|mk-82, F/A-18A (AF-18A) Hornet|mk-84, F/A-18A HUG Hornet|mk-82, F/A-18A HUG Hornet|mk-84, F/A-18A Hornet|agm-88, F/A-18A Hornet|mk-82, F/A-18A Hornet|mk-84, F/A-18A+ Hornet|mk-83, F/A-18C (Night Attack) Hornet|mk-82, F/A-18C (Night Attack) Hornet|mk-83, F/A-18C (Night Attack) Hornet|mk-84, F/A-18D Hornet|mk-82, F/A-18D Hornet|mk-83, F/A-18D Hornet|mk-84, F/A-18E Block III|agm-88, F/A-18E Block III|aim-120, F/A-18F Block III|agm-88, F/A-18F Block III|aim-120, MH-60S Knighthawk (Armed Helo)|agm-114, P-3 Orion|mk-46, P-3B Orion|mk-46, P-3C Orion|mk-46, S-61D-4 Sea King|mk-54:airdepthcharge, SH-3D (Agusta)|a-244, SH-60B (late, Hellfire)|mk-54:torpedo
