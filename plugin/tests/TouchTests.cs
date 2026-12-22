using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Zero-gap contact blocks (unless stock carries the pair); a real gap stays a tight-fit note.
    public class TouchTests
    {
        static Conflict C(string kind, bool enforce, double d) => new Conflict { A = "a", B = "b", Kind = kind, Enforce = enforce, DistanceM = d };

        [Fact] public void TouchingNonStockBlocks() => Assert.True(C("clearance", true, 0.0).Blocks);
        [Fact] public void RealGapIsOnlyANote() => Assert.False(C("clearance", true, 0.02).Blocks);
        [Fact] public void StockPairNeverBlocks() { Assert.False(C("clearance", false, 0.0).Blocks); Assert.False(C("overlap", false, 0.0).Blocks); }
        [Fact] public void OverlapAndPartBlock() { Assert.True(C("overlap", true, 0.0).Blocks); Assert.True(C("part", true, 0.03).Blocks); }
    }
}
