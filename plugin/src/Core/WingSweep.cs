#nullable disable
using System.Globalization;

namespace Alm.Core
{
    /// One step of the game's sweep schedule (FORMAT.md 17): degrees from the model's pose, the leading-edge sweep there
    /// (-1 = not measured) and the Mach number up to which the game uses the step.
    public sealed class WingSweepStep { public double Angle; public int Deg = -1; public double Mach; }

    /// An option that keeps the wings from the step `Step` on: "touch" (it sinks into the airframe) or "fixed" (it does not swivel).
    public sealed class WingSweepSolo { public string Station = "", Option = "", Kind = "", Part = ""; public int Step; }

    /// Two options of two stations that touch from the step `Step` on.
    public sealed class WingSweepPair { public string A = "", AOption = "", B = "", BOption = ""; public int Step; }

    /// The sheet's `wing_sweep` block (swing-wing aircraft whose stores can keep the wings from sweeping).
    public sealed class WingSweepData
    {
        public List<WingSweepStep> Steps = new List<WingSweepStep>();
        public List<WingSweepSolo> Solo = new List<WingSweepSolo>();
        public List<WingSweepPair> Pairs = new List<WingSweepPair>();

        /// null without the block or with fewer than two steps
        public static WingSweepData Read(object o)
        {
            if (Json.Obj(o) == null) return null;
            var w = new WingSweepData();
            foreach (var so in Json.Room(w.Steps, Json.A(o, "steps")))
                w.Steps.Add(new WingSweepStep { Angle = Json.D(so, "angle"), Deg = Json.Get(so, "deg") is double d ? (int)Math.Round(d) : -1, Mach = Json.D(so, "mach") });
            foreach (var so in Json.Room(w.Solo, Json.A(o, "solo")))
                w.Solo.Add(new WingSweepSolo { Station = Json.S(so, "station"), Option = Json.S(so, "option"), Kind = Json.S(so, "kind"), Part = Json.S(so, "part"), Step = Json.I(so, "step") });
            foreach (var po in Json.Room(w.Pairs, Json.A(o, "pairs")))
                w.Pairs.Add(new WingSweepPair { A = Json.S(po, "a"), AOption = Json.S(po, "a_option"), B = Json.S(po, "b"), BOption = Json.S(po, "b_option"), Step = Json.I(po, "step") });
            return w.Steps.Count < 2 ? null : w;
        }
    }

    /// Where a loadout holds the wings: Held false = they sweep fully.
    public sealed class WingSweepHold
    {
        public bool Held;
        /// the step the wings stop at (index into the sheet's steps), its angle from the model's pose and its leading-edge sweep
        public int Step = -1; public double Angle; public int Deg = -1;
        /// the stations whose stores hold the wings there, in sheet order
        public List<string> Stations = new List<string>();
        /// the Loadout tab line and its hover text
        public string Text = "", Tip = "";
    }

    public static class WingSweep
    {
        /// The hold of a set of picks: station id -> the sheet option whose geometry the pick uses. The lowest `step` of the
        /// rows the picks complete is the first step the wings cannot reach; they stop at the one before.
        public static WingSweepHold Hold(Sheet sheet, IDictionary<string, string> optionByStation)
        {
            var h = new WingSweepHold();
            var w = sheet?.WingSweep;
            if (w == null || optionByStation == null) return h;
            string Picked(string station) => optionByStation.TryGetValue(station, out var o) && !string.IsNullOrEmpty(o) && o != "empty" ? o : null;
            int k = int.MaxValue;
            var at = new List<(string Station, bool Fixed, bool Pair)>();
            void Consider(int step, bool isFixed, bool pair, params string[] stations)
            {
                if (step < 1 || step > k) return;
                if (step < k) { k = step; at.Clear(); }
                foreach (var s in stations) at.Add((s, isFixed, pair));
            }
            foreach (var s in w.Solo)
                if (Picked(s.Station) == s.Option) Consider(s.Step, s.Kind == "fixed", false, s.Station);
            foreach (var p in w.Pairs)
                if (Picked(p.A) == p.AOption && Picked(p.B) == p.BOption) Consider(p.Step, false, true, p.A, p.B);
            if (k >= w.Steps.Count) return h;
            int step = k - 1;
            var hold = w.Steps[step];
            h.Held = true; h.Step = step; h.Angle = hold.Angle; h.Deg = hold.Deg;
            var order = sheet.Stations.Select((st, i) => (st.Id, i)).ToDictionary(x => x.Id, x => x.i, StringComparer.Ordinal);
            h.Stations = at.Select(a => a.Station).Distinct().OrderBy(id => order.TryGetValue(id, out int i) ? i : int.MaxValue).ToList();
            var names = h.Stations.Select(id => sheet.Find(id)?.Name ?? id).ToList();
            string head = step == 0
                ? (h.Deg >= 0 ? "Wings held forward (" + h.Deg + "°)" : "Wings held forward")
                : (h.Deg >= 0 ? "Wing sweep held at " + h.Deg + "°" : "Wing sweep held at the " + Ordinal(step + 1) + " of " + w.Steps.Count + " settings");
            string why;
            if (at.All(a => a.Fixed))
                why = names.Count == 1 ? "the " + names[0] + " store does not swivel with the wing" : JoinAnd(names) + " stores do not swivel with the wing";
            else if (names.Count == 1)
                why = "the " + names[0] + " store touches the airframe beyond it";
            else
                why = JoinAnd(names) + " stores touch beyond it";
            string mach = Mach(hold.Mach);
            h.Text = head + " above Mach " + mach + ": " + why + ".";
            string at2 = h.Deg >= 0 ? h.Deg + "°" : "the " + Ordinal(step + 1) + " setting";
            h.Tip = "The game sweeps the wings back as the speed builds: " + Schedule(w) + ". With these stores they stay at " + at2 +
                    ": above Mach " + mach + " the aircraft flies with less sweep than it should, so it has more drag, a lower top speed and " +
                    "burns more fuel there. The stations marked in amber hold the wings; change their stores to let the wings sweep fully.";
            return h;
        }

        /// Station id -> the sheet option whose geometry a station's pick uses (a stock option, or the one a count entry hangs
        /// like), for the stations that carry something.
        public static Dictionary<string, string> Options(Sheet sheet, Func<Station, Resolved> resolve)
        {
            var d = new Dictionary<string, string>(StringComparer.Ordinal);
            if (sheet?.WingSweep == null || resolve == null) return d;
            foreach (var st in sheet.Stations)
            {
                var r = resolve(st);
                if (r == null || r.IsEmpty || r.Why != null) continue;
                string id = r.Stock?.Id ?? r.Entry?.Option ?? "";
                if (id.Length > 0) d[st.Id] = id;
            }
            return d;
        }

        /// The stock loadout an aircraft is created with: the game loads `<loadout>_<nation>` where the aircraft file has it, else
        /// `<loadout>` (WeaponSystemHardpoint.GetLoadoutSuffix); the sheet keys those presets "name@nation" and "name".
        public static StockPreset StockPreset(Sheet sheet, string loadout, string nation)
        {
            if (sheet == null || string.IsNullOrEmpty(loadout)) return null;
            return (!string.IsNullOrEmpty(nation) ? sheet.FindPreset(loadout + "@" + nation) : null) ?? sheet.FindPreset(loadout);
        }

        /// Lowers every angle of the game's sweep arrays above `max` to it -> how many it lowered.
        public static int Cap(float[] angles, double max)
        {
            if (angles == null) return 0;
            int n = 0;
            float m = (float)max;
            for (int i = 0; i < angles.Length; i++)
                if (angles[i] > m + 1e-4f) { angles[i] = m; n++; }
            return n;
        }

        /// "16° up to Mach 0.5, 41° up to Mach 0.9, 71° above"
        static string Schedule(WingSweepData w)
        {
            var parts = new List<string>();
            for (int i = 0; i < w.Steps.Count; i++)
            {
                var s = w.Steps[i];
                string a = s.Deg >= 0 ? s.Deg + "°" : "setting " + (i + 1);
                parts.Add(i < w.Steps.Count - 1 ? a + " up to Mach " + Mach(s.Mach) : a + " above");
            }
            return string.Join(", ", parts);
        }

        static string Mach(double m) => m.ToString("0.##", CultureInfo.InvariantCulture);

        static string Ordinal(int n)
        {
            int t = n % 100, u = n % 10;
            return n + (t >= 11 && t <= 13 ? "th" : u == 1 ? "st" : u == 2 ? "nd" : u == 3 ? "rd" : "th");
        }

        static string JoinAnd(List<string> l) =>
            l.Count == 0 ? "" : l.Count == 1 ? l[0] : string.Join(", ", l.Take(l.Count - 1)) + " and " + l[l.Count - 1];
    }
}
