using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.RegularExpressions;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// The opening state and ALM's preset lists. ALM opens an aircraft as "Custom" with everything empty and the sonobuoys full
    /// (Editor.SonobuoysStartFull); the game's Default stays the base of the loadout's keys. ALM's preset lists show no "Default"
    /// (Editor.MenuPresets / OfferedInternal), neither a copy of another preset nor a loadout of its own: "Default / ASW" reads
    /// "ASW" and an entry of the Default alone drops out. The game's loadouts and keys are untouched. Sheet-wide tests run with
    /// ALM2_STATIONS (a stations folder) and return without it; ALM_REPORT = a folder for the list of aircraft without stock
    /// loadouts, ALM_DEFAULT_REPORT = a file for the list of Defaults that copy no other preset.
    public class PresetTests
    {
        readonly ITestOutputHelper _o;
        public PresetTests(ITestOutputHelper o) { _o = o; }

        static string Dir => TestEnv.Get(TestEnv.Stations);
        static bool HaveSheets => Dir.Length > 0 && Directory.Exists(Dir);

        const string Empty = "{\"id\":\"empty\",\"system\":0,\"station\":0,\"value\":\"\",\"variants\":[]}";

        static IEnumerable<(string ac, Sheet sh)> AllSheets()
        {
            foreach (var f in Directory.GetFiles(Dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                Sheet sh;
                try { sh = Sheet.Parse(File.ReadAllText(f)); } catch { continue; }
                if (sh == null || sh.Stations.Count == 0) continue;
                yield return (Path.GetFileNameWithoutExtension(f), sh);
            }
        }

        // ------------------------------------------------------------------ the empty "Custom" start

        [Fact] public void Start_is_empty_custom_with_full_sonobuoys()
        {
            var s = Sheet.Parse(Fx.Patrol());
            var e = new Editor(s) { Year = 1990, EnforceNations = false };
            e.LoadPreset(e.VisiblePresets().First());
            Assert.NotEqual("", e.BasePreset);
            e.StartEmpty();
            Assert.Equal("", e.BasePreset);
            Assert.All(s.PylonStations, st => Assert.Equal("empty", e.Pick(st)));
            Assert.Equal(0, e.BaySlotsUsed);
            Assert.True(e.PooledBuoys);
            Assert.Equal(s.Buoys.Capacity, e.BuoysUsed);                                       // "Sonobuoys should start at full capacity"
            Assert.Equal("ASW", e.EffectiveBase().Name);                                        // loadout-wide keys: the first stock loadout
            bool keep = Editor.SonobuoysStartFull;
            try
            {
                Editor.SonobuoysStartFull = false;                                             // the switch: buoys empty too
                var e2 = new Editor(s) { Year = 1990, EnforceNations = false };
                e2.StartEmpty();
                Assert.Equal(0, e2.BuoysUsed);
            }
            finally { Editor.SonobuoysStartFull = keep; }
        }

        [Fact] public void Start_is_empty_on_every_sheet()
        {
            if (!HaveSheets) return;
            int n = 0, buoys = 0;
            foreach (var (ac, sh) in AllSheets())
            {
                var e = new Editor(sh) { Year = 1990, EnforceNations = false };
                e.StartEmpty();
                Assert.True(sh.PylonStations.All(st => e.Pick(st) == "empty"), ac);
                Assert.True(e.BaySlotsUsed == 0, ac);
                if (e.PooledBuoys && sh.Buoys.Capacity > 0 && sh.Buoys.Types.Any(t => e.BuoyReason(t) == null)) { Assert.True(e.BuoysUsed == sh.Buoys.Capacity, ac); buoys++; }
                n++;
            }
            _o.WriteLine(n + " sheets start empty, " + buoys + " with a full sonobuoy pool");
        }

        // ------------------------------------------------------------------ a Default that copies another preset

        static Sheet Presets(bool defaultCopies) => Sheet.Parse(
            "{\"format\":2,\"aircraft\":\"test_presets\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[{\"id\":\"W1S1\",\"order\":1,\"name\":\"Left\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":1}],\"options\":[" + Empty + "," +
            "{\"id\":\"1.1:a\",\"system\":1,\"station\":1,\"value\":\"a\",\"count\":1,\"variants\":[{\"store\":\"a\",\"mass_kg\":100}]}," +
            "{\"id\":\"1.1:b\",\"system\":1,\"station\":1,\"value\":\"b\",\"count\":1,\"variants\":[{\"store\":\"b\",\"mass_kg\":100}]}]}]," +
            "\"presets\":[{\"name\":\"Default\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"" + (defaultCopies ? "1.1:a" : "1.1:b") + "\"}],\"hide\":[\"X\"]}," +
            "{\"name\":\"ASW\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"1.1:a\"}],\"hide\":[]}," +
            "{\"name\":\"Empty\",\"nation\":\"\",\"date\":0,\"picks\":[],\"hide\":[]}]}");

        [Fact] public void A_Default_that_copies_another_preset_is_not_listed()
        {
            var e = new Editor(Presets(true)) { Year = 1990 };
            Assert.Equal(new[] { "Default", "ASW", "Empty" }, e.VisiblePresets().Select(p => p.Name));   // the game's set is untouched
            Assert.Equal(new[] { "ASW", "Empty" }, e.MenuPresets().Select(p => p.Name));
            Assert.Equal("Default", e.EffectiveBase().Name);                                    // the Default stays a custom loadout's stock base
            var u = new Editor(Presets(false)) { Year = 1990 };
            Assert.Equal(new[] { "ASW", "Empty" }, u.MenuPresets().Select(p => p.Name));     // a Default of its own is not listed either
            Assert.Equal("Default", u.EffectiveBase().Name);
        }

        /// two stock loadouts load the same: the same option on every station ("empty" = not loaded)
        static bool SamePicks(StockPreset a, StockPreset b)
        {
            var x = a.Picks.Where(kv => !string.IsNullOrEmpty(kv.Value) && kv.Value != "empty").ToDictionary(kv => kv.Key, kv => kv.Value, StringComparer.Ordinal);
            var y = b.Picks.Where(kv => !string.IsNullOrEmpty(kv.Value) && kv.Value != "empty").ToDictionary(kv => kv.Key, kv => kv.Value, StringComparer.Ordinal);
            return x.Count == y.Count && x.All(kv => y.TryGetValue(kv.Key, out var v) && v == kv.Value);
        }

        [Fact] public void Default_presets_over_all_sheets()
        {
            if (!HaveSheets) return;
            int copies = 0, own = 0, sheets = 0; var kept = new List<string>(); var names = 0;
            foreach (var (ac, sh) in AllSheets())
            {
                sheets++;
                var nations = new List<string> { "" };
                nations.AddRange(sh.Presets.Select(p => p.Nation).Where(n => n.Length > 0).Distinct(StringComparer.OrdinalIgnoreCase));
                foreach (var nat in nations)
                {
                    var e = new Editor(sh) { Year = Rules.NoYear, Nation = nat, EnforceNations = false };
                    var vis = e.VisiblePresets(); var menu = e.MenuPresets();
                    var d = vis.FirstOrDefault(p => Editor.IsDefaultName(p.Name));
                    if (d == null) continue;
                    // never listed: neither a copy of another loadout nor one of its own
                    Assert.DoesNotContain(d, menu);
                    Assert.Equal(vis.Count - 1, menu.Count);
                    if (vis.Any(o => o != d && !Editor.IsDefaultName(o.Name) && SamePicks(o, d))) copies++;
                    else { own++; kept.Add(ac + (nat.Length > 0 ? "@" + nat : "")); }
                    // merged bay / buoy preset names lose the Default ("Default / ASW" -> "ASW")
                    foreach (var list in new[] { e.Layout.BayPresets, e.Layout.BuoyPresets })
                    {
                        var off = e.OfferedInternal(list);
                        Assert.DoesNotContain(off, p => p.Names.Any(Editor.IsDefaultName));
                        names += off.Count;
                    }
                }
            }
            _o.WriteLine(sheets + " sheets: Default hidden - a copy " + copies + "x, one of its own " + own + "x");
            _o.WriteLine("of its own: " + string.Join(" ", kept));
            string rep = TestEnv.Get(TestEnv.DefaultReport);
            if (rep.Length > 0) File.WriteAllLines(rep, kept);
            Assert.True(copies > 0);
        }

        // ------------------------------------------------------------------ no Default in ALM's preset lists

        static string Report => TestEnv.Get(TestEnv.Report);

        /// One pylon (a / b) and a bay: Default (copy of ASW), Default@Peru (a load of its own), ASW, Empty; bay presets
        /// "Default / ASW" (merged) and "Default" alone.
        static Sheet PresetsWithBay()
        {
            var sh = PresetSheet();
            sh.Layout.BayPresets = new List<InternalPreset>
            {
                new InternalPreset { Name = "Default / ASW", Loadouts = { "Default", "ASW" }, Picks = { ["W1S1"] = "1.1:a" } },
                new InternalPreset { Name = "Default", Loadouts = { "Default@Peru" }, Picks = { ["W1S1"] = "1.1:b" } },
            };
            return sh;
        }

        static Sheet PresetSheet() => Sheet.Parse(
            "{\"format\":2,\"aircraft\":\"test_presets\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[{\"id\":\"W1S1\",\"order\":1,\"name\":\"Left\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":1}],\"options\":[" + Empty + "," +
            "{\"id\":\"1.1:a\",\"system\":1,\"station\":1,\"value\":\"a\",\"count\":1,\"variants\":[{\"store\":\"a\",\"mass_kg\":100}]}," +
            "{\"id\":\"1.1:b\",\"system\":1,\"station\":1,\"value\":\"b\",\"count\":1,\"variants\":[{\"store\":\"b\",\"mass_kg\":100}]}]}]," +
            "\"presets\":[{\"name\":\"Default\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"1.1:a\"}],\"hide\":[]}," +
            "{\"name\":\"Default\",\"nation\":\"Peru\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"1.1:b\"}],\"hide\":[]}," +
            "{\"name\":\"ASW\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"1.1:a\"}],\"hide\":[]}," +
            "{\"name\":\"Empty\",\"nation\":\"\",\"date\":0,\"picks\":[],\"hide\":[]}]}");

        [Fact] public void No_Default_in_the_preset_lists_copy_or_not()
        {
            var sh = PresetsWithBay();
            var e = new Editor(sh) { Year = 1990 };
            Assert.Equal(new[] { "Default", "ASW", "Empty" }, e.VisiblePresets().Select(p => p.Name));     // the game's set is untouched
            Assert.Equal(new[] { "ASW", "Empty" }, e.MenuPresets().Select(p => p.Name));                // the copy is not listed
            Assert.Equal("Default", e.EffectiveBase().Name);                                           // the Default stays a custom loadout's base
            var peru = new Editor(sh) { Year = 1990, Nation = "Peru" };
            Assert.Equal("Default@Peru", peru.VisiblePresets()[0].Key);
            Assert.Equal(new[] { "ASW", "Empty" }, peru.MenuPresets().Select(p => p.Name));             // a Default of its own neither
            var bay = e.OfferedInternal(sh.Layout.BayPresets);
            Assert.Equal(new[] { "ASW" }, bay.Select(p => p.Name));                                     // "Default / ASW" -> "ASW"
            Assert.Equal(new[] { "ASW" }, bay[0].Names);
            Assert.Empty(peru.OfferedInternal(sh.Layout.BayPresets).Where(p => p.Names.Any(Editor.IsDefaultName)));
            Assert.DoesNotContain(peru.OfferedInternal(sh.Layout.BayPresets), p => p.Name.Contains("Default"));   // the Default alone drops out
            // the start is Custom: nothing loaded, the game's Default only as the base of the loadout's keys
            var start = new Editor(sh) { Year = 1990 };
            Assert.True(start.Picks.Values.All(v => string.IsNullOrEmpty(v) || v == "empty"));
        }

        [Fact] public void A_loadout_the_game_shows_as_Default_is_left_out_too()
        {
            var e = new Editor(PresetsWithBay()) { Year = 1990 };
            Func<string, string> shown = n => n == "ASW" ? "Default" : n;     // a language file naming a loadout "Default"
            Assert.Equal(new[] { "Empty" }, e.MenuPresets(shown).Select(p => p.Name));
            Assert.Empty(e.OfferedInternal(e.Sheet.Layout.BayPresets, shown));
            Assert.True(Editor.IsDefaultName(" default "));
        }

        static bool Loads(StockPreset p) => p.Picks.Values.Any(v => !string.IsNullOrEmpty(v) && v != "empty");

        [Fact] public void No_list_shows_a_Default_on_the_installed_sheets()
        {
            if (!HaveSheets) return;
            int sheets = 0, lists = 0, defaults = 0, merged = 0, dropped = 0;
            var none = new List<string>();
            foreach (var (ac, sh) in AllSheets())
            {
                sheets++;
                var nations = new List<string> { "" };
                nations.AddRange(sh.Presets.Select(p => p.Nation).Where(n => n.Length > 0).Distinct(StringComparer.OrdinalIgnoreCase));
                var empty = new List<string>();
                foreach (var nat in nations)
                {
                    lists++;
                    var e = new Editor(sh) { Year = Rules.NoYear, Nation = nat, EnforceNations = false };
                    var vis = e.VisiblePresets(); var menu = e.MenuPresets();
                    if (vis.Any(p => Editor.IsDefaultName(p.Name))) defaults++;
                    Assert.DoesNotContain(menu, p => Editor.IsDefaultName(p.Name));
                    Assert.Equal(vis.Count(p => !Editor.IsDefaultName(p.Name)), menu.Count);             // nothing else is left out
                    var keys = new HashSet<string>(menu.Select(p => p.Key), StringComparer.Ordinal);
                    foreach (var list in new[] { sh.Layout.BayPresets, sh.Layout.BuoyPresets })
                    {
                        var off = e.OfferedInternal(list);
                        Assert.DoesNotContain(off, p => p.Names.Any(Editor.IsDefaultName) || p.Name.Contains("Default"));
                        Assert.True(off.All(p => p.Loadouts.All(keys.Contains)), ac);
                        var visKeys = new HashSet<string>(vis.Select(p => p.Key), StringComparer.Ordinal);
                        foreach (var p in list.Where(x => x.Loadouts.Any(visKeys.Contains)))
                        {
                            bool hasDefault = p.Loadouts.Where(visKeys.Contains).Any(k => Editor.IsDefaultName(k.Split('@')[0]));
                            bool onlyDefault = p.Loadouts.Where(visKeys.Contains).All(k => Editor.IsDefaultName(k.Split('@')[0]));
                            if (onlyDefault) { dropped++; Assert.DoesNotContain(off, o => o.Picks == p.Picks); }
                            else if (hasDefault) merged++;
                        }
                    }
                    if (!menu.Any(Loads)) empty.Add((nat.Length == 0 ? "(all)" : nat) + ": Custom" + string.Concat(menu.Select(p => ", " + p.Name)));
                }
                if (empty.Count == nations.Count) none.Add(ac + " - " + string.Join("; ", empty) + " (game: " + string.Join(", ", sh.Presets.Select(p => p.Key)) + ")");
            }
            _o.WriteLine(sheets + " sheets, " + lists + " lists, " + defaults + " with a Default (none listed), bay / buoy rows: " + merged + " merged entries lose the Default, " + dropped + " Default-only entries dropped");
            _o.WriteLine(none.Count + " aircraft with no premade loadout that loads anything: " + string.Join(" | ", none));
            if (Report.Length > 0) File.WriteAllLines(Path.Combine(Report, "no_premade.txt"), none);
            Assert.True(defaults > 300 && sheets > 400);
        }
    }
}
