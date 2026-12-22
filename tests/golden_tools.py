"""Golden data for eleven reference aircraft, read from the installed game and enabled mods.

    python3 -m tests.golden_tools        # rewrite tests/golden.json from the current game data (review the diff!)
"""
import json
import os

REFERENCE = ["pla_q-5", "usn_f-14a", "usn_fa-18a", "usn_a-6e", "usn_p-3c", "usn_s-3a", "wp_mig-23mla", "usn_sh-60b",
             "plaaf_j-10a", "fr_ec_725", "exp_rafale_m"]          # the last three are Workshop aircraft
GOLDEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden.json")


def digest(sheet):
    """The parts of a sheet that depend only on stock data (not on the geometry check)."""
    return {
        "layer": sheet["layer"],
        "unused_game_stations": sheet["unused_game_stations"],
        "stations": [{"id": s["id"], "name": s["name"], "side": s["side"], "pair": s["pair"], "bay": s["bay"],
                      "kind": s["kind"], "role": s["role"], "capacity": s["capacity"],
                      "members": ["%d.%d" % (m["system"], m["station"]) for m in s["members"]],
                      "options": [[o["id"], o["count"], o["year"], o["until"],
                                   [[v["from"], v["store"], v["mass_kg"], v["store_year"], v["icon"]] for v in o["variants"]]]
                                  for o in s["options"]]} for s in sheet["stations"]],
        "presets": [[p["name"], p["nation"], p["date"], len(p["picks"])] for p in sheet["presets"]],
        "parts": [[p["name"], p["mode"], p["default"],
                   [[c["station"], c["option"], c["group"]] for c in p["shown_when"]],
                   [[c["station"], c["option"], c["group"]] for c in p["hidden_when"]]] for p in sheet["parts"]],
        "families": [[s["id"], [[f["family"], f["stepper"], f["cap"], f["versions"], f["options"]] for f in s["families"]]]
                     for s in sheet["stations"]],
        "option_racks": [[o["id"], o["family"], o["family_count"], o["rack"]] for s in sheet["stations"] for o in s["options"][1:]],
        "stations_hash": sheet["stations_hash"],
        "notes": sorted({n["kind"] for n in sheet["notes"] if not n["kind"].startswith(("counts_", "strip_", "contacts_", "bays_"))}),
    }


def current():
    from alm2 import build, layers, scan
    from alm2.dates import Dates
    from alm2.icons import Icons
    lay = layers.open_layers()
    stores, out = {}, {}

    def need(name):
        low = name.lower()
        if low not in stores:
            stores[low] = scan.scan_store(lay, low)
            if stores[low] and stores[low]["round"]:
                need(stores[low]["round"])

    recs = []
    for name in REFERENCE:
        ac = scan.scan_aircraft(lay, name)
        if ac is None:
            continue
        for lo in ac["loadouts"]:
            for e in lo["systems"]:
                for st in e["stations"]:
                    for _, a in st["alternatives"]:
                        if a:
                            need(a)
        recs.append(ac)
    # 2.0.3: ALM's own stores (ALM2/additions, a layer of their own) stand in for stock buoys (buoyres: ALM variants); the full build
    # has them in its scan, so the reference sheets get them too (without them a stock buoy reads 'ALM store ... is not available')
    from alm2 import config
    add = os.path.join(config.ADDITIONS, "ammunition")
    for f in sorted(os.listdir(add)) if os.path.isdir(add) else []:
        if f.lower().endswith(".ini"):
            need(f[:-4])
    dates, icons = Dates(stores=stores), Icons(stores)
    for ac in recs:
        out[ac["name"]] = digest(build.build_sheet(json.loads(json.dumps(ac)), stores, dates, icons))
    return out


if __name__ == "__main__":
    data = current()
    with open(GOLDEN, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote", GOLDEN, sorted(data))
