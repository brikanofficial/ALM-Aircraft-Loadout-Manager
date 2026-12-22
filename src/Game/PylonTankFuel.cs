#nullable disable
using System.Runtime.CompilerServices;
using Alm.Core;
using HarmonyLib;
using SeaPower;

namespace Alm
{
    /// A tanker (a buddy refueling store loaded, or an aerial refueling system) never drops its fuel tanks: DropFueltanks does nothing
    /// for it, and WillDropEmptyTanks / CombatDropsTanks say no. For other aircraft, fuel that stays on - the RPK-10's (ALM rack containers
    /// with [General] Fuel) and that of fixed tanks (the C-130's) - counts as internal fuel while the game's drop-tank logic runs, and a
    /// drop or a save reload hides every tank part but the fixed ones (Core/PylonTanks.cs has the decompiled behavior and the rule). Each
    /// patched method: the prefix raises obp._defaultMaxFuel (and the clean range with it) by the kept fuel, the finalizer puts the exact
    /// old values back whatever happens; nested calls (UpdateEmptyDropTanks -> DropFueltanks) raise once. Aircraft without such a rack or
    /// tank are untouched. Off on game build 261116, which has none of the beta's drop-tank code (GameCompat.DropTanks). Off with PylonTankFuel=false in config.ini; any error turns the feature off for the session (logged once) and the
    /// game's own logic runs unchanged.
    internal static class PylonTankFuel
    {
        sealed class Box { public float Kg; public Dictionary<string, (string Key, string What)> Texts; }
        static readonly ConditionalWeakTable<ObjectBase, Box> Known = new ConditionalWeakTable<ObjectBase, Box>();
        static readonly HashSet<ObjectBase> Raised = new HashSet<ObjectBase>();
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);
        static bool _off;

        /// Scope - Keel's activity journal while the game's drop-tank method runs with the values raised (ended by Lower);
        /// TankParts - the fixed tank parts taken out of the shown tank parts while the game hides tank parts (put back by Lower)
        internal struct State { public bool On; public float Fuel, Range; public IDisposable Scope; public List<string> TankParts; }

        /// Kept fuel of one aircraft: ALM rack tanks + fixed tanks (computed once: the loadout is fixed once the hardpoints are loaded).
        static float FuelOf(ObjectBase ob)
        {
            if (Known.TryGetValue(ob, out var box)) return box.Kg;
            List<string> files = null;                      // made with the first hardpoint (an aircraft without one is asked every second)
            List<(string File, int Count, float FuelKg)> tanks = null;
            var systems = ob._obp?._systems;
            int hardpoints = 0;
            if (systems != null)
                foreach (var s in systems)
                    if (s is WeaponSystemHardpoint h && h._containerStoreFiles != null)
                    {
                        hardpoints++;
                        (files ?? (files = new List<string>())).AddRange(h._containerStoreFiles);
                        if (h._loadedAmmunition != null)
                            foreach (var kv in h._loadedAmmunition)
                                if (kv.Key?._ap != null && kv.Key._ap._subType == Ammunition.Type.Fueltank)
                                    (tanks ?? (tanks = new List<(string File, int Count, float FuelKg)>())).Add((kv.Key._ap._ammunitionFileName, kv.Value, kv.Key._ap._fuelMassInKg));
                    }
            if (hardpoints == 0) return 0f;                 // hardpoints not loaded yet (or none): ask again next time, nothing cached
            Func<string, float> fuelOf = f => Utils.openIniFile("/ammunition", "/" + f + ".ini", false)?.readValue("General", "Fuel", 0f) ?? 0f;
            var obp = ob._obp;
            float rack = PylonTanks.Fuel(files, fuelOf);
            float fixedTanks = PylonTanks.FixedTankParts(obp._objectIniName).Count == 0 ? 0f
                : PylonTanks.DeclaredFuel(obp._loadoutFuel, PylonTanks.StoreFuel(tanks), PylonTanks.Fuel(files, fuelOf, almRacksOnly: false));
            float kg = rack + fixedTanks;
            Known.Add(ob, new Box { Kg = kg });
            if (kg > 0f && Told.Add(obp._objectIniName ?? "?"))
                Entry.Info("Kept fuel: " + (obp._objectIniName ?? "?") + " keeps " + PylonTanks.Describe(kg) + " when its drop tanks are dropped (ALM rack tanks "
                           + PylonTanks.Describe(rack) + ", fixed tanks " + PylonTanks.Describe(fixedTanks)
                           + ") - counted as internal.");
            return kg;
        }

        sealed class Flag { public bool On; }
        static readonly ConditionalWeakTable<ObjectBase, Flag> Tankers = new ConditionalWeakTable<ObjectBase, Flag>();

        /// A tanker - a buddy refueling store loaded or an aerial refueling system (PylonTanks.IsTanker) - keeps every fuel tank and pod
        /// on until it lands: the game stops a tanker's refueling once its drop tanks are dropped. Decided once the hardpoints are loaded.
        public static bool KeepsAllTanks(ObjectBase ob)
        {
            if (_off || !Config.PylonTankFuel || ob == null || !ob.IsAirUnit) return false;
            try
            {
                if (Tankers.TryGetValue(ob, out var known)) return known.On;
                var obp = ob._obp;
                if (obp?._hardpointWeapons == null || obp._hardpointWeapons.Count == 0) return false;   // not loaded yet: ask again next time
                bool on = PylonTanks.IsTanker(BuddyRefueling.LoadedStoreFiles(obp), BuddyRefueling.IsBuddyStore, BuddyRefueling.HasAerialRefuelSystem(obp));
                Tankers.Add(ob, new Flag { On = on });
                if (on && Told.Add("tanker|" + (obp._objectIniName ?? "?")))
                    Entry.Info("Tanker: " + (obp._objectIniName ?? "?") + " keeps its fuel tanks and pods on until it lands (no drop-tank jettison).");
                return on;
            }
            catch (Exception ex) { _off = true; Entry.Error("Tanker tanks (off for this session; the game's drop-tank logic runs unchanged)", ex); return false; }
        }

        /// While the game hides the tank parts (DropFueltanks, a save reload of dropped tanks), the shown tank parts are without the
        /// aircraft's fixed tanks (PylonTanks.FixedTankParts), so JettisonTankParts leaves them on the model with their drag; Lower puts them back.
        public static void KeepFixedTanks(ObjectBase ob, ref State st)
        {
            if (_off || !Config.PylonTankFuel || ob == null || !ob.IsAirUnit) return;
            if (!(ob._obp is AircraftParameters ap) || ap._shownTankParts == null || ap._shownTankParts.Count == 0) return;
            if (PylonTanks.FixedTankParts(ap._objectIniName).Count == 0) return;
            try
            {
                List<string> kept = null;
                foreach (var part in ap._shownTankParts)
                    if (PylonTanks.IsFixedTankPart(ap._objectIniName, part)) (kept ?? (kept = new List<string>())).Add(part);
                if (kept == null) return;
                foreach (var part in kept) ap._shownTankParts.Remove(part);
                st.TankParts = kept;
                if (Told.Add("fixed|" + (ap._objectIniName ?? "?")))
                    Entry.Info("Fixed tanks: " + (ap._objectIniName ?? "?") + " keeps " + string.Join(", ", kept) + " when its drop tanks are dropped.");
            }
            catch (Exception ex)
            {
                _off = true;
                if (st.TankParts != null) { foreach (var part in st.TankParts) ap._shownTankParts.Add(part); st.TankParts = null; }
                Entry.Error("Fixed tanks (off for this session; the game's drop-tank logic runs unchanged)", ex);
            }
        }

        /// op: the patched method. Keel's activity journal only when the values are raised (an aircraft with ALM rack tanks): the
        /// drop itself every time, the game's repeated checks once a minute per aircraft and method.
        public static void Raise(ObjectBase ob, out State st, string op)
        {
            st = default;
            if (_off || !Config.PylonTankFuel || ob == null || !ob.IsAirUnit) return;
            try
            {
                var obp = ob._obp;
                if (obp == null || Raised.Contains(ob)) return;
                float kg = FuelOf(ob);
                if (kg <= 0f) return;
                var (fuel, range) = PylonTanks.AsInternal(obp._defaultMaxFuel, obp._defaultMaxRangeInKm, kg);
                st = new State { On = true, Fuel = obp._defaultMaxFuel, Range = obp._defaultMaxRangeInKm };
                obp._defaultMaxFuel = fuel;
                obp._defaultMaxRangeInKm = range;
                Raised.Add(ob);
                var (onceKey, what) = TextsOf(ob, obp._objectIniName, op, kg);
                st.Scope = op == nameof(ObjectBase.DropFueltanks) ? Activity.Begin(AlmActivityKind.GameAction, what)
                    : Activity.Once(onceKey, 60, AlmActivityKind.GameAction, what);
            }
            catch (Exception ex) { _off = true; st = default; Entry.Error("Pylon tank fuel (off for this session; the game's drop-tank logic runs unchanged)", ex); }
        }

        /// The journal key and text of one aircraft and patched method, made once: the game asks every second in flight, the
        /// journal writes once a minute (FuelOf has cached the aircraft's box by the time the fuel is above 0).
        static (string Key, string What) TextsOf(ObjectBase ob, string ini, string op, float kg)
        {
            Known.TryGetValue(ob, out var box);
            if (box?.Texts != null && box.Texts.TryGetValue(op, out var t)) return t;
            t = ("pylon|" + RuntimeHelpers.GetHashCode(ob) + "|" + op, "pylon tank fuel: " + (ini ?? "?") + " " + op + " (+" + Math.Round(kg) + " kg counted as internal)");
            if (box != null) (box.Texts ?? (box.Texts = new Dictionary<string, (string Key, string What)>(StringComparer.Ordinal)))[op] = t;
            return t;
        }

        public static void Lower(ObjectBase ob, State st)
        {
            if (st.TankParts != null)
                try { if (ob?._obp is AircraftParameters ap && ap._shownTankParts != null) foreach (var part in st.TankParts) ap._shownTankParts.Add(part); }
                catch (Exception ex) { _off = true; Entry.Error("Fixed tanks (restore)", ex); }
            if (!st.On) return;
            try { st.Scope?.Dispose(); } catch { }
            try
            {
                Raised.Remove(ob);
                var obp = ob?._obp;
                if (obp == null) return;
                obp._defaultMaxFuel = st.Fuel;
                obp._defaultMaxRangeInKm = st.Range;
            }
            catch (Exception ex) { _off = true; Entry.Error("Pylon tank fuel (restore)", ex); }
        }
    }

    [HarmonyPatch(typeof(ObjectBase), nameof(ObjectBase.DropFueltanks))]
    static class PylonTankDropPatch
    {
        static bool Prepare() => GameCompat.DropTanks;   // the Public Beta's drop-tank code only (GameCompat)
        /// a tanker drops nothing: the game's method does not run
        static bool Prefix(ObjectBase __instance, out PylonTankFuel.State __state)
        {
            __state = default;
            if (PylonTankFuel.KeepsAllTanks(__instance)) return false;
            PylonTankFuel.Raise(__instance, out __state, nameof(ObjectBase.DropFueltanks));
            PylonTankFuel.KeepFixedTanks(__instance, ref __state);
            return true;
        }
        static Exception Finalizer(ObjectBase __instance, PylonTankFuel.State __state, Exception __exception) { PylonTankFuel.Lower(__instance, __state); return __exception; }
    }

    [HarmonyPatch(typeof(ObjectBase), "UpdateEmptyDropTanks")]
    static class PylonTankEmptyPatch
    {
        static bool Prepare() => GameCompat.DropTanks;   // the Public Beta's drop-tank code only (GameCompat)
        static void Prefix(ObjectBase __instance, out PylonTankFuel.State __state) => PylonTankFuel.Raise(__instance, out __state, "UpdateEmptyDropTanks");
        static Exception Finalizer(ObjectBase __instance, PylonTankFuel.State __state, Exception __exception) { PylonTankFuel.Lower(__instance, __state); return __exception; }
    }

    [HarmonyPatch(typeof(ObjectBase), nameof(ObjectBase.WillDropEmptyTanks))]
    static class PylonTankWillDropPatch
    {
        static bool Prepare() => GameCompat.DropTanks;   // the Public Beta's drop-tank code only (GameCompat)
        static void Prefix(ObjectBase __instance, out PylonTankFuel.State __state) => PylonTankFuel.Raise(__instance, out __state, nameof(ObjectBase.WillDropEmptyTanks));
        static void Postfix(ObjectBase __instance, ref bool __result) { if (__result && PylonTankFuel.KeepsAllTanks(__instance)) __result = false; }   // a tanker keeps its tanks
        static Exception Finalizer(ObjectBase __instance, PylonTankFuel.State __state, Exception __exception) { PylonTankFuel.Lower(__instance, __state); return __exception; }
    }

    [HarmonyPatch(typeof(ObjectBase), "CombatDropsTanks")]
    static class PylonTankCombatPatch
    {
        static bool Prepare() => GameCompat.DropTanks;   // the Public Beta's drop-tank code only (GameCompat)
        static void Prefix(ObjectBase __instance, out PylonTankFuel.State __state) => PylonTankFuel.Raise(__instance, out __state, "CombatDropsTanks");
        static void Postfix(ObjectBase __instance, ref bool __result) { if (__result && PylonTankFuel.KeepsAllTanks(__instance)) __result = false; }   // a tanker keeps its tanks
        static Exception Finalizer(ObjectBase __instance, PylonTankFuel.State __state, Exception __exception) { PylonTankFuel.Lower(__instance, __state); return __exception; }
    }

    [HarmonyPatch(typeof(ObjectBase), "LoadDropTankState")]
    static class PylonTankLoadStatePatch
    {
        static bool Prepare() => GameCompat.DropTanks;   // the Public Beta's drop-tank code only (GameCompat)
        static void Prefix(ObjectBase __instance, out PylonTankFuel.State __state)
        {
            PylonTankFuel.Raise(__instance, out __state, "LoadDropTankState");
            PylonTankFuel.KeepFixedTanks(__instance, ref __state);
        }
        static Exception Finalizer(ObjectBase __instance, PylonTankFuel.State __state, Exception __exception) { PylonTankFuel.Lower(__instance, __state); return __exception; }
    }
}
