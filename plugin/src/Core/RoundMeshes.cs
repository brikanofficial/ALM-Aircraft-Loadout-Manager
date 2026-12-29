#nullable disable
using System.Globalization;

namespace Alm.Core
{
    /// A round whose model differs with its place on the rack (FORMAT.md 3r; the F-84's HVAR: Brikan 2026-12-23, "broken up into a upper and
    /// lower mounted HVAR with their own band placement"). A rack container names one store for all its attachments, so it stays one weapon with
    /// two meshes in one .obj: the round's [Models] ResourcesMesh is the lower one, [Models] AlmUpperMesh the upper one, and the rack's
    /// [Ammunition] AlmUpperAttachments lists the attachments that carry the upper one. The game ignores both keys: without the patch
    /// (Game/RoundMeshSwap.cs) every round shows the lower mesh.
    public static class RoundMeshes
    {
        public const string AttachmentsKey = "AlmUpperAttachments", MeshKey = "AlmUpperMesh";

        /// The attachment numbers (1..n) of an AlmUpperAttachments value; anything unreadable is left out.
        public static List<int> Parse(string value)
        {
            var r = new List<int>();
            foreach (var s in (value ?? "").Split(','))
                if (int.TryParse(s.Trim(), NumberStyles.Integer, CultureInfo.InvariantCulture, out int n) && n > 0 && !r.Contains(n)) r.Add(n);
            return r;
        }

        /// The value for an in-memory rack that keeps only `kept` of the base rack's attachments, renumbered 1..n in that order.
        public static string Renumber(string value, IReadOnlyList<int> kept)
        {
            var upper = Parse(value);
            var r = new List<string>();
            for (int i = 0; i < kept.Count; i++)
                if (upper.Contains(kept[i])) r.Add((i + 1).ToString(CultureInfo.InvariantCulture));
            return string.Join(",", r);
        }

        /// The places of the upper rounds of one weapon system, remembered when the rack is loaded: a rearm on deck makes a round at the same
        /// place again without the rack's file.
        public sealed class Places
        {
            readonly List<(string File, float X, float Y, float Z)> _upper = new List<(string File, float X, float Y, float Z)>();
            const float Same = 1e-5f;                       // game units: 0.7 mm

            public void Add(string file, float x, float y, float z) { if (!IsUpper(file, x, y, z)) _upper.Add((file, x, y, z)); }

            public bool IsUpper(string file, float x, float y, float z)
            {
                foreach (var p in _upper)
                    if (string.Equals(p.File, file, StringComparison.OrdinalIgnoreCase) && Math.Abs(p.X - x) < Same && Math.Abs(p.Y - y) < Same && Math.Abs(p.Z - z) < Same) return true;
                return false;
            }
        }
    }
}
