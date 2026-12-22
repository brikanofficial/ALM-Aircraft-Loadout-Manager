#nullable disable
using System.Globalization;
using System.Text;

namespace Alm.Core
{
    /// Small JSON reader/writer for the sheet subset (objects, arrays, strings, numbers, booleans; null is tolerated).
    /// Objects become Dictionary<string, object>, arrays List<object>, numbers double.
    public static class Json
    {
        public static object Parse(string text) => Parse(text, null);

        /// pool (optional): string values equal to one met before (in this or an earlier text with the same pool) are that same
        /// instance - the same values, fewer objects to keep (Sheet.Parse gives every sheet a pool of its own). Keys are not pooled.
        public static object Parse(string text, Dictionary<string, string> pool)
        {
            if (text == null) throw new FormatException("no text");
            int i = 0;
            if (text.Length > 0 && text[0] == '﻿') i = 1;
            object v = Value(text, ref i, 0, pool);
            Ws(text, ref i);
            if (i != text.Length) throw new FormatException("unexpected text at " + i);
            return v;
        }

        static void Ws(string s, ref int i) { while (i < s.Length && (s[i] == ' ' || s[i] == '\n' || s[i] == '\r' || s[i] == '\t')) i++; }

        static object Value(string s, ref int i, int depth, Dictionary<string, string> pool)
        {
            if (depth > 64) throw new FormatException("nesting too deep");
            Ws(s, ref i);
            if (i >= s.Length) throw new FormatException("unexpected end");
            char c = s[i];
            if (c == '{')
            {
                var d = new Dictionary<string, object>(StringComparer.Ordinal);
                i++; Ws(s, ref i);
                if (i < s.Length && s[i] == '}') { i++; return d; }
                while (true)
                {
                    Ws(s, ref i);
                    if (i >= s.Length || s[i] != '"') throw new FormatException("key expected at " + i);
                    string k = Str(s, ref i);
                    Ws(s, ref i);
                    if (i >= s.Length || s[i] != ':') throw new FormatException("':' expected at " + i);
                    i++;
                    d[k] = Value(s, ref i, depth + 1, pool);
                    Ws(s, ref i);
                    if (i < s.Length && s[i] == ',') { i++; continue; }
                    if (i < s.Length && s[i] == '}') { i++; return d; }
                    throw new FormatException("',' or '}' expected at " + i);
                }
            }
            if (c == '[')
            {
                var l = new List<object>();
                i++; Ws(s, ref i);
                if (i < s.Length && s[i] == ']') { i++; return l; }
                while (true)
                {
                    l.Add(Value(s, ref i, depth + 1, pool));
                    Ws(s, ref i);
                    if (i < s.Length && s[i] == ',') { i++; continue; }
                    if (i < s.Length && s[i] == ']') { i++; return l; }
                    throw new FormatException("',' or ']' expected at " + i);
                }
            }
            if (c == '"')
            {
                string str = Str(s, ref i);
                if (pool == null) return str;
                if (pool.TryGetValue(str, out var same)) return same;
                pool[str] = str;
                return str;
            }
            if (string.CompareOrdinal(s, i, "true", 0, 4) == 0) { i += 4; return true; }
            if (string.CompareOrdinal(s, i, "false", 0, 5) == 0) { i += 5; return false; }
            if (string.CompareOrdinal(s, i, "null", 0, 4) == 0) { i += 4; return null; }
            int st = i;
            while (i < s.Length && (char.IsDigit(s[i]) || s[i] == '-' || s[i] == '+' || s[i] == '.' || s[i] == 'e' || s[i] == 'E')) i++;
            if (i == st || !double.TryParse(s.Substring(st, i - st), NumberStyles.Float, CultureInfo.InvariantCulture, out double n))
                throw new FormatException("value expected at " + st);
            return n;
        }

        static string Str(string s, ref int i)
        {
            // A string without an escape (nearly every one) is cut out of the text in one piece - no StringBuilder per string;
            // from the first backslash on it is read character by character
            int start = ++i;
            while (true)
            {
                if (i >= s.Length) throw new FormatException("unterminated string");
                char q = s[i];
                if (q == '"') { i++; return s.Substring(start, i - 1 - start); }
                if (q == '\\') break;
                i++;
            }
            var sb = new StringBuilder(i - start + 16);
            sb.Append(s, start, i - start);
            while (true)
            {
                if (i >= s.Length) throw new FormatException("unterminated string");
                char c = s[i++];
                if (c == '"') return sb.ToString();
                if (c != '\\') { sb.Append(c); continue; }
                if (i >= s.Length) throw new FormatException("unterminated string");
                char e = s[i++];
                switch (e)
                {
                    case 'n': sb.Append('\n'); break;
                    case 't': sb.Append('\t'); break;
                    case 'r': sb.Append('\r'); break;
                    case 'b': sb.Append('\b'); break;
                    case 'f': sb.Append('\f'); break;
                    case 'u':
                        if (i + 4 > s.Length || !int.TryParse(s.Substring(i, 4), NumberStyles.HexNumber, CultureInfo.InvariantCulture, out int cp))
                            throw new FormatException("bad \\u escape at " + i);
                        sb.Append((char)cp); i += 4; break;
                    default: sb.Append(e); break;
                }
            }
        }

        public static string Write(object v)
        {
            var sb = new StringBuilder();
            Write(sb, v, 0);
            return sb.ToString();
        }

        static void Write(StringBuilder sb, object v, int ind)
        {
            switch (v)
            {
                case null: sb.Append("null"); break;
                case string s: Quote(sb, s); break;
                case bool b: sb.Append(b ? "true" : "false"); break;
                case int n: sb.Append(n.ToString(CultureInfo.InvariantCulture)); break;
                case long n: sb.Append(n.ToString(CultureInfo.InvariantCulture)); break;
                case float n: sb.Append(n.ToString("R", CultureInfo.InvariantCulture)); break;
                case double n: sb.Append(n.ToString("R", CultureInfo.InvariantCulture)); break;
                case IDictionary<string, object> d:
                    if (d.Count == 0) { sb.Append("{}"); break; }
                    sb.Append("{\n");
                    int k = 0;
                    foreach (var kv in d)
                    {
                        sb.Append(' ', ind + 1); Quote(sb, kv.Key); sb.Append(": "); Write(sb, kv.Value, ind + 1);
                        sb.Append(++k < d.Count ? ",\n" : "\n");
                    }
                    sb.Append(' ', ind).Append('}');
                    break;
                case System.Collections.IEnumerable e:
                    sb.Append('[');
                    bool first = true;
                    foreach (var x in e) { if (!first) sb.Append(", "); first = false; Write(sb, x, ind + 1); }
                    sb.Append(']');
                    break;
                default: Quote(sb, Convert.ToString(v, CultureInfo.InvariantCulture)); break;
            }
        }

        static void Quote(StringBuilder sb, string s)
        {
            sb.Append('"');
            foreach (char c in s)
            {
                if (c == '"' || c == '\\') sb.Append('\\').Append(c);
                else if (c == '\n') sb.Append("\\n");
                else if (c == '\r') sb.Append("\\r");
                else if (c == '\t') sb.Append("\\t");
                else if (c < ' ') sb.Append("\\u").Append(((int)c).ToString("x4", CultureInfo.InvariantCulture));
                else sb.Append(c);
            }
            sb.Append('"');
        }

        // tolerant readers: a missing field or a field of the wrong type gives the default
        public static Dictionary<string, object> Obj(object o) => o as Dictionary<string, object>;
        public static List<object> Arr(object o) => o as List<object> ?? new List<object>();
        public static object Get(object o, string key) => o is Dictionary<string, object> d && d.TryGetValue(key, out var v) ? v : null;
        public static string S(object o, string key, string def = "") => Get(o, key) is string s ? s : def;
        public static double D(object o, string key, double def = 0)
        {
            var v = Get(o, key);
            if (v is double d) return d;
            if (v is string s && double.TryParse(s, NumberStyles.Float, CultureInfo.InvariantCulture, out double p)) return p;
            return def;
        }
        public static int I(object o, string key, int def = 0)
        {
            double d = D(o, key, def);
            return double.IsNaN(d) || d > int.MaxValue || d < int.MinValue ? def : (int)Math.Round(d);
        }
        public static bool B(object o, string key, bool def = false) => Get(o, key) is bool b ? b : def;
        public static List<object> A(object o, string key) => Arr(Get(o, key));
        public static List<string> SL(object o, string key)
        {
            var a = A(o, key);
            var r = new List<string>(a.Count);      // exactly the slots it needs (no growing 4, 8, 16 ...)
            foreach (var x in a) if (x is string s) r.Add(s);
            return r;
        }

        /// A list about to take the items of a JSON array gets exactly that many slots at once (List<T> grows 4, 8, 16 ...
        /// otherwise and keeps the unused ones); a list that already has room is left alone.
        public static List<object> Room<T>(List<T> list, List<object> source)
        {
            if (source.Count > list.Capacity) list.Capacity = source.Count;
            return source;
        }
        public static double[] V3(object o, string key)
        {
            var a = A(o, key);
            var r = new double[3];
            for (int i = 0; i < 3 && i < a.Count; i++) if (a[i] is double d) r[i] = d;
            return r;
        }
    }
}
