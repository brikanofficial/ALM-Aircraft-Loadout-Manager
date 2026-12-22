#nullable disable
using System.Globalization;

namespace Alm.Core
{
    // The station row as a grid of full-size squares. Mains on
    // top at a 47 px pitch; each multi-station pylon's side slots (and rocket pods) in the second row, in a contiguous span of free
    // columns that includes the pylon's own column; groups placed per side from the wingtip inward (left groups left to right taking
    // the leftmost span, right groups right to left taking the rightmost, center groups centered); slots that do not fit go one row
    // further down under the same rules. One outline per group around the pylon square and its spans (I / L / upside-down T, a taller
    // staircase when a third row is used). No game types here; LoadoutView draws it.

    public sealed class RowCell
    {
        /// "station", "pod", "bay" or "buoys"; Id = station id, pod id, "" for bay / buoys; Group = the pylon's station id ("" = none)
        public string Kind = "station", Id = "", Group = "";
        public int Col, Row = 1, Span = 1;
    }

    public sealed class RowBand { public int Row, A, B; }

    /// A multi-station pylon: its square (row 1, column Col) and one band of columns per lower row it uses.
    public sealed class RowGroup
    {
        public string Main = "", Side = "C"; public int Col;
        public List<RowBand> Bands = new List<RowBand>();
        /// station ids and "pod:<id>" of the slots, in layout order
        public List<string> Members = new List<string>();
        /// false when a lower row had the pylon's column taken (the outline then crosses another square; none in the current sheets)
        public bool Connected = true;
    }

    public sealed class RowGrid
    {
        public const double Pitch = 47, Size = 42, Height = 38, RowGap = 4, RowPitch = Height + RowGap, Margin = 2;
        public int Columns, Rows = 1;
        public List<RowCell> Cells = new List<RowCell>();
        public List<RowGroup> Groups = new List<RowGroup>();

        /// width of the squares' area (columns x pitch) and height of the rows used
        public double HeightUsed => Rows * RowPitch + 4;

        /// The symmetric placement (mirrored pairs keep to their own half) unless it needs more rows than the plain one.
        public static RowGrid Of(SheetLayout layout)
        {
            var sym = Build(layout, true);
            var plain = Build(layout, false);
            return sym.Rows <= plain.Rows ? sym : plain;
        }

        static RowGrid Build(SheetLayout layout, bool symmetric)
        {
            var g = new RowGrid();
            var items = layout?.Row ?? new List<RowItem>();
            var mainCol = new Dictionary<RowItem, int>();
            int col = 0, bayCol = -1;
            foreach (var it in items)
            {
                if (it.Kind == "bay") { g.Cells.Add(new RowCell { Kind = "bay", Col = col, Span = 2 }); bayCol = col; col += 2; }
                else if (it.Kind == "buoys") { g.Cells.Add(new RowCell { Kind = "buoys", Col = col }); col += 1; }
                else { g.Cells.Add(new RowCell { Kind = "station", Id = it.Station, Col = col }); mainCol[it] = col; col += 1; }
            }
            g.Columns = col;
            var taken = new Dictionary<int, HashSet<int>>();
            HashSet<int> Taken(int r) { if (!taken.TryGetValue(r, out var s)) taken[r] = s = new HashSet<int>(); return s; }
            if (layout != null && layout.BuoysUnderBay && bayCol >= 0)
            {
                g.Cells.Add(new RowCell { Kind = "buoys", Col = bayCol, Row = 2, Span = 2 });
                Taken(2).Add(bayCol); Taken(2).Add(bayCol + 1);
                g.Rows = 2;
            }
            var groups = items.Where(it => it.Kind == "station" && it.Slots.Count + it.Pods.Count > 0).ToList();
            var order = groups.Where(it => it.Side == "L")
                              .Concat(groups.Where(it => it.Side == "R").Reverse())
                              .Concat(groups.Where(it => it.Side != "L" && it.Side != "R")).ToList();
            // another group's pylon column is never free: every group's spans include its own column, in every row it uses
            var pylons = new HashSet<int>(order.Select(it => mainCol[it]));
            // A mirrored pair of groups (left group at column i, right group at Columns-1-i, same number of
            // members) keeps to its own half - neither takes the center column or crosses the middle - and both overflow the same way.
            int leftMax = g.Columns / 2 - 1, rightMin = (g.Columns + 1) / 2;
            var mirrored = new HashSet<RowItem>();
            foreach (var l in order.Where(x => symmetric && x.Side == "L" && mainCol[x] <= leftMax))
            {
                var r = order.FirstOrDefault(x => x.Side == "R" && mainCol[x] == g.Columns - 1 - mainCol[l] && mainCol[x] >= rightMin
                                                  && x.Slots.Count + x.Pods.Count == l.Slots.Count + l.Pods.Count);
                if (r != null) { mirrored.Add(l); mirrored.Add(r); }
            }
            foreach (var it in order)
            {
                int i = mainCol[it];
                var grp = new RowGroup { Main = it.Station, Side = it.Side == "L" || it.Side == "R" ? it.Side : "C", Col = i };
                var members = it.Slots.Select(s => ("station", s)).Concat(it.Pods.Select(p => ("pod", p))).ToList();
                grp.Members = members.Select(m => m.Item1 == "pod" ? "pod:" + m.Item2 : m.Item2).ToList();
                int row = 2, next = 0;
                while (next < members.Count && row <= 12)
                {
                    var free = Taken(row);
                    int rest = members.Count - next;
                    bool placed = false;
                    for (int k = rest; k >= 1 && !placed; k--)
                    {
                        var cands = new List<int>();
                        for (int a0 = i - k + 1; a0 <= i; a0++)
                        {
                            int b0 = a0 + k - 1;
                            bool ok = true;
                            for (int c = a0; c <= b0 && ok; c++)
                                if (free.Contains(c) || (c != i && pylons.Contains(c))
                                    || (mirrored.Contains(it) && ((grp.Side == "L" && c > leftMax) || (grp.Side == "R" && c < rightMin)))) ok = false;
                            if (ok) cands.Add(a0);
                        }
                        if (cands.Count == 0) continue;
                        // Lower rows may reach past the ends of the top row, but only when no span inside it fits
                        int best = cands.OrderBy(a0 => Math.Max(0, -a0) + Math.Max(0, a0 + k - g.Columns))
                                        .ThenBy(a0 => grp.Side == "L" ? a0 : grp.Side == "R" ? -a0 : 0)
                                        .ThenBy(a0 => grp.Side == "C" ? Math.Abs(a0 + (k - 1) / 2.0 - i) : 0).ThenBy(a0 => a0).First();
                        for (int j = 0; j < k; j++)
                        {
                            var (kind, id) = members[next + j];
                            g.Cells.Add(new RowCell { Kind = kind, Id = id, Group = it.Station, Col = best + j, Row = row });
                            free.Add(best + j);
                        }
                        grp.Bands.Add(new RowBand { Row = row, A = best, B = best + k - 1 });
                        next += k; placed = true;
                        g.Rows = Math.Max(g.Rows, row);
                    }
                    if (!placed) grp.Connected = false;
                    row++;
                }
                g.Groups.Add(grp);
            }
            // shift so the leftmost square (any row) is column 0; the grid is as wide as its widest row
            int minC = g.Cells.Count == 0 ? 0 : g.Cells.Min(c => c.Col);
            if (minC < 0)
                foreach (var c in g.Cells) c.Col -= minC;
            if (minC < 0)
                foreach (var gr in g.Groups) { gr.Col -= minC; foreach (var b in gr.Bands) { b.A -= minC; b.B -= minC; } }
            if (g.Cells.Count > 0) g.Columns = Math.Max(g.Columns - Math.Min(0, minC), g.Cells.Max(c => c.Col + c.Span));
            return g;
        }

        public static double X(int col, double x0) => x0 + col * Pitch;
        public static double Y(int row, double y0) => y0 + (row - 1) * RowPitch;

        /// The outline of a group as a closed polygon: around the pylon square and every band below it, 2 px outside the squares
        /// (top-left of the pylon first, clockwise). A row without a band (Connected false) is bridged at the pylon's column.
        public static List<(double X, double Y)> Outline(RowGroup grp, double x0, double y0)
        {
            var bands = new List<(int Row, int A, int B)> { (1, grp.Col, grp.Col) };
            int last = grp.Bands.Count == 0 ? 1 : grp.Bands.Max(b => b.Row);
            for (int r = 2; r <= last; r++)
            {
                var b = grp.Bands.FirstOrDefault(x => x.Row == r);
                bands.Add(b == null ? (r, grp.Col, grp.Col) : (r, b.A, b.B));
            }
            double L(int k) => X(bands[k].A, x0) - Margin;
            double R(int k) => X(bands[k].B, x0) + Size + Margin;
            double Top(int k) => Y(bands[k].Row, y0) - Margin;
            double Bottom(int k) => Y(bands[k].Row, y0) + Height + Margin;
            var p = new List<(double, double)> { (L(0), Top(0)), (R(0), Top(0)) };
            for (int k = 0; k + 1 < bands.Count; k++) { p.Add((R(k), Bottom(k))); p.Add((R(k + 1), Bottom(k))); }
            int n = bands.Count - 1;
            p.Add((R(n), Bottom(n))); p.Add((L(n), Bottom(n)));
            for (int k = n - 1; k >= 0; k--) { p.Add((L(k + 1), Bottom(k))); p.Add((L(k), Bottom(k))); }
            // drop repeated points, then points on a straight line between their neighbors (corners only)
            var q = new List<(double X, double Y)>();
            foreach (var pt in p) if (q.Count == 0 || Math.Abs(q[q.Count - 1].X - pt.Item1) > 1e-9 || Math.Abs(q[q.Count - 1].Y - pt.Item2) > 1e-9) q.Add(pt);
            if (q.Count > 1 && Math.Abs(q[0].X - q[q.Count - 1].X) < 1e-9 && Math.Abs(q[0].Y - q[q.Count - 1].Y) < 1e-9) q.RemoveAt(q.Count - 1);
            bool changed = true;
            while (changed && q.Count > 4)
            {
                changed = false;
                for (int k = 0; k < q.Count; k++)
                {
                    var a = q[(k + q.Count - 1) % q.Count]; var b = q[k]; var c = q[(k + 1) % q.Count];
                    if ((Math.Abs(a.X - b.X) < 1e-9 && Math.Abs(b.X - c.X) < 1e-9) || (Math.Abs(a.Y - b.Y) < 1e-9 && Math.Abs(b.Y - c.Y) < 1e-9))
                    { q.RemoveAt(k); changed = true; break; }
                }
            }
            return q;
        }

        /// Path mini-language for Noesis: "M x,y L x,y ... Z" (invariant culture).
        public static string PathData(IEnumerable<(double X, double Y)> pts)
        {
            var sb = new System.Text.StringBuilder();
            bool first = true;
            foreach (var (x, y) in pts)
            {
                sb.Append(first ? "M " : " L ").Append(x.ToString("0.##", CultureInfo.InvariantCulture)).Append(',').Append(y.ToString("0.##", CultureInfo.InvariantCulture));
                first = false;
            }
            if (!first) sb.Append(" Z");
            return sb.ToString();
        }
    }
}
