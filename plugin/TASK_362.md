# TASK_362 - Google AI pass on the still-assumed racks + J-11 single FAB-500 check

Context: read plugin/REPORT_361.md and plugin/TASK_361.md first (same conventions: research/rack_research.json schema with language/translation/draw_as, RACK_RESEARCH.md, rackrules.py/counts.py, build into ~/alm362, never install, never touch plugin/dist, ~/alm2build or the installed mod).

User decisions (2026-12-05 22:28) - record them in rack_research.json notes as "user decision 2026-12-05", no rule change:
1. Chilean Mirage 50: keep the French RPK 4-bomb rack stand-in.
2. A-4Q: keep the centreline TER as a listed (pickable) rack.
3. J-11 FAB-500 x1 on the twin holder is accepted, BUT the user asked whether we checked that the pylon could not hang a FAB-500 directly / whether the attachment is compatible. Check it:
   - Which real Su-27SK / J-11 hardpoints are the sheet's W1S5 / W1S6 (and which stations already carry a single FAB-500 directly in stock: W1S1-W1S4)?
   - Do those real hardpoints use a beam holder (BD3-USK or similar) that takes a FAB-500 directly, or only via the MBD3-U2T twin? Is the FAB-500 (M-54 / M-62) suspension compatible with each?
   - If real-world direct carriage is sourced AND the model can draw it without floating, switch the x1 there to direct (single "direct"); otherwise keep x1 on the twin and record why (source / geometry).
4. Everything still "assumed" (89 entries, 30 aircraft; priority: Chinese H-6 / J-16 / J-15T / J-11B, RAAF, Italian AV-8B+, Chile wings, Argentine wings): run Google searches with Google AI (AI Mode / AI Overview) in the built-in browser, in the operator's language (Chinese, Italian, Spanish, English) and in English.

Rules:
- Load the anthropic-skills:built-in-browser skill before the first browser step. Use the built-in browser (user's preferred). If it cannot be reached, try Claude in Chrome; if neither is available, STOP and report - do not substitute another search tool for this pass.
- A Google AI answer is a lead, not a source: open the pages it cites (or that the plain Google results give) and cite those pages, with language + translation, as in TASK_361. Change a rule only when an opened page backs it.
- Where only the AI answer says something (no page found), record it under a new "ai_lead" field (query, language, answer gist, date) and leave the status "assumed"; list these in the report for the user to decide.
- Do not sign in to anything, do not accept anything beyond Google's own cookie banner, no purchases/forms.
- Stock options, presets and stations_hash must stay unchanged; unaffected aircraft must not change.
- Tests: generator (ALM2_BUILD=~/alm362/build) and plugin (no sheets / new sheets / installed sheets) must pass.

Deliver: plugin/REPORT_362.md (confirmed / changed / ai_lead-only / still assumed, J-11 answer with sources), ~/alm362/build/stations, ~/alm362/CHANGES.txt. Keep a progress note in REPORT_362.md as you go (usage limits).
