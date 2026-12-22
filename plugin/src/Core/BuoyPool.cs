#nullable disable
using System.Globalization;
using System.Text;

namespace Alm.Core
{
    public sealed class BuoyAssignment
    {
        public BuoyAnchor Anchor; public string Store; public List<BuoyChute> Chutes = new List<BuoyChute>();
        /// "<key>Positions" / "<key>Rotations" values for the anchor's weapon system section
        public string Positions, Rotations;
    }

    public sealed class DealResult
    {
        public string Error;
        public List<BuoyAssignment> Assignments = new List<BuoyAssignment>();
        public int Used;
    }

    /// Sonobuoy chutes are one pool. The game loads one store type per hardpoint station and places one store per
    /// entry of the station's position group, so each buoy type gets one station ("anchor") and a position group
    /// holding exactly as many chutes as buoys were asked for. A chute keeps its place in the airframe: its
    /// position is re-expressed relative to the anchor station it is dealt to.
    public static class BuoyPool
    {
        /// Same store on several rows = one type.
        public static List<BuoySlot> Merge(IEnumerable<BuoySlot> slots)
        {
            var r = new List<BuoySlot>();
            foreach (var s in slots)
            {
                if (s == null || s.Count <= 0 || string.IsNullOrEmpty(s.Store)) continue;
                var e = r.Find(x => string.Equals(x.Store, s.Store, StringComparison.OrdinalIgnoreCase));
                if (e != null) e.Count += s.Count; else r.Add(s.Clone());
            }
            return r;
        }

        /// Extra stations (spares) that can carry a buoy type with these picks, in the given order: not a stock buoy
        /// station, not a game station a picked store uses, not on a sheet row that carries a store. Borrowed anchors are
        /// returned without an Id, so they never count as loaded for the part rules.
        public static List<BuoyAnchor> FreeExtras(Sheet sheet, IDictionary<string, string> picks, IEnumerable<BuoyAnchor> candidates)
        {
            var used = new HashSet<(int, int)>();
            foreach (var kv in picks)
            {
                var st = sheet.Find(kv.Key);
                if (st == null || (st.IsBuoy && sheet.Buoys.HasPool)) continue;
                var rp = Picking.Resolve(sheet, st, kv.Value, Rules.NoYear);   // stock option or count entry: its game station
                if (!rp.IsEmpty) used.Add((rp.System, rp.GameStation));
            }
            var r = new List<BuoyAnchor>();
            foreach (var a in candidates)
            {
                if (a == null || used.Contains((a.System, a.Station))) continue;
                if (sheet.Buoys.Stations.Exists(b => b.System == a.System && b.Station == a.Station)) continue;
                if (a.SheetStation.Length > 0 && picks.TryGetValue(a.SheetStation, out var o) && !string.IsNullOrEmpty(o) && o != "empty") continue;
                if (r.Exists(x => x.System == a.System && x.Station == a.Station)) continue;
                r.Add(a.Id.Length == 0 ? a : new BuoyAnchor { Parent = a.Parent, SheetStation = a.SheetStation, System = a.System, Station = a.Station, Position = a.Position, Rotation = a.Rotation });
            }
            return r;
        }

        /// The sheet's spare stations (revision 4) in the order to borrow them: those with the stock buoy stations'
        /// parent first (a parented station moves and hides with its part), otherwise as listed (unused ones first).
        public static List<BuoyAnchor> OrderedSpares(BuoyData b)
        {
            var parents = new HashSet<string>(b.Stations.Select(s => s.Parent ?? ""), StringComparer.OrdinalIgnoreCase);
            return b.Spare.Where(s => parents.Contains(s.Parent ?? "")).Concat(b.Spare.Where(s => !parents.Contains(s.Parent ?? ""))).ToList();
        }

        public static int Total(IEnumerable<BuoySlot> slots) { int n = 0; foreach (var s in slots) if (s != null && s.Count > 0 && !string.IsNullOrEmpty(s.Store)) n += s.Count; return n; }

        public static DealResult Deal(IList<BuoyChute> pool, IEnumerable<BuoySlot> slots, IList<BuoyAnchor> anchors)
        {
            var res = new DealResult();
            var want = Merge(slots);
            res.Used = Total(want);
            if (res.Used > pool.Count) { res.Error = "Buoys: " + res.Used + " asked for, the aircraft has " + pool.Count + " chutes."; return res; }
            if (want.Count > anchors.Count) { res.Error = "Buoys: " + want.Count + " types, this aircraft can carry " + anchors.Count + " at once."; return res; }
            int next = 0;
            for (int i = 0; i < want.Count; i++)
            {
                var a = new BuoyAssignment { Anchor = anchors[i], Store = want[i].Store };
                for (int k = 0; k < want[i].Count; k++) a.Chutes.Add(pool[next++]);
                var pos = new StringBuilder(); var rot = new StringBuilder();
                foreach (var c in a.Chutes)
                {
                    var p = Rebase(c.Position, a.Anchor.Position, a.Anchor.Rotation);
                    if (pos.Length > 0) { pos.Append('|'); rot.Append('|'); }
                    pos.Append(V(p));
                    rot.Append(V(new[] { c.Rotation[0] - a.Anchor.Rotation[0], c.Rotation[1] - a.Anchor.Rotation[1], c.Rotation[2] - a.Anchor.Rotation[2] }));
                }
                a.Positions = pos.ToString(); a.Rotations = rot.ToString();
                res.Assignments.Add(a);
            }
            return res;
        }

        static string N(double d)
        {
            d = Math.Round(d, 6);
            if (d == 0) d = 0;   // no "-0"
            return d.ToString("0.######", CultureInfo.InvariantCulture);
        }
        public static string V(double[] v) => N(v[0]) + "," + N(v[1]) + "," + N(v[2]);

        /// The game places a store at  station + Euler(stationRotation) * p ; this returns p for a wanted
        /// unit-frame point:  p = Euler(stationRotation)^-1 * (point - station).
        public static double[] Rebase(double[] point, double[] station, double[] stationRotationDeg)
        {
            double[] d = { point[0] - station[0], point[1] - station[1], point[2] - station[2] };
            var m = EulerMatrix(stationRotationDeg);
            // inverse of a rotation = transpose
            return new[]
            {
                m[0, 0] * d[0] + m[1, 0] * d[1] + m[2, 0] * d[2],
                m[0, 1] * d[0] + m[1, 1] * d[1] + m[2, 1] * d[2],
                m[0, 2] * d[0] + m[1, 2] * d[1] + m[2, 2] * d[2],
            };
        }

        /// Unity's Quaternion.Euler(x, y, z): roll about z, then pitch about x, then yaw about y  (R = Ry * Rx * Rz).
        public static double[,] EulerMatrix(double[] deg)
        {
            double x = deg[0] * Math.PI / 180, y = deg[1] * Math.PI / 180, z = deg[2] * Math.PI / 180;
            double cx = Math.Cos(x), sx = Math.Sin(x), cy = Math.Cos(y), sy = Math.Sin(y), cz = Math.Cos(z), sz = Math.Sin(z);
            return new[,]
            {
                { cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx },
                { cx * sz, cx * cz, -sx },
                { -sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx },
            };
        }
    }
}
