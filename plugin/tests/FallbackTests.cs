using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Brikan 2026-12-13: a sheet store that stands in for stores of the stock loadouts (`substituted_from`, FORMAT 10b / 10c) falls
    /// back to the first of those originals the running game has when the game lacks the replacement (a player with the French mods but not
    /// the replacement's mod keeps the weapon): offered (Rules.InstalledReason with the sheet) and written as the original
    /// (Plan.UseInstalled). In the "Installed stores" collection: the tests set the static Rules.Installed.
    [Collection("Installed stores")]
    public class FallbackTests
    {
        // W1S1: usn_gbu-24 stands in for fr_gbu-24 (stock option in a group, family with an x2 in-memory TER); W1S2: mr_gripen_gbu49 stands
        // in for fr_gbu-49 and uav_gbu-49 (the list as a builder may write it), and a tank that replaces nothing
        const string J = """
        {"format":2,"revision":5,"aircraft":"fr_test","stations_hash":"00000000000000bb",
         "families":[{"id":"gbu-24","designation":"gbu-24","type":"bomb","versions":[{"store":"usn_gbu-24","label":"GBU-24","year":1983,"unit_mass_kg":1050}]}],
         "stations":[
          {"id":"W1S1","name":"Left","kind":"pylon","side":"L","members":[{"system":1,"station":1}],
           "options":[{"id":"1.1:usn_gbu-24|G24","system":1,"station":1,"value":"usn_gbu-24|G24","group":"G24","count":1,"family":"gbu-24","family_count":1,
                       "variants":[{"from":0,"store":"usn_gbu-24","type":"bomb","kind":"weapon","store_layer":"workshop:111","mass_kg":1050}],
                       "substituted_from":"fr_gbu-24","substitute_layer":"workshop:222"}],
           "families":[{"family":"gbu-24","name":"GBU-24","type":"bomb","default":"usn_gbu-24","versions":["usn_gbu-24"],"options":["1.1:usn_gbu-24|G24"],"cap":2,"counts":[
            {"count":1,"offered":true,"system":1,"station":1,"mount":"group","group":"G24","in_memory":false,"option":"1.1:usn_gbu-24|G24","ready":[{"store":"usn_gbu-24","value":"usn_gbu-24|G24"}],"clears":[]},
            {"count":2,"offered":true,"system":1,"station":1,"mount":"container","container":"usn_ter","attachments":[1,3],"group":"","in_memory":true,"rack":"TER","rack_label":"TER","rack_mass_kg":50,"ready":[],"clears":[]}]}]},
          {"id":"W1S2","name":"Right","kind":"pylon","side":"R","members":[{"system":1,"station":2}],
           "options":[{"id":"1.2:mr_gripen_gbu49","system":1,"station":2,"value":"mr_gripen_gbu49","count":1,"variants":[{"from":0,"store":"mr_gripen_gbu49","mass_kg":230}],
                       "substituted_from":" FR_GBU-49 , uav_gbu-49,","substitute_layer":"workshop:222"},
                      {"id":"1.2:fr_tank|FT","system":1,"station":2,"value":"fr_tank|FT","group":"FT","count":1,"variants":[{"from":0,"store":"fr_tank","mass_kg":100,"fuel_kg":900}]}]}],
         "presets":[]}
        """;

        static Func<string, bool> Without(params string[] missing) => s => !missing.Contains(s, StringComparer.OrdinalIgnoreCase);

        static void With(Func<string, bool> installed, Action body)
        {
            var old = Rules.Installed;
            try { Rules.Installed = installed; body(); }
            finally { Rules.Installed = old; }
        }

        static string Station(Plan p, LoadoutDef d, int k) => p.Sections["WeaponSystem1" + d.Name]["Station" + k];

        static LoadoutDef Def(string station, string pick) => new LoadoutDef { Aircraft = "fr_test", Picks = { [station] = pick } };

        [Fact] public void Substituted_from_is_read_into_the_replacement_map()
        {
            var s = Sheet.Parse(J);
            Assert.True(s.Usable);
            var op = s.Find("W1S1").Find("1.1:usn_gbu-24|G24");
            Assert.Equal("fr_gbu-24", op.SubstitutedFrom); Assert.Equal("workshop:222", op.SubstituteLayer);
            Assert.Equal(new[] { "fr_gbu-24" }, s.Substitutes["usn_gbu-24"]);
            Assert.Equal(new[] { "fr_gbu-49", "uav_gbu-49" }, s.Substitutes["MR_GRIPEN_GBU49"]);   // trimmed, lower case, in order; keys case-insensitive
            Assert.False(s.Substitutes.ContainsKey("fr_tank"));                                      // replaces nothing
            Assert.Equal(2, s.Substitutes.Count);
            Assert.Equal("", s.Find("W1S2").Find("1.2:fr_tank|FT").SubstitutedFrom);
            // a second option loading the same store adds its originals after the first one's, once each; the store itself is no original
            s.AddSubstitutes(new Option { SubstitutedFrom = "uav_gbu-49,fr_gbu-49b, mr_gripen_gbu49", Variants = { new Variant { Store = "mr_gripen_gbu49" }, new Variant { Store = "" } } });
            Assert.Equal(new[] { "fr_gbu-49", "uav_gbu-49", "fr_gbu-49b" }, s.Substitutes["mr_gripen_gbu49"]);
        }

        [Fact] public void The_resolver_loads_the_replacement_else_the_first_installed_original()
        {
            var s = Sheet.Parse(J);
            Assert.Equal("usn_gbu-24", s.InstalledName("usn_gbu-24", Without()));                          // replacement installed
            Assert.Equal("fr_gbu-24", s.InstalledName("usn_gbu-24", Without("usn_gbu-24")));              // missing, original installed
            Assert.Equal("usn_gbu-24", s.InstalledName("usn_gbu-24", Without("usn_gbu-24", "fr_gbu-24"))); // neither: unchanged
            Assert.Equal("fr_gbu-49", s.InstalledName("mr_gripen_gbu49", Without("mr_gripen_gbu49")));    // two originals: the first installed
            Assert.Equal("uav_gbu-49", s.InstalledName("mr_gripen_gbu49", Without("mr_gripen_gbu49", "fr_gbu-49")));
            Assert.Equal("fr_tank", s.InstalledName("fr_tank", Without("fr_tank")));                       // replaces nothing: unchanged
            Assert.Equal("usn_gbu-24", s.InstalledName("usn_gbu-24", null));                               // not checked
            int asked = 0;
            s.InstalledName("fr_tank", x => { asked++; return false; });
            Assert.Equal(0, asked);                                                                         // a store outside the map is not looked up
        }

        [Fact] public void A_replacement_whose_original_is_installed_is_offered()
        {
            var s = Sheet.Parse(J);
            var st = s.Find("W1S1"); var fam = st.FindFamily("gbu-24"); var op = st.Find("1.1:usn_gbu-24|G24");
            With(Without("usn_gbu-24"), () =>
            {
                var e = new Editor(s) { Year = 2000 };
                Assert.Equal("not installed", Rules.InstalledReason("usn_gbu-24"));                         // the store itself is missing
                Assert.Null(Rules.InstalledReason("usn_gbu-24", s));                                        // ... its original is not
                Assert.Null(e.Unavailable(st, op));
                Assert.Null(Picking.VersionReason(s, fam, "usn_gbu-24", e.Year));
                Assert.Contains(CloseUp.Items(e, st, null), i => i.Store == "usn_gbu-24");
                Assert.Null(e.Resolved(st, Picking.Code("gbu-24", "usn_gbu-24", 2)).Why);                    // count entry (in-memory TER)
                Assert.Null(e.Unavailable(s.Find("W1S2"), s.Find("W1S2").Find("1.2:mr_gripen_gbu49")));
                Assert.True(e.Pick("W1S1", op.Id).Ok);
            });
            With(Without("usn_gbu-24", "fr_gbu-24", "fr_tank"), () =>                                   // neither installed: as before
            {
                var e = new Editor(s) { Year = 2000 };
                Assert.Equal("not installed", Rules.InstalledReason("usn_gbu-24", s));
                Assert.Equal("not installed", e.Unavailable(st, op));
                Assert.Equal("not installed", Picking.VersionReason(s, fam, "usn_gbu-24", e.Year));
                Assert.DoesNotContain(CloseUp.Items(e, st, null), i => i.Store == "usn_gbu-24");
                Assert.False(e.Pick("W1S1", op.Id).Ok);
                Assert.Equal("not installed", e.Unavailable(s.Find("W1S2"), s.Find("W1S2").Find("1.2:fr_tank|FT")));   // replaces nothing
            });
        }

        [Fact] public void The_plan_writes_the_original_when_only_it_is_installed()
        {
            var s = Sheet.Parse(J);
            var d = Def("W1S1", "1.1:usn_gbu-24|G24"); d.Picks["W1S2"] = "1.2:mr_gripen_gbu49";
            With(Without("usn_gbu-24", "mr_gripen_gbu49", "fr_gbu-49"), () =>
            {
                var p = Plan.Build(s, d, 2000);
                Assert.Equal("fr_gbu-24|G24", Station(p, d, 1));                                            // the group tail kept
                Assert.Equal("uav_gbu-49", Station(p, d, 2));                                               // the first original installed
                Assert.Equal(new[] { ("usn_gbu-24", "fr_gbu-24"), ("mr_gripen_gbu49", "uav_gbu-49") }, p.Fallbacks);
                var e = new Editor(s) { Year = 2000 };
                Assert.True(e.Pick("W1S1", "1.1:usn_gbu-24|G24").Ok);
                Assert.Equal(10.0, e.TaskForcePoints(x => x == "fr_gbu-24" ? 10 : 0));                        // the points of what loads
            });
            With(Without(), () =>                                                                          // replacement installed: unchanged
            {
                var p = Plan.Build(s, d, 2000);
                Assert.Equal("usn_gbu-24|G24", Station(p, d, 1)); Assert.Equal("mr_gripen_gbu49", Station(p, d, 2));
                Assert.Empty(p.Fallbacks);
            });
            With(Without("usn_gbu-24", "fr_gbu-24"), () =>                                                // neither installed: as before
            {
                var p = Plan.Build(s, d, 2000);
                Assert.Equal("usn_gbu-24|G24", Station(p, d, 1));
                Assert.DoesNotContain(p.Fallbacks, x => x.Store == "usn_gbu-24");
            });
            var q = Plan.Build(s, d, 2000);                                                                 // no installed check (tools, tests)
            Assert.Equal("usn_gbu-24|G24", Station(q, d, 1)); Assert.Empty(q.Fallbacks);
        }

        [Fact] public void An_in_memory_rack_takes_the_original_as_its_round()
        {
            var s = Sheet.Parse(J);
            var d = Def("W1S1", Picking.Code("gbu-24", "usn_gbu-24", 2));
            With(Without("usn_gbu-24"), () =>
            {
                var p = Plan.Build(s, d, 2000);
                var c = Assert.Single(p.Containers);
                Assert.Equal("fr_gbu-24", c.Round); Assert.Equal("usn_ter", c.Base); Assert.Equal("fr_gbu-24", c.Fallback);
                Assert.Equal(Picking.ContainerName("usn_ter", new[] { 1, 3 }, "fr_gbu-24"), c.Name);          // named after what it holds
                Assert.Equal(c.Name, Station(p, d, 1));
                Assert.Equal(new[] { ("usn_gbu-24", "fr_gbu-24") }, p.Fallbacks);
            });
            With(Without(), () =>
            {
                var c = Assert.Single(Plan.Build(s, d, 2000).Containers);
                Assert.Equal("usn_gbu-24", c.Round); Assert.Equal("alm3_usn_ter_a13_usn_gbu-24", c.Name);
            });
        }

        [Fact] public void Station_values_without_a_replacement_are_left_alone()
        {
            var plan = new Plan { Name = "ALM3_test" };
            plan.Sections["WeaponSystem1ALM3_test"] = new Dictionary<string, string> { ["Station1"] = "usn_gbu-24|G24", ["Station2"] = "fr_tank|FT", ["Station3"] = "DateBased_X", ["ReadyUpTime"] = "usn_gbu-24" };
            plan.UseInstalled(Sheet.Parse(J), Without("usn_gbu-24", "fr_tank"));
            var sec = plan.Sections["WeaponSystem1ALM3_test"];
            Assert.Equal("fr_gbu-24|G24", sec["Station1"]);
            Assert.Equal("fr_tank|FT", sec["Station2"]);                                                    // missing, but replaces nothing
            Assert.Equal("DateBased_X", sec["Station3"]);                                                   // the game resolves the key
            Assert.Equal("usn_gbu-24", sec["ReadyUpTime"]);                                                 // not a station value
        }
    }
}
