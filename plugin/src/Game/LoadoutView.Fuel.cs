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
        // ------------------------------------------------------------------ fuel buttons

        static Button FuelButton(FrameworkElement mark, Action click)
        {
            var b = new Button
            {
                Content = mark, Width = 22, Height = 22, MinWidth = 0, MinHeight = 0, Padding = new Thickness(0), Margin = new Thickness(3, 0, 0, 0),
                VerticalAlignment = VerticalAlignment.Center, HorizontalContentAlignment = HorizontalAlignment.Center, VerticalContentAlignment = VerticalAlignment.Center,
            };
            b.Click += (_, _) => click();
            return b;
        }

        /// The marks drawn as shapes (the game font may not have the combining U+0333 / U+0362): "V" over a double underline (the
        /// user's V̳), ">" over a rightward arrow (the user's >͢).
        internal static string FuelMarkPath(bool vtol) => vtol
            ? "M 1.5,1 L 6,9 L 10.5,1 M 1,11.5 L 11,11.5 M 1,13.5 L 11,13.5"
            : "M 3,1 L 9,5 L 3,9 M 1,12.5 L 11,12.5 M 8.5,10.5 L 11,12.5 L 8.5,14.5";

        static FrameworkElement FuelMark(bool vtol) => new Noesis.Path
        {
            Data = Geometry.Parse(FuelMarkPath(vtol)), Stroke = Light, StrokeThickness = 1.3f, Width = 12, Height = 15,
            HorizontalAlignment = HorizontalAlignment.Center, VerticalAlignment = VerticalAlignment.Center, IsHitTestVisible = false,
        };

        void FuelVtol()
        {
            if (_ed == null) return;
            UpdateLaunchMode();   // the deck's vertical spots / launch mode for this loadout
            FuelMessage(_ed.FuelForVtol());
        }

        void FuelMax()
        {
            if (_ed == null) return;
            UpdateLaunchMode();
            FuelMessage(_ed.FuelToMax());
        }

        /// The fuel button's result in the status line, colored by its level (red: over the limit / too heavy; yellow below 60%).
        void FuelMessage(FuelChange r)
        {
            _message = r.Message ?? ""; _brushFor = _message;
            _messageBrush = r.Level == FuelLevel.Red ? WarnBrush : r.Level == FuelLevel.Yellow ? FuelYellow : r.Ok ? TextBrush : WarnBrush;
            FillTemplates();
        }

        static Brush FuelBrush(FuelLevel l) => l == FuelLevel.Red ? WarnBrush : l == FuelLevel.Yellow ? FuelYellow : TextBrush;

        /// The fuel buttons' visibility, state and tooltips (V: VTOL types only, dimmed with the reason where it cannot work).
        void DrawFuel()
        {
            _fuelStep.Text = _ed.FuelPct + "%";
            _fuelStep.Foreground = FuelBrush(_ed.FuelWarning.Level);
            var vis = _ed.VtolType ? Visibility.Visible : Visibility.Collapsed;
            if (_fuelVtol.Visibility != vis) _fuelVtol.Visibility = vis;
            string why = _ed.VtolType ? _ed.VtolFuelReason : null;
            _fuelVtol.Opacity = why == null ? 1f : 0.45f;
            string vt = why == null
                ? "Vertical takeoff fuel: sets the most fuel with which the takeoff weight stays within the vertical takeoff limit (" + Rules.Kg(_sheet.VerticalTakeoffKg) + ")."
                : "Vertical takeoff fuel: not available here. " + why;
            if (!(_fuelVtol.ToolTip is string a) || a != vt) _fuelVtol.ToolTip = vt;
            string mt = "Max fuel: sets the most fuel (up to 100%) the takeoff weight limit in force allows (" + (_ed.Limit.Kg > 0 ? _ed.Limit.Text : "no limit known")
                + (_ed.VtolType ? "; a load too heavy for a vertical takeoff rolls under the short takeoff limit" : "") + ").";
            if (!(_fuelMax.ToolTip is string b) || b != mt) _fuelMax.ToolTip = mt;
        }

        // ------------------------------------------------------------------ orders

        void Order(bool launch)
        {
            if (_ed == null) return;
            // Keel's activity journal - the order through the game's flight deck (Builder.Build: racks, sections, the game's Loadout)
            using (Activity.Begin(AlmActivityKind.GameAction, (launch ? "launch loadout: " : "ready loadout: ") + AircraftName + " (" + (_type?._fileName ?? "?") + ")"
                + (_template.TryGetValue(out var tt) && tt.Saved != null ? " custom " + tt.Saved.Label : " custom")))
                OrderNow(launch);
        }

        void OrderNow(bool launch)
        {
            UpdateLaunchMode();   // the limit that blocks is the one of this deck
            _ed.MaxBuoyTypes = Builder.MaxBuoyTypes(_sheet, _ed);
            var blockers = _ed.Blockers();
            if (blockers.Count > 0) { _message = blockers[0]; return; }
            var sq = CurrentSquadron;
            string label = _template.TryGetValue(out var t) && t.Saved != null ? t.Saved.Label : "";
            var def = _ed.ToDef(label);
            bool vertical = _ed.LaunchesVertically;
            if (_ed.VtolType) VtolLaunch.Remember(def.Name, _ed.WantsVertical);   // resolved now, from the current weight; kept per loadout name
            string err = Deck.Order(Model, _type, sq, _sheet, def, launch, _count.N, out int ordered);   // the tab's own count
            _message = err ?? (launch ? "Launch ordered: " : "Readying: ") + ordered + " x " + AircraftName + ", " + Builder.DisplayName(def).Substring(2)
                + (vertical ? " (vertical takeoff)" : "") + ".";
            _okFor = err == null ? _message : null;
        }

        // ------------------------------------------------------------------ takeoff limit of this deck

        /// Sets the editor's launch mode from the deck: asked with the custom loadout's game name (ALM3_...), the name the
        /// game checks when it launches it. Logged once per deck and type, again when the answer changes.
        void UpdateLaunchMode()
        {
            if (_ed == null) return;
            var deck = Model?.FlightDeck;
            var def = _ed.ToDef();
            string name = def.Name;
            bool wants = _ed.WantsVertical;
            string key = (deck == null ? "-" : deck.GetHashCode().ToString(CultureInfo.InvariantCulture)) + "|" + (_type?._fileName ?? "") + "|" + name + "|" + (wants ? "W" : "-");
            if (key != _launchKey)
            {
                _launchKey = key;
                VtolNames.Remember(def);   // the deck's launch points check it by its base loadout's name (Patches.VtolCheck)
                _vtolSpots = _ed.VtolType && deck != null && _type != null ? Deck.VerticalSpots(deck, _type) : -1;   // opens the helicopter spots once per deck
                _ed.DeckVerticalSpots = _vtolSpots;
                if (_ed.VtolType) VtolLaunch.Remember(name, wants);   // what the launch points ask (Patches.VtolCheck.Decide)
                _launchMode = Deck.LaunchModeFor(deck, _type, name, out bool noPoint, out string why);
                string b = VtolNames.BaseOf(name);
                // the only deck blocker: no launch point takes the aircraft at all. VTOL launch never blocks.
                _deckRefusal = !noPoint ? "" : "This deck has no launch point for " + AircraftName
                    + " with this loadout" + (b.Length > 0 ? " (launch points check it as its base loadout " + LoadoutTab.LoadoutName(b) + ")" : "")
                    + ": start from a stock loadout this deck launches.";
                _ed.Launch = _launchMode;
                if (_sheet != null && (_sheet.IsVtolType || noPoint)) LogLaunchMode(deck, noPoint, why, b);
            }
            _ed.Launch = _launchMode;
            _ed.DeckRefusal = _deckRefusal;
            _ed.DeckVerticalSpots = _vtolSpots;
        }

        /// The game's VTOL_RangeMultiplier of an aircraft (LoadoutSummary.ReadVtolRangeMultiplier: [Performance], default 0.8, values
        /// above 0.99 become 0.8); 1 for other types or when the file cannot be read.
        double FuelFactor(string file, VehicleType type)
        {
            if (type != VehicleType.VTOL || string.IsNullOrEmpty(file)) return 1;
            if (_fuelFactors.TryGetValue(file, out double f)) return f;
            f = 1;
            try { var ini = Builder.Ini(file); if (ini != null) f = LoadoutSummary.ReadVtolRangeMultiplier(ini); }
            catch (Exception ex) { Alm.Entry.Error("VTOL_RangeMultiplier of " + file, ex); f = 1; }
            _fuelFactors[file] = f;
            return f;
        }

        void LogLaunchMode(FlightDeck deck, bool noPoint, string why, string baseName)
        {
            var lim = _ed.Limit;
            string unit = deck?._baseObject?.DisplayNameShort ?? "?";
            string box = !_ed.VtolType ? "" : "VTOL launch " + (_ed.VtolChecked ? "checked" : "unchecked") + " (" + VtolLaunch.ToText(_ed.VtolMode) + ")"
                + (_ed.LaunchesVertically ? ", vertical from " + _vtolSpots + " launch point(s)"
                   : _ed.WantsVertical ? ", no vertical launch point on this deck: normal launch"
                   : _ed.VtolChecked ? ", over the vertical takeoff limit: normal launch" : "") + "; ";
            string what = box + (_ed.LaunchesVertically ? "the deck launches it vertically (VTOL launch)"
                : _launchMode == LaunchMode.Unknown
                ? "the deck could not be resolved (" + (why ?? "?") + "): the short takeoff limit applies"
                : noPoint ? "no launch point of the deck takes this loadout (LaunchesRolling and LaunchesVertical both false; checked as base loadout '" + baseName + "'): Ready / Launch blocked"
                : _launchMode == LaunchMode.Vertical ? "the deck launches it vertically"
                : "the deck launches it rolling (short takeoff)");
            string line = what + "; limit in force: " + (lim.Kg > 0 ? lim.Text + " (" + (lim.Confidence.Length > 0 ? lim.Confidence : "no") + " confidence)" : "none");
            string k = unit + "|" + (_type?._fileName ?? "");
            if (_launchLogged.TryGetValue(k, out var last) && last == line) return;
            _launchLogged[k] = line;
            string msg = "Takeoff limit for " + (_type?._fileName ?? "?") + " on " + unit + ": " + line + ".";
            if (_launchMode == LaunchMode.Unknown || noPoint) Alm.Entry.Warn(msg); else Alm.Entry.Info(msg);
        }

        /// Tooltip of the weight bar: why this limit is the one in force, the breakdown and the task-force points.
        string WeightTip(TakeoffLimit lim, Weights w)
        {
            string why;
            if (lim.ByBox)
                why = lim.IsVertical
                    ? "Vertical takeoff limit in force: VTOL launch is checked and this deck has a vertical spot for it (vertical takeoff from a helicopter / VTOL spot). Short takeoff limit: " + Rules.Kg(_sheet.MaxTakeoffKg) + "."
                    : "VTOL launch is checked, but no vertical takeoff limit is known for this aircraft: the short takeoff limit applies.";
            else if (!lim.VtolType) why = lim.Kg > 0 ? "Max takeoff weight (research figure, " + (lim.Confidence.Length > 0 ? lim.Confidence : "no") + " confidence)." : "No takeoff weight limit is known for this aircraft.";
            else
            {
                string other = _sheet.VerticalTakeoffKg > 0 && !lim.IsVertical
                    ? " From a deck without a rolling launch point the vertical takeoff limit applies: " + Rules.Kg(_sheet.VerticalTakeoffKg) + "."
                    : lim.IsVertical ? " Short takeoff limit: " + Rules.Kg(_sheet.MaxTakeoffKg) + "." : " No vertical takeoff figure is known for this aircraft.";
                string how = lim.Mode == LaunchMode.Vertical ? "this deck launches the aircraft vertically"
                    : lim.Mode == LaunchMode.Rolling ? "this deck launches the aircraft with a rolling takeoff"
                    : "the deck could not be resolved (see the log)";
                why = lim.Label + " in force: " + how + "." + other;
            }
            string parts = w.HasTakeoff ? "\nEmpty " + Rules.Kg(_sheet.EmptyKg) + " + fuel " + Rules.Kg(w.FuelKg) + " + stores " + Rules.Kg(w.AllStoresKg) : "";
            return why + parts + "\nTask-force points " + Pts(_ed.TaskForcePoints(LoadoutTab.PerRound)) + ".";
        }

        // ------------------------------------------------------------------ drawing

        void Redraw()
        {
            if (_ed == null)
            {
                SetStatus("No aircraft of a supported type on board (aircraft that are readying, launching or in the air are not listed).", MutedBrush); _ready.IsEnabled = _launch.IsEnabled = false; SyncCount(null, false); _row.Children.Clear(); _edit.Content = null;
                _dooms.Clear(); ClearPreview(); _rowKey = _editKey = "";
                _vtol.Visibility = _vtolAuto.Visibility = _vtolNote.Visibility = _sweepNote.Visibility = Visibility.Collapsed;
                return;
            }
            if (_mirror.IsChecked != _ed.Mirror) _mirror.IsChecked = _ed.Mirror;
            UpdateLaunchMode();
            if (_ed.PooledBuoys) _ed.MaxBuoyTypes = Builder.MaxBuoyTypes(_sheet, _ed);
            DrawVtol();
            DrawSweep();
            DrawRow();
            DrawCloseUp();
            var w = _ed.Weigh();
            var lim = _ed.Limit;
            string limWord = !lim.VtolType ? "max takeoff" : lim.IsVertical ? "vertical takeoff" : "short takeoff";
            // the bar shows the fuel, the line under it the takeoff weight against the limit in force
            int pct = Math.Max(0, Math.Min(100, _ed.FuelPct));
            _fuelFull.Width = new GridLength(Math.Max(0.001f, pct), GridUnitType.Star);
            _fuelEmpty.Width = new GridLength(Math.Max(0.001f, 100 - pct), GridUnitType.Star);
            FitFuelCaption(Editor.FuelCaption(w));
            var (line, level) = Editor.TakeoffLine(w, limWord);
            _weightText.Text = line;
            _weightText.Foreground = level == 2 ? WarnBrush : level == 1 ? Amber : TextBrush;
            string tip = WeightTip(lim, w);
            if (tip != _weightTip) { _weightTip = tip; _weightHost.ToolTip = tip; _weightText.ToolTip = tip; }
            DrawFuel();
            var blockers = _ed.Blockers();
            var sq = CurrentSquadron;
            bool can = blockers.Count == 0 && sq != null && sq.Numbers > 0;
            _ready.IsEnabled = can; _launch.IsEnabled = can;
            SyncCount(sq, can);
            // a fuel button's own result in its color; a red one (over the limit / too heavy) also in front of the blockers,
            // it names the excess itself
            bool fuelMsg = _message.Length > 0 && _messageBrush != null && ReferenceEquals(_brushFor, _message);
            if (fuelMsg && (blockers.Count == 0 || ReferenceEquals(_messageBrush, WarnBrush))) SetStatus(_message, _messageBrush);
            else if (blockers.Count > 0) SetStatus(blockers[0] + (blockers.Count > 1 ? "  (+" + (blockers.Count - 1) + " more)" : ""), WarnBrush);
            else if (_message.Length > 0) SetStatus(_message, ReferenceEquals(_okFor, _message) ? TextBrush : WarnBrush);
            else if (sq != null && sq.Numbers < 1) SetStatus("No aircraft of this squadron on board: the loadout can be prepared and saved, not readied.", MutedBrush);
            else
            {
                var notes = _ed.Notes();
                var st = _sel.Length > 0 ? _sheet.Find(_sel) : null;
                var by = st == null ? new List<string>() : BlockedOf(st);
                var fw = _ed.FuelWarning;   // below 80% a note, below 60% yellow, below 40% red
                string trouble = LoadoutTrouble.For(_type?._fileName);   // a saved loadout of this type that launches unarmed
                if (by.Count > 0) SetStatus((MergedItem(st.Id)?.Short ?? st.Short) + " is blocked by " + string.Join(", ", by.Select(id => _sheet.Find(id)?.Short ?? id)) + ": a store here clears it.", WarnBrush);
                else if (trouble != null) SetStatus(trouble, WarnBrush);
                else if (fw.Level != FuelLevel.None)
                    SetStatus(fw.Text + (notes.Count > 0 ? " · " + notes[0] + (notes.Count > 1 ? "  (+" + (notes.Count - 1) + " more)" : "") : ""),
                              fw.Level == FuelLevel.Note && notes.Count > 0 ? WarnBrush : FuelBrush(fw.Level));
                else if (notes.Count > 0) SetStatus(notes[0] + (notes.Count > 1 ? "  (+" + (notes.Count - 1) + " more)" : ""), WarnBrush);
                else SetStatus("Hover for full names; right-click a weapon or station for its reference sheet.", MutedBrush);
            }
        }

        /// 2.0.3: the swing-wing line - where the loadout's stores hold the wings, shown only then (the squares of those stations
        /// get an amber corner in DrawRow).
        void DrawSweep()
        {
            var h = _ed.SweepHold;
            var vis = h.Held ? Visibility.Visible : Visibility.Collapsed;
            if (_sweepNote.Visibility != vis) _sweepNote.Visibility = vis;
            if (!h.Held) return;
            if (_sweepNote.Text != h.Text) _sweepNote.Text = h.Text;
            if (h.Tip != _sweepTip) { _sweepTip = h.Tip; _sweepNote.ToolTip = h.Tip; }
        }

        /// The "VTOL launch" box, its "auto" button and the VTOL notice line (shown for VTOL types only).
        void DrawVtol()
        {
            bool show = _ed.VtolType;
            var vis = show ? Visibility.Visible : Visibility.Collapsed;
            if (_vtol.Visibility != vis) _vtol.Visibility = vis;
            if (_vtolNote.Visibility != vis) _vtolNote.Visibility = vis;
            var autoVis = show && _ed.VtolMode != VtolMode.Auto ? Visibility.Visible : Visibility.Collapsed;
            if (_vtolAuto.Visibility != autoVis) _vtolAuto.Visibility = autoVis;
            if (!show) return;
            bool isChecked = _ed.VtolChecked;
            if (_vtol.IsChecked != isChecked) _vtol.IsChecked = isChecked;   // inside Guarded: the box's own handler does nothing
            string label = _ed.VtolMode == VtolMode.Auto ? "VTOL launch (auto)" : "VTOL launch";
            if (!(_vtol.Content is string cur) || cur != label) _vtol.Content = label;
            double vto = _sheet.VerticalTakeoffKg;
            string tip = (vto > 0
                    ? "Checked: the aircraft takes off vertically from a helicopter / VTOL spot (several can launch at once) when the deck has one for it and the takeoff weight is within the vertical takeoff limit of " + Rules.Kg(vto) + "; otherwise it launches as the deck normally does (never blocked)."
                    : "Checked: the aircraft takes off vertically from a helicopter / VTOL spot (several can launch at once) when the deck has one for it. No vertical takeoff limit is known for this aircraft: auto never checks it, and checked by hand the short takeoff limit is held.")
                + " The setting is saved with the loadout. In auto the box follows the takeoff weight; a click fixes it, \"auto\" lets it follow the weight again.";
            if (tip != _vtolTip) { _vtolTip = tip; _vtol.ToolTip = tip; }
            string note = _ed.VtolNotice;   // says what will happen (+ the fuel cost of a vertical takeoff)
            if (_vtolNote.Text != note) _vtolNote.Text = note;
            _vtolNote.Foreground = _ed.LaunchesVertically ? TextBrush : vto <= 0 ? MutedBrush : Amber;
        }
    }
}
