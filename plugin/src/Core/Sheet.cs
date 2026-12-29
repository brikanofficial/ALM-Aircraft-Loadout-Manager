#nullable disable
namespace Alm.Core
{
    public sealed class Variant
    {
        public int From; public string Store = "";
        public double MassKg, FuelKg; public string Icon = "";
        /// a container with rounds: the round file and the total rounds of the option (revision 5)
        public string Round = ""; public int Rounds;
    }

    public sealed class Option
    {
        public string Id = "empty"; public int System, Station; public string Value = ""; public string DateBased = "";
        public string Group = ""; public int Count; public int Year, Until;
        public List<Variant> Variants = new List<Variant>(); public List<string> Nations = new List<string>();
        /// revision 5 (FORMAT 3): weapon family of the unit store, stores of it placed, rack family (TER / MER / other / "") and its label
        public string Family = "", Rack = "", RackLabel = ""; public int FamilyCount;
        /// Research says the airframe never carried it (why + source): the Custom editor does not offer it and a saved custom
        /// loadout drops it; stock presets still load it. "" = offered as usual.
        public string Withdrawn = "";
        /// FORMAT 10b / 10c: the option's store stands in for these stores of the stock loadouts (`substituted_from`, a comma list) of
        /// the content layer `substitute_layer` ("base", "workshop:<id>"; informational); "" = no substitute. Parsed into Sheet.Substitutes.
        public string SubstitutedFrom = "", SubstituteLayer = "";
        /// A part store (kind "part", id "part:<SubModel>", value ""): a real pick without a station value; null on every other option
        public PartStore Part;
        /// A launcher written to a second game station of the row together with the option (the Ko-45's AKU-58); null = none
        public Companion Companion;
        public bool IsEmpty => Id == "empty" || (Value.Length == 0 && Part == null);
        /// The store part of the station value (before '|'): what a mirror station must also carry.
        public string StorePart { get { int i = Value.IndexOf('|'); return i < 0 ? Value : Value.Substring(0, i); } }
    }

    public sealed class Station
    {
        public string Id = ""; public int Order; public string Name = ""; public string Kind = "pylon";
        public string Side = "C"; public string Pair = "";
        public List<(int System, int Station)> Members = new List<(int, int)>();
        public List<Option> Options = new List<Option>();
        /// revision 5: one dropdown entry per weapon family, with versions and count tables
        public List<StationFamily> Families = new List<StationFamily>();
        public StationFamily FindFamily(string id) { foreach (var f in Families) if (f.Family == id) return f; return null; }
        /// 2.0.5: the family of a saved pick ("@family|version|count"): by its id, else the station's family of the same name
        /// (the id without its "~year") that lists the version. A family's "~year" follows its stores' first-service years, so a
        /// loadout saved before a year changed keeps an id the sheet no longer has (mk-82~1983 -> mk-82~1970, aa-8~1974 -> aa-8).
        /// 2.0.8: or the family that lists the store the old id was named after (mr_gripen_kepd350 -> kepd-350).
        public StationFamily FamilyFor(string id, string version)
        {
            var f = FindFamily(id);
            if (f != null || string.IsNullOrEmpty(id) || string.IsNullOrEmpty(version)) return f;
            string name = BaseName(id);
            foreach (var x in Families)
                if ((BaseName(x.Family) == name || x.Versions.Exists(v => string.Equals(v, name, System.StringComparison.OrdinalIgnoreCase))) && x.Versions.Exists(v => string.Equals(v, version, System.StringComparison.OrdinalIgnoreCase))) return x;
            return null;
        }
        static string BaseName(string family) { int i = family.IndexOf('~'); return i > 0 ? family.Substring(0, i) : family; }
        public double[] PosM = new double[3];
        /// revision 7 (FORMAT 13): square label, where the station sits in the compact row (main / slot / bay / buoys), the main a
        /// side slot sits under, the 1-based square and slot order; buoy rows: role (passive / active / VLAD)
        public string Short = "", Row = "", SlotOf = "", Role = ""; public int RowOrder, SlotOrder;
        /// revision 8: the rocket pod this tube belongs to ("" = none)
        public string Pod = "";
        public bool IsBuoy => Kind == "buoy";
        public bool IsBay => Kind == "bay";
        public Option Find(string id) { foreach (var o in Options) if (o.Id == id) return o; return null; }
        public Option Empty => Options.Count > 0 ? Options[0] : null;
    }

    public sealed class Conflict
    {
        public string A = "", AOption = "", B = "", BOption = "", Kind = ""; public bool Enforce; public double DistanceM = -1;
        /// A non-stock pair blocks when the stores overlap, touch a part, or touch each other (clearance with no gap);
        /// a clearance with a real gap (under the check margin) stays a "tight fit" note.
        public bool Blocks => Enforce && (Kind != "clearance" || DistanceM <= 0.0005);
    }
    /// Part condition (sheets with complete part rules): holds when the station carries a matching option.
    /// Option "" = any option, otherwise that option id. Group "*" = any, otherwise exactly that position group
    /// ("" = an option without a position group).
    public sealed class PartCond
    {
        public string Station = "", Option = "", Group = "*", Rack = "", Member = "";

        /// loaded: station id -> what it carries (null = pooled buoys: a store of some kind). Exactly one of option /
        /// rack / member / group decides, in that order (FORMAT.md section 5, revision 5).
        public bool Holds(Dictionary<string, PartPick> loaded)
        {
            if (!loaded.TryGetValue(Station, out var p)) return false;
            if (p == null) return Option.Length == 0 && Rack.Length == 0 && Member.Length == 0 && Group == "*";
            // A pod that is a part store hangs on no pylon or rail: it meets only a condition that names its own option, never
            // "any store on this station" (the stock loadouts the rules come from had the station empty while the pod showed)
            if (p.Option.StartsWith("part:", StringComparison.Ordinal)) return Option.Length > 0 && p.Option == Option;
            if (Option.Length > 0) return p.Option == Option;
            if (Rack.Length > 0) return string.Equals(p.Rack, Rack, StringComparison.OrdinalIgnoreCase);
            if (Member.Length > 0) return p.Member == Member;
            return Group == "*" || string.Equals(p.Group, Group, StringComparison.OrdinalIgnoreCase);
        }

    }

    /// What a station carries, as the part rules see it: the stock option (a count arrangement: its parts_option, else
    /// its option), the rack family, the game station "k.j" and the effective group (in memory: the source group).
    public sealed class PartPick
    {
        public string Option = "", Rack = "", Member = "", Group = "";
        /// Parts this pick must not show (CountEntry.PartsHide); Plan.HideList hides them unless another station's pick shows them
        public List<string> Hide;
        public static PartPick Of(Option op) => op == null ? null : new PartPick { Option = op.Id, Rack = op.Rack ?? "", Member = op.System + "." + op.Station, Group = op.Group ?? "" };
        public static PartPick Of(CountEntry e) => e == null ? null : new PartPick
        {
            Option = e.PartsOption.Length > 0 ? e.PartsOption : e.Option, Rack = e.Rack, Member = e.System + "." + e.Station, Group = e.InMemory ? e.SourceGroup : e.Group,
            Hide = e.PartsHide.Count > 0 ? e.PartsHide : null,
        };
    }

    public sealed class PartRule
    {
        public string Name = ""; public bool DefaultHidden; public bool Exact = true; public List<string> ShowWith = new List<string>();
        /// Split per station at run time (F-14 Phoenix pallets); null = shown / hidden whole
        public PartSplit Split;
        /// The rule of a pod that is a part store, or of a part that goes with one: only part options show it
        public bool IsPartStoreRule => Mode == "shown_when" && DefaultHidden && ShownWhen.Count > 0 && ShownWhen.TrueForAll(c => c.Option.StartsWith("part:", StringComparison.Ordinal));
        /// complete rule: "shown_when", "hidden_when", "preset" or "fixed"; "" = an old station rule (ShowWith / DefaultHidden)
        public string Mode = "";
        public List<PartCond> ShownWhen = new List<PartCond>(), HiddenWhen = new List<PartCond>();
        public bool HasConditions => Mode.Length > 0;

        /// Complete rule, evaluated exactly as FORMAT.md section 5 (revision 4) says and the generator validates it:
        /// 1. any shown_when condition holds -> visible (a store that hangs on the part always wins);
        /// 2. else any hidden_when condition holds -> hidden;
        /// 3. else mode "preset" with a base stock loadout (baseHide not null) -> as that loadout has it;
        /// 4. else the default.
        public bool HiddenFor(Dictionary<string, PartPick> loaded, List<string> baseHide)
        {
            foreach (var c in ShownWhen) if (c.Holds(loaded)) return false;
            foreach (var c in HiddenWhen) if (c.Holds(loaded)) return true;
            if (Mode == "preset" && baseHide != null) return baseHide.Contains(Name);
            return DefaultHidden;
        }
    }
    public sealed class Extra { public int System; public string Key = "", Value = ""; }
    public sealed class OtherSystem { public int System; public string Section = ""; }

    public sealed class StockPreset
    {
        public string Name = "", Nation = ""; public int Date;
        public Dictionary<string, string> Picks = new Dictionary<string, string>(StringComparer.Ordinal);
        public List<string> Hide = new List<string>(); public string SensorsToRemove = "";
        public List<Extra> Extras = new List<Extra>(); public List<OtherSystem> OtherSystems = new List<OtherSystem>();
        public string Key => Nation.Length == 0 ? Name : Name + "@" + Nation;
    }

    /// A station that carries one buoy type. Id = the sheet station of a stock buoy station ("" for a borrowed spare: a
    /// borrowed station never counts as loaded for the part rules); Parent = Station<j>Parent; SheetStation = the sheet
    /// row a spare belongs to ("" = no stock loadout uses it).
    public sealed class BuoyAnchor { public string Id = "", Parent = "", SheetStation = ""; public int System, Station; public double[] Position = new double[3], Rotation = new double[3]; }
    public sealed class BuoyType { public string Store = ""; public int From, Until; public double UnitMassKg; public int StoreYear; public string Icon = ""; public string Role = ""; public bool Withdrawn; public string SameAs = ""; public int ReplacedFrom; public string ReplacedBy = ""; }
    public sealed class SheetNote { public string Kind = "", Station = "", Loadout = "", Detail = ""; }
    public sealed class BuoyChute { public int Slot, System, Station; public string Group = ""; public double[] Position = new double[3], Rotation = new double[3]; }

    public sealed class BuoyData
    {
        public int Capacity;    // = Pool.Count
        public List<BuoyAnchor> Stations = new List<BuoyAnchor>();
        public List<BuoyType> Types = new List<BuoyType>();
        /// revision 4: every other station of the buoy weapon systems, unused ones first (candidates for extra types)
        public List<BuoyAnchor> Spare = new List<BuoyAnchor>();
        /// The pool: every position of every stock buoy group, in dealing order (station, group, index). Its size is the
        /// sum of the stock groups' capacities; several buoys may share a chute point, exactly as stock loads them.
        public List<BuoyChute> Pool = new List<BuoyChute>();
        /// True when the sheet carries the pooled-chute block; false = FORMAT_REQUESTS fallback (no partial loads).
        public bool HasPool => Pool.Count > 0 && Stations.Count > 0;
        public BuoyType FindType(string store) { foreach (var t in Types) if (string.Equals(t.Store, store, StringComparison.OrdinalIgnoreCase)) return t; return null; }
        /// 2.0.4: the store a buoy loads as - a nation's straight copy that ALM swapped (`same_as`) loads as the producing nation's store
        public string Canon(string store) { var t = FindType(store); var p = t != null && t.SameAs.Length > 0 ? FindType(t.SameAs) : null; return p != null ? p.Store : store; }
    }

    /// One aircraft's station sheet (FORMAT v2). Every field is optional when reading; Problems lists what was wrong.
    public sealed class Sheet
    {
        public int Format; public string Aircraft = ""; public string UnitType = "";
        public double MaxTakeoffKg, EmptyKg, MaxFuelKg;
        public string MtowConfidence = "";   // high / medium / low / "" (research/limits.csv)
        /// revision 6: vertical takeoff limit (research/vto_limits.csv), 0 = none; MaxTakeoffKg is then the short / rolling limit
        public double VerticalTakeoffKg;
        public string VtoConfidence = "";
        /// the airframe has two takeoff limits (vertical and short): unit_type VTOL or a vertical figure
        public bool IsVtolType => string.Equals(UnitType.Trim(), "VTOL", StringComparison.OrdinalIgnoreCase) || VerticalTakeoffKg > 0;
        public int Revision;
        /// Sheet field `origin`: the airframe's country of origin as the game names nations in Settings_UI_General.ini
        /// [NationFlags] ("US", "Soviet", "UK", "France" ...; "UK/France" = the first one's flag); "" = not given (the selector then shows
        /// the operator's flag)
        public string Origin = "";

        /// The nation whose flag the aircraft selector shows: the sheet's `origin` (a joint design "UK/Germany/Italy": the first)
        /// when given, else the operator's nation (the squadron's), Origin = false.
        public (string Nation, bool Origin) FlagNation(string operatorNation)
        {
            string o = (Origin ?? "").Split('/')[0].Trim();
            return o.Length > 0 ? (o, true) : ((operatorNation ?? "").Trim(), false);
        }
        /// revision 4: hash over the aircraft file's stations and the sheet's ids; "" = not given
        public string StationsHash = "";
        /// The sheet's `part_stores` block (null = the aircraft has no part stores)
        public PartStores PartStores;
        /// `brought_over_from` - the stations_hash values of this aircraft's earlier sheets whose saved loadouts are brought
        /// over instead of being refused (lower case)
        public List<string> BroughtOverFrom = new List<string>();
        /// `part_sensors` - sensors that sit in an optional sub-model which is no part store (PartStores.SensorsToRemove)
        public List<PartSensor> PartSensors = new List<PartSensor>();
        /// 2.0.3 `wing_sweep` (FORMAT.md 17): the sweep steps of a swing wing and the options and pairs that keep the wings from
        /// them; null = the aircraft's stores never hold its wings
        public WingSweepData WingSweep;
        /// parts_check.presets_reproduced (-1 = not given): stock presets the part rules reproduce exactly
        public int PartsReproduced = -1;
        public List<SheetNote> Notes = new List<SheetNote>();
        public List<Station> Stations = new List<Station>();
        public List<Conflict> Conflicts = new List<Conflict>();
        public List<PartRule> Parts = new List<PartRule>();
        /// a tank drawn as part of the hull that ALM offers as a store (FORMAT.md 3zza); null on nearly every aircraft
        public HullCut HullCut;
        public List<StockPreset> Presets = new List<StockPreset>();
        public BuoyData Buoys = new BuoyData();
        public List<string> Problems = new List<string>();
        /// revision 5: every family the stations may take (versions with year, mass, icon). (The sheet's `strip` block - a rear-view
        /// picture - is not read: the Loadout tab shows the compact row.)
        public List<SheetFamily> Families = new List<SheetFamily>();
        public SheetFamily FindSheetFamily(string id) { foreach (var f in Families) if (f.Id == id) return f; return null; }
        /// revision 7: the compact row, the internal-stores positions and the stock bay / buoy presets (derived for older sheets)
        public SheetLayout Layout = new SheetLayout();
        /// False = the sheet cannot be used at all (the Loadout tab stays off for this aircraft).
        public bool Usable;
        /// FORMAT.md 14: sheet stations that exist only through an ALM station overlay
        /// (overlays/<aircraft>.json) and the hash of the overlay the sheet was built with; [] / "" = none
        public List<string> AddedStations = new List<string>();
        public string AddedOverlayHash = "";
        /// Station families on stock rows that only work with the overlay (e.g. LAU-10 pairs whose TER shell sits on an
        /// overlay helper station) - dropped with the added rows
        public List<(string Station, string Family)> AddedFamilies = new List<(string, string)>();
        /// FORMAT 10b / 10c: replacement store -> the original stores it stands in for (the `substituted_from` of every option whose
        /// variants load it; lower case, in sheet order, no repeats). Empty = the sheet replaces nothing. InstalledName reads it.
        public Dictionary<string, List<string>> Substitutes = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);

        /// Brikan 2026-12-13: the store ALM loads for a sheet store in the running game (`has`: is that ammunition file there) - the
        /// store itself when the game has it or it stands in for nothing; else the first original it stands in for that the game has
        /// (a player with the outdated mod but not the replacement's mod keeps the weapon); else the store unchanged (not installed).
        public string InstalledName(string store, Func<string, bool> has)
        {
            if (string.IsNullOrEmpty(store) || has == null || !Substitutes.TryGetValue(store, out var originals) || has(store)) return store;
            foreach (var o in originals) if (has(o)) return o;
            return store;
        }

        /// Adds an option's `substituted_from` to Substitutes: every variant store of the option stands in for those originals.
        internal void AddSubstitutes(Option op)
        {
            if (op == null || op.SubstitutedFrom.Length == 0) return;
            var originals = op.SubstitutedFrom.Split(',').Select(x => x.Trim().ToLowerInvariant()).Where(x => x.Length > 0).ToList();
            foreach (var v in op.Variants)
            {
                string store = v.Store.Trim().ToLowerInvariant();
                foreach (var o in originals)
                {
                    if (store.Length == 0 || o == store) continue;
                    if (!Substitutes.TryGetValue(store, out var l)) Substitutes[store] = l = new List<string>(originals.Count);
                    if (!l.Contains(o)) l.Add(o);
                }
            }
        }

        public int DropFamilies(IEnumerable<(string Station, string Family)> list)
        {
            int n = 0;
            foreach (var (sid, fam) in list.ToList())
            {
                var st = Find(sid);
                if (st != null) n += st.Families.RemoveAll(f => f.Family == fam);
            }
            return n;
        }

        /// Takes stations out of the sheet (their overlay is not active in the running game): rows, layout squares,
        /// conflicts and stock picks that name them. Stock stations are never added stations, so presets stay whole.
        public int DropStations(ICollection<string> ids)
        {
            if (ids == null || ids.Count == 0) return 0;
            var set = new HashSet<string>(ids, StringComparer.Ordinal);
            int n = Stations.RemoveAll(s => set.Contains(s.Id));
            foreach (var s in Stations) if (set.Contains(s.Pair)) s.Pair = "";
            Conflicts.RemoveAll(c => set.Contains(c.A) || set.Contains(c.B));
            foreach (var p in Presets) foreach (var k in p.Picks.Keys.Where(set.Contains).ToList()) p.Picks.Remove(k);
            Layout.Row.RemoveAll(r => set.Contains(r.Station));
            foreach (var r in Layout.Row) { r.Slots.RemoveAll(set.Contains); r.Merged.RemoveAll(set.Contains); }
            return n;
        }

        public Station Find(string id) { foreach (var s in Stations) if (s.Id == id) return s; return null; }
        /// Stations that are picked one by one or through a bay block (everything but pooled buoy stations).
        public IEnumerable<Station> PylonStations => Stations.Where(s => !s.IsBuoy || !Buoys.HasPool);
        /// Stations with a row of their own in the station table (not bays, not pooled buoys).
        public IEnumerable<Station> RowStations => PylonStations.Where(s => !s.IsBay);
        public StockPreset FindPreset(string key) { foreach (var p in Presets) if (p.Key == key) return p; return null; }

        /// The sheet is read lean, because it is read when its aircraft is first needed and then stays for the session:
        /// equal strings of the sheet are one object (a pool for the length of this parse: store, station and family names repeat
        /// thousands of times), lists get exactly the slots they need, and nothing of the JSON text or of the parsed tree is kept -
        /// every field is a new object or a string of the tree.
        public static Sheet Parse(string json)
        {
            var sh = new Sheet();
            object root;
            try { root = Json.Parse(json, new Dictionary<string, string>(StringComparer.Ordinal)); }
            catch (Exception ex) { sh.Problems.Add("not valid JSON: " + ex.Message); return sh; }
            if (Json.Obj(root) == null) { sh.Problems.Add("top level is not an object"); return sh; }
            sh.Format = Json.I(root, "format");
            if (sh.Format != 2) { sh.Problems.Add("format " + sh.Format + " is not 2"); return sh; }
            sh.Aircraft = Json.S(root, "aircraft").ToLowerInvariant();
            sh.UnitType = Json.S(root, "unit_type");
            sh.Revision = Json.I(root, "revision");
            sh.Origin = Json.S(root, "origin");
            sh.StationsHash = Json.S(root, "stations_hash").Trim().ToLowerInvariant();
            sh.PartStores = PartStores.Parse(Json.Get(root, "part_stores"));
            sh.HullCut = HullCut.Parse(Json.Get(root, "hull_cut"));
            foreach (var x in Json.A(root, "brought_over_from")) if (x is string hs && hs.Trim().Length > 0) sh.BroughtOverFrom.Add(hs.Trim().ToLowerInvariant());
            foreach (var po in Json.A(root, "part_sensors"))
            {
                if (Json.Obj(po) == null || Json.S(po, "part").Length == 0) continue;
                var ps = new PartSensor { Part = Json.S(po, "part") };
                foreach (var x in Json.A(po, "sensors")) if (x is double sn) ps.Sensors.Add((int)sn);
                if (ps.Sensors.Count > 0) sh.PartSensors.Add(ps);
            }
            sh.WingSweep = WingSweepData.Read(Json.Get(root, "wing_sweep"));
            var pc = Json.Get(root, "parts_check");
            if (Json.Obj(pc) != null && Json.Get(pc, "presets_reproduced") != null) sh.PartsReproduced = Json.I(pc, "presets_reproduced");
            foreach (var no in Json.Room(sh.Notes, Json.A(root, "notes")))
                sh.Notes.Add(new SheetNote { Kind = Json.S(no, "kind"), Station = Json.S(no, "station"), Loadout = Json.S(no, "loadout"), Detail = Json.S(no, "detail") });
            sh.MaxTakeoffKg = Math.Max(0, Json.D(root, "max_takeoff_weight_kg"));
            sh.MtowConfidence = Json.S(root, "max_takeoff_weight_confidence").Trim().ToLowerInvariant();
            sh.VerticalTakeoffKg = Math.Max(0, Json.D(root, "vertical_takeoff_weight_kg"));
            sh.VtoConfidence = Json.S(root, "vertical_takeoff_weight_confidence").Trim().ToLowerInvariant();
            var mass = Json.Get(root, "mass");
            sh.EmptyKg = Math.Max(0, Json.D(mass, "empty_kg"));
            sh.MaxFuelKg = Math.Max(0, Json.D(mass, "max_fuel_kg"));

            var seen = new HashSet<string>(StringComparer.Ordinal);
            foreach (var so in Json.Room(sh.Stations, Json.A(root, "stations")))
            {
                var st = new Station
                {
                    Id = Json.S(so, "id"), Order = Json.I(so, "order"), Name = Json.S(so, "name"),
                    Kind = Json.S(so, "kind", "pylon"), Side = Json.S(so, "side", "C"), Pair = Json.S(so, "pair"),
                    PosM = Json.V3(so, "pos_m"),
                    Short = Json.S(so, "short"), Row = Json.S(so, "row"), SlotOf = Json.S(so, "slot_of"), Role = Json.S(so, "role"),
                    RowOrder = Json.I(so, "row_order"), SlotOrder = Json.I(so, "slot_order"), Pod = Json.S(so, "pod"),
                };
                if (st.Id.Length == 0 || !seen.Add(st.Id)) { sh.Problems.Add("station without id or with a repeated id: '" + st.Id + "'"); continue; }
                if (st.Name.Length == 0) st.Name = st.Id;
                if (st.Short.Length == 0) st.Short = SheetLayout.ShortName(st.Name);
                foreach (var m in Json.Room(st.Members, Json.A(so, "members"))) st.Members.Add((Json.I(m, "system"), Json.I(m, "station")));
                var optIds = new HashSet<string>(StringComparer.Ordinal);
                foreach (var oo in Json.Room(st.Options, Json.A(so, "options")))
                {
                    var op = new Option
                    {
                        Id = Json.S(oo, "id"), System = Json.I(oo, "system"), Station = Json.I(oo, "station"), Value = Json.S(oo, "value"),
                        DateBased = Json.S(oo, "datebased"), Group = Json.S(oo, "group"), Count = Json.I(oo, "count"),
                        Year = Json.I(oo, "year"), Until = Json.I(oo, "until"), Nations = Json.SL(oo, "nations"),
                        Family = Json.S(oo, "family"), FamilyCount = Json.I(oo, "family_count"), Rack = Json.S(oo, "rack"), RackLabel = Json.S(oo, "rack_label"),
                        Withdrawn = Json.S(oo, "withdrawn"), SubstitutedFrom = Json.S(oo, "substituted_from"), SubstituteLayer = Json.S(oo, "substitute_layer"),
                    };
                    var pt = Json.Get(oo, "part");
                    if (Json.Obj(pt) != null && Json.S(oo, "kind") == "part")
                    {
                        op.Part = new PartStore { Submodel = Json.S(pt, "submodel"), Label = Json.S(pt, "label"), Icon = Json.S(pt, "icon"), Mirror = Json.S(pt, "mirror"), MassKg = Json.D(pt, "mass_kg") };
                        foreach (var x in Json.A(pt, "sensors")) if (x is double sn) op.Part.Sensors.Add((int)sn);
                    }
                    op.Companion = Companion.Parse(Json.Get(oo, "companion"));
                    if (op.Id.Length == 0 || !optIds.Add(op.Id)) { sh.Problems.Add(st.Id + ": option without id or repeated: '" + op.Id + "'"); continue; }
                    if (!op.IsEmpty && (op.System < 1 || op.Station < 1)) { sh.Problems.Add(st.Id + ": option " + op.Id + " names no game station"); continue; }
                    foreach (var vo in Json.Room(op.Variants, Json.A(oo, "variants")))
                        op.Variants.Add(new Variant
                        {
                            From = Json.I(vo, "from"), Store = Json.S(vo, "store"),
                            MassKg = Json.D(vo, "mass_kg"), FuelKg = Json.D(vo, "fuel_kg"), Icon = Json.S(vo, "icon"),
                            Round = Json.S(vo, "round"), Rounds = Json.I(vo, "rounds"),
                        });
                    sh.AddSubstitutes(op);
                    st.Options.Add(op);
                }
                foreach (var fo in Json.Room(st.Families, Json.A(so, "families"))) { var f = Rev5Parse.StationFamily(fo); if (f.Family.Length > 0) st.Families.Add(f); }
                // the Empty option is always first; a sheet that forgot it still gets one
                int e = st.Options.FindIndex(o => o.Id == "empty");
                if (e < 0) st.Options.Insert(0, new Option());
                else if (e > 0) { var eo = st.Options[e]; st.Options.RemoveAt(e); st.Options.Insert(0, eo); }
                sh.Stations.Add(st);
            }
            // pairs must point at each other; a one-way or dangling pair is dropped
            foreach (var st in sh.Stations)
            {
                if (st.Pair.Length == 0) continue;
                var other = sh.Find(st.Pair);
                if (other == null || other.Pair != st.Id || other == st) { sh.Problems.Add(st.Id + ": pair '" + st.Pair + "' is not mutual, ignored"); st.Pair = ""; }
            }

            foreach (var co in Json.Room(sh.Conflicts, Json.A(root, "conflicts")))
            {
                var c = new Conflict
                {
                    A = Json.S(co, "a"), AOption = Json.S(co, "a_option"), B = Json.S(co, "b"), BOption = Json.S(co, "b_option"),
                    Kind = Json.S(co, "kind"), Enforce = Json.B(co, "enforce"), DistanceM = Json.D(co, "distance_m"),
                };
                if (sh.Find(c.A) != null && sh.Find(c.B) != null) sh.Conflicts.Add(c);
            }
            foreach (var po in Json.Room(sh.Parts, Json.A(root, "parts")))
            {
                var p = new PartRule { Name = Json.S(po, "name"), DefaultHidden = Json.B(po, "default_hidden"), ShowWith = Json.SL(po, "show_with"), Exact = Json.B(po, "exact", true) };
                // complete rules: "mode", "default" (hidden / visible; a boolean is read as "visible by default"),
                // "shown_when" / "hidden_when" [{station, option, group}]
                var dflt = Json.Get(po, "default");
                if (dflt is string ds) p.DefaultHidden = ds.Trim().Equals("hidden", StringComparison.OrdinalIgnoreCase);
                else if (dflt is bool db) p.DefaultHidden = !db;
                bool sw = Json.Get(po, "shown_when") is List<object>, hw = Json.Get(po, "hidden_when") is List<object>;
                p.Mode = Json.S(po, "mode").Trim().ToLowerInvariant();
                if (p.Mode.Length == 0 && (sw || hw)) p.Mode = hw && Json.A(po, "hidden_when").Count > 0 ? "hidden_when" : "shown_when";
                foreach (var (key, list) in new[] { ("shown_when", p.ShownWhen), ("hidden_when", p.HiddenWhen) })
                    foreach (var co in Json.Room(list, Json.A(po, key)))
                    {
                        var c = new PartCond { Station = Json.S(co, "station"), Option = Json.S(co, "option"), Group = Json.S(co, "group", "*"), Rack = Json.S(co, "rack"), Member = Json.S(co, "member") };
                        if (c.Option == "any" || c.Option == "*") c.Option = "";
                        if (c.Station.Length > 0) list.Add(c);
                    }
                p.Split = PartSplit.Parse(Json.Get(po, "split"));
                if (p.Name.Length > 0) sh.Parts.Add(p);
            }
            foreach (var pr in Json.Room(sh.Presets, Json.A(root, "presets")))
            {
                var p = new StockPreset
                {
                    Name = Json.S(pr, "name"), Nation = Json.S(pr, "nation"), Date = Json.I(pr, "date"),
                    Hide = Json.SL(pr, "hide"), SensorsToRemove = Json.S(pr, "sensors_to_remove"),
                };
                if (p.Name.Length == 0) continue;
                foreach (var pk in Json.A(pr, "picks"))
                {
                    var st = sh.Find(Json.S(pk, "station"));
                    string oid = Json.S(pk, "option");
                    if (st == null) continue;
                    if (st.Find(oid) != null) p.Picks[st.Id] = oid;
                    // a stock pattern of a rack whose positions are members of the pylon is a pick code (revision 11)
                    else if (Picking.IsCode(oid) && Picking.Resolve(sh, st, oid, Rules.NoYear).Entry != null) p.Picks[st.Id] = oid;
                }
                foreach (var ex in Json.Room(p.Extras, Json.A(pr, "extras")))
                {
                    var x = new Extra { System = Json.I(ex, "system"), Key = Json.S(ex, "key"), Value = Json.S(ex, "value") };
                    if (x.System > 0 && x.Key.Length > 0) p.Extras.Add(x);
                }
                foreach (var os in Json.Room(p.OtherSystems, Json.A(pr, "other_systems")))
                {
                    var x = new OtherSystem { System = Json.I(os, "system"), Section = Json.S(os, "section") };
                    if (x.System > 0 && x.Section.Length > 0) p.OtherSystems.Add(x);
                }
                sh.Presets.Add(p);
            }

            var bo = Json.Get(root, "buoys");
            if (Json.Obj(bo) != null)
            {
                var b = sh.Buoys;
                foreach (var a in Json.Room(b.Stations, Json.A(bo, "stations")))
                {
                    var x = new BuoyAnchor { Id = Json.S(a, "id"), Parent = Json.S(a, "parent"), System = Json.I(a, "system"), Station = Json.I(a, "station"), Position = Json.V3(a, "position"), Rotation = Json.V3(a, "rotation") };
                    if (x.System > 0 && x.Station > 0) b.Stations.Add(x);
                }
                foreach (var a in Json.Room(b.Spare, Json.A(bo, "spare_stations")))
                {
                    var x = new BuoyAnchor { Parent = Json.S(a, "parent"), SheetStation = Json.S(a, "sheet_station"), System = Json.I(a, "system"), Station = Json.I(a, "station"), Position = Json.V3(a, "position"), Rotation = Json.V3(a, "rotation") };
                    if (x.System > 0 && x.Station > 0 && !b.Stations.Exists(s => s.System == x.System && s.Station == x.Station)) b.Spare.Add(x);
                }
                foreach (var t in Json.Room(b.Types, Json.A(bo, "types")))
                {
                    var x = new BuoyType { Store = Json.S(t, "store"), From = Json.I(t, "from"), Until = Json.I(t, "until"), UnitMassKg = Json.D(t, "unit_mass_kg"), StoreYear = Json.I(t, "store_year"), Withdrawn = Json.B(t, "withdrawn"), SameAs = Json.S(t, "same_as"), ReplacedFrom = Json.I(t, "replaced_from"), ReplacedBy = Json.S(t, "replaced_by"), Icon = Json.S(t, "icon"), Role = Json.S(t, "role") };
                    if (x.Store.Length > 0 && b.FindType(x.Store) == null) b.Types.Add(x);
                }
                foreach (var c in Json.Room(b.Pool, Json.A(bo, "pool")))
                    b.Pool.Add(new BuoyChute
                    {
                        Slot = Json.I(c, "slot"), System = Json.I(c, "system"), Station = Json.I(c, "station"), Group = Json.S(c, "group"),
                        Position = Json.V3(c, "unit_position"), Rotation = Json.V3(c, "unit_rotation"),
                    });
                b.Capacity = b.Pool.Count;
                if (b.Pool.Count > 0 && (b.Stations.Count == 0 || b.Types.Count == 0))
                {
                    sh.Problems.Add("buoy pool without stations or types: buoys stay per-station");
                    b.Pool.Clear(); b.Capacity = 0;
                }
            }

            foreach (var fo in Json.Room(sh.Families, Json.A(root, "families"))) { var f = Rev5Parse.Family(fo); if (f.Id.Length > 0) sh.Families.Add(f); }
            foreach (var bt in sh.Buoys.Types)
                if (bt.Role.Length == 0)   // older sheets: the role of the stock buoy row that carries it
                    bt.Role = sh.Stations.FirstOrDefault(s => s.IsBuoy && s.Options.Exists(o => o.Variants.Exists(v => string.Equals(v.Store, bt.Store, StringComparison.OrdinalIgnoreCase))))?.Role is string r && r.Length > 0 ? r : "passive";
            var lo = Json.Get(root, "layout");
            try { sh.Layout = sh.Revision >= 7 && Json.Obj(lo) != null && Json.A(lo, "row").Count > 0 ? SheetLayout.Parse(lo, sh) : SheetLayout.Derive(sh); }
            catch (Exception ex) { sh.Problems.Add("layout: " + ex.Message + " (derived instead)"); sh.Layout = SheetLayout.Derive(sh); }
            var added = Json.Get(root, "added_stations");
            if (Json.Obj(added) != null)
            {
                sh.AddedOverlayHash = Json.S(added, "overlay_hash").Trim().ToLowerInvariant();
                foreach (var id in Json.SL(added, "stations")) if (sh.Find(id) != null) sh.AddedStations.Add(id); else sh.Problems.Add("added station " + id + " is not a station of the sheet");
                foreach (var af in Json.A(added, "families")) { string sid = Json.S(af, "station"), fam = Json.S(af, "family"); if (sid.Length > 0 && fam.Length > 0) sh.AddedFamilies.Add((sid, fam)); }
            }
            if (sh.Aircraft.Length == 0) { sh.Problems.Add("no aircraft name"); return sh; }
            if (sh.Stations.Count == 0) { sh.Problems.Add("no stations"); return sh; }
            sh.Usable = true;
            return sh;
        }
    }
}
