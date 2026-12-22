#nullable disable
using System.Runtime.CompilerServices;
using Alm.Core;
using SeaPower;
using SeapowerUI.ViewModels;

namespace Alm
{
    /// The only place that touches flight decks. Every entry checks that the deck belongs to the player:
    /// nothing is ever added to a computer-controlled deck.
    internal static class Deck
    {
        const string SaveKey = "ALM3_CustomLoadouts";

        /// The game's own test for "the player commands this unit" (it builds the Flight Deck panel on
        /// AcceptsOrdersFromPlayer), narrowed to units of a player-side task force: with "control enemy units"
        /// switched on, enemy decks still get nothing.
        public static bool IsPlayerDeck(FlightDeck deck)
        {
            try
            {
                var o = deck?._baseObject;
                return o != null && o._taskforce != null && o.IsPlayerObject && o.AcceptsOrdersFromPlayer;
            }
            catch { return false; }
        }

        /// The Loadout tab is offered for every player deck that has at least one aircraft type with a usable sheet,
        /// whether or not an aircraft of that type is on board right now (a frigate whose helicopter is airborne keeps its tab).
        public static bool HasEditable(FlightDeck deck)
        {
            if (!IsPlayerDeck(deck) || deck._vehiclesOnBoard == null) return false;
            foreach (var v in deck._vehiclesOnBoard) if (v != null && Catalog.Get(v._fileName) != null) return true;
            return false;
        }

        /// Aircraft types offered in the tab's Aircraft list: the types with a sheet that have aircraft on
        /// board now (deck / hangar). The game's count leaves out aircraft in a readying / launch task and in the air, so the
        /// list follows launches, landings and losses on every refresh; empty when nothing of a supported type is on board.
        public static List<VehicleTypeOnBoard> Editable(FlightDeck deck)
        {
            if (!IsPlayerDeck(deck) || deck._vehiclesOnBoard == null) return new List<VehicleTypeOnBoard>();
            return DeckList.OnBoard(deck._vehiclesOnBoard, v => v.Numbers, v => Catalog.Get(v._fileName) != null);
        }

        /// Why a deck gets no Loadout tab (for the log).
        public static string WhyNot(FlightDeck deck)
        {
            try
            {
                var o = deck?._baseObject;
                if (o == null) return "the deck has no unit";
                if (o._taskforce == null || !o.IsPlayerObject) return "not a unit of the player's side";
                if (!o.AcceptsOrdersFromPlayer) return "the unit does not take the player's orders";
                if (deck._vehiclesOnBoard == null || deck._vehiclesOnBoard.Count == 0) return "no aircraft types on the deck";
                var parts = new List<string>();
                foreach (var v in deck._vehiclesOnBoard)
                    if (v != null) parts.Add(v._fileName + " (on board " + v.Numbers + ", squadrons " + (v.Squadrons?.Count ?? 0) + ", sheet " + (Catalog.Get(v._fileName) != null ? "yes" : "NO") + ")");
                return "no aircraft type with a station sheet (the generator makes none for a type whose stock loadouts put no store on a hardpoint): " + string.Join(", ", parts);
            }
            catch (Exception ex) { return "error: " + ex.Message; }
        }

        /// How the deck launches this aircraft type with the named loadout, by the game's own
        /// FlightDeck.LaunchesRolling / LaunchesVertical: they apply the launch points' AllowedType (a point that takes
        /// Plane and VTOL is a rolling point), size, class and role rules and VTOL_AllowedLoadouts (by loadout NAME).
        /// Vertical only when LaunchesVertical is true and LaunchesRolling false. On game build 261116, which lacks both, ALM's copy (GameCompat). noPoint = a VTOL type that the deck
        /// launches neither way with this loadout name. Unknown (why set) when the deck cannot be asked.
        public static LaunchMode LaunchModeFor(FlightDeck deck, VehicleTypeOnBoard v, string loadoutName, out bool noPoint, out string why)
        {
            noPoint = false; why = null;
            if (deck == null) { why = "no flight deck"; return LaunchMode.Unknown; }
            if (v == null) { why = "no aircraft type"; return LaunchMode.Unknown; }
            try
            {
                string name = loadoutName ?? "";
                bool rolling = GameCompat.LaunchesRolling(deck, v, name);
                bool vertical = GameCompat.LaunchesVertical(deck, v, name);
                noPoint = v._type == VehicleType.VTOL && !rolling && !vertical;
                return TakeoffLimit.FromDeck(vertical, rolling);
            }
            catch (Exception ex) { why = ex.GetType().Name + ": " + ex.Message; return LaunchMode.Unknown; }
        }

        // ------------------------------------------------------------ vertical launch from helicopter spots

        static readonly ConditionalWeakTable<LaunchPoint, object> AddedSpots = new ConditionalWeakTable<LaunchPoint, object>();
        static readonly ConditionalWeakTable<FlightDeck, object> SpotsDone = new ConditionalWeakTable<FlightDeck, object>();

        /// A helicopter spot this plugin opened to VTOL (in memory): it takes only custom loadouts with VTOL launch on.
        public static bool IsAddedSpot(LaunchPoint lp) => lp != null && AddedSpots.TryGetValue(lp, out _);

        /// What a flight deck point is for the CheckSupport decision.
        public static PointKind KindOf(FlightDeckPoint p)
        {
            if (!(p is LaunchPoint lp)) return PointKind.Other;
            if (GameCompat.IsRollingLaunch(lp)) return PointKind.Rolling;
            return IsAddedSpot(lp) ? PointKind.AddedVertical : PointKind.Vertical;
        }

        /// VTOL_Rotation given to the spots the plugin opens (Kiev's convention: -60, to port). Spots that allow VTOL in their own
        /// file keep theirs.
        public const float OpenedSpotHeading = -60f;

        static bool HelicopterOnly(LaunchPoint lp) => lp._allowedTypes.Contains(VehicleType.Helicopter) && !lp._allowedTypes.Contains(VehicleType.VTOL)
            && !lp._allowedTypes.Contains(VehicleType.Plane) && !lp._allowedTypes.Contains(VehicleType.STOL);

        /// On a PLAYER deck that already allows VTOL at some launch point, its Helicopter-only launch points also allow VTOL (added
        /// to _allowedTypes in memory, no ini file), so a custom loadout with VTOL launch on can take off vertically from them. A spot
        /// is only opened when at least one elevator serves it and every elevator that serves it has a taxi route to it (the game
        /// taxis along FlightDeck.FindTaxiRoute; helicopters use the same routes). Size, class and role rules of the spot still
        /// apply (FlightDeckPoint.CheckSupport). Once per deck; logged.
        public static void EnableVerticalSpots(FlightDeck deck)
        {
            if (deck == null || SpotsDone.TryGetValue(deck, out _) || !IsPlayerDeck(deck)) return;
            SpotsDone.Add(deck, null);
            string unit = deck._baseObject?.DisplayNameShort ?? "?";
            try
            {
                var lps = deck._launchPoints;
                if (lps == null || !lps.Any(lp => lp != null && lp._allowedTypes.Contains(VehicleType.VTOL))) return;
                var opened = new List<string>(); var skipped = new List<string>();
                foreach (var lp in lps)
                {
                    if (lp == null || !HelicopterOnly(lp)) continue;
                    var serving = (deck._elevators ?? new List<Elevator>()).Where(e => e != null && GameCompat.ServesLaunchPoint(e, lp._sectionName)).ToList();
                    if (serving.Count == 0) { skipped.Add(lp._sectionName + " (no elevator serves it)"); continue; }
                    var noRoute = serving.Where(e => deck.FindValidRoutes(e, lp).Count == 0).Select(e => e._sectionName).ToList();
                    if (noRoute.Count > 0) { skipped.Add(lp._sectionName + " (no taxi route from " + string.Join(", ", noRoute) + ")"); continue; }
                    lp._allowedTypes.Add(VehicleType.VTOL);
                    lp._vtolRotation = OpenedSpotHeading;   // lift off to port, away from the island and the spots ahead (user decision)
                    AddedSpots.Add(lp, null);
                    opened.Add(lp._sectionName);
                }
                if (opened.Count > 0) SpotCache.Remove(deck);   // counted before the spots were opened: count again
                if (opened.Count > 0 || skipped.Count > 0)
                    Entry.Info("VTOL launch: " + unit + ": " + (opened.Count > 0 ? "helicopter launch points " + string.Join(", ", opened) + " also take VTOL aircraft whose custom loadout has VTOL launch on (in memory; liftoff heading " + OpenedSpotHeading.ToString("0", System.Globalization.CultureInfo.InvariantCulture) + ")" : "no helicopter launch point opened")
                        + (skipped.Count > 0 ? "; not opened: " + string.Join("; ", skipped) : "") + ".");
            }
            catch (Exception ex) { Entry.Error("VTOL launch: helicopter spots of " + unit, ex); }
        }

        /// True while VerticalSpots asks the launch points: the CheckSupport prefix then treats the probe name as VTOL launch on.
        internal static bool Probing;
        internal const string ProbeName = "ALM3_vtolprobe00";
        static readonly ConditionalWeakTable<FlightDeck, Dictionary<string, int>> SpotCache = new ConditionalWeakTable<FlightDeck, Dictionary<string, int>>();
        static bool _spotsFailed;

        /// Launch points of the deck that take this aircraft type vertically for a loadout with VTOL launch on, and that an
        /// elevator which takes it serves (what HandlePendingLaunchTask needs): non-rolling points that allow VTOL (opened spots
        /// included), the game's size / class / role checks, VTOL_AllowedLoadouts ignored. Cached per deck and type. 0 on error.
        public static int VerticalSpots(FlightDeck deck, string className, List<ObjectBaseParameters.UnitRoles> roles, bool isLarge, bool isVeryLarge)
        {
            if (deck == null || string.IsNullOrEmpty(className)) return 0;
            var cache = SpotCache.GetValue(deck, _ => new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase));
            if (cache.TryGetValue(className, out int n)) return n;
            n = 0;
            bool was = Probing;
            try
            {
                EnableVerticalSpots(deck);
                Probing = true;
                foreach (var lp in deck._launchPoints)
                {
                    if (lp == null || GameCompat.IsRollingLaunch(lp) || !lp._allowedTypes.Contains(VehicleType.VTOL)) continue;
                    if (!lp.CheckSupport(className, roles, isLarge, isVeryLarge, ProbeName)) continue;
                    if (deck._elevators.Any(e => e != null && GameCompat.ServesLaunchPoint(e, lp._sectionName) && e.CheckSupport(className, roles, isLarge, isVeryLarge, ProbeName))) n++;
                }
            }
            catch (Exception ex) { n = 0; if (!_spotsFailed) { _spotsFailed = true; Entry.Error("VTOL launch: vertical spots of " + className + " (it launches as the deck decides)", ex); } }
            finally { Probing = was; }
            cache[className] = n;
            return n;
        }

        public static int VerticalSpots(FlightDeck deck, VehicleTypeOnBoard v) =>
            v == null ? 0 : VerticalSpots(deck, v._fileName, v._unitRoles, v._isLarge, v._isVeryLarge);

        /// Whether a custom loadout name the tab has not shown in this session (a pending launch or an aircraft from a save) wants a
        /// vertical launch: its saved mode (auto by weight at the mission year) and not over the vertical takeoff limit.
        public static bool ResolveWants(string loadoutName)
        {
            var def = Registry.Find(loadoutName);
            if (def == null) return false;
            var sheet = Catalog.Get(def.Aircraft);
            if (sheet == null) return false;
            var ed = new Editor(sheet) { Year = Builder.Year(), EnforceNations = false, VtolType = true };
            ed.LoadDef(def);
            bool wants = ed.WantsVertical;
            Entry.Info("VTOL launch: " + loadoutName + " (" + def.Aircraft + ") read back from custom_loadouts.json: VTOL launch " + VtolLaunch.ToText(def.Vtol)
                + ", takeoff weight " + Rules.Kg(ed.TakeoffKg) + " -> " + (wants ? "vertical where the deck has a vertical spot" : "the deck's normal launch") + ".");
            return wants;
        }

        /// The Loadout object of a custom loadout on a player deck (added when it is not there yet).
        public static Loadout Ensure(FlightDeck deck, VehicleTypeOnBoard v, Sheet sheet, LoadoutDef def, out string error)
        {
            error = null;
            if (!IsPlayerDeck(deck)) { error = "Not a flight deck you command."; return null; }
            if (v == null || !deck._vehiclesOnBoard.Contains(v)) { error = "That aircraft type is not on this deck."; return null; }
            var built = Builder.Build(sheet, def, out error);
            if (built == null) return null;
            VtolNames.Remember(def);   // launch points with VTOL_AllowedLoadouts check it by its base loadout's name
            var have = v.GetLoadoutByName(built.Name);
            if (have != null)
            {
                // same name = same content; refresh what depends on the mission year and keep the object (tasks hold it)
                have._accountableAmmunition = built._accountableAmmunition;
                have.AmmunitionAmounts = built.AmmunitionAmounts;
                have._ammoPoints = built._ammoPoints;
                have._readyUpDuration = built._readyUpDuration;
                have._coolDownTime = built._coolDownTime;
                have.OwnerIni = built.OwnerIni;
                return have;
            }
            v.Loadouts.Add(built);
            deck.UpdateLoadoutsAvailability(v._fileName);
            return built;
        }

        /// Ready (launch = false) or Launch through the game's own FlightDeck.createLaunchTask.
        /// Returns null when the order was accepted, otherwise the reason.
        /// `wanted` = the Loadout tab's own aircraft count (the Flight Deck tab's Assigned is neither read nor written); `ordered` =
        /// the count the order really took: never more than the squadron has in the hangar now or the game's own tab would offer
        /// (OrderCount.MaxFor), 0 when the order was not given.
        public static string Order(FlightDeckViewModel vm, VehicleTypeOnBoard v, Squadron squadron, Sheet sheet, LoadoutDef def, bool launch, int wanted, out int ordered)
        {
            ordered = 0;
            var deck = vm?.FlightDeck;
            if (!IsPlayerDeck(deck)) return "Not a flight deck you command.";
            if (v == null || squadron == null || !v.Squadrons.Contains(squadron)) return "Select a squadron.";
            if (squadron.Numbers < 1) return "No aircraft left in that squadron.";
            string callsign = vm.SelectedSquadron == squadron && !string.IsNullOrEmpty(vm.SelectedCallsign) ? vm.SelectedCallsign : squadron.Callsigns.FirstOrDefault();
            if (string.IsNullOrEmpty(callsign)) return "The squadron has no callsign to launch under.";
            int count = OrderCount.Ordered(wanted, OrderCount.MaxFor(squadron.Numbers, deck.DeckParkSlots));
            var lo = Ensure(deck, v, sheet, def, out string error);
            if (lo == null) return error ?? "The loadout could not be built.";
            Registry.Remember(def);
            GameCompat.SetPlanningNation(lo, squadron.NationId);   // the beta's; build 261116 has none
            var ltp = new LaunchTaskParameters { _launchCount = count };
            var task = GameCompat.CreateLaunchTask(deck, v, lo, squadron, callsign, ltp, launch);   // 7 or 8 parameters by game build
            if (task == null) return "The flight deck refused the order (launches disabled or not enough ammunition on board).";
            ordered = count;
            return null;
        }

        /// Saved games store a pending launch's loadout by its index in the aircraft type's list, so the custom
        /// loadouts of a player deck are written next to the deck's own state, in list order.
        public static void Save(FlightDeck deck, IniHandler ini, string section)
        {
            if (!IsPlayerDeck(deck) || ini == null || deck._vehiclesOnBoard == null) return;
            var parts = new List<string>();
            foreach (var v in deck._vehiclesOnBoard)
            {
                if (v == null) continue;
                var names = v.Loadouts.Where(l => l != null && LoadoutDef.IsCustomName(l.Name)).Select(l => l.Name).ToList();
                if (names.Count > 0) parts.Add(v._fileName + ":" + string.Join(",", names));
            }
            if (parts.Count > 0) ini.writeValue(section, SaveKey, string.Join(";", parts));
        }

        /// Before the game reads a saved deck: put the custom loadouts back, in the saved order.
        public static void Restore(FlightDeck deck, IniHandler ini, string section)
        {
            if (!IsPlayerDeck(deck) || ini == null) return;
            string saved = ini.readValue(section, SaveKey, "", false);
            if (string.IsNullOrEmpty(saved)) return;
            EnableVerticalSpots(deck);   // a restored pending launch with VTOL launch on needs the helicopter spots
            // Keel's activity journal - one scope for the whole restore (ALM's scopes inside it are left out)
            using (Activity.Batch(AlmActivityKind.GameAction, "restore custom loadouts: " + (deck._baseObject?.DisplayNameShort ?? "?") + " " + saved.Split(';').Length + " type(s)"))
            {
                foreach (var part in saved.Split(';'))
                {
                    int c = part.IndexOf(':');
                    if (c < 1) continue;
                    string file = part.Substring(0, c);
                    var v = deck._vehiclesOnBoard.FirstOrDefault(x => x != null && x._fileName == file);
                    if (v == null) continue;
                    var sheet = Catalog.Get(file);
                    foreach (var name in part.Substring(c + 1).Split(','))
                    {
                        if (!LoadoutDef.IsCustomName(name) || v.GetLoadoutByName(name) != null) continue;
                        var def = Registry.Find(name);
                        Loadout lo = null; string error = null;
                        if (def != null) PartStores.BringOver(def, sheet);
                        if (def != null && def.StaleFor(sheet)) { error = "made for other stations of the aircraft (stations_hash changed)"; def = null; }
                        if (def != null && sheet != null) lo = Ensure(deck, v, sheet, def, out error);
                        if (lo == null)
                        {
                            // keep the place in the list so that the saved indexes of the loadouts after it stay right
                            Entry.Warn("Saved custom loadout " + name + " of " + file + " cannot be rebuilt (" + (error ?? "not in custom_loadouts.json") + "): an empty placeholder takes its place.");
                            LoadoutTrouble.Mark(file, name, sheet == null ? "ALM has no station sheet for this aircraft any more"
                                                            : error == null ? "it is no longer in ALM's saved loadouts"
                                                            : error.StartsWith("made for other stations") ? "the aircraft's stations changed since it was saved"
                                                            : "its stores could not be placed");
                            v.Loadouts.Add(new Loadout(name) { OwnerIni = Builder.Ini(file) });
                        }
                        else LoadoutTrouble.Clear(file, name);
                    }
                }
            }
        }
    }
}
