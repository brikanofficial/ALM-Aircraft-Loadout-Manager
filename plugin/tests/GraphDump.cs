using System.Collections;
using System.Globalization;
using System.Reflection;
using System.Text;

/// A canonical text dump of an object graph, by reflection over every instance field (public and private, inherited too).
/// Two graphs with the same dump hold the same data in the same order with the same sharing: an object met a second time is written
/// as a reference to its first place (@n), so "two lists of the same stations" and "two lists of equal copies" give different dumps.
/// Strings are written by value (which string object carries a text is not data). Dictionaries and sets are written in enumeration
/// order with their comparer. No type of the dumped library is named here, so a harness can use this file on any build.
internal static class GraphDump
{
    /// For comparing two BUILDS of the library: fields left out of the dump ("Type.Field": a field only one build has) and fields
    /// whose empty collection is written as null (one build keeps "none" as null). Both empty by default: the tests dump everything.
    public static readonly HashSet<string> Skip = new HashSet<string>(StringComparer.Ordinal), EmptyIsNull = new HashSet<string>(StringComparer.Ordinal);

    public static string Dump(object root)
    {
        var sb = new StringBuilder();
        Write(sb, root, new Dictionary<object, int>(ReferenceEqualityComparer.Instance), 0);
        return sb.ToString();
    }

    /// Every distinct object reachable from root (strings too, each instance once), in dump order.
    public static List<object> Reachable(object root)
    {
        var seen = new HashSet<object>(ReferenceEqualityComparer.Instance);
        var order = new List<object>();
        var todo = new Stack<object>();
        if (root != null) todo.Push(root);
        while (todo.Count > 0)
        {
            object v = todo.Pop();
            if (v == null || !seen.Add(v)) continue;
            order.Add(v);
            var t = v.GetType();
            if (v is string || t.IsPrimitive || t.IsEnum || v is decimal || v is DateTime) continue;
            if (v is IDictionary d) { foreach (DictionaryEntry e in d) { PushValue(todo, e.Key); PushValue(todo, e.Value); } continue; }
            if (v is IEnumerable en && (t.IsArray || t.Namespace == "System.Collections.Generic")) { foreach (var x in en) PushValue(todo, x); continue; }
            foreach (var f in Fields(t)) PushValue(todo, f.GetValue(v));
        }
        return order;
    }

    static void PushValue(Stack<object> todo, object x)
    {
        if (x == null) return;
        var t = x.GetType();
        if (t.IsPrimitive || t.IsEnum) return;
        if (t.IsValueType) { foreach (var f in Fields(t)) PushValue(todo, f.GetValue(x)); return; }   // a struct: its fields, no identity
        todo.Push(x);
    }

    static readonly Dictionary<Type, FieldInfo[]> FieldCache = new Dictionary<Type, FieldInfo[]>();

    static FieldInfo[] Fields(Type t)
    {
        lock (FieldCache)
        {
            if (FieldCache.TryGetValue(t, out var hit)) return hit;
            var all = new List<FieldInfo>();
            for (var b = t; b != null && b != typeof(object); b = b.BaseType)
                all.AddRange(b.GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly));
            var r = all.OrderBy(f => f.Name, StringComparer.Ordinal).ToArray();
            FieldCache[t] = r;
            return r;
        }
    }

    static void Write(StringBuilder sb, object v, Dictionary<object, int> ids, int ind)
    {
        if (v == null) { sb.Append("null"); return; }
        var t = v.GetType();
        switch (v)
        {
            case string s: Quote(sb, s); return;
            case bool b: sb.Append(b ? "true" : "false"); return;
            case double d: sb.Append(d.ToString("R", CultureInfo.InvariantCulture)).Append('d'); return;
            case float f: sb.Append(f.ToString("R", CultureInfo.InvariantCulture)).Append('f'); return;
            case char c: Quote(sb, c.ToString()); return;
            case DateTime dt: sb.Append("DateTime(").Append(dt.Ticks.ToString(CultureInfo.InvariantCulture)).Append(',').Append(dt.Kind).Append(')'); return;
        }
        if (t.IsEnum) { sb.Append(t.Name).Append('.').Append(v); return; }
        if (t.IsPrimitive || v is decimal) { sb.Append(Convert.ToString(v, CultureInfo.InvariantCulture)); return; }
        if (v is Delegate) throw new NotSupportedException("a delegate in the graph: " + t);
        if (t.IsValueType)
        {
            // a struct (value tuples): its fields in name order, no identity
            sb.Append(t.IsGenericType && t.FullName.StartsWith("System.ValueTuple", StringComparison.Ordinal) ? "(" : t.Name + "(");
            bool first = true;
            foreach (var f in Fields(t)) { if (!first) sb.Append(", "); first = false; Write(sb, f.GetValue(v), ids, ind); }
            sb.Append(')');
            return;
        }
        if (ids.TryGetValue(v, out int id)) { sb.Append('@').Append(id); return; }
        id = ids.Count + 1; ids[v] = id;
        if (v is IDictionary dict)
        {
            sb.Append('#').Append(id).Append(" dict<").Append(ComparerName(v)).Append(">{");
            foreach (DictionaryEntry e in dict)
            {
                Line(sb, ind + 1); Write(sb, e.Key, ids, ind + 1); sb.Append(": "); Write(sb, e.Value, ids, ind + 1);
            }
            if (dict.Count > 0) Line(sb, ind);
            sb.Append('}');
            return;
        }
        if (t.IsArray || (v is IEnumerable && t.Namespace == "System.Collections.Generic"))
        {
            string kind = t.IsArray ? "array" : t.Name.StartsWith("List", StringComparison.Ordinal) ? "list" : t.Name.StartsWith("HashSet", StringComparison.Ordinal) ? "set<" + ComparerName(v) + ">" : t.Name;
            sb.Append('#').Append(id).Append(' ').Append(kind).Append('[');
            int n = 0;
            bool leaves = true;
            foreach (var x in (IEnumerable)v) if (x != null && !(x is string) && !x.GetType().IsPrimitive) { leaves = false; break; }
            foreach (var x in (IEnumerable)v)
            {
                if (leaves) { if (n > 0) sb.Append(", "); } else Line(sb, ind + 1);
                Write(sb, x, ids, ind + 1); n++;
            }
            if (!leaves && n > 0) Line(sb, ind);
            sb.Append(']');
            return;
        }
        if (t.Namespace != null && (t.Namespace == "System" || t.Namespace.StartsWith("System.", StringComparison.Ordinal)))
            throw new NotSupportedException("a type the dump does not know: " + t);
        sb.Append('#').Append(id).Append(' ').Append(t.Name).Append('{');
        foreach (var f in Fields(t))
        {
            object fv = f.GetValue(v);
            if (Skip.Count > 0 && Skip.Contains(t.Name + "." + f.Name)) continue;
            if (EmptyIsNull.Count > 0 && fv is ICollection c && c.Count == 0 && EmptyIsNull.Contains(t.Name + "." + f.Name)) fv = null;
            Line(sb, ind + 1); sb.Append(f.Name).Append(" = "); Write(sb, fv, ids, ind + 1);
        }
        Line(sb, ind);
        sb.Append('}');
    }

    static void Line(StringBuilder sb, int ind) { sb.Append('\n').Append(' ', ind); }

    static string ComparerName(object collection)
    {
        object c = collection.GetType().GetProperty("Comparer")?.GetValue(collection);
        if (c == null) return "?";
        if (ReferenceEquals(c, StringComparer.Ordinal) || c.Equals(StringComparer.Ordinal)) return "ordinal";
        if (ReferenceEquals(c, StringComparer.OrdinalIgnoreCase) || c.Equals(StringComparer.OrdinalIgnoreCase)) return "ordinal-ignore-case";
        if (c.Equals(EqualityComparer<string>.Default)) return "default";
        string n = c.GetType().Name;
        int tick = n.IndexOf('`');
        return tick < 0 ? n : n.Substring(0, tick);
    }

    static void Quote(StringBuilder sb, string s)
    {
        sb.Append('"');
        foreach (char c in s)
        {
            if (c == '"' || c == '\\') sb.Append('\\').Append(c);
            else if (c < ' ' || c > '~') sb.Append("\\u").Append(((int)c).ToString("x4", CultureInfo.InvariantCulture));
            else sb.Append(c);
        }
        sb.Append('"');
    }
}
