TER-9/A v5, LIGHTER mesh (Dec 22 2026, about 10:00 UTC). Brikan 09:44 UTC: "optimize".
  v5-lighter\ter9a-v5-lighter-game-ready.zip   md5 1b87802916f880e3c247a19c1c2e5dd3, unzipped in v5-lighter\game-ready\
  v5-lighter\FORMAT_NOTES.md                   notes and station table (same stations as the full mesh)
  v5-lighter\ter9a_full_vs_lighter.png         full (left) and lighter (right) side by side
11,731 triangles instead of 16,867 (30% fewer). Same outline, same pivot (rail top), same stations, and the three textures are byte-identical to v5\.
Cut: segments on small round parts, corner rounding on hook frames and sway brace arms, bevels on bolt heads and hooks, hook frame back faces buried in the unit plates, the four empty lug seats on the rail top (against the pylon, never visible).
Untouched: nose, tail cone, spine, adapters, unit plates, belly fairing.
Rebuild: TER_LITE=1 python3 build.py v5-lighter tex ; python3 -I mknotes5.py v5-lighter
Not handed to the builder. Which mesh goes in game is Brikan's choice (card posted).
