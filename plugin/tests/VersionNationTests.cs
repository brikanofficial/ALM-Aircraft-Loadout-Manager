using System;
using System.Linq;
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// The reference research's per-nation versions (sheet `version_nations`, 2.0.5): a version the research adds is offered to
    /// the nations that had it, from each nation's first year ("only"); another version can carry a nation's own later year.
    /// These date what a player builds (ALM's own picks, "@family|version|count"); a stock option - what the game's premade
    /// loadouts load - never asks them. The sheet is a small helicopter with one torpedo station: stock loads the Mk 44, the
    /// research adds the Italian-built A.244 for Argentina from 1976 and dates the Mk 44 for Italy from 1990.
    public class VersionNationTests
    {
        const string Empty = "{\"id\":\"empty\",\"system\":0,\"station\":0,\"value\":\"\",\"variants\":[]}";

        static string Json(string versionNations) =>
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_helo\",\"unit_type\":\"Helicopter\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[{\"id\":\"W1S1\",\"order\":1,\"name\":\"Left 1\",\"kind\":\"pylon\",\"side\":\"L\",\"pair\":\"\",\"capacity\":1,\"members\":[{\"system\":1,\"station\":1}]," +
            "\"options\":[" + Empty + ",{\"id\":\"1.1:usn_mk44_air\",\"system\":1,\"station\":1,\"value\":\"usn_mk44_air\",\"datebased\":\"\",\"group\":\"\",\"count\":1,\"kind\":\"weapon\"," +
            "\"year\":0,\"until\":0,\"nations\":[],\"family\":\"a-244\",\"family_count\":1,\"rack\":\"\",\"variants\":[{\"from\":0,\"store\":\"usn_mk44_air\",\"mass_kg\":230}]}]," +
            "\"families\":[{\"family\":\"a-244\",\"name\":\"A.244\",\"type\":\"torpedo\",\"stepper\":false,\"default\":\"it_a-244s_air\",\"cap\":1," +
            "\"versions\":[\"usn_mk44_air\",\"mm_a244_air\",\"it_a-244s_air\"],\"options\":[\"1.1:usn_mk44_air\"]," +
            "\"version_years\":[{\"store\":\"mm_a244_air\",\"year\":1976}]," + versionNations +
            "\"counts\":[{\"count\":1,\"offered\":true,\"system\":1,\"station\":1,\"rack\":\"\",\"rack_label\":\"\",\"mount\":\"group\",\"group\":\"\",\"source_group\":\"\"," +
            "\"in_memory\":false,\"container\":\"\",\"attachments\":[],\"rack_mass_kg\":0,\"source\":\"stock\",\"carriage\":\"pylon\"}]}]}]," +
            "\"families\":[{\"id\":\"a-244\",\"type\":\"torpedo\",\"versions\":[" +
            "{\"store\":\"usn_mk44_air\",\"label\":\"MK44\",\"year\":1959,\"unit_mass_kg\":230}," +
            "{\"store\":\"mm_a244_air\",\"label\":\"A244\",\"year\":1975,\"unit_mass_kg\":221}," +
            "{\"store\":\"it_a-244s_air\",\"label\":\"A-244S\",\"year\":1984,\"unit_mass_kg\":235}]}],\"conflicts\":[],\"parts\":[],\"presets\":[]}";

        const string Research =
            "\"version_nations\":[{\"store\":\"mm_a244_air\",\"only\":true,\"nations\":[{\"nation\":\"Argentina\",\"year\":1976}]}," +
            "{\"store\":\"usn_mk44_air\",\"only\":false,\"nations\":[{\"nation\":\"Italy\",\"year\":1990}]}],";

        static Sheet Helo() => Sheet.Parse(Json(Research));

        static Editor Ed(Sheet sh, string nation, int year) => new Editor(sh) { Year = year, Nation = nation, Mirror = false };

        static string Code(string version) => Picking.Code("a-244", version, 1);

        [Fact]
        public void A_saved_pick_finds_its_family_again_after_the_year_in_its_id_changed()
        {
            var sh = Sheet.Parse(Json(Research).Replace("\"family\":\"a-244\"", "\"family\":\"a-244~1976\""));   // the sheet's id today
            var st = sh.Find("W1S1");
            Assert.Null(st.FindFamily("a-244~1970"));
            Assert.Equal("a-244~1976", st.FamilyFor("a-244~1970", "it_a-244s_air").Family);     // saved with the old year
            Assert.Equal("a-244~1976", st.FamilyFor("a-244", "IT_A-244S_AIR").Family);          // or with none
            Assert.Null(st.FamilyFor("a-244~1970", "usn_mk46_air"));                            // a version it does not list: no guess
            Assert.Equal("a-244~1976", st.FamilyFor("it_a-244s_air", "it_a-244s_air").Family);  // 2.0.8: a family once named after its store
            Assert.Null(st.FamilyFor("mk-46", "it_a-244s_air"));                                // another family
            var r = Picking.Resolve(sh, st, "@a-244~1970|it_a-244s_air|1", 1990);
            Assert.True(r.Carries); Assert.Null(r.Why); Assert.Equal("a-244~1976", r.Fam.Family);
        }

        // ---- 2.0.5 settings page: "Unrestricted mission date" (Editor.Unrestricted) and "Weapons of every operator" (EnforceNations off)

        [Fact]
        public void Unrestricted_date_lifts_the_year_rules_and_keeps_the_nation_rules()
        {
            var sh = Helo(); var st = sh.Find("W1S1");
            var it = Ed(sh, "Italy", 1960);                                       // the A.244/S is 1984, Italy's Mk 44 here 1990
            Assert.NotNull(it.Resolved(st, Code("it_a-244s_air")).Why);
            Assert.NotNull(it.Resolved(st, Code("usn_mk44_air")).Why);
            it.Unrestricted = true;
            Assert.Equal(1960, it.Year);                                          // the mission year itself stays
            Assert.Null(it.Resolved(st, Code("it_a-244s_air")).Why);
            Assert.Null(it.Resolved(st, Code("usn_mk44_air")).Why);               // the per-nation year too
            Assert.Contains("only", it.Resolved(st, Code("mm_a244_air")).Why);    // Argentina's version stays Argentina's
            Assert.True(CloseUp.Items(it, st, s => new GameName()).Where(i => i.Store != "mm_a244_air").All(i => i.Why == null));
        }

        [Fact]
        public void Every_operator_lifts_the_nation_rules_and_keeps_the_year_rules()
        {
            var sh = Helo(); var st = sh.Find("W1S1");
            var it = Ed(sh, "Italy", 1980); it.EnforceNations = false;            // what the switch sets (Config.NationRules)
            Assert.Null(it.Resolved(st, Code("mm_a244_air")).Why);                // Argentina's version, in service 1976
            Assert.Null(it.Resolved(st, Code("usn_mk44_air")).Why);               // Italy's own later year is a nation rule: off
            Assert.Equal("from 1984", it.Resolved(st, Code("it_a-244s_air")).Why);
            Assert.False(it.HidesVersion(st, "mm_a244_air"));                     // and it is listed
            it.Unrestricted = true;                                               // both switches: nothing left
            Assert.Null(it.Resolved(st, Code("it_a-244s_air")).Why);
        }

        [Fact]
        public void Unrestricted_date_leaves_the_games_own_date_tables_alone()
        {
            // a stock option the game fills from a DateBased_ table: nothing before 1975, so the game loads nothing then
            string json = Json(Research).Replace("\"datebased\":\"\"", "\"datebased\":\"DateBased_Torpedo\"").Replace("\"variants\":[{\"from\":0,", "\"variants\":[{\"from\":1975,");
            var sh = Sheet.Parse(json); var st = sh.Find("W1S1");
            var ed = Ed(sh, "", 1960); ed.Unrestricted = true;
            Assert.NotNull(ed.Resolved(st, "1.1:usn_mk44_air").Why);
            ed.Year = 1980;
            Assert.Null(ed.Resolved(st, "1.1:usn_mk44_air").Why);
        }

        [Fact]
        public void The_sheet_field_is_read_per_version()
        {
            var f = Helo().Find("W1S1").FindFamily("a-244");
            Assert.NotNull(f.ByNation);
            Assert.True(f.ByNation["MM_A244_AIR"].Only);                       // store names without case
            Assert.Equal(1976, f.ByNation["mm_a244_air"].Years["argentina"]);  // nor nations
            Assert.False(f.ByNation["usn_mk44_air"].Only);
            Assert.Equal(1990, f.ByNation["usn_mk44_air"].Years["Italy"]);
            Assert.False(f.ByNation.ContainsKey("it_a-244s_air"));
            Assert.Null(Sheet.Parse(Json("")).Find("W1S1").FindFamily("a-244").ByNation);   // a sheet without the field (2.0.4 and older)
        }

        [Fact]
        public void An_added_version_is_for_the_listed_nations_from_their_year()
        {
            var f = Helo().Find("W1S1").FindFamily("a-244");
            Assert.Equal("in service with Argentina from 1976", Picking.VersionNationReason(f, "mm_a244_air", "Argentina", 1975));
            Assert.Null(Picking.VersionNationReason(f, "mm_a244_air", "Argentina", 1976));
            Assert.Null(Picking.VersionNationReason(f, "mm_a244_air", "Argentina", Rules.NoYear));
            Assert.Equal("Argentina only", Picking.VersionNationReason(f, "mm_a244_air", "Italy", 1990));
            Assert.Equal("Argentina only", Picking.VersionNationReason(f, "mm_a244_air", "Italy", Rules.NoYear));
            Assert.True(Picking.OtherNationsOnly(f, "mm_a244_air", "Italy"));
            Assert.False(Picking.OtherNationsOnly(f, "mm_a244_air", "Argentina"));
            Assert.Null(Picking.VersionNationReason(f, "mm_a244_air", "", 1960));          // no nation known: no nation rule
            Assert.False(Picking.OtherNationsOnly(f, "mm_a244_air", ""));
        }

        [Fact]
        public void A_later_year_is_for_its_nation_alone()
        {
            var f = Helo().Find("W1S1").FindFamily("a-244");
            Assert.Equal("in service with Italy from 1990", Picking.VersionNationReason(f, "usn_mk44_air", "Italy", 1989));
            Assert.Null(Picking.VersionNationReason(f, "usn_mk44_air", "Italy", 1990));
            Assert.Null(Picking.VersionNationReason(f, "usn_mk44_air", "Argentina", 1960));   // not listed and not "only": no rule
            Assert.False(Picking.OtherNationsOnly(f, "usn_mk44_air", "Argentina"));
            Assert.Null(Picking.VersionNationReason(f, "it_a-244s_air", "Italy", 1960));      // a version without research
        }

        [Fact]
        public void A_pick_built_in_ALM_follows_the_nation_while_nation_rules_are_on()
        {
            var sh = Helo(); var st = sh.Find("W1S1");
            Assert.Equal("Argentina only", Picking.Resolve(sh, st, Code("mm_a244_air"), 1980, "Italy", true).Why);
            Assert.Null(Picking.Resolve(sh, st, Code("mm_a244_air"), 1980, "Italy", false).Why);          // nation rules off: for everyone ...
            Assert.Equal("in service here from 1976", Picking.Resolve(sh, st, Code("mm_a244_air"), 1975, "Italy", false).Why);   // ... from the earliest nation year
            Assert.Null(Picking.Resolve(sh, st, Code("mm_a244_air"), 1980, "Argentina", true).Why);
            Assert.Equal("in service with Italy from 1990", Picking.Resolve(sh, st, Code("usn_mk44_air"), 1980, "Italy", true).Why);
            Assert.Null(Picking.Resolve(sh, st, Code("usn_mk44_air"), 1980, "Italy", false).Why);
            Assert.Null(Picking.Resolve(sh, st, Code("usn_mk44_air"), 1980, "Argentina", true).Why);
        }

        [Fact]
        public void A_stock_option_never_asks_the_research()
        {
            // "we do not touch the stock loadouts": what a premade loadout loads resolves as before, for every nation and year
            var sh = Helo(); var st = sh.Find("W1S1");
            foreach (var nation in new[] { "Italy", "Argentina", "" })
                foreach (int year in new[] { 1960, 1980, 1995, Rules.NoYear })
                {
                    var r = Picking.Resolve(sh, st, "1.1:usn_mk44_air", year, nation, true);
                    Assert.True(r.Carries); Assert.Null(r.Why); Assert.Equal("usn_mk44_air", r.Version);
                }
        }

        [Fact]
        public void Another_nations_version_is_not_listed_and_never_the_default()
        {
            var sh = Helo(); var st = sh.Find("W1S1"); var f = st.FindFamily("a-244");
            var it = Ed(sh, "Italy", 1980);
            Assert.True(it.HidesVersion(st, "mm_a244_air"));
            Assert.False(it.HidesVersion(st, "it_a-244s_air"));
            Assert.DoesNotContain(CloseUp.Items(it, st, null), i => i.Store == "mm_a244_air");
            Assert.Equal("in service with Italy from 1990", CloseUp.Items(it, st, null).Single(i => i.Store == "usn_mk44_air").Why);
            Assert.Equal("usn_mk44_air", it.DefaultVersion(st, f));             // nothing Italy loads is in service in 1980: still one of its own, never Argentina's
            Assert.Equal("it_a-244s_air", Ed(sh, "Italy", 1985).DefaultVersion(st, f));   // Italy's Mk 44 comes in 1990
            Assert.Equal("it_a-244s_air", Ed(sh, "Italy", 1990).DefaultVersion(st, f));   // 1990: both are in service, the newest is the A.244/S

            it.ShowOtherNations = true;                                           // shown, with the reason
            Assert.False(it.HidesVersion(st, "mm_a244_air"));
            Assert.Equal("Argentina only", CloseUp.Items(it, st, null).Single(i => i.Store == "mm_a244_air").Why);

            var ar = Ed(sh, "Argentina", 1980);
            Assert.False(ar.HidesVersion(st, "mm_a244_air"));
            Assert.Null(CloseUp.Items(ar, st, null).Single(i => i.Store == "mm_a244_air").Why);
            Assert.Null(CloseUp.Items(ar, st, null).Single(i => i.Store == "usn_mk44_air").Why);
            Assert.Equal("mm_a244_air", ar.DefaultVersion(st, f));              // the newest version in service in 1980

            var off = Ed(sh, "Italy", 1980); off.EnforceNations = false;          // nation rules off: everything is offered
            Assert.False(off.HidesVersion(st, "mm_a244_air"));
            Assert.Null(CloseUp.Items(off, st, null).Single(i => i.Store == "mm_a244_air").Why);
            Assert.Null(CloseUp.Items(off, st, null).Single(i => i.Store == "usn_mk44_air").Why);
        }
    }
}
