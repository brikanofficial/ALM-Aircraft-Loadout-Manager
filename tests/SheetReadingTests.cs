using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.RegularExpressions;
using Alm.Core;
using Xunit;
using Xunit.Abstractions;

namespace Alm.Tests
{
    /// Reading the sheets. The JSON reader cuts a string without an escape out of the text in one piece and gives the same tree,
    /// key order, values and error messages as the reference reader (ReferenceJson, below) for every sheet (ALM2_STATIONS), every
    /// overlay and a set of edge cases. Sheet.Parse is lean: equal strings of a sheet are one object, lists have the slots they
    /// need, nothing of the parsed JSON tree is reachable from the sheet. The shipped sheets are minified (no whitespace between
    /// tokens) and each parses to exactly the data its pretty-printed sheet gives: the canonical dump of the whole object graph
    /// (GraphDump) is the same text (ALM2_STATIONS = the shipped sheets, ALM_PRETTY = the pretty-printed sheets). Sheet-wide
    /// tests return without their variables.
    public class SheetReadingTests
    {
        readonly ITestOutputHelper _o;
        public SheetReadingTests(ITestOutputHelper o) { _o = o; }

        static string Dir => TestEnv.Get(TestEnv.Stations);
        static string Pretty => TestEnv.Get(TestEnv.Pretty);
        static bool HaveSheets => Dir.Length > 0 && Directory.Exists(Dir);
        static string Here([CallerFilePath] string f = "") => Path.GetDirectoryName(f) ?? ".";

        // ------------------------------------------------------------------ the JSON reader

        /// null when the two trees are the same (types, key order, values bit for bit), else where they differ
        static string TreeDiff(object a, object b, string path = "$")
        {
            if (a == null || b == null) return a == null && b == null ? null : path + ": null vs value";
            if (a.GetType() != b.GetType()) return path + ": " + a.GetType().Name + " vs " + b.GetType().Name;
            switch (a)
            {
                case string s: return s == (string)b ? null : path + ": \"" + s + "\" vs \"" + b + "\"";
                case double d: return BitConverter.DoubleToInt64Bits(d) == BitConverter.DoubleToInt64Bits((double)b) ? null : path + ": " + d.ToString("R") + " vs " + ((double)b).ToString("R");
                case bool f: return f == (bool)b ? null : path + ": " + f + " vs " + b;
                case Dictionary<string, object> da:
                    var db = (Dictionary<string, object>)b;
                    if (!ReferenceEquals(da.Comparer, db.Comparer) && !da.Comparer.Equals(db.Comparer)) return path + ": another key comparer";
                    if (!da.Keys.SequenceEqual(db.Keys, StringComparer.Ordinal)) return path + ": keys " + string.Join(",", da.Keys) + " vs " + string.Join(",", db.Keys);
                    foreach (var kv in da) { var x = TreeDiff(kv.Value, db[kv.Key], path + "." + kv.Key); if (x != null) return x; }
                    return null;
                case List<object> la:
                    var lb = (List<object>)b;
                    if (la.Count != lb.Count) return path + ": " + la.Count + " vs " + lb.Count + " items";
                    for (int i = 0; i < la.Count; i++) { var x = TreeDiff(la[i], lb[i], path + "[" + i + "]"); if (x != null) return x; }
                    return null;
            }
            return path + ": a " + a.GetType().Name + " in the tree";
        }

        /// the tree, or "FormatException: <message>" as the caller of Json.Parse sees it
        static object Outcome(Func<object> parse)
        {
            try { return parse(); }
            catch (Exception ex) { return new List<object> { "threw", ex.GetType().FullName, ex.Message }; }
        }

        static void SameAsReference(string text, string what)
        {
            object got = Outcome(() => Json.Parse(text)), reference = Outcome(() => ReferenceJson.Parse(text));
            string d = TreeDiff(reference, got);
            Assert.True(d == null, what + ": " + d);
            // with a pool: the same tree again, and equal string values are one object
            var p1 = new Dictionary<string, string>(StringComparer.Ordinal); var p2 = new Dictionary<string, string>(StringComparer.Ordinal);
            d = TreeDiff(Outcome(() => ReferenceJson.Parse(text, p1)), Outcome(() => Json.Parse(text, p2)));
            Assert.True(d == null, what + " (pooled): " + d);
            Assert.Equal(p1.Keys.ToArray(), p2.Keys.ToArray());
        }

        [Fact]
        public void The_JSON_reader_gives_the_same_tree_and_errors_as_the_reference_reader()
        {
            string bs = "\\", q = "\"";
            var cases = new List<string>
            {
                "{}", "[]", q + q, q + "plain" + q, "{\"a\":\"b\"}", "{\"a\":\"\",\"b\":[\"\",\"x\",\"\"]}", " \t\r\n{ \"a\" : [ 1 , 2.5 , -3e2 , true , false , null ] } \n",
                "\uFEFF{\"bom\":1}", "{\"a\":{\"b\":{\"c\":[[[\"deep\"]]]}}}", "{\"k\":1,\"k\":2,\"K\":3}", "{\"ü\":\"Sprängbomb m/71\",\"★\":\"é–あ\"}",
                // escapes: at the start, in the middle, at the end, several, every kind, an unknown one, a quote and a backslash
                q + bs + "n" + q, q + "a" + bs + "tb" + q, q + "ab" + bs + "r" + q, q + bs + "b" + bs + "f" + bs + "/" + bs + bs + bs + q + q,
                q + "x" + bs + "u0041y" + bs + "u00e9" + bs + "u2605" + q, q + bs + "q" + bs + "'" + bs + "x41" + q, q + "tab\there" + q, q + "a" + bs + bs + q,
                "{\"path\":\"C:" + bs + bs + "Sea Power" + bs + bs + "x.ini\",\"say\":\"he said " + bs + "\"no" + bs + "\"\"}",
                "{\"e" + bs + "u0073caped key\":1,\"plain key\":2}",
                // errors: where and what, as the reference reader says
                "", "   ", "{", "[", "{\"a\"", "{\"a\":", "{\"a\":1", "{\"a\":1,", "{\"a\" 1}", "{a:1}", "[1 2]", "[1,]", "{\"a\":1}x", "tru", "nul", "-", "1.2.3", "+", "'a'",
                q + "open", q + "open" + bs, q + "open" + bs + "n", q + bs + "u12" + q, q + bs + "u12", q + bs + "uZZZZ" + q, q + "a" + bs + "u00", "{\"a\":\"b", "{\"a" + bs,
                new string('[', 70) + new string(']', 70), new string('[', 64) + "1" + new string(']', 64), "[" + q + "a" + q + "," + q + "a" + q + "," + q + "b" + bs + "n" + q + "," + q + "b" + bs + "n" + q + "]",
            };
            foreach (var c in cases) SameAsReference(c, "case <" + c.Replace("\n", "\\n") + ">");
            Assert.Throws<FormatException>(() => Json.Parse(null));
            Assert.Throws<FormatException>(() => ReferenceJson.Parse(null));
            // every prefix of a text with every kind of token: the same tree or the same error wherever it is cut
            string all = "{\"s\":\"a" + bs + "\"b" + bs + "u0041" + bs + "n\",\"n\":[-1.5e3,0,12],\"t\":true,\"f\":false,\"z\":null,\"o\":{\"é\":\"ü\"},\"e\":\"\"}";
            for (int n = 0; n <= all.Length; n++) SameAsReference(all.Substring(0, n), "prefix " + n);
            // the fixtures and the repository's overlay
            SameAsReference(Fx.Fighter(), "fighter"); SameAsReference(Fx.Patrol(), "patrol");
            string ov = Path.Combine(Here(), "..", "..", "overlays");
            if (Directory.Exists(ov)) foreach (var f in Directory.GetFiles(ov, "*.json")) SameAsReference(File.ReadAllText(f), Path.GetFileName(f));
        }

        [Fact]
        public void The_JSON_reader_gives_the_same_tree_as_the_reference_reader_for_every_sheet()
        {
            if (!HaveSheets) { _o.WriteLine("sheets not checked: ALM2_STATIONS not set"); return; }
            int n = 0; long chars = 0;
            foreach (var dir in new[] { Dir, Pretty }.Where(d => d.Length > 0 && Directory.Exists(d)).Distinct())
                foreach (var f in Directory.GetFiles(dir, "*.json"))
                {
                    string text = File.ReadAllText(f);
                    string d = TreeDiff(ReferenceJson.Parse(text), Json.Parse(text));
                    Assert.True(d == null, f + ": " + d);
                    n++; chars += text.Length;
                }
            _o.WriteLine(n + " sheet files (" + chars / 1048576 + " M characters): the reader gives the tree of the reference reader");
            Assert.True(n >= 459, n + " sheets");
        }

        // ------------------------------------------------------------------ a lean sheet

        static (int Strings, int Distinct, int Tree, long Items, long Slots) Lean(Sheet sh)
        {
            var seen = new HashSet<string>(StringComparer.Ordinal);
            int strings = 0, tree = 0; long items = 0, slots = 0;
            foreach (var o in GraphDump.Reachable(sh))
            {
                if (o is string s) { strings++; seen.Add(s); continue; }
                if (o is Dictionary<string, object> || o is List<object>) tree++;
                var t = o.GetType();
                if (t.IsGenericType && t.GetGenericTypeDefinition() == typeof(List<>)) { items += ((ICollection)o).Count; slots += (int)t.GetProperty("Capacity").GetValue(o); }
            }
            return (strings, seen.Count, tree, items, slots);
        }

        [Fact]
        public void A_parsed_sheet_shares_equal_strings_and_keeps_nothing_of_the_JSON_tree()
        {
            var sh = Sheet.Parse(Fx.Fighter());
            Assert.True(sh.Usable);
            // two stations carry the same store: one string object for both (values of different keys too)
            var stores = sh.Stations.SelectMany(st => st.Options).SelectMany(o => o.Variants).Select(v => v.Store).Where(s => s.Length > 0).ToList();
            foreach (var g in stores.GroupBy(s => s, StringComparer.Ordinal).Where(g => g.Count() > 1))
                Assert.All(g, s => Assert.Same(g.First(), s));
            Assert.Contains(stores.GroupBy(s => s, StringComparer.Ordinal), g => g.Count() > 1);
            var sides = sh.Stations.Select(st => st.Side).ToList();
            foreach (var g in sides.GroupBy(s => s, StringComparer.Ordinal)) Assert.All(g, s => Assert.Same(g.First(), s));
            // a pool lives for one parse: another parse of the same text shares nothing with this one but gives the same data
            var again = Sheet.Parse(Fx.Fighter());
            Assert.NotSame(sh.Stations[0].Id, again.Stations[0].Id);
            Assert.Equal(GraphDump.Dump(sh), GraphDump.Dump(again));
            foreach (var x in new[] { sh, Sheet.Parse(Fx.Patrol()), Sheet.Parse("{\"format\":2,"), Sheet.Parse("[]"), Sheet.Parse("{\"format\":3}") })
            {
                var m = Lean(x);
                Assert.Equal(0, m.Tree);                                        // no Dictionary<string, object> / List<object> of the reader
            }
        }

        [Fact]
        public void Every_sheet_is_held_lean()
        {
            if (!HaveSheets) { _o.WriteLine("sheets not checked: ALM2_STATIONS not set"); return; }
            int n = 0; long strings = 0, distinct = 0, items = 0, slots = 0;
            foreach (var f in Directory.GetFiles(Dir, "*.json"))
            {
                var m = Lean(Sheet.Parse(File.ReadAllText(f)));
                Assert.True(m.Tree == 0, f + ": " + m.Tree + " objects of the JSON tree are still reachable");
                // strings made after the reader (a trimmed or lower-cased value, a short name) may repeat a pooled one: a handful per sheet
                Assert.True(m.Strings <= m.Distinct + 12 + m.Distinct / 50, f + ": " + m.Strings + " string objects for " + m.Distinct + " distinct texts");
                n++; strings += m.Strings; distinct += m.Distinct; items += m.Items; slots += m.Slots;
            }
            _o.WriteLine(n + " sheets: " + strings + " string objects for " + distinct + " distinct texts (per sheet); lists hold " + items + " items in " + slots + " slots (" + (slots - items) + " unused)");
            Assert.True(n >= 459, n + " sheets");
            Assert.True(slots - items <= items / 10, (slots - items) + " unused list slots for " + items + " items");   // unused slots stay under a tenth of the items
        }

        // ------------------------------------------------------------------ minified = pretty-printed, as data

        [Fact]
        public void The_dump_tells_values_order_and_sharing_apart()
        {
            var a = Sheet.Parse(Fx.Fighter()); var b = Sheet.Parse(Fx.Fighter());
            string da = GraphDump.Dump(a);
            Assert.Equal(da, GraphDump.Dump(b));
            Assert.Contains("Stations = ", da); Assert.Contains("MassKg = ", da);
            b.Stations[2].Options[1].Variants[0].MassKg += 0.001;
            Assert.NotEqual(da, GraphDump.Dump(b));
            var c = Sheet.Parse(Fx.Fighter()); c.Presets[1].Picks["W1S5"] = "empty";
            Assert.NotEqual(da, GraphDump.Dump(c));
            var d = Sheet.Parse(Fx.Fighter()); d.Stations.Reverse();
            Assert.NotEqual(da, GraphDump.Dump(d));
            // the same object twice is not two equal objects
            var one = new List<double[]> { new double[] { 1, 2, 3 } };
            var twice = new List<List<double[]>> { one, one }; var copies = new List<List<double[]>> { one, new List<double[]> { new double[] { 1, 2, 3 } } };
            Assert.NotEqual(GraphDump.Dump(twice), GraphDump.Dump(copies));
            // strings are compared by value, whichever object carries them
            Assert.Equal(GraphDump.Dump(new[] { "ab", "ab" }), GraphDump.Dump(new[] { "ab", new string(new[] { 'a', 'b' }) }));
            // -0.0 is not 0.0, a list is not an array, a dictionary keeps its order and its comparer
            Assert.NotEqual(GraphDump.Dump(new[] { 0.0 }), GraphDump.Dump(new[] { -0.0 }));
            Assert.NotEqual(GraphDump.Dump(new List<int> { 1 }), GraphDump.Dump(new[] { 1 }));
            Assert.NotEqual(GraphDump.Dump(new Dictionary<string, int> { ["a"] = 1, ["b"] = 2 }), GraphDump.Dump(new Dictionary<string, int> { ["b"] = 2, ["a"] = 1 }));
            Assert.NotEqual(GraphDump.Dump(new Dictionary<string, int>(StringComparer.Ordinal) { ["a"] = 1 }), GraphDump.Dump(new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase) { ["a"] = 1 }));
        }

        [Fact]
        public void Every_minified_sheet_parses_to_the_data_of_its_pretty_sheet()
        {
            if (!HaveSheets || Pretty.Length == 0 || !Directory.Exists(Pretty)) { _o.WriteLine("not checked: " + TestEnv.Stations + " (the shipped sheets) and " + TestEnv.Pretty + " (the pretty sheets) are not both set"); return; }
            var shipped = Directory.GetFiles(Dir, "*.json").Select(Path.GetFileName).OrderBy(x => x, StringComparer.Ordinal).ToList();
            var before = Directory.GetFiles(Pretty, "*.json").Select(Path.GetFileName).OrderBy(x => x, StringComparer.Ordinal).ToList();
            Assert.Equal(before, shipped);
            int n = 0, usable = 0, minified = 0; long was = 0, now = 0, dumped = 0;
            foreach (var name in shipped)
            {
                byte[] nb = File.ReadAllBytes(Path.Combine(Dir, name)), ob = File.ReadAllBytes(Path.Combine(Pretty, name));
                string text = File.ReadAllText(Path.Combine(Dir, name)), old = File.ReadAllText(Path.Combine(Pretty, name));
                var a = Sheet.Parse(old); var b = Sheet.Parse(text);
                string da = GraphDump.Dump(a), db = GraphDump.Dump(b);
                Assert.True(da == db, name + ": the minified sheet parses to other data than its pretty sheet (first difference at character " + FirstDiff(da, db) + ")");
                Assert.Null(KeelTests.DeepDiff(a, b));                                   // a second, independent comparison
                Assert.Equal(a.StationsHash, b.StationsHash); Assert.True(b.StationsHash.Length > 0, name + ": no stations_hash");
                if (!nb.SequenceEqual(ob))
                {
                    minified++;
                    Assert.True(nb.Length < ob.Length, name + " is not smaller than its pretty sheet");
                    Assert.DoesNotContain((byte)'\n', nb); Assert.DoesNotContain((byte)'\r', nb);
                    Assert.False(nb.Length >= 3 && nb[0] == 0xEF && nb[1] == 0xBB && nb[2] == 0xBF, name + " starts with a byte order mark");
                }
                n++; if (b.Usable) usable++; was += ob.Length; now += nb.Length; dumped += da.Length;
            }
            _o.WriteLine(n + " sheets (" + usable + " usable): " + minified + " minified, " + was + " -> " + now + " bytes; each parses to the same data as its pretty sheet (canonical dumps equal, " + dumped / 1048576 + " M characters compared)");
            Assert.True(n >= 459, n + " sheets"); Assert.Equal(n, usable);
            Assert.Equal(n, minified);
        }

        static int FirstDiff(string a, string b) { int i = 0; while (i < a.Length && i < b.Length && a[i] == b[i]) i++; return i; }
    }

    /// The reference JSON reader (Parse / Ws / Value / Str), which builds every string character by character; SheetReadingTests
    /// compares src/Core/Json.cs with it. The result - the tree, its key order, every value and every error message - must be the
    /// same for every input. The byte order mark is written as an escape here.
    internal static class ReferenceJson
    {
        public static object Parse(string text, Dictionary<string, string> pool = null)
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
            var sb = new StringBuilder();
            i++;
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
    }
}
