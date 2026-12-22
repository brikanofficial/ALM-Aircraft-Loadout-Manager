using System;
using System.Collections.Generic;
using System.Linq;
using Alm.Core;

namespace Alm.Tests
{
    /// Helpers only the tests use: extensions and arithmetic over Core types that the shipped library does not need.
    internal static class TestOnly
    {
        /// Stores in the bay.
        public static int BayUnits(this Editor e) => e.BayLines().Sum(l => l.Count);

        /// Free places of the sonobuoy pool.
        public static int BuoysFree(this Editor e) => e.Sheet.Buoys.Capacity - e.BuoysUsed;

        /// Stock options as the part rules see them.
        public static Dictionary<string, PartPick> Picks(Dictionary<string, Option> loaded)
        {
            var r = new Dictionary<string, PartPick>(StringComparer.Ordinal);
            foreach (var kv in loaded) r[kv.Key] = PartPick.Of(kv.Value);
            return r;
        }

        /// PartRule.HiddenFor over loaded options.
        public static bool HiddenFor(this PartRule rule, Dictionary<string, Option> loaded, List<string> baseHide) => rule.HiddenFor(Picks(loaded), baseHide);

        /// PartCond.Holds over loaded options.
        public static bool Holds(this PartCond cond, Dictionary<string, Option> loaded) => cond.Holds(Picks(loaded));

        /// The family and the store a version button loads.
        public static string Family(this VersionButton b) => b.Item?.Fam?.Family ?? "";
        public static string Store(this VersionButton b) => b.Item?.Store ?? "";

        /// A rack label without an aircraft.
        public static string RackLabel(this StoreNames names, string label) => names.RackLabel(label, null);

        /// Triangles of a decoded mesh.
        public static int Triangles(this DecodedMesh d) => d.SubMeshes.Sum(s => s.Length / 3);

        /// The row's square of a station or rocket pod.
        public static RowCell Find(this RowGrid g, string id) => g.Cells.FirstOrDefault(c => c.Id == id && (c.Kind == "station" || c.Kind == "pod"));

        /// A split record's level of detail and an island's key.
        public static SplitLod Find(this PartSplit s, int lod) => s.Lods.FirstOrDefault(l => l.Lod == lod);
        public static string Key(this SplitIsland i) => i.Side.Length > 0 ? i.Side : i.Station;

        /// A rotation matrix applied to a vector (the tests check BuoyPool.EulerMatrix and Rebase with it).
        public static double[] Apply(double[,] m, double[] v) => new[]
        {
            m[0, 0] * v[0] + m[0, 1] * v[1] + m[0, 2] * v[2],
            m[1, 0] * v[0] + m[1, 1] * v[1] + m[1, 2] * v[2],
            m[2, 0] * v[0] + m[2, 1] * v[1] + m[2, 2] * v[2],
        };

        /// The game's drop-tank arithmetic (ObjectBase.DropFueltanks / UpdateEmptyDropTanks, decompiled), with the internal capacity the
        /// logic sees: -> (fuel after the drop, max fuel after the drop); the tests pin the behavior down with it.
        public static (float Current, float Max) AfterDrop(float internalSeen, float current) => (Math.Min(current, internalSeen), internalSeen);

        /// UpdateEmptyDropTanks' test: are the droppable tanks empty (and is there anything to drop at all)?
        public static bool TanksEmpty(float internalSeen, float maxFuel, float current) => maxFuel > internalSeen && current <= internalSeen + 1f;
    }
}
