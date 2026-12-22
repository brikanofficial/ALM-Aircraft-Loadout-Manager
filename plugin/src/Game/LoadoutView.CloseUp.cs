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
        // ------------------------------------------------------------------ the close-up

        void DrawCloseUp()
        {
            string key = (_saving ? "S|" : "E|") + _sel + "|" + _cat + "|" + _ed.Year + "|" + _ed.Unrestricted + _ed.EnforceNations + "|" + _ed.Nation + "|" + string.Join(";", _ed.Picks.Select(kv => kv.Value)) + "|" + _ed.Mirror;   // the cross-outs follow the loadout and Mirror
            if (_sel == StoresSel) key = (_saving ? "S|" : "E|") + "ST|" + _stores.Key();   // the internal stores editor
            if (key == _editKey) return;
            _editKey = key;
            DropDooms(false);
            _saveHost.Content = _saving ? SaveLine() : null;
            if (_sel == StoresSel) { _edit.Content = _stores.Build(); return; }
            if (_sel.StartsWith("pod:", StringComparison.Ordinal))
            {
                var pod = _sheet.Layout.FindPod(_sel.Substring(4));
                _edit.Content = pod == null ? IdleLine() : Panel(PodLeft(pod), pod.Short + " · rocket pod", false, null, PodLine(pod), "");
                return;
            }
            var st = _sel.Length > 0 ? _sheet.Find(_sel) : null;
            if (st == null) { _edit.Content = IdleLine(); return; }
            // Keel's activity journal - a station's close-up built (opened, or rebuilt after a pick)
            using (Activity.Begin(AlmActivityKind.UiInput, "close-up: " + (_sheet.Aircraft ?? "?") + " " + st.Short + " (" + st.Id + ")"))
                _edit.Content = CloseUpOf(st);
        }

        FrameworkElement IdleLine()
        {
            var t = Small("Click a station to open its close-up.", MutedBrush);
            t.VerticalAlignment = VerticalAlignment.Center; t.HorizontalAlignment = HorizontalAlignment.Center;
            return t;
        }

        FrameworkElement SaveLine()
        {
            var g = new Grid { Height = 26, Margin = new Thickness(0, 0, 0, 4) };
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            var l = Small("Save as", MutedBrush); l.VerticalAlignment = VerticalAlignment.Center; l.Margin = new Thickness(0, 0, 6, 0);
            if (_saveName.Parent is Panel p) p.Children.Remove(_saveName);
            _saveName.Height = 22; _saveName.MinHeight = 0; _saveName.VerticalAlignment = VerticalAlignment.Center; _saveName.FontSize = 12;
            WithTooltip(_saveName, "Name for the saved loadout. Left empty, the next free \"Custom n\" is used; an existing name is replaced.");
            var ok = Button("Save", () => Guarded(SavePreset)); Lean(ok, 22); ok.Margin = new Thickness(6, 0, 0, 0);
            var cancel = Button("Cancel", () => Guarded(() => { _saving = false; _editKey = ""; LoadoutTab.TypingOff(_saveName); })); Lean(cancel, 22); cancel.Margin = new Thickness(4, 0, 0, 0);
            g.Children.Add(l);
            Grid.SetColumn(_saveName, 1); g.Children.Add(_saveName);
            Grid.SetColumn(ok, 2); g.Children.Add(ok);
            Grid.SetColumn(cancel, 3); g.Children.Add(cancel);
            return g;
        }

        /// Frame of the close-up: left column (LeftCol = 143 px) and the right side (header with Back / title / Empty / x, a scrolling body,
        /// the "Loaded:" line).
        FrameworkElement Panel(FrameworkElement left, string title, bool back, Action clear, FrameworkElement body, string loaded)
        {
            var frame = new Border { Background = LineBg, BorderBrush = PopBorder, BorderThickness = new Thickness(1), MinHeight = 150 };
            var g = new Grid();
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(LeftCol) });
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            var lb = new Border { BorderBrush = new SolidColorBrush(Color.FromRgb(59, 62, 67)), BorderThickness = new Thickness(0, 0, 1, 0), Padding = new Thickness(6), Child = left };
            g.Children.Add(lb);
            var right = new Grid { Margin = new Thickness(8, 6, 8, 4) };
            right.RowDefinitions.Add(new RowDefinition { Height = new GridLength(22) });
            right.RowDefinitions.Add(new RowDefinition { Height = new GridLength(1, GridUnitType.Star) });
            right.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            var head = new Grid();
            head.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            head.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            head.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            head.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            if (back)
            {
                var b = Button("‹ Back", () => Guarded(() => _cat = "")); Lean(b, 20); b.FontSize = 11; b.Foreground = Amber; b.Margin = new Thickness(0, 0, 6, 0);
                WithTooltip(b, "Back to weapon types, nothing changed");
                head.Children.Add(b);
            }
            var tt = Small(title, Light); tt.FontWeight = FontWeight.SemiBold; tt.FontSize = 12; tt.VerticalAlignment = VerticalAlignment.Center; tt.TextTrimming = TextTrimming.CharacterEllipsis;
            Grid.SetColumn(tt, 1); head.Children.Add(tt);
            if (clear != null)
            {
                var e = Button("Empty", () => Guarded(clear)); Lean(e, 20); e.FontSize = 11; e.Margin = new Thickness(6, 0, 0, 0);
                WithTooltip(e, "Remove the store from this station");
                Grid.SetColumn(e, 2); head.Children.Add(e);
            }
            var x = Button("×", () => Guarded(() => { _sel = ""; _cat = ""; })); Lean(x, 20); x.Width = 20; x.MinWidth = 0; x.Padding = new Thickness(0); x.Margin = new Thickness(4, 0, 0, 0);
            WithTooltip(x, "Close the close-up");
            Grid.SetColumn(x, 3); head.Children.Add(x);
            right.Children.Add(head);
            var scroll = new ScrollViewer { Content = body, VerticalScrollBarVisibility = ScrollBarVisibility.Auto, HorizontalScrollBarVisibility = ScrollBarVisibility.Disabled, Margin = new Thickness(0, 2, 0, 2) };
            Grid.SetRow(scroll, 1); right.Children.Add(scroll);
            var ll = Small(loaded, MutedBrush); ll.TextTrimming = TextTrimming.CharacterEllipsis; ll.Height = 14;
            Grid.SetRow(ll, 2); right.Children.Add(ll);
            Grid.SetColumn(right, 1); g.Children.Add(right);
            frame.Child = g;
            return frame;
        }

        /// The station's group: its main square's station and that main's side slots.
        (Station Main, List<Station> Sides) GroupOf(Station st)
        {
            var item = _sheet.Layout.Row.FirstOrDefault(r => r.Kind == "station" && (r.Station == st.Id || r.Slots.Contains(st.Id)));
            var main = item == null ? st : _sheet.Find(item.Station) ?? st;
            var sides = item == null ? new List<Station>() : item.Slots.Select(_sheet.Find).Where(s => s != null).ToList();
            return (main, sides);
        }

        FrameworkElement CloseUpOf(Station st)
        {
            // a merged square (F-14 "L2/3") - the close-up of its first station offers the stores of all of them
            var merged = MergedItem(st.Id);
            if (merged != null) st = _sheet.Find(merged.Station) ?? st;
            var members = MembersOf(st);
            var (main, sides) = GroupOf(st);
            // caption on top; the main box with its side slots SIDE BY SIDE under it (never wrapping) in a Viewbox that only
            // shrinks: two side slots fit at full size, more (Tornado IDS 5, MH-60R 4) and low windows (540 x 340) scale down, nothing clips
            var left = new Grid { HorizontalAlignment = HorizontalAlignment.Stretch };
            left.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            left.RowDefinitions.Add(new RowDefinition { Height = new GridLength(1, GridUnitType.Star) });
            var cap = Small("Close-up · " + (MergedItem(main.Id)?.Short ?? main.Short) + (sides.Count > 0 ? " group" : ""), MutedBrush); cap.Margin = new Thickness(0, 0, 0, 4);
            cap.TextTrimming = TextTrimming.CharacterEllipsis;
            left.Children.Add(cap);
            var boxes = new StackPanel();
            var mb = ClusterBox(main); mb.HorizontalAlignment = HorizontalAlignment.Center;
            boxes.Children.Add(mb);
            if (sides.Count > 0)
            {
                var row = new StackPanel { Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Center, Margin = new Thickness(0, 4, 0, 0) };
                for (int i = 0; i < sides.Count; i++) { var b = ClusterBox(sides[i]); b.Margin = new Thickness(i == 0 ? 0 : SideGap, 0, 0, 0); row.Children.Add(b); }
                boxes.Children.Add(row);
            }
            var fit = new Viewbox { Stretch = Stretch.Uniform, StretchDirection = StretchDirection.DownOnly, HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Top, Child = boxes };
            Grid.SetRow(fit, 1); left.Children.Add(fit);

            var shown = merged != null ? Shown(st) : st;
            var r = _ed.Resolved(shown);
            // one entry per store over the square's stations and families (CloseUp.Merge); other nations' stores not listed
            var items = CloseUp.ItemsFor(_ed, members, LoadoutTab.GameNameOf);
            var types = CloseUp.Types(items);
            bool single = CloseUp.SkipTypes(types);
            string cat = single ? types[0].Type : _cat;
            if (cat.Length > 0 && !types.Exists(t => string.Equals(t.Type, cat, StringComparison.OrdinalIgnoreCase))) cat = "";
            var body = new StackPanel();
            // the count stepper of a bomb family on a rack: "- N +" with the carriage (pylon / adapter / TER / MER)
            var stepper = CloseUp.Stepper(_ed, shown);
            if (stepper != null) body.Children.Add(StepperRow(shown, stepper, r));
            if (items.Count == 0)
            {
                // a sheet without families (old revision): the stock options as one list
                var w = new WrapPanel();
                foreach (var op in st.Options.Where(o => !o.IsEmpty && (!_ed.HidesOption(o) || _ed.Pick(st) == o.Id)))   // other nations' not listed
                {
                    var o = op; var v = Rules.Resolve(o, _ed.Year); string why = _ed.Unavailable(st, o);
                    string nm = StoreLabel(v?.Store ?? o.StorePart) + (o.Count > 1 ? " ×" + o.Count : "");
                    string sid = st.Id;
                    Func<Editor, PickResult> act = e => e.Pick(sid, o.Id);
                    w.Children.Add(Tile(156, 22, TileContent(null, nm, "", false), _ed.Pick(st) == o.Id, why == null, () => Report(act(_ed)),
                                        v?.Store, nm + (why != null ? " — " + why : ""), nm, act, why == null ? BlockersOf(act) : NoBlockers, "opt|" + sid + "|" + o.Id));
                }
                body.Children.Add(w);
            }
            else if (cat.Length == 0)
            {
                // page 1: weapon types, one row per group (60 px label), type buttons 104 x 25 that wrap
                for (int g = 0; g < CloseUp.GroupNames.Length; g++)
                {
                    var here = types.Where(t => t.Group == g).ToList();
                    if (here.Count == 0) continue;
                    var wrap = new WrapPanel();
                    foreach (var t in here)
                    {
                        var ty = t;
                        string list = string.Join(", ", t.Families);
                        string tag = t.Type + ": " + list + (t.Available ? "" : " — from " + t.FirstYear);
                        string status = t.Type + ": " + list + (t.Available ? "" : " — none available before " + t.FirstYear);
                        // a type whose every store is blocked is crossed out too (the click still opens it)
                        var tb = t.Available ? TypeBlockers(items, t.Type) : null;
                        if (tb != null)
                        {
                            string every = " — every store is blocked by " + string.Join(", ", _ed.BlockerNames(tb, ShortName));
                            tag += every; status += every;
                        }
                        wrap.Children.Add(Tile(104, 25, TileContent(IconOf(t.Rep), t.Type, "", true), t.Loaded, t.Available, () => _cat = ty.Type,
                                               t.Rep?.Store, tag, status, crossed: tb != null));
                    }
                    body.Children.Add(GroupRow(Label60(CloseUp.GroupNames[g]), wrap));
                }
            }
            else
            {
                // page 2: the stores of the type, one row per family: the family LABEL (not a button - versions differ in size)
                // and a button for every version, also when the family has only one
                foreach (var row in CloseUp.StorePage(items, cat))
                {
                    var wrap = new WrapPanel();
                    foreach (var b in row.Buttons)
                    {
                        var vi = b.Item;
                        double w = VersionButtonWidth(b.Text);
                        double kg = Picking.UnitMass(_sheet, vi.St, vi.Fam, vi.Store) * Math.Max(1, vi.Count);
                        string why = vi.Why ?? "";
                        Func<Editor, PickResult> act = e => e.PickStore(vi.St.Id, vi.Fam.Family, vi.Store);   // the click and its dry run
                        // crossed out when its pick would clear a loaded station (double-click to load it anyway)
                        var by = b.Enabled ? BlockersOf(act) : NoBlockers;
                        // a merged entry names its counts, the year-gated ones with their year ("×1-3 · ×4-6 from 1993")
                        string counts = CountNoteOf(vi);
                        string where = members.Count > 1 ? " · on " + vi.St.Short : "";
                        wrap.Children.Add(Tile(w, 22, TileContent(null, b.Text, "", false), b.Outlined, b.Enabled,
                                               () => { Report(act(_ed)); if (!single) _cat = ""; },
                                               vi.Store, vi.N.Full + (b.Enabled ? (counts.Length > 0 ? " " + counts : "") : " — " + why),
                                               vi.N.Full + (b.Enabled ? (kg > 0 ? " · " + Rules.Kg(kg) : "") + (counts.Length > 0 ? " · " + counts : "") + where + RefHint : " — not available: " + why), act,
                                               by, "store|" + vi.St.Id + "|" + vi.Fam.Family + "|" + vi.Store));
                    }
                    body.Children.Add(GroupRow(StoreLabel(row), wrap));
                }
            }
            var pair = shown.Pair.Length > 0 ? _sheet.Find(shown.Pair) : null;
            var pairItem = pair == null ? null : MergedItem(pair.Id);
            string mirror = " · mirror → " + (pair == null ? "none" : (pairItem?.Short ?? pair.Short) + (_ed.Mirror ? "" : " (off)"));
            string carriage = stepper != null ? stepper.CarriageText : "";
            string loaded = r.Carries ? "Loaded: " + FullName(r) + (r.Count > 1 ? " ×" + r.Count : "") + (carriage.Length > 0 ? " (" + carriage + ")" : "")
                                        + " · " + Rules.Kg(r.MassKg + r.FuelKg) + mirror : "Empty" + mirror;
            string shortName = merged?.Short ?? st.Short, longName = merged != null && merged.Name.Length > 0 ? merged.Name : st.Name;
            string title = shortName + " · " + (cat.Length > 0 ? cat : longName + " — weapon type");
            bool anyPick = members.Exists(m => _ed.Pick(m) != "empty");
            return Panel(left, title, cat.Length > 0 && !single, !anyPick ? null : (Action)(() =>
            {
                foreach (var m in members) if (_ed.Pick(m) != "empty") Report(_ed.Pick(m.Id, "empty"));
                _cat = "";
            }), body, loaded);
        }

        /// The close-up's count row: "Count  [−] ×N [+]  TER". The buttons are pick controls like the version buttons: they
        /// preview what they would clear (hover hatch), are crossed out when they would empty another loaded station (a single click
        /// explains, a double-click applies), and Mirror copies store and count.
        FrameworkElement StepperRow(Station st, CountStepper sp, Resolved r)
        {
            var row = new StackPanel { Orientation = Orientation.Horizontal, Margin = new Thickness(0, 0, 0, 4) };
            string sid = st.Id;
            string name = FullName(r);
            FrameworkElement Btn(StepButton b)
            {
                Func<Editor, PickResult> act = e => e.StepCount(sid, b.By);   // the click and its dry run
                string goes = b.Enabled ? name + " ×" + b.To + (b.Carriage.Length > 0 ? " · " + CloseUp.CarriageText(b.Carriage, b.RackLabel, null, _sheet.Aircraft) : "") : "";   // the target count's rack
                string why = b.Why != null ? "×" + b.To + " " + b.Why + " (" + name + ")"     // a count only a clearance-dated family offers
                    : b.By > 0 ? "×" + sp.Count + " is the most this station takes" : "×" + sp.Count + " is the fewest (Empty removes it)";
                double kg = b.Enabled && r.Fam != null ? Picking.UnitMass(_sheet, st, r.Fam, r.Version) * b.To + (r.Fam.Entry(b.To)?.RackMassKg ?? 0) : 0;
                var by = b.Enabled ? BlockersOf(act) : NoBlockers;
                var t = Tile(24, 22, TileContent(null, b.Text, "", false), false, b.Enabled, () => Report(act(_ed)), r.Version,
                             b.Enabled ? goes : why, b.Enabled ? goes + (kg > 0 ? " · " + Rules.Kg(kg) : "") + RefHint : why, act, by, b.Key);
                return t;
            }
            row.Children.Add(Label60("Count"));
            row.Children.Add(Btn(sp.Minus));
            var n = Small("×" + sp.Count, Light); n.FontWeight = FontWeight.SemiBold; n.MinWidth = 26; n.TextAlignment = TextAlignment.Center;
            n.VerticalAlignment = VerticalAlignment.Center; n.Margin = new Thickness(2, 0, 5, 2);
            row.Children.Add(n);
            row.Children.Add(Btn(sp.Plus));
            if (sp.CarriageText.Length > 0)
            {
                var c = Small(sp.CarriageText, sp.Carriage == "adapter" ? Amber : MutedBrush); c.VerticalAlignment = VerticalAlignment.Center; c.Margin = new Thickness(6, 0, 0, 2);
                WithTooltip(c, CarriageTip(sp.Carriage));
                row.Children.Add(c);
            }
            return row;
        }

        static string CarriageTip(string carriage) => carriage switch
        {
            "pylon" => "One store hangs directly on the pylon's own rack; + puts more on a rack (TER / MER) where this pylon takes one.",
            "adapter" => "One store hangs on the standoff adapter, lower and clear of the loaded Sidewinder rails; it goes back onto the pylon when the rails are empty.",
            "TER" => "Triple ejector rack: 2 = the two shoulders, 3 = all three stations.",
            "MER" => "Multiple ejector rack: 4-6 stores.",
            _ => "How the stores hang on this station.",
        };

        /// The counts note of a store page button (CloseUp.CountNote); "" on any error (logged).
        string CountNoteOf(VersionItem vi)
        {
            try { return CloseUp.CountNote(_ed, vi); }
            catch (Exception ex) { Alm.Entry.Error("Count note", ex); return ""; }
        }

        /// The blockers of a type when EVERY available store of it is blocked (their union), else null.
        List<string> TypeBlockers(List<VersionItem> items, string type)
        {
            var all = new List<string>(); bool any = false;
            foreach (var row in CloseUp.StorePage(items, type))
                foreach (var b in row.Buttons)
                {
                    if (!b.Enabled) continue;
                    var vi = b.Item; any = true;
                    var by = BlockersOf(e => e.PickStore(vi.St.Id, vi.Fam.Family, vi.Store));
                    if (by.Count == 0) return null;
                    foreach (var id in by) if (!all.Contains(id)) all.Add(id);
                }
            return any ? all : null;
        }

        /// The family label of the store page: icon + designation + nickname + "×N" on a darker plate; no click, no hand cursor,
        /// no hover highlight, right-click does nothing; the hover tag is the family name only.
        FrameworkElement StoreLabel(StoreRow row)
        {
            var b = new Border
            {
                Width = 156, Height = 22, Background = LabelBg, BorderBrush = LabelBorder, BorderThickness = new Thickness(1),
                Margin = new Thickness(0, 0, 3, 2), Opacity = row.Dim ? 0.6f : 1f, Child = TileContent(IconOf(row.Icon), row.Label, row.Note, true),
            };
            b.MouseMove += (_, a) => ShowTag(row.Tag, row.Tag, a);
            b.MouseLeave += (_, _) => HideTag();
            b.MouseRightButtonUp += (_, a) => { a.Handled = true; HideTag(); };
            return b;
        }

        /// A close-up box of the left column (62 x 72): icon 40, game name (designation when longer than 11), station id, count plate.
        FrameworkElement ClusterBox(Station s0)
        {
            var item = MergedItem(s0.Id);
            var s = item == null ? s0 : Shown(s0);
            var r = _ed.Resolved(s);
            var (look, tag, status) = item == null ? StationState(s, r) : MergedState(item);
            bool on = item == null ? _sel == s.Id : item.Merged.Contains(_sel);
            var g = new Grid { Width = BoxW, Height = BoxH, Background = Brushes.Transparent };
            var rect = new Noesis.Rectangle { Fill = look == Look.Blocked ? Hatch : on ? BoxSel : BoxBg, Stroke = on ? Light : look == Look.Loaded ? Red : look == Look.Bad ? WarnBrush : DashGray, StrokeThickness = on || look == Look.Loaded ? 2f : 1f };
            if (!on && (look == Look.Empty || look == Look.Blocked)) rect.StrokeDashArray = "3,2";
            g.Children.Add(rect);
            var sp = new StackPanel { HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center };
            var icon = IconOf(r);
            if (icon != null && look == Look.Loaded) { var img = Img(icon, 40); img.HorizontalAlignment = HorizontalAlignment.Center; sp.Children.Add(img); }
            else { var dash = Small(look == Look.Blocked ? "×" : look == Look.Bad ? "!" : "—", MutedBrush); dash.FontSize = 16; dash.HorizontalAlignment = HorizontalAlignment.Center; sp.Children.Add(dash); }
            var nm = Small(look == Look.Loaded ? ShortName(r) : look == Look.Blocked ? "blocked" : "empty", look == Look.Loaded ? Light : MutedBrush);
            nm.FontSize = 10; nm.FontWeight = FontWeight.SemiBold; nm.HorizontalAlignment = HorizontalAlignment.Center; nm.MaxWidth = 58; nm.TextTrimming = TextTrimming.CharacterEllipsis;
            sp.Children.Add(nm);
            var id = Small(item?.Short ?? s.Short, MutedBrush); id.FontSize = 10; id.HorizontalAlignment = HorizontalAlignment.Center;
            sp.Children.Add(id);
            g.Children.Add(sp);
            if (r.Carries && r.Count > 1) g.Children.Add(Plate("×" + r.Count));
            Hook(g, () => Select(item?.Station ?? s.Id), CloseUp.RefStore(r), tag, status);
            AddDoom(g, BoxW, BoxH, item?.Merged ?? new List<string> { s.Id }, false);
            return g;
        }

        FrameworkElement PodLeft(RocketPod pod)
        {
            var sp = new StackPanel();
            var cap = Small("Close-up · " + pod.Short, MutedBrush); cap.Margin = new Thickness(0, 0, 0, 4);
            sp.Children.Add(cap);
            var t = Small(pod.Stations.Count + " tubes, filled together:\n" + string.Join(", ", pod.Stations.Select(id => _sheet.Find(id)?.Short ?? id)), MutedBrush);
            t.TextWrapping = TextWrapping.Wrap;
            sp.Children.Add(t);
            return sp;
        }

        static FrameworkElement Label60(string text)
        {
            var t = Small(text, MutedBrush); t.FontSize = 10; t.Width = 60; t.VerticalAlignment = VerticalAlignment.Top; t.Margin = new Thickness(0, 6, 4, 0);
            return t;
        }

        static FrameworkElement GroupRow(FrameworkElement head, FrameworkElement wrap)
        {
            var g = new Grid { Margin = new Thickness(0, 0, 0, 2) };
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            head.VerticalAlignment = VerticalAlignment.Top;
            g.Children.Add(head);
            Grid.SetColumn(wrap, 1); g.Children.Add(wrap);
            return g;
        }

        /// Tile content: 18 px icon (or none), label, note on the right.
        /// A version button is as wide as its name: the text as the interface measures it (11 px, the Small style) plus the tile's
        /// margin and border, and never less than an estimate of 6.8 px a character. 2.0.6 and earlier used 5.8 px a character,
        /// which cut names of capitals and digits to "AI…" (Brikan's screenshot of 2026-12-20, AIM-7 on an F-14).
        double VersionButtonWidth(string text)
        {
            double w = Math.Round((text ?? "").Length * 6.8 + 12);
            try
            {
                var probe = Small(text ?? "", TextBrush);
                probe.Measure(new Size(float.PositiveInfinity, float.PositiveInfinity));
                w = Math.Max(w, Math.Ceiling(probe.DesiredSize.Width) + 12);
            }
            catch { }
            return Math.Max(40, w);
        }

        FrameworkElement TileContent(ImageSource icon, string label, string note, bool left)
        {
            var g = new Grid { Margin = new Thickness(left ? 4 : 0, 0, 4, 0) };
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            g.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            if (icon != null) { var img = Img(icon, 18); img.Margin = new Thickness(0, 0, 4, 0); img.VerticalAlignment = VerticalAlignment.Center; g.Children.Add(img); }
            var t = Small(label, TextBrush); t.TextTrimming = TextTrimming.CharacterEllipsis; t.VerticalAlignment = VerticalAlignment.Center;
            t.HorizontalAlignment = left ? HorizontalAlignment.Left : HorizontalAlignment.Center;
            Grid.SetColumn(t, 1); g.Children.Add(t);
            if (!string.IsNullOrEmpty(note)) { var n = Small(note, MutedBrush); n.VerticalAlignment = VerticalAlignment.Center; n.Margin = new Thickness(4, 0, 0, 0); Grid.SetColumn(n, 2); g.Children.Add(n); }
            return g;
        }

        /// A type / family / version button: outlined red when loaded, dimmed and inert when not available; hover and right-click
        /// work also when dimmed. Crossed out (red crosshatch behind the label, red edge) when `blockers` is not empty -
        /// a pick control then needs a double-click; `crossed` alone (a type button whose every store is blocked) only
        /// draws it, the click still opens.
        FrameworkElement Tile(double w, double h, FrameworkElement content, bool on, bool enabled, Action click, string refStore, string tag, string status,
                              Func<Editor, PickResult> dry = null, List<string> blockers = null, string key = null, bool crossed = false)
        {
            crossed = crossed || (enabled && blockers != null && blockers.Count > 0);
            var b = new Border
            {
                Width = (float)w, Height = (float)h, Background = on ? BoxSel : BoxBg, BorderBrush = crossed ? CrossEdge : on ? Red : PopBorder, BorderThickness = new Thickness(1),
                Margin = new Thickness(0, 0, 3, 2), Opacity = enabled ? 1f : 0.45f, Child = crossed ? CrossedOut(content, w - 2, h - 2) : content,
            };
            Hook(b, click, refStore, tag, status, enabled, dry, blockers, key);
            return b;
        }

        FrameworkElement PodLine(RocketPod pod)
        {
            var g = new Grid();
            for (int i = 0; i < 4; i++) g.ColumnDefinitions.Add(new ColumnDefinition { Width = i == 2 ? new GridLength(1, GridUnitType.Star) : GridLength.Auto });
            var id = Small(pod.Short, Light); id.FontWeight = FontWeight.SemiBold; id.FontSize = 12; id.MinWidth = 24; id.VerticalAlignment = VerticalAlignment.Center; id.Margin = new Thickness(0, 0, 6, 0);
            WithTooltip(id, "Rocket pod: " + pod.Stations.Count + " tubes (" + string.Join(", ", pod.Stations.Select(s => _sheet.Find(s)?.Short ?? s)) + "), filled together");
            g.Children.Add(id);
            int ci = _ed.PodChoiceIndex(pod), n = _ed.PodLoaded(pod);
            var store = DropButton(ci >= 0 ? pod.Choices[ci].Name : n > 0 ? n + " of " + pod.Stations.Count + " tubes" : "Empty", 150);
            store.Click += (_, _) => Guarded(() =>
            {
                var entries = new List<(string, string, string, bool, bool, Action, Func<Editor, PickResult>)>();
                for (int i = 0; i < pod.Choices.Count; i++)
                {
                    int c = i; var ch = pod.Choices[i];
                    Func<Editor, PickResult> act = e => e.SetPod(pod, c);   // the click and its dry run
                    var first = _sheet.Find(ch.Picks.Keys.First());
                    var op = first?.Find(ch.Picks[first.Id]);
                    if (op != null && _ed.HidesOption(op) && ci != c) continue;   // another nation's rocket is not listed
                    string why = op == null ? null : _ed.Unavailable(first, op);
                    var v = Rules.Resolve(op, _ed.Year);
                    entries.Add((ch.Name, why ?? (v != null ? Rules.Kg(v.MassKg * pod.Stations.Count) : ""), why == null ? Pts(LoadoutTab.PerRound(_sheet.InstalledName(ch.Store, Rules.Has)) * pod.Stations.Count) + " task-force points" : null,
                                 why == null, ci == c, () => Report(act(_ed)), act));
                }
                entries.Add(("Empty", "", null, true, n == 0, () => Report(_ed.SetPod(pod, -1)), null));
                OpenList(store, entries, 170);
            });
            Grid.SetColumn(store, 1); g.Children.Add(store);
            double kg = pod.Stations.Select(s => _ed.Resolved(_sheet.Find(s))).Where(r => r.Carries).Sum(r => r.MassKg);
            double tf = pod.Stations.Select(s => _ed.Resolved(_sheet.Find(s))).Where(r => r.Carries).Sum(r => r.Count * LoadoutTab.PerRound(_sheet.InstalledName(r.Version, Rules.Has)));
            var mass = Small(n > 0 ? Rules.Kg(kg) + " · " + Pts(tf) + " pts" : "", MutedBrush);
            mass.VerticalAlignment = VerticalAlignment.Center; mass.HorizontalAlignment = HorizontalAlignment.Right;
            Grid.SetColumn(mass, 3); g.Children.Add(mass);
            return g;
        }

        static Button DropButton(string text, float width)
        {
            var label = Small(text, Light); label.FontSize = 12; label.TextTrimming = TextTrimming.CharacterEllipsis; label.HorizontalAlignment = HorizontalAlignment.Left;
            var arrow = Small("▾", MutedBrush); arrow.HorizontalAlignment = HorizontalAlignment.Right;
            var inner = new Grid { Width = width - 12 };
            inner.Children.Add(label); inner.Children.Add(arrow);
            var b = new Button { Content = inner, Width = width, Height = 22, MinHeight = 0, MinWidth = 0, Padding = new Thickness(5, 0, 5, 0), HorizontalContentAlignment = HorizontalAlignment.Left, VerticalAlignment = VerticalAlignment.Center };
            return b;
        }

        /// Opens a list above the anchor (the editor line sits low in the window): entries in one column, two when long.
        /// An entry with Dry (a choice that loads a store) previews, while hovered, the loaded squares its click would clear.
        void OpenList(UIElement anchor, List<(string Label, string Note, string Tip, bool Enabled, bool Current, Action Pick, Func<Editor, PickResult> Dry)> entries, float width)
        {
            int cols = entries.Count > 8 ? 2 : 1;
            var grid = new UniformGrid { Columns = cols };
            Popup pop = null;
            foreach (var e in entries)
            {
                var row = new Grid { Width = width - 14 };
                var a = Small(e.Label, e.Enabled ? TextBrush : DimBrush); a.FontSize = 12; a.TextTrimming = TextTrimming.CharacterEllipsis; a.HorizontalAlignment = HorizontalAlignment.Left;
                row.Children.Add(a);
                if (!string.IsNullOrEmpty(e.Note)) { var n = Small(e.Note, e.Enabled ? MutedBrush : DimBrush); n.HorizontalAlignment = HorizontalAlignment.Right; row.Children.Add(n); }
                // a choice whose pick would clear a loaded station is crossed out; a single click only says why (the list
                // stays open), a double-click loads it
                var by = e.Dry != null && e.Enabled ? BlockersOf(e.Dry) : NoBlockers;
                string key = "list|" + e.Label;
                var b = new Button { Content = by.Count > 0 ? CrossedOut(row, width - 14, 18) : row, Height = 22, MinHeight = 0, MinWidth = 0, Padding = new Thickness(6, 0, 6, 0), IsEnabled = e.Enabled, HorizontalContentAlignment = HorizontalAlignment.Left };
                if (by.Count > 0) { b.BorderBrush = CrossEdge; b.BorderThickness = new Thickness(1); }
                if (e.Current) b.Background = BoxSel;
                var pick = e.Pick; var dry = e.Dry;
                if (dry != null && e.Enabled)
                {
                    string status = e.Label + (string.IsNullOrEmpty(e.Note) ? "" : " · " + e.Note);
                    b.MouseMove += (_, a) => { string s = WithClears(b, status, dry, by); ShowTag(by.Count > 0 ? BlockedText(by) : null, s, a, _previewIds.Count > 0 || by.Count > 0); };
                    b.MouseLeave += (_, _) => { HideTag(); EndPreview(b, false); };
                }
                b.Click += (_, _) =>
                {
                    if (by.Count > 0 && !Clicks.Picks(key, true, Now())) { ExplainBlocked(by); return; }
                    EndPreview(b, true); if (pop != null) pop.IsOpen = false; Guarded(pick);
                };
                if (!string.IsNullOrEmpty(e.Tip)) WithTooltip(b, e.Tip);
                grid.Children.Add(b);
            }
            var border = new Border { Background = PopBg, BorderBrush = PopBorder, BorderThickness = new Thickness(1), Child = grid, Width = width * cols };
            pop = PopupFor(anchor, border, PlacementMode.Top);
            pop.Closed += (_, _) => { try { ClearPreview(); HideTag(); _popLayer.Children.Remove(pop); } catch { } };
            _popLayer.Children.Add(pop);
            pop.IsOpen = true;
        }

        void Report(PickResult res) => Edited(res.Message ?? "");

    }
}
