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
    /// ALM's names file (plugin/data/store_names_alm.ini, shipped as ui/store_names_alm.ini). Store names: raw or wrong names
    /// fixed, bombs as officially designated, the precedence ALM > game > sheet label, names per aircraft ("aircraft/store"
    /// lines). Rack names ([Racks]): every raw rack / group / container label of the installed sheets reads as a real rack
    /// ("TwinMk83" -> "BRU-33", "KB4410" -> "MW-1", the Tu-4's cassette holders). Stores one station would show under one name
    /// get distinct names. Sheet-wide tests use ALM2_STATIONS (they return without it) and the game's merged English names of
    /// the dev setup (tests/data/game_names.tsv); ALM_REPORT = a folder for the review lists. In the "Installed stores"
    /// collection, with the other tests that set the static Rules.Installed.
    [Collection("Installed stores")]
    public class StoreNameTests
    {
        readonly ITestOutputHelper _o;
        public StoreNameTests(ITestOutputHelper o) { _o = o; }

        static string Dir => TestEnv.Get(TestEnv.Stations);
        static bool HaveSheets => Dir.Length > 0 && Directory.Exists(Dir);
        static string Report => TestEnv.Get(TestEnv.Report);

        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static string NamesFile => Path.Combine(Here(), "..", "data", StoreNames.FileName);
        static readonly Lazy<StoreNames> AlmTable = new Lazy<StoreNames>(() => StoreNames.Load(NamesFile));
        static StoreNames Alm => AlmTable.Value;

        static readonly Lazy<Dictionary<string, GameName>> GameTable = new Lazy<Dictionary<string, GameName>>(() =>
        {
            var d = new Dictionary<string, GameName>(StringComparer.OrdinalIgnoreCase);
            foreach (var line in File.ReadAllLines(Path.Combine(Here(), "data", "game_names.tsv"), Encoding.UTF8))
            {
                if (line.StartsWith("#", StringComparison.Ordinal)) continue;
                var a = line.Split('\t');
                if (a.Length >= 2 && a[0].Length > 0) d[a[0]] = GameName.Parse(a[1]);
            }
            return d;
        });
        static GameName Game(string store) => GameTable.Value.TryGetValue(store ?? "", out var g) ? g : null;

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

        // ------------------------------------------------------------------ store names

        [Fact] public void The_names_file_reads_cleanly()
        {
            Assert.True(File.Exists(NamesFile), NamesFile);
            Assert.Empty(Alm.Problems);
            Assert.True(Alm.Count >= 200, Alm.Count.ToString());
            Assert.All(Alm.Entries, e => Assert.False(string.IsNullOrWhiteSpace(e.Name), e.Store));
            Assert.All(Alm.Entries, e => Assert.DoesNotContain(e.Store, Alm.Entries.Where(x => x != e).Select(x => x.Store)));
            // parsing: comments, sections, a trailing comment, "Name, Nickname, Type", a missing name, a key twice
            var t = StoreNames.Parse("; c\n# c\n// c\n[StoreNames]\nx_one = One ; why\nx_two = Two, Nick, Bomb\nx_bad =\nnokey\nX_ONE = Again\n");
            Assert.Equal(2, t.Count); Assert.Equal(3, t.Problems.Count);
            Assert.Equal("One", t.Find("X_one").Name); Assert.Equal("", t.Find("x_one").Nickname);
            Assert.Equal("Nick", t.Find("x_two").Nickname); Assert.Equal("Bomb", t.Find("x_two").Type);
            Assert.Empty(StoreNames.Load(Path.Combine(Here(), "no_such_file.ini")).Entries);
        }

        [Fact] public void Gripen_RB74_and_Mi24D_UB32()
        {
            Assert.Equal("RB 74", CloseUp.Named(null, null, null, "mr_gripen_rb74", Alm).Name);
            Assert.Equal("RB 74", CloseUp.Named(null, null, null, "MR_GRIPEN_RB74", Alm).Name);       // ids are case-insensitive
            Assert.Equal("Sidewinder", CloseUp.Named(null, null, null, "mr_gripen_rb74", Alm).Nickname);
            Assert.Equal("UB-32", CloseUp.Named(null, null, null, "sov_mi24d_ub32", Alm).Name);
            Assert.Equal("B-8M1", CloseUp.Named(null, null, null, "wp_b8m-1", Alm).Name);
            Assert.Equal("UPK-23-250", CloseUp.Named(null, null, null, "wp_upk_23-250", Alm).Name);
            Assert.Equal("Pod", CloseUp.Named(null, null, new StationFamily { Type = "container" }, "sov_mi24d_ub32", Alm).Type);   // the sheet's type stays
        }

        [Fact] public void US_Mk_80_series_reads_as_the_Navy_designates_it()
        {
            var form = new Regex(@"^MK 8[1-4]( Snakeye| AIR)?$");
            foreach (var s in new[] { "usn_mk-81", "usn_mk-82", "usn_mk-82_snakeye", "usn_mk-83", "usn_mk-84", "usn_bsu-49" })
            {
                var g = CloseUp.Named(Game(s), null, null, s, Alm);
                Assert.Matches(form, g.Name);
                Assert.Equal("", g.Nickname);
            }
            Assert.Equal("MK 82", CloseUp.Named(GameName.Parse("Mk-82,,Bomb"), null, null, "usn_mk-82", Alm).Name);   // the base game's spelling
            Assert.Equal("MK 82 Snakeye", CloseUp.Named(Game("usn_mk-82_snakeye"), null, null, "usn_mk-82_snakeye", Alm).Name);
            Assert.Equal("MK 82 AIR", CloseUp.Named(Game("usn_bsu-49"), null, null, "usn_bsu-49", Alm).Name);
            Assert.Equal("Retarded Bomb", CloseUp.Named(Game("usn_bsu-49"), null, null, "usn_bsu-49", Alm).Type);   // ALM's short type, not the game's sentence
            Assert.Equal("MK 82", CloseUp.Designation("MK 82 Snakeye"));                                    // one family row with MK 82
            Assert.Equal("MK 46", CloseUp.Designation("MK 46 Mod 5"));
            Assert.Equal("Mk-82", CloseUp.Designation("Mk-82"));
            // a sample of the other nations' formats
            Assert.Equal("OFAB-100-120", CloseUp.Named(Game("wp_fab-100"), null, null, "wp_fab-100", Alm).Name);
            Assert.Equal("FAB-500 M-62", CloseUp.Named(Game("wp_fab-500"), null, null, "wp_fab-500", Alm).Name);
            Assert.Equal("SAMP Type 25", CloseUp.Named(Game("fr_samp_t25"), null, null, "fr_samp_t25", Alm).Name);
            Assert.Equal("1000 lb MC Mk 13", CloseUp.Named(Game("rn_mk13_1000lb"), null, null, "rn_mk13_1000lb", Alm).Name);
            Assert.Equal("Type 250-3", CloseUp.Named(Game("pla_type-3-250"), null, null, "pla_type-3-250", Alm).Name);
            Assert.Equal("m/71", CloseUp.Named(null, null, null, "mr_viggen_m71", Alm).Name);          // 2.0.5: the Swedish short names (Brikan 2026-12-13)
            Assert.Equal("BK 90", CloseUp.Named(null, null, null, "mr_gripen_bk90", Alm).Name);
        }

        [Fact] public void Precedence_ALM_then_game_then_sheet_label()
        {
            var s = Sheet.Parse("{'format':2,'revision':11,'aircraft':'t','stations':[],'families':[{'id':'fam','type':'container','versions':[{'store':'x_pod','label':'X_POD_LABEL','type':'container'},{'store':'y_pod','label':'Y-POD','type':'container'}]}],'conflicts':[],'parts':[],'presets':[]}".Replace('\'', '"'));
            var f = new StationFamily { Family = "fam", Type = "container" };
            var t = StoreNames.Parse("x_pod = X-1, Nick\nz_gun = Z-9, , Gun Pod");
            Assert.Equal("X-1", CloseUp.Named(GameName.Parse("Game X,Gn,Pod"), s, f, "x_pod", t).Name);       // (1) over (2)
            Assert.Equal("Nick", CloseUp.Named(GameName.Parse("Game X,Gn,Pod"), s, f, "x_pod", t).Nickname);
            Assert.Equal("Pod", CloseUp.Named(GameName.Parse("Game X,Gn,Pod"), s, f, "x_pod", t).Type);        // no type in the entry: the game's
            Assert.Equal("X-1", CloseUp.Named(null, s, f, "x_pod", t).Name);                                   // (1) over (3)
            Assert.Equal("Game Y", CloseUp.Named(GameName.Parse("Game Y,,Pod"), s, f, "y_pod", t).Name);        // (2) over (3)
            Assert.Equal("Y-POD", CloseUp.Named(null, s, f, "y_pod", t).Name);                                 // (3)
            Assert.Equal("Y-POD", CloseUp.Named(null, s, null, "y_pod", t).Name);                              // (3) outside the family too
            Assert.Equal("Z-9", CloseUp.Named(null, null, null, "z_gun", t).Name);
            Assert.Equal("Gun Pod", CloseUp.Named(GameName.Parse("Z,,Broken type sentence"), null, null, "z_gun", t).Type);   // an entry's type wins
            Assert.Equal("GAME X", CloseUp.Named(GameName.Parse("GAME X"), s, f, "x_pod", new StoreNames()).Name);   // an empty table: the game's
            Assert.Equal("GRIPEN_RB74", CloseUp.Named(null, null, null, "mr_gripen_rb74", new StoreNames()).Name);   // no names: the id's label
            var g = new StoreNames().Apply("x_pod", null); Assert.Null(g);
            Assert.True(t.Apply("x_pod", null).Found);
            // rack labels that are store ids read as names
            Assert.Equal("4-bomb rack", CloseUp.CarriageText("rack", "mr_viggen_m71_rack4", Alm));
            Assert.Equal("MBD3-U6-68", CloseUp.CarriageText("rack", "mbd_pyl_ofab-100", Alm));
            Assert.Equal("RPK-10", CloseUp.CarriageText("rack", "RPK-10", Alm));
            Assert.Equal("MER-5E", CloseUp.CarriageText("MER", "MER-5E", Alm));
            Assert.Equal("on the pylon", CloseUp.CarriageText("pylon", "mr_viggen_m71_rack4", Alm));
        }

        // ------------------------------------------------------------------ every store of the installed sheets

        /// The real designations that look like ids (all capitals or letters + digits): allowed as they are.
        static readonly HashSet<string> Allowed = new HashSet<string>(StringComparer.Ordinal) { "TALIOS", "LITENING", "BL755", "BBM2", "CRV7", "CC420", "MU90", "PGM500", "PGM2000", "Supply", "Vehicle" };
        static readonly Regex Cjk = new Regex(@"[　-鿿＀-￯]");

        /// Why a shown name is raw (an internal id, a file stem, empty, a sentence, characters the UI font has no glyphs for); null = fine.
        static string Raw(string name, string store)
        {
            string n = (name ?? "").Trim();
            if (n.Length == 0) return "empty";
            if (Allowed.Contains(n)) return null;
            if (n.Contains('_')) return "underscore";
            if (Cjk.IsMatch(n)) return "CJK";
            if (n.Length > 40) return "a sentence";
            if (string.Equals(n, store, StringComparison.OrdinalIgnoreCase)) return "the store id";
            if (Regex.IsMatch(n, @"^[A-Z]{6,}$")) return "an upper-case id";
            if (Regex.IsMatch(n, @"^[A-Z]{2,}\d+[A-Z]*$")) return "id-like";
            return null;
        }

        static IEnumerable<string> StoresOf(Sheet sh)
        {
            foreach (var f in sh.Families) foreach (var v in f.Versions) yield return v.Store;
            foreach (var st in sh.Stations)
            {
                foreach (var fm in st.Families) { foreach (var v in fm.Versions) yield return v; if (!string.IsNullOrEmpty(fm.Default)) yield return fm.Default; }
                foreach (var o in st.Options) foreach (var v in o.Variants) { yield return v.Store; yield return v.Round; }
                foreach (var o in st.Options) if (o.Companion != null) yield return o.Companion.Store;   // a launcher / adapter that comes with its store (MiG-23 / 27 wp_ua)
            }
            foreach (var t in sh.Buoys.Types) yield return t.Store;
            foreach (var p in sh.Layout.Pods) foreach (var c in p.Choices) yield return c.Store;
        }

        [Fact] public void Every_store_of_the_installed_sheets_has_a_proper_name()
        {
            if (!HaveSheets) return;
            var seen = new SortedDictionary<string, (string name, string nick, string type, string from)>(StringComparer.OrdinalIgnoreCase);
            var bad = new List<string>();
            foreach (var (ac, sh) in AllSheets())
                foreach (var s in StoresOf(sh).Where(x => !string.IsNullOrEmpty(x)).Distinct(StringComparer.OrdinalIgnoreCase))
                {
                    if (seen.ContainsKey(s)) continue;
                    var game = Game(s);
                    var g = CloseUp.Named(game, sh, null, s, Alm);
                    string from = Alm.Find(s) != null ? "ALM" : game != null && game.Found ? "game" : "sheet";
                    seen[s] = (g.Name, g.Nickname, g.Type, from);
                    string why = Raw(g.Name, s) ?? (g.Nickname.Length > 0 && (g.Nickname.Contains('_') || Cjk.IsMatch(g.Nickname) || g.Nickname.Length > 40) ? "nickname" : null)
                                 ?? (Cjk.IsMatch(g.Type) || g.Type.Length > 30 ? "type" : null);
                    if (why != null) bad.Add(ac + ": " + s + " -> '" + g.Name + "' / '" + g.Nickname + "' / '" + g.Type + "' (" + why + ")");
                }
            _o.WriteLine(seen.Count + " stores: " + seen.Values.Count(v => v.from == "ALM") + " ALM, " + seen.Values.Count(v => v.from == "game") + " game, " + seen.Values.Count(v => v.from == "sheet") + " sheet label");
            foreach (var b in bad.Take(40)) _o.WriteLine("raw: " + b);
            if (Report.Length > 0)
                File.WriteAllLines(Path.Combine(Report, "store_names.tsv"), seen.Select(kv => kv.Key + "\t" + kv.Value.name + "\t" + kv.Value.nick + "\t" + kv.Value.type + "\t" + kv.Value.from));
            Assert.Empty(bad);
            // every entry of the file names a store of the installed sheets
            Assert.Empty(Alm.Entries.Where(e => !seen.ContainsKey(e.Store) && e.Store != "usn_bsu-49").Select(e => e.Store));   // usn_bsu-49: in no mod since the 2026-12 updates, its name stays
            Assert.True(seen.Count > 600);
        }

        /// Brikan, 2026-12-29 ("have AIM-9 missiles in multiple categories, aside for the AIM-9C, which is radar guided"): mods name every
        /// air-to-air missile "AAM", the base game "IR AAM" / "SARH AAM" / "AR AAM", so one family stood under two type buttons.
        [Fact] public void An_air_to_air_missile_is_typed_by_its_guidance()
        {
            if (!HaveSheets) return;
            var bad = new SortedSet<string>(StringComparer.Ordinal); var nines = new SortedDictionary<string, string>(StringComparer.Ordinal); int n = 0;
            foreach (var (ac, sh) in AllSheets())
                foreach (var st in sh.Stations) foreach (var f in st.Families) foreach (var s in f.Versions)
                {
                    string icon = sh.FindSheetFamily(f.Family)?.Find(s)?.Icon ?? "";
                    var g = CloseUp.Named(Game(s), sh, f, s, Alm);
                    if (Regex.IsMatch(g.Name, @"^AIM-9[A-Z]")) nines[s] = g.Type;
                    if (!icon.Contains("_aam_")) continue;
                    n++;
                    string want = icon.Contains("_aam_ir") ? "IR AAM" : icon.Contains("_aam_sarh") ? "SARH AAM" : icon.Contains("_aam_arh") ? "AR AAM" : "BR AAM";      // the generic icon: today only the laser-guided Starstreak
                    if (s == "usaf_air-2a") want = "Genie";           // an unguided rocket; its mod's file only simulates a guidance
                    if (g.Type != want) bad.Add(s + " " + g.Name + ": '" + g.Type + "', not " + want);
                }
            _o.WriteLine(n + " places; AIM-9: " + string.Join(", ", nines.Select(k => k.Key + " " + k.Value)));
            foreach (var b in bad) _o.WriteLine("type: " + b);
            Assert.True(n > 1000, n + " places");
            Assert.Empty(bad);
            Assert.True(nines.Count >= 16, nines.Count + " AIM-9 stores");
            var ah = Load("raac_ah_mk_1");
            if (ah != null) Assert.Equal("BR AAM", CloseUp.Named(Game("rn_starstreak_air"), ah, null, "rn_starstreak_air", Alm).Type);
            Assert.All(nines, k => Assert.Equal(k.Key == "usn_aim-9c" ? "SARH AAM" : "IR AAM", k.Value));
        }

        [Fact] public void The_GRIPEN_RB74_example_resolves_on_its_installed_sheet()
        {
            if (!HaveSheets) return;
            string f = Path.Combine(Dir, "mr_gripen_jas39c.json");
            if (!File.Exists(f)) return;
            var sh = Sheet.Parse(File.ReadAllText(f));
            var st = sh.Stations.First(x => x.Families.Any(fm => fm.Versions.Contains("mr_gripen_rb74")));
            var fam = st.Families.First(fm => fm.Versions.Contains("mr_gripen_rb74"));
            Assert.Equal("RB 74", CloseUp.Named(Game("mr_gripen_rb74"), sh, fam, "mr_gripen_rb74", Alm).Name);
            Assert.Equal("GRIPEN_RB74", CloseUp.Named(Game("mr_gripen_rb74"), sh, fam, "mr_gripen_rb74", new StoreNames()).Name);   // without ALM's names: the sheet's raw label
        }

        // ------------------------------------------------------------------ rack names

        /// A rack name that is still an internal label: underscores, joined words, letters glued to digits ("KB4410", "LAU7"), a count
        /// prefix ("18TYPE500II"), a multiplier ("PL-15x2"), a trailing code ("500-3CH"), a digit before a word ("APU-60-2Left").
        static readonly Regex RawRack = new Regex(@"_|[a-z][A-Z]|^[A-Za-z]{2,}\d|^\d+[A-Za-z]|\dx\d|\d[A-Z]{2,}$|\d[A-Z][a-z]");
        static readonly HashSet<string> RackAllowed = new HashSet<string>(StringComparer.Ordinal) { "2P32M-K-4V", "AGML III", "Chinese triple bomb rack", "J-10 twin bomb rack", "BRU-61/A", "Balk A", "Balk B", "MBD3-U6-68", "MBD3-U2T-1", "MBD2-67U", "MBD3-U6-68 on pylon",
            "KD4-248", "KD4-546A", "KD3-547", "KD4-546A + KD3-246A", "KD3-547 + SD3-248" };   // the Tu-4's cassette holders (Soviet designations)
        static bool RawName(string n) => !string.IsNullOrEmpty(n) && !RackAllowed.Contains(n) && RawRack.IsMatch(n);

        [Fact] public void The_rack_section_reads_cleanly_and_names_racks()
        {
            Assert.Empty(Alm.Problems);
            Assert.True(Alm.RackCount >= 100, Alm.RackCount.ToString());
            Assert.All(Alm.RackEntries, e => Assert.False(RawName(e.Name), e.Store + " = " + e.Name));
            Assert.Equal("BRU-33", CloseUp.CarriageText("rack", "TwinMk83", Alm, "usn_fa-18a"));
            Assert.Equal("MW-1", CloseUp.CarriageText("rack", "KB4410", Alm, "am_tornado_ids"));                  // a prefix entry
            Assert.Equal("bomb clip", CloseUp.RackName("MK82_Clip", "usaf_b-52d", Alm));
            Assert.Equal("M299", CloseUp.CarriageText("rack", "AGM114Up", Alm, "adf_ah-64e"));
            Assert.Equal("M272", CloseUp.CarriageText("rack", "AGM114", Alm, "usmc_ah-1w"));                     // an aircraft's own entry
            Assert.Equal("M299", CloseUp.CarriageText("rack", "AGM114", Alm, "bw_ec_665_had-e"));
            Assert.Equal("Chinese twin bomb rack", CloseUp.RackName("S-8", "plaaf_j-11b", Alm));
            Assert.Equal("MBD3-U2T-1", CloseUp.RackName("S-8", "plaaf_j-11", Alm));
            Assert.Equal("APU-60-II", CloseUp.RackName("APU-60-2Left", "wp_mig-21bis", Alm));
            Assert.Equal("4-bomb rack", CloseUp.CarriageText("rack", "mr_viggen_m71_rack4", Alm));               // a store entry names a rack label too
            Assert.Equal("TER", CloseUp.CarriageText("TER", "TER", Alm));
            Assert.Equal("on the pylon", CloseUp.CarriageText("pylon", "LAU3Wing", Alm));
            Assert.Equal("pylon", CloseUp.RackName("LAU3Wing", "jasdf_f-1", Alm));
            Assert.Equal("Odd_Label", CloseUp.RackName("Odd_Label", null, Alm));                                 // no entry: the label itself
            // parsing: exact, aircraft/label, prefix (longest wins), a name with a comma, problems
            var t = StoreNames.Parse("[Racks]\nA = Alpha ; x\nac1/A = Alpha One\nKB* = Short\nKB44* = Long\nC = One, two\nA = again\n* = none\n[Distinct]\nm = b ; why\n[StoreNames]\nx_s = Store X\n");
            Assert.Equal("Alpha", t.RackLabel("A", "ac2")); Assert.Equal("Alpha One", t.RackLabel("A", "ac1"));
            Assert.Equal("Long", t.RackLabel("KB4410")); Assert.Equal("Short", t.RackLabel("KB12"));
            Assert.Equal("One, two", t.RackLabel("C")); Assert.Equal("Store X", t.RackLabel("x_s"));
            Assert.True(t.Distinct("m", "b")); Assert.False(t.Distinct("b", "m"));
            Assert.Equal(2, t.Problems.Count); Assert.Equal(1, t.Count);
        }

        [Fact] public void No_carriage_or_status_text_shows_a_raw_label_on_the_installed_sheets()
        {
            if (!HaveSheets) return;
            var seen = new SortedDictionary<string, string>(StringComparer.Ordinal);
            var bad = new List<string>();
            int texts = 0;
            foreach (var (ac, sh) in AllSheets())
                foreach (var st in sh.Stations)
                {
                    var labels = new List<(string Carriage, string Label)>();
                    foreach (var f in st.Families) foreach (var c in f.Counts) if (c.RackLabel.Length > 0) labels.Add((Picking.CarriageOf(c.Carriage, c.Rack, st.IsBay), c.RackLabel));
                    foreach (var o in st.Options) if (!o.IsEmpty && o.RackLabel.Length > 0) labels.Add((Picking.CarriageOf("", o.Rack, st.IsBay), o.RackLabel));
                    foreach (var (car, label) in labels.Distinct())
                    {
                        string carriage = CloseUp.CarriageText(car, label, Alm, sh.Aircraft);     // the count stepper / "Loaded: ... (carriage)"
                        string status = CloseUp.RackName(label, sh.Aircraft, Alm);               // the status line's " on <rack>"
                        texts += 2;
                        seen[label] = status;
                        if (RawName(carriage) || RawName(status)) bad.Add(ac + " " + st.Id + ": " + label + " -> '" + carriage + "' / 'on " + status + "'");
                    }
                }
            _o.WriteLine(seen.Count + " labels, " + texts + " texts; " + seen.Count(kv => kv.Key != kv.Value) + " renamed");
            foreach (var b in bad.Take(30)) _o.WriteLine("raw: " + b);
            if (Report.Length > 0) File.WriteAllLines(Path.Combine(Report, "rack_labels.tsv"), seen.Select(kv => kv.Key + "\t" + kv.Value));
            Assert.Empty(bad);
            Assert.True(seen.Count > 200);
        }

        // ------------------------------------------------------------------ distinct names

        [Fact] public void The_same_name_stores_have_distinct_names()
        {
            string N(string s) => CloseUp.Named(Game(s), null, null, s, Alm).Name;
            Assert.Equal("AGM-88B Block II", N("usn_agm-88b")); Assert.Equal("AGM-88B Block IIIA", N("usn_agm-88b_blk3a"));
            Assert.Equal("AGM-88", CloseUp.Designation(N("usn_agm-88b_blk3a")));                   // one family row with the other AGM-88s
            Assert.Equal("AS.34 Kormoran", N("am_as34")); Assert.Equal("AS.34 Kormoran 2", N("am_as34_2"));
            Assert.Equal("PL-15", N("plaaf_pl-15")); Assert.Equal("PL-15 (clipped fins)", N("plaaf_pl-15_s"));
            Assert.Equal("YJ-91 (L-111)", N("plaaf_yj-91_l111")); Assert.Equal("YJ-91 (L-113)", N("plaaf_yj-91_l113"));
            Assert.Equal("Kh-35", N("su_as-20")); Assert.Equal("Kh-35U", N("su_kh-35"));
            Assert.Equal("MK 54 M0", N("usn_mk54_air")); Assert.Equal("MK 54 Depth Bomb", N("usn_mk54_dc"));
            Assert.Equal("Depth Bomb", CloseUp.Named(Game("usn_mk54_dc"), null, null, "usn_mk54_dc", Alm).Type);   // the game's type stays
            Assert.Equal("1135 l. Droptank (left)", N("spa_av-8b_tank_left"));
            Assert.Equal("MK 46 M5", N("usn_mk46_5_air")); Assert.Equal("MK 46 M5", N("usn_mk46_mod5_air"));    // the same weapon: hidden, not renamed
        }

        /// 2.0.5: Brikan's decision cards of 2026-12-13 - real designations; each store keeps the game's nickname and type except where noted.
        [Fact] public void The_real_designations_of_the_2026_12_13_cards()
        {
            (string Store, string Name, string Nick, string Type)[] want =
            {
                ("wp_aa-10a", "R-27R", "Alamo", "AAM"), ("wp_aa-10b", "R-27T", "Alamo", "AAM"), ("wp_aa-10c", "R-27ER", "Alamo", "AAM"), ("wp_aa-10d", "R-27ET", "Alamo", "AAM"),
                ("wp_aa-13", "R-37", "Axehead", "AAM"), ("wp_as-27", "Kh-41", "Moskit", "ASM"), ("wp_as-2", "K-10S", "", "ASM"),
                ("fr_am-39", "AM-39 B1", "Exocet", "ASM"), ("usn_mk54_air", "MK 54 M0", "LHT", "ASW Torpedo"), ("wp_fab-250", "FAB-250 M-62", "", "Bomb"),
                ("knm_penguin_mk2", "Penguin Mk 2", "", "ASM"),
                // 2.0.5, Brikan's master-list review 2026-12-13: Soviet designations, torpedo "M" numbers, Swedish short names, US guided bombs with /B
                ("wp_aa-8a", "R-60", "", "AAM"), ("wp_aa-7b", "R-23T", "", "AAM"), ("wp_aa-7a", "R-23R", "", "AAM"), ("wp_as-4c", "Kh-22P", "Burya", "ARM"),
                ("wp_kh-66", "Kh-66", "", "AGM"), ("wp_as-4", "Kh-22PG", "Burya", "ASM"), ("wp_as-7", "Kh-23", "Grom", "ASM"), ("wp_as-4b", "Kh-22PSI", "Burya", "Land Attack"),
                ("fr_super-530f", "Super 530F", "", "AAM"), ("plaaf_wz-8", "WZ-8 Recon Drone", "", "Surface Reconnaissance"),
                ("usn_mk46_air", "MK 46 M2", "", "ASW Torpedo"), ("usn_mk46_5_air", "MK 46 M5", "NEARTIP", "ASW/ASuW Torpedo"), ("usn_mk46_mod5_air", "MK 46 M5", "NEARTIP", "ASW/ASuW Torpedo"),
                ("usn_mk54_2_air", "MK 54 M2", "LHT", "ASuW/ASW Torpedo"), ("rn_stingray_mod0_air", "Stingray M0", "", "ASW Torpedo"), ("rn_stingray_mod1_air", "Stingray M1", "", "ASW Torpedo"),
                ("mm_a244s_mod1_air", "A.244/S M1", "", "ASW Torpedo"), ("spa_mk43_mod3_air", "Mk-43 M3", "", "ASW Torpedo"), ("usn_mk44_air", "MK 44", "Mod 3", "ASW Torpedo"), ("wp_at-2", "AT-2M", "", "ASW Torpedo"),
                ("swe_sb47", "sb m/47", "", "*"), ("swe_sb61", "sb m/61", "", "*"), ("mr_viggen_m71", "m/71", "", "*"), ("swe_ls_rak145", "psrak m/49B", "", "*"),
                ("swe_ls_srak15", "srak m/51", "", "*"), ("mr_viggen_m70", "13.5 cm m/70", "", "*"), ("swe_ls_rak180", "hpsrak m/49B", "", "*"),
                ("usn_gbu-10", "GBU-10/B", "Paveway II", "Guided Bomb"), ("usn_gbu-12", "GBU-12/B", "Paveway II", "Guided Bomb"), ("usn_gbu-16", "GBU-16/B", "Paveway II", "Guided Bomb"),
                ("usn_gbu-12d", "GBU-12D", "", "Guided Bomb"), ("usn_walleye2", "AGM-62B", "Walleye II", "Guided Bomb"), ("mr_gripen_gbu39", "GBU-39/B", "SDB", "*"),
                ("usn_lau-3a", "LAU-3/A", "", "*"),
            };
            foreach (var w in want)
            {
                var n = CloseUp.Named(Game(w.Store), null, null, w.Store, Alm);
                Assert.Equal(w.Name, n.Name); Assert.Equal(w.Nick, n.Nickname); if (w.Type != "*") Assert.Equal(w.Type, n.Type);   // "*": the type is the game file's, not in the dev name table
            }
            Assert.Equal("Kh-58", CloseUp.Named(Game("wp_as-11"), null, null, "wp_as-11", Alm).Name);     // the base game's Kh-58 and the mod's AS-11A keep their names
            Assert.Equal("AS-11A", CloseUp.Named(Game("wp_as-11a"), null, null, "wp_as-11a", Alm).Name);
            Assert.Equal("R-27ET", CloseUp.Named(Game("su_aa-10d"), null, null, "su_aa-10d", Alm).Name);   // the Su-27 mod's copy: same name, now hidden behind wp_aa-10d on the Su-27SM
            Assert.Equal("AGM-119B", CloseUp.Named(Game("spa_agm-119b"), null, null, "spa_agm-119b", Alm).Name);   // the Spanish Navy mod's; the Seahawks carry it since 2026-12-13 (Brikan), the US copy is only the fallback
        }

        Sheet Load(string ac)
        {
            string p = Path.Combine(Dir, ac + ".json");
            if (Dir.Length == 0 || !File.Exists(p)) { _o.WriteLine(ac + ": no sheet (ALM2_STATIONS " + (Dir.Length == 0 ? "not set" : Dir) + ")"); return null; }
            return Sheet.Parse(File.ReadAllText(p));
        }

        // ------------------------------------------------------------------ names per aircraft, the Tu-4's cassette holders
        [Fact]
        public void A_store_can_be_named_per_aircraft_and_every_other_aircraft_keeps_its_name()
        {
            var t = StoreNames.Parse("[StoreNames]\nx_pod = M261 (APKWS II)\nusmc_ah-1z/x_pod = LAU-61D/A (APKWS II) ; usmc\nusmc_ah-1z/ = bad\n");
            Assert.Single(t.Problems);
            Assert.Equal(1, t.Count);                                                       // per-aircraft lines are not store entries
            Assert.Equal("LAU-61D/A (APKWS II)", t.Apply("x_pod", null, "usmc_ah-1z").Name);
            Assert.Equal("M261 (APKWS II)", t.Apply("x_pod", null, "adf_ah-64e").Name);
            Assert.Equal("M261 (APKWS II)", t.Apply("x_pod", null).Name);
            Assert.Empty(Alm.Problems);
            Assert.Equal(329, Alm.Count);   /* 2.0.8: +1, the AIR-2A Genie's type; +4, the pods of the EA-1F (Dec 28 2026 update of Cold War US Air Power), +7, the Mi-28 of the Dec 28 2026 Warsaw Pact Air Power update, +5, the new stores of the Spanish HA-200 and HA-220, +4, the Balk G stores, +1 the F-101B tank, +1 the F-104G underwing tank; 2.0.5: +14, stores of updated and new mods */                                                // per-aircraft lines are not counted (2.0.3: +4, R.550 Magic / Magic 2 and two rockets; 2026-12-12: +3 LS-6 MER rack labels; 2.0.4: +4, fr_mistral, gre_as11, gre_as12, fr_am-39_blk2_mod1; -7 entries of stores no sheet offers since the outdated-mod swaps, Ruling P; 2.0.5: +12 real designations, Brikan 2026-12-13 cards; mbda_meteor_mod, "Meteor (F-35 fins)", is on no sheet: not added; 2026-12-13 AGM-119B swap: -1, usn_agm-119_air is on no sheet since the Seahawks carry spa_agm-119b); 2026-12-13 master-list review: +26 names (Soviet designations, torpedo M numbers, US guided bombs, KS-1 Komet, LAU-3/A, WZ-8 ...); the 7 Swedish short names and mr_gripen_gbu39 changed in place; spa_aim-120c ("AIM-120C-5" would show twice with the Euromod usn_aim-120c5 on the spa_f-18a W1S3, W1S4, W1S7, W1S8: left out), sov_tu4ks_ks1 (its own mod already names it "KS-1 Komet", and AircraftSheetTests requires no entry), usn_agm-88c_blk5, it_seakiller_2, usn_mk46_mod0_air, usn_mk46_mod1_air, usn_mk54_1_air, rn_stingray_air, rn_stingray and fr_f17_mod1 are on no sheet: not added)
            Assert.Equal("LAU-61D/A (APKWS II)", Alm.Apply("usn_lau-3a_apkws", null, "usmc_ah-1z").Name);
            Assert.Equal("M261 (APKWS II)", Alm.Apply("usn_lau-3a_apkws", null, "adf_ah-64e").Name);
            var sh = Load("usmc_ah-1z");
            if (sh != null)
            {
                var st = sh.Find("W1S3");
                Assert.Equal("LAU-61D/A (APKWS II)", CloseUp.Named(new GameName(), sh, st.FindFamily("usn_lau-3a_apkws"), "usn_lau-3a_apkws", Alm).Name);
            }
        }

        [Fact]
        public void Tu_4_bay_groups_read_as_their_cassette_holders_and_other_bombers_keep_bomb_bay()
        {
            Assert.Equal("KD4-546A + KD3-246A", CloseUp.RackName("12FAB250", "sov_tu4", Alm));
            Assert.Equal("KD4-546A", CloseUp.RackName("6FAB500", "sov_tu4", Alm));
            Assert.Equal("KD3-547", CloseUp.RackName("8FAB500", "sov_tu4", Alm));
            Assert.Equal("KD4-248", CloseUp.RackName("2FAB1500", "sov_tu4", Alm));
            Assert.Equal("KD4-546A", CloseUp.RackName("6FAB500", "sov_tu4ks", Alm));
            Assert.Equal("bomb bay", CloseUp.RackName("12FAB250", "wp_tu-16", Alm));
            Assert.Equal("bomb bay", CloseUp.RackName("6FAB500", "wp_tu-16", Alm));
        }
    }
}
