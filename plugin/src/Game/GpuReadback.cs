#nullable disable
using Alm.Core;
using UnityEngine;
using UnityEngine.Rendering;

namespace Alm
{
    /// A readable copy of a mesh the base game keeps without a CPU copy (Mesh.isReadable false), rebuilt from the graphics
    /// card. The mesh's own buffers are only read, never changed (an unreadable mesh cannot be uploaded again, so its buffer targets
    /// stay as they are): Mesh.GetVertexBuffer / GetIndexBuffer give GraphicsBuffer wrappers of the GPU buffers; the bytes come back by
    ///   1. AsyncGPUReadback.Request(GraphicsBuffer) (no stall; polled once per frame),
    ///   2. else GraphicsBuffer.GetData(byte[]) (synchronous),
    ///   3. else, only when the mesh's buffers already have the CopySource target, Graphics.CopyBuffer into a temporary Raw buffer
    ///      and GetData on that.
    /// The layout (Mesh.GetVertexAttributes, GetVertexAttributeOffset, GetVertexBufferStride, indexFormat, GetSubMesh) is decoded by
    /// Core.MeshDecode, checked against Mesh.bounds and built into a new readable Mesh, cached per source mesh. Any failure leaves the
    /// job Failed with "<step>: <reason>"; the caller then leaves the part whole.
    internal static class GpuReadback
    {
        internal enum State { Pending, Done, Failed }

        internal sealed class Job
        {
            public Mesh Src; public State State = State.Pending; public string Error = "", How = ""; public Mesh Mesh; public bool Logged;
            public VertexLayout Layout; public List<SubMeshRange> Subs; public bool Index32; public int IndexCount;
            public int[] Streams = new int[0];
            public GraphicsBuffer[] Vb; public GraphicsBuffer Ib;
            public AsyncGPUReadbackRequest[] VReq; public AsyncGPUReadbackRequest IReq; public bool Async; public string AsyncError = "";
            public float T0; public int F0, Polled = -1;
            public string Describe() => Layout == null ? "" : Layout.VertexCount + " vertices, " + (Mesh != null ? Mesh.triangles.Length / 3 + " triangles, " : "") +
                (Index32 ? "32" : "16") + "-bit indices, " + Subs.Count + " sub-mesh(es), " + Layout + ", via " + How;
        }

        static readonly Dictionary<int, Job> Jobs = new Dictionary<int, Job>();
        const float AsyncWait = 5f;      // seconds (and at least 30 frames) before the synchronous fallback

        /// Starts the read-back of `src` (one job per source mesh, shared by every aircraft) or advances it (once per frame).
        internal static Job Get(Mesh src)
        {
            int id = src.GetInstanceID();
            if (!Jobs.TryGetValue(id, out var j))
            {
                j = new Job { Src = src, T0 = Time.unscaledTime, F0 = Time.frameCount, Polled = Time.frameCount };
                Jobs[id] = j;
                Start(j);
            }
            else if (j.State == State.Pending && j.Polled != Time.frameCount)
            {
                j.Polled = Time.frameCount;
                Poll(j);
            }
            return j;
        }

        /// The readable copy of this source mesh is not needed again - PalletSplit has made its halves from it (or found that it
        /// cannot be split) and keeps that per source mesh, so it never asks for this source again. The copy was only ever read (it is
        /// on no renderer); the job stays, so a later Get finds it Done.
        internal static void Forget(int sourceId)
        {
            if (!Jobs.TryGetValue(sourceId, out var j) || j.Mesh == null) return;
            UnityEngine.Object.Destroy(j.Mesh);
            j.Mesh = null;
        }

        static void Start(Job j)
        {
            var src = j.Src;
            string step = "layout";
            try
            {
                var l = new VertexLayout { VertexCount = src.vertexCount };
                int n = src.vertexBufferCount;
                for (int s = 0; s < n; s++) l.Strides.Add(src.GetVertexBufferStride(s));
                foreach (var a in src.GetVertexAttributes())
                    l.Channels.Add(new VertexChannel { Attribute = (VAttr)(int)a.attribute, Format = (VFormat)(int)a.format, Dimension = a.dimension, Stream = a.stream, Offset = src.GetVertexAttributeOffset(a.attribute) });
                j.Layout = l;
                string err = MeshDecode.CheckLayout(l);
                if (err != null) { Fail(j, step, err); return; }

                step = "sub-mesh";
                j.Subs = new List<SubMeshRange>();
                for (int k = 0; k < src.subMeshCount; k++)
                {
                    var d = src.GetSubMesh(k);
                    j.Subs.Add(new SubMeshRange { IndexStart = d.indexStart, IndexCount = d.indexCount, BaseVertex = d.baseVertex, Topology = (int)d.topology });
                }
                if (j.Subs.Count == 0) { Fail(j, step, "the mesh has no sub-mesh"); return; }
                var bad = j.Subs.FindIndex(x => x.Topology != (int)MeshTopology.Triangles);
                if (bad >= 0) { Fail(j, step, "sub-mesh " + bad + " has topology " + (MeshTopology)j.Subs[bad].Topology + " (only triangles are split)"); return; }
                j.Index32 = src.indexFormat == IndexFormat.UInt32;
                j.IndexCount = MeshDecode.IndexCount(j.Subs);

                step = "vertex buffer";
                j.Streams = l.Channels.Select(c => c.Stream).Distinct().OrderBy(x => x).ToArray();
                j.Vb = new GraphicsBuffer[n];
                foreach (int s in j.Streams)
                {
                    var b = src.GetVertexBuffer(s);
                    if (b == null || !b.IsValid()) { Fail(j, step, "GetVertexBuffer(" + s + ") returned no buffer (targets " + src.vertexBufferTarget + ")"); return; }
                    j.Vb[s] = b;
                    long have = (long)b.count * b.stride, need = (long)l.Strides[s] * l.VertexCount;
                    if (have < need) { Fail(j, step, "buffer " + s + " holds " + have + " bytes (" + b.count + " x " + b.stride + "), " + need + " needed"); return; }
                }

                step = "index buffer";
                j.Ib = src.GetIndexBuffer();
                if (j.Ib == null || !j.Ib.IsValid()) { Fail(j, step, "GetIndexBuffer() returned no buffer (targets " + src.indexBufferTarget + ")"); return; }
                long ihave = (long)j.Ib.count * j.Ib.stride, ineed = (long)j.IndexCount * (j.Index32 ? 4 : 2);
                if (ihave < ineed) { Fail(j, step, "buffer holds " + ihave + " bytes (" + j.Ib.count + " x " + j.Ib.stride + "), " + ineed + " needed for " + j.IndexCount + " indices"); return; }

                step = "readback";
                if (SystemInfo.supportsAsyncGPUReadback)
                {
                    try
                    {
                        j.VReq = new AsyncGPUReadbackRequest[n];
                        foreach (int s in j.Streams) j.VReq[s] = AsyncGPUReadback.Request(j.Vb[s]);
                        j.IReq = AsyncGPUReadback.Request(j.Ib);
                        j.Async = true;
                        j.How = "AsyncGPUReadback";
                        return;                                         // Poll finishes it in a later frame
                    }
                    catch (Exception ex) { j.AsyncError = ex.GetType().Name + ": " + ex.Message; }
                }
                else j.AsyncError = "not supported on this graphics device (" + SystemInfo.graphicsDeviceType + ")";
                Sync(j);
            }
            catch (Exception ex) { Fail(j, step, ex.GetType().Name + ": " + ex.Message); }
        }

        static void Poll(Job j)
        {
            try
            {
                bool done = j.IReq.done, error = j.IReq.hasError;
                foreach (int s in j.Streams) { done &= j.VReq[s].done; error |= j.VReq[s].hasError; }
                if (error) { j.AsyncError = "a request reported an error"; Sync(j); return; }
                if (!done)
                {
                    if (Time.unscaledTime - j.T0 > AsyncWait && Time.frameCount - j.F0 > 30) { j.AsyncError = "no answer within " + AsyncWait + " s"; Sync(j); }
                    return;
                }
                var v = new byte[j.Vb.Length][];
                foreach (int s in j.Streams) v[s] = j.VReq[s].GetData<byte>().ToArray();
                var i = j.IReq.GetData<byte>().ToArray();
                if (j.Streams.Any(s => AllZero(v[s])) || AllZero(i)) { j.AsyncError = "the data came back as zeros"; Sync(j); return; }
                Finish(j, v, i);
            }
            catch (Exception ex)
            {
                if (j.State != State.Pending) return;
                j.AsyncError = ex.GetType().Name + ": " + ex.Message;
                Sync(j);
            }
        }

        /// Strategies 2 and 3 (synchronous).
        static void Sync(Job j)
        {
            string get = "";
            try
            {
                var v = new byte[j.Vb.Length][];
                foreach (int s in j.Streams) v[s] = Read(j.Vb[s], out get);
                var i = Read(j.Ib, out get);
                j.How = (j.Async ? "GraphicsBuffer.GetData after AsyncGPUReadback failed (" + j.AsyncError + ")" : "GraphicsBuffer.GetData (AsyncGPUReadback " + j.AsyncError + ")") + get;
                Finish(j, v, i);
            }
            catch (Exception ex)
            {
                if (j.State != State.Pending) return;
                Fail(j, "readback", "AsyncGPUReadback: " + (j.AsyncError.Length > 0 ? j.AsyncError : "-") + "; GetData: " + ex.GetType().Name + ": " + ex.Message);
            }
        }

        /// The buffer's bytes by GetData; if that throws and the buffer can be a copy source, through a temporary Raw buffer.
        static byte[] Read(GraphicsBuffer b, out string how)
        {
            how = "";
            long size = (long)b.count * b.stride;
            if (size <= 0 || size > int.MaxValue) throw new InvalidOperationException("buffer size " + size);
            var data = new byte[size];
            try
            {
                b.GetData(data);
                if (AllZero(data)) throw new InvalidOperationException("GetData returned only zeros");
                return data;
            }
            catch (Exception first)
            {
                if ((b.target & GraphicsBuffer.Target.CopySource) == 0 || size % 4 != 0) throw;
                GraphicsBuffer tmp = null;
                try
                {
                    tmp = new GraphicsBuffer(GraphicsBuffer.Target.Raw | GraphicsBuffer.Target.CopyDestination, (int)(size / 4), 4);
                    Graphics.CopyBuffer(b, tmp);
                    tmp.GetData(data);
                    if (AllZero(data)) throw new InvalidOperationException("direct GetData: " + first.Message + "; the copy came back as zeros too");
                    how = " + Graphics.CopyBuffer (direct GetData: " + first.Message + ")";
                    return data;
                }
                finally { try { tmp?.Dispose(); } catch { } }
            }
        }

        static bool AllZero(byte[] b)
        {
            if (b == null) return true;
            foreach (var x in b) if (x != 0) return false;
            return true;
        }

        static void Finish(Job j, byte[][] v, byte[] i)
        {
            string step = "decode";
            try
            {
                var d = MeshDecode.Decode(j.Layout, v, i, j.Index32, j.Subs, out string err);
                if (d == null) { Fail(j, err); return; }
                step = "verify";
                var bb = j.Src.bounds;
                err = MeshDecode.CheckBounds(d, new double[] { bb.center.x, bb.center.y, bb.center.z }, new double[] { bb.size.x, bb.size.y, bb.size.z });
                if (err != null) { Fail(j, step, err); return; }
                step = "build mesh";
                j.Mesh = Build(d, j.Src.name);
                j.State = State.Done;
                Release(j);
            }
            catch (Exception ex) { Fail(j, step, ex.GetType().Name + ": " + ex.Message); }
        }

        /// A readable mesh with every decoded attribute (UV channels keep their dimension); it is never rendered, only split.
        static Mesh Build(DecodedMesh d, string name)
        {
            int n = d.VertexCount;
            var m = new Mesh { name = name + " (ALM GPU copy)", indexFormat = n > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            m.SetVertices(Enumerable.Range(0, n).Select(v => new Vector3(d.Get(VAttr.Position, v, 0), d.Get(VAttr.Position, v, 1), d.Get(VAttr.Position, v, 2))).ToList());
            if (d.Has(VAttr.Normal) && d.Dim[VAttr.Normal] >= 3)
                m.SetNormals(Enumerable.Range(0, n).Select(v => new Vector3(d.Get(VAttr.Normal, v, 0), d.Get(VAttr.Normal, v, 1), d.Get(VAttr.Normal, v, 2))).ToList());
            if (d.Has(VAttr.Tangent) && d.Dim[VAttr.Tangent] >= 3)
                m.SetTangents(Enumerable.Range(0, n).Select(v => new Vector4(d.Get(VAttr.Tangent, v, 0), d.Get(VAttr.Tangent, v, 1), d.Get(VAttr.Tangent, v, 2),
                                                                             d.Dim[VAttr.Tangent] >= 4 ? d.Get(VAttr.Tangent, v, 3) : 1f)).ToList());
            if (d.Has(VAttr.Color))
                m.SetColors(Enumerable.Range(0, n).Select(v => new Color(d.Get(VAttr.Color, v, 0), d.Get(VAttr.Color, v, 1), d.Get(VAttr.Color, v, 2),
                                                                         d.Dim[VAttr.Color] >= 4 ? d.Get(VAttr.Color, v, 3) : 1f)).ToList());
            for (int ch = 0; ch < 8; ch++)
            {
                var a = VAttr.TexCoord0 + ch;
                if (!d.Has(a)) continue;
                int dim = d.Dim[a];
                if (dim <= 2) m.SetUVs(ch, Enumerable.Range(0, n).Select(v => new Vector2(d.Get(a, v, 0), d.Get(a, v, 1))).ToList());
                else if (dim == 3) m.SetUVs(ch, Enumerable.Range(0, n).Select(v => new Vector3(d.Get(a, v, 0), d.Get(a, v, 1), d.Get(a, v, 2))).ToList());
                else m.SetUVs(ch, Enumerable.Range(0, n).Select(v => new Vector4(d.Get(a, v, 0), d.Get(a, v, 1), d.Get(a, v, 2), d.Get(a, v, 3))).ToList());
            }
            m.subMeshCount = d.SubMeshes.Count;
            for (int k = 0; k < d.SubMeshes.Count; k++) m.SetTriangles(d.SubMeshes[k], k, false);
            m.RecalculateBounds();
            return m;
        }

        static void Fail(Job j, string step, string reason) => Fail(j, step + ": " + reason);
        static void Fail(Job j, string error)
        {
            j.State = State.Failed;
            j.Error = error;
            Release(j);
        }

        /// The GraphicsBuffer wrappers of GetVertexBuffer / GetIndexBuffer are released (the mesh's own buffers stay).
        static void Release(Job j)
        {
            if (j.Vb != null) foreach (var b in j.Vb) try { b?.Dispose(); } catch { }
            try { j.Ib?.Dispose(); } catch { }
            j.Vb = new GraphicsBuffer[0]; j.Ib = null; j.Streams = new int[0];
        }
    }
}
