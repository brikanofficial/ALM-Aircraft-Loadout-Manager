#nullable disable
using System;

namespace Alm.Core
{
    /// The aircraft count of the Loadout tab, "[-] n / max [+]" - how many aircraft its Ready and Launch buttons order.
    /// max = the aircraft of the selected squadron that can be ordered now: the squadron's aircraft in the hangar (the game takes
    /// them off Squadron.Numbers when a launch task is made and gives each one back when its post-flight cool-down ends or the order is
    /// canceled), never more than the game's own Flight Deck tab offers (1 .. min(Numbers, DeckParkSlots)) and never less than 1
    /// while the squadron has an aircraft (the tab always let one be ordered; DeckParkSlots is 1 for a deck whose file does not
    /// name it and could be 0 in a mod's file).
    /// n starts at 1, goes back to 1 with another squadron (another aircraft type has other squadrons), follows max down and is
    /// never raised by itself - except from 0 back to 1 when aircraft are available again.
    public sealed class OrderCount
    {
        /// How many aircraft of a squadron with `squadronNumbers` aircraft in the hangar can be ordered on a deck with `deckParkSlots`.
        public static int MaxFor(int squadronNumbers, int deckParkSlots) =>
            squadronNumbers < 1 ? 0 : Math.Max(1, Math.Min(squadronNumbers, deckParkSlots));

        object _squadron;

        /// The count an order takes: 1 .. Max, 0 when nothing is available.
        public int N { get; private set; }
        public int Max { get; private set; }
        public bool CanLess => N > 1;
        public bool CanMore => N < Max;

        /// Called on every refresh of the tab with the selected squadron (compared by reference, null = none) and its MaxFor.
        /// True = N or Max changed (the controls are written only then).
        public bool Sync(object squadron, int max)
        {
            if (max < 0 || squadron == null) max = 0;
            int n = !ReferenceEquals(squadron, _squadron) || N < 1 ? 1 : N;
            n = max < 1 ? 0 : Math.Min(n, max);
            _squadron = squadron;
            if (n == N && max == Max) return false;
            N = n; Max = max;
            return true;
        }

        /// "-" (-1) and "+" (+1): within 1 .. Max. True = N changed.
        public bool Step(int delta)
        {
            if (Max < 1) return false;
            int n = Math.Max(1, Math.Min(Max, N + delta));
            if (n == N) return false;
            N = n;
            return true;
        }

        /// What an order really takes when the squadron has `max` available at that moment (the deck may have changed since the last refresh).
        public static int Ordered(int wanted, int max) => max < 1 ? 0 : Math.Max(1, Math.Min(wanted, max));
    }

    /// The header row of the Loadout tab. The aircraft, squadron and loadout pickers share the width between the tab's left
    /// edge and the aircraft count as star columns (weights 3 : 4 : 4); the count and the right group keep their own size.
    public static class HeaderRow
    {
        public const int AircraftWeight = 3, SquadronWeight = 4, LoadoutWeight = 4;
        /// the margins of the count ("[-] n / max [+]") between the loadout picker and the right group
        public const int CountMarginLeft = 2, CountMarginRight = 10;
        /// each picker ends with a 4 px margin: a column is its picker's width + 4
        const int Gap = 4;

        /// The minimum column widths (aircraft, squadron, loadout) for `available` px: the pickers' full widths
        /// (180 / 110 / 140, in a narrow tab 112 / 72 / 88) while they fit, else none - the columns then shrink below them and
        /// nothing is pushed out of the row.
        public static (int Aircraft, int Squadron, int Loadout) Minimums(double available)
        {
            if (available >= 180 + 110 + 140 + 3 * Gap) return (180 + Gap, 110 + Gap, 140 + Gap);
            if (available >= 112 + 72 + 88 + 3 * Gap) return (112 + Gap, 72 + Gap, 88 + Gap);
            return (0, 0, 0);
        }

        /// The column widths a grid gives the three star columns in `available` px with those minimums (a column that would fall
        /// under its minimum keeps the minimum, the others share the rest by weight): what the row looks like at a given width.
        public static (double Aircraft, double Squadron, double Loadout) Widths(double available)
        {
            var (ma, ms, ml) = Minimums(available);
            double[] min = { ma, ms, ml }, w = { AircraftWeight, SquadronWeight, LoadoutWeight }, got = new double[3];
            var held = new bool[3];
            available = Math.Max(0, available);
            for (int pass = 0; pass < 3; pass++)
            {
                double rest = available, weights = 0;
                for (int i = 0; i < 3; i++) { if (held[i]) rest -= min[i]; else weights += w[i]; }
                bool again = false;
                for (int i = 0; i < 3; i++)
                {
                    if (held[i]) { got[i] = min[i]; continue; }
                    got[i] = Math.Max(0, rest) * w[i] / weights;
                    if (got[i] < min[i]) { held[i] = true; again = true; }
                }
                if (!again) break;
            }
            return (got[0], got[1], got[2]);
        }
    }
}
