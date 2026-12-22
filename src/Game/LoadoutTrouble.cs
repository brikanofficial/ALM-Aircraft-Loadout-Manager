#nullable disable
using System.Reflection;
using SeaPower;

namespace Alm
{
    /// Dec 2026: a saved custom loadout that cannot be used any more (not in custom_loadouts.json, the sheet is gone, the
    /// aircraft's stations changed, or its racks could not be placed). The aircraft then spawns without stores, or the
    /// deck keeps an empty placeholder in its place. The player hears about it twice (Brikan, Dec 2026, "Both"):
    /// a warning line on the Loadout tab of that aircraft type (For) and a message in the game's own message log when
    /// such an aircraft is created (Spawned). Both are on top of the log line the callers already write.
    internal static class LoadoutTrouble
    {
        sealed class Item { public string Aircraft, Name, Label, Reason; }

        static readonly Dictionary<string, Item> Bad = new Dictionary<string, Item>(StringComparer.OrdinalIgnoreCase);
        static readonly Dictionary<string, float> LastAlert = new Dictionary<string, float>(StringComparer.OrdinalIgnoreCase);
        /// One message-log line per aircraft type and loadout in this many seconds (a squadron launching one after another).
        const float AlertGap = 60f;

        static string Key(string aircraft, string name) => (aircraft ?? "") + "|" + (name ?? "");

        /// The name the player knows the loadout by: its ★ label when ALM still has it, else its internal name.
        static string LabelOf(string name)
        {
            try { var def = Registry.Find(name); if (def != null) return Builder.DisplayName(def); } catch { }
            return "custom loadout " + name;
        }

        /// Notes the loadout as unusable; reason is plain words for the player ("the aircraft's stations changed").
        public static void Mark(string aircraft, string name, string reason)
        {
            if (string.IsNullOrEmpty(aircraft) || string.IsNullOrEmpty(name)) return;
            Bad[Key(aircraft, name)] = new Item { Aircraft = aircraft, Name = name, Label = LabelOf(name), Reason = reason ?? "it could not be rebuilt" };
        }

        /// The loadout works again (rebuilt or injected after all).
        public static void Clear(string aircraft, string name) => Bad.Remove(Key(aircraft, name));

        public static bool Has(string aircraft, string name) => Bad.ContainsKey(Key(aircraft, name));

        /// The Loadout tab's warning for this aircraft type, or null when all its saved loadouts can be used.
        public static string For(string aircraft)
        {
            if (string.IsNullOrEmpty(aircraft)) return null;
            var list = Bad.Values.Where(i => string.Equals(i.Aircraft, aircraft, StringComparison.OrdinalIgnoreCase)).ToList();
            if (list.Count == 0) return null;
            var first = list[0];
            // the status line is one line cut with "...": the part that matters first
            return "Saved loadout " + first.Label + " launches unarmed: " + first.Reason + "."
                   + (list.Count > 1 ? "  (+" + (list.Count - 1) + " more)" : "");
        }

        /// createAircraft / createHelicopter postfix: a player's aircraft created with an unusable loadout gets a line
        /// in the game's message log.
        public static void Spawned(ObjectBase ob, string aircraft, string name)
        {
            if (ob == null || !Has(aircraft, name)) return;
            try { if (!ob.IsPlayerObject) return; } catch { return; }
            string key = Key(aircraft, name);
            float now = UnityEngine.Time.unscaledTime;
            if (LastAlert.TryGetValue(key, out float last) && now - last < AlertGap) return;
            LastAlert[key] = now;
            var it = Bad[key];
            string who;
            try { who = ob.DisplayNameShort; } catch { who = null; }
            if (string.IsNullOrEmpty(who)) who = aircraft;
            Alert(ob, who + ": saved loadout " + it.Label + " can't be used any more (" + it.Reason + "). It launched without stores.");
        }

        // MainGameViewModel.RaiseAlert(ObjectBase, string), found by reflection: a game version without it leaves the log line only.
        static MethodInfo _raise; static bool _looked;

        static void Alert(ObjectBase ob, string text)
        {
            try
            {
                var vm = Globals._mainGameViewModel;
                if (vm == null) return;
                if (!_looked)
                {
                    _looked = true;
                    _raise = vm.GetType().GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                        .FirstOrDefault(m => m.Name == "RaiseAlert" && m.GetParameters().Length == 2
                                             && m.GetParameters()[0].ParameterType.IsAssignableFrom(ob.GetType())
                                             && m.GetParameters()[1].ParameterType == typeof(string));
                    if (_raise == null) Entry.Warn("The game's RaiseAlert(unit, text) was not found: unusable custom loadouts are only written to the log.");
                }
                _raise?.Invoke(vm, new object[] { ob, text });
            }
            catch (Exception ex) { Entry.Error("Message log alert", ex); }
        }
    }
}
