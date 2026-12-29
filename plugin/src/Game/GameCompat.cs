#nullable disable
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using Alm.Core;
using SeaPower;

namespace Alm
{
    /// Game build differences (Brikan 2026-12-12: one ALM for the Default Public Version, 0.9.3 build 261116 of Nov 16 2026, and the
    /// Public Beta, build 261204 of Dec 4 2026). The beta added game members ALM uses; Mono fails a whole method that names a member the
    /// running game lacks, as it compiles it. So every use of a beta-only member sits in GameBeta below, called only when its flag here is
    /// on; on the older build ALM uses its copy of the beta's rule, or the feature is off. The drop-tank code (PylonTankFuel and its
    /// patches) is beta-only as a whole: its patches have a Prepare. build.sh checks every plugin build against build 261116
    /// (tools/GameRefCheck): no other code may name a member that build lacks.
    internal static class GameCompat
    {
        static readonly Type[] VehicleAndName = { typeof(VehicleTypeOnBoard), typeof(string) };

        /// ObjectBase.SetFuelMass (beta): the fuel mass, with the range from it. Build 261116 burns RangeInKm and keeps the fuel mass from it.
        public static readonly bool SetFuelMass = HasMethod(typeof(ObjectBase), "SetFuelMass", new[] { typeof(float) });

        /// FlightDeck.LaunchesRolling / LaunchesVertical / IsRollingLaunch (beta): the deck's rolling-first rule for VTOL types.
        public static readonly bool LaunchRules = HasMethod(typeof(FlightDeck), "LaunchesRolling", VehicleAndName)
            && HasMethod(typeof(FlightDeck), "LaunchesVertical", VehicleAndName) && HasMethod(typeof(FlightDeck), "IsRollingLaunch", new[] { typeof(LaunchPoint) });

        /// Elevator.ServesLaunchPoint (beta).
        public static readonly bool ElevatorServes = HasMethod(typeof(Elevator), "ServesLaunchPoint", new[] { typeof(string) });

        /// Loadout.PlanningNation (beta).
        public static readonly bool PlanningNation = HasSetter(typeof(Loadout), "PlanningNation");

        /// AircraftParameters._sweepScheduleDeg (beta): the sweep the flight planning reads.
        public static readonly bool SweepSchedule = HasField(typeof(AircraftParameters), "_sweepScheduleDeg");

        /// The beta's drop-tank code: tank parts hidden on a drop, container stores on hardpoints, buddy refueling stores, and the four
        /// methods PylonTankFuel patches besides DropFueltanks. Build 261116 drops tanks as stores and has none of it.
        public static readonly bool DropTanks = HasDropTanks();

        /// WeaponSystemHardpoint.Rearm (beta): rounds hung again on deck. Build 261116 has none, so its pods need no second look.
        public static readonly bool Rearms = HasMethod(typeof(WeaponSystemHardpoint), "Rearm");

        static bool HasDropTanks()
        {
            var buddy = typeof(ObjectBase).Assembly.GetType("SeaPower.BuddyRefueling", false);   // the game's own assembly
            return HasField(typeof(AircraftParameters), "_shownTankParts") && HasField(typeof(WeaponSystemHardpoint), "_containerStoreFiles")
                && HasMethod(buddy, "LoadedStoreFiles") && HasMethod(buddy, "IsBuddyStore") && HasMethod(buddy, "HasAerialRefuelSystem")
                && new[] { "UpdateEmptyDropTanks", "WillDropEmptyTanks", "CombatDropsTanks", "LoadDropTankState" }.All(m => HasMethod(typeof(ObjectBase), m));
        }

        // plain reflection over the type and its base types (not HarmonyX's AccessTools: the same in the game and in a test run)
        const BindingFlags Declared = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly;

        static bool HasMethod(Type t, string name, Type[] args = null)
        {
            for (var x = t; x != null; x = x.BaseType)
                foreach (var m in x.GetMethods(Declared))
                    if (m.Name == name && (args == null || m.GetParameters().Select(p => p.ParameterType).SequenceEqual(args))) return true;
            return false;
        }

        static bool HasField(Type t, string name)
        {
            for (var x = t; x != null; x = x.BaseType) if (x.GetField(name, Declared) != null) return true;
            return false;
        }

        static bool HasSetter(Type t, string name)
        {
            for (var x = t; x != null; x = x.BaseType) if (x.GetProperty(name, Declared)?.GetSetMethod(true) != null) return true;
            return false;
        }

        /// For the log at startup.
        public static string Describe()
        {
            var own = new List<string>(); var off = new List<string>();
            if (!SetFuelMass) own.Add("setting the fuel (the range goes with it)");
            if (!LaunchRules) own.Add("the deck's rolling-first rule for VTOL launches");
            if (!ElevatorServes) own.Add("which launch points an elevator serves");
            if (!PlanningNation) off.Add("the loadout's planning nation");
            if (!SweepSchedule) off.Add("holding the planned wing sweep (the wings themselves are held)");
            if (!DropTanks) off.Add("tankers keeping their tanks, rack-tank fuel kept as internal and fixed tanks staying on (the game's own drop-tank logic runs)");
            if (own.Count == 0 && off.Count == 0) return "Game code: the Public Beta's (build 261204) - every ALM feature on.";
            return "Game code: older than the Public Beta (build 261116, the Default Public Version) - "
                + (own.Count > 0 ? "ALM's copy of the beta's code for " + string.Join("; ", own) : "")
                + (own.Count > 0 && off.Count > 0 ? ". " : "")
                + (off.Count > 0 ? "Off, the game has no such thing: " + string.Join("; ", off) : "") + ".";
        }

        // ------------------------------------------------------------ the uses, each with its build 261116 fallback

        /// The fuel mass of an air unit in flight. Build 261116: the range is what the flight burns, so both are set, as its refueling does.
        public static void SetFuel(ObjectBase ob, float kg)
        {
            if (SetFuelMass) { GameBeta.SetFuelMass(ob, kg); return; }
            var obp = ob._obp;
            obp._currentFuelMass = kg;
            ob.RangeInKm.Value = GameFuel.RangeKmFor(kg, obp._maxFuel, obp._maxRangeInKm);
        }

        /// A rolling launch point: AllowedType Plane. Build 261116's LaunchTask takes off rolling (STOLTakeOff) from exactly these, the
        /// beta's FlightDeck.IsRollingLaunch says the same.
        public static bool IsRollingLaunch(LaunchPoint lp) =>
            LaunchRules ? GameBeta.IsRollingLaunch(lp) : lp?._allowedTypes != null && lp._allowedTypes.Contains(VehicleType.Plane);

        /// The beta's FlightDeck.LaunchesRolling; on build 261116 the same rule over the same points.
        public static bool LaunchesRolling(FlightDeck deck, VehicleTypeOnBoard v, string loadout)
        {
            if (LaunchRules) return GameBeta.LaunchesRolling(deck, v, loadout);
            if (v == null || v._type != VehicleType.VTOL || deck?._launchPoints == null) return false;
            foreach (var lp in deck._launchPoints)
                if (lp != null && IsRollingLaunch(lp) && lp._allowedTypes.Contains(v._type)
                    && lp.CheckSupport(v._fileName, v._unitRoles, v._isLarge, v._isVeryLarge, loadout)) return true;
            return false;
        }

        /// The beta's FlightDeck.LaunchesVertical (not when it launches rolling); on build 261116 the same rule over the same points -
        /// that build launches from any point that takes it, so for ALM custom loadouts Patches.VtolCheck keeps the spots from taking
        /// one a rolling point takes (VtolLaunch.Decide, rollingTakesIt).
        public static bool LaunchesVertical(FlightDeck deck, VehicleTypeOnBoard v, string loadout)
        {
            if (LaunchRules) return GameBeta.LaunchesVertical(deck, v, loadout);
            if (v == null || v._type != VehicleType.VTOL || deck?._launchPoints == null || LaunchesRolling(deck, v, loadout)) return false;
            foreach (var lp in deck._launchPoints)
                if (lp != null && lp._allowedTypes.Contains(v._type) && lp.CheckSupport(v._fileName, v._unitRoles, v._isLarge, v._isVeryLarge, loadout)) return true;
            return false;
        }

        /// Build 261116 only (false on the beta, whose deck has the rule): a rolling launch point of this deck takes the VTOL loadout.
        public static bool RollingTakes(FlightDeck deck, string className, List<ObjectBaseParameters.UnitRoles> roles, bool isLarge, bool isVeryLarge, string loadout)
        {
            if (LaunchRules || deck?._launchPoints == null) return false;
            foreach (var lp in deck._launchPoints)
                if (lp != null && IsRollingLaunch(lp) && lp._allowedTypes.Contains(VehicleType.VTOL) && lp.CheckSupport(className, roles, isLarge, isVeryLarge, loadout)) return true;
            return false;
        }

        /// Whether the elevator serves the launch point. Build 261116 matches the section names the way the beta's method does
        /// ("LaunchPoint" + the numbers in the elevator's LaunchPoints, as that build's Elevator.getLaunchPoint does).
        public static bool ServesLaunchPoint(Elevator e, string section)
        {
            if (ElevatorServes) return GameBeta.ServesLaunchPoint(e, section);
            if (e?._launchPoints == null || section == null) return false;
            foreach (int i in e._launchPoints) if (section == "LaunchPoint" + i) return true;
            return false;
        }

        public static void SetPlanningNation(Loadout lo, string nation) { if (PlanningNation) GameBeta.SetPlanningNation(lo, nation); }

        /// FlightDeck.createLaunchTask: 7 parameters in builds 261116 / 261204, 8 in the stable build of 2026-12-16 (a trailing
        /// `missionPreparation` bool). A direct call binds one signature and throws MissingMethodException on the other builds, so
        /// the method is found once by name and its first 6 parameters (vehicle, loadout, squadron, callsign, ltp, allowLaunch);
        /// every later parameter gets its own default value (readyUpTime NaN, missionPreparation false).
        static MethodInfo _launchTask;
        static object[] _launchTail;

        public static PendingLaunchTask CreateLaunchTask(FlightDeck deck, VehicleTypeOnBoard v, Loadout lo, Squadron squadron, string callsign,
            LaunchTaskParameters ltp, bool allowLaunch)
        {
            if (_launchTask == null)
            {
                var want = new[] { typeof(VehicleTypeOnBoard), typeof(Loadout), typeof(Squadron), typeof(string), typeof(LaunchTaskParameters), typeof(bool) };
                foreach (var m in typeof(FlightDeck).GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance))
                {
                    if (m.Name != "createLaunchTask") continue;
                    var ps = m.GetParameters();
                    if (ps.Length < want.Length || !want.Select((t, i) => ps[i].ParameterType == t).All(b => b)) continue;
                    if (ps.Skip(want.Length).Any(x => !x.HasDefaultValue)) continue;
                    if (_launchTask == null || ps.Length > _launchTask.GetParameters().Length) _launchTask = m;
                }
                if (_launchTask == null) throw new MissingMethodException("FlightDeck", "createLaunchTask");
                _launchTail = _launchTask.GetParameters().Skip(want.Length).Select(x => x.DefaultValue).ToArray();
            }
            var args = new object[] { v, lo, squadron, callsign, ltp, allowLaunch }.Concat(_launchTail).ToArray();
            try { return (PendingLaunchTask)_launchTask.Invoke(deck, args); }
            catch (TargetInvocationException e) when (e.InnerException != null)
            {
                System.Runtime.ExceptionServices.ExceptionDispatchInfo.Capture(e.InnerException).Throw();
                throw;
            }
        }

        /// The planned sweep steps, or null where the game has none (build 261116).
        public static float[] SweepScheduleOf(AircraftParameters ap) => SweepSchedule ? GameBeta.SweepSchedule(ap) : null;
    }

    /// Every use of a game member only the Public Beta (build 261204) has, outside the drop-tank code. Called only through GameCompat when
    /// its flag is on; each method compiled alone (NoInlining), so the older build never compiles one.
    internal static class GameBeta
    {
        [MethodImpl(MethodImplOptions.NoInlining)] public static void SetFuelMass(ObjectBase ob, float kg) => ob.SetFuelMass(kg);
        [MethodImpl(MethodImplOptions.NoInlining)] public static bool IsRollingLaunch(LaunchPoint lp) => FlightDeck.IsRollingLaunch(lp);
        [MethodImpl(MethodImplOptions.NoInlining)] public static bool LaunchesRolling(FlightDeck d, VehicleTypeOnBoard v, string n) => d.LaunchesRolling(v, n);
        [MethodImpl(MethodImplOptions.NoInlining)] public static bool LaunchesVertical(FlightDeck d, VehicleTypeOnBoard v, string n) => d.LaunchesVertical(v, n);
        [MethodImpl(MethodImplOptions.NoInlining)] public static bool ServesLaunchPoint(Elevator e, string section) => e.ServesLaunchPoint(section);
        [MethodImpl(MethodImplOptions.NoInlining)] public static void SetPlanningNation(Loadout lo, string nation) => lo.PlanningNation = nation;
        [MethodImpl(MethodImplOptions.NoInlining)] public static float[] SweepSchedule(AircraftParameters ap) => ap._sweepScheduleDeg;
    }
}
