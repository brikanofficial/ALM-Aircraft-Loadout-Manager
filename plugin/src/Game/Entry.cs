#nullable disable
using System.Diagnostics;
using System.Reflection;
using System.Runtime.CompilerServices;
using AnchorChain;
using BepInEx.Logging;
using Alm.Core;
using HarmonyLib;
using Settings;

namespace Alm
{
    /// Aircraft Loadout Manager - an Anchor Chain mod, started by R.A.T.S. Keel (Workshop 3835527459).
    /// The UI controls come from Controls & Settings (Workshop 3839698527); Keel / Anchor Chain start it first.
    /// ALM's game-independent code (Alm.Core) is its own library next to this DLL, AircraftLoadoutManager.Core.dll, which is also
    /// Keel's startup preparation helper (_info.ini [Keel] Prepare=AircraftLoadoutManager.Core.dll, Core/Prepared.cs): Keel 0.9.0 has it
    /// read the store names and the overlays on a worker during the splash, and the plugin takes them at its start; with an older Keel
    /// (or none) ALM reads them itself. The aircraft sheets are not read there but one by one, when an aircraft
    /// is first needed (Catalog). Keel's API is reached by reflection only (Core/KeelApi.cs). Compat packs may adapt this DLL
    /// (Keel's default; ALM sets no Keel.NoCompatPack): the data folder is found through Keel.SourceOf from an adapted copy.
    [ACPlugin(Guid, Name, Version, null, new[] { global::Controls.Plugin.Id })]
    [ACDependency(global::Controls.Plugin.Id, "0.4.0", null)]   // 0.4.0: the typed settings pages (ISettingsProvider)
    public class Entry : IAnchorChainMod   // its page under Options - Gameplay: Game/OptionsPage.cs
    {
        /// the plugin ID; also the ID of ALM's only Harmony instance (Keel 0.9.0 attributes and removes a broken patch by it) and the
        /// owner of ALM's activity scopes (Activity.Owner)
        public const string Guid = "com.brikan.seapower.aircraftloadoutmanager";
        public const string Name = "Aircraft Loadout Manager";
        /// numeric: Anchor Chain parses it with System.Version (a "-test" suffix would stop Keel loading the plugin) and compares the parts
        /// as numbers (1.10 > 1.9); never compare version strings as text
        public const string Version = "2.0.8";
        public const string Build = "2.0.8";
        /// The library with ALM's game-independent code (Alm.Core), next to this DLL
        public const string CoreName = "AircraftLoadoutManager.Core";

        internal static ManualLogSource Log;
        internal static string ModDir, UserDir;
        static bool _started;

        /// Nothing of Alm.Core is touched here or in this class (Startup.Run is not inlined): the library is found first.
        public void TriggerEntryPoint()
        {
            if (_started) return;
            _started = true;
            Log = Logger.CreateLogSource("LoadoutManager");
            try
            {
                var me = typeof(Entry).Assembly;
                ModDir = Path.GetDirectoryName(me.Location);
                string skew = CoreLibrary.Install(me);
                if (skew != null) { Log.LogError("Not started: " + skew); return; }
                Startup.Run();
            }
            catch (Exception ex) { Log.LogError("Start failed: " + ex); }
        }

        internal static void Error(string where, Exception ex) { try { Log?.LogError(where + ": " + ex); } catch { } }
        internal static void Warn(string msg) { try { Log?.LogWarning(msg); } catch { } }
        internal static void Info(string msg) { try { Log?.LogInfo(msg); } catch { } }
    }

    /// The plugin's start, in a class of its own: it uses Alm.Core, Entry does not.
    internal static class Startup
    {
        [MethodImpl(MethodImplOptions.NoInlining)]
        public static void Run()
        {
            var total = Stopwatch.StartNew();
            // an adapted copy (a compat pack's, for a new game build) runs from the pack's folder: ALM's data stays in the published one
            string published = KeelApi.SourceOf(typeof(Entry).Assembly);
            if (!string.IsNullOrEmpty(published)) { Entry.ModDir = Path.GetDirectoryName(published); Entry.Log.LogInfo("Running an adapted copy of " + Path.GetFileName(published) + " (a compat pack's); data from " + Entry.ModDir + "."); }
            Entry.UserDir = Path.Combine(UnityEngine.Application.persistentDataPath, "Aircraft Loadout Manager");
            Directory.CreateDirectory(Entry.UserDir);
            Config.Load();
            Editor.SonobuoysStartFull = Config.SonobuoysStartFull;
            // what Keel's splash preparation read (Core/Prepared.cs), or null: then ALM reads it itself
            var prep = PreparedData.Claim(Entry.ModDir, KeelApi.HasWhenPrepared ? KeelApi.WhenPrepared : (Func<string, System.Threading.Tasks.Task>)null, out string notPrepared);
            double t0 = total.Elapsed.TotalMilliseconds;
            LoadStoreNames(prep);                       // ALM's own store names (ui/store_names_alm.ini)
            double tNames = total.Elapsed.TotalMilliseconds - t0;
            Rules.Installed = InstalledStores.Has;      // stores the running game does not have are not offered
            ModDuplicates.Enabled = Config.HideModDuplicates;   // a mod's copy of a base-game weapon on the same station is not offered
            ModDuplicates.Origin = StoreOrigins.Of;
            ModDuplicates.GameNames = LoadoutTab.GameNameOf;
            StationOverlays.Enabled = Config.AddedStations;
            t0 = total.Elapsed.TotalMilliseconds;
            StationOverlays.Load(prep);                 // before the parse postfix exists
            double tOverlays = total.Elapsed.TotalMilliseconds - t0;
            t0 = total.Elapsed.TotalMilliseconds;
            var harmony = new Harmony(Entry.Guid);
            int ok = 0, failed = 0, skipped = 0;
            foreach (var t in typeof(Entry).Assembly.GetTypes())
            {
                if (t.GetCustomAttributes(typeof(HarmonyPatch), true).Length == 0) continue;
                try { var done = harmony.CreateClassProcessor(t).Patch(); if (done == null || done.Count == 0) skipped++; else ok++; }   // skipped: Prepare said no (GameCompat)
                catch (Exception ex) { failed++; Entry.Log.LogError("Patch " + t.Name + " failed, that part is off: " + ex); }
            }
            double tPatches = total.Elapsed.TotalMilliseconds - t0;
            try { OptionsPage.Install(harmony); }       // ALM's switches under Options - Gameplay
            catch (Exception ex) { Entry.Error("Options page (the switches stay in config.ini)", ex); }
            var go = new UnityEngine.GameObject("AircraftLoadoutManager3");
            UnityEngine.Object.DontDestroyOnLoad(go);
            go.AddComponent<Runner>();
            Entry.Log.LogInfo(Entry.Name + " " + Entry.Build + ": " + Catalog.CountFiles() + " station sheets in " + Catalog.Dir + ", " + StationOverlays.Count + " station overlays, " + ok + " patches applied, " + (skipped > 0 ? skipped + " not for this game build, " : "") + failed + " failed.");
            Entry.Log.LogInfo(GameCompat.Describe());
            Entry.Log.LogInfo("Start: " + Ms(total.Elapsed.TotalMilliseconds) + " ms (store names " + Ms(tNames) + ", overlays " + Ms(tOverlays) + ", Harmony patches " + Ms(tPatches) + "); Keel " + (KeelApi.Version ?? "not found")
                + (KeelApi.Present ? ", activity journal " + (KeelApi.HasActivities ? "on" : "not in this Keel") : "") + ".");
            if (prep != null)
                Entry.Log.LogInfo("Splash preparation (Keel): " + (prep.Names?.Count ?? 0) + " store names, " + prep.Overlays.Count + " overlay file(s) read on a worker in " + Ms(prep.TotalMs)
                    + " ms, finished " + Ms((DateTime.UtcNow - prep.FinishedUtc).TotalSeconds) + " s before ALM started; each aircraft sheet is read when its aircraft is first needed.");
            else Entry.Log.LogInfo("Not prepared during the splash (" + notPrepared + "): ALM reads its data itself." + CoreLibrary.Copies());
        }

        static string Ms(double ms) => ms.ToString(ms < 10 ? "0.0" : "0", System.Globalization.CultureInfo.InvariantCulture);

        /// ALM's own store names (StoreNames, ui/store_names_alm.ini) before the game's; missing file = the game's names only.
        /// The table the splash preparation read, when there is one (the same file, read the same way).
        static void LoadStoreNames(PreparedSet prep)
        {
            var t = prep?.Names ?? StoreNames.Load(Path.Combine(Entry.ModDir ?? ".", "ui", StoreNames.FileName));
            StoreNames.Active = t;
            if (t.Count > 0) Entry.Log.LogInfo("Store names: " + t.Count + " entries" + (t.PreferCount > 0 ? ", " + t.PreferCount + " [Prefer] lines" : "") + " from ui/" + StoreNames.FileName + (t.Problems.Count > 0 ? ", " + t.Problems.Count + " lines not used" : ""));
            foreach (var p in t.Problems.Take(10)) Entry.Log.LogWarning("Store names: " + p);
        }

    }

    /// Finds AircraftLoadoutManager.Core.dll for the runtime when it does not find it itself (it normally does: Keel 0.9.0 has
    /// loaded it during the splash, or it sits next to this DLL). No Alm.Core type here. Install answers why ALM must not start - another
    /// ALM folder's library of another version already loaded (two ALM copies switched on) - or null.
    internal static class CoreLibrary
    {
        static string[] _dirs = new string[0];

        public static string Install(Assembly me)
        {
            var dirs = new List<string>();
            try { dirs.Add(Path.GetDirectoryName(me.Location)); } catch { }
            try
            {
                // Keel.SourceOf(me): the published DLL an adapted copy was made from (Keel 0.9.0); by reflection, as everything of Keel
                var keel = AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(a => a.GetName().Name == "SeaPowerKeel")?.GetType("SeaPowerKeel.Keel", false);
                var src = keel?.GetMethod("SourceOf", BindingFlags.Public | BindingFlags.Static, null, new[] { typeof(Assembly) }, null)?.Invoke(null, new object[] { me }) as string;
                if (!string.IsNullOrEmpty(src)) dirs.Insert(0, Path.GetDirectoryName(src));
            }
            catch { }
            _dirs = dirs.Where(d => !string.IsNullOrEmpty(d)).ToArray();
            AppDomain.CurrentDomain.AssemblyResolve += Resolve;
            var loaded = AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(a => a.GetName().Name == Entry.CoreName);
            if (loaded != null && loaded.GetName().Version != me.GetName().Version)
                return Entry.CoreName + ".dll " + loaded.GetName().Version + " is already loaded from " + SafeLocation(loaded) + ", this is ALM " + me.GetName().Version
                    + ": two Aircraft Loadout Manager folders are switched on - keep one.";
            return null;
        }

        static string SafeLocation(Assembly a) { try { return a.Location; } catch { return "?"; } }

        /// "" normally; with more than one AircraftLoadoutManager.Core loaded (the preparation's would then not be the plugin's), where from
        public static string Copies()
        {
            try
            {
                var all = AppDomain.CurrentDomain.GetAssemblies().Where(a => a.GetName().Name == Entry.CoreName).ToList();
                return all.Count <= 1 ? "" : " " + all.Count + " copies of " + Entry.CoreName + " are loaded: " + string.Join(", ", all.Select(SafeLocation)) + ".";
            }
            catch { return ""; }
        }

        static Assembly Resolve(object sender, ResolveEventArgs e)
        {
            try
            {
                if (new AssemblyName(e.Name).Name != Entry.CoreName) return null;
                var loaded = AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(a => a.GetName().Name == Entry.CoreName);
                if (loaded != null) return loaded;
                foreach (var d in _dirs)
                {
                    string f = Path.Combine(d, Entry.CoreName + ".dll");
                    if (File.Exists(f)) return Assembly.LoadFrom(f);
                }
            }
            catch (Exception ex) { Entry.Warn("Could not load " + Entry.CoreName + ".dll: " + ex.Message); }
            return null;
        }
    }

    /// ALM's settings page (2.0.5): the switches a player changes in the game, under Options - Gameplay. Both are off by
    /// default; they change what a player may build in the Loadout tab, never the game's premade loadouts.
    public class AlmSettings
    {
        public const string DateLabel = "Unrestricted mission date", DateHelp = "Off: a weapon is offered from the year it entered service, as the mission date allows. On: Aircraft Loadout Manager ignores the mission date, so every weapon the aircraft can carry is offered in any year. Weapons the game itself swaps by date still follow the mission date.";
        [Setting(DateLabel, Help = DateHelp)]
        public bool UnrestrictedDate { get; set; } = false;
        public const string OperatorsLabel = "Weapons of every operator", OperatorsHelp = "Off: an aircraft is offered the weapons its own nation used on it. On: it is offered the weapons of every nation that operated the same aircraft, for example an Iranian F-14A can load what a US F-14A can.";
        [Setting(OperatorsLabel, Help = OperatorsHelp)]
        public bool AnyOperatorWeapons { get; set; } = false;
    }

    /// Plain settings file: <LocalLow>/Triassic Games/Sea Power/Aircraft Loadout Manager/config.ini
    internal static class Config
    {
        /// the two 2.0.5 switches. config.ini holds them; where Controls & Settings builds ALM's page its saved choice counts instead
        /// (Page...: null = no such page; the file's values are that page's defaults). ALM's own section of the menu writes config.ini
        /// (Game/OptionsPage.cs), so the menu always shows what is in force.
        public static bool? PageUnrestrictedDate, PageAnyOperatorWeapons;
        public static bool UnrestrictedMissionDate = false, WeaponsOfEveryOperator = false;
        public static bool UnrestrictedDate => PageUnrestrictedDate ?? UnrestrictedMissionDate;
        public static bool AnyOperatorWeapons => PageAnyOperatorWeapons ?? WeaponsOfEveryOperator;
        const string OldNote = "; The same switch is on ALM's page under Options - Gameplay; either one turns it on.", Note = "; The same switch is in the game's menu under Options - Gameplay; a choice made there counts.";
        const string SwitchLines =
            "; Ignore the mission date: every weapon the aircraft can carry is offered in any year (weapons the game itself swaps by date still follow it).\n" + Note + "\nUnrestrictedMissionDate=false\n" +
            "; Offer an aircraft the weapons of every nation that operated the same airframe (an Iranian F-14A can load what a US F-14A can).\n" + Note + "\nWeaponsOfEveryOperator=false\n";

        /// The two switches as ALM's own section of the options menu leaves them: in force at once and written to config.ini, whose other
        /// lines stay as they are.
        public static void SaveSwitches(bool unrestrictedDate, bool everyOperator)
        {
            if (UnrestrictedMissionDate == unrestrictedDate && WeaponsOfEveryOperator == everyOperator) return;
            UnrestrictedMissionDate = unrestrictedDate; WeaponsOfEveryOperator = everyOperator;
            string path = Path.Combine(Entry.UserDir, "config.ini");
            string text = File.Exists(path) ? File.ReadAllText(path) : "";
            File.WriteAllText(path, IniText.Set(IniText.Set(text, "UnrestrictedMissionDate", unrestrictedDate), "WeaponsOfEveryOperator", everyOperator));
            Entry.Info("Options: " + AlmSettings.DateLabel + (unrestrictedDate ? " on, " : " off, ") + AlmSettings.OperatorsLabel + (everyOperator ? " on." : " off."));
        }

        /// nation rules as the editor asks them: config.ini EnforceNations, unless the settings page lifts them
        public static bool NationRules => EnforceNations && !AnyOperatorWeapons;

        /// gray options stock only loads for another nation's squadrons
        public static bool EnforceNations = true;
        /// true: a low-confidence takeoff limit blocks Ready / Launch as well (default: it only warns)
        public static bool BlockOnLowConfidenceLimit = false;
        /// more buoy types than buoy stations by using free stations of the same weapon system
        public static bool BorrowStationsForBuoys = true;
        /// rack containers made in memory where no stock container places the count (TER x2, Rockeye on a TER ...);
        /// false: such stations load the single store instead
        public static bool InMemoryRacks = true;
        /// stations ALM adds to an aircraft through overlays/<aircraft>.json (Singapore Hunter FGA.74S);
        /// false: the aircraft keep only their own stations and the added rows are hidden
        public static bool AddedStations = true;
        /// fuel in ALM rack tanks (RPK-10) counts as internal when the game drops fuel tanks (Game/PylonTankFuel.cs);
        /// false: the game's own drop-tank logic (the RPK's remaining fuel is lost when tanks are dropped)
        public static bool PylonTankFuel = true;
        /// true = stores stock loads only for another nation's squadrons are listed grayed ("Argentina only"); false
        /// (default) = they are not listed at all (bay / buoy Add lists, the close-up's types and versions, the count options)
        public static bool ShowOtherNationWeapons = false;
        /// a loadout ALM opens (the "Custom" start, every station and the bay empty) has its sonobuoy pool full (Editor.SonobuoysStartFull);
        /// false: the sonobuoys start empty too
        public static bool SonobuoysStartFull = true;
        /// a store that comes from a mod is not offered on a station that offers the same real weapon from the base game
        /// (ModDuplicates: same name as ALM shows it, same class, mass within 10%; a mod copy with more counts / racks / years stays);
        /// presets that load it still do. false: every store is offered. The same switch covers the [Prefer] lines of
        /// ui/store_names_alm.ini (a store ranked below another one the station offers is not offered: the French Helicopter Package's
        /// AGM-114K where the US Naval Aviation one is).
        public static bool HideModDuplicates = true;
        /// stores [BaseCopy] in ui/store_names_alm.ini lists load the base game's own file while a mod's copy of it wins (Game/BaseCopies.cs:
        /// the French Helicopter Package's broken SNEB and L3); false: the store loads as the game resolves it
        public static bool BaseCopies = true;
        public static void Load()
        {
            string path = Path.Combine(Entry.UserDir, "config.ini");
            try
            {
                if (!File.Exists(path))
                {
                    File.WriteAllText(path,
                        "; Aircraft Loadout Manager - settings (read when the game starts)\n" +
                        "; Gray out stores that stock only loads for another nation's squadrons.\nEnforceNations=true\n" +
                        "; Takeoff limits come from research with a confidence. high/medium limits always block Ready and Launch;\n; set this to true to make low-confidence limits block too (default: they only warn).\nBlockOnLowConfidenceLimit=false\n" +
                        "; Allow more buoy types than the aircraft has buoy stations by using free stations of the same weapon system.\nBorrowStationsForBuoys=true\n" +
                        "; Make rack containers in memory where no stock container holds the chosen count (TER x2, Rockeye on a TER ...).\n; false: such stations load the single store instead.\nInMemoryRacks=true\n" +
                        "; Stations ALM adds to an aircraft from its overlays folder (prototype: Singapore Hunter FGA.74S). false: only the aircraft's own stations.\nAddedStations=true\n" +
                        "; Fuel in ALM's RPK-10 tank+bomb rack is kept when fuel tanks are dropped (the rack stays on). false: the game's own drop-tank logic.\nPylonTankFuel=true\n" +
                        "; List stores that stock loads only for another nation's squadrons (grayed, \"<nation> only\"). false: they are not listed at all.\nShowOtherNationWeapons=false\n" +
                        "; An aircraft opens in the Loadout tab as \"Custom\" with every station and the bomb bay empty; its sonobuoys start full. false: sonobuoys start empty too.\nSonobuoysStartFull=true\n" +
                        "; Do not offer a mod's copy of a weapon on a station where the base game offers the same weapon, nor a store ALM's names file\n; ranks below another one offered there ([Prefer] in ui/store_names_alm.ini); presets that load it still do. false: offer every store.\nHideModDuplicates=true\n" +
                        "; Load the base game's own file of the stores [BaseCopy] in ui/store_names_alm.ini lists while a mod's copy of the same file wins\n; (the French Helicopter Package's SNEB and L3). false: those stores load as the game resolves them.\nBaseCopies=true\n");
                    File.AppendAllText(path, SwitchLines);
                    return;
                }
                // a config.ini from before 2.0.5: the two new switches are added at its end, nothing else is touched
                string had = File.ReadAllText(path);
                if (had.Contains(OldNote)) File.WriteAllText(path, had = had.Replace(OldNote, Note));   // ALM's own remark of 2.0.5, no longer right
                if (had.IndexOf("UnrestrictedMissionDate", StringComparison.OrdinalIgnoreCase) < 0 && had.IndexOf("WeaponsOfEveryOperator", StringComparison.OrdinalIgnoreCase) < 0)
                    File.AppendAllText(path, (had.EndsWith("\n") ? "" : "\n") + SwitchLines);
                foreach (var raw in File.ReadAllLines(path))
                {
                    string line = raw.Trim();
                    int eq = line.IndexOf('=');
                    if (line.Length == 0 || line[0] == ';' || line[0] == '#' || eq < 1) continue;
                    string k = line.Substring(0, eq).Trim().ToLowerInvariant(), v = line.Substring(eq + 1).Trim();
                    bool b = v.Equals("true", StringComparison.OrdinalIgnoreCase) || v == "1";
                    switch (k)
                    {
                        case "enforcenations": EnforceNations = b; break;
                        case "addedstations": AddedStations = b; break;
                        case "blockonlowconfidencelimit": BlockOnLowConfidenceLimit = b; break;
                        case "borrowstationsforbuoys": BorrowStationsForBuoys = b; break;
                        case "inmemoryracks": InMemoryRacks = b; break;
                        case "pylontankfuel": PylonTankFuel = b; break;
                        case "showothernationweapons": ShowOtherNationWeapons = b; break;
                        case "sonobuoysstartfull": SonobuoysStartFull = b; break;
                        case "hidemodduplicates": HideModDuplicates = b; break;
                        case "basecopies": BaseCopies = b; break;
                        case "unrestrictedmissiondate": UnrestrictedMissionDate = b; break;
                        case "weaponsofeveryoperator": WeaponsOfEveryOperator = b; break;
                    }
                }
            }
            catch (Exception ex) { Entry.Error("config.ini (defaults used)", ex); }
        }
    }
}
