#nullable disable
using Alm.Core;
using SeaPower;

namespace Alm
{
    /// 2.0.3 (FORMAT.md 17): a swing-wing aircraft whose stores would touch beyond a sweep step keeps its wings at the step
    /// before - with an ALM loadout and with a stock loadout alike. AircraftAnimation.updateWingSweep turns the wings to
    /// _wingSweepAngle[i] of the Mach step and the flight planning reads _sweepScheduleDeg (the beta's; build 261116 has none); both are arrays of this aircraft
    /// alone (AircraftLoader makes them), so capping them once when the aircraft is created holds the wings for its whole
    /// flight. Nothing else changes: the flight model follows the wing as it is (drag, top speed, fuel use).
    internal static class SweepHold
    {
        public static void Apply(Aircraft ac, string aircraft, string loadout)
        {
            if (ac == null || string.IsNullOrEmpty(loadout) || !(ac._obp is AircraftParameters ap)) return;
            var sheet = Catalog.Get(aircraft);
            if (sheet?.WingSweep == null) return;
            WingSweepHold hold;
            string what;
            if (LoadoutDef.IsCustomName(loadout))
            {
                var def = Registry.Find(loadout);
                if (def == null || def.StaleFor(sheet)) return;
                int year = Builder.Year();
                hold = WingSweep.Hold(sheet, WingSweep.Options(sheet, st => def.Picks.TryGetValue(st.Id, out var pick) ? Picking.Resolve(sheet, st, pick, year) : null));
                what = Builder.DisplayName(def);
            }
            else
            {
                var preset = WingSweep.StockPreset(sheet, loadout, ap._nation);
                if (preset == null) return;
                hold = WingSweep.Hold(sheet, preset.Picks);
                what = "stock loadout " + preset.Key;
            }
            if (!hold.Held) return;
            int n = WingSweep.Cap(ap._wingSweepAngle, hold.Angle) + WingSweep.Cap(GameCompat.SweepScheduleOf(ap), hold.Angle);
            Entry.Info(aircraft + " " + what + ": " + hold.Text + (n == 0 ? " (its sweep steps were not beyond it)" : ""));
        }
    }
}
