using System;
using System.Collections.Generic;
using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// What stays on the aircraft when its drop tanks are dropped (Core/PylonTanks.cs, Game/PylonTankFuel.cs): everything on a tanker
    /// (a buddy refueling store such as the D-704 of the A-6E and S-3A tanker loadouts, or an aerial refueling system), and tank parts
    /// that are fixed on the real aircraft (the C-130's wing tanks), whose fuel is kept and counts as internal, like the RPK-10's.
    public class KeptTankTests
    {
        static bool Buddy(string file) => file == "usn_d-704";

        [Fact] public void A_tanker_keeps_every_tank_and_pod()
        {
            Assert.True(PylonTanks.IsTanker(new[] { "usn_tank_300_a-6", "usn_d-704" }, Buddy, false));    // A-6E with the D-704
            Assert.True(PylonTanks.IsTanker(new[] { "usn_tank_300_a-6" }, Buddy, true));                 // an aerial refueling system (C-130, KA-3B)
            Assert.False(PylonTanks.IsTanker(new[] { "usn_tank_300_a-6", "usn_mk-82" }, Buddy, false));  // a strike A-6E drops its tanks
            Assert.False(PylonTanks.IsTanker(null, Buddy, false));
            Assert.False(PylonTanks.IsTanker(new[] { "usn_d-704" }, null, false));
        }

        [Fact] public void The_C130_wing_tanks_are_fixed_and_keep_their_fuel()
        {
            Assert.Equal(new[] { "Fuel_Tanks" }, PylonTanks.FixedTankParts("usaf_c-130"));
            Assert.True(PylonTanks.IsFixedTankPart("USAF_C-130", "fuel_tanks"));
            Assert.False(PylonTanks.IsFixedTankPart("usn_a-6e", "Fuel_Tank_L"));             // the A-6's tanks are drop tanks
            Assert.Empty(PylonTanks.FixedTankParts("usn_a-6e"));
            Assert.Empty(PylonTanks.FixedTankParts(null));
            // C-130 Tanker loadout: internal 20300 kg, Fuel=18660 on the loadout itself (cargo-hold tank + the two wing tanks), no stores
            float inner = 20300, declared = PylonTanks.DeclaredFuel(18660, 0, 0);
            Assert.Equal(18660f, declared);
            float seen = PylonTanks.AsInternal(inner, 3800, declared).Fuel;
            Assert.False(TestOnly.TanksEmpty(seen, inner + 18660, 100));                    // nothing to drop, ever
            Assert.Equal((30000f, inner + 18660), TestOnly.AfterDrop(seen, 30000));         // a drop costs no fuel
            Assert.Equal(1000f, PylonTanks.DeclaredFuel(3298, 908 * 2, 482));              // the loadout's own fuel: total minus stores and containers
            Assert.Equal(0f, PylonTanks.DeclaredFuel(908, 908, 0));
        }

        [Fact] public void Store_and_container_fuel_add_up()
        {
            var fuel = new Dictionary<string, float> { ["alm_rk_rpk"] = 390, ["mod_tank_pod"] = 500 };
            Func<string, float> of = f => fuel.TryGetValue(f, out var v) ? v : 0f;
            Assert.Equal(390f, PylonTanks.Fuel(new[] { "alm_rk_rpk", "mod_tank_pod" }, of));                      // ALM rack tanks only
            Assert.Equal(890f, PylonTanks.Fuel(new[] { "alm_rk_rpk", "mod_tank_pod" }, of, almRacksOnly: false));  // every container
            Assert.Equal(908f * 3, PylonTanks.StoreFuel(new[] { ("usn_d-704", 1, 908f), ("usn_tank_300_a-6", 2, 908f) }));
            Assert.Equal(0f, PylonTanks.StoreFuel(null));
        }
    }
}
