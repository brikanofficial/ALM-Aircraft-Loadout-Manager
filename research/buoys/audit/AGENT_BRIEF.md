# Sonobuoy family audit (Aircraft Loadout Manager, Sea Power) - brief for each research agent

Brikan's rules (2026-12-11):
- An unlettered designation (SSQ-53, RGB-16, HQS-12, SKF-15) usually names a FAMILY. Lettered ones (SSQ-53A, SSQ-53B ...) are
  specific variants. ALM must use specific variants wherever possible.
- Corrections are made on ALM's side only: ALM makes its own store that points at an existing game or mod file
  (`#!alias ammunition/<file>.ini`) and overrides name/dates/specs. Never edit another mod's files.
- Stock (base game) buoy stores should not be offered when a valid replacement exists. Even when a stock store fits the
  first model of a family, ALM makes its own store for it.
- Stock premade loadouts are never touched.

Your input: /home/claude/buoys/audit/in_<ID>.json - per family: our master-list row, our catalog entry, the variants we already
know (`catalog_variants_already_known`), the game stores of that family with their file values (name, source mod, file year,
mass, life in seconds, sonar depth in feet), and which aircraft get each store and from which year.

For EACH family:
1. Decide what the unlettered name is: "family name only", "first model (also the family name)", or "single model, no variants known".
2. List every variant (lettered or otherwise) with its in-service year (first deliveries or introduction), what differs, and sources.
   Start from what we already know; search only to fill gaps (missing variants, years, first-model identity).
3. For each game store of the family, say which specific variant its name, file year and specs best match, and how sure you are.
4. Propose the ALM stores needed so aircraft get specific variants: one per variant that aircraft would carry. For each: variant
   designation, store id `alm_<designation in lower case without AN/>` (e.g. alm_ssq-53a), display name as the game writes it
   (US: "AN/SSQ-53A"; others as their own system: "RGB-16", "HQS-13B", "SKF-15"), which existing store file it should alias
   (the closest match), and only the values to override that are SOURCED (FOCDate year, mass kg, life h, depth m). Unsourced
   values stay as the aliased file has them.
5. Say what the master-list row should become: keep, rename to <variant>, or split into <variants>.

Research rules (Brikan's standing instructions):
- Use foreign-language sources, not only English: Russian for RGB, Chinese for SKF/SQ, Japanese for HQS, plus any other
  language that fits (German, French, Spanish, Italian, Korean ...). Quote the original and give an English translation.
- Slow down: run `sleep 25` (20-30 s) in Bash between web searches and fetches. Retry a failed search or fetch up to 3 times
  with a wait between tries. A failed search is "search failed", never a finding that something does not exist.
- If a site blocks automated fetching, do not dismiss it: list its URL under "blocked_sites" (Brikan can open it in his browser).
- Every year and every spec needs a source URL and a short quote (25 words or fewer). No source = "status": "lead".
- US English in everything you write.

Output: write a JSON list to /home/claude/buoys/audit/out_<ID>.json, one object per family:
{"family": "SSQ-53", "unlettered_is": "...", "first_model": {"designation", "service_year", "end_year", "basis", "sources": [...]},
 "variants": [{"designation", "service_year", "end_year", "what_differs", "status": "sourced|lead", "sources": [{"url", "quote", "language", "translation"}]}],
 "store_matches": [{"store", "best_match", "why", "confidence": "high|medium|low"}],
 "proposed_alm_stores": [{"variant", "store_id", "name", "nick", "alias_of", "set": {"FOCDate": y, "Mass_kg": m, "Life_h": h, "Depth_m": [..]}, "sources": [...]}],
 "master_row": "keep | rename to X | split into X, Y", "blocked_sites": [], "notes": "..."}
Write the file as you go (after each family) so nothing is lost if you stop early. Final reply: 120 words or fewer (counts, and
anything Brikan must decide).
