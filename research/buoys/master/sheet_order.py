"""Order and links for the master Sonobuoys sheet (Brikan 2026-12-11: by country, kind, year introduced, then name;
a derivative is linked to its original)."""
import re
KIND_FIX = {"passive_directional_difar": "passive directional DIFAR", "passive_lofar": "passive omni LOFAR", "bt": "bathythermograph",
            "active_command": "active command-activated CASS", "active_directional": "active directional DICASS"}
DERIVED = {  # name -> how it derives (sourced in the row's own aka/notes, or by designation where said)
    "SSQ-801B": "developed from SSQ-981A (UK)",
    "SSQ-981A": "UK development of SSQ-801A (re-engineered by Marconi Underwater Systems)",  # Brikan 2026-12-11: SSQ-981 row removed
    "SSQ-1": "post-war restart of CRT-4 (WWII; not listed)",
    "SSQ-20": "Americanized British T.1946 (not listed)", "HQS-33": "Japanese equivalent of SSQ-62 (license unconfirmed)",
    "HQS-15": "Japanese equivalent of SSQ-101 (license unconfirmed)", "RGB-NM": "development of RGB-N (by designation)",
    "RGB-NM-1": "development of RGB-NM (by designation)", "RGB-16MK": "variant of RGB-16",
    # Brikan 2026-12-11 (questions 1, 2, 6): sourced equivalents and leads
    "HQS-6": "Japanese equivalent of SSQ-41B (license unconfirmed)", "HQS-7": "Japanese equivalent of SSQ-41 (license unconfirmed)",
    "HQS-8": "Japanese equivalent of SSQ-41 (license unconfirmed)", "HQS-9": "Japanese equivalent of SSQ-41 (license unconfirmed)",
    "HQS-32": "Japanese equivalent of SSQ-50 (license unconfirmed)", "KAN/SSQ-53D mod IIIA1": "license copy of SSQ-53D (South Korea)",
    "Jezebel (UK)": "derived from SSQ-48 (Ultra Electronics)"}
def derived(name, names):
    if name in DERIVED: return DERIVED[name]
    m = re.fullmatch(r"HQS-13([A-Z])(-1)?", name)
    if m: return "license copy of SSQ-53%s (Japan)" % m.group(1)
    m = re.fullmatch(r"(SSQ-\d+)([A-Z])", name)
    if m:
        root = m.group(1) if m.group(1) in names else next((n for n in sorted(names) if re.fullmatch(re.escape(m.group(1)) + "[A-Z]", n)), None)
        if root and root != name: return "variant of %s" % root
    return None
def introduced(ioc, foc):
    for y in (foc, ioc):
        if isinstance(y, (int, float)) and y: return int(y)
    return None
def natural(s): return re.sub(r"\d+", lambda m: m.group(0).zfill(5), (s or "").lower())
def sort_key(nation, kind, intro, name):
    return "%s|%s|%s|%s" % ((nation or "~").lower(), (kind or "~").lower(), "%04d" % intro if intro else "9999", natural(name))
