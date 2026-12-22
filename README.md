# Quality Node Review Dashboard

Same **UX as the Mala Yachts content hub**: burgundy sidebar, card grid, floating **+** to add Google Docs/Sheets, paste links.

**Live:** https://kanwal7869.github.io/quality-node-review-dashboard/

- **Review queue** — 34 pre-loaded Quality Node Google Docs  
- **Sheets & links** — add trackers and reference URLs  
- **My notes & research** on each doc card (saved in browser)
- **Pre-filled research seeds** — `data/note-seeds.json` (e.g. Row 17). Opens as **tabs** (UAE keywords, global keywords, UAE/global competitors, manual search); pre-filled reference on top, **your manual search** editor below each tab.

Regenerate cards from `data/documents.json`:

```bash
python _build_hub.py
```