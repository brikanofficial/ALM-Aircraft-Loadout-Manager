#nullable disable
using System.Text;

namespace Alm.Core
{
    /// ALM's own display names of stores - raw or wrong names fixed, bombs as they are officially
    /// designated (US "MK 82", Soviet "FAB-500 M-62", French "SAMP Type 25", British "1000 lb MC Mk 13", Chinese "Type 250-3",
    /// Swedish "Sprängbomb m/71", "RB 74"). Shipped as ui/store_names_alm.ini (one ALM-owned file; the game's and other mods' files
    /// are not changed), one line per store:
    ///     store id = Name[, Nickname[, Type]]      ; source / reason
    /// as the game's language file ammunition_names (Name,Nickname,Type). An entry replaces the game's Name and Nickname (a Nickname
    /// left out = none); its Type, when given, replaces the game's Type (only for entries whose game Type is broken), else the game's
    /// Type stays. Precedence wherever ALM shows a store: (1) this table, (2) the game's merged English names, (3) the sheet's label.
    /// Lines starting with ';', '#' or '//' are comments; ';' ends an entry's text (names never contain one).
    /// Sections (a [section] line starts one; any other section, e.g. [StoreNames], holds store entries):
    ///   [Racks]     rack / group / container label = Name ; source - what the carriage and status texts show for a count entry's or a
    ///               stock option's rack_label (FORMAT 3d): "TwinMk83 = BRU-33". A key "aircraft/label" applies to that aircraft only
    ///               (one game group name on aircraft with different racks), a key ending in '*' to every label starting with the rest
    ///               ("KB44* = MW-1"). Lookup: aircraft/label, label, the longest matching prefix, then a store entry of that id.
    ///   [Distinct]  mod store = base-game store ; why - a pair reviewed as NOT the same real weapon although the names match (size ...):
    ///               ModDuplicates never hides the mod store behind that base store.
    ///   [Prefer]    store = preferred store ; why - copies of one weapon the user ranked ("usa_agm-114k = usa_agm-114k_hh": the French
    ///               Helicopter Package's AGM-114K below the US Naval Aviation one): on a station that offers the preferred store now
    ///               (Editor.PreferredOver) the store is not offered for picking - a HideModDuplicates hide, with the same switch (a loaded
    ///               one still shows, presets that load it still do). One preferred store per line (a store may have several lines);
    ///               a line that names the store itself, repeats a pair or would close a cycle (a = b, b = a) is not used (Problems).
    ///   [BaseCopy]  store = base ; why - a base-game store whose file a mod overrides with a broken copy (Brikan 2026-12-12: the French
    ///               Helicopter Package's fr_sneb rockets turn at 30 deg/s, its fr_l3 has no mass): while a mod's file wins, ALM loads
    ///               the base game's own file under a plugin name (Game/BaseCopies.cs, config.ini BaseCopies). Only the value "base".
    public sealed class StoreNames
    {
        public const string FileName = "store_names_alm.ini";

        public sealed class Entry { public string Store = "", Name = "", Nickname = "", Type = ""; public int Line; }

        readonly Dictionary<string, Entry> _map = new Dictionary<string, Entry>(StringComparer.OrdinalIgnoreCase);
        /// Store entries of one aircraft - key "aircraft/store" in the store section ("usmc_ah-1z/usn_lau-3a_apkws = LAU-61D/A
        /// (APKWS II)"): on that aircraft they come before the store's own entry; every other aircraft keeps it
        readonly Dictionary<string, Entry> _byAircraft = new Dictionary<string, Entry>(StringComparer.OrdinalIgnoreCase);
        /// The per-aircraft store entries (Store = "aircraft/store")
        public IEnumerable<Entry> AircraftEntries => _byAircraft.Values;
        /// [Racks] - exact keys ("label", "aircraft/label") and prefixes (key without its trailing '*'), longest first
        readonly Dictionary<string, Entry> _racks = new Dictionary<string, Entry>(StringComparer.OrdinalIgnoreCase);
        readonly List<KeyValuePair<string, Entry>> _rackPrefixes = new List<KeyValuePair<string, Entry>>();
        /// [Distinct] - "mod|base" pairs that are not the same weapon
        readonly Dictionary<string, Entry> _distinct = new Dictionary<string, Entry>(StringComparer.OrdinalIgnoreCase);
        /// [Prefer] - per store, the stores ranked above it (file order); the lines as read
        readonly Dictionary<string, List<string>> _prefer = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);
        readonly List<Entry> _preferEntries = new List<Entry>();
        /// [BaseCopy] - stores ALM loads from the base game's own file while a mod overrides it
        readonly Dictionary<string, Entry> _baseCopy = new Dictionary<string, Entry>(StringComparer.OrdinalIgnoreCase);
        static readonly List<string> NoStores = new List<string>();
        /// lines that were not used (no '=', empty name, a store given twice: the first one counts)
        public readonly List<string> Problems = new List<string>();
        public int Count => _map.Count;
        public IEnumerable<Entry> Entries => _map.Values;
        /// The [Racks] entries (Store = the key as written: "label", "aircraft/label" or "prefix*")
        public IEnumerable<Entry> RackEntries => _racks.Values.Concat(_rackPrefixes.Select(kv => kv.Value));
        public int RackCount => _racks.Count + _rackPrefixes.Count;
        /// The [Distinct] entries (Store = mod store, Name = base-game store)
        public IEnumerable<Entry> DistinctEntries => _distinct.Values;
        /// [NotOffered] - stores no player picks by hand on any aircraft (2.0.7: cargo and paratroopers); premade loadouts keep them
        readonly HashSet<string> _notOffered = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        public bool NotOffered(string store) => !string.IsNullOrWhiteSpace(store) && _notOffered.Contains(store.Trim());
        public int NotOfferedCount => _notOffered.Count;
        /// 2026-12-28: "store@aircraft:W1S1,W1S2 = why" - not picked by hand on these stations of one aircraft (the rear places of the J-35's bay)
        readonly HashSet<string> _notOfferedAt = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        public bool NotOffered(string store, string aircraft, string station) =>
            NotOffered(store) || !string.IsNullOrWhiteSpace(store) && _notOfferedAt.Contains(store.Trim() + "@" + aircraft + ":" + station);
        public int NotOfferedAtCount => _notOfferedAt.Count;
        /// The [Prefer] entries (Store = the store not offered, Name = the store ranked above it)
        public IEnumerable<Entry> PreferEntries => _preferEntries;
        public int PreferCount => _preferEntries.Count;
        /// The [BaseCopy] entries (Store = the store, Name = "base")
        public IEnumerable<Entry> BaseCopyEntries => _baseCopy.Values;
        public int BaseCopyCount => _baseCopy.Count;
        /// A [BaseCopy] line lists this store: ALM loads the base game's own file of it while a mod's copy wins.
        public bool WantsBaseCopy(string store) => !string.IsNullOrWhiteSpace(store) && _baseCopy.ContainsKey(store.Trim());

        /// The table the running game uses (Entry loads ui/store_names_alm.ini at start); empty = the game's own names.
        public static StoreNames Active = new StoreNames();

        public static StoreNames Parse(string text)
        {
            var t = new StoreNames();
            string section = "";
            var lines = (text ?? "").Replace("\r\n", "\n").Replace('\r', '\n').Split('\n');
            for (int i = 0; i < lines.Length; i++)
            {
                string s = lines[i].Trim();
                if (i == 0 && s.Length > 0 && s[0] == '﻿') s = s.Substring(1).Trim();
                if (s.Length == 0 || s[0] == ';' || s[0] == '#' || s.StartsWith("//", StringComparison.Ordinal)) continue;
                if (s[0] == '[') { int close = s.IndexOf(']'); section = (close > 1 ? s.Substring(1, close - 1) : s.Substring(1)).Trim().ToLowerInvariant(); continue; }
                int c = s.IndexOf(';');
                if (c >= 0) s = s.Substring(0, c).Trim();
                int eq = s.IndexOf('=');
                if (eq <= 0) { t.Problems.Add("line " + (i + 1) + ": no 'store = name'"); continue; }
                string key = s.Substring(0, eq).Trim();
                var f = s.Substring(eq + 1).Split(',');
                var e = new Entry { Store = key, Name = f[0].Trim(), Nickname = f.Length > 1 ? f[1].Trim() : "", Type = f.Length > 2 ? f[2].Trim() : "", Line = i + 1 };
                if (key.Length == 0 || e.Name.Length == 0) { t.Problems.Add("line " + (i + 1) + ": empty store or name"); continue; }
                if (section == "racks")
                {
                    e.Name = s.Substring(eq + 1).Trim();           // a rack name may contain a comma
                    if (key.EndsWith("*", StringComparison.Ordinal))
                    {
                        string pre = key.Substring(0, key.Length - 1);
                        if (pre.Length == 0 || t._rackPrefixes.Exists(kv => string.Equals(kv.Key, pre, StringComparison.OrdinalIgnoreCase))) { t.Problems.Add("line " + (i + 1) + ": rack prefix " + key + " empty or given twice"); continue; }
                        t._rackPrefixes.Add(new KeyValuePair<string, Entry>(pre, e));
                        t._rackPrefixes.Sort((a, b) => b.Key.Length.CompareTo(a.Key.Length));
                    }
                    else if (t._racks.ContainsKey(key)) { t.Problems.Add("line " + (i + 1) + ": rack " + key + " given twice (line " + t._racks[key].Line + " counts)"); continue; }
                    else t._racks[key] = e;
                    continue;
                }
                if (section == "prefer")
                {
                    string pref = s.Substring(eq + 1).Trim();
                    if (pref.IndexOfAny(new[] { ',', ' ', '\t', '|' }) >= 0) { t.Problems.Add("line " + (i + 1) + ": [Prefer] takes one store id after '='"); continue; }
                    if (string.Equals(key, pref, StringComparison.OrdinalIgnoreCase)) { t.Problems.Add("line " + (i + 1) + ": " + key + " is preferred to itself"); continue; }
                    if (t.Prefers(pref, key)) { t.Problems.Add("line " + (i + 1) + ": prefer pair " + key + " = " + pref + " given twice"); continue; }
                    if (t.RankedAbove(pref).Exists(x => string.Equals(x, key, StringComparison.OrdinalIgnoreCase))) { t.Problems.Add("line " + (i + 1) + ": " + key + " = " + pref + " would close a [Prefer] cycle (each would hide the other)"); continue; }
                    e.Name = pref;
                    if (!t._prefer.TryGetValue(key, out var above)) t._prefer[key] = above = new List<string>();
                    above.Add(pref);
                    t._preferEntries.Add(e);
                    continue;
                }
                if (section == "notoffered")
                {
                    if (key.IndexOfAny(new[] { ' ', '\t', '|', '/' }) >= 0) { t.Problems.Add("line " + (i + 1) + ": [NotOffered] takes one store id before '='"); continue; }
                    int amp = key.IndexOf('@'), col = key.IndexOf(':');
                    if (amp >= 0 || col >= 0)
                    {
                        var ids = col > amp + 1 && amp > 0 ? key.Substring(col + 1).Split(',') : new string[0];
                        if (ids.Length == 0 || ids.Any(x => x.Length == 0)) { t.Problems.Add("line " + (i + 1) + ": [NotOffered] takes 'store@aircraft:station,station'"); continue; }
                        foreach (var id in ids)
                            if (!t._notOfferedAt.Add(key.Substring(0, col + 1) + id)) t.Problems.Add("line " + (i + 1) + ": [NotOffered] " + key.Substring(0, col + 1) + id + " given twice");
                        continue;
                    }
                    if (!t._notOffered.Add(key)) { t.Problems.Add("line " + (i + 1) + ": [NotOffered] " + key + " given twice"); continue; }
                    continue;
                }
                if (section == "basecopy")
                {
                    if (!string.Equals(e.Name, "base", StringComparison.OrdinalIgnoreCase) || f.Length > 1) { t.Problems.Add("line " + (i + 1) + ": [BaseCopy] takes 'store = base'"); continue; }
                    if (key.IndexOfAny(new[] { ' ', '\t', '|', '/' }) >= 0) { t.Problems.Add("line " + (i + 1) + ": [BaseCopy] takes one store id before '='"); continue; }
                    if (t._baseCopy.ContainsKey(key)) { t.Problems.Add("line " + (i + 1) + ": [BaseCopy] " + key + " given twice (line " + t._baseCopy[key].Line + " counts)"); continue; }
                    e.Name = "base";
                    t._baseCopy[key] = e;
                    continue;
                }
                if (section == "distinct")
                {
                    string pair = key + "|" + e.Name;
                    if (t._distinct.ContainsKey(pair)) { t.Problems.Add("line " + (i + 1) + ": distinct pair " + pair + " given twice"); continue; }
                    t._distinct[pair] = e;
                    continue;
                }
                if (key.IndexOf('/') > 0)                         // "aircraft/store" - that aircraft only
                {
                    if (key.EndsWith("/", StringComparison.Ordinal)) { t.Problems.Add("line " + (i + 1) + ": '" + key + "' names no store"); continue; }
                    if (t._byAircraft.ContainsKey(key)) { t.Problems.Add("line " + (i + 1) + ": " + key + " given twice (line " + t._byAircraft[key].Line + " counts)"); continue; }
                    t._byAircraft[key] = e;
                    continue;
                }
                if (t._map.ContainsKey(key)) { t.Problems.Add("line " + (i + 1) + ": " + key + " given twice (line " + t._map[key].Line + " counts)"); continue; }
                t._map[key] = e;
            }
            return t;
        }

        /// The file's table; an empty one (with the reason in Problems) when the file is missing or unreadable.
        public static StoreNames Load(string path)
        {
            try
            {
                if (!File.Exists(path)) { var t = new StoreNames(); t.Problems.Add("not found: " + path); return t; }
                return Parse(File.ReadAllText(path, Encoding.UTF8));
            }
            catch (Exception ex) { var t = new StoreNames(); t.Problems.Add("unreadable: " + path + " (" + ex.Message + ")"); return t; }
        }

        public Entry Find(string store) => string.IsNullOrWhiteSpace(store) ? null : _map.TryGetValue(store.Trim(), out var e) ? e : null;

        /// Precedence 1 over 2: the store's entry as a game name entry (Found), its Type when given, else the game's Type; no entry =
        /// the game's entry unchanged (may be null / not found: the caller falls back to the sheet's label).
        /// The entry of this store on this aircraft ("aircraft/store"), else the store's own entry.
        public Entry Find(string store, string aircraft)
        {
            if (!string.IsNullOrWhiteSpace(store) && !string.IsNullOrWhiteSpace(aircraft) && _byAircraft.TryGetValue(aircraft.Trim() + "/" + store.Trim(), out var a)) return a;
            return Find(store);
        }

        /// Apply with the aircraft's own entry first.
        public GameName Apply(string store, GameName game, string aircraft)
        {
            var e = Find(store, aircraft);
            if (e == null) return game;
            return new GameName { Name = e.Name, Nickname = e.Nickname, Type = e.Type.Length > 0 ? e.Type : game?.Type ?? "", Found = true };
        }

        public GameName Apply(string store, GameName game)
        {
            var e = Find(store);
            if (e == null) return game;
            return new GameName { Name = e.Name, Nickname = e.Nickname, Type = e.Type.Length > 0 ? e.Type : game?.Type ?? "", Found = true };
        }

        /// A rack label (FORMAT 3d rack_label) that is a store id with an entry reads as that entry's name ("mr_viggen_m71_rack4" ->
        /// "4-bomb rack"); any other label stays as it is. A [Racks] entry first (RackEntry).
        /// The name of a rack / group / container label on an aircraft: its [Racks] entry ("aircraft/label", "label", the longest
        /// "prefix*"), else the entry of a store with that id, else the label itself.
        public string RackLabel(string label, string aircraft) => RackEntry(label, aircraft)?.Name ?? Find(label)?.Name ?? label ?? "";

        /// The [Racks] entry a label resolves to, or null.
        public Entry RackEntry(string label, string aircraft = null)
        {
            if (string.IsNullOrWhiteSpace(label)) return null;
            string l = label.Trim();
            if (!string.IsNullOrEmpty(aircraft) && _racks.TryGetValue(aircraft.Trim() + "/" + l, out var a)) return a;
            if (_racks.TryGetValue(l, out var e)) return e;
            foreach (var kv in _rackPrefixes) if (l.StartsWith(kv.Key, StringComparison.OrdinalIgnoreCase)) return kv.Value;
            return null;
        }

        /// The stores [Prefer] lines rank above this one ("store = preferred"), in file order; none: an empty list.
        public IReadOnlyList<string> PreferredTo(string store) =>
            !string.IsNullOrWhiteSpace(store) && _prefer.TryGetValue(store.Trim(), out var l) ? l : NoStores;

        /// A [Prefer] line "over = preferred" exists.
        public bool Prefers(string preferred, string over) =>
            !string.IsNullOrWhiteSpace(preferred) && PreferredTo(over).Any(p => string.Equals(p, preferred.Trim(), StringComparison.OrdinalIgnoreCase));

        /// Every store [Prefer] lines rank above this one, directly or through others ("a = b", "b = c": b and c above a),
        /// nearest first; none: an empty list. (Parse refuses a line "x = y" when x is already above y: a cycle.)
        public List<string> RankedAbove(string store)
        {
            var r = new List<string>();
            if (string.IsNullOrWhiteSpace(store)) return r;
            var seen = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { store.Trim() };
            var todo = new Queue<string>(); todo.Enqueue(store.Trim());
            while (todo.Count > 0)
                foreach (var p in PreferredTo(todo.Dequeue()))
                    if (seen.Add(p)) { r.Add(p); todo.Enqueue(p); }
            return r;
        }

        /// A [Distinct] entry says the two stores are not the same weapon.
        public bool Distinct(string modStore, string baseStore) =>
            !string.IsNullOrEmpty(modStore) && !string.IsNullOrEmpty(baseStore) && _distinct.ContainsKey(modStore.Trim() + "|" + baseStore.Trim());
    }
}
