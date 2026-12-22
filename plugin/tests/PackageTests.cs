using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.CompilerServices;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// The package: the credits, the files the install folder holds, and one version everywhere - both projects, Entry, the
    /// install folder's _info.ini (ALM_INFO, set in every test mode) and the first line of the changelog. The version checks
    /// compare these sources with each other and name no version. Install-folder checks use ALM_PAYLOAD and ALM_CLE, the
    /// strip-picture check ALM2_STATIONS; each returns without its variable.
    [Collection("Installed stores")]
    public class PackageTests
    {
        readonly ITestOutputHelper _o;
        public PackageTests(ITestOutputHelper o) { _o = o; }

        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static string Plugin(string rel) => File.ReadAllText(Path.Combine(Here(), "..", rel));

        // ------------------------------------------------------------------ credits

        /// The in-game description ([Language_en] Description) credits L963's Custom Loadout Editor as the inspiration; ALM draws
        /// its own weapon icons, so it credits no icons.
        [Fact]
        public void The_info_ini_Description_credits_the_inspiration_and_not_the_weapon_icons()
        {
            string info = TestEnv.Get(TestEnv.Info);
            if (info.Length == 0) { _o.WriteLine("_info.ini not checked: " + TestEnv.Info + " not set"); return; }
            Assert.True(File.Exists(info), "no _info.ini at " + info);
            string section = "", desc = null;
            foreach (var raw in File.ReadAllLines(info))
            {
                string l = raw.Trim();
                if (l.StartsWith("[", StringComparison.Ordinal) && l.EndsWith("]", StringComparison.Ordinal)) { section = l; continue; }
                if (section == "[Language_en]" && l.StartsWith("Description=", StringComparison.Ordinal)) desc = l;
            }
            Assert.NotNull(desc);
            Assert.Contains("Inspired by L963's Custom Loadout Editor.", desc);
            Assert.DoesNotContain("Weapon icons from", desc);
        }

        /// No source comment names the Custom Loadout Editor's ui/loadout_icons as the source of ALM's icons.
        [Fact]
        public void No_source_comment_says_the_icons_come_from_the_Custom_Loadout_Editor()
        {
            foreach (var rel in new[] { Path.Combine("src", "Core", "CloseUp.cs"), Path.Combine("src", "Game", "LoadoutTab.cs") })
                Assert.DoesNotContain("old editor's ui/loadout_icons", Plugin(rel));
        }

        // ------------------------------------------------------------------ the install folder

        static string Payload => TestEnv.Get(TestEnv.Payload);
        static IEnumerable<string> AllIcons(Sheet sh)
        {
            foreach (var st in sh.Stations) foreach (var o in st.Options) foreach (var v in o.Variants) yield return v.Icon;
            foreach (var t in sh.Buoys.Types) yield return t.Icon;
            foreach (var f in sh.Families) foreach (var v in f.Versions) yield return v.Icon;
        }

        /// Every icon name a sheet references has its picture in the install folder's ui/loadout_icons, shown as named.
        [Fact]
        public void Every_icon_a_sheet_names_is_in_the_install_folder()
        {
            if (Payload.Length == 0) { _o.WriteLine("install folder not checked: " + TestEnv.Payload + " not set"); return; }
            string icons = Path.Combine(Payload, "ui", "loadout_icons"), sheets = Path.Combine(Payload, "stations");
            Assert.True(Directory.Exists(icons), "no " + icons); Assert.True(Directory.Exists(sheets), "no " + sheets);
            var have = new HashSet<string>(Directory.GetFiles(icons, "*.png").Select(Path.GetFileNameWithoutExtension), StringComparer.OrdinalIgnoreCase);
            Assert.Equal(294, have.Count);
            var used = new SortedSet<string>(StringComparer.Ordinal); int n = 0;
            foreach (var p in Directory.GetFiles(sheets, "*.json")) { n++; foreach (var icon in AllIcons(Sheet.Parse(File.ReadAllText(p)))) if (icon.Length > 0) used.Add(icon); }
            var missing = used.Where(u => !have.Contains(u)).ToList();
            _o.WriteLine(n + " sheets name " + used.Count + " icons; missing in ui/loadout_icons: " + missing.Count);
            Assert.Empty(missing);
            foreach (var u in used) Assert.Equal(u, IconPick.For(u, "", have.Contains));               // shown as named, no fallback needed
        }

        /// No install file is byte-identical to a file of the Custom Loadout Editor's Workshop folder (ALM_CLE, only read).
        [Fact]
        public void No_install_file_is_a_copy_of_a_Custom_Loadout_Editor_file()
        {
            string cle = TestEnv.Get(TestEnv.Cle);
            if (Payload.Length == 0 || cle.Length == 0 || !Directory.Exists(cle)) { _o.WriteLine("not checked: " + TestEnv.Payload + " / " + TestEnv.Cle + " not set"); return; }
            string Sha(string p) { using (var s = SHA1.Create()) using (var f = File.OpenRead(p)) return BitConverter.ToString(s.ComputeHash(f)); }
            var bySize = new Dictionary<long, HashSet<string>>(); var name = new Dictionary<string, string>();
            foreach (var p in Directory.GetFiles(cle, "*", SearchOption.AllDirectories))
            {
                long len = new FileInfo(p).Length; if (len == 0) continue;
                string h = Sha(p);
                if (!bySize.TryGetValue(len, out var set)) bySize[len] = set = new HashSet<string>();
                set.Add(h); name[h] = Path.GetRelativePath(cle, p);
            }
            Assert.True(name.Count > 100, "the Custom Loadout Editor folder looks empty: " + cle);
            var same = new List<string>(); int n = 0;
            foreach (var p in Directory.GetFiles(Payload, "*", SearchOption.AllDirectories))
            {
                n++;
                if (!bySize.TryGetValue(new FileInfo(p).Length, out var set)) continue;
                string h = Sha(p);
                if (set.Contains(h)) same.Add(Path.GetRelativePath(Payload, p) + " == " + name[h]);
            }
            _o.WriteLine(n + " install files against " + name.Count + " Custom Loadout Editor files: " + same.Count + " byte-identical");
            Assert.True(n > 900, n + " install files");          // 1414 with the strip pictures, 958 without them (STRIPS=drop)
            Assert.True(same.Count == 0, string.Join("; ", same.Take(10)));
        }

        static string Dir => TestEnv.Get(TestEnv.Stations);

        /// The plugin shows no strip picture and does not read the sheets' `strip` block, so the name is read from the JSON itself.
        /// While the mod ships a strips folder it holds every picture a sheet names; a mod folder without any strip picture (no
        /// folder, or an empty one) passes too.
        [Fact]
        public void Every_sheet_s_strip_picture_is_shipped()
        {
            if (Dir.Length == 0 || !Directory.Exists(Dir)) return;
            string mod = Path.GetDirectoryName(Dir.TrimEnd('/', '\\'));
            string strips = Path.Combine(mod, "strips");
            if (!Directory.Exists(strips) || Directory.GetFiles(strips).Length == 0) { _o.WriteLine("no strip pictures in " + mod + ": they are not shipped (no code shows them)"); return; }
            var missing = new List<string>(); int n = 0;
            foreach (var f in Directory.GetFiles(Dir, "*.json"))
            {
                string im = Json.S(Json.Get(Json.Parse(File.ReadAllText(f)), "strip"), "image");
                if (im.Length == 0) continue;
                n++;
                if (!File.Exists(Path.Combine(mod, im))) missing.Add(Path.GetFileNameWithoutExtension(f));
            }
            _o.WriteLine(n + " sheets name a strip picture; missing: " + string.Join(", ", missing));
            Assert.Empty(missing);
        }

        // ------------------------------------------------------------------ one version everywhere

        static string Tag(string xml, string element) => Regex.Match(xml, "<" + element + ">([^<]+)</" + element + ">").Groups[1].Value;
        static string Const(string code, string name) => Regex.Match(code, "const string " + name + @" = ""([^""]+)""").Groups[1].Value;
        static string EntryCode => Plugin(Path.Combine("src", "Game", "Entry.cs"));
        /// The plugin's version, Entry.Version (read from the source: the game side is not part of the test build).
        static string EntryVersion => Const(EntryCode, "Version");
        static List<string> Changelog => Plugin(Path.Combine("dist", "changelog.txt")).Split('\n').Select(l => l.TrimEnd('\r')).ToList();
        static readonly Regex InfoTag = new Regex(@"^Description=\[(\d+\.\d+\.\d+)\](.*)$");

        /// The install folder's _info.ini, or null when ALM_INFO is not set (the test then returns).
        string Info()
        {
            string info = TestEnv.Get(TestEnv.Info);
            if (info.Length > 0 && File.Exists(info)) return info;
            _o.WriteLine("_info.ini not checked: " + TestEnv.Info + " not set");
            return null;
        }

        static Match InfoDescription(string info) => File.ReadAllLines(info).Select(l => InfoTag.Match(l)).FirstOrDefault(m => m.Success);

        [Fact]
        public void Both_projects_carry_one_version_as_Version_and_InformationalVersion()
        {
            string v0 = Tag(Plugin("Alm.csproj"), "Version");
            Assert.Matches(@"^\d+\.\d+\.\d+$", v0);
            foreach (var proj in new[] { "Alm.csproj", "AlmCore.csproj" })
            {
                Assert.Equal(v0, Tag(Plugin(proj), "Version"));
                Assert.Equal(v0, Tag(Plugin(proj), "InformationalVersion"));
            }
        }

        [Fact]
        public void Entry_Version_and_Build_are_the_project_version()
        {
            string v0 = Tag(Plugin("Alm.csproj"), "Version");
            Assert.Equal(v0, Const(EntryCode, "Version"));
            Assert.Equal(v0, Const(EntryCode, "Build"));
        }

        [Fact]
        public void Entry_Guid_is_the_activity_owner_and_the_core_DLL_keeps_its_name()
        {
            Assert.Equal(Activity.Owner, Const(EntryCode, "Guid"));
            Assert.Equal("AircraftLoadoutManager.Core", Tag(Plugin("AlmCore.csproj"), "AssemblyName"));
        }

        /// Versions compare as numbers (as Anchor Chain reads ACPlugin's version), never as text: x.y.10 is above x.y.9.
        [Fact]
        public void The_version_compares_as_numbers_never_as_text()
        {
            var v = new Version(EntryVersion);
            Assert.Equal(EntryVersion, v.ToString(3));
            Assert.Equal(-1, v.Revision);                                                            // major.minor.patch, no fourth number
            var ten = new Version(v.Major, v.Minor, 10); var nine = new Version(v.Major, v.Minor, 9);
            Assert.True(ten > nine);
            Assert.True(string.CompareOrdinal(ten.ToString(), nine.ToString()) < 0);                 // why it must never be compared as text
            // the "[x.y.z]" tag ALM's _info.ini carries: a two-digit patch read whole
            var tag = Regex.Match("Description=[" + ten + "] Custom loadouts", @"\[(\d+)\.(\d+)\.(\d+)\]");
            Assert.Equal("10", tag.Groups[3].Value);
        }

        /// The install folder's _info.ini tags its Description with the plugin's version.
        [Fact]
        public void The_info_ini_tag_is_the_plugin_version()
        {
            string info = Info(); if (info == null) return;
            var tag = InfoDescription(info);
            Assert.NotNull(tag);
            Assert.Equal(EntryVersion, tag.Groups[1].Value);
        }

        /// Keel's splash helper prepares ALM's data (Prepare=AircraftLoadoutManager.Core.dll); no NoCompatPack marker.
        [Fact]
        public void The_info_ini_keeps_Keels_Prepare_line_and_no_NoCompatPack()
        {
            string info = Info(); if (info == null) return;
            var lines = File.ReadAllLines(info);
            Assert.Contains(lines, l => l.Trim() == "Prepare=AircraftLoadoutManager.Core.dll");
            Assert.DoesNotContain(lines, l => l.IndexOf("NoCompatPack", StringComparison.OrdinalIgnoreCase) >= 0);
        }

        /// The Description is the version tag, then the mod's own text.
        [Fact]
        public void The_info_ini_Description_is_the_tag_then_the_mods_text()
        {
            string info = Info(); if (info == null) return;
            var tag = InfoDescription(info);
            Assert.NotNull(tag);
            Assert.Equal(EntryVersion, tag.Groups[1].Value);
            Assert.Equal(" Custom aircraft loadouts in a Loadout tab of the Unit Status window. Requires R.A.T.S. Keel, Controls & Settings and Euromod - Main Pack. Inspired by L963's Custom Loadout Editor.", tag.Groups[2].Value);   // Euromod required since 2026-12-11
        }

        /// The changelog's first line is the plugin's version: "x.y.z (date): ...".
        [Fact]
        public void The_changelog_starts_with_the_plugin_version()
        {
            var log = Changelog;
            Assert.StartsWith(EntryVersion + " (", log[0]);
            _o.WriteLine("version " + EntryVersion);
        }

        /// Every line of the changelog is "x.y.z (date): ...", newest first, and the earlier versions stay under the first. A retired
        /// series may close the log as one line with X for its numbers ("1.X.X (date): ..."): it stands for the highest version of that
        /// series, so it sorts under every newer line.
        [Fact]
        public void The_changelog_lists_its_versions_newest_first()
        {
            var log = Changelog.Where(l => l.Length > 0).ToList();
            var versions = log.Select(l => Regex.Match(l, @"^(\d+)\.(\d+|X)\.(\d+|X) \(")).ToList();
            Assert.All(versions, m => Assert.True(m.Success));
            int Part(Group g) => g.Value == "X" ? int.MaxValue : int.Parse(g.Value);
            var v = versions.Select(m => new Version(Part(m.Groups[1]), Part(m.Groups[2]), Part(m.Groups[3]))).ToList();
            Assert.True(v.Count >= 2, v.Count + " changelog lines");
            Assert.Equal(new Version(EntryVersion), v[0]);
            for (int i = 1; i < v.Count; i++) Assert.True(v[i] < v[i - 1], log[i] + "\nunder\n" + log[i - 1]);
        }

        /// The install folder ships the changelog as it is in dist/, beside the _info.ini.
        [Fact]
        public void The_shipped_changelog_is_the_dist_changelog()
        {
            string info = Info(); if (info == null) return;
            string shipped = Path.Combine(Path.GetDirectoryName(info), "changelog.txt");
            if (!File.Exists(shipped)) { _o.WriteLine("no changelog.txt beside " + info); return; }
            var lines = File.ReadAllLines(shipped);
            Assert.StartsWith(EntryVersion + " (", lines[0]);
            Assert.Equal(Changelog.Where(l => l.Length > 0), lines.Where(l => l.Length > 0));
        }
    }
}
