# TASK_357 - bomb bay review: research per aircraft / nation + renders of every bay clash (no sheet changes)

Read-only on the project: produce review material, change no sheets or code (TASK_355 / 356 run at the same time).
Plugin 3.4.12 sheets are installed (Sea Power_Data/StreamingAssets/Aircraft Loadout Manager/stations, 457).
REPORT_354.md lists the bay clash results: 22 aircraft got bay blocks (J-35, CP-140 late / early, Su-27KM, F-35C,
Ka-25, CP-107, B-52G, P-8, Y-8/9FQ ...). Work in $HOME/alm357/ and write the deliverables to
_mod_dev/ALM2/review/bays/ (new folder). Use the generator's geometry (alm2 geo / check build_instances, as in
REPORT_354's `bays` step) from a COPY of the alm2 package (cp -r alm2 $HOME/alm357/snap/) so concurrent edits do not
affect you. rm not permitted; <= 180 s per call.

User (2026-12-05 13:54): "Bay clash checks: research weapon types and amount that could be carried, certified and
tested, on a per nation basis (domestic production, import rules). Could be a limitation of the bomb bay model being
overly simplified. Then manual review for each and every bomb bay that had a clash detected that i can look at."

For EACH aircraft (sheet) with a bay clash:
1. Research (web search / fetch; cite every source with its URL): the real aircraft's internal bay - which weapon
   types and how many were carried in service, certified / cleared, or only tested, for the operator nation of this
   sheet (and its variants), noting domestic vs imported weapons and export / import limits where relevant. Say
   plainly when sources are thin or disagree.
2. The game model: the mod / base layer, bay positions (ALM short names B1..), what stores each position offers,
   the stock loadouts' bay loads, and every clashing pair (stores, positions, contact count / depth).
3. Renders (PNG, dark background like _mod_dev/ALM2/_mock_icons/span_fa18d.png): the bay from below and from the side
   with positions labelled, and one image per clashing group showing the two stores and the contact points; keep
   the number of images readable (group pairs that share a cause).
4. Assessment per clash: real-world conflict, modelling simplification (positions placed too close, oversized
   store models, positions reused for different stores), or unclear - with a recommendation: keep block / lift with
   a reason / user decision.
Deliverables: review/bays/REVIEW_BAYS.md (one section per aircraft: research summary with sources, model facts,
image file names, assessment table), review/bays/img/*.png, review/bays/decisions.json ({aircraft: [{pair, verdict,
reason, sources}]}) for the user to confirm.
