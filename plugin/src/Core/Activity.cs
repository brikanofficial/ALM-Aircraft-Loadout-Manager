#nullable disable
namespace Alm.Core
{
    /// Keel's ActivityKind (0.9.0), by name: ALM's scopes ask for these.
    public enum AlmActivityKind { Other, UiInput, SettingsEdit, SettingsRebuild, GameAction }

    /// What ALM is doing, written to Keel's activity journal so a crash report has context (a native
    /// crash often leaves an empty stack). Short scopes around ALM's meaningful operations only - opening an aircraft's loadout, the
    /// close-up, applying / readying / launching a loadout, placing racks (Plan.Build), the station overlay, the pylon tank fuel patches,
    /// reading a sheet, the internal stores editor - never per frame or per store. Keel's limits (20 a second, 5000 a session) are shared
    /// by every mod, so ALM keeps its own lower ones (PerSecond, PerSession); inside a Batch ALM's other scopes are left out, and Once
    /// writes an operation the game repeats (an aircraft spawned with a custom loadout) once per key and time window.
    /// Without Keel's journal (older Keel, tests) every scope is empty. Nothing here throws.
    public static class Activity
    {
        /// ALM's plugin ID (Entry.Guid): the owner Keel shows for these scopes.
        public const string Owner = "com.brikan.seapower.aircraftloadoutmanager";
        public const int PerSecond = 8, PerSession = 1500, MaxDetail = 200;

        static readonly object Gate = new object();
        static readonly Dictionary<string, long> LastOnce = new Dictionary<string, long>(StringComparer.Ordinal);
        static long _second;
        static int _thisSecond, _session;
        [ThreadStatic] static int _batch;

        /// Tests: the clock (UTC ticks).
        internal static Func<long> Clock = () => DateTime.UtcNow.Ticks;

        /// A scope for one operation (empty inside a Batch on this thread).
        public static IDisposable Begin(AlmActivityKind kind, string detail) => _batch > 0 ? KeelApi.Scope.None : Start(kind, detail);

        /// One scope for a loop of operations: ALM's scopes inside it (on this thread) are left out until it is disposed.
        public static IDisposable Batch(AlmActivityKind kind, string detail)
        {
            var outer = _batch > 0 ? KeelApi.Scope.None : Start(kind, detail);
            _batch++;
            return new BatchScope(outer);
        }

        /// A scope for an operation the game repeats: written at most once per key in a window of the given seconds.
        public static IDisposable Once(string key, int seconds, AlmActivityKind kind, string detail)
        {
            if (_batch > 0 || !KeelApi.HasActivities) return KeelApi.Scope.None;
            long now = Clock();
            lock (Gate)
            {
                if (LastOnce.TryGetValue(key ?? "", out long t) && now - t < seconds * TimeSpan.TicksPerSecond) return KeelApi.Scope.None;
                if (LastOnce.Count >= 512) LastOnce.Clear();
                LastOnce[key ?? ""] = now;
            }
            return Start(kind, detail);
        }

        static IDisposable Start(AlmActivityKind kind, string detail)
        {
            if (!KeelApi.HasActivities || !TakeSlot()) return KeelApi.Scope.None;
            string d = detail ?? "";
            if (d.Length > MaxDetail) d = d.Substring(0, MaxDetail);
            return KeelApi.Track(kind, d);
        }

        static bool TakeSlot()
        {
            long sec = Clock() / TimeSpan.TicksPerSecond;
            lock (Gate)
            {
                if (sec != _second) { _second = sec; _thisSecond = 0; }
                if (_thisSecond >= PerSecond || _session >= PerSession) return false;
                _thisSecond++; _session++;
                return true;
            }
        }

        /// Tests: the counters and windows back to a fresh session.
        internal static void Reset() { lock (Gate) { LastOnce.Clear(); _second = 0; _thisSecond = 0; _session = 0; } _batch = 0; }

        sealed class BatchScope : IDisposable
        {
            IDisposable _outer;
            public BatchScope(IDisposable outer) { _outer = outer; }
            public void Dispose()
            {
                var o = System.Threading.Interlocked.Exchange(ref _outer, null);
                if (o == null) return;
                if (_batch > 0) _batch--;
                o.Dispose();
            }
        }
    }
}
