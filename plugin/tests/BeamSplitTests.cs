using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// The removable beam inside a side-split half (`split.beam`): the B-52G "Pylons" sub-model (usaf_b-52g_hsab) is split per wing
    /// (L = W2S1, R = W2S2), each half a stub pylon (islands at the top) over the HSAB beam (islands below `beam.top`). An ALM rack
    /// on one wing lists "Pylons:beam" in its parts_hide: that wing's stock beam goes, its stub pylon stays.
    public class BeamSplitTests
    {
        static string SplitJson(string beam, string beamPieces) =>
            "{\"by\": \"side\", \"mesh\": \"usaf_b-52g_hsab\", \"resource\": \"aircraft/usaf_b-52g/usaf_b-52g\", \"readable\": true, \"donor\": null, \"weld\": 1e-06," + beam +
            "\"lods\": [{\"lod\": 0, \"mesh\": \"usaf_b-52g_hsab\", \"triangles\": 1544, \"halves\": [" +
            "{\"side\": \"L\", \"stations\": [\"W2S1\"], \"centre\": [-0.05, 0.0045, 0], \"size\": [0.006, 0.009, 0.026], \"triangles\": 772, \"pieces\": 30" + beamPieces + "}," +
            "{\"side\": \"R\", \"stations\": [\"W2S2\"], \"centre\": [0.05, 0.0045, 0], \"size\": [0.006, 0.009, 0.026], \"triangles\": 772, \"pieces\": 30" + beamPieces + "}]}," +
            "{\"lod\": 1, \"mesh\": \"usaf_b-52g_hsab_lod1\", \"triangles\": 308, \"halves\": [" +
            "{\"side\": \"L\", \"stations\": [\"W2S1\"], \"centre\": [-0.05, 0.0045, 0], \"size\": [0.006, 0.009, 0.026], \"triangles\": 154, \"pieces\": 3}," +
            "{\"side\": \"R\", \"stations\": [\"W2S2\"], \"centre\": [0.05, 0.0045, 0], \"size\": [0.006, 0.009, 0.026], \"triangles\": 154, \"pieces\": 3}]}]}";

        const string Beam = "\"beam\": {\"top\": 0.005},", Pieces = ", \"beam_pieces\": 28";

        [Fact] public void A_side_split_reads_its_beam_top_and_the_beam_pieces_of_each_half()
        {
            var s = PartSplit.Parse(Json.Parse(SplitJson(Beam, Pieces)));
            Assert.True(s.HasBeam);
            Assert.Equal(0.005, s.BeamTop);
            Assert.Equal(new[] { 28, 28 }, s.Lods[0].Islands.Select(h => h.BeamPieces));
            Assert.Equal(new[] { 0, 0 }, s.Lods[1].Islands.Select(h => h.BeamPieces));        // not recorded
            var none = PartSplit.Parse(Json.Parse(SplitJson("", "")));                          // older sheets: no beam
            Assert.False(none.HasBeam);
            Assert.True(double.IsNaN(none.BeamTop));
            Assert.Equal(new[] { 0, 0 }, none.Lods[0].Islands.Select(h => h.BeamPieces));
            Assert.False(PartSplit.Parse(Json.Parse(SplitJson("\"beam\": {},", Pieces))).HasBeam);   // no top: no beam
            Assert.False(PartSplit.Parse(Json.Parse(SplitJson("\"beam\": null,", Pieces))).HasBeam);
        }

        static (double[], double[]) B(double x, double y, double z, double s) => (new[] { x - s, y - s, z - s }, new[] { x + s, y + s, z + s });

        /// Per wing a stub pylon of 2 islands (box tops 0.009, 0.0085) over a beam of 3 (box tops 0.004, 0.003 and 0.005: at the top).
        static List<(double[], double[])> Boxes() => new List<(double[], double[])>
        {
            B(-0.050, 0.008, 0.0, 0.001), B(-0.050, 0.0075, 0.010, 0.001),
            B(-0.050, 0.002, 0.0, 0.002), B(-0.052, 0.002, 0.012, 0.001), B(-0.048, 0.004, -0.012, 0.001),
            B(0.050, 0.008, 0.0, 0.001), B(0.050, 0.0075, 0.010, 0.001),
            B(0.050, 0.002, 0.0, 0.002), B(0.052, 0.002, 0.012, 0.001), B(0.048, 0.004, -0.012, 0.001),
        };

        static SplitLod Halves(int pieces, int beamPieces) => new SplitLod
        {
            Lod = 0, Mesh = "usaf_b-52g_hsab",
            Islands = new List<SplitIsland>
            {
                new SplitIsland { Side = "L", Stations = new List<string> { "W2S1" }, Center = new[] { -0.05, 0.0045, 0 }, Pieces = pieces, BeamPieces = beamPieces },
                new SplitIsland { Side = "R", Stations = new List<string> { "W2S2" }, Center = new[] { 0.05, 0.0045, 0 }, Pieces = pieces, BeamPieces = beamPieces },
            },
        };

        static PartSplit Split(double top, SplitLod lod) => new PartSplit { By = "side", Mesh = "usaf_b-52g_hsab", BeamTop = top, Lods = { lod } };

        [Fact] public void The_beam_islands_of_each_half_get_their_own_key()
        {
            var boxes = Boxes();
            var lod = Halves(5, 3);
            var owner = Islands.MatchSides(boxes, lod);
            Assert.Equal(new[] { "L", "L", "L", "L", "L", "R", "R", "R", "R", "R" }, owner);
            Assert.Equal(new[] { "L", "L", "L:beam", "L:beam", "L:beam", "R", "R", "R:beam", "R:beam", "R:beam" }, Islands.BeamKeys(boxes, owner, Split(0.005, lod), lod));
            // beam_pieces not recorded: the counts are not checked
            Assert.Equal(6, Islands.BeamKeys(boxes, owner, Split(0.005, Halves(5, 0)), Halves(5, 0)).Count(k => k.EndsWith(":beam")));
            // refused - the beam stays with its pylon: another beam count than recorded, a half without a pylon, a half without a beam
            Assert.Null(Islands.BeamKeys(boxes, owner, Split(0.005, Halves(5, 4)), Halves(5, 4), out string why));
            Assert.Contains("L: 2 pylon + 3 beam islands, sheet 4 beam", why);
            Assert.Null(Islands.BeamKeys(boxes, owner, Split(0.02, lod), lod));
            Assert.Null(Islands.BeamKeys(boxes, owner, Split(-0.01, lod), lod));
            var oneSided = boxes.Take(9).ToList();                                              // R loses a beam island: R refuses, so the mesh does
            Assert.Null(Islands.BeamKeys(oneSided, owner.Take(9).ToList(), Split(0.005, Halves(0, 3)), Halves(0, 3)));
            // no beam: the keys as MatchSides gave them
            Assert.Same(owner, Islands.BeamKeys(boxes, owner, Split(double.NaN, lod), lod));
            Assert.Same(owner, Islands.BeamKeys(boxes, owner, new PartSplit { By = "island", BeamTop = 0.005, Lods = { lod } }, lod));
        }

        static Sheet PylonSheet(bool beam, string mode = "shown_when", bool defaultHidden = true)
        {
            var s = new Sheet { Revision = 11 };
            var part = new PartRule { Name = "Pylons", Mode = mode, DefaultHidden = defaultHidden, Split = Split(beam ? 0.005 : double.NaN, Halves(30, 28)) };
            part.ShownWhen.Add(new PartCond { Station = "W2S1", Group = "*" });
            part.ShownWhen.Add(new PartCond { Station = "W2S2", Group = "*" });
            s.Parts.Add(part);
            return s;
        }

        static PartPick Pick(string option, params string[] hide) => new PartPick { Option = option, Hide = hide.Length > 0 ? hide.ToList() : null };

        static string[] Shown(Sheet s, Dictionary<string, PartPick> loaded) => SplitRules.Shown(s, new LoadoutDef(), null, loaded)["Pylons"].OrderBy(x => x, StringComparer.Ordinal).ToArray();

        [Fact] public void A_pick_that_hides_its_wings_beam_keeps_the_stub_pylon_and_the_other_wing_keeps_its_beam()
        {
            var s = PylonSheet(true);
            var loaded = new Dictionary<string, PartPick> { ["W2S1"] = Pick("alm", "Pylons:beam"), ["W2S2"] = Pick("stock") };
            Assert.Equal(new[] { "L", "R", "R:beam" }, Shown(s, loaded));
            loaded["W2S1"] = Pick("stock");
            Assert.Equal(new[] { "L", "L:beam", "R", "R:beam" }, Shown(s, loaded));             // nothing hides a beam: pylon + beam per wing
            Assert.Equal(new[] { "L" }, Shown(s, new Dictionary<string, PartPick> { ["W2S1"] = Pick("alm", "Pylons:beam") }));
            Assert.Equal(new[] { "L", "L:beam" }, Shown(s, new Dictionary<string, PartPick> { ["W2S1"] = Pick("stock"), ["W1S1"] = Pick("alm", "Pylons:beam") }));   // not a station of the half
            Assert.Equal(new[] { "L", "L:beam" }, Shown(s, new Dictionary<string, PartPick> { ["W2S1"] = Pick("alm", "Other:beam") }));     // another part's beam
            // a rule that shows both halves (not the per-wing one): each beam still follows the picks of its own half
            var both = PylonSheet(true, "hidden_when", false);
            Assert.Equal(new[] { "L", "R", "R:beam" }, Shown(both, new Dictionary<string, PartPick> { ["W2S1"] = Pick("alm", "Pylons:beam") }));
            Assert.Equal(new[] { "L", "L:beam", "R", "R:beam" }, Shown(both, new Dictionary<string, PartPick>()));
            // a sheet without a beam: the halves as before, whatever the picks list
            var old = PylonSheet(false);
            Assert.Equal(new[] { "L", "R" }, Shown(old, new Dictionary<string, PartPick> { ["W2S1"] = Pick("alm", "Pylons:beam"), ["W2S2"] = Pick("stock") }));
            Assert.Equal(new[] { "L", "R" }, Shown(old, new Dictionary<string, PartPick> { ["W2S1"] = Pick("stock"), ["W2S2"] = Pick("stock") }));
        }

        [Fact] public void A_beam_entry_in_parts_hide_never_hides_the_part_itself()
        {
            var s = PylonSheet(true);
            var loaded = new Dictionary<string, PartPick>(StringComparer.Ordinal) { ["W2S1"] = Pick("alm", "Pylons:beam") };
            var hide = Plan.HideList(s, new LoadoutDef(), null, loaded);
            Assert.DoesNotContain("Pylons", hide);
            Assert.DoesNotContain("Pylons:beam", hide);
            Assert.True(Plan.NeededByOthers(s, s.Parts[0], loaded, null));                       // the pick still needs the part (its stub pylon)
            Assert.Contains("Pylons", Plan.HideList(s, new LoadoutDef(), null, new Dictionary<string, PartPick>(StringComparer.Ordinal)));   // no pick: hidden as before
        }

        // ------------------------------------------------------------------ the whole path: sheet JSON -> parts_hide -> Plan

        const string Empty = "{\"id\":\"empty\",\"system\":0,\"station\":0,\"value\":\"\",\"variants\":[]}";

        /// A B-52G-like wing station: the stock HSAB option and an ALM rack (4 x M117) that hides its own wing's stock beam.
        static string Station(string id, int st, string side) =>
            "{\"id\":\"" + id + "\",\"order\":" + st + ",\"name\":\"" + id + "\",\"kind\":\"pylon\",\"side\":\"" + side + "\",\"pair\":\"\",\"members\":[{\"system\":2,\"station\":" + st + "}]," +
            "\"options\":[" + Empty + ",{\"id\":\"2." + st + ":usaf_m117|HSAB117\",\"system\":2,\"station\":" + st + ",\"value\":\"usaf_m117|HSAB117\",\"group\":\"HSAB117\",\"count\":9," +
            "\"kind\":\"weapon\",\"family\":\"m-117\",\"family_count\":9,\"rack\":\"HSAB\",\"variants\":[{\"from\":0,\"store\":\"usaf_m117\",\"mass_kg\":3060}]}]," +
            "\"families\":[{\"family\":\"m-117\",\"name\":\"M117\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"usaf_m117\",\"cap\":9,\"versions\":[\"usaf_m117\"]," +
            "\"options\":[\"2." + st + ":usaf_m117|HSAB117\"],\"counts\":[" +
            "{\"count\":4,\"offered\":true,\"system\":2,\"station\":" + st + ",\"rack\":\"HSAB\",\"rack_label\":\"I-beam\",\"mount\":\"container\",\"group\":\"\",\"source_group\":\"\"," +
            "\"in_memory\":true,\"container\":\"alm_rk_b52g_ibeam_" + st + "\",\"attachments\":[1,2,3,4],\"rack_mass_kg\":200,\"source\":\"alm_rack\"," +
            "\"parts_option\":\"2." + st + ":usaf_m117|HSAB117\",\"parts_hide\":[\"Pylons:beam\"]}]}]}";

        static Sheet B52g() => Sheet.Parse(
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_b52g\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[" + Station("W2S1", 1, "L") + "," + Station("W2S2", 2, "R") + "]," +
            "\"families\":[{\"id\":\"m-117\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usaf_m117\",\"label\":\"M117\",\"unit_mass_kg\":340}]}],\"conflicts\":[]," +
            "\"parts\":[{\"name\":\"Pylons\",\"mode\":\"shown_when\",\"default\":\"hidden\",\"shown_when\":[" +
            "{\"station\":\"W2S1\",\"option\":\"\",\"group\":\"*\",\"rack\":\"\",\"member\":\"\"},{\"station\":\"W2S2\",\"option\":\"\",\"group\":\"*\",\"rack\":\"\",\"member\":\"\"}]," +
            "\"hidden_when\":[],\"split\":" + SplitJson(Beam, Pieces) + "}],\"presets\":[]}");

        static Plan Build(Sheet s, string w2s1, string w2s2)
        {
            var def = new LoadoutDef { Aircraft = "test_b52g" };
            if (w2s1 != null) def.Picks["W2S1"] = w2s1;
            if (w2s2 != null) def.Picks["W2S2"] = w2s2;
            var plan = Plan.Build(s, def, 1985);
            Assert.True(plan.Ok, string.Join("; ", plan.Errors));
            return plan;
        }

        [Fact] public void An_ALM_rack_on_one_wing_hides_that_wings_stock_beam_through_its_parts_hide()
        {
            var s = B52g();
            var alm = s.Find("W2S1").Families[0].Counts[0];
            Assert.Equal(new[] { "Pylons:beam" }, alm.PartsHide);
            string rack = Picking.Code("m-117", "usaf_m117", 4);
            var mixed = Build(s, rack, "2.2:usaf_m117|HSAB117");
            Assert.DoesNotContain("Pylons", mixed.Hide);
            Assert.DoesNotContain("Pylons:beam", mixed.Hide);
            Assert.Equal(new[] { "L", "R", "R:beam" }, mixed.SplitShown["Pylons"].OrderBy(x => x, StringComparer.Ordinal));
            var racks = Build(s, rack, rack);                                                      // ALM racks on both wings: both stubs, no stock beam
            Assert.DoesNotContain("Pylons", racks.Hide);
            Assert.Equal(new[] { "L", "R" }, racks.SplitShown["Pylons"].OrderBy(x => x, StringComparer.Ordinal));
            var stock = Build(s, "2.1:usaf_m117|HSAB117", "2.2:usaf_m117|HSAB117");
            Assert.Equal(new[] { "L", "L:beam", "R", "R:beam" }, stock.SplitShown["Pylons"].OrderBy(x => x, StringComparer.Ordinal));
            Assert.Contains("Pylons", Build(s, null, null).Hide);
        }
    }
}
