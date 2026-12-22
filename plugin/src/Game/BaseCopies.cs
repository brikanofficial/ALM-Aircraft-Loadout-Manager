#nullable disable
using Alm.Core;
using SeaPower;

namespace Alm
{
    /// Base-game copies (Brikan 2026-12-12): a base-game store whose file a mod overrides with a broken copy - the French Helicopter
    /// Package's fr_sneb rockets turn at 30 deg/s and its fr_l3 has no mass. ALM cannot ask the game for "the base game's fr_sneb":
    /// one name resolves to one file (IniHandler._pathMapping), and a mod's file always wins over the base game's. So for every store
    /// [BaseCopy] in ui/store_names_alm.ini lists, while a mod's file wins, ALM puts the base game's own file into the game's ini cache
    /// under a plugin-owned name and writes that name instead:
    ///   - `alm3_base_<store>`: the base game's StreamingAssets/original/ammunition/<store>.ini, read by the game's own parser
    ///     (IniHandler.get with the full path skips the mod lookup), copied section by section into `new IniHandler(key)` with one
    ///     `_pathMapping` entry - the same registration as MemoryContainers (no patch, no file; dropped with the cache, so Prepare
    ///     runs before every use and registers again when needed);
    ///   - on a station that carries the store: the station value names the copy (the "|group" tail kept);
    ///   - as the round of an in-memory rack (MemoryContainers) and of a plugin copy of every container (pod) whose round it is
    ///     (`alm3_<pod>_b_<store>`, all of the pod's attachments, made by MemoryContainers).
    /// When the base game's own file wins anyway (no mod overrides it), nothing changes. A store used through a DateBased_ table is
    /// not changed (the game resolves the key). config.ini BaseCopies=false turns it off.
    internal static class BaseCopies
    {
        public const string Prefix = "alm3_base_";
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        static string Root => Globals._streamingAssetsPath.FullName.Replace("\\", "/");

        static string BasePath(string store) => Root + "/original/ammunition/" + store + ".ini";

        static bool SamePath(string a, string b)
        {
            if (string.IsNullOrEmpty(a) || string.IsNullOrEmpty(b)) return false;
            try { return string.Equals(Path.GetFullPath(a.Replace("\\", "/")), Path.GetFullPath(b.Replace("\\", "/")), StringComparison.OrdinalIgnoreCase); }
            catch { return string.Equals(a.Replace("\\", "/"), b.Replace("\\", "/"), StringComparison.OrdinalIgnoreCase); }
        }

        static IniHandler Open(string store) => Utils.openIniFile("/ammunition", "/" + store + ".ini", false);

        /// The name ALM writes for `store`: its base-game copy when [BaseCopy] lists the store, a mod's file wins over the base game's
        /// and the copy is readable; null = write the store itself.
        public static string Alias(string store)
        {
            if (!Config.BaseCopies || string.IsNullOrWhiteSpace(store) || !StoreNames.Active.WantsBaseCopy(store)) return null;
            store = store.Trim();
            try
            {
                string basePath = BasePath(store);
                if (!File.Exists(basePath))
                {
                    if (Told.Add("nobase|" + store)) Entry.Warn("[BaseCopy] " + store + ": the base game has no ammunition/" + store + ".ini - ALM loads the store as the game resolves it.");
                    return null;
                }
                var won = Open(store);
                if (won != null && SamePath(won.getFilePath(), basePath)) return null;   // the base game's own file loads anyway
                string alias = Prefix + store;
                if (Open(alias) != null) return alias;
                Register(store, alias, basePath);
                if (Open(alias) != null)
                {
                    if (Told.Add("ok|" + store)) Entry.Info("[BaseCopy] " + store + ": a mod's file wins over the base game's (" + (won?.getFilePath() ?? "?") + "); ALM loads the base game's own file as " + alias + ".");
                    return alias;
                }
                if (Told.Add("fail|" + store)) Entry.Warn("[BaseCopy] " + store + ": " + alias + " is not readable after registration - ALM loads the store as the game resolves it.");
            }
            catch (Exception ex) { if (Told.Add("err|" + store)) Entry.Error("[BaseCopy] " + store, ex); }
            return null;
        }

        static void Register(string store, string alias, string basePath)
        {
            var src = IniHandler.get(basePath);                    // the game's parser; a full path is read as it is (no mod lookup)
            var sections = src?.getNamesOfAllSections();
            if (sections == null || sections.Count == 0) throw new InvalidOperationException("the base game's " + store + ".ini read empty");
            string fake = Root + "/original/ammunition/" + alias + ".ini";                       // never read: the cache answers first
            string key = Path.GetRelativePath(Globals._streamingAssetsPath.FullName, fake);      // the key IniHandler.open computes
            var ih = new IniHandler(key);
            foreach (var section in sections)
            {
                var values = src.GetSectionKeyValues(section);
                if (values != null) ih.AddSection(section, new Dictionary<string, string>(values));
            }
            IniHandler._pathMapping["ammunition/" + alias + ".ini"] = fake;
        }

        /// A container (pod) whose round ALM loads from a base-game copy: a plugin copy of it with that round, or null.
        static string PodWithBaseRound(string store)
        {
            if (store.StartsWith("alm3_", StringComparison.OrdinalIgnoreCase)) return null;      // ALM's own racks get their round below
            var ih = Open(store);
            if (ih == null || !string.Equals(ih.readValue("General", "Type", "", false).Trim(), "Container", StringComparison.OrdinalIgnoreCase)) return null;
            string round = ih.readValue("Ammunition", "Ammunition", "", false).Trim();
            string alias = round.Length == 0 ? null : Alias(round);
            if (alias == null) return null;
            int n = ih.readValue("Ammunition", "NumberOfAttachments", 0);
            if (n <= 0) return null;
            var spec = new ContainerSpec { Name = "alm3_" + store + "_b_" + round, Base = store, Round = alias, Fallback = store };
            for (int i = 1; i <= n; i++) spec.Attachments.Add(i);
            return MemoryContainers.Ensure(spec) ? spec.Name : null;
        }

        /// Before the plan's sections go into the aircraft ini (Builder.Inject, before MemoryContainers.Prepare): stations, in-memory
        /// racks and pods that carry a [BaseCopy] store load the base game's own file.
        public static void Prepare(Plan plan, string aircraft)
        {
            if (!Config.BaseCopies || StoreNames.Active.BaseCopyCount == 0) return;
            try
            {
                foreach (var c in plan.Containers)
                {
                    string a = Alias(c.Round);
                    if (a != null) c.Round = a;
                    string f = c.Fallback.Length > 0 ? Alias(c.Fallback.Split('|')[0]) : null;   // the single store a failed rack falls back to
                    if (f != null) c.Fallback = f + (c.Fallback.Contains("|") ? c.Fallback.Substring(c.Fallback.IndexOf('|')) : "");
                }
                int n = plan.RenameStationStores(s => Alias(s) ?? PodWithBaseRound(s));
                if (n > 0 && Told.Add("plan|" + aircraft + "|" + plan.Name)) Entry.Info("[BaseCopy] " + aircraft + " " + plan.Name + ": " + n + " station(s) load base-game copies.");
            }
            catch (Exception ex) { if (Told.Add("perr|" + aircraft)) Entry.Error("[BaseCopy] " + aircraft, ex); }
        }
    }
}
