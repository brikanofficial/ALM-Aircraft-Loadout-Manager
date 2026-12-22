#nullable disable

namespace Alm.Core
{
    // Rebuilding a mesh the base game keeps without a CPU copy (Mesh.isReadable false) from its GPU buffers. The game side
    // (PalletSplit) reads the vertex layout from the Unity mesh (GetVertexAttributes, GetVertexAttributeOffset, GetVertexBufferStride,
    // indexFormat, GetSubMesh), reads the raw vertex / index buffers back from the graphics card and hands the bytes here. No Unity
    // types: the enums below use the numbers of UnityEngine.Rendering.VertexAttribute / VertexAttributeFormat / MeshTopology.

    /// UnityEngine.Rendering.VertexAttribute (same numbers)
    public enum VAttr { Position, Normal, Tangent, Color, TexCoord0, TexCoord1, TexCoord2, TexCoord3, TexCoord4, TexCoord5, TexCoord6, TexCoord7, BlendWeight, BlendIndices }
    /// UnityEngine.Rendering.VertexAttributeFormat (same numbers)
    public enum VFormat { Float32, Float16, UNorm8, SNorm8, UNorm16, SNorm16, UInt8, SInt8, UInt16, SInt16, UInt32, SInt32 }

    /// One vertex attribute: in vertex buffer `Stream`, `Offset` bytes into each vertex, `Dimension` components of `Format`.
    public sealed class VertexChannel { public VAttr Attribute; public VFormat Format; public int Dimension, Stream, Offset; }

    /// A sub-mesh as Mesh.GetSubMesh describes it: `IndexCount` indices from `IndexStart` (counted in indices), each plus `BaseVertex`.
    /// Topology: UnityEngine.MeshTopology (0 = triangles; the only one decoded).
    public sealed class SubMeshRange { public int IndexStart, IndexCount, BaseVertex, Topology; }

    public sealed class VertexLayout
    {
        public int VertexCount;
        public List<VertexChannel> Channels = new List<VertexChannel>();
        /// bytes per vertex of each vertex buffer (stream), Mesh.GetVertexBufferStride
        public List<int> Strides = new List<int>();
        public VertexChannel Find(VAttr a) => Channels.FirstOrDefault(c => c.Attribute == a);
        public override string ToString() =>
            string.Join(" ", Channels.Select(c => c.Attribute + ":" + c.Format + "x" + c.Dimension + "@" + c.Stream + "+" + c.Offset)) + " stride " + string.Join("/", Strides);
    }

    /// The decoded vertices: per present attribute VertexCount * Dim floats (normalized formats scaled to 0..1 / -1..1, integer
    /// formats as their values), and per sub-mesh its triangle list (vertex numbers, base vertex added).
    public sealed class DecodedMesh
    {
        public int VertexCount;
        public readonly Dictionary<VAttr, float[]> Data = new Dictionary<VAttr, float[]>();
        public readonly Dictionary<VAttr, int> Dim = new Dictionary<VAttr, int>();
        public List<int[]> SubMeshes = new List<int[]>();
        public bool Has(VAttr a) => Data.ContainsKey(a);
        public float Get(VAttr a, int vertex, int component) => component < Dim[a] ? Data[a][vertex * Dim[a] + component] : 0f;
    }

    public static class MeshDecode
    {
        public static int FormatSize(VFormat f)
        {
            switch (f)
            {
                case VFormat.Float32: case VFormat.UInt32: case VFormat.SInt32: return 4;
                case VFormat.Float16: case VFormat.UNorm16: case VFormat.SNorm16: case VFormat.UInt16: case VFormat.SInt16: return 2;
                case VFormat.UNorm8: case VFormat.SNorm8: case VFormat.UInt8: case VFormat.SInt8: return 1;
                default: return 0;
            }
        }

        /// IEEE 754 half -> float (no System.Half in netstandard2.1)
        public static float Half(ushort h)
        {
            int sign = (h >> 15) & 1, exp = (h >> 10) & 0x1f, man = h & 0x3ff;
            float v;
            if (exp == 0) v = man * (1f / 16777216f);                                  // subnormal: man * 2^-24
            else if (exp == 31) v = man == 0 ? float.PositiveInfinity : float.NaN;
            else v = (1f + man / 1024f) * (float)Math.Pow(2, exp - 15);
            return sign == 1 ? -v : v;
        }

        static int U16(byte[] b, int p) => b[p] | (b[p + 1] << 8);
        static int S32(byte[] b, int p) => b[p] | (b[p + 1] << 8) | (b[p + 2] << 16) | (b[p + 3] << 24);

        /// One component (little-endian, as every PC graphics API stores it).
        public static float Read(byte[] b, int p, VFormat f)
        {
            switch (f)
            {
                case VFormat.Float32: return BitConverter.Int32BitsToSingle(S32(b, p));
                case VFormat.Float16: return Half((ushort)U16(b, p));
                case VFormat.UNorm8: return b[p] / 255f;
                case VFormat.SNorm8: return Math.Max((sbyte)b[p] / 127f, -1f);
                case VFormat.UNorm16: return U16(b, p) / 65535f;
                case VFormat.SNorm16: return Math.Max((short)U16(b, p) / 32767f, -1f);
                case VFormat.UInt8: return b[p];
                case VFormat.SInt8: return (sbyte)b[p];
                case VFormat.UInt16: return U16(b, p);
                case VFormat.SInt16: return (short)U16(b, p);
                case VFormat.UInt32: return (uint)S32(b, p);
                case VFormat.SInt32: return S32(b, p);
                default: return 0f;
            }
        }

        /// The layout alone (before any read-back): null when usable, else the reason.
        public static string CheckLayout(VertexLayout l)
        {
            if (l == null) return "no layout";
            if (l.VertexCount <= 0) return "vertex count " + l.VertexCount;
            var pos = l.Find(VAttr.Position);
            if (pos == null) return "no position attribute";
            if (pos.Dimension < 3) return "position has " + pos.Dimension + " components";
            if (l.Channels.Select(c => c.Attribute).Distinct().Count() != l.Channels.Count) return "an attribute is listed twice";
            foreach (var c in l.Channels)
            {
                int size = FormatSize(c.Format);
                if (size == 0) return c.Attribute + ": unknown format " + (int)c.Format;
                if (c.Dimension < 1 || c.Dimension > 4) return c.Attribute + ": dimension " + c.Dimension;
                if (c.Stream < 0 || c.Stream >= l.Strides.Count) return c.Attribute + ": stream " + c.Stream + " of " + l.Strides.Count;
                int stride = l.Strides[c.Stream];
                if (stride <= 0) return "stream " + c.Stream + ": stride " + stride;
                if (c.Offset < 0 || c.Offset + size * c.Dimension > stride)
                    return c.Attribute + ": " + c.Format + "x" + c.Dimension + " at offset " + c.Offset + " does not fit the stride " + stride;
            }
            return null;
        }

        /// The vertices from the raw bytes of each vertex buffer (streams[s] = buffer s; a buffer may be longer than needed).
        /// Null on failure with the reason in `error`.
        public static DecodedMesh Vertices(VertexLayout l, IList<byte[]> streams, out string error)
        {
            error = CheckLayout(l);
            if (error != null) return null;
            foreach (int s in l.Channels.Select(c => c.Stream).Distinct())
            {
                long need = (long)l.Strides[s] * l.VertexCount;
                int have = streams != null && s < streams.Count && streams[s] != null ? streams[s].Length : 0;
                if (have < need) { error = "stream " + s + ": " + have + " bytes, " + need + " needed (" + l.VertexCount + " x " + l.Strides[s] + ")"; return null; }
            }
            var m = new DecodedMesh { VertexCount = l.VertexCount };
            foreach (var c in l.Channels)
            {
                var b = streams[c.Stream];
                int stride = l.Strides[c.Stream], size = FormatSize(c.Format);
                var a = new float[l.VertexCount * c.Dimension];
                for (int v = 0; v < l.VertexCount; v++)
                {
                    int p = v * stride + c.Offset;
                    for (int k = 0; k < c.Dimension; k++) a[v * c.Dimension + k] = Read(b, p + k * size, c.Format);
                }
                m.Data[c.Attribute] = a; m.Dim[c.Attribute] = c.Dimension;
            }
            var pa = m.Data[VAttr.Position];
            int pd = m.Dim[VAttr.Position];
            for (int v = 0; v < l.VertexCount; v++)
                for (int k = 0; k < 3; k++)
                {
                    float x = pa[v * pd + k];
                    if (float.IsNaN(x) || float.IsInfinity(x)) { error = "position of vertex " + v + " is not a number"; return null; }
                }
            return m;
        }

        /// The index buffer's raw bytes -> indices (16- or 32-bit, little-endian); `count` = indices wanted (the buffer may be longer).
        public static int[] Indices(byte[] raw, bool is32, int count, out string error)
        {
            error = null;
            int size = is32 ? 4 : 2;
            if (count < 0) { error = "index count " + count; return null; }
            if (raw == null || raw.Length < (long)count * size) { error = (raw?.Length ?? 0) + " bytes, " + ((long)count * size) + " needed (" + count + " x " + size + ")"; return null; }
            var r = new int[count];
            for (int i = 0; i < count; i++)
            {
                if (is32)
                {
                    int v = S32(raw, i * 4);
                    if (v < 0) { error = "index " + i + " is " + (uint)v; return null; }
                    r[i] = v;
                }
                else r[i] = U16(raw, i * 2);
            }
            return r;
        }

        /// Indices wanted from the index buffer: the end of the furthest sub-mesh.
        public static int IndexCount(IList<SubMeshRange> subs) => subs == null || subs.Count == 0 ? 0 : subs.Max(s => s.IndexStart + s.IndexCount);

        /// The triangle list of each sub-mesh (vertex numbers with the base vertex added), checked against the vertex count.
        public static List<int[]> SubMeshTriangles(int[] indices, IList<SubMeshRange> subs, int vertexCount, out string error)
        {
            error = null;
            if (subs == null || subs.Count == 0) { error = "no sub-mesh"; return null; }
            var r = new List<int[]>();
            for (int k = 0; k < subs.Count; k++)
            {
                var s = subs[k];
                if (s.Topology != 0) { error = "sub-mesh " + k + ": topology " + s.Topology + " (only triangles are split)"; return null; }
                if (s.IndexCount % 3 != 0) { error = "sub-mesh " + k + ": " + s.IndexCount + " indices is not a whole number of triangles"; return null; }
                if (s.IndexStart < 0 || s.IndexStart + s.IndexCount > indices.Length) { error = "sub-mesh " + k + ": indices " + s.IndexStart + "+" + s.IndexCount + " outside the " + indices.Length + " read"; return null; }
                var t = new int[s.IndexCount];
                for (int i = 0; i < s.IndexCount; i++)
                {
                    long v = (long)indices[s.IndexStart + i] + s.BaseVertex;
                    if (v < 0 || v >= vertexCount) { error = "sub-mesh " + k + ": index " + (s.IndexStart + i) + " -> vertex " + v + " of " + vertexCount; return null; }
                    t[i] = (int)v;
                }
                r.Add(t);
            }
            return r;
        }

        /// Everything at once: vertices, indices, sub-meshes. Null on failure; `error` = "<step>: <reason>" (step decode / indices / sub-mesh).
        public static DecodedMesh Decode(VertexLayout l, IList<byte[]> streams, byte[] indexBytes, bool index32, IList<SubMeshRange> subs, out string error)
        {
            var m = Vertices(l, streams, out error);
            if (m == null) { error = "decode: " + error; return null; }
            var idx = Indices(indexBytes, index32, IndexCount(subs), out error);
            if (idx == null) { error = "indices: " + error; return null; }
            var tris = SubMeshTriangles(idx, subs, l.VertexCount, out error);
            if (tris == null) { error = "sub-mesh: " + error; return null; }
            m.SubMeshes = tris;
            return m;
        }

        /// The decoded positions' box against the mesh's own bounds (Mesh.bounds is kept for an unreadable mesh): null when they agree
        /// within 0.1% of the box size (plus 1e-5) - the box of all vertices or of the vertices the triangles use - else the reason.
        /// Catches a read-back that returned other data than the mesh's.
        public static string CheckBounds(DecodedMesh m, double[] center, double[] size)
        {
            var used = new bool[m.VertexCount];
            foreach (var t in m.SubMeshes) foreach (int v in t) used[v] = true;
            double tol = 1e-3 * Math.Max(size[0], Math.Max(size[1], size[2])) + 1e-5;
            string first = null;
            foreach (bool onlyUsed in new[] { false, true })
            {
                var lo = new[] { double.MaxValue, double.MaxValue, double.MaxValue }; var hi = new[] { double.MinValue, double.MinValue, double.MinValue };
                bool any = false;
                for (int v = 0; v < m.VertexCount; v++)
                {
                    if (onlyUsed && !used[v]) continue;
                    any = true;
                    for (int k = 0; k < 3; k++) { double x = m.Get(VAttr.Position, v, k); lo[k] = Math.Min(lo[k], x); hi[k] = Math.Max(hi[k], x); }
                }
                if (!any) return "no vertices";
                bool ok = true;
                for (int k = 0; k < 3; k++)
                {
                    double c = (lo[k] + hi[k]) / 2, s = hi[k] - lo[k];
                    if (Math.Abs(c - center[k]) > tol || Math.Abs(s - size[k]) > 2 * tol) ok = false;
                }
                if (ok) return null;
                first = first ?? "decoded box center " + Fmt(lo, hi, true) + " size " + Fmt(lo, hi, false) + " differs from the mesh bounds center " + F3(center) + " size " + F3(size);
            }
            return first;
        }

        static string F3(double[] a) => string.Join(",", a.Select(x => x.ToString("0.#####", System.Globalization.CultureInfo.InvariantCulture)));
        static string Fmt(double[] lo, double[] hi, bool center) => F3(new[] { 0, 1, 2 }.Select(k => center ? (lo[k] + hi[k]) / 2 : hi[k] - lo[k]).ToArray());
    }
}
