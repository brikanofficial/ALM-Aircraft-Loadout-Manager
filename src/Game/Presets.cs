#nullable disable
using Alm.Core;

namespace Alm
{
    /// The player's saved loadouts, per aircraft:  <user folder>/presets.json
    internal static class Presets
    {
        static List<LoadoutDef> _all;
        static string File_ => Path.Combine(Entry.UserDir, "presets.json");

        static List<LoadoutDef> All
        {
            get
            {
                if (_all != null) return _all;
                _all = new List<LoadoutDef>();
                try
                {
                    if (File.Exists(File_))
                        foreach (var o in Json.A(Json.Parse(File.ReadAllText(File_)), "presets"))
                        {
                            var d = LoadoutDef.FromJson(o);
                            if (d != null && d.Label.Length > 0) _all.Add(d);
                        }
                }
                catch (Exception ex) { Entry.Error("presets.json (starting empty; the file is kept as presets.json.bad)", ex); TryKeepBad(File_); }
                return _all;
            }
        }

        internal static void TryKeepBad(string path) { try { File.Copy(path, path + ".bad", true); } catch { } }

        public static List<LoadoutDef> For(string aircraft) =>
            All.Where(d => string.Equals(d.Aircraft, aircraft, StringComparison.OrdinalIgnoreCase)).OrderBy(d => d.Label, StringComparer.OrdinalIgnoreCase).ToList();

        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);

        /// The saved loadouts the tab offers: a loadout saved for other stations of this aircraft (stations_hash differs:
        /// the aircraft file changed) is dropped from the list with one log line; presets.json keeps it.
        public static List<LoadoutDef> Usable(Sheet sheet)
        {
            var l = new List<LoadoutDef>();
            foreach (var d in For(sheet.Aircraft))
            {
                // a loadout saved for an aircraft's earlier stations is brought over, not refused
                if (PartStores.BringOver(d, sheet)) Entry.Info("Saved loadout \"" + d.Label + "\" of " + d.Aircraft + " was brought over to the aircraft's new stations.");
                if (!d.StaleFor(sheet)) { l.Add(d); continue; }
                if (Told.Add(d.Aircraft + "|" + d.Label))
                    Entry.Warn("Saved loadout \"" + d.Label + "\" of " + d.Aircraft + " was made for other stations (stations_hash " + d.StationsHash + ", sheet " + sheet.StationsHash + "): not offered. Make it again; presets.json still holds it.");
            }
            return l;
        }

        /// Saves under the label; an existing preset of that aircraft with the same label is replaced.
        public static string Save(LoadoutDef def)
        {
            try
            {
                All.RemoveAll(d => string.Equals(d.Aircraft, def.Aircraft, StringComparison.OrdinalIgnoreCase) && string.Equals(d.Label, def.Label, StringComparison.OrdinalIgnoreCase));
                All.Add(def);
                var root = new Dictionary<string, object> { ["format"] = 1, ["presets"] = All.Select(d => (object)d.ToJson()).ToList() };
                Registry.WriteAtomically(File_, Json.Write(root));
                return null;
            }
            // the player gets a plain line; the exception (path, .NET message, stack) goes to the log only
            catch (Exception ex) { Entry.Error("Saving presets.json (loadout \"" + def?.Label + "\")", ex); return "Could not save \"" + def?.Label + "\": ALM could not write its loadout file (presets.json). See the log for details."; }
        }

        public static string FreeLabel(string aircraft)
        {
            var have = new HashSet<string>(For(aircraft).Select(d => d.Label), StringComparer.OrdinalIgnoreCase);
            for (int i = 1; ; i++) if (!have.Contains("Custom " + i)) return "Custom " + i;
        }
    }

    /// Every custom loadout ever readied, by its game name:  <user folder>/custom_loadouts.json.
    /// A name is derived from the content, so an entry never changes; saves and reloaded aircraft find their
    /// loadout here whatever mission they belong to.
    internal static class Registry
    {
        const int Keep = 3000;
        static Dictionary<string, LoadoutDef> _byName;
        static List<string> _order;
        static string File_ => Path.Combine(Entry.UserDir, "custom_loadouts.json");

        static void Load()
        {
            if (_byName != null) return;
            _byName = new Dictionary<string, LoadoutDef>(StringComparer.Ordinal);
            _order = new List<string>();
            try
            {
                if (!File.Exists(File_)) return;
                foreach (var o in Json.A(Json.Parse(File.ReadAllText(File_)), "loadouts"))
                {
                    var d = LoadoutDef.FromJson(o);
                    if (d == null || _byName.ContainsKey(d.Name)) continue;
                    _byName[d.Name] = d; _order.Add(d.Name);
                }
            }
            catch (Exception ex) { Entry.Error("custom_loadouts.json (starting empty; the file is kept as .bad)", ex); Presets.TryKeepBad(File_); }
        }

        public static LoadoutDef Find(string name) { Load(); return name != null && _byName.TryGetValue(name, out var d) ? d : null; }

        public static void Remember(LoadoutDef def)
        {
            try
            {
                Load();
                string name = def.Name;
                if (_byName.ContainsKey(name))
                {
                    if (def.Label.Length > 0) _byName[name].Label = def.Label;
                    if (def.StationsHash.Length > 0) _byName[name].StationsHash = def.StationsHash;   // made again for the current stations
                    _order.Remove(name);
                }
                else _byName[name] = def;
                _order.Add(name);
                while (_order.Count > Keep) { _byName.Remove(_order[0]); _order.RemoveAt(0); }
                var root = new Dictionary<string, object> { ["format"] = 1, ["loadouts"] = _order.Select(n => (object)_byName[n].ToJson()).ToList() };
                WriteAtomically(File_, Json.Write(root));
            }
            catch (Exception ex) { Entry.Error("Saving custom_loadouts.json", ex); }
        }

        internal static void WriteAtomically(string path, string text)
        {
            string tmp = path + ".tmp";
            File.WriteAllText(tmp, text);
            if (File.Exists(path)) File.Replace(tmp, path, null); else File.Move(tmp, path);
        }
    }
}
