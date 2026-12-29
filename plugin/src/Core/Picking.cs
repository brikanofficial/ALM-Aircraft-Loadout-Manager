#nullable disable
using System.Globalization;

namespace Alm.Core
{
    /// A rack container the plugin makes in memory (FORMAT 3c `in_memory` + `mount` container): a copy of `Base`
    /// (mesh, mass, drag) carrying `Round` on the given attachments. Fallback = what the station loads when it cannot be made.
    public sealed class ContainerSpec
    {
        public string Name = "", Base = "", Round = "", Fallback = "";
        public List<int> Attachments = new List<int>();
        public List<double[]> UnitPositions = new List<double[]>(), UnitRotations = new List<double[]>();
        /// The sheet's places are written (FORMAT.md 3zb); otherwise the rack file's own come first
        public bool Placed;

        /// The name for what the rack holds now; a placed rack also carries a mark of its places: the same rack, attachments and round
        /// can hang differently on another station, and every copy is registered under its name only once
        public string MakeName() => Picking.ContainerName(Base, Attachments, Round) + (Placed ? "_p" + Mark() : "");

        string Mark()
        {
            uint h = 2166136261;
            foreach (var list in new[] { UnitPositions, UnitRotations })
                foreach (var v in list)
                    foreach (char ch in V(v) + ";") h = unchecked((h ^ ch) * 16777619);
            return h.ToString("x8", CultureInfo.InvariantCulture);
        }

        static string V(double[] v) => string.Join(",", v.Select(x => x.ToString("0.######", CultureInfo.InvariantCulture)));

        /// The text of attachment i (0-based, in the order of Attachments): `file` = the rack file's own value, "" when it has none
        public string PositionText(int i, string file) => Text(UnitPositions, i, file);
        public string RotationText(int i, string file) => Text(UnitRotations, i, file);

        string Text(List<double[]> own, int i, string file) =>
            i < own.Count && (Placed || string.IsNullOrEmpty(file)) ? V(own[i]) : string.IsNullOrEmpty(file) ? "0,0,0" : file;
    }

    /// An in-memory position group (FORMAT 3c `in_memory` + `mount` group): written under a plugin key in [WeaponSystem<k>].
    public sealed class GroupSpec { public List<double[]> Positions = new List<double[]>(), Rotations = new List<double[]>(); public double[] Offset = new double[3]; }

    /// What one station carries, resolved for a year: from a stock option id (presets, stock picks) or a pick code
    /// "@family|version|count" (a family, a version of it and a count from the station's count table).
    public sealed class Resolved
    {
        public Station St; public Option Stock; public StationFamily Fam; public CountEntry Entry;
        public string Version = ""; public int Count; public double MassKg, FuelKg; public int System, GameStation;
        /// station text to write; "{G}" stands for the plugin key of an in-memory group
        public string Value = "";
        public GroupSpec Group; public ContainerSpec Container; public PartPick Part;
        /// A second game station the pick also loads (count entry `companion`)
        public Companion Companion;
        public string Rack = "", RackLabel = "";
        /// How the stores hang - "pylon", "adapter", "TER", "MER", "rack" (RackLabel names it), "bay"; "" when empty
        public string Carriage = "";
        /// The count-1 pick sits on the standoff adapter (pick code flag "|a", Editor.NormalizeCarriage)
        public bool OnAdapter;
        /// why it cannot be loaded (year, nation, count not offered); null = fine
        public string Why;
        /// The pick is a part store (this option): it carries, and nothing is written to its game station
        public Option PartStore;
        public bool IsEmpty => Stock == null && Entry == null;
        public bool Carries => !IsEmpty && Version.Length > 0;
    }

    public static class Picking
    {
        /// Why a resolved pick is withdrawn by research (its stock option's or family's `withdrawn`), or null.
        public static string WithdrawnReason(Resolved r)
        {
            if (r == null) return null;
            if (r.Stock != null && r.Stock.Withdrawn.Length > 0) return r.Stock.Withdrawn;
            if (r.Fam != null && r.Fam.Withdrawn.Length > 0) return r.Fam.Withdrawn;
            return null;
        }

        public const string Mark = "@";
        /// The flag of a count-1 pick that hangs on the standoff adapter ("@family|version|1|a")
        public const string AdapterFlag = "a";
        public static string Code(string family, string version, int count, bool adapter = false) =>
            Mark + family + "|" + version + "|" + count.ToString(CultureInfo.InvariantCulture) + (adapter ? "|" + AdapterFlag : "");
        public static bool IsCode(string pick) => pick != null && pick.StartsWith(Mark, StringComparison.Ordinal);

        public static bool TryParse(string pick, out string family, out string version, out int count) => TryParse(pick, out family, out version, out count, out _);

        public static bool TryParse(string pick, out string family, out string version, out int count, out bool adapter)
        {
            family = version = ""; count = 0; adapter = false;
            if (!IsCode(pick)) return false;
            var a = pick.Substring(1).Split('|');
            if (a.Length < 3 || a.Length > 4 || !int.TryParse(a[2], NumberStyles.Integer, CultureInfo.InvariantCulture, out count) || count < 1) return false;
            if (a.Length == 4) { if (a[3] != AdapterFlag) return false; adapter = true; }
            family = a[0]; version = a[1];
            return family.Length > 0 && version.Length > 0;
        }

        /// The pick without its carriage flag - two picks that differ only in where one store hangs (pylon / adapter) load
        /// the same store (Editor.SideClears does not count such a switch as a clear).
        public static string Plain(string pick) =>
            TryParse(pick, out string f, out string v, out int n, out bool ad) && ad ? Code(f, v, n) : pick;

        /// Carriage of a stock option or a count entry: the entry's own (revision 11), else from the rack family.
        public static string CarriageOf(string carriage, string rack, bool bay)
        {
            if (bay) return "bay";
            if (!string.IsNullOrEmpty(carriage)) return carriage;
            return rack == "TER" || rack == "MER" ? rack : !string.IsNullOrEmpty(rack) ? "rack" : "pylon";
        }

        public static StationFamily FamilyOf(Station st, Option op)
        {
            if (st == null || op == null || op.IsEmpty) return null;
            foreach (var f in st.Families) if (f.Options.Contains(op.Id)) return f;
            return op.Family.Length > 0 ? st.FindFamily(op.Family) : null;
        }

        /// Last year of a version on this family (sheet families; 0 = open).
        public static int VersionUntil(Sheet sh, StationFamily f, string store) => sh.FindSheetFamily(f?.Family ?? "")?.Find(store)?.Until ?? 0;

        /// Year of a version (sheet families; 0 = always).
        public static int VersionYear(Sheet sh, StationFamily f, string store) => sh.FindSheetFamily(f?.Family ?? "")?.Find(store)?.Year ?? 0;

        public static string VersionReason(Sheet sh, StationFamily f, string store, int year)
        {
            if (f != null && f.FromYear > 0 && year != Rules.NoYear && year < f.FromYear) return "station fitted from " + f.FromYear.ToString(CultureInfo.InvariantCulture);
            if (f != null && year != Rules.NoYear && f.VersionYears != null && f.VersionYears.TryGetValue(store ?? "", out int vy) && year < vy) return "in service here from " + vy.ToString(CultureInfo.InvariantCulture);
            int y = VersionYear(sh, f, store);
            if (year != Rules.NoYear && y > 0 && year < y) return "from " + y.ToString(CultureInfo.InvariantCulture);
            int u = VersionUntil(sh, f, store);       // generated options honor "until" as stock options do (Rules.YearReason)
            if (year != Rules.NoYear && u > 0 && year > u) return "until " + u.ToString(CultureInfo.InvariantCulture);
            return Rules.InstalledReason(store, sh);   // a version the running game does not have is not offered (nor an original it stands in for)
        }

        /// Why this nation's squadrons do not load a version on this station (sheet `version_nations`), or null: "<nations> only" for
        /// a version the research gives other nations alone, "in service with <nation> from <year>" before the nation's own first
        /// year. No nation (no mission, the deck's own builds) = no rule. Asked only while nation rules are on (EnforceNations),
        /// as NationReason is.
        public static string VersionNationReason(StationFamily f, string store, string nation, int year)
        {
            if (f?.ByNation == null || string.IsNullOrEmpty(nation) || string.IsNullOrEmpty(store) || !f.ByNation.TryGetValue(store, out var vn)) return null;
            if (vn.Years.TryGetValue(nation, out int y))
                return year != Rules.NoYear && y > 0 && year < y ? "in service with " + nation.Replace('_', ' ') + " from " + y.ToString(CultureInfo.InvariantCulture) : null;
            return vn.Only ? string.Join("/", vn.Years.Keys.OrderBy(k => k, StringComparer.OrdinalIgnoreCase)).Replace('_', ' ') + " only" : null;
        }

        /// The version is one other nations' squadrons alone load here (VersionNationReason's "<nations> only").
        public static bool OtherNationsOnly(StationFamily f, string store, string nation) =>
            f?.ByNation != null && !string.IsNullOrEmpty(nation) && !string.IsNullOrEmpty(store)
            && f.ByNation.TryGetValue(store, out var vn) && vn.Only && !vn.Years.ContainsKey(nation);

        /// The newest version available in the year (older ones are always allowed); with no date the newest.
        public static string DefaultVersion(Sheet sh, StationFamily f, int year) => DefaultVersion(sh, f, year, null);

        /// skip = versions not to pick by default (Editor.HidesVersion: a mod's copy of a base-game store offered on the station):
        /// the latest available version that is not skipped; none such: the latest available one, else the first not skipped.
        public static string DefaultVersion(Sheet sh, StationFamily f, int year, Func<string, bool> skip)
        {
            if (f == null || f.Versions.Count == 0) return f?.Default ?? "";
            string best = null; int bestYear = int.MinValue;
            for (int pass = skip == null ? 1 : 0; pass < 2 && best == null; pass++)
                for (int i = 0; i < f.Versions.Count; i++)
                {
                    string v = f.Versions[i];
                    if (pass == 0 && skip(v)) continue;
                    int y = VersionYear(sh, f, v);
                    if (VersionReason(sh, f, v, year) != null) continue;
                    if (best == null || y >= bestYear) { best = v; bestYear = y; }
                }
            return best ?? (skip == null ? null : f.Versions.FirstOrDefault(v => !skip(v))) ?? f.Versions[0];
        }

        /// Families that stock only loads for other nations' squadrons on this station ("Japan only").
        public static string NationReason(Station st, StationFamily f, string nation)
        {
            if (f == null || f.Options.Count == 0 || string.IsNullOrEmpty(nation)) return null;
            var nations = new List<string>();
            foreach (var id in f.Options)
            {
                var op = st.Find(id);
                if (op == null) continue;
                if (op.Nations.Count == 0 || op.Nations.Exists(n => string.Equals(n, nation, StringComparison.OrdinalIgnoreCase))) return null;
                nations.AddRange(op.Nations);
            }
            return nations.Count == 0 ? null : string.Join("/", nations.Distinct()) + " only";
        }

        public static double UnitMass(Sheet sh, Station st, StationFamily f, string store)
        {
            var v = sh.FindSheetFamily(f.Family)?.Find(store);
            if (v != null && v.UnitMassKg > 0) return v.UnitMassKg;
            foreach (var id in f.Options)
            {
                var op = st.Find(id);
                if (op == null) continue;
                foreach (var x in op.Variants) if (string.Equals(x.Store, store, StringComparison.OrdinalIgnoreCase) && x.MassKg > 0) return x.MassKg / Math.Max(1, op.FamilyCount > 0 ? op.FamilyCount : op.Count);
            }
            return 0;
        }

        /// Name of an in-memory container: plugin-owned, from its content (no file of the game or a mod has it).
        /// Racks with ten or more attachments (HSAB 9 + I-beam 12) join the numbers with '-' so the name stays unique
        /// (a1-10-12); racks of up to nine use plain digits (a13), so saved loadouts find their containers.
        public static string ContainerName(string container, IList<int> attachments, string round) =>
            ("alm3_" + container + "_a" + string.Join(attachments.Any(a => a > 9) ? "-" : "", attachments.Select(a => a.ToString(CultureInfo.InvariantCulture))) + "_" + round).ToLowerInvariant();

        public static Resolved Resolve(Sheet sh, Station st, string pick, int year, string nation = "", bool enforceNations = false, bool ignoreYears = false)
        {
            // ignoreYears (Editor.Unrestricted): ALM's own year rules are not asked; the game's DateBased_ tables still are
            int ruleYear = ignoreYears ? Rules.NoYear : year;
            var r = new Resolved { St = st };
            if (st == null || string.IsNullOrEmpty(pick) || pick == "empty") return r;
            if (!IsCode(pick))
            {
                var op = st.Find(pick);
                if (op == null) { r.Why = "unknown option " + pick; return r; }
                if (op.IsEmpty) return r;
                r.Stock = op; r.Fam = FamilyOf(st, op);
                if (op.Part != null)   // no ammunition file - no version, year, nation or "not installed"; no station value, no carriage
                {
                    r.PartStore = op; r.Version = op.Id; r.Count = 1; r.System = op.System; r.GameStation = op.Station; r.Part = PartPick.Of(op);
                    return r;
                }
                var v = Rules.Resolve(op, year);
                // a rack container's family is its rounds (FORMAT 3): the version is the round, the value stays the container
                r.Version = v == null ? "" : v.Store.Length > 0 && v.Round.Length > 0 ? v.Round : v.Store; r.MassKg = v?.MassKg ?? 0; r.FuelKg = v?.FuelKg ?? 0;
                r.Count = op.FamilyCount > 0 ? op.FamilyCount : Math.Max(1, op.Count);
                r.System = op.System; r.GameStation = op.Station; r.Value = op.Value;
                r.Part = PartPick.Of(op); r.Rack = op.Rack; r.RackLabel = op.RackLabel; r.Carriage = CarriageOf("", op.Rack, st.IsBay);
                r.Why = (ignoreYears && op.DateBased.Length == 0 ? null : Rules.YearReason(op, year)) ?? Rules.InstalledReason(op, year, sh);
                if (r.Why == null && enforceNations) r.Why = Rules.NationReason(op, nation);
                if (op.Companion != null)   // the launcher that comes with the option (the count-entry path has it in rack_mass_kg)
                {
                    r.Companion = op.Companion; r.MassKg += op.Companion.MassKg;
                    if (r.Why == null) r.Why = Rules.InstalledReason(op.Companion.File, sh);
                }
                return r;
            }
            if (!TryParse(pick, out string fam, out string version, out int count, out bool onAdapter)) { r.Why = "bad pick " + pick; return r; }
            var f = st.FamilyFor(fam, version);   // by id, else the same family under its present "~year" id (2.0.5)
            if (f == null) { r.Why = "family " + fam + " not carried here"; return r; }
            var e = f.Entry(count);
            if (e == null) { r.Why = "x" + count + " not offered here"; return r; }
            if (onAdapter && e.Adapter != null) { e = e.Adapter; r.OnAdapter = true; }   // the adapter alternative of one store
            r.Fam = f; r.Entry = e; r.Version = version; r.Count = count; r.System = e.System; r.GameStation = e.Station;
            r.Rack = e.Rack; r.RackLabel = e.RackLabel; r.Part = PartPick.Of(e); r.Carriage = r.OnAdapter ? e.Carriage : CarriageOf(e.Carriage, e.Rack, st.IsBay);
            var ps = st.Find(version);
            if (ps != null && ps.Part != null)   // a part store picked from the type list (its version is the option id); its mass is the loadout's AdditionalMass
            {
                r.PartStore = ps; r.Carriage = "";
                if (!f.Versions.Exists(x => string.Equals(x, version, StringComparison.OrdinalIgnoreCase))) r.Why = version + " is not a version this station takes";
                return r;
            }
            r.MassKg = count * UnitMass(sh, st, f, version) + e.RackMassKg;
            r.FuelKg = e.RackFuelKg;   // the RPK-10's tank (usable fuel in game, filled with the loadout's fuel percentage)
            if (!f.Versions.Exists(x => string.Equals(x, version, StringComparison.OrdinalIgnoreCase))) r.Why = version + " is not a version this station takes";
            r.Why = r.Why ?? VersionReason(sh, f, version, ruleYear);
            if (r.Why == null && e.TooHeavy(version)) r.Why = "x" + count + " " + ShortVersion(sh, f, version) + " is over this pylon's weight limit";
            if (r.Why == null && e.DoesNotFit(version)) r.Why = "x" + count + " " + ShortVersion(sh, f, version) + " does not fit this station";
            if (r.Why == null && e.IsContainer && e.Container.Length > 0) r.Why = Rules.InstalledReason(e.Container, sh);
            if (e.Companion != null) { r.Companion = e.Companion; if (r.Why == null) r.Why = Rules.InstalledReason(e.Companion.File, sh); }
            if (r.Why == null && enforceNations) r.Why = NationReason(st, f, nation) ?? VersionNationReason(f, version, nation, ruleYear);
            string ready = e.ReadyValue(version);
            if (ready != null) { r.Value = ready; PlaceContainer(r, e); return r; }
            if (e.IsContainer && e.Container.Length > 0)
            {
                var c = new ContainerSpec { Placed = e.Placed, Base = e.Container, Round = version, Attachments = e.Attachments, UnitPositions = e.PositionsFor(version), UnitRotations = e.RotationsFor(version) };   // per store
                c.Name = c.MakeName();
                c.Fallback = e.Group.Length > 0 ? version + "|" + e.Group : version;
                r.Container = c;
                r.Value = c.Name + (e.Group.Length > 0 ? "|" + e.Group : "");
                PlaceContainer(r, e);
                return r;
            }
            if (!e.InMemory && e.Group.Length > 0) { r.Value = version + "|" + e.Group; return r; }   // a stock group places any version
            if (e.UnitPositions.Count == 0) { r.Value = version; return r; }                           // the station point itself
            r.Group = new GroupSpec { Positions = e.PositionsFor(version), Rotations = e.RotationsFor(version), Offset = e.UnitOffset };   // per store: a seated store (seating.py)
            r.Value = version + "|{G}";
            return r;
        }

        /// An ALM rack container with a `container_place` hangs from a one-position group of its own (written by Plan.Build under
        /// a plugin key, "{G}" in the value): the game loads a container at station point + rotation x group position, so the rack meets its
        /// pylon and its stores move with it. Only for a container value without a stock group; the single-store fallback stays on the station point.
        static void PlaceContainer(Resolved r, CountEntry e)
        {
            if (!e.IsContainer || e.ContainerPlace == null || e.Group.Length > 0 || r.Value.IndexOf('|') >= 0) return;
            if (e.ContainerPlace.All(x => Math.Abs(x) < 1e-9)) return;
            r.Group = new GroupSpec { Positions = new List<double[]> { e.ContainerPlace }, Rotations = new List<double[]> { new double[3] } };
            r.Value += "|{G}";
        }

        /// The same pick for the mirror station, or null when it cannot take it.
        /// The part option a pick names on its station (an option id or a family code whose version is the option id); null = none
        public static Option PartStoreOf(Station st, string pick)
        {
            if (st == null || string.IsNullOrEmpty(pick) || pick == "empty") return null;
            string id = pick;
            if (IsCode(pick)) { if (!TryParse(pick, out _, out string version, out _)) return null; id = version; }
            var op = st.Find(id);
            return op != null && op.Part != null ? op : null;
        }

        /// The same store made for the other wing (2.0.8: "_left" / "_right" at the end of the id: Python 4 of the F-5E wing tips, Rb 04 of the A 32A), or null.
        public static string OtherSide(string version) =>
            version.EndsWith("_left", StringComparison.OrdinalIgnoreCase) ? version.Substring(0, version.Length - 5) + "_right"
            : version.EndsWith("_right", StringComparison.OrdinalIgnoreCase) ? version.Substring(0, version.Length - 6) + "_left" : null;

        public static string MirrorPick(Sheet sh, Station pair, string pick, int year)
        {
            if (pair == null) return null;
            if (string.IsNullOrEmpty(pick) || pick == "empty") return "empty";
            if (!IsCode(pick))
            {
                foreach (var st in sh.Stations) { var op = st.Find(pick); if (op != null) return Rules.Mirror(pair, op)?.Id; }
                return null;
            }
            if (!TryParse(pick, out string fam, out string version, out int count)) return null;   // the carriage flag is the pair's own (NormalizeCarriage)
            foreach (var st in sh.Stations)   // the mirror of a part store is the pair's option part.mirror ("" = none)
            {
                var po = st.Find(version);
                if (po == null || po.Part == null) continue;
                var mo = po.Part.Mirror.Length > 0 ? pair.Find(po.Part.Mirror) : null;
                var mf = mo == null ? null : FamilyOf(pair, mo);
                return mf == null ? null : Code(mf.Family, mo.Id, 1);
            }
            var f = pair.FamilyFor(fam, version);
            if (f == null || f.Entry(count) == null) return null;
            if (!f.Versions.Exists(x => string.Equals(x, version, StringComparison.OrdinalIgnoreCase)))
                version = f.Versions.FirstOrDefault(x => string.Equals(x, OtherSide(version), StringComparison.OrdinalIgnoreCase)) ?? DefaultVersion(sh, f, year);
            return Code(fam, version, count);
        }

        /// Does the resolved pick of a station match a clears / conflict reference?
        public static bool Matches(Resolved r, string option, string family, int count)
        {
            if (r == null || r.IsEmpty) return false;
            if (!string.IsNullOrEmpty(option)) return (r.Stock != null && r.Stock.Id == option) || (r.Entry != null && (r.Entry.Option == option || r.Entry.StockOptions != null && r.Entry.StockOptions.Contains(option) && r.Entry.ReadyValue(r.Version) != null));
            return r.Fam != null && r.Fam.Family == family && r.Count == count;
        }

        /// Stations whose current picks overlap the pick `r` on station `st` (to be cleared): the pick's own clears list
        /// (count entries), the enforced overlap conflicts (stock options), and the other way round.
        public static List<string> Clears(Sheet sh, Station st, Resolved r, Func<Station, Resolved> current)
        {
            var l = new List<string>();
            if (r == null || r.IsEmpty) return l;
            void Add(string id) { if (id != st.Id && !l.Contains(id)) l.Add(id); }
            if (r.Entry != null)
                foreach (var c in r.Entry.Clears) { var other = sh.Find(c.Station); if (other != null && Matches(current(other), c.Option, c.Family, c.Count)) Add(other.Id); }
            string mine = r.Stock?.Id ?? r.Entry?.Option ?? "";
            if (mine.Length > 0)
                foreach (var c in sh.Conflicts)
                {
                    if (!c.Blocks) continue;
                    if (c.A == st.Id && c.AOption == mine) { var o = sh.Find(c.B); if (o != null && Matches(current(o), c.BOption, "", 0)) Add(o.Id); }
                    else if (c.B == st.Id && c.BOption == mine) { var o = sh.Find(c.A); if (o != null && Matches(current(o), c.AOption, "", 0)) Add(o.Id); }
                }
            // the other stations' own clears lists that name this pick
            foreach (var other in sh.Stations)
            {
                if (other == st || l.Contains(other.Id)) continue;
                var o = current(other);
                if (o?.Entry == null) continue;
                foreach (var c in o.Entry.Clears) if (c.Station == st.Id && Matches(r, c.Option, c.Family, c.Count)) { Add(other.Id); break; }
            }
            return l;
        }

        /// A version's label for messages (ALM's own name first, then the sheet's label, else the file name without its prefix).
        public static string ShortVersion(Sheet sh, StationFamily f, string store)
        {
            var alm = StoreNames.Active.Find(store);
            if (alm != null) return alm.Name;
            var v = f != null ? sh.FindSheetFamily(f.Family)?.Find(store) : null;
            if (v != null && v.Label.Length > 0) return v.Label;
            int u = store.IndexOf('_');
            return (u > 0 && u < store.Length - 1 ? store.Substring(u + 1) : store).ToUpperInvariant();
        }

        /// Short store name for squares ("AIM-54C"): ALM's own name, else the sheet's version label, else the file name without prefix.
        public static string ShortLabel(Sheet sh, Resolved r)
        {
            if (r == null || !r.Carries) return "";
            var alm = StoreNames.Active.Find(r.Version);
            if (alm != null) return alm.Name;
            var v = r.Fam != null ? sh.FindSheetFamily(r.Fam.Family)?.Find(r.Version) : null;
            if (v != null && v.Label.Length > 0) return v.Label;
            string s = r.Version; int u = s.IndexOf('_');
            return (u > 0 && u < s.Length - 1 ? s.Substring(u + 1) : s).ToUpperInvariant();
        }
    }
}
