#nullable disable
using System.Globalization;
using System.Security.Cryptography;
using System.Text;

namespace Alm.Core
{
    /// Hardpoint stations ALM adds to one aircraft at run time, without touching the aircraft's own files.
    /// File `<mod folder>/overlays/<aircraft>.json`. The overlay is a list of ini keys put into the aircraft ini's parsed
    /// dictionary when the game parses it (IniHandler.ExpandTemplates postfix, Game/StationOverlays.cs), guarded by
    /// expectations on the stock keys (the layout the stations were measured against) and by keys that must be absent
    /// (stations nobody else may define). Applying is idempotent; a mismatch changes nothing and hides the added rows.
    public sealed class OverlayKey { public string Section = "", Key = "", Value = ""; }

    public enum OverlayState { NotSeen, Applied, AlreadyApplied, Skipped }

    public sealed class OverlayResult
    {
        public OverlayState State; public string Reason = "";
        public bool Active => State == OverlayState.Applied || State == OverlayState.AlreadyApplied;
        public override string ToString() => State + (Reason.Length > 0 ? " (" + Reason + ")" : "");
    }

    public sealed class StationOverlay
    {
        public int Format; public string Aircraft = "", Target = "", Status = "";
        /// first mission year the added stations exist (the plugin grays them before it); 0 = always
        public int Year;
        public List<OverlayKey> Expect = new List<OverlayKey>(), Absent = new List<OverlayKey>(), Keys = new List<OverlayKey>();
        /// sheet station ids that exist only through this overlay
        public List<string> Stations = new List<string>();
        public List<string> Problems = new List<string>();
        public bool Usable => Problems.Count == 0;
        /// 16 hex digits over the target and the keys in order; the sheet names the overlay it was built with
        public string Hash = "";

        public static StationOverlay Parse(string json)
        {
            var ov = new StationOverlay();
            object root;
            try { root = Json.Parse(json); }
            catch (Exception ex) { ov.Problems.Add("not valid JSON: " + ex.Message); return ov; }
            if (Json.Obj(root) == null) { ov.Problems.Add("top level is not an object"); return ov; }
            ov.Format = Json.I(root, "format");
            ov.Aircraft = Json.S(root, "aircraft").Trim().ToLowerInvariant();
            ov.Target = Norm(Json.S(root, "target"));
            ov.Status = Json.S(root, "status");
            ov.Year = Json.I(root, "year");
            ov.Expect = ReadKeys(root, "expect", true); ov.Absent = ReadKeys(root, "absent", false); ov.Keys = ReadKeys(root, "keys", true);
            ov.Stations = Json.SL(root, "stations");
            if (ov.Format != 1) ov.Problems.Add("overlay format " + ov.Format + " is not 1");
            if (ov.Aircraft.Length == 0) ov.Problems.Add("no aircraft");
            if (ov.Target.Length == 0) ov.Target = "aircraft/" + ov.Aircraft + ".ini";
            if (!ov.Target.EndsWith(".ini", StringComparison.Ordinal) || ov.Target.Contains("..")) ov.Problems.Add("bad target " + ov.Target);
            if (ov.Keys.Count == 0) ov.Problems.Add("no keys");
            if (ov.Expect.Count == 0) ov.Problems.Add("no expectations: an overlay must name the stock layout it was measured against");
            foreach (var k in ov.Keys.Concat(ov.Expect).Concat(ov.Absent))
                if (k.Section.Length == 0 || k.Key.Length == 0) ov.Problems.Add("key without section or name");
            ov.Hash = HashOf(ov.Target, ov.Keys);
            return ov;
        }

        static List<OverlayKey> ReadKeys(object root, string field, bool withValue)
        {
            var list = new List<OverlayKey>();
            foreach (var o in Json.A(root, field))
                list.Add(new OverlayKey { Section = Json.S(o, "section").Trim(), Key = Json.S(o, "key").Trim(), Value = withValue ? Json.S(o, "value").Trim() : "" });
            return list;
        }

        public static string Norm(string path) => (path ?? "").Replace('\\', '/').Trim().TrimStart('/').ToLowerInvariant();

        /// sha256 over "target\n" + "section\nkey\nvalue\n" per key, first 16 hex digits (the generator computes the same).
        public static string HashOf(string target, IEnumerable<OverlayKey> keys)
        {
            var sb = new StringBuilder();
            sb.Append(Norm(target)).Append('\n');
            foreach (var k in keys) sb.Append(k.Section).Append('\n').Append(k.Key).Append('\n').Append(k.Value).Append('\n');
            using (var sha = SHA256.Create())
            {
                var h = sha.ComputeHash(Encoding.UTF8.GetBytes(sb.ToString()));
                var hex = new StringBuilder();
                for (int i = 0; i < 8; i++) hex.Append(h[i].ToString("x2", CultureInfo.InvariantCulture));
                return hex.ToString();
            }
        }

        /// Is this the file the overlay is for? `fileName` is IniHandler.getFileName(): the path relative to StreamingAssets
        /// (a Workshop item gives "../../../workshop/content/1286220/<id>/aircraft/x.ini", another drive a full path).
        public bool MatchesFile(string fileName)
        {
            string f = Norm(fileName);
            return f == Target || f.EndsWith("/" + Target, StringComparison.Ordinal);
        }

        /// Can this file be the overlay's aircraft at all? Its name without folder and extension is a piece of the path, so the
        /// aircraft's name has to occur in the path; false = it cannot be. No string is built: the game parses thousands of ini files at
        /// the loading screen and the postfix on each of them asks this first (Game/StationOverlays.OnParsed).
        public bool NamedIn(string fileName) => !string.IsNullOrEmpty(fileName) && fileName.IndexOf(Aircraft, StringComparison.OrdinalIgnoreCase) >= 0;

        /// Same value the way the game reads it: numeric lists compare as numbers (1e-6), anything else as trimmed text.
        public static bool SameValue(string a, string b)
        {
            a = (a ?? "").Trim(); b = (b ?? "").Trim();
            if (string.Equals(a, b, StringComparison.OrdinalIgnoreCase)) return true;
            var pa = a.Split(','); var pb = b.Split(',');
            if (pa.Length != pb.Length) return false;
            for (int i = 0; i < pa.Length; i++)
            {
                if (!double.TryParse(pa[i].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out double x)) return false;
                if (!double.TryParse(pb[i].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out double y)) return false;
                if (Math.Abs(x - y) > 1e-6) return false;
            }
            return true;
        }

        static bool TryGet(IDictionary<string, Dictionary<string, string>> ini, string section, string key, out string value)
        {
            value = null;
            return ini.TryGetValue(section, out var sec) && sec != null && sec.TryGetValue(key, out value);
        }

        /// Checks the expectations and puts the keys into the parsed dictionary. Nothing is changed unless every check holds.
        /// `newSection` makes a section dictionary with the game's comparer when a key goes into a section that does not exist.
        public OverlayResult Apply(IDictionary<string, Dictionary<string, string>> ini, Func<Dictionary<string, string>> newSection = null)
        {
            var r = new OverlayResult();
            if (ini == null) { r.State = OverlayState.Skipped; r.Reason = "no ini"; return r; }
            if (!Usable) { r.State = OverlayState.Skipped; r.Reason = string.Join("; ", Problems); return r; }
            if (Keys.TrueForAll(k => TryGet(ini, k.Section, k.Key, out var v) && SameValue(v, k.Value))) { r.State = OverlayState.AlreadyApplied; return r; }
            foreach (var k in Expect)
            {
                if (!TryGet(ini, k.Section, k.Key, out var v)) { r.State = OverlayState.Skipped; r.Reason = "[" + k.Section + "] " + k.Key + " missing (expected " + k.Value + ")"; return r; }
                if (!SameValue(v, k.Value)) { r.State = OverlayState.Skipped; r.Reason = "[" + k.Section + "] " + k.Key + "=" + v + " (expected " + k.Value + ")"; return r; }
            }
            foreach (var k in Absent)
                if (TryGet(ini, k.Section, k.Key, out var v)) { r.State = OverlayState.Skipped; r.Reason = "[" + k.Section + "] " + k.Key + "=" + v + " already defined by another file"; return r; }
            foreach (var k in Keys)
            {
                if (!ini.TryGetValue(k.Section, out var sec) || sec == null)
                {
                    sec = newSection != null ? newSection() : new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
                    ini[k.Section] = sec;
                }
                sec[k.Key] = k.Value;
            }
            r.State = OverlayState.Applied;
            return r;
        }
    }
}
