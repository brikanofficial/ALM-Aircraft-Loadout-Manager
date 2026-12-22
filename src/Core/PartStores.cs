#nullable disable
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;

namespace Alm.Core
{
    /// A part store (FORMAT.md 15a) - an optional sub-model of the aircraft (EA-6B: the three AN/ALQ-99 pods, MD 500: the MAD
    /// bird) offered as the store of a station. Option id "part:<SubModel>", kind "part", value "": a real pick that writes no
    /// Station line; what it changes are the hide list (its part rule), the loadout's SensorsToRemove and AdditionalMass.
    public sealed class PartStore
    {
        public string Submodel = "", Label = "", Icon = "", Mirror = "";
        public List<int> Sensors = new List<int>();
        public double MassKg;
    }

    /// `part_sensors` (FORMAT.md 16e): sensors mounted on an optional sub-model that is no part store (a pod the aircraft
    /// carries by its loadout, e.g. the J-15DT's ECM pods): a custom loadout removes them exactly when it hides the sub-model.
    public sealed class PartSensor
    {
        public string Part = "";
        public List<int> Sensors = new List<int>();
    }

    /// The sheet's `part_stores` block and what a custom loadout writes from it.
    public sealed class PartStores
    {
        public List<int> Sensors = new List<int>();
        public double BaseMassKg; public int MassSystem = 1;

        public static PartStores Parse(object o)
        {
            if (Json.Obj(o) == null) return null;
            var p = new PartStores { BaseMassKg = Json.D(o, "base_mass_kg"), MassSystem = Math.Max(1, Json.I(o, "mass_system", 1)) };
            foreach (var x in Json.A(o, "sensors")) if (x is double d) p.Sensors.Add((int)d);
            return p;
        }

        /// Every part option of the sheet, in station order.
        public static IEnumerable<Option> All(Sheet sh)
        {
            foreach (var st in sh.Stations) foreach (var op in st.Options) if (op.Part != null) yield return op;
        }

        /// The part options a loadout's picks carry (option ids and family codes alike).
        public static List<Option> Picked(Sheet sh, IEnumerable<KeyValuePair<string, string>> picks)
        {
            var l = new List<Option>();
            if (sh == null || picks == null) return l;
            foreach (var kv in picks) { var op = Picking.PartStoreOf(sh.Find(kv.Key), kv.Value); if (op != null) l.Add(op); }
            return l;
        }

        /// `<Loadout>_SensorsToRemove`: the base preset's numbers that belong to no pod, plus the sensors of the pods the loadout
        /// does not carry; ascending, "" = no key. A part store's sensor goes when NONE of the part options that carry it is
        /// picked (the two halves of a pod pair share one sensor); a `part_sensors` sensor goes exactly when the loadout
        /// hides its sub-model (`hidden` = the loadout's SubModelsToHide).
        public static string SensorsToRemove(Sheet sh, string basePreset, ICollection<Option> picked, ICollection<string> hidden = null)
        {
            var mine = new HashSet<int>();
            if (sh.PartStores != null) foreach (int n in sh.PartStores.Sensors) mine.Add(n);
            foreach (var ps in sh.PartSensors) foreach (int n in ps.Sensors) mine.Add(n);
            var set = new SortedSet<int>();
            foreach (var t in (basePreset ?? "").Split(','))
                if (int.TryParse(t.Trim(), NumberStyles.Integer, CultureInfo.InvariantCulture, out int n) && !mine.Contains(n)) set.Add(n);
            var kept = new HashSet<int>();
            if (picked != null) foreach (var op in picked) if (op?.Part != null) foreach (int n in op.Part.Sensors) kept.Add(n);
            foreach (var op in All(sh)) if (picked == null || !picked.Contains(op)) foreach (int n in op.Part.Sensors) if (!kept.Contains(n)) set.Add(n);
            if (hidden != null)
                foreach (var ps in sh.PartSensors)
                    if (hidden.Contains(ps.Part, StringComparer.OrdinalIgnoreCase)) foreach (int n in ps.Sensors) set.Add(n);
            return string.Join(",", set.Select(n => n.ToString(CultureInfo.InvariantCulture)));
        }

        /// The one `AdditionalMass` of the loadout: base_mass_kg + the picked part stores (it replaces the base preset's value).
        public static double AdditionalMass(Sheet sh, IEnumerable<Option> picked) => sh.PartStores.BaseMassKg + picked.Sum(op => op.Part.MassKg);

        /// Aircraft -> stations_hash of its sheet before the launcher stations were folded into their main stations or the pods became
        /// stores. A loadout saved for that sheet is brought over; on a sheet with part stores its empty stations get the base preset's pods.
        static readonly Dictionary<string, string> EarlierStations = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
        {
            ["usn_ea-6b"] = "8c8a4647bfd1e74b", ["wp_taifun"] = "1d8da03eb26f1ef5", ["wp_taifun_ew"] = "6e8c0f1f1caeccea", ["spa_md500"] = "7d37af6a9168da73",
        };

        /// Aircraft -> stations_hash of an earlier sheet that already had its part stores: a loadout saved for it keeps its own pod picks.
        static readonly Dictionary<string, string> EarlierStationsWithPods = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
        {
            ["usn_ea-6b"] = "1fdd018d0756a491", ["spa_md500"] = "e0f61c79cb28f03f",
        };

        /// True = the loadout was made for an earlier sheet of the aircraft and is now a loadout of `sheet`.
        public static bool BringOver(LoadoutDef d, Sheet sheet)
        {
            if (d == null || sheet == null || !d.StaleFor(sheet)) return false;
            // earlier stations: the table's entry for the aircraft, or a hash the sheet names itself (`brought_over_from`)
            bool known = (EarlierStations.TryGetValue(sheet.Aircraft, out string old) && string.Equals(d.StationsHash, old, StringComparison.OrdinalIgnoreCase))
                         || sheet.BroughtOverFrom.Contains((d.StationsHash ?? "").Trim().ToLowerInvariant());
            if (!known) return false;
            foreach (var gone in d.Picks.Keys.Where(k => sheet.Find(k) == null).ToList()) d.Picks.Remove(gone);
            // a loadout saved for a sheet that already had its part stores chose its pods itself - an empty pod station stays
            // empty; only the stations that are gone are dropped
            bool hadParts = EarlierStationsWithPods.TryGetValue(sheet.Aircraft, out string podHash) && string.Equals(d.StationsHash, podHash, StringComparison.OrdinalIgnoreCase);
            var bp = sheet.PartStores == null || hadParts ? null : sheet.FindPreset(d.BasePreset);
            if (bp != null)
            {
                foreach (var kv in bp.Picks)
                    if (Picking.PartStoreOf(sheet.Find(kv.Key), kv.Value) != null && (!d.Picks.TryGetValue(kv.Key, out var have) || have == "empty")) d.Picks[kv.Key] = kv.Value;
                // On the earlier sheet the pod's sensor followed the base preset: a station the loadout left empty gets the pod when
                // the base preset keeps the pod's sensor, so the loadout keeps the jammer / laser it had.
                var removed = new HashSet<int>();
                foreach (var t in (bp.SensorsToRemove ?? "").Split(','))
                    if (int.TryParse(t.Trim(), NumberStyles.Integer, CultureInfo.InvariantCulture, out int n)) removed.Add(n);
                foreach (var st in sheet.Stations)
                {
                    if (d.Picks.TryGetValue(st.Id, out var have) && have != "empty") continue;
                    var op = st.Options.FirstOrDefault(o => o.Part != null && o.Part.Sensors.Count > 0 && !o.Part.Sensors.Exists(removed.Contains));
                    if (op != null) d.Picks[st.Id] = op.Id;
                }
            }
            d.StationsHash = sheet.StationsHash;
            return true;
        }
    }
}
