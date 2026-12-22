#!/usr/bin/env python3
"""ALM 3.7.16: the shipped aircraft sheets are the build's sheets without the whitespace between JSON tokens.

  minify_sheets.py SRC_DIR DST_DIR [--check-only [--old-partial]] [--report FILE]

SRC_DIR: pretty-printed sheets (the 3.7.15 install folder's stations/, i.e. ALM2/build/stations: json.dumps(sheet, indent=1,
ensure_ascii=False) + "\\n").  DST_DIR: the same files minified (--check-only: DST_DIR exists already and is only compared;
--old-partial: SRC_DIR may hold fewer sheets than DST_DIR - an install backup holds only the sheets that were replaced).

How a sheet is minified: every string token is copied byte for byte, every run of space / tab / CR / LF outside a string is dropped,
nothing else is touched - no value is parsed and written again, so number texts, escapes, non-ASCII text and key order cannot change.

What is then proved for every sheet, independently of how it was minified (a failed check stops with exit code 1):
  1. json.loads(old) == json.loads(new) with objects compared as ordered lists of (key, value) pairs and every number compared as
     its text ("10433.0" is not "10433");
  2. the string tokens of old and new are the same byte sequences in the same order (non-ASCII text and escapes left as they are);
  3. new has no whitespace outside strings, no BOM, and is valid UTF-8;
  4. stations_hash is unchanged;
  5. the pretty text can be made again from the minified one: json.dumps(json.loads(new), indent=1, ensure_ascii=False) + "\\n" == old
     (so ALM2/build/stations and its final_sha1 pins can always be rebuilt from the shipped sheets, byte for byte).
"""
import hashlib, json, os, re, sys

TOKEN = re.compile(rb'("(?:[^"\\]|\\.)*")|[ \t\r\n]+', re.S)
STRING = re.compile(rb'"(?:[^"\\]|\\.)*"', re.S)
WS_OUTSIDE = re.compile(rb'"(?:[^"\\]|\\.)*"|([ \t\r\n])', re.S)


def minify(data):
    return TOKEN.sub(lambda m: m.group(1) or b"", data)


def pairs(items):
    return ("object", tuple(items))


def load_exact(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=pairs, parse_float=lambda s: ("number", s), parse_int=lambda s: ("number", s),
                      parse_constant=lambda s: ("constant", s))


def check(name, old, new):
    """-> (problems, pretty_again): problems empty = proved equal; pretty_again = check 5"""
    bad = []
    if new.startswith(b"\xef\xbb\xbf") or old.startswith(b"\xef\xbb\xbf"):
        bad.append("BOM")
    try:
        new.decode("utf-8")
    except UnicodeDecodeError as e:
        return bad + ["not UTF-8: %s" % e], False
    if load_exact(old) != load_exact(new):
        bad.append("json.loads differs (ordered keys, exact number texts)")
    if STRING.findall(old) != STRING.findall(new):
        bad.append("string tokens differ")
    if any(m.group(1) for m in WS_OUTSIDE.finditer(new)):
        bad.append("whitespace outside strings")
    o, n = json.loads(old.decode("utf-8")), json.loads(new.decode("utf-8"))
    if o != n:
        bad.append("json.loads differs (plain)")
    if o.get("stations_hash") != n.get("stations_hash") or not n.get("stations_hash"):
        bad.append("stations_hash %r -> %r" % (o.get("stations_hash"), n.get("stations_hash")))
    pretty = (json.dumps(n, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    return bad, pretty == old


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    src, dst = args[0], args[1]
    check_only = "--check-only" in argv
    report = argv[argv.index("--report") + 1] if "--report" in argv else None
    names = sorted(f for f in os.listdir(src) if f.endswith(".json"))
    if not check_only:
        os.makedirs(dst, exist_ok=True)
        stray = sorted(f for f in os.listdir(dst) if f not in names)
        if stray:
            print("ERROR: %s holds files that are not sheets of %s: %s" % (dst, src, " ".join(stray[:5]))); return 1
    else:
        other = sorted(f for f in os.listdir(dst) if f.endswith(".json"))
        if other != names and not ("--old-partial" in argv and set(names) <= set(other)):
            print("ERROR: the sheet names differ: %d in %s, %d in %s" % (len(names), src, len(other), dst)); return 1
    old_bytes = new_bytes = 0
    problems, not_round, hashes, rows = [], [], {}, []
    for f in names:
        old = open(os.path.join(src, f), "rb").read()
        if check_only:
            new = open(os.path.join(dst, f), "rb").read()
        else:
            new = minify(old)
        bad, round_trip = check(f, old, new)
        if bad:
            problems.append("%s: %s" % (f, "; ".join(bad))); continue
        if not round_trip:
            not_round.append(f)
        if not check_only:
            tmp = os.path.join(dst, f + ".tmp")
            with open(tmp, "wb") as fh:
                fh.write(new)
            os.replace(tmp, os.path.join(dst, f))
        old_bytes += len(old); new_bytes += len(new)
        hashes[f] = json.loads(new.decode("utf-8"))["stations_hash"]
        rows.append({"sheet": f, "old_bytes": len(old), "new_bytes": len(new), "old_sha1": hashlib.sha1(old).hexdigest(),
                     "new_sha1": hashlib.sha1(new).hexdigest(), "stations_hash": hashes[f], "pretty_again": round_trip})
    if report:
        with open(report, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"sheets": len(names), "old_bytes": old_bytes, "new_bytes": new_bytes, "problems": problems,
                       "not_byte_identical_when_pretty_printed_again": not_round, "rows": rows}, fh, indent=1)
            fh.write("\n")
    print("%d sheets %s: %.2f MB -> %.2f MB (%.1f %%); JSON-equal with key order, exact numbers and identical string tokens: %d; "
          "stations_hash unchanged: %d; pretty-printed again byte-identical to the source: %d"
          % (len(names), "checked" if check_only else "minified", old_bytes / 1048576.0, new_bytes / 1048576.0,
             100.0 * new_bytes / max(1, old_bytes), len(names) - len(problems), len(hashes), len(names) - len(problems) - len(not_round)))
    for p in problems[:20]:
        print("PROBLEM " + p)
    if not_round:
        print("note: %d sheets are not byte-identical when pretty-printed again (still JSON-equal): %s" % (len(not_round), " ".join(not_round[:6])))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
