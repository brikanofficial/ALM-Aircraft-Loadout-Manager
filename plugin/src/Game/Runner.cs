#nullable disable
using SeaPower;

namespace Alm
{
    /// Per-frame work: drives the Loadout tab, applies reduced fuel to aircraft that have left the deck and splits the F-14
    /// Phoenix pallets of new aircraft.
    internal class Runner : UnityEngine.MonoBehaviour
    {
        static readonly List<(ObjectBase ob, int pct, float t)> Fuel = new List<(ObjectBase, int, float)>();
        float _nextTick;

        internal static void QueueFuel(ObjectBase ob, int pct) { Fuel.Add((ob, pct, UnityEngine.Time.unscaledTime)); }

        void Update()
        {
            try
            {
                if (UnityEngine.Time.unscaledTime >= _nextTick)
                {
                    _nextTick = UnityEngine.Time.unscaledTime + 0.2f;
                    LoadoutTab.Tick();
                }
            }
            catch (Exception ex) { Entry.Error("Loadout tab", ex); LoadoutTab.Reset(); _nextTick = UnityEngine.Time.unscaledTime + 5f; }
            try
            {
                for (int i = Fuel.Count - 1; i >= 0; i--)
                {
                    var (ob, pct, t0) = Fuel[i];
                    if (ob == null || ob._obp == null || UnityEngine.Time.unscaledTime - t0 > 3600f) { Fuel.RemoveAt(i); continue; }
                    bool airborne = ob is Aircraft a ? a._isInFlight : ob is Helicopter h ? h._isInFlight : UnityEngine.Time.unscaledTime - t0 > 5f;
                    if (!airborne || ob._obp._maxFuel <= 0f) continue;
                    float cut = ob._obp._maxFuel * (1f - UnityEngine.Mathf.Clamp01(pct / 100f));
                    GameCompat.SetFuel(ob, UnityEngine.Mathf.Max(0f, ob._obp._currentFuelMass - cut));   // build 261116 too (GameCompat)
                    Fuel.RemoveAt(i);
                }
            }
            catch (Exception ex) { Entry.Error("Fuel", ex); Fuel.Clear(); }
            try { PalletSplit.Tick(); }
            catch (Exception ex) { Entry.Error("Pallet split", ex); }
            try { HullCutDraw.Tick(); }
            catch (Exception ex) { Entry.Error("Drawn tank", ex); }
        }
    }
}
