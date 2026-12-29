#nullable disable
using System.Text.RegularExpressions;

namespace Alm.Core
{
    // The station close-up - weapon types first, then the stores of a type; the game's own names; icons;
    // reference-sheet lookup. The store page's family row is a label, every version its own button. No game types here.

    /// The game's own name entry of a store (language file ammunition_names: ref=Name,Nickname,Type,Description).
    public sealed class GameName
    {
        public string Name = "", Nickname = "", Type = ""; public bool Found;
        public string Full => Nickname.Length > 0 ? Name + " " + Nickname : Name;
        /// "Name,Nickname,Type,Description" -> entry (null / empty text = not found)
        public static GameName Parse(string raw)
        {
            var g = new GameName();
            if (string.IsNullOrWhiteSpace(raw)) return g;
            var a = raw.Split(',');
            g.Name = a[0].Trim(); g.Nickname = a.Length > 1 ? a[1].Trim() : ""; g.Type = a.Length > 2 ? a[2].Trim() : "";
            g.Found = g.Name.Length > 0;
            return g;
        }
    }

    /// One version a station can load: its sheet family, store, game name / type, year, availability and the count it would load.
    public sealed class VersionItem
    {
        public Station St; public StationFamily Fam; public string Store = ""; public GameName N = new GameName();
        public string Type = ""; public int Year; public string Why; public int Count = 1; public bool Loaded; public string Icon = "";
        public bool Available => Why == null;
        public string Designation => CloseUp.Designation(N.Name);
        /// The items this one stands for after CloseUp.Merge - the same store offered by several families (a
        /// clearance-dated alias "mk-82~1993" beside "mk-82") or by several stations of a merged square (F-14B L2/3: AIM-7 on L3 stock,
        /// on L2 from a chart). This item is the one a click loads (CloseUp.Merge picks it); empty before merging.
        public List<VersionItem> Sources = new List<VersionItem>();
    }

    public sealed class TypeItem
    {
        public string Type = ""; public int Group; public bool Available, Loaded; public int FirstYear;
        public VersionItem Rep; public List<string> Families = new List<string>();
    }

    public sealed class FamilyRow
    {
        public string Designation = "", Nickname = ""; public int Count = 1; public bool Loaded;
        public List<VersionItem> Versions = new List<VersionItem>();
        /// Display only: the version whose icon / nickname the family label shows - the loaded one, else the latest available
        /// in the mission year, else the first. Nothing loads it: versions of a family differ in size, so the label is not a button.
        public VersionItem Shown;
        public string Name => (Designation + " " + Nickname).Trim();
    }

    /// A version button of the store page: loads exactly this version; dimmed and inert when the version is not available
    /// (mission year, nation); outlined when it is the loaded one.
    public sealed class VersionButton
    {
        public VersionItem Item; public string Text = ""; public bool Enabled, Outlined;
    }

    /// One row of the store page: the family LABEL (designation + nickname + "×N", hover tag = the family name only; not
    /// clickable, no right-click) and one button per version, also when the family has a single version.
    public sealed class StoreRow
    {
        public FamilyRow Family;
        public string Label = "", Note = "", Tag = "";
        /// display only: the icon of the label
        public VersionItem Icon;
        /// no version of the family is available (the label is shown dimmed)
        public bool Dim;
        public List<VersionButton> Buttons = new List<VersionButton>();
    }

    /// One button of the close-up count stepper ("-" / "+"): the count it steps to and how the stores then hang.
    public sealed class StepButton
    {
        public int By, To; public string Carriage = ""; public bool Enabled; public string Text = "", Key = "";
        /// Why the count it steps to cannot be loaded now ("from 1993": only a clearance-dated family offers it); null = it can
        public string Why;
        /// The rack the count it steps to hangs on (its count entry's rack_label: "RPK-10", "MER-5E" ...); "" = none / unknown
        public string RackLabel = "";
    }

    /// The close-up count stepper of a station that carries a bomb family on a rack: "- N +" and the carriage
    /// ("on the pylon", "on the adapter", "TER", "MER", a rack's name).
    public sealed class CountStepper
    {
        public string Station = ""; public int Count; public string Carriage = "", CarriageText = "";
        public StepButton Minus, Plus;
        public List<(int Count, string Carriage)> Steps = new List<(int, string)>();
    }

    public static class CloseUp
    {
        /// "on the pylon" / "on the adapter" / "TER" / "MER" / the rack's own name / "" (bays). A TER / MER carriage with a rack
        /// name of its own (ALM's MER-5E, BRU-3A/A, Chinese 6-bomb rack, B-52 I-beam MERs) shows that name, not the generic "MER".
        /// A rack label that is a store id with an entry in ALM's names (StoreNames.RackLabel) reads as that name.
        /// A label with a [Racks] entry of ALM's names reads as its rack's real name ("TwinMk83" -> "BRU-33", "AGM114Up" -> "M299");
        /// aircraft = the sheet's aircraft, for entries of one aircraft ("usmc_ah-1w/AGM114 = M272").
        public static string CarriageText(string carriage, string rackLabel = "", StoreNames alm = null, string aircraft = null) =>
            CarriageOf(carriage, RackName(rackLabel, aircraft, alm));

        /// The name of a rack / group / container label as ALM shows it in carriage and status texts (StoreNames.RackLabel).
        public static string RackName(string rackLabel, string aircraft = null, StoreNames alm = null) => (alm ?? StoreNames.Active).RackLabel(rackLabel, aircraft);

        static string CarriageOf(string carriage, string rackLabel) => carriage switch
        {
            "pylon" => "on the pylon", "adapter" => "on the adapter", "bay" => "",
            "TER" or "MER" => string.IsNullOrEmpty(rackLabel) || string.Equals(rackLabel, "TER", StringComparison.OrdinalIgnoreCase)
                              || string.Equals(rackLabel, "MER", StringComparison.OrdinalIgnoreCase) ? carriage : rackLabel,
            "rack" => string.IsNullOrEmpty(rackLabel) ? "rack" : rackLabel, _ => carriage ?? "",
        };

        /// The count stepper of a station, or null (nothing loaded, or its family offers one count only).
        public static CountStepper Stepper(Editor ed, Station st)
        {
            if (ed == null || st == null) return null;
            var steps = ed.CountSteps(st);
            if (steps.Count < 2) return null;
            var cur = ed.Resolved(st);
            // The counts of every family carrying this weapon here, each from its own year - a year-gated count is a
            // disabled step whose tooltip names the year ("×4 from 1993")
            var opts = ed.CountOptions(st, cur.Fam, cur.Version);
            var s = new CountStepper { Station = st.Id, Count = cur.Count, Carriage = cur.Carriage, CarriageText = CarriageText(cur.Carriage, cur.RackLabel, ed.Names, ed.Sheet?.Aircraft), Steps = steps };
            int i = steps.FindIndex(x => x.Count == cur.Count);
            StepButton B(int by)
            {
                int j = i < 0 ? (by > 0 ? steps.FindIndex(x => x.Count > cur.Count) : steps.FindLastIndex(x => x.Count < cur.Count)) : i + by;
                var b = new StepButton { By = by, Key = "count|" + st.Id + "|" + (by > 0 ? "+" : "-"), Text = by > 0 ? "+" : "−" };
                if (j < 0 || j >= steps.Count) { b.Enabled = false; b.To = cur.Count; return b; }
                b.To = steps[j].Count; b.Carriage = steps[j].Carriage;
                var o = opts.Find(x => x.Count == b.To);
                b.RackLabel = o?.RackLabel ?? "";     // the target count's own rack, not the current pick's
                b.Why = o?.Why;
                b.Enabled = b.Why == null;
                return b;
            }
            s.Minus = B(-1); s.Plus = B(1);
            return s;
        }

        public static readonly string[] GroupNames = { "Air-to-air", "Air-surface", "Bombs", "Rockets", "Underwater", "Other" };
        static readonly string[] Order = { "IR AAM", "SARH AAM", "AR AAM", "BR AAM", "AAM", "ARM", "ASM", "Land Attack", "Guided Bomb", "Bomb", "Cluster Bomb" };
        static readonly Regex Air = new Regex(@"AAM$", RegexOptions.IgnoreCase);
        static readonly Regex Surface = new Regex(@"\b(ASM|ARM|Land Attack|Land Strike|ASuW|AGM|Anti[- ]?Ship|Anti[- ]?Radiation|Cruise)\b", RegexOptions.IgnoreCase);
        static readonly Regex Bombs = new Regex(@"Bomb", RegexOptions.IgnoreCase);
        static readonly Regex Rockets = new Regex(@"FFAR|Rocket", RegexOptions.IgnoreCase);
        static readonly Regex Under = new Regex(@"Torpedo|Sonobuoy|\bASW\b|\bDC\b|Depth", RegexOptions.IgnoreCase);
        // "MK 82" (the US Navy MARK form, ui/store_names_alm.ini) is a base designation too: "MK 82 Snakeye" -> "MK 82"
        static readonly Regex Des = new Regex(@"^(?:[A-Za-z]+-\d+|MK \d+)");

        /// Group row of a game Type: 0 Air-to-air (ends "AAM"), 1 Air-surface, 2 Bombs, 3 Rockets, 4 Underwater, 5 Other.
        public static int GroupOf(string type)
        {
            type = type ?? "";
            if (Air.IsMatch(type.Trim())) return 0;
            if (Surface.IsMatch(type)) return 1;
            if (Bombs.IsMatch(type)) return 2;
            if (Rockets.IsMatch(type)) return 3;
            if (Under.IsMatch(type)) return 4;
            return 5;
        }

        /// Sort key: group, then IR AAM, SARH AAM, AR AAM, BR AAM, AAM, ARM, ASM, Land Attack, Guided Bomb, Bomb, Cluster Bomb, then A-Z.
        public static (int, int, string) Rank(string type)
        {
            int i = Array.FindIndex(Order, o => string.Equals(o, type, StringComparison.OrdinalIgnoreCase));
            return (GroupOf(type), i < 0 ? 99 : i, (type ?? "").ToLowerInvariant());
        }

        /// Base designation of a game Name ("AIM-120C7" -> "AIM-120", "GBU-31(V)1" -> "GBU-31", "MK 82 Snakeye" -> "MK 82"); else the name itself.
        public static string Designation(string name)
        {
            var m = Des.Match(name ?? "");
            return m.Success ? m.Value : (name ?? "");
        }

        /// A type for a store the game names without one (tanks, some mod stores): from the sheet's store type.
        public static string FallbackType(string sheetType) => (sheetType ?? "").ToLowerInvariant() switch
        {
            "fueltank" => "Fuel tank", "container" => "Pod", "missile" => "Missile", "bomb" => "Bomb", "torpedo" => "Torpedo",
            "airdepthcharge" => "Depth charge", "aerialrocket" => "Rocket", "sonobuoy" => "Sonobuoy", "paratrooper" => "Paratroopers",
            "" => "Other", var x => char.ToUpperInvariant(x[0]) + x.Substring(1),
        };

        /// The name ALM shows for a store: ALM's own name (StoreNames: ui/store_names_alm.ini; alm = null = the running game's
        /// table StoreNames.Active), else the game's name, else the sheet's label (FORMAT 3b `label`: the family's version - or,
        /// for a store named outside its family (bay lines, buoys, summaries), any family's version of it), else the file name without
        /// prefix; the entry's / the game's Type when given, else FallbackType of the version's / family's sheet type.
        public static GameName Named(GameName raw, Sheet sh, StationFamily f, string store, StoreNames alm = null)
        {
            var sf = sh?.FindSheetFamily(f?.Family ?? "");
            var v = sf?.Find(store) ?? SheetVersion(sh, store);
            raw = (alm ?? StoreNames.Active).Apply(store, raw, sh?.Aircraft);   // an entry of this aircraft first
            var g = new GameName { Found = raw != null && raw.Found };
            if (g.Found) { g.Name = raw.Name; g.Nickname = raw.Nickname; g.Type = raw.Type; }
            if (g.Name.Length == 0) g.Name = v != null && v.Label.Length > 0 ? v.Label : Label(store);
            string sheetType = v?.Type.Length > 0 ? v.Type : sf?.Type ?? f?.Type ?? "";
            // Every fuel tank is "Fuel tank" - the game's language entries give tanks no type, "Fuel Tank" or, in the
            // US Naval Aviation pack (Workshop 3737267013, language_en/ammunition_names.ini: usn_tank_370_f-18=F-18 Fule Tanks,,Fule Tank),
            // a misspelled one, which would give the F/A-18 close-up a "Fule Tank" type button of its own (the name's "Fule" is
            // corrected by the store's entry in ui/store_names_alm.ini)
            if (string.Equals(sheetType, "fueltank", StringComparison.OrdinalIgnoreCase)) g.Type = FallbackType(sheetType);
            // An air-to-air missile is typed by its guidance, as the base game does it: most mods (and ALM's own missiles) call every one
            // "AAM", some "BVRAAM" or the missile's own name, so one family stood under two or three type buttons (AIM-9P-5 "AAM" beside
            // AIM-9M "IR AAM"; Brikan 2026-12-29). A Type in ALM's own entry still wins (the unguided AIR-2A).
            // Laser guidance is a word of ALM's own: "BR AAM", beam riding (Starstreak; Brikan 2026-12-29).
            string aam = v != null && v.Beam ? "BR AAM" : AamType(v?.Icon);
            if (aam != null && !((alm ?? StoreNames.Active).Find(store, sh?.Aircraft)?.Type.Length > 0)) g.Type = aam;
            if (g.Type.Length == 0) g.Type = FallbackType(sheetType);
            return g;
        }

        /// The base game's type word of an air-to-air missile from its sheet icon, which carries the missile file's guidance
        /// (alm2/icons.py: GuidanceType 1 infrared, 2 semi-active radar, 3 active radar); null = another store or another guidance.
        public static string AamType(string icon) =>
            string.IsNullOrEmpty(icon) ? null : icon.Contains("_aam_ir") ? "IR AAM" : icon.Contains("_aam_sarh") ? "SARH AAM" : icon.Contains("_aam_arh") ? "AR AAM" : null;

        /// The sheet's version of a store in any of its families (the first with a label); null = none.
        public static FamilyVersion SheetVersion(Sheet sh, string store)
        {
            if (sh == null || string.IsNullOrEmpty(store)) return null;
            FamilyVersion any = null;
            foreach (var sf in sh.Families) { var v = sf.Find(store); if (v == null) continue; if (v.Label.Length > 0) return v; any = any ?? v; }
            return any;
        }

        static string Label(string store)
        {
            string s = store ?? ""; int u = s.IndexOf('_');
            return (u > 0 && u < s.Length - 1 ? s.Substring(u + 1) : s).ToUpperInvariant();
        }

        /// Every version the station can load, with name, type, year gating and the count a pick would carry.
        public static List<VersionItem> Items(Editor ed, Station st, Func<string, GameName> names)
        {
            var r = new List<VersionItem>();
            if (st == null) return r;
            var sh = ed.Sheet; var cur = ed.Resolved(st);
            foreach (var f in st.Families)
            {
                if (ed.HidesFamily(st, f) && !(cur.Carries && cur.Fam == f)) continue;   // another nation's store is not listed (unless loaded)
                string nationWhy = ed.EnforceNations ? Picking.NationReason(st, f, ed.Nation) : null;
                int count = cur.Carries && cur.Fam == f ? cur.Count : ed.DefaultCount(st, f);
                var versions = f.Versions.Count > 0 ? f.Versions : new List<string> { f.Default };
                foreach (var v in versions)
                {
                    if (string.IsNullOrEmpty(v)) continue;
                    if (Rules.InstalledReason(v, sh) != null) continue;  // not in the running game (nor an original it stands in for) - not offered
                    bool loaded = cur.Carries && cur.Fam == f && string.Equals(cur.Version, v, StringComparison.OrdinalIgnoreCase);
                    // HideModDuplicates: a mod's copy of a weapon the base game offers here is not listed (unless loaded)
                    if (!loaded && !(cur.Carries && string.Equals(cur.Version, v, StringComparison.OrdinalIgnoreCase)) && ed.HidesVersion(st, v)) continue;
                    var n = Named(names?.Invoke(v), sh, f, v, ed.Names);
                    r.Add(new VersionItem
                    {
                        St = st, Fam = f, Store = v, N = n, Type = n.Type, Year = Picking.VersionYear(sh, f, v),
                        Why = Picking.VersionReason(sh, f, v, ed.RuleYear) ?? nationWhy ?? (ed.EnforceNations ? Picking.VersionNationReason(f, v, ed.Nation, ed.RuleYear) : null), Count = count,
                        Loaded = loaded,
                        Icon = sh.FindSheetFamily(f.Family)?.Find(v)?.Icon ?? "",
                    });
                }
            }
            return r;
        }

        /// The items of a square's stations (one station, or every station of a merged square), merged so that each store
        /// is offered once (CloseUp.Merge).
        /// On a merged square (F-14 L2/3) an entry whose station would be blocked (its click crossed out) loads on another station of the
        /// square that is free, when one is.
        public static List<VersionItem> ItemsFor(Editor ed, IEnumerable<Station> stations, Func<string, GameName> names)
        {
            var list = (stations ?? Enumerable.Empty<Station>()).Where(s => s != null).ToList();
            var merged = Merge(list.SelectMany(s => Items(ed, s, names)).ToList());
            if (ed == null || list.Count < 2) return merged;
            for (int k = 0; k < merged.Count; k++)
            {
                var i = merged[k];
                if (i.Loaded || !i.Available || i.Sources.Select(s => s.St).Distinct().Count() < 2) continue;
                if (ed.PickBlockers(e => e.PickStore(i.St.Id, i.Fam.Family, i.Store)).Count == 0) continue;
                var free = i.Sources.FirstOrDefault(s => s != i && s.Available && s.St != i.St && ed.PickBlockers(e => e.PickStore(s.St.Id, s.Fam.Family, s.Store)).Count == 0);
                if (free == null) continue;
                free.Sources = i.Sources; i.Sources = new List<VersionItem>();
                merged[k] = free;
            }
            return merged;
        }

        /// One item per store: several families of a station (a clearance-dated alias "mk-82~1993" beside "mk-82", a chart
        /// family beside a stock one) or several stations of a merged square may offer the same store, which the store page would show two or
        /// three times ("MK 82 [MK 82] [MK 82 grayed]", F-14B L2/3 AIM-7E…7P twice). The item kept - the one a click loads - is the loaded
        /// one, else one available now (a family without "~" first, then list order: the square's main station first), else the one
        /// available first (its year is the one the grayed button names). Counts stay per family: Editor.CountOptions merges them for the
        /// loaded store, each count from its own family's year.
        public static List<VersionItem> Merge(List<VersionItem> items)
        {
            var r = new List<VersionItem>();
            if (items == null) return r;
            foreach (var group in items.GroupBy(i => i.Store ?? "", StringComparer.OrdinalIgnoreCase))
            {
                var all = group.ToList();
                var keep = all.FirstOrDefault(i => i.Loaded)
                    ?? all.Where(i => i.Available).OrderBy(i => IsAlias(i.Fam) ? 1 : 0).FirstOrDefault()
                    ?? all.OrderBy(i => i.Year).ThenBy(i => IsAlias(i.Fam) ? 1 : 0).First();
                keep.Sources = all;
                r.Add(keep);
            }
            return r;
        }

        /// A clearance-dated alias family ("mk-82~1993", FORMAT 3c chart clearance gate).
        public static bool IsAlias(StationFamily f) => f != null && f.Family.IndexOf('~') > 0;

        /// The counts of a store page button for its tooltip - "×1-3" and the year-gated ones with their reason
        /// ("×1-3 · ×4-6 from 1993"); "" when the store has a single count that is allowed.
        public static string CountNote(Editor ed, VersionItem i)
        {
            if (ed == null || i?.St == null || i.Fam == null) return "";
            var opts = ed.CountOptions(i.St, i.Fam, i.Store);
            if (opts.Count == 0 || (opts.Count == 1 && opts[0].Why == null)) return "";
            var parts = new List<string>();
            var ok = opts.Where(o => o.Why == null).Select(o => o.Count).ToList();
            if (ok.Count > 0) parts.Add("×" + Ranges(ok));
            foreach (var g in opts.Where(o => o.Why != null).GroupBy(o => o.Why)) parts.Add("×" + Ranges(g.Select(o => o.Count).ToList()) + " " + g.Key);
            return string.Join(" · ", parts);
        }

        /// "1-3, 5" from [1, 2, 3, 5].
        public static string Ranges(List<int> n)
        {
            var s = n.Distinct().OrderBy(x => x).ToList();
            var parts = new List<string>();
            for (int i = 0; i < s.Count;)
            {
                int j = i;
                while (j + 1 < s.Count && s[j + 1] == s[j] + 1) j++;
                parts.Add(j > i ? s[i] + "-" + s[j] : s[i].ToString(System.Globalization.CultureInfo.InvariantCulture));
                i = j + 1;
            }
            return string.Join(", ", parts);
        }

        /// Page 1: the types the station can carry, in group / type order.
        public static List<TypeItem> Types(List<VersionItem> items)
        {
            var r = new List<TypeItem>();
            foreach (var t in items.Select(i => i.Type).Distinct(StringComparer.OrdinalIgnoreCase).OrderBy(t => Rank(t)))
            {
                var mine = items.Where(i => string.Equals(i.Type, t, StringComparison.OrdinalIgnoreCase)).ToList();
                var rows = Families(items, t);
                var loaded = mine.FirstOrDefault(i => i.Loaded);
                r.Add(new TypeItem
                {
                    Type = t, Group = GroupOf(t), Available = mine.Any(i => i.Available), Loaded = loaded != null,
                    FirstYear = mine.Min(i => i.Year), Rep = loaded ?? rows.Select(x => Latest(x.Versions)).FirstOrDefault(x => x != null) ?? mine[0],   // display only
                    Families = rows.Select(x => (x.Designation + " " + x.Nickname).Trim()).ToList(),
                });
            }
            return r;
        }

        /// Page 2: the stores of one type, one row per family (base designation of the game Name), in station family order.
        public static List<FamilyRow> Families(List<VersionItem> items, string type)
        {
            var r = new List<FamilyRow>();
            foreach (var i in items.Where(i => string.Equals(i.Type, type, StringComparison.OrdinalIgnoreCase)))
            {
                string d = i.Designation;
                var row = r.Find(x => string.Equals(x.Designation, d, StringComparison.OrdinalIgnoreCase) && x.Versions[0].Fam == i.Fam)
                          ?? r.Find(x => string.Equals(x.Designation, d, StringComparison.OrdinalIgnoreCase));
                if (row == null) r.Add(row = new FamilyRow { Designation = d });
                row.Versions.Add(i);
            }
            foreach (var row in r)
            {
                row.Shown = row.Versions.Find(v => v.Loaded) ?? Latest(row.Versions) ?? row.Versions[0];
                row.Nickname = row.Shown.N.Nickname; row.Count = row.Shown.Count; row.Loaded = row.Versions.Exists(v => v.Loaded);
            }
            return r;
        }

        /// Store page as drawn: per family a label (never a pick) and a button for EVERY version (single-version families too).
        public static List<StoreRow> StorePage(List<VersionItem> items, string type)
        {
            var r = new List<StoreRow>();
            foreach (var f in Families(items, type))
            {
                var row = new StoreRow { Family = f, Label = f.Name, Note = f.Count > 1 ? "×" + f.Count : "", Tag = f.Name, Icon = f.Shown, Dim = !f.Versions.Exists(v => v.Available) };
                foreach (var v in f.Versions) row.Buttons.Add(new VersionButton { Item = v, Text = v.N.Name, Enabled = v.Available, Outlined = v.Loaded });
                r.Add(row);
            }
            return r;
        }

        /// The latest version available in the mission year (greatest year; on a tie the later one in the list). Display only (type
        /// icon, family label icon) - nothing loads "the latest".
        public static VersionItem Latest(IEnumerable<VersionItem> versions)
        {
            VersionItem best = null;
            foreach (var v in versions) if (v.Available && (best == null || v.Year >= best.Year)) best = v;
            return best;
        }

        /// A station with only one type skips the types page.
        public static bool SkipTypes(List<TypeItem> types) => types.Count == 1;

        /// What the reference sheet shows for a station: the loaded weapon (for a rack: its rounds), or null when empty.
        public static string RefStore(Resolved r) => r != null && r.Carries ? r.Version : null;

        /// The reference entry of a store (case-insensitive ini name), or default.
        public static T FindEntry<T>(IEnumerable<T> entries, Func<T, string> iniRef, string store) where T : class
        {
            if (entries == null || string.IsNullOrEmpty(store)) return null;
            foreach (var e in entries) if (e != null && string.Equals(iniRef(e), store, StringComparison.OrdinalIgnoreCase)) return e;
            return null;
        }
    }

    /// What a click on a pick control does. A choice that clears nothing picks at once. A blocked (crossed-out) choice -
    /// its pick would clear loaded stations (Editor.PickBlockers) - picks only on a double-click (two clicks on the same control
    /// within Window seconds; the controls are rebuilt between clicks, so a control is known by its key); a single click changes
    /// nothing and the status line says why. One instance for the session (all decks, the internal stores window).
    public sealed class PickClicks
    {
        /// Double-click time in seconds (the Windows default).
        public double Window = 0.5;
        string _key; double _at;

        /// A click on the control `key` at `now` (seconds): true = do the pick. Not blocked: always; blocked: only as the second
        /// click of a double-click on the same control (the gate then resets, so a third click starts again).
        public bool Picks(string key, bool blocked, double now)
        {
            if (!blocked) { _key = null; return true; }
            if (_key != null && key == _key && now >= _at && now - _at <= Window) { _key = null; return true; }
            _key = key; _at = now;
            return false;
        }

        /// "Blocked by Left 3 (AIM-9M), Right 3 (AIM-9M) — double-click to replace".
        public string Blocked(IEnumerable<string> names) =>
            "Blocked by " + string.Join(", ", names ?? Enumerable.Empty<string>()) + " — double-click to replace";
    }

    /// Loadout icon lookup (ALM's own icon set in ui/loadout_icons): the sheet's icon name; else, for a torpedo-role,
    /// sonobuoy-type or split-radar name the installed set lacks, the generic name of the same era; else the same icon of another
    /// era; else a generic icon of the store type; else null (draw the name).
    public static class IconPick
    {
        static readonly string[] Eras = { "_2", "_3", "_1" };
        static readonly Regex RoleSuffix = new Regex(@"_(asw|asuw|dual|passive|active)(?=(_\d)?$)");
        static readonly Regex RadarSplit = new Regex(@"_(aam|agm)_(sarh|arh)(?=(_\d)?$)");

        public static string For(string icon, string sheetType, Func<string, bool> exists)
        {
            if (!string.IsNullOrEmpty(icon) && exists(icon)) return icon;
            // A role or split-radar icon the installed set lacks (medium_torpedo_asw_3, sonobuoy_active_2, medium_aam_sarh_2):
            // the generic one of the same era (medium_torpedo_3, sonobuoy_2, medium_aam_radar_2)
            string generic = string.IsNullOrEmpty(icon) ? null : RadarSplit.Replace(RoleSuffix.Replace(icon, ""), "_$1_radar");
            if (!string.IsNullOrEmpty(generic) && generic != icon && exists(generic)) return generic;
            foreach (var b in new[] { Base(icon), Base(generic), TypeBase(sheetType) })
            {
                if (string.IsNullOrEmpty(b)) continue;
                if (exists(b)) return b;
                foreach (var e in Eras) if (exists(b + e)) return b + e;
            }
            return null;
        }

        static string Base(string icon)
        {
            if (string.IsNullOrEmpty(icon)) return null;
            var m = Regex.Match(icon, @"^(.*)_\d$");
            return m.Success ? m.Groups[1].Value : icon;
        }

        public static string TypeBase(string sheetType) => (sheetType ?? "").ToLowerInvariant() switch
        {
            "missile" => "medium_aam_radar", "bomb" => "medium_bomb", "torpedo" => "medium_torpedo", "airdepthcharge" => "medium_depth_bomb",
            "aerialrocket" => "medium_rocket_single", "fueltank" => "medium_fueltank_2fin", "sonobuoy" => "sonobuoy", "container" => "pod_generic",
            "paratrooper" => "airdrop", _ => null,
        };
    }
}
