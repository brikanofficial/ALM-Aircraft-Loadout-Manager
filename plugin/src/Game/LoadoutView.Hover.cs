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
        // ------------------------------------------------------------------ names, icons, hover, right-click

        /// The game's name of a store version for this sheet (fallback: the sheet's label).
        GameName NameOf(StationFamily f, string store) => CloseUp.Named(LoadoutTab.GameNameOf(store), _sheet, f, store);
        string FullName(Resolved r) => r == null || !r.Carries ? "" : NameOf(r.Fam, r.Version).Full;

        ImageSource IconOf(Resolved r)
        {
            if (r == null || !r.Carries) return null;
            var sf = r.Fam != null ? _sheet.FindSheetFamily(r.Fam.Family) : null;
            var v = sf?.Find(r.Version);
            string icon = v?.Icon ?? r.Stock?.Variants.FirstOrDefault(x => x.Store.Length > 0)?.Icon ?? "";
            return LoadoutTab.Icon(icon, v?.Type.Length > 0 ? v.Type : sf?.Type ?? r.Fam?.Type ?? "");
        }

        ImageSource IconOf(VersionItem i)
        {
            var sf = _sheet.FindSheetFamily(i.Fam.Family);
            return LoadoutTab.Icon(i.Icon, sf?.Find(i.Store)?.Type ?? sf?.Type ?? i.Fam.Type);
        }

        static Image Img(ImageSource src, float size) => new Image { Source = src, Width = size, Height = size, Stretch = Stretch.Uniform, IsHitTestVisible = false };

        /// Click, right-click (the game's reference sheet of that exact store; never changes the loadout), hover (tag + status line).
        /// `dry` = the click's pick as a function of the editor (a control that loads a store): while hovered, a dry run of
        /// it on a copy of the editor hatches the loaded squares it would clear and the status line names them.
        /// `blockers` (Editor.PickBlockers of `dry`) not empty = a crossed-out choice: a single click only says what blocks
        /// it, a double-click (two clicks on the control `key`) picks it through the same click; its hover tag and
        /// status line name the blockers, its hover hatch shows what a double-click would clear.
        void Hook(FrameworkElement e, Action click, string refStore, string tag, string status, bool enabled = true, Func<Editor, PickResult> dry = null,
                  List<string> blockers = null, string key = null)
        {
            bool preview = dry != null && click != null && enabled;
            bool blocked = click != null && enabled && blockers != null && blockers.Count > 0;
            if (click != null && enabled) e.MouseLeftButtonUp += (_, _) =>
            {
                if (blocked && !Clicks.Picks(key ?? tag, true, Now())) { ExplainBlocked(blockers); return; }
                EndPreview(e, true); Guarded(click);
            };
            e.MouseRightButtonUp += (_, a) => { a.Handled = true; Reference(refStore, e); };
            e.MouseMove += (_, a) =>
            {
                if (!preview) { ShowTag(tag, status, a); return; }
                string s = WithClears(e, status, dry, blocked ? blockers : null);
                ShowTag(blocked ? BlockedText(blockers) : tag, s, a, _previewIds.Count > 0 || blocked);
            };
            e.MouseLeave += (_, _) => { HideTag(); EndPreview(e, false); };
        }

        // ------------------------------------------------------------------ preemptive blocking

        internal static double Now() => UnityEngine.Time.realtimeSinceStartupAsDouble;

        /// The loaded stations a pick control's click would clear (Editor.PickBlockers): the control is drawn crossed out when not
        /// empty. Empty on any error (logged; the control is not crossed out).
        internal List<string> BlockersOf(Func<Editor, PickResult> act)
        {
            if (_ed == null || act == null) return NoBlockers;
            try { return _ed.PickBlockers(act); }
            catch (Exception ex) { Alm.Entry.Error("Blocked state", ex); return NoBlockers; }
        }

        /// "Blocked by Left 3 (AIM-9M) — double-click to replace" (the game's short store names).
        internal string BlockedText(List<string> ids) => Clicks.Blocked(_ed == null ? ids : _ed.BlockerNames(ids, ShortName));

        static string Lower(string s) => string.IsNullOrEmpty(s) ? "" : char.ToLowerInvariant(s[0]) + s.Substring(1);

        /// A single click on a crossed-out choice: nothing changes, the status line says why (also while the mouse stays on it).
        void ExplainBlocked(List<string> blockers)
        {
            string msg = BlockedText(blockers) + ".";
            Guarded(() => _message = msg);
            _status.Text = msg; _status.Foreground = WarnBrush;
        }

        /// The tile's content over the red crosshatch of a crossed-out choice: the lines run behind the content and every text of it
        /// sits on a small plate of the tile color, so the label stays readable (1 px lines 6 px apart over bare text
        /// are hard to read).
        internal static FrameworkElement CrossedOut(FrameworkElement content, double w, double h)
        {
            var g = new Grid { ClipToBounds = true };
            g.Children.Add(new Noesis.Path { Data = Geometry.Parse(CrossHatch(Math.Max(4, w), Math.Max(4, h), 6)), Stroke = CrossBrush, StrokeThickness = 1f, IsHitTestVisible = false });
            PlateText(content);
            g.Children.Add(content);
            return g;
        }

        static readonly Brush PlateBrush = new SolidColorBrush(Color.FromArgb(235, 43, 45, 49));

        static void PlateText(UIElement e)
        {
            if (e is TextBlock t)
            {
                t.Background = PlateBrush; t.Padding = new Thickness(2, 0, 2, 0);
                if (t.HorizontalAlignment == HorizontalAlignment.Stretch) t.HorizontalAlignment = HorizontalAlignment.Left;   // the plate hugs the text
            }
            else if (e is Panel p) { for (int i = 0; i < p.Children.Count; i++) PlateText(p.Children[i]); }
            else if (e is Border b) PlateText(b.Child);
        }

        // ------------------------------------------------------------------ hover preview: what a pick would clear

        /// The status line of a pick control plus the stations its click would clear as a side effect (before the right-click hint,
        /// so a narrow window does not trim it away); shows the red crosshatch on their squares. Computed once per hover: a dry run
        /// of the click's own pick on a copy of the editor (Editor.SideClears), so it cannot disagree with the click.
        string WithClears(object owner, string status, Func<Editor, PickResult> dry, List<string> blockers = null)
        {
            status = status ?? "";
            if (_ed == null || ReferenceEquals(_previewDone, owner)) return status;
            if (!ReferenceEquals(_previewOwner, owner))
            {
                _previewOwner = owner;
                try { _previewIds = _ed.SideClears(dry); }
                catch (Exception ex) { Alm.Entry.Error("Clear preview", ex); _previewIds = new List<string>(); }
                ShowDooms();
            }
            // a crossed-out choice names its blockers ("blocked by Left 3 (AIM-9M) — double-click to replace")
            if (blockers != null && blockers.Count > 0) return Insert(status, " — " + Lower(BlockedText(blockers)));
            if (_previewIds.Count == 0) return status;
            return Insert(status, " — clears " + string.Join(", ", _previewIds.Select(ClearName).Distinct()));
        }

        /// Text inserted before the right-click hint (a narrow window trims the end of the line).
        static string Insert(string status, string add)
        {
            int i = status.IndexOf(RefHint, StringComparison.Ordinal);
            return i >= 0 ? status.Substring(0, i) + add + status.Substring(i) : status + add;
        }

        /// A cleared station in the status line: its name ("Left 3"); a rocket pod's tubes as the pod.
        string ClearName(string id)
        {
            var pod = _sheet.Layout.PodOf(id);
            return pod != null ? "rocket pod " + pod.Short : _sheet.Find(id)?.Name ?? id;
        }

        /// Mouse left the control (clicked = it was clicked: no preview again until the mouse leaves it).
        void EndPreview(object owner, bool clicked)
        {
            if (clicked) _previewDone = owner;
            else if (ReferenceEquals(_previewDone, owner)) _previewDone = null;
            if (ReferenceEquals(_previewOwner, owner)) ClearPreview();
        }

        void ClearPreview()
        {
            _previewOwner = null;
            if (_previewIds.Count == 0) return;
            _previewIds = new List<string>();
            ShowDooms();
        }

        /// The internal stores window's hover preview also hatches the row's Bay square (it stands for the bay positions).
        internal void ShowOutsidePreview(object owner, List<string> ids)
        {
            _previewOwner = owner; _previewIds = ids ?? new List<string>();
            ShowDooms();
        }

        internal void EndOutsidePreview(object owner) { if (ReferenceEquals(_previewOwner, owner)) ClearPreview(); }

        /// A rebuilt row or close-up drops its overlays and the preview (the next mouse move over a pick control computes it again).
        void DropDooms(bool row)
        {
            _dooms.RemoveAll(d => d.Row == row);
            ClearPreview();
        }

        void ShowDooms()
        {
            foreach (var d in _dooms)
            {
                var vis = _previewIds.Count > 0 && d.Ids.Exists(_previewIds.Contains) ? Visibility.Visible : Visibility.Collapsed;
                if (d.Overlay.Visibility != vis) d.Overlay.Visibility = vis;
            }
        }

        /// Gives a square (a Grid) the hidden crosshatch overlay of the stations it shows (a merged square all of its stations, a
        /// rocket pod its tubes, the Bay square the bay positions).
        void AddDoom(FrameworkElement square, double w, double h, IEnumerable<string> ids, bool row)
        {
            if (!(square is Grid g)) return;
            var ov = DoomOverlay(w, h);
            g.Children.Add(ov);
            _dooms.Add((ids.ToList(), ov, row));
        }

        /// Red diagonal crosshatch (both directions, 1 px lines 7 px apart: the icon shows through) with a 2 px red edge, over the
        /// whole square; hidden until a preview shows it. The gray hatch of a blocked square is its background, this one an overlay.
        internal static FrameworkElement DoomOverlay(double w, double h)
        {
            var g = new Grid { Width = (float)w, Height = (float)h, IsHitTestVisible = false, Visibility = Visibility.Collapsed, ClipToBounds = true };
            g.Children.Add(new Noesis.Path { Data = Geometry.Parse(CrossHatch(w, h, 7)), Stroke = DoomBrush, StrokeThickness = 1f, IsHitTestVisible = false });
            g.Children.Add(new Noesis.Rectangle { Stroke = DoomBrush, StrokeThickness = 2f, IsHitTestVisible = false });
            return g;
        }

        /// Path data of the crosshatch, lines clipped to the w x h box: "\" lines y = x - c and "/" lines y = c - x, `step` px apart.
        internal static string CrossHatch(double w, double h, double step)
        {
            var sb = new System.Text.StringBuilder();
            string P(double x, double y) => x.ToString("0.##", CultureInfo.InvariantCulture) + "," + y.ToString("0.##", CultureInfo.InvariantCulture);
            void Line(double x0, double y0, double x1, double y1) { if (sb.Length > 0) sb.Append(' '); sb.Append("M ").Append(P(x0, y0)).Append(" L ").Append(P(x1, y1)); }
            for (double c = -h + step / 2; c < w; c += step)
            {
                double x0 = Math.Max(0, c), x1 = Math.Min(w, c + h);
                if (x1 - x0 > 0.5) Line(x0, x0 - c, x1, x1 - c);
            }
            for (double c = step / 2; c < w + h; c += step)
            {
                double x0 = Math.Max(0, c - h), x1 = Math.Min(w, c);
                if (x1 - x0 > 0.5) Line(x0, c - x0, x1, c - x1);
            }
            return sb.ToString();
        }

        internal void Reference(string store, UIElement anchor)
        {
            HideTag();
            if (string.IsNullOrEmpty(store)) return;   // empty station: nothing
            if (LoadoutTab.OpenReference(store, anchor)) return;
            var g = LoadoutTab.GameNameOf(store);
            Guarded(() => _message = "No reference sheet for " + (g.Found ? g.Full : store) + ".");
        }

        void ShowTag(string tag, string status, MouseEventArgs a, bool warn = false)
        {
            try
            {
                _hovering = true;
                if (!string.IsNullOrEmpty(status)) { _status.Text = status; _status.Foreground = warn ? WarnBrush : TextBrush; }
                if (string.IsNullOrEmpty(tag)) { _tag.Visibility = Visibility.Collapsed; return; }
                if (_tagText.Text != tag) _tagText.Text = tag;
                var p = a.GetPosition(_tagLayer);
                double tw = tag.Length * 6.2 + 16, w = _tagLayer.ActualWidth > 0 ? _tagLayer.ActualWidth : 520, h = _tagLayer.ActualHeight > 0 ? _tagLayer.ActualHeight : 400;
                Canvas.SetLeft(_tag, (float)Math.Max(2, Math.Min(w - 2 - tw, p.X + 12)));
                Canvas.SetTop(_tag, (float)(p.Y + 40 > h ? p.Y - 26 : p.Y + 18));
                _tag.Visibility = Visibility.Visible;
            }
            catch (Exception ex) { Alm.Entry.Error("Hover", ex); }
        }

        void HideTag()
        {
            _tag.Visibility = Visibility.Collapsed;
            if (!_hovering) return;
            _hovering = false;
            _status.Text = _statusText; _status.Foreground = _statusBrush ?? MutedBrush;
        }

        void SetStatus(string text, Brush brush)
        {
            _statusText = text ?? ""; _statusBrush = brush;
            if (_hovering) return;
            _status.Text = _statusText; _status.Foreground = brush;
        }

    }
}
