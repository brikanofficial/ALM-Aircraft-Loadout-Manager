#nullable disable

namespace Alm.Core
{
    // An optional sub-model split per station at run time - the F-14 Phoenix pallets (the sheets
    // carry `parts[].split` for usn_f-14a, usn_f-14b and iriaf_f-14a). `split.by` "side": a wing-spanning rack / rail
    // sub-model split into its left and right halves (usmc_av-8b+, mm_av-8b_plus); with `split.beam` each half's removable beam
    // apart from its stub pylon (usaf_b-52g Pylons: the HSAB under the stub). No game types here: the game side (PalletSplit)
    // reads the Unity mesh, calls Islands.Find / Islands.Match (or MatchSides, BeamKeys) and shows the islands SplitRules.Shown names.

    /// One island (per-station split) or one side half (side split: every island of the mesh on that side of the centerline).
    public sealed class SplitIsland
    {
        public string Station = "", Member = "", Side = ""; public double[] Center = new double[3], Size = new double[3]; public int Triangles, Pieces;
        /// side split with a beam: the islands of this half's beam as the sheet recorded them (`beam_pieces`; 0 = not recorded)
        public int BeamPieces;
        /// side split: the sheet stations whose shown_when conditions show this half (those of its own side)
        public List<string> Stations = new List<string>();
        /// what the plugin shows / hides by: the owning station, or the side "L" / "R" of a half
    }
    public sealed class SplitLod { public int Lod; public string Mesh = ""; public int Triangles; public List<SplitIsland> Islands = new List<SplitIsland>(); }

    /// FORMAT section 5 `split`: the islands of the sub-model's own mesh per LOD (mesh-local game units), `readable` (the base game
    /// keeps the mesh CPU-readable) and `donor` (a readable mesh with identical vertices and triangles, when it is not).
    /// `gpu_readback` true = not readable and no donor: the plugin rebuilds a readable copy from the graphics card's buffers.
    public sealed class PartSplit
    {
        public string Mesh = "", Resource = "", DonorResource = "", DonorMesh = ""; public bool Readable = true; public double Weld = 1e-6;
        public bool GpuReadback;
        /// "island" (F-14 pallets: one island per station) or "side" (AV-8B+ racks / rails: one half per wing)
        public string By = "island";
        public bool BySide => By == "side";
        /// Side split `beam.top` (mesh-local game units): an island of a half whose box top (max y) is at or below it belongs to
        /// that half's removable beam (mesh key side + Beam), the others to its pylon (key "L" / "R"). NaN = no beam.
        public double BeamTop = double.NaN;
        public bool HasBeam => BySide && !double.IsNaN(BeamTop);
        /// Suffix of a half's beam key ("L:beam") and of the parts_hide entry of a pick that hides its half's beam ("<part name>:beam")
        public const string Beam = ":beam";
        public List<SplitLod> Lods = new List<SplitLod>();
        public List<string> Stations => Lods.Count == 0 ? new List<string>() : Lods[0].Islands.Select(i => i.Station).ToList();

        public static PartSplit Parse(object o)
        {
            if (!(o is Dictionary<string, object>)) return null;
            var s = new PartSplit { Mesh = Json.S(o, "mesh"), Resource = Json.S(o, "resource"), Weld = Json.D(o, "weld", 1e-6), By = Json.S(o, "by", "island") };
            s.Readable = !(Json.Get(o, "readable") is bool b) || b;
            s.GpuReadback = Json.Get(o, "gpu_readback") is bool g && g;
            var donor = Json.Get(o, "donor");
            if (donor is Dictionary<string, object>) { s.DonorResource = Json.S(donor, "resource"); s.DonorMesh = Json.S(donor, "mesh"); }
            if (s.BySide && Json.Get(o, "beam") is Dictionary<string, object> beam) s.BeamTop = Json.D(beam, "top", double.NaN);
            foreach (var lo in Json.A(o, "lods"))
            {
                var l = new SplitLod { Lod = Json.I(lo, "lod"), Mesh = Json.S(lo, "mesh"), Triangles = Json.I(lo, "triangles") };
                if (s.BySide)
                {
                    foreach (var io in Json.A(lo, "halves"))
                    {
                        string side = Json.S(io, "side");
                        if (side != "L" && side != "R") continue;
                        l.Islands.Add(new SplitIsland { Side = side, Stations = Json.SL(io, "stations"), Center = Json.V3(io, "centre"), Size = Json.V3(io, "size"), Triangles = Json.I(io, "triangles"), Pieces = Json.I(io, "pieces"), BeamPieces = Json.I(io, "beam_pieces") });
                    }
                    if (l.Islands.Count != 2 || l.Islands[0].Side == l.Islands[1].Side) l.Islands.Clear();
                }
                else
                    foreach (var io in Json.A(lo, "islands"))
                        l.Islands.Add(new SplitIsland { Station = Json.S(io, "station"), Member = Json.S(io, "member"), Center = Json.V3(io, "centre"), Size = Json.V3(io, "size"), Triangles = Json.I(io, "triangles") });
                if (l.Islands.Count > 0) s.Lods.Add(l);
            }
            return s.Lods.Count > 0 ? s : null;
        }
    }

    public static class Islands
    {
        /// Triangle groups connected through shared vertex POSITIONS (welded within `weld`): per group the triangle numbers
        /// (index / 3), groups ordered by their first triangle. Unity splits vertices at UV / normal seams, so connectivity by
        /// index alone would cut an island into pieces.
        public static List<List<int>> Find(IList<double[]> vertices, IList<int> triangles, double weld)
        {
            var key = new Dictionary<(long, long, long), int>();
            var wid = new int[vertices.Count];
            for (int i = 0; i < vertices.Count; i++)
            {
                var v = vertices[i];
                var k = ((long)Math.Round(v[0] / weld), (long)Math.Round(v[1] / weld), (long)Math.Round(v[2] / weld));
                if (!key.TryGetValue(k, out int id)) { id = key.Count; key[k] = id; }
                wid[i] = id;
            }
            var parent = Enumerable.Range(0, key.Count).ToArray();
            int Root(int a) { while (parent[a] != a) { parent[a] = parent[parent[a]]; a = parent[a]; } return a; }
            int n = triangles.Count / 3;
            for (int t = 0; t < n; t++)
            {
                int a = Root(wid[triangles[3 * t]]);
                for (int c = 1; c < 3; c++) { int b = Root(wid[triangles[3 * t + c]]); if (a != b) parent[b] = a; }
            }
            var groups = new Dictionary<int, List<int>>();
            var order = new List<int>();
            for (int t = 0; t < n; t++)
            {
                int r = Root(wid[triangles[3 * t]]);
                if (!groups.TryGetValue(r, out var g)) { groups[r] = g = new List<int>(); order.Add(r); }
                g.Add(t);
            }
            return order.Select(r => groups[r]).ToList();
        }

        /// Box center of an island's vertices.
        public static double[] Center(IList<double[]> vertices, IList<int> triangles, List<int> island)
        {
            var lo = new[] { double.MaxValue, double.MaxValue, double.MaxValue }; var hi = new[] { double.MinValue, double.MinValue, double.MinValue };
            foreach (int t in island)
                for (int c = 0; c < 3; c++)
                {
                    var v = vertices[triangles[3 * t + c]];
                    for (int k = 0; k < 3; k++) { lo[k] = Math.Min(lo[k], v[k]); hi[k] = Math.Max(hi[k], v[k]); }
                }
            return new[] { (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2 };
        }

        /// Box (low, high corner) of an island's vertices.
        public static (double[] Lo, double[] Hi) Box(IList<double[]> vertices, IList<int> triangles, List<int> island)
        {
            var lo = new[] { double.MaxValue, double.MaxValue, double.MaxValue }; var hi = new[] { double.MinValue, double.MinValue, double.MinValue };
            foreach (int t in island)
                for (int c = 0; c < 3; c++)
                {
                    var v = vertices[triangles[3 * t + c]];
                    for (int k = 0; k < 3; k++) { lo[k] = Math.Min(lo[k], v[k]); hi[k] = Math.Max(hi[k], v[k]); }
                }
            return (lo, hi);
        }

        /// Side split: the side ("L" / "R") of each found island by the x of its box center, checked against the sheet's two
        /// halves - every island off the centerline (|x| > 0.02 m), the number of islands per side as recorded (when recorded) and the
        /// union box center of each side within a quarter of the distance between the two halves' centers. Null = refused (the part
        /// stays whole).
        public static List<string> MatchSides(List<(double[] Lo, double[] Hi)> boxes, SplitLod lod)
        {
            if (lod == null || lod.Islands.Count != 2 || boxes.Count == 0) return null;
            const double centerTol = 0.02 / 67.2;
            var keys = new List<string>();
            var lo = new Dictionary<string, double[]>(); var hi = new Dictionary<string, double[]>(); var n = new Dictionary<string, int>();
            foreach (var (l, h) in boxes)
            {
                double cx = (l[0] + h[0]) / 2;
                if (Math.Abs(cx) <= centerTol) return null;
                string side = cx < 0 ? "L" : "R";
                keys.Add(side);
                if (!lo.ContainsKey(side)) { lo[side] = (double[])l.Clone(); hi[side] = (double[])h.Clone(); n[side] = 0; }
                for (int k = 0; k < 3; k++) { lo[side][k] = Math.Min(lo[side][k], l[k]); hi[side][k] = Math.Max(hi[side][k], h[k]); }
                n[side]++;
            }
            double gap = Dist(lod.Islands[0].Center, lod.Islands[1].Center);
            foreach (var half in lod.Islands)
            {
                if (!lo.ContainsKey(half.Side)) return null;
                if (half.Pieces > 0 && n[half.Side] != half.Pieces) return null;
                var c = new[] { (lo[half.Side][0] + hi[half.Side][0]) / 2, (lo[half.Side][1] + hi[half.Side][1]) / 2, (lo[half.Side][2] + hi[half.Side][2]) / 2 };
                if (Dist(c, half.Center) > gap / 4) return null;
            }
            return keys;
        }

        /// Side split with a beam: MatchSides' keys (`owner`, one per island of `boxes`) with each half's beam islands - box top
        /// (max y) at or below split.BeamTop, within the weld - re-keyed side + ":beam". Null = refused (the beam stays with its
        /// pylon): a half without a pylon or a beam island, or a beam island count other than its recorded beam_pieces. `why` =
        /// the counts of the refused halves. No beam: `owner` as it is.
        public static List<string> BeamKeys(List<(double[] Lo, double[] Hi)> boxes, List<string> owner, PartSplit split, SplitLod lod) => BeamKeys(boxes, owner, split, lod, out _);

        public static List<string> BeamKeys(List<(double[] Lo, double[] Hi)> boxes, List<string> owner, PartSplit split, SplitLod lod, out string why)
        {
            why = "";
            if (owner == null || split == null || !split.HasBeam) return owner;
            if (boxes == null || boxes.Count != owner.Count || lod == null || lod.Islands.Count == 0) { why = "islands not matched"; return null; }
            var keys = owner.Select((k, i) => boxes[i].Hi[1] <= split.BeamTop + split.Weld ? k + PartSplit.Beam : k).ToList();
            var bad = new List<string>();
            foreach (var half in lod.Islands)
            {
                int beam = keys.Count(k => k == half.Side + PartSplit.Beam), pylon = keys.Count(k => k == half.Side);
                if (beam == 0 || pylon == 0 || (half.BeamPieces > 0 && beam != half.BeamPieces))
                    bad.Add(half.Side + ": " + pylon + " pylon + " + beam + " beam islands" + (half.BeamPieces > 0 ? ", sheet " + half.BeamPieces + " beam" : ""));
            }
            if (bad.Count == 0) return keys;
            why = string.Join("; ", bad);
            return null;
        }

        static double Dist(double[] a, double[] b) => Math.Sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2]));

        /// The sheet's station for each found island, matched by box center; null unless the match is one-to-one and every center
        /// lies within a quarter of the smallest distance between the sheet's islands (a mirrored or different mesh is refused).
        public static List<string> Match(List<double[]> centers, SplitLod lod)
        {
            if (lod == null || centers.Count != lod.Islands.Count || centers.Count == 0) return null;
            double gap = double.MaxValue;
            for (int i = 0; i < lod.Islands.Count; i++)
                for (int j = i + 1; j < lod.Islands.Count; j++) gap = Math.Min(gap, Dist(lod.Islands[i].Center, lod.Islands[j].Center));
            double tol = gap == double.MaxValue ? 1e-3 : gap / 4;
            var r = new List<string>();
            foreach (var c in centers)
            {
                var best = lod.Islands.OrderBy(i => Dist(i.Center, c)).First();
                if (Dist(best.Center, c) > tol) return null;
                r.Add(best.Station);
            }
            return r.Distinct().Count() == r.Count ? r : null;
        }
    }

    /// What happened to each split part of one spawned aircraft - split from the mesh's CPU copy, from a donor mesh, from a
    /// GPU read-back, or left whole (with the reason) - for one log line per aircraft and loadout.
    public sealed class SplitSummary
    {
        public const string Cpu = "CPU", Donor = "donor", Gpu = "GPU readback", Whole = "whole";
        public static readonly string[] Kinds = { Cpu, Donor, Gpu, Whole };
        readonly SortedDictionary<string, (string Kind, string Note)> _parts = new SortedDictionary<string, (string, string)>(StringComparer.Ordinal);
        public void Set(string part, string kind, string note = "") => _parts[part] = (kind, note ?? "");
        public bool Has(string part) => _parts.ContainsKey(part);
        public int Count(string kind) => _parts.Values.Count(v => v.Kind == kind);
        public int Total => _parts.Count;

        /// "Split parts of <aircraft> (loadout "<loadout>"): CPU 1, donor 0, GPU readback 2, whole 1 | whole: P (reason) | notes: Q (note)"
        public string Text(string aircraft, string loadout)
        {
            var sb = new System.Text.StringBuilder();
            sb.Append("Split parts of ").Append(aircraft).Append(" (loadout \"").Append(loadout).Append("\"): ");
            sb.Append(string.Join(", ", Kinds.Select(k => k + " " + Count(k))));
            var whole = _parts.Where(kv => kv.Value.Kind == Whole).Select(kv => kv.Key + " (" + kv.Value.Note + ")").ToList();
            if (whole.Count > 0) sb.Append(" | whole: ").Append(string.Join("; ", whole));
            var split = _parts.Where(kv => kv.Value.Kind != Whole).Select(kv => kv.Key + " " + kv.Value.Kind + (kv.Value.Note.Length > 0 ? " (" + kv.Value.Note + ")" : "")).ToList();
            if (split.Count > 0) sb.Append(" | split: ").Append(string.Join("; ", split));
            return sb.ToString();
        }
    }

    public static class SplitRules
    {
        /// Per split part, the keys of the islands that show for a custom loadout: per-station split - the stations whose own
        /// `shown_when` conditions hold (for the pallets: the station carries any store); side split - the sides "L" / "R"
        /// with a holding `shown_when` condition of a station of that half's own station set, and with a `beam` the beam key
        /// "L:beam" / "R:beam" of every shown half unless a pick on one of that half's stations hides it (parts_hide
        /// "<part name>:beam": an ALM rack hangs there instead; the stub pylon stays). Empty when the sheet has no split
        /// part, or when the picks are exactly the base stock loadout's (then it looks like stock: whole part).
        public static Dictionary<string, HashSet<string>> Shown(Sheet sheet, LoadoutDef def, StockPreset basePreset, Dictionary<string, PartPick> loaded)
        {
            var r = new Dictionary<string, HashSet<string>>(StringComparer.Ordinal);
            if (sheet == null || def == null || loaded == null) return r;
            bool same = basePreset != null && Editor.SamePicks(sheet, def, basePreset);
            if (same && sheet.PartStores == null) return r;
            foreach (var p in sheet.Parts)
            {
                if (p.Split == null) continue;
                // In an unchanged copy of a stock loadout only a pod pair that is a part store follows its picks (one pod picked,
                // one half shown); every other part looks like stock (the whole part)
                if (same)
                {
                    if (!(p.Split.BySide && p.IsPartStoreRule && p.Split.Lods.Count > 0)) continue;
                    int on = p.Split.Lods[0].Islands.Count(h => p.ShownWhen.Exists(c => h.Stations.Contains(c.Station) && c.Holds(loaded)));
                    if (on == 0 || on == p.Split.Lods[0].Islands.Count) continue;   // no pod (the hide list has it) or both: the whole part
                }
                var set = new HashSet<string>(StringComparer.Ordinal);
                if (p.Split.BySide)
                {
                    // A half follows its own wing only for a rule that shows the part by its shown_when conditions alone (mode
                    // shown_when, default hidden - the only rules the generator splits); any other rule that leaves the part visible
                    // shows both halves (the whole part)
                    bool pure = p.Mode == "shown_when" && p.DefaultHidden;
                    if (!pure && !p.HiddenFor(loaded, basePreset?.Hide)) { set.Add("L"); set.Add("R"); }
                    else
                        foreach (var half in p.Split.Lods[0].Islands)
                            if (p.ShownWhen.Exists(c => half.Stations.Contains(c.Station) && c.Holds(loaded))) set.Add(half.Side);
                    if (p.Split.HasBeam)
                    {
                        string hides = p.Name + PartSplit.Beam;
                        foreach (var half in p.Split.Lods[0].Islands)
                            if (set.Contains(half.Side) && !half.Stations.Exists(st => loaded.TryGetValue(st, out var pk) && pk?.Hide != null && pk.Hide.Contains(hides)))
                                set.Add(half.Side + PartSplit.Beam);
                    }
                }
                else
                    foreach (var st in p.Split.Stations)
                        if (p.ShownWhen.Exists(c => c.Station == st && c.Holds(loaded))) set.Add(st);
                r[p.Name] = set;
            }
            return r;
        }
    }
}
