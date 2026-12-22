#nullable disable
using System.Diagnostics;

namespace Alm.Core
{
    public enum PrepState { NotRun, Running, Done, Failed }

    /// What the splash preparation read from one ALM folder.
    public sealed class PreparedSet
    {
        public string Folder = "";
        /// ui/store_names_alm.ini as StoreNames.Load reads it (an empty table with the reason in Problems when missing).
        public StoreNames Names;
        /// overlays/*.json in Directory.GetFiles order, parsed; OverlayError: the exception that ended the loop (the files before it stay),
        /// as StationOverlays.Load's own loop.
        public List<(string Path, StationOverlay Overlay)> Overlays = new List<(string, StationOverlay)>();
        public Exception OverlayError;
        public double TotalMs;
        public DateTime FinishedUtc;
    }

    /// ALM's pure-data startup work done while the game shows its splash, through Keel 0.9.0's startup preparation
    /// ([Keel] Prepare=AircraftLoadoutManager.Core.dll in _info.ini; KeelPrepare.Prepare below): the store names file and the
    /// station overlays. Keel runs it on a worker thread before the mods start; the plugin takes what is ready (Claim) and reads its
    /// data itself otherwise - no preparation (older Keel, Keel skipped it, it failed) or not finished yet when ALM starts. It never
    /// waits for it. Only files under ALM's folder and ALM's own parsers: no game, Unity, Harmony or BepInEx call.
    /// The aircraft sheets are not prepared here: each sheet is read when its aircraft is first needed (Game/Catalog.cs), so only
    /// the sheets a session uses are in memory.
    public static class PreparedData
    {
        static volatile PreparedSet _set;
        static volatile int _state;
        static volatile string _error;

        public static PrepState State => (PrepState)_state;
        public static PreparedSet Current => _set;
        public static string Error => _error;

        public static string Norm(string folder)
        {
            if (string.IsNullOrEmpty(folder)) return "";
            try { return System.IO.Path.GetFullPath(folder).TrimEnd('\\', '/'); } catch { return folder.TrimEnd('\\', '/'); }
        }

        public static bool SameFolder(string a, string b) => Norm(a).Replace('\\', '/').Equals(Norm(b).Replace('\\', '/'), StringComparison.OrdinalIgnoreCase);

        /// The preparation of one ALM folder (Keel's worker; tests call it directly). Publishes the result for Claim when done.
        public static PreparedSet Run(string folder, Action<string> status = null)
        {
            var sw = Stopwatch.StartNew();
            _state = (int)PrepState.Running;
            _set = null;
            var set = new PreparedSet { Folder = Norm(folder) };
            try
            {
                Say(status, "Aircraft Loadout Manager: store names and overlays");
                set.Names = StoreNames.Load(System.IO.Path.Combine(folder, "ui", StoreNames.FileName));

                string ovDir = System.IO.Path.Combine(folder, "overlays");
                try
                {
                    if (Directory.Exists(ovDir))
                        foreach (var path in Directory.GetFiles(ovDir, "*.json"))
                            set.Overlays.Add((path, StationOverlay.Parse(File.ReadAllText(path))));
                }
                catch (Exception ex) { set.OverlayError = ex; }

                set.TotalMs = sw.Elapsed.TotalMilliseconds;
                set.FinishedUtc = DateTime.UtcNow;
                _set = set;
                _state = (int)PrepState.Done;
                return set;
            }
            catch (Exception ex)
            {
                _error = ex.GetType().Name + ": " + ex.Message;
                _set = null;
                _state = (int)PrepState.Failed;
                throw;   // Keel logs it and notes it in its report; the plugin reads its data itself
            }
        }

        static void Say(Action<string> status, string text) { try { status?.Invoke(text); } catch { } }

        /// The plugin at its start: the set prepared for this folder, or null with the reason (ALM then reads its names and overlays
        /// itself). Never waits: a preparation that is still running is not used. whenPrepared: Keel.WhenPrepared (KeelApi.WhenPrepared),
        /// null when this Keel has no startup preparation.
        public static PreparedSet Claim(string folder, Func<string, Task> whenPrepared, out string why)
        {
            var state = State;                 // the state, then the set: Run publishes the set before the state
            var set = _set;
            Task keel = null;
            try { keel = whenPrepared?.Invoke(folder); } catch { keel = null; }
            if (state == PrepState.Done && set != null)
            {
                if (!SameFolder(set.Folder, folder)) { why = "the preparation read another ALM folder (" + set.Folder + ")"; return null; }
                why = null;
                return set;
            }
            if (state == PrepState.Running) why = "still running when ALM started (Keel: " + (keel == null ? "no WhenPrepared" : keel.IsCompleted ? "finished" : "not finished") + ")";
            else if (state == PrepState.Failed) why = "it failed: " + _error;
            else if (whenPrepared == null) why = "this Keel has no startup preparation (Keel " + (KeelApi.Version ?? "not found") + "; [Keel] Prepare needs 0.9.0)";
            else why = "Keel did not run it for this folder (a game version the _info.ini does not name, a hold after a crash during it, or another ALM folder; see Keel-log.txt)";
            return null;
        }

        /// Tests: back to "not run".
        internal static void Reset() { _set = null; _state = (int)PrepState.NotRun; _error = null; }
    }

    /// Keel's entry point for ALM's startup preparation ([Keel] Prepare=AircraftLoadoutManager.Core.dll in ALM's _info.ini): the one public
    /// type of this library with a public static void Prepare(string, string[], Action&lt;string&gt;). Keel 0.9.0 loads the library with
    /// Assembly.LoadFrom and calls Prepare once, on a worker thread, while the game shows its splash (helpers of all mods one after the
    /// other); status shows a line in Keel's loading window; an exception is logged and noted in Keel's report and the plugin reads its data
    /// itself; a game that ends while it runs makes Keel skip it at the next start until ALM is updated. Keel.WhenPrepared(folder) completes
    /// when it has returned. The library references nothing but .NET (Keel refuses helpers that reference the game, Unity, Harmony,
    /// BepInEx, Anchor Chain or Keel).
    public static class KeelPrepare
    {
        public static void Prepare(string streamingAssets, string[] modFolders, Action<string> status)
        {
            string folder = System.IO.Path.GetDirectoryName(typeof(KeelPrepare).Assembly.Location);
            PreparedData.Run(folder, status);
        }
    }
}
