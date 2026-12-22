#nullable disable
using System.Globalization;

namespace Alm.Core
{
    /// "VTOL launch" box of a custom loadout: auto = checked while the takeoff weight is within the vertical takeoff
    /// limit; on / off = set by the player (stays as set until "auto" is pressed).
    public enum VtolMode { Auto, On, Off }

    /// What a launch point is for the CheckSupport decision: a rolling point (AllowedType has Plane), a non-rolling point that
    /// allows VTOL in its own file, a helicopter spot the plugin opened to VTOL in memory, or anything else (elevators).
    public enum PointKind { Rolling, Vertical, AddedVertical, Other }

    /// Run = the game's check as it is (a custom name is checked as its base loadout); IgnoreList = the game's check without
    /// VTOL_AllowedLoadouts (size, class and role rules still apply); Refuse = the point does not take the loadout.
    public enum CheckAction { Run, IgnoreList, Refuse }

    public static class VtolLaunch
    {
        public static string ToText(VtolMode m) => m == VtolMode.On ? "on" : m == VtolMode.Off ? "off" : "auto";

        public static VtolMode Parse(string s)
        {
            s = (s ?? "").Trim().ToLowerInvariant();
            return s == "on" ? VtolMode.On : s == "off" ? VtolMode.Off : VtolMode.Auto;
        }

        /// The takeoff weight is within the vertical takeoff limit (a vertical figure and the weight must both be known).
        public static bool Fits(Sheet sheet, double takeoffKg) =>
            sheet != null && sheet.VerticalTakeoffKg > 0 && takeoffKg > 0 && takeoffKg <= sheet.VerticalTakeoffKg + 1e-6;

        /// The box is checked: by hand, or in auto while the weight fits (auto never checks without a vertical figure). A preference
        /// of the saved loadout, the same on every deck.
        public static bool Checked(VtolMode mode, Sheet sheet, double takeoffKg) =>
            mode == VtolMode.On || (mode == VtolMode.Auto && Fits(sheet, takeoffKg));

        /// Not over the vertical takeoff limit: no vertical figure (a hand tick then keeps the short takeoff limit), weight not
        /// known, or within the figure.
        public static bool WithinVertical(Sheet sheet, double takeoffKg) =>
            sheet == null || sheet.VerticalTakeoffKg <= 0 || takeoffKg <= 0 || takeoffKg <= sheet.VerticalTakeoffKg + 1e-6;

        /// The loadout asks for a vertical launch: checked and within the vertical limit. Whether it gets one
        /// depends on the deck (a launch point that takes it vertically); otherwise it silently falls back to the deck's normal launch.
        public static bool Wants(VtolMode mode, Sheet sheet, double takeoffKg) => Checked(mode, sheet, takeoffKg) && WithinVertical(sheet, takeoffKg);

        /// The notice shown for every VTOL type whatever the box says.
        public static string Notice(Sheet sheet, double takeoffKg)
        {
            if (sheet == null || sheet.VerticalTakeoffKg <= 0) return "Vertical takeoff limit not known";
            if (takeoffKg <= 0) return "Vertical takeoff limit " + Rules.Kg(sheet.VerticalTakeoffKg) + " (takeoff weight not known)";
            double d = sheet.VerticalTakeoffKg - takeoffKg;
            return d >= -1e-6 ? "VTOL capable: " + Rules.Kg(d) + " under the vertical takeoff limit"
                              : "Too heavy for a vertical takeoff by " + Rules.Kg(-d);
        }

        /// "vertical takeoff uses fuel: ×0.80 on launch" for the game's VTOL_RangeMultiplier (fuel kept on a vertical takeoff);
        /// "" when there is none (1 or unknown).
        public static string FuelText(double factor) =>
            factor > 0 && Math.Abs(factor - 1) > 1e-4 ? "vertical takeoff uses fuel: ×" + factor.ToString("0.00", CultureInfo.InvariantCulture) + " on launch" : "";

        /// The CheckSupport decision. on = a custom loadout whose VTOL launch is on. rollingTakesIt = a rolling point of this deck takes
        /// the custom loadout: given only on game build 261116 (Default Public Version, Nov 16 2026), which lacks the beta's rolling-first
        /// rule (FlightDeck.LaunchesRolling keeps such a launch off the vertical spots), so there a vertical spot refuses it and the deck
        /// rolls it, as on the beta, within the takeoff limit the tab shows (Brikan 2026-12-12: one ALM for both builds).
        public static CheckAction Decide(PointKind kind, bool on, bool rollingTakesIt = false)
        {
            if (on) return kind == PointKind.Rolling ? CheckAction.Refuse : kind == PointKind.Other ? CheckAction.Run : CheckAction.IgnoreList;
            if (kind == PointKind.AddedVertical) return CheckAction.Refuse;
            return kind == PointKind.Vertical && rollingTakesIt ? CheckAction.Refuse : CheckAction.Run;
        }

        // ------------------------------------------------------------ per loadout name (what the launch points ask)

        // custom loadout name -> wants a vertical launch (the box is a preference of the loadout: the same on every deck; whether the
        // deck has a vertical launch point for it is decided where the launch point asks, Patches.VtolCheck.Decide)
        static readonly Dictionary<string, bool> Known = new Dictionary<string, bool>(StringComparer.Ordinal);
        static readonly object Gate = new object();

        /// Called when the tab shows / orders a custom loadout: resolved from the current weight.
        public static void Remember(string loadoutName, bool wants)
        {
            if (string.IsNullOrEmpty(loadoutName)) return;
            lock (Gate) Known[loadoutName] = wants;
        }

        /// This custom loadout name wants a vertical launch: as remembered, else resolve(name) (a saved loadout after a reload), which
        /// is then remembered too. Stock names and any failure to resolve: no.
        public static bool WantsVertical(string loadoutName, Func<string, bool> resolve = null)
        {
            if (!LoadoutDef.IsCustomName(loadoutName)) return false;
            lock (Gate) { if (Known.TryGetValue(loadoutName, out bool w)) return w; }
            bool r;
            try { r = resolve != null && resolve(loadoutName); } catch { r = false; }
            Remember(loadoutName, r);
            return r;
        }
    }
}
