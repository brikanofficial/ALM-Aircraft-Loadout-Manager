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
    /// The compact Loadout tab of one flight deck: header (aircraft, squadron, loadout, year; VTOL launch, Mirror,
    /// Save), the caption, ONE row of station squares in strict left -> center -> right order as seen from the rear (side slots under
    /// their pylon, the Bay square at the fuselage center with the Buoys square under it), the one-line editor of the selected
    /// station, the status line, the VTOL notice and the footer (fuel, weight bar, Ready, Launch). Sized for the Unit Status
    /// window's minimum width (540 px; the default is 980 x 660). Bay and sonobuoys are edited in the internal stores editor.
    internal sealed partial class LoadoutView
    {
        // the row is a grid of full-size squares 42 x 38 at a 47 px pitch (Core.RowGrid): mains on
        // top, side slots in the next row(s), one outline per multi-station pylon
        const float MainW = 42, MainH = 38, RowH = 2 * 42 + 4;
        internal static readonly Brush OutlineBrush = new SolidColorBrush(Color.FromRgb(106, 109, 114));
        internal static readonly Brush OutlineOn = new SolidColorBrush(Color.FromRgb(201, 203, 207));
        internal static readonly Brush OutlineFill = new SolidColorBrush(Color.FromArgb(10, 255, 255, 255));
        internal static readonly Brush TagBg = new SolidColorBrush(Color.FromRgb(31, 32, 35));
        internal static readonly Brush TagBorder = new SolidColorBrush(Color.FromRgb(138, 141, 146));
        internal static readonly Brush WarnBrush = new SolidColorBrush(Color.FromRgb(224, 137, 126));
        internal static readonly Brush MutedBrush = new SolidColorBrush(Color.FromRgb(158, 161, 166));
        internal static readonly Brush DimBrush = new SolidColorBrush(Color.FromRgb(111, 115, 120));
        internal static readonly Brush Red = new SolidColorBrush(Color.FromRgb(196, 72, 59));
        internal static readonly Brush Amber = new SolidColorBrush(Color.FromRgb(213, 168, 118));
        internal static readonly Brush Light = new SolidColorBrush(Color.FromRgb(255, 255, 255));
        internal static readonly Brush DashGray = new SolidColorBrush(Color.FromRgb(90, 93, 98));
        internal static readonly Brush BoxBg = new SolidColorBrush(Color.FromRgb(43, 45, 49));
        internal static readonly Brush BoxSel = new SolidColorBrush(Color.FromRgb(58, 61, 65));
        internal static readonly Brush LineBg = new SolidColorBrush(Color.FromRgb(38, 40, 44));
        internal static readonly Brush PopBg = new SolidColorBrush(Color.FromRgb(31, 32, 35));
        internal static readonly Brush PopBorder = new SolidColorBrush(Color.FromRgb(74, 77, 82));
        // the store page's family label - darker than the buttons, a quiet border, no hover change
        internal static readonly Brush LabelBg = new SolidColorBrush(Color.FromRgb(30, 31, 34));
        internal static readonly Brush LabelBorder = new SolidColorBrush(Color.FromRgb(52, 54, 58));
        // close-up left column: two 62 px side boxes side by side with a 6 px gap (mock F18SideSlots) + 2 x 6 px padding + 1 px border
        const float BoxW = 62, BoxH = 72, SideGap = 6, LeftCol = 2 * BoxW + SideGap + 12 + 1;
        static Brush _hatch;
        // the red crosshatch over a loaded square whose store the hovered pick would clear as a side effect
        internal static readonly Brush DoomBrush = new SolidColorBrush(Color.FromArgb(225, 240, 70, 55));
        const string RefHint = " · right-click: reference sheet";
        // the permanent red crosshatch of a crossed-out pick control (lighter than the hover hatch: the label stays
        // readable) and its edge; the yellow of the fuel warning
        internal static readonly Brush CrossBrush = new SolidColorBrush(Color.FromArgb(150, 240, 70, 55));
        internal static readonly Brush CrossEdge = new SolidColorBrush(Color.FromArgb(230, 240, 70, 55));
        internal static readonly Brush FuelYellow = new SolidColorBrush(Color.FromRgb(230, 196, 84));
        /// One click gate for the session (every deck's tab and the internal stores window)
        internal static readonly PickClicks Clicks = new PickClicks();
        static readonly List<string> NoBlockers = new List<string>();

        sealed class Template { public string Label; public StockPreset Stock; public LoadoutDef Saved; }

        public readonly FlightDeckViewModel Model;
        public Grid Root { get; }

        readonly Dictionary<string, Editor> _editors = new Dictionary<string, Editor>(StringComparer.OrdinalIgnoreCase);
        readonly ChoicePicker<VehicleTypeOnBoard> _aircraft;
        readonly ChoicePicker<Squadron> _squadron;
        readonly ChoicePicker<Template> _template;
        readonly CheckBox _mirror, _vtol;
        // the tab's own aircraft count "[-] n / max [+]" (Core/OrderCount): what Ready and Launch order. The header row: three
        // star columns for the pickers, then the count and the right group at their own size (FitHeader sets the minimum widths)
        readonly OrderCount _count = new OrderCount();
        readonly Button _less, _more;
        readonly TextBlock _countText;
        readonly Border _countHost;
        readonly StackPanel _headRight;
        readonly Grid _header;
        readonly ColumnDefinition _colAircraft, _colSquadron, _colTemplate;
        bool _tipCan;   // the Ready / Launch tooltips were last written for this state (and for _count.N)
        readonly Button _vtolAuto, _save, _fuelVtol, _fuelMax;
        readonly TextBlock _vtolNote, _sweepNote, _status, _weightText, _fuelStep, _fuelCaption, _capProbe;
        WingSweepHold _hold;   // 2.0.3: where the picks hold a swing wing (DrawRow marks the squares, DrawSweep writes the line)
        string _sweepTip = "";
        string _capFull; float _capRoom = -1; bool _capOff;   // what the fuel caption was last fitted for (FitFuelCaption)
        // the footer bar shows FUEL (blue, to the fuel fraction, "<fuel kg> / <max> kg fuel"); the takeoff
        // weight is the text line under it (normal / amber within 2% of the limit / red over it)
        readonly Grid _fuelBar = new Grid { Height = 20, VerticalAlignment = VerticalAlignment.Center };
        readonly ColumnDefinition _fuelFull = new ColumnDefinition(), _fuelEmpty = new ColumnDefinition();
        readonly Grid _weightHost;
        internal static readonly Brush FuelBlue = new SolidColorBrush(Color.FromRgb(62, 118, 178));
        internal static readonly Brush StoresFill = new SolidColorBrush(Color.FromRgb(52, 49, 44));
        internal static readonly Brush StoresHover = new SolidColorBrush(Color.FromRgb(66, 61, 53));
        const string StoresSel = "stores";
        readonly Button _ready, _launch;
        readonly Grid _rowHost = new Grid { ClipToBounds = true, Height = RowH };
        readonly ScrollViewer _rowScroll;
        readonly Canvas _row = new Canvas { Height = RowH };
        readonly Button _left, _right;
        readonly ContentControl _edit = new ContentControl { HorizontalContentAlignment = HorizontalAlignment.Stretch, VerticalContentAlignment = VerticalAlignment.Stretch };
        readonly ContentControl _saveHost = new ContentControl { HorizontalContentAlignment = HorizontalAlignment.Stretch };
        // hover tag following the mouse and the status line's own text while nothing is hovered
        readonly Canvas _tagLayer = new Canvas { IsHitTestVisible = false };
        readonly Border _tag = new Border { Visibility = Visibility.Collapsed, IsHitTestVisible = false, Padding = new Thickness(6, 2, 6, 2), BorderThickness = new Thickness(1) };
        readonly TextBlock _tagText = new TextBlock { FontSize = 11, TextWrapping = TextWrapping.NoWrap };
        string _statusText = ""; Brush _statusBrush; bool _hovering;
        string _cat = "";   // close-up: "" = weapon types page, else the type whose stores are shown
        // hover preview: a hidden overlay per drawn square (the stations it shows; row or close-up), the pick control
        // previewed now, the control just clicked (no preview again until the mouse leaves it) and the stations it would clear
        readonly List<(List<string> Ids, UIElement Overlay, bool Row)> _dooms = new List<(List<string>, UIElement, bool)>();
        object _previewOwner, _previewDone;
        List<string> _previewIds = new List<string>();
        readonly Grid _popLayer = new Grid { IsHitTestVisible = true };
        readonly TextBox _saveName;
        readonly InternalStoresPanel _stores;
        readonly Dictionary<string, double> _fuelFactors = new Dictionary<string, double>(StringComparer.OrdinalIgnoreCase);

        VehicleTypeOnBoard _type; Sheet _sheet; Editor _ed;
        readonly FollowSelection<VehicleTypeOnBoard> _follow = new FollowSelection<VehicleTypeOnBoard>();
        List<VehicleTypeOnBoard> _lastTypes = new List<VehicleTypeOnBoard>();   // the list of the last refresh (NextAfter)
        bool _busy, _saving; string _message = ""; int _year0; string _sel = "";
        // the color of a fuel button's message (only while _message is still that message: _brushFor is the same string)
        string _brushFor; Brush _messageBrush;
        // a message that reports success (saved, readying, launch ordered): set where it is made, so its color never depends
        // on how the text starts; like _brushFor it holds only while _message is still that same string
        string _okFor;
        string _rowKey = "", _editKey = ""; double _rowWidth;
        int _vtolSpots = -1; string _vtolTip = "", _weightTip = "";
        // the deck's launch mode for the loadout being edited, asked again when deck / type / loadout name change
        string _launchKey = ""; LaunchMode _launchMode = LaunchMode.Unknown; string _deckRefusal = "";
        readonly Dictionary<string, string> _launchLogged = new Dictionary<string, string>(StringComparer.Ordinal);

        public LoadoutView(FlightDeckViewModel vm)
        {
            Model = vm;
            _aircraft = new ChoicePicker<VehicleTypeOnBoard>(Array.Empty<(string, VehicleTypeOnBoard)>());
            _squadron = new ChoicePicker<Squadron>(Array.Empty<(string, Squadron)>());
            _template = new ChoicePicker<Template>(Array.Empty<(string, Template)>());
            foreach (var c in new[] { _aircraft.Control, _squadron.Control, _template.Control }) { Compact(c); c.HorizontalAlignment = HorizontalAlignment.Stretch; }
            _aircraft.Control.SelectionChanged += (_, _) => Guarded(() => { if (_aircraft.TryGetValue(out var v) && v != _type) SelectType(v, true); });
            _squadron.Control.SelectionChanged += (_, _) => Guarded(() => { if (_squadron.TryGetValue(out var s)) SelectSquadron(s, true); });
            _template.Control.SelectionChanged += (_, _) => Guarded(() => { if (_template.TryGetValue(out var t)) ApplyTemplate(t); });
            WithTooltip(_aircraft.Control, "Aircraft type on this deck");
            WithTooltip(_squadron.Control, "Squadron (its nation decides nation-specific stores)");
            WithTooltip(_template.Control, "Start from a stock loadout or a saved one; \"Custom\" = changed by hand");

            _mirror = Check("Mirror", true, on => Guarded(() => { if (_ed != null) _ed.Mirror = on; }));
            WithTooltip(_mirror, "Mirror left and right: picks, versions and counts go to the mirror station too, with the mirrored rack arrangement.");
            _vtol = Check("VTOL launch (auto)", false, _ => Guarded(() => { if (_ed == null) return; _ed.ToggleVtol(); FillTemplates(); }));
            _vtol.Visibility = Visibility.Collapsed;
            _vtolAuto = Button("auto", () => Guarded(() => { if (_ed == null) return; _ed.AutoVtol(); FillTemplates(); }));
            Lean(_vtolAuto, 20); _vtolAuto.FontSize = 11; _vtolAuto.Visibility = Visibility.Collapsed;
            WithTooltip(_vtolAuto, "Let the VTOL launch box follow the takeoff weight again.");
            _save = Button("Save", () => Guarded(() => { _saving = !_saving; _editKey = ""; }));
            Lean(_save, 22);
            WithTooltip(_save, "Save the loadout under a name (it then appears in the loadout list of this aircraft type).");
            _mirror.VerticalAlignment = VerticalAlignment.Center; _mirror.Margin = new Thickness(0, 0, 8, 0);
            // the VTOL launch box and its "auto" button are in the footer, between the fuel bar and Ready (see `foot` below)
            _vtol.VerticalAlignment = VerticalAlignment.Center; _vtol.Margin = new Thickness(6, 0, 6, 0); _vtolAuto.Margin = new Thickness(0);

            _less = Button("−", () => Guarded(() => { if (_count.Step(-1)) ShowCount(); }));
            _more = Button("+", () => Guarded(() => { if (_count.Step(1)) ShowCount(); }));
            foreach (var b in new[] { _less, _more }) { Lean(b, 20); b.Width = 18; b.MinWidth = 0; b.Padding = new Thickness(0); b.IsEnabled = false; }
            _countText = Small("0 / 0", TextBrush); _countText.MinWidth = 38; _countText.TextAlignment = TextAlignment.Center; _countText.VerticalAlignment = VerticalAlignment.Center;
            _countText.Margin = new Thickness(2, 0, 2, 0);
            var countRow = new StackPanel { Orientation = Orientation.Horizontal, VerticalAlignment = VerticalAlignment.Center };
            countRow.Children.Add(_less); countRow.Children.Add(_countText); countRow.Children.Add(_more);
            _countHost = new Border { Background = Brushes.Transparent, Child = countRow, VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(HeaderRow.CountMarginLeft, 0, HeaderRow.CountMarginRight, 0) };
            WithTooltip(_countHost, "Aircraft that Ready and Launch order with this loadout: n / available.\n"
                + "Available: the selected squadron's aircraft in the hangar that are not ordered yet (at most as many as the deck parks at once).\n"
                + "An order takes its aircraft off at once; each counts again when its post-flight time on the Flight Deck tab has run out, or when its order is canceled.");

            // the three pickers share the width between the left edge and the count (star columns, weights 3 : 4 : 4); the count
            // and the right group (Mirror, Save) keep their own size
            _headRight = new StackPanel { Orientation = Orientation.Horizontal, VerticalAlignment = VerticalAlignment.Center };
            _headRight.Children.Add(_mirror); _headRight.Children.Add(_save);
            var header = _header = new Grid { Height = 26 };
            _colAircraft = new ColumnDefinition { Width = new GridLength(HeaderRow.AircraftWeight, GridUnitType.Star) };
            _colSquadron = new ColumnDefinition { Width = new GridLength(HeaderRow.SquadronWeight, GridUnitType.Star) };
            _colTemplate = new ColumnDefinition { Width = new GridLength(HeaderRow.LoadoutWeight, GridUnitType.Star) };
            header.ColumnDefinitions.Add(_colAircraft); header.ColumnDefinitions.Add(_colSquadron); header.ColumnDefinitions.Add(_colTemplate);
            header.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            header.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            var cells = new FrameworkElement[] { _aircraft.Control, _squadron.Control, _template.Control, _countHost, _headRight };
            for (int i = 0; i < cells.Length; i++) { Grid.SetColumn(cells[i], i); header.Children.Add(cells[i]); }

            var caption = new Grid { Height = 14 };
            foreach (var (text, align) in new[] { ("Left wing", HorizontalAlignment.Left), ("seen from the rear · center", HorizontalAlignment.Center), ("Right wing", HorizontalAlignment.Right) })
            {
                var t = Small(text, MutedBrush); t.FontSize = 10; t.HorizontalAlignment = align; caption.Children.Add(t);
            }

            _rowScroll = new ScrollViewer { HorizontalScrollBarVisibility = ScrollBarVisibility.Hidden, VerticalScrollBarVisibility = ScrollBarVisibility.Disabled, Content = _row };
            _left = Button("‹", () => Guarded(() => _rowScroll.ScrollToHorizontalOffset(Math.Max(0, _rowScroll.HorizontalOffset - 120))));
            _right = Button("›", () => Guarded(() => _rowScroll.ScrollToHorizontalOffset(_rowScroll.HorizontalOffset + 120)));
            foreach (var b in new[] { _left, _right }) { Lean(b, MainH); b.Width = 16; b.MinWidth = 0; b.Padding = new Thickness(0); b.VerticalAlignment = VerticalAlignment.Top; b.Visibility = Visibility.Collapsed; }
            _right.HorizontalAlignment = HorizontalAlignment.Right; _left.HorizontalAlignment = HorizontalAlignment.Left;
            _rowHost.Children.Add(_rowScroll); _rowHost.Children.Add(_left); _rowHost.Children.Add(_right);
            _rowHost.SizeChanged += (_, e) => Guarded(() => { if (Math.Abs(e.NewSize.Width - _rowWidth) > 2) { _rowWidth = e.NewSize.Width; _rowKey = ""; } });

            var body = new Grid { Margin = new Thickness(0, 6, 0, 0) };
            body.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            body.RowDefinitions.Add(new RowDefinition { Height = new GridLength(1, GridUnitType.Star) });
            body.Children.Add(_saveHost);
            Grid.SetRow(_edit, 1); body.Children.Add(_edit);
            _tag.Background = TagBg; _tag.BorderBrush = TagBorder; _tagText.Foreground = Light; _tag.Child = _tagText;
            _tagLayer.Children.Add(_tag);
            _saveName = Entry("");
            _saveName.GotKeyboardFocus += (_, _) => LoadoutTab.TypingOn(_saveName);
            _saveName.LostKeyboardFocus += (_, _) => LoadoutTab.TypingOff(_saveName);

            _status = Small("", MutedBrush); _status.TextTrimming = TextTrimming.CharacterEllipsis; _status.Margin = new Thickness(0, 4, 0, 0); _status.MinHeight = 15;
            _vtolNote = Small("", MutedBrush); _vtolNote.TextTrimming = TextTrimming.CharacterEllipsis; _vtolNote.Visibility = Visibility.Collapsed;
            _sweepNote = Small("", Amber); _sweepNote.TextTrimming = TextTrimming.CharacterEllipsis; _sweepNote.Visibility = Visibility.Collapsed;

            // footer: fuel, weight bar "N / limit kg <max takeoff | short takeoff | vertical>", Ready, Launch. The fuel
            // buttons are "V" with a double underline (the most fuel for a vertical takeoff; VTOL types only) and ">" with an arrow
            // under it (the most fuel the takeoff limit in force allows); the readout takes the fuel warning's color, the mouse wheel
            // over it steps 5%
            _fuelStep = Small("100%", TextBrush); _fuelStep.Width = 34; _fuelStep.TextAlignment = TextAlignment.Center; _fuelStep.VerticalAlignment = VerticalAlignment.Center;
            var readout = new Border { Background = Brushes.Transparent, Child = _fuelStep, VerticalAlignment = VerticalAlignment.Center };
            readout.MouseWheel += (_, a) =>
            {
                a.Handled = true;
                Guarded(() => { if (_ed == null) return; _ed.FuelPct = Math.Max(Editor.MinFuelPct, Math.Min(100, _ed.FuelPct + (a.Delta > 0 ? 5 : -5))); _message = ""; FillTemplates(); });
            };
            WithTooltip(readout, "Fuel on board at takeoff. Less fuel brings the takeoff weight down. Mouse wheel: 5% steps.");
            _fuelVtol = FuelButton(FuelMark(true), () => Guarded(FuelVtol));
            _fuelMax = FuelButton(FuelMark(false), () => Guarded(FuelMax));
            _fuelVtol.Visibility = Visibility.Collapsed;
            var fuel = new StackPanel { Orientation = Orientation.Horizontal, VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(0, 0, 6, 0) };
            var fl = Small("Fuel", MutedBrush); fl.VerticalAlignment = VerticalAlignment.Center; fl.Margin = new Thickness(0, 0, 2, 0);
            fuel.Children.Add(fl); fuel.Children.Add(readout); fuel.Children.Add(_fuelVtol); fuel.Children.Add(_fuelMax);
            // the bar is drawn by hand (the game's ProgressBar style is red): a dark track, the blue fill to the fuel fraction,
            // the caption "<fuel kg> / <max> kg fuel" on it; the weight line under it
            _fuelFull.Width = new GridLength(0.001f, GridUnitType.Star); _fuelEmpty.Width = new GridLength(1, GridUnitType.Star);
            _fuelBar.ColumnDefinitions.Add(_fuelFull); _fuelBar.ColumnDefinitions.Add(_fuelEmpty);
            var track = new Border { Background = BoxBg, BorderBrush = PopBorder, BorderThickness = new Thickness(1) };
            Grid.SetColumnSpan(track, 2); _fuelBar.Children.Add(track);
            _fuelBar.Children.Add(new Border { Background = FuelBlue, Margin = new Thickness(1) });
            _fuelCaption = Small("", Light); _fuelCaption.HorizontalAlignment = HorizontalAlignment.Center; _fuelCaption.VerticalAlignment = VerticalAlignment.Center; _fuelCaption.IsHitTestVisible = false;
            Grid.SetColumnSpan(_fuelCaption, 2); _fuelBar.Children.Add(_fuelCaption);
            // an unseen twin of the caption, to measure its shorter forms (FitFuelCaption)
            _capProbe = Small("", Light); _capProbe.Opacity = 0; _capProbe.IsHitTestVisible = false; _capProbe.HorizontalAlignment = HorizontalAlignment.Left; _capProbe.VerticalAlignment = VerticalAlignment.Center;
            Grid.SetColumnSpan(_capProbe, 2); _fuelBar.Children.Add(_capProbe);
            _fuelBar.MouseWheel += (_, a) =>
            {
                a.Handled = true;
                Guarded(() => { if (_ed == null) return; _ed.FuelPct = Math.Max(Editor.MinFuelPct, Math.Min(100, _ed.FuelPct + (a.Delta > 0 ? 5 : -5))); _message = ""; FillTemplates(); });
            };
            _weightText = Small("", TextBrush); _weightText.HorizontalAlignment = HorizontalAlignment.Left; _weightText.TextTrimming = TextTrimming.CharacterEllipsis; _weightText.Margin = new Thickness(0, 2, 0, 0);
            _weightHost = new Grid { Background = Brushes.Transparent, VerticalAlignment = VerticalAlignment.Center };
            _weightHost.Children.Add(_fuelBar);
            _ready = Button("Ready", () => Guarded(() => Order(false)), primary: true);
            _launch = Button("Launch", () => Guarded(() => Order(true)), primary: true);
            foreach (var b in new[] { _ready, _launch }) { Lean(b, 24); b.Width = 56; b.MinWidth = 0; b.Margin = new Thickness(6, 0, 0, 0); }
            // fuel | bar | VTOL launch box, "auto" (VTOL types only: DrawVtol shows them) | Ready | Launch; under it the weight line
            var vtolBox = new StackPanel { Orientation = Orientation.Horizontal, VerticalAlignment = VerticalAlignment.Center };
            vtolBox.Children.Add(_vtol); vtolBox.Children.Add(_vtolAuto);
            var foot = new Grid { Margin = new Thickness(0, 4, 0, 0) };
            foot.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            foot.ColumnDefinitions.Add(new ColumnDefinition { Width = new GridLength(1, GridUnitType.Star) });
            foot.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            foot.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            foot.ColumnDefinitions.Add(new ColumnDefinition { Width = GridLength.Auto });
            foot.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            foot.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            foot.Children.Add(fuel);
            Grid.SetColumn(_weightHost, 1); foot.Children.Add(_weightHost);
            Grid.SetColumn(vtolBox, 2); foot.Children.Add(vtolBox);
            Grid.SetColumn(_ready, 3); foot.Children.Add(_ready);
            Grid.SetColumn(_launch, 4); foot.Children.Add(_launch);
            Grid.SetRow(_weightText, 1); Grid.SetColumn(_weightText, 1); Grid.SetColumnSpan(_weightText, 4); foot.Children.Add(_weightText);   // the weight line under the bar, to the right edge
            _fuelBar.SizeChanged += (_, _) => { if (_capFull != null) FitFuelCaption(_capFull); };   // the bar got another width: the caption is fitted again
            var divider = new Border { Height = 1, Background = PopBorder, Margin = new Thickness(0, 4, 0, 0) };

            var top = Stack(header, caption, _rowHost);
            var bottom = Stack(_status, _vtolNote, _sweepNote, divider, foot);
            Root = FillPanel("AlmLoadout", 6, top, body, bottom, 0);   // the close-up takes the remaining height (resizable window)
            Root.Children.Add(_popLayer);   // popups (store lists of the pod line) live here
            Grid.SetRowSpan(_popLayer, 3);
            Root.Children.Add(_tagLayer);   // the hover tag, over everything
            Grid.SetRowSpan(_tagLayer, 3);
            // the minimum widths of the pickers follow the room the row has (the tab's width less the count and the right group)
            _header.SizeChanged += (_, _) => FitHeader(); _headRight.SizeChanged += (_, _) => FitHeader(); _countHost.SizeChanged += (_, _) => FitHeader();
            // any text input inside the tab turns the game's hotkeys off while it has the keyboard (see LoadoutTab.TypingOn)
            Root.GotKeyboardFocus += (_, e) => { var box = LoadoutTab.TextInputOf(e.NewFocus, Root); if (box != null) LoadoutTab.TypingOn(box); };
            Root.LostKeyboardFocus += (_, e) => { if (LoadoutTab.TextInputOf(e.NewFocus, Root) == null) LoadoutTab.TypingOff(null); };
            _stores = new InternalStoresPanel(this);
            Guarded(SyncFromFlightDeck);
        }

        // ------------------------------------------------------------------ small builders

        internal static TextBlock Small(string text, Brush brush)
        {
            var t = Text(text);
            t.FontSize = 11; t.Foreground = brush; t.TextWrapping = TextWrapping.NoWrap;
            return t;
        }

        internal static void Lean(Control b, float height)
        {
            b.Height = height; b.MinHeight = 0; b.Padding = new Thickness(7, 0, 7, 0); b.Margin = new Thickness(0); b.VerticalAlignment = VerticalAlignment.Center;
        }

        static void Compact(ComboBox c)
        {
            c.Height = 22; c.MinHeight = 0; c.MinWidth = 0; c.FontSize = 12; c.Margin = new Thickness(0, 0, 4, 0); c.Padding = new Thickness(4, 0, 4, 0);
            c.VerticalAlignment = VerticalAlignment.Center;
        }

        /// The pickers stretch (star columns). Their minimum widths are 180 / 110 / 140 (in a narrow tab 112 / 72 / 88)
        /// while those fit between the left edge and the count; when even the narrow ones do not fit
        /// (a very narrow tab) there is no minimum: the pickers shrink and nothing is pushed out of the tab.
        void FitHeader()
        {
            try
            {
                float all = _header.ActualWidth;
                if (all <= 0) return;
                var (a, q, t) = HeaderRow.Minimums(all - _headRight.ActualWidth - _countHost.ActualWidth - HeaderRow.CountMarginLeft - HeaderRow.CountMarginRight);
                if (_colAircraft.MinWidth != a) _colAircraft.MinWidth = a;
                if (_colSquadron.MinWidth != q) _colSquadron.MinWidth = q;
                if (_colTemplate.MinWidth != t) _colTemplate.MinWidth = t;
            }
            catch (Exception ex) { Alm.Entry.Error("Loadout tab header", ex); }
        }

        /// On a VTOL type the fuel bar shares its row with the VTOL launch box and can be too narrow for "<fuel> / <max> kg fuel":
        /// the caption then drops the word, then the unit (Core.FuelCaptionFit, from the measured widths of the three forms) instead of
        /// being clipped; the full caption is back as soon as it fits. Measured and written only when the caption or the bar's width changed.
        void FitFuelCaption(string full)
        {
            float room = _fuelBar.ActualWidth - CaptionPad;
            if (full == _capFull && room == _capRoom) return;
            _capFull = full; _capRoom = room;
            int form = 0;
            try
            {
                if (!_capOff && _fuelBar.ActualWidth > 0)   // before the first layout there is nothing to measure against: the full caption
                {
                    float w0 = TextWidth(full);
                    if (w0 > room) form = FuelCaptionFit.Pick(room, w0, TextWidth(FuelCaptionFit.Form(full, 1)), TextWidth(FuelCaptionFit.Form(full, 2)));
                }
            }
            catch (Exception ex) { _capOff = true; form = 0; Alm.Entry.Error("Loadout tab fuel caption (the full caption is shown from now on)", ex); }
            string text = FuelCaptionFit.Form(full, form);
            if (_fuelCaption.Text != text) _fuelCaption.Text = text;
        }
        const float CaptionPad = 6;   // the caption keeps 3 px from each end of the bar

        float TextWidth(string text)
        {
            _capProbe.Text = text;
            _capProbe.Measure(new Size(float.PositiveInfinity, float.PositiveInfinity));
            return _capProbe.DesiredSize.Width;
        }

        /// The count follows the deck on every refresh (aircraft ordered, aircraft back in the hangar, another squadron); the
        /// controls and the Ready / Launch tooltips are written only when a value changed.
        void SyncCount(Squadron sq, bool can)
        {
            int max = sq == null ? 0 : OrderCount.MaxFor(sq.Numbers, Model.FlightDeck != null ? Model.FlightDeck.DeckParkSlots : 1);
            bool changed = _count.Sync(sq, max);
            if (!changed && can == _tipCan) return;
            _tipCan = can;
            if (changed) ShowCount(); else ShowOrderTips();
        }

        void ShowCount()
        {
            _countText.Text = _count.N.ToString(CultureInfo.InvariantCulture) + " / " + _count.Max.ToString(CultureInfo.InvariantCulture);
            _less.IsEnabled = _count.CanLess; _more.IsEnabled = _count.CanMore;
            ShowOrderTips();
        }

        void ShowOrderTips()
        {
            string n = _count.N.ToString(CultureInfo.InvariantCulture);
            _ready.ToolTip = _tipCan ? "Ready " + n + " aircraft" : null; _launch.ToolTip = _tipCan ? "Launch " + n + " aircraft" : null;
        }

        /// Diagonal hatch for blocked squares.
        internal static Brush Hatch
        {
            get
            {
                if (_hatch != null) return _hatch;
                try
                {
                    var b = new LinearGradientBrush { StartPoint = new Point(0, 0), EndPoint = new Point(6, 6), MappingMode = BrushMappingMode.Absolute, SpreadMethod = GradientSpreadMethod.Repeat };
                    b.GradientStops.Add(new GradientStop { Color = Color.FromRgb(43, 45, 49), Offset = 0f });
                    b.GradientStops.Add(new GradientStop { Color = Color.FromRgb(43, 45, 49), Offset = 0.5f });
                    b.GradientStops.Add(new GradientStop { Color = Color.FromRgb(60, 62, 67), Offset = 0.5f });
                    b.GradientStops.Add(new GradientStop { Color = Color.FromRgb(60, 62, 67), Offset = 1f });
                    _hatch = b;
                }
                catch (Exception ex) { Alm.Entry.Error("Hatch brush", ex); _hatch = new SolidColorBrush(Color.FromRgb(55, 57, 61)); }
                return _hatch;
            }
        }

        internal void Guarded(Action change)
        {
            if (_busy) return;
            _busy = true;
            try { change(); Redraw(); }
            catch (Exception ex) { Alm.Entry.Error("Loadout tab", ex); _message = "Internal error, see the log."; }
            finally { _busy = false; EndOpen(); }
        }

        // ---- opening an aircraft - Keel's activity journal (a scope from the selection to the end of its redraw) and a log line
        // with the time it took, the first time each aircraft is opened in the session (with the time its sheet took to read)
        IDisposable _openScope, _applyScope; System.Diagnostics.Stopwatch _openWatch; string _openWho = "";
        static readonly HashSet<string> OpenLogged = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        void BeginOpen(VehicleTypeOnBoard v)
        {
            EndOpen();
            if (v == null) return;
            string name = string.IsNullOrEmpty(v.DisplayName) ? v._fileName : v.DisplayName;
            _openWho = name + " (" + v._fileName + ")";
            _openWatch = OpenLogged.Contains(v._fileName ?? "") ? null : System.Diagnostics.Stopwatch.StartNew();
            _openScope = Activity.Begin(AlmActivityKind.UiInput, "open loadout: " + _openWho);
        }

        void EndOpen()
        {
            var apply = _applyScope; _applyScope = null;
            apply?.Dispose();
            var scope = _openScope; _openScope = null;
            var w = _openWatch; _openWatch = null;
            if (w != null && _type != null && OpenLogged.Add(_type._fileName ?? ""))
                Alm.Entry.Info("Loadout tab: " + _openWho + " opened in " + w.Elapsed.TotalMilliseconds.ToString("0", CultureInfo.InvariantCulture) + " ms (first time this session; sheet "
                    + (_sheet == null ? "none" : Catalog.HowLoaded(_type._fileName)) + ").");
            scope?.Dispose();
        }

        internal static string Pts(double p) => p.ToString(p < 10 ? "0.##" : "0.#", CultureInfo.InvariantCulture);
        // ------------------------------------------------------------------ selection (aircraft, squadron, templates)

        public void Refresh() => Guarded(SyncFromFlightDeck);

        void SyncFromFlightDeck()
        {
            var types = Deck.Editable(Model.FlightDeck);
            _aircraft.Replace(types, v => string.IsNullOrEmpty(v.DisplayName) ? v._fileName : v.DisplayName, 0);
            Flags.Decorate(_aircraft.Control, types);   // the flag in front of each name (list and closed box)
            // follow the Flight Deck tab only when its selection changes, so our own choice (a helicopter the
            // Flight Deck list does not hold yet) stays; the selected type leaving the deck selects the next one on board
            var adopt = _follow.Next(Model.SelectedAircraftType, types, _type);
            if (adopt != null) SelectType(adopt, false);
            else if (_type == null || !types.Contains(_type)) SelectType(DeckList.NextAfter(_lastTypes, _type, types), false);
            _lastTypes = types;
            if (_type == null) return;
            _aircraft.Control.SelectedIndex = types.IndexOf(_type);
            var squads = _type.Squadrons.Where(s => s.Numbers > 0).ToList();
            if (squads.Count == 0) squads = _type.Squadrons.ToList();
            _squadron.Replace(squads, s => string.IsNullOrEmpty(s.DisplayName) ? s._name : s.DisplayName, 0);
            var sq = Model.SelectedAircraftType == _type && Model.SelectedSquadron != null && squads.Contains(Model.SelectedSquadron) ? Model.SelectedSquadron
                : _squadron.TryGetValue(out var cur) ? cur : squads.FirstOrDefault();
            if (sq != null) { _squadron.Control.SelectedIndex = squads.IndexOf(sq); SelectSquadron(sq, false); }
            int year = Builder.Year();
            // the mission year, or a switch of the settings page (Options - Gameplay - Aircraft Loadout Manager), changed
            if (_ed != null && (year != _year0 || _ed.Unrestricted != Config.UnrestrictedDate || _ed.EnforceNations != Config.NationRules))
            { _year0 = year; _ed.Year = year; _ed.Unrestricted = Config.UnrestrictedDate; _ed.EnforceNations = Config.NationRules; FillTemplates(); _rowKey = _editKey = ""; }
        }

        void SelectType(VehicleTypeOnBoard v, bool tellFlightDeck)
        {
            if (v != _type) { _stores.Reset(); BeginOpen(v); }
            _type = v; _sheet = v == null ? null : Catalog.Get(v._fileName); _ed = null;
            _sel = ""; _cat = ""; _saving = false; _rowKey = _editKey = ""; _row.Children.Clear(); _edit.Content = null; _saveHost.Content = null; HideTag();
            _message = "";
            if (v == null || _sheet == null) return;
            if (tellFlightDeck && Model.SelectedAircraftType != v && Model.AircraftTypes != null && Model.AircraftTypes.Contains(v)) Model.SelectedAircraftType = v;
            if (tellFlightDeck) _follow.Note(Model.SelectedAircraftType);
            if (!_editors.TryGetValue(v._fileName, out _ed))
            {
                _editors[v._fileName] = _ed = new Editor(_sheet) { EnforceNations = Config.NationRules, Unrestricted = Config.UnrestrictedDate, ShowOtherNations = Config.ShowOtherNationWeapons,
                                                                   BlockOnLowConfidence = Config.BlockOnLowConfidenceLimit,
                                                                   VtolType = v._type == VehicleType.VTOL, VtolFuelFactor = FuelFactor(v._fileName, v._type) };
                _ed.Year = _year0 = Builder.Year();
                var sq0 = Model.SelectedAircraftType == v && Model.SelectedSquadron != null ? Model.SelectedSquadron : v.Squadrons.FirstOrDefault(s => s.Numbers > 0);
                _ed.Nation = sq0?.NationId ?? "";
                if (_ed.PooledBuoys) _ed.MaxBuoyTypes = Builder.MaxBuoyTypes(_sheet, _ed);
                _ed.StartEmpty();   // "Custom", every station and the bay empty; sonobuoys full (Editor.SonobuoysStartFull)
            }
            _ed.Year = _year0 = Builder.Year();
            _ed.Unrestricted = Config.UnrestrictedDate; _ed.EnforceNations = Config.NationRules;
            _ed.VtolType = v._type == VehicleType.VTOL;   // the game's type decides (MV-22B is a Helicopter: no box)
            _mirror.IsChecked = _ed.Mirror;
            FillTemplates();
        }

        void SelectSquadron(Squadron s, bool tellFlightDeck)
        {
            if (_ed == null || s == null) return;
            if (tellFlightDeck && Model.SelectedAircraftType == _type && Model.SelectedSquadron != s && s.Numbers > 0) Model.SelectedSquadron = s;
            string nation = s.NationId ?? "";
            if (_ed.Nation == nation) return;
            _ed.Nation = nation;
            FillTemplates();
            _rowKey = _editKey = "";
        }

        /// The tab goes away: the internal stores editor (in the close-up) closes with it.
        public void CloseWindows() { if (_sel == StoresSel) { _sel = ""; _editKey = ""; _rowKey = ""; } }

        internal Squadron CurrentSquadron => _squadron.TryGetValue(out var s) ? s : null;
        internal string AircraftName => _type == null ? "" : string.IsNullOrEmpty(_type.DisplayName) ? _type._fileName : _type.DisplayName;

        internal void FillTemplates()
        {
            if (_ed == null) return;
            var list = new List<Template> { new Template { Label = "Custom" } };
            // no "Default" (MenuPresets): the premade loadouts under the game's loadout names
            foreach (var p in _ed.MenuPresets(LoadoutTab.LoadoutName)) list.Add(new Template { Label = LoadoutTab.LoadoutName(p.Name), Stock = p });
            foreach (var d in Presets.Usable(_sheet)) list.Add(new Template { Label = "★ " + d.Label, Saved = d });
            int sel = 0;
            string current = _ed.ToDef().Name;
            for (int i = 1; i < list.Count && sel == 0; i++)
            {
                if (list[i].Saved != null && list[i].Saved.Name == current) sel = i;
                else if (list[i].Stock != null && list[i].Stock.Key == _ed.BasePreset && Unchanged(list[i].Stock)) sel = i;
            }
            _template.Replace(list, t => t.Label, sel, preserveSelection: false);
            _template.Control.SelectedIndex = sel;
            _rowKey = _editKey = "";
        }

        bool Unchanged(StockPreset p)
        {
            var probe = new Editor(_sheet) { Year = _ed.Year, Unrestricted = _ed.Unrestricted, Nation = _ed.Nation };
            probe.LoadPreset(p);
            return probe.ToDef().Name == _ed.ToDef().Name;
        }

        void ApplyTemplate(Template t)
        {
            if (_ed == null || t == null) return;
            // Keel's activity journal - until the end of the redraw that follows (Guarded ends it)
            _applyScope?.Dispose();
            _applyScope = Activity.Begin(AlmActivityKind.UiInput, "apply loadout: " + AircraftName + " (" + (_type?._fileName ?? "?") + ") " + (t.Stock != null ? "preset " + t.Stock.Name : t.Saved != null ? "custom " + t.Saved.Label : "?"));
            ApplyTemplateNow(t);
        }

        void ApplyTemplateNow(Template t)
        {
            if (t.Stock != null) { _ed.LoadPreset(t.Stock); _message = ""; }
            else if (t.Saved != null)
            {
                _ed.LoadDef(t.Saved); _saveName.Text = t.Saved.Label; _message = "";
                foreach (var d in _ed.DroppedPicks)                // research-withdrawn stores of an older custom loadout
                    Entry.Info("Custom loadout " + Builder.DisplayName(t.Saved) + " (" + _sheet?.Aircraft + "): left out " + d);
            }
            else return;
            _rowKey = _editKey = "";
        }

        internal void Edited(string message = null) { if (message != null) _message = message; FillTemplates(); }

        void SavePreset()
        {
            if (_ed == null) return;
            string label = (_saveName.Text ?? "").Trim();
            if (label.Length == 0) label = Presets.FreeLabel(_sheet.Aircraft);
            if (label.Length > 40) label = label.Substring(0, 40);
            var def = _ed.ToDef(label);
            string err = Presets.Save(def);
            _message = err ?? "Saved \"" + label + "\" for " + AircraftName + ".";
            _okFor = err == null ? _message : null;
            _saveName.Text = label;
            _saving = false; _editKey = "";
            LoadoutTab.TypingOff(_saveName);
            FillTemplates();
        }

        // ------------------------------------------------------------------ the station row

        string RowKey()
        {
            var sb = new System.Text.StringBuilder();
            sb.Append(_sheet.Aircraft).Append('|').Append((int)_rowWidth).Append('|').Append(_ed.Year).Append(_ed.Unrestricted ? 'U' : '-').Append(_ed.EnforceNations ? 'N' : '-').Append('|').Append(_ed.Nation).Append('|').Append(_sel)
              .Append(_sel == StoresSel ? ":" + _stores.Tab : "").Append('|').Append(_ed.Mirror).Append('|');   // Mirror: blocked squares follow it
            foreach (var kv in _ed.Picks) sb.Append(kv.Key).Append('=').Append(kv.Value).Append(';');
            foreach (var b in _ed.Buoys) sb.Append(b.Store).Append('x').Append(b.Count).Append(';');
            return sb.ToString();
        }

        /// The row as Core.RowGrid places it - every square 42 x 38 at a 47 px pitch, centered; side slots and rocket pods in
        /// the rows below in the nearest free columns; one outline per multi-station pylon (lighter with a faint fill when the pylon
        /// or one of its slots is selected), drawn behind the squares. Wider than the window: it scrolls sideways (‹ ›).
        void DrawRow()
        {
            string key = RowKey();
            if (key == _rowKey) return;
            _rowKey = key;
            _row.Children.Clear();
            GameCursor.Default();   // a rebuilt Bay / Buoys square never gets its MouseLeave: the pointer goes back here
            DropDooms(true);
            _hold = _ed.SweepHold;
            var grid = RowGrid.Of(_sheet.Layout);
            double avail = _rowWidth > 50 ? _rowWidth : 508;
            double squares = grid.Columns * RowGrid.Pitch - (RowGrid.Pitch - RowGrid.Size);
            bool overflow = squares + 6 > avail + 0.5;
            double x0 = overflow ? 19 : Math.Floor((avail - squares) / 2), y0 = 3;
            _row.Width = (float)(overflow ? x0 + squares + 19 : Math.Max(avail, squares + 6));
            float h = (float)grid.HeightUsed;
            _row.Height = h; _rowHost.Height = h;
            var vis = overflow ? Visibility.Visible : Visibility.Collapsed;
            _left.Visibility = vis; _right.Visibility = vis;
            _left.Height = _right.Height = h - 4;
            foreach (var grp in grid.Groups)
            {
                bool on = _sel.Length > 0 && (_sel == grp.Main || grp.Members.Contains(_sel));
                var path = new Noesis.Path
                {
                    Data = Geometry.Parse(RowGrid.PathData(RowGrid.Outline(grp, x0 + 0.5, y0 + 0.5))),
                    Stroke = on ? OutlineOn : OutlineBrush, StrokeThickness = 1f, Fill = on ? OutlineFill : null, IsHitTestVisible = false,
                };
                Place(path, 0, 0);
            }
            foreach (var c in grid.Cells)
            {
                double x = RowGrid.X(c.Col, x0), y = RowGrid.Y(c.Row, y0);
                double w = c.Span * RowGrid.Size + (c.Span - 1) * (RowGrid.Pitch - RowGrid.Size);
                if (c.Kind == "station") { var st = _sheet.Find(c.Id); if (st != null) Square(st, x, y, w, MainH, false); }
                else if (c.Kind == "pod") { var pod = _sheet.Layout.FindPod(c.Id); if (pod != null) DrawPod(pod, x, y); }
                else if (c.Kind == "bay") DrawBay(x, y, w);
                else DrawBuoys(x, w, y, MainH, true);
            }
        }

        /// A rocket pod's square, full size.
        void DrawPod(RocketPod pod, double x, double y)
        {
            var (t1, ptip, pstate) = PodLook(pod);
            string sel = "pod:" + pod.Id;
            var first = pod.Stations.Select(id => _ed.Resolved(_sheet.Find(id))).FirstOrDefault(r => r.Carries);
            var box = SquareBox(MainW, MainH, pstate, _sel == sel, first == null ? null : IconOf(first), 32, t1, pod.Short, null, 11);
            Hook(box, () => Select(sel), CloseUp.RefStore(first), t1 == "—" ? "Empty" : ptip.Split('\n')[0], ptip.Replace("\n", " · "));
            AddDoom(box, MainW, MainH, pod.Stations, true);
            Place(box, x, y);
        }

        void Place(UIElement e, double x, double y) { Canvas.SetLeft(e, (float)x); Canvas.SetTop(e, (float)y); _row.Children.Add(e); }

        /// A rocket pod's square: the rocket while every tube carries it, n/total while partly filled.
        (string, string, Look) PodLook(RocketPod pod)
        {
            int n = _ed.PodLoaded(pod), all = pod.Stations.Count;
            int ci = _ed.PodChoiceIndex(pod);
            string tubes = string.Join(", ", pod.Stations.Select(id => _sheet.Find(id)?.Short ?? id));
            if (n == 0) return ("—", pod.Short + " · rocket pod (" + all + " tubes: " + tubes + ")\nEmpty", Look.Empty);
            double kg = pod.Stations.Select(id => _ed.Resolved(_sheet.Find(id))).Where(r => r.Carries).Sum(r => r.MassKg);
            string name = ci >= 0 ? PodWord(pod.Choices[ci]) : n + "/" + all;
            return (name, pod.Short + " · rocket pod (" + all + " tubes: " + tubes + ")\n" + (ci >= 0 ? pod.Choices[ci].Name : n + " of " + all + " tubes loaded") + "  ·  " + Rules.Kg(kg), Look.Loaded);
        }

        static string PodWord(PodChoice c) { int i = c.Name.IndexOf(" pod", StringComparison.Ordinal); return i > 0 ? c.Name.Substring(0, i) : c.Name; }

        enum Look { Empty, Loaded, Blocked, Bad }

    }
}
