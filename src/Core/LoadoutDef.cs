#nullable disable
using System.Globalization;
using System.Text;

namespace Alm.Core
{
    public sealed class BuoySlot
    {
        public string Store = ""; public int Count;
        public BuoySlot Clone() => new BuoySlot { Store = Store, Count = Count };
    }

    /// A custom loadout: what the player picked. Its game name is derived from its content, so the same picks
    /// always give the same name (in every mission and every save) and a name never changes meaning.
    public sealed class LoadoutDef
    {
        public const string Prefix = "ALM3_";

        public string Aircraft = "";
        public string BasePreset = "";   // stock loadout it was started from: supplies the keys that are not per station
        public string Label = "";        // display only, not part of the name
        public int FuelPct = 100;
        public Dictionary<string, string> Picks = new Dictionary<string, string>(StringComparer.Ordinal);   // station id -> option id (non-empty picks)
        public List<BuoySlot> Buoys = new List<BuoySlot>();
        /// the sheet's stations_hash when the loadout was made ("" = unknown, made before sheet revision 4); not part of the name
        public string StationsHash = "";
        /// "VTOL launch" box. Part of the name only when set by hand (on / off): auto loadouts' names leave it out, and
        /// the box state of a name is then always the same (auto follows the weight, which the content fixes).
        public VtolMode Vtol = VtolMode.Auto;

        /// True when the aircraft's stations changed since this loadout was made (both hashes known and different):
        /// its station / option ids may now mean something else, so the loadout must not be used.
        public bool StaleFor(Sheet sheet) => sheet != null && StationsHash.Length > 0 && sheet.StationsHash.Length > 0
            && !string.Equals(StationsHash, sheet.StationsHash, StringComparison.OrdinalIgnoreCase);

        public static bool IsCustomName(string loadoutName) => loadoutName != null && loadoutName.StartsWith(Prefix, StringComparison.Ordinal);

        public string Canonical()
        {
            var sb = new StringBuilder();
            sb.Append(Aircraft.ToLowerInvariant()).Append('\n').Append(BasePreset).Append('\n').Append(FuelPct.ToString(CultureInfo.InvariantCulture)).Append('\n');
            foreach (var k in Picks.Keys.OrderBy(x => x, StringComparer.Ordinal))
                if (Picks[k] != "empty" && !string.IsNullOrEmpty(Picks[k])) sb.Append(k).Append('=').Append(Picks[k]).Append('\n');
            foreach (var b in Buoys)
                if (b.Count > 0 && !string.IsNullOrEmpty(b.Store)) sb.Append("buoy ").Append(b.Store.ToLowerInvariant()).Append(' ').Append(b.Count.ToString(CultureInfo.InvariantCulture)).Append('\n');
            if (Vtol != VtolMode.Auto) sb.Append("vtol ").Append(VtolLaunch.ToText(Vtol)).Append('\n');
            return sb.ToString();
        }

        /// The loadout name the game sees. Lower-case hex only after the prefix: Utils.BuildLoadouts adds an
        /// "Empty" / "Ferry" loadout to an aircraft whenever any section name contains those words.
        public string Name
        {
            get
            {
                ulong h = 14695981039346656037UL;
                foreach (byte b in Encoding.UTF8.GetBytes(Canonical())) { h ^= b; h *= 1099511628211UL; }
                return Prefix + h.ToString("x16", CultureInfo.InvariantCulture).Substring(0, 12);
            }
        }

        public Dictionary<string, object> ToJson()
        {
            var picks = new List<object>();
            foreach (var k in Picks.Keys.OrderBy(x => x, StringComparer.Ordinal))
                picks.Add(new Dictionary<string, object> { ["station"] = k, ["option"] = Picks[k] });
            var buoys = new List<object>();
            foreach (var b in Buoys) buoys.Add(new Dictionary<string, object> { ["store"] = b.Store, ["count"] = b.Count });
            return new Dictionary<string, object>
            {
                ["aircraft"] = Aircraft, ["label"] = Label, ["base"] = BasePreset, ["fuel_pct"] = FuelPct, ["picks"] = picks, ["buoys"] = buoys,
                ["stations_hash"] = StationsHash, ["vtol"] = VtolLaunch.ToText(Vtol),
            };
        }

        public static LoadoutDef FromJson(object o)
        {
            if (Json.Obj(o) == null) return null;
            var d = new LoadoutDef
            {
                Aircraft = Json.S(o, "aircraft").ToLowerInvariant(), Label = Json.S(o, "label"), BasePreset = Json.S(o, "base"),
                FuelPct = Math.Max(5, Math.Min(100, Json.I(o, "fuel_pct", 100))), StationsHash = Json.S(o, "stations_hash").Trim().ToLowerInvariant(),
                Vtol = VtolLaunch.Parse(Json.S(o, "vtol")),
            };
            if (d.Aircraft.Length == 0) return null;
            foreach (var p in Json.A(o, "picks"))
            {
                string s = Json.S(p, "station"), op = Json.S(p, "option");
                if (s.Length > 0 && op.Length > 0) d.Picks[s] = op;
            }
            foreach (var b in Json.A(o, "buoys"))
            {
                var x = new BuoySlot { Store = Json.S(b, "store"), Count = Math.Max(0, Json.I(b, "count")) };
                if (x.Store.Length > 0) d.Buoys.Add(x);
            }
            return d;
        }
    }
}
