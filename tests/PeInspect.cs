using System;
using System.Collections.Generic;
using System.Collections.Immutable;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using System.Reflection.Metadata;
using System.Reflection.Metadata.Ecma335;
using System.Reflection.PortableExecutable;

namespace Alm.Tests
{
    /// Reads a built DLL without loading it (System.Reflection.Metadata) - references, assembly metadata, type and method
    /// shapes, string constants, and the string pushed right before each `newobj` of a given constructor.
    internal sealed class PeInspect : IDisposable
    {
        readonly PEReader _pe;
        public readonly MetadataReader R;
        public PeInspect(string dll) { _pe = new PEReader(File.OpenRead(dll)); R = _pe.GetMetadataReader(); }
        public void Dispose() => _pe.Dispose();

        public List<string> References() => R.AssemblyReferences.Select(h => R.GetString(R.GetAssemblyReference(h).Name)).ToList();

        string TypeName(EntityHandle h)
        {
            switch (h.Kind)
            {
                case HandleKind.TypeReference: { var t = R.GetTypeReference((TypeReferenceHandle)h); return Join(R.GetString(t.Namespace), R.GetString(t.Name)); }
                case HandleKind.TypeDefinition: { var t = R.GetTypeDefinition((TypeDefinitionHandle)h); return Join(R.GetString(t.Namespace), R.GetString(t.Name)); }
                default: return "?";
            }
        }
        static string Join(string ns, string n) => ns.Length > 0 ? ns + "." + n : n;

        /// the declaring type of an attribute's constructor
        public string AttributeType(CustomAttribute a)
        {
            if (a.Constructor.Kind == HandleKind.MemberReference) return TypeName(R.GetMemberReference((MemberReferenceHandle)a.Constructor).Parent);
            if (a.Constructor.Kind == HandleKind.MethodDefinition) return TypeName(R.GetMethodDefinition((MethodDefinitionHandle)a.Constructor).GetDeclaringType());
            return "?";
        }

        /// the leading string arguments of an attribute (as far as they are strings)
        public static List<string> LeadingStrings(MetadataReader r, CustomAttribute a, int n)
        {
            var b = r.GetBlobReader(a.Value);
            var list = new List<string>();
            if (b.ReadUInt16() != 1) return list;
            for (int i = 0; i < n; i++) { try { list.Add(b.ReadSerializedString()); } catch { break; } }
            return list;
        }

        /// AssemblyMetadata(key, value) pairs of the assembly
        public List<(string Key, string Value)> AssemblyMetadata() =>
            R.GetAssemblyDefinition().GetCustomAttributes().Select(R.GetCustomAttribute)
             .Where(a => AttributeType(a) == "System.Reflection.AssemblyMetadataAttribute")
             .Select(a => LeadingStrings(R, a, 2)).Where(l => l.Count == 2).Select(l => (l[0], l[1])).ToList();

        public IEnumerable<TypeDefinition> Types() => R.TypeDefinitions.Select(R.GetTypeDefinition);
        public string Name(TypeDefinition t) => Join(R.GetString(t.Namespace), R.GetString(t.Name));
        public TypeDefinition? Type(string full) { foreach (var t in Types()) if (Name(t) == full) return t; return null; }

        /// "static|instance ReturnType Name(ParamType, ...)" of each method of a type
        public List<string> Methods(TypeDefinition t)
        {
            var list = new List<string>();
            foreach (var h in t.GetMethods())
            {
                var m = R.GetMethodDefinition(h);
                var sig = m.DecodeSignature(new Names(this), null);
                bool st = (m.Attributes & MethodAttributes.Static) != 0, pub = (m.Attributes & MethodAttributes.MemberAccessMask) == MethodAttributes.Public;
                list.Add((pub ? "public " : "") + (st ? "static " : "instance ") + sig.ReturnType + " " + R.GetString(m.Name) + (sig.GenericParameterCount > 0 ? "`" + sig.GenericParameterCount : "") + "(" + string.Join(", ", sig.ParameterTypes) + ")");
            }
            return list;
        }

        public List<string> Fields(TypeDefinition t) =>
            t.GetFields().Select(R.GetFieldDefinition).Select(f => ((f.Attributes & FieldAttributes.Static) != 0 ? "static " : "") + f.DecodeSignature(new Names(this), null) + " " + R.GetString(f.Name)).ToList();

        /// a string constant (const string field) of a type
        public string Constant(TypeDefinition t, string field)
        {
            foreach (var h in t.GetFields())
            {
                var f = R.GetFieldDefinition(h);
                if (R.GetString(f.Name) != field) continue;
                var c = f.GetDefaultValue();
                if (c.IsNil) return null;
                var k = R.GetConstant(c);
                var b = R.GetBlobReader(k.Value);
                return b.ReadUTF16(b.Length);
            }
            return null;
        }

        public bool IsPublic(TypeDefinition t) => (t.Attributes & TypeAttributes.VisibilityMask) == TypeAttributes.Public;

        static readonly Dictionary<short, OpCode> Ops = typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static)
            .Select(f => (OpCode)f.GetValue(null)!).GroupBy(o => o.Value).ToDictionary(g => g.Key, g => g.First());

        /// Every `newobj` of a constructor of typeName (in every method body): the method, and the string literal pushed right before it (or
        /// null when the instruction before it is not an ldstr).
        public List<(string Method, string LastString)> NewObj(string typeName)
        {
            var hits = new List<(string, string)>();
            foreach (var th in R.TypeDefinitions)
            {
                var t = R.GetTypeDefinition(th);
                foreach (var mh in t.GetMethods())
                {
                    var m = R.GetMethodDefinition(mh);
                    if (m.RelativeVirtualAddress == 0) continue;
                    var il = _pe.GetMethodBody(m.RelativeVirtualAddress).GetILBytes();
                    if (il == null) continue;
                    string prevStr = null; bool prevWasLdstr = false;
                    for (int i = 0; i < il.Length;)
                    {
                        short v = il[i] == 0xFE && i + 1 < il.Length ? (short)(0xFE00 | il[i + 1]) : il[i];
                        int size = il[i] == 0xFE ? 2 : 1;
                        if (!Ops.TryGetValue(v, out var op)) throw new InvalidDataException("unknown IL opcode " + v.ToString("x") + " in " + R.GetString(m.Name));
                        int at = i + size;
                        int operand = OperandSize(op, il, at);
                        if (op.Value == OpCodes.Newobj.Value)
                        {
                            var tok = MetadataTokens.EntityHandle(BitConverter.ToInt32(il, at));
                            string owner = tok.Kind == HandleKind.MemberReference ? TypeName(R.GetMemberReference((MemberReferenceHandle)tok).Parent)
                                : tok.Kind == HandleKind.MethodDefinition ? TypeName(R.GetMethodDefinition((MethodDefinitionHandle)tok).GetDeclaringType()) : "?";
                            if (owner == typeName) hits.Add((Name(t) + "." + R.GetString(m.Name), prevWasLdstr ? prevStr : null));
                        }
                        prevWasLdstr = op.Value == OpCodes.Ldstr.Value;
                        prevStr = prevWasLdstr ? R.GetUserString(MetadataTokens.UserStringHandle(BitConverter.ToInt32(il, at) & 0xFFFFFF)) : null;
                        i = at + operand;
                    }
                }
            }
            return hits;
        }

        /// names of the members referenced from other assemblies ("Type::Member")
        public List<string> MemberRefs() => R.MemberReferences.Select(R.GetMemberReference).Select(m => TypeName(m.Parent) + "::" + R.GetString(m.Name)).ToList();

        static int OperandSize(OpCode op, byte[] il, int at)
        {
            switch (op.OperandType)
            {
                case OperandType.InlineNone: return 0;
                case OperandType.ShortInlineBrTarget: case OperandType.ShortInlineI: case OperandType.ShortInlineVar: return 1;
                case OperandType.InlineVar: return 2;
                case OperandType.InlineI8: case OperandType.InlineR: return 8;
                case OperandType.InlineSwitch: return 4 + 4 * BitConverter.ToInt32(il, at);
                default: return 4;
            }
        }

        sealed class Names : ISignatureTypeProvider<string, object>
        {
            readonly PeInspect _p;
            public Names(PeInspect p) { _p = p; }
            public string GetPrimitiveType(PrimitiveTypeCode c) => c switch
            {
                PrimitiveTypeCode.Void => "System.Void", PrimitiveTypeCode.String => "System.String", PrimitiveTypeCode.Boolean => "System.Boolean",
                PrimitiveTypeCode.Int32 => "System.Int32", PrimitiveTypeCode.Int64 => "System.Int64", PrimitiveTypeCode.Object => "System.Object",
                PrimitiveTypeCode.Single => "System.Single", PrimitiveTypeCode.Double => "System.Double", _ => "System." + c,
            };
            public string GetTypeFromDefinition(MetadataReader r, TypeDefinitionHandle h, byte k) => _p.TypeName(h);
            public string GetTypeFromReference(MetadataReader r, TypeReferenceHandle h, byte k) => _p.TypeName(h);
            public string GetSZArrayType(string e) => e + "[]";
            public string GetGenericInstantiation(string g, ImmutableArray<string> a) => g + "<" + string.Join(",", a) + ">";
            public string GetGenericMethodParameter(object c, int i) => "!!" + i;
            public string GetGenericTypeParameter(object c, int i) => "!" + i;
            public string GetByReferenceType(string e) => e + "&";
            public string GetPointerType(string e) => e + "*";
            public string GetArrayType(string e, ArrayShape s) => e + "[" + new string(',', s.Rank - 1) + "]";
            public string GetPinnedType(string e) => e;
            public string GetModifiedType(string m, string u, bool req) => u;
            public string GetFunctionPointerType(MethodSignature<string> s) => "fnptr";
            public string GetTypeFromSpecification(MetadataReader r, object c, TypeSpecificationHandle h, byte k) => "spec";
        }
    }
}
