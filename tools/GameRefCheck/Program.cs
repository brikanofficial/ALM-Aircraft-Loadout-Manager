// GameRefCheck (Brikan 2026-12-12: one ALM for game builds 261116 and 261204). Mono fails a whole method that names a game member
// the running game lacks, so ALM keeps every such use in guarded code (Alm.GameBeta, the drop-tank code), entered only behind a
// GameCompat flag, and patches whose target a build lacks carry a Prepare. This lists what a plugin DLL names that a game build lacks.
//   GameRefCheck <plugin.dll> <gameRefsDir> [--allow <TypePrefix>]... [--search <dir>]...
//     exit 1 when a missing member is named outside the --allow types, or a patch whose target is missing has no Prepare;
//     also lists the calls from other code into the --allow types (each must sit behind its GameCompat flag).
//   GameRefCheck find <assembly> <text>...   every method whose IL names a member whose full name contains one of the texts
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Mono.Cecil;
using Mono.Cecil.Cil;

static class Program
{
    static readonly SortedDictionary<string, SortedSet<string>> Missing = new SortedDictionary<string, SortedSet<string>>();
    static readonly SortedSet<string> BadPatches = new SortedSet<string>(), GuardedPatches = new SortedSet<string>(), Entries = new SortedSet<string>();
    static readonly List<string> Allow = new List<string>();

    static bool Allowed(string where) => Allow.Any(where.StartsWith);
    static bool IsGame(TypeReference t) => t != null && t.Scope != null && t.Scope.Name.StartsWith("Seapower-Scripts");

    static void Add(string what, string where)
    {
        if (!Missing.TryGetValue(what, out var s)) Missing[what] = s = new SortedSet<string>();
        s.Add(where);
    }

    static void CheckType(TypeReference t, string where)
    {
        if (t == null || t is GenericParameter) return;
        if (t is GenericInstanceType git) { CheckType(git.ElementType, where); foreach (var g in git.GenericArguments) CheckType(g, where); return; }
        if (t is TypeSpecification ts) { CheckType(ts.ElementType, where); return; }
        if (!IsGame(t)) return;
        TypeDefinition td = null;
        try { td = t.Resolve(); } catch { }
        if (td == null) Add("type " + t.FullName, where);
    }

    static TypeReference Owner(TypeReference t) { while (t is TypeSpecification ts) t = ts.ElementType; return t; }

    static void CheckMethod(MethodReference mr, string where)
    {
        CheckType(mr.DeclaringType, where);
        if (mr is GenericInstanceMethod gim) foreach (var g in gim.GenericArguments) CheckType(g, where);
        if (!IsGame(Owner(mr.DeclaringType))) return;
        MethodDefinition md = null;
        try { md = mr.Resolve(); } catch { }
        if (md == null) Add("method " + mr.FullName, where);
    }

    static void CheckField(FieldReference fr, string where)
    {
        CheckType(fr.DeclaringType, where);
        if (!IsGame(Owner(fr.DeclaringType))) return;
        FieldDefinition fd = null;
        try { fd = fr.Resolve(); } catch { }
        if (fd == null) Add("field " + fr.FullName, where);
    }

    static int Find(string[] args)
    {
        var res = new DefaultAssemblyResolver();
        res.AddSearchDirectory(Path.GetDirectoryName(Path.GetFullPath(args[1])));
        var mod = ModuleDefinition.ReadModule(args[1], new ReaderParameters { AssemblyResolver = res });
        var texts = args.Skip(2).ToArray();
        foreach (var t in mod.GetTypes())
            foreach (var m in t.Methods)
            {
                if (!m.HasBody) continue;
                var hits = new SortedSet<string>();
                foreach (var ins in m.Body.Instructions)
                {
                    string name = (ins.Operand as MemberReference)?.FullName;
                    if (name != null) foreach (var x in texts) if (name.Contains(x)) hits.Add(x);
                }
                if (hits.Count > 0) Console.WriteLine(t.FullName + "::" + m.Name + "  [" + string.Join(", ", hits) + "]");
            }
        return 0;
    }

    static int Main(string[] args)
    {
        if (args.Length > 0 && args[0] == "find") return Find(args);
        string dll = args[0], refs = args[1];
        var search = new List<string> { refs, Path.GetDirectoryName(Path.GetFullPath(dll)) };
        for (int i = 2; i < args.Length; i++)
        {
            if (args[i] == "--allow") Allow.Add(args[++i]);
            else if (args[i] == "--search") search.Add(args[++i]);
        }
        var res = new DefaultAssemblyResolver();
        foreach (var d in search) res.AddSearchDirectory(d);
        var mod = ModuleDefinition.ReadModule(dll, new ReaderParameters { AssemblyResolver = res });
        var game = res.Resolve(AssemblyNameReference.Parse("Seapower-Scripts"));
        Console.WriteLine("plugin: " + mod.Assembly.Name.Name + " " + mod.Assembly.Name.Version + "; game: " + game.MainModule.FileName);
        foreach (var t in mod.GetTypes())
        {
            string tn = t.FullName;
            CheckType(t.BaseType, tn + " (base type)");
            foreach (var i in t.Interfaces) CheckType(i.InterfaceType, tn + " (interface)");
            foreach (var f in t.Fields) CheckType(f.FieldType, tn + "." + f.Name + " (field type)");
            bool prepared = t.Methods.Any(x => x.Name == "Prepare" || x.CustomAttributes.Any(c => c.AttributeType.Name == "HarmonyPrepare"));
            foreach (var ca in t.CustomAttributes.Concat(t.Methods.SelectMany(x => x.CustomAttributes)))
            {
                if (ca.AttributeType.Name != "HarmonyPatch" || ca.ConstructorArguments.Count < 2) continue;
                if (!(ca.ConstructorArguments[0].Value is TypeReference pt) || !(ca.ConstructorArguments[1].Value is string name) || !IsGame(pt)) continue;
                TypeDefinition td = null;
                try { td = pt.Resolve(); } catch { }
                if (td != null && (td.Methods.Any(x => x.Name == name) || td.Properties.Any(x => x.Name == name))) continue;
                (prepared ? GuardedPatches : BadPatches).Add(pt.FullName + "::" + name + " <- " + tn);
            }
            foreach (var m in t.Methods)
            {
                string where = tn + "::" + m.Name;
                CheckType(m.ReturnType, where + " (return type)");
                foreach (var p in m.Parameters) CheckType(p.ParameterType, where + " (parameter)");
                if (!m.HasBody) continue;
                foreach (var v in m.Body.Variables) CheckType(v.VariableType, where + " (local)");
                foreach (var ins in m.Body.Instructions)
                    switch (ins.Operand)
                    {
                        case MethodReference mr:
                            CheckMethod(mr, where);
                            var callee = Owner(mr.DeclaringType)?.FullName ?? "";
                            if (Allow.Count > 0 && !Allowed(where) && Allowed(callee) && callee != tn) Entries.Add(where + " -> " + callee + "::" + mr.Name);
                            break;
                        case FieldReference fr: CheckField(fr, where); break;
                        case TypeReference tr: CheckType(tr, where); break;
                    }
            }
        }
        int bad = BadPatches.Count;
        foreach (var kv in Missing)
        {
            var outside = kv.Value.Where(w => !Allowed(w)).ToList();
            bad += outside.Count;
            Console.WriteLine((outside.Count > 0 ? "MISSING " : "guarded ") + kv.Key);
            foreach (var w in kv.Value) Console.WriteLine("    " + (Allowed(w) ? "(guarded) " : "") + w);
        }
        foreach (var p in BadPatches) Console.WriteLine("MISSING patch target, no Prepare: " + p);
        foreach (var p in GuardedPatches) Console.WriteLine("guarded patch target (Prepare): " + p);
        if (Entries.Count > 0) Console.WriteLine("calls into guarded code (each behind its GameCompat flag):");
        foreach (var e in Entries) Console.WriteLine("    " + e);
        Console.WriteLine(Missing.Count + " missing game member(s), " + (BadPatches.Count + GuardedPatches.Count) + " missing patch target(s); "
                          + bad + " unguarded use(s)");
        return bad > 0 ? 1 : 0;
    }
}
