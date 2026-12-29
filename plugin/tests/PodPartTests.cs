#nullable disable
using System.IO;
using System.Runtime.CompilerServices;
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// 2026-12-28 (FORMAT.md 3zx): the glass of ALM's own pods.
    public class PodPartTests
    {
        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";
        static string Additions => Path.Combine(Here(), "..", "..", "additions");

        static Func<string, string, string> Ini(string path)
        {
            var v = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            string s = "";
            foreach (var raw in File.ReadAllLines(path))
            {
                string l = raw.Trim();
                int c = l.IndexOf("//", StringComparison.Ordinal);
                if (c >= 0) l = l.Substring(0, c).Trim();
                if (l.StartsWith("#")) continue;
                if (l.StartsWith("[") && l.EndsWith("]")) { s = l.Trim('[', ']'); continue; }
                int e = l.IndexOf('=');
                if (e > 0) v[s + "|" + l.Substring(0, e).Trim()] = l.Substring(e + 1).Trim();
            }
            return (a, b) => v.TryGetValue(a + "|" + b, out var x) ? x : "";
        }

        [Fact]
        public void Only_alms_own_stores()
        {
            Assert.True(PodParts.Applies("ammunition/alm_litening.ini"));
            Assert.True(PodParts.Applies("C:\\game\\ammunition\\ALM_litening.ini"));
            Assert.False(PodParts.Applies("ammunition/spa_litening.ini"));
            Assert.False(PodParts.Applies("alm_mod/ammunition/usn_x.ini"));
            Assert.False(PodParts.Applies(null));
            Assert.Equal("alm_litening", PodParts.Name("/ammunition/alm_litening.ini"));
        }

        [Fact]
        public void Cones_stay_until_the_first_round_of_their_own_pod_leaves()
        {
            var a = new PodParts.Rounds<string>(); var b = new PodParts.Rounds<string>();
            for (int i = 0; i < 3; i++) { a.Add(.001f * i, 0f, 0f, "a" + i); b.Add(.001f * i, 0f, .05f, "b" + i); }
            var there = new HashSet<string> { "a0", "a1", "a2", "b0", "b1", "b2" };
            Assert.True(a.Full(there.Contains)); Assert.True(b.Full(there.Contains));
            there.Remove("a1");                                                                                 // first shot from pod a
            Assert.False(a.Full(there.Contains)); Assert.True(b.Full(there.Contains));
            there.Clear(); Assert.False(a.Full(there.Contains));
            there.UnionWith(new[] { "a0", "a2", "new" });                                                       // rearmed on deck
            Assert.False(b.Refill(.001f, 0f, 0f, "new")); Assert.True(a.Refill(.001f, 0f, 0f, "new")); Assert.True(a.Full(there.Contains));
            Assert.False(a.Refill(.001f, .001f, 0f, "x"));
        }

        [Fact]
        public void Only_a_part_that_says_so_goes_with_the_first_shot()
        {
            string Ini(string s, string k) => (s, k) switch { ("Models", "NumberOfSubModels") => "2", ("Models", "SubModel1") => "Cones", ("Models", "SubModel2") => "Glass", ("Cones", "UntilFirstShot") => " true ", (_, "Mesh") => "m", (_, "Material") => "x", _ => "" };
            var p = PodParts.Read(Ini);
            Assert.Equal(new[] { true, false }, p.Select(q => q.UntilFirstShot));
        }

        [Fact]
        public void Reads_sub_models_and_leaves_out_unfinished_ones()
        {
            var v = new Dictionary<string, string> { ["Models|NumberOfSubModels"] = "3", ["Models|SubModel1"] = "Glass", ["Glass|Mesh"] = "g", ["Glass|ResourcesMaterialFolder"] = "f/", ["Glass|Material"] = "m.ini", ["Models|SubModel2"] = "Cap", ["Cap|Mesh"] = "c" };
            var p = Assert.Single(PodParts.Read((s, k) => v.TryGetValue(s + "|" + k, out var x) ? x : null));
            Assert.Equal("g", p.Mesh); Assert.Equal("f/m.ini", p.Material);
            Assert.Empty(PodParts.Read((s, k) => null));
            Assert.Empty(PodParts.Read((s, k) => "x"));
        }

        [Fact]
        public void Every_pod_file_of_alm_names_parts_that_exist()
        {
            var with = new List<string>();
            foreach (var f in Directory.GetFiles(Path.Combine(Additions, "ammunition"), "alm_*.ini"))
            {
                var ini = Ini(f);
                if (ini("General", "Type") != "Container") continue;
                foreach (var p in PodParts.Read(ini))
                {
                    with.Add(PodParts.Name(f));
                    Assert.True(File.Exists(Path.Combine(Additions, p.Material)), p.Material);
                    string obj = Path.Combine(Additions, ini("Models", "ResourcesFolder") + ini("Models", "ResourcesRoot"));
                    var names = File.ReadLines(obj).Where(l => l.StartsWith("o ")).Select(l => l.Substring(2).Trim()).ToList();
                    Assert.Contains(p.Mesh, names); Assert.Contains(ini("Models", "ResourcesMesh"), names);
                }
            }
            with.Sort(StringComparer.Ordinal);
            Assert.Equal(new[] { "alm_aero-6a-rocket-pod-7", "alm_aero-7a-rocket-pod-19", "alm_agm-28-hound-dog-pylon", "alm_agm-28-hound-dog-pylon_agm-28b", "alm_an-aas-38", "alm_an-aes-1-almds", "alm_an-asd-12-sharp", "alm_an-asq-173-ldt-scam", "alm_areos-pod-reco-ng", "alm_atlis-ii", "alm_atlis-ii-with-pylon", "alm_boz-102-ec-left", "alm_boz-102-ec-right", "alm_g-139-hiac-1", "alm_lau-5003-crv7-he", "alm_lau-5003-crv7-sap", "alm_lau-5003-variant-not-stated", "alm_legion-pod-irst21", "alm_litening", "alm_litening-mr-gripen-litening", "alm_litening-usaf-aaq-28-litening", "alm_litening-usn-aaq-28-litening", "alm_orpheus", "alm_raketkapsel-m-70", "alm_raketkapsel-m-70_gripen", "alm_reccelite", "alm_spk-39", "alm_tarps-pod", "alm_tarps-pod_f-14b", "alm_yings-iii" }, with);
        }
    }
}
