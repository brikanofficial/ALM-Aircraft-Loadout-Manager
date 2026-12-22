#nullable disable
using System.Globalization;

namespace Alm.Core
{
    /// Fuel that stays on the aircraft when its drop tanks are dropped: ALM's own rack containers (the RPK-10 - Mirage III/5
    /// centerline combined fuel tank and bomb carrier, alm_rk_rpk, [General] Fuel=390) and the tankage of aircraft whose tank parts are
    /// fixed on the real aircraft (FixedTanks: the C-130's wing tanks). A tanker drops nothing at all (IsTanker).
    ///
    /// How the game handles external fuel (decompiled Seapower-Scripts 2026-12-04, same as 261130):
    ///  - one fuel pool. WeaponSystemHardpoint.LoadWeaponContainer adds a container's [General] Fuel to obp._loadoutFuel (fuel-tank stores add
    ///    their AmmunitionParameters._fuelMassInKg the same way), AircraftLoader.ApplyLoadoutInfluences sets _defaultMaxFuel = internal fuel and
    ///    _maxFuel = internal + _loadoutFuel. So the RPK's 390 kg are already part of the aircraft's usable fuel (no patch needed for that).
    ///  - "external fuel" = fuel above _defaultMaxFuel. ObjectBase.UpdateEmptyDropTanks (every second in flight) calls DropFueltanks once
    ///    _currentFuelMass <= _defaultMaxFuel + 1 (doctrine EmptyDropTankRule NeverKeep / WhenTankerAvailable without a tanker); the threat
    ///    check calls DropFueltanks(combatDrop: true) when CombatDropsTanks() (CombatDropTankRule Always, or WhenEmpty below internal + 1);
    ///    the player's "Drop fuel tanks" order and LoadDropTankState (saved FuelTanksDropped) do the same.
    ///  - DropFueltanks: _maxFuel = _defaultMaxFuel, current fuel capped there (the rest is lost), JettisonTankParts, and every Fueltank store
    ///    (_fueltankAmmunitionGroups) is released. A container is never released: only its rounds are, one by one, by their own attacks.
    /// So without help the RPK's remaining fuel would vanish on a combat drop / the drop order / a save reload (the tank itself stays on), and
    /// the real drop tanks would only be judged empty after the RPK's fuel had burned too.
    ///
    /// The game releases a buddy refueling store with the drop tanks (it is a Fueltank store), and once _fuelTanksDropped is set a tanker
    /// that offloads its own fuel offers none (SupplySystem.FuelCargoCapacity); JettisonTankParts hides every shown model part whose name
    /// contains "tank", fixed ones too (StoreDrag.IsTankPart).
    ///
    /// ALM's rule (patches in Game/PylonTankFuel.cs): a tanker (IsTanker) never drops its tanks - DropFueltanks does nothing for it and the
    /// game's planning does not count on a drop - so its tanks and pods stay on until it lands and it keeps refueling. For other aircraft,
    /// while those five methods run, the kept fuel - that of the ALM rack containers and the fixed tanks the aircraft carries - counts as
    /// internal fuel (_defaultMaxFuel + kept fuel, the clean range scaled with it), and the shown tank parts are without the fixed ones.
    /// Then: drop tanks are judged empty and dropped when the fuel reaches internal + kept fuel; an aircraft whose only external fuel is
    /// kept fuel never triggers a drop; a drop (combat, empty, player order, save reload) releases only the real drop tanks and keeps the
    /// RPK, the fixed tanks and their fuel; releasing the RPK's bombs releases only the bombs. Sea Power has no "jettison all stores"
    /// command; the player's Drop fuel tanks order behaves as above.
    public static class PylonTanks
    {
        public const string RackPrefix = "alm_rk_";
        /// in-memory copies (Picking.ContainerName): alm3_<container>_a..._<round>
        public const string MemoryRackPrefix = "alm3_alm_rk_";

        public static bool IsAlmRack(string containerFile) =>
            !string.IsNullOrEmpty(containerFile) && (containerFile.StartsWith(RackPrefix, StringComparison.OrdinalIgnoreCase) || containerFile.StartsWith(MemoryRackPrefix, StringComparison.OrdinalIgnoreCase));

        /// Fuel (kg) of the containers in the list (container file names as WeaponSystemHardpoint._containerStoreFiles holds them, one per
        /// loaded container); fuelOf reads a container's [General] Fuel. Only ALM rack containers count, unless almRacksOnly is false.
        public static float Fuel(IEnumerable<string> containerFiles, Func<string, float> fuelOf, bool almRacksOnly = true)
        {
            float kg = 0f;
            if (containerFiles == null || fuelOf == null) return 0f;
            foreach (var f in containerFiles)
            {
                if (almRacksOnly && !IsAlmRack(f)) continue;
                float v = fuelOf(f);
                if (v > 0f && !float.IsNaN(v) && !float.IsInfinity(v)) kg += v;
            }
            return kg;
        }

        /// Fuel (kg) of fuel-tank stores (ammunition file, count, [General] Fuel per store).
        public static float StoreFuel(IEnumerable<(string File, int Count, float FuelKg)> stores)
        {
            float kg = 0f;
            if (stores == null) return 0f;
            foreach (var (file, count, fuel) in stores)
                if (count > 0 && fuel > 0f && !float.IsNaN(fuel) && !float.IsInfinity(fuel) && !string.IsNullOrEmpty(file))
                    kg += fuel * count;
            return kg;
        }

        /// A tanker - an aircraft that carries a buddy refueling store (isBuddyStore tells one by its file) or has an aerial refueling
        /// system - keeps every fuel tank and pod on until it lands.
        public static bool IsTanker(IEnumerable<string> loadedStoreFiles, Func<string, bool> isBuddyStore, bool hasRefuelSystem)
        {
            if (hasRefuelSystem) return true;
            if (loadedStoreFiles == null || isBuddyStore == null) return false;
            foreach (var f in loadedStoreFiles)
                if (!string.IsNullOrEmpty(f) && isBuddyStore(f)) return true;
            return false;
        }

        /// Tank parts of the aircraft model that are fixed on the real aircraft: a drop never hides them, and the fuel the loadout itself
        /// declares (its weapon systems' Fuel=, the tankage that is neither a store nor a container) stays and counts as internal.
        /// usaf_c-130: Fuel_Tanks = the two external tanks between the engines (2 x 5148 l in the aircraft ini), fixed on the C-130;
        /// its loadouts declare their cargo-hold tanks the same way.
        static readonly Dictionary<string, string[]> FixedTanks = new Dictionary<string, string[]>(StringComparer.OrdinalIgnoreCase)
        {
            ["usaf_c-130"] = new[] { "Fuel_Tanks" },
        };

        /// The fixed tank parts of an aircraft (by its ini name); none for most aircraft.
        public static IReadOnlyList<string> FixedTankParts(string aircraft) =>
            aircraft != null && FixedTanks.TryGetValue(aircraft, out var parts) ? parts : Array.Empty<string>();

        public static bool IsFixedTankPart(string aircraft, string part)
        {
            if (string.IsNullOrEmpty(part)) return false;
            foreach (var p in FixedTankParts(aircraft))
                if (string.Equals(p, part, StringComparison.OrdinalIgnoreCase)) return true;
            return false;
        }

        /// The fuel the loadout itself declares: the loadout fuel minus that of its fuel-tank stores and its containers.
        public static float DeclaredFuel(float loadoutFuel, float storeFuel, float containerFuel) => Math.Max(0f, loadoutFuel - storeFuel - containerFuel);

        /// The internal capacity and clean range the drop-tank logic sees: the pylon-tank fuel counts as internal (unchanged when there is none,
        /// or nothing sensible to scale).
        public static (float Fuel, float RangeKm) AsInternal(float defaultMaxFuel, float defaultRangeKm, float pylonFuel)
        {
            if (pylonFuel <= 0f || defaultMaxFuel <= 0f) return (defaultMaxFuel, defaultRangeKm);
            float f = defaultMaxFuel + pylonFuel;
            return (f, defaultRangeKm * f / defaultMaxFuel);
        }

        public static string Describe(float kg) => kg.ToString("0", CultureInfo.InvariantCulture) + " kg";
    }
}
