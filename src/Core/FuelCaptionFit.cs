#nullable disable
using System;

namespace Alm.Core
{
    /// The caption of the fuel bar in the footer of the Loadout tab, "<fuel> / <max> kg fuel" (Editor.FuelCaption). On a VTOL
    /// type the bar shares its row with the VTOL launch box and can be too narrow for it: the caption then drops the word, and the
    /// unit too if that is still too wide, instead of being clipped; the full caption is back as soon as it fits.
    public static class FuelCaptionFit
    {
        const string Unit = " kg", Word = " fuel";

        /// form 0 = the caption itself, 1 = without the word ("4500 / 9000 kg"), 2 = without the unit too ("4500 / 9000").
        /// A caption of another shape ("fuel capacity not known") has no shorter form.
        public static string Form(string full, int form)
        {
            if (string.IsNullOrEmpty(full)) return "";
            if (form <= 0 || !full.EndsWith(Unit + Word, StringComparison.Ordinal)) return full;
            return full.Substring(0, full.Length - (form == 1 ? Word.Length : Word.Length + Unit.Length));
        }

        /// The form to show in `room` px, from the measured widths of the three forms: the longest that fits, the shortest when none does.
        public static int Pick(double room, double full, double withoutWord, double withoutUnit) =>
            full <= room ? 0 : withoutWord <= room ? 1 : 2;
    }
}
