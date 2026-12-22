"""Applies Brikan's 2026-12-11 sonobuoy decisions to research/buoys/buoy_research.json.

python3 patch_research.py <in.json> <out.json>
- catalog: ALM store metadata from store_plan.py (alm_copy, family, order, replaces; game_store moves to the ALM store
  where the old one is a store the copy replaces, or none), renames, the SSQ-2 / SSQ-2B split, SSQ-61 removed.
- airframes: the per-aircraft decisions (Family audit column K of the research sheet).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from store_plan import STORES  # noqa: E402

B = "Brikan 2026-12-11"
NATION = {"HQS": "Japan", "RGB": "USSR", "SKF": "China", "KAN": "South Korea"}
UKF = ("SSQ-904", "SSQ-906", "SSQ-926", "SSQ-955", "SSQ-963")
ROWS_ONLY = {  # Brikan 2026-12-11: key -> (Family audit designation, parent row, decision)
    "SSQ-906H": ("SSQ-906H", "SSQ-906G", "no store until a source ties it to an aircraft and a year"),
    "HQS-31B": ("HQS-31B", "HQS-31", "no store, since no source ties it to an aircraft"),
    "HQS-31C": ("HQS-31C", "HQS-31", "no store, since no source ties it to an aircraft"),
    "RGB-48M": ("RGB-48M", "RGB-48", "no store or aircraft in the game; M marks a modernization variant"),
    "SSQ-937A": ("SSQ-937A", "SSQ-937", "bathythermograph; the game has no BT buoy"),
    "SSQ-937B": ("SSQ-937B", "SSQ-937", "bathythermograph; the game has no BT buoy"),
    "SSQ-937C": ("SSQ-937C", "SSQ-937", "bathythermograph; the game has no BT buoy"),
    "RGB-16-1": ("RGB-16-1", "RGB-16", "no RGB-16 store or aircraft in the game"),
    "RGB-16-2": ("RGB-16-2", "RGB-16", "no RGB-16 store or aircraft in the game"),
    "RGB-16M": ("RGB-16M", "RGB-16", "no RGB-16 store or aircraft in the game; M marks a modernization variant"),
    "SSQ-50B": ("SSQ-50B", "SSQ-50", "no store"),
    "SSQ-125 Modified High Duty Cycle": ("SSQ-125 Modified High Duty Cycle", "SSQ-125",
                                         "row only until a source ties it to an aircraft"),
    "SSQ-15A": ("SSQ-15A", "SSQ-15", "no SSQ-15 store or aircraft in the game"),
    "SSQ-36 (2,000-ft model)": ("SSQ-36 (2,000-ft model)", "SSQ-36", "bathythermograph; the game has no BT buoy"),
    "SSQ-53C": ("SSQ-53C", "SSQ-53B", "no store"),
    "SSQ-1A": ("SSQ-1A", "SSQ-1", "before 1957; no aircraft in the game carries buoys that early"),
    "CRT-1B": ("CRT-1B", "CRT-1", "WWII era; no aircraft in the game"),
    "SSQ-2A": ("SSQ-2A", "SSQ-2", "no store; before 1957"),
    "SSQ-57M": ("SSQ-57M", "SSQ-57", "no store or aircraft in the game"),
    "SSQ-57 (SP)": ("SSQ-57 (SP)", "SSQ-57", "row only until a source ties it to an aircraft"),
}


def load_audit():
    """Family audit variants (designation without AN/, upper case -> record), from ../audit/audit_variants.json."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audit", "audit_variants.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def nation_of(e):
    f = e["fam"]
    if f.split("-")[0] in NATION:
        return NATION[f.split("-")[0]]
    if f in UKF or e["key"] == "G-ALFEA":
        return "UK"
    return {"SSQ-530": "Canada", "SSQ-801": "Australia"}.get(f, "US")


def link(key, des, frm, basis, source, why, quote=None, translation=None):
    d = {"designation": des, "key": key, "basis": basis, "from": frm, "program": why, "source": source,
         "status": "user_ai"}
    if quote:
        d["quote"] = quote
    if translation:
        d["translation"] = translation
    return d


def main(src, dst):
    raw = open(src, encoding="utf-8").read()
    r = json.loads(raw)
    cat, af = r["catalog"], r["airframes"]
    old_keys = set(cat)
    log = []
    # ---- catalog ----
    if "SSQ-2" in cat and "SSQ-2B" not in cat:
        c = cat["SSQ-2"]
        cat["SSQ-2B"] = {"designation": "AN/SSQ-2B", "nation": "US", "kind": c.get("kind"), "size": c.get("size"),
                         "service_year": None, "year_basis": None, "foc_year": 1956,
                         "notes": "First mass-produced SSQ-2 model. First produced in quantity 1956 (jproc, current page): "
                                  "a full-operation (FOC) date; its introduction date was not found (%s)." % B,
                         "sources": [{"url": "http://jproc.ca/rrp/rrp3/argus_equipment_details.html",
                                      "quote": "The SSQ-2B was first produced in quantity in 1956.", "language": "en"}],
                         "status": "sourced", "operators": c.get("operators") or []}
        c["game_store_before"], c["game_store"] = c.get("game_store"), None
        c["notes"] = (c.get("notes") or "") + " Split %s: this row is the unlettered first model (no store; no aircraft " \
                                                "in the game drops buoys before 1957); the store alm_ssq-2 is the SSQ-2B." % B
        c.setdefault("decisions", []).append("Split %s: this row is the unlettered first model (no store; no aircraft in "
                                             "the game drops buoys before 1957); the store alm_ssq-2 is the SSQ-2B (own row)." % B)
        log.append("catalog SSQ-2 split: SSQ-2B gets alm_ssq-2")
    renames = {"SSQ-23": "AN/SSQ-23A", "SSQ-47": "AN/SSQ-47A", "SSQ-50": "AN/SSQ-50A", "HQS-6": "HQS-6A",
               "SSQ-536": "AN/SSQ-536G", "SSQ-954": "SSQ-954D"}
    why = {"SSQ-23": "the SSQ-23 and 23A are one buoy (stock records list both under one NSN; family rule)",
           "SSQ-47": "the SSQ-47 and 47A are one buoy (family rule)",
           "SSQ-50": "the SSQ-50 and 50A are one buoy (family rule; the store's 1-h life is the 50A's)",
           "HQS-6": "Brikan's call; note: the Kanoya museum placard and the buoy's stencil read plain 'HQS-6'",
           "SSQ-536": "every maker's source uses 536G (G = case type)",
           "SSQ-954": "the only variant known (Military Periscope)"}
    for k, d in renames.items():
        c = cat.get(k)
        if c and c.get("designation") != d:
            c["designation_before"], c["designation"] = c.get("designation"), d
            c["notes"] = (c.get("notes") or "") + " Renamed to %s (%s: %s)." % (d, B, why[k])
            c.setdefault("decisions", []).append("Renamed from %s to %s (%s: %s)." % (c["designation_before"], d, B, why[k]))
            log.append("catalog %s -> %s" % (k, d))
    if "SSQ-61" in cat:
        r.setdefault("removed", {})["SSQ-61"] = {"entry": cat.pop("SSQ-61"),
                                                 "why": "%s: AN/SSQ-61 is a US Navy shipboard XBT set, not an "
                                                        "air-dropped buoy; row removed" % B}
        log.append("catalog SSQ-61 removed")
    for e in STORES:
        k = e["key"]
        c = cat.get(k)
        if c is None:
            c = cat[k] = {"designation": e["name"], "nation": nation_of(e), "kind": None,
                          "service_year": e.get("ioc") or None, "year_basis": "ALM store plan (%s)" % B,
                          "status": {"lead": "ai_lead", "test": "sourced"}.get(e["status"], "sourced"),
                          "notes": e.get("ioc_note") or "", "sources": [], "operators": []}
            sib = [x for x in STORES if x["fam"] == e["fam"] and x["key"] in cat and cat[x["key"]].get("kind")]
            if sib:
                c["kind"] = cat[sib[0]["key"]]["kind"]
            log.append("catalog %s added" % k)
        gs = (c.get("game_store") or "").lower()
        if not gs or gs == e["id"] or gs in [x.lower() for x in e.get("replaces") or []]:
            if gs and gs != e["id"]:
                c["stock_store"] = gs
            c["game_store"] = e["id"]
        elif not c.get("alm_store"):
            c["alm_store"] = e["id"]
        c["alm_copy"], c["family"], c["order"] = e["id"], e["fam"], e["ord"]
        if e.get("replaces"):
            c["replaces"] = list(e["replaces"])
        if e.get("ioc") and not c.get("service_year") and e["status"] != "unsourced":
            c["service_year"] = e["ioc"]
            c["year_basis"] = c.get("year_basis") or e.get("ioc_note")
    # operators recorded on a family's unlettered first model describe the family: move each to the variant in use in
    # its first year (so a nation that bought the SSQ-62 line in 1996 gets the SSQ-62C, not the 1980 original)
    by_fam = {}
    for e in STORES:
        by_fam.setdefault(e["fam"], []).append(e)
    for f, es in by_fam.items():
        es = sorted(es, key=lambda e: e["ord"])
        first = es[0]["key"]
        if len(es) < 2 or first not in cat:
            continue
        yr = {e["key"]: (e.get("ioc") or e.get("foc") or 0) for e in es}
        keep = []
        for op in cat[first].get("operators") or []:
            y = int(op.get("from") or 0)
            cands = [e["key"] for e in es if yr[e["key"]] and yr[e["key"]] <= y and e["key"] not in ("SSQ-41N",)
                     and e["key"] not in ("SSQ-101C", "SSQ-125B", "G-ALFEA")]
            tgt = cands[-1] if cands else first
            if tgt == first:
                keep.append(op)
                continue
            op = dict(op, moved_from=first, moved_why="%s: an operator of the family name, given the variant in use in its "
                                                       "first year" % B)
            cat[tgt].setdefault("operators", [])
            if not any(o.get("nation") == op.get("nation") and o.get("from") == op.get("from") for o in cat[tgt]["operators"]):
                cat[tgt]["operators"].append(op)
            log.append("operator %s (%s) moved %s -> %s" % (op.get("nation"), y, first, tgt))
        cat[first]["operators"] = keep
    for k in ("SSQ-101C", "SSQ-125B", "G-ALFEA"):              # Brikan: only the aircraft named (RAAF P-8A; Merlins)
        if k in cat:
            cat[k]["linked_only"] = True
    if "SSQ-41N" in cat:                                         # a measuring buoy: never the stand-in for the family
        cat["SSQ-41N"]["special"] = True
    # ---- airframes ----
    def rm(ac, key, why_):
        a = af[ac]
        keep, gone = [], []
        for b in a.get("buoys") or []:
            (gone if b.get("key") == key else keep).append(b)
        a["buoys"] = keep
        for b in gone:
            b["removed_why"] = why_
            a.setdefault("removed_links", []).append(b)
        if gone:
            log.append("%s: removed %s link(s) %s" % (ac, key, [b.get("from") for b in gone]))

    def add(ac, l):
        a = af[ac]
        if not any(b.get("key") == l["key"] and b.get("from") == l["from"] for b in a.get("buoys") or []):
            a.setdefault("buoys", []).append(l)
            log.append("%s: link %s from %s" % (ac, l["key"], l["from"]))

    def ruled(ac, keys, why_, source):
        a = af[ac]
        ro = {"buoys": keys, "why": why_, "source": source, "status": "user_ai"}
        if ro not in (a.get("ruled_out") or []):
            a.setdefault("ruled_out", []).append(ro)
            log.append("%s: ruled out %s" % (ac, keys))

    def own(ac, oe):
        a = af[ac]
        if oe not in (a.get("own_equivalents") or []):
            a.setdefault("own_equivalents", []).append(oe)
            log.append("%s: own equivalent %s" % (ac, oe["buoys"]))

    for ac, a in af.items():                                    # SSQ-2 links are the SSQ-2B (aircraft from 1957 on)
        for b in a.get("buoys") or []:
            if b.get("key") == "SSQ-2":
                b["key_before"], b["key"], b["designation"] = "SSQ-2", "SSQ-2B", "AN/SSQ-2B"
                log.append("%s: SSQ-2 link -> SSQ-2B" % ac)
            if b.get("key") == "SSQ-61":
                b["status_before"], b["status"] = b.get("status"), "removed"
    mp530 = "https://www.militaryperiscope.com/weapons/sensorselectronics/sonobuoys/anssq-530/overview"
    w530 = "%s: the SSQ-530 left Canadian service in 1992, replaced by the SSQ-53D(2) (Military Periscope)" % B
    for ac in ("rcaf_cp-140_early", "rcaf_cp-140_late", "rcaf_ch-124", "rcaf_ch-124a"):
        rm(ac, "SSQ-530", w530 + "; the 2004/2014 photo shows a Canadian SSQ-53D(3)")
    add("rcaf_cp-140_early", link("SSQ-530", "AN/SSQ-530", 1980, "certified",
                                  B + " (lead year: CP-140 service entry); " + mp530, "Canadian DIFAR until 1992"))
    own("rcaf_cp-140_early", {"buoys": {"SSQ-530": "SSQ-53D"}, "hand_over": True, "from": 1992, "why": w530,
                              "source": mp530, "status": "user_ai"})
    for ac in ("rcaf_ch-124", "rcaf_ch-124a"):
        add(ac, link("SSQ-53D", "AN/SSQ-53D", 1992, "modernization", B + ": from 1992 the CH-124s get the SSQ-53D "
                     "(Canada's 53D(2)); AN/UYS-503 acoustic processor (DND D4-7-5-2015)", "Canadian DIFAR via UYS-503"))
    u906 = "https://www.ultra-hyperspike.com/media/2733/anssq-906g-lofar-datasheet_final.pdf"
    for ac in ("rn_sea_king_has6", "rn_sea_lynx_has3", "rn_sea_lynx_mk8", "rn_merlin_hm1", "rn_merlin_hm2"):
        ruled(ac, ["SSQ-906"], "%s: hide the unsuffixed SSQ-906 (the G in 906G is the size class, so the 906G is the buoy; "
                               "the Merlin contract lists only the 906G)" % B, u906)
    aw = "https://www.airwar.ru/enc/sea/tu142m.html"
    for ac, keys in (("wp_mi-14", ["RGB-1", "RGB-3"]), ("wp_tu-142m", ["RGB-1", "RGB-3", "RGB-25"]), ("sov_be12", ["RGB-1"])):
        for k in keys:
            rm(ac, k, "%s: no source ties %s to this aircraft" % (B, k) if k != "RGB-25" else
               "%s: the Tu-142M's RGB-25 is the RGB-25K ('RGB-25 (RGB-25K)' in the Korshun-K list)" % B)
        ruled(ac, keys, "%s: no source ties %s to this aircraft (the Be-12 and Mi-14PL used Baku-type buoys; the "
                        "Tu-142's Korshun dropped the bulky RGB-3 and uses the RGB-1A and RGB-25K)" % (B, ", ".join(keys)),
              aw)
    add("wp_tu-142m", link("RGB-1A", "RGB-1A", 1980, "certified", aw, "Korshun-K",
                           "могут применяться буи РГБ-1А, РГБ-2, РГБ-3",
                           "the RGB-1A, RGB-2 and RGB-3 buoys can be used"))
    add("wp_tu-142m", link("RGB-25K", "RGB-25K", 1980, "certified", aw, "Korshun-K (lead)",
                           "РГБ-25(РГБ-25К)", "RGB-25 (RGB-25K)"))
    add("wp_tu-142m", link("RGB-25B", "RGB-25B", 1989, "modernization", aw + " ; http://kit-dn.ru/index.php?product_id=123"
                           "&route=product/product", "RGB-25 modernization ordered Dec 1987, fleet rework 1989 (lead)"))
    add("wp_il-38", link("RGB-1A", "RGB-1A", 1980, "certified", "https://aviadejavu.ru/Site/Arts/Art10200.htm ; "
                         "https://bulat-dragon.livejournal.com/75551.html", "Berkut (later service)",
                         "Il-38 ... with 18 RGB-1A sonobuoys beside it"))
    own("jmsdf_sh-60j", {"buoys": {"SSQ-62C": "HQS-33"}, "from": 1991, "why": "%s: Japan's own DICASS line in place of "
                         "the US SSQ-62 (HQS-33 1985, 33B 1999, 33C 2003, 33D 2009)" % B,
                         "source": "https://aobamil.sakura.ne.jp/mil-dic/H.html", "status": "user_ai"})
    own("jmsdf_sh-60k", {"buoys": {"SSQ-62E": "HQS-33C"}, "from": 2005, "why": "%s: Japan's own DICASS line in place of "
                         "the US SSQ-62 (33C from 2005, then 33D)" % B,
                         "source": "https://aobamil.sakura.ne.jp/mil-dic/H.html", "status": "user_ai"})
    own("jmsdf_hss-2", {"buoys": {"SSQ-41": "HQS-12"}, "hand_over": True, "from": 1983,
                        "why": "%s: the HQS-12 replaced the US SSQ-41 on the HSS-2B from 1983 (sourced replacement)" % B,
                        "source": "https://ameblo.jp/kc45-jp/entry-12754533368.html", "status": "user_ai"})
    rm("usn_s-3a", "SSQ-75", "%s: Forecast International names only the P-3C and S-3B; no source gives the S-3A the "
                             "ERAPS processor" % B)
    av = "https://www.avianews.ch/post/les-p-8a-australiens-au-complet"
    add("raaf_p8", link("SSQ-101C", "AN/SSQ-101C", 2026, "modernization", av, "Increment 3 Block 2 (lead)",
                        "bouées acoustiques AN/SSQ-101C et AN/SSQ-125B", "AN/SSQ-101C and AN/SSQ-125B sonobuoys"))
    add("raaf_p8", link("SSQ-125B", "AN/SSQ-125B", 2026, "modernization", av, "Increment 3 Block 2 (lead)",
                        "bouées acoustiques AN/SSQ-101C et AN/SSQ-125B", "AN/SSQ-101C and AN/SSQ-125B sonobuoys"))
    for ac in ("rn_merlin_hm1", "rn_merlin_hm2"):
        add(ac, link("G-ALFEA", "G-ALFEA", 2022, "tested", "http://bidstats.uk/tenders/2022/W45/786563581",
                     "UK test buys (lead; same Merlins as the SSQ-926)"))
    # ---- master-list rows only (Brikan 2026-12-11): variants with no store and no aircraft link ----
    aud = load_audit()
    nrm = lambda d: re.sub(r"\s+", " ", re.sub(r"^AN/", "", (d or "").strip())).upper()
    for k, (ad, parent, why_) in ROWS_ONLY.items():
        v, pc = aud.get(nrm(ad)), cat.get(parent) or {}
        if k in cat or not v:
            log.append("row-only %s skipped (%s)" % (k, "exists" if k in cat else "no audit record"))
            continue
        cat[k] = {"designation": v["designation"], "nation": pc.get("nation") or v.get("nation"), "kind": pc.get("kind"),
                  "service_year": v.get("service_year"), "year_basis": "Family audit research" if v.get("service_year") else None,
                  "status": {"lead": "ai_lead"}.get(v.get("status"), "sourced"),
                  "notes": ("%s Master-list row only (%s: %s)." % ((v.get("what_differs") or "").strip(), B, why_)).strip(),
                  "sources": list(v.get("sources") or []), "operators": [], "row_only": True, "parent": parent}
        log.append("row-only %s added (parent %s)" % (k, parent))
    # new store entries carry the Family audit's sources and description when the plan gave none
    for e in STORES:
        c = cat.get(e["key"])
        v = aud.get(nrm((c or {}).get("designation") or e["key"]))
        if not c or not v:
            continue
        if not c.get("sources") and v.get("sources"):
            c["sources"] = list(v["sources"])
            log.append("sources %s: %d from the Family audit" % (e["key"], len(v["sources"])))
        wd = (v.get("what_differs") or "").strip()
        if wd and wd not in (c.get("notes") or "") and e["key"] not in old_keys:
            c["notes"] = ("%s %s" % (c.get("notes") or "", wd)).strip()
    if "G-ALFEA" in cat and not cat["G-ALFEA"].get("sources"):
        cat["G-ALFEA"]["sources"] = [{"url": "http://bidstats.uk/tenders/2022/W45/786563581", "language": "en",
                                      "quote": "UK test-buoy purchase, Nov 2022 (Brikan)"}]
    for k in ("SSQ-801", "SSQ-801B", "SSQ-981A", "SSQ-981B", "SSQ-981E"):  # the Barra is a passive directional planar array (the weapon list showed plain 'Passive')
        if k in cat and cat[k].get("kind") in (None, "other"):
            cat[k]["kind_before"], cat[k]["kind"] = cat[k].get("kind"), "passive_directional"
    c = cat.get("SSQ-62B")  # Brikan 2026-12-12: the first delivery dated to a month (Magnavox, April 1982)
    if c and c.get("service_year") == 1981:
        c["service_year_before"], c["service_year"] = 1981, 1982
        c.setdefault("decisions", []).append(
            "Dated 1982, was 1981 (Brikan 2026-12-12): the first delivery dated to a month is Magnavox's, April 1982; "
            "Raytheon's is only 'approximately 1981-82', and the court periods are a party's approximate delivery spans "
            "(Sparton v. US). FOC 1984: the FY1983 and FY1984 buys of 16,000 and 24,100 (FY1983 budget justification).")
        c.setdefault("sources", [])
        for u, q in (("https://archive.org/details/DTIC_ADA114946",
                      "FY 1983 and FY 1984 funds provide for the procurement of 16,000 and 24,100 AN/SSQ-62B (DICASS) sonobuoys"),
                     ("https://storage.courtlistener.com/recap/gov.uscourts.cofc.7712.318.0.pdf",
                      "SSQ-62B ... (Magnavox) ... from approximately April 1982 to October 1993")):
            if not any(x.get("url") == u for x in c["sources"]):
                c["sources"].insert(0, {"url": u, "quote": q, "language": "en"})
    if "SSQ-125B" in cat and not cat["SSQ-125B"].get("kind"):
        cat["SSQ-125B"]["kind"] = (cat.get("SSQ-125") or {}).get("kind")
    r["_doc"] = r.get("_doc", "") + (" %s: ALM's own buoy copies (catalog alm_copy/replaces/family/order) replace the "
                                      "carried stock and Euromod stores; see alm2/buoyres.py _alm_variants." % B
                                      if "_alm_variants" not in r.get("_doc", "") else "")
    out = json.dumps(r, indent=1, ensure_ascii=False)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(out + ("\n" if raw.endswith("\n") else ""))
    print("\n".join(log))
    print("log lines:", len(log))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
