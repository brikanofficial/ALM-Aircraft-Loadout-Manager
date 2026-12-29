#nullable disable
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// 2026-12-23 (FORMAT.md 3r): the upper and lower mesh of one weapon by its attachment on the rack.
    public class RoundMeshTests
    {
        [Fact]
        public void Reads_the_attachment_list()
        {
            Assert.Equal(new[] { 2 }, RoundMeshes.Parse("2"));
            Assert.Equal(new[] { 2, 4 }, RoundMeshes.Parse(" 2, 4 ,x,0,-1,2"));
            Assert.Empty(RoundMeshes.Parse(null));
            Assert.Empty(RoundMeshes.Parse(""));
        }

        [Fact]
        public void An_in_memory_rack_keeps_the_upper_place_under_its_new_number()
        {
            Assert.Equal("2", RoundMeshes.Renumber("2", new[] { 1, 2 }));
            Assert.Equal("1", RoundMeshes.Renumber("2", new[] { 2 }));       // one rocket: it hangs on the upper place, as attachment 1 of the copy
            Assert.Equal("", RoundMeshes.Renumber("2", new[] { 1 }));
            Assert.Equal("1,3", RoundMeshes.Renumber("2,4", new[] { 4, 1, 2 }));
        }

        [Fact]
        public void A_rearmed_round_is_known_by_its_place()
        {
            var p = new RoundMeshes.Places();
            p.Add("alm_hvar", 0.067f, -0.0111f, -0.0322f);
            Assert.True(p.IsUpper("ALM_HVAR", 0.067f, -0.0111f, -0.0322f));
            Assert.False(p.IsUpper("alm_hvar", 0.067f, -0.0135f, -0.0295f));  // the lower one
            Assert.False(p.IsUpper("gre_hvar", 0.067f, -0.0111f, -0.0322f));
        }
    }
}
