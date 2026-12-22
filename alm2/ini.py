"""Sea Power ini reader, following SeaPower.IniHandler.ReadFileToIni (build 0.9.3-261130):

* a line starting with //, # or ; is a comment; on any other line everything
  after the first ';', '//' or '#' is cut (the cut text is kept as the key's
  comment - sheets use it for station names);
* [Name] opens a section; a header whose name starts with space, '=', '-' or
  '*' is a divider: it closes the current section;
* a section that appears twice in one physical file: the second block is ignored;
  a section already created by a file read earlier in the same open is merged;
* Key=Value, first occurrence wins (also across the files of one open);
* section and key lookups are case-insensitive;
* #!repeat ... #!end blocks are expanded textually;
* header directives (#!extend, #!prepend, #!copy before the first section,
  #!alias anywhere) are returned to the caller - layers.py resolves them.
"""
import re

_COMMENT_START = re.compile(r"^(//|#|;)")
_CUT = re.compile(r";|//|#")
_SECTION = re.compile(r"^\[(.+)\]")
_DIVIDER = re.compile(r"^[ =\-*]")


class Ini:
    """sections: lower name -> {lower key: (Key, value, comment)} in file order."""

    def __init__(self):
        self.s = {}
        self.names = {}
        self.sources = []          # physical files merged into this object, in read order

    # -- queries -----------------------------------------------------------
    def has(self, section, key=None):
        d = self.s.get(section.lower())
        return d is not None and (key is None or key.lower() in d)

    def get(self, section, key, default=""):
        d = self.s.get(section.lower())
        if d is None:
            return default
        v = d.get(key.lower())
        return default if v is None else v[1]

    def comment(self, section, key):
        d = self.s.get(section.lower())
        v = d.get(key.lower()) if d else None
        return v[2] if v else ""

    def items(self, section):
        return [(v[0], v[1]) for v in (self.s.get(section.lower()) or {}).values()]

    def sections(self):
        return [self.names[k] for k in self.s]

    # -- typed reads (IniHandler.readValue semantics) -----------------------
    def get_int(self, section, key, default=0):
        return to_int(self.get(section, key, None), default)

    def get_float(self, section, key, default=0.0):
        return to_float(self.get(section, key, None), default)

    def get_bool(self, section, key, default=False):
        v = self.get(section, key, None)
        if v is None:
            return default
        low = v.lower()
        if "true" in low:
            return True
        if "false" in low:
            return False
        return default

    def get_vec3(self, section, key, default=(0.0, 0.0, 0.0)):
        v = to_vec3(self.get(section, key, None))
        return default if v is None else v

    def get_vec3_list(self, section, key):
        return to_vec3_list(self.get(section, key, None))


def to_int(v, default=0):
    try:
        return int(str(v).strip())
    except (TypeError, ValueError):
        return default


def to_float(v, default=0.0):
    try:
        return float(str(v).strip())
    except (TypeError, ValueError):
        return default


def to_vec3(v):
    """'x,y,z' -> tuple; exactly three numeric parts required, else None (caller default)."""
    if v is None:
        return None
    parts = v.split(",")
    if len(parts) != 3:
        return None
    try:
        return tuple(float(p.strip()) for p in parts)
    except ValueError:
        return None


_NET_NUM = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?[+-]?$")


def net_float_ok(t):
    """float.TryParse(t, NumberStyles.Any, CultureInfo.InvariantCulture) succeeds (white space, a leading or trailing sign,
    parentheses, exponent; the invariant symbols Infinity / NaN).  Splitting on ',' happens before, so no thousands."""
    t = t.strip()
    if t.startswith("(") and t.endswith(")"):
        t = t[1:-1].strip()
    t = t.replace("\u00a4", "").strip()
    if t.lstrip("+-") in ("Infinity", "NaN", "\u221e"):
        return True
    return bool(_NET_NUM.match(t.replace(" ", "")))


def game_vec3_ok(v):
    """IniHandler.readValue(section, key, Vector3 default) (build 261130): the value is split on ',' and must give exactly
    three parts that float.TryParse(NumberStyles.Any, invariant) accepts, else the game silently uses the default
    (Vector3.zero for a station).  E.g. 'Station3=-0.04,-0.01,0.02 / Left Wing Station Mid' (a single '/' is no comment)
    fails.  None (key missing) -> False."""
    if v is None:
        return False
    parts = v.split(",")
    return len(parts) == 3 and all(net_float_ok(p) for p in parts)


def to_vec3_list(v):
    """'x,y,z|x,y,z' -> list; a malformed item becomes (0,0,0); empty/missing -> []."""
    if not v or not v.strip():
        return []
    out = []
    for item in v.split("|"):
        p = to_vec3(item)
        out.append(p if p is not None else (0.0, 0.0, 0.0))
    return out


def expand_repeat(lines):
    out, blk, vars_, n = [], None, None, 0
    for raw in lines:
        t = raw.strip()
        if t.startswith("#!repeat"):
            blk, vars_, n = [], [], 1
            for a in t[len("#!repeat"):].split():
                if "=" not in a:
                    continue
                k, v = a.split("=", 1)
                m = re.fullmatch(r"(\d+)-(\d+)", v)
                if m:
                    a0, a1 = int(m.group(1)), int(m.group(2))
                    st = 1 if a1 >= a0 else -1
                    vals = [str(a0 + i * st) for i in range(abs(a1 - a0) + 1)]
                else:
                    vals = v.split("|")
                n = max(n, len(vals))
                vars_.append(("{" + k + "}", vals))
        elif t.startswith("#!end") and blk is not None:
            for i in range(n):
                for line in blk:
                    for k, vals in vars_:
                        line = line.replace(k, vals[min(i, len(vals) - 1)])
                    out.append(line)
            blk = None
        elif blk is not None:
            blk.append(raw)
        else:
            out.append(raw)
    return out                      # an unterminated block is discarded, as in the game


def _targets(text):
    return [x.strip().replace("\\", "/").lstrip("/") for x in text.split(",") if x.strip()]


def read_header(lines):
    """Directives of one file: {'extend': [...], 'prepend': [...], 'copy': [...], 'alias': [...]}."""
    d = {"extend": [], "prepend": [], "copy": [], "alias": []}
    in_header = True
    for raw in lines:
        t = raw.strip()
        if in_header and t.startswith("["):
            in_header = False
        if not t.startswith("#!"):
            continue
        m = re.match(r"#!(\w+)\s*(.*)", t)
        if not m:
            continue
        kind = m.group(1).lower()
        if kind == "alias":
            d["alias"] += _targets(m.group(2))
        elif in_header and kind in ("extend", "prepend", "copy"):
            d[kind] += _targets(m.group(2))
    return d


def parse_into(ini, lines, source=None):
    """Merge one physical file into `ini` (first value wins).  Returns its directives."""
    lines = list(lines)
    header = read_header(lines)
    created, cur = set(), None
    for raw in expand_repeat(lines):
        t = raw.strip()
        if not t or _COMMENT_START.match(t):
            continue
        m = _CUT.search(t)
        comment = ""
        if m:
            comment = t[m.end():].strip().lstrip("/#; ").strip()
            t = t[:m.start()].strip()
        m = _SECTION.match(t)
        if m:
            name = m.group(1)
            if _DIVIDER.match(name):
                cur = None
                continue
            lk = name.lower()
            if lk in created:
                cur = None
            elif lk in ini.s:
                cur = ini.s[lk]
            else:
                cur = ini.s[lk] = {}
                ini.names[lk] = name
            created.add(lk)
        elif cur is not None and "=" in t:
            parts = t.split("=")
            k = parts[0].strip()
            v = "=".join(p.strip() for p in parts[1:])
            if k.lower() not in cur:
                cur[k.lower()] = (k, v, comment)
    if source:
        ini.sources.append(source)
    return header


def read_lines(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return fh.read().splitlines()


def parse_file(path):
    ini = Ini()
    ini.header = parse_into(ini, read_lines(path), path)
    return ini


def parse_text(text):
    ini = Ini()
    ini.header = parse_into(ini, text.splitlines())
    return ini
