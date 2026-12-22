#nullable disable
using System.Globalization;

namespace Alm.Core
{
    public static class Rules
    {
        public const int NoYear = int.MaxValue;

        /// Is an ammunition file present in the running game? Set by the game side (the game's own ini lookup); null =
        /// not checked (tests, tools). A store that is not present is not offered: its pick is refused with "not installed" - unless
        /// it stands in for an original the game has (Sheet.InstalledName): then it is offered and ALM loads that original (Plan.UseInstalled).
        public static Func<string, bool> Installed;

        /// "not installed" when the store is known to be missing from the running game, else null. With the sheet: a store that
        /// stands in for an original the game has (`substituted_from`, Sheet.InstalledName) is not missing.
        public static string InstalledReason(string store, Sheet sh = null)
        {
            var f = Installed;
            if (f == null || string.IsNullOrEmpty(store)) return null;
            if (store.StartsWith("part:", StringComparison.Ordinal)) return null;   // a part store is no ammunition file
            try { return f(store) || sh != null && !string.Equals(sh.InstalledName(store, f), store, StringComparison.OrdinalIgnoreCase) ? null : "not installed"; }
            catch { return null; }
        }

        /// Installed as a test for Sheet.InstalledName: false only for a store known to be missing from the running game.
        public static bool Has(string store) => InstalledReason(store) == null;

        /// The not-installed reason of what an option loads in a year (its store, and a container's round), with the sheet as above. The
        /// round is the one the container's own file names (no fallback), and is not asked about when the container loads its original.
        public static string InstalledReason(Option op, int year, Sheet sh = null)
        {
            if (op == null || op.IsEmpty || Installed == null) return null;
            var v = Resolve(op, year);
            if (v == null || v.Store.Length == 0) return null;
            return InstalledReason(v.Store, sh) ?? (v.Round.Length > 0 && Has(v.Store) ? InstalledReason(v.Round) : null);
        }

        /// The store an option loads in a given year: null = nothing can be loaded (unresolved table),
        /// a variant with Store "" = the table says None for that year.
        public static Variant Resolve(Option op, int year)
        {
            if (op == null || op.Variants.Count == 0) return null;
            if (op.DateBased.Length == 0) return op.Variants[0];
            int best = -100000; Variant pick = null;
            foreach (var v in op.Variants) if (v.From <= year && v.From > best) { best = v.From; pick = v; }
            return pick;
        }

        /// Why an option cannot be loaded in this year, or null.
        public static string YearReason(Option op, int year)
        {
            if (op == null || op.IsEmpty || year == NoYear) return null;
            if (op.DateBased.Length > 0)
            {
                var v = Resolve(op, year);
                if (v != null && v.Store.Length > 0) return null;
                int first = 0; bool any = false;
                foreach (var x in op.Variants) if (x.Store.Length > 0 && (!any || x.From < first)) { first = x.From; any = true; }
                if (any && year < first) return "from " + first.ToString(CultureInfo.InvariantCulture);
                return "not carried in " + year.ToString(CultureInfo.InvariantCulture);
            }
            if (op.Year > 0 && year < op.Year) return "from " + op.Year.ToString(CultureInfo.InvariantCulture);
            if (op.Until > 0 && year > op.Until) return "until " + op.Until.ToString(CultureInfo.InvariantCulture);
            return null;
        }

        public static string NationReason(Option op, string nation)
        {
            if (op == null || op.Nations.Count == 0 || string.IsNullOrEmpty(nation)) return null;
            foreach (var n in op.Nations) if (string.Equals(n, nation, StringComparison.OrdinalIgnoreCase)) return null;
            return string.Join("/", op.Nations) + " only";
        }

        /// The option of the mirror station that carries the same thing, or null.
        public static Option Mirror(Station pair, Option op)
        {
            if (pair == null || op == null) return null;
            if (op.IsEmpty) return pair.Empty;
            if (op.Part != null) return op.Part.Mirror.Length > 0 ? pair.Find(op.Part.Mirror) : null;   // part stores all have the value ""
            foreach (var o in pair.Options) if (!o.IsEmpty && o.Value == op.Value) return o;
            foreach (var o in pair.Options) if (!o.IsEmpty && o.StorePart == op.StorePart && o.Count == op.Count) return o;
            return null;
        }

        public static string Kg(double kg) => Math.Round(kg).ToString("#,0", CultureInfo.InvariantCulture) + " kg";
    }

    public sealed class Weights
    {
        public double StoresKg;      // stores without the fuel they hold
        public double StoresFuelKg;  // fuel in tanks and pods
        public double BuoysKg;
        public double InternalFuelKg;
        public double FuelKg;        // fuel on board at the chosen percentage (internal + stores)
        public double TakeoffKg;     // 0 when the sheet gives no base mass
        public double LimitKg;       // 0 = no limit
        public double AllStoresKg => StoresKg + StoresFuelKg + BuoysKg;
        public bool HasTakeoff => TakeoffKg > 0;
        /// kg over the limit; 0 when within it or when there is no limit to compare with
        public double ExcessKg => LimitKg > 0 && HasTakeoff && TakeoffKg > LimitKg ? TakeoffKg - LimitKg : 0;
        /// false = the limit is shown and warned about but does not stop a launch (low-confidence research figure)
        public bool LimitBlocks = true;
        public bool Blocked => ExcessKg > 0 && LimitBlocks;

        /// takeoff weight = base mass + (internal fuel + fuel in stores) x percentage + stores + buoys
        public static Weights Compute(double emptyKg, double maxFuelKg, double limitKg, double storesKg, double storesFuelKg, double buoysKg, int fuelPct, bool limitBlocks = true)
        {
            double f = Math.Max(0, Math.Min(100, fuelPct)) / 100.0;
            var w = new Weights { StoresKg = storesKg, StoresFuelKg = storesFuelKg, BuoysKg = buoysKg, InternalFuelKg = maxFuelKg, LimitKg = Math.Max(0, limitKg), LimitBlocks = limitBlocks };
            w.FuelKg = (maxFuelKg + storesFuelKg) * f;
            w.TakeoffKg = emptyKg > 0 ? emptyKg + w.FuelKg + storesKg + buoysKg : 0;
            return w;
        }
    }
}
