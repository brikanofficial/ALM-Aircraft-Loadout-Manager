#nullable disable
using Alm.Core;
using Noesis;
using SeaPower;

namespace Alm
{
    /// What the aircraft selector shows per entry - the flag in front of the name (bound by Flags.Template). Public with
    /// public properties: Noesis binds through reflection.
    public sealed class FlagLabel
    {
        public string Label { get; set; } = "";
        public ImageSource Flag { get; set; }
        public override string ToString() => Label;
    }

    /// Country flags in the aircraft selector, from the game's own flag set - Settings_UI_General.ini [NationFlags]
    /// (ui/bottom/flag_*, loaded at runtime into UI_Parameters.NationToFlagDictionary, the flags of the encyclopedia, campaign and mission
    /// editor). ALM ships no flag images.
    internal static class Flags
    {
        static DataTemplate _template;
        static readonly Dictionary<string, ImageSource> Cache = new Dictionary<string, ImageSource>(StringComparer.OrdinalIgnoreCase);

        /// The game's flag of a nation name as its files write it ("US", "USA", "Soviet", "UK", "Argentina", "South_Korea" ...); null when the
        /// game has none (its "missing" flag is never shown).
        public static ImageSource Of(string nation)
        {
            if (string.IsNullOrWhiteSpace(nation)) return null;
            string n = nation.Trim();
            if (Cache.TryGetValue(n, out var hit)) return hit;
            ImageSource img = null;
            try
            {
                var d = UI_Parameters.NationToFlagDictionary;
                foreach (var k in new[] { n.ToLowerInvariant(), n.ToLowerInvariant().Replace(' ', '_'), n.ToLowerInvariant().Replace(" ", "").Replace("_", "") })
                    if (d.TryGetValue(k, out var t) && t != null && k != "missing" && k != "unknown") { img = t; break; }
            }
            catch (Exception ex) { Entry.Error("Flag of " + n, ex); }
            return Cache[n] = img;
        }

        /// The nation whose flag an aircraft type gets and where it comes from (Sheet.FlagNation): the sheet's `origin` (the airframe design's
        /// country of origin, FORMAT 3h) when present; otherwise the nation of its squadron on this deck (the
        /// operator: the squadron file's Nation=, the same nation that decides "<nation> only" stores) - the game's aircraft files name no
        /// country of origin.
        public static (string Nation, bool Origin) NationOf(Sheet sheet, VehicleTypeOnBoard v)
        {
            var sq = v?.Squadrons?.FirstOrDefault(s => s.Numbers > 0) ?? v?.Squadrons?.FirstOrDefault();
            return sheet != null ? sheet.FlagNation(sq?.NationId ?? "") : (sq?.NationId ?? "", false);
        }

        static DataTemplate Template
        {
            get
            {
                if (_template != null) return _template;
                _template = (DataTemplate)GUI.ParseXaml(
                    "<DataTemplate xmlns=\"http://schemas.microsoft.com/winfx/2006/xaml/presentation\">" +
                    "<StackPanel Orientation=\"Horizontal\">" +
                    "<Image Source=\"{Binding Flag}\" Width=\"18\" Height=\"12\" Stretch=\"Uniform\" Margin=\"0,0,5,0\" VerticalAlignment=\"Center\"/>" +
                    "<TextBlock Text=\"{Binding Label}\" VerticalAlignment=\"Center\" TextTrimming=\"CharacterEllipsis\"/>" +
                    "</StackPanel></DataTemplate>");
                return _template;
            }
        }

        /// Puts the flag in front of every entry of the aircraft selector whose content is still the plain label (ChoicePicker writes
        /// strings; called after every Replace - unchanged lists keep their entries). The closed box shows the selected entry through the
        /// same template. Entries without a flag keep the plain label. Any error leaves the plain labels (logged once).
        public static void Decorate(ComboBox box, IList<VehicleTypeOnBoard> types)
        {
            if (box == null || types == null) return;
            try
            {
                for (int i = 0; i < box.Items.Count && i < types.Count; i++)
                {
                    if (!(box.Items[i] is ComboBoxItem item) || !(item.Content is string label)) continue;
                    var v = types[i];
                    var (nation, origin) = NationOf(Catalog.Get(v._fileName), v);
                    var flag = Of(nation);
                    item.ToolTip = nation.Length == 0 ? null : origin ? "Country of origin: " + nation : "Operator: " + nation + " (the squadron's nation)";
                    if (flag == null) continue;
                    item.ContentTemplate = Template;
                    item.Content = new FlagLabel { Label = label, Flag = flag };
                }
                if (box.ItemTemplate == null) box.ItemTemplate = Template;
            }
            catch (Exception ex)
            {
                if (!_logged) { _logged = true; Entry.Error("Aircraft flags (plain names shown)", ex); }
            }
        }

        static bool _logged;
    }

    /// The game's texture pointers (Settings_UI_Tactical.ini [Cursors] -> UI_Parameters.Cursors), set the way the game's
    /// own UI does it (TreeViewDragDropBehavior.SetCursor: UnityEngine.Cursor.SetCursor). The game has no hand pointer; its "SelectObject"
    /// pointer marks the clickable Bay / Buoys squares while the mouse is on them.
    internal static class GameCursor
    {
        static bool _ours;

        public static void Select() => Set("selectobject", true);

        /// Back to the game's default pointer - only when ALM changed it.
        public static void Default() { if (_ours) Set("default", false); }

        static void Set(string name, bool ours)
        {
            try
            {
                if (UI_Parameters.Cursors.TryGetValue(name, out var c) || UI_Parameters.Cursors.TryGetValue("default", out c))
                {
                    if (c.Texture == null) return;
                    UnityEngine.Cursor.SetCursor(c.Texture, c.Offset, UnityEngine.CursorMode.Auto);
                    _ours = ours;
                }
            }
            catch (Exception ex) { _ours = false; Entry.Error("Pointer " + name, ex); }
        }
    }
}
