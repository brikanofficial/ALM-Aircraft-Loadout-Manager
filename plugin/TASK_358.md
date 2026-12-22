# TASK_358 - refresh the generator's base-game mesh cache after the 12-04 game update, rebuild, report

Plugin 3.4.13 + 456 sheets are installed (REPORT_355 / 356). REPORT_356 found that the generator's base-game mesh cache
(build/cache) was never refreshed after the game updated to 0.9.3 build 261204 (2026-12-04): the base F/A-18 pylons
changed, so the geometry facts of at least 5 base-F/A-18 sheets are stale (their splits still match).
TASK_352 work is parked in _mod_dev/ALM2/_wip_352_stopped: do not use it. Build/test only into $HOME/alm358/...; never
~/alm2build or plugin/dist; do not install. rm not permitted (move stale cache files to _mod_dev/ALM2/_to_delete/ or
key the cache by content hash). <= 180 s per call; full build in chunks.

1. Make the cache detect changed game data by itself (key entries by the source file's size + mtime or a content
   hash), so a game update can never leave stale geometry again; add a test.
2. Refresh every base-game entry whose source changed, rebuild all 456 sheets, confirm a second build is identical.
3. Report every sheet whose content changed and why (geometry facts, blocks added / removed, parts, splits),
   separating the game update's real changes from anything else. Keep the user's decisions so far (overrides.json).
4. Tests (generator + plugin, also with ALM2_STATIONS = new sheets) pass. REPORT_358.md + a concise reply.
