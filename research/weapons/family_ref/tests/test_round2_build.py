"""The phase-B build on the real inputs: PHASE-B.md decisions 2-13, as research/round2 holds them."""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
R2 = ROOT / "research" / "round2"
AAM, ASM, BOMBS, PODS = "Air-to-air missiles", "Air-to-surface missiles", "Bombs", "Pods and racks"
RESULTS = ([R2 / "results" / f"r2_0{n}.tsv" for n in range(1, 6)] + [R2 / "results" / "r2_06_juli.tsv"]
           + [R2 / "phase_b_results.tsv"])
ESTIMATE = ("estimate (owner's choice): midpoint between a 1994 defensa.com article that still describes the AIM-9JULI as "
            "about to replace AIM-9N missiles and an August 1998 BOE spares contract showing it in service; no delivery "
            "record found; defensa.com (2016) dates the CLAEX/BGT conversion of about 800 AIM-9P to the early 1990s, which "
            "conflicts with the 1994 article; FOC = IOC + 2")


@pytest.fixture(scope="module")
def pb(after_fixwave):
    from famref.round2 import build_round2, round2_outputs

    model = build_round2(fw=after_fixwave, results=RESULTS)
    return model, round2_outputs(model)


def block(rows, heading):
    i = next(i for i, p in enumerate(rows) if p.heading and p.designation == heading)
    out = []
    for p in rows[i + 1:]:
        if p.heading:
            break
        out.append(p)
    return out


def m(model, store):
    return next(r for r in model.master if r.store == store)


def test_everything_applies_and_checks(pb):
    model, out = pb
    assert out.problems == []
    assert [o for o, _ in model.corrections] == ["applied"] * len(model.corrections)
    # the r2_03 answers, and r2_06's Spain line (an operators line with no stores: ruling 22 writes it as corrections)
    assert sorted({(Path(f).name, r.get("kind")) for f, r, _w in model.rejected}) == [
        ("r2_03.tsv", "check"), ("r2_06_juli.tsv", "operators")]
    assert [(d["designation"], d["mode"]) for d in model.dropped] == [
        ("Kh-31A1", "drop"), ("Kh-58A", "drop"), ("Litening", "drop"),
        ("Penguin Mk 2 Mod 7 (US designation AGM-119B)", "compare"),
        ("AGM-65A Maverick with Maverick Alternate Warhead (Swedish conversion)", "compare"), ("Kh-29TE", "compare")]
    for d in model.dropped:
        if d["mode"] == "compare":  # the live designer rows keep their IOC and FOC
            assert "IOC" not in d["differences"] and "FOC" not in d["differences"], d


def test_decisions_2_and_16_lau68(pb, after_fixwave):
    model, out = pb
    rows = model.books[PODS].pages["LAU-68"]
    assert [p.designation for p in rows if p.heading] == ["LAU-68", "LAU-68D/A"]
    (us,) = block(rows, "LAU-68D/A")
    assert (us.operator, us.ioc, us.foc, us.designer, us.confidence) == ("USA", 1985, 1987, True, "Medium")  # ruling 20
    assert not us.date_basis.startswith("Dates are")  # the sentence is the master cell's only
    from famref.pages import PENDING

    assert [(p.operator, p.sources == PENDING) for p in block(rows, "LAU-68")] == [("USA", True), ("AUS", False)]  # 18
    r, live = m(model, "usn_lau-68"), next(x for x in after_fixwave.live if x.store == "usn_lau-68")
    assert (r.name, r.ioc, r.foc, r.operators) == (live.name, 1985, 1987, "AUS, USA")  # decision 16: C unchanged, AUS kept
    assert r.date_basis == "Dates are the LAU-68D/A's (the only dated variant). " + us.date_basis
    assert next(g for g in model.books[PODS].glossary if g.family == "LAU-68").designations == "usn_lau-68"
    assert not any(e["kind"] == "writeCells" and e["topLeft"] == f"C{r.row}" and e["sheet"] == PODS
                   for u in out.files["master.json"] for e in u)


def test_decisions_3_4_5(pb):
    model, _ = pb
    pen = block(model.books[ASM].pages["Penguin"], "Penguin Mk 2 Mod 7")
    usa = [p for p in pen if p.operator == "USA"]
    assert [(p.ioc, p.foc, p.confidence, p.local_designation) for p in usa] == [(1991, 1993, "Medium", "AGM-119B")]
    assert usa[0].date_basis.startswith("first delivery 1991 (SIPRI: 64 ordered 1989")
    assert usa[0].sources.startswith("SIPRI Arms Transfers Database (USA from Norway, Penguin-2 Mod-7, AGM-119B) ; ")
    nor = pen[0]  # decision 14: the designer row, designer used: no
    assert (nor.designer, nor.operator, nor.operator_country, nor.ioc, nor.foc, nor.first_test, nor.confidence) == (
        True, "", "Norway", 1991, 1993, None, "Medium")
    assert (nor.date_basis, nor.sources) == (usa[0].date_basis, usa[0].sources)
    r = m(model, "spa_agm-119b")
    assert (r.first_test, r.ioc, r.foc, r.date_basis, r.date_sources) == (None, 1991, 1993, nor.date_basis, nor.sources)
    assert r.notes.endswith(" Designer dates: SIPRI Arms Transfers Database; globalsecurity.org; designation-systems.net.")
    assert "NOR" not in r.operators.split(", ")
    gbu = block(model.books[BOMBS].pages["GBU-49"], "GBU-49")
    assert [(p.operator, p.ioc, p.foc) for p in gbu] == [("USA", 2007, 2009), ("FRA", 2007, 2009), ("SWE", 2010, 2012)]
    r = m(model, "mr_gripen_gbu49")
    assert (r.first_test, r.ioc, r.foc) == (None, 2007, 2009)
    assert r.notes.endswith(" Designer dates: raytheon.mediaroom.com; prnewswire.com; webarchive.nationalarchives.gov.uk; "
                            "strategypage.com; airforce-technology.com; fr.wikipedia.org.")
    esp = [p for p in block(model.books[AAM].pages["Meteor"], "Meteor") if p.operator == "ESP"]
    assert [(p.ioc, p.foc) for p in esp] == [(2014, 2020)] and "Jan 2022" in esp[0].date_basis


def test_decisions_6_7_codes(pb):
    """Decision 6's code rule (ITA out of G, QAT in) and decision 7's AIM-9L/I (dates: ruling 23 and 22 tests)."""
    model, _ = pb
    er = block(model.books[ASM].pages["Marte"], "MBDA Marte ER")
    assert er[0].operator == "" and m(model, "it_marte_mk2").operators == "QAT"
    l_i = block(model.books[AAM].pages["AIM-9"], "AIM-9L/I")[0]
    assert "DEU" in m(model, "ger_aim-9l-i").operators.split(", ") and m(model, "ger_aim-9l-i").ioc == 1989
    assert "Rivista" not in l_i.sources + l_i.date_basis and "1997 per an Italian forum" in l_i.date_basis
    assert "PHASE-B" not in l_i.date_basis + er[0].date_basis
    assert {(r["store"], r["code"]) for r in model.removed_codes} == {("it_marte_mk2", "ITA"), ("lgt_rocket_pack", "GBR")}
    from famref.fixwave import early_operator_rows

    assert not any(e["sheet"] in ("Penguin", "CLDP", "GBU-49", "LAU-68", "Marte") for e in early_operator_rows(model.books))


def test_decisions_8_9_10(pb):
    model, _ = pb
    for store in ("spa_litening", "mr_gripen_litening", "usaf_aaq-28_litening, usn_aaq-28_litening"):
        assert m(model, store).ioc == 1994 and "ISR" in m(model, store).operators
    assert "KOR" in (m(model, "bel_hmp-250").operators or "")
    pak = [p for p in block(model.books[BOMBS].pages["LS-6"], "LS-6/500") if p.operator == "PAK"]
    assert [(p.ioc, p.confidence) for p in pak] == [(2010, "High")] and "for JF-17" in pak[0].sources


def test_decision_15_rechecks_take_their_confidence_basis_and_sources(pb, after_fixwave):
    model, _ = pb
    rb = block(model.books[ASM].pages["AGM-65"], "RB 75T")[0]
    kh = block(model.books[ASM].pages["Kh-29"], "Kh-29TE")[0]
    assert (rb.confidence, rb.ioc, rb.foc) == ("High", 1989, 1991) and rb.sources.startswith("https://robotmuseum.se")
    assert (kh.confidence, kh.ioc, kh.foc) == ("Low", 1997, 1999) and kh.sources.startswith("https://bigenc.ru")
    assert m(model, "mr_viggen_rb75t").date_sources == rb.sources and m(model, "mr_viggen_rb75t").date_basis == rb.date_basis
    k = m(model, "plaaf_kh-29te")
    assert (k.ioc, k.foc, k.date_sources) == (1997, 1999, kh.sources)
    assert k.notes.endswith(" Designer dates: bigenc.ru; ru.wikipedia.org; nvo.ng.ru.")


def test_decisions_12_13(pb):
    from famref.fixwave import early_operator_rows

    model, _ = pb
    it = [p for p in block(model.books[PODS].pages["CLDP"], "CLDP") if p.operator == "ITA"]
    assert [(p.ioc, p.foc, p.confidence) for p in it] == [(1997, 1998, "High")]
    assert not any(e["sheet"] == "CLDP" for e in early_operator_rows(model.books))
    assert m(model, "lgt_rocket_pack").operators is None
    gl = next(g for g in model.books[PODS].glossary if g.family == "2 in rocket pack")
    assert (gl.designer, gl.operators) == ("United Kingdom", "")


def test_summary_lists_each_decision(pb):
    from famref.round2_summary import summary_markdown

    model, out = pb
    md = summary_markdown(model, out)
    for n in range(1, 27):
        assert f"### Decision {n}:" in md
    eight = md[md.index("### Decision 8:"):md.index("### Decision 9:")]
    assert "Pods and racks row 28 (mr_gripen_litening)" in eight and "Pods and racks row 29 (spa_litening)" in eight
    assert "AAM-N-6 Sparrow III" in md and "column D" in md  # M1: local designations of designer lines
    assert "Penguin" in md[md.index("## Left as live"):]  # M6
    assert "| `03.json` | workbook 03 Bombs | 20 |" in md


def test_ruling_22_aim9juli_estimate(pb, after_fixwave):
    from famref.pages import PENDING

    model, out = pb
    rows = block(model.books[AAM].pages["AIM-9"], "AIM-9JULI")
    des = rows[0]
    assert (des.designer, des.operator, des.operator_country, des.ioc, des.foc, des.first_test, des.confidence) == (
        True, "", "Germany", 1996, 1998, None, "Low")
    assert des.date_basis == ESTIMATE + "; designer used: no" and des.sources != PENDING
    assert des.sources.startswith("https://www.boe.es/") and des.sources.count("https://") == 5
    r = m(model, "spa_aim-9juli")
    assert (r.country, r.first_test, r.ioc, r.foc, r.date_sources, r.date_basis) == (
        "Germany", None, 1996, 1998, des.sources, des.date_basis)
    assert r.notes.endswith(" Designer dates: boe.es; defensa.com; desarrolloydefensa.blogspot.com; "
                            "forecastinternational.com.") and "research pending" not in r.notes
    assert r.operators == "ESP"  # no DEU
    es = next(p for p in rows if p.from_row)
    assert (es.operator, es.operator_country, es.ioc, es.foc, es.confidence, es.local_designation) == (
        "ESP", "Spain", 1996, 1998, "Low", "AIM-9JULI")  # ruling 25: the coded row 89 merged into it
    assert es.date_basis == ("Spanish Air Force (Ejército del Aire): EF-18/F/A-18A (Ala 46), Mirage F1, F-5; " + ESTIMATE
                             + "; the earlier 'FOC 1992' had no source")
    assert es.sources.count("https://") == 7 and "larazon.es" in es.sources and "greatbustardsflight" in es.sources
    assert [p.operator_country for p in rows] == ["Germany", "Spain"]
    assert "ESP" in next(g for g in model.books[AAM].glossary if g.family == "AIM-9").operators.split(", ")


def test_ruling_23_marte_er_from_the_nh90_record(pb):
    model, _ = pb
    basis = ("first aircraft-launched delivery 2023 (SIPRI: 55 Marte-ER for NH-90 NFH, ordered 2018, delivered 2023–2025; "
             "in Qatar Emiri Air Force service by April 2024); the 2022 deliveries (SIPRI: 40 for coastal-defense systems, "
             "ordered 2016) were ground-launched and do not count; FOC 2025 = NH-90 batch fully delivered")
    er = block(model.books[ASM].pages["Marte"], "MBDA Marte ER")
    ita, qat = er[0], next(p for p in er if p.operator == "QAT")
    assert (qat.ioc, qat.foc, qat.confidence, qat.date_basis) == (2023, 2025, "High", basis)
    assert qat.sources.startswith("SIPRI Arms Transfers Database (Qatar from Italy, Marte-ER for NH-90 NFH) ; https://")
    assert (ita.operator, ita.ioc, ita.foc, ita.first_test, ita.date_basis, ita.sources) == (
        "", 2023, 2025, 2018, basis, qat.sources)
    r = m(model, "it_marte_mk2")
    assert (r.first_test, r.ioc, r.foc, r.date_basis, r.date_sources, r.operators) == (2018, 2023, 2025, basis, qat.sources, "QAT")


def test_queue_next_is_the_model_s(pb):
    """research/queue_next.tsv: the plain LAU-68 pending row, the M1 column D candidates and
    Penguin's first test 1990, with rows as they stand after round 2."""
    import csv

    from famref.round2 import next_queue, NEXT_QUEUE_COLUMNS

    model, _ = pb
    with open(ROOT / "research" / "round2" / "queue_next.tsv", encoding="utf-8", newline="") as f:
        lines = list(csv.DictReader(f, delimiter="\t"))
    assert lines == [{c: str(q[c]) for c in NEXT_QUEUE_COLUMNS} for q in next_queue(model)]
    kinds = [q["kind"] for q in lines]
    assert kinds.count("designer_dates") == 3 and kinds.count("local_designation") == 12 and kinds.count("check") == 2
    held = [(q["sheet"], q["designation"], q["page_row"]) for q in lines if q["kind"] == "designer_dates"]
    assert held[0] == ("LAU-68", "LAU-68", "3")
    assert {h[1] for h in held[1:]} == {"Kh-31A1", "Kh-58A"}  # the held SIPRI labels


RULING_26 = {  # the final Date basis texts, exactly as ruled
    "usn_aim-9b": (
        "service entry 1956 (USAF fact sheet: the AIM-9B entered the Air Force inventory in 1956; US Navy fact file: "
        "entered operational use in 1956; F-16.net: IOC 1956; a Secret Projects variant list, seen only in search-engine "
        "copies of the thread's page 1, not on the live page: IOC 1956); FOC = IOC + 2; US-built, US service; confidence "
        "medium; conflicts: Aerospace Weapon System Acquisition Milestones: A Data Base (1987, DTIC; also scanned in a "
        "spoiler in post #3 of the Secret Projects thread) says limited production was authorized Jan 1954, the AIM-9A "
        "prototypes went to fleet evaluation in Jan 1956, AIM-9B production was authorized Sept 1956 and Navy fleet "
        "deliveries began 1957; game says 1955"),
    "usn_aim-9l": (
        "first delivery 1977; FOC = IOC + 2; USN/USAF joint; Aerospace Weapon System Acquisition Milestones: A Data Base "
        "(1987, DTIC; also scanned in a spoiler in post #3 of the Secret Projects thread): engineering development began "
        "June 1971, first prototype flight July 1972, first missile firing Aug 1972, first preproduction model delivered "
        "May 1973, low-rate production authorized Jan 1976, first production contract Apr 1976, full production "
        "authorized Apr 1978, production complete 1981; confidence medium; conflicts: designation-systems gave 1971 as "
        "the first test, the year development began; it also says production started 1978; AF sheet: deliveries began "
        "1976/1977."),
    "usn_aim-9m": (
        "first delivery 1983; FOC = IOC + 2; USN/USAF; F-16.net repeats the USAF fact sheet's 1983 deliveries; Aerospace "
        "Weapon System Acquisition Milestones: A Data Base (1987, DTIC; also scanned in a spoiler in post #3 of the "
        "Secret Projects thread): AIM-9L improvement program and AIM-9M full-scale development began Feb 1976 (another "
        "entry has the program entering full-scale development Nov 1977), first prototype flight Feb 1978, designated "
        "AIM-9M Mar 1978, development completed Feb 1981, production authorized May 1981; confidence medium; conflicts: "
        "designation-systems says production began 1982."),
}
MIRRORS = {"usn_aim-9b": "swe_rb24", "usn_aim-9l": "swe_rb24l, mr_viggen_rb74, mr_gripen_rb74"}  # RB24, RB 74


def test_ruling_26_aim9_basis(pb, after_fixwave):
    """Ruling 26 (replaces ruling 24's text): the ruled Date basis on master AAM rows 36, 42 and 43, the mirrored
    RB24 and RB 74 rows (51, 53) and the USA designer rows; Date sources and dates stay live; the milestone page
    stays in the repo as the record."""
    model, out = pb
    assert (R2 / "sources" / "dod-1987-milestones-aim9.jpg").exists()
    live = {r.store: r for r in after_fixwave.live if r.store}
    live_rows = dict(model.stages)["live"].books[AAM].pages["AIM-9"]
    rows = model.books[AAM].pages["AIM-9"]
    for store, heading in (("usn_aim-9b", "AIM-9B"), ("usn_aim-9l", "AIM-9L"), ("usn_aim-9m", "AIM-9M")):
        old = next(p for p in block(live_rows, heading) if p.from_row and p.operator == "USA")
        assert old.date_basis == live[store].date_basis  # live: the page row's basis has no parts of its own
        for s in (store, MIRRORS.get(store)):
            if s:
                r, o = m(model, s), live[s]
                assert r.date_basis == RULING_26[store], s
                assert (r.first_test, r.ioc, r.foc, r.date_sources) == (o.first_test, o.ioc, o.foc, o.date_sources), s
        page = next(p for p in block(rows, heading) if p.from_row and p.operator == "USA")
        assert (page.designer, page.date_basis, page.sources) == (True, RULING_26[store], old.sources)
        assert (page.first_test, page.ioc, page.foc) == (old.first_test, old.ioc, old.foc)
