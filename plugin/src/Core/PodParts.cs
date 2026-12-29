#nullable disable
using System.Globalization;

namespace Alm.Core
{
    /// More meshes on ALM's own pods (FORMAT.md 3zx; Brikan's card of 2026-12-28, "Add code to ALM to draw glass"). The game reads
    /// [Models] NumberOfSubModels only for weapons: a container shows its ResourcesMesh and nothing else. ALM's pods name their glass
    /// the way a weapon does (SubModelN = section with Mesh, ResourcesMaterialFolder, Material); Game/PodPartsDraw.cs adds it.
    public static class PodParts
    {
        /// UntilFirstShot (our key, "UntilFirstShot=True" in the sub model's section; Brikan's card of 2026-12-28, "cones until the first
        /// shot"): the part is there while the pod is full, and gone from its first rocket on.
        public sealed class Part { public string Mesh = "", Material = ""; public bool UntilFirstShot; }

        /// The rounds of one pod as it was loaded: how many it had, and which places are theirs (a rearm on deck fills the same places again).
        public sealed class Rounds<T> where T : class
        {
            readonly List<(float X, float Y, float Z)> _at = new List<(float X, float Y, float Z)>();
            readonly List<T> _round = new List<T>();
            const float Same = 1e-5f;                       // game units: 0.7 mm

            public int Count => _at.Count;
            public void Add(float x, float y, float z, T round) { _at.Add((x, y, z)); _round.Add(round); }

            /// A new round at one of this pod's places; false: the round belongs to another pod.
            public bool Refill(float x, float y, float z, T round)
            {
                for (int i = 0; i < _at.Count; i++)
                    if (Math.Abs(_at[i].X - x) < Same && Math.Abs(_at[i].Y - y) < Same && Math.Abs(_at[i].Z - z) < Same) { _round[i] = round; return true; }
                return false;
            }

            /// Every round still hangs in the pod.
            public bool Full(Func<T, bool> hangs)
            {
                foreach (var r in _round) if (r == null || !hangs(r)) return false;
                return true;
            }
        }

        /// Only ALM's own store files: a mod's pod stays exactly as the game shows it.
        public static bool Applies(string file) => Name(file).StartsWith("alm_", StringComparison.OrdinalIgnoreCase);

        /// The store id of an ini path.
        public static string Name(string file)
        {
            if (string.IsNullOrEmpty(file)) return "";
            int cut = file.LastIndexOfAny(new[] { '/', '\\' });
            string n = cut < 0 ? file : file.Substring(cut + 1);
            return n.EndsWith(".ini", StringComparison.OrdinalIgnoreCase) ? n.Substring(0, n.Length - 4) : n;
        }

        /// The sub models of a store file; `read` = (section, key) -> value or "". A sub model without a mesh or a material is left out.
        public static List<Part> Read(Func<string, string, string> read)
        {
            var r = new List<Part>();
            if (!int.TryParse(Clean(read("Models", "NumberOfSubModels")), NumberStyles.Integer, CultureInfo.InvariantCulture, out int n)) return r;
            for (int i = 1; i <= Math.Min(n, 16); i++)
            {
                string s = Clean(read("Models", "SubModel" + i.ToString(CultureInfo.InvariantCulture)));
                if (s.Length == 0) continue;
                string mesh = Clean(read(s, "Mesh")), mat = Clean(read(s, "Material"));
                if (mesh.Length > 0 && mat.Length > 0) r.Add(new Part { Mesh = mesh, Material = Clean(read(s, "ResourcesMaterialFolder")) + mat,
                    UntilFirstShot = string.Equals(Clean(read(s, "UntilFirstShot")), "True", StringComparison.OrdinalIgnoreCase) });
            }
            return r;
        }

        static string Clean(string v) => (v ?? "").Trim();
    }
}
