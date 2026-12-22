"""Paths and tunables.  Everything can be overridden with environment variables
(ALM2_GAME, ALM2_WORKSHOP, ALM2_USERSETTINGS, ALM2_BUILD) so the tests can point
the package at a fixture tree."""
import os

HOME = os.path.expanduser("~")
PKG = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(PKG)                                  # .../_mod_dev/ALM2


def _windows_game():
    """2026-12-15 (builds moved from the cloud VM to Brikan's PC): the installed game, read in place and never written."""
    for g in (r"D:\SteamLibrary\steamapps\common\Sea Power", r"C:\Program Files (x86)\Steam\steamapps\common\Sea Power"):
        if os.path.isdir(g):
            return g
    return r"D:\SteamLibrary\steamapps\common\Sea Power"


if os.name == "nt":
    _GAME = _windows_game()
    _WORKSHOP = os.path.join(os.path.dirname(os.path.dirname(_GAME)), "workshop", "content", "1286220")
    _MNT = _WORKSHOP                                         # every Workshop item sits in the content folder
    _USERSETTINGS = os.path.join(HOME, "AppData", "LocalLow", "Triassic Games", "Sea Power", "usersettings.ini")
else:                                                        # the cloud VM's mounts of the device's folders
    _GAME = os.path.join(HOME, "mnt", "common--Sea Power")
    _WORKSHOP = os.path.join(HOME, "mnt", "1286220")
    _MNT = os.path.join(HOME, "mnt")                         # some workshop items are mounted one by one
    _USERSETTINGS = os.path.join(HOME, "mnt", "Triassic Games--Sea Power", "usersettings.ini")
GAME = os.environ.get("ALM2_GAME", _GAME)
DATA = os.path.join(GAME, "Sea Power_Data")
SA = os.path.join(DATA, "StreamingAssets")
WORKSHOP = os.environ.get("ALM2_WORKSHOP", _WORKSHOP)
MNT = _MNT
USERSETTINGS = os.environ.get("ALM2_USERSETTINGS", _USERSETTINGS)
BUILD = os.environ.get("ALM2_BUILD", os.path.join(ROOT, "build"))
CACHE = os.path.join(BUILD, "cache")
ADDITIONS = os.path.join(ROOT, "additions")
# 2.0.4: ALM's weapon repository (a required mod): the scan reads EVERY ammunition file of these layers, also the ones no
# aircraft names, so research can fill gaps with them: the base game (always there) and Euromod - Main Pack.
# 2.0.4 (later): and ALM's own additions (ALM2/additions/ammunition: stores ALM makes, e.g. the older sonobuoys no mod ships)
REPOSITORY_LAYERS = ("base", "workshop:3629144864", "local:ALM additions")
OVERRIDES = os.path.join(ROOT, "overrides.json")
# 2026-12-12: ALM's names file (shipped as ui/store_names_alm.ini); the builder reads its [BaseCopy] section (FORMAT.md 10d)
STORE_NAMES = os.environ.get("ALM2_STORE_NAMES", os.path.join(ROOT, "plugin", "data", "store_names_alm.ini"))
PART_STORE_INFO = os.path.join(PKG, "data", "part_store_info.json")   # 3.7.20b: sourced pod designations and masses (FORMAT.md 16f)
ADDED_OPTIONS = os.path.join(PKG, "data", "added_options.json")      # 3.7.20c: research rows added as options (FORMAT.md 17)
STORE_TYPES = os.path.join(PKG, "data", "store_types.json")          # 2026-12-12: store types ALM uses instead of the file's (FORMAT.md 3m)
GROUP_FIXES = os.path.join(PKG, "data", "group_fixes.json")          # 2026-12-12: typos of a game file's position groups ALM corrects (FORMAT.md 3n)
BEAM_SWAPS = os.path.join(PKG, "data", "beam_swaps.json")            # 2026-12-12: ALM racks that replace a stock rack beam (FORMAT.md 3n)

# Layers that are never read: ALM 1 is installed and enabled until the phase-4 swap,
# and its patches / generated stores must not leak into the stock baseline.
EXCLUDED_LAYERS = ("Aircraft Loadout Manager",)
IGNORED_SA = ("original", "user", "EntityScenes")

UNIT_M = 67.2            # 1 game unit in meters
MARGIN_M = 0.05          # default clearance margin
SAMPLE_M = 0.02          # surface sampling step used by the geometry check
CENTER_TOL_M = 0.02      # |x| below this = centerline


# 2026-12-15 (Windows): parallel workers refresh the same cache entry at once; on Windows os.replace onto a file another process has
# open fails (WinError 5) and the per-process temp file was left behind in the synced build folder. Cache temp files are written in
# the local temp folder (same drive, so the replace is a rename), the replace is retried briefly, and when another worker keeps the
# entry the temp copy is dropped there (outside the synced folder).
SCRATCH = os.environ.get("ALM2_SCRATCH") or os.path.join(os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp", "alm2_cache_tmp")


def scratch_file(path, suffix=".tmp"):
    """A per-process temp path for `path` in SCRATCH."""
    os.makedirs(SCRATCH, exist_ok=True)
    return os.path.join(SCRATCH, "%s.%d%s" % (os.path.basename(path), os.getpid(), suffix))


def replace_shared(tmp, path, tries=20):
    """os.replace(tmp, path), retried while another process holds `path`; if it never frees and `path` exists (another worker wrote
    the same entry), the temp file is removed (it is in SCRATCH) and False is returned."""
    import shutil
    import time
    for i in range(tries):
        try:
            os.replace(tmp, path)
            return True
        except PermissionError:
            time.sleep(0.05 * (i + 1))
        except OSError:                       # another drive: copy then drop the scratch copy
            shutil.copyfile(tmp, path)
            os.remove(tmp)
            return True
    if os.path.exists(path):
        os.remove(tmp)
        return False
    raise PermissionError("could not replace %s" % path)
