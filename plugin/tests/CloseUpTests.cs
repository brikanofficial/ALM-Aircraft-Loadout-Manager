using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// The close-up: weapon types first (grouping / order), family split, single-type skip, icon lookup and fallback, name
    /// resolution fallback, reference lookup; the family row is a label (never a pick), every version has its own button. ALM's
    /// own weapon icons (the set dist/ui/loadout_icons ships): IconPick falls back from a torpedo-role, sonobuoy-type or
    /// split-radar name the installed set lacks to the generic name of the same era, and the installed sheets give known stores
    /// their split radar homing (semi-active / active), IR grade (from the seeker aspect), torpedo role and sonobuoy type
    /// (ALM2_STATIONS; those tests return without it).
    public class CloseUpTests
    {
        readonly ITestOutputHelper _o;
        public CloseUpTests(ITestOutputHelper o) { _o = o; }
        static Sheet Gen(string name)
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            string f = string.IsNullOrEmpty(dir) ? "" : Path.Combine(dir, name + ".json");
            return File.Exists(f) ? Sheet.Parse(File.ReadAllText(f)) : null;
        }

        /// Names as the game's ammunition_names gives them (base game + the US Naval Aviation mod's file, trimmed).
        static readonly Dictionary<string, string> Names = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
        {
            ["usn_aim-9b"] = "AIM-9B,Sidewinder,IR AAM,", ["usn_aim-9c"] = "AIM-9C,Sidewinder,IR AAM,", ["usn_aim-9d"] = "AIM-9D,Sidewinder,IR AAM,", ["usn_aim-9g"] = "AIM-9G,Sidewinder,IR AAM,", ["usn_aim-9h"] = "AIM-9H,Sidewinder,IR AAM,", ["usn_aim-9l"] = "AIM-9L,Sidewinder,IR AAM,", ["usn_aim-9m"] = "AIM-9M,Sidewinder,IR AAM,",
            ["usn_aim-9x"] = "AIM-9X,Sidewinder,IR AAM,",
            ["usn_aim-120a"] = "AIM-120A,AMRAAM,AAM,", ["usn_aim-120c"] = "AIM-120C,AMRAAM,AAM,",   // the mod's 2026-12 update
            ["usn_aim-120b"] = "AIM-120B,AMRAAM,AAM,", ["usn_aim-120c5"] = "AIM-120C5,AMRAAM,AAM,", ["usn_aim-120c7"] = "AIM-120C7,AMRAAM,AAM,",
            ["usn_aim-120d"] = "AIM-120D,AMRAAM,AAM,", ["usn_aim-120d3"] = "AIM-120D3,AMRAAM,AAM,",
            ["usn_agm-88a"] = "AGM-88A,HARM,ARM,", ["usn_agm-65f"] = "AGM-65F,Maverick,ASM,", ["usn_agm-65e"] = "AGM-65E,Maverick,Land Attack,",
            ["usn_gbu-31v1"] = "GBU-31(V)1,JDAM,Land Strike,", ["usn_gbu-53"] = "GBU-53,SDB_II,Guided Bomb,", ["usn_gbu-12"] = "GBU-12,Paveway II,Guided Bomb,",
            ["usn_tank_610_f-18"] = "F/A-18E/F Fuel Tank",
        };
        static GameName N(string store) => GameName.Parse(Names.TryGetValue(store, out var s) ? s : null);

        [Fact] public void Types_group_and_order()
        {
            var types = new[] { "Fuel tank", "Bomb", "AAM", "Land Attack", "IR AAM", "ASW Torpedo", "FFAR", "Cluster Bomb", "Guided Bomb", "ARM", "AR AAM", "SARH AAM", "ASM", "Land Strike", "Pod", "Active Sonobuoy" };
            var sorted = types.OrderBy(t => CloseUp.Rank(t)).ToList();
            Assert.Equal(new[] { "IR AAM", "SARH AAM", "AR AAM", "AAM", "ARM", "ASM", "Land Attack", "Land Strike", "Guided Bomb", "Bomb", "Cluster Bomb", "FFAR", "Active Sonobuoy", "ASW Torpedo", "Fuel tank", "Pod" }, sorted);
            Assert.Equal(new[] { 0, 1, 1, 2, 3, 4, 4, 5 }, new[] { "AR AAM", "ARM", "Land Strike", "Cluster Bomb", "FFAR", "ASW Torpedo", "Active Sonobuoy", "Fuel tank" }.Select(CloseUp.GroupOf));
            Assert.Equal("Air-to-air", CloseUp.GroupNames[CloseUp.GroupOf("IR AAM")]);
        }

        [Fact] public void Family_is_the_designation_of_the_game_name()
        {
            Assert.Equal("AIM-120", CloseUp.Designation("AIM-120C7"));
            Assert.Equal("GBU-31", CloseUp.Designation("GBU-31(V)1"));
            Assert.Equal("Mk-82", CloseUp.Designation("Mk-82"));
            Assert.Equal("68mm SNEB", CloseUp.Designation("68mm SNEB"));      // no designation: the name itself
            Assert.Equal("AN/SSQ-62", CloseUp.Designation("AN/SSQ-62"));
        }

        [Fact] public void Name_resolution_falls_back_to_the_sheet()
        {
            var s = Sheet.Parse(Fx.Fighter());
            var g = CloseUp.Named(GameName.Parse(null), s, null, "usn_aim-9x");
            Assert.False(g.Found); Assert.Equal("AIM-9X", g.Name); Assert.Equal("Other", g.Type);
            var tank = CloseUp.Named(GameName.Parse("F/A-18E/F Fuel Tank"), s, new StationFamily { Type = "fueltank" }, "usn_tank_610_f-18");
            Assert.True(tank.Found); Assert.Equal("F/A-18E/F Fuel Tank", tank.Name); Assert.Equal("Fuel tank", tank.Type);   // the game gives no Type
            var m = GameName.Parse("AIM-120C7,AMRAAM,AAM,An active radar-guided missile, with commas");
            Assert.Equal(("AIM-120C7", "AMRAAM", "AAM", "AIM-120C7 AMRAAM"), (m.Name, m.Nickname, m.Type, m.Full));
        }

        [Fact] public void Icon_lookup_and_fallback()
        {
            var have = new HashSet<string> { "medium_aam_radar_3", "medium_bomb_2", "pod_generic" };
            Func<string, bool> ex = have.Contains;
            Assert.Equal("medium_aam_radar_3", IconPick.For("medium_aam_radar_3", "missile", ex));      // the sheet's own icon
            Assert.Equal("medium_aam_radar_3", IconPick.For("medium_aam_radar_1", "missile", ex));      // another era of it
            Assert.Equal("medium_bomb_2", IconPick.For("large_bomb_laser_3", "bomb", ex));              // the store type's icon
            Assert.Equal("pod_generic", IconPick.For("", "container", ex));
            Assert.Equal("medium_aam_radar_3", IconPick.For("medium_aam_sarh_3", "missile", ex));       // split radar icon missing: the generic radar icon
            Assert.Equal("medium_aam_radar_3", IconPick.For("medium_aam_arh_2", "missile", ex));        // ... of another era
            Assert.Null(IconPick.For("unknown_icon", "paratrooper", ex));                                 // text label
        }

        [Fact] public void Reference_lookup_entry_none_and_rack()
        {
            var entries = new List<(string IniRef, string What)> { ("usn_aim-120c7", "sheet"), ("usn_mk-82", "mk82 sheet") };
            Assert.Equal("sheet", CloseUp.FindEntry(entries.Select(e => Tuple.Create(e.IniRef, e.What)), t => t.Item1, "USN_AIM-120C7").Item2);
            Assert.Null(CloseUp.FindEntry(entries.Select(e => Tuple.Create(e.IniRef, e.What)), t => t.Item1, "usn_gbu-53"));
            Assert.Null(CloseUp.RefStore(new Resolved()));                                                 // empty station: nothing
            var s = Sheet.Parse(Fx.Fighter());
            var e1 = new Editor(s) { Year = 1985 };
            Assert.Equal("aim-9", CloseUp.RefStore(e1.Resolved(s.Find("W1S1"), "1.1:aim-9")));
            var a6 = Gen("usn_a-6e");
            if (a6 == null) return;
            // a rack container option resolves to its rounds: the reference sheet is the weapon's, not the rack's
            foreach (var st in a6.Stations)
                foreach (var op in st.Options.Where(o => o.Variants.Exists(v => v.Round.Length > 0)))
                {
                    var r = new Editor(a6) { Year = 1985 }.Resolved(st, op.Id);
                    Assert.Equal(Rules.Resolve(op, 1985).Round, CloseUp.RefStore(r));
                    return;
                }
        }

        [Fact] public void Generated_fa18e_types_families_latest_and_single_type()
        {
            var s = Gen("usn_fa-18e");
            if (s == null || s.Revision < 7) return;
            var e = new Editor(s) { Year = 1990 };
            e.Clear();
            var l6 = s.Stations.First(x => x.Short == "L6"); var l7 = s.Stations.First(x => x.Short == "L7"); var l9 = s.Stations.First(x => x.Short == "L9");
            var items = CloseUp.Items(e, l6, N);
            var types = CloseUp.Types(items);
            Assert.True(types.Count > 1);
            Assert.Equal(types.OrderBy(t => CloseUp.Rank(t.Type)).Select(t => t.Type), types.Select(t => t.Type));
            Assert.Contains(types, t => t.Type == "Fuel tank");                                           // the game names the tank without a Type
            Assert.Contains(types, t => t.Type == "Land Strike" && t.Group == 1);
            var gb = types.FirstOrDefault(t => t.Type == "Guided Bomb");
            if (gb != null) Assert.False(gb.Available);                                                   // GBU-53 is 2022: none in 1990 on L6
            // single-type station: straight to the stores
            Assert.True(CloseUp.SkipTypes(CloseUp.Types(CloseUp.Items(e, l7, N))));
            // the family label shows (display only) the latest of the mission year: AIM-9M in 1990 (AIM-9X 2003 is dimmed)
            var aim9 = CloseUp.Families(CloseUp.Items(e, l9, N), "IR AAM").Single();
            Assert.Equal("AIM-9", aim9.Designation);
            Assert.Equal("usn_aim-9m", aim9.Shown.Store);
            Assert.False(aim9.Versions.Single(v => v.Store == "usn_aim-9x").Available);
            var b9m = CloseUp.StorePage(CloseUp.Items(e, l9, N), "IR AAM").Single().Buttons.Single(b => b.Store() == "usn_aim-9m");
            var r = e.PickStore(l9.Id, b9m.Family(), b9m.Store());
            Assert.True(r.Ok, r.Message);
            Assert.Equal("usn_aim-9m", e.Resolved(l9).Version);
            var older = aim9.Versions.First(v => v.Available && v.Store != "usn_aim-9m");
            Assert.True(e.PickStore(l9.Id, older.Fam.Family, older.Store).Ok);
            Assert.Equal(older.Store, e.Resolved(l9).Version);
            Assert.True(CloseUp.Types(CloseUp.Items(e, l9, N)).Single().Loaded);
            // AIM-120 (type AAM) on L7: family row "AIM-120 AMRAAM"
            var amraam = CloseUp.Families(CloseUp.Items(e, l7, N), "AAM").Single();
            Assert.Equal(("AIM-120", "AMRAAM"), (amraam.Designation, amraam.Nickname));
            var page = CloseUp.StorePage(CloseUp.Items(e, l7, N), "AAM").Single();
            Assert.True(page.Dim);                                                                        // 1990: no AIM-120 yet (B is 1994)
            Assert.All(page.Buttons, b => Assert.False(b.Enabled));
            Assert.False(CloseUp.Types(CloseUp.Items(e, l7, N)).Single().Available);
            var e10 = new Editor(s) { Year = 2010 };
            Assert.Equal("usn_aim-120c7", CloseUp.Families(CloseUp.Items(e10, l7, N), "AAM").Single().Shown.Store);
        }

        static VersionItem V(StationFamily f, string store, string name, int year, int mission, bool loaded = false, int count = 1) => new VersionItem
        {
            Fam = f, Store = store, N = GameName.Parse(name), Type = GameName.Parse(name).Type, Year = year, Count = count, Loaded = loaded,
            Why = mission < year ? "from " + year : null,
        };

        [Fact] public void Store_page_family_is_a_label_and_every_version_has_a_button()
        {
            // AV-8B+-like L1 in 1985: GBU-12 / GBU-12/B / GBU-12D (two sheet families, one designation), GBU-24 with ONE version
            var g12 = new StationFamily { Family = "gbu-12" }; var g12b = new StationFamily { Family = "gbu-12b" }; var g24 = new StationFamily { Family = "gbu-24" };
            var items = new List<VersionItem>
            {
                V(g12, "usn_gbu-12", "GBU-12,Paveway II,Guided Bomb,", 1976, 1985), V(g12b, "usn_gbu-12b", "GBU-12/B,Paveway II,Guided Bomb,", 1980, 1985, loaded: true),
                V(g12, "usn_gbu-12d", "GBU-12D,Paveway II,Guided Bomb,", 1987, 1985), V(g24, "usn_gbu-24", "GBU-24,Paveway III,Guided Bomb,", 1983, 1985),
            };
            var page = CloseUp.StorePage(items, "Guided Bomb");
            Assert.Equal(2, page.Count);
            var p12 = page[0];
            Assert.Equal(("GBU-12 Paveway II", "GBU-12 Paveway II", ""), (p12.Label, p12.Tag, p12.Note));   // hover tag: the family name only
            Assert.Equal(new[] { "GBU-12", "GBU-12/B", "GBU-12D" }, p12.Buttons.Select(b => b.Text));
            Assert.Equal(new[] { true, true, false }, p12.Buttons.Select(b => b.Enabled));                   // GBU-12D 1987: dimmed, inert
            Assert.Equal(new[] { false, true, false }, p12.Buttons.Select(b => b.Outlined));                 // the loaded one outlined
            Assert.Equal(new[] { "gbu-12", "gbu-12b", "gbu-12" }, p12.Buttons.Select(b => b.Family()));        // each loads exactly its version
            Assert.Equal("usn_gbu-12b", p12.Icon.Store);                                                     // label icon: the loaded one (display)
            Assert.False(p12.Dim);
            var p24 = page[1];
            Assert.Equal("GBU-24", p24.Buttons.Single().Text);                                               // single-version family: a button too
            Assert.True(p24.Buttons.Single().Enabled);
            // nothing on the page answers for the family as a whole: the label row has no pick, every version exactly one button
            Assert.Equal(items.Select(i => i.Store).OrderBy(x => x), page.SelectMany(x => x.Buttons).Select(b => b.Store()).OrderBy(x => x));
            Assert.DoesNotContain(typeof(StoreRow).GetFields(), f => f.FieldType == typeof(VersionButton) || f.FieldType == typeof(Action));
            // racks: the count note stays on the label
            var mer = CloseUp.StorePage(new List<VersionItem> { V(g12, "usn_gbu-12", "GBU-12,Paveway II,Guided Bomb,", 1976, 1985, count: 2) }, "Guided Bomb").Single();
            Assert.Equal("×2", mer.Note);
            Assert.Equal("GBU-12", mer.Buttons.Single().Text);
        }

        [Fact] public void Generated_store_pages_give_every_version_a_button()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int pages = 0, singles = 0;
            foreach (var file in Directory.GetFiles(dir, "*.json"))
            {
                var s = Sheet.Parse(File.ReadAllText(file));
                if (!s.Usable || s.Revision < 7) continue;
                var e = new Editor(s) { Year = 1990 };
                foreach (var st in s.Stations)
                {
                    var items = CloseUp.Items(e, st, N);
                    foreach (var t in CloseUp.Types(items))
                    {
                        var page = CloseUp.StorePage(items, t.Type);
                        var mine = items.Where(i => string.Equals(i.Type, t.Type, StringComparison.OrdinalIgnoreCase)).ToList();
                        var buttons = page.SelectMany(x => x.Buttons).ToList();
                        Assert.Equal(mine.Count, buttons.Count);
                        Assert.All(buttons, b => Assert.Equal(b.Item.Available, b.Enabled));
                        Assert.All(page, x => Assert.Equal(x.Label, x.Tag));
                        singles += page.Count(x => x.Buttons.Count == 1);
                        pages++;
                    }
                }
            }
            Assert.True(pages > 1000 && singles > 100, pages + " / " + singles);
            // F/A-18E L6 in 2010: AGM-154C and GBU-24 are one-version families with their own button; a button loads its version
            var fa = Gen("usn_fa-18e");
            if (fa == null) return;
            var ed = new Editor(fa) { Year = 2010 };
            ed.Clear();
            var l6 = fa.Stations.First(x => x.Short == "L6");
            var all = CloseUp.Items(ed, l6, N);
            var rows = CloseUp.Types(all).SelectMany(t => CloseUp.StorePage(all, t.Type)).ToList();
            var jsow = rows.Single(x => x.Buttons.Exists(b => b.Store() == "usn_agm-154c"));
            Assert.Single(jsow.Buttons);
            var gbu24 = rows.Single(x => x.Buttons.Exists(b => b.Store() == "usn_gbu-24")).Buttons.Single();
            Assert.True(ed.PickStore(l6.Id, gbu24.Family(), gbu24.Store()).Ok);
            Assert.Equal("usn_gbu-24", ed.Resolved(l6).Version);
            all = CloseUp.Items(ed, l6, N);
            var again = CloseUp.Types(all).SelectMany(t => CloseUp.StorePage(all, t.Type)).SelectMany(x => x.Buttons).ToList();
            Assert.Equal(new[] { "usn_gbu-24" }, again.Where(b => b.Outlined).Select(b => b.Store()));
        }

        // ------------------------------------------------------------------ ALM's weapon icons

        static string Dir => TestEnv.Get(TestEnv.Stations);
        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static readonly Regex Role = new Regex(@"_(asw|asuw|dual|passive|active)(?=(_\d)?$)");
        static readonly Regex Split = new Regex(@"_(aam|agm)_(sarh|arh)(?=(_\d)?$)");

        Sheet Load(string ac)
        {
            string p = Path.Combine(Dir, ac + ".json");
            if (Dir.Length == 0 || !File.Exists(p)) { _o.WriteLine(ac + ": no sheet (ALM2_STATIONS " + (Dir.Length == 0 ? "not set" : Dir) + ")"); return null; }
            return Sheet.Parse(File.ReadAllText(p));
        }
        /// every icon name the sheet gives this store: option variants, sonobuoy types, family versions
        static string[] IconsOf(Sheet sh, string store)
        {
            var got = new SortedSet<string>(StringComparer.Ordinal);
            foreach (var st in sh.Stations) foreach (var o in st.Options) foreach (var v in o.Variants) if (v.Store == store) got.Add(v.Icon);
            foreach (var t in sh.Buoys.Types) if (t.Store == store) got.Add(t.Icon);
            foreach (var f in sh.Families) foreach (var v in f.Versions) if (v.Store == store) got.Add(v.Icon);
            return got.ToArray();
        }
        static IEnumerable<string> AllIcons(Sheet sh)
        {
            foreach (var st in sh.Stations) foreach (var o in st.Options) foreach (var v in o.Variants) yield return v.Icon;
            foreach (var t in sh.Buoys.Types) yield return t.Icon;
            foreach (var f in sh.Families) foreach (var v in f.Versions) yield return v.Icon;
        }

        // ------------------------------------------------------------------ IconPick fallbacks
        [Fact]
        public void A_role_or_split_radar_icon_the_set_lacks_falls_back_to_the_generic_icon_of_the_same_era()
        {
            var have = new HashSet<string> { "medium_torpedo_1", "medium_torpedo_2", "medium_torpedo_3", "sonobuoy_2", "sonobuoy_3", "medium_aam_radar_1",
                "medium_aam_radar_2", "medium_aam_radar_3", "large_agm_radar_2", "small_aam_ir_2", "pod_generic" };
            Func<string, bool> ex = have.Contains;
            Assert.Equal("medium_torpedo_3", IconPick.For("medium_torpedo_asw_3", "torpedo", ex));      // role -> generic, same era
            Assert.Equal("medium_torpedo_2", IconPick.For("medium_torpedo_asuw_2", "torpedo", ex));
            Assert.Equal("medium_torpedo_1", IconPick.For("medium_torpedo_dual_1", "torpedo", ex));
            Assert.Equal("sonobuoy_2", IconPick.For("sonobuoy_active_2", "sonobuoy", ex));              // buoy type -> generic, same era
            Assert.Equal("sonobuoy_3", IconPick.For("sonobuoy_passive_3", "sonobuoy", ex));
            Assert.Equal("sonobuoy_2", IconPick.For("sonobuoy_passive_1", "sonobuoy", ex));             // no generic of that era: another era of it
            Assert.Equal("medium_aam_radar_2", IconPick.For("medium_aam_sarh_2", "missile", ex));       // split radar -> radar, same era
            Assert.Equal("medium_aam_radar_1", IconPick.For("medium_aam_arh_1", "missile", ex));
            Assert.Equal("large_agm_radar_2", IconPick.For("large_agm_arh_2", "missile", ex));
            Assert.Equal("large_agm_radar_2", IconPick.For("large_agm_sarh_3", "missile", ex));         // ... of another era
            Assert.Equal("small_aam_ir_2", IconPick.For("small_aam_ir_2", "missile", ex));              // a grade needs no name of its own
            Assert.Equal("medium_aam_radar_2", IconPick.For("small_agm_sarh_3", "missile", ex));        // nothing of its kind: the store type's icon
            Assert.Null(IconPick.For("sonobuoy_active_2", "sonobuoy", n => false));                     // no icons at all: the text label

            var full = new HashSet<string>(have) { "medium_torpedo_asw_3", "medium_torpedo_asw_2", "sonobuoy_active_2", "medium_aam_sarh_2" };
            Func<string, bool> fx = full.Contains;
            Assert.Equal("medium_torpedo_asw_3", IconPick.For("medium_torpedo_asw_3", "torpedo", fx));  // the installed name wins
            Assert.Equal("sonobuoy_active_2", IconPick.For("sonobuoy_active_2", "sonobuoy", fx));
            Assert.Equal("medium_aam_sarh_2", IconPick.For("medium_aam_sarh_2", "missile", fx));
            Assert.Equal("medium_torpedo_1", IconPick.For("medium_torpedo_asw_1", "torpedo", fx));      // the generic of the SAME era before the role icon of another
            var roleOnly = new HashSet<string> { "medium_torpedo_asw_2", "pod_generic" };
            Assert.Equal("medium_torpedo_asw_2", IconPick.For("medium_torpedo_asw_3", "torpedo", roleOnly.Contains));   // no generic: the role icon of another era
        }

        [Fact]
        public void The_shipped_set_has_294_icons_and_each_role_or_split_name_has_a_generic_name_of_the_same_era()
        {
            string dir = Path.Combine(Here(), "..", "dist", "ui", "loadout_icons");
            Assert.True(Directory.Exists(dir), "no " + dir);
            var names = Directory.GetFiles(dir, "*.png").Select(Path.GetFileNameWithoutExtension).ToList();
            Assert.Equal(294, names.Count);
            Assert.Equal(names.Count, Directory.GetFiles(dir).Length);                                  // nothing but the pictures
            foreach (var n in names)
            {
                Assert.Equal(n.ToLowerInvariant(), n);
                var b = new byte[26];
                using (var fs = File.OpenRead(Path.Combine(dir, n + ".png"))) Assert.Equal(26, fs.Read(b, 0, 26));
                Assert.Equal(new byte[] { 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A }, b.Take(8).ToArray());      // PNG
                Assert.Equal((100, 100, 8, 6), ((b[16] << 24) | (b[17] << 16) | (b[18] << 8) | b[19], (b[20] << 24) | (b[21] << 16) | (b[22] << 8) | b[23], (int)b[24], (int)b[25]));   // 100 x 100, 8-bit RGBA
            }
            var roleOrSplit = names.Where(n => Role.IsMatch(n) || Split.IsMatch(n)).ToList();
            var generics = new HashSet<string>(names.Except(roleOrSplit));
            Assert.Equal(51, roleOrSplit.Count); Assert.Equal(243, generics.Count);                                // 15 role / type names + 36 split-radar names
            foreach (var n in roleOrSplit)
            {
                string generic = Split.Replace(Role.Replace(n, ""), "_$1_radar");
                Assert.Contains(generic, generics);                                                          // e.g. medium_torpedo_asw_3 -> medium_torpedo_3
                Assert.Equal(n[n.Length - 1], generic[generic.Length - 1]);                             // the same era
                Assert.Equal(generic, IconPick.For(n, "", generics.Contains));                               // what a folder with only the 243 generic names shows
                Assert.Equal(n, IconPick.For(n, "", names.Contains));
            }
            foreach (var n in generics) Assert.Equal(n, IconPick.For(n, "", generics.Contains));
            foreach (var t in new[] { "missile", "bomb", "torpedo", "airdepthcharge", "aerialrocket", "fueltank", "sonobuoy", "container", "paratrooper" })
                Assert.NotNull(IconPick.For("", t, names.Contains));                                    // every store type has its generic icon
        }

        // ------------------------------------------------------------------ icon names on known stores (the installed sheets)
        [Fact]
        public void Known_stores_carry_the_split_radar_aspect_grade_role_and_buoy_type_names()
        {
            var f14 = Load("usn_f-14a"); var f4 = Load("usaf_f-4e"); var sh60 = Load("usn_sh-60b");
            if (f14 == null || f4 == null || sh60 == null) return;
            Assert.Equal(new[] { "medium_aam_sarh_3" }, IconsOf(f14, "usn_aim-7m"));        // AIM-7M: semi-active radar homing
            Assert.Equal(new[] { "large_aam_arh_2" }, IconsOf(f14, "usn_aim-54a"));         // AIM-54A: active radar homing
            Assert.Equal(new[] { "small_aam_ir_2" }, IconsOf(f14, "usn_aim-9h"));           // rear aspect only: grade 2
            Assert.Equal(new[] { "small_aam_ir_3" }, IconsOf(f14, "usn_aim-9l"));           // all aspect: grade 3
            Assert.Equal(new[] { "small_aam_ir_2" }, IconsOf(f4, "usaf_aim-9p"));           // AIM-9P: rear aspect only, grade 2 (its year alone would give 3)
            Assert.Equal(new[] { "small_aam_ir_1" }, IconsOf(f4, "usn_aim-9b"));            // rear aspect only, before 1965: grade 1
            Assert.Equal(new[] { "medium_torpedo_asw_2" }, IconsOf(sh60, "usn_mk46_air"));  // Mk 46: anti-submarine
            Assert.Equal(new[] { "sonobuoy_passive_2" }, IconsOf(sh60, "usn_ssq-53"));      // DIFAR: passive
            Assert.Equal(new[] { "sonobuoy_active_3" }, IconsOf(sh60, "usn_ssq-62"));       // DICASS: active
        }

        [Fact]
        public void No_sheet_keeps_a_torpedo_or_sonobuoy_icon_without_its_role_or_type()
        {
            if (Dir.Length == 0 || !Directory.Exists(Dir)) { _o.WriteLine("sheets not checked: ALM2_STATIONS not set"); return; }
            var plain = new Regex(@"^(medium_torpedo|sonobuoy)(_\d)?$");
            int n = 0;
            foreach (var p in Directory.GetFiles(Dir, "*.json"))
            {
                var sh = Sheet.Parse(File.ReadAllText(p)); n++;
                foreach (var icon in AllIcons(sh)) Assert.False(plain.IsMatch(icon), Path.GetFileName(p) + ": " + icon);
            }
            Assert.True(n >= 459, n + " sheets");
            _o.WriteLine(n + " sheets: no torpedo or sonobuoy icon without a role / type");
        }
    }
}
