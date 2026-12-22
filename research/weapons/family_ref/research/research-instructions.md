# Research instructions (ALM weapon reference, Task 9)

You research military aircraft weapons and stores for a Sea Power game-mod reference. You do NOT edit any spreadsheet; you write one TSV results file (and a blocked-URL list if needed).

## Your input
A chunk file `research/chunks/chunk_NN.tsv` (columns: kind, category, family, designation, country, stores, workbook). Two kinds of line:
- `designer_dates`: find the DESIGNER country's own dates for that exact designation: IOC = its first delivery to the designer's own forces; FOC; first test if known. `country` is the designer.
- `operators`: find every country with sourced real-world use of that exact designation (the row's own country included if it used it). `country` is the master row's country. Fuel tanks lines (blank family/workbook): operators are the countries whose aircraft carried that tank in service.

## Rules (binding, from the project owner)
- Dates: IOC = introduction to service, i.e. the first delivery, whenever available. The test date is second best, only for weapons that never got past testing. The announcement date is third, only when nothing else exists. FOC must always be set (if no FOC is found: FOC = IOC + 2, and say so in date_basis). Never tie a weapon's date to its airframe's entry-into-service date: each weapon/store is dated from its own delivery record. Fuel tanks are the exception: they keep their aircraft's dates, so for fuel-tank lines give operators only, no dates.
- Variants: an unlettered designation is a family; lettered/modded designations (SSQ-53D, AIM-9P-3, Soviet/Russian M and K suffixes) are separate variants. Research the exact designation on the line.
- Designer dates: a designer_dates line's IOC must be the designer country's OWN forces' first delivery. If the designer never fielded that variant (an export-only version, another country's conversion), write no line and explain it in your final message.
- Exact variant: an operators line needs evidence for that exact variant. A source that names only the family (e.g. "LS-6" for LS-6/250) does not count: leave it out and mention it.
- Aircraft use only: count use on aircraft or by air forces/naval aviation. A surface- or ship-launched use of the same store does not count here (mention it in your final message instead). A test program alone is not service use.
- Operators: any sourced use counts (delivery, service entry, documented carriage or firing, photo, press report). A licensor, supplier, test site or a planned purchase does not count. A mod giving it to a country's aircraft never counts.
- Confidence: delivery or official record = High; press or manufacturer statement = Medium; photo or forum report = Low.
- Codes: ISO 3166-1 alpha-3. Soviet Union = SUN for use before 1992, RUS from 1992; East Germany DDR, Czechoslovakia CSK, Yugoslavia YUG.
- Sources: use foreign-language sources too (Russian, Chinese, Japanese, Swedish, German, French, Italian, Spanish…), not only English. SIPRI: use ONLY the local file /mnt/user-data/uploads/c27b6a5c-trade-register.csv (do not query sipri.org). Every result line needs a real source (URL or named document) — no source, no line.
- Pacing: wait at least 5 seconds between requests to the same host and keep overall to about one request every 2 seconds.
- Bot blocks: if a site blocks automated access (Cloudflare, CAPTCHA, 403/429), NEVER try to get around it. Write its full URL and what you wanted from it to `research/results/chunk_NN_blocked.txt` (one line each) and move on.
- Do not guess. If you find nothing, write no result line for it and list it under "not found" in your final message.

## Your output
`research/results/chunk_NN.tsv`, tab-separated, header exactly:
kind	family	designation	stores	operator_code	operator_country	local_designation	ioc	foc	first_test	confidence	date_basis	sources
- Copy kind, family, designation and stores from the chunk line (stores verbatim, " | " separated as in the chunk).
- designer_dates: one line, operator_code = designer's code; ioc and foc required (years, 4 digits); first_test optional.
- operators: one line per operator country; ioc/foc/first_test are that country's own years if found, else blank; local_designation if that country used its own name for it.
- date_basis: one short phrase (e.g. "first delivery 1987; FOC = IOC + 2"); sources: URLs or named documents separated by " ; ".
- Plain text only; no tabs or line breaks inside a cell.

## Final message (under 15 lines)
Lines researched, result lines written (by kind), not found (list designations), blocked URLs count, and the 3 results you are least sure about.
