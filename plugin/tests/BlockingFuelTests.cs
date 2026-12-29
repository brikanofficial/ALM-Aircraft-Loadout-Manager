using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Preemptive blocking. A pick control whose click would clear a loaded station (Editor.PickBlockers = SideClears
    /// without the other stations of a merged square the pick aims at, the mirror pick included while Mirror is on) is crossed out;
    /// a single click changes nothing, a double-click picks it through the normal pick path (PickClicks; there is no Replace box).
    public class BlockingTests
    {
        readonly Xunit.Abstractions.ITestOutputHelper _out;
        public BlockingTests(Xunit.Abstractions.ITestOutputHelper output) { _out = output; }

        static Editor Ed(bool mirror, int year = 1985) => new Editor(Sheet.Parse(Fx.Fighter())) { Year = year, EnforceNations = false, Mirror = mirror };

        /// PickBlockers leaves the editor as it was.
        static List<string> Blockers(Editor e, Func<Editor, PickResult> click)
        {
            var before = new Dictionary<string, string>(e.Picks);
            var l = e.PickBlockers(click);
            Assert.Equal(before, new Dictionary<string, string>(e.Picks));
            return l;
        }

        [Fact] public void A_choice_that_would_clear_a_loaded_station_is_blocked_by_it()
        {
            var e = Ed(false);
            Assert.Empty(Blockers(e, x => x.Pick("W1S2", "1.2:bomb|TER")));          // nothing loaded: nothing blocks
            Assert.True(e.Pick("W1S5", "1.5:recce").Ok);
            // a TER on Left 1 overlaps the recce pod on the center: crossed out, blocked by the center
            Assert.Equal(new[] { "W1S5" }, Blockers(e, x => x.Pick("W1S2", "1.2:bomb|TER")));
            Assert.Equal(e.SideClears(x => x.Pick("W1S2", "1.2:bomb|TER")), Blockers(e, x => x.Pick("W1S2", "1.2:bomb|TER")));
            // the tank on Left 1 clears nothing: not blocked; the store already loaded is never blocked
            Assert.Empty(Blockers(e, x => x.Pick("W1S2", "1.2:tank")));
            Assert.Empty(Blockers(e, x => x.Pick("W1S5", "1.5:recce")));
            // a refused pick changes nothing, so it is never blocked
            Assert.Empty(Blockers(e, x => x.Pick("W1S1", "1.1:aim-120")));            // from 1991
            Assert.Empty(e.PickBlockers(null));
            // the names in the status line: station name and the store loaded there
            Assert.Equal(new[] { "Center (RECCE)" }, e.BlockerNames(new[] { "W1S5" }));
            Assert.Equal(new[] { "Center (recce pod)" }, e.BlockerNames(new[] { "W1S5" }, r => r.Version + " pod"));
        }

        [Fact] public void The_mirror_pick_is_counted_only_while_Mirror_is_ticked()
        {
            var e = Ed(true);
            Assert.True(e.Pick("W1S5", "1.5:recce").Ok);
            // a TER on Right 1 has no conflict of its own; with Mirror the TER on Left 1 would clear the recce pod: blocked
            Assert.Equal(new[] { "W1S5" }, Blockers(e, x => x.Pick("W1S3", "1.3:bomb|TER")));
            e.Mirror = false;                                                           // the box changes the cross-outs at once
            Assert.Empty(Blockers(e, x => x.Pick("W1S3", "1.3:bomb|TER")));
        }

        [Fact] public void A_merged_squares_own_store_is_replaced_not_blocked()
        {
            var s = Sheet.Parse(Fx.Fighter());
            // Left 2 + Left 1 and Right 2 + Right 1 as ONE square each (as the F-14's L2/3)
            s.Layout.Row.First(r => r.Station == "W1S1").Merged = new List<string> { "W1S1", "W1S2" };
            s.Layout.Row.First(r => r.Station == "W1S4").Merged = new List<string> { "W1S4", "W1S3" };
            s.Layout.Row.RemoveAll(r => r.Station == "W1S2" || r.Station == "W1S3");
            foreach (bool mirror in new[] { false, true })
            {
                var e = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = mirror };
                Assert.True(e.Pick("W1S2", "1.2:tank").Ok);
                // the Sidewinder on Left 2 empties Left 1 (and Right 1 with Mirror): the hover preview still shows it, but it is the
                // square's own store - no cross-out
                Assert.NotEmpty(e.SideClears(x => x.Pick("W1S1", "1.1:aim-9")));
                Assert.Empty(Blockers(e, x => x.Pick("W1S1", "1.1:aim-9")));
            }
            // a clear outside the square still blocks: TER on Left 1 vs the recce pod
            var m = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = false };
            Assert.True(m.Pick("W1S1", "1.1:aim-9").Ok);
            Assert.True(m.Pick("W1S5", "1.5:recce").Ok);
            Assert.Equal(new[] { "W1S5" }, Blockers(m, x => x.Pick("W1S2", "1.2:bomb|TER")));
        }

        [Fact] public void A_single_click_says_why_a_double_click_replaces()
        {
            var e = Ed(false);
            Assert.True(e.Pick("W1S5", "1.5:recce").Ok);
            var clicks = new PickClicks();
            Func<Editor, PickResult> act = x => x.Pick("W1S2", "1.2:bomb|TER");
            var by = e.PickBlockers(act);
            Assert.Equal("Blocked by Center (RECCE) — double-click to replace", clicks.Blocked(e.BlockerNames(by)));
            const string key = "store|W1S2|bomb";
            // first click: nothing changes
            Assert.False(clicks.Picks(key, by.Count > 0, 10.0));
            Assert.Equal("1.5:recce", e.Pick(e.Sheet.Find("W1S5")));
            Assert.Equal("empty", e.Pick(e.Sheet.Find("W1S2")));
            // second click on the same control within the double-click time: the normal pick path clears the blocker, then loads
            Assert.True(clicks.Picks(key, true, 10.3));
            var res = act(e);
            Assert.True(res.Ok);
            Assert.Equal(new[] { "W1S5" }, res.Cleared);
            Assert.Equal("1.2:bomb|TER", e.Pick(e.Sheet.Find("W1S2")));
            Assert.Equal("empty", e.Pick(e.Sheet.Find("W1S5")));
        }

        [Fact] public void The_click_gate()
        {
            var c = new PickClicks();
            Assert.True(c.Picks("a", false, 0));                    // not blocked: every click picks
            Assert.False(c.Picks("a", true, 1.0));                  // blocked: the first click only explains
            Assert.False(c.Picks("b", true, 1.2));                  // another control: starts again
            Assert.True(c.Picks("b", true, 1.6));                   // its second click within 0.5 s
            Assert.False(c.Picks("b", true, 1.7));                  // a third click starts a new double-click
            Assert.False(c.Picks("b", true, 2.3));                  // too slow (0.6 s)
            Assert.True(c.Picks("b", true, 2.7));
            Assert.False(c.Picks("a", true, 5.0));
            Assert.True(c.Picks("a", false, 5.1));                  // an unblocked click resets the gate
            Assert.False(c.Picks("a", true, 5.2));
            Assert.False(c.Picks(null, true, 6.0));
            Assert.False(c.Picks(null, true, 6.1));                 // no key: never a double-click
        }

        // ------------------------------------------------------------------ internal stores window ("+")

        /// Three bay positions: B1 takes a bomb, B2 a missile, B3 a bomb; a bomb on B1 passes through a missile on B2 (count-entry clears).
        const string BayJ = """
        {"format":2,"revision":10,"aircraft":"x_bay","max_takeoff_weight_kg":20000,"mass":{"empty_kg":10000,"max_fuel_kg":2000},
         "stations":[
          {"id":"W1S1","order":1,"name":"Bay 1","kind":"bay","side":"C","pos_m":[0,0,1],"members":[{"system":1,"station":1}],"options":[{"id":"empty","system":0,"station":0,"value":"","variants":[]}],
           "families":[{"family":"b","name":"B","type":"bomb","stepper":false,"default":"x_bomb","versions":["x_bomb"],"options":[],"cap":1,"counts":[
            {"count":1,"offered":true,"system":1,"station":1,"mount":"group","group":"","in_memory":false,"ready":[],"clears":[{"station":"W1S2","option":"","family":"m","count":1}]}]}]},
          {"id":"W1S2","order":2,"name":"Bay 2","kind":"bay","side":"C","pos_m":[0,0,0],"members":[{"system":1,"station":2}],"options":[{"id":"empty","system":0,"station":0,"value":"","variants":[]}],
           "families":[{"family":"m","name":"M","type":"missile","stepper":false,"default":"x_msl","versions":["x_msl"],"options":[],"cap":1,"counts":[
            {"count":1,"offered":true,"system":1,"station":2,"mount":"group","group":"","in_memory":false,"ready":[],"clears":[]}]}]},
          {"id":"W1S3","order":3,"name":"Bay 3","kind":"bay","side":"C","pos_m":[0,0,-1],"members":[{"system":1,"station":3}],"options":[{"id":"empty","system":0,"station":0,"value":"","variants":[]}],
           "families":[{"family":"b","name":"B","type":"bomb","stepper":false,"default":"x_bomb","versions":["x_bomb"],"options":[],"cap":1,"counts":[
            {"count":1,"offered":true,"system":1,"station":3,"mount":"group","group":"","in_memory":false,"ready":[],"clears":[]}]}]}],
         "presets":[]}
        """;

        [Fact] public void Bay_plus_that_would_clear_a_position_is_crossed_out_and_adds_on_a_double_click()
        {
            var e = new Editor(Sheet.Parse(BayJ)) { Year = 2000, EnforceNations = false };
            Assert.Equal(3, e.Layout.Bay.Count);
            Assert.True(e.BayHasClashes);
            Assert.True(e.BayAdd("m", "x_msl").Ok);                                    // B2
            Assert.Empty(Blockers(e, x => x.BayAdd("b", "x_bomb")));                   // the first bomb fits on B3 without a clash
            Assert.True(e.BayAdd("b", "x_bomb").Ok);
            Assert.True(e.Resolved(e.Sheet.Find("W1S3")).Carries);
            Assert.False(e.Resolved(e.Sheet.Find("W1S1")).Carries);
            // a second bomb only fits on B1, through the missile on B2: the "+" is crossed out, blocked by B2
            var by = Blockers(e, x => x.BayAdd("b", "x_bomb"));
            Assert.Equal(new[] { "W1S2" }, by);
            Assert.Equal(by, e.BayAddDry("b", "x_bomb").Clears);
            Assert.Equal(new[] { "B2 (MSL)" }, e.BlockerNames(by));
            var clicks = new PickClicks();
            Assert.False(clicks.Picks("bayadd|b|x_bomb", true, 3.0));                // single click: nothing changes
            Assert.True(e.Resolved(e.Sheet.Find("W1S2")).Carries);
            Assert.True(clicks.Picks("bayadd|b|x_bomb", true, 3.2));                 // double-click: BayAdd clears B2, loads B1
            var res = e.BayAdd("b", "x_bomb");
            Assert.True(res.Ok, res.Message);
            Assert.Equal(new[] { "W1S2" }, res.Cleared);
            Assert.True(e.Resolved(e.Sheet.Find("W1S1")).Carries);
            Assert.False(e.Resolved(e.Sheet.Find("W1S2")).Carries);
            // now the missile is blocked by the bomb on B1 (the same relation the other way round)
            Assert.Equal(new[] { "W1S1" }, Blockers(e, x => x.BayAdd("m", "x_msl")));
        }

        // ------------------------------------------------------------------ generated sheets (ALM2_STATIONS)

        static IEnumerable<Sheet> Sheets()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) yield break;
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.Usable && s.Revision >= 10) yield return s;
            }
        }

        /// Every store-page pick from each sheet's first stock loadout (Mirror on): the blockers are the side clears without the
        /// picked squares' own stations, a double-click (the click itself) clears every blocker, and an unblocked click clears none
        /// outside the squares it aims at.
        [Fact] public void Generated_blockers_are_what_the_double_click_clears()
        {
            int n = 0, blocked = 0; var bad = new List<string>();
            foreach (var s in Sheets())
            {
                var p = s.Presets.FirstOrDefault(x => x.Picks.Count > 0);
                if (p == null) continue;
                foreach (var st in s.RowStations)
                    foreach (var f in st.Families)
                    {
                        var e = new Editor(s) { EnforceNations = false, Mirror = true };
                        e.LoadPreset(p);
                        string v = Picking.DefaultVersion(s, f, e.Year);
                        Func<Editor, PickResult> click = x => x.PickStore(st.Id, f.Family, v);
                        var before = new Dictionary<string, string>(e.Picks);
                        var by = e.PickBlockers(click);
                        var side = e.SideClears(click);
                        var res = click(e);
                        var own = new HashSet<string>(res.Targets.SelectMany(t => s.Layout.MergeSet(t)));
                        var lost = before.Where(kv => kv.Value != "empty" && e.Picks[kv.Key] != kv.Value && !own.Contains(kv.Key) && !(res.Turned.Contains(kv.Key) && e.Picks[kv.Key] != "empty")).Select(kv => kv.Key).OrderBy(x => x, StringComparer.Ordinal).ToList();
                        n++; if (by.Count > 0) blocked++;
                        if (!by.All(side.Contains) || !by.OrderBy(x => x, StringComparer.Ordinal).SequenceEqual(lost))
                            bad.Add(s.Aircraft + " " + st.Short + " " + f.Family + "/" + v + ": blockers [" + string.Join(",", by) + "] lost [" + string.Join(",", lost) + "]");
                    }
            }
            _out.WriteLine(n + " store-page picks, " + blocked + " crossed out, " + bad.Count + " mismatches");
            Assert.True(bad.Count == 0, string.Join("; ", bad.Take(10)));
        }

        /// The cost of the cross-outs of a close-up: the types page computes every available version of the station (its group's
        /// members too) - the worst station of every sheet, from its first stock loadout, Mirror on.
        [Fact] public void Generated_close_up_cross_outs_stay_cheap()
        {
            double worst = 0; string where = ""; int stations = 0;
            foreach (var s in Sheets())
            {
                var p = s.Presets.FirstOrDefault(x => x.Picks.Count > 0);
                var e = new Editor(s) { EnforceNations = false, Mirror = true };
                if (p != null) e.LoadPreset(p);
                foreach (var st in s.RowStations)
                {
                    var items = s.Layout.MergeSet(st.Id).Select(s.Find).Where(x => x != null).SelectMany(m => CloseUp.Items(e, m, _ => GameName.Parse(null))).Where(i => i.Available).ToList();
                    var sw = System.Diagnostics.Stopwatch.StartNew();
                    foreach (var i in items) e.PickBlockers(x => x.PickStore(i.St.Id, i.Fam.Family, i.Store));
                    double ms = sw.Elapsed.TotalMilliseconds;
                    stations++;
                    if (ms > worst) { worst = ms; where = s.Aircraft + " " + st.Short + " (" + items.Count + " versions)"; }
                }
            }
            _out.WriteLine(stations + " close-ups; slowest cross-out pass " + worst.ToString("0.0") + " ms: " + where);
            Assert.True(worst < 400, "slowest cross-out pass " + worst + " ms: " + where);
        }

        [Fact] public void Generated_f14_sparrow_over_a_phoenix_on_the_merged_square_is_not_blocked()
        {
            var s = Sheets().FirstOrDefault(x => x.Aircraft == "usn_f-14b");
            if (s == null || !s.Layout.Row.Exists(r => r.Merged.Count > 1)) return;
            Station By(string sh) => s.Stations.First(x => x.Short == sh);
            foreach (bool mirror in new[] { false, true })
            {
                var e = new Editor(s) { Year = 1990, EnforceNations = false, Mirror = mirror };
                e.Clear();
                var items = s.Layout.MergeSet(By("L2").Id).Select(s.Find).SelectMany(m => CloseUp.Items(e, m, _ => GameName.Parse(null))).ToList();
                var sparrow = items.First(i => i.Fam.Family == "aim-7");
                var phoenix = items.First(i => i.Fam.Family == "aim-54");
                Assert.True(e.PickStore(phoenix.St.Id, phoenix.Fam.Family, phoenix.Store).Ok);
                Assert.Contains(By("L2").Id, e.SideClears(x => x.PickStore(sparrow.St.Id, sparrow.Fam.Family, sparrow.Store)));
                Assert.Empty(e.PickBlockers(x => x.PickStore(sparrow.St.Id, sparrow.Fam.Family, sparrow.Store)));
            }
        }
    }

    /// The fuel buttons - "V" (the most fuel within the vertical takeoff limit; VTOL types, a deck with a vertical spot)
    /// and ">" (the most fuel the takeoff limit in force allows) - and the fuel warnings (below 80% a note, 60% yellow, 40% red).
    public class FuelButtonTests
    {
        // the fighter weighs 10,000 kg empty + 5,500 kg fuel at 100% (5,000 internal + 500 of the base loadout's extras): 10,000 + 55 x %
        static Editor Jet(double sto = 16000, double vto = 15000) => Fx.Ed(Fx.Jumpjet(sto, "medium", vto, "medium"));

        [Fact] public void V_fills_to_the_vertical_take_off_limit_on_a_deck_with_a_vertical_spot()
        {
            var e = Jet(); e.Launch = LaunchMode.Rolling; e.DeckVerticalSpots = 3; e.FuelPct = 40;
            Assert.Null(e.VtolFuelReason);
            var r = e.FuelForVtol();
            Assert.True(r.Ok);
            Assert.Equal(90, e.FuelPct);                                             // 14,950 kg; 91% would be 15,005
            Assert.Equal(90, r.Pct);
            Assert.Equal(FuelLevel.None, r.Level);
            Assert.Equal("Fuel 90%: the most for a vertical takeoff (limit 15,000 kg).", r.Message);
            Assert.True(e.LaunchesVertically);                                       // the box in auto checks: the weight fits
            Assert.Empty(e.Blockers());
            // a box the player unchecked goes back to auto
            var off = Jet(); off.Launch = LaunchMode.Rolling; off.DeckVerticalSpots = 2; off.FuelPct = 50; off.ToggleVtol();
            Assert.Equal(VtolMode.Off, off.VtolMode);
            var r2 = off.FuelForVtol();
            Assert.True(r2.Ok); Assert.Equal(VtolMode.Auto, off.VtolMode); Assert.True(off.LaunchesVertically);
            Assert.Contains("VTOL launch follows the weight again", r2.Message);
            // a deck that launches the aircraft vertically (no rolling point) works without a counted spot
            var vdeck = Jet(); vdeck.Launch = LaunchMode.Vertical; vdeck.DeckVerticalSpots = 0;
            Assert.Null(vdeck.VtolFuelReason);
            Assert.True(vdeck.FuelForVtol().Ok); Assert.Equal(90, vdeck.FuelPct);
            // heavier stores, less fuel: TER on Left 1 + Right 1 (750 kg each) - 10,000 + 1,500 + 55 x % <= 15,000: 63%
            var heavy = Jet(); heavy.DeckVerticalSpots = 1;
            Assert.True(heavy.Pick("W1S2", "1.2:bomb|TER").Ok);
            var r3 = heavy.FuelForVtol();
            Assert.Equal(63, heavy.FuelPct); Assert.Equal(FuelLevel.Note, r3.Level);
            Assert.Equal("Fuel 63%: the most for a vertical takeoff (limit 15,000 kg) — reduced range.", r3.Message);
        }

        [Fact] public void V_is_inactive_on_a_rolling_deck_and_for_other_aircraft()
        {
            var e = Jet(); e.Launch = LaunchMode.Rolling; e.DeckVerticalSpots = 0; e.FuelPct = 70;
            Assert.Equal("No vertical spot on this deck: the aircraft rolls whatever its fuel.", e.VtolFuelReason);
            var r = e.FuelForVtol();
            Assert.False(r.Ok); Assert.Equal(70, e.FuelPct); Assert.Equal(e.VtolFuelReason, r.Message);
            var noFigure = Jet(15000, 0);
            Assert.Equal("No vertical takeoff limit is known for this aircraft.", noFigure.VtolFuelReason);
            var fighter = Fx.Ed(Fx.Fighter());
            Assert.False(fighter.VtolType);
            Assert.Equal("Not a VTOL aircraft.", fighter.VtolFuelReason);
            Assert.False(fighter.FuelForVtol().Ok); Assert.Equal(100, fighter.FuelPct);
        }

        [Fact] public void V_too_heavy_even_at_the_least_fuel_leaves_the_fuel()
        {
            var e = Jet(16000, 10200); e.DeckVerticalSpots = 2;                      // 10,275 kg at 5%
            var r = e.FuelForVtol();
            Assert.False(r.Ok); Assert.Equal(100, e.FuelPct); Assert.Equal(FuelLevel.Red, r.Level);
            Assert.Equal("Too heavy for a vertical takeoff even at 5% fuel (75 kg over the vertical takeoff limit of 10,200 kg): fuel left at 100%, remove stores to take off vertically.", r.Message);
        }

        [Fact] public void Max_fills_to_the_limit_in_force()
        {
            // not a VTOL type: max takeoff weight
            var f = Fx.Ed(Fx.Fighter(14000)); f.FuelPct = 30;
            var r = f.FuelToMax();
            Assert.True(r.Ok); Assert.Equal(72, f.FuelPct);                          // 13,960 kg
            Assert.Equal(FuelLevel.Note, r.Level);
            Assert.Equal("Fuel 72%: the most the max takeoff weight (14,000 kg) allows — reduced range.", r.Message);
            var light = Fx.Ed(Fx.Fighter(20000)); light.FuelPct = 30;
            Assert.Equal("Fuel 100%: within the max takeoff weight (20,000 kg).", light.FuelToMax().Message);
            Assert.Equal(100, light.FuelPct);
            // VTOL on a rolling deck with a spot, box in auto: 100% is too heavy to go vertically, so it rolls under the short limit
            var j = Jet(); j.Launch = LaunchMode.Rolling; j.DeckVerticalSpots = 2; j.FuelPct = 50;
            Assert.True(j.FuelToMax().Ok); Assert.Equal(100, j.FuelPct); Assert.False(j.LaunchesVertically);
            var j2 = Jet(15000, 14000); j2.Launch = LaunchMode.Rolling; j2.DeckVerticalSpots = 2;
            var r2 = j2.FuelToMax();
            Assert.Equal(90, j2.FuelPct);                                            // 14,950 under the short takeoff limit 15,000
            Assert.Equal("Fuel 90%: the most the short takeoff limit (15,000 kg) allows.", r2.Message);
            Assert.Empty(j2.Blockers());
            // a deck that launches it vertically: the vertical takeoff limit is the one in force
            var v = Jet(); v.Launch = LaunchMode.Vertical; v.DeckVerticalSpots = 1;
            var r3 = v.FuelToMax();
            Assert.Equal(90, v.FuelPct);
            Assert.Equal("Fuel 90%: the most the vertical takeoff limit (15,000 kg) allows.", r3.Message);
            Assert.Empty(v.Blockers());
        }

        [Fact] public void Max_with_stores_alone_over_the_limit_gives_the_least_fuel_and_a_red_warning()
        {
            var e = Fx.Ed(Fx.Fighter(11500)); e.Mirror = true;
            Assert.True(e.Pick("W1S2", "1.2:bomb|TER").Ok);                          // + Right 1: 1,500 kg of bombs
            var r = e.FuelToMax();
            Assert.True(r.Ok); Assert.Equal(Editor.MinFuelPct, e.FuelPct); Assert.Equal(FuelLevel.Red, r.Level);
            Assert.Equal("The stores alone exceed the max takeoff weight (11,500 kg): fuel set to the minimum 5%, still 275 kg over, remove stores.", r.Message);
            Assert.Contains(e.Blockers(), b => b.StartsWith("Over max takeoff weight"));
            // without an empty mass there is nothing to fit
            var p = Fx.Ed(Fx.Patrol()); p.FuelPct = 40;
            Assert.True(p.FuelToMax().Ok); Assert.Equal(100, p.FuelPct);
        }

        [Fact] public void Fuel_warnings_by_level()
        {
            Assert.Equal(FuelLevel.None, Editor.LevelOf(100));
            Assert.Equal(FuelLevel.None, Editor.LevelOf(80));
            Assert.Equal(FuelLevel.Note, Editor.LevelOf(79));
            Assert.Equal(FuelLevel.Note, Editor.LevelOf(60));
            Assert.Equal(FuelLevel.Yellow, Editor.LevelOf(59));
            Assert.Equal(FuelLevel.Yellow, Editor.LevelOf(40));
            Assert.Equal(FuelLevel.Red, Editor.LevelOf(39));
            Assert.Equal(FuelLevel.Red, Editor.LevelOf(Editor.MinFuelPct));
            Assert.Equal("", Editor.FuelWarningText(85));
            Assert.Equal("Fuel 75% — reduced range", Editor.FuelWarningText(75));
            Assert.Equal("Fuel 55% — reduced range", Editor.FuelWarningText(55));
            Assert.Equal("Fuel 35% — low fuel, short range", Editor.FuelWarningText(35));
            var e = Fx.Ed(Fx.Fighter()); e.FuelPct = 55;
            Assert.Equal((FuelLevel.Yellow, "Fuel 55% — reduced range"), e.FuelWarning);
            Assert.Empty(e.Blockers());                                              // a warning never blocks
        }
    }
}
