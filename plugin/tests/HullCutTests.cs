#nullable disable
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// FORMAT.md 3zza: the drawn tank is taken out of the hull, nothing else; a hull the mod changed stays whole
    public class HullCutTests
    {
        /// a box from (x, y, z) with side s: 8 vertices, 12 triangles
        static void Box(List<double[]> v, List<int> t, double x, double y, double z, double s)
        {
            int o = v.Count;
            for (int i = 0; i < 8; i++) v.Add(new[] { x + (i & 1) * s, y + (i >> 1 & 1) * s, z + (i >> 2) * s });
            foreach (int i in new[] { 0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5 }) t.Add(o + i);
        }

        static HullCut Cut(string pieces) => HullCut.Parse(Json.Parse("{\"mesh\":\"hull\",\"pieces\":[" + pieces + "]}", new Dictionary<string, string>()));
        const string Tank = "{\"lo\":[0,-0.02,0],\"hi\":[0.01,-0.01,0.01],\"triangles\":12}";

        [Fact]
        public void Only_the_recorded_piece_goes()
        {
            var v = new List<double[]>(); var t = new List<int>();
            Box(v, t, 0, 0, 0, .05); Box(v, t, 0, -.02, 0, .01); Box(v, t, .03, -.02, 0, .01);
            var drop = Cut(Tank).Find(v, t, out string why);
            Assert.Equal("", why);
            Assert.Equal(Enumerable.Range(12, 12), drop.OrderBy(x => x));
            var left = HullCut.Without(t, 0, drop);
            Assert.Equal(72, left.Count); Assert.DoesNotContain(left, i => i >= 8 && i < 16);
            // a second sub-mesh whose first triangle is number 24: its own numbers, counted from there
            Assert.Equal(36, HullCut.Without(t.Skip(72).ToList(), 24, drop).Count);
        }

        [Fact]
        public void A_changed_hull_stays_whole()
        {
            var v = new List<double[]>(); var t = new List<int>();
            Box(v, t, 0, 0, 0, .05); Box(v, t, 0, -.021, 0, .01);                                  // 67 mm lower than recorded
            Assert.Null(Cut(Tank).Find(v, t, out string why)); Assert.Contains("0 times", why);
            v.Clear(); t.Clear(); Box(v, t, 0, -.02, 0, .01); foreach (int i in t.Take(3).ToList()) t.Add(i);     // one triangle more
            Assert.Null(Cut(Tank).Find(v, t, out why));
        }

        [Fact]
        public void Own_fuel_goes_down_by_the_drawn_tanks()
        {
            var c = HullCut.Parse(Json.Parse("{\"mesh\":\"hull\",\"own_fuel_kg\":4010,\"pieces\":[" + Tank + "]}", new Dictionary<string, string>()));
            var (fuel, range) = c.Without(7023f, 1000f); Assert.Equal(3013f, fuel); Assert.Equal(429f, range, 0);
            Assert.Equal((680f, 1000f), c.Without(680f, 1000f));                                      // a file with less fuel than the tanks hold: left as it is
            Assert.Equal((7023f, 1000f), Cut(Tank).Without(7023f, 1000f));
        }

        [Fact]
        public void No_row_no_cut()
        {
            Assert.Null(HullCut.Parse(null)); Assert.Null(Cut(""));
            Assert.Null(Sheet.Parse("{\"format\":2,\"aircraft\":\"x\",\"stations\":[]}").HullCut);
            Assert.Equal("hull", Sheet.Parse("{\"format\":2,\"aircraft\":\"x\",\"stations\":[],\"hull_cut\":{\"mesh\":\"hull\",\"pieces\":[" + Tank + "]}}").HullCut.Mesh);
        }
    }
}
