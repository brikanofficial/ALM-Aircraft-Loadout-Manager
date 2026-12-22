#nullable disable

namespace Alm.Core
{
    // What the Loadout tab's aircraft list offers and when it follows the Flight Deck tab. No game types here.
    public static class DeckList
    {
        /// The types the list offers: a station sheet and aircraft on board NOW. The game's own count (VehicleTypeOnBoard.Numbers)
        /// leaves out aircraft in a readying / launch task (FlightDeckTask takes them off) and in the air; landing adds them back.
        public static List<T> OnBoard<T>(IEnumerable<T> types, Func<T, int> onBoard, Func<T, bool> hasSheet)
            => (types ?? Enumerable.Empty<T>()).Where(t => t != null && onBoard(t) > 0 && hasSheet(t)).ToList();

        /// The type to select when `gone` is no longer offered (its last aircraft launched, was lost or moved): the first type after
        /// it in the previous list that is still offered, else the nearest one before it, else the first offered; null when none.
        public static T NextAfter<T>(IList<T> before, T gone, IList<T> now) where T : class
        {
            if (now == null || now.Count == 0) return null;
            int i = before == null || gone == null ? -1 : before.IndexOf(gone);
            if (i >= 0)
            {
                for (int k = i + 1; k < before.Count; k++) if (now.Contains(before[k])) return before[k];
                for (int k = i - 1; k >= 0; k--) if (now.Contains(before[k])) return before[k];
            }
            return now[0];
        }
    }

    /// Follows another list's selection only when THAT selection changes: adopting the Flight Deck tab's selected type on every
    /// refresh would snap a type the Flight Deck cannot select (its own list is rebuilt only on some events) back to the first
    /// airframe a fifth of a second later.
    public sealed class FollowSelection<T> where T : class
    {
        T _seen; bool _init;

        /// The other list's selection to adopt now, or null (unchanged since last time, not offered here, or already current).
        public T Next(T other, IList<T> offered, T current)
        {
            if (_init && ReferenceEquals(other, _seen)) return null;
            _init = true; _seen = other;
            return other != null && offered != null && offered.Contains(other) && !ReferenceEquals(other, current) ? other : null;
        }

        /// After this list told the other one (or could not): what the other one shows now is not a change to follow.
        public void Note(T other) { _init = true; _seen = other; }
    }
}
