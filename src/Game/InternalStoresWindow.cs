#nullable disable
using System.Globalization;
using Alm.Core;
using Noesis;
using static UI.NativeUi;

namespace Alm
{
    /// The internal stores editor: drawn in the Loadout tab's close-up area like a station
    /// close-up, opened from the Bay / Buoys squares. Header "‹ Back · Bomb bay ·
    /// 4 of 4 slots" with Bomb bay / Sonobuoys toggles and ×; the presets row; three columns - the slot diagram (cells colored per store, a
    /// store that fills several slots spans them), the Add list (category chips; "up to N" / "+N fit" / "no room" / "from YEAR"; stores of
    /// other nations are not listed unless ShowOtherNationWeapons) and the loaded rows (version, − n +, kg, ×); the footer "Bay 450 kg ·
    /// sonobuoys 345 kg". Right-click on any weapon row opens its reference sheet. Mixed bay loads: each position is its own station, the
    /// units are allocated with a bipartite matching (Editor.SetBayLines); counts in the header, tab and Bay square are slots
    /// (Editor.BaySlotsUsed), not stores.
    internal sealed class InternalStoresPanel
    {
        static readonly Color[] Palette =
        {
            Color.FromRgb(91, 141, 184), Color.FromRgb(155, 123, 196), Color.FromRgb(213, 168, 118), Color.FromRgb(78, 158, 142), Color.FromRgb(196, 72, 59),
            Color.FromRgb(184, 134, 78), Color.FromRgb(47, 111, 100), Color.FromRgb(213, 138, 126), Color.FromRgb(127, 166, 80), Color.FromRgb(201, 180, 88),
        };
        const float LeftCol = 143, AddCol = 196;

        readonly LoadoutView _view;
        Editor _ed; Sheet _sh;
        string _tab = "bay", _cat = "All", _note = "";
        readonly Dictionary<string, Brush> _colors = new Dictionary<string, Brush>(StringComparer.OrdinalIgnoreCase);
        // hover preview of what a "+" would clear - the red crosshatch over the positions it empties, the footer names them
        readonly Dictionary<string, FrameworkElement> _cellDoom = new Dictionary<string, FrameworkElement>(StringComparer.Ordinal);
        TextBlock _foot; string _footText = ""; Brush _footBrush; object _pvOwner;

        public InternalStoresPanel(LoadoutView view) { _view = view; }

        /// "bay" or "buoys": the part shown (the row's Bay or Buoys square is drawn selected while it is open).
        public string Tab => _tab;

        /// Opens the editor for an aircraft on a tab; false when the aircraft has neither a bay nor a sonobuoy pool.
        public bool Open(Editor ed, Sheet sh, string tab)
        {
            bool hasBay = sh.Layout.HasBay, hasBuoys = ed.PooledBuoys;
            if (!hasBay && !hasBuoys) return false;
            if (_ed != ed) { _cat = "All"; _colors.Clear(); }
            _ed = ed; _sh = sh; _note = "";
            string want = tab == "buoys" && hasBuoys ? "buoys" : hasBay ? "bay" : "buoys";
            if (want != _tab) _cat = "All";
            _tab = want;
            if (_colors.Count == 0)
            {
                int i = 0;
                foreach (var f in sh.Families) _colors[f.Id] = new SolidColorBrush(Palette[i++ % Palette.Length]);
                foreach (var t in sh.Buoys.Types) _colors["buoy:" + t.Store] = new SolidColorBrush(Palette[i++ % Palette.Length]);
            }
            return true;
        }

        /// Forgets the aircraft (another type selected): the next Open starts on its own colors and filters.
        public void Reset() { EndPreview(_pvOwner); _ed = null; _sh = null; _note = ""; _cat = "All"; _colors.Clear(); }

        /// What the panel shows: the close-up is rebuilt when this changes (picks, buoys, filters, the note).
        public string Key() => _ed == null ? "" : _tab + "|" + _cat + "|" + _ed.Year + "|" + _ed.Unrestricted + _ed.EnforceNations + "|" + _ed.Nation + "|" + _note + "|"
            + string.Join(";", _sh.Layout.Bay.Select(p => _ed.Pick(_sh.Find(p.Station)))) + "|" + string.Join(";", _ed.Buoys.Select(b => b.Store + "x" + b.Count))
            + "|" + _ed.MaxBuoyTypes;

        /// Keel's activity journal - one scope for the edit and the redraw it causes (the panel's own Build scope is left out)
        void Change(Action a)
        {
            using (Activity.Batch(AlmActivityKind.UiInput, "internal stores: edit " + (_sh?.Aircraft ?? "?") + " " + _tab))
                _view.Guarded(() => { _note = ""; a(); _view.Edited(); });
        }

        Brush ColorOf(string key) => _colors.TryGetValue(key, out var b) ? b : LoadoutView.DashGray;

        // ------------------------------------------------------------------ layout

        /// The close-up content (frame as a station close-up: LineBg, 1 px border).
        public FrameworkElement Build()
        {
            // Keel's activity journal - the editor's page built (opened, or redrawn after a change elsewhere)
            using (Activity.Begin(AlmActivityKind.UiInput, "internal stores: " + (_sh?.Aircraft ?? "?") + " " + _tab + " page"))
                return BuildPage();
        }

        FrameworkElement BuildPage()
        {
            EndPreview(_pvOwner);
            _cellDoom.Clear();
            if (_ed == null) return LoadoutView.Small("", LoadoutView.MutedBrush);
            bool bay = _tab == "bay";
            var g = new Grid { Margin = new Thickness(8, 6, 8, 4) };
            foreach (var h in new[] { new GridLength(22), GridLength.Auto, new GridLength(1, GridUnitType.Star), GridLength.Auto }) g.RowDefinitions.Add(new RowDefinition { Height = h });
            g.Children.Add(Header(bay));
            var presets = Presets(bay); Grid.SetRow(presets, 1); g.Children.Add(presets);

            var body = new Grid { Margin = new Thickness(0, 4, 0, 4) };
            body.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(LeftCol) });
            body.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(AddCol) });
            body.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            var left = new Border { BorderBrush = new SolidColorBrush(Color.FromRgb(59, 62, 67)), BorderThickness = new Thickness(0, 0, 1, 0), Padding = new Thickness(0, 0, 6, 0), Child = bay ? BayDiagram() : BuoyDiagram() };
            body.Children.Add(left);
            var add = bay ? BayAdd() : BuoyAdd(); add.Margin = new Thickness(8, 0, 0, 0);
            Grid.SetColumn(add, 1); body.Children.Add(add);
            var right = new Border { BorderBrush = LoadoutView.PopBorder, BorderThickness = new Thickness(1, 0, 0, 0), Padding = new Thickness(8, 0, 0, 0), Margin = new Thickness(6, 0, 0, 0), Child = bay ? BayLoaded() : BuoyLoaded() };
            Grid.SetColumn(right, 2); body.Children.Add(right);
            Grid.SetRow(body, 2); g.Children.Add(body);

            double buoyKg = _ed.Buoys.Sum(b => (_sh.Buoys.FindType(b.Store)?.UnitMassKg ?? 0) * Math.Max(0, b.Count));
            var parts = new List<string>();
            if (_sh.Layout.HasBay) parts.Add("Bay " + Rules.Kg(_ed.BayKg));
            if (_ed.PooledBuoys) parts.Add("sonobuoys " + Rules.Kg(buoyKg));
            string text = (_note.Length > 0 ? _note + "  ·  " : "") + string.Join(" · ", parts);
            var ft = LoadoutView.Small(text, _note.Length > 0 ? LoadoutView.WarnBrush : LoadoutView.MutedBrush);
            ft.TextTrimming = TextTrimming.CharacterEllipsis; ft.Height = 14;
            _foot = ft; _footText = text; _footBrush = ft.Foreground;
            Grid.SetRow(ft, 3); g.Children.Add(ft);
            return new Border { Background = LoadoutView.LineBg, BorderBrush = LoadoutView.PopBorder, BorderThickness = new Thickness(1), MinHeight = 150, Child = g };
        }

        /// "‹ Back · Bomb bay · 4 of 4 slots" + the Bomb bay / Sonobuoys toggles (only what the aircraft has) + ×.
        FrameworkElement Header(bool bay)
        {
            var head = new Grid();
            foreach (var w in new[] { GridLength.Auto, new GridLength(1, GridUnitType.Star), GridLength.Auto, GridLength.Auto }) head.ColumnDefinitions.Add(new ColumnDefinition { Width = w });
            var back = Button("‹ Back", () => _view.Guarded(() => _view.CloseStores()));
            LoadoutView.Lean(back, 20); back.FontSize = 11; back.Foreground = LoadoutView.Amber; back.Margin = new Thickness(0, 0, 6, 0);
            WithTooltip(back, "Back to the stations, nothing changed");
            head.Children.Add(back);
            string title = bay ? _sh.Layout.BayLabel + " · " + _ed.BaySlotsUsed + " of " + _ed.BayCapacity + " slots"
                               : "Sonobuoys · " + _ed.BuoysUsed + " of " + _sh.Buoys.Capacity + " chutes";
            var tt = LoadoutView.Small(title, LoadoutView.Light); tt.FontWeight = FontWeight.SemiBold; tt.FontSize = 12; tt.VerticalAlignment = VerticalAlignment.Center; tt.TextTrimming = TextTrimming.CharacterEllipsis;
            Grid.SetColumn(tt, 1); head.Children.Add(tt);
            var tabs = new StackPanel { Orientation = Orientation.Horizontal, VerticalAlignment = VerticalAlignment.Center };
            var list = new List<(string Id, string Label, string Tip)>();
            if (_sh.Layout.HasBay) list.Add(("bay", _sh.Layout.BayLabel + " " + _ed.BaySlotsUsed + "/" + _ed.BayCapacity, "Slots in use / slots of the " + _sh.Layout.BayLabel.ToLowerInvariant() + " (a store that fills a position counts all of its slots)"));
            if (_ed.PooledBuoys) list.Add(("buoys", "Sonobuoys " + _ed.BuoysUsed + "/" + _sh.Buoys.Capacity, "Sonobuoys loaded / chutes"));
            if (list.Count > 1)
                foreach (var (id, label, tip) in list)
                {
                    var b = Button(label, () => Change(() => { if (_tab != id) { _tab = id; _cat = "All"; } }));
                    LoadoutView.Lean(b, 20); b.FontSize = 11; b.Margin = new Thickness(4, 0, 0, 0);
                    b.BorderBrush = id == _tab ? LoadoutView.Red : LoadoutView.PopBorder; b.BorderThickness = new Thickness(id == _tab ? 0 : 1, id == _tab ? 0 : 1, id == _tab ? 0 : 1, 2);
                    b.Background = id == _tab ? LoadoutView.BoxSel : LoadoutView.LineBg;
                    b.Foreground = id == _tab ? LoadoutView.Light : LoadoutView.MutedBrush;
                    WithTooltip(b, tip);
                    tabs.Children.Add(b);
                }
            Grid.SetColumn(tabs, 2); head.Children.Add(tabs);
            var x = Button("×", () => _view.Guarded(() => _view.CloseStores())); LoadoutView.Lean(x, 20); x.Width = 20; x.MinWidth = 0; x.Padding = new Thickness(0); x.Margin = new Thickness(6, 0, 0, 0);
            WithTooltip(x, "Close");
            Grid.SetColumn(x, 3); head.Children.Add(x);
            return head;
        }

        FrameworkElement Presets(bool bay)
        {
            var presets = new WrapPanel { Margin = new Thickness(0, 4, 0, 0) };
            var pl = LoadoutView.Small("Presets", LoadoutView.MutedBrush); pl.VerticalAlignment = VerticalAlignment.Center; pl.Margin = new Thickness(0, 0, 6, 2);
            presets.Children.Add(pl);
            // the loadouts of the loadout list (no "Default": "Default / ASW" reads "ASW", the Default alone is not offered)
            foreach (var p in _ed.OfferedInternal(bay ? _sh.Layout.BayPresets : _sh.Layout.BuoyPresets, LoadoutTab.LoadoutName))
            {
                var pr = p;
                var names = p.Names.Count > 0 ? p.Names : new List<string> { p.Name };
                string label = string.Join(" / ", names.Take(3).Select(LoadoutTab.LoadoutName)) + (names.Count > 3 ? " +" + (names.Count - 3) : "");
                var b = Button(label, () => Change(() => { if (bay) { var r = _ed.LoadBayPreset(pr); _note = r.Message ?? ""; } else _ed.LoadBuoyPreset(pr); }));
                LoadoutView.Lean(b, 20); b.FontSize = 11; b.Margin = new Thickness(0, 0, 4, 2);
                WithTooltip(b, "The " + (bay ? "bay" : "sonobuoy") + " part of the stock loadout(s) " + string.Join(", ", names.Select(LoadoutTab.LoadoutName)));
                presets.Children.Add(b);
            }
            var clear = Button(bay ? "Empty" : "Clear", () => Change(() => { if (bay) _ed.LoadBayPreset(null); else _ed.LoadBuoyPreset(null); }));
            LoadoutView.Lean(clear, 20); clear.FontSize = 11; clear.Margin = new Thickness(0, 0, 4, 2);
            presets.Children.Add(clear);
            if (!bay)
            {
                var full = Button("Full", () => Change(() => { _ed.LoadBuoyPreset(null); _ed.FillBuoys(); }));
                LoadoutView.Lean(full, 20); full.FontSize = 11; full.Margin = new Thickness(0, 0, 4, 2);
                WithTooltip(full, "Every chute: the stock mix topped up to " + _sh.Buoys.Capacity);
                presets.Children.Add(full);
            }
            return presets;
        }

        FrameworkElement Chips(IEnumerable<string> cats)
        {
            var w = new WrapPanel { Margin = new Thickness(0, 2, 0, 3) };
            foreach (var c0 in new[] { "All" }.Concat(cats))
            {
                string c = c0;
                var b = Button(c, () => Change(() => _cat = c));
                LoadoutView.Lean(b, 20); b.FontSize = 11; b.Padding = new Thickness(6, 0, 6, 0); b.Margin = new Thickness(0, 0, 3, 3);
                b.BorderBrush = c == _cat ? LoadoutView.Red : LoadoutView.PopBorder; b.BorderThickness = new Thickness(1);
                b.Foreground = c == _cat ? LoadoutView.Light : LoadoutView.MutedBrush;
                w.Children.Add(b);
            }
            return w;
        }

        static FrameworkElement Pane(string title, FrameworkElement chips, FrameworkElement list, string note = "")
        {
            var g = new Grid();
            g.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            g.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            g.RowDefinitions.Add(new RowDefinition { Height = new GridLength(1, GridUnitType.Star) });
            var head = new Grid();
            var t = LoadoutView.Small(title, LoadoutView.Light); t.FontWeight = FontWeight.SemiBold; t.FontSize = 12;
            head.Children.Add(t);
            if (note.Length > 0) { var n = LoadoutView.Small(note, LoadoutView.MutedBrush); n.HorizontalAlignment = HorizontalAlignment.Right; n.VerticalAlignment = VerticalAlignment.Center; head.Children.Add(n); }
            g.Children.Add(head);
            if (chips != null) { Grid.SetRow(chips, 1); g.Children.Add(chips); }
            var scroll = Scroll(list); scroll.VerticalScrollBarVisibility = ScrollBarVisibility.Auto; scroll.HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled;
            scroll.Margin = new Thickness(0, 2, 0, 0);
            Grid.SetRow(scroll, 2); g.Children.Add(scroll);
            return g;
        }

        /// Right-click on a weapon row: the game's reference sheet of that store (as a right-click on a station or weapon of the loadout).
        void RefOnRightClick(UIElement e, string store)
        {
            if (e == null || string.IsNullOrEmpty(store)) return;
            e.MouseRightButtonUp += (_, a) => { a.Handled = true; _view.Reference(store, e); };
        }

        /// `blockers` not empty = the "+" would clear loaded positions: the row is crossed out, a double-click
        /// adds it, a single click only says why. A row that cannot be added stays hit-testable (dimmed), so its
        /// right-click still opens the reference sheet; its click only says why.
        Button AddRow(Brush color, string name, string note, string tip, bool enabled, Action add, List<string> blockers = null, string key = null, string store = null)
        {
            bool blocked = enabled && blockers != null && blockers.Count > 0;
            var row = new Grid { Width = 176 };
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(14) });
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            row.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(14) });
            row.Children.Add(new Border { Width = 9, Height = 9, Background = color, VerticalAlignment = VerticalAlignment.Center, HorizontalAlignment = HorizontalAlignment.Left });
            var n = LoadoutView.Small(name, enabled ? TextBrush : LoadoutView.DimBrush); n.FontSize = 12; n.TextTrimming = TextTrimming.CharacterEllipsis; n.VerticalAlignment = VerticalAlignment.Center;
            Grid.SetColumn(n, 1); row.Children.Add(n);
            var no = LoadoutView.Small(note, LoadoutView.MutedBrush); no.VerticalAlignment = VerticalAlignment.Center; no.Margin = new Thickness(4, 0, 4, 0);
            Grid.SetColumn(no, 2); row.Children.Add(no);
            var plus = LoadoutView.Small("+", enabled ? LoadoutView.Amber : LoadoutView.DimBrush); plus.VerticalAlignment = VerticalAlignment.Center; plus.HorizontalAlignment = HorizontalAlignment.Right;
            Grid.SetColumn(plus, 3); row.Children.Add(plus);
            var b = new Button { Content = blocked ? LoadoutView.CrossedOut(row, 176, 22) : row, Height = 24, MinHeight = 0, MinWidth = 0, Padding = new Thickness(4, 0, 4, 0), Margin = new Thickness(0, 0, 0, 1),
                                 HorizontalContentAlignment = HorizontalAlignment.Left, Opacity = enabled ? 1f : 0.7f };
            if (blocked) { b.BorderBrush = LoadoutView.CrossEdge; b.BorderThickness = new Thickness(1); }
            b.Click += (_, _) =>
            {
                if (!enabled) { _view.Guarded(() => _note = name + ": " + note + "."); return; }
                if (blocked) BlockedClick(b, key, blockers, add); else Change(add);
            };
            if (!string.IsNullOrEmpty(tip)) WithTooltip(b, tip + (string.IsNullOrEmpty(store) ? "" : " · right-click: reference sheet"));
            RefOnRightClick(b, store);
            return b;
        }

        FrameworkElement LoadedRow(Brush color, string name, bool verEnabled, Action nextVer, string verTip, int n, bool downOk, bool upOk, Action down, Action up, string kg, Action remove,
                                   Action<Button> upHook = null, List<string> upBlockers = null, string upKey = null, string store = null)
        {
            var g = new Grid { Height = 26, Background = Brushes.Transparent };
            foreach (var w in new[] { new GridLength(14), GridLength.Auto, GridLength.Auto, new GridLength(22), GridLength.Auto, new GridLength(1, GridUnitType.Star), GridLength.Auto })
                g.ColumnDefinitions.Add(new ColumnDefinition { Width = w });
            g.Children.Add(new Border { Width = 9, Height = 9, Background = color, VerticalAlignment = VerticalAlignment.Center, HorizontalAlignment = HorizontalAlignment.Left });
            var vt = LoadoutView.Small(name, LoadoutView.Light); vt.FontSize = 11; vt.TextTrimming = TextTrimming.CharacterEllipsis; vt.Width = 100;
            // the version button stays enabled (hit-testable for the right-click); with one version its click does nothing
            var ver = new Button { Content = vt, Width = 112, Height = 22, MinHeight = 0, MinWidth = 0, Padding = new Thickness(5, 0, 5, 0), HorizontalContentAlignment = HorizontalAlignment.Left, VerticalAlignment = VerticalAlignment.Center,
                                   Opacity = verEnabled ? 1f : 0.85f };
            if (nextVer != null && verEnabled) ver.Click += (_, _) => Change(nextVer);
            if (!string.IsNullOrEmpty(verTip)) WithTooltip(ver, verTip + (string.IsNullOrEmpty(store) ? "" : " · right-click: reference sheet"));
            Grid.SetColumn(ver, 1); g.Children.Add(ver);
            RefOnRightClick(ver, store);
            // a "+" that would clear loaded positions is crossed out (a double-click adds it anyway)
            bool upBlocked = upOk && upBlockers != null && upBlockers.Count > 0;
            Button more = null;
            var less = Button("−", () => Change(down));
            more = Button("+", () => { if (upBlocked) BlockedClick(more, upKey, upBlockers, up); else Change(up); });
            foreach (var b in new[] { less, more }) { b.Width = 20; b.MinWidth = 0; b.Height = 22; b.MinHeight = 0; b.Padding = new Thickness(0); b.Margin = new Thickness(4, 0, 0, 0); b.VerticalAlignment = VerticalAlignment.Center; }
            less.IsEnabled = downOk; more.IsEnabled = upOk; more.Margin = new Thickness(0);
            if (upBlocked)
            {
                var plus = new TextBlock { Text = "+", FontSize = 12, Foreground = LoadoutView.Light, HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center };
                more.Content = LoadoutView.CrossedOut(plus, 18, 20); more.BorderBrush = LoadoutView.CrossEdge; more.BorderThickness = new Thickness(1);
                WithTooltip(more, _view.BlockedText(upBlockers));
            }
            if (upOk) upHook?.Invoke(more);
            Grid.SetColumn(less, 2); g.Children.Add(less);
            var nt = LoadoutView.Small(n.ToString(CultureInfo.InvariantCulture), LoadoutView.Light); nt.TextAlignment = TextAlignment.Center; nt.VerticalAlignment = VerticalAlignment.Center; nt.HorizontalAlignment = HorizontalAlignment.Center;
            Grid.SetColumn(nt, 3); g.Children.Add(nt);
            Grid.SetColumn(more, 4); g.Children.Add(more);
            var k = LoadoutView.Small(kg, LoadoutView.MutedBrush); k.HorizontalAlignment = HorizontalAlignment.Right; k.VerticalAlignment = VerticalAlignment.Center;
            Grid.SetColumn(k, 5); g.Children.Add(k);
            RefOnRightClick(k, store);
            var x = Button("×", () => Change(remove)); x.Width = 20; x.MinWidth = 0; x.Height = 22; x.MinHeight = 0; x.Padding = new Thickness(0); x.Margin = new Thickness(4, 0, 0, 0); x.VerticalAlignment = VerticalAlignment.Center;
            WithTooltip(x, "Remove");
            Grid.SetColumn(x, 6); g.Children.Add(x);
            return g;
        }

        // ------------------------------------------------------------------ bomb bay

        string Category(string family) => _sh.FindSheetFamily(family)?.Category ?? "Other";

        /// The name of a store as ALM shows it everywhere (LoadoutTab.ShownName: ALM's own name, the game's, the sheet's label).
        string StoreLabel(string store) => LoadoutTab.ShownName(_sh, store);

        /// The designation + nickname of the family: ALM's / the game's name, else the sheet's label of its version
        /// (not the station family's name: an upper-case id on sheets of stores without names).
        string FamilyName(string family, StationFamily f)
        {
            string dv = Picking.DefaultVersion(_sh, f, _ed.RuleYear);
            var g = CloseUp.Named(LoadoutTab.GameNameOf(dv), _sh, f, dv);
            if (!g.Found) return g.Name;
            return (CloseUp.Designation(g.Name) + " " + g.Nickname).Trim();
        }

        /// The slot diagram, seen from above: one row per fore-aft line of positions; each position a block of its slots (Editor.SlotsOf:
        /// a store that fills several slots spans them), positions with many slots as a filled bar. Free positions every store would
        /// clash at are hatched; the hover preview of a "+" crosshatches the positions it would empty.
        FrameworkElement BayDiagram()
        {
            var panel = new StackPanel();
            var cap = LoadoutView.Small("Slots · seen from above", LoadoutView.MutedBrush); cap.Margin = new Thickness(0, 0, 0, 4);
            panel.Children.Add(cap);
            foreach (var row in _sh.Layout.Bay.GroupBy(p => p.MapRow).OrderBy(g => g.Key))
            {
                var line = new WrapPanel();
                foreach (var p in row.OrderBy(p => p.MapCol)) line.Children.Add(PositionBlock(p));
                panel.Children.Add(line);
            }
            var scroll = Scroll(panel); scroll.VerticalScrollBarVisibility = ScrollBarVisibility.Auto; scroll.HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled;
            return scroll;
        }

        FrameworkElement PositionBlock(BayPosition p)
        {
            var st = _sh.Find(p.Station); var r = _ed.Resolved(st);
            int cap = p.MaxUnits, used = _ed.BaySlotsAt(p);
            var blockedBy = r.Carries ? new List<string>() : _ed.BayBlockedBy(p);
            Brush fill = r.Carries && r.Fam != null ? ColorOf(r.Fam.Family) : LoadoutView.Red;
            FrameworkElement cells;
            float cw = cap <= 2 ? 14 : cap <= 4 ? 11 : 8, width;
            if (cap <= 8)
            {
                var sp = new StackPanel { Orientation = Orientation.Horizontal };
                int per = r.Carries && r.Fam != null ? Editor.SlotsPerStore(p, r.Fam.Family) : cap;
                int stores = r.Carries ? Math.Max(1, r.Count) : 0, slot = 0;
                for (int s = 0; s < stores && slot < cap; s++)
                {
                    int span = Math.Min(per, cap - slot);
                    sp.Children.Add(new Border { Width = span * cw - 1, Height = 14, Margin = new Thickness(0, 0, 1, 0), Background = fill, BorderBrush = fill, BorderThickness = new Thickness(1) });
                    slot += span;
                }
                for (; slot < cap; slot++)
                    sp.Children.Add(new Border { Width = cw - 1, Height = 14, Margin = new Thickness(0, 0, 1, 0), Background = blockedBy.Count > 0 ? LoadoutView.Hatch : Brushes.Transparent,
                                                 BorderBrush = blockedBy.Count > 0 ? LoadoutView.DashGray : LoadoutView.PopBorder, BorderThickness = new Thickness(1) });
                cells = sp; width = cap * cw;
            }
            else
            {
                // many slots (racks / dispensers): a bar filled to the slots used, "n/max" on it
                var bar = new Grid { Width = 50, Height = 14 };
                bar.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(Math.Max(0.001f, used), GridUnitType.Star) });
                bar.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(Math.Max(0.001f, cap - used), GridUnitType.Star) });
                var frame = new Border { Background = blockedBy.Count > 0 ? LoadoutView.Hatch : Brushes.Transparent, BorderBrush = LoadoutView.PopBorder, BorderThickness = new Thickness(1) };
                Grid.SetColumnSpan(frame, 2); bar.Children.Add(frame);
                if (used > 0) bar.Children.Add(new Border { Background = fill });
                var t = new TextBlock { Text = used + "/" + cap, FontSize = 10, Foreground = LoadoutView.Light, HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center };
                Grid.SetColumnSpan(t, 2); bar.Children.Add(t);
                cells = bar; width = 50;
            }
            var box = new Grid { Margin = new Thickness(0, 0, 4, 2), Background = Brushes.Transparent };
            box.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            box.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            var holder = new Grid { HorizontalAlignment = HorizontalAlignment.Left };
            holder.Children.Add(cells);
            var doom = LoadoutView.DoomOverlay(width, 14);
            holder.Children.Add(doom);
            _cellDoom[p.Station] = doom;
            box.Children.Add(holder);
            var label = LoadoutView.Small(p.Short, LoadoutView.MutedBrush); label.FontSize = 10; label.HorizontalAlignment = HorizontalAlignment.Left;
            Grid.SetRow(label, 1); box.Children.Add(label);
            var takes = p.Accepts.Where(a => st.FindFamily(a.Family) is StationFamily sf && !_ed.HidesFamily(st, sf))
                .Select(a => FamilyName(a.Family, st.FindFamily(a.Family)) + " ×" + string.Join("/", a.Counts)
                             + (Editor.SlotsPerStore(p, a.Family) > 1 ? " (" + Editor.SlotsPerStore(p, a.Family) + " slots each)" : "")).ToList();
            var col = p.Column.Length > 0 ? _sh.Layout.FindColumn(p.Column) : null;
            string stack = col == null ? "" : " · stacked with " + string.Join(", ", col.Stations.Where(s => s != p.Station).Select(s => _sh.Layout.FindBay(s)?.Short ?? s)) + " (one store type per column, levels load together)";
            string blocked = blockedBy.Count == 0 ? "" : " · blocked by " + string.Join(", ", blockedBy.Select(id => _sh.Find(id)?.Short ?? id)) + " (the stores would pass through each other)";
            WithTooltip(box, p.Short + ": " + (r.Carries ? StoreLabel(r.Version) + (r.Count > 1 ? " ×" + r.Count : "") + " · " + used + " of " + cap + " slots" : "free, " + cap + " slot" + (cap == 1 ? "" : "s"))
                             + " · takes " + string.Join(", ", takes) + stack + blocked + (r.Carries ? " · right-click: reference sheet" : ""));
            if (r.Carries) RefOnRightClick(box, r.Version);
            return box;
        }

        FrameworkElement BayAdd()
        {
            var fams = _ed.BayFamilies();   // other nations' stores are not listed (Editor.HidesFamily) unless ShowOtherNationWeapons
            var cats = fams.Select(f => Category(f.Family)).Distinct().ToList();
            if (_cat != "All" && !cats.Contains(_cat)) _cat = "All";
            var list = new StackPanel();
            var lines = _ed.BayLines();
            foreach (var (family, f, st) in fams)
            {
                if (_cat != "All" && Category(family) != _cat) continue;
                string dv = _ed.DefaultVersion(st, f);      // not a mod's copy of a base-game store offered here (HideModDuplicates)
                string why = Picking.VersionReason(_sh, f, dv, _ed.RuleYear) ?? (_ed.EnforceNations ? Picking.NationReason(st, f, _ed.Nation) ?? Picking.VersionNationReason(f, dv, _ed.Nation, _ed.RuleYear) : null);
                int idx = lines.FindIndex(l => l.Family == family);
                var trial = lines.Select(l => l.Clone()).ToList();
                if (idx < 0) { trial.Add(new BayLine { Family = family, Version = dv, Count = 0 }); idx = trial.Count - 1; }
                int more = why != null ? 0 : _ed.BayFitsMore(trial, idx);
                bool have = lines.Exists(l => l.Family == family);
                // no clash-free room, but a free position takes it when the stores it passes through are cleared
                var dry = why == null && more == 0 && _ed.BayHasClashes ? _ed.BayAddDry(family, dv) : (Ok: false, Clears: new List<string>());
                bool clears = dry.Ok;
                // then the row is crossed out - the positions it would clear block it (a double-click adds it anyway)
                var by = dry.Ok ? dry.Clears : new List<string>();
                string note = why != null ? why : more > 0 ? (have ? "+" + more + " fit" : "up to " + more) : clears ? (by.Count > 0 ? "blocked" : "clears") : "no room";
                var positions = _sh.Layout.Bay.Where(p => p.Find(family) != null).ToList();
                int slots = positions.Select(p => Editor.SlotsPerStore(p, family)).DefaultIfEmpty(1).Max();
                string tip = Category(family) + " · fits only the positions that take it: " + string.Join(", ", positions.Select(p => p.Short))
                    + (slots > 1 ? " · one fills " + slots + " slots" : "")
                    + (by.Count > 0 ? " · " + _view.BlockedText(by) + " (hover: the positions it would clear)"
                       : clears ? " · adding one clears the stores it would pass through (hover: which)" : "");
                string fam = family, ver = dv, label = FamilyName(family, f);
                var row = AddRow(ColorOf(family), label, note, tip, why == null && (more > 0 || clears), () => Add(fam, ver), by, "bayadd|" + fam + "|" + ver, dv);
                Preview(row, fam, ver, label, by.Count > 0);
                list.Children.Add(row);
            }
            if (list.Children.Count == 0) list.Children.Add(LoadoutView.Small("Nothing of this kind.", LoadoutView.MutedBrush));
            return Pane("Add", Chips(cats), list);
        }

        FrameworkElement BayLoaded()
        {
            var lines = _ed.BayLines();
            var panel = new StackPanel();
            for (int i = 0; i < lines.Count; i++)
            {
                int at = i; var l = lines[i];
                var st = _sh.Layout.Bay.Select(p => _sh.Find(p.Station)).FirstOrDefault(s => s?.FindFamily(l.Family) != null);
                var f = st?.FindFamily(l.Family);
                var vers = f == null ? new List<string>() : f.Versions.Where(v => Picking.VersionReason(_sh, f, v, _ed.RuleYear) == null
                    && (string.Equals(v, l.Version, StringComparison.OrdinalIgnoreCase)
                        || !_ed.HidesVersion(st, v) && !(_ed.EnforceNations && Picking.VersionNationReason(f, v, _ed.Nation, _ed.RuleYear) != null))).ToList();   // no hidden mod copy, none another nation's
                double kg = _sh.Layout.Bay.Select(p => _ed.Resolved(_sh.Find(p.Station))).Where(r => r.Carries && r.Fam?.Family == l.Family && string.Equals(r.Version, l.Version, StringComparison.OrdinalIgnoreCase)).Sum(r => r.MassKg + r.FuelKg);
                int up = _ed.BayNextTotal(lines, at, +1);
                string fam = l.Family, ver = l.Version, label = StoreLabel(l.Version);
                var upDry = up > 0 || !_ed.BayHasClashes ? (Ok: up > 0, Clears: new List<string>()) : _ed.BayAddDry(fam, ver);
                bool upOk = up > 0 || upDry.Ok;                                                  // + may clear what it passes through
                var upBy = up > 0 || !upDry.Ok ? new List<string>() : upDry.Clears;              // then it is crossed out
                panel.Children.Add(LoadedRow(ColorOf(l.Family), label, vers.Count > 1, () => NextVersion(lines, at, vers),
                    vers.Count > 1 ? "Click for the next version: " + string.Join(", ", vers.Select(StoreLabel)) : "No other version in this year",
                    l.Count, true, upOk,
                    () => { var t = Copy(lines); t[at].Count = _ed.BayNextTotal(lines, at, -1); Apply(t); },
                    () => { if (upOk) Add(fam, ver); },
                    Rules.Kg(kg), () => { var t = Copy(lines); t[at].Count = 0; Apply(t); }, b => Preview(b, fam, ver, label, upBy.Count > 0), upBy, "bayadd|" + fam + "|" + ver, ver));
            }
            if (lines.Count == 0) panel.Children.Add(LoadoutView.Small("Nothing loaded: pick a store from the Add list.", LoadoutView.MutedBrush));
            return Pane(_sh.Layout.BayLabel == "Bomb rack" ? "On the rack" : "In the bay", null, panel, _ed.BaySlotsUsed + " of " + _ed.BayCapacity + " slots");
        }

        static List<BayLine> Copy(List<BayLine> l) => l.Select(x => x.Clone()).ToList();

        /// One more unit of a family / version (Editor.BayAdd: where it fits, else clearing the stores it would pass through).
        void Add(string family, string version)
        {
            var res = _ed.BayAdd(family, version);
            _note = !res.Ok ? res.Message : res.Cleared.Count > 0 ? res.Message : "";
        }

        /// The hover preview of a "+" (as on the wing stations): a dry run of the click on a copy of the editor
        /// (Editor.SideClears), so it cannot disagree with the click; the positions it would empty get the red crosshatch, the footer names
        /// them, the row's Bay square is hatched too. Only on sheets with bay relations (elsewhere a "+" never clears anything).
        void Preview(FrameworkElement b, string family, string version, string what, bool blocked = false)
        {
            if (_ed == null || !_ed.BayHasClashes) return;
            b.MouseEnter += (_, _) => ShowPreview(b, family, version, what);
            b.MouseLeave += (_, _) => EndPreview(b);
            if (!blocked) b.PreviewMouseLeftButtonDown += (_, _) => EndPreview(b);   // a crossed-out "+" keeps it until it adds
        }

        /// A click on a crossed-out "+": the second click of a double-click adds the store,
        /// clearing the positions it passes through (Editor.BayAdd); a single click changes nothing and the footer says why.
        void BlockedClick(object owner, string key, List<string> blockers, Action add)
        {
            if (!LoadoutView.Clicks.Picks(key, true, LoadoutView.Now()))
            {
                string msg = _view.BlockedText(blockers) + ".";
                _footText = msg; _footBrush = LoadoutView.WarnBrush;
                if (_foot != null) { _foot.Text = msg; _foot.Foreground = LoadoutView.WarnBrush; }
                return;
            }
            EndPreview(owner);
            Change(add);
        }

        void ShowPreview(object owner, string family, string version, string what)
        {
            if (_ed == null || ReferenceEquals(_pvOwner, owner)) return;
            List<string> ids;
            try { ids = _ed.SideClears(e => e.BayAdd(family, version)); }
            catch (Exception ex) { Alm.Entry.Error("Bay clear preview", ex); ids = new List<string>(); }
            _pvOwner = owner;
            foreach (var kv in _cellDoom) kv.Value.Visibility = ids.Contains(kv.Key) ? Visibility.Visible : Visibility.Collapsed;
            if (_foot != null && ids.Count > 0)
            {
                string by = _view.BlockedText(ids);   // "blocked by B3 (LS-6 250), B10 (LS-6 250) — double-click to replace"
                _foot.Text = "+1 " + what + " — " + char.ToLowerInvariant(by[0]) + by.Substring(1);
                _foot.Foreground = LoadoutView.WarnBrush;
            }
            _view.ShowOutsidePreview(this, ids);
        }

        void EndPreview(object owner)
        {
            if (owner == null || !ReferenceEquals(_pvOwner, owner)) return;
            _pvOwner = null;
            foreach (var kv in _cellDoom) kv.Value.Visibility = Visibility.Collapsed;
            if (_foot != null) { _foot.Text = _footText; if (_footBrush != null) _foot.Foreground = _footBrush; }
            try { _view.EndOutsidePreview(this); } catch { }
        }

        void Apply(List<BayLine> lines)
        {
            var res = _ed.SetBayLines(lines);
            if (!res.Ok) _note = res.Message;
        }

        void NextVersion(List<BayLine> lines, int at, List<string> vers)
        {
            int i = vers.FindIndex(v => string.Equals(v, lines[at].Version, StringComparison.OrdinalIgnoreCase));
            for (int k = 1; k <= vers.Count; k++)
            {
                var t = Copy(lines);
                t[at].Version = vers[(Math.Max(0, i) + k) % vers.Count];
                if (string.Equals(t[at].Version, lines[at].Version, StringComparison.OrdinalIgnoreCase)) continue;
                // the same family in that version already loaded: one line
                int same = t.FindIndex(x => x != t[at] && x.Family == t[at].Family && string.Equals(x.Version, t[at].Version, StringComparison.OrdinalIgnoreCase));
                if (same >= 0) { t[same].Count += t[at].Count; t.RemoveAt(at); }
                if (_ed.SetBayLines(t).Ok) return;
            }
            _note = "No other version fits these positions.";
        }

        // ------------------------------------------------------------------ sonobuoys

        static string RoleName(string role) => role == "active" ? "Active" : role == "VLAD" ? "VLAD" : role == "passive" || role.Length == 0 ? "Passive" : char.ToUpperInvariant(role[0]) + role.Substring(1);

        /// The chutes: one cell per chute, colored per buoy type in load order (a filled bar when there are too many to draw).
        FrameworkElement BuoyDiagram()
        {
            var panel = new StackPanel();
            int cap = Math.Max(0, _sh.Buoys.Capacity);
            var cap0 = LoadoutView.Small("Chutes · " + _ed.BuoysUsed + " of " + cap, LoadoutView.MutedBrush); cap0.Margin = new Thickness(0, 0, 0, 4);
            panel.Children.Add(cap0);
            var merged = BuoyPool.Merge(_ed.Buoys);
            if (cap <= 160)
            {
                var wrap = new WrapPanel { Width = LeftCol - 8, HorizontalAlignment = HorizontalAlignment.Left };
                int drawn = 0;
                foreach (var b in merged)
                {
                    var brush = ColorOf("buoy:" + b.Store);
                    string tip = StoreLabel(b.Store) + " ×" + b.Count + " · right-click: reference sheet";
                    for (int i = 0; i < b.Count && drawn < cap; i++, drawn++)
                    {
                        var cell = new Border { Width = 8, Height = 10, Margin = new Thickness(0, 0, 1, 1), Background = brush };
                        WithTooltip(cell, tip); RefOnRightClick(cell, b.Store);
                        wrap.Children.Add(cell);
                    }
                }
                for (; drawn < cap; drawn++) wrap.Children.Add(new Border { Width = 8, Height = 10, Margin = new Thickness(0, 0, 1, 1), BorderBrush = LoadoutView.PopBorder, BorderThickness = new Thickness(1) });
                panel.Children.Add(wrap);
            }
            else
            {
                var bar = new Grid { Height = 12, Background = LoadoutView.BoxSel };
                foreach (var b in merged) bar.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(b.Count, GridUnitType.Star) });
                if (cap - _ed.BuoysUsed > 0) bar.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(cap - _ed.BuoysUsed, GridUnitType.Star) });
                for (int i = 0; i < merged.Count; i++) { var seg = new Border { Background = ColorOf("buoy:" + merged[i].Store) }; Grid.SetColumn(seg, i); bar.Children.Add(seg); }
                panel.Children.Add(bar);
            }
            var scroll = Scroll(panel); scroll.VerticalScrollBarVisibility = ScrollBarVisibility.Auto; scroll.HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled;
            return scroll;
        }

        FrameworkElement BuoyAdd()
        {
            var types = _sh.Buoys.Types.Where(t => !t.Withdrawn).ToList();   // 2.0.4: not on the airframe's researched buoy list
            var cats = types.Select(t => RoleName(t.Role)).Distinct().OrderBy(c => c == "Passive" ? 0 : c == "Active" ? 1 : 2).ToList();
            if (_cat != "All" && !cats.Contains(_cat)) _cat = "All";
            var list = new StackPanel();
            int used = _ed.BuoysUsed, cap = _sh.Buoys.Capacity;
            int typesNow = BuoyPool.Merge(_ed.Buoys).Count;
            foreach (var t in types)
            {
                if (_cat != "All" && RoleName(t.Role) != _cat) continue;
                var bt = t;
                string why = _ed.BuoyReason(t);   // year only: the sheets give buoy types no nation (nothing to hide here)
                bool have = _ed.Buoys.Exists(b => string.Equals(b.Store, t.Store, StringComparison.OrdinalIgnoreCase) && b.Count > 0);
                bool full = used >= cap, noType = !have && typesNow >= Math.Max(1, _ed.MaxBuoyTypes);
                string note = why ?? (full ? "no room" : noType ? "types full" : t.UnitMassKg.ToString("0.#", CultureInfo.InvariantCulture) + " kg");
                string tip = RoleName(t.Role) + " sonobuoy · adds 4 (pool " + cap + ", any mix" + (noType ? "; the aircraft carries at most " + _ed.MaxBuoyTypes + " types at once" : "") + ")";
                list.Children.Add(AddRow(ColorOf("buoy:" + t.Store), StoreLabel(t.Store) + " · " + RoleName(t.Role).ToLowerInvariant(), note, tip, why == null && !full && !noType, () =>
                {
                    int n = _ed.StepBuoys(bt.Store, 4);
                    if (n < 0) _note = "At most " + _ed.MaxBuoyTypes + " buoy types at once.";
                }, store: t.Store));
            }
            if (list.Children.Count == 0) list.Children.Add(LoadoutView.Small("Nothing of this kind.", LoadoutView.MutedBrush));
            return Pane("Add", Chips(cats), list);
        }

        FrameworkElement BuoyLoaded()
        {
            var panel = new StackPanel();
            int used = _ed.BuoysUsed;
            var merged = BuoyPool.Merge(_ed.Buoys);
            foreach (var b in merged)
            {
                var t = _sh.Buoys.FindType(b.Store); string store = b.Store;
                panel.Children.Add(LoadedRow(ColorOf("buoy:" + b.Store), StoreLabel(b.Store) + " " + RoleName(t?.Role ?? "").ToLowerInvariant(), false, null, "Sonobuoy",
                    b.Count, true, used < _sh.Buoys.Capacity,
                    () => _ed.StepBuoys(store, -4), () => _ed.StepBuoys(store, 4),
                    Rules.Kg((t?.UnitMassKg ?? 0) * b.Count), () => _ed.StepBuoys(store, -100000), store: store));
            }
            if (merged.Count == 0) panel.Children.Add(LoadoutView.Small("Nothing loaded: pick a sonobuoy from the Add list.", LoadoutView.MutedBrush));
            return Pane("In the chutes", null, panel, used + " of " + _sh.Buoys.Capacity + " · steps of 4");
        }
    }
}
