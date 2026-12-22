# Quality Node — Manual Review Dashboard

Static dashboard for **34** Quality Node Google Docs that need manual review and competitor research (not yet on staging).

## Features

- Links to every Google Doc with sheet **row** numbers
- Sections: **Awaiting your review** (28) and **Earlier drafts** (6)
- Per document:
  - Personal summary note
  - Review status dropdown
  - **+ Add research** for multiple entries (personal note, competitor research, long research notes, doc type, sources)
- Search and filters (including “with notes” / “no notes yet”)
- **Export / Import** notes as JSON (backup or second device)

Notes are stored in your browser (`localStorage`) on the deployed site.

## Run locally

```bash
npx --yes serve .
```

Open the URL shown (e.g. `http://localhost:3000`).

## GitHub Pages

This repo is set up for GitHub Pages from the `main` branch root.

After push, enable **Settings → Pages → Source: Deploy from branch → main / (root)** if not already enabled.

Your site will be at: `https://<username>.github.io/quality-node-review-dashboard/`