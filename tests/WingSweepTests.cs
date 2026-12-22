using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.CompilerServices;
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// 2.0.3: swing wings (FORMAT.md 17) - the sheet's wing_sweep block, the step a loadout holds the wings at, the Loadout tab
    /// line and the cap on the aircraft's sweep angles.
    public class WingSweepTests
    {
        const string Block = ",\"wing_sweep\":{" +
            "\"pairs\":[{\"a\":\"W1S2\",\"a_option\":\"1.2:bomb|TER\",\"b\":\"W1S1\",\"b_option\":\"1.1:aim-9\",\"step\":2}]," +
            "\"solo\":[{\"kind\":\"touch\",\"option\":\"1.5:bigtank\",\"part\":\"(main)\",\"station\":\"W1S5\",\"step\":2}," +
                      "{\"kind\":\"fixed\",\"option\":\"1.1:aim-120\",\"part\":\"Left_Wing\",\"station\":\"W1S1\",\"step\":1}]," +
            "\"steps\":[{\"angle\":0.0,\"deg\":16,\"mach\":0.5},{\"angle\":25.0,\"deg\":41,\"mach\":0.9},{\"angle\":55.0,\"deg\":71,\"mach\":2.6}]}";

        static string Json() { var j = Fx.Fighter(); return j.Substring(0, j.LastIndexOf('}')) + Block + "}"; }

        static WingSweepHold Hold(Sheet s, params (string Station, string Option)[] picks) =>
            WingSweep.Hold(s, picks.ToDictionary(p => p.Station, p => p.Option));

        [Fact]
        public void The_sheet_block_is_read()
        {
            var w = Sheet.Parse(Json()).WingSweep;
            Assert.NotNull(w);
            Assert.Equal(new[] { 0.0, 25.0, 55.0 }, w.Steps.Select(s => s.Angle));
            Assert.Equal(new[] { 16, 41, 71 }, w.Steps.Select(s => s.Deg));
            Assert.Equal(new[] { 0.5, 0.9, 2.6 }, w.Steps.Select(s => s.Mach));
            Assert.Equal(2, w.Solo.Count);
            Assert.Equal(("W1S1", "1.1:aim-120", 1, "fixed"), (w.Solo[1].Station, w.Solo[1].Option, w.Solo[1].Step, w.Solo[1].Kind));
            var p = Assert.Single(w.Pairs);
            Assert.Equal(("W1S2", "1.2:bomb|TER", "W1S1", "1.1:aim-9", 2), (p.A, p.AOption, p.B, p.BOption, p.Step));
            Assert.Null(Sheet.Parse(Fx.Fighter()).WingSweep);
        }

        [Fact]
        public void Without_holding_stores_the_wings_sweep_fully()
        {
            var s = Sheet.Parse(Json());
            Assert.False(Hold(s).Held);
            Assert.False(Hold(s, ("W1S2", "1.2:bomb|TER")).Held);                          // one half of the pair alone
            Assert.False(Hold(s, ("W1S1", "1.1:aim-9"), ("W1S2", "1.2:tank")).Held);
            Assert.False(Hold(Sheet.Parse(Fx.Fighter()), ("W1S5", "1.5:bigtank")).Held);   // no block: never held
        }

        [Fact]
        public void A_pair_that_touches_holds_the_wings_one_step_before()
        {
            var h = Hold(Sheet.Parse(Json()), ("W1S2", "1.2:bomb|TER"), ("W1S1", "1.1:aim-9"));
            Assert.True(h.Held);
            Assert.Equal((1, 25.0, 41), (h.Step, h.Angle, h.Deg));
            Assert.Equal(new[] { "W1S1", "W1S2" }, h.Stations);                            // sheet order
            Assert.Equal("Wing sweep held at 41° above Mach 0.9: Left 2 and Left 1 stores touch beyond it.", h.Text);
            Assert.Contains("16° up to Mach 0.5, 41° up to Mach 0.9, 71° above", h.Tip);
        }

        [Fact]
        public void A_store_that_touches_the_airframe_holds_the_wings()
        {
            var h = Hold(Sheet.Parse(Json()), ("W1S5", "1.5:bigtank"));
            Assert.Equal((true, 1), (h.Held, h.Step));
            Assert.Equal("Wing sweep held at 41° above Mach 0.9: the Center store touches the airframe beyond it.", h.Text);
        }

        [Fact]
        public void A_store_that_does_not_swivel_keeps_the_wings_forward_and_the_lowest_step_wins()
        {
            var s = Sheet.Parse(Json());
            var h = Hold(s, ("W1S1", "1.1:aim-120"), ("W1S5", "1.5:bigtank"));
            Assert.Equal((true, 0, 0.0, 16), (h.Held, h.Step, h.Angle, h.Deg));
            Assert.Equal(new[] { "W1S1" }, h.Stations);
            Assert.Equal("Wings held forward (16°) above Mach 0.5: the Left 2 store does not swivel with the wing.", h.Text);
        }

        [Fact]
        public void Several_stations_at_the_same_step_are_named_together()
        {
            var h = Hold(Sheet.Parse(Json()), ("W1S2", "1.2:bomb|TER"), ("W1S1", "1.1:aim-9"), ("W1S5", "1.5:bigtank"));
            Assert.Equal(new[] { "W1S1", "W1S2", "W1S5" }, h.Stations);
            Assert.Equal("Wing sweep held at 41° above Mach 0.9: Left 2, Left 1 and Center stores touch beyond it.", h.Text);
        }

        [Fact]
        public void Without_a_measured_leading_edge_the_line_names_the_setting()
        {
            var h = Hold(Sheet.Parse(Json().Replace("\"deg\":16", "\"deg\":null").Replace("\"deg\":41", "\"deg\":null").Replace("\"deg\":71", "\"deg\":null")),
                         ("W1S5", "1.5:bigtank"));
            Assert.Equal(-1, h.Deg);
            Assert.Equal("Wing sweep held at the 2nd of 3 settings above Mach 0.9: the Center store touches the airframe beyond it.", h.Text);
        }

        [Fact]
        public void The_editor_holds_by_its_picks()
        {
            var ed = new Editor(Sheet.Parse(Json())) { Year = 1985 };
            Assert.False(ed.SweepHold.Held);
            ed.Picks["W1S2"] = "1.2:bomb|TER";
            ed.Picks["W1S1"] = "1.1:aim-9";
            Assert.Equal((true, 1), (ed.SweepHold.Held, ed.SweepHold.Step));
            ed.Picks["W1S1"] = "empty";
            Assert.False(ed.SweepHold.Held);
        }

        [Fact]
        public void The_cap_lowers_only_the_angles_beyond_the_hold()
        {
            var a = new float[] { 0f, 25f, 55f, 0f };
            Assert.Equal(1, WingSweep.Cap(a, 25.0));
            Assert.Equal(new float[] { 0f, 25f, 25f, 0f }, a);
            Assert.Equal(0, WingSweep.Cap(a, 25.0));
            Assert.Equal(0, WingSweep.Cap(null, 25.0));
        }
        [Fact]
        public void The_hold_replaces_a_wing_lock_inherited_from_the_base_loadout()
        {
            // stock loadouts with stores that do not swivel lock the wings (MiG-27 Ferry: LockWingSweep=True); a loadout made from
            // one inherits its keys. With sweep data the stores decide; without, the stock key stays.
            string Locked(string j) => j.Replace("\"extras\":[{\"system\":1,\"key\":\"ReadyUpTime\"",
                                                 "\"extras\":[{\"system\":1,\"key\":\"LockWingSweep\",\"value\":\"True\"},{\"system\":1,\"key\":\"ReadyUpTime\"");
            var e = Fx.Ed(Locked(Json())); e.LoadPreset(e.Sheet.FindPreset("Default"));
            var d = e.ToDef();
            Assert.False(Plan.Build(e.Sheet, d, 1985).Sections["WeaponSystem1" + d.Name].ContainsKey("LockWingSweep"));
            e = Fx.Ed(Locked(Fx.Fighter())); e.LoadPreset(e.Sheet.FindPreset("Default"));
            d = e.ToDef();
            Assert.Equal("True", Plan.Build(e.Sheet, d, 1985).Sections["WeaponSystem1" + d.Name]["LockWingSweep"]);
        }

        [Fact]
        public void A_stock_loadout_is_held_by_its_own_stores()
        {
            // the game loads <loadout>_<nation> where the aircraft file has it, else <loadout>: the sheet keys those "name@nation"
            var s = Sheet.Parse(Json());
            Assert.Equal("Strike@Japan", WingSweep.StockPreset(s, "Strike", "Japan").Key);
            Assert.Equal("Strike", WingSweep.StockPreset(s, "Strike", "USA").Key);
            Assert.Null(WingSweep.StockPreset(s, "Nothing", "USA"));
            var h = WingSweep.Hold(s, WingSweep.StockPreset(s, "Default", "USA").Picks);          // AIM-9 both sides + the big tank
            Assert.Equal("Wing sweep held at 41° above Mach 0.9: the Center store touches the airframe beyond it.", h.Text);
            Assert.False(WingSweep.Hold(s, WingSweep.StockPreset(s, "Strike", "USA").Picks).Held);   // TER on Left 1 without the AIM-9
        }

        // ------------------------------------------------------------------ the generator's sheets (dev tree build/stations;
        // the tests return when it is not there)

        static Sheet DevSheet(string name, [CallerFilePath] string f = "")
        {
            string p = Path.Combine(Path.GetDirectoryName(f) ?? ".", "..", "..", "build", "stations", name + ".json");
            return File.Exists(p) ? Sheet.Parse(File.ReadAllText(p)) : null;
        }

        [Fact]
        public void F111C_MER_and_Mk_84_on_one_wing_stop_the_sweep_at_40_degrees()
        {
            var s = DevSheet("raaf_f-111c");
            if (s == null) return;
            var h = WingSweep.Hold(s, new Dictionary<string, string> { ["W2S3"] = "2.3:usn_mer_mk82_6|Mk82MER", ["W2S5"] = "2.5:usn_mk-84|Mk84" });
            Assert.Equal("Wing sweep held at 40° above Mach 0.9: Left 2 and Left 1 stores touch beyond it.", h.Text);
            Assert.Equal(25.0, h.Angle);
            Assert.False(WingSweep.Hold(s, new Dictionary<string, string> { ["W2S3"] = "2.3:usn_mer_mk82_6|Mk82MER", ["W2S6"] = "2.6:usn_mk-84|Mk84" }).Held);
        }

        [Fact]
        public void MiG_27_wing_tanks_keep_the_wings_forward()
        {
            var s = DevSheet("wp_mig-27");
            if (s == null) return;
            var h = WingSweep.Hold(s, new Dictionary<string, string> { ["W1S6"] = "1.6:wp_fueltank800_w", ["W1S7"] = "1.7:wp_fueltank800_w" });
            Assert.Equal("Wings held forward (19°) above Mach 0.5: Left 3 and Right 3 stores do not swivel with the wing.", h.Text);
            Assert.Equal(0.0, h.Angle);
        }
    }
}
