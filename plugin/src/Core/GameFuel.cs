#nullable disable

namespace Alm.Core
{
    /// Game build 261116 (Default Public Version, Nov 16 2026) has no ObjectBase.SetFuelMass: an aircraft's or helicopter's flight burns
    /// RangeInKm and its fuel mass follows it (_currentFuelMass = _maxFuel * RangeInKm / _maxRangeInKm; the game's refueling sets the
    /// range back the same way). The range that goes with a fuel mass there (Brikan 2026-12-12: one ALM for both builds).
    public static class GameFuel
    {
        public static float RangeKmFor(float kg, float maxFuelKg, float maxRangeKm) =>
            maxFuelKg > 0f && kg > 0f ? maxRangeKm * kg / maxFuelKg : 0f;
    }
}
