#nullable disable
using System.Reflection;
using System.Runtime.CompilerServices;
using HarmonyLib;
using Noesis;
using SeapowerUI;
using SeapowerUI.ViewModels;

namespace Alm
{
    /// ALM's two switches (AlmSettings) under Options - Gameplay, shown once whatever happens:
    /// Controls & Settings (Workshop 3839698527) builds ALM's page when it can. It is asked by a call and not through its own search for
    /// ISettingsProvider on the plugin class, because that search writes an error in ALM's name when it cannot: Controls & Settings 0.4.0
    /// is bound to one Seapower-Scripts.dll and refuses every other game build (261216b: Brikan, 2026-12-29).
    /// When it refuses, and only then, ALM adds a section of its own at the end of the game's Gameplay list and keeps the values in config.ini.
    internal static class OptionsPage
    {
        public static void Install(Harmony harmony)
        {
            string why = null;
            try { AskControls(); }
            catch (Exception ex) { why = Root(ex); }
            if (why == null) { Entry.Info("Options: ALM's page is under Options - Gameplay (Controls & Settings)."); return; }
            Config.PageUnrestrictedDate = Config.PageAnyOperatorWeapons = null;     // it applies the defaults before it fails
            harmony.Patch(AccessTools.Constructor(typeof(OptionsMenuView), Type.EmptyTypes), postfix: new HarmonyMethod(typeof(OptionsPage), nameof(Opened)));
            harmony.Patch(AccessTools.Method(typeof(OptionsMenuViewModel), nameof(OptionsMenuViewModel.ApplyOptions), Type.EmptyTypes), postfix: new HarmonyMethod(typeof(OptionsPage), nameof(Accepted)));
            Entry.Info("Options: Controls & Settings takes no settings pages on this game build (" + why + "), so ALM lists its two switches at the end of Options - Gameplay itself.");
        }

        /// In a method of its own: a Controls & Settings without these types fails here, where Install catches it.
        [MethodImpl(MethodImplOptions.NoInlining)]
        static void AskControls() => global::Settings.GameplaySettings.Register(new Page());

        sealed class Page : global::Settings.ISettingsProvider<AlmSettings>
        {
            public string Id => Entry.Guid;          // also the name of the file it saves
            public string Title => Entry.Name;
            public AlmSettings Defaults => new AlmSettings { UnrestrictedDate = Config.UnrestrictedMissionDate, AnyOperatorWeapons = Config.WeaponsOfEveryOperator };
            public void Apply(AlmSettings values)
            {
                Config.PageUnrestrictedDate = values?.UnrestrictedDate;
                Config.PageAnyOperatorWeapons = values?.AnyOperatorWeapons;
            }
        }

        static string Root(Exception ex)
        {
            while (ex.InnerException != null) ex = ex.InnerException;
            string m = (ex.Message ?? "").Trim();
            int dot = m.IndexOf(". ", StringComparison.Ordinal);
            return dot > 0 ? m.Substring(0, dot) : m.TrimEnd('.');
        }

        // ------------------------------------------------------------------ ALM's own section

        /// check boxes of the Gameplay list, any of which leads to it (names of game build 261216b; one is enough)
        static readonly string[] InGameplayList = { "cb_HideUnidentifiedIn3D", "cb_DisplayWeaponType", "cb_DisplayWeaponNickname", "cb_WaypointsCancelWeaponsFree", "cb_AircraftMissileEvasion", "cb_WeaponFailuresEnabled" };
        static CheckBox _date, _operators;
        static bool _told;

        /// The menu was opened (or Revert built it anew): the section is added with the values in force. Back keeps nothing.
        static void Opened(OptionsMenuView __instance)
        {
            _date = _operators = null;
            try
            {
                CheckBox like = null; StackPanel list = null;
                foreach (var name in InGameplayList)
                {
                    like = __instance.FindName(name) as CheckBox;
                    if (like == null) continue;
                    list = like.Parent as StackPanel ?? VisualTreeHelper.GetParent(like) as StackPanel;
                    if (list != null) break;
                }
                if (list == null) { Tell("Options: the game's Gameplay list was not found, so ALM's two switches are only in " + System.IO.Path.Combine(Entry.UserDir, "config.ini") + "."); return; }
                Heading(list, like);
                var date = Switch(like, AlmSettings.DateLabel, AlmSettings.DateHelp, Config.UnrestrictedDate);
                var operators = Switch(like, AlmSettings.OperatorsLabel, AlmSettings.OperatorsHelp, Config.AnyOperatorWeapons);
                list.Children.Add(date); list.Children.Add(operators);
                _date = date; _operators = operators;
                Tell("Options: ALM's section was added to Options - Gameplay.");
            }
            catch (Exception ex) { Entry.Error("Options page", ex); }
        }

        /// Accept: the game has saved its own options.
        static void Accepted()
        {
            var date = _date; var operators = _operators;
            _date = _operators = null;
            if (date == null || operators == null) return;
            try { Config.SaveSwitches(date.IsChecked == true, operators.IsChecked == true); }
            catch (Exception ex) { Entry.Error("Options page (saving config.ini)", ex); }
        }

        /// The game's own section heading: a text and a line under it, in the styles of the list's last heading.
        static void Heading(StackPanel list, CheckBox like)
        {
            TextBlock text = null; Border line = null;
            for (int i = list.Children.Count - 2; i >= 0 && text == null; i--)
                if (list.Children[i] is TextBlock t && list.Children[i + 1] is Border b) { text = t; line = b; }
            if (text == null) { list.Children.Add(new TextBlock { Text = Entry.Name, Foreground = like.Foreground, Margin = new Thickness(0, 10, 0, 10) }); return; }
            list.Children.Add(Styled(new TextBlock { Text = Entry.Name }, text));
            list.Children.Add(Styled(new Border(), line));
        }

        static CheckBox Switch(CheckBox like, string label, string help, bool on) => Styled(new CheckBox
        {
            Content = label, IsChecked = on, Foreground = like.Foreground, Margin = like.Margin,
            ToolTip = new ToolTip { Content = new TextBlock { Text = help, TextWrapping = TextWrapping.Wrap, MaxWidth = 460 } },
        }, like);

        /// The style the game's own control was given by name; without one the control keeps the menu's style for its kind (a null set here
        /// would switch that off).
        static T Styled<T>(T mine, FrameworkElement like) where T : FrameworkElement { var s = like.Style; if (s != null) mine.Style = s; return mine; }

        static void Tell(string msg) { if (_told) return; _told = true; Entry.Info(msg); }
    }
}
