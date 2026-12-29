using System.Linq;
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Seating (alm2/seating.py, 2026-12-21; Brikan's card "Fix placements, then wire in" on the advanced store check): a store ALM
    /// puts on a point made for another store is moved along its own mount direction until its mount side meets what carries it.
    /// The sheet entry is then an in-memory group with the default version's place in unit_positions and, where the versions sit
    /// at different heights, unit_positions_by_store. The game's own (stock) placements are never seated.
    public class SeatingTests
    {
        const string Empty = "{\"id\":\"empty\",\"system\":0,\"station\":0,\"value\":\"\",\"variants\":[]}";

        static Sheet Seated() => Sheet.Parse(Text);
        const string Text =
            "{\"format\":2,\"revision\":11,\"aircraft\":\"test_a6\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":12000,\"max_fuel_kg\":7000}," +
            "\"stations\":[{\"id\":\"W1S3\",\"order\":1,\"name\":\"Center\",\"kind\":\"pylon\",\"side\":\"C\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":3}],\"options\":[" + Empty + "]," +
            "\"families\":[{\"family\":\"mk-83\",\"name\":\"MK-83\",\"type\":\"bomb\",\"stepper\":true,\"default\":\"usn_mk-83\",\"cap\":1,\"versions\":[\"usn_mk-83\",\"usn_gbu-16\"],\"options\":[],\"counts\":[" +
            "{\"count\":1,\"offered\":true,\"system\":1,\"station\":3,\"rack\":\"\",\"rack_label\":\"\",\"mount\":\"group\",\"group\":\"\",\"source_group\":\"\",\"in_memory\":true," +
            "\"container\":\"\",\"attachments\":[],\"unit_positions\":[[0,-0.003167,0]],\"unit_rotations\":[[0,0,0]],\"unit_offset\":[0,0,0],\"ready\":[],\"source\":\"station_point\",\"carriage\":\"pylon\"," +
            "\"seat_m\":{\"usn_gbu-16\":-0.1593,\"usn_mk-83\":-0.2128},\"unit_positions_by_store\":{\"usn_gbu-16\":[[0,-0.002371,0]],\"usn_mk-83\":[[0,-0.003167,0]]}}]}]}]," +
            "\"families\":[{\"id\":\"mk-83\",\"type\":\"bomb\",\"versions\":[{\"store\":\"usn_mk-83\",\"label\":\"Mk 83\",\"unit_mass_kg\":447},{\"store\":\"usn_gbu-16\",\"label\":\"GBU-16\",\"unit_mass_kg\":495}]}]," +
            "\"conflicts\":[],\"parts\":[],\"presets\":[]}";

        [Fact] public void A_seated_store_is_placed_by_an_in_memory_group_at_its_own_height()
        {
            var s = Seated(); var st = s.Find("W1S3");
            var r = Picking.Resolve(s, st, Picking.Code("mk-83", "usn_mk-83", 1), 1990);
            Assert.Null(r.Why);
            Assert.Equal("usn_mk-83|{G}", r.Value);
            Assert.Equal(-0.003167, r.Group.Positions.Single()[1], 6);
            var r2 = Picking.Resolve(s, st, Picking.Code("mk-83", "usn_gbu-16", 1), 1990);
            Assert.Equal("usn_gbu-16|{G}", r2.Value);
            Assert.Equal(-0.002371, r2.Group.Positions.Single()[1], 6);   // each version by its own body
        }

        /// data/rail_seats.json, 2026-12-25: a store turned toward a side rail brings its own rotation; the others keep the entry's.
        [Fact] public void A_store_turned_toward_a_side_rail_has_its_own_rotation()
        {
            var s = Sheet.Parse(Text.Replace("\"seat_m\":", "\"unit_rotations_by_store\":{\"usn_gbu-16\":[[0,0,-90]]},\"seat_m\":")); var st = s.Find("W1S3");
            Assert.Equal(-90, Picking.Resolve(s, st, Picking.Code("mk-83", "usn_gbu-16", 1), 1990).Group.Rotations.Single()[2]);
            Assert.Equal(0, Picking.Resolve(s, st, Picking.Code("mk-83", "usn_mk-83", 1), 1990).Group.Rotations.Single()[2]);
        }

        /// alm2/storecheck_apply.py: a version the advanced store check fails on an entry whose other versions are in order is refused
        /// with a reason; an entry every version fails on is not offered at all (offered false, the sheet's `storecheck` codes).
        [Fact] public void A_version_the_store_check_fails_is_refused_and_the_others_stay()
        {
            var s = Sheet.Parse(Text.Replace("\"seat_m\":", "\"storecheck_versions\":{\"usn_gbu-16\":[\"clash-part\"]},\"seat_m\":")); var st = s.Find("W1S3");
            Assert.Null(Picking.Resolve(s, st, Picking.Code("mk-83", "usn_mk-83", 1), 1990).Why);
            Assert.Equal("x1 GBU-16 does not fit this station", Picking.Resolve(s, st, Picking.Code("mk-83", "usn_gbu-16", 1), 1990).Why);
            var off = Sheet.Parse(Text.Replace("\"offered\":true", "\"offered\":false,\"storecheck\":[\"floating\"]")).Find("W1S3");
            Assert.Null(off.FindFamily("mk-83").Entry(1));
        }
    }
}
