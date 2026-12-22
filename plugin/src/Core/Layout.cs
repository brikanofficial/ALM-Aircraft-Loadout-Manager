#nullable disable
namespace Alm.Core
{
    // FORMAT 2 revision 7 (FORMAT.md 13): the compact row and the internal-stores data.

    /// One square of the row: a main station with its side slots, the Bay square or the Buoys square.
    public sealed class RowItem
    {
        public string Kind = "station", Station = "", Short = "", Side = "C";
        public List<string> Slots = new List<string>();
        /// Stations shown as this ONE square (Station first), e.g. the F-14's "L2/3"; empty = just Station.
        /// Each store keeps its own station; loading one empties the others (Editor.Pick).
        public List<string> Merged = new List<string>();
        /// the merged square's name ("Left 2/3"); "" = the station's own name
        public string Name = "";
        /// revision 8: rocket pods drawn as side slots after Slots
        public List<string> Pods = new List<string>();
    }

    /// Revision 8: single-rocket tubes chained at one spot = ONE pod; a choice fills every tube at once.
    public sealed class PodChoice { public string Name = "", Store = ""; public Dictionary<string, string> Picks = new Dictionary<string, string>(StringComparer.Ordinal); }
    public sealed class RocketPod
    {
        public string Id = "", Short = "", Side = "", Main = "";
        public List<string> Stations = new List<string>();
        public List<PodChoice> Choices = new List<PodChoice>();
    }

    public sealed class BayAccept { public string Family = ""; public List<int> Counts = new List<int>(); public int Max => Counts.Count == 0 ? 0 : Counts.Max(); }

    /// An internal-stores position (a bay station, or a station crowded at one spot): takes ONE family at a time, in one of its counts.
    public sealed class BayPosition
    {
        public string Station = "", Short = ""; public double X, Y, Z; public int MapRow, MapCol;
        /// revision 8: "bay" (a bay station) or "rack" (a multi-station rack / dispenser group crowded at one spot)
        public string Kind = "bay";
        /// revision 9: the stack column this position is a level of ("" = a single position)
        public string Column = "";
        public List<BayAccept> Accepts = new List<BayAccept>();
        public BayAccept Find(string family) { foreach (var a in Accepts) if (a.Family == family) return a; return null; }
        public int MaxUnits => Accepts.Count == 0 ? 1 : Accepts.Max(a => Math.Max(1, a.Max));
    }

    /// Revision 9: positions at the same x / z on different heights. One store type per column; every level that
    /// takes the store loads together (pairs on a two-level bay).
    public sealed class StackColumn { public string Id = ""; public List<string> Stations = new List<string>(); }

    /// The bay (or buoy) part of one or more stock presets: picks on internal stations only.
    public sealed class InternalPreset
    {
        public string Name = ""; public List<string> Loadouts = new List<string>();
        /// the stock loadout names behind it (for display; set by Editor.OfferedInternal)
        public List<string> Names = new List<string>();
        public Dictionary<string, string> Picks = new Dictionary<string, string>(StringComparer.Ordinal);
    }

    public sealed class SheetLayout
    {
        public List<RowItem> Row = new List<RowItem>();
        public bool BuoysUnderBay;
        public List<BayPosition> Bay = new List<BayPosition>();
        public List<InternalPreset> BayPresets = new List<InternalPreset>(), BuoyPresets = new List<InternalPreset>();
        public List<string> BuoyStations = new List<string>();
        /// revision 8: rocket pods and the pop-up's tab label ("Bomb bay", "Bomb rack", "Bomb bay / rack")
        public List<RocketPod> Pods = new List<RocketPod>();
        public string BayLabel = "Bomb bay";
        /// revision 9: stack columns (top level first)
        public List<StackColumn> Columns = new List<StackColumn>();
        public StackColumn FindColumn(string id) { foreach (var c in Columns) if (c.Id == id) return c; return null; }
        public RocketPod FindPod(string id) { foreach (var p in Pods) if (p.Id == id) return p; return null; }
        public RocketPod PodOf(string station) { foreach (var p in Pods) if (p.Stations.Contains(station)) return p; return null; }
        /// true = read from a revision-7 sheet; false = derived by the plugin (older sheet: every row station a main, no slots)
        public bool FromSheet;
        public bool HasBay => Bay.Count > 0;
        public BayPosition FindBay(string station) { foreach (var p in Bay) if (p.Station == station) return p; return null; }
        /// The stations shown together with this one as one square (itself included), or just itself.
        public List<string> MergeSet(string station)
        {
            foreach (var r in Row) if (r.Merged.Count > 1 && r.Merged.Contains(station)) return r.Merged;
            return new List<string> { station };
        }

        /// "Left 7" -> "L7", "Center" -> "C", "Center 2" -> "C2", "Bay 3" -> "B3" (the generator's short_name).
        public static string ShortName(string name)
        {
            name = (name ?? "").Trim();
            foreach (var (word, letter) in new[] { ("Left", "L"), ("Right", "R"), ("Centre", "C"), ("Center", "C"), ("Bay", "B") })
                if (name.StartsWith(word, StringComparison.OrdinalIgnoreCase))
                {
                    string rest = name.Substring(word.Length).Trim();
                    if (rest.Length == 0 || rest.All(char.IsDigit)) return letter + rest;
                }
            if (name.StartsWith("Buoys ", StringComparison.OrdinalIgnoreCase) && name.Length > 6) return "SB" + char.ToUpperInvariant(name[6]);
            return name;
        }

        internal static SheetLayout Parse(object lo, Sheet sh)
        {
            var l = new SheetLayout { FromSheet = true, BuoysUnderBay = Json.B(lo, "buoys_under_bay") };
            foreach (var po in Json.A(lo, "pods"))
            {
                var pod = new RocketPod { Id = Json.S(po, "id"), Short = Json.S(po, "short"), Side = Json.S(po, "side"), Main = Json.S(po, "main"), Stations = Json.SL(po, "stations") };
                pod.Stations = pod.Stations.Where(id => sh.Find(id) != null).ToList();
                foreach (var co in Json.A(po, "choices"))
                {
                    var c = new PodChoice { Name = Json.S(co, "name"), Store = Json.S(co, "store") };
                    foreach (var pk in Json.A(co, "picks")) { var st = sh.Find(Json.S(pk, "station")); string oid = Json.S(pk, "option"); if (st != null && st.Find(oid) != null) c.Picks[st.Id] = oid; }
                    if (c.Picks.Count == pod.Stations.Count && c.Picks.Count > 0) pod.Choices.Add(c);
                }
                if (pod.Id.Length > 0 && pod.Stations.Count > 0 && pod.Choices.Count > 0) l.Pods.Add(pod);
            }
            string label = Json.S(lo, "bay_label");
            if (label.Length > 0) l.BayLabel = label;
            foreach (var ro in Json.A(lo, "row"))
            {
                var r = new RowItem { Kind = Json.S(ro, "kind", "station"), Station = Json.S(ro, "station"), Short = Json.S(ro, "short"), Side = Json.S(ro, "side", "C"), Slots = Json.SL(ro, "slots"), Pods = Json.SL(ro, "pods"),
                                      Merged = Json.SL(ro, "merged"), Name = Json.S(ro, "name") };
                if (r.Kind == "station" && sh.Find(r.Station) == null) { sh.Problems.Add("layout: unknown station " + r.Station); continue; }
                r.Slots = r.Slots.Where(id => sh.Find(id) != null).ToList();
                r.Merged = r.Merged.Where(id => sh.Find(id) != null).ToList();
                if (r.Merged.Count < 2 || r.Merged[0] != r.Station) r.Merged = new List<string>();
                r.Pods = r.Pods.Where(id => l.FindPod(id) != null).ToList();
                l.Row.Add(r);
            }
            var bay = Json.Get(lo, "bay");
            foreach (var po in Json.A(bay, "positions"))
            {
                var p = new BayPosition { Station = Json.S(po, "station"), Short = Json.S(po, "short"), Kind = Json.S(po, "kind", "bay"), Column = Json.S(po, "column"), X = Json.D(po, "x_m"), Y = Json.D(po, "y_m"), Z = Json.D(po, "z_m"), MapRow = Json.I(po, "map_row"), MapCol = Json.I(po, "map_col") };
                if (sh.Find(p.Station) == null) continue;
                foreach (var ao in Json.A(po, "accepts"))
                {
                    var a = new BayAccept { Family = Json.S(ao, "family") };
                    foreach (var c in Json.A(ao, "counts")) if (c is double d && d >= 1) a.Counts.Add((int)Math.Round(d));
                    if (a.Family.Length > 0 && a.Counts.Count > 0) p.Accepts.Add(a);
                }
                l.Bay.Add(p);
            }
            l.BayPresets = Presets(Json.A(bay, "presets"), sh);
            if (Json.Get(bay, "columns") is List<object> cl)
                foreach (var co in cl)
                {
                    var c = new StackColumn { Id = Json.S(co, "id"), Stations = Json.SL(co, "stations").Where(id => l.FindBay(id) != null).ToList() };
                    if (c.Id.Length > 0 && c.Stations.Count > 1) l.Columns.Add(c);
                }
            else l.DetectColumns();   // revision < 9: the plugin finds them itself
            foreach (var p in l.Bay) if (p.Column.Length > 0 && l.FindColumn(p.Column) == null) p.Column = "";
            var buoys = Json.Get(lo, "buoys");
            l.BuoyStations = Json.SL(buoys, "stations").Where(id => sh.Find(id) != null).ToList();
            l.BuoyPresets = Presets(Json.A(buoys, "presets"), sh);
            l.Complete(sh);
            return l;
        }

        static List<InternalPreset> Presets(List<object> list, Sheet sh)
        {
            var r = new List<InternalPreset>();
            foreach (var po in list)
            {
                var p = new InternalPreset { Name = Json.S(po, "name"), Loadouts = Json.SL(po, "loadouts") };
                foreach (var pk in Json.A(po, "picks"))
                {
                    var st = sh.Find(Json.S(pk, "station")); string oid = Json.S(pk, "option");
                    if (st != null && st.Find(oid) != null) p.Picks[st.Id] = oid;
                }
                if (p.Picks.Count > 0) r.Add(p);
            }
            return r;
        }

        /// Robustness: every station that is edited one by one appears in the row (as a main when the sheet forgot it).
        void Complete(Sheet sh)
        {
            var shown = new HashSet<string>(Row.SelectMany(r => r.Slots.Append(r.Station).Concat(r.Merged)), StringComparer.Ordinal);
            foreach (var p in Bay) shown.Add(p.Station);
            // a pod whose main is gone: under the nearest main of its side; its tubes are shown through the pod
            foreach (var pod in Pods)
            {
                if (!Row.Exists(r => r.Pods.Contains(pod.Id)))
                {
                    var host = Row.Where(r => r.Kind == "station" && sh.Find(r.Station) is Station m && (m.Side == pod.Side || pod.Side.Length == 0)).OrderBy(r => r.Station == pod.Main ? 0 : 1).FirstOrDefault();
                    if (host != null) host.Pods.Add(pod.Id);
                }
                foreach (var id in pod.Stations) shown.Add(id);
            }
            foreach (var st in sh.RowStations)
                if (!shown.Contains(st.Id))
                {
                    int at = Row.FindIndex(r => r.Kind == "station" && sh.Find(r.Station) is Station m && m.Order > st.Order);
                    var item = new RowItem { Station = st.Id, Short = st.Short.Length > 0 ? st.Short : ShortName(st.Name), Side = st.Side };
                    if (at < 0) Row.Add(item); else Row.Insert(at, item);
                }
            if (sh.Buoys.HasPool && !Row.Exists(r => r.Kind == "buoys") && !(HasBay && BuoysUnderBay))
            {
                if (HasBay) BuoysUnderBay = true;
                else Row.Insert(CenterIndex(sh), new RowItem { Kind = "buoys", Short = "Buoys" });
            }
            if (HasBay && !Row.Exists(r => r.Kind == "bay")) Row.Insert(CenterIndex(sh), new RowItem { Kind = "bay", Short = "Bay" });
        }

        int CenterIndex(Sheet sh)
        {
            int i = Row.FindIndex(r => r.Kind != "station" || (sh.Find(r.Station)?.Side ?? "C") != "L");
            return i < 0 ? Row.Count : i;
        }

        /// Older sheets (revision < 7): every row station is a main in sheet order, bay stations are the internal positions.
        internal static SheetLayout Derive(Sheet sh)
        {
            var l = new SheetLayout();
            foreach (var st in sh.RowStations.OrderBy(s => s.Order))
                l.Row.Add(new RowItem { Station = st.Id, Short = ShortName(st.Name), Side = st.Side });
            var bays = sh.Stations.Where(s => s.IsBay).ToList();
            foreach (var st in bays)
            {
                var p = new BayPosition { Station = st.Id, Short = ShortName(st.Name), X = st.PosM[0], Y = st.PosM[1], Z = st.PosM[2] };
                foreach (var f in st.Families)
                {
                    var counts = f.OfferedCounts.ToList();
                    if (counts.Count == 0) counts = f.Options.Select(id => st.Find(id)).Where(o => o != null).Select(o => Math.Max(1, o.FamilyCount > 0 ? o.FamilyCount : o.Count)).Distinct().OrderBy(n => n).ToList();
                    if (counts.Count == 0) counts.Add(1);
                    p.Accepts.Add(new BayAccept { Family = f.Family, Counts = counts });
                }
                l.Bay.Add(p);
            }
            // map rows: one per fore-aft position (0.15 m), front first; left to right, upper first at equal x
            var rows = new List<List<BayPosition>>();
            foreach (var p in l.Bay.OrderByDescending(p => p.Z))
            {
                if (rows.Count > 0 && Math.Abs(rows[rows.Count - 1][0].Z - p.Z) <= 0.15) rows[rows.Count - 1].Add(p); else rows.Add(new List<BayPosition> { p });
            }
            for (int r = 0; r < rows.Count; r++)
            {
                var row = rows[r].OrderBy(p => Math.Round(p.X, 2)).ThenByDescending(p => p.Y).ToList();
                for (int c = 0; c < row.Count; c++) { row[c].MapRow = r; row[c].MapCol = c; }
            }
            l.Bay = l.Bay.OrderBy(p => p.MapRow).ThenBy(p => p.MapCol).ToList();
            l.BuoyStations = sh.Stations.Where(s => s.IsBuoy).Select(s => s.Id).ToList();
            l.BayPresets = PresetsFrom(sh, new HashSet<string>(bays.Select(s => s.Id)));
            l.BuoyPresets = PresetsFrom(sh, new HashSet<string>(l.BuoyStations));
            l.BuoysUnderBay = l.HasBay && sh.Buoys.HasPool;
            l.DetectColumns();
            l.Complete(sh);
            return l;
        }

        /// Stack columns from the positions (the generator's stack_columns): same x within 0.05 m and z within 0.10 m, levels at
        /// least 0.10 m apart in height; top level first.
        public void DetectColumns()
        {
            Columns.Clear();
            var used = new HashSet<string>(StringComparer.Ordinal);
            foreach (var a in Bay)
            {
                if (used.Contains(a.Station)) continue;
                var col = Bay.Where(b => !used.Contains(b.Station) && Math.Abs(b.X - a.X) < 0.05 && Math.Abs(b.Z - a.Z) < 0.10).ToList();
                if (col.Count < 2 || col.Max(b => b.Y) - col.Min(b => b.Y) < 0.10) continue;
                col = col.OrderByDescending(b => b.Y).ToList();
                var c = new StackColumn { Id = "K" + (Columns.Count + 1), Stations = col.Select(b => b.Station).ToList() };
                foreach (var b in col) { used.Add(b.Station); b.Column = c.Id; }
                Columns.Add(c);
            }
        }

        /// The stock presets' parts on the given stations, duplicates merged, in stock order (the generator's internal_presets).
        public static List<InternalPreset> PresetsFrom(Sheet sh, HashSet<string> ids)
        {
            var r = new List<InternalPreset>(); var keys = new List<string>(); var names = new List<List<string>>();
            foreach (var p in sh.Presets)
            {
                var part = p.Picks.Where(kv => ids.Contains(kv.Key) && kv.Value != "empty").OrderBy(kv => kv.Key, StringComparer.Ordinal).ThenBy(kv => kv.Value, StringComparer.Ordinal).ToList();
                if (part.Count == 0) continue;
                string key = string.Join(";", part.Select(kv => kv.Key + "=" + kv.Value));
                int i = keys.IndexOf(key);
                string label = p.Name;
                if (i >= 0) { if (!names[i].Contains(label)) names[i].Add(label); r[i].Loadouts.Add(p.Key); continue; }   // revision 8: no nation suffix
                keys.Add(key); names.Add(new List<string> { label });
                var e = new InternalPreset { Loadouts = { p.Key } };
                foreach (var kv in part) e.Picks[kv.Key] = kv.Value;
                r.Add(e);
            }
            for (int i = 0; i < r.Count; i++) r[i].Name = string.Join(" / ", names[i].Take(3)) + (names[i].Count > 3 ? " +" + (names[i].Count - 3) : "");
            return r;
        }
    }
}
