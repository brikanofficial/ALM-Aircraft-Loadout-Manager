# TASK_361 - rack research in the operators' own languages, then rebuild

Plugin 3.5.1 + 456 sheets installed (REPORT_359.md, research/RACK_RESEARCH.md, research/rack_research.json from
TASK_360). User (2026-12-05 21:13): "no foreign sources? use your translation skills". TASK_360 used mostly English
sources and marked many values "assumed" (152 pylon entries on 53 aircraft) - thin for Chinese racks, J-8 / J-11B /
J-16 / SH-5, Chile, CF-18, Argentine racks; the JASDF F-1 and Mirage 5 models draw a different rack than the research
names, so nothing beyond stock is generated there.
User also confirmed: the F-4E keeps the MAU-12 external adapter for TERs with or without AIM-9s (current behaviour).

1. Re-research every "assumed" entry and every rack the research could not confirm, searching in the operator's own
   language and translating: Japanese (JASDF F-1, 三菱F-1 / 爆弾架 / 多連装 / 投下架), French (Mirage III / 5 / F1 /
   2000, Super Etendard, Rafale: lance-bombes, bipode, Alkan, tandem, charges sous voilure), Spanish (Argentina:
   A-4P/Q/AR, Mirage III / 5 / Dagger / Finger, Pucara, C-130 bombing in 1982; Chile: Mirage 50 / Pantera, A-37,
   F-5; Spain: F-4C, EF-18, AV-8B: lanzabombas, portabombas múltiple, soporte triple), Chinese (J-8, J-11B, J-15/T,
   J-16, SH-5, H-6, JH-7, Q-5: 多联装挂架, 三联装, 炸弹挂架, 挂点载荷), Russian (MBD2 / MBD3-U6, БДЗ, МБД, нагрузка на
   узел подвески), Hebrew for the IAF Kurnass / Dagger racks where useful, others as the inventory needs (Portuguese,
   Italian, German, Korean ...). Open every page you cite; record the language and a short English translation of
   the passage you rely on. Prefer manuals, official / defence-ministry and museum pages, then serious periodicals.
2. Update research/rack_research.json (same schema; add per entry "language" and "translation" for non-English
   sources; keep "assumed" only where still unsourced) and research/RACK_RESEARCH.md (what changed, with sources).
   Map the research's rack names to the racks the game models actually draw (e.g. a French carrier vs a TER part),
   so the F-1 / Mirage 5 cases resolve where the facts allow.
3. Rebuild the sheets with the existing TASK_359 code (no behaviour change unless the research needs a new rule -
   then document it), test (generator + plugin, also with ALM2_STATIONS = new sheets). Build/test only into
   $HOME/alm361/...; never ~/alm2build or plugin/dist; do not install. rm not permitted; <= 180 s per call; full build
   in chunks. TASK_352 WIP in _wip_352_stopped is obsolete.
REPORT_361.md + a concise reply: entries confirmed / changed / still assumed (by language), options added / removed,
sheets changed, test results, open questions.
