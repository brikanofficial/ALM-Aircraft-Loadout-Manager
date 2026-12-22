# PROGRESS (aviationsmilitaires research)
Live site is NOT to be contacted (unreachable). Everything now goes through the Internet Archive.
Done:
- _scripts/qterms.py + cand.py: offline slug matching of 251 variants (variants.json) against index_wayback.txt.
- _scripts/picks.py: my judged picks per variant index (exact page ids vs sibling/family fallback) + NF (not_found without fetch: fictional / not in archive index).
- _scripts/wbfetch.py: sequential (2 s spacing, no threads) archive fetcher, cache _cache/wb_<id>.html, failures _cache/wb_<id>.fail. Resumable: just rerun `nohup python3 -I _scripts/wbfetch.py > _fetch.log &`.
Next: build.py parses cached pages -> found.csv / partial.csv / not_found.csv.
Counts: pending.
