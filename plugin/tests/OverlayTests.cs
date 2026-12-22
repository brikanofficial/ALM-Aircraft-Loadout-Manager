using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.RegularExpressions;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// ALM's station overlays: an overlay adds ALM's stations to another mod's aircraft file, here sin_hunter_fga74 (Singapore
    /// Hunter FGA.74S) of the Hawker Hunter pack. The tests use the install folder (ALM_PAYLOAD) and the pack's own aircraft file,
    /// only read (ALM_HUNTER_INI), and return when either is not set. A parsed ini that cannot be an overlay's aircraft is passed
    /// over without building its name (StationOverlay.NamedIn).
    public class OverlayTests
    {

        // ------------------------------------------------------------------ the Hunter FGA.74S overlay

        static string Payload => TestEnv.Get(TestEnv.Payload);
        static string HunterIni => TestEnv.Get(TestEnv.HunterIni);
        static bool HavePayload => Payload.Length > 0 && Directory.Exists(Payload);

        /// The game's line rules (IniHandler.ReadFileToIni): comments, dividers, a repeated section ignored, first value wins.
        public static Dictionary<string, Dictionary<string, string>> ParseIni(string text)
        {
            var ini = new Dictionary<string, Dictionary<string, string>>(StringComparer.OrdinalIgnoreCase);
            var created = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            Dictionary<string, string> cur = null;
            foreach (var raw in text.Split('\n'))
            {
                string line = raw.Trim();
                if (line.Length == 0 || line.StartsWith("//") || line.StartsWith("#") || line.StartsWith(";")) continue;
                line = line.Split(new[] { ";", "//", "#" }, StringSplitOptions.None)[0].Trim();
                if (line.StartsWith("[") && line.Contains("]"))
                {
                    string name = line.Substring(1, line.IndexOf(']') - 1);
                    if (name.Length == 0 || " =-*".IndexOf(name[0]) >= 0) { cur = null; continue; }
                    if (!created.Add(name)) { cur = null; continue; }
                    if (!ini.TryGetValue(name, out cur)) ini[name] = cur = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
                    continue;
                }
                int eq = line.IndexOf('=');
                if (eq < 0 || cur == null) continue;
                string k = line.Substring(0, eq).Trim(), v = string.Join("=", line.Substring(eq + 1).Split('=').Select(x => x.Trim()));
                if (!cur.ContainsKey(k)) cur[k] = v;
            }
            return ini;
        }

        static StationOverlay Overlay() => StationOverlay.Parse(File.ReadAllText(Path.Combine(Payload, "overlays", "sin_hunter_fga74.json")));
        static Sheet HunterSheet() => Sheet.Parse(File.ReadAllText(Path.Combine(Payload, "stations", "sin_hunter_fga74.json")));

        static string Snapshot(Dictionary<string, Dictionary<string, string>> ini) =>
            string.Join("\n", ini.OrderBy(s => s.Key).SelectMany(s => s.Value.OrderBy(k => k.Key).Select(k => s.Key + "|" + k.Key + "=" + k.Value)));

        [Fact] public void Overlay_parses_and_its_hash_matches_the_generator_and_the_sheet()
        {
            if (!HavePayload) return;
            var ov = Overlay();
            Assert.True(ov.Usable, string.Join("; ", ov.Problems));
            Assert.Equal("sin_hunter_fga74", ov.Aircraft);
            Assert.Equal(new[] { "W1S5", "W1S6", "W1S7" }, ov.Stations);
            Assert.Equal(1979, ov.Year);
            Assert.Equal(16, ov.Keys.Count == 6 ? 16 : 0);                                        // NumberOfStations + Station5..9
            string pyHash = Json.S(Json.Parse(File.ReadAllText(Path.Combine(Payload, "overlays", "sin_hunter_fga74.json"))), "hash");
            Assert.Equal(pyHash, ov.Hash);                      // C# and the Python script hash the same text
            var sh = HunterSheet();
            Assert.True(sh.Usable, string.Join("; ", sh.Problems));
            Assert.Empty(sh.Problems);
            Assert.Equal(ov.Hash, sh.AddedOverlayHash);
            Assert.Equal(ov.Stations, sh.AddedStations);
        }

        [Fact] public void Overlay_applies_to_the_packs_own_file_once()
        {
            if (!HavePayload || !File.Exists(HunterIni)) return;
            var ov = Overlay();
            var ini = ParseIni(File.ReadAllText(HunterIni));
            Assert.Equal("4", ini["WeaponSystem1"]["NumberOfStations"]);
            var r = ov.Apply(ini);
            Assert.Equal(OverlayState.Applied, r.State);
            Assert.Equal("9", ini["WeaponSystem1"]["NumberOfStations"]);
            Assert.Equal("-0.026488,-0.005208,0.009673", ini["WeaponSystem1"]["Station5"]);
            Assert.Equal("0.026488,-0.005208,0.009673", ini["WeaponSystem1"]["Station6"]);
            Assert.Equal("0,-0.010417,0.012351", ini["WeaponSystem1"]["Station7"]);
            Assert.Equal("-0.05134,-0.00818,-0.02048", ini["WeaponSystem1"]["Station8"]);   // helper: the TER shell for LAU-10 pairs
            Assert.Equal("0.05134,-0.00818,-0.02048", ini["WeaponSystem1"]["Station9"]);
            Assert.Equal("-0.05134,-0.00818,-0.02048", ini["WeaponSystem1"]["Station1"]);   // stock stations untouched
            Assert.Equal("fr_type155_sneb|SNEB", ini["WeaponSystem1Default"]["Station1"]);
            Assert.False(ini["WeaponSystem1Default"].ContainsKey("Station5"));               // stock loadouts leave the added stations empty
            string once = Snapshot(ini);
            Assert.Equal(OverlayState.AlreadyApplied, ov.Apply(ini).State);                   // a second parse / Ensure changes nothing
            Assert.Equal(once, Snapshot(ini));
        }

        [Fact] public void Overlay_refuses_a_changed_layout_and_foreign_stations()
        {
            if (!HavePayload || !File.Exists(HunterIni)) return;
            var ov = Overlay();
            var moved = ParseIni(File.ReadAllText(HunterIni));
            moved["WeaponSystem1"]["Station2"] = "-0.03600,-0.00790,-0.00811";            // the pack moves a pylon in an update
            string before = Snapshot(moved);
            var r = ov.Apply(moved);
            Assert.Equal(OverlayState.Skipped, r.State); Assert.Contains("Station2", r.Reason);
            Assert.Equal(before, Snapshot(moved));

            var other = ParseIni(File.ReadAllText(HunterIni));                          // another mod's #!extend already adds Station5
            other["WeaponSystem1"]["Station5"] = "0,-0.01,0";
            other["WeaponSystem1"]["NumberOfStations"] = "4";
            r = ov.Apply(other);
            Assert.Equal(OverlayState.Skipped, r.State); Assert.Contains("another file", r.Reason);
            Assert.Equal("4", other["WeaponSystem1"]["NumberOfStations"]);

            Assert.Equal(OverlayState.Skipped, ov.Apply(new Dictionary<string, Dictionary<string, string>>(StringComparer.OrdinalIgnoreCase)).State);
        }

        [Fact] public void Overlay_matches_only_its_aircraft_file()
        {
            if (!HavePayload) return;
            var ov = Overlay();
            Assert.True(ov.MatchesFile("aircraft/sin_hunter_fga74.ini"));
            Assert.True(ov.MatchesFile(@"..\..\..\..\workshop\content\1286220\3850089912\aircraft\sin_hunter_fga74.ini"));
            Assert.True(ov.MatchesFile("Hawker Hunter/aircraft/SIN_HUNTER_FGA74.INI"));
            Assert.True(ov.MatchesFile("D:/Steam/steamapps/workshop/content/1286220/3850089912/aircraft/sin_hunter_fga74.ini"));
            Assert.False(ov.MatchesFile("aircraft/sin_hunter_fga74_squadrons.ini"));
            Assert.False(ov.MatchesFile("aircraft/xsin_hunter_fga74.ini"));
            Assert.False(ov.MatchesFile("ammunition/sin_hunter_fga74.ini"));
            Assert.False(ov.MatchesFile(""));
        }

        [Fact] public void Values_compare_like_the_game_reads_them()
        {
            Assert.True(StationOverlay.SameValue("-0.03497,-0.00790,-0.00811", "-0.03497, -0.0079 ,-0.00811"));
            Assert.True(StationOverlay.SameValue("Hardpoint", " hardpoint"));
            Assert.False(StationOverlay.SameValue("4", "7"));
            Assert.False(StationOverlay.SameValue("0,0,0", "0,0"));
        }

        [Fact] public void Sheet_without_the_overlay_drops_the_added_rows()
        {
            if (!HavePayload) return;
            var sh = HunterSheet();
            Assert.Equal(7, sh.Stations.Count);
            Assert.Equal(new[] { "W1S1", "W1S2", "W1S5", "W1S7", "W1S6", "W1S3", "W1S4" }, sh.Stations.Select(s => s.Id));
            Assert.Equal(7, sh.Layout.Row.Count);
            Assert.Equal("W1S6", sh.Find("W1S5").Pair);
            Assert.Equal(12428, sh.MaxTakeoffKg);
            Assert.Equal(new[] { ("W1S1", "bl-755"), ("W1S4", "bl-755"), ("W1S1", "usn_lau-10a"), ("W1S4", "usn_lau-10a") }.OrderBy(x => x), sh.AddedFamilies.OrderBy(x => x));
            Assert.Equal(3, sh.DropStations(sh.AddedStations));
            Assert.Equal(4, sh.DropFamilies(sh.AddedFamilies));
            Assert.Equal(new[] { "W1S1", "W1S2", "W1S3", "W1S4" }, sh.Stations.Select(s => s.Id));
            Assert.Equal(4, sh.Layout.Row.Count);
            Assert.Null(sh.Find("W1S1").FindFamily("usn_lau-10a"));
            Assert.NotNull(sh.Find("W1S1").FindFamily("mk-82~1979"));                              // the charted Mk 82 pair needs no overlay
            Assert.All(sh.Stations, s => Assert.Contains(s.Pair, new[] { "W1S1", "W1S2", "W1S3", "W1S4" }));
            var e = new Editor(sh) { Year = 1985 };
            foreach (var p in sh.Presets) { e.LoadPreset(p); Assert.True(Plan.Build(sh, e.ToDef(), 1985).Ok); }
        }

        [Fact] public void Added_stations_resolve_to_alm_pylon_containers_and_the_center_ter()
        {
            if (!HavePayload) return;
            var sh = HunterSheet();
            var r = Picking.Resolve(sh, sh.Find("W1S5"), Picking.Code("aim-9", "usn_aim-9g", 1), 1985);
            Assert.Null(r.Why);
            Assert.Equal("alm_pyl_hun74s_root", r.Value);                                       // AIM-9G is the pylon file's own round
            Assert.Null(r.Container);
            var rp = Picking.Resolve(sh, sh.Find("W1S5"), Picking.Code("aim-9", "usaf_aim-9p", 1), 1985);
            Assert.Equal("alm3_alm_pyl_hun74s_root_a1_usaf_aim-9p", rp.Value);                // other versions: in-memory copies
            Assert.Equal("alm_pyl_hun74s_root", rp.Container.Base);
            Assert.Equal(5, r.GameStation);
            Assert.Equal(88.0 + 60.0, r.MassKg, 3);                                             // AIM-9G + pylon / LAU-7
            Assert.Equal("station fitted from 1979", Picking.Resolve(sh, sh.Find("W1S6"), Picking.Code("aim-9", "usaf_aim-9p", 1), 1975).Why);
            Assert.Equal("station fitted from 1979", Picking.Resolve(sh, sh.Find("W1S7"), Picking.Code("mk-82", "usn_mk-82", 3), 1978).Why);
            Assert.NotNull(Picking.Resolve(sh, sh.Find("W1S5"), Picking.Code("aim-9", "usn_aim-9b", 1), 1985).Why);   // AIM-9B: no source for Singapore
            Assert.Equal(new[] { "usn_aim-9g", "usaf_aim-9j", "usaf_aim-9p" }, sh.Find("W1S5").FindFamily("aim-9").Versions);
            Assert.Equal("alm3_alm_pyl_hun74s_root_a1_usaf_aim-9j", Picking.Resolve(sh, sh.Find("W1S6"), Picking.Code("aim-9", "usaf_aim-9j", 1), 1979).Value);

            var t3 = Picking.Resolve(sh, sh.Find("W1S7"), Picking.Code("mk-82", "usn_mk-82", 3), 1985);
            Assert.Null(t3.Why); Assert.Equal("alm_ter_hun74s_centre", t3.Value); Assert.Null(t3.Container);   // H2: the ALM center TER, Mk 82 is its own round
            var t2 = Picking.Resolve(sh, sh.Find("W1S7"), Picking.Code("bl-755", "raf_bl755", 2), 1985);
            Assert.Null(t2.Why); Assert.Equal("alm3_alm_ter_hun74s_centre_a23_raf_bl755", t2.Value); Assert.Equal(new[] { 2, 3 }, t2.Container.Attachments);
            Assert.Equal("alm_ter_hun74s_centre", t2.Container.Base);
            var big = Picking.Resolve(sh, sh.Find("W1S7"), Picking.Code("mk-13:bomb", "rn_mk13_1000lb", 1), 1985);
            Assert.Null(big.Why); Assert.Equal("alm3_alm_ter_hun74s_centre_a1_rn_mk13_1000lb", big.Value);
            Assert.NotNull(Picking.Resolve(sh, sh.Find("W1S7"), Picking.Code("bl-755", "raf_bl755", 3), 1985).Why);  // not offered
        }

        [Fact] public void Custom_loadout_with_the_added_stations_builds_its_sections()
        {
            if (!HavePayload) return;
            var sh = HunterSheet();
            var e = new Editor(sh) { Year = 1985 };
            e.LoadPreset(sh.FindPreset("Default"));
            e.Pick("W1S5", Picking.Code("aim-9", "usaf_aim-9p", 1));
            e.Pick("W1S6", Picking.Code("aim-9", "usaf_aim-9p", 1));
            e.Pick("W1S7", Picking.Code("mk-82", "usn_mk-82", 2));
            var d = e.ToDef();
            var plan = Plan.Build(sh, d, 1985);
            Assert.True(plan.Ok, string.Join("; ", plan.Errors));
            var sec = plan.Sections["WeaponSystem1" + d.Name];
            Assert.Equal("alm3_alm_pyl_hun74s_root_a1_usaf_aim-9p", sec["Station5"]);
            Assert.Equal("alm3_alm_pyl_hun74s_root_a1_usaf_aim-9p", sec["Station6"]);
            Assert.Equal("alm3_alm_ter_hun74s_centre_a23_usn_mk-82", sec["Station7"]);
            Assert.Equal("hun_tank_230|Tank230", sec["Station2"]);                            // the stock pylons keep the Default picks
            Assert.Equal(2, plan.Containers.Count);
            Assert.Contains(plan.Containers, c => c.Base == "alm_pyl_hun74s_root" && c.Round == "usaf_aim-9p");
            Assert.Contains(plan.Containers, c => c.Base == "alm_ter_hun74s_centre" && c.Round == "usn_mk-82" && c.Attachments.SequenceEqual(new[] { 2, 3 }));

            // LAU-10 pair on the outboard TER: the pods at the TER shoulders (in-memory group), the TER shell on the helper stations 8 / 9
            e.Pick("W1S1", Picking.Code("usn_lau-10a", "usn_lau-10a", 2));
            e.Pick("W1S4", Picking.Code("usn_lau-10a", "usn_lau-10a", 2));
            d = e.ToDef(); plan = Plan.Build(sh, d, 1985);
            Assert.True(plan.Ok, string.Join("; ", plan.Errors));
            sec = plan.Sections["WeaponSystem1" + d.Name];
            Assert.StartsWith("usn_lau-10a|" + d.Name + "_G1_1", sec["Station1"]);
            Assert.StartsWith("usn_lau-10a|" + d.Name + "_G1_4", sec["Station4"]);
            Assert.Equal("alm_ter_shell_usn", sec["Station8"]);
            Assert.Equal("alm_ter_shell_usn", sec["Station9"]);
            Assert.Contains(plan.Keys, k => k.Key == d.Name + "_G1_1Positions" && k.Value.Split('|').Length == 2);
            Assert.Equal("station fitted from 1979", Picking.Resolve(sh, sh.Find("W1S1"), Picking.Code("usn_lau-10a", "usn_lau-10a", 2), 1978).Why);

            // where the game would put the missile: station point + the pylon container's attachment (not rotated)
            var ini = ParseIni(File.ReadAllText(Path.Combine(Payload, "ammunition", "alm_pyl_hun74s_root.ini")));
            Assert.Equal("Container", ini["General"]["Type"]);
            var att = ini["Ammunition"]["AttachmentPosition1"].Split(',').Select(x => double.Parse(x, System.Globalization.CultureInfo.InvariantCulture)).ToArray();
            double y = (-0.005208 + att[1]) * 67.2;
            Assert.InRange(y, -0.70, -0.66);                                                 // missile axis 0.33 m below the wing underside
        }

        // ------------------------------------------------------------------ the overlay pre-check

        [Fact]
        public void An_ini_that_cannot_be_an_overlays_aircraft_is_told_without_building_its_name()
        {
            var ov = StationOverlay.Parse("{\"format\":1,\"aircraft\":\"sin_hunter_fga74\",\"keys\":[{\"section\":\"WeaponSystem1\",\"key\":\"Station5\",\"value\":\"1,2,3\"}],\"expect\":[{\"section\":\"WeaponSystem1\",\"key\":\"NumberOfStations\",\"value\":\"4\"}]}");
            Assert.True(ov.Usable);
            string[] files =
            {
                "aircraft/sin_hunter_fga74.ini", "original/aircraft/sin_hunter_fga74.ini", @"..\..\..\workshop\content\1286220\3850089912\aircraft\SIN_Hunter_FGA74.ini",
                @"D:\SteamLibrary\steamapps\common\Sea Power\Sea Power_Data\StreamingAssets\original\aircraft\sin_hunter_fga74.ini", "sin_hunter_fga74.ini", "sin_hunter_fga74",
                "aircraft/sin_hunter_fga74_old.ini", "aircraft/xsin_hunter_fga74.ini", "ammunition/sin_hunter_fga74.ini", "aircraft/usn_f-14a.ini", "vessels/usn_cvn_68.ini", "", "x", "aircraft/sin_hunter_fga7.ini",
                "aircraft/sin_hunter_fga74.ini.bak", "sin_hunter_fga74/readme.ini",
            };
            int named = 0, matched = 0;
            foreach (var f in files)
            {
                // what StationOverlays.OnParsed does after the pre-check: the overlay named by the file, when it is its target
                string name = Path.GetFileNameWithoutExtension(f.Replace('\\', '/'));
                bool applies = string.Equals(name, ov.Aircraft, StringComparison.OrdinalIgnoreCase) && ov.MatchesFile(f);
                bool byName = string.Equals(name, ov.Aircraft, StringComparison.OrdinalIgnoreCase);
                if (byName) Assert.True(ov.NamedIn(f), f + ": the pre-check passes over a file the overlay is looked up for");
                if (applies) matched++;
                if (ov.NamedIn(f)) named++;
            }
            Assert.Equal(4, matched);
            Assert.True(named < files.Length);
            Assert.False(ov.NamedIn("aircraft/usn_f-14a.ini")); Assert.False(ov.NamedIn("")); Assert.False(ov.NamedIn(null));
            Assert.True(ov.NamedIn("AIRCRAFT/SIN_HUNTER_FGA74.INI"));
        }
    }
}
