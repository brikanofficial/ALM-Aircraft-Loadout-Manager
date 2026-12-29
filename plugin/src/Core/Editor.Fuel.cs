#nullable disable
namespace Alm.Core
{
    public sealed partial class Editor
    {
        // ---------------------------------------------------------------- "VTOL launch" box

        /// The aircraft's game type is VTOL (VehicleType.VTOL; the game side sets it from the deck's type, default the sheet's
        /// unit_type): the box and the VTOL notice are shown. MV-22B is a Helicopter: no box.
        public bool VtolType;
        /// auto (follows the weight) / on / off (set by the player)
        public VtolMode VtolMode = VtolMode.Auto;
        /// the game's VTOL_RangeMultiplier of the aircraft (fuel kept on a vertical takeoff); 1 = none known
        public double VtolFuelFactor = 1;
        /// Launch points of the host deck that take this aircraft vertically for a checked loadout (set by the game side; -1 = not
        /// asked: assumed yes). None: the loadout silently falls back to the deck's normal launch.
        public int DeckVerticalSpots = -1;
        /// Takeoff weight, whatever the limit (0 when the sheet has no empty mass)
        public double TakeoffKg => WeighWith(0, false).TakeoffKg;
        /// The box is checked (a preference saved with the loadout): by hand, or in auto while the takeoff weight is within the
        /// vertical takeoff limit
        public bool VtolChecked => VtolType && VtolLaunch.Checked(VtolMode, Sheet, TakeoffKg);
        /// Checked and not over the vertical takeoff limit (no figure: checked is enough, the short takeoff limit is held)
        public bool WantsVertical => VtolType && VtolLaunch.Wants(VtolMode, Sheet, TakeoffKg);
        /// What happens at launch: vertical when the loadout wants it and the deck has a vertical launch point for it; otherwise the
        /// deck's normal launch (the box never blocks)
        public bool LaunchesVertically => WantsVertical && DeckVerticalSpots != 0;
        /// Always shown for VTOL types, says what will happen: "VTOL capable: N kg under the vertical takeoff limit — launches from
        /// a helicopter spot", "Too heavy for a vertical takeoff by N kg — will roll", "No vertical spot on this deck — will roll",
        /// "Vertical takeoff limit not known — will roll"; "" for other types
        public string VtolNotice
        {
            get
            {
                if (!VtolType) return "";
                double tow = TakeoffKg;
                string cap = VtolLaunch.Notice(Sheet, tow);
                string fallback = Launch == LaunchMode.Vertical ? "the deck launches it vertically" : "will roll";
                if (LaunchesVertically)
                {
                    string fuel = VtolLaunch.FuelText(VtolFuelFactor);
                    return cap + " — launches from a helicopter spot" + (Sheet.VerticalTakeoffKg <= 0 ? " (short takeoff limit held)" : "")
                        + (fuel.Length > 0 ? " · " + fuel : "");
                }
                if (WantsVertical) return "No vertical spot on this deck — " + fallback;   // checked and within, DeckVerticalSpots == 0
                if (VtolMode == VtolMode.Off && VtolLaunch.WithinVertical(Sheet, tow) && Sheet.VerticalTakeoffKg > 0) return cap + " — VTOL launch unchecked, " + fallback;
                return cap + " — " + fallback;
            }
        }

        /// The player clicks the box: it takes the opposite of what it shows and stays so (manual) until AutoVtol.
        public void ToggleVtol() { if (VtolType) VtolMode = VtolChecked ? VtolMode.Off : VtolMode.On; }
        public void AutoVtol() => VtolMode = VtolMode.Auto;
        /// Set by the game side when the host deck has no launch point (rolling or vertical) that takes this aircraft with
        /// this loadout: the reason, shown as a Ready / Launch blocker (an order would be accepted and never launch). "" = fine.
        public string DeckRefusal = "";

        public void Clear()
        {
            BasePreset = "";
            foreach (var st in Sheet.PylonStations) Picks[st.Id] = "empty";
            Buoys.Clear();
        }

        /// The sonobuoy pool of a loadout ALM starts empty (StartEmpty) is filled to capacity
        /// ("Sonobuoys should start at full capacity"); false = the buoys start empty too. config.ini key SonobuoysStartFull.
        public static bool SonobuoysStartFull = true;

        /// How ALM opens an aircraft - the "Custom" loadout with nothing on any station or in the bomb bay, the
        /// sonobuoy pool full while SonobuoysStartFull. Only ALM's editor is affected: the game's own loadouts (AI and mission spawns, the
        /// squadron's stock loadout, saves) are untouched, and a custom loadout takes its loadout-wide keys from EffectiveBase
        /// (the first stock loadout offered, the Default as a rule).
        public void StartEmpty()
        {
            Clear();
            VtolMode = VtolMode.Auto;
            FuelPct = 100;
            if (SonobuoysStartFull) FillBuoys();
        }

        public void LoadPreset(StockPreset p)
        {
            Clear();
            BasePreset = p.Key;
            VtolMode = VtolMode.Auto;   // a stock loadout starts with the box following the weight
            FuelPct = 100;
            foreach (var kv in p.Picks)
            {
                var st = Sheet.Find(kv.Key);
                if (st == null) continue;
                if (st.IsBuoy && PooledBuoys)
                {
                    var op = st.Find(kv.Value);
                    var v = Rules.Resolve(op, Year);
                    if (op != null && v != null && v.Store.Length > 0 && op.Count > 0) Buoys.Add(new BuoySlot { Store = v.Store, Count = op.Count });
                }
                else if (Picks.ContainsKey(st.Id)) Picks[st.Id] = kv.Value;
            }
            NormalizeCarriage(Picks);   // a stock preset's count-1 codes; stock options are left as they are
            // A stock loadout that loads stores but no sonobuoys starts with the pool full (the stock "Empty" stays empty)
            if (PooledBuoys && BuoysUsed == 0 && p.Picks.Any(kv => kv.Value != "empty" && Sheet.Find(kv.Key) != null)) FillBuoys();
        }

        /// Fills an empty sonobuoy pool to capacity - the stock mix of the first buoy preset offered for this nation and
        /// year (the Default loadout's buoys as a rule), topped up with its first type; without one the first type available this year.
        /// Does nothing when buoys are loaded already. Returns true when it loaded buoys.
        public bool FillBuoys()
        {
            if (!PooledBuoys || BuoysUsed > 0) return false;
            int cap = Sheet.Buoys.Capacity;
            if (cap <= 0) return false;
            var preset = OfferedInternal(Layout.BuoyPresets).FirstOrDefault();
            if (preset != null) LoadBuoyPreset(preset);
            Buoys.RemoveAll(b => b.Count <= 0 || string.IsNullOrEmpty(b.Store) || BuoyReason(Sheet.Buoys.FindType(b.Store)) != null);
            var merged = BuoyPool.Merge(Buoys);
            Buoys.Clear(); Buoys.AddRange(merged);
            while (Buoys.Count > Math.Max(1, MaxBuoyTypes)) Buoys.RemoveAt(Buoys.Count - 1);
            if (Buoys.Count == 0)
            {
                var t = Sheet.Buoys.Types.FirstOrDefault(x => BuoyReason(x) == null);
                if (t == null) return false;
                Buoys.Add(new BuoySlot { Store = t.Store, Count = 0 });
            }
            int used = BuoysUsed;
            if (used < cap) Buoys[0].Count += cap - used;
            for (int i = Buoys.Count - 1; i >= 0 && BuoysUsed > cap; i--)
            {
                Buoys[i].Count = Math.Max(0, Buoys[i].Count - (BuoysUsed - cap));
                if (Buoys[i].Count == 0) Buoys.RemoveAt(i);
            }
            return BuoysUsed > 0;
        }

        /// The picks the last LoadDef left out because research withdrew them ("W1S1 1.1:usa_bgm-71a|Tow: why"), for the log
        public readonly List<string> DroppedPicks = new List<string>();

        public void LoadDef(LoadoutDef d)
        {
            Clear();
            DroppedPicks.Clear();
            BasePreset = d.BasePreset;
            FuelPct = Math.Max(5, Math.Min(100, d.FuelPct));
            VtolMode = VtolType ? d.Vtol : VtolMode.Auto;
            foreach (var kv in d.Picks)
            {
                var st = Sheet.Find(kv.Key);
                if (st == null || !Picks.ContainsKey(st.Id)) continue;
                string wd = kv.Value == "empty" ? null : Picking.WithdrawnReason(Picking.Resolve(Sheet, st, kv.Value, Rules.NoYear));
                if (wd != null) { DroppedPicks.Add(st.Id + " " + kv.Value + ": " + wd); continue; }   // withdrawn - dropped, logged by the caller
                if (st.Find(kv.Value) != null) Picks[st.Id] = kv.Value;
                else if (Picking.IsCode(kv.Value) && Picking.Resolve(Sheet, st, kv.Value, Rules.NoYear).Entry != null) Picks[st.Id] = kv.Value;   // unknown ids are dropped
            }
            if (PooledBuoys) foreach (var b in d.Buoys)
            {
                string store = Sheet.Buoys.Canon(b.Store);                  // 2.0.4: a swapped straight copy loads as its producing nation's store
                if (Sheet.Buoys.FindType(store) == null) continue;
                var slot = Buoys.Find(x => string.Equals(x.Store, store, StringComparison.OrdinalIgnoreCase));
                if (slot != null) slot.Count += b.Count; else Buoys.Add(new BuoySlot { Store = store, Count = b.Count });
            }
            NormalizeCarriage(Picks);
        }

        public LoadoutDef ToDef(string label = "")
        {
            var d = new LoadoutDef { Aircraft = Sheet.Aircraft, BasePreset = EffectiveBase()?.Key ?? "", FuelPct = FuelPct, Label = label, StationsHash = Sheet.StationsHash,
                                     Vtol = VtolType ? VtolMode : VtolMode.Auto };
            foreach (var kv in Picks) if (kv.Value != "empty") d.Picks[kv.Key] = kv.Value;
            if (PooledBuoys) foreach (var b in BuoyPool.Merge(Buoys)) d.Buoys.Add(b);
            return d;
        }

        /// True when the picks are exactly a stock preset's (then the preset's own hide list applies).
        public static bool SamePicks(Sheet sheet, LoadoutDef d, StockPreset p)
        {
            if (p == null) return false;
            var a = new Dictionary<string, string>(StringComparer.Ordinal);
            foreach (var kv in p.Picks) { var st = sheet.Find(kv.Key); if (st != null && !(st.IsBuoy && sheet.Buoys.HasPool) && kv.Value != "empty") a[kv.Key] = kv.Value; }
            if (a.Count != d.Picks.Count) return false;
            foreach (var kv in a) if (!d.Picks.TryGetValue(kv.Key, out var v) || v != kv.Value) return false;
            return true;
        }

        /// 2.0.4: a buoy is tied to the airframe with no end of life (a sheet's Until is ignored); a type the airframe's
        /// researched buoy list leaves out (Withdrawn) is never offered, in any year and outside a mission. The one end: a foreign
        /// buoy that hands over to the nation's own copy (ReplacedFrom, Brikan 2026-12-11: Korea's KAN/SSQ-53D) is not offered from then.
        public string BuoyReason(BuoyType t)
        {
            if (t == null) return null;
            if (t.Withdrawn) return "not cleared";
            if (Year == Rules.NoYear || Unrestricted) return null;
            if (t.ReplacedFrom > 0 && Year >= t.ReplacedFrom) return "replaced from " + t.ReplacedFrom;
            int y = t.From > 0 ? t.From : t.StoreYear;
            return y > 0 && Year < y ? "from " + y : null;
        }

        public int BuoysUsed => BuoyPool.Total(Buoys);

        /// Sets a buoy row's count, clamped to what the pool still has.
        public int SetBuoyCount(int row, int count)
        {
            if (row < 0 || row >= Buoys.Count) return 0;
            int others = BuoysUsed - (Buoys[row].Store.Length > 0 ? Math.Max(0, Buoys[row].Count) : 0);
            int max = Math.Max(0, Sheet.Buoys.Capacity - others);
            Buoys[row].Count = Math.Max(0, Math.Min(max, count));
            return Buoys[row].Count;
        }

        public Weights Weigh()
        {
            var lim = Limit;
            return WeighWith(lim.Kg, lim.Blocks(BlockOnLowConfidence));
        }

        Weights WeighWith(double limitKg, bool limitBlocks, int pct = -1)
        {
            double stores = 0, fuel = 0, buoys = 0; var shared = new List<Companion>();
            foreach (var st in Sheet.PylonStations)
            {
                var r = Resolved(st);
                if (!r.Carries) continue;
                stores += r.MassKg; fuel += r.FuelKg;
                if (r.Companion?.Shared == true && !shared.Exists(r.Companion.Same)) { shared.Add(r.Companion); stores += r.Companion.MassKg; }
            }
            if (PooledBuoys)
                foreach (var b in Buoys) { var t = Sheet.Buoys.FindType(b.Store); if (t != null && b.Count > 0) buoys += t.UnitMassKg * b.Count; }
            var bp = EffectiveBase();
            if (bp != null)
                foreach (var x in bp.Extras)
                {
                    if (!double.TryParse(x.Value, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out double n)) continue;
                    if (x.Key == "AdditionalMass") { if (Sheet.PartStores == null) stores += n; } else if (x.Key == "Fuel") fuel += n;
                }
            if (Sheet.PartStores != null) stores += PartStores.AdditionalMass(Sheet, PartStores.Picked(Sheet, Picks));   // as Plan.Build writes it
            return Weights.Compute(Sheet.EmptyKg, Sheet.MaxFuelKg, limitKg, stores, fuel, buoys, pct < 0 ? FuelPct : pct, limitBlocks);
        }

        /// Everything that stops Ready / Launch. Empty = good to go.
        public List<string> Blockers()
        {
            var l = new List<string>();
            foreach (var st in Sheet.PylonStations)
            {
                var r = Resolved(st);
                if (r.Why != null && (!r.IsEmpty || Pick(st) != "empty")) l.Add(st.Name + ": " + r.Why + ".");
            }
            if (PooledBuoys)
            {
                var m = BuoyPool.Merge(Buoys);
                if (BuoyPool.Total(m) > Sheet.Buoys.Capacity) l.Add("Buoys: " + BuoyPool.Total(m) + " loaded, " + Sheet.Buoys.Capacity + " chutes.");
                if (m.Count > MaxBuoyTypes) l.Add("Buoys: " + m.Count + " types, at most " + MaxBuoyTypes + " at once.");
                foreach (var b in m) { string why = BuoyReason(Sheet.Buoys.FindType(b.Store)); if (why != null) l.Add("Buoy " + b.Store + ": " + why + "."); }
            }
            if (!string.IsNullOrEmpty(DeckRefusal)) l.Add(DeckRefusal);
            var w = Weigh();
            if (w.Blocked) l.Add("Over " + LimitName(true) + " by " + Rules.Kg(w.ExcessKg) + ": reduce fuel or stores.");
            return l;
        }

        /// Notes that do not stop anything (stock pairs that are a tight fit, a low-confidence weight limit).
        public List<string> Notes()
        {
            var l = new List<string>();
            foreach (var c in Sheet.Conflicts)
                if (!c.Blocks && Picks.TryGetValue(c.A, out var pa) && pa == c.AOption && Picks.TryGetValue(c.B, out var pb) && pb == c.BOption)
                    l.Add(Sheet.Find(c.A).Name + " and " + Sheet.Find(c.B).Name + ": tight fit (" + (c.Kind.Length > 0 ? c.Kind : "close") + "), allowed.");
            // Internal-stores positions loaded with stores that pass through each other (possible in a saved loadout)
            if (BayHasClashes)
            {
                var loaded = Layout.Bay.Select(p => Sheet.Find(p.Station)).Where(st => st != null && Resolved(st).Carries).ToList();
                for (int i = 0; i < loaded.Count; i++)
                    for (int j = i + 1; j < loaded.Count; j++)
                        if (PicksClash(loaded[i], Pick(loaded[i]), loaded[j], Pick(loaded[j])))
                            l.Add(loaded[i].Short + " and " + loaded[j].Short + ": the stores pass through each other (saved before the bay check) - change the bay load.");
            }
            var w = Weigh();
            if (w.ExcessKg > 0 && !w.Blocked) l.Add("Over the listed " + LimitName(false) + " by " + Rules.Kg(w.ExcessKg) + " (low-confidence figure, not enforced).");
            if (LaunchesVertically && Sheet.VerticalTakeoffKg <= 0) l.Add("VTOL launch checked: no vertical takeoff limit known, the short takeoff limit applies.");
            return l;
        }

        /// "max takeoff weight" / "(the) vertical takeoff limit" / "(the) short takeoff limit" (in messages)
        string LimitName(bool article)
        {
            var lim = Limit;
            if (!lim.VtolType) return "max takeoff weight";
            return (article ? "the " : "") + (lim.IsVertical ? "vertical" : "short") + " takeoff limit";
        }

        // ---------------------------------------------------------------- fuel buttons and warnings

        /// The least fuel the fuel buttons give a loadout (saved loadouts are read back within
        /// 5..100%, the game cuts the fuel by this percentage after takeoff).
        public const int MinFuelPct = 5;

        /// Takeoff weight at a fuel percentage, everything else as it is (0 when the sheet has no empty mass).
        public double TakeoffKgAt(int pct) => WeighWith(0, false, Math.Max(0, Math.Min(100, pct))).TakeoffKg;

        /// The takeoff limit that would be in force at a takeoff weight: the "VTOL launch" box in auto follows the weight, so the
        /// limit in force can change with the fuel (Limit = LimitAt(TakeoffKg)).
        public TakeoffLimit LimitAt(double takeoffKg) =>
            TakeoffLimit.For(Sheet, Launch, VtolType && VtolLaunch.Wants(VtolMode, Sheet, takeoffKg) && DeckVerticalSpots != 0);

        /// Why the "V" (vertical takeoff fuel) button does nothing here, or null: only VTOL types have it; it needs a vertical
        /// takeoff limit, the takeoff weight and a vertical spot on the deck (or a deck that launches the aircraft vertically).
        public string VtolFuelReason
        {
            get
            {
                if (!VtolType) return "Not a VTOL aircraft.";
                if (Sheet.VerticalTakeoffKg <= 0) return "No vertical takeoff limit is known for this aircraft.";
                if (Sheet.EmptyKg <= 0) return "The takeoff weight of this aircraft is not known.";
                if (DeckVerticalSpots == 0 && Launch != LaunchMode.Vertical) return "No vertical spot on this deck: the aircraft rolls whatever its fuel.";
                return null;
            }
        }

        /// The "V" button: the highest fuel (MinFuelPct..100%) whose takeoff weight fits the vertical takeoff limit. A box the
        /// player unchecked goes back to auto (it then checks: the weight fits). When even the least fuel is too heavy the fuel stays
        /// as it is (Ok false, red message).
        public FuelChange FuelForVtol()
        {
            string why = VtolFuelReason;
            if (why != null) return new FuelChange { Ok = false, Pct = FuelPct, Message = why, Level = FuelLevel.None };
            double vto = Sheet.VerticalTakeoffKg;
            for (int p = 100; p >= MinFuelPct; p--)
            {
                if (TakeoffKgAt(p) > vto + 1e-6) continue;
                FuelPct = p;
                string auto = "";
                if (VtolMode == VtolMode.Off) { VtolMode = VtolMode.Auto; auto = "; VTOL launch follows the weight again"; }
                return new FuelChange
                {
                    Ok = true, Pct = p, Level = LevelOf(p),
                    Message = "Fuel " + p + "%: the most for a vertical takeoff (limit " + Rules.Kg(vto) + ")" + RangeNote(p) + auto + ".",
                };
            }
            double over = TakeoffKgAt(MinFuelPct) - vto;
            return new FuelChange
            {
                Ok = false, Pct = FuelPct, Level = FuelLevel.Red,
                Message = "Too heavy for a vertical takeoff even at " + MinFuelPct + "% fuel (" + Rules.Kg(over) + " over the vertical takeoff limit of "
                    + Rules.Kg(vto) + "): fuel left at " + FuelPct + "%, remove stores to take off vertically.",
            };
        }

        /// The ">" button: the most fuel (up to 100%) the takeoff limit in force allows - max takeoff weight, short takeoff
        /// limit, or the vertical takeoff limit where the aircraft then launches vertically (LimitAt: the box in auto follows the
        /// weight, so a heavier load rolls under the short takeoff limit). When the stores alone exceed it: MinFuelPct and a red
        /// message.
        public FuelChange FuelToMax()
        {
            if (Sheet.EmptyKg <= 0)
            {
                FuelPct = 100;
                return new FuelChange { Ok = true, Pct = 100, Message = "Fuel 100%: the takeoff weight of this aircraft is not known, so there is no limit to fit." };
            }
            for (int p = 100; p >= MinFuelPct; p--)
            {
                double tow = TakeoffKgAt(p);
                var lim = LimitAt(tow);
                if (lim.Kg <= 0)
                {
                    FuelPct = 100;
                    return new FuelChange { Ok = true, Pct = 100, Message = "Fuel 100%: no takeoff weight limit is known for this aircraft." };
                }
                if (tow > lim.Kg + 1e-6) continue;
                FuelPct = p;
                return new FuelChange
                {
                    Ok = true, Pct = p, Level = LevelOf(p),
                    Message = p == 100 ? "Fuel 100%: within the " + LimitWord(lim) + " (" + Rules.Kg(lim.Kg) + ")."
                                       : "Fuel " + p + "%: the most the " + LimitWord(lim) + " (" + Rules.Kg(lim.Kg) + ") allows" + RangeNote(p) + ".",
                };
            }
            FuelPct = MinFuelPct;
            double tmin = TakeoffKgAt(MinFuelPct);
            var lmin = LimitAt(tmin);
            return new FuelChange
            {
                Ok = true, Pct = MinFuelPct, Level = FuelLevel.Red,
                Message = "The stores alone exceed the " + LimitWord(lmin) + " (" + Rules.Kg(lmin.Kg) + "): fuel set to the minimum " + MinFuelPct + "%, still "
                    + Rules.Kg(tmin - lmin.Kg) + " over, remove stores.",
            };
        }

        static string LimitWord(TakeoffLimit lim) => !lim.VtolType ? "max takeoff weight" : lim.IsVertical ? "vertical takeoff limit" : "short takeoff limit";

        /// Below 80% a plain note, below 60% yellow, below 40% red.
        public static FuelLevel LevelOf(int pct) => pct < 40 ? FuelLevel.Red : pct < 60 ? FuelLevel.Yellow : pct < 80 ? FuelLevel.Note : FuelLevel.None;

        static string RangeWord(int pct) => LevelOf(pct) == FuelLevel.Red ? "low fuel, short range" : "reduced range";
        static string RangeNote(int pct) => LevelOf(pct) == FuelLevel.None ? "" : " — " + RangeWord(pct);

        /// "Fuel 55% — reduced range" ("" from 80% up).
        public static string FuelWarningText(int pct) => LevelOf(pct) == FuelLevel.None ? "" : "Fuel " + pct + "% — " + RangeWord(pct);

        /// The status warning of the fuel on board now.
        public (FuelLevel Level, string Text) FuelWarning => (LevelOf(FuelPct), FuelWarningText(FuelPct));

        /// 2.0.3 (FORMAT.md 17): the sweep step the picks hold a swing wing at; Held false = the wings sweep fully.
        public WingSweepHold SweepHold => WingSweep.Hold(Sheet, WingSweep.Options(Sheet, st => Resolved(st)));

        // ---------------------------------------------------------------- footer: fuel bar + weight line

        /// The weight line turns amber when the spare weight is at most this share of the limit.
        public const double NearLimitShare = 0.02;

        /// The weight line under the fuel bar and its level (0 normal, 1 amber: within NearLimitShare of the limit, 2 red: over it):
        /// "Takeoff 11,116 / 11,135 kg max takeoff · 19 kg spare", "… · 240 kg over". limitWord: "max takeoff" / "short takeoff" /
        /// "vertical takeoff" (the limit in force).
        public static (string Text, int Level) TakeoffLine(Weights w, string limitWord)
        {
            if (w == null) return ("", 0);
            if (!w.HasTakeoff) return ("Stores " + Rules.Kg(w.AllStoresKg) + (w.LimitKg > 0 ? " · " + limitWord + " limit " + Rules.Kg(w.LimitKg) : "") + " (no empty mass known)", 0);
            if (w.LimitKg <= 0) return ("Takeoff " + Rules.Kg(w.TakeoffKg) + " · no takeoff limit known", 0);
            double tow = Math.Round(w.TakeoffKg), lim = Math.Round(w.LimitKg), spare = lim - tow;
            string head = "Takeoff " + Num(tow) + " / " + Num(lim) + " kg " + limitWord;
            if (spare < 0) return (head + " · " + Num(-spare) + " kg over", 2);
            return (head + " · " + Num(spare) + " kg spare", spare <= lim * NearLimitShare ? 1 : 0);
        }

        /// The caption on the fuel bar: "4,410 / 8,820 kg fuel" (internal + the fuel in tanks / pods; at the fuel percentage).
        public static string FuelCaption(Weights w)
        {
            if (w == null) return "";
            double max = w.InternalFuelKg + w.StoresFuelKg;
            return max > 0 ? Num(w.FuelKg) + " / " + Num(max) + " kg fuel" : "fuel capacity not known";
        }

        static string Num(double kg) => Math.Round(kg).ToString("#,0", System.Globalization.CultureInfo.InvariantCulture);

    }
}
