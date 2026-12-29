#nullable disable
using Alm.Core;
using HarmonyLib;
using SeaPower;
using UnityEngine;

namespace Alm
{
    /// FORMAT.md 3zza: takes the drawn tank out of the hull of an aircraft that flies a loadout of ALM's; the tank itself hangs there as a store when picked.
    /// The hull object gets a copy of its mesh without those triangles (one copy per source mesh, shared). Stock loadouts, the damage meshes, the collider and
    /// the game's files stay as they are. A mesh that cannot be read or does not match the sheet keeps the drawn tank (logged once).
    internal static class HullCutDraw
    {
        sealed class Pending { public ObjectBase Ob; public string Aircraft = ""; public HullCut Cut; public float T0; }
        static readonly List<Pending> Queue = new List<Pending>();
        static readonly Dictionary<int, Mesh> Cut = new Dictionary<int, Mesh>();      // source mesh (instance id) -> the hull without the tank; null = cannot be cut
        const float Limit = 60f;
        const string Suffix = "_alm_cut";

        internal static void Created(ObjectBase ob, string aircraft, string loadout)
        {
            if (ob == null || !LoadoutDef.IsCustomName(loadout) || string.IsNullOrEmpty(aircraft)) return;
            var c = Catalog.Get(aircraft)?.HullCut;
            if (c != null) Queue.Add(new Pending { Ob = ob, Aircraft = aircraft, Cut = c, T0 = Time.unscaledTime });
        }

        internal static void Tick()
        {
            for (int i = Queue.Count - 1; i >= 0; i--)
            {
                var p = Queue[i];
                bool done = p.Ob == null || Time.unscaledTime - p.T0 > Limit;
                try { done = done || Apply(p); }
                catch (Exception ex) { done = true; Entry.Error("Drawn tank of " + p.Aircraft, ex); }
                if (done) Queue.RemoveAt(i);
            }
        }

        static bool Apply(Pending p)
        {
            bool any = false;
            foreach (var f in p.Ob.GetComponentsInChildren<MeshFilter>(true))
            {
                var src = f != null ? f.sharedMesh : null;
                if (src == null) continue;
                string n = src.name.EndsWith(" Instance", StringComparison.Ordinal) ? src.name.Substring(0, src.name.Length - 9) : src.name;
                if (n == p.Cut.Mesh + Suffix) { any = true; continue; }
                if (n != p.Cut.Mesh && f.gameObject.name != p.Cut.Mesh) continue;
                any = true;
                int id = src.GetInstanceID();
                if (!Cut.TryGetValue(id, out var cut)) Cut[id] = cut = Make(p, src);
                if (cut != null) f.sharedMesh = cut;
            }
            return any;
        }

        static Mesh Make(Pending p, Mesh src)
        {
            if (!src.isReadable) { Entry.Warn(p.Aircraft + ": " + src.name + " is not readable - the drawn tank stays."); return null; }
            var tris = new List<int>(); var first = new List<int>(); var per = new List<int[]>();
            for (int s = 0; s < src.subMeshCount; s++)
            {
                if (src.GetTopology(s) != MeshTopology.Triangles) { Entry.Warn(p.Aircraft + ": " + src.name + " has a part that is not triangles - the drawn tank stays."); return null; }
                var t = src.GetTriangles(s);
                first.Add(tris.Count / 3); per.Add(t); tris.AddRange(t);
            }
            var drop = p.Cut.Find(src.vertices.Select(v => new double[] { v.x, v.y, v.z }).ToList(), tris, out string why);
            if (drop == null) { Entry.Warn(p.Aircraft + ": " + src.name + ": " + why + " - the drawn tank stays."); return null; }
            var m = UnityEngine.Object.Instantiate(src);
            m.name = p.Cut.Mesh + Suffix;
            for (int s = 0; s < per.Count; s++) m.SetTriangles(HullCut.Without(per[s], first[s], drop), s, false);
            Entry.Info(p.Aircraft + ": drawn tank taken out of " + src.name + " (" + drop.Count + " triangles).");
            return m;
        }
    }

    /// The CH-53E's file counts the fuel of its two drawn tanks as its own (hull_cut own_fuel_kg). A loadout of ALM's hangs them as stores with their own
    /// fuel, so the helicopter's own fuel and clean range go down by that share before the game adds the stores' fuel. Stock loadouts are not touched.
    [HarmonyPatch]
    static class DrawnTankFuelPatch
    {
        static System.Reflection.MethodBase TargetMethod() => AccessTools.Method(typeof(HelicopterLoader), "ApplyLoadoutInfluences", new[] { typeof(HelicopterParameters) });
        static bool Prepare() => TargetMethod() != null;
        static void Prefix(HelicopterParameters __0)
        {
            try
            {
                if (__0 == null || !LoadoutDef.IsCustomName(__0._loadoutVariant) || string.IsNullOrEmpty(__0._objectIniName)) return;
                var c = Catalog.Get(__0._objectIniName)?.HullCut;
                if (c == null || c.OwnFuelKg <= 0) return;
                (__0._maxFuel, __0._maxRangeInKm) = c.Without(__0._maxFuel, __0._maxRangeInKm);
            }
            catch (Exception ex) { Entry.Error("Fuel of the drawn tanks", ex); }
        }
    }
}
