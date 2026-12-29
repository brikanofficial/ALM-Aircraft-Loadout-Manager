#nullable disable
using System.Reflection;
using Alm.Core;
using HarmonyLib;
using SeaPower;

namespace Alm
{
    // All Harmony patches of the plugin. Each one only reads its arguments, does its work inside try/catch and
    // lets the game's own method run unchanged whatever happens.

    /// Aircraft created with a custom loadout name (a deck launch, or an aircraft coming back from a save) need
    /// that loadout's sections in the aircraft ini before the hardpoints are loaded.
    [HarmonyPatch(typeof(ObjectsManager), nameof(ObjectsManager.createAircraft))]
    static class CreateAircraftPatch
    {
        static void Prefix(string loadoutVariant, string aircraftIniName)
        {
            try { StationOverlays.Ensure(aircraftIniName); Builder.EnsureByName(aircraftIniName, loadoutVariant); }
            catch (Exception ex) { Entry.Error("createAircraft prefix", ex); }
        }

        /// F-14 Phoenix pallets per station - queued, split once the part objects exist; a swing wing whose stores would touch
        /// beyond a sweep step keeps its wings there.
        static void Postfix(Aircraft __result, string loadoutVariant, string aircraftIniName)
        {
            try { PalletSplit.Created(__result, aircraftIniName, loadoutVariant); }
            catch (Exception ex) { Entry.Error("createAircraft postfix", ex); }
            try { HullCutDraw.Created(__result, aircraftIniName, loadoutVariant); }
            catch (Exception ex) { Entry.Error("createAircraft postfix (drawn tank)", ex); }
            try { SweepHold.Apply(__result, aircraftIniName, loadoutVariant); }       // 2.0.3: swing wings held by their stores
            catch (Exception ex) { Entry.Error("createAircraft postfix (wing sweep)", ex); }
            try { LoadoutTrouble.Spawned(__result, aircraftIniName, loadoutVariant); }   // unusable custom loadout -> message log
            catch (Exception ex) { Entry.Error("createAircraft postfix (loadout warning)", ex); }
        }
    }

    [HarmonyPatch(typeof(ObjectsManager), nameof(ObjectsManager.createHelicopter))]
    static class CreateHelicopterPatch
    {
        static void Prefix(string loadoutVariant, string helicopterIniName)
        {
            try { StationOverlays.Ensure(helicopterIniName); Builder.EnsureByName(helicopterIniName, loadoutVariant); }
            catch (Exception ex) { Entry.Error("createHelicopter prefix", ex); }
        }

        // object, not the return type: a game version that returns another type still patches (the prefix with it)
        static void Postfix(object __result, string loadoutVariant, string helicopterIniName)
        {
            try { HullCutDraw.Created(__result as ObjectBase, helicopterIniName, loadoutVariant); }
            catch (Exception ex) { Entry.Error("createHelicopter postfix (drawn tank)", ex); }
            try { LoadoutTrouble.Spawned(__result as ObjectBase, helicopterIniName, loadoutVariant); }   // unusable custom loadout -> message log
            catch (Exception ex) { Entry.Error("createHelicopter postfix (loadout warning)", ex); }
        }
    }

    /// Fuel below 100%: noted when the deck creates the aircraft, applied by Runner once it has left the deck.
    [HarmonyPatch(typeof(FlightDeck), "getObjectToLaunch")]
    static class DeckLaunchPatch
    {
        static void Postfix(FlightDeck __instance, ObjectBase __result)
        {
            try
            {
                if (__result == null || !Deck.IsPlayerDeck(__instance)) return;
                string lo = __result._obp?._loadoutVariant;
                if (!Alm.Core.LoadoutDef.IsCustomName(lo)) return;
                var def = Registry.Find(lo);
                if (def != null && def.FuelPct < 100) Runner.QueueFuel(__result, def.FuelPct);
            }
            catch (Exception ex) { Entry.Error("getObjectToLaunch postfix", ex); }
        }
    }

    /// VTOL_AllowedLoadouts: a launch point / elevator that lists the loadouts it launches vertically checks a
    /// custom loadout (ALM3_...) by its base stock loadout's name, so it launches wherever its base loadout can. Only an ALM3_
    /// name the plugin knows is swapped; every other call runs unchanged. On any error the original check runs unchanged
    /// (logged once).
    internal static class VtolCheck
    {
        static bool _failed;
        static readonly HashSet<string> Logged = new HashSet<string>(StringComparer.Ordinal);

        public static void Swap(ref string vtolLoadout, string where)
        {
            if (string.IsNullOrEmpty(vtolLoadout) || !LoadoutDef.IsCustomName(vtolLoadout)) return;
            try
            {
                string checkAs = VtolNames.ForCheck(vtolLoadout, Registry.Find);
                if (string.IsNullOrEmpty(checkAs) || checkAs == vtolLoadout) return;
                if (Logged.Add(vtolLoadout)) Entry.Info("VTOL_AllowedLoadouts: custom loadout " + vtolLoadout + " is checked as its base loadout " + checkAs + ".");
                vtolLoadout = checkAs;
            }
            catch (Exception ex)
            {
                if (!_failed) { _failed = true; Entry.Error(where + " prefix (the game's check runs unchanged)", ex); }
            }
        }

        static bool _vtolFailed;
        static readonly HashSet<string> LoggedOn = new HashSet<string>(StringComparer.Ordinal);

        /// "VTOL launch" (a preference, never a blocker). A custom loadout that wants a vertical launch (box
        /// checked, within the vertical takeoff limit) on a deck that has a vertical launch point for this aircraft: a rolling point
        /// (AllowedType Plane) refuses it, a non-rolling point that allows VTOL checks it without VTOL_AllowedLoadouts (size / class /
        /// role rules still run). Otherwise - not wanted, or no vertical point on this deck - the base-name swap check: the
        /// game's normal launch. A helicopter spot opened by the plugin refuses everything that does not launch vertically this way
        /// (stock and AI loadouts never use it). Returns false = refuse (result false, the game's method is skipped); on any error
        /// the game's check runs (with the swap), logged once.
        public static bool Decide(FlightDeckPoint point, string className, List<ObjectBaseParameters.UnitRoles> roles, bool isLarge, bool isVeryLarge,
                                  ref string vtolLoadout, ref bool result, string where)
        {
            if (string.IsNullOrEmpty(vtolLoadout)) return true;   // not a VTOL type (helicopters, recovery)
            try
            {
                bool on = false;
                if (LoadoutDef.IsCustomName(vtolLoadout))
                {
                    if (Deck.Probing) on = true;   // Deck.VerticalSpots asking with its probe name
                    else if (VtolLaunch.WantsVertical(vtolLoadout, Deck.ResolveWants))
                    {
                        var deck = point?._flightDeck;
                        on = deck != null && Deck.VerticalSpots(deck, className, roles, isLarge, isVeryLarge) > 0;
                    }
                }
                var kind = Deck.KindOf(point);
                // game build 261116 has no rolling-first rule: a vertical spot refuses a custom loadout a rolling point takes (GameCompat)
                bool rollingTakesIt = !on && kind == PointKind.Vertical && !GameCompat.LaunchRules && !Deck.Probing && LoadoutDef.IsCustomName(vtolLoadout)
                    && GameCompat.RollingTakes(point?._flightDeck, className, roles, isLarge, isVeryLarge, vtolLoadout);
                if (rollingTakesIt && LoggedOn.Add("roll|" + vtolLoadout))
                    Entry.Info("VTOL launch (game build 261116): custom loadout " + vtolLoadout + " rolls from a rolling launch point; the vertical spots refuse it, as on the Public Beta.");
                switch (VtolLaunch.Decide(kind, on, rollingTakesIt))
                {
                    case CheckAction.Refuse:
                        result = false;
                        return false;
                    case CheckAction.IgnoreList:
                        if (!Deck.Probing && LoggedOn.Add(vtolLoadout)) Entry.Info("VTOL launch: custom loadout " + vtolLoadout + " launches vertically: rolling launch points refuse it, vertical ones take it whatever their VTOL_AllowedLoadouts.");
                        vtolLoadout = "";   // the game skips the loadout list for an empty name
                        return true;
                }
            }
            catch (Exception ex)
            {
                if (!_vtolFailed) { _vtolFailed = true; Entry.Error(where + " prefix, VTOL launch (the game's check runs)", ex); }
            }
            Swap(ref vtolLoadout, where);
            return true;
        }
    }

    /// LaunchPoint and Elevator (FlightDeckPoint.CheckSupport, the only CheckSupport they have): the base-name swap and the
    /// "VTOL launch" decision (VtolCheck.Decide).
    [HarmonyPatch(typeof(FlightDeckPoint), nameof(FlightDeckPoint.CheckSupport))]
    static class PointCheckSupportPatch
    {
        static bool Prefix(FlightDeckPoint __instance, string className, List<ObjectBaseParameters.UnitRoles> vehicleRoles, bool isLarge, bool isVeryLarge,
                           ref string vtolLoadout, ref bool __result) =>
            VtolCheck.Decide(__instance, className, vehicleRoles, isLarge, isVeryLarge, ref vtolLoadout, ref __result, "FlightDeckPoint.CheckSupport");
    }

    /// The private struct FlightDeck.FlightDeckAircraftSupportPoint (static recovery points) has its own copy of the check.
    [HarmonyPatch]
    static class SupportPointCheckSupportPatch
    {
        static MethodBase TargetMethod() =>
            AccessTools.Method(AccessTools.Inner(typeof(FlightDeck), "FlightDeckAircraftSupportPoint"), "CheckSupport")
            ?? throw new MissingMethodException("FlightDeck.FlightDeckAircraftSupportPoint.CheckSupport");

        static void Prefix(ref string vtolLoadout) => VtolCheck.Swap(ref vtolLoadout, "FlightDeckAircraftSupportPoint.CheckSupport");
    }

    [HarmonyPatch(typeof(FlightDeck), nameof(FlightDeck.SaveStateToFile), new[] { typeof(IniHandler), typeof(string), typeof(bool) })]
    static class DeckSavePatch
    {
        static void Postfix(FlightDeck __instance, IniHandler ini, string sectionName, bool isCampaignStateSave)
        {
            try { if (!isCampaignStateSave) Deck.Save(__instance, ini, sectionName); }
            catch (Exception ex) { Entry.Error("FlightDeck.SaveStateToFile postfix", ex); }
        }
    }

    [HarmonyPatch(typeof(FlightDeck), nameof(FlightDeck.LoadStateFromFile), new[] { typeof(IniHandler), typeof(string) })]
    static class DeckLoadPatch
    {
        static void Prefix(FlightDeck __instance, IniHandler ini, string sectionName)
        {
            try { Deck.Restore(__instance, ini, sectionName); }
            catch (Exception ex) { Entry.Error("FlightDeck.LoadStateFromFile prefix", ex); }
        }
    }
}
