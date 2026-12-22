using System;

namespace Alm.Tests
{
    /// The environment variables the tests read, all in one place (scripts/pt.sh sets them per test mode). A test whose variable is
    /// not set writes why to its output and returns without checking.
    internal static class TestEnv
    {
        /// A stations folder: the generated sheets (*.json) the sheet-wide tests run over.
        public const string Stations = "ALM2_STATIONS";
        /// The pretty-printed sheets the shipped minified sheets are made from.
        public const string Pretty = "ALM_PRETTY";
        /// The install folder: icons, ALM's rack and pylon containers, the station overlays.
        public const string Payload = "ALM_PAYLOAD";
        /// The Hawker Hunter pack's own aircraft/sin_hunter_fga74.ini, the file the Hunter overlay applies to.
        public const string HunterIni = "ALM_HUNTER_INI";
        /// The Custom Loadout Editor's Workshop folder (only read).
        public const string Cle = "ALM_CLE";
        /// The build's bin folder with both DLLs.
        public const string Bin = "ALM_BIN";
        /// The install folder's _info.ini.
        public const string Info = "ALM_INFO";
        /// Keel's SeaPowerKeel.dll.
        public const string Keel = "ALM_KEEL";
        /// A folder for the review lists of the store-name and hiding tests.
        public const string Report = "ALM_REPORT";
        /// A file for the review list of the Default presets that are no copy of another preset.
        public const string DefaultReport = "ALM_DEFAULT_REPORT";
        /// A folder of mesh layouts read back from the game (JSON fixtures) for the mesh decoder.
        public const string RealMesh = "ALM_REALMESH";

        public static string Get(string name) => Environment.GetEnvironmentVariable(name) ?? "";
    }
}
