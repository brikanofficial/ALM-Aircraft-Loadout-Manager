# TASK_356 - split base-game parts whose mesh is not CPU-readable (GPU readback)

Plugin Game/PalletSplit.cs + Core/PartSplit.cs (+ the generator's split records). Do NOT touch LoadoutView.cs,
Editor.cs, Picking.cs, CloseUp.cs, InternalStoresWindow.cs (TASK_355 works there at the same time). Plugin 3.4.12 is
installed. TASK_352 work parked in _mod_dev/ALM2/_wip_352_stopped: do not use it. Build/test only into
$HOME/alm356/...; never ~/alm2build or plugin/dist; do not install. rm not permitted; <= 180 s per call; generator
build in chunks. Read REPORT_350.md / REPORT_353.md (side split, readable / donor, the 113 parts that stay whole).

User (2026-12-05 13:54): "Locked base-game models: try the graphics-card readback idea".
The game is Unity 6000.0.85f2. 113 split candidates stay whole because the base game keeps no CPU copy of their mesh
(isReadable false) and no readable identical donor exists.
1. Generator: write the split records for those parts too (halves, centres, sizes, piece counts as for readable
   ones) with `readable: false` and a flag the plugin uses to try a GPU readback (optional fields; revision stays).
2. Plugin: for such a part, rebuild a readable copy of the mesh from the GPU before splitting: Mesh.GetVertexBuffer /
   GetIndexBuffer (GraphicsBuffer), vertex layout from GetVertexAttributes / GetVertexBufferStride /
   GetVertexAttributeOffset / indexFormat / GetSubMesh, then AsyncGPUReadback.Request(GraphicsBuffer) or
   GraphicsBuffer.GetData; try the strategies that can work without changing the mesh's buffer targets (a non-
   readable mesh cannot be re-uploaded). Decode positions, normals, tangents, UVs, colours as present, build the
   new Mesh, cache it per source mesh, then run the existing side split. Asynchronous is fine: show the part whole
   until the halves are ready. Every step guarded: on any failure the part stays whole and the log says which step
   failed ("GPU readback: <step>: <reason>"); never break the aircraft's appearance.
3. A log summary per aircraft at spawn: parts split from CPU / donor / GPU readback / left whole (with reason), so the
   user can test in game.
4. Tests for the decoding (vertex layouts, 16/32-bit indices, submeshes) with synthetic buffers; existing tests pass.

## Output
Sheets in build/stations (manifest; only split-record additions), REPORT_356.md: what changed, which of the 113
parts get GPU records, what the user should look for in the log, risks.
