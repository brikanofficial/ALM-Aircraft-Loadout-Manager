#nullable disable
using System.Runtime.CompilerServices;
using Alm.Core;
using HarmonyLib;
using SeaPower;
using UnityEngine;

namespace Alm
{
    /// Draws the sub models of ALM's own pods (Core/PodParts.cs): the glass windows of the Litening, the paper cones of the Aero 6A and 7A
    /// rocket pods (PodCones below takes those off at the first shot). The game has just made the pod's
    /// object: each sub model of the same .obj becomes its child, so it moves, hides and falls with the pod. Other stores are untouched.
    /// Any error turns this off for the session (logged): the pods then show open windows.
    internal static class PodPartsDraw
    {
        sealed class Found { public GameObject Source; public Material Material; public bool UntilFirstShot; }
        static readonly Dictionary<string, List<Found>> Known = new Dictionary<string, List<Found>>(StringComparer.OrdinalIgnoreCase);
        static bool _off;

        public static void Made(IniHandler ini, GameObject pod)
        {
            if (_off || ini == null || pod == null) return;
            try
            {
                string file = ini.getFileName();
                if (!PodParts.Applies(file)) return;
                foreach (var f in PartsOf(PodParts.Name(file), ini))
                {
                    var go = UnityEngine.Object.Instantiate(f.Source, pod.transform, false);
                    go.name = f.Source.name;
                    go.layer = pod.layer; go.SetActive(true);
                    go.transform.localPosition = Vector3.zero;          // both meshes are drawn from the pod's own pivot
                    go.transform.localEulerAngles = Vector3.zero;
                    go.transform.localScale = Vector3.one;
                    var r = go.GetComponent<MeshRenderer>();
                    if (r != null) { r.sharedMaterial = f.Material; r.shadowCastingMode = f.UntilFirstShot ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off; }
                    if (f.UntilFirstShot) PodCones.Drawn(go);
                }
            }
            catch (Exception ex) { _off = true; Entry.Error("Glass on ALM's pods (off for this session; their windows stay open)", ex); }
        }

        /// Meshes and materials of one store, looked up once; again when the game has unloaded them.
        static List<Found> PartsOf(string id, IniHandler ini)
        {
            if (Known.TryGetValue(id, out var have) && have.TrueForAll(f => f.Source != null && f.Material != null)) return have;
            var r = new List<Found>();
            var parts = PodParts.Read((s, k) => ini.readValue(s, k, "", false));
            if (parts.Count > 0)
            {
                var res = Singleton<ResourceLoader>.Instance;
                var root = res.getGameObjectResource(ini.readValue("Models", "ResourcesFolder", "", false) + ini.readValue("Models", "ResourcesRoot", "", false), false);
                foreach (var p in parts)
                {
                    var t = root == null ? null : root.transform.Find(p.Mesh);
                    var m = res.getMaterialResource(p.Material, false);
                    if (t != null && m != null) r.Add(new Found { Source = t.gameObject, Material = m, UntilFirstShot = p.UntilFirstShot });
                    else Entry.Warn("Pod " + id + ": " + (t == null ? "mesh " + p.Mesh : "material " + p.Material) + " not found, the pod is drawn without it.");
                }
                if (r.Count > 0 && !Known.ContainsKey(id)) Entry.Info("Pod " + id + ": " + r.Count + " extra part(s) drawn by ALM.");
            }
            Known[id] = r;
            return r;
        }
    }

    /// The parts of a pod that go with its first rocket (sub model key UntilFirstShot). The game loads one container at a time: its object, then its
    /// rounds, one after the other. Whatever is made between Begin and End belongs together. The part is shown while every round of that pod
    /// hangs in it, so a saved game with a used pod opens without the cones, and a pod refilled on deck gets them back. Pods without such a
    /// part are not kept at all. Any error turns this off for the session (logged): the cones then stay as they are.
    internal static class PodCones
    {
        sealed class Pod { public readonly List<GameObject> Parts = new List<GameObject>(); public readonly PodParts.Rounds<WeaponBase> Rounds = new PodParts.Rounds<WeaponBase>(); }
        static readonly ConditionalWeakTable<WeaponSystemHardpoint, List<Pod>> Known = new ConditionalWeakTable<WeaponSystemHardpoint, List<Pod>>();
        static bool _loading, _off;
        static Pod _pod;                                    // the pod being loaded, null while it has no such part

        public static void Begin() { _loading = true; _pod = null; }

        public static void Drawn(GameObject part) { if (_loading && !_off) (_pod ??= new Pod()).Parts.Add(part); }

        public static void End(WeaponSystemHardpoint hardpoint)
        {
            var pod = _pod; _loading = false; _pod = null;
            if (pod == null || pod.Rounds.Count == 0 || hardpoint == null) return;
            Known.GetOrCreateValue(hardpoint).Add(pod);
        }

        public static void Round(WeaponSystemHardpoint hardpoint, Vector3 at, GameObject round)
        {
            if (_off || round == null) return;
            try
            {
                if (_loading) { _pod?.Rounds.Add(at.x, at.y, at.z, round.GetComponent<WeaponBase>()); return; }
                if (!Known.TryGetValue(hardpoint, out var pods)) return;
                foreach (var p in pods) if (p.Rounds.Refill(at.x, at.y, at.z, round.GetComponent<WeaponBase>())) return;
            }
            catch (Exception ex) { Off(ex); }
        }

        /// After a launch, a loaded saved game or a rearm.
        public static void Look(WeaponSystemHardpoint hardpoint)
        {
            if (_off || hardpoint == null || !Known.TryGetValue(hardpoint, out var pods)) return;
            try
            {
                foreach (var p in pods)
                {
                    bool full = p.Rounds.Full(r => !r.isLaunched() && hardpoint._weapons.Contains(r));
                    foreach (var go in p.Parts) if (go != null && go.activeSelf != full) go.SetActive(full);
                }
            }
            catch (Exception ex) { Off(ex); }
        }

        static void Off(Exception ex) { _off = true; _pod = null; Entry.Error("Cones of ALM's rocket pods (off for this session; they stay as they are)", ex); }
    }

    [HarmonyPatch(typeof(WeaponSystemHardpoint), "LoadWeaponContainerObject")]
    static class PodPartsPatch
    {
        static void Postfix(IniHandler __0, GameObject __result) => PodPartsDraw.Made(__0, __result);
    }

    [HarmonyPatch(typeof(WeaponSystemHardpoint), "LoadWeaponContainer")]
    static class PodConesLoadPatch
    {
        static void Prefix() => PodCones.Begin();
        static Exception Finalizer(WeaponSystemHardpoint __instance, Exception __exception) { PodCones.End(__instance); return __exception; }
    }

    [HarmonyPatch(typeof(WeaponSystemHardpoint), "createAmmunitionObjectInstance")]
    static class PodConesRoundPatch
    {
        static void Postfix(WeaponSystemHardpoint __instance, Vector3 __1, GameObject __result) => PodCones.Round(__instance, __1, __result);
    }

    [HarmonyPatch(typeof(WeaponSystemHardpoint), "launch")]
    static class PodConesLaunchPatch
    {
        static void Postfix(WeaponSystemHardpoint __instance) => PodCones.Look(__instance);
    }

    [HarmonyPatch(typeof(WeaponSystem), "LoadAmmoCountFromFile")]
    static class PodConesSavedPatch
    {
        static void Postfix(WeaponSystem __instance) => PodCones.Look(__instance as WeaponSystemHardpoint);
    }

    [HarmonyPatch(typeof(WeaponSystemHardpoint), "Rearm")]
    static class PodConesRearmPatch
    {
        static bool Prepare() => GameCompat.Rearms;         // the Public Beta only
        static void Postfix(WeaponSystemHardpoint __instance) => PodCones.Look(__instance);
    }
}
