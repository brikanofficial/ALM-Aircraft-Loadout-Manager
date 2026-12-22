#nullable disable
using System.Collections.Concurrent;
using Alm.Core;
using HarmonyLib;
using SeaPower;

namespace Alm
{
    /// ALM station overlays (Core/StationOverlay.cs) applied to the game's parsed aircraft ini.
    ///
    /// What the game does (0.9.3, Seapower-Scripts.dll of 2026-12-04, decompiled): every ini is parsed by `IniHandler.open`
    /// into one dictionary (extend / file / copy / prepend / alias files, first value wins), then `ExpandTemplates(dict)` runs
    /// once on that fresh dictionary and the result is cached by `_fileName`. The IniPreloader parses every ini in parallel
    /// at the loading screen through the same path. The hardpoint loader (`WeaponSystemHardpoint` ctor) reads
    /// `[WeaponSystem<k>] NumberOfStations`, `Station<j>`, `Station<j>Rotation`, `Station<j>Parent` and the loadout section's
    /// `Station<j>` from that cached dictionary when an aircraft is created; nothing else is needed for a station to exist
    /// (no model part: a store is placed at the point, relative to the weapon system's mount object).
    ///
    /// So the overlay keys go into the dictionary in a postfix on ExpandTemplates: every reader (preload, encyclopedia, deck,
    /// AI, ALM itself) sees the same stations, and a cache rebuild re-applies them. The postfix only touches the dictionary
    /// it is given (thread-safe for the parallel preload); the registry is built before the patch exists and never changes.
    /// Fallback for a file parsed before the plugin started: Ensure() applies the overlay to the cached dictionary on the
    /// main thread (Catalog, Builder.Ini, createAircraft / createHelicopter prefixes).
    internal static class StationOverlays
    {
        static Dictionary<string, StationOverlay> _byAircraft = new Dictionary<string, StationOverlay>(StringComparer.OrdinalIgnoreCase);
        /// The same overlays as an array, for OnParsed's first look at a file name (set with _byAircraft, never changed)
        static StationOverlay[] _all = new StationOverlay[0];
        static readonly ConcurrentDictionary<string, OverlayResult> Results = new ConcurrentDictionary<string, OverlayResult>(StringComparer.OrdinalIgnoreCase);
        static readonly ConcurrentDictionary<string, byte> Told = new ConcurrentDictionary<string, byte>(StringComparer.Ordinal);
        public static bool Enabled = true;
        public static string Dir => Path.Combine(Entry.ModDir ?? ".", "overlays");
        public static int Count => _byAircraft.Count;

        /// Reads overlays/*.json. Called once in Entry before the Harmony patches are applied. prep: the files as Keel's splash
        /// preparation read and parsed them (the same files, the same parser, the same order and checks); null: read here.
        public static void Load(PreparedSet prep = null)
        {
            var map = new Dictionary<string, StationOverlay>(StringComparer.OrdinalIgnoreCase);
            try
            {
                if (prep != null)
                {
                    foreach (var (path, ov) in prep.Overlays) Add(map, path, ov);
                    if (prep.OverlayError != null) throw prep.OverlayError;
                }
                else if (Directory.Exists(Dir))
                    foreach (var path in Directory.GetFiles(Dir, "*.json"))
                        Add(map, path, StationOverlay.Parse(File.ReadAllText(path)));
            }
            catch (Exception ex) { Entry.Error("Station overlays", ex); }
            _all = map.Values.ToArray();
            _byAircraft = map;
            if (map.Count > 0) Entry.Info("Station overlays: " + string.Join(", ", map.Values.Select(o => o.Aircraft + " (+" + o.Stations.Count + " stations, " + o.Hash + ")")) + (Enabled ? "" : " - switched off (AddedStations=false)"));
        }

        static void Add(Dictionary<string, StationOverlay> map, string path, StationOverlay ov)
        {
            if (!ov.Usable) { Entry.Warn("Station overlay " + Path.GetFileName(path) + " not used: " + string.Join("; ", ov.Problems)); return; }
            if (!string.Equals(Path.GetFileNameWithoutExtension(path), ov.Aircraft, StringComparison.OrdinalIgnoreCase)) { Entry.Warn("Station overlay " + Path.GetFileName(path) + " is for " + ov.Aircraft + ": not used"); return; }
            map[ov.Aircraft] = ov;
        }

        public static StationOverlay Find(string aircraft) => !string.IsNullOrEmpty(aircraft) && _byAircraft.TryGetValue(aircraft, out var ov) ? ov : null;

        /// The postfix's work: which overlay (if any) is this parsed file's.
        internal static void OnParsed(string fileName, Dictionary<string, Dictionary<string, string>> ini)
        {
            if (!Enabled || _byAircraft.Count == 0 || string.IsNullOrEmpty(fileName)) return;
            // This runs for every ini the game parses (thousands at the loading screen, in parallel). A file whose path does not
            // hold an overlay's aircraft name cannot be that aircraft's file: it is passed over here, before any string is built.
            bool named = false;
            foreach (var o in _all) if (o.NamedIn(fileName)) { named = true; break; }
            if (!named) return;
            string name = Path.GetFileNameWithoutExtension(fileName.Replace('\\', '/'));
            var ov = Find(name);
            if (ov == null || !ov.MatchesFile(fileName)) return;
            // Keel's activity journal - only when an overlay is applied (once per parse of that aircraft's ini), never per ini
            using (Activity.Begin(AlmActivityKind.Other, "station overlay: " + ov.Aircraft + " into its parsed ini"))
                Record(ov, ov.Apply(ini, NewSectionLike(ini)), "parse");
        }

        static Func<Dictionary<string, string>> NewSectionLike(Dictionary<string, Dictionary<string, string>> ini)
        {
            var cmp = ini.Values.FirstOrDefault(v => v != null)?.Comparer ?? (IEqualityComparer<string>)StringComparer.OrdinalIgnoreCase;
            return () => new Dictionary<string, string>(cmp);
        }

        static void Record(StationOverlay ov, OverlayResult r, string where)
        {
            Results[ov.Aircraft] = r;
            if (Told.TryAdd(ov.Aircraft + "|" + r.State + "|" + r.Reason, 0))
            {
                if (r.State == OverlayState.Skipped) Entry.Warn("Station overlay " + ov.Aircraft + " not applied (" + where + "): " + r.Reason + ". Its " + ov.Stations.Count + " added stations are hidden.");
                else if (r.State == OverlayState.Applied) Entry.Info("Station overlay " + ov.Aircraft + " applied (" + where + "): " + string.Join(", ", ov.Stations) + ".");
            }
        }

        /// Main-thread fallback: the aircraft's ini parsed (the postfix applies it then) or, when it was cached before the
        /// plugin started, the overlay applied to the cached dictionary. Cheap when nothing is to do.
        public static OverlayResult Ensure(string aircraft)
        {
            var ov = Find(aircraft);
            if (ov == null) return null;
            if (!Enabled) return new OverlayResult { State = OverlayState.Skipped, Reason = "AddedStations=false" };
            try
            {
                var ih = Utils.openIniFile("/aircraft", "/" + aircraft + ".ini", false);
                if (ih == null) return Results.GetOrAdd(ov.Aircraft, _ => new OverlayResult { State = OverlayState.Skipped, Reason = "aircraft file not found" });
                if (!ov.MatchesFile(ih.getFileName())) { var miss = new OverlayResult { State = OverlayState.Skipped, Reason = "file " + ih.getFileName() + " is not " + ov.Target }; Record(ov, miss, "ensure"); return miss; }
                if (ih.TryGetCachedData(out var dict))
                {
                    OverlayResult r;
                    using (Activity.Once("overlay|" + ov.Aircraft, 60, AlmActivityKind.Other, "station overlay: " + ov.Aircraft + " into the cached ini"))
                        r = ov.Apply(dict, NewSectionLike(dict));
                    if (r.State == OverlayState.Applied) { ih._readCache = null; ih._readCachePrev = null; }
                    Record(ov, r, "ensure");
                    return r;
                }
            }
            catch (Exception ex) { Entry.Error("Station overlay " + aircraft, ex); }
            return Results.TryGetValue(ov.Aircraft, out var last) ? last : new OverlayResult();
        }

        /// The overlay is in the running game's ini and is the one the sheet was built with.
        public static bool Active(string aircraft, string sheetHash)
        {
            var ov = Find(aircraft);
            if (ov == null) return false;
            var r = Ensure(aircraft);
            return r != null && r.Active && (sheetHash.Length == 0 || string.Equals(sheetHash, ov.Hash, StringComparison.OrdinalIgnoreCase));
        }
    }

    /// The overlay goes into each freshly parsed aircraft ini (see StationOverlays).
    [HarmonyPatch(typeof(IniHandler), "ExpandTemplates")]
    static class OverlayParsePatch
    {
        static void Postfix(IniHandler __instance, Dictionary<string, Dictionary<string, string>> ini)
        {
            try { StationOverlays.OnParsed(__instance.getFileName(), ini); }
            catch (Exception ex) { Entry.Error("Station overlay postfix", ex); }
        }
    }
}
