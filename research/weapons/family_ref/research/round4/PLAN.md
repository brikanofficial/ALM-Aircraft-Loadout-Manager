# Round 4 — plan (Brikan's card, Dec 14 2026: "The 66 remaining undated rows" + "The saved research list")

All round-3 rulings carry over (research/round3/PLAN.md 1–32: designer row = first delivery anywhere; own rows for later designer adoption; Low upper bounds; generic racks and door guns undated; aircraft use only; US English).

Chunks (run one at a time): r4_01–r4_02 Air-to-surface (18), r4_03–r4_04 Sonobuoys (26), r4_05 Air-to-air + Rockets (11), r4_06 Torpedoes, ASW, Countermeasures (7; generic usn_mer/usn_ter in Other skipped), r4_07 own-use candidates (6) + France AIM-9B + LS-6 (ER) Serbia, r4_08 13 alternate-name checks. Dead ends not re-researched: BD3-UMK2B, HF-6, BRPS-500.

Base state: live after round 3 — master rev 231; workbooks 01=26, 02=27, 03=23, 08=23; 04=7, 05=11, 06=4, 07=12, 09=5, 10=5.

## Rulings (the coordinator's, with the result batches, Dec 14 2026)

Air-to-surface missiles (r4_01, r4_02):

1. AGM-45B: "introduced in the early 1970s" gives an upper bound at the end of the range: 1973/1975, Low. The basis starts "in service by 1973 (upper bound): introduced in the early 1970s (designation-systems)".
2. CJ-20: Low, not Medium. Linking USCC's 2012 fielding of a long-range air-launched cruise missile to the CJ-20 is an inference, and the basis says so.
3. GBU-75: dated by its first test, 2026 (the owner's test-date rule for items still in testing). The basis says "not yet delivered; dated by its first test".
4. JL-1: the designer row takes IOC 2024 and FOC 2026, Medium, with the CHN code, first test 2016 and designer used: yes. Basis: "deployed by Aug 2024 per a DIA assessment; unveiled at the Sept 2025 parade (IISS: appears to be reaching squadron service); first test Dec 2016 (Bulletin of the Atomic Scientists)". The CHN operator row merges into it with its sources; this replaces the designer row's old announcement-only data. r4_01's 2025/2027 line is dropped.
5. AS.34 Kormoran and AS.34 Kormoran 2 move to Germany as designer (the owner's choice): master am_as34 and am_as34_2 get country Germany, the designer rows become Germany, and the block re-sorts if needed.
   - Kormoran 2: r4_01's DEU line, 1991/1993 Medium, first test 1986. The DEU operator row merges into it with its source; the basis gets "; another source gives first deliveries in 1992". No ITA code.
   - Kormoran 1: Italy's 1982/1984 designer data becomes an ITA operator row (split_own: Italy keeps its SIPRI dates and its code). The German dates come from r4_02 (ruling 7).
6. The rest of r4_01 as researched: AGM-65D-2 (2007, Low, upper bound), AKF-98, AKF-98A and BRM-90A (announcements, Low).
7. Kormoran 1 (AS.34 Kormoran, under Germany):
   - The DEU designer row takes 1977/1979, Medium, first test 1969, local designation "Kormoran 1", designer used: yes. Its basis gets "; Forecast International's timetable gives Feb 1978".
   - The ITA operator row takes r4_02's ITA line (1982/1984, High, SIPRI plus milavia), merged with the ITA row ruling 5 makes from Italy's old designer data, keeping the old sources too.
   - Master am_as34 follows the designer row.
8. YJ-1: never fielded, so dated by its first flight, 1983, in IOC and first test. The basis starts "never fielded; dated by its first test (first flight with the CF-08 ramjet, 24 Jun 1983)". YJ-98: Low, and the basis says the identification with the AKF-98A is speculative. Kh-41: announcement 1992, Low, designer used: no (no RUS code).
9. The rest of r4_02 as researched: KD-63B (2013, Low), KD-63C (2024, Low), LD-8A (announcement 2024, Low), Rb 04D (1969, Low), YJ-15 (2025, Low), YJ-83KH (2017, Low).

Sonobuoys (r4_03, r4_04):

10. Sonobuoy designer rows that have an FOC from the owner's earlier sonobuoy research sheet keep it. A round-4 line that gives only "FOC = IOC + 2" fills the IOC and leaves the FOC alone. This applies to every sonobuoy line in round 4, and to any other row whose FOC is sourced while its IOC is blank.
    - SSQ-2B: IOC 1951, FOC stays 1956; the basis gets "; the 1956 FOC may reflect the improved SSQ-2 (XN-8) of 1956, per Holler".
    - SSQ-41A: IOC 1971, FOC stays 1973.
    - Both are designer used: yes; merge_pairs folds in the USA rows that carry no dates. CAN stays an operator row.
11. No line for HQS-7, HQS-8 or HQS-9, or for the SKF series (no real-world source); they keep their FOC-only data. Queued: the HQS-7/8/9 leads not yet searched, and the SKF series as possibly game-invented designations.
12. An IOC upper bound later than the row's sourced FOC can't be right, so it is dropped: SSQ-75 (1999 against an FOC of 1995) and SSQ-904 (1987 against 1984; the digit was also garbled in OCR). SSQ-50A is dropped too: its 1969 is family-level evidence for the whole SSQ-50 CASS family, which does not bound the A variant from above (the owner's sonobuoy rule: exact variants only).
13. SSQ-48 (IOC 1965, Low, FOC stays 1967) and SSQ-926 (IOC 2021, Low, FOC stays 2021), following ruling 10. Queued: the DTIC sonobuoy acquisition report (blocked to agents) and the SSQ-955 HIDAR family-level lead.

Air-to-air missiles and rockets (r4_05):

14. The two Swedish lines, psrak m/49B and hpsrak m/49B (1956), are dropped: their only basis is a forum comment that the rockets predate the Lansen, and an upper bound set at an airframe's service entry breaks the owner's rule against tying weapons to airframes. Both stay undated. Queued: the 18 cm rocket's name in the sources (halvpansarraket m/49B, hprak).
15. R-37 (store wp_aa-13, the original K-37/izdelie 610): dated by its first test, 1988, in IOC and first test; Medium; never adopted, so designer used: no and no SUN code. AIM-424 (LRAAM) and ATASK (1998) are likewise test-dated, with designer used: no. Each basis starts "never fielded; dated by its first test" or "not yet in service; dated by its first test".
16. The rest as researched: AIM-7E-4 (1975, Low); AIM-92 (1987/1990, Medium; the FOC rests on scheduled FY90 fielding, which the basis says); Derby (ISR 2002/2004, Medium, designer used: yes; the basis notes the Rafael 2001 conflict); PL-12A (2016, Low); 90-1 FFAR (2002, Low; the basis says the bound is loose: "probably in use well before 2002; no earlier dated source found"). No line for the 130-2 FFAR.

Torpedoes, ASW and countermeasures (r4_06):

17. A.244/S: the designer row takes 1982/1984, Medium (the first SIPRI delivery labeled A244S, Nigeria's Lynx, 1982–84), with designer used: no. G stays "ARG, CHN"; no ITA is added; no NGA row this round. Queued: Nigeria's first A244S delivery (NGA not on the page), and the Italian sources against the existing ITA rows of the A.244 and A.244/S M1.
18. US chaff (workbook 09, store usn_rr144_chaff): the designer row takes 1991/1993, Low, as an upper bound (GAO NSIAD-98-219: RR-144 expended in FY1991), designer used: yes. Only its page heading is renamed, from "Chaff" to "RR-144"; master column C keeps "Chaff" and the Soviet "Chaff" heading stays. Yu-12: IOC 2026, Low, as an upper bound; its existing FOC 2027 stays (ruling 10). No line for Mk 54 Mod 2 (still in qualification), Y-7C (Yu-7C), KSB-2 (no source; possibly game-invented; queued) or the Soviet generic chaff.

Own-use candidates, France AIM-9B, LS-6 (ER) (r4_07; rulings 24 and 25 are the owner's card answers):

19. France AIM-9B: the FRA row under AIM-9B (from round-3 ruling 9) becomes 1965/1967, Low. Basis: "in service by 1965 (upper bound): French Air Force Mirage IIIC (EC 2/2) armed with AIM-9B in 1965; dummy Sidewinder passes on a Super Mystère B2 in April 1964; French Navy F-8E(FN) from 1966 (SIPRI labels it AIM-9E)". Sources: r4_07's plus the row's existing ones.
20. LS-6 500kg (ER): the SRB operator row becomes 2026/2028, Low, as an upper bound; its basis says "identified as the ER version by size class only; sources call it LS-6-500". The ER designer row's IOC stays pending: this is not exact-variant evidence.
21. AIM-9P-4: the designer row becomes 1986/1988, Low (a SIPRI Egypt record mixing P-3 and P-4; the first P-4-only record is Saudi Arabia, 1989–91). It keeps the USA code, on the page and in G: "USAF adoption not found" is no evidence of no US use, so no split and no code removal. The basis says "designer use not established", and that phrase leaves the designer row's code as it stands.
22. AIM-9S: the designer row becomes 1993/1995, Medium. It is export-only (first deliveries to Turkey and Israel), so designer used: no: USA comes off the designer row and off G (no sourced USA own-use row exists).
23. Aspide Mk. 1A: the ITA designer row takes r4_07's 1988/1990, Medium. China's row changes from 1987 to 1990/1992, Medium, with the basis "agreement Sep 1988; first 25 missiles delivered Aug 1990; SIPRI research report RR11: ordered 1989, delivered 1990–91; the SIPRI register's 1987 conflicts" and the sources of r4_07's ITA line. This clears the last early-IOC line.
24. JSM and JSM LAND move to Norway as designer (the owner's choice). JSM: the designer row takes NOR 2025/2027, High (first delivery 28 Apr 2025: regjeringen.no, Forsvarsmateriell), designer used: yes. JSM LAND gets the same dates; its basis adds "the JSM's land-attack mode, not a separate variant". USA comes off both rows' Operators (G and the page) until a US delivery is confirmed; any USA operator rows on these headings go. Queued: re-add USA when the USAF's first delivery (contracted for 2026) is confirmed.
25. Kh-31M (the owner's choice): the RUS designer row becomes 2015/2017, Low, with local designation Kh-31AD. Basis: "Kh-31M = Kh-31AD: series production from 2013; delivered to Russian forces in 2015 (TASS); SIPRI's 2007 'Kh-31M' to Algeria is listed by Russian sources as plain Kh-31". Algeria's 2007 row moves to the "Kh-31 (variant not stated)" heading; G follows the page union.

Alternate names (r4_08):

26. These go to the Local designation column (page column D) of their designer rows only: BBM2 "CS/BBM2 (YL-14)", GB-1000 "TG1000 / GB5", GB-250 "TG250 / GB3", GB-3 "TG250 / GB250", OFAB-250-270 "ОФАБ-250-270", RBK-250 "РБК-250", OFAB-100-120 "ОФАБ-100-120", STABO "Startbahnbombe", AIM-26B "GAR-11A". The Aspide Mk. 1A line ("Aspide 1A") is dropped: the same designation in another form, like the round-3 drops (r4_08 itself dropped three names). GB-3 and GB-250 are the same bomb (TG250); both rows stay (the game has two stores and the owner chose no compacting), and each designer row's basis gets "; the same bomb as GB-250 (TG250)" or "; the same bomb as GB-3 (TG250)".

Fix round (the coordinator's, after the round-4 build):

27. Yu-12: its FOC 2027 is unsourced (announcement 2025 + 2), so it follows the convention, like JL-1: IOC 2026, FOC 2028, and the basis says "FOC = IOC + 2" (r4_06's line as researched). This replaces ruling 18's "its existing FOC 2027 stays".
28. LAU-3/A and SPS-141 (Pods and racks) get back the combined-entry notes their pages lost in round 3: add_source lines with exactly the text the pages had before round 3. The note goes back under the sources, on its own line, on the page only; the master keeps it in its notes, not in its Date sources.
29. China's Aspide Mk. 1A row: its sources add the SIPRI register record its basis cites ("SIPRI Arms Transfers Database: Aspide from Italy, ordered 1986, delivered 1987–1991").
30. Kormoran 1: no duplicate. The researched basis already gives the Feb 1978 timetable date, so ruling 7's sentence is not appended (r4_02's DEU line as researched).

Accepted as built: the 29 different-store sonobuoy pairs (07); the text added beyond the rulings (FOC clauses, "designer used: yes" on JL-1, US spellings, Derby's FlightGlobal source, SSQ-2B's replaced FOC clause); Kormoran 1's ITA row without a first test; China's Aspide row losing its hidden-sheet note; Serbia's LS-6 row taking LS-6-500 and keeping its old source; AIM-9P-4 staying an own-use candidate.

## Review note (controller, before send)

- Review finding I1 (KD-63B): merge_pairs deleted the duplicate CHN operator row, whose first test 2013 equalled its IOC 2013 from the same blog source; the designer row had no first test. Accepted as is: the 2013 was the in-service year recorded in the wrong column, not a test date, so it is dropped (like RBK-250 in round 3). Minor review items (owner attributions, sonobuoy-sheet references, pre-existing "Brikan's rule" text) accepted.
