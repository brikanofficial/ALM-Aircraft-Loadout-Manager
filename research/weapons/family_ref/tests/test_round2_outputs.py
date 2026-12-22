"""out/round2: a rebuild equals the committed files (M7), and the written text is clean (I2, M2)."""
import json
import re
import shlex
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "round2"


def _command():
    md = (OUT / "SUMMARY.md").read_text(encoding="utf-8")
    m = re.search(r"Built with: `python3 -m famref\.round2 (build[^`]*)`", md)
    assert m, "SUMMARY.md names the build command"
    return shlex.split(m.group(1))


def test_a_rebuild_equals_the_committed_out_round2(tmp_path):
    from famref.round2 import main

    assert main(_command(), out=tmp_path) == 0
    built = sorted(p.name for p in tmp_path.iterdir())
    assert built == sorted(p.name for p in OUT.iterdir())
    for name in built:
        assert (tmp_path / name).read_bytes() == (OUT / name).read_bytes(), name


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


_URL = re.compile(r"https?://\S+")
_QUOTED = re.compile(r"\"[^\"]*\"|“[^”]*”|‘[^’]*’|(?<![A-Za-z])'[^']*'(?![A-Za-z])")
_BANNED = re.compile(r"PHASE-B|defence|programme", re.I)


def written_problems(paths, banned=_BANNED):
    """Cell text that names the workflow (PHASE-B) or uses British spellings, outside URLs and
    quoted source titles (banned: the words to look for; round 3 adds its own)."""
    out = []
    for path in paths:
        for update in json.loads(Path(path).read_text(encoding="utf-8")):
            for e in update:
                if e["kind"] != "writeCells":
                    continue
                for text in _strings(e["rows"]):
                    bare = _QUOTED.sub("", _URL.sub("", text))
                    for m in banned.finditer(bare):
                        out.append(f"{Path(path).name} {e['sheet']}!{e['topLeft']}: {m.group(0)!r} in {bare[max(0, m.start() - 40):m.end() + 20]!r}")
    return out


def test_written_text_has_no_workflow_tags_or_british_spellings():
    assert written_problems(sorted(OUT.glob("*.json"))) == []


def test_the_text_check_finds_what_it_should(tmp_path):
    bad = tmp_path / "x.json"
    bad.write_text(json.dumps([[{"kind": "writeCells", "sheet": "S", "topLeft": "A1", "rows": [[
        "a (PHASE-B decision 6)", "coastal defence", "https://x.org/defence-watch", "'Defence Weekly' report",
        "a programme", "the LAU-68D/A's dates"]]}]]), encoding="utf-8")
    found = written_problems([bad])
    assert [f.split(": ", 1)[1].split(" in ")[0] for f in found] == ["'PHASE-B'", "'defence'", "'programme'"]
