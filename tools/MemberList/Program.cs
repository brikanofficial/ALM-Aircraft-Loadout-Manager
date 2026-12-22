// MemberList: prints every method, field, property, event and nested type of the named types in a DLL, one line each, sorted:
//   <type> | <kind> | <name> | <signature> <access> [static] [attributes]
// The signature is decoded loosely: the types by name (the blob's metadata tokens differ between builds) and, for methods, the
// parameter count. Compiler-generated numbers (lambda <X>b__12_3, DisplayClass12_0, local functions g__F|12_0, <>O fields, ...) are replaced by N, so that moving code
// between files of a partial class does not show as a change.
// Usage: dotnet MemberList.dll <dll> <TypeName> [<TypeName> ...]     (TypeName without namespace; nested types are listed as members)
using System;
using System.Collections.Generic;
using System.Collections.Immutable;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Reflection.Metadata;
using System.Reflection.Metadata.Ecma335;
using System.Reflection.PortableExecutable;
using System.Text.RegularExpressions;

static class Program
{
    static int Main(string[] args)
    {
        if (args.Length < 2) { Console.Error.WriteLine("usage: MemberList <dll> <TypeName> [...]"); return 2; }
        using var fs = File.OpenRead(args[0]);
        using var pe = new PEReader(fs);
        var md = pe.GetMetadataReader();
        var lines = new List<string>();
        foreach (var name in args.Skip(1))
        {
            bool found = false;
            foreach (var th in md.TypeDefinitions)
            {
                var td = md.GetTypeDefinition(th);
                if (md.GetString(td.Name) != name || !td.GetDeclaringType().IsNil) continue;
                found = true;
                Walk(md, td, name, lines);
            }
            if (!found) { Console.Error.WriteLine("type not found: " + name); return 1; }
        }
        lines.Sort(StringComparer.Ordinal);
        foreach (var l in lines) Console.WriteLine(l);
        return 0;
    }

    static string Norm(string n) => Regex.Replace(n, @"(?<=b__|DisplayClass|d__|<>c__|<>9__|<>f__)\d+|(?<=g__[^|]*\|)\d+|(?<=^<)\d+(?=>__)", "N");

    sealed class Types : ISignatureTypeProvider<string, object>
    {
        readonly MetadataReader _md;
        public Types(MetadataReader md) { _md = md; }
        public string GetPrimitiveType(PrimitiveTypeCode t) => t.ToString();
        public string GetTypeFromDefinition(MetadataReader r, TypeDefinitionHandle h, byte k) { var t = r.GetTypeDefinition(h); return Norm(r.GetString(t.Name)); }
        public string GetTypeFromReference(MetadataReader r, TypeReferenceHandle h, byte k) { var t = r.GetTypeReference(h); return r.GetString(t.Namespace) + "." + r.GetString(t.Name); }
        public string GetTypeFromSpecification(MetadataReader r, object c, TypeSpecificationHandle h, byte k) { var br = r.GetBlobReader(r.GetTypeSpecification(h).Signature); return new SignatureDecoder<string, object>(this, r, c).DecodeType(ref br); }
        public string GetSZArrayType(string e) => e + "[]";
        public string GetArrayType(string e, ArrayShape s) => e + "[" + new string(',', s.Rank - 1) + "]";
        public string GetByReferenceType(string e) => e + "&";
        public string GetPointerType(string e) => e + "*";
        public string GetPinnedType(string e) => e + " pinned";
        public string GetGenericInstantiation(string g, ImmutableArray<string> a) => g + "<" + string.Join(",", a) + ">";
        public string GetGenericMethodParameter(object c, int i) => "!!" + i;
        public string GetGenericTypeParameter(object c, int i) => "!" + i;
        public string GetModifiedType(string m, string u, bool r) => u + " mod(" + m + ")";
        public string GetFunctionPointerType(MethodSignature<string> s) => "fnptr";
    }

    static string Sig(MetadataReader md, BlobHandle h, bool method)
    {
        var d = new SignatureDecoder<string, object>(new Types(md), md, null);
        var r = md.GetBlobReader(h);
        if (method) { var s = d.DecodeMethodSignature(ref r); return s.ReturnType + "(" + string.Join(",", s.ParameterTypes) + ")"; }
        return d.DecodeFieldSignature(ref r);
    }

    static void Walk(MetadataReader md, TypeDefinition td, string path, List<string> lines)
    {
        foreach (var mh in td.GetMethods())
        {
            var m = md.GetMethodDefinition(mh);
            var a = m.Attributes;
            lines.Add($"{path} | method | {Norm(md.GetString(m.Name))} | {Sig(md, m.Signature, true)} params={m.GetParameters().Count(p => md.GetParameter(p).SequenceNumber > 0)} {Access((int)a & 7)}{((a & MethodAttributes.Static) != 0 ? " static" : "")}{((a & MethodAttributes.Virtual) != 0 ? " virtual" : "")}{Attrs(md, m.GetCustomAttributes())}");
        }
        foreach (var fh in td.GetFields())
        {
            var f = md.GetFieldDefinition(fh);
            lines.Add($"{path} | field | {Norm(md.GetString(f.Name))} | {Sig(md, f.Signature, false)} {Access((int)f.Attributes & 7)}{((f.Attributes & FieldAttributes.Static) != 0 ? " static" : "")}{Attrs(md, f.GetCustomAttributes())}");
        }
        foreach (var ph in td.GetProperties())
        {
            var p = md.GetPropertyDefinition(ph);
            lines.Add($"{path} | property | {md.GetString(p.Name)} | {Sig(md, p.Signature, true)}{Attrs(md, p.GetCustomAttributes())}");
        }
        foreach (var eh in td.GetEvents())
        {
            var e = md.GetEventDefinition(eh);
            lines.Add($"{path} | event | {md.GetString(e.Name)} |{Attrs(md, e.GetCustomAttributes())}");
        }
        foreach (var nh in td.GetNestedTypes())
        {
            var nt = md.GetTypeDefinition(nh);
            var n = Norm(md.GetString(nt.Name));
            lines.Add($"{path} | nested | {n} | {Access((int)nt.Attributes & 7)}");
            Walk(md, nt, path + "/" + n, lines);
        }
    }

    static string Access(int a) => a switch { 1 => "private", 2 => "famandassem", 3 => "assembly", 4 => "family", 5 => "famorassem", 6 => "public", _ => "compilercontrolled" };

    static string Attrs(MetadataReader md, CustomAttributeHandleCollection c)
    {
        var names = new List<string>();
        foreach (var h in c)
        {
            var ca = md.GetCustomAttribute(h);
            string n = "?";
            if (ca.Constructor.Kind == HandleKind.MemberReference)
            {
                var mr = md.GetMemberReference((MemberReferenceHandle)ca.Constructor);
                if (mr.Parent.Kind == HandleKind.TypeReference) n = md.GetString(md.GetTypeReference((TypeReferenceHandle)mr.Parent).Name);
            }
            else if (ca.Constructor.Kind == HandleKind.MethodDefinition)
            {
                var d = md.GetMethodDefinition((MethodDefinitionHandle)ca.Constructor).GetDeclaringType();
                n = md.GetString(md.GetTypeDefinition(d).Name);
            }
            names.Add(n);
        }
        names.Sort(StringComparer.Ordinal);
        return names.Count == 0 ? "" : " [" + string.Join(",", names) + "]";
    }
}
