#nullable disable
using Alm.Core;
using SeaPower;

namespace Alm
{
    /// In-memory rack containers (FORMAT 3c entries with `mount` container that stock text cannot place: TER x2, Rockeye on a
    /// TER, ...), made to exist in the game's own ini cache.
    ///
    /// How the game reads an ammunition ini (261130): `Utils.openIniFile("/ammunition", "/<name>.ini")` -> `IniHandler.open`:
    /// "ammunition/<name>.ini" is resolved through `IniHandler._pathMapping`, the resolved path becomes the cache key (its path
    /// relative to StreamingAssets) and when `IniHandler._cache` holds that key the disk is never touched. Every container reader
    /// goes through that call (hardpoint loader / LoadWeaponContainer, the loadout ammunition count GetAmmoLoadInfo, StoreDrag,
    /// buddy refueling).
    ///
    /// Registration = the game's public in-memory constructor `new IniHandler(cacheKey)` filled with `AddSection` (a copy of
    /// the base container with only the chosen attachments and the version as round - or the original the version stands in for, when
    /// the running game lacks the version: Plan.UseInstalled) plus one `_pathMapping` entry for the plugin-owned name
    /// (`alm3_<container>_a<attachments>_<round>`). No patch, no file. `IniHandler.invalidateCache()` drops it
    /// like every cached ini, so `Prepare` runs right before every use (Builder.Inject, also in the createAircraft prefix) and
    /// checks with the game's own openIniFile. If it cannot be made (or InMemoryRacks=false) the station loads the single store
    /// instead (log line): a missing container would stop the game loading the rest of that weapon system.
    internal static class MemoryContainers
    {
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        public static bool Ensure(ContainerSpec c)
        {
            try
            {
                if (Reachable(c)) return true;
                Register(c);
                if (Reachable(c))
                {
                    if (Told.Add("ok|" + c.Name)) Entry.Info("In-memory rack " + c.Name + " registered (" + c.Base + ", attachments " + string.Join(",", c.Attachments) + ", round " + c.Round + ").");
                    return true;
                }
                if (Told.Add("fail|" + c.Name)) Entry.Warn("In-memory rack " + c.Name + " is not readable after registration.");
            }
            catch (Exception ex) { if (Told.Add("err|" + c.Name)) Entry.Error("In-memory rack " + c.Name, ex); }
            return false;
        }

        /// The game's own read, exactly as the hardpoint loader does it (no error line when it is missing).
        static bool Reachable(ContainerSpec c)
        {
            var ih = Utils.openIniFile("/ammunition", "/" + c.Name + ".ini", false);
            return ih != null && string.Equals(ih.readValue("General", "Type", "", false).Trim(), "Container", StringComparison.OrdinalIgnoreCase)
                && string.Equals(ih.readValue("Ammunition", "Ammunition", "", false).Trim(), c.Round, StringComparison.OrdinalIgnoreCase);
        }

        static void Register(ContainerSpec c)
        {
            var src = Utils.openIniFile("/ammunition", "/" + c.Base + ".ini", false);
            if (src == null) throw new InvalidOperationException("base container " + c.Base + ".ini not found");
            if (Utils.openIniFile("/ammunition", "/" + c.Round + ".ini", false) == null) throw new InvalidOperationException("round " + c.Round + ".ini not found");
            if (c.Attachments.Count == 0) throw new InvalidOperationException("no attachments");
            string root = Globals._streamingAssetsPath.FullName;
            string fake = (root + "/original/ammunition/" + c.Name + ".ini").Replace("\\", "/");   // never read: the cache answers first
            string key = Path.GetRelativePath(root, fake);                                          // the key IniHandler.open computes
            var ih = new IniHandler(key);
            foreach (var section in src.getNamesOfAllSections())
            {
                var values = src.GetSectionKeyValues(section);
                if (values == null) continue;
                var copy = new Dictionary<string, string>(values);
                if (section == "Ammunition")
                {
                    foreach (var k in copy.Keys.Where(k => k.StartsWith("AttachmentPosition", StringComparison.OrdinalIgnoreCase) || k.StartsWith("AttachmentRotation", StringComparison.OrdinalIgnoreCase)).ToList()) copy.Remove(k);
                    if (copy.TryGetValue(RoundMeshes.AttachmentsKey, out var upper)) copy[RoundMeshes.AttachmentsKey] = RoundMeshes.Renumber(upper, c.Attachments);   // FORMAT.md 3r
                    copy["Ammunition"] = c.Round;
                    copy["NumberOfAttachments"] = c.Attachments.Count.ToString(System.Globalization.CultureInfo.InvariantCulture);
                    for (int i = 0; i < c.Attachments.Count; i++)
                    {
                        int a = c.Attachments[i];
                        // the base file's own attachment, unless the sheet places the stores itself (ContainerSpec.Placed)
                        string pos = c.PositionText(i, src.readValue("Ammunition", "AttachmentPosition" + a, "", false));
                        string rot = c.RotationText(i, src.readValue("Ammunition", "AttachmentRotation" + a, "", false));
                        copy["AttachmentPosition" + (i + 1)] = pos; copy["AttachmentRotation" + (i + 1)] = rot;
                    }
                }
                ih.AddSection(section, copy);
            }
            IniHandler._pathMapping["ammunition/" + c.Name + ".ini"] = fake;
        }

        /// Before the plan's sections go into the aircraft ini: every in-memory rack must be readable, otherwise that
        /// station loads the single store (and the loadout counts one round there).
        public static void Prepare(Plan plan, string aircraft)
        {
            foreach (var c in plan.Containers)
            {
                bool ok = Config.InMemoryRacks && Ensure(c);
                if (ok) continue;
                foreach (var sec in plan.Sections.Values)
                    foreach (var k in sec.Keys.ToList())
                    {
                        if (!k.StartsWith("Station", StringComparison.Ordinal)) continue;
                        string v = sec[k]; int bar = v.IndexOf('|');
                        if ((bar < 0 ? v : v.Substring(0, bar)) == c.Name) sec[k] = c.Fallback;
                    }
                if (Told.Add("fb|" + c.Name + "|" + aircraft))
                    Entry.Warn("In-memory rack " + c.Name + " on " + aircraft + ": " + (Config.InMemoryRacks ? "registration failed" : "InMemoryRacks=false") + " - the station loads " + c.Fallback + " instead.");
            }
        }
    }
}
