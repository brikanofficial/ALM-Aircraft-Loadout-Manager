#nullable disable
using System;

namespace Alm.Core
{
    /// Changes one switch in the text of ALM's config.ini and leaves every other character alone.
    public static class IniText
    {
        /// The text with "key=true" / "key=false": the first line that sets the key (any case, spaces allowed) is replaced; none = a line is added
        /// at the end. A line of that key in a comment (; or #) is not one. The file's own line ends are kept.
        public static string Set(string text, string key, bool value)
        {
            text = text ?? "";
            string line = key + (value ? "=true" : "=false");
            for (int at = 0; at < text.Length;)
            {
                int end = text.IndexOf('\n', at), next = end < 0 ? text.Length : end + 1;
                if (end < 0) end = text.Length;
                if (end > at && text[end - 1] == '\r') end--;
                string l = text.Substring(at, end - at).Trim();
                int eq = l.IndexOf('=');
                if (eq > 0 && l[0] != ';' && l[0] != '#' && string.Equals(l.Substring(0, eq).Trim(), key, StringComparison.OrdinalIgnoreCase))
                    return text.Substring(0, at) + line + text.Substring(end);
                at = next;
            }
            string nl = text.Contains("\r\n") ? "\r\n" : "\n";
            return text + (text.Length == 0 || text.EndsWith("\n") ? "" : nl) + line + nl;
        }
    }
}
