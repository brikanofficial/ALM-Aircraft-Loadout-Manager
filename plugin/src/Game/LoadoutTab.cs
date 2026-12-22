#nullable disable
using System.Globalization;
using Alm.Core;
using Noesis;
using SeaPower;
using SeapowerUI;
using SeapowerUI.ViewModels;
using UI;

namespace Alm
{
    /// Owns the "Loadout" tab of Unit Status (placed after Flight Deck) through the embedded UnitStatusPage.
    /// No Harmony patch is involved: the tab is added to the game's own tab list and removed again.
    internal static class LoadoutTab
    {
        const int TabId = 3070;   // any number that is not a UnitStatusTab value or another mod's tab
        static UnitStatusPage _page;
        static readonly Dictionary<FlightDeck, LoadoutView> Views = new Dictionary<FlightDeck, LoadoutView>();
        static MainGameView _host;
        static UIElement _typing;
        static readonly HashSet<FlightDeck> Explained = new HashSet<FlightDeck>();

        /// Called five times a second by Runner.
        public static void Tick()
        {
            var host = MainGameView.Instance;
            var owner = Globals._mainGameViewModel?.UnitStatus;
            WatchTyping();
            if (host == null || owner == null) { Reset(); return; }
            if (_host != host) { Reset(); _host = host; }   // a new mission screen: nothing of the old one is kept
            _page = _page ?? new UnitStatusPage(TabId, "Loadout", UnitStatusTab.FlightDeck, "AlmLoadoutTabContent");
            var vm = owner.FlightDeckTab?.Content as FlightDeckViewModel;
            var deck = vm?.FlightDeck;
            bool available = deck != null && Deck.HasEditable(deck);
            _page.Refresh(host, owner, available);
            if (!available)
            {
                // say once per deck why a unit with a flight deck has no Loadout tab
                if (deck != null && Explained.Add(deck)) Entry.Info("No Loadout tab for " + (deck._baseObject?.DisplayNameShort ?? "?") + ": " + Deck.WhyNot(deck));
                return;
            }
            _page.SetContent(deck, d =>
            {
                // one view per deck for the length of the mission, so picks survive selecting another unit
                if (!Views.TryGetValue(d, out var view) || view.Model != vm)
                {
                    // Keel's activity journal and the time the tab takes to build (its first aircraft included)
                    string unit = d?._baseObject?.DisplayNameShort ?? "?";
                    var sw = System.Diagnostics.Stopwatch.StartNew();
                    using (Activity.Begin(AlmActivityKind.UiInput, "open loadout tab: " + unit))
                        Views[d] = view = new LoadoutView(vm);
                    Entry.Info("Loadout tab of " + unit + " built in " + sw.Elapsed.TotalMilliseconds.ToString("0", CultureInfo.InvariantCulture) + " ms.");
                }
                // only while the Loadout tab is the one shown (the page collapses it behind another tab): hidden it does no work,
                // and the next tick after it is picked again catches up (the Flight Deck selection included)
                return (view.Root, () => { if (view.Root.IsVisible) view.Refresh(); });
            });
            if (Globals._mainGameViewModel.UnitStatusVisible) _page.RefreshContent();
        }

        /// Mission over (or an error): drop everything that refers to mission objects.
        public static void Reset()
        {
            foreach (var v in Views.Values) { try { v.CloseWindows(); } catch (Exception ex) { Entry.Error("Internal stores window", ex); } }
            try { _page?.Dispose(); } catch (Exception ex) { Entry.Error("Loadout tab dispose", ex); }
            _page = null;
            _host = null;
            Views.Clear();
            Explained.Clear();
            ReleaseTyping();
            GameNames.Clear(); _gameNamesLanguage = null;
        }

        // ---- keyboard: the game's own switch for "the player is typing" (InputHandler.typingActive / typingElement, set by
        // its text boxes on GotKeyboardFocus and cleared on LostKeyboardFocus; InputHandler.OnUpdate skips all hotkeys while it is set)

        /// The text input (TextBox, PasswordBox) that holds the focused element, inside root; null for anything else.
        public static UIElement TextInputOf(object focused, UIElement root)
        {
            try
            {
                var d = focused as DependencyObject;
                for (int i = 0; d != null && i < 64; i++)
                {
                    if (d is TextBox || d is PasswordBox) return (UIElement)d;
                    if (d == root) return null;
                    d = VisualTreeHelper.GetParent(d);
                }
            }
            catch (Exception ex) { Entry.Error("Focus check", ex); }
            return null;
        }

        public static void TypingOn(UIElement box)
        {
            try
            {
                if (!Singleton<InputHandler>.InstanceExists()) return;
                var ih = Singleton<InputHandler>.Instance;
                ih.typingActive = true; ih.typingElement = box; _typing = box;
            }
            catch (Exception ex) { Entry.Error("Typing lock", ex); }
        }

        public static void TypingOff(UIElement box)
        {
            if (_typing == null || (box != null && box != _typing)) return;
            var mine = _typing;
            _typing = null;
            try
            {
                if (!Singleton<InputHandler>.InstanceExists()) return;
                var ih = Singleton<InputHandler>.Instance;
                if (ih.typingElement == mine || ih.typingElement == null) { ih.typingActive = false; ih.typingElement = null; }
            }
            catch (Exception ex) { Entry.Error("Typing unlock", ex); }
        }

        public static void ReleaseTyping()
        {
            var box = _typing;
            if (box == null) return;
            try { if (box.IsKeyboardFocused) box.Keyboard?.ClearFocus(); } catch { }
            TypingOff(null);
        }

        /// Every tick: the lock is given back as soon as our box is not the focused, visible element of an open window.
        static void WatchTyping()
        {
            if (_typing == null) return;
            bool open = false;
            try
            {
                open = Globals._mainGameViewModel != null && Globals._mainGameViewModel.UnitStatusVisible && _typing.IsVisible && _typing.IsKeyboardFocused
                    && Singleton<InputHandler>.InstanceExists() && Singleton<InputHandler>.Instance.typingElement == _typing;
            }
            catch { open = false; }
            if (!open) ReleaseTyping();
        }

        /// The name ALM shows for a store outside the close-up (bay lines and slots, sonobuoy rows, summaries, tooltips): ALM's
        /// own name (ui/store_names_alm.ini), else the game's, else the sheet's label (CloseUp.Named) - as the close-up names it.
        public static string ShownName(Sheet sh, string store) =>
            string.IsNullOrEmpty(store) ? "Empty" : CloseUp.Named(GameNameOf(store), sh, null, store).Name;

        static readonly Dictionary<string, GameName> GameNames = new Dictionary<string, GameName>(StringComparer.OrdinalIgnoreCase);
        static string _gameNamesLanguage;

        /// The game's own Name / Nickname / Type of a store, resolved exactly as the game's weapon report does
        /// (WeaponReportViewModel.ResolveAmmoDisplayName: the virtual ammunition_names file of the current language, which merges the
        /// base game and every mod's language_xx/ammunition_names, + LocalizationLoader.ApplyNatoWeaponName). Found = false when the
        /// game has no entry (the caller falls back to the sheet's label). ALM's own entry (StoreNames.Active,
        /// ui/store_names_alm.ini) comes first.
        public static GameName GameNameOf(string store) => StoreNames.Active.Apply(store, GameEntry(store)) ?? new GameName();

        static GameName GameEntry(string store)
        {
            if (string.IsNullOrEmpty(store)) return new GameName();
            try
            {
                string lang = Singleton<LanguageResourceHandler>.Instance.Language;
                if (_gameNamesLanguage != lang) { GameNames.Clear(); _gameNamesLanguage = lang; }
                if (GameNames.TryGetValue(store, out var g)) return g;
                var ini = LocalizationLoader.OpenVirtualLocalizationFile("language_" + lang, "ammunition_names", "ammunition_names");
                string raw = ini?.readValue("AmmunitionNames", store, "", false) ?? "";
                if (string.IsNullOrWhiteSpace(raw)) return GameNames[store] = new GameName();
                var parts = raw.Split(',');
                if (ini != null) parts = LocalizationLoader.ApplyNatoWeaponName(ini, store, parts);
                g = GameName.Parse(string.Join(",", parts));
                return GameNames[store] = g;
            }
            catch (Exception ex) { Entry.Error("Game name of " + store, ex); return GameNames[store] = new GameName(); }
        }

        static readonly Dictionary<string, ImageSource> Icons = new Dictionary<string, ImageSource>(StringComparer.OrdinalIgnoreCase);
        static readonly Dictionary<string, bool> IconFiles = new Dictionary<string, bool>(StringComparer.OrdinalIgnoreCase);

        static string IconPath(string name) => System.IO.Path.Combine(Entry.ModDir ?? ".", "ui", "loadout_icons", name + ".png");

        public static bool IconExists(string name)
        {
            if (string.IsNullOrEmpty(name)) return false;
            if (IconFiles.TryGetValue(name, out bool b)) return b;
            try { b = File.Exists(IconPath(name)); } catch { b = false; }
            return IconFiles[name] = b;
        }

        /// The loadout icon of a store (ALM's own icons in ui/loadout_icons, shipped with the mod): the sheet's icon name, another era
        /// of it, the store type's generic icon (IconPick), loaded through the game's texture loader; null = draw the name.
        public static ImageSource Icon(string icon, string sheetType)
        {
            string name = IconPick.For(icon, sheetType, IconExists);
            if (name == null) return null;
            if (Icons.TryGetValue(name, out var img)) return img;
            try { img = Singleton<ResourceLoader>.Instance.getNoesisTextureSourceResource(IconPath(name), true, true); }
            catch (Exception ex) { Entry.Error("Loadout icon " + name, ex); img = null; }
            return Icons[name] = img;
        }

        /// Opens the game's weapon reference sheet for exactly this store (WeaponReportAmmoRow.OpenReference); false = no entry.
        public static bool OpenReference(string store, UIElement anchor)
        {
            if (string.IsNullOrEmpty(store) || anchor == null) return false;
            try
            {
                var entries = Singleton<EncyclopedicDataManager>.InstanceExists() ? Singleton<EncyclopedicDataManager>.Instance.WeaponMuseumEntries : null;
                var entry = CloseUp.FindEntry(entries, e => e.IniRef, store);
                if (entry == null) return false;
                WindowHostCommands.OpenWindowCommand.Execute(new ObjectWeaponInformationViewModel(anchor, entry), anchor);
                return true;
            }
            catch (Exception ex) { Entry.Error("Reference sheet of " + store, ex); return false; }
        }

        static readonly Dictionary<string, double> Prices = new Dictionary<string, double>(StringComparer.OrdinalIgnoreCase);

        /// Task-force points per round from the game's own price table (PointValueAmmoPricer, which also reads and fills
        /// LocalLow/.../cache: the in-memory source the campaign screens use). 0 when the game cannot price it.
        public static double PerRound(string store)
        {
            if (string.IsNullOrEmpty(store)) return 0;
            if (Prices.TryGetValue(store, out var p)) return p;
            try { p = PointValueAmmoPricer.GetPerRoundValue(store); }
            catch (Exception ex) { Entry.Error("Price of " + store, ex); p = 0; }
            return Prices[store] = double.IsNaN(p) || p < 0 ? 0 : p;
        }

        public static string LoadoutName(string stock)
        {
            try { if (Singleton<LanguageResourceHandler>.Instance.LanguageDictionary.TryGetValue("loadoutnames" + stock.ToLower(), out var v) && !string.IsNullOrEmpty(v)) return v; }
            catch { }
            return stock;
        }
    }
}
