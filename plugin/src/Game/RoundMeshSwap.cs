#nullable disable
using System.Runtime.CompilerServices;
using Alm.Core;
using HarmonyLib;
using SeaPower;
using UnityEngine;

namespace Alm
{
    /// One weapon with an upper and a lower mesh (Core/RoundMeshes.cs). The game makes every round of a hardpoint in
    /// createAmmunitionObjectInstance and launches that same object, so the mesh is set once, right there, on the hanging and on the launch
    /// mesh. Rounds come from a pool: every round of such a weapon gets its mesh set, the lower one too. Other weapons are untouched. Any
    /// error turns this off for the session (logged): the rounds then show the mesh they have.
    internal static class RoundMeshSwap
    {
        sealed class Pair { public Mesh Lower, Upper; }
        static readonly Dictionary<string, Pair> Meshes = new Dictionary<string, Pair>(StringComparer.OrdinalIgnoreCase);   // null: one mesh only
        static readonly ConditionalWeakTable<WeaponSystemHardpoint, RoundMeshes.Places> Known = new ConditionalWeakTable<WeaponSystemHardpoint, RoundMeshes.Places>();
        static List<int> _upper;                            // the rack being loaded: its upper attachments, null outside LoadWeaponContainer
        static int _index;
        static bool _off;

        public static void Begin(IniHandler rack)
        {
            _upper = null; _index = 0;
            if (_off || rack == null) return;
            try { _upper = RoundMeshes.Parse(rack.readValue("Ammunition", RoundMeshes.AttachmentsKey, "", false)); }
            catch (Exception ex) { Off(ex); }
        }

        public static void End() { _upper = null; _index = 0; }

        public static void Made(WeaponSystemHardpoint hardpoint, string file, Vector3 pos, GameObject round)
        {
            if (_off) return;
            try
            {
                bool loading = _upper != null;
                if (loading) _index++;
                if (round == null || string.IsNullOrEmpty(file)) return;
                var pair = PairOf(file);
                if (pair == null) return;
                bool upper;
                if (loading)
                {
                    upper = _upper.Contains(_index);
                    if (upper) Known.GetOrCreateValue(hardpoint).Add(file, pos.x, pos.y, pos.z);
                }
                else upper = Known.TryGetValue(hardpoint, out var places) && places.IsUpper(file, pos.x, pos.y, pos.z);
                var weapon = round.GetComponent<WeaponBase>()?._weaponInstance;
                if (weapon == null) return;
                Set(weapon._mainMesh, upper ? pair.Upper : pair.Lower);
                Set(weapon._mainMeshForLaunch, upper ? pair.Upper : pair.Lower);
            }
            catch (Exception ex) { Off(ex); }
        }

        static void Set(GameObject go, Mesh mesh)
        {
            var mf = go == null ? null : go.GetComponent<MeshFilter>();
            if (mf != null && mf.sharedMesh != mesh) mf.sharedMesh = mesh;
        }

        /// The two meshes of a weapon whose file names an upper one, read once per weapon; null for every other weapon.
        static Pair PairOf(string file)
        {
            if (Meshes.TryGetValue(file, out var pair)) return pair;
            var ini = Utils.openIniFile("/ammunition", "/" + file + ".ini", false);
            string name = ini?.readValue("Models", RoundMeshes.MeshKey, "", false)?.Trim();
            if (!string.IsNullOrEmpty(name))
            {
                var root = Singleton<ResourceLoader>.Instance.getGameObjectResource(ini.readValue("Models", "ResourcesFolder", "", false) + ini.readValue("Models", "ResourcesRoot", "", false), false);
                var p = new Pair { Lower = Find(root, ini.readValue("Models", "ResourcesMesh", "", false).Trim()), Upper = Find(root, name) };
                if (p.Lower != null && p.Upper != null) { pair = p; Entry.Info("Weapon " + file + ": upper and lower mesh by its place on the rack."); }
                else Entry.Warn("Weapon " + file + ": mesh " + name + " not found, every round shows its one mesh.");
            }
            Meshes[file] = pair;
            return pair;
        }

        static Mesh Find(GameObject root, string name)
        {
            if (root == null) return null;
            foreach (var f in root.GetComponentsInChildren<MeshFilter>(true))
                if (f != null && f.sharedMesh != null && f.gameObject.name == name) return f.sharedMesh;
            return null;
        }

        static void Off(Exception ex) { _off = true; _upper = null; Entry.Error("Upper and lower round meshes (off for this session; the rounds keep the mesh they have)", ex); }
    }

    [HarmonyPatch(typeof(WeaponSystemHardpoint), "LoadWeaponContainer")]
    static class RoundMeshRackPatch
    {
        static void Prefix(IniHandler __0) => RoundMeshSwap.Begin(__0);
        static Exception Finalizer(Exception __exception) { RoundMeshSwap.End(); return __exception; }
    }

    [HarmonyPatch(typeof(WeaponSystemHardpoint), "createAmmunitionObjectInstance")]
    static class RoundMeshMadePatch
    {
        static void Postfix(WeaponSystemHardpoint __instance, string __0, Vector3 __1, GameObject __result) => RoundMeshSwap.Made(__instance, __0, __1, __result);
    }
}
