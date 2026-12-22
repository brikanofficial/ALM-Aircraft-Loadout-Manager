#nullable disable
using Alm.Core;

namespace Alm
{
    /// Station sheets (FORMAT v2) from <mod folder>/stations/<aircraft>.json, read when first asked for.
    /// A missing or bad sheet gives null: that aircraft simply has no Loadout tab entry.
    /// Every sheet is read here, when its aircraft is first needed, and stays for the session: a session holds the sheets of
    /// the aircraft it has shown or spawned with a custom loadout, not every sheet of the mod.
    internal static class Catalog
    {
        static readonly Dictionary<string, Sheet> Cache = new Dictionary<string, Sheet>(StringComparer.OrdinalIgnoreCase);
        /// How long each sheet took to read (for the Loadout tab's first-open log line): "read in N ms"
        static readonly Dictionary<string, string> How = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        public static string HowLoaded(string aircraft) => !string.IsNullOrEmpty(aircraft) && How.TryGetValue(aircraft, out var h) ? h : "";
        public static string Dir => Path.Combine(Entry.ModDir ?? ".", "stations");

        public static int CountFiles()
        {
            try { return Directory.Exists(Dir) ? Directory.GetFiles(Dir, "*.json").Length : 0; }
            catch { return 0; }
        }

        public static Sheet Get(string aircraft)
        {
            if (string.IsNullOrEmpty(aircraft)) return null;
            if (Cache.TryGetValue(aircraft, out var s)) return s;
            s = null;
            try
            {
                string path = Path.Combine(Dir, aircraft.ToLowerInvariant() + ".json");
                if (File.Exists(path))
                {
                    var sw = System.Diagnostics.Stopwatch.StartNew();
                    // Keel's activity journal while ALM reads the file (once per aircraft and session: sheets are cached)
                    using (Activity.Begin(AlmActivityKind.Other, "load sheet: " + aircraft))
                    {
                        var sheet = Sheet.Parse(File.ReadAllText(path));
                        if (sheet.Usable && !string.Equals(sheet.Aircraft, aircraft, StringComparison.OrdinalIgnoreCase))
                        {
                            sheet.Usable = false;
                            sheet.Problems.Add("the file is for '" + sheet.Aircraft + "'");
                        }
                        if (sheet.Usable)
                        {
                            s = sheet;
                            // rows of an ALM station overlay exist only when the overlay is in the running game's ini
                            if (sheet.AddedStations.Count > 0 && !StationOverlays.Active(aircraft, sheet.AddedOverlayHash))
                            {
                                var ov = StationOverlays.Find(aircraft);
                                int n = sheet.DropStations(sheet.AddedStations);
                                n += sheet.DropFamilies(sheet.AddedFamilies);
                                Entry.Warn("Sheet " + aircraft + ": " + n + " added stations / station families hidden (" + (ov == null ? "no overlay file" : !StationOverlays.Enabled ? "AddedStations=false" : ov.Hash != sheet.AddedOverlayHash ? "overlay " + ov.Hash + " is not the sheet's " + sheet.AddedOverlayHash : "overlay not applied") + ").");
                                sheet.AddedStations.Clear(); sheet.AddedFamilies.Clear();
                            }

                            if (sheet.Problems.Count > 0) Entry.Warn("Sheet " + aircraft + ": " + string.Join("; ", sheet.Problems));
                            // notes worth a log line (once per aircraft: sheets are cached); no UI
                            foreach (var n in sheet.Notes)
                                if (n.Kind == "empty_mass_not_given" || n.Kind == "parts_geometry_stale" || n.Kind == "counts_not_computed" || n.Kind == "counts_stale" || n.Kind == "strip_stale")
                                    Entry.Info("Sheet " + aircraft + " note " + n.Kind + (n.Detail.Length > 0 ? ": " + n.Detail : ""));
                        }
                        else Entry.Warn("Sheet " + aircraft + " cannot be used, no custom loadouts for this aircraft: " + string.Join("; ", sheet.Problems));
                    }
                    How[aircraft] = "read in " + sw.Elapsed.TotalMilliseconds.ToString("0.0", System.Globalization.CultureInfo.InvariantCulture) + " ms";
                }
            }
            catch (Exception ex) { Entry.Error("Sheet " + aircraft, ex); s = null; }
            Cache[aircraft] = s;
            return s;
        }
    }

    /// Is an ammunition file present in the running game? The game's own lookup (Utils.openIniFile without an error
    /// line, as MemoryContainers reads), memoized until the game's ini cache is invalidated (IniHandler.CacheVersion). Rules.Installed
    /// points here: a sheet option whose store the game does not have is not offered, unless the store stands in for an original the
    /// game has (Sheet.InstalledName; ALM then loads that original, Plan.UseInstalled).
    internal static class InstalledStores
    {
        static readonly Dictionary<string, bool> Memo = new Dictionary<string, bool>(StringComparer.OrdinalIgnoreCase);
        static int _version = int.MinValue;

        public static bool Has(string store)
        {
            if (string.IsNullOrEmpty(store) || store.StartsWith("alm3_", StringComparison.OrdinalIgnoreCase)) return true;   // plugin-made racks
            try
            {
                if (_version != SeaPower.IniHandler.CacheVersion) { Memo.Clear(); _version = SeaPower.IniHandler.CacheVersion; }
                if (Memo.TryGetValue(store, out bool hit)) return hit;
                bool ok = SeaPower.Utils.openIniFile("/ammunition", "/" + store + ".ini", false) != null;
                Memo[store] = ok;
                if (!ok) Entry.Info("Store " + store + " is not in the running game: options with it are not offered (one that stands in for an original the game has loads that original).");
                return ok;
            }
            catch { return true; }      // when the game cannot be asked, offer it
        }
    }

    /// Where a store comes from, by the running game's content layers (FileManager): "" = the base game has
    /// ammunition/<store>.ini (a mod may override the file - the store is still the base game's), else the name of the layer the game
    /// reads it from (a Workshop or StreamingAssets mod, "user"); null = not found / the game cannot be asked (nothing is hidden).
    /// ModDuplicates.Origin points here. Memoized until the game's ini cache is invalidated.
    internal static class StoreOrigins
    {
        static readonly Dictionary<string, string> Memo = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        static int _version = int.MinValue;
        static bool _logged;

        public static string Of(string store)
        {
            if (string.IsNullOrEmpty(store)) return null;
            if (store.StartsWith("alm3_", StringComparison.OrdinalIgnoreCase)) return "Aircraft Loadout Manager";   // plugin-made racks
            try
            {
                if (_version != SeaPower.IniHandler.CacheVersion) { Memo.Clear(); _version = SeaPower.IniHandler.CacheVersion; }
                if (Memo.TryGetValue(store, out var hit)) return hit;
                if (!SeaPower.Singleton<SeaPower.FileManager>.InstanceExists()) return null;
                var fm = SeaPower.Singleton<SeaPower.FileManager>.Instance;
                string rel = "ammunition/" + store + ".ini", r;
                if (fm.GetFile(rel, SeaPower.LayerKind.Base) != null) r = "";
                else
                {
                    string full = fm.GetFile(rel, SeaPower.LayerKind.All);
                    if (full == null) r = null;
                    else { string mod = fm.GetModSourceForFile(Path.GetFullPath(full)); r = string.IsNullOrEmpty(mod) ? "user" : mod; }
                }
                Memo[store] = r;
                return r;
            }
            catch (Exception ex)
            {
                if (!_logged) { _logged = true; Entry.Warn("Store origins cannot be read (mod duplicates are not hidden): " + ex.Message); }
                return null;
            }
        }
    }
}
