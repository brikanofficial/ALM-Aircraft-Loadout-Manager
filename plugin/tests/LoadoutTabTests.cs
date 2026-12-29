using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.CompilerServices;
using System.Text.RegularExpressions;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// The Loadout tab. The header row: no "Replace" box (a crossed-out choice always needs the double-click), no mission year
    /// label (the year drives the editor all the same), the tab's own aircraft count "[-] n / max [+]" (Core/OrderCount) that
    /// Ready and Launch order, and three pickers that share the free width (Core/HeaderRow). The footer: the fuel bar, whose
    /// caption gets shorter when the bar is too narrow for it (Core/FuelCaptionFit), the weight in a line under it, and the VTOL
    /// launch box with its "auto" button between the fuel bar and Ready. The lists: bay slots count what a store fills, the
    /// sonobuoys start full, a new pick starts at the highest valid count, Mirror clears and blocks symmetrically, one weapon from
    /// two families is one entry, every fuel tank reads "Fuel tank", other nations' stores are listed only when switched on. The
    /// plugin's own sources are read as text where the game is needed to run them. Fixture tests always run; the installed-sheet
    /// tests run with ALM2_STATIONS and return without it.
    public class LoadoutTabTests
    {
        readonly ITestOutputHelper _o;
        public LoadoutTabTests(ITestOutputHelper o) { _o = o; }

        static string J(string s) => s.Replace('\'', '"');
        const string Empty = "{'id':'empty','system':0,'station':0,'value':'','variants':[]}";

        static string Opt(string id, int sys, int stn, string value, int count, string family, int fcount, double mass, string nations = "") =>
            "{'id':'" + id + "','system':" + sys + ",'station':" + stn + ",'value':'" + value + "','group':'" + (value.Contains("|") ? value.Split('|')[1] : "") + "','count':" + count +
            ",'kind':'weapon','family':'" + family + "','family_count':" + fcount + ",'rack':'','nations':[" + nations + "],'variants':[{'from':0,'store':'" + value.Split('|')[0] +
            "','mass_kg':" + mass.ToString(System.Globalization.CultureInfo.InvariantCulture) + "}]}";

        static string Ent(int count, int sys, int stn, string carriage, string extra = "") =>
            "{'count':" + count + ",'offered':true,'system':" + sys + ",'station':" + stn + ",'carriage':'" + carriage + "','rack':'','mount':'group','group':'','in_memory':false,'unit_positions':[]" + extra + "}";

        static string Fam(string fam, string type, string versions, string options, string counts) =>
            "{'family':'" + fam + "','name':'" + fam.ToUpperInvariant() + "','type':'" + type + "','stepper':true,'default':'" + versions.Split(',')[0].Trim('\'') + "','cap':6,'versions':[" + versions +
            "],'options':[" + options + "],'counts':[" + counts + "]}";

        // ------------------------------------------------------------------ fixture: an S-2E-like tracker (two bay positions, buoy pool)

        static string BayStation(string id, int stn, string shortName) =>
            "{'id':'" + id + "','order':" + stn + ",'name':'Bay " + stn + "','short':'" + shortName + "','kind':'bay','side':'C','pair':'','members':[{'system':1,'station':" + stn + "}],'options':[" + Empty + "," +
            Opt("1." + stn + ":mk44", 1, stn, "usn_mk-44", 1, "mk-44", 1, 230) + "," + Opt("1." + stn + ":mk81", 1, stn, "usn_mk-81|MK54", 2, "mk-81", 2, 220) + "," +
            Opt("1." + stn + ":a244", 1, stn, "ara_a244", 1, "a-244", 1, 220, "'Argentina'") + "],'families':[" +
            Fam("mk-44", "torpedo", "'usn_mk-44'", "'1." + stn + ":mk44'", Ent(1, 1, stn, "bay", ",'option':'1." + stn + ":mk44','ready':[{'store':'usn_mk-44','value':'usn_mk-44'}]")) + "," +
            Fam("mk-81", "bomb", "'usn_mk-81'", "'1." + stn + ":mk81'", Ent(1, 1, stn, "bay") + "," + Ent(2, 1, stn, "bay", ",'option':'1." + stn + ":mk81','ready':[{'store':'usn_mk-81','value':'usn_mk-81|MK54'}]")) + "," +
            Fam("a-244", "torpedo", "'ara_a244'", "'1." + stn + ":a244'", Ent(1, 1, stn, "bay", ",'option':'1." + stn + ":a244','ready':[{'store':'ara_a244','value':'ara_a244'}]")) + "]}";

        static string BuoyStation(string id, int stn, string opt, string value, int count) =>
            "{'id':'" + id + "','order':" + (10 + stn) + ",'name':'Buoys " + stn + "','kind':'buoy','side':'C','pair':'','capacity':" + count + ",'members':[{'system':2,'station':" + stn + "}],'options':[" + Empty + "," +
            Opt(opt, 2, stn, value, count, "", 0, 10 * count) + "]}";

        static string Accepts => "[{'family':'mk-44','counts':[1]},{'family':'mk-81','counts':[1,2]},{'family':'a-244','counts':[1]}]";

        internal static Sheet Tracker() => Sheet.Parse(J(
            "{'format':2,'revision':11,'aircraft':'test_tracker','unit_type':'Aircraft','max_takeoff_weight_kg':11135,'max_takeoff_weight_confidence':'high','mass':{'empty_kg':8000,'max_fuel_kg':2000}," +
            "'stations':[" + BayStation("W1S1", 1, "B1") + "," + BayStation("W1S2", 2, "B2") + "," + BuoyStation("W2S7", 7, "2.7:b1|Sono", "usn_ssq-41|Sono", 4) + "," +
            BuoyStation("W2S8", 8, "2.8:b2|SonoA", "usn_ssq-47|SonoA", 2) + "]," +
            "'families':[{'id':'mk-44','type':'torpedo','category':'Torpedo','versions':[{'store':'usn_mk-44','label':'MK44_AIR','unit_mass_kg':230}]}," +
            "{'id':'mk-81','type':'bomb','category':'Bomb','versions':[{'store':'usn_mk-81','label':'MK-81','unit_mass_kg':110}]}," +
            "{'id':'a-244','type':'torpedo','category':'Torpedo','versions':[{'store':'ara_a244','label':'A.244/S','unit_mass_kg':220}]}]," +
            "'buoys':{'capacity':8,'stations':[{'id':'W2S7','system':2,'station':7,'position':[0,0,0],'rotation':[0,0,0]},{'id':'W2S8','system':2,'station':8,'position':[0,0,0],'rotation':[0,0,0]}]," +
            "'types':[{'store':'usn_ssq-41','from':0,'unit_mass_kg':10,'store_year':1965,'role':'passive'},{'store':'usn_ssq-47','from':0,'unit_mass_kg':15,'store_year':1968,'role':'active'}]," +
            "'pool':[" + string.Join(",", Enumerable.Range(1, 8).Select(i => "{'slot':" + i + ",'system':2,'station':" + (i <= 6 ? 7 : 8) + ",'group':'" + (i <= 6 ? "Sono" : "SonoA") + "','unit_position':[0,0,0],'unit_rotation':[0,0,0]}")) + "]}," +
            "'layout':{'row':[{'kind':'bay','short':'Bay'},{'kind':'buoys','short':'Buoys'}],'bay_label':'Bomb bay','bay':{'positions':[" +
            "{'station':'W1S1','short':'B1','kind':'bay','accepts':" + Accepts + ",'map_row':0,'map_col':0,'column':''}," +
            "{'station':'W1S2','short':'B2','kind':'bay','accepts':" + Accepts + ",'map_row':0,'map_col':1,'column':''}],'columns':[],'presets':[]}," +
            "'buoys':{'stations':['W2S7','W2S8'],'presets':[{'name':'ASW','loadouts':['ASW'],'picks':[{'station':'W2S7','option':'2.7:b1|Sono'},{'station':'W2S8','option':'2.8:b2|SonoA'}]}]}}," +
            "'conflicts':[],'parts':[],'presets':[" +
            "{'name':'ASW','nation':'','date':0,'picks':[{'station':'W1S1','option':'1.1:mk44'},{'station':'W1S2','option':'1.2:mk44'},{'station':'W2S7','option':'2.7:b1|Sono'},{'station':'W2S8','option':'2.8:b2|SonoA'}],'hide':[],'sensors_to_remove':'','extras':[],'other_systems':[]}," +
            "{'name':'CAS','nation':'','date':0,'picks':[{'station':'W1S1','option':'1.1:mk81'},{'station':'W1S2','option':'1.2:mk81'}],'hide':[],'sensors_to_remove':'','extras':[],'other_systems':[]}," +
            "{'name':'Empty','nation':'','date':0,'picks':[],'hide':[],'sensors_to_remove':'','extras':[],'other_systems':[]}]}"));

        static Editor Ed(Sheet s, string nation = "US", int year = 1985) => new Editor(s) { Year = year, Nation = nation, EnforceNations = true };

        [Fact] public void Bay_slots_count_what_a_store_fills_not_stores()
        {
            var s = Tracker(); var e = Ed(s);
            Assert.True(s.Layout.HasBay);
            var b1 = s.Layout.FindBay("W1S1");
            Assert.Equal(2, b1.MaxUnits);
            Assert.Equal(2, Editor.SlotsOf(b1, "mk-44", 1));         // one MK 44 fills a position that takes two Mk-81
            Assert.Equal(1, Editor.SlotsOf(b1, "mk-81", 1));
            Assert.Equal(2, Editor.SlotsOf(b1, "mk-81", 2));
            e.Picks["W1S1"] = Picking.Code("mk-44", "usn_mk-44", 1);
            e.Picks["W1S2"] = Picking.Code("mk-81", "usn_mk-81", 2);
            Assert.Equal(3, e.BayUnits());                               // stores
            Assert.Equal(4, e.BaySlotsUsed);                           // slots, not stores: 3 stores fill all 4
            Assert.Equal(4, e.BayCapacity);
            Assert.Equal(0, e.BayFitsMore(e.BayLines(), 1));           // and indeed nothing more fits
            e.Picks["W1S2"] = Picking.Code("mk-81", "usn_mk-81", 1);
            Assert.Equal(3, e.BaySlotsUsed);
            Assert.Equal(1, e.BayFitsMore(e.BayLines(), 1));           // one Mk-81 more: the last free slot
        }

        [Fact] public void A_stock_loadout_without_sonobuoys_starts_with_the_pool_full()
        {
            var s = Tracker(); var e = Ed(s);
            e.LoadPreset(s.FindPreset("ASW"));
            Assert.Equal(6, e.BuoysUsed);                              // a preset's own buoys stay as stock has them
            e.LoadPreset(s.FindPreset("CAS"));
            Assert.Equal(8, e.BuoysUsed);                              // none in the preset: full, the stock mix topped up
            Assert.Equal(new[] { ("usn_ssq-41", 6), ("usn_ssq-47", 2) }, e.Buoys.Select(b => (b.Store, b.Count)));
            e.LoadPreset(s.FindPreset("Empty"));
            Assert.Equal(0, e.BuoysUsed);                              // the stock "Empty" stays empty
            var fresh = Ed(s);
            Assert.True(fresh.FillBuoys());                            // a new loadout without a stock start
            Assert.Equal(8, fresh.BuoysUsed);
            Assert.False(fresh.FillBuoys());                           // never on top of loaded buoys
            Assert.Equal(8, fresh.BuoysUsed);
        }

        [Fact] public void Other_nations_stores_are_not_listed_unless_switched_on()
        {
            var s = Tracker();
            var us = Ed(s, "US");
            Assert.DoesNotContain(us.BayFamilies(), f => f.Family == "a-244");
            Assert.Contains(us.BayFamilies(), f => f.Family == "mk-44");
            Assert.DoesNotContain(CloseUp.Items(us, s.Find("W1S1"), null), i => i.Fam.Family == "a-244");
            var ar = Ed(s, "Argentina");
            Assert.Contains(ar.BayFamilies(), f => f.Family == "a-244");
            Assert.Contains(CloseUp.Items(ar, s.Find("W1S1"), null), i => i.Fam.Family == "a-244" && i.Available);
            var old = Ed(s, "US"); old.ShowOtherNations = true;        // config ShowOtherNationWeapons=true: listed, grayed
            var item = CloseUp.Items(old, s.Find("W1S1"), null).Single(i => i.Fam.Family == "a-244");
            Assert.Equal("Argentina only", item.Why);
            var free = Ed(s, "US"); free.EnforceNations = false;       // no nation check at all: nothing to hide
            Assert.Contains(free.BayFamilies(), f => f.Family == "a-244");
        }

        // ------------------------------------------------------------------ fixture: a stock family and its clearance-dated alias

        static Sheet Harrier() => Sheet.Parse(J(
            "{'format':2,'revision':11,'aircraft':'test_harrier','unit_type':'Aircraft','max_takeoff_weight_kg':0,'mass':{'empty_kg':0,'max_fuel_kg':0}," +
            "'stations':[{'id':'W1S5','order':1,'name':'Left 2','short':'L2','kind':'pylon','side':'L','pair':'','members':[{'system':1,'station':5}],'options':[" + Empty + "],'families':[" +
            Fam("mk-82", "bomb", "'usn_mk-82','usn_mk-82_snakeye'", "", Ent(1, 1, 5, "pylon") + "," + Ent(2, 1, 5, "TER") + "," + Ent(3, 1, 5, "TER")) + "," +
            Fam("mk-82~1993", "bomb", "'usn_mk-82','usn_mk-82_snakeye'", "", string.Join(",", Enumerable.Range(1, 6).Select(n => Ent(n, 1, 5, n == 1 ? "pylon" : n <= 3 ? "TER" : "MER")))) + "]}]," +
            "'families':[{'id':'mk-82','type':'bomb','versions':[{'store':'usn_mk-82','label':'MK-82','year':1960,'unit_mass_kg':241},{'store':'usn_mk-82_snakeye','label':'MK-82 SNAKEYE','year':1960,'unit_mass_kg':230}]}," +
            "{'id':'mk-82~1993','type':'bomb','versions':[{'store':'usn_mk-82','label':'MK-82','year':1993,'unit_mass_kg':241},{'store':'usn_mk-82_snakeye','label':'MK-82 SNAKEYE','year':1993,'unit_mass_kg':230}]}]," +
            "'conflicts':[],'parts':[],'presets':[]}"));

        [Fact] public void The_same_weapon_from_two_families_is_one_entry_with_each_count_from_its_own_year()
        {
            var s = Harrier(); var st = s.Find("W1S5"); var e = Ed(s);
            var items = CloseUp.ItemsFor(e, new[] { st }, null);
            Assert.Equal(2, items.Count);                                                   // MK 82 and Snakeye once each, not once per family
            Assert.All(items, i => Assert.Equal(2, i.Sources.Count));
            Assert.All(items, i => Assert.Equal("mk-82", i.Fam.Family));                    // the one available in 1985
            Assert.All(items, i => Assert.True(i.Available));
            var page = CloseUp.StorePage(items, "Bomb");
            Assert.Equal(page.SelectMany(r => r.Buttons).Count(), page.SelectMany(r => r.Buttons).Select(b => b.Store()).Distinct(StringComparer.OrdinalIgnoreCase).Count());
            var opts = e.CountOptions(st, st.FindFamily("mk-82"), "usn_mk-82");
            Assert.Equal(new[] { 1, 2, 3, 4, 5, 6 }, opts.Select(o => o.Count));
            Assert.All(opts.Where(o => o.Count <= 3), o => { Assert.Null(o.Why); Assert.Equal("mk-82", o.Fam.Family); });
            Assert.All(opts.Where(o => o.Count >= 4), o => { Assert.Equal("from 1993", o.Why); Assert.Equal("mk-82~1993", o.Fam.Family); });
            Assert.Equal("×1-3 · ×4-6 from 1993", CloseUp.CountNote(e, items[0]));
            // the highest count allowed in 1985, then the stepper's "+" names the year
            Assert.True(e.PickStore(st.Id, "mk-82", "usn_mk-82").Ok);
            Assert.Equal(3, e.Resolved(st).Count);
            var sp = CloseUp.Stepper(e, st);
            Assert.False(sp.Plus.Enabled); Assert.Equal(4, sp.Plus.To); Assert.Equal("from 1993", sp.Plus.Why);
            var up = e.StepCount(st.Id, 1);
            Assert.False(up.Ok); Assert.Contains("from 1993", up.Message);
            // 1995: the alias carries x4-6, the merged entry starts at x6
            var late = Ed(s, "US", 1995);
            Assert.True(late.PickStore(st.Id, "mk-82", "usn_mk-82").Ok);
            Assert.Equal(Picking.Code("mk-82~1993", "usn_mk-82", 6), late.Pick(st));
            Assert.True(late.SetCount(st.Id, 2).Ok);
            Assert.Equal(Picking.Code("mk-82", "usn_mk-82", 2), late.Pick(st));                // x2 back on the stock family
        }

        // ------------------------------------------------------------------ fixture: F/A-18D-like Sparrow / inner pylon pairs

        static string HornetStation(string id, string shortName, string name, string side, string pair, int stn, bool pylon) =>
            "{'id':'" + id + "','order':" + stn + ",'name':'" + name + "','short':'" + shortName + "','kind':'pylon','side':'" + side + "','pair':'" + pair + "','members':[{'system':1,'station':" + stn + "}],'options':[" + Empty + "," +
            (pylon ? Opt("1." + stn + ":usn_mk-82|BRU-55", 1, stn, "usn_mk-82|BRU-55", 2, "mk-82", 2, 482) + "],'families':[" +
                     Fam("mk-82", "bomb", "'usn_mk-82'", "'1." + stn + ":usn_mk-82|BRU-55'", Ent(1, 1, stn, "pylon", ",'ready':[{'store':'usn_mk-82','value':'usn_mk-82'}]") + "," +
                         Ent(2, 1, stn, "rack", ",'option':'1." + stn + ":usn_mk-82|BRU-55','stock_options':['1." + stn + ":usn_mk-82|BRU-55'],'ready':[{'store':'usn_mk-82','value':'usn_mk-82|BRU-55'}]")) + "]}"
                   : Opt("1." + stn + ":usn_aim-7m|AIM-7", 1, stn, "usn_aim-7m|AIM-7", 1, "aim-7", 1, 231) + "],'families':[]}");

        static Sheet Hornet() => Sheet.Parse(J(
            "{'format':2,'revision':11,'aircraft':'test_hornet','unit_type':'Aircraft','max_takeoff_weight_kg':0,'mass':{'empty_kg':0,'max_fuel_kg':0},'stations':[" +
            HornetStation("W1S15", "L2", "Left 2", "L", "W1S16", 15, true) + "," + HornetStation("W1S7", "L1", "Left 1", "L", "W1S8", 7, false) + "," +
            HornetStation("W1S8", "R1", "Right 1", "R", "W1S7", 8, false) + "," + HornetStation("W1S16", "R2", "Right 2", "R", "W1S15", 16, true) + "]," +
            "'families':[{'id':'mk-82','type':'bomb','versions':[{'store':'usn_mk-82','label':'MK-82','year':1960,'unit_mass_kg':241}]}]," +
            // as in usn_fa-18d.json: the left pair is enforced, the right one exempt (stock CAS carries R1's Sparrow beside the R2 BRU-55)
            "'conflicts':[{'a':'W1S15','a_option':'1.15:usn_mk-82|BRU-55','b':'W1S7','b_option':'1.7:usn_aim-7m|AIM-7','kind':'clearance','distance_m':0,'enforce':true}," +
            "{'a':'W1S8','a_option':'1.8:usn_aim-7m|AIM-7','b':'W1S16','b_option':'1.16:usn_mk-82|BRU-55','kind':'clearance','distance_m':0,'enforce':false}]," +
            "'parts':[],'presets':[]}"));

        static Editor Sparrows(Sheet s, bool mirror)
        {
            var e = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = mirror };
            e.Picks["W1S7"] = "1.7:usn_aim-7m|AIM-7"; e.Picks["W1S8"] = "1.8:usn_aim-7m|AIM-7";
            return e;
        }

        [Fact] public void Mirror_blocks_and_clears_both_sides_and_names_the_own_side_first()
        {
            var s = Hornet();
            var e = Sparrows(s, true);
            e.Picks["W1S15"] = Picking.Code("mk-82", "usn_mk-82", 1); e.Picks["W1S16"] = Picking.Code("mk-82", "usn_mk-82", 1);
            var by = e.PickBlockers(x => x.StepCount("W1S16", 1));
            Assert.Equal(new[] { "W1S8", "W1S7" }, by);                                      // R2: Right 1 first, then Left 1
            Assert.Equal("Right 1 (AIM-7M)", e.BlockerNames(by, r => "AIM-7M")[0]);
            Assert.Equal(new[] { "W1S7", "W1S8" }, e.PickBlockers(x => x.StepCount("W1S15", 1)));   // L2: Left 1 first
            var res = e.StepCount("W1S16", 1);
            Assert.True(res.Ok);
            Assert.Equal("empty", e.Picks["W1S7"]); Assert.Equal("empty", e.Picks["W1S8"]);    // symmetric after the double-click
            Assert.Equal(2, e.Resolved(s.Find("W1S15")).Count); Assert.Equal(2, e.Resolved(s.Find("W1S16")).Count);
            // Mirror off: each side as the sheet has it (right exempt by stock, left enforced)
            var off = Sparrows(s, false);
            off.Picks["W1S15"] = Picking.Code("mk-82", "usn_mk-82", 1); off.Picks["W1S16"] = Picking.Code("mk-82", "usn_mk-82", 1);
            Assert.Empty(off.PickBlockers(x => x.StepCount("W1S16", 1)));
            Assert.Equal(new[] { "W1S7" }, off.PickBlockers(x => x.StepCount("W1S15", 1)));
        }

        [Fact] public void Mirror_marks_blocked_squares_on_both_sides()
        {
            var s = Hornet();
            var off = Sparrows(s, false);
            Assert.Equal(new[] { "W1S7" }, off.BlockedBy(s.Find("W1S15")));                 // the only family's stock pick (x2 BRU-55)
            Assert.Empty(off.BlockedBy(s.Find("W1S16")));
            var on = Sparrows(s, true);
            Assert.Equal(new[] { "W1S8", "W1S7" }, on.BlockedBy(s.Find("W1S16")));
            Assert.Equal(new[] { "W1S7", "W1S8" }, on.BlockedBy(s.Find("W1S15")));
        }

        [Fact] public void A_new_pick_starts_at_the_highest_count_no_neighbor_blocks()
        {
            var s = Hornet();
            var free = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = true };
            Assert.True(free.PickStore("W1S16", "mk-82", "usn_mk-82").Ok);
            Assert.Equal(2, free.Resolved(s.Find("W1S16")).Count);                           // nothing loaded beside it: x2
            Assert.Equal(2, free.Resolved(s.Find("W1S15")).Count);
            var e = Sparrows(s, true);
            Assert.Equal(1, e.DefaultCount(s.Find("W1S16"), s.Find("W1S16").FindFamily("mk-82")));
            Assert.True(e.PickStore("W1S16", "mk-82", "usn_mk-82").Ok);
            Assert.Equal(1, e.Resolved(s.Find("W1S16")).Count);                              // x2 would clear the Sparrows: x1
            Assert.Equal("1.7:usn_aim-7m|AIM-7", e.Picks["W1S7"]); Assert.Equal("1.8:usn_aim-7m|AIM-7", e.Picks["W1S8"]);
        }

        // ------------------------------------------------------------------ spelling, footer

        static string TestsDir([System.Runtime.CompilerServices.CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";

        [Fact] public void Every_fuel_tank_is_a_Fuel_tank_and_the_misspelling_is_corrected()
        {
            var s = Sheet.Parse(J("{'format':2,'revision':11,'aircraft':'t','stations':[],'families':[{'id':'usn_tank_370_f-18','type':'fueltank','versions':[{'store':'usn_tank_370_f-18','type':'fueltank'}]}],'conflicts':[],'parts':[],'presets':[]}"));
            var f = new StationFamily { Family = "usn_tank_370_f-18", Type = "fueltank" };
            // the "Fule" -> "Fuel" correction is the store's entry in ALM's names file (plugin/data/store_names_alm.ini)
            var alm = StoreNames.Load(Path.Combine(TestsDir(), "..", "data", StoreNames.FileName));
            var g = CloseUp.Named(GameName.Parse("F-18 Fule Tanks,,Fule Tank"), s, f, "usn_tank_370_f-18", alm);   // US Naval Aviation pack, language_en
            Assert.Equal("Fuel tank", g.Type);
            Assert.Equal("F-18 Fuel Tanks", g.Name);
            Assert.Equal("Fuel tank", CloseUp.Named(GameName.Parse("F/A-18E/F Fuel Tank"), s, f, "usn_tank_370_f-18", new StoreNames()).Type);
            Assert.Equal("Fuel tank", CloseUp.Named(GameName.Parse("F-16 Fuel Tanks,Fuel Tank"), s, f, "usn_tank_370_f-18", new StoreNames()).Type);
            Assert.Equal("F-18 Fule Tanks", CloseUp.Named(GameName.Parse("F-18 Fule Tanks,,Fule Tank"), s, f, "usn_tank_370_f-18", new StoreNames()).Name);   // the game's own text
        }

        [Fact] public void The_footer_shows_fuel_on_the_bar_and_the_weight_in_a_line_under_it()
        {
            var near = new Weights { TakeoffKg = 11116, LimitKg = 11135 };
            Assert.Equal(("Takeoff 11,116 / 11,135 kg max takeoff · 19 kg spare", 1), Editor.TakeoffLine(near, "max takeoff"));   // within 2%: amber
            Assert.Equal(1, Editor.TakeoffLine(new Weights { TakeoffKg = 10913, LimitKg = 11135 }, "max takeoff").Level);
            Assert.Equal(0, Editor.TakeoffLine(new Weights { TakeoffKg = 10900, LimitKg = 11135 }, "max takeoff").Level);
            Assert.Equal(("Takeoff 14,300 / 14,061 kg short takeoff · 239 kg over", 2), Editor.TakeoffLine(new Weights { TakeoffKg = 14300, LimitKg = 14061 }, "short takeoff"));
            Assert.Equal("Takeoff 9,000 kg · no takeoff limit known", Editor.TakeoffLine(new Weights { TakeoffKg = 9000 }, "max takeoff").Text);
            var w = Weights.Compute(8000, 2000, 11135, 500, 400, 345, 50);
            Assert.Equal("1,200 / 2,400 kg fuel", Editor.FuelCaption(w));
            Assert.Equal("fuel capacity not known", Editor.FuelCaption(Weights.Compute(0, 0, 0, 0, 0, 0, 100)));
        }

        // ------------------------------------------------------------------ the installed sheets (ALM2_STATIONS)

        static Sheet Installed(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir)) return null;
            string f = Path.Combine(dir, name + ".json");
            return File.Exists(f) ? Sheet.Parse(File.ReadAllText(f)) : null;
        }

        [Fact] public void Installed_S2E_an_Argentine_squadron_sees_the_A244_a_US_one_does_not()
        {
            var s = Installed("usn_s-2e");
            if (s == null) return;
            var us = Ed(s, "US"); var ar = Ed(s, "Argentina");
            Assert.Contains(ar.BayFamilies(), f => f.Family == "a-244");
            Assert.Contains(ar.BayFamilies(), f => f.Family == "rn_dc_mk11");
            Assert.DoesNotContain(us.BayFamilies(), f => f.Family == "a-244");
            Assert.DoesNotContain(us.BayFamilies(), f => f.Family == "rn_dc_mk11");
            Assert.Contains(us.BayFamilies(), f => f.Family == "mk-44");
            var old = Ed(s, "US"); old.ShowOtherNations = true;
            Assert.Contains(old.BayFamilies(), f => f.Family == "a-244");
        }

        [Fact] public void Installed_S2E_slots_and_full_sonobuoys()
        {
            var s = Installed("usn_s-2e");
            if (s == null) return;
            var e = Ed(s, "US");
            e.LoadPreset(s.FindPreset("CAS"));
            Assert.Equal(s.Buoys.Capacity, e.BuoysUsed);                                       // CAS has no buoys: the pool starts full
            Assert.Equal(32, e.BuoysUsed);
            var r = e.SetBayLines(new List<BayLine> { new BayLine { Family = "mk-44", Version = "usn_mk-44", Count = 1 }, new BayLine { Family = "mk-81", Version = "usn_mk-81", Count = 2 } });
            if (!r.Ok) r = e.SetBayLines(new List<BayLine> { new BayLine { Family = "mk-44", Version = s.Find("W1S1").FindFamily("mk-44").Versions[0], Count = 1 },
                                                              new BayLine { Family = "mk-81", Version = s.Find("W1S1").FindFamily("mk-81").Versions[0], Count = 2 } });
            Assert.True(r.Ok, r.Message);
            Assert.Equal(3, e.BayUnits());
            Assert.Equal(4, e.BaySlotsUsed);                                                    // 4 of 4 slots
            Assert.Equal(4, e.BayCapacity);
        }

        // The installed sheets: no "~year" alias repeats its plain family, the F-14's AIM-7 sits only in the Sparrow wells, stock
        // exemptions are mirrored. The fixture tests above cover the display merge.

        [Fact] public void Installed_AV8B_plus_L2_bombs_once_each()
        {
            var s = Installed("usmc_av-8b+");
            if (s == null) return;
            var e = Ed(s, "US"); var l2 = s.Find("W1S25");
            Assert.NotNull(l2.FindFamily("mk-82")); Assert.Null(l2.FindFamily("mk-82~1993"));      // no duplicate alias in the data
            foreach (var st in s.PylonStations)                                                    // no station keeps a plain family + an alias repeating it
                foreach (var a in st.Families.Where(CloseUp.IsAlias))
                {
                    var plain = st.FindFamily(a.Family.Substring(0, a.Family.IndexOf('~')));
                    if (plain != null) Assert.Empty(a.OfferedCounts.Intersect(plain.OfferedCounts));
                }
            var items = CloseUp.ItemsFor(e, new[] { l2 }, null);
            Assert.Equal(items.Count, items.Select(i => i.Store).Distinct(StringComparer.OrdinalIgnoreCase).Count());
            var mk82 = items.Single(i => i.Store == "usn_mk-82");
            Assert.True(mk82.Available); Assert.Equal("mk-82", mk82.Fam.Family); Assert.Single(mk82.Sources);
            var mk83 = items.Where(i => i.Store == "usn_mk-83").ToList();
            Assert.True(mk83.Count <= 1);
            if (mk83.Count == 1 && CloseUp.IsAlias(mk83[0].Fam)) Assert.Equal("from 1993", mk83[0].Why);   // only a cleared-1993 family there: grayed once
        }

        [Fact] public void Installed_F14B_L23_Sparrows_once_each_from_the_Sparrow_well()
        {
            var s = Installed("usn_f-14b");
            if (s == null) return;
            var e = Ed(s, "US");
            var members = s.Layout.MergeSet("W2S1").Select(s.Find).ToList();
            Assert.Equal(2, members.Count);
            Assert.DoesNotContain(s.Find("W2S1").Families, f => f.Family.StartsWith("aim-7", StringComparison.Ordinal));   // pallet: no AIM-7
            var items = CloseUp.ItemsFor(e, members, null);
            var sparrows = items.Where(i => i.Store.StartsWith("usn_aim-7", StringComparison.OrdinalIgnoreCase)).ToList();
            Assert.Equal(6, sparrows.Count);                                                    // AIM-7E, E-2, E-4, F, M, P once each
            Assert.All(sparrows, i => { Assert.Single(i.Sources); Assert.Equal("W1S5", i.St.Id); Assert.Equal("aim-7", i.Fam.Family); });
            var p7 = sparrows.FirstOrDefault(i => i.Store == "usn_aim-7p");                   // the 2026-12 US Naval Aviation update dropped its AIM-7P (the base AIM-7D came in)
            if (p7 != null) Assert.False(p7.Available);                                       // 1987: grayed once
            // one load per tunnel station (research/shared_stations.json): a Phoenix on the pallet W2S3 and a Sparrow in the well W1S7 block each other
            var phoenix = s.Find("W2S3").FindFamily("aim-54");
            var sparrowWell = s.Find("W1S7").FindFamily("aim-7");
            Assert.NotNull(phoenix); Assert.NotNull(sparrowWell);
            var f = new Editor(s) { Year = 1985, Nation = "US", EnforceNations = true, Mirror = false };
            Assert.True(f.PickStore("W1S7", "aim-7", "usn_aim-7m").Ok);
            Assert.Contains("W1S7", f.PickBlockers(x => x.PickStore("W2S3", "aim-54", Picking.DefaultVersion(s, phoenix, 1985))));
        }

        [Fact] public void Installed_FA18D_mirrored_exemption_R2_and_L2_take_two_beside_the_Sparrows()
        {
            var s = Installed("usn_fa-18d");
            if (s == null || s.Find("W1S16") == null) return;   // the 2026-12 US Naval Aviation update: the F/A-18D has no W1S15 / W1S16 any more
            // the mirror image of the stock-carried pair (R2 BRU-55 beside R1's Sparrow) is exempt too
            Assert.DoesNotContain(s.Conflicts, c => c.Blocks && (c.A == "W1S15" && c.B == "W1S7" || c.A == "W1S7" && c.B == "W1S15"));
            var e = new Editor(s) { Year = 1985, Nation = "US", EnforceNations = true, Mirror = true };
            e.LoadPreset(s.FindPreset("Default"));
            Assert.True(e.PickStore("W1S16", "mk-82", "usn_mk-82").Ok);
            Assert.Equal(2, e.Resolved(s.Find("W1S16")).Count);                               // the highest count, nothing blocks it
            Assert.Equal(2, e.Resolved(s.Find("W1S15")).Count);                               // Mirror
            Assert.True(e.Resolved(s.Find("W1S7")).Carries); Assert.True(e.Resolved(s.Find("W1S8")).Carries);
            Assert.Empty(e.BlockedBy(s.Find("W1S16")));
        }

        [Fact] public void Installed_sheets_carry_origin_and_the_flag_uses_it()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            var all = Directory.GetFiles(dir, "*.json").Select(f => Sheet.Parse(File.ReadAllText(f))).Where(x => x.Format == 2).ToList();
            int with = all.Count(x => x.Origin.Length > 0);
            Assert.True(with >= all.Count - 1, with + " of " + all.Count + " sheets with origin");
            var hornet = all.Single(x => x.Aircraft == "usn_fa-18d");
            Assert.Equal(("US", true), hornet.FlagNation("Spain"));                           // the design's country, not the operator
            var harrier = all.FirstOrDefault(x => x.Aircraft == "mm_av-8b_plus");
            if (harrier != null) Assert.True(harrier.FlagNation("Italy").Origin);
            var none = all.FirstOrDefault(x => x.Origin.Length == 0);
            if (none != null) Assert.Equal(("Argentina", false), none.FlagNation("Argentina"));   // no origin: the operator's flag
            Assert.Equal(("UK", true), new Sheet { Origin = "UK/Germany/Italy" }.FlagNation("Italy"));
        }

        [Fact] public void Installed_S2E_and_S2F_take_off_weight_uses_the_sheet_mass()
        {
            var e2 = Installed("usn_s-2e"); var f2 = Installed("mm_s-2f_tracker");
            if (e2 == null || f2 == null) return;
            Assert.Equal(13222, e2.MaxTakeoffKg, 0);
            Assert.Equal(11860, f2.MaxTakeoffKg, 0);
            Assert.Equal(8308, f2.EmptyKg, 0);                                                 // additions/aircraft_weights, not the mod file's 18,234
            Assert.Equal(1415, f2.MaxFuelKg, 0);
            Assert.DoesNotContain(f2.Notes, n => n.Kind.StartsWith("mass_override"));          // the game's own value now, not only shown by ALM
            foreach (var s in new[] { e2, f2 })
            {
                var e = Ed(s, s == e2 ? "US" : "Italy");
                var start = e.VisiblePresets().FirstOrDefault();
                if (start != null) e.LoadPreset(start);
                var w = e.Weigh();
                Assert.Equal(s.EmptyKg + w.FuelKg + w.StoresKg + w.BuoysKg, w.TakeoffKg, 3);
                Assert.Equal(s.MaxTakeoffKg, w.LimitKg, 0);
                var (text, level) = Editor.TakeoffLine(w, "max takeoff");
                Console.WriteLine(s.Aircraft + ": " + text + " (level " + level + ")");
                string lim = Math.Round(s.MaxTakeoffKg).ToString("#,0", System.Globalization.CultureInfo.InvariantCulture);
                Assert.StartsWith("Takeoff " + Math.Round(w.TakeoffKg).ToString("#,0", System.Globalization.CultureInfo.InvariantCulture) + " / " + lim + " kg max takeoff · ", text);
                double spare = Math.Round(s.MaxTakeoffKg) - Math.Round(w.TakeoffKg);
                Assert.Equal(spare < 0 ? 2 : spare <= Math.Round(s.MaxTakeoffKg) * Editor.NearLimitShare ? 1 : 0, level);
                Assert.EndsWith(spare < 0 ? " kg over" : " kg spare", text);
            }
        }

        [Fact] public void Installed_sheets_merge_and_best_counts_hold_everywhere()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int squares = 0, merged = 0;
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                Sheet s;
                try { s = Sheet.Parse(File.ReadAllText(f)); } catch { continue; }
                var e = new Editor(s) { Year = 1990, Nation = "US", EnforceNations = true, Mirror = true };
                var done = new HashSet<string>();
                foreach (var st in s.PylonStations)
                {
                    if (done.Contains(st.Id)) continue;
                    var members = s.Layout.MergeSet(st.Id).Select(s.Find).Where(x => x != null).ToList();
                    foreach (var m in members) done.Add(m.Id);
                    var items = CloseUp.ItemsFor(e, members, null);
                    squares++;
                    if (items.Any(i => i.Sources.Count > 1)) merged++;
                    Assert.Equal(items.Count, items.Select(i => i.Store).Distinct(StringComparer.OrdinalIgnoreCase).Count());
                    foreach (var i in items.Where(i => i.Available && i.Fam.OfferedCounts.Any()))
                    {
                        var best = e.BestCountOption(i.St, i.Fam, i.Store);
                        if (best == null) continue;
                        Assert.Null(best.Why);
                        Assert.Contains(best.Count, e.CountOptions(i.St, i.Fam, i.Store).Select(o => o.Count));
                    }
                }
            }
            Console.WriteLine("merge: " + squares + " squares, " + merged + " with merged entries");
            Assert.True(squares > 0);
        }

        // ------------------------------------------------------------------ the header row

        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static string Plugin(string rel) => File.ReadAllText(Path.Combine(Here(), "..", rel));
        /// "LoadoutView.cs" stands for the whole class: LoadoutView.cs plus its partial files (LoadoutView.*.cs), joined
        static string Game(string file) => file == "LoadoutView.cs"
            ? string.Join("\n", new[] { "LoadoutView.cs" }.Concat(Directory.GetFiles(Path.Combine(Here(), "..", "src", "Game"), "LoadoutView.*.cs").Select(Path.GetFileName).OrderBy(n => n, StringComparer.Ordinal)).Select(f => Plugin(Path.Combine("src", "Game", f))))
            : Plugin(Path.Combine("src", "Game", file));

        // ------------------------------------------------------------------ the aircraft count

        [Theory]
        [InlineData(0, 32, 0)]      // nobody in the hangar: nothing to order
        [InlineData(-1, 5, 0)]
        [InlineData(3, 32, 3)]      // fewer aircraft than park slots
        [InlineData(12, 4, 4)]      // as the game's Flight Deck tab: 1 .. min(Numbers, DeckParkSlots)
        [InlineData(5, 1, 1)]       // a deck whose file does not name DeckParkSlots has 1
        [InlineData(5, 0, 1)]       // the game's tab would offer nothing; the Loadout tab always let one be ordered
        [InlineData(5, -3, 1)]
        [InlineData(1, 1, 1)]
        public void Available_is_the_squadrons_aircraft_capped_by_the_park_slots_and_never_under_one(int numbers, int parkSlots, int max)
        {
            Assert.Equal(max, OrderCount.MaxFor(numbers, parkSlots));
        }

        [Fact]
        public void The_count_starts_at_one_follows_the_deck_down_and_is_never_raised_by_itself()
        {
            var c = new OrderCount(); object sq = new object();
            Assert.Equal(0, c.N); Assert.Equal(0, c.Max);                       // before the first refresh: "0 / 0", both buttons off
            Assert.False(c.CanLess); Assert.False(c.CanMore);
            Assert.True(c.Sync(sq, 4)); Assert.Equal(1, c.N); Assert.Equal(4, c.Max);
            Assert.False(c.Sync(sq, 4));                                         // nothing changed: the controls are not written
            Assert.True(c.Step(1)); Assert.True(c.Step(1)); Assert.Equal(3, c.N);
            Assert.False(c.Sync(sq, 4)); Assert.Equal(3, c.N);                   // a refresh keeps the choice
            Assert.True(c.Sync(sq, 2)); Assert.Equal(2, c.N); Assert.Equal(2, c.Max);   // two were ordered elsewhere: clamped
            Assert.True(c.Sync(sq, 6)); Assert.Equal(2, c.N); Assert.Equal(6, c.Max);   // aircraft came back: max rises, n does not
            Assert.True(c.Sync(sq, 0)); Assert.Equal(0, c.N); Assert.Equal(0, c.Max);   // all ordered: "0 / 0"
            Assert.False(c.CanLess); Assert.False(c.CanMore); Assert.False(c.Step(1)); Assert.False(c.Step(-1));
            Assert.True(c.Sync(sq, 3)); Assert.Equal(1, c.N);                    // available again: one, not what it was
        }

        [Fact]
        public void Another_squadron_starts_at_one_again()
        {
            var c = new OrderCount(); object a = new object(), b = new object();
            c.Sync(a, 5); c.Step(1); c.Step(1); Assert.Equal(3, c.N);
            Assert.True(c.Sync(b, 5)); Assert.Equal(1, c.N); Assert.Equal(5, c.Max);    // max is the same, n is not: still a change
            c.Step(1); Assert.Equal(2, c.N);
            Assert.True(c.Sync(a, 5)); Assert.Equal(1, c.N);                     // back to the first squadron: one again
            Assert.True(c.Sync(null, 7)); Assert.Equal(0, c.N); Assert.Equal(0, c.Max); // no squadron: nothing to order
        }

        [Fact]
        public void Minus_stops_at_one_and_plus_at_the_maximum()
        {
            var c = new OrderCount(); object sq = new object();
            c.Sync(sq, 3);
            Assert.False(c.CanLess); Assert.True(c.CanMore); Assert.False(c.Step(-1)); Assert.Equal(1, c.N);
            Assert.True(c.Step(1)); Assert.True(c.CanLess); Assert.True(c.CanMore);
            Assert.True(c.Step(1)); Assert.Equal(3, c.N); Assert.True(c.CanLess); Assert.False(c.CanMore);
            Assert.False(c.Step(1)); Assert.Equal(3, c.N);
            Assert.True(c.Step(-5)); Assert.Equal(1, c.N);                       // a larger step ends at the limit
            c.Sync(sq, 1); Assert.False(c.CanLess); Assert.False(c.CanMore);     // one aircraft: "1 / 1", both off
        }

        [Theory]
        [InlineData(3, 2, 2)]       // the deck changed since the last refresh: no more than there is
        [InlineData(2, 5, 2)]
        [InlineData(0, 5, 1)]       // an order is at least one aircraft
        [InlineData(4, 0, 0)]       // nothing available: nothing ordered
        public void An_order_takes_no_more_than_is_available_at_that_moment(int wanted, int max, int ordered)
        {
            Assert.Equal(ordered, OrderCount.Ordered(wanted, max));
        }

        // ------------------------------------------------------------------ the pickers share the width

        [Fact]
        public void The_pickers_keep_their_wide_widths_as_minimums_while_those_fit()
        {
            Assert.Equal((184, 114, 144), HeaderRow.Minimums(442));              // 180 / 110 / 140 + the 4 px each picker ends with
            Assert.Equal((184, 114, 144), HeaderRow.Minimums(900));
            Assert.Equal((116, 76, 92), HeaderRow.Minimums(441.9));              // the narrow tab's 112 / 72 / 88
            Assert.Equal((116, 76, 92), HeaderRow.Minimums(284));
            Assert.Equal((0, 0, 0), HeaderRow.Minimums(283.9));                  // not even those fit: no minimum, nothing is pushed out
            Assert.Equal((0, 0, 0), HeaderRow.Minimums(-20));
        }

        [Theory]
        [InlineData(880, 240, 320, 320)]    // 3 : 4 : 4
        [InlineData(660, 184, 238, 238)]    // the aircraft picker keeps its 180 + 4, the others share the rest
        [InlineData(442, 184, 114, 144)]   // exactly the wide widths
        [InlineData(300, 116, 92, 92)]
        [InlineData(284, 116, 76, 92)]      // exactly the narrow widths
        [InlineData(220, 60, 80, 80)]       // tighter than that: by weight, inside the row
        public void The_pickers_share_all_the_width_up_to_the_count(double available, double aircraft, double squadron, double loadout)
        {
            var (a, s, l) = HeaderRow.Widths(available);
            Assert.Equal(aircraft, a, 3); Assert.Equal(squadron, s, 3); Assert.Equal(loadout, l, 3);
            Assert.Equal(available, a + s + l, 3);                               // no gap and nothing over the edge
            var (ma, ms, ml) = HeaderRow.Minimums(available);
            Assert.True(a >= ma && s >= ms && l >= ml);
        }

        [Fact]
        public void The_header_row_is_three_star_columns_the_count_and_the_right_group()
        {
            string v = Game("LoadoutView.cs");
            foreach (var w in new[] { "HeaderRow.AircraftWeight, GridUnitType.Star", "HeaderRow.SquadronWeight, GridUnitType.Star", "HeaderRow.LoadoutWeight, GridUnitType.Star" })
                Assert.Contains(w, v);
            Assert.Contains("{ _aircraft.Control, _squadron.Control, _template.Control, _countHost, _headRight }", v);   // the order of the row
            Assert.Contains("_headRight.Children.Add(_mirror); _headRight.Children.Add(_save);", v);   // the VTOL box and "auto" are in the footer
            Assert.DoesNotContain("_template.Control.Width =", v);               // no fixed widths
            Assert.Contains("HeaderRow.Minimums(all - _headRight.ActualWidth - _countHost.ActualWidth", v);
            Assert.Equal(3, HeaderRow.AircraftWeight); Assert.Equal(4, HeaderRow.SquadronWeight); Assert.Equal(4, HeaderRow.LoadoutWeight);
        }

        // ------------------------------------------------------------------ the header row in the plugin's sources

        [Fact]
        public void There_is_no_Replace_box_a_crossed_out_choice_needs_the_double_click()
        {
            var c = new PickClicks();
            Assert.False(c.Picks("k", true, 0));                                 // a single click never picks a blocked choice
            Assert.True(c.Picks("k", true, 0.3));
            Assert.Equal("Blocked by Left 3 — double-click to replace", c.Blocked(new[] { "Left 3" }));
            Assert.Null(typeof(PickClicks).GetField("Replace")); Assert.Null(typeof(PickClicks).GetProperty("Replace"));
            foreach (var f in new[] { "LoadoutView.cs", "InternalStoresWindow.cs" })
            {
                string s = Game(f);
                Assert.DoesNotContain("Clicks.Replace", s); Assert.DoesNotContain("tick Replace", s); Assert.DoesNotContain("Replace box", s);
                Assert.DoesNotContain("Check(\"Replace\"", s); Assert.DoesNotContain("_replace", s);
            }
            Assert.Contains("Clicks.Picks(", Game("LoadoutView.cs"));            // the double-click gate is still asked
            Assert.Contains("LoadoutView.Clicks.Picks(", Game("InternalStoresWindow.cs"));
        }

        [Fact]
        public void A_version_button_is_as_wide_as_its_measured_name()
        {
            string v = Game("LoadoutView.CloseUp.cs");
            Assert.Contains("double w = VersionButtonWidth(b.Text);", v);
            Assert.Contains("w = Math.Max(w, Math.Ceiling(probe.DesiredSize.Width) + 12);", v);
            Assert.DoesNotContain("b.Text.Length * 5.8", v);                  // cut "AIM-7E" to "AI…"
        }

        [Fact]
        public void There_is_no_mission_year_label_and_the_year_drives_the_editor()
        {
            string v = Game("LoadoutView.cs");
            Assert.DoesNotContain("TextBlock _year", v); Assert.DoesNotContain("_year.Text", v); Assert.DoesNotContain("_year = Small", v);
            Assert.Contains("_ed.Year = _year0 = Builder.Year();", v);          // the rules get the mission year
            Assert.Contains("{ _year0 = year; _ed.Year = year; _ed.Unrestricted = Config.UnrestrictedDate; _ed.EnforceNations = Config.NationRules;", v);   // 2.0.5: and the settings page's switches
        }

        [Fact]
        public void Ready_and_Launch_order_the_tabs_own_count_and_leave_the_Flight_Deck_tab_alone()
        {
            string v = Game("LoadoutView.cs"), d = Game("Deck.cs");
            Assert.Contains("Deck.Order(Model, _type, sq, _sheet, def, launch, _count.N, out int ordered)", v);
            Assert.Contains("+ ordered + \" x \" + AircraftName", v);            // the status names the count really ordered
            Assert.Contains("\"Ready \" + n + \" aircraft\"", v); Assert.Contains("\"Launch \" + n + \" aircraft\"", v);
            Assert.DoesNotContain("count is set on the Flight Deck tab", v);
            Assert.Contains("OrderCount.MaxFor(sq.Numbers, Model.FlightDeck != null ? Model.FlightDeck.DeckParkSlots : 1)", v);
            Assert.Contains("int wanted, out int ordered)", d);
            Assert.Contains("OrderCount.Ordered(wanted, OrderCount.MaxFor(squadron.Numbers, deck.DeckParkSlots))", d);
            Assert.Contains("new LaunchTaskParameters { _launchCount = count }", d);
            Assert.DoesNotContain("static int Count(", d);
            // the Flight Deck tab's own count is neither read nor written anywhere in the plugin
            foreach (var f in Directory.GetFiles(Path.Combine(Here(), "..", "src", "Game"), "*.cs"))
            {
                string s = File.ReadAllText(f);
                Assert.False(Regex.IsMatch(s, @"\.Assigned\b"), Path.GetFileName(f) + " touches the Flight Deck tab's Assigned");
            }
        }

        // ------------------------------------------------------------------ the footer: fuel caption and VTOL box

        [Fact]
        public void The_caption_drops_the_word_then_the_unit()
        {
            Assert.Equal("4500 / 9000 kg fuel", FuelCaptionFit.Form("4500 / 9000 kg fuel", 0));
            Assert.Equal("4500 / 9000 kg", FuelCaptionFit.Form("4500 / 9000 kg fuel", 1));
            Assert.Equal("4500 / 9000", FuelCaptionFit.Form("4500 / 9000 kg fuel", 2));
            Assert.Equal("4500 / 9000", FuelCaptionFit.Form("4500 / 9000 kg fuel", 7));              // nothing shorter than that
            foreach (int k in new[] { 0, 1, 2 })
            {
                Assert.Equal("fuel capacity not known", FuelCaptionFit.Form("fuel capacity not known", k));   // the other caption has no short form
                Assert.Equal("", FuelCaptionFit.Form("", k)); Assert.Equal("", FuelCaptionFit.Form(null, k));
            }
            // the caption the editor makes is of the shape that shortens
            Assert.EndsWith(" kg fuel", Editor.FuelCaption(new Weights { FuelKg = 4500, InternalFuelKg = 9000 }));
        }

        [Theory]
        [InlineData(200, 0)]        // room for everything
        [InlineData(105, 0)]        // exactly the full caption
        [InlineData(104.9, 1)]      // "... kg"
        [InlineData(78, 1)]
        [InlineData(77.9, 2)]       // the numbers only
        [InlineData(10, 2)]         // nothing fits: the shortest, never an empty bar
        public void The_longest_form_that_fits_is_shown(double room, int form)
        {
            Assert.Equal(form, FuelCaptionFit.Pick(room, 105, 78, 62));
        }

        [Fact]
        public void The_full_caption_comes_back_when_there_is_room()
        {
            var rooms = new double[] { 300, 90, 60, 90, 300 };
            Assert.Equal(new[] { 0, 1, 2, 1, 0 }, rooms.Select(r => FuelCaptionFit.Pick(r, 105, 78, 62)).ToArray());
        }

        [Fact]
        public void The_VTOL_box_and_auto_are_in_the_footer_between_the_bar_and_Ready()
        {
            string v = Game("LoadoutView.cs");
            Assert.Contains("vtolBox.Children.Add(_vtol); vtolBox.Children.Add(_vtolAuto);", v);     // the box, then "auto"
            foreach (var cell in new[] { "Grid.SetColumn(_weightHost, 1)", "Grid.SetColumn(vtolBox, 2)", "Grid.SetColumn(_ready, 3)", "Grid.SetColumn(_launch, 4)" })
                Assert.Contains(cell, v);
            Assert.Contains("Grid.SetRow(_weightText, 1); Grid.SetColumn(_weightText, 1); Grid.SetColumnSpan(_weightText, 4);", v);   // the weight line keeps its width
            Assert.Contains("_headRight.Children.Add(_mirror); _headRight.Children.Add(_save);", v);  // the header's right group: Mirror and Save
            Assert.DoesNotContain("_headRight.Children.Add(_vtol", v);
            // DrawVtol decides what is shown; the notice line sits between the status line and the footer, the swing-wing line
            // (2.0.3, DrawSweep: only while the picks hold the wings) under it
            Assert.Contains("if (_vtol.Visibility != vis) _vtol.Visibility = vis;", v);
            Assert.Contains("if (_vtolAuto.Visibility != autoVis) _vtolAuto.Visibility = autoVis;", v);
            Assert.Contains("var bottom = Stack(_status, _vtolNote, _sweepNote, divider, foot);", v);
            Assert.Contains("var vis = h.Held ? Visibility.Visible : Visibility.Collapsed;", v);
            Assert.Contains("DrawVtol();\n            DrawSweep();", v.Replace("\r\n", "\n"));
            Assert.Contains("MarkSweep(box);", v);
            // the caption is fitted, never written straight
            Assert.Contains("FitFuelCaption(Editor.FuelCaption(w));", v);
            Assert.DoesNotContain("_fuelCaption.Text = Editor.FuelCaption(w);", v);
            Assert.Contains("if (_fuelCaption.Text != text) _fuelCaption.Text = text;", v);
        }
    }
}
