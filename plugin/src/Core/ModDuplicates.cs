#nullable disable
using System.Globalization;
using System.Text.RegularExpressions;

namespace Alm.Core
{
    /// "hide the mod-added store when an equivalent base-game store is present". Wherever ALM offers stores
    /// for a station (the close-up's type and version lists, a family pick's default version and count, the bomb-bay Add list), a store that
    /// comes from a mod is not offered when the SAME real weapon from the base game is offered on that station:
    ///   origin       the running game's content layers (Game/StoreOrigins: the base game has ammunition/<store>.ini = base, even when a mod
    ///                overrides the file; otherwise the first enabled mod in the load order that has it). Unknown origin = never hidden.
    ///   same weapon  the names ALM shows (CloseUp.Named: ALM's names file, the game's, the sheet label) are equal ignoring case, spaces,
    ///                hyphens, dots and slashes ("MK 82" = "Mk-82"; "MK 82 Snakeye", "AGM-88C", "MK 46 Mod 2" stay different), the same class
    ///                (sheet store type and close-up type group) and mass within 10%; size is not compared - a pair that
    ///                differs is listed under [Distinct] in ui/store_names_alm.ini.
    ///   offers more  a mod store with a count / rack on the station the base store does not have, or available in earlier years, stays.
    /// Only the offer changes: stock presets that load a mod store still load it, and a loaded store is always shown. config.ini
    /// HideModDuplicates=false turns it off.
    /// Copies of one weapon from two mods (no base copy) are ranked by the [Prefer] lines of ui/store_names_alm.ini instead
    /// (Editor.PreferredOver, the same switch); a [Prefer] line that ranks a mod store above the base store keeps the mod store here.
    public sealed class DupPair
    {
        public string Station = "", Mod = "", Base = "", ModOrigin = "", Name = "", BaseName = "";
        /// null = the same weapon; else why not ("different class: ASW Torpedo / Depth Bomb", "mass 230 / 136 kg")
        public string Why;
        /// counts / racks / years only the mod store offers here ("×2 on BRU-33", "from 1975"); null = nothing more
        public string More;
        public bool Hidden => Why == null && More == null;
        public override string ToString() => Station + ": " + Mod + " (" + ModOrigin + ") / " + Base + " '" + Name + "'" + (Hidden ? " hidden" : Why != null ? " - " + Why : " - offers more: " + More);
    }

    public static class ModDuplicates
    {
        /// config.ini HideModDuplicates (default true); Editors copy it when made
        public static bool Enabled = true;
        /// the game side's store origin: "" = base game, else the mod's folder / title; null = unknown (tests, tools: nothing is hidden)
        public static Func<string, string> Origin;
        /// the game side's name lookup (LoadoutTab.GameNameOf); null = the sheet's labels only
        public static Func<string, GameName> GameNames;
        public const double MassTolerance = 0.10;

        static readonly Regex Strip = new Regex(@"[\s\-./_]");

        /// The name key two stores must share: upper case without spaces, hyphens, dots, slashes and underscores.
        public static string Key(string name) => Strip.Replace((name ?? "").ToUpperInvariant(), "");

        sealed class Cand
        {
            public string Store = "", Origin, Name = "", Type = "", SheetType = ""; public double Mass; public int Year;
            public StationFamily Fam;
        }

        /// The pairs (mod store, base-game store) a station offers under the same name key, with the decision: hidden, or why not.
        /// Offered = the station's families as the close-up lists them (another nation's families left out per Editor.HidesFamily, stores
        /// not in the running game left out); nothing when hiding is off or no origin is known.
        public static List<DupPair> Pairs(Editor ed, Station st)
        {
            var r = new List<DupPair>();
            if (ed == null || st == null || !ed.HideModDuplicates || ed.StoreOrigin == null) return r;
            var sh = ed.Sheet; var alm = ed.Names ?? StoreNames.Active;
            var cands = new Dictionary<string, Cand>(StringComparer.OrdinalIgnoreCase);
            foreach (var f in st.Families)
            {
                if (ed.HidesFamily(st, f)) continue;
                var versions = f.Versions.Count > 0 ? f.Versions : new List<string> { f.Default };
                foreach (var v in versions)
                {
                    if (string.IsNullOrEmpty(v) || cands.ContainsKey(v) || Rules.InstalledReason(v, sh) != null) continue;
                    string origin; try { origin = ed.StoreOrigin(v); } catch { origin = null; }
                    var n = CloseUp.Named(SafeName(ed, v), sh, f, v, alm);
                    var sv = sh.FindSheetFamily(f.Family)?.Find(v);
                    string stype = (sv != null && sv.Type.Length > 0 ? sv.Type : sh.FindSheetFamily(f.Family)?.Type ?? f.Type ?? "").ToLowerInvariant();
                    cands[v] = new Cand { Store = v, Origin = origin, Name = n.Name, Type = n.Type, SheetType = stype, Mass = Picking.UnitMass(sh, st, f, v), Year = Picking.VersionYear(sh, f, v), Fam = f };
                }
            }
            var bases = cands.Values.Where(c => c.Origin == "").ToList();
            if (bases.Count == 0) return r;
            foreach (var m in cands.Values.Where(c => !string.IsNullOrEmpty(c.Origin)))
            {
                string key = Key(m.Name);
                foreach (var b in bases.Where(x => Key(x.Name) == key && key.Length > 0))
                {
                    var p = new DupPair { Station = st.Id, Mod = m.Store, Base = b.Store, ModOrigin = m.Origin, Name = m.Name, BaseName = b.Name, Why = WhyNot(m, b, alm) };
                    if (p.Why == null) p.More = More(ed, st, m, b);
                    r.Add(p);
                }
            }
            return r;
        }

        static GameName SafeName(Editor ed, string store)
        {
            try { return ed.StoreGameNames?.Invoke(store); } catch { return null; }
        }

        static string Kg(double kg) => Math.Round(kg).ToString("#,0", CultureInfo.InvariantCulture);

        /// null = the same weapon by class and mass (the names already match); else why not.
        static string WhyNot(Cand m, Cand b, StoreNames alm)
        {
            if (alm.Distinct(m.Store, b.Store)) return "reviewed as different (ui/store_names_alm.ini [Distinct])";
            if (alm.RankedAbove(b.Store).Exists(x => string.Equals(x, m.Store, StringComparison.OrdinalIgnoreCase)))
                return "ranked above the base store (ui/store_names_alm.ini [Prefer])";
            if (!string.Equals(m.SheetType, b.SheetType, StringComparison.OrdinalIgnoreCase) || CloseUp.GroupOf(m.Type) != CloseUp.GroupOf(b.Type))
                return "different class: " + m.Type + " (" + m.SheetType + ") / " + b.Type + " (" + b.SheetType + ")";
            if (m.Mass > 0 || b.Mass > 0)
            {
                double hi = Math.Max(m.Mass, b.Mass), lo = Math.Min(m.Mass, b.Mass);
                if (lo <= 0 || (hi - lo) / hi > MassTolerance) return "mass " + Kg(m.Mass) + " / " + Kg(b.Mass) + " kg";
            }
            return null;
        }

        /// What the mod store offers here that the base store does not: a count on a rack (count options, carriage text), or earlier years.
        static string More(Editor ed, Station st, Cand m, Cand b)
        {
            var mine = Offers(ed, st, m); var theirs = Offers(ed, st, b);
            var extra = mine.Where(x => !theirs.Contains(x)).ToList();
            var parts = new List<string>();
            if (extra.Count > 0) parts.Add(string.Join(", ", extra));
            if (m.Year > 0 && b.Year > 0 && m.Year < b.Year) parts.Add("from " + m.Year + " (base store from " + b.Year + ")");
            else if (m.Year == 0 && b.Year > 0) parts.Add("in every year (base store from " + b.Year + ")");
            return parts.Count == 0 ? null : string.Join("; ", parts);
        }

        /// "×N" / "×N on <rack>" for every count the station offers for the store (Editor.CountOptions over the families that carry it).
        static HashSet<string> Offers(Editor ed, Station st, Cand c)
        {
            var r = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var opts = ed.CountOptions(st, c.Fam, c.Store);
            if (opts.Count == 0) { r.Add("×1"); return r; }
            foreach (var o in opts)
            {
                string car = CloseUp.CarriageText(o.Carriage, o.RackLabel, ed.Names, ed.Sheet?.Aircraft);
                r.Add("×" + o.Count + (car.Length > 0 && car != "on the pylon" ? " on " + car : ""));
            }
            return r;
        }
    }
}
