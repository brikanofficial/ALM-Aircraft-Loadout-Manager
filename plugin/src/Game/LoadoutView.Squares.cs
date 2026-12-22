#nullable disable
using System.Globalization;
using Alm.Core;
using Noesis;
using SeaPower;
using SeapowerUI.ViewModels;
using UI;
using static UI.NativeUi;
using Station = Alm.Core.Station;

namespace Alm
{
    internal sealed partial class LoadoutView
    {
        // ------------------------------------------------------------------ station squares

        /// Station square of the row (mains: icon 32, station number top-left, count plate "×N"; side slots: icon 18 only).
        void Square(Station st, double x, double y, double w, double h, bool slot)
        {
            var item = MergedItem(st.Id);
            var shown = item == null ? st : Shown(st);
            var r = _ed.Resolved(shown);
            var (look, tag, status) = item == null ? StationState(st, r) : MergedState(item);
            bool sel = item == null ? _sel == st.Id : item.Merged.Contains(_sel);
            var box = SquareBox(w, h, look, sel, IconOf(r), slot ? 18 : 32, look == Look.Loaded ? ShortName(r) : look == Look.Blocked ? "×" : look == Look.Bad ? "!" : "—",
                                slot ? null : item?.Short ?? st.Short, !slot && r.Carries && r.Count > 1 ? "×" + r.Count : null, slot ? 10 : 11);
            if (_hold != null && _hold.Held && (item?.Merged ?? new List<string> { st.Id }).Any(_hold.Stations.Contains))
            {
                status += " · holds the wing sweep" + (_hold.Deg >= 0 ? " at " + _hold.Deg + "°" : "");
                MarkSweep(box);
            }
            Hook(box, () => Select(item?.Station ?? st.Id), CloseUp.RefStore(r), tag, status);
            AddDoom(box, w, h, item?.Merged ?? new List<string> { st.Id }, true);
            Place(box, x, y);
        }

        // ------------------------------------------------------------------ merged squares (F-14 "L2/3")

        /// The row item that shows this station together with others as ONE square, or null.
        RowItem MergedItem(string id) => _sheet.Layout.Row.FirstOrDefault(r => r.Merged.Count > 1 && r.Merged.Contains(id));

        List<Station> MembersOf(Station st) => _sheet.Layout.MergeSet(st.Id).Select(_sheet.Find).Where(x => x != null).ToList();

        /// The member a merged square shows: the one that carries (or holds a pick that is not allowed), else the first.
        Station Shown(Station st)
        {
            var m = MembersOf(st);
            return m.FirstOrDefault(x => _ed.Resolved(x).Carries) ?? m.FirstOrDefault(x => _ed.Pick(x) != "empty") ?? m[0];
        }

        /// Blocked only when every station of the square is blocked (then by all of their blockers).
        List<string> BlockedOf(Station st)
        {
            var m = MembersOf(st);
            if (m.Count < 2) return _ed.BlockedBy(st);
            var all = m.Select(x => _ed.BlockedBy(x)).ToList();
            return all.All(b => b.Count > 0) ? all.SelectMany(b => b).Distinct().ToList() : new List<string>();
        }

        (Look, string, string) MergedState(RowItem item)
        {
            var main = _sheet.Find(item.Station);
            var shown = Shown(main);
            var r = _ed.Resolved(shown);
            string label = item.Short + " · " + (item.Name.Length > 0 ? item.Name : main.Name) + ": ";
            string Relabel(string text, Station x) { string head = x.Short + " · " + x.Name + ": "; return text.StartsWith(head, StringComparison.Ordinal) ? label + text.Substring(head.Length) : text; }
            if (r.Carries || _ed.Pick(shown) != "empty") { var (l, t, st) = StationState(shown, r); return (l, t, Relabel(st, shown)); }
            var by = BlockedOf(main);
            if (by.Count > 0)
            {
                string b = "Blocked by " + string.Join(", ", by.Select(id => _sheet.Find(id)?.Short ?? id));
                return (Look.Blocked, b, label + b.ToLowerInvariant() + ": every store it takes overlaps what is loaded there");
            }
            return (Look.Empty, "Empty", label + "empty");
        }

        string ShortName(Resolved r) { var n = NameOf(r.Fam, r.Version).Name; return n.Length <= 11 ? n : CloseUp.Designation(n); }

        /// Look, hover tag and status text of a station.
        (Look, string, string) StationState(Station st, Resolved r)
        {
            string head = st.Short + " · " + st.Name + ": ";
            if (r.Why != null && (!r.IsEmpty || _ed.Pick(st) != "empty"))
                return (Look.Bad, "Not allowed: " + r.Why, head + "not allowed: " + r.Why);
            if (r.Carries)
            {
                string full = FullName(r) + (r.Count > 1 ? " ×" + r.Count : "");
                return (Look.Loaded, full, head + full + (r.RackLabel.Length > 0 ? " on " + CloseUp.RackName(r.RackLabel, _sheet.Aircraft) : "") + " · " + Rules.Kg(r.MassKg + r.FuelKg) + " · right-click: reference sheet");
            }
            var by = _ed.BlockedBy(st);
            if (by.Count > 0)
            {
                string b = "Blocked by " + string.Join(", ", by.Select(id => _sheet.Find(id)?.Short ?? id));
                return (Look.Blocked, b, head + b.ToLowerInvariant().Replace("blocked by", "blocked by") + ": every store it takes overlaps what is loaded there");
            }
            return (Look.Empty, "Empty", head + "empty");
        }

        /// The square itself: border by look (loaded red, empty dashed, blocked hatched, selected white), icon or text, station
        /// number top-left, count plate bottom-right.
        FrameworkElement SquareBox(double w, double h, Look look, bool selected, ImageSource icon, float iconSize, string text, string id, string count, float fs)
        {
            var g = new Grid { Width = (float)w, Height = (float)h, Background = Brushes.Transparent };
            var rect = new Noesis.Rectangle
            {
                Fill = look == Look.Blocked ? Hatch : selected ? BoxSel : BoxBg,
                Stroke = selected ? Light : look == Look.Loaded ? Red : look == Look.Bad ? WarnBrush : DashGray,
                StrokeThickness = selected || (look == Look.Loaded && id != null) ? 2f : 1f,
            };
            if (!selected && (look == Look.Empty || look == Look.Blocked)) rect.StrokeDashArray = "3,2";
            g.Children.Add(rect);
            if (icon != null && look == Look.Loaded)
            {
                var img = Img(icon, Math.Min(iconSize, (float)Math.Min(w, h) - 4));
                img.HorizontalAlignment = HorizontalAlignment.Center; img.VerticalAlignment = VerticalAlignment.Center;
                g.Children.Add(img);
            }
            else
            {
                var t = Small(text, look == Look.Loaded || look == Look.Bad ? Light : look == Look.Blocked ? DimBrush : MutedBrush);
                t.FontSize = fs; t.HorizontalAlignment = HorizontalAlignment.Center; t.VerticalAlignment = VerticalAlignment.Center;
                t.TextTrimming = TextTrimming.CharacterEllipsis; t.MaxWidth = (float)Math.Max(8, w - 3);
                g.Children.Add(t);
            }
            if (id != null)
            {
                var n = Small(id, MutedBrush); n.FontSize = 10; n.HorizontalAlignment = HorizontalAlignment.Left; n.VerticalAlignment = VerticalAlignment.Top; n.Margin = new Thickness(2, 0, 0, 0);
                g.Children.Add(n);
            }
            if (count != null) g.Children.Add(Plate(count));
            return g;
        }

        /// 2.0.3: the amber corner of a square whose store holds the wing sweep.
        static void MarkSweep(FrameworkElement box)
        {
            if (box is Panel p)
                p.Children.Add(new Noesis.Path { Data = Geometry.Parse("M 0,0 L 9,0 L 9,9 Z"), Fill = Amber, HorizontalAlignment = HorizontalAlignment.Right,
                                                 VerticalAlignment = VerticalAlignment.Top, Margin = new Thickness(0, 1, 1, 0), IsHitTestVisible = false });
        }

        static Border Plate(string count)
        {
            var c = new TextBlock { Text = count, FontSize = 10, Foreground = Light };
            return new Border { Child = c, Background = TagBg, BorderBrush = new SolidColorBrush(Color.FromRgb(106, 109, 114)), BorderThickness = new Thickness(1), Padding = new Thickness(2, 0, 2, 0),
                                HorizontalAlignment = HorizontalAlignment.Right, VerticalAlignment = VerticalAlignment.Bottom, Margin = new Thickness(0, 0, 1, 1), IsHitTestVisible = false };
        }

        void DrawBay(double x, double y, double w)
        {
            var lines = _ed.BayLines();
            int units = lines.Sum(l => l.Count), used = _ed.BaySlotsUsed, cap = _ed.BayCapacity;   // slots, not stores
            string text = lines.Count == 0 ? "Empty" : BayLineLabel(lines[0]) + (lines.Count > 1 ? " +" + (lines.Count - 1) : "");
            var panel = new Grid { Margin = new Thickness(4, 2, 12, 2) };
            var t1 = Small(text, units > 0 ? Light : MutedBrush); t1.FontWeight = units > 0 ? FontWeight.SemiBold : FontWeight.Normal; t1.HorizontalAlignment = HorizontalAlignment.Center;
            t1.TextTrimming = TextTrimming.CharacterEllipsis; t1.MaxWidth = (float)(w - 18);
            panel.Children.Add(t1);
            string word = _sheet.Layout.Row.FirstOrDefault(r => r.Kind == "bay")?.Short ?? "Bay";
            var sub = Small(used + "/" + cap + " " + word, units > 0 ? MutedBrush : Amber); sub.FontSize = 10; sub.HorizontalAlignment = HorizontalAlignment.Center; sub.VerticalAlignment = VerticalAlignment.Bottom;
            panel.Children.Add(sub);
            string tip = _sheet.Layout.BayLabel + ": " + (units == 0 ? "empty" : string.Join(", ", lines.Select(l => StoreLabel(l.Version) + " ×" + l.Count))) + " · " + used + " of " + cap + " slots\nClick to edit the " + _sheet.Layout.BayLabel.ToLowerInvariant() + ".";
            var bay = StoresBox(x, y, w, MainH, units > 0, StoresOpen("bay"), panel, tip, () => OpenStores("bay"));   // Buoys under it: a RowGrid cell
            AddDoom(bay, w, MainH, _sheet.Layout.Bay.Select(p => p.Station), true);
        }

        void DrawBuoys(double x, double w, double y, double h, bool main)
        {
            if (!_ed.PooledBuoys) return;
            int used = _ed.BuoysUsed, cap = _sheet.Buoys.Capacity;
            var panel = new StackPanel { Orientation = main ? Orientation.Vertical : Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(0, 0, 8, 0) };
            var a = Small(main ? used + "/" + cap : "Buoys ", main ? (used > 0 ? Light : MutedBrush) : MutedBrush); a.HorizontalAlignment = HorizontalAlignment.Center;
            var b = Small(main ? "Buoys" : used + "/" + cap, main ? (used > 0 ? MutedBrush : Amber) : (used > 0 ? Light : MutedBrush)); b.FontSize = 10; b.HorizontalAlignment = HorizontalAlignment.Center;
            panel.Children.Add(a); panel.Children.Add(b);
            var types = BuoyPool.Merge(_ed.Buoys);
            string tip = "Sonobuoys (one pool of " + cap + " chutes): " + (types.Count == 0 ? "none" : string.Join(", ", types.Select(t => StoreLabel(t.Store) + " ×" + t.Count))) + "\nClick to edit the sonobuoys.";
            StoresBox(x, y, w, h, used > 0, StoresOpen("buoys"), panel, tip, () => OpenStores("buoys"));
        }

        /// The Bay / Buoys square looks clickable - an amber edge with rounded corners and a warm fill (station squares are
        /// square, gray or red), a chevron "›" at the right edge, a hover state (lighter fill, white edge) and the game's own "select" pointer
        /// while the mouse is on it (the game draws texture cursors through Unity; it has no hand cursor); while the editor is open it is
        /// drawn selected like a selected station (white 2 px edge).
        FrameworkElement StoresBox(double x, double y, double w, double h, bool loaded, bool selected, FrameworkElement content, string tip, Action click)
        {
            var g = new Grid { Width = (float)w, Height = (float)h, Background = Brushes.Transparent };
            var rect = new Noesis.Rectangle { RadiusX = 4, RadiusY = 4 };
            void Look(bool hover)
            {
                rect.Fill = selected ? BoxSel : hover ? StoresHover : StoresFill;
                rect.Stroke = selected || hover ? Light : loaded ? Red : Amber;
                rect.StrokeThickness = selected ? 2f : hover ? 1.5f : loaded ? 2f : 1f;
            }
            Look(false);
            g.Children.Add(rect); g.Children.Add(content);
            var chev = Small("›", selected ? Light : Amber); chev.FontSize = 15; chev.FontWeight = FontWeight.Bold;
            chev.HorizontalAlignment = HorizontalAlignment.Right; chev.VerticalAlignment = VerticalAlignment.Center; chev.Margin = new Thickness(0, 0, 4, 2); chev.IsHitTestVisible = false;
            g.Children.Add(chev);
            Hook(g, click, null, tip.Split('\n')[0], tip.Replace("\n", " · "));
            g.MouseEnter += (_, _) => { Look(true); chev.Foreground = Light; GameCursor.Select(); };
            g.MouseLeave += (_, _) => { Look(false); chev.Foreground = selected ? Light : Amber; GameCursor.Default(); };
            Place(g, x, y);
            return g;
        }

        /// The Bay square's first line: the game's short name of the first loaded store ("MK 44 ×1"), "+N" more types.
        internal string BayLineLabel(BayLine l) => StoreLabel(l.Version) + " ×" + l.Count;

        /// The name of a store as ALM shows it everywhere (LoadoutTab.ShownName: ALM's own name, the game's, the sheet's label).
        internal string StoreLabel(string store) => LoadoutTab.ShownName(_sheet, store);

        void Select(string id)
        {
            _sel = id; _cat = "";   // a click selects (the close-up's x closes it)
            _saving = false; _editKey = "";
        }

        /// The internal stores editor opens in the close-up area like a station close-up; the Bay / Buoys
        /// square is drawn selected while it is open.
        void OpenStores(string tab)
        {
            if (_ed == null) return;
            if (!_stores.Open(_ed, _sheet, tab)) return;
            _sel = StoresSel; _cat = ""; _saving = false; _editKey = "";
        }

        /// "‹ Back" / "×" of the internal stores editor.
        internal void CloseStores() { if (_sel == StoresSel) _sel = ""; _cat = ""; _editKey = ""; }

        bool StoresOpen(string tab) => _sel == StoresSel && _stores.Tab == tab;

    }
}
