#nullable disable
using Alm.Core;
using SeaPower;

namespace Alm
{
    /// Turns a custom loadout into what the game needs: plugin-named sections and keys in the aircraft's cached
    /// ini (memory only, never written to disk) and a Loadout object built the way Utils.BuildLoadouts builds
    /// stock ones. Stock sections and stock keys are never changed or removed.
    internal static class Builder
    {
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        public static IniHandler Ini(string aircraft)
        {
            StationOverlays.Ensure(aircraft);   // added stations are in the cached ini before ALM reads it (no-op without an overlay)
            return Utils.openIniFile("/aircraft", "/" + aircraft + ".ini");
        }

        /// The year the game resolves DateBased_ stores with (Utils.ResolveDateBasedAmmo).
        public static int Year()
        {
            try
            {
                if (Utils.DateBasedAmmoYearOverride > 0) return Utils.DateBasedAmmoYearOverride;
                if (Singleton<SeaPower.Environment>.InstanceExists()) return Singleton<SeaPower.Environment>.Instance.Year;
            }
            catch (Exception ex) { Entry.Error("Mission year", ex); }
            return Rules.NoYear;
        }

        /// Stations of the weapon systems that hold the buoy stations: any of them can carry a buoy group, because
        /// the hardpoint loader places a group relative to the station it is written on. (Plan.Build leaves out
        /// the ones the picks use.)
        static readonly Dictionary<string, (int Version, List<BuoyAnchor> List)> AnchorCache = new Dictionary<string, (int, List<BuoyAnchor>)>(StringComparer.OrdinalIgnoreCase);

        public static List<BuoyAnchor> ExtraAnchors(Sheet sheet, IniHandler ini = null)
        {
            if (AnchorCache.TryGetValue(sheet.Aircraft, out var hit) && hit.Version == IniHandler.CacheVersion) return hit.List;
            var list = ReadExtraAnchors(sheet, ini);
            AnchorCache[sheet.Aircraft] = (IniHandler.CacheVersion, list);
            return list;
        }

        static List<BuoyAnchor> ReadExtraAnchors(Sheet sheet, IniHandler ini)
        {
            var list = new List<BuoyAnchor>();
            if (!Config.BorrowStationsForBuoys || !sheet.Buoys.HasPool) return list;
            if (sheet.Buoys.Spare.Count > 0) return BuoyPool.OrderedSpares(sheet.Buoys);   // revision 4: the sheet lists them
            try
            {
                ini = ini ?? Ini(sheet.Aircraft);
                if (ini == null) return list;
                foreach (int k in sheet.Buoys.Stations.Select(a => a.System).Distinct())
                {
                    string sec = "WeaponSystem" + k;
                    int n = ini.readValue(sec, "NumberOfStations", 0);
                    for (int j = 1; j <= n; j++)
                    {
                        if (sheet.Buoys.Stations.Exists(a => a.System == k && a.Station == j)) continue;
                        var p = ini.readValue(sec, "Station" + j, UnityEngine.Vector3.zero);
                        var r = ini.readValue(sec, "Station" + j + "Rotation", UnityEngine.Vector3.zero);
                        list.Add(new BuoyAnchor { System = k, Station = j, Position = new double[] { p.x, p.y, p.z }, Rotation = new double[] { r.x, r.y, r.z } });
                    }
                }
            }
            catch (Exception ex) { Entry.Error("Free stations of " + sheet.Aircraft, ex); list.Clear(); }
            return list;
        }

        /// How many buoy types the current picks leave room for.
        public static int MaxBuoyTypes(Sheet sheet, Editor ed)
        {
            var picks = ed.Picks.Where(kv => kv.Value != "empty").ToDictionary(kv => kv.Key, kv => kv.Value, StringComparer.Ordinal);
            int n = sheet.Buoys.Stations.Count + BuoyPool.FreeExtras(sheet, picks, ExtraAnchors(sheet)).Count;
            // never more rows than there are buoy types to choose from
            return Math.Max(1, Math.Min(n, sheet.Buoys.Types.Count));
        }

        /// Makes sure the loadout's sections are in the aircraft's ini. Safe to call any number of times.
        public static IniHandler Inject(Sheet sheet, LoadoutDef def, out string error)
        {
            error = null;
            var ini = Ini(sheet.Aircraft);
            if (ini == null) { error = "The aircraft file " + sheet.Aircraft + ".ini could not be opened."; return null; }
            // Keel's activity journal - racks placed (Plan.Build, in-memory containers) and sections written. An aircraft spawned with a
            // custom loadout comes here once per aircraft (createAircraft prefix): the same loadout is written at most once a minute.
            using (Activity.Once("inject|" + sheet.Aircraft + "|" + def.Name, 60, AlmActivityKind.GameAction, "place racks: " + sheet.Aircraft + " " + (string.IsNullOrEmpty(def.Label) ? def.Name : def.Label + " (" + def.Name + ")")))
            {
                var plan = Plan.Build(sheet, def, Year(), ExtraAnchors(sheet, ini));
                foreach (var d in plan.Dropped)                    // research-withdrawn stores of an older custom loadout
                    Entry.Info("Custom loadout " + DisplayName(def) + " (" + sheet.Aircraft + "): left out " + d);
                if (!plan.Ok) { error = string.Join(" ", plan.Errors); return null; }
                foreach (var (store, original) in plan.Fallbacks)   // Plan.UseInstalled: a replacement the running game lacks loads its original
                    if (Told.Add(sheet.Aircraft + "|" + store)) Entry.Info(sheet.Aircraft + ": " + store + " is not installed - ALM loads " + original + " instead.");
                BaseCopies.Prepare(plan, sheet.Aircraft);         // [BaseCopy] stores load the base game's own file (before the racks register)
                MemoryContainers.Prepare(plan, sheet.Aircraft);   // in-memory racks exist before the game reads them
                foreach (var c in plan.Copies)
                {
                    var src = ini.doesSectionExist(c.From) ? ini.GetSectionKeyValues(c.From) : null;
                    if (src != null) ini.AddSection(c.To, new Dictionary<string, string>(src));
                }
                foreach (var k in plan.Keys) ini.AddSectionKey(k.Section, k.Key, k.Value);
                string ready = "30", cool = "30";
                foreach (var s in plan.Sections)
                {
                    ini.AddSection(s.Key, new Dictionary<string, string>(s.Value));
                    if (s.Value.TryGetValue("ReadyUpTime", out var r)) ready = r;
                    if (s.Value.TryGetValue("CoolDownTime", out var c)) cool = c;
                }
                // hardpoint systems the sheet does not know (no stock loadout loads them) still need a section of their own,
                // or the game reads their base section as a launcher when it counts the loadout's ammunition
                int n = ini.readValue("WeaponSystems", "NumberOfWeaponSystems", 0);
                for (int k = 1; k <= n; k++)
                {
                    string main = "WeaponSystem" + k, sec = main + plan.Name;
                    if (plan.Sections.ContainsKey(sec) || ini.doesSectionExist(sec)) continue;
                    if (!string.Equals(ini.readValue(main, "Type", "", false), "Hardpoint", StringComparison.OrdinalIgnoreCase)) continue;
                    ini.AddSection(sec, new Dictionary<string, string> { ["ReadyUpTime"] = ready, ["CoolDownTime"] = cool });
                }
                return ini;
            }
        }

        /// The game's Loadout for a custom loadout, built as Utils.BuildLoadouts builds stock ones.
        public static Loadout Build(Sheet sheet, LoadoutDef def, out string error)
        {
            var ini = Inject(sheet, def, out error);
            if (ini == null) return null;
            var lo = new Loadout(def.Name) { OwnerIni = ini };
            var magazines = new List<string>();
            int n = ini.readValue("WeaponSystems", "NumberOfWeaponSystems", 0);
            for (int k = 1; k <= n; k++)
            {
                string main = "WeaponSystem" + k, sec = main + lo.Name;
                if (ini.doesSectionExist(sec))
                {
                    if (ini.doesKeyExist(sec, "Type")) Utils.ReadAmmoFromWeaponSystem(ini, lo, sec, magazines);
                    else if (ini.doesSectionExist(main)) Utils.ReadAmmoFromHardpointSystem(ini, lo, main);
                }
                else if (ini.doesSectionExist(main)) Utils.ReadAmmoFromWeaponSystem(ini, lo, main, magazines);
            }
            if (!Utils.LoadoutHasSupplySystemOverride(ini, lo)) Utils.ReadAmmoFromDefaultSupplySystems(ini, lo);
            SetDisplayName(def);
            return lo;
        }

        public static string DisplayName(LoadoutDef def) => "★ " + (def.Label.Length > 0 ? def.Label : "Custom " + def.Name.Substring(LoadoutDef.Prefix.Length, 4));

        public static void SetDisplayName(LoadoutDef def)
        {
            try { Singleton<LanguageResourceHandler>.Instance.LanguageDictionary["loadoutnames" + def.Name.ToLower()] = DisplayName(def); }
            catch (Exception ex) { Entry.Error("Loadout display name", ex); }
        }

        /// Called before the game creates any aircraft: a custom loadout name gets its sections back (after a
        /// reload, or when the ini cache was rebuilt). Stock names return at once.
        public static void EnsureByName(string aircraft, string loadoutName)
        {
            if (!LoadoutDef.IsCustomName(loadoutName) || string.IsNullOrEmpty(aircraft)) return;
            var def = Registry.Find(loadoutName);
            var sheet = Catalog.Get(aircraft);
            if (def == null || sheet == null)
            {
                Entry.Warn("Custom loadout " + loadoutName + " of " + aircraft + " is not known any more (custom_loadouts.json or the sheet is missing): the aircraft loads without stores.");
                LoadoutTrouble.Mark(aircraft, loadoutName, def == null ? "it is no longer in ALM's saved loadouts" : "ALM has no station sheet for this aircraft any more");
                return;
            }
            PartStores.BringOver(def, sheet);   // brings a loadout of earlier stations over
            if (def.StaleFor(sheet))
            {
                Entry.Warn("Custom loadout " + loadoutName + " of " + aircraft + " was made for other stations (stations_hash " + def.StationsHash + ", sheet " + sheet.StationsHash + "): dropped, the aircraft loads without stores.");
                LoadoutTrouble.Mark(aircraft, loadoutName, "the aircraft's stations changed since it was saved");
                return;
            }
            if (Inject(sheet, def, out string error) == null)
            {
                Entry.Warn("Custom loadout " + loadoutName + " of " + aircraft + ": " + error);
                LoadoutTrouble.Mark(aircraft, loadoutName, "its stores could not be placed");
            }
            else LoadoutTrouble.Clear(aircraft, loadoutName);
        }
    }
}
