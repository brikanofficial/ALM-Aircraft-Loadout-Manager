#nullable disable
using Alm.Core;
using SeaPower;
using UnityEngine;
using UnityEngine.Rendering;

namespace Alm
{
    /// The F-14 Phoenix pallets per station. Once the game has built an aircraft with a custom
    /// loadout, each LOD of the pallet sub-model is split at run time into its islands (vertex positions welded, matched to the
    /// sheet's islands by box center): one child object per island with that island's triangles and the part's own materials, the
    /// original renderer switched off. An island shows only while its own station carries a store (Plan.SplitShown). The game's
    /// own part state is untouched - the part is still shown / hidden as a whole by SubModelsToHide, its drag and damage are the
    /// game's, LOD switching activates the meshes_lod parents - and the islands are children of the part's object, so they come
    /// and go with it. Stock loadouts (and a custom loadout with exactly its base stock loadout's picks) are left alone.
    /// No game file changes; any failure leaves the part whole (logged once).
    /// Also the side split (`split.by` "side": AV-8B+ racks / rails and every clean wing-spanning part of the sheets):
    /// the islands are grouped into a left and a right half, one child object per half, shown while a station of that wing shows the
    /// part (SplitRules.Shown). A side split with a `beam` (B-52G HSAB under its stub pylon) gives each half's beam islands their own
    /// key and object ("L:beam"), so an ALM rack on that wing hides the stock beam and keeps the stub (Islands.BeamKeys; a mesh
    /// whose beam islands do not match the sheet keeps each beam with its pylon, logged once).
    /// A base-game mesh without a CPU copy (isReadable false) and without a donor is rebuilt from the graphics card when the
    /// sheet's split record says `gpu_readback` (GpuReadback: asynchronous; the part shows whole until the halves are ready), then
    /// split the same way. Sub-meshes are kept (each half gets the same sub-mesh count and the part's materials). One log line per
    /// aircraft and loadout says which split parts came from the CPU copy, a donor, a GPU read-back, or stayed whole and why.
    internal static class PalletSplit
    {
        /// The plan is built once per aircraft and every split part is done once (a sheet can have several split parts;
        /// a part whose objects are not built yet - or whose GPU read-back is still running - is retried each frame until the 60 s
        /// limit, the others are not touched again).
        sealed class Pending
        {
            public ObjectBase Ob; public string Aircraft = "", Loadout = ""; public float T0; public Plan Built;
            public HashSet<string> Done = new HashSet<string>(StringComparer.Ordinal);
            public SplitSummary Summary = new SplitSummary(); public bool Reported;
        }
        enum State { Done, Pending, Failed }
        static readonly List<Pending> Queue = new List<Pending>();
        // per source mesh (instance id): the island / half meshes and where their geometry came from, or the reason it cannot be split
        static readonly Dictionary<int, List<(Mesh Mesh, string Station)>> Cache = new Dictionary<int, List<(Mesh, string)>>();
        static readonly Dictionary<int, string> SourceOf = new Dictionary<int, string>();
        static readonly Dictionary<int, string> FailedOf = new Dictionary<int, string>();
        static readonly HashSet<string> Logged = new HashSet<string>(StringComparer.Ordinal);
        const string Prefix = "ALM_island_";
        const float Limit = 60f;

        static void Once(string key, string text) { if (Logged.Add(key)) Entry.Warn(text); }
        static void OnceInfo(string key, string text) { if (Logged.Add(key)) Entry.Info(text); }

        /// createAircraft postfix: remember aircraft with a custom loadout on a sheet with a split part.
        internal static void Created(ObjectBase ob, string aircraft, string loadout)
        {
            if (ob == null || !LoadoutDef.IsCustomName(loadout) || string.IsNullOrEmpty(aircraft)) return;
            var sheet = Catalog.Get(aircraft);
            if (sheet == null || !sheet.Parts.Exists(p => p.Split != null)) return;
            Queue.Add(new Pending { Ob = ob, Aircraft = aircraft, Loadout = loadout, T0 = Time.unscaledTime });
        }

        /// Runner, every frame: split the queued aircraft whose part objects exist (an asynchronous load fills them later).
        internal static void Tick()
        {
            for (int i = Queue.Count - 1; i >= 0; i--)
            {
                var p = Queue[i];
                if (p.Ob == null || p.Ob._obp == null) { Report(p, "aircraft removed before the split was done"); Queue.RemoveAt(i); continue; }
                if (Time.unscaledTime - p.T0 > Limit) { Report(p, "not split within " + Limit + " s (part object not built, or GPU read-back still running)"); Queue.RemoveAt(i); continue; }
                bool done;
                try { done = Apply(p); }
                catch (Exception ex) { done = true; Entry.Error("Pallet split " + p.Aircraft, ex); }
                if (done) { Report(p, ""); Queue.RemoveAt(i); }
            }
        }

        /// The aircraft's log line (once per aircraft, loadout and outcome); parts still open get `open` as their reason.
        static void Report(Pending p, string open)
        {
            if (p.Reported) return;
            p.Reported = true;
            try
            {
                var sheet = Catalog.Get(p.Aircraft);
                if (sheet != null)
                    foreach (var part in sheet.Parts)
                        if (part.Split != null && !p.Summary.Has(part.Name))
                            p.Summary.Set(part.Name, SplitSummary.Whole, open.Length > 0 ? open : "not split");
                if (p.Summary.Total == 0) return;
                string text = p.Summary.Text(p.Aircraft, p.Loadout);
                OnceInfo("sum|" + text, text);
            }
            catch (Exception ex) { Entry.Error("Split summary " + p.Aircraft, ex); }
        }

        static bool Apply(Pending p)
        {
            var sheet = Catalog.Get(p.Aircraft);
            if (sheet == null) return true;
            if (p.Built == null)
            {
                var def = Registry.Find(p.Loadout);
                if (def == null) return true;
                p.Built = Plan.Build(sheet, def, Builder.Year(), Builder.ExtraAnchors(sheet));
            }
            var plan = p.Built;
            var objects = p.Ob._obp._objectsDictionary;
            if (objects == null) return false;
            bool all = true;
            foreach (var part in sheet.Parts)
            {
                if (part.Split == null || p.Done.Contains(part.Name)) continue;
                if (!plan.SplitShown.TryGetValue(part.Name, out var shown))
                {
                    // the picks are exactly the base stock loadout's: it looks like stock (whole parts)
                    p.Summary.Set(part.Name, SplitSummary.Whole, "picks as the base stock loadout");
                    p.Done.Add(part.Name);
                    continue;
                }
                bool any = false, pending = false;
                string kind = null;
                var notes = new List<string>();
                foreach (var lod in part.Split.Lods)
                {
                    string key = part.Name + (lod.Lod == 0 ? "" : "_lod" + lod.Lod);
                    if (!objects.TryGetValue(key, out var go) || go == null) continue;
                    any = true;
                    var st = SplitObject(p.Aircraft, part, lod, go, shown, out string src, out string why);
                    if (st == State.Pending) pending = true;
                    else if (st == State.Done) kind = kind ?? src;
                    else notes.Add("LOD" + lod.Lod + " " + why);
                }
                if (!any || pending) { all = false; continue; }      // not built yet / read-back running: whole for now, again next frame
                if (kind != null) p.Summary.Set(part.Name, kind, notes.Count > 0 ? "whole in " + string.Join(", ", notes) : "");
                else p.Summary.Set(part.Name, SplitSummary.Whole, string.Join(", ", notes));
                p.Done.Add(part.Name);
            }
            return all;
        }

        static MeshFilter FilterOf(GameObject go, string meshName)
        {
            var mf = go.GetComponent<MeshFilter>();
            if (mf != null && mf.sharedMesh != null) return mf;
            foreach (var f in go.GetComponentsInChildren<MeshFilter>(true))
                if (f != null && f.sharedMesh != null && !f.gameObject.name.StartsWith(Prefix, StringComparison.Ordinal)
                    && f.sharedMesh.name.StartsWith(meshName, StringComparison.OrdinalIgnoreCase)) return f;
            return null;
        }

        static State SplitObject(string aircraft, PartRule part, SplitLod lod, GameObject go, HashSet<string> shown, out string source, out string why)
        {
            source = ""; why = "";
            var mf = FilterOf(go, lod.Mesh);
            var mr = mf != null ? mf.GetComponent<MeshRenderer>() : null;
            if (mf == null || mr == null)
            {
                why = "no mesh renderer";
                Once(aircraft + lod.Mesh + "nf", aircraft + ": " + lod.Mesh + " has no mesh renderer - the part stays whole.");
                return State.Failed;
            }
            var st = IslandMeshes(aircraft, part.Split, lod, mf.sharedMesh, out var islands, out source, out why);
            if (st != State.Done) return st;
            foreach (var (mesh, station) in islands)
            {
                var t = mf.transform.Find(Prefix + station);
                GameObject child;
                if (t == null)
                {
                    child = new GameObject(Prefix + station) { layer = mf.gameObject.layer };
                    child.transform.SetParent(mf.transform, false);
                    child.AddComponent<MeshFilter>().sharedMesh = mesh;
                    var r = child.AddComponent<MeshRenderer>();
                    r.sharedMaterials = mr.sharedMaterials;
                    r.shadowCastingMode = mr.shadowCastingMode;
                    r.receiveShadows = mr.receiveShadows;
                }
                else child = t.gameObject;
                // a beam object cut for another sheet's split of the same mesh (one with a beam) goes with its half on a split without one
                bool beamOf = !part.Split.HasBeam && station.EndsWith(PartSplit.Beam, StringComparison.Ordinal);
                child.SetActive(shown.Contains(station) || beamOf && shown.Contains(station.Substring(0, station.Length - PartSplit.Beam.Length)));
            }
            mr.enabled = false;
            return State.Done;
        }

        static State Fail(int id, string aircraft, SplitLod lod, string tag, string reason, out string why)
        {
            FailedOf[id] = why = reason;
            GpuReadback.Forget(id);      // a GPU copy made for this mesh is of no further use (nothing when there is none)
            Once(aircraft + lod.Mesh + tag, aircraft + ": " + lod.Mesh + " " + reason + " - the part stays whole.");
            return State.Failed;
        }

        /// The island meshes of one source mesh (shared by every aircraft that uses it): Done with the meshes and where the geometry
        /// came from (SplitSummary.Cpu / Donor / Gpu), Pending while a GPU read-back runs, Failed with the reason.
        static State IslandMeshes(string aircraft, PartSplit split, SplitLod lod, Mesh src, out List<(Mesh, string)> list, out string source, out string why)
        {
            list = null; source = ""; why = "";
            int id = src.GetInstanceID();
            if (Cache.TryGetValue(id, out list)) { source = SourceOf[id]; return State.Done; }
            if (FailedOf.TryGetValue(id, out why)) return State.Failed;
            var geo = src;
            source = SplitSummary.Cpu;
            if (!src.isReadable)
            {
                var donor = Donor(split, lod);
                if (donor != null && donor.vertexCount == src.vertexCount && donor.isReadable) { geo = donor; source = SplitSummary.Donor; }
                else if (split.GpuReadback)
                {
                    var job = GpuReadback.Get(src);
                    if (job.State == GpuReadback.State.Pending) return State.Pending;
                    if (job.State == GpuReadback.State.Failed) return Fail(id, aircraft, lod, "gpu", "GPU readback: " + job.Error, out why);
                    if (!job.Logged) { job.Logged = true; Entry.Info(aircraft + ": " + lod.Mesh + " rebuilt from the graphics card (" + job.Describe() + ")."); }
                    geo = job.Mesh;
                    source = SplitSummary.Gpu;
                }
                else return Fail(id, aircraft, lod, "nr", "is not readable and no readable copy was found", out why);
            }
            int subs = geo.subMeshCount;
            if (subs < 1) return Fail(id, aircraft, lod, "sm", "has no sub-mesh", out why);
            var verts = geo.vertices;
            var tris = new List<int>(); var triSub = new List<int>();
            for (int s = 0; s < subs; s++)
            {
                if (geo.GetTopology(s) != MeshTopology.Triangles) return Fail(id, aircraft, lod, "sm", "sub-mesh " + s + " is " + geo.GetTopology(s) + ", not triangles", out why);
                var t = geo.GetTriangles(s);
                tris.AddRange(t);
                for (int k = 0; k < t.Length / 3; k++) triSub.Add(s);
            }
            var dv = verts.Select(v => new double[] { v.x, v.y, v.z }).ToList();
            var found = Islands.Find(dv, tris, split.Weld);
            List<string> owner;
            if (split.BySide)
            {
                var boxes = found.Select(g => Islands.Box(dv, tris, g)).ToList();
                owner = Islands.MatchSides(boxes, lod);
                if (owner != null && split.HasBeam)
                {
                    var keyed = Islands.BeamKeys(boxes, owner, split, lod, out string beamWhy);
                    if (keyed != null) owner = keyed;
                    else OnceInfo(aircraft + lod.Mesh + "beam", aircraft + ": " + lod.Mesh + " - the beam islands do not match the sheet (" + beamWhy
                                  + ") - each beam stays with its pylon (an ALM rack there does not hide the stock beam).");
                }
            }
            else owner = Islands.Match(found.Select(g => Islands.Center(dv, tris, g)).ToList(), lod);
            if (owner == null)
                return Fail(id, aircraft, lod, "mm", "has " + found.Count + " islands that do not match the sheet's " + lod.Islands.Count + (split.BySide ? " halves" : "")
                                                   + (source == SplitSummary.Cpu ? "" : " (geometry from " + source + ")"), out why);
            // one mesh per key: a station's island, or all islands of one side
            var keys = owner.Distinct().ToList();
            var groups = keys.Select(k => found.Where((g, i) => owner[i] == k).SelectMany(g => g).ToList()).ToList();
            var normals = geo.normals; var tangents = geo.tangents; var colors = geo.colors;
            var uvDim = new int[8];
            for (int ch = 0; ch < 8; ch++)
            {
                var a = VertexAttribute.TexCoord0 + ch;
                uvDim[ch] = geo.HasVertexAttribute(a) ? geo.GetVertexAttributeDimension(a) : 0;
            }
            var result = new List<(Mesh, string)>();
            for (int k = 0; k < groups.Count; k++)
            {
                var map = new Dictionary<int, int>();
                var order = new List<int>();                               // new vertex -> source vertex
                var perSub = Enumerable.Range(0, subs).Select(_ => new List<int>()).ToArray();
                foreach (int t in groups[k])
                    for (int c = 0; c < 3; c++)
                    {
                        int vi = tris[3 * t + c];
                        if (!map.TryGetValue(vi, out int ni)) { ni = order.Count; map[vi] = ni; order.Add(vi); }
                        perSub[triSub[t]].Add(ni);
                    }
                var m = new Mesh { name = src.name + "_" + keys[k], indexFormat = order.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
                m.SetVertices(order.Select(i => verts[i]).ToList());
                if (normals.Length == verts.Length) m.SetNormals(order.Select(i => normals[i]).ToList());
                if (tangents.Length == verts.Length) m.SetTangents(order.Select(i => tangents[i]).ToList());
                if (colors.Length == verts.Length) m.SetColors(order.Select(i => colors[i]).ToList());
                for (int ch = 0; ch < 8; ch++)
                {
                    if (uvDim[ch] == 0) continue;
                    if (uvDim[ch] <= 2) { var l = new List<Vector2>(); geo.GetUVs(ch, l); if (l.Count == verts.Length) m.SetUVs(ch, order.Select(i => l[i]).ToList()); }
                    else if (uvDim[ch] == 3) { var l = new List<Vector3>(); geo.GetUVs(ch, l); if (l.Count == verts.Length) m.SetUVs(ch, order.Select(i => l[i]).ToList()); }
                    else { var l = new List<Vector4>(); geo.GetUVs(ch, l); if (l.Count == verts.Length) m.SetUVs(ch, order.Select(i => l[i]).ToList()); }
                }
                m.subMeshCount = subs;
                for (int s = 0; s < subs; s++) m.SetTriangles(perSub[s], s, false);
                m.RecalculateBounds();
                m.UploadMeshData(true);
                result.Add((m, keys[k]));
            }
            Cache[id] = list = result;
            SourceOf[id] = source;
            GpuReadback.Forget(id);      // the halves hold their own geometry: the readable GPU copy they were cut from is released
            int beams = keys.Count(k => k.EndsWith(PartSplit.Beam, StringComparison.Ordinal));
            Entry.Info(aircraft + ": " + lod.Mesh + " split into " + (result.Count - beams) + (split.BySide ? " halves" + (beams > 0 ? " and " + beams + " beams" : "") + " (" + found.Count + " islands: " : " islands (") + string.Join(", ", keys) + ")"
                       + (source == SplitSummary.Donor ? " from " + split.DonorMesh : source == SplitSummary.Gpu ? " from the GPU read-back" : ""));
            return State.Done;
        }

        static Mesh Donor(PartSplit split, SplitLod lod)
        {
            if (string.IsNullOrEmpty(split.DonorResource) || string.IsNullOrEmpty(split.DonorMesh)) return null;
            var root = Singleton<ResourceLoader>.Instance.getGameObjectResource(split.DonorResource, true);
            if (root == null) return null;
            string want = split.DonorMesh + (lod.Lod == 0 ? "" : "_lod" + lod.Lod);
            foreach (var f in root.GetComponentsInChildren<MeshFilter>(true))
                if (f != null && f.gameObject.name == want && f.sharedMesh != null) return f.sharedMesh;
            return null;
        }
    }
}
