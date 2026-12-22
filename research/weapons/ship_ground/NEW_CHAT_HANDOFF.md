# Weapon date research: handoff for a new chat (Dec 12, 2026)

> **Late delivery (written by the ALM chat, Dec 12 23:20 UTC).** This note was meant to be in this folder from ~21:25 UTC, but the
> ALM chat's file tool wrote it to a stray copy of the path under `C:\Users\<user>\mnt\...` instead (fixed now). The new chat
> started without it from Brikan's upload, which is fine: keep your own scope and checkpoint. Use this note for the working rules,
> the date rules and section B, and apply the guidance relabel below.
>
> **Guidance relabel (Brikan approved for both lists, Dec 12):** missiles whose game files set `GuidanceType=0` with
> `MidCourseCorrection=1` (radio command) or `2` (wire guided) were listed as "Unguided / none". Run
> `apply_guidance_relabel.py "Ship and ground weapon master list.xlsx"` (in this folder) on the current list when no other
> write to it is pending: it relabels about 33 rows (SAM 25, SSM 6, ASW 2), adds notes, re-sorts the changed tabs, adds a README
> line and checks that nothing else changed. Running it twice does nothing. The ALM list was relabeled already (sheet revision 110).

Paste into the new chat:
> Continue the Sea Power weapon date research from the handoff at SeaPowerDecomp+Research/_mod_dev/ALM2/research/weapons/ship_ground/NEW_CHAT_HANDOFF.md. Read it and CHECKPOINT.md (_mod_dev/Aircraft Loadout Editor/) first.

## The two lists
1. **ALM master weapon and equipment list** (Claude Sheet): https://claude.ai/artifact/WUYZkBxSm4CqhDKePGeHtE
   - From now on it covers airframe-carried stores only.
   - The Guns and shells tab was deleted on Dec 12 (sheet revision 56).
2. **Ship and ground weapon master list** (Excel): `_mod_dev/ALM2/research/weapons/ship_ground/Ship and ground weapon master list.xlsx`
   - 556 rows of ship-, submarine- and ground-launched SAMs, SSMs, torpedoes, rockets, ASW weapons, shipboard countermeasures, and naval guns and shells.
   - Rows marked "both" stay in the ALM list too.
   - Goal: present the researched dates to the Euromod team. If that does not work, use them to correct ALM's IOC/FOC dates.

## Date rules (Brikan)
- IOC = first delivery to the row's own nation; licensed production counts.
- Test year only for weapons never in service; announcement year only when nothing else exists; projected years marked.
- FOC is always set: sourced, else IOC + 2.
- Use exact variants.
- No borrowed dates for a nation that never received the weapon.
- Trials never override a service record.
- Each weapon is dated from its own records, never from the aircraft, ship or launcher that carries it. Exception: fuel tanks stay on aircraft dates, but a store shared by several airframes (like the D-704) is checked against its own record.

## Open work
### A. Ship/ground list
- Re-date the 31 rows whose "Date leans on a platform?" is Yes, plus the 1 Unclear row, from each weapon's own delivery records.
- 475 rows were never checked for this; scan their Date basis.
- Then raise the low-confidence rows.
### B. ALM list
- Re-date these 22 airframe-carried items, whose dates lean on a platform:
- W0031 | Air-to-air missiles | Italy | Skyflash | date leans on: Tornado F3
- W0182 | Air-to-surface missiles | Spain | AGM-114M | date leans on: SH-60B
- W0318 | Rockets | Australia | FZ90 70 mm | date leans on: Tiger ARH
- W0324 | Rockets | Greece | 5-Inch Rocket | date leans on: F-84G
- W0336 | Rockets | Sweden | hpsrak m/49B | date leans on: A 32A Lansen
- W0337 | Rockets | Sweden | psrak m/49B | date leans on: A 32A Lansen
- W0339 | Rockets | United Kingdom | 2 in rocket | date leans on: Sea Vixen FAW.1
- W0344 | Torpedoes | Canada | Mk-43 Mod 2 | date leans on: HO4S-3 helicopter
- W0345 | Torpedoes | Canada | Mk.30 Dealer | date leans on: Argus
- W0519 | Pods and racks | China | (unnamed store) | date leans on: Z-9WZ helicopter
- W0520 | Pods and racks | China | (unnamed store) | date leans on: Z-9WZ helicopter
- W0537 | Pods and racks | France | (unnamed store) | date leans on: Mirage F1B
- W0541 | Pods and racks | France | (unnamed store) | date leans on: Mirage 2000D
- W0543 | Pods and racks | France | Gun Pod 30mm | date leans on: Mirage 2000D RMV
- W0544 | Pods and racks | Greece | (unnamed store) | date leans on: SB2C-5 Helldiver
- W0545 | Pods and racks | Italy | BOZ chaff pod | date leans on: Tornado IDS
- W0548 | Pods and racks | Soviet Union / Russia | (unnamed store) | date leans on: MiG-21M
- W0572 | Pods and racks | Soviet Union / Russia | (unnamed store) | date leans on: Mi-4AV / Mi-8T
- W0576 | Pods and racks | Spain | 25mm | date leans on: EAV-8B
- W0578 | Pods and racks | Sweden | 13.5 cm m/70 pod | date leans on: AJ 37 Viggen
- W0583 | Pods and racks | Sweden | m/71 x4 | date leans on: AJ 37 Viggen
- W0608 | Pods and racks | United States | (unnamed store) | date leans on: EA-6B
- DONE in the old chat (sheet revision 65):
  - The SIPRI notes-only rows were written.
  - The 447 ship/ground rows were removed from the ALM tabs.
  - A README scope note (A11) was added.
- The ALM Licenses tab still lists the license deals for the moved weapons; remove them only if Brikan asks.
- Also DONE in the old chat (sheet revision 101): the Surface-to-air and Surface-to-surface missile tabs were folded into Air-to-air and Air-to-surface missiles and deleted. Duplicates were combined with the Euromod Main Pack store as the primary (Brikan's rule): RB24J, RB24L (Rb 74), RB71, AGM-65D, the generic Meteor (eu_meteor into mbda_meteor) and the French Meteor (fr_meteor_lqs into fr_meteor). README A12 explains it.
- Left open from that fold-in:
  - AM39 B2 (fr_am-39_b2, French Air Force) stays a separate row (sheet revision 103). Brikan: assume it is Block 2 Mod 0 and prefer the Euromod AM-39 B2M1 and B2M2 stores over it. Open: both rows carry 1992 / 1994 from generic Block 2 sources, so date the Block 2 Mod 1 (fr_am-39_blk2_mod1) from its own record.
  - mbda_meteor_mod: its Date basis calls it the F-35 clipped-fin Meteor, not in service, yet the row carries 2016 / 2018. Confirm what the store is and date it as its own variant.
  - 9M17P FOC: 1973 is the Mi-24D series date; the rule fallback would be IOC + 2 = 1971 unless a sourced FOC exists.

## Working rules
- Sheet edits:
  - Name the cells and wait for a yes before replacing, clearing or deleting.
  - Use the Claude Docs connector (guide topic.sheets).
  - Write via import plus copyCells, then check with formulas.
- US English.
- Use foreign-language sources (Russian, Chinese, Japanese and others).
- Research agents pace web access, 20-30 s between requests.
- If a site blocks bots, ask to use Brikan's browser. Use the Claude app's built-in browser pane; Brikan uses Edge, which has no Claude extension.
- Never bypass Cloudflare checks.
- SIPRI: use only its normal UI forms, not its backend API.
- Duplicates: the Euromod Main Pack store is the primary.
- The French Air Force and French Helicopter Package mods are outdated (Brikan, Dec 12, 2026): preferably don't use their stores, use another mod's store in the exact same variant where one exists, and never make theirs the primary. README A13 records this.

## Files
- Research workspace archive: `_mod_dev/ALM2/research/weapons/dates/wdates_sipri_1212.tar.gz`
  - compile.py and RULES.md.
  - The SIPRI register CSV (all countries, 1950-2025).
  - sweep/ and split/ classification outputs.
- Checkpoint: `_mod_dev/Aircraft Loadout Editor/CHECKPOINT.md`
