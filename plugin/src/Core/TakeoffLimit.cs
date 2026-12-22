#nullable disable
namespace Alm.Core
{
    /// How the host deck launches the aircraft for the loadout being edited. Unknown = the deck could not be
    /// asked (no deck, or the game's call failed): the short takeoff limit applies.
    public enum LaunchMode { Unknown, Rolling, Vertical }

    /// The takeoff weight limit in force (FORMAT revision 6, section 1a): the vertical takeoff limit when the sheet has
    /// one and the deck launches the aircraft vertically, otherwise the short / rolling (or conventional) limit.
    public sealed class TakeoffLimit
    {
        public double Kg;                  // 0 = no limit
        public string Confidence = "";     // high / medium / low / "" of the limit in force
        public bool IsVertical;            // the vertical takeoff limit is in force
        public bool VtolType;              // the airframe has two limits (unit_type VTOL or a vertical figure)
        public LaunchMode Mode;
        /// The "VTOL launch" box is checked (vertical launch chosen for the loadout, not decided by the deck)
        public bool ByBox;

        /// "Vertical takeoff limit", "Short takeoff limit" or (not a VTOL type) "Max takeoff"
        public string Label => IsVertical ? "Vertical takeoff limit" : VtolType ? "Short takeoff limit" : "Max takeoff";
        /// "Vertical takeoff limit 9,415 kg"; "" when there is no limit
        public string Text => Kg > 0 ? Label + " " + Rules.Kg(Kg) : "";
        /// high / medium block, low only warns unless blockOnLowConfidence
        public bool Blocks(bool blockOnLowConfidence) => blockOnLowConfidence || Confidence == "high" || Confidence == "medium";

        /// The game's own answer for the deck: vertical only when LaunchesVertical is true and LaunchesRolling false.
        public static LaunchMode FromDeck(bool launchesVertical, bool launchesRolling) =>
            launchesVertical && !launchesRolling ? LaunchMode.Vertical : LaunchMode.Rolling;

        /// With the "VTOL launch" box checked the aircraft launches vertically whatever the deck's default: the vertical takeoff
        /// limit (or, without a vertical figure, the short takeoff limit); unchecked, the deck's launch mode.
        public static TakeoffLimit For(Sheet sheet, LaunchMode mode, bool vtolChecked)
        {
            var l = For(sheet, vtolChecked ? LaunchMode.Vertical : mode);
            l.ByBox = vtolChecked;
            return l;
        }

        public static TakeoffLimit For(Sheet sheet, LaunchMode mode)
        {
            var l = new TakeoffLimit { Mode = mode, VtolType = sheet != null && sheet.IsVtolType };
            if (sheet == null) return l;
            if (sheet.VerticalTakeoffKg > 0 && mode == LaunchMode.Vertical)
            {
                l.IsVertical = true; l.Kg = sheet.VerticalTakeoffKg; l.Confidence = sheet.VtoConfidence;
            }
            else { l.Kg = sheet.MaxTakeoffKg; l.Confidence = sheet.MtowConfidence; }
            return l;
        }
    }
}
