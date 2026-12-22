TER-9/A v5, OPTIMIZED version (Dec 22 2026, about 10:10 UTC). Brikan 09:58 UTC: "B+C" on the card
(B = "Cut further, near 8,000", C = "Also halve textures to 2048").
  v5-optimized\ter9a-v5-optimized-game-ready.zip   md5 0f1f3359919eb6a8ecd496c6189576ca, unzipped in v5-optimized\game-ready\
  v5-optimized\FORMAT_NOTES.md                     notes and station table (same stations as the full mesh)
  v5-optimized\ter9a_three_versions.png            full, lighter and optimized side by side
8,395 triangles (full 16,867, lighter 11,731) and 2048 x 2048 textures (full and lighter 4096). Same outline, pivot (rail top) and stations.
I stopped at 8,395: the next cuts would flatten the sway brace arms or square off the hook frames.
Rebuild: TER_LITE=2 TER_TEX=2048 python3 build.py v5-optimized tex ; python3 -I mknotes5.py v5-optimized
APPROVED by Brikan 10:10 UTC and handed to the builder. Full (v5\) and lighter (v5-lighter\) are spares.
