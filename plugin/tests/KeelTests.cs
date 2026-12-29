using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Threading.Tasks;
using Activity = Alm.Core.Activity;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// Keel's features for mod authors: Keel's activity journal through a reflection shim (KeelApi / Activity), ALM's Harmony
    /// instance owned by the plugin ID, the splash-time preparation of ALM's store names and overlays (PreparedData, KeelPrepare -
    /// [Keel] Prepare=AircraftLoadoutManager.Core.dll; a sheet is read when its aircraft is first needed) with the plugin's
    /// fallback, and no Keel.NoCompatPack (compat packs may adapt ALM's DLL: Keel's default). FakeKeel.cs stands in for Keel's
    /// API. Built-DLL checks use ALM_BIN (the build's bin folder), ALM_INFO (the install folder's _info.ini) and ALM_KEEL (Keel's
    /// SeaPowerKeel.dll); each returns without its variable. Sheet-wide checks use ALM2_STATIONS. In the "Installed stores"
    /// collection: the equivalence check sets the static Rules.Installed that other tests of the collection read.
    [Collection("Installed stores")]
    public class KeelTests : IDisposable
    {
        readonly ITestOutputHelper _o;
        public KeelTests(ITestOutputHelper o) { _o = o; KeelApi.Unbind(); Activity.Reset(); PreparedData.Reset(); FakeKeel.Journal.Clear(); }
        public void Dispose() { KeelApi.Unbind(); Activity.Reset(); Activity.Clock = () => DateTime.UtcNow.Ticks; PreparedData.Reset(); FakeKeel.Journal.Clear(); FakeKeel.Keel.Source = null; FakeKeel.Keel.Prepared = _ => Task.CompletedTask; }

        const string PluginId = "com.brikan.seapower.aircraftloadoutmanager";
        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static string Stations => TestEnv.Get(TestEnv.Stations);
        static bool HaveSheets => Stations.Length > 0 && Directory.Exists(Stations);

        static void BindFake() => KeelApi.BindTo(typeof(FakeKeel.Keel).Assembly, "FakeKeel");
        static List<string> Journal() { lock (FakeKeel.Journal.Lines) return FakeKeel.Journal.Lines.ToList(); }

        // ------------------------------------------------------------------ activity shim: Keel absent / older / present

        [Fact]
        public void Activity_without_Keel_is_a_silent_no_op()
        {
            KeelApi.BindTo(null, "SeaPowerKeel");
            Assert.False(KeelApi.Present); Assert.Null(KeelApi.Version);
            Assert.False(KeelApi.HasActivities); Assert.False(KeelApi.HasWhenPrepared); Assert.False(KeelApi.HasSourceOf);
            Assert.Null(KeelApi.WhenPrepared("x")); Assert.Null(KeelApi.SourceOf(typeof(Sheet).Assembly));
            using (var a = Activity.Begin(AlmActivityKind.UiInput, "open loadout: F-14A (usn_f-14a)")) Assert.NotNull(a);
            using (Activity.Batch(AlmActivityKind.GameAction, "restore")) using (Activity.Once("k", 60, AlmActivityKind.Other, "x")) { }
            Activity.Begin(AlmActivityKind.Other, "disposed twice").Dispose();
            // the production lookup in this test process: no assembly named SeaPowerKeel is loaded
            KeelApi.Unbind();
            Assert.False(KeelApi.Present);
            Assert.NotNull(Activity.Begin(AlmActivityKind.Other, "x"));
        }

        [Fact]
        public void Activity_with_an_older_Keel_is_a_no_op()
        {
            KeelApi.BindTo(typeof(FakeOldKeel.Keel).Assembly, "FakeOldKeel");
            Assert.True(KeelApi.Present); Assert.Equal("0.8.0", KeelApi.Version);
            Assert.False(KeelApi.HasActivities); Assert.False(KeelApi.HasWhenPrepared); Assert.False(KeelApi.HasSourceOf);
            using (Activity.Begin(AlmActivityKind.UiInput, "x")) { }
            Assert.Null(KeelApi.WhenPrepared("x"));
            Assert.Empty(Journal());
        }

        [Fact]
        public void Activity_with_Keel_writes_begin_and_end_with_the_plugin_id()
        {
            BindFake();
            Assert.True(KeelApi.HasActivities); Assert.True(KeelApi.HasWhenPrepared); Assert.True(KeelApi.HasSourceOf); Assert.Equal("0.9.0", KeelApi.Version);
            using (Activity.Begin(AlmActivityKind.UiInput, "open loadout: F-14A Tomcat (usn_f-14a)"))
                Assert.Equal(new[] { "begin " + PluginId + "|UiInput|open loadout: F-14A Tomcat (usn_f-14a)" }, Journal());
            Assert.Equal("end " + PluginId + "|UiInput|open loadout: F-14A Tomcat (usn_f-14a)", Journal().Last());
            // every kind maps by name; the generic overload is never used
            foreach (AlmActivityKind k in Enum.GetValues(typeof(AlmActivityKind))) using (Activity.Begin(k, "k")) { }
            Assert.DoesNotContain(Journal(), l => l.StartsWith("generic", StringComparison.Ordinal));
            Assert.Contains("begin " + PluginId + "|GameAction|k", Journal());
            // details cut at 200 characters
            Activity.Reset(); FakeKeel.Journal.Clear();
            using (Activity.Begin(AlmActivityKind.Other, new string('x', 450))) { }
            Assert.Equal("begin " + PluginId + "|Other|" + new string('x', Activity.MaxDetail), Journal()[0]);
            // Dispose twice ends once
            FakeKeel.Journal.Clear();
            var s = Activity.Begin(AlmActivityKind.Other, "once"); s.Dispose(); s.Dispose();
            Assert.Single(Journal(), l => l.StartsWith("end", StringComparison.Ordinal));
        }

        [Fact]
        public void Activity_never_throws_when_Keel_throws()
        {
            BindFake();
            FakeKeel.Journal.ThrowOnBegin = true;
            using (var a = Activity.Begin(AlmActivityKind.UiInput, "x")) Assert.NotNull(a);
            FakeKeel.Journal.ThrowOnBegin = false; FakeKeel.Journal.ThrowOnEnd = true;
            var b = Activity.Begin(AlmActivityKind.UiInput, "y");
            b.Dispose();
            FakeKeel.Keel.Prepared = _ => throw new InvalidOperationException("fake");
            Assert.Null(KeelApi.WhenPrepared("x"));
        }

        [Fact]
        public void Activity_batch_once_and_budget_keep_the_journal_short()
        {
            BindFake();
            long now = 1000 * TimeSpan.TicksPerSecond;
            Activity.Clock = () => now;
            using (Activity.Batch(AlmActivityKind.GameAction, "restore custom loadouts: CVN 68 3 type(s)"))
            {
                using (Activity.Begin(AlmActivityKind.GameAction, "place racks inside")) { }
                using (Activity.Once("k1", 60, AlmActivityKind.GameAction, "inside once")) { }
                using (Activity.Batch(AlmActivityKind.Other, "nested batch")) using (Activity.Begin(AlmActivityKind.Other, "deeper")) { }
            }
            Assert.Equal(2, Journal().Count);      // the batch's begin and end only
            using (Activity.Begin(AlmActivityKind.Other, "after the batch")) { }
            Assert.Equal(4, Journal().Count);
            // Once: one per key and window
            FakeKeel.Journal.Clear(); now += 10 * TimeSpan.TicksPerSecond;
            for (int i = 0; i < 5; i++) using (Activity.Once("inject|usn_f-14a|ALM3_0001", 60, AlmActivityKind.GameAction, "place racks: usn_f-14a")) { }
            Assert.Single(Journal(), l => l.StartsWith("begin", StringComparison.Ordinal));
            now += 61 * TimeSpan.TicksPerSecond;
            using (Activity.Once("inject|usn_f-14a|ALM3_0001", 60, AlmActivityKind.GameAction, "place racks: usn_f-14a")) { }
            Assert.Equal(2, Journal().Count(l => l.StartsWith("begin", StringComparison.Ordinal)));
            // at most PerSecond a second (Keel's 20 a second are for all mods together)
            FakeKeel.Journal.Clear(); now += 5 * TimeSpan.TicksPerSecond;
            for (int i = 0; i < 30; i++) using (Activity.Begin(AlmActivityKind.UiInput, "click " + i)) { }
            Assert.Equal(Activity.PerSecond, Journal().Count(l => l.StartsWith("begin", StringComparison.Ordinal)));
            now += TimeSpan.TicksPerSecond;
            using (Activity.Begin(AlmActivityKind.UiInput, "next second")) { }
            Assert.Equal(Activity.PerSecond + 1, Journal().Count(l => l.StartsWith("begin", StringComparison.Ordinal)));
            // and at most PerSession in a session
            Activity.Reset(); FakeKeel.Journal.Clear();
            for (int i = 0; i < Activity.PerSession + 50; i++) { if (i % Activity.PerSecond == 0) now += TimeSpan.TicksPerSecond; using (Activity.Begin(AlmActivityKind.Other, "s")) { } }
            Assert.Equal(Activity.PerSession, Journal().Count(l => l.StartsWith("begin", StringComparison.Ordinal)));
        }

        [Fact]
        public void WhenPrepared_and_SourceOf_pass_through()
        {
            BindFake();
            var tcs = new TaskCompletionSource<bool>();
            string asked = null;
            FakeKeel.Keel.Prepared = f => { asked = f; return tcs.Task; };
            var t = KeelApi.WhenPrepared("D:/Sea Power/Mods/Aircraft Loadout Manager");
            Assert.Equal("D:/Sea Power/Mods/Aircraft Loadout Manager", asked);
            Assert.False(t.IsCompleted); tcs.SetResult(true); Assert.True(t.IsCompleted);
            Assert.Null(KeelApi.SourceOf(typeof(Sheet).Assembly));
            FakeKeel.Keel.Source = @"C:\Steam\workshop\content\1286220\x\AircraftLoadoutManager.dll";
            Assert.Equal(FakeKeel.Keel.Source, KeelApi.SourceOf(typeof(Sheet).Assembly));
        }

        /// The members KeelApi binds to exist in Keel's DLL (ALM_KEEL) with these shapes, and the keys ALM relies on.
        [Fact]
        public void Keels_DLL_has_the_members_the_shim_binds_to()
        {
            string dll = TestEnv.Get(TestEnv.Keel);
            if (dll.Length == 0 || !File.Exists(dll)) { _o.WriteLine("skipped: " + TestEnv.Keel + " not set"); return; }
            using var pe = new PeInspect(dll);
            var keel = pe.Type("SeaPowerKeel.Keel").Value;
            var m = pe.Methods(keel);
            _o.WriteLine(string.Join("\n", m.Where(x => x.StartsWith("public", StringComparison.Ordinal))));
            Assert.Contains("public static SeaPowerKeel.PluginActivity ForPlugin(SeaPowerKeel.PluginId)", m);
            Assert.Contains("public static System.IDisposable TrackActivity(SeaPowerKeel.ActivityContext)", m);
            Assert.Contains("public static System.Threading.Tasks.Task WhenPrepared(System.String)", m);
            Assert.Contains("public static System.String SourceOf(System.Reflection.Assembly)", m);
            Assert.Contains("static System.String Version", pe.Fields(keel));
            var act = pe.Methods(pe.Type("SeaPowerKeel.PluginActivity").Value);
            Assert.Contains("public instance System.IDisposable BeginActivity(SeaPowerKeel.ActivityKind, System.String[])", act);
            Assert.Contains("public instance System.IDisposable BeginActivity`1(!!0, System.String[])", act);
            Assert.Contains("public instance System.Void .ctor(System.String)", pe.Methods(pe.Type("SeaPowerKeel.PluginId").Value));
            var kinds = pe.Fields(pe.Type("SeaPowerKeel.ActivityKind").Value).Where(f => f.StartsWith("static", StringComparison.Ordinal)).Select(f => f.Split(' ').Last()).ToList();
            Assert.Equal(Enum.GetNames(typeof(AlmActivityKind)), kinds);
            var prep = pe.Type("SeaPowerKeel.Checks.Preparation").Value;
            Assert.Equal("Prepare", pe.Constant(prep, "InfoKey"));
            Assert.Equal("Keel.NoCompatPack", pe.Constant(pe.Type("SeaPowerKeel.CompatPacks.CompatPackDecl").Value, "NoCompatPackKey"));
        }

        // ------------------------------------------------------------------ Harmony ID = plugin ID; no NoCompatPack; Keel's helper rules

        static string Bin => TestEnv.Get(TestEnv.Bin);
        static string MainDll => Path.Combine(Bin, "AircraftLoadoutManager.dll");
        static string CoreDll => Path.Combine(Bin, "AircraftLoadoutManager.Core.dll");

        [Fact]
        public void Every_Harmony_instance_uses_the_plugin_id()
        {
            if (Bin.Length == 0 || !File.Exists(MainDll)) { _o.WriteLine("skipped: " + TestEnv.Bin + " not set"); return; }
            Assert.Equal(PluginId, Activity.Owner);
            using (var pe = new PeInspect(MainDll))
            {
                var hits = pe.NewObj("HarmonyLib.Harmony");
                foreach (var h in hits) _o.WriteLine("new Harmony(\"" + h.LastString + "\") in " + h.Method);
                Assert.NotEmpty(hits);
                Assert.All(hits, h => Assert.Equal(PluginId, h.LastString));
                // no other way to make patches under another ID
                var refs = pe.MemberRefs();
                Assert.DoesNotContain(refs, r => r.EndsWith("::PatchAll", StringComparison.Ordinal) || r.EndsWith("::CreateAndPatchAll", StringComparison.Ordinal));
                // the plugin ID of [ACPlugin] is the same string
                var entry = pe.Type("Alm.Entry").Value;
                var ac = entry.GetCustomAttributes().Select(pe.R.GetCustomAttribute).First(a => pe.AttributeType(a).EndsWith("ACPlugin", StringComparison.Ordinal) || pe.AttributeType(a).EndsWith("ACPluginAttribute", StringComparison.Ordinal));
                Assert.Equal(PluginId, PeInspect.LeadingStrings(pe.R, ac, 1)[0]);
                Assert.Equal(PluginId, pe.Constant(entry, "Guid"));
            }
            if (File.Exists(CoreDll))
                using (var pe = new PeInspect(CoreDll)) Assert.Empty(pe.NewObj("HarmonyLib.Harmony"));
        }

        [Fact]
        public void No_NoCompatPack_marker_and_the_helper_follows_Keels_rules()
        {
            if (Bin.Length == 0 || !File.Exists(MainDll)) { _o.WriteLine("skipped: " + TestEnv.Bin + " not set"); return; }
            foreach (var dll in new[] { MainDll, CoreDll })
                using (var pe = new PeInspect(dll))
                {
                    var md = pe.AssemblyMetadata();
                    _o.WriteLine(Path.GetFileName(dll) + ": " + string.Join(", ", md.Select(x => x.Key + "=" + x.Value)) + "; refs " + string.Join(", ", pe.References()));
                    Assert.DoesNotContain(md, x => x.Key.StartsWith("Keel.", StringComparison.Ordinal));   // no NoCompatPack (nor any Keel key)
                }
            using (var pe = new PeInspect(CoreDll))
            {
                // Keel's rules for Preparation.Entry: no reference to the game, Unity, Anchor Chain, Keel, Noesis, BepInEx or Harmony ...
                string[] forbidden = { "Assembly-CSharp", "Seapower-Scripts", "Noesis.NoesisGUI", "BepInEx", "0Harmony" };
                Assert.DoesNotContain(pe.References(), r => forbidden.Contains(r) || r.StartsWith("Unity", StringComparison.OrdinalIgnoreCase)
                    || r.StartsWith("AnchorChain", StringComparison.OrdinalIgnoreCase) || r.StartsWith("SeaPowerKeel", StringComparison.OrdinalIgnoreCase));
                // ... and exactly one public, non-generic type with public static void Prepare(string, string[], Action<string>)
                var with = pe.Types().Where(t => pe.IsPublic(t) && pe.Methods(t).Contains("public static System.Void Prepare(System.String, System.String[], System.Action`1<System.String>)")).Select(pe.Name).ToList();
                Assert.Equal(new[] { "Alm.Core.KeelPrepare" }, with);
            }
            using (var pe = new PeInspect(MainDll)) Assert.Contains("AircraftLoadoutManager.Core", pe.References());
            string info = TestEnv.Get(TestEnv.Info);
            if (info.Length == 0 || !File.Exists(info)) { _o.WriteLine("_info.ini not checked: " + TestEnv.Info + " not set"); return; }
            var lines = File.ReadAllLines(info);
            Assert.DoesNotContain(lines, l => l.IndexOf("NoCompatPack", StringComparison.OrdinalIgnoreCase) >= 0);
            Assert.Equal("AircraftLoadoutManager.Core.dll", KeelValue(lines, "Prepare"));
            Assert.True(File.Exists(Path.Combine(Path.GetDirectoryName(info), "AircraftLoadoutManager.Core.dll")));
            Assert.Contains(lines, l => l.Trim() == "[Compatibility]");
            // the Description's tag is the plugin's version (Entry.Version)
            var tag = lines.Select(l => System.Text.RegularExpressions.Regex.Match(l, @"^Description=\[(\d+\.\d+\.\d+)\]")).FirstOrDefault(m => m.Success);
            Assert.NotNull(tag);
            string entry = File.ReadAllText(Path.Combine(Here(), "..", "src", "Game", "Entry.cs"));
            Assert.Equal(System.Text.RegularExpressions.Regex.Match(entry, @"const string Version = ""([^""]+)""").Groups[1].Value, tag.Groups[1].Value);
        }

        /// as Keel reads a [Keel] key (EarlyStart.ValueInInfoIni): only inside [Keel], text after ';' or '#' left out
        static string KeelValue(IEnumerable<string> lines, string key)
        {
            bool inKeel = false;
            foreach (var line in lines)
            {
                string t = line.Split(';', '#')[0].Trim();
                if (t.StartsWith("[", StringComparison.Ordinal)) { inKeel = t.Equals("[Keel]", StringComparison.OrdinalIgnoreCase); continue; }
                int eq = t.IndexOf('=');
                if (inKeel && eq > 0 && t.Substring(0, eq).Trim().Equals(key, StringComparison.OrdinalIgnoreCase)) return t.Substring(eq + 1).Trim();
            }
            return null;
        }

        // ------------------------------------------------------------------ prepared data = the data read from the files

        /// a folder laid out as ALM's: the install folder (ALM2_STATIONS's parent) or, without it, the test fighter / patrol sheets, the
        /// repository's names file and overlays
        string Folder()
        {
            if (HaveSheets) return Path.GetDirectoryName(Path.GetFullPath(Stations).TrimEnd('/', '\\'));
            string d = Path.Combine(Path.GetTempPath(), "alm_prepare_" + Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(Path.Combine(d, "stations")); Directory.CreateDirectory(Path.Combine(d, "ui")); Directory.CreateDirectory(Path.Combine(d, "overlays"));
            File.WriteAllText(Path.Combine(d, "stations", "test_fighter.json"), Fx.Fighter());
            File.WriteAllText(Path.Combine(d, "stations", "test_patrol.json"), Fx.Patrol());
            File.WriteAllText(Path.Combine(d, "stations", "broken.json"), "{\"format\":2,");
            File.Copy(Path.Combine(Here(), "..", "data", StoreNames.FileName), Path.Combine(d, "ui", StoreNames.FileName));
            string ov = Path.Combine(Here(), "..", "..", "overlays");
            if (Directory.Exists(ov)) foreach (var f in Directory.GetFiles(ov, "*.json")) File.Copy(f, Path.Combine(d, "overlays", Path.GetFileName(f)));
            return d;
        }

        /// The preparation reads the store names and the overlays only; the sheets are read when needed.
        [Fact]
        public void Prepared_names_and_overlays_equal_the_data_read_from_the_files()
        {
            string dir = Folder();
            var oldInstalled = Rules.Installed;
            int hookCalls = 0;
            try
            {
                // the game's ini lookup as the plugin sets it: the preparation (a worker thread) never asks it
                Rules.Installed = s => { Interlocked.Increment(ref hookCalls); return !s.StartsWith("usn_", StringComparison.Ordinal); };
                PreparedSet set = null;
                var statuses = new List<string>();
                var th = new Thread(() => { set = PreparedData.Run(dir, statuses.Add); });
                var sw = Stopwatch.StartNew();
                th.Start(); th.Join();
                _o.WriteLine("prepared " + set.Names.Count + " store names and " + set.Overlays.Count + " overlay file(s) in " + sw.ElapsedMilliseconds + " ms; statuses: " + string.Join(" | ", statuses));
                Assert.Equal(0, hookCalls);
                Assert.Equal(PrepState.Done, PreparedData.State);
                Assert.Equal(new[] { "Aircraft Loadout Manager: store names and overlays" }, statuses);   // one status line: no sheets

                // names: as Entry read them
                Assert.Null(DeepDiff(StoreNames.Load(Path.Combine(dir, "ui", StoreNames.FileName)), set.Names));
                // overlays: as StationOverlays.Load read them (same files, same order)
                var ovFiles = Directory.Exists(Path.Combine(dir, "overlays")) ? Directory.GetFiles(Path.Combine(dir, "overlays"), "*.json") : new string[0];
                Assert.Equal(ovFiles, set.Overlays.Select(o => o.Path).ToArray());
                for (int i = 0; i < ovFiles.Length; i++) Assert.Null(DeepDiff(StationOverlay.Parse(File.ReadAllText(ovFiles[i])), set.Overlays[i].Overlay));
                Assert.Null(set.OverlayError);

                // the plugin's start takes exactly that set
                Assert.Same(set, PreparedData.Claim(dir, null, out string why));
                Assert.Null(why);
                Assert.True(set.TotalMs >= 0); Assert.True(set.FinishedUtc <= DateTime.UtcNow);
            }
            finally
            {
                Rules.Installed = oldInstalled;
                if (!HaveSheets) try { Directory.Delete(dir, true); } catch { }
            }
        }

        [Fact]
        public void Keels_entry_point_prepares_the_folder_of_its_own_DLL()
        {
            // KeelPrepare.Prepare is what Keel calls: the folder is the one its DLL is in (here the tests' bin folder: no stations there)
            PreparedData.Reset();
            KeelPrepare.Prepare("unused/StreamingAssets", new[] { "a", "b" }, null);
            Assert.Equal(PrepState.Done, PreparedData.State);
            Assert.True(PreparedData.SameFolder(Path.GetDirectoryName(typeof(KeelPrepare).Assembly.Location), PreparedData.Current.Folder));
        }

        // ------------------------------------------------------------------ fallback: the plugin reads its data itself

        [Fact]
        public void Fallback_when_not_prepared()
        {
            string dir = Folder();
            try
            {
                // older Keel / no Keel: nothing prepared, the reason says so
                KeelApi.BindTo(null, "SeaPowerKeel");
                Assert.Null(PreparedData.Claim(dir, null, out string why));
                _o.WriteLine("no Keel: " + why);
                Assert.Contains("no startup preparation", why);
                // a Keel that did not run it for this folder (WhenPrepared: completed, nothing published)
                PreparedData.Reset();
                Assert.Null(PreparedData.Claim(dir, _ => Task.CompletedTask, out why));
                _o.WriteLine("not run: " + why);
                Assert.Contains("did not run", why);
                // a preparation of another folder: not used
                PreparedData.Reset();
                PreparedData.Run(dir);
                Assert.Null(PreparedData.Claim(Path.Combine(dir, "elsewhere"), _ => Task.CompletedTask, out why));
                Assert.Contains("another ALM folder", why);
                // the same folder written another way (separators, a trailing one, letter case) is the same folder
                Assert.NotNull(PreparedData.Claim(dir + Path.DirectorySeparatorChar, _ => Task.CompletedTask, out why));
                Assert.Null(why);
                // a preparation that fails: nothing published, the reason is the error; Keel gets the exception
                PreparedData.Reset();
                Assert.ThrowsAny<Exception>(() => PreparedData.Run(null));
                Assert.Equal(PrepState.Failed, PreparedData.State);
                Assert.Null(PreparedData.Current);
                Assert.Null(PreparedData.Claim(dir, _ => Task.CompletedTask, out why));
                Assert.Contains("failed", why);
                Assert.Contains(PreparedData.Error, why);
            }
            finally { if (!HaveSheets) try { Directory.Delete(dir, true); } catch { } }
        }

        /// The plugin's start and first opens (Startup.Run, StationOverlays.Load, Catalog.Get) as they decide, with no Keel at all: nothing
        /// prepared, everything read from the files, the same data.
        [Fact]
        public void Plugin_start_without_Keel_reads_everything_itself()
        {
            string dir = Folder();
            try
            {
                KeelApi.BindTo(null, "SeaPowerKeel");
                // Startup.Run
                var prep = PreparedData.Claim(dir, KeelApi.HasWhenPrepared ? KeelApi.WhenPrepared : (Func<string, Task>)null, out string why);
                Assert.Null(prep);
                _o.WriteLine("Not prepared during the splash (" + why + "): ALM reads its data itself.");
                var names = prep?.Names ?? StoreNames.Load(Path.Combine(dir, "ui", StoreNames.FileName));
                Assert.Null(DeepDiff(StoreNames.Load(Path.Combine(dir, "ui", StoreNames.FileName)), names));
                // StationOverlays.Load(prep): prep null -> the files
                Assert.Null(prep?.Overlays);
                // Catalog.Get: File.ReadAllText + Sheet.Parse inside the scope for a file read; the same file gives the same sheet
                using (Activity.Begin(AlmActivityKind.Other, "load sheet: x")) { }
                foreach (var f in Directory.GetFiles(Path.Combine(dir, "stations"), "*.json").Take(25))
                    Assert.Null(DeepDiff(Sheet.Parse(File.ReadAllText(f)), Sheet.Parse(File.ReadAllText(f))));
            }
            finally { if (!HaveSheets) try { Directory.Delete(dir, true); } catch { } }
        }

        /// A preparation still running when ALM starts is neither waited for nor used later: the plugin has read its names and
        /// overlays itself by then.
        [Fact]
        public async Task A_preparation_still_running_at_start_is_not_waited_for()
        {
            string dir = Folder();
            try
            {
                using var gate = new ManualResetEventSlim(false);
                using var running = new ManualResetEventSlim(false);
                var t = Task.Run(() => PreparedData.Run(dir, s => { running.Set(); gate.Wait(); }));
                Assert.True(running.Wait(10000));
                var sw = Stopwatch.StartNew();
                Assert.Null(PreparedData.Claim(dir, _ => new TaskCompletionSource<bool>().Task, out string why));
                Assert.True(sw.ElapsedMilliseconds < 1000);              // never waits
                _o.WriteLine("running: " + why);
                Assert.Contains("still running", why);
                Assert.Contains("not finished", why);
                Assert.Equal(PrepState.Running, PreparedData.State);
                gate.Set();
                var set = await t;
                Assert.Equal(PrepState.Done, PreparedData.State);
                Assert.Same(set, PreparedData.Current);
            }
            finally { if (!HaveSheets) try { Directory.Delete(dir, true); } catch { } }
        }

        // ------------------------------------------------------------------ deep comparison (every field, collections in order)

        sealed class PairComparer : IEqualityComparer<(object, object)>
        {
            public bool Equals((object, object) x, (object, object) y) => ReferenceEquals(x.Item1, y.Item1) && ReferenceEquals(x.Item2, y.Item2);
            public int GetHashCode((object, object) p) => RuntimeHelpers.GetHashCode(p.Item1) * 31 + RuntimeHelpers.GetHashCode(p.Item2);
        }

        internal static string DeepDiff(object a, object b) => Diff(a, b, "", new HashSet<(object, object)>(new PairComparer()), 0);

        static string Show(object o) { string s = o?.ToString() ?? "null"; return s.Length > 60 ? s.Substring(0, 60) + "..." : s; }

        static string Diff(object a, object b, string path, HashSet<(object, object)> seen, int depth)
        {
            if (depth > 100) return path + ": nested too deep";
            if (a == null || b == null) return a == null && b == null ? null : path + ": " + Show(a) + " vs " + Show(b);
            var t = a.GetType();
            if (t != b.GetType()) return path + ": " + t.Name + " vs " + b.GetType().Name;
            if (a is string sa) return sa == (string)b ? null : path + ": \"" + Show(sa) + "\" vs \"" + Show(b) + "\"";
            if (a is double da) return BitConverter.DoubleToInt64Bits(da) == BitConverter.DoubleToInt64Bits((double)b) ? null : path + ": " + da + " vs " + b;
            if (a is float fa) return BitConverter.SingleToInt32Bits(fa) == BitConverter.SingleToInt32Bits((float)b) ? null : path + ": " + fa + " vs " + b;
            if (t.IsPrimitive || t.IsEnum || a is decimal || a is DateTime) return a.Equals(b) ? null : path + ": " + a + " vs " + b;
            if (!t.IsValueType && !seen.Add((a, b))) return null;
            if (a is IDictionary ad)
            {
                var bd = (IDictionary)b;
                if (ad.Count != bd.Count) return path + ": " + ad.Count + " vs " + bd.Count + " entries";
                foreach (DictionaryEntry e in ad)
                {
                    if (!bd.Contains(e.Key)) return path + "[" + e.Key + "]: missing";
                    var d = Diff(e.Value, bd[e.Key], path + "[" + e.Key + "]", seen, depth + 1);
                    if (d != null) return d;
                }
                return null;
            }
            if (a is IEnumerable ae)
            {
                var la = ae.Cast<object>().ToList(); var lb = ((IEnumerable)b).Cast<object>().ToList();
                if (la.Count != lb.Count) return path + ": " + la.Count + " vs " + lb.Count + " items";
                for (int i = 0; i < la.Count; i++) { var d = Diff(la[i], lb[i], path + "[" + i + "]", seen, depth + 1); if (d != null) return d; }
                return null;
            }
            for (var tt = t; tt != null && tt != typeof(object) && tt != typeof(ValueType); tt = tt.BaseType)
                foreach (var f in tt.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly))
                {
                    var d = Diff(f.GetValue(a), f.GetValue(b), path + "." + f.Name, seen, depth + 1);
                    if (d != null) return d;
                }
            return null;
        }

        [Fact]
        public void The_deep_comparison_sees_a_difference()
        {
            var a = Sheet.Parse(Fx.Fighter()); var b = Sheet.Parse(Fx.Fighter());
            Assert.Null(DeepDiff(a, b));
            b.Stations[2].Options[1].Variants[0].MassKg += 0.001;
            Assert.NotNull(DeepDiff(a, b));
            var c = Sheet.Parse(Fx.Fighter()); c.Presets[1].Picks["W1S5"] = "empty";
            Assert.NotNull(DeepDiff(a, c));
        }

        static string Plugin(string rel) => File.ReadAllText(Path.Combine(Here(), "..", rel));

        // ------------------------------------------------------------------ the splash helper prepares names and overlays only

        [Fact]
        public void The_splash_helper_does_not_read_the_sheets()
        {
            string d = Path.Combine(Path.GetTempPath(), "alm_splash_" + Guid.NewGuid().ToString("N"));
            try
            {
                Directory.CreateDirectory(Path.Combine(d, "ui")); Directory.CreateDirectory(Path.Combine(d, "overlays"));
                // "stations" is a FILE here: anything that listed or read the sheets would throw
                File.WriteAllText(Path.Combine(d, "stations"), "not a folder");
                File.WriteAllText(Path.Combine(d, "ui", StoreNames.FileName), "usn_mk82 = MK 82\n");
                PreparedData.Reset();
                var statuses = new List<string>();
                var set = PreparedData.Run(d, statuses.Add);
                Assert.Equal(PrepState.Done, PreparedData.State);
                Assert.Equal(1, set.Names.Count); Assert.Empty(set.Overlays); Assert.Null(set.OverlayError);
                Assert.DoesNotContain(statuses, s => s.IndexOf("sheet", StringComparison.OrdinalIgnoreCase) >= 0);
                // nothing of a sheet is left in the helper's result or its API
                const BindingFlags all = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
                foreach (var t in new[] { typeof(PreparedSet), typeof(PreparedData), typeof(KeelPrepare) })
                    Assert.DoesNotContain(t.GetMembers(all), m => m.Name.IndexOf("Sheet", StringComparison.OrdinalIgnoreCase) >= 0);
                Assert.Null(typeof(PreparedSet).Assembly.GetType("Alm.Core.PreparedSheet"));
                Assert.DoesNotContain(typeof(Rules).GetMembers(all), m => m.Name.IndexOf("Offline", StringComparison.OrdinalIgnoreCase) >= 0);
            }
            finally { PreparedData.Reset(); try { Directory.Delete(d, true); } catch { } }
        }

        [Fact]
        public void The_plugin_reads_a_sheet_when_its_aircraft_is_first_needed_and_has_no_PreparedSheets_setting()
        {
            string catalog = Plugin(Path.Combine("src", "Game", "Catalog.cs")), entry = Plugin(Path.Combine("src", "Game", "Entry.cs"));
            Assert.Contains("var sheet = Sheet.Parse(File.ReadAllText(path));", catalog);          // the on-demand path, the only one
            Assert.Contains("using (Activity.Begin(AlmActivityKind.Other, \"load sheet: \" + aircraft))", catalog);
            Assert.DoesNotContain("TakeSheet", catalog); Assert.DoesNotContain("PreparedData", catalog);
            Assert.Contains("PreparedData.Claim(Entry.ModDir, KeelApi.HasWhenPrepared ? KeelApi.WhenPrepared : (Func<string, System.Threading.Tasks.Task>)null, out string notPrepared)", entry);
            Assert.DoesNotContain("PreparedSheets", entry);                                        // neither the switch nor its lines in a new config.ini
            Assert.DoesNotContain("case \"preparedsheets\"", entry);
            // the two switches: config.ini, or the page of Controls & Settings where it can build one (2.0.8: its choice counts, no longer either one)
            Assert.Contains("public static bool UnrestrictedDate => PageUnrestrictedDate ?? UnrestrictedMissionDate;", entry);
            Assert.Contains("public static bool AnyOperatorWeapons => PageAnyOperatorWeapons ?? WeaponsOfEveryOperator;", entry);
            Assert.Contains("File.AppendAllText(path, (had.EndsWith(\"\\n\") ? \"\" : \"\\n\") + SwitchLines);", entry);
            // Brikan 2026-12-29: no error in ALM's name when Controls & Settings refuses the game build, and the switches in the menu only once: the
            // plugin class is not what its search looks for; ALM asks by a call, and patches the menu itself only after a refusal
            string options = Plugin(Path.Combine("src", "Game", "OptionsPage.cs"));
            Assert.DoesNotContain("ISettingsProvider<", entry); Assert.Contains("OptionsPage.Install(harmony);", entry);
            Assert.DoesNotContain("[HarmonyPatch", options);
            Assert.True(options.IndexOf("if (why == null) {", StringComparison.Ordinal) < options.IndexOf("harmony.Patch(", StringComparison.Ordinal));
            // every other setting is read and written into a new config.ini
            foreach (var key in new[] { "EnforceNations", "BlockOnLowConfidenceLimit", "BorrowStationsForBuoys", "InMemoryRacks", "AddedStations", "PylonTankFuel", "ShowOtherNationWeapons", "SonobuoysStartFull", "HideModDuplicates", "UnrestrictedMissionDate", "WeaponsOfEveryOperator" })
            {
                Assert.Contains("case \"" + key.ToLowerInvariant() + "\": " + key + " = b; break;", entry);
                Assert.Matches(@"\\n" + key + @"=(true|false)\\n", entry);
            }
        }
    }
}
