using Alm.Core;
using Xunit;

namespace Alm.Tests
{
    /// Decoding a mesh read back from the graphics card (synthetic buffers in the layouts the base game's unreadable split
    /// meshes use, plus other formats, two streams, 16/32-bit indices and sub-meshes), the bounds check, the summary line and the
    /// sheet flag. Optional: ALM_REALMESH = a folder of real-layout fixtures (decoded, compared and matched to the sheet halves).
    public class GpuDecodeTests
    {
        sealed class Buf
        {
            public readonly byte[] B; public Buf(int n) { B = new byte[n]; }
            public void F32(int p, float v) { var x = BitConverter.GetBytes(v); Array.Copy(x, 0, B, p, 4); }
            public void F16(int p, float v) { ushort h = BitConverter.HalfToUInt16Bits((Half)v); B[p] = (byte)h; B[p + 1] = (byte)(h >> 8); }
            public void U16(int p, int v) { B[p] = (byte)v; B[p + 1] = (byte)(v >> 8); }
            public void U32(int p, uint v) { B[p] = (byte)v; B[p + 1] = (byte)(v >> 8); B[p + 2] = (byte)(v >> 16); B[p + 3] = (byte)(v >> 24); }
        }

        static VertexChannel Ch(VAttr a, VFormat f, int dim, int offset, int stream = 0) => new VertexChannel { Attribute = a, Format = f, Dimension = dim, Offset = offset, Stream = stream };

        // the two layouts of the base game's unreadable split meshes (resources.assets): A = all Float32 (+ UNorm8 color),
        // B = vertex-compressed (Float16 normal / tangent / uv0, UNorm8 color, Float32 uv1)
        static VertexLayout LayoutA(int n) => new VertexLayout
        {
            VertexCount = n, Strides = { 52 },
            Channels = { Ch(VAttr.Position, VFormat.Float32, 3, 0), Ch(VAttr.Normal, VFormat.Float32, 3, 12), Ch(VAttr.Tangent, VFormat.Float32, 4, 24),
                         Ch(VAttr.Color, VFormat.UNorm8, 4, 40), Ch(VAttr.TexCoord0, VFormat.Float32, 2, 44) }
        };
        static VertexLayout LayoutB(int n) => new VertexLayout
        {
            VertexCount = n, Strides = { 44 },
            Channels = { Ch(VAttr.Position, VFormat.Float32, 3, 0), Ch(VAttr.Normal, VFormat.Float16, 4, 12), Ch(VAttr.Tangent, VFormat.Float16, 4, 20),
                         Ch(VAttr.Color, VFormat.UNorm8, 4, 28), Ch(VAttr.TexCoord0, VFormat.Float16, 2, 32), Ch(VAttr.TexCoord1, VFormat.Float32, 2, 36) }
        };

        static float P(int v, int k) => (v - 1.5f) * (k + 1) * 0.25f;      // exactly representable in half too

        static byte[] EncodeA(int n)
        {
            var b = new Buf(52 * n);
            for (int v = 0; v < n; v++)
            {
                int o = v * 52;
                for (int k = 0; k < 3; k++) { b.F32(o + 4 * k, P(v, k)); b.F32(o + 12 + 4 * k, k == 1 ? 1f : 0f); }
                b.F32(o + 24, 1f); b.F32(o + 28, 0f); b.F32(o + 32, 0f); b.F32(o + 36, -1f);
                b.B[o + 40] = 255; b.B[o + 41] = 0; b.B[o + 42] = 51; b.B[o + 43] = 255;
                b.F32(o + 44, v * 0.125f); b.F32(o + 48, 1 - v * 0.125f);
            }
            return b.B;
        }

        static byte[] EncodeB(int n, Func<int, int, float> pos = null)
        {
            pos = pos ?? P;
            var b = new Buf(44 * n);
            for (int v = 0; v < n; v++)
            {
                int o = v * 44;
                for (int k = 0; k < 3; k++) b.F32(o + 4 * k, pos(v, k));
                b.F16(o + 12, 0f); b.F16(o + 14, -1f); b.F16(o + 16, 0f); b.F16(o + 18, 0f);
                b.F16(o + 20, 0.5f); b.F16(o + 22, -0.25f); b.F16(o + 24, 0.75f); b.F16(o + 26, -1f);
                b.B[o + 28] = 128; b.B[o + 29] = 64; b.B[o + 30] = 0; b.B[o + 31] = 255;
                b.F16(o + 32, v * 0.0625f); b.F16(o + 34, 0.5f);
                b.F32(o + 36, 3.25f); b.F32(o + 40, -v);
            }
            return b.B;
        }

        static byte[] Idx16(params int[] i) { var b = new Buf(2 * i.Length); for (int k = 0; k < i.Length; k++) b.U16(2 * k, i[k]); return b.B; }
        static byte[] Idx32(params uint[] i) { var b = new Buf(4 * i.Length); for (int k = 0; k < i.Length; k++) b.U32(4 * k, i[k]); return b.B; }
        static List<SubMeshRange> One(int count) => new List<SubMeshRange> { new SubMeshRange { IndexStart = 0, IndexCount = count } };

        [Fact]
        public void Half_matches_System_Half()
        {
            Assert.Equal(1f, MeshDecode.Half(0x3C00));
            Assert.Equal(-2f, MeshDecode.Half(0xC000));
            Assert.Equal(65504f, MeshDecode.Half(0x7BFF));
            Assert.Equal((float)Math.Pow(2, -24), MeshDecode.Half(0x0001));
            Assert.Equal(0f, MeshDecode.Half(0x0000));
            Assert.True(float.IsPositiveInfinity(MeshDecode.Half(0x7C00)));
            Assert.True(float.IsNaN(MeshDecode.Half(0x7E00)));
            for (int h = 0; h < 65536; h += 7)
            {
                float want = (float)BitConverter.UInt16BitsToHalf((ushort)h), got = MeshDecode.Half((ushort)h);
                if (float.IsNaN(want)) Assert.True(float.IsNaN(got)); else Assert.Equal(want, got);
            }
        }

        [Fact]
        public void Layout_A_float32_with_unorm8_color()
        {
            var m = MeshDecode.Decode(LayoutA(4), new[] { EncodeA(4) }, Idx16(0, 1, 2, 0, 2, 3), false, One(6), out string err);
            Assert.Null(err);
            Assert.Equal(4, m.VertexCount);
            for (int v = 0; v < 4; v++)
            {
                for (int k = 0; k < 3; k++) Assert.Equal(P(v, k), m.Get(VAttr.Position, v, k));
                Assert.Equal(1f, m.Get(VAttr.Normal, v, 1));
                Assert.Equal(-1f, m.Get(VAttr.Tangent, v, 3));
                Assert.Equal(1f, m.Get(VAttr.Color, v, 0)); Assert.Equal(0.2f, m.Get(VAttr.Color, v, 2), 6);
                Assert.Equal(v * 0.125f, m.Get(VAttr.TexCoord0, v, 0)); Assert.Equal(1 - v * 0.125f, m.Get(VAttr.TexCoord0, v, 1));
            }
            Assert.Equal(new[] { 0, 1, 2, 0, 2, 3 }, m.SubMeshes.Single());
            Assert.Equal(2, m.Triangles());
            Assert.False(m.Has(VAttr.TexCoord1));
        }

        [Fact]
        public void Layout_B_vertex_compressed_float16()
        {
            var m = MeshDecode.Decode(LayoutB(5), new[] { EncodeB(5) }, Idx16(0, 1, 2, 2, 3, 4), false, One(6), out string err);
            Assert.Null(err);
            for (int v = 0; v < 5; v++)
            {
                for (int k = 0; k < 3; k++) Assert.Equal(P(v, k), m.Get(VAttr.Position, v, k));
                Assert.Equal(4, m.Dim[VAttr.Normal]);
                Assert.Equal(-1f, m.Get(VAttr.Normal, v, 1));
                Assert.Equal(new[] { 0.5f, -0.25f, 0.75f, -1f }, Enumerable.Range(0, 4).Select(k => m.Get(VAttr.Tangent, v, k)));
                Assert.Equal(128 / 255f, m.Get(VAttr.Color, v, 0)); Assert.Equal(1f, m.Get(VAttr.Color, v, 3));
                Assert.Equal(v * 0.0625f, m.Get(VAttr.TexCoord0, v, 0)); Assert.Equal(0.5f, m.Get(VAttr.TexCoord0, v, 1));
                Assert.Equal(3.25f, m.Get(VAttr.TexCoord1, v, 0)); Assert.Equal(-v, m.Get(VAttr.TexCoord1, v, 1));
            }
            // Unity may report the padded Float16 normal as 3 components: same offsets, the fourth half is skipped
            var l3 = LayoutB(5); l3.Find(VAttr.Normal).Dimension = 3;
            var m3 = MeshDecode.Vertices(l3, new[] { EncodeB(5) }, out err);
            Assert.Null(err);
            Assert.Equal(3, m3.Dim[VAttr.Normal]); Assert.Equal(-1f, m3.Get(VAttr.Normal, 2, 1));
            Assert.Equal(0.5f, m3.Get(VAttr.Tangent, 2, 0));
        }

        [Fact]
        public void Two_streams_and_other_formats()
        {
            // stream 0: Float16x4 position (w ignored); stream 1: SNorm8x4 normal, UNorm16x2 uv0, SNorm16x2 uv1, UInt16x2 uv2, SInt8x4 uv3, UInt32 + SInt32 uv4
            var l = new VertexLayout
            {
                VertexCount = 2, Strides = { 8, 32 },
                Channels = { Ch(VAttr.Position, VFormat.Float16, 4, 0, 0), Ch(VAttr.Normal, VFormat.SNorm8, 4, 0, 1), Ch(VAttr.TexCoord0, VFormat.UNorm16, 2, 4, 1),
                             Ch(VAttr.TexCoord1, VFormat.SNorm16, 2, 8, 1), Ch(VAttr.TexCoord2, VFormat.UInt16, 2, 12, 1), Ch(VAttr.TexCoord3, VFormat.SInt8, 4, 16, 1),
                             Ch(VAttr.TexCoord4, VFormat.UInt32, 1, 20, 1), Ch(VAttr.TexCoord5, VFormat.SInt32, 1, 24, 1), Ch(VAttr.TexCoord6, VFormat.UInt8, 4, 28, 1) }
            };
            var s0 = new Buf(16); var s1 = new Buf(64 + 8);                 // stream 1 longer than needed (allowed)
            for (int v = 0; v < 2; v++)
            {
                s0.F16(8 * v, 1.5f + v); s0.F16(8 * v + 2, -2f); s0.F16(8 * v + 4, 0.25f); s0.F16(8 * v + 6, 1f);
                int o = 32 * v;
                s1.B[o] = 127; s1.B[o + 1] = 0x81; s1.B[o + 2] = 0x80; s1.B[o + 3] = 0;        // 1, -1, -1 (clamped), 0
                s1.U16(o + 4, 65535); s1.U16(o + 6, 0);
                s1.U16(o + 8, 32767); s1.U16(o + 10, 0x8000);                                 // 1, -1 (clamped)
                s1.U16(o + 12, 40000); s1.U16(o + 14, 7);
                s1.B[o + 16] = 0xFF; s1.B[o + 17] = 5; s1.B[o + 18] = 0x80; s1.B[o + 19] = 0;  // -1, 5, -128, 0
                s1.U32(o + 20, 4000000000u); s1.U32(o + 24, unchecked((uint)-12345));
                s1.B[o + 28] = 200; s1.B[o + 29] = 1;
            }
            var m = MeshDecode.Vertices(l, new[] { s0.B, s1.B }, out string err);
            Assert.Null(err);
            Assert.Equal(new[] { 2.5f, -2f, 0.25f }, Enumerable.Range(0, 3).Select(k => m.Get(VAttr.Position, 1, k)));
            Assert.Equal(new[] { 1f, -1f, -1f, 0f }, Enumerable.Range(0, 4).Select(k => m.Get(VAttr.Normal, 0, k)));
            Assert.Equal(new[] { 1f, 0f }, Enumerable.Range(0, 2).Select(k => m.Get(VAttr.TexCoord0, 1, k)));
            Assert.Equal(new[] { 1f, -1f }, Enumerable.Range(0, 2).Select(k => m.Get(VAttr.TexCoord1, 1, k)));
            Assert.Equal(new[] { 40000f, 7f }, Enumerable.Range(0, 2).Select(k => m.Get(VAttr.TexCoord2, 0, k)));
            Assert.Equal(new[] { -1f, 5f, -128f, 0f }, Enumerable.Range(0, 4).Select(k => m.Get(VAttr.TexCoord3, 0, k)));
            Assert.Equal(4000000000f, m.Get(VAttr.TexCoord4, 0, 0));
            Assert.Equal(-12345f, m.Get(VAttr.TexCoord5, 1, 0));
            Assert.Equal(200f, m.Get(VAttr.TexCoord6, 0, 0));
            // a stream shorter than vertices x stride
            Assert.Null(MeshDecode.Vertices(l, new[] { s0.B, new byte[40] }, out err));
            Assert.Contains("stream 1: 40 bytes, 64 needed", err);
            Assert.Null(MeshDecode.Vertices(l, new[] { s0.B }, out err));
            Assert.Contains("stream 1: 0 bytes", err);
        }

        [Fact]
        public void Layout_errors()
        {
            Assert.Null(MeshDecode.CheckLayout(LayoutB(3)));
            var l = LayoutB(3); l.Find(VAttr.TexCoord1).Offset = 40;
            Assert.Contains("TexCoord1: Float32x2 at offset 40 does not fit the stride 44", MeshDecode.CheckLayout(l));
            l = LayoutB(3); l.Channels.RemoveAt(0);
            Assert.Equal("no position attribute", MeshDecode.CheckLayout(l));
            l = LayoutB(3); l.Find(VAttr.Color).Stream = 1;
            Assert.Contains("stream 1 of 1", MeshDecode.CheckLayout(l));
            l = LayoutB(3); l.Find(VAttr.Color).Format = (VFormat)12;
            Assert.Contains("unknown format 12", MeshDecode.CheckLayout(l));
            l = LayoutB(0);
            Assert.Equal("vertex count 0", MeshDecode.CheckLayout(l));
            l = LayoutB(3); l.Find(VAttr.Position).Dimension = 2;
            Assert.Equal("position has 2 components", MeshDecode.CheckLayout(l));
            var bad = EncodeB(3); var nan = BitConverter.GetBytes(float.NaN); Array.Copy(nan, 0, bad, 44 + 4, 4);
            Assert.Null(MeshDecode.Decode(LayoutB(3), new[] { bad }, Idx16(0, 1, 2), false, One(3), out string err));
            Assert.Equal("decode: position of vertex 1 is not a number", err);
        }

        [Fact]
        public void Indices_16_and_32_bit()
        {
            Assert.Equal(new[] { 0, 65535, 2 }, MeshDecode.Indices(Idx16(0, 65535, 2, 9), false, 3, out string err));   // longer buffer: the first 3
            Assert.Null(err);
            Assert.Equal(new[] { 70000, 1, 2 }, MeshDecode.Indices(Idx32(70000, 1, 2), true, 3, out err));
            Assert.Null(MeshDecode.Indices(Idx16(0, 1), false, 3, out err));
            Assert.Equal("4 bytes, 6 needed (3 x 2)", err);
            Assert.Null(MeshDecode.Indices(Idx32(0x80000000u), true, 1, out err));
            Assert.Contains("index 0 is 2147483648", err);
            // a 32-bit mesh above 65535 vertices
            int n = 70001;
            var l = new VertexLayout { VertexCount = n, Strides = { 12 }, Channels = { Ch(VAttr.Position, VFormat.Float32, 3, 0) } };
            var m = MeshDecode.Decode(l, new[] { new byte[12 * n] }, Idx32(0, 69999, 70000), true, One(3), out err);
            Assert.Null(err);
            Assert.Equal(new[] { 0, 69999, 70000 }, m.SubMeshes[0]);
        }

        [Fact]
        public void Sub_meshes_with_index_start_and_base_vertex()
        {
            var subs = new List<SubMeshRange>
            {
                new SubMeshRange { IndexStart = 0, IndexCount = 3 },
                new SubMeshRange { IndexStart = 3, IndexCount = 6, BaseVertex = 2 },
            };
            var m = MeshDecode.Decode(LayoutB(6), new[] { EncodeB(6) }, Idx16(0, 1, 2, 0, 1, 2, 1, 2, 3), false, subs, out string err);
            Assert.Null(err);
            Assert.Equal(2, m.SubMeshes.Count);
            Assert.Equal(new[] { 0, 1, 2 }, m.SubMeshes[0]);
            Assert.Equal(new[] { 2, 3, 4, 3, 4, 5 }, m.SubMeshes[1]);
            Assert.Equal(3, m.Triangles());
            Assert.Equal(9, MeshDecode.IndexCount(subs));
            subs[1].BaseVertex = 3;                                           // 3 + 3 = vertex 6 of 6
            Assert.Null(MeshDecode.Decode(LayoutB(6), new[] { EncodeB(6) }, Idx16(0, 1, 2, 0, 1, 2, 1, 2, 3), false, subs, out err));
            Assert.Equal("sub-mesh: sub-mesh 1: index 8 -> vertex 6 of 6", err);
            subs[1].BaseVertex = 0; subs[1].Topology = 2;                     // quads
            Assert.Null(MeshDecode.Decode(LayoutB(6), new[] { EncodeB(6) }, Idx16(0, 1, 2, 0, 1, 2, 1, 2, 3), false, subs, out err));
            Assert.Equal("sub-mesh: sub-mesh 1: topology 2 (only triangles are split)", err);
            subs[1].Topology = 0; subs[1].IndexCount = 5;
            Assert.Null(MeshDecode.Decode(LayoutB(6), new[] { EncodeB(6) }, Idx16(0, 1, 2, 0, 1, 2, 1, 2, 3), false, subs, out err));
            Assert.Contains("not a whole number of triangles", err);
            subs[1].IndexCount = 9;                                           // the index buffer is shorter than the sub-meshes need
            Assert.Null(MeshDecode.Decode(LayoutB(6), new[] { EncodeB(6) }, Idx16(0, 1, 2, 0, 1, 2, 1, 2, 3), false, subs, out err));
            Assert.Equal("indices: 18 bytes, 24 needed (12 x 2)", err);
            Assert.Null(MeshDecode.SubMeshTriangles(new[] { 0, 1, 2 }, One(6), 3, out err));
            Assert.Equal("sub-mesh 0: indices 0+6 outside the 3 read", err);
        }

        [Fact]
        public void Bounds_check()
        {
            var m = MeshDecode.Decode(LayoutA(4), new[] { EncodeA(4) }, Idx16(0, 1, 2, 0, 2, 3), false, One(6), out _);
            // positions: x -0.375..0.375, y -0.75..0.75, z -1.125..1.125
            Assert.Null(MeshDecode.CheckBounds(m, new double[] { 0, 0, 0 }, new double[] { 0.75, 1.5, 2.25 }));
            Assert.Contains("differs from the mesh bounds", MeshDecode.CheckBounds(m, new double[] { 0.1, 0, 0 }, new double[] { 0.75, 1.5, 2.25 }));
            Assert.Contains("differs from the mesh bounds", MeshDecode.CheckBounds(m, new double[] { 0, 0, 0 }, new double[] { 0.75, 1.5, 3 }));
            // a vertex no triangle uses: the box of the used vertices is accepted too
            var m2 = MeshDecode.Decode(LayoutA(4), new[] { EncodeA(4) }, Idx16(0, 1, 2), false, One(3), out _);
            Assert.Null(MeshDecode.CheckBounds(m2, new double[] { -0.125, -0.25, -0.375 }, new double[] { 0.5, 1.0, 1.5 }));
        }

        /// A two-sided pylon mesh in layout B (two islands per side), read back, decoded and split by side like PalletSplit does.
        [Fact]
        public void Decoded_mesh_splits_by_side()
        {
            var centers = new[] { -2.0, -1.5, 1.5, 2.0 };
            Func<int, int, float> pos = (v, k) =>
            {
                int isl = v / 4, c = v % 4;
                double x = centers[isl] + ((c == 1 || c == 2) ? 0.05 : -0.05), z = (c >= 2) ? 0.05 : -0.05;
                return (float)(k == 0 ? x : k == 1 ? -0.5 : z);
            };
            var idx = new List<int>();
            for (int i = 0; i < 4; i++) idx.AddRange(new[] { 4 * i, 4 * i + 1, 4 * i + 2, 4 * i, 4 * i + 2, 4 * i + 3 });
            var m = MeshDecode.Decode(LayoutB(16), new[] { EncodeB(16, pos) }, Idx16(idx.ToArray()), false, One(24), out string err);
            Assert.Null(err);
            var dv = Enumerable.Range(0, 16).Select(v => new double[] { m.Get(VAttr.Position, v, 0), m.Get(VAttr.Position, v, 1), m.Get(VAttr.Position, v, 2) }).ToList();
            var tris = m.SubMeshes.SelectMany(t => t).ToList();
            var found = Islands.Find(dv, tris, 1e-6);
            Assert.Equal(4, found.Count);
            var lod = new SplitLod
            {
                Islands = {
                    new SplitIsland { Side = "L", Center = new[] { -1.75, -0.5, 0 }, Pieces = 2 },
                    new SplitIsland { Side = "R", Center = new[] { 1.75, -0.5, 0 }, Pieces = 2 } }
            };
            Assert.Equal(new[] { "L", "L", "R", "R" }, Islands.MatchSides(found.Select(g => Islands.Box(dv, tris, g)).ToList(), lod));
            Assert.Null(MeshDecode.CheckBounds(m, new double[] { 0, -0.5, 0 }, new double[] { 4.1, 0, 0.1 }));
        }

        [Fact]
        public void Sheet_flag_and_summary_line()
        {
            var o = Json.Parse("{\"by\": \"side\", \"mesh\": \"Pylons\", \"readable\": false, \"donor\": null, \"gpu_readback\": true, \"lods\": [{\"lod\": 0, \"mesh\": \"Pylons\", \"halves\": [" +
                               "{\"side\": \"L\", \"stations\": [\"W1S1\"], \"centre\": [-0.03, 0, 0], \"size\": [0.01, 0.01, 0.01], \"triangles\": 12, \"pieces\": 1}," +
                               "{\"side\": \"R\", \"stations\": [\"W1S2\"], \"centre\": [0.03, 0, 0], \"size\": [0.01, 0.01, 0.01], \"triangles\": 12, \"pieces\": 1}]}]}");
            var s = PartSplit.Parse(o);
            Assert.True(s.GpuReadback); Assert.False(s.Readable); Assert.True(s.BySide);
            Assert.False(PartSplit.Parse(Json.Parse("{\"by\": \"side\", \"lods\": [{\"lod\": 0, \"halves\": [{\"side\": \"L\"}, {\"side\": \"R\"}]}]}")).GpuReadback);
            var sum = new SplitSummary();
            sum.Set("Outer_Pylons", SplitSummary.Gpu);
            sum.Set("Inner_Pylons", SplitSummary.Whole, "GPU readback: index buffer: GetIndexBuffer() returned no buffer (targets Index)");
            sum.Set("IRM_Rails", SplitSummary.Cpu, "whole in LOD1 has 3 islands that do not match the sheet's 2 halves");
            Assert.Equal("Split parts of fr_f1c (loadout \"ALM_x\"): CPU 1, donor 0, GPU readback 1, whole 1 | whole: Inner_Pylons (GPU readback: index buffer: " +
                         "GetIndexBuffer() returned no buffer (targets Index)) | split: IRM_Rails CPU (whole in LOD1 has 3 islands that do not match the sheet's 2 halves); Outer_Pylons GPU readback",
                         sum.Text("fr_f1c", "ALM_x"));
        }

        /// Generated sheets (ALM2_STATIONS): every GPU read-back record parses as such; the unarmed S-61T offers nothing and builds.
        [Fact]
        public void Generated_gpu_records_and_unarmed_s61t()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.Stations);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int gpu = 0;
            foreach (var f in Directory.GetFiles(dir, "*.json"))
            {
                var o = Json.Parse(File.ReadAllText(f));
                var s = Sheet.Parse(File.ReadAllText(f));
                foreach (var po in Json.A(o, "parts"))
                {
                    var sp = Json.Get(po, "split");
                    if (!(Json.Get(sp, "gpu_readback") is bool g && g)) continue;
                    gpu++;
                    var p = s.Parts.Single(x => x.Name == Json.S(po, "name"));
                    Assert.True(p.Split != null && p.Split.BySide && p.Split.GpuReadback && !p.Split.Readable && p.Split.DonorMesh.Length == 0, Path.GetFileName(f) + " " + p.Name);
                    Assert.All(p.Split.Lods, l => Assert.Equal(2, l.Islands.Count));
                }
            }
            if (gpu == 0) return;                                             // sheets without GPU-decoded parts
            Assert.True(gpu >= 113, "GPU read-back records: " + gpu);
            Assert.False(File.Exists(Path.Combine(dir, "usaf_f-16c_blk40.json")));
            string sar = Path.Combine(dir, "ara_s-61t.json");
            if (!File.Exists(sar)) return;
            var t = Sheet.Parse(File.ReadAllText(sar));
            Assert.NotEmpty(t.Stations);
            Assert.All(t.Stations, st => Assert.Single(st.Options));
            Assert.Equal(new[] { "Empty" }, t.Presets.Select(p => p.Name));
            Assert.Equal(0, t.Buoys.Capacity);
            var e = new Editor(t);
            var plan = Plan.Build(t, e.ToDef(), 2005);
            Assert.Empty(plan.Errors);
        }

        /// Real layouts (optional): every fixture decodes, its positions equal UnityPy's, it passes the bounds check, and its islands match the
        /// halves of every sheet part that uses the mesh.
        [Fact]
        public void Real_layout_fixtures()
        {
            string dir = Environment.GetEnvironmentVariable(TestEnv.RealMesh);
            if (string.IsNullOrEmpty(dir) || !Directory.Exists(dir)) return;
            int files = 0, matched = 0;
            var fails = new List<string>();
            foreach (var f in Directory.GetFiles(dir, "*.json").OrderBy(x => x))
            {
                files++;
                var o = Json.Parse(File.ReadAllText(f));
                var l = new VertexLayout { VertexCount = Json.I(o, "vertex_count") };
                foreach (var st in Json.A(o, "strides")) l.Strides.Add(Convert.ToInt32(st));
                foreach (var c in Json.A(o, "channels"))
                    l.Channels.Add(Ch((VAttr)Json.I(c, "attribute"), (VFormat)Json.I(c, "format"), Json.I(c, "dimension"), Json.I(c, "offset"), Json.I(c, "stream")));
                var streams = Json.A(o, "streams").Select(x => Convert.FromBase64String((string)x)).ToList();
                var subs = Json.A(o, "submeshes").Select(x => new SubMeshRange { IndexStart = Json.I(x, "index_start"), IndexCount = Json.I(x, "index_count"), BaseVertex = Json.I(x, "base_vertex"), Topology = Json.I(x, "topology") }).ToList();
                var m = MeshDecode.Decode(l, streams, Convert.FromBase64String(Json.S(o, "indices")), Json.Get(o, "index32") is bool b32 && b32, subs, out string err);
                string name = Path.GetFileName(f);
                if (m == null) { fails.Add(name + ": " + err); continue; }
                var want = ((List<object>)Json.Get(o, "positions")).Select(p => ((List<object>)p).Select(Convert.ToDouble).ToArray()).ToList();
                if (want.Count != m.VertexCount) { fails.Add(name + ": " + want.Count + " exported positions vs " + m.VertexCount); continue; }
                double dmax = 0;
                for (int v = 0; v < m.VertexCount; v++) for (int k = 0; k < 3; k++) dmax = Math.Max(dmax, Math.Abs(want[v][k] - m.Get(VAttr.Position, v, k)));
                if (dmax > 1e-5) { fails.Add(name + ": positions differ by " + dmax); continue; }
                err = MeshDecode.CheckBounds(m, Json.V3(o, "bounds_centre"), Json.V3(o, "bounds_size"));
                if (err != null) { fails.Add(name + ": bounds " + err); continue; }
                var dv = Enumerable.Range(0, m.VertexCount).Select(v => new double[] { m.Get(VAttr.Position, v, 0), m.Get(VAttr.Position, v, 1), m.Get(VAttr.Position, v, 2) }).ToList();
                var tris = m.SubMeshes.SelectMany(t => t).ToList();
                var found = Islands.Find(dv, tris, 1e-6);
                foreach (var use in Json.A(o, "uses"))
                {
                    var lod = new SplitLod { Lod = Json.I(use, "lod") };
                    foreach (var h in Json.A(use, "halves"))
                        lod.Islands.Add(new SplitIsland { Side = Json.S(h, "side"), Center = Json.V3(h, "centre"), Size = Json.V3(h, "size"), Triangles = Json.I(h, "triangles"), Pieces = Json.I(h, "pieces") });
                    var owner = Islands.MatchSides(found.Select(g => Islands.Box(dv, tris, g)).ToList(), lod);
                    // (the triangle count is not compared: the plugin does not, and a game update can change it)
                    if (owner == null) fails.Add(name + " " + Json.S(use, "aircraft") + " " + Json.S(use, "part") + ": no side match (" + found.Count + " islands, " + m.Triangles() + " triangles)");
                    else matched++;
                }
            }
            Assert.True(fails.Count == 0, files + " fixtures, " + matched + " uses matched; failures:\n" + string.Join("\n", fails));
            Assert.True(files > 0);
        }
    }
}
