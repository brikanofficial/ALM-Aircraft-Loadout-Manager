#nullable disable
namespace Alm.Core
{
    /// Launch points (and elevators) with VTOL_AllowedLoadouts admit a VTOL launch only for the loadout NAMES they list
    /// (FlightDeckPoint.CheckSupport, 261130). A custom loadout's game name (ALM3_...) is in no list, so the plugin's
    /// CheckSupport prefixes ask with the name of its BASE stock loadout instead (the one it inherits its loadout-wide keys
    /// from): a custom loadout launches wherever its base stock loadout can. Every other name is left as it is.
    public static class VtolNames
    {
        // custom loadout name -> base stock loadout name ("" = none known: the name is left as it is)
        static readonly Dictionary<string, string> Known = new Dictionary<string, string>(StringComparer.Ordinal);
        static readonly object Gate = new object();

        /// The game's loadout name of a stock preset key ("Strike@Japan" -> "Strike").
        public static string BaseName(string presetKey)
        {
            if (string.IsNullOrEmpty(presetKey)) return "";
            int at = presetKey.IndexOf('@');
            return (at < 0 ? presetKey : presetKey.Substring(0, at)).Trim();
        }

        /// Called for every custom loadout the plugin builds, orders or asks a deck about.
        public static void Remember(LoadoutDef def)
        {
            if (def == null) return;
            lock (Gate) Known[def.Name] = BaseName(def.BasePreset);
        }

        /// The name a launch point should check for vtolLoadout: the base stock loadout's name when vtolLoadout is a custom
        /// loadout name with a known base (from Remember, else from saved: the saved custom loadouts), otherwise vtolLoadout.
        public static string ForCheck(string vtolLoadout, Func<string, LoadoutDef> saved = null)
        {
            if (!LoadoutDef.IsCustomName(vtolLoadout)) return vtolLoadout;
            string b;
            lock (Gate)
            {
                if (Known.TryGetValue(vtolLoadout, out b)) return b.Length > 0 ? b : vtolLoadout;
            }
            var d = saved?.Invoke(vtolLoadout);
            b = d != null && d.Name == vtolLoadout ? BaseName(d.BasePreset) : "";
            lock (Gate) Known[vtolLoadout] = b;   // also remembers "not known" so the game's per-frame checks stay cheap
            return b.Length > 0 ? b : vtolLoadout;
        }

        /// A base name is known for this custom loadout name (for log lines and the Ready / Launch note).
        public static string BaseOf(string customName)
        {
            lock (Gate) return customName != null && Known.TryGetValue(customName, out var b) ? b : "";
        }
    }
}
