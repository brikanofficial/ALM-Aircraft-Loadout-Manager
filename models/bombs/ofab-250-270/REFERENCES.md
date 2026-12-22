# References used for the OFAB-250-270 model (Dec 20 2026)
Full research table with all figures and sources: `research/models-to-make/ofab-250-270/RESEARCH.md` (project files), copies of the pictures in its `refs/`.

| what | source | used for |
|---|---|---|
| length 1,456 mm, diameter 325, fin span 410, mass 268 kg, CG 545 mm, lugs 250 mm, fuzes | Yugoimport data sheet https://www.yugoimport.com/sites/default/files/documents/2022-10/OFAB%20250-270.pdf ; arconconsult.net; globalsecurity.org; airwar.ru; pl.wikipedia | all dimensions |
| silhouette, nose / lip / cone profile, big and small fins, outer ring, paint colour | Yugoimport brochure photo (new production, grey), measured at 2.54 mm/px | profile table in `layout.json`, silhouette check (within 2 px) |
| two rings (inner + outer), fins "+" and "x", black museum paint | Wikimedia Commons File:Ofab-250-70.jpg (viewed only, nothing copied) | tail layout |
| eight fins, two rings | Libya ammunition identification guide pp. 31-32; CAT-UXO; CIT | tail layout |
| grey enamel, two blue rings = HE-fragmentation, stencil rules | MVD Russia 2023 textbook "Маркировка и укупорка авиабомб", table 1 (lib.sibli.ru/elib/0082904.pdf) | paint and markings |
| mesh / material / texture conventions, 1 unit = 67.2 m, objcheck winding rule | ALM2 `FORMAT.md`, `alm2/objcheck.py`, `models/racks/bru33.zip` (FORMAT_NOTES.md, compose.py), base wp_fab-250 mesh | file format |
