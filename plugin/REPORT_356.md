# REPORT_356: GPU read-back split of unreadable base-game parts (+ S-61T unarmed, F-16C Blk 40 dropped)

State: done. Nothing installed, plugin/dist untouched, TASK_352 work not used. LoadoutView / Editor / Picking / CloseUp /
InternalStoresWindow not touched.

- **Sheets:** `_mod_dev/ALM2/build/stations`, 456 sheets, revision 10 (optional fields only).
  - Manifest (`LC_ALL=C sha256sum *.json | sha256sum`): `e9083a66cd8d53e8f3d701c6fdc2453d923faacb2feed148c0def7b0d1130d6f`.
  - A second full build gives the same manifest.
  - Baselines in the device home: `~/alm356/stations_before` (= 0d587355, the installed set), `~/alm356/build_before`, `~/alm356/stations_after`.
- **DLL:** `~/alm356/bin/AircraftLoadoutManager.dll`, sha256 `9d895039a950d763d6d39f7282116cfdb5bded461b63a8fc46b0ed129bd8a659`.
  - 0 warnings, version not bumped (still 3.4.12): the lead integrates.
  - It was built while TASK_355 was editing its UI files, so it holds their state at build time.
- **Tests:**
  - Generator: 142 OK. `tests/test_gpu_unarmed_356.py` is new; `test_side_split_auto` and `test_bays_354` were adapted.
  - Plugin xUnit: 234 OK on build/stations and on the installed sheets. `tests/GpuDecodeTests.cs` is new (12 tests); the total
    includes TASK_355's tests as they stood.

## A. GPU read-back (plugin)

**What it does.** A split part whose sheet record says `gpu_readback` gets a readable copy of its mesh from the graphics card. The
copy is used only when the base game keeps no CPU copy of the mesh (`isReadable` false) and no donor mesh fits. The plugin then
splits that copy with the existing side split (`Islands.Find` / `MatchSides`).

How it works:
- It runs **asynchronously**. The part shows whole, as before, until both halves are ready. That normally takes 1-3 frames.
- **One job per source mesh**, shared by every aircraft that uses the mesh. The rebuilt mesh is cached.
- The mesh's own buffers are only read and never changed. An unreadable mesh cannot be uploaded again, so its buffer targets are
  left alone.

Files:
- `src/Core/MeshDecode.cs` (new, no Unity types): layout check, decoding, index and sub-mesh handling, bounds check.
- `src/Game/GpuReadback.cs` (new): the read-back job.
- `src/Game/PalletSplit.cs`: the GPU path, sub-meshes, all UV channels, and the summary line.
- `src/Core/PartSplit.cs`: the `gpu_readback` flag and `SplitSummary`.

**API calls used.** All were checked in `~/clm/refs/UnityEngine.CoreModule.dll` (Unity 6000.0.85f2) with ilspycmd.
- Layout:
  - `Mesh.GetVertexAttributes()`, `GetVertexAttributeOffset(attr)`, `GetVertexBufferStride(stream)`
  - `vertexBufferCount`, `vertexCount`, `indexFormat`
  - `subMeshCount`, `GetSubMesh(k)` (indexStart, indexCount, baseVertex, topology)
  - `bounds`
- Buffers: `Mesh.GetVertexBuffer(stream)` and `Mesh.GetIndexBuffer()`. These give GraphicsBuffer wrappers, which are disposed after use.
- Read-back strategies, tried in this order:
  1. `AsyncGPUReadback.Request(GraphicsBuffer)`, polled once per frame. It needs `SystemInfo.supportsAsyncGPUReadback`.
  2. If the request errors, gives no answer within 5 s (and at least 30 frames), or returns only zeros: `GraphicsBuffer.GetData(byte[])`.
  3. Only when the buffer already has the `CopySource` target: `Graphics.CopyBuffer` into a temporary Raw buffer, then `GetData` on that.
- Decoding:
  - All 12 `VertexAttributeFormat`s: Float32, Float16, UNorm/SNorm 8/16, UInt/SInt 8/16/32.
  - Any number of streams, 16- or 32-bit indices, several sub-meshes with indexStart / baseVertex.
  - Positions, normals, tangents, colours and UV0-7 (each UV channel keeps its dimension) are copied into a new readable `Mesh`.
- Real layouts of the 85 affected meshes in resources.assets:
  - 48 are all Float32 (some with UNorm8 colour).
  - 37 are vertex-compressed: Float16 normal, tangent and UV0, padded to 4 components.
  - All have one stream, one triangle sub-mesh and 16-bit indices.

**What can fail, and the fallback.** Every step is guarded. On any failure the part stays whole: its renderer is never switched
off. The plugin logs `GPU readback: <step>: <reason>` once per mesh.

| step | when it fails |
|---|---|
| `layout` | an attribute does not fit the stride, there is no position, or the format is unknown |
| `sub-mesh` | a sub-mesh is not triangles |
| `vertex buffer` / `index buffer` | the call returns null, or the buffer is smaller than vertices x stride (the reason names the buffer targets) |
| `readback` | all three strategies failed (the reason names each failure) |
| `decode` / `indices` | the data is short, a position is not a number, or an index is out of range |
| `verify` | the decoded box differs from `Mesh.bounds` by more than 0.1 %, which catches read-backs that return other data |
| `build mesh` | building the new mesh throws |

After a successful read-back, the existing island match can still refuse ("has N islands that do not match ... (geometry from GPU
readback)").

Sub-meshes are now kept for every split, CPU and donor included. Before, a part with more than one sub-mesh was left whole. Each
half gets the same sub-mesh count and the part's materials.

**Tested against real data (optional test).** The test is `GpuDecodeTests.Real_layout_fixtures`, run with
`ALM356_REALMESH=~/alm356/realmesh`. The fixtures were made from the asset by `~/alm356/fixtures.py`.
- For each of the 85 meshes it takes the asset's own vertex and index bytes, which are what Unity uploads, and the layout as stored.
- It checks that they decode, that positions equal UnityPy's to within 1e-5, and that they pass the bounds check.
- It checks that all **145 LOD uses** match their sheet halves through `MatchSides`.
- What this cannot test here is whether the game's driver hands those bytes back. That is the in-game test below.

## Generator: split records for the 113 (+1)
- `build._side_split_into_sheet` no longer stops at "not CPU-readable, no donor".
  - When the other four conditions hold, the record is written as for readable parts (halves, centres, sizes, triangles, pieces),
    with `readable` false, `donor` null and `"gpu_readback": true`.
  - The `split_not_applied` note for the part goes away.
  - `parts_check.split_sides` gets its entry. All 114 were checked: own stores carried by their own half, nothing touching the other half.
- **The check and the contacts keep treating these parts as whole.** `split.sheet_side_parts` leaves them out, so their signatures
  and cached results are unchanged.
  - A whole part covers both halves, so nothing is missed if the read-back fails in game.
  - `contacts.part_rows` now filters by split kind (otherwise a re-run would have dropped them).
- **Result: all 113 get records, plus gre_f-4e `MAU-12_LAU-7` (114 parts on 67 sheets).**
  - These 67 sheets changed only by split additions: `parts[].split`, the removed note, and `parts_check.split_sides`.
  - Nothing else differs on any other sheet.
  - Side-split parts are now 824 on 255 sheets.

Parts with a GPU record (2 LODs where marked):
ara_a-4p `Inner_Pylons` (2); ara_a-4q `Inner_Pylons` (2); ara_dagger `Inner_Pylons` (2), `Outer_Pylons` (2); ara_p-95 `Pylons_Inner` (2), `Pylons_Outer` (2); ch_canberra `Pylons`; ch_f-5e `Inner_Pylons`, `Outer_Pylons`; ch_mirage_v_pantera / ch_mirage_vc / ch_mirage_vfc `Inner_Pylons` (2), `Outer_Pylons` (2); fab_c-95 `Pylons_Inner` (2), `Pylons_Outer` (2); fr_alouette_ii `Pylons`, `Pylons_AS12`; fr_alouette_iii `Pylons`, `Pylons_AS11`, `Pylons_AS12`, `Pylons_Torpedoes`; fr_f1a `Inner_Pylons`, `Outer_Pylons`; fr_f1c / fr_f1e / spa_f1e `Inner_Missile_Pylons`, `Inner_Pylons`, `Outer_Pylons`; fr_h700 `Pylons`; fr_mirage_iii `Inner_Pylons`, `Outer_Pylons`; fr_super_etendard `Inner_Pylons` (2), `Outer_Pylons` (2); gre_f-4e, jasdf_f-4ej, rok_f4e, usaf_f-4e `MAU-12_LAU-7`; iriaf_ah-1j `Pylons`, `Rails`; jasdf_f-1 `Outer_Pylons`; jasdf_t-2 `Outer_Pylons`; jmsdf_ps-1 `Pylons`, `Torpedo_pods`; pla_q-5 `Inner_Pylons`, `Outer_Pylons` (2); pla_q-5a `Fuselage_Pylons` (2), `Outer_Pylons` (2); plan_sh-5 `Pylons`; raaf_fa-18a, raaf_fa-18a_2011, rcaf_cf-18, rcaf_ef-188b, usn_fa-18a `Inner_Wing_Pylon` (2), `Outer_Wing_Pylon` (2); raaf_n22 / raaf_searchmaster_b / raaf_searchmaster_l `Pylons_Inner`, `Pylons_Outer`; raf_gr1, raf_gr3, rn_frs1, spa_av-8a, usmc_av-8a `IRM_Rails`; raf_scout_ah1, rn_wasp_has1 `Pylons`, `Pylons_AS12`; ran_a-4g `Inner_Pylons`, `Outer_Pylons`; rn_canberra `Pylons`; rn_lynx_has2 `Outer_Rack`; rn_nimrod_mr2 `Pylons`; rn_wessex_has3 `Torpedo_pylons`; rn_wessex_hu5 `AS11_Inner_Pylons`, `AS11_Outer_Pylons`, `GunsPlatforms`, `Rocketpods_Pylons`; rok_f5e, usaf_f-5e, spa_f1c, spa_mirage_iii, wp_mig-28 `Inner_Pylons`, `Outer_Pylons`; spa_ah-1g `Pylons`; usaf_b-52d `Pylons`; usaf_c-130 `Pylons` (2); usaf_f-5a `Inner_Pylons`, `IRM_Rails` (2), `Outer_Pylons`; usmc_ah-1t `Pylons`, `Rails`; wp_ka-29 `Pylons`; wp_mi-14 `Pylons`; wp_su-15 `P-62-I_Rails`, `PD-62_Inner_Pylons`; wp_su-24a / wp_su-24km / wp_su-24m `AKU58`.

## What to look for in the log (custom loadout, picks not identical to the base stock loadout)
Good aircraft to try: fr_f1c (3 parts), usn_fa-18a, rn_wessex_hu5 (4 parts), wp_su-24m, usaf_f-5e. Load one wing only: after a
frame or two only that wing's pylon shows. Load both wings: both show.

1. Info, once per mesh:
   `<aircraft>: <mesh> rebuilt from the graphics card (<V> vertices, <T> triangles, 16-bit indices, 1 sub-mesh(es), Position:Float32x3@0+0 ... stride <n>, via AsyncGPUReadback).`
   The text after "via" says which strategy worked, for example `GraphicsBuffer.GetData after AsyncGPUReadback failed (...)`.
2. Info: `<aircraft>: <mesh> split into 2 halves (<k> islands: L, R) from the GPU read-back`
3. Warning, on failure: `<aircraft>: <mesh> GPU readback: <step>: <reason> - the part stays whole.` Please send these lines: they
   name the step that failed.
4. Info, one line per aircraft and loadout (identical lines only once):
   `Split parts of <aircraft> (loadout "<name>"): CPU a, donor b, GPU readback c, whole d | whole: <part> (<reason>); ... | split: <part> <kind>; ...`

## Risks
- **The in-game read-back is untested.** Some drivers may refuse a read-back from a mesh vertex or index buffer without the
  Raw/Structured target. The fallbacks cover that, and the `verify` step catches zero or foreign data. The worst case is a whole
  part plus a log line.
- The synchronous `GetData` fallback stalls the GPU for one frame per mesh, once per session.
- **Stale F/A-18 geometry (finding, not fixed).** `build/cache/mesh/base2_*.npz` (the base-game prefab cache) has no
  resources.assets stamp.
  - The 2026-12-04 game update changed `usn_fa-18_inner_pylon` / `usn_fa-18_outter_pylon`: 192 -> 416 triangles (LOD0) and 360 (LOD1).
  - The cache is from 12-02. The records and every geometry step of the 5 base-F/A-18 sheets (raaf_fa-18a, raaf_fa-18a_2011,
    rcaf_cf-18, rcaf_ef-188b, usn_fa-18a) use the old pylons.
  - The split still matches the current mesh: 1 island per side, centres within tolerance (fixture test).
  - Fix later: move the F/A-18 npz out of the cache and re-run parts / check / contacts for those 5 sheets. Better, stamp the cache.
  - The other 81 meshes equal the cache.
- An older plugin (3.4.12) leaves these parts whole: the same as today.

## B. User decisions of 2026-12-05 14:00 (separate from the read-back)
1. **ara_s-61t is unarmed.** New `overrides.json` kind `unarmed` (`build.apply_unarmed`, FORMAT 1b), with reason and reviewed.
   - The 4 pylon stations stay, with Empty only.
   - Dropped: the sonobuoy chute (W1S3) with its pool, the families, the airframe rows, every part condition naming a removed option,
     and the presets Default, ASW, ASWKiller, ASWHunter and AntiSurface.
   - Presets left: `Empty` (no "Unarmed (SAR)" preset was needed; it is added only when no empty preset exists).
   - Conflicts: none.
   - A note `unarmed` says why. `stations_hash` was recomputed: saved custom S-61T loadouts with stores no longer match.
   - Fuel and weights are unchanged.
   - Mirror completion skips every target of an unarmed aircraft. The S-61T `mirror_exclude` entry was removed as superseded.
   - The game's own stock loadouts remain selectable outside ALM.
2. **usaf_f-16c_blk40 is dropped.** New kind `exclude` (reason "user: dropped, model missing in every mod").
   - `build.run` writes no sheet. It moved the old one to `build/excluded/usaf_f-16c_blk40.json`, not deleted.
   - `stations_index.json` lists the aircraft with `excluded`.
   - No test or validation expects the aircraft. A test now checks that it is absent.
   - **The installed copy in the game's stations folder still has to be moved out at integration.**

## Files
- Generator: `alm2/build.py`, `alm2/split.py`, `alm2/contacts.py`, `alm2/mirror.py`, `overrides.json`, `tests/test_gpu_unarmed_356.py`
  (new), `tests/test_side_split_auto.py`, `tests/test_bays_354.py`.
- Docs: FORMAT.md (new section 1b, 2a, 5 side split / condition (5), 8), PROGRESS.md.
- Plugin: `src/Core/MeshDecode.cs` (new), `src/Game/GpuReadback.cs` (new), `src/Game/PalletSplit.cs`, `src/Core/PartSplit.cs`,
  `tests/GpuDecodeTests.cs` (new).
- Originals: `~/alm356/orig`.
