"""Relabel command-guided missiles in 'Ship and ground weapon master list.xlsx' (from the ALM chat, Dec 12, 2026).

Brikan approved this for both lists. Missiles whose game file sets GuidanceType=0 with MidCourseCorrection=1 or 2 were
shown as 'Unguided / none' because the list builder read only GuidanceType. This script sets Guidance to 'Radio command'
(MidCourseCorrection=1) or 'Wire guided' (MidCourseCorrection=2) on rows that still say 'Unguided / none', appends a
note to 'Sources / notes', re-sorts each changed tab (country, guidance, introduced, name; stable), adds a README line,
and checks that only Guidance and notes changed.  Usage: python3 apply_guidance_relabel.py <xlsx> (saves in place)."""
import sys
from copy import copy
from openpyxl import load_workbook
MCC1 = set("eu_seawolf_gws26 fr_crotale_vt1 fr_roland_2 it_seakiller_2 ita_cal_76mm_dart leo_cal_127mm_vulcano mr_viggen_rb05a "
           "raf_rapier ran_ikara rn_seacat rn_seacat_mk2 rn_seaslug_mk2 rn_seawolf usa_mim-14 usn_agm-12b usn_rgm-109e usn_rim-8 "
           "wp_as-7 wp_kh-66 wp_sa-2 wp_sa-3 wp_sa-4 wp_sa-8 wp_sa-n-1 wp_sa-n-11 wp_sa-n-1c wp_sa-n-1d wp_sa-n-22 wp_sa-n-3 "
           "wp_sa-n-3b wp_sa-n-4 wp_sa-n-4c wp_sa-n-9 wp_ss-n-14a".split())
MCC2 = set("gre_as11 gre_as12 sov_mi24d_9m17p sov_mi8tv_9m17p usa_bgm-71a usa_bgm-71c usa_bgm-71d usn_ugm-109e wp_at-6".split())
R = ("Guidance: radio command. The game file sets GuidanceType=0 with MidCourseCorrection=1 (radio command); the list "
     "builder read only GuidanceType and had shown Unguided / none.")
W = ("Guidance: wire guided. The game file sets GuidanceType=0 with MidCourseCorrection=2 (wire guided); the list builder "
     "read only GuidanceType and had shown Unguided / none.")
ODD = {
    "usn_rgm-109e": "The real Tomahawk Block IV flies a preprogrammed waypoint route (INS, TERCOM, DSMAC, GPS, with a satellite data link) and is not command guided. Sea Power cannot program missile waypoints yet, so the radio command setting is most likely a deliberate stand-in (Brikan, Dec 12, 2026).",
    "usn_ugm-109e": "The real Tomahawk Block IV flies a preprogrammed waypoint route (INS, TERCOM, DSMAC, GPS, with a satellite data link) and is not wire guided. Sea Power cannot program missile waypoints yet, so the wire setting is most likely a deliberate stand-in (Brikan, Dec 12, 2026).",
    "leo_cal_127mm_vulcano": "The real Vulcano round steers to its target by GPS / INS (with a semi-active laser seeker on one version) and is not command guided. Sea Power has no programmed course guidance yet, so the radio command setting is most likely a deliberate stand-in (Brikan, Dec 12, 2026).",
}


def key(v):
    return (v[0] or "", v[1] or "", v[2] if isinstance(v[2], (int, float)) else 9999, str(v[3] or ""))


def main(path):
    wb = load_workbook(path)
    before = {ws.title: [tuple(c.value for c in r) for r in ws.iter_rows(min_row=2)] for ws in wb.worksheets}
    changed = {}
    for ws in wb.worksheets:
        hdr = [c.value for c in ws[1]]
        if "Store" not in hdr or "Guidance" not in hdr:
            continue
        iB, iH, iO = hdr.index("Guidance"), hdr.index("Store"), hdr.index("Sources / notes")
        rows = [[c.value for c in r] for r in ws.iter_rows(min_row=2, max_row=ws.max_row)]
        n = 0
        for v in rows:
            stores = {s.strip().lower() for s in str(v[iH] or "").split(",")}
            if v[iB] != "Unguided / none" or not (stores & (MCC1 | MCC2)):
                continue
            wire = bool(stores & MCC2)
            v[iB] = "Wire guided" if wire else "Radio command"
            note = W if wire else R
            odd = next((ODD[s] for s in stores if s in ODD), None)
            if odd:
                note += " " + odd
            v[iO] = (str(v[iO]).rstrip() + " " + note) if v[iO] else note
            n += 1
        if not n:
            continue
        rows.sort(key=key)
        for r_i, v in enumerate(rows, start=2):
            for c_i, val in enumerate(v, start=1):
                ws.cell(row=r_i, column=c_i).value = val
        changed[ws.title] = n
        after = [tuple(c.value for c in r) for r in ws.iter_rows(min_row=2)]
        old = {}
        for r in before[ws.title]:
            old.setdefault(str(r[iH]), []).append(r)
        assert len(after) == len(before[ws.title]), ws.title
        for r in after:
            assert any(all(r[i] == o[i] for i in range(len(r)) if i not in (iB, iO)) for o in old.get(str(r[iH]), [])), (ws.title, r[iH])
    if changed and "README" in wb.sheetnames:
        rd = wb["README"]
        rd.cell(row=rd.max_row + 1, column=1).value = (
            "Guidance (Dec 12, 2026): missiles whose game files set GuidanceType=0 with MidCourseCorrection=1 or 2 are shown as "
            "Radio command or Wire guided; the first version had shown them as Unguided / none.")
        src = rd.cell(row=rd.max_row - 1, column=1)
        rd.cell(row=rd.max_row, column=1).font = copy(src.font)
        rd.cell(row=rd.max_row, column=1).alignment = copy(src.alignment)
    wb.save(path)
    print("relabeled:", changed or "nothing (already done?)")


if __name__ == "__main__":
    main(sys.argv[1])
