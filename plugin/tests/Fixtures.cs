using Alm.Core;

namespace Alm.Tests
{
    internal static class Fx
    {
        static string Opt(string id, int sys, int stn, string value, double mass, int year = 0, string datebased = "", string variants = null, double fuel = 0, int count = 1, string nations = "") =>
            "{\"id\":\"" + id + "\",\"system\":" + sys + ",\"station\":" + stn + ",\"value\":\"" + value + "\",\"datebased\":\"" + datebased + "\",\"group\":\"\",\"count\":" + count +
            ",\"kind\":\"weapon\",\"year\":" + year + ",\"until\":0,\"nations\":[" + nations + "],\"variants\":" +
            (variants ?? "[{\"from\":0,\"store\":\"" + value.Split('|')[0] + "\",\"mass_kg\":" + mass.ToString(System.Globalization.CultureInfo.InvariantCulture) + ",\"fuel_kg\":" + fuel.ToString(System.Globalization.CultureInfo.InvariantCulture) + "}]") + "}";

        const string Empty = "{\"id\":\"empty\",\"system\":0,\"station\":0,\"value\":\"\",\"variants\":[]}";

        static string Stn(string id, int order, string name, string side, string pair, params string[] options) =>
            "{\"id\":\"" + id + "\",\"order\":" + order + ",\"name\":\"" + name + "\",\"kind\":\"pylon\",\"side\":\"" + side + "\",\"pair\":\"" + pair +
            "\",\"members\":[{\"system\":1,\"station\":" + id.Substring(3) + "}],\"options\":[" + Empty + (options.Length > 0 ? "," : "") + string.Join(",", options) + "]}";

        /// A small fighter: two mirrored pairs, a center station, a date-based missile, a tank, one conflict.
        public static string Fighter(double mtow = 20000, string confidence = "medium") =>
            "{\"format\":2,\"aircraft\":\"Test_Fighter\",\"unit_type\":\"Aircraft\",\"max_takeoff_weight_kg\":" + mtow.ToString(System.Globalization.CultureInfo.InvariantCulture) + ",\"max_takeoff_weight_confidence\":\"" + confidence + "\"," +
            "\"mass\":{\"empty_kg\":10000,\"max_fuel_kg\":5000}," +
            "\"stations\":[" +
            Stn("W1S1", 1, "Left 2", "L", "W1S4",
                Opt("1.1:aim-9", 1, 1, "aim-9", 86),
                Opt("1.1:DateBased_SW", 1, 1, "DateBased_SW", 0, 0, "DateBased_SW", "[{\"from\":1960,\"store\":\"aim-9b\",\"mass_kg\":70},{\"from\":1977,\"store\":\"aim-9l\",\"mass_kg\":86},{\"from\":1995,\"store\":\"\",\"mass_kg\":0}]"),
                Opt("1.1:aim-120", 1, 1, "aim-120", 150, 1991)) + "," +
            Stn("W1S2", 2, "Left 1", "L", "W1S3",
                Opt("1.2:tank", 1, 2, "tank", 100, 0, "", null, 800),
                Opt("1.2:bomb|TER", 1, 2, "bomb|TER", 750, 0, "", null, 0, 3),
                Opt("1.2:pod", 1, 2, "pod", 300, 0, "", null, 0, 1, "\"Japan\"")) + "," +
            Stn("W1S5", 3, "Center", "C", "",
                Opt("1.5:bigtank", 1, 5, "bigtank", 200, 0, "", null, 2000),
                Opt("1.5:recce", 1, 5, "recce", 600)) + "," +
            Stn("W1S3", 4, "Right 1", "R", "W1S2",
                Opt("1.3:tank", 1, 3, "tank", 100, 0, "", null, 800),
                Opt("1.3:bomb|TER", 1, 3, "bomb|TER", 750, 0, "", null, 0, 3)) + "," +
            Stn("W1S4", 5, "Right 2", "R", "W1S1",
                Opt("1.4:aim-9", 1, 4, "aim-9", 86),
                Opt("1.4:DateBased_SW", 1, 4, "DateBased_SW", 0, 0, "DateBased_SW", "[{\"from\":1960,\"store\":\"aim-9b\",\"mass_kg\":70},{\"from\":1977,\"store\":\"aim-9l\",\"mass_kg\":86},{\"from\":1995,\"store\":\"\",\"mass_kg\":0}]"),
                Opt("1.4:aim-120", 1, 4, "aim-120", 150, 1991)) +
            "]," +
            "\"conflicts\":[" +
            "{\"a\":\"W1S2\",\"a_option\":\"1.2:bomb|TER\",\"b\":\"W1S5\",\"b_option\":\"1.5:recce\",\"kind\":\"overlap\",\"enforce\":true}," +
            "{\"a\":\"W1S5\",\"a_option\":\"1.5:bigtank\",\"b\":\"W1S3\",\"b_option\":\"1.3:tank\",\"kind\":\"clearance\",\"enforce\":false}]," +
            "\"parts\":[{\"name\":\"pylon_outer\",\"default_hidden\":true,\"show_with\":[\"W1S1\",\"W1S4\"]},{\"name\":\"rails\",\"default_hidden\":true,\"show_with\":[]},{\"name\":\"odd_part\",\"default_hidden\":false,\"show_with\":[\"W1S5\"],\"exact\":false},{\"name\":\"fairing\",\"default_hidden\":false,\"show_with\":[]}]," +
            "\"presets\":[" +
            "{\"name\":\"Default\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"1.1:aim-9\"},{\"station\":\"W1S4\",\"option\":\"1.4:aim-9\"},{\"station\":\"W1S5\",\"option\":\"1.5:bigtank\"}]," +
            "\"hide\":[\"rails\",\"stock_only_part\"],\"sensors_to_remove\":\"3,4\",\"extras\":[{\"system\":1,\"key\":\"ReadyUpTime\",\"value\":\"20\"},{\"system\":1,\"key\":\"CoolDownTime\",\"value\":\"45\"},{\"system\":1,\"key\":\"Fuel\",\"value\":\"500\"}]," +
            "\"other_systems\":[{\"system\":2,\"section\":\"WeaponSystem2Default\",\"replaces\":true}]}," +
            "{\"name\":\"Strike\",\"nation\":\"Japan\",\"date\":0,\"picks\":[{\"station\":\"W1S5\",\"option\":\"1.5:recce\"}],\"hide\":[\"odd_part\"],\"sensors_to_remove\":\"\",\"extras\":[{\"system\":1,\"key\":\"AdditionalMass\",\"value\":\"250\"}],\"other_systems\":[]}," +
            "{\"name\":\"Late\",\"nation\":\"\",\"date\":1995,\"picks\":[],\"hide\":[],\"sensors_to_remove\":\"\",\"extras\":[],\"other_systems\":[]}," +
            "{\"name\":\"Strike\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S2\",\"option\":\"1.2:bomb|TER\"},{\"station\":\"W1S3\",\"option\":\"1.3:tank\"}],\"hide\":[],\"sensors_to_remove\":\"\",\"extras\":[],\"other_systems\":[]}]}";

        /// A patrol aircraft with a 6-chute pool on two buoy stations (station 2 is rotated 90 degrees about y).
        public static string Patrol() =>
            "{\"format\":2,\"aircraft\":\"test_patrol\",\"max_takeoff_weight_kg\":0,\"mass\":{\"empty_kg\":0,\"max_fuel_kg\":0}," +
            "\"stations\":[" +
            "{\"id\":\"W1S1\",\"order\":1,\"name\":\"Buoys passive\",\"kind\":\"buoy\",\"side\":\"C\",\"pair\":\"\",\"capacity\":4,\"members\":[{\"system\":1,\"station\":1}],\"options\":[" + Empty + "," + Opt("1.1:b1|Sono", 1, 1, "b1|Sono", 40, 0, "", null, 0, 4) + "]}," +
            "{\"id\":\"W1S2\",\"order\":2,\"name\":\"Buoys active\",\"kind\":\"buoy\",\"side\":\"C\",\"pair\":\"\",\"capacity\":2,\"members\":[{\"system\":1,\"station\":2}],\"options\":[" + Empty + "," + Opt("1.2:b2|SonoA", 1, 2, "b2|SonoA", 30, 0, "", null, 0, 2) + "]}," +
            "{\"id\":\"W1S3\",\"order\":3,\"name\":\"Bay\",\"kind\":\"bay\",\"side\":\"C\",\"pair\":\"\",\"members\":[{\"system\":1,\"station\":3}],\"options\":[" + Empty + "," + Opt("1.3:torp", 1, 3, "torp", 230) + "]}]," +
            "\"buoys\":{\"capacity\":6,\"stations\":[{\"id\":\"W1S1\",\"system\":1,\"station\":1,\"position\":[0,0.001,0],\"rotation\":[0,0,0]},{\"id\":\"W1S2\",\"system\":1,\"station\":2,\"position\":[0.01,0,0],\"rotation\":[0,90,0]}]," +
            "\"types\":[{\"store\":\"b1\",\"from\":0,\"unit_mass_kg\":10,\"store_year\":1965},{\"store\":\"b2\",\"from\":0,\"unit_mass_kg\":15,\"store_year\":1980},{\"store\":\"b3\",\"from\":1985,\"unit_mass_kg\":20,\"store_year\":1980}]," +
            "\"pool\":[" + string.Join(",", Enumerable.Range(1, 6).Select(i => "{\"slot\":" + i + ",\"system\":1,\"station\":" + (i <= 4 ? 1 : 2) + ",\"group\":\"" + (i <= 4 ? "Sono" : "SonoA") + "\",\"index\":" + i + ",\"unit_position\":[" + (i * 0.01).ToString(System.Globalization.CultureInfo.InvariantCulture) + ",0.002,-0.05],\"unit_rotation\":[90,0,0],\"same_place_as\":0}")) + ",{\"slot\":7,\"system\":1,\"station\":2,\"group\":\"SonoA\",\"index\":3,\"unit_position\":[0.01,0.002,-0.05],\"unit_rotation\":[90,0,0],\"same_place_as\":1},{\"slot\":8,\"system\":1,\"station\":2,\"group\":\"SonoA\",\"index\":4,\"unit_position\":[0.02,0.002,-0.05],\"unit_rotation\":[90,0,0]}]}," +
            "\"presets\":[{\"name\":\"ASW\",\"nation\":\"\",\"date\":0,\"picks\":[{\"station\":\"W1S1\",\"option\":\"1.1:b1|Sono\"},{\"station\":\"W1S2\",\"option\":\"1.2:b2|SonoA\"},{\"station\":\"W1S3\",\"option\":\"1.3:torp\"}],\"hide\":[],\"sensors_to_remove\":\"\",\"extras\":[],\"other_systems\":[]}]}";

        /// The fighter as a VTOL-capable airframe (revision 6): short takeoff limit mtow, vertical takeoff limit vto (0 = none).
        public static string Jumpjet(double mtow, string confidence, double vto, string vtoConfidence, string unitType = "VTOL") =>
            Fighter(mtow, confidence).Replace("\"unit_type\":\"Aircraft\"", "\"unit_type\":\"" + unitType + "\"")
                .Replace("\"mass\":{", "\"vertical_takeoff_weight_kg\":" + vto.ToString(System.Globalization.CultureInfo.InvariantCulture) +
                         ",\"vertical_takeoff_weight_source\":\"\",\"vertical_takeoff_weight_confidence\":\"" + vtoConfidence + "\",\"mass\":{");

        public static Editor Ed(string json, int year = 1985) { var s = Sheet.Parse(json); return new Editor(s) { Year = year }; }
    }
}
