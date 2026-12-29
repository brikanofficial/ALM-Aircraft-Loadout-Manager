#nullable disable

namespace Alm.Core
{
    // FORMAT.md 3zza: a tank modeled as part of the aircraft's hull mesh (AJ 37 / AJS 37 center tank, CH-53D/E sponson tanks) that ALM offers as a real
    // store instead. The sheet's `hull_cut` names the hull mesh and the islands of it (triangles connected through shared vertex positions) that are the
    // drawn tank. No game types here: Game/HullCutDraw takes those triangles out of the hull of an aircraft that flies a loadout of ALM's.
    public sealed class HullCut
    {
        public sealed class Piece { public double[] Lo = new double[3], Hi = new double[3]; public int Triangles; }
        public string Mesh = ""; public double Weld = 1e-6;
        /// kg of the aircraft's own MaxFuel that is the fuel of the drawn tanks (CH-53E); the tanks hung as stores bring their own
        public double OwnFuelKg;
        public readonly List<Piece> Pieces = new List<Piece>();
        /// a found island is the recorded one when its box corners lie this close (mesh-local game units, 2 mm) and it has as many triangles
        const double Tol = .002 / 67.2;

        public static HullCut Parse(object o)
        {
            if (!(o is Dictionary<string, object>)) return null;
            var r = new HullCut { Mesh = Json.S(o, "mesh"), Weld = Json.D(o, "weld", 1e-6), OwnFuelKg = Math.Max(0, Json.D(o, "own_fuel_kg")) };
            foreach (var p in Json.A(o, "pieces")) r.Pieces.Add(new Piece { Lo = Json.V3(p, "lo"), Hi = Json.V3(p, "hi"), Triangles = Json.I(p, "triangles") });
            return r.Mesh.Length > 0 && r.Pieces.Count > 0 ? r : null;
        }

        /// The aircraft's own fuel (kg) and range without the drawn tanks. Unchanged when the row has none, or when the aircraft's file holds less than that.
        public (float Fuel, float Range) Without(float maxFuel, float range)
        {
            float left = maxFuel - (float)OwnFuelKg;
            return OwnFuelKg <= 0 || left <= 0f ? (maxFuel, range) : (left, range * left / maxFuel);
        }

        static bool Near(double[] a, double[] b) => Math.Abs(a[0] - b[0]) <= Tol && Math.Abs(a[1] - b[1]) <= Tol && Math.Abs(a[2] - b[2]) <= Tol;

        /// The triangle numbers (index / 3) of the recorded pieces. Null, with the reason, unless every piece is found exactly once: a hull the mod has
        /// changed keeps its drawn tank rather than lose something else.
        public HashSet<int> Find(IList<double[]> vertices, IList<int> triangles, out string why)
        {
            var islands = Islands.Find(vertices, triangles, Weld);
            var r = new HashSet<int>();
            for (int i = 0; i < Pieces.Count; i++)
            {
                var p = Pieces[i];
                var hit = islands.Where(g => g.Count == p.Triangles).Where(g => { var b = Islands.Box(vertices, triangles, g); return Near(b.Lo, p.Lo) && Near(b.Hi, p.Hi); }).ToList();
                if (hit.Count != 1) { why = "piece " + (i + 1) + " of the drawn tank found " + hit.Count + " times"; return null; }
                r.UnionWith(hit[0]);
            }
            why = "";
            return r;
        }

        /// The index list without the triangles in `drop`; `first` = the number of this sub-mesh's first triangle.
        public static List<int> Without(IList<int> triangles, int first, HashSet<int> drop)
        {
            var r = new List<int>(triangles.Count);
            for (int t = 0; t < triangles.Count / 3; t++)
                if (!drop.Contains(first + t)) { r.Add(triangles[3 * t]); r.Add(triangles[3 * t + 1]); r.Add(triangles[3 * t + 2]); }
            return r;
        }
    }
}
