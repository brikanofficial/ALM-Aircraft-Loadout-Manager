#nullable disable
namespace Alm.Core
{
    /// One loaded type of the internal-stores pop-up: a family in one version, so many units.
    public sealed class BayLine
    {
        public string Family = "", Version = ""; public int Count;
        public BayLine Clone() => new BayLine { Family = Family, Version = Version, Count = Count };
        public override string ToString() => Family + "|" + Version + " x" + Count;
    }

    /// What one position carries after the allocation: line index and units.
    public sealed class BaySeat { public string Station = ""; public int Line; public int Count; }

    /// Mixed bay loads: every position is its own station and takes ONE line, in one of the counts it offers for
    /// that line's family (usually 1; rotary launchers / stacked groups more). The loaded units are allocated to positions with
    /// a bipartite matching, most-constrained units first; "fits N" is how many more units of a line the matcher can place.
    public static class BayMatch
    {
        /// counts(position, line) = the counts the position offers for that line (empty = does not take it). Positions are
        /// tried in the given order (put the ones stock uses most first: a partial load lands where stock puts it).
        /// Returns the seats, or null when the lines cannot all be placed.
        /// clash(a, line a, count a, b, line b, count b) = those two seats cannot both be loaded (their stores pass through
        /// each other: an enforced conflict or clears entry between the positions' picks); the allocation never uses such a pair.
        /// prefer(position, line) = the position holds that line now (or a stock preset puts it there): tried first, so a re-deal
        /// keeps stores where they are when it can. With neither, the search is a plain matching.
        public static List<BaySeat> Allocate(IList<BayPosition> pos, IList<BayLine> lines, Func<BayPosition, BayLine, IList<int>> counts, int budget = 40000,
                                             Func<BayPosition, BayLine, int, BayPosition, BayLine, int, bool> clash = null, Func<BayPosition, BayLine, bool> prefer = null)
        {
            int n = pos.Count, m = lines.Count;
            var acc = new IList<int>[n, m];
            bool unitOnly = true;
            for (int i = 0; i < n; i++)
                for (int j = 0; j < m; j++)
                {
                    var c = lines[j].Count > 0 ? counts(pos[i], lines[j]) ?? Array.Empty<int>() : Array.Empty<int>();
                    acc[i, j] = c.Where(x => x >= 1).Distinct().OrderByDescending(x => x).ToList();
                    if (acc[i, j].Count > 0 && !(acc[i, j].Count == 1 && acc[i, j][0] == 1)) unitOnly = false;
                }
            int need = lines.Sum(l => Math.Max(0, l.Count));
            if (need == 0) return new List<BaySeat>();
            return unitOnly && clash == null && prefer == null ? Units(pos, lines, acc) : Search(pos, lines, acc, budget, clash, prefer);
        }

        /// Every position takes one unit: Kuhn's augmenting paths, most-constrained units first (exact).
        static List<BaySeat> Units(IList<BayPosition> pos, IList<BayLine> lines, IList<int>[,] acc)
        {
            int n = pos.Count, m = lines.Count;
            var units = new List<int>();
            for (int j = 0; j < m; j++) for (int k = 0; k < lines[j].Count; k++) units.Add(j);
            if (units.Count > n) return null;
            int Options(int j) { int c = 0; for (int i = 0; i < n; i++) if (acc[i, j].Count > 0) c++; return c; }
            var order = Enumerable.Range(0, units.Count).OrderBy(u => Options(units[u])).ThenBy(u => units[u]).ToList();
            var owner = Enumerable.Repeat(-1, n).ToArray();
            bool Try(int u, bool[] seen)
            {
                for (int i = 0; i < n; i++)
                {
                    if (seen[i] || acc[i, units[u]].Count == 0) continue;
                    seen[i] = true;
                    if (owner[i] < 0 || Try(owner[i], seen)) { owner[i] = u; return true; }
                }
                return false;
            }
            foreach (int u in order) if (!Try(u, new bool[n])) return null;
            var seats = new List<BaySeat>();
            for (int i = 0; i < n; i++) if (owner[i] >= 0) seats.Add(new BaySeat { Station = pos[i].Station, Line = units[owner[i]], Count = 1 });
            return seats;
        }

        /// Positions offering counts > 1: depth-first over the lines (most constrained first), each line filled from the free
        /// positions that take it (the ones fewest other lines can use first, then the largest counts), counts tried largest
        /// first; a node budget keeps it bounded (out of budget = does not fit).
        static List<BaySeat> Search(IList<BayPosition> pos, IList<BayLine> lines, IList<int>[,] acc, int budget,
                                    Func<BayPosition, BayLine, int, BayPosition, BayLine, int, bool> clash = null, Func<BayPosition, BayLine, bool> prefer = null)
        {
            int n = pos.Count, m = lines.Count;
            var lineOrder = Enumerable.Range(0, m).Where(j => lines[j].Count > 0)
                .OrderBy(j => Enumerable.Range(0, n).Sum(i => acc[i, j].Count == 0 ? 0 : acc[i, j][0])).ThenBy(j => j).ToList();
            foreach (int j in lineOrder) if (Enumerable.Range(0, n).Sum(i => acc[i, j].Count == 0 ? 0 : acc[i, j][0]) < lines[j].Count) return null;
            var used = new bool[n];
            var seat = new (int Line, int Count)[n];
            for (int i = 0; i < n; i++) seat[i] = (-1, 0);
            int nodes = 0;
            List<int> Candidates(int j)
            {
                return Enumerable.Range(0, n).Where(i => !used[i] && acc[i, j].Count > 0)
                    .OrderBy(i => prefer != null && prefer(pos[i], lines[j]) ? 0 : 1)
                    .ThenBy(i => lineOrder.Count(o => o != j && acc[i, o].Count > 0)).ThenByDescending(i => acc[i, j][0]).ThenBy(i => i).ToList();
            }
            bool Clashes(int i, int j, int c)
            {
                if (clash == null) return false;
                for (int k = 0; k < n; k++)
                    if (k != i && used[k] && seat[k].Line >= 0 && clash(pos[i], lines[j], c, pos[k], lines[seat[k].Line], seat[k].Count)) return true;
                return false;
            }
            bool Fill(int li, int left, List<int> cands, int from)
            {
                if (++nodes > budget) return false;
                if (left == 0)
                {
                    if (li + 1 >= lineOrder.Count) return true;
                    int nj = lineOrder[li + 1];
                    return Fill(li + 1, lines[nj].Count, Candidates(nj), 0);
                }
                int j = lineOrder[li];
                int capLeft = 0;
                for (int k = from; k < cands.Count; k++) if (!used[cands[k]]) capLeft += acc[cands[k], j][0];
                if (capLeft < left) return false;
                for (int k = from; k < cands.Count; k++)
                {
                    int i = cands[k];
                    if (used[i]) continue;
                    foreach (int c in acc[i, j])
                    {
                        if (c > left) continue;
                        if (Clashes(i, j, c)) continue;
                        used[i] = true; seat[i] = (j, c);
                        if (Fill(li, left - c, cands, k + 1)) return true;
                        used[i] = false; seat[i] = (-1, 0);
                        if (nodes > budget) return false;
                    }
                }
                return false;
            }
            if (lineOrder.Count == 0) return new List<BaySeat>();
            int j0 = lineOrder[0];
            if (!Fill(0, lines[j0].Count, Candidates(j0), 0)) return null;
            var seats = new List<BaySeat>();
            for (int i = 0; i < n; i++) if (seat[i].Line >= 0) seats.Add(new BaySeat { Station = pos[i].Station, Line = seat[i].Line, Count = seat[i].Count });
            return seats;
        }

        /// Most units the line could have (every position that takes it at its largest count): the search bound.
        public static int Bound(IList<BayPosition> pos, BayLine line, Func<BayPosition, BayLine, IList<int>> counts)
        {
            var probe = line.Clone(); if (probe.Count <= 0) probe.Count = 1;
            int s = 0;
            foreach (var p in pos) { var c = counts(p, probe); if (c != null && c.Count > 0) s += c.Max(); }
            return s;
        }

        /// How many more units of lines[index] fit with the others unchanged (0 = no room).
        public static int FitsMore(IList<BayPosition> pos, IList<BayLine> lines, int index, Func<BayPosition, BayLine, IList<int>> counts,
                                   Func<BayPosition, BayLine, int, BayPosition, BayLine, int, bool> clash = null)
        {
            int cur = Math.Max(0, lines[index].Count), bound = Bound(pos, lines[index], counts);
            var trial = lines.Select(l => l.Clone()).ToList();
            for (int t = bound; t > cur; t--)        // the largest total that fits (totals need not be contiguous)
            {
                trial[index].Count = t;
                if (Allocate(pos, trial, counts, 6000, clash) != null) return t - cur;
            }
            return 0;
        }

        /// The next total of lines[index] above (dir > 0) or below (dir < 0) the current one that fits; -1 when there is none
        /// (0 is always possible going down: the line goes away).
        public static int NextTotal(IList<BayPosition> pos, IList<BayLine> lines, int index, int dir, Func<BayPosition, BayLine, IList<int>> counts,
                                    Func<BayPosition, BayLine, int, BayPosition, BayLine, int, bool> clash = null)
        {
            int cur = Math.Max(0, lines[index].Count), bound = Bound(pos, lines[index], counts);
            var trial = lines.Select(l => l.Clone()).ToList();
            if (dir > 0)
            {
                for (int t = cur + 1; t <= bound; t++) { trial[index].Count = t; if (Allocate(pos, trial, counts, 6000, clash) != null) return t; }
                return -1;
            }
            for (int t = cur - 1; t >= 1; t--) { trial[index].Count = t; if (Allocate(pos, trial, counts, 6000, clash) != null) return t; }
            return 0;
        }
    }
}
