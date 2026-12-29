#nullable disable
namespace Alm.Core
{
    // FORMAT 2 revision 5: weapon families, versions and count tables (FORMAT.md 3b, 3c).

    public sealed class FamilyVersion
    {
        public string Store = "", Label = "", Type = "", Icon = ""; public int Year; public double UnitMassKg;
        /// The last year a generated (chart-added) family's version is offered here (the clearance research's "until"); 0 = open.
        public int Until;
        /// a beam-riding air-to-air missile (laser guidance: Starstreak), listed as "BR AAM"
        public bool Beam;
    }

    public sealed class SheetFamily
    {
        public string Id = "", Designation = "", Type = "";
        /// revision 7: chip of the internal-stores pop-up (Torpedo, Depth charge, Bomb, Guided, Cluster, Missile, Rocket ...)
        public string Category = "";
        public static string CategoryOfType(string type) => (type ?? "").ToLowerInvariant() switch
        {
            "torpedo" => "Torpedo", "airdepthcharge" => "Depth charge", "bomb" => "Bomb", "missile" => "Missile", "aerialrocket" => "Rocket",
            "sonobuoy" => "Sonobuoy", "fueltank" => "Fuel tank", "container" => "Pod", "paratrooper" => "Paratrooper", "" => "Other",
            var x => char.ToUpperInvariant(x[0]) + x.Substring(1),
        };
        public List<FamilyVersion> Versions = new List<FamilyVersion>();
        public FamilyVersion Find(string store) { foreach (var v in Versions) if (string.Equals(v.Store, store, StringComparison.OrdinalIgnoreCase)) return v; return null; }
    }

    public sealed class ClearRef { public string Station = "", Option = "", Family = ""; public int Count; }

    public sealed class Companion
    {
        public int System, Station; public string Value = "";
        /// The launcher's ammunition file (its value carries a position group: "wp_aku-58|AKU58") and its mass; absent on the
        /// overlay companions of FORMAT.md section 14 ("" / 0)
        public string Store = ""; public double MassKg;
        /// 2026-12-28 (FORMAT.md 3zzb): one launcher for the stores of several stations (M299): written once, weighed once
        public bool Shared;
        public bool Same(Companion o) => o != null && System == o.System && Station == o.Station && Value == o.Value;
        /// what the "installed" check asks for
        public string File => Store.Length > 0 ? Store : Value;
        public static Companion Parse(object cp) =>
            Json.Obj(cp) != null && Json.I(cp, "system") > 0 && Json.I(cp, "station") > 0 && Json.S(cp, "value").Length > 0
                ? new Companion { System = Json.I(cp, "system"), Station = Json.I(cp, "station"), Value = Json.S(cp, "value"), Store = Json.S(cp, "store"), MassKg = Json.D(cp, "mass_kg"), Shared = Json.B(cp, "shared") }
                : null;
    }

    /// One count of a station family (section 3c).
    public sealed class CountEntry
    {
        public int Count; public bool Offered = true; public int System, Station;
        public string Rack = "", RackLabel = "", Mount = "group", Group = "", SourceGroup = "", Container = "", Option = "", PartsOption = "";
        public bool InMemory; public double RackMassKg;
        /// 2026-12-25 (FORMAT.md 3zb): the places of this rack's stores are the sheet's (a store with its own height, a tilted station), not the rack file's
        public bool Placed;
        public List<int> Attachments = new List<int>();
        public List<double[]> UnitPositions = new List<double[]>(), UnitRotations = new List<double[]>();
        public double[] UnitOffset = new double[3];
        /// Ready, StockOptions, When, VersionYears and UnitPositionsByStore are null when the sheet gives none (empty collections
        /// would be five objects per count entry that most entries never fill). Each is read in one place, which asks for null first.
        public List<(string Store, string Value)> Ready;
        public List<string> StockOptions;
        public List<ClearRef> Clears = new List<ClearRef>();
        public string ReadyValue(string store) { if (Ready != null) foreach (var r in Ready) if (string.Equals(r.Store, store, StringComparison.OrdinalIgnoreCase)) return r.Value; return null; }
        public bool IsContainer => Mount == "container";
        /// FORMAT.md 3d: how the stores hang - "pylon" (direct on the pylon's own rack), "adapter", "TER", "MER", "rack"
        /// (another multi-store rack), "bay"; "" in sheets before revision 11 (then from Rack)
        public string Carriage = "";
        /// Count 1 on the standoff adapter (USAF F-4 Special Weapons Adapter), used while a station of When carries a
        /// store (the pylon's Sidewinder rails); null = none
        public CountEntry Adapter;
        public List<string> When;
        /// FORMAT.md 3e: versions too heavy for the pylon's researched weight limit at this count (count x store mass over
        /// max_kg, or one store over the rack station's limit, 5% tolerance applied by the generator); [] = every version fits
        public List<string> OverMaxKg = new List<string>();
        /// A second game station this entry also loads (e.g. a rack shell carried at the pylon point while pods hang from an
        /// in-memory group at the rack's shoulders: the game cannot hang a pod container on a rack container); null = none
        public Companion Companion;
        /// FORMAT.md 3g: where an ALM rack container hangs, relative to the station point in station axes (game units): its top
        /// contact face on the visible pylon / fuselage. The plugin writes it as a one-position group of its own (Picking.Resolve) - the game
        /// places a container at station point + group position, its stores ride on its attachments. null = at the station point.
        public double[] ContainerPlace;
        /// Fuel the rack itself carries (RPK-10 combined tank), kg - counted as fuel, not store mass (Resolved.FuelKg)
        public double RackFuelKg;
        /// Optional parts the stock option named in parts_option would also show that the ALM rack replaces (the model's own MER /
        /// TER / BRU-55 / launcher, a pod of another station): hidden while this entry is picked unless another station's pick shows them.
        public List<string> PartsHide = new List<string>();
        /// FORMAT.md 3j: per-store attachment positions of an in-memory container (ALM pylon single-store containers: the store hangs
        /// with its top at the pylon's lock face, so a FAB-500 M-54 and M-62 sit at different heights); a store not listed uses UnitPositions
        public Dictionary<string, List<double[]>> UnitPositionsByStore;
        public List<double[]> PositionsFor(string store) => store != null && UnitPositionsByStore != null && UnitPositionsByStore.TryGetValue(store, out var p) && p.Count > 0 ? p : UnitPositions;
        /// 2026-12-25 (FORMAT.md 3o): the rotations of a store that is turned toward a side rail (ALM's IRIS-T on a wing tip); others use UnitRotations
        public Dictionary<string, List<double[]>> UnitRotationsByStore;
        public List<double[]> RotationsFor(string store) => store != null && UnitRotationsByStore != null && UnitRotationsByStore.TryGetValue(store, out var p) && p.Count > 0 ? p : UnitRotations;
        /// 2026-12-21 (alm2/storecheck_apply.py, sheet key storecheck_versions): versions of this entry the advanced store check fails
        /// here (the store sits in the airframe, hangs off its carrier or cannot leave) while the entry's other versions are in order
        public List<string> NotFitting = new List<string>();
        /// taken out by the advanced store check (sheet `storecheck`): not offered, and the sheet's note says why
        public bool CheckedOut;
        public bool DoesNotFit(string version) => NotFitting.Exists(x => string.Equals(x, version, StringComparison.OrdinalIgnoreCase));
        public bool TooHeavy(string version) => OverMaxKg.Exists(x => string.Equals(x, version, StringComparison.OrdinalIgnoreCase));
    }

    /// The researched operators of one version on a station (sheet `version_nations`, the reference sheets' research).
    public sealed class VersionNations
    {
        /// Offered to the listed nations alone (a version the research added for them); false = every nation gets the version,
        /// the listed ones from their own year
        public bool Only;
        /// Game nation -> its first year with the version here (0 = the store's own year)
        public Dictionary<string, int> Years = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
    }

    /// One dropdown entry of a station: a weapon family with its versions and counts.
    public sealed class StationFamily
    {
        public string Family = "", Name = "", Type = "", Default = ""; public bool Stepper; public int Cap;
        /// Research-backed withdrawal (why + source), as Option.Withdrawn; "" = offered
        public string Withdrawn = "";
        public List<string> Versions = new List<string>(), Options = new List<string>();
        /// First mission year the station exists (an overlay station: the aircraft modification year); 0 = always
        public int FromYear;
        /// First mission year per version on this station (the operator's own service year, e.g. RSAF AIM-9J 1979); none = the store's year
        /// (null = none, see CountEntry.Ready)
        public Dictionary<string, int> VersionYears;
        /// Per version, the nations that had it on this aircraft and from when (Picking.VersionNationReason); null = none
        public Dictionary<string, VersionNations> ByNation;
        public List<CountEntry> Counts = new List<CountEntry>();
        public CountEntry Entry(int count) { foreach (var c in Counts) if (c.Count == count && c.Offered) return c; return null; }
        public IEnumerable<int> OfferedCounts => Counts.Where(c => c.Offered).Select(c => c.Count).Distinct().OrderBy(n => n);
    }

    internal static class Rev5Parse
    {
        // The lists are made with exactly the slots they need
        static List<int> Ints(object o, string key) { var a = Json.A(o, key); var r = new List<int>(a.Count); foreach (var x in a) if (x is double d) r.Add((int)Math.Round(d)); return r; }
        static List<string> NullIfEmpty(List<string> l) => l.Count > 0 ? l : null;

        static List<double[]> Vecs(object o, string key)
        {
            var src = Json.A(o, key);
            var r = new List<double[]>(src.Count);
            foreach (var x in src)
            {
                var a = Json.Arr(x); var v = new double[3];
                for (int i = 0; i < 3 && i < a.Count; i++) if (a[i] is double d) v[i] = d;
                r.Add(v);
            }
            return r;
        }

        public static SheetFamily Family(object fo)
        {
            var f = new SheetFamily { Id = Json.S(fo, "id"), Designation = Json.S(fo, "designation"), Type = Json.S(fo, "type"), Category = Json.S(fo, "category") };
            if (f.Category.Length == 0) f.Category = SheetFamily.CategoryOfType(f.Type);
            foreach (var vo in Json.Room(f.Versions, Json.A(fo, "versions")))
            {
                var v = new FamilyVersion { Store = Json.S(vo, "store"), Label = Json.S(vo, "label"), Type = Json.S(vo, "type"), Icon = Json.S(vo, "icon"), Year = Json.I(vo, "year"), UnitMassKg = Json.D(vo, "unit_mass_kg"), Until = Json.I(vo, "until"), Beam = Json.B(vo, "beam") };
                if (v.Store.Length > 0) f.Versions.Add(v);
            }
            return f;
        }

        public static StationFamily StationFamily(object so)
        {
            var f = new StationFamily
            {
                Family = Json.S(so, "family"), Name = Json.S(so, "name"), Type = Json.S(so, "type"), Default = Json.S(so, "default"),
                Stepper = Json.B(so, "stepper"), Cap = Json.I(so, "cap"), Versions = Json.SL(so, "versions"), Options = Json.SL(so, "options"), FromYear = Json.I(so, "from_year"),
                Withdrawn = Json.S(so, "withdrawn"),
            };
            foreach (var vy in Json.A(so, "version_years"))
            {
                string st = Json.S(vy, "store"); int y = Json.I(vy, "year");
                if (st.Length > 0 && y > 0) (f.VersionYears ?? (f.VersionYears = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase)))[st] = y;
            }
            foreach (var vn in Json.A(so, "version_nations"))
            {
                string st = Json.S(vn, "store");
                var x = new VersionNations { Only = Json.B(vn, "only") };
                foreach (var n in Json.A(vn, "nations")) { string nat = Json.S(n, "nation"); if (nat.Length > 0) x.Years[nat] = Json.I(n, "year"); }
                if (st.Length > 0 && x.Years.Count > 0) (f.ByNation ?? (f.ByNation = new Dictionary<string, VersionNations>(StringComparer.OrdinalIgnoreCase)))[st] = x;
            }
            foreach (var co in Json.Room(f.Counts, Json.A(so, "counts")))
            {
                var c = Entry(co);
                if (c.Count > 0 && c.System > 0 && c.Station > 0) f.Counts.Add(Shared(c, f.Versions));
            }
            return f;
        }

        /// The reader pools values, not keys: the store names an entry is keyed by (storecheck_versions, unit_positions_by_store)
        /// become the family's own version strings, so a sheet holds each name once.
        static CountEntry Shared(CountEntry c, List<string> versions)
        {
            string same(string k) => versions.Find(v => string.Equals(v, k, StringComparison.Ordinal)) ?? k;
            for (int i = 0; i < c.NotFitting.Count; i++) c.NotFitting[i] = same(c.NotFitting[i]);
            if (c.UnitPositionsByStore != null)
            {
                var d = new Dictionary<string, List<double[]>>(c.UnitPositionsByStore.Count, StringComparer.OrdinalIgnoreCase);
                foreach (var kv in c.UnitPositionsByStore) d[same(kv.Key)] = kv.Value;
                c.UnitPositionsByStore = d;
            }
            if (c.UnitRotationsByStore != null)
            {
                var d = new Dictionary<string, List<double[]>>(c.UnitRotationsByStore.Count, StringComparer.OrdinalIgnoreCase);
                foreach (var kv in c.UnitRotationsByStore) d[same(kv.Key)] = kv.Value;
                c.UnitRotationsByStore = d;
            }
            return c;
        }

        static CountEntry Entry(object co)
        {
                var c = new CountEntry
                {
                    Count = Json.I(co, "count"), Offered = Json.B(co, "offered", true), System = Json.I(co, "system"), Station = Json.I(co, "station"),
                    Rack = Json.S(co, "rack"), RackLabel = Json.S(co, "rack_label"), Mount = Json.S(co, "mount", "group"), Group = Json.S(co, "group"),
                    SourceGroup = Json.S(co, "source_group"), Container = Json.S(co, "container"), Option = Json.S(co, "option"),
                    PartsOption = Json.S(co, "parts_option"), InMemory = Json.B(co, "in_memory"), Placed = Json.B(co, "placed"), RackMassKg = Json.D(co, "rack_mass_kg"),
                    Attachments = Ints(co, "attachments"), UnitPositions = Vecs(co, "unit_positions"), UnitRotations = Vecs(co, "unit_rotations"),
                    UnitOffset = Json.V3(co, "unit_offset"), StockOptions = NullIfEmpty(Json.SL(co, "stock_options")),
                };
                var ready = Json.A(co, "ready");
                foreach (var r in ready)
                {
                    string st = Json.S(r, "store"), val = Json.S(r, "value");
                    if (st.Length > 0 && val.Length > 0) (c.Ready ?? (c.Ready = new List<(string, string)>(ready.Count))).Add((st, val));
                }
                foreach (var x in Json.Room(c.Clears, Json.A(co, "clears"))) c.Clears.Add(new ClearRef { Station = Json.S(x, "station"), Option = Json.S(x, "option"), Family = Json.S(x, "family"), Count = Json.I(x, "count") });
                c.Carriage = Json.S(co, "carriage"); c.When = NullIfEmpty(Json.SL(co, "when"));
                c.OverMaxKg = Json.SL(co, "over_max_kg");
                if (Json.Obj(Json.Get(co, "storecheck_versions")) is Dictionary<string, object> nf) c.NotFitting = nf.Keys.ToList();
                c.CheckedOut = Json.A(co, "storecheck").Count > 0;
                if (Json.A(co, "container_place").Count == 3) c.ContainerPlace = Json.V3(co, "container_place");
                c.RackFuelKg = Json.D(co, "rack_fuel_kg");
                c.PartsHide = Json.SL(co, "parts_hide");
                if (Json.Obj(Json.Get(co, "unit_positions_by_store")) is Dictionary<string, object> ups)
                    foreach (var kv in ups)
                    {
                        var l = Vecs(ups, kv.Key);
                        if (l.Count > 0) (c.UnitPositionsByStore ?? (c.UnitPositionsByStore = new Dictionary<string, List<double[]>>(StringComparer.OrdinalIgnoreCase)))[kv.Key] = l;
                    }
                if (Json.Obj(Json.Get(co, "unit_rotations_by_store")) is Dictionary<string, object> urs)
                    foreach (var kv in urs)
                    {
                        var l = Vecs(urs, kv.Key);
                        if (l.Count > 0) (c.UnitRotationsByStore ?? (c.UnitRotationsByStore = new Dictionary<string, List<double[]>>(StringComparer.OrdinalIgnoreCase)))[kv.Key] = l;
                    }
                c.Companion = Companion.Parse(Json.Get(co, "companion"));
                var ad = Json.Get(co, "adapter");
                if (Json.Obj(ad) != null)
                {
                    var a = Entry(ad);
                    if (a.Count > 0 && a.System > 0 && a.Station > 0 && a.Offered && a.When != null) { if (a.Carriage.Length == 0) a.Carriage = "adapter"; c.Adapter = a; }
                }
                return c;
        }
    }
}
