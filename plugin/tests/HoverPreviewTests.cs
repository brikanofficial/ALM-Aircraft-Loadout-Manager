using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Editor.SideClears - a dry run of the real pick path on a copy of the editor, diffed against the current picks: the
    /// loaded stations a hovered pick would clear as a side effect (never the station picked, nor the mirror station that takes the
    /// mirrored pick). The preview must equal what the click then does.
    public class HoverPreviewTests
    {
        readonly Xunit.Abstractions.ITestOutputHelper _out;
        public HoverPreviewTests(Xunit.Abstractions.ITestOutputHelper output) { _out = output; }

        static Editor Ed(bool mirror, int year = 1985) => new Editor(Sheet.Parse(Fx.Fighter())) { Year = year, EnforceNations = false, Mirror = mirror };

        /// Preview, then the real click: the dry run left the editor as it was, and the preview is exactly the click's own report of
        /// what it cleared and the stations it changed besides the ones it aimed at.
        static List<string> PreviewThenClick(Editor e, Func<Editor, PickResult> click)
        {
            var before = new Dictionary<string, string>(e.Picks);
            var preview = e.SideClears(click);
            Assert.Equal(before, new Dictionary<string, string>(e.Picks));
            var res = click(e);
            var changed = before.Where(kv => kv.Value != "empty" && e.Picks[kv.Key] != kv.Value && !res.Targets.Contains(kv.Key) && !(res.Turned.Contains(kv.Key) && e.Picks[kv.Key] != "empty")).Select(kv => kv.Key);
            Assert.Equal(changed.OrderBy(x => x, StringComparer.Ordinal), preview.OrderBy(x => x, StringComparer.Ordinal));
            Assert.Equal(res.Cleared.Distinct().OrderBy(x => x, StringComparer.Ordinal), preview.OrderBy(x => x, StringComparer.Ordinal));
            return preview;
        }

        [Fact] public void A_conflict_clear_is_previewed()
        {
            var e = Ed(false);
            Assert.True(e.Pick("W1S5", "1.5:recce").Ok);
            // a TER on Left 1 overlaps the recce pod on the center (enforced overlap conflict)
            Assert.Equal(new[] { "W1S5" }, PreviewThenClick(e, x => x.Pick("W1S2", "1.2:bomb|TER")));
            Assert.Equal("empty", e.Pick(e.Sheet.Find("W1S5")));
            // and the other way round: the pod clears the TER
            Assert.Equal(new[] { "W1S2" }, PreviewThenClick(e, x => x.Pick("W1S5", "1.5:recce")));
        }

        [Fact] public void A_merged_square_clear_is_previewed()
        {
            var s = Sheet.Parse(Fx.Fighter());
            // Left 2 + Left 1 and Right 2 + Right 1 shown as ONE square each (as the F-14's L2/3): a store on one empties the other
            s.Layout.Row.First(r => r.Station == "W1S1").Merged = new List<string> { "W1S1", "W1S2" };
            s.Layout.Row.First(r => r.Station == "W1S4").Merged = new List<string> { "W1S4", "W1S3" };
            s.Layout.Row.RemoveAll(r => r.Station == "W1S2" || r.Station == "W1S3");
            var e = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = false };
            Assert.True(e.Pick("W1S2", "1.2:tank").Ok);
            Assert.Equal(new[] { "W1S2" }, PreviewThenClick(e, x => x.Pick("W1S1", "1.1:aim-9")));
            // with Mirror on the mirrored Sidewinder on Right 2 empties Right 1 too
            var m = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = true };
            Assert.True(m.Pick("W1S2", "1.2:tank").Ok);
            Assert.Equal("1.3:tank", m.Pick(s.Find("W1S3")));
            Assert.Equal(new[] { "W1S2", "W1S3" }, PreviewThenClick(m, x => x.Pick("W1S1", "1.1:aim-9")));
        }

        [Fact] public void The_mirror_picks_side_effect_is_previewed()
        {
            var e = Ed(true);
            Assert.True(e.Pick("W1S2", "1.2:tank").Ok);                 // Left 1 + Right 1 tanks
            Assert.True(e.Pick("W1S5", "1.5:recce").Ok);
            // a TER on Right 1 has no conflict of its own; the mirrored TER on Left 1 overlaps the recce pod. Right 1 (picked) and
            // Left 1 (the mirror target) only have their tanks replaced: not side clears
            Assert.Equal(new[] { "W1S5" }, PreviewThenClick(e, x => x.Pick("W1S3", "1.3:bomb|TER")));
            Assert.Equal("1.2:bomb|TER", e.Pick(e.Sheet.Find("W1S2")));
            // Mirror off: the same pick clears nothing
            var off = Ed(false);
            Assert.True(off.Pick("W1S5", "1.5:recce").Ok);
            Assert.Empty(PreviewThenClick(off, x => x.Pick("W1S3", "1.3:bomb|TER")));
        }

        [Fact] public void A_stock_pair_does_not_clear()
        {
            var e = Ed(true);
            Assert.True(e.Pick("W1S5", "1.5:bigtank").Ok);
            // big center tank + Right 1 tank: a clearance conflict the sheet does not enforce (stock carries the pair)
            Assert.Empty(PreviewThenClick(e, x => x.Pick("W1S3", "1.3:tank")));
            // the same pair enforced would clear
            var s = Sheet.Parse(Fx.Fighter());
            var c = s.Conflicts.Single(x => x.A == "W1S5" && x.B == "W1S3");
            c.Enforce = true; c.Kind = "overlap";
            var f = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = true };
            Assert.True(f.Pick("W1S5", "1.5:bigtank").Ok);
            Assert.Equal(new[] { "W1S5" }, PreviewThenClick(f, x => x.Pick("W1S3", "1.3:tank")));
        }

        [Fact] public void Nothing_to_clear_gives_an_empty_list()
        {
            var e = Ed(true, 2000);
            Assert.Empty(PreviewThenClick(e, x => x.Pick("W1S1", "1.1:aim-9")));     // empty aircraft
            // Left 2 + Right 2 carry Sidewinders: an AMRAAM replaces both - the station and its mirror target are not side clears
            Assert.Empty(PreviewThenClick(e, x => x.Pick("W1S4", "1.4:aim-120")));
            // refused picks change nothing
            var old = Ed(true, 1985);
            Assert.True(old.Pick("W1S5", "1.5:recce").Ok);
            Assert.Empty(old.SideClears(x => x.Pick("W1S1", "1.1:aim-120")));        // from 1991
            Assert.Empty(old.SideClears(x => x.Pick("W1S2", "1.2:no-such-option")));
            Assert.Empty(old.SideClears(null));
        }

        [Fact] public void A_store_page_pick_refused_at_the_version_step_changes_nothing()
        {
            var s = Sheet.Parse(Fx.Fighter());
            // Left 2's Sidewinder family lists a version its count table cannot place (no count entries, as in a work-in-progress
            // mirror-completed sheet): the family step loads the stock Sidewinder, the version step is refused
            s.Find("W1S1").Families.Add(new StationFamily { Family = "aim-9", Versions = { "aim-9", "aim-9x" }, Options = { "1.1:aim-9" } });
            s.Conflicts.Add(new Conflict { A = "W1S1", AOption = "1.1:aim-9", B = "W1S5", BOption = "1.5:recce", Kind = "overlap", Enforce = true });
            var e = new Editor(s) { Year = 1985, EnforceNations = false, Mirror = false };
            Assert.True(e.Pick("W1S5", "1.5:recce").Ok);
            Assert.Equal(new[] { "W1S5" }, e.SideClears(x => x.Pick("W1S1", "1.1:aim-9")));   // the stock Sidewinder would clear the pod
            var before = new Dictionary<string, string>(e.Picks);
            Assert.Empty(e.SideClears(x => x.PickStore("W1S1", "aim-9", "aim-9x")));
            var r = e.PickStore("W1S1", "aim-9", "aim-9x");
            Assert.False(r.Ok);
            Assert.Equal(before, new Dictionary<string, string>(e.Picks));                        // nothing changed, the pod stays
        }

        [Fact] public void The_copy_is_independent()
        {
            var e = Ed(true);
            Assert.True(e.Pick("W1S2", "1.2:tank").Ok);
            e.Buoys.Add(new BuoySlot { Store = "b1", Count = 2 });
            var c = e.Copy();
            Assert.Equal(e.Picks, c.Picks);
            Assert.Equal((e.Year, e.Mirror, e.Nation, e.EnforceNations), (c.Year, c.Mirror, c.Nation, c.EnforceNations));
            c.Pick("W1S2", "empty"); c.Buoys[0].Count = 5; c.Mirror = false;
            Assert.Equal("1.2:tank", e.Pick(e.Sheet.Find("W1S2")));
            Assert.Equal((2, true), (e.Buoys[0].Count, e.Mirror));
        }

        // ------------------------------------------------------------------ generated sheets (ALM2_STATIONS)

        static IEnumerable<Sheet> Sheets()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) yield break;
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(x => x, StringComparer.Ordinal))
            {
                var s = Sheet.Parse(File.ReadAllText(f));
                if (s.Usable && s.Revision >= 10) yield return s;
            }
        }

        static GameName N(string store) => GameName.Parse(null);

        [Fact] public void Generated_f14_store_page_pick_previews_the_merged_station()
        {
            var s = Sheets().FirstOrDefault(x => x.Aircraft == "usn_f-14b");
            if (s == null || !s.Layout.Row.Exists(r => r.Merged.Count > 1)) return;
            Station By(string sh) => s.Stations.First(x => x.Short == sh);
            foreach (bool mirror in new[] { false, true })
            {
                var e = new Editor(s) { Year = 1990, EnforceNations = false, Mirror = mirror };
                e.Clear();
                var items = s.Layout.MergeSet(By("L2").Id).Select(s.Find).SelectMany(m => CloseUp.Items(e, m, N)).ToList();
                var sparrow = items.First(i => i.Fam.Family == "aim-7");
                var phoenix = items.First(i => i.Fam.Family == "aim-54");
                Assert.True(e.PickStore(phoenix.St.Id, phoenix.Fam.Family, phoenix.Store).Ok);   // L2 (and R2) Phoenix
                var l = PreviewThenClick(e, x => x.PickStore(sparrow.St.Id, sparrow.Fam.Family, sparrow.Store));
                Assert.Contains(By("L2").Id, l);
                Assert.Equal(mirror, l.Contains(By("R2").Id));
                Assert.DoesNotContain(By("L3").Id, l);
                Assert.DoesNotContain(By("R3").Id, l);
                _out.WriteLine("F-14B, Mirror " + (mirror ? "on" : "off") + ": Sparrow on L3 clears " + string.Join(", ", l.Select(id => s.Find(id).Short)));
            }
        }

        /// Every store-page pick (each station's families, latest version) from each sheet's first stock loadout, Mirror on and off:
        /// the preview equals the click's own report and diff, and the dry run never changes the editor.
        [Fact] public void Generated_previews_match_the_click()
        {
            int n = 0, hits = 0; var bad = new List<string>();
            foreach (var s in Sheets())
            {
                var p = s.Presets.FirstOrDefault(x => x.Picks.Count > 0);
                if (p == null) continue;
                foreach (bool mirror in new[] { true, false })
                foreach (var st in s.RowStations)
                    foreach (var f in st.Families)
                    {
                        var e = new Editor(s) { EnforceNations = false, Mirror = mirror };
                        e.LoadPreset(p);
                        string v = Picking.DefaultVersion(s, f, e.Year);
                        Func<Editor, PickResult> click = x => x.PickStore(st.Id, f.Family, v);
                        var before = new Dictionary<string, string>(e.Picks);
                        var preview = e.SideClears(click);
                        bool same = before.Count == e.Picks.Count && before.All(kv => e.Picks[kv.Key] == kv.Value);
                        var res = click(e);
                        var changed = before.Where(kv => kv.Value != "empty" && e.Picks[kv.Key] != kv.Value && !res.Targets.Contains(kv.Key) && !(res.Turned.Contains(kv.Key) && e.Picks[kv.Key] != "empty")).Select(kv => kv.Key).OrderBy(x => x, StringComparer.Ordinal).ToList();
                        var cleared = res.Cleared.Distinct().OrderBy(x => x, StringComparer.Ordinal).ToList();
                        var pv = preview.OrderBy(x => x, StringComparer.Ordinal).ToList();
                        n++; if (pv.Count > 0) hits++;
                        if (!same || !pv.SequenceEqual(changed) || !pv.SequenceEqual(cleared))
                            bad.Add(s.Aircraft + " " + p.Key + (mirror ? "" : " (mirror off)") + " " + st.Short + " " + f.Family + "/" + v + ": preview [" + string.Join(",", pv) + "] diff [" + string.Join(",", changed) + "] cleared [" + string.Join(",", cleared) + "]" + (same ? "" : " (dry run changed the editor)"));
                    }
            }
            // rocket pods (the pod close-up's choice list): every tube filled at once, the mirror pod too
            int pods = 0;
            foreach (var s in Sheets())
            {
                var p = s.Presets.FirstOrDefault(x => x.Picks.Count > 0);
                foreach (var pod in s.Layout.Pods)
                    for (int c = 0; c < pod.Choices.Count; c++)
                    {
                        var e = new Editor(s) { EnforceNations = false };
                        if (p != null) e.LoadPreset(p);
                        int ci = c;
                        Func<Editor, PickResult> click = x => x.SetPod(pod, ci);
                        var before = new Dictionary<string, string>(e.Picks);
                        var preview = e.SideClears(click).OrderBy(x => x, StringComparer.Ordinal).ToList();
                        var res = click(e);
                        var changed = before.Where(kv => kv.Value != "empty" && e.Picks[kv.Key] != kv.Value && !res.Targets.Contains(kv.Key) && !(res.Turned.Contains(kv.Key) && e.Picks[kv.Key] != "empty")).Select(kv => kv.Key).OrderBy(x => x, StringComparer.Ordinal).ToList();
                        pods++;
                        if (!preview.SequenceEqual(changed)) bad.Add(s.Aircraft + " pod " + pod.Short + " choice " + c + ": preview [" + string.Join(",", preview) + "] diff [" + string.Join(",", changed) + "]");
                        Assert.All(pod.Stations, id => Assert.Contains(id, res.Targets));
                    }
            }
            _out.WriteLine(pods + " rocket pod choices checked");
            _out.WriteLine(n + " store-page picks checked, " + hits + " with side clears, " + bad.Count + " mismatches");
            Assert.True(bad.Count == 0, bad.Count + ": " + string.Join("; ", bad.Take(10)));
            Assert.True(n == 0 || (n > 1000 && hits > 0), n + " picks, " + hits + " with side clears");
        }
    }
}
