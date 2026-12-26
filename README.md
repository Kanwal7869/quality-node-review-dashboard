# Quality Node Review Dashboard

Same **UX as the Mala Yachts content hub**: burgundy sidebar, card grid, floating **+** to add Google Docs/Sheets, paste links.

**Live:** https://kanwal7869.github.io/quality-node-review-dashboard/

- **Review queue** — 34 pre-loaded Quality Node Google Docs  
- **Sheets & links** — add trackers and reference URLs  
- **My notes & research** on each doc card (saved in browser)
- **Pre-filled research seeds** — all **34** docs share tabs: Overview, UAE keywords, Global keywords, UAE competitors, Global competitors, **Cloud important research**, My manual search. Pre-filled reference on top; editor below each tab.
- **Cloud links** — edit `data/cloud-research.json` (`global` + per-doc `docs` keys like `awaiting-review-row-17`), then run `python scripts/generate_note_seeds.py` and `python _build_hub.py`.
- Edit topic data in `scripts/generate_note_seeds.py` (sourced UAE volumes where cited), then rebuild.

Regenerate seeds + hub:

```bash
python scripts/generate_note_seeds.py
python _build_hub.py
```