using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Two rows of full-size squares - side slots in the nearest free columns, one outline per group, a third row
    /// only for groups that do not fit.
    public class RowGridTests
    {
        static IEnumerable<Sheet> Sheets()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) yield break;
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.Usable) yield return s;
            }
        }

        static Sheet Gen(string name) => Sheets().FirstOrDefault(s => s.Aircraft == name);

        static (int Col, int Row) At(Sheet s, RowGrid g, string shortName)
        {
            var st = s.Stations.First(x => x.Short == shortName);
            var c = g.Find(st.Id);
            Assert.NotNull(c);
            return (c.Col, c.Row);
        }

        [Fact] public void Synthetic_groups_take_the_outboard_span_and_reach_past_the_top_row()
        {
            // L3{L4,L2} L1 C R1 R3{R2,R4}: the left group takes columns 0-1 (L4 under nothing, L2 under L3? no: L3 is column 0)
            var l = new SheetLayout();
            l.Row.Add(new RowItem { Station = "a", Side = "L", Slots = new List<string> { "a1", "a2" } });     // col 0
            l.Row.Add(new RowItem { Station = "b", Side = "L" });                                              // col 1
            l.Row.Add(new RowItem { Station = "c", Side = "C", Slots = new List<string> { "c1" } });          // col 2
            l.Row.Add(new RowItem { Station = "d", Side = "R" });                                              // col 3
            l.Row.Add(new RowItem { Station = "e", Side = "R", Slots = new List<string> { "e1", "e2", "e3", "e4" } });   // col 4
            var g = RowGrid.Of(l);
            Assert.Equal(7, g.Columns);         // e reaches two columns past the top row's right end
            Assert.Equal((0, 2), (g.Find("a1").Col, g.Find("a1").Row));
            Assert.Equal((1, 2), (g.Find("a2").Col, g.Find("a2").Row));      // L: pylon square + the span to its right (inboard)
            Assert.Equal((2, 2), (g.Find("c1").Col, g.Find("c1").Row));      // I
            // e: 4 slots, the span must include column 4 and column 2 is taken -> columns 3-6 in row 2, no third row
            Assert.Equal(new[] { (3, 2), (4, 2), (5, 2), (6, 2) }, new[] { "e1", "e2", "e3", "e4" }.Select(id => (g.Find(id).Col, g.Find(id).Row)));
            Assert.Equal(2, g.Rows);
            Assert.True(g.Groups.All(x => x.Connected));
            // outline of a: L shape (6 corners), of c: I (4), of e: upside-down T (8)
            Assert.Equal(6, RowGrid.Outline(g.Groups.Single(x => x.Main == "a"), 0, 0).Count);
            Assert.Equal(4, RowGrid.Outline(g.Groups.Single(x => x.Main == "c"), 0, 0).Count);
            var e = RowGrid.Outline(g.Groups.Single(x => x.Main == "e"), 3, 3);
            Assert.Equal(8, e.Count);
            Assert.Equal((3 + 3 * 47 - 2.0, 3 + 1 * 42 + 38 + 2.0), (e.Min(p => p.X), e.Max(p => p.Y)));
            Assert.StartsWith("M 189,1 L 235,1", RowGrid.PathData(e));
        }

        [Fact] public void Synthetic_group_boxed_in_by_neighboring_pylons_still_overflows_downward()
        {
            var l = new SheetLayout();
            l.Row.Add(new RowItem { Station = "x", Side = "L", Slots = new List<string> { "x1" } });
            l.Row.Add(new RowItem { Station = "y", Side = "C", Slots = new List<string> { "y1", "y2", "y3" } });
            l.Row.Add(new RowItem { Station = "z", Side = "R", Slots = new List<string> { "z1" } });
            var g = RowGrid.Of(l);
            Assert.Equal(new[] { (1, 2), (1, 3), (1, 4) }, new[] { "y1", "y2", "y3" }.Select(id => (g.Find(id).Col, g.Find(id).Row)));
            Assert.Equal(4, g.Rows);
            Assert.True(g.Groups.All(x => x.Connected));
        }

        [Fact] public void Generated_fa18e_and_f14a_placements()
        {
            var fa = Gen("usn_fa-18e");
            if (fa == null) return;
            var g = RowGrid.Of(fa.Layout);
            Assert.Equal(11, g.Columns);
            Assert.Equal(2, g.Rows);
            // L6{L7,L5} cols 1-2, L3{L4,L2} 3-4, R3{R2,R4} 6-7, R6{R5,R7} 8-9
            Assert.Equal(new[] { (1, 2), (2, 2), (3, 2), (4, 2), (6, 2), (7, 2), (8, 2), (9, 2) },
                         new[] { "L7", "L5", "L4", "L2", "R2", "R4", "R5", "R7" }.Select(x => At(fa, g, x)));
            Assert.Equal(2, At(fa, g, "L6").Col);
            var f14 = Gen("usn_f-14a");
            if (f14 == null) return;
            var h = RowGrid.Of(f14.Layout);
            // the second row holds the rear mounts only, each under its pylon (I shapes)
            // Left 2 + Left 3 are one merged square "L2/3" (cell of Left 2), Right 2 + Right 3 the mirror
            var top = new[] { "L6", "L5", "L4", "L2", "C1", "R2", "R4", "R5", "R6" };
            Assert.Equal(top.Select((x, k) => (k, 1)), top.Select(x => At(f14, h, x)));
            Assert.Null(h.Find(f14.Stations.First(x => x.Short == "L3").Id));
            Assert.Equal((At(f14, h, "L2").Col, 2), At(f14, h, "L1"));
            Assert.Equal((At(f14, h, "C1").Col, 2), At(f14, h, "C2"));
            Assert.Equal((At(f14, h, "R2").Col, 2), At(f14, h, "R1"));
            Assert.Equal(2, h.Rows);
        }

        static bool Symmetric(Sheet s, SheetLayout l, out Func<string, string> m)
        {
            var map = new Dictionary<string, string>(StringComparer.Ordinal);
            foreach (var st in s.Stations) map[st.Id] = st.Pair.Length > 0 ? st.Pair : st.Id;
            m = id => map.TryGetValue(id, out var x) ? x : id;
            var row = l.Row;
            int n = row.Count;
            for (int i = 0; i < n; i++)
            {
                var a = row[i]; var b = row[n - 1 - i];
                if (a.Kind != b.Kind) return false;
                if (a.Kind != "station") continue;
                if (map.GetValueOrDefault(a.Station, a.Station) != b.Station) return false;
                var sa = a.Slots.Select(x => map.GetValueOrDefault(x, x)).Reverse().ToList();
                if (!sa.SequenceEqual(b.Slots) || a.Pods.Count != b.Pods.Count) return false;
            }
            return true;
        }

        [Fact] public void Generated_rows_never_overlap_mirror_when_the_layout_does_and_list_the_third_rows()
        {
            int n = 0, sym = 0;
            var third = new List<string>(); var bad = new List<string>(); var crossing = new List<string>();
            foreach (var s in Sheets())
            {
                var g = RowGrid.Of(s.Layout);
                n++;
                // no two squares share a row and a column
                var used = new HashSet<(int, int)>();
                foreach (var c in g.Cells)
                    for (int k = 0; k < c.Span; k++)
                        if (!used.Add((c.Row, c.Col + k))) bad.Add(s.Aircraft + " overlap at row " + c.Row + " col " + (c.Col + k));
                // every slot and pod placed exactly once, every group connected
                int want = s.Layout.Row.Sum(r => r.Slots.Count + r.Pods.Count);
                if (g.Cells.Count(c => c.Row > 1 && c.Group.Length > 0) != want) bad.Add(s.Aircraft + " slots placed " + g.Cells.Count(c => c.Row > 1 && c.Group.Length > 0) + " of " + want);
                foreach (var grp in g.Groups) if (!grp.Connected) bad.Add(s.Aircraft + " group " + grp.Main + " not connected");
                if (g.Rows > 2) third.Add(s.Aircraft);
                // a side group that reaches the center column competes with its mirror for the same squares (MH-60S: 3 columns):
                // no symmetric placement exists there
                double mid = (g.Columns - 1) / 2.0;
                bool crosses = g.Cells.Any(c => c.Row > 1 && c.Group.Length > 0 && g.Groups.First(x => x.Main == c.Group) is RowGroup gg
                                                && ((gg.Side == "L" && c.Col >= mid) || (gg.Side == "R" && c.Col <= mid)));
                if (crosses) crossing.Add(s.Aircraft);
                else if (Symmetric(s, s.Layout, out var m))
                {
                    sym++;
                    foreach (var c in g.Cells.Where(c => c.Row > 1 && c.Kind == "station"))
                    {
                        var grp = g.Groups.First(x => x.Main == c.Group);
                        if (grp.Side == "C" && grp.Members.Count % 2 == 0) continue;     // an even span cannot be centered on one column
                        var o = g.Find(m(c.Id));
                        if (o == null || o.Row != c.Row || o.Col != g.Columns - 1 - c.Col) bad.Add(s.Aircraft + " " + c.Id + " not mirrored");
                    }
                }
            }
            Assert.True(bad.Count == 0, string.Join("; ", bad.Take(12)));
            if (n == 0) return;
            Assert.True(sym > 100, sym.ToString());
            Assert.Equal(ThirdRow, third);
            Assert.True(Crossing.SequenceEqual(crossing), string.Join(", ", crossing) + " ## " + string.Join(" ## ", crossing.Take(3).Select(a => Dump(Gen(a)))));
        }

        internal static string Dump(Sheet s)
        {
            var g = RowGrid.Of(s.Layout);
            string Sh(string id) => s.Find(id)?.Short ?? id;
            var grid = new List<string>();
            for (int r = 1; r <= g.Rows; r++)
            {
                var line = new string[g.Columns];
                for (int c = 0; c < g.Columns; c++) line[c] = ".";
                foreach (var c in g.Cells.Where(x => x.Row == r)) for (int k = 0; k < c.Span; k++) line[c.Col + k] = c.Kind == "station" ? Sh(c.Id) : c.Kind;
                grid.Add(string.Join(" ", line));
            }
            return s.Aircraft + ": " + string.Join(" / ", grid);
        }

        /// Aircraft whose row needs a third row (groups whose slots do not fit in one span of free columns).
        // lower rows may reach past the top row, so no sheet needs a third row
        internal static readonly string[] ThirdRow = { };
        /// Aircraft where a side group reaches the center column (no mirror-symmetric placement possible; not checked for it).
        // mirrored pairs keep to their own half, so spa_mirage_iii does not cross and is mirror-symmetric
        internal static readonly string[] Crossing = { "plaaf_j-11", "plaaf_j-11a", "plaaf_j-11b", "plaaf_j-11bg", "plaaf_j-11bgh", "plaaf_j-11bh",
                                                       "spa_sh-60b_block1", "spa_sh-60bv1_block1", "usn_mh-60r_p2", "usn_sh-60b_late", "usn_sh-60b_y2k" };   // usn_mh-60s spreads symmetrically past the top row
    }
}
