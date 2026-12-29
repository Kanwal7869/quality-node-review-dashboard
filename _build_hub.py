"""Generate index.html — same UX as mala-dash, Quality Node content only."""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
GEN_SEEDS = ROOT / "scripts" / "generate_note_seeds.py"
if GEN_SEEDS.is_file():
    subprocess.run([sys.executable, str(GEN_SEEDS)], check=True, cwd=ROOT)
MALA = Path.home() / "mala-dash-0a49861941c7/index.html"
if not MALA.is_file():
    MALA = ROOT / "index.html"
DOCS = ROOT / "data/documents.json"
SEEDS = ROOT / "data/note-seeds.json"

mala = MALA.read_text(encoding="utf-8")
# Extract style block from mala
style_start = mala.index("<style>") + len("<style>")
style_end = mala.index("</style>")
base_css = mala[style_start:style_end]
_mala_css_end = "  @media (max-width: 720px) { body { flex-direction: column; } aside { width: auto; } }"
if _mala_css_end in base_css:
    base_css = base_css[: base_css.index(_mala_css_end) + len(_mala_css_end)]

notes_css = """
  .qn-aside-hint { font-size: 11px; line-height: 1.4; opacity: .88; margin: -6px 0 14px; color: #f6efe9; }
  .qn-aside-hint strong { color: #fff; }
  aside a.tab {
    display: block;
    width: 100%;
    text-align: left;
    background: transparent;
    color: #f6efe9;
    border: 0;
    padding: 12px 14px;
    margin-bottom: 6px;
    border-radius: 8px;
    font-size: 15px;
    font-family: inherit;
    line-height: 1.35;
    cursor: pointer;
    text-decoration: none;
    box-sizing: border-box;
  }
  aside a.tab:visited { color: #f6efe9; }
  aside a.tab.active, aside a.tab:hover { background: rgba(255,255,255,.14); color: #fff; }
  aside .tab.tab-claude.active { background: rgba(255,255,255,.22); border: 1px solid rgba(255,255,255,.4); font-weight: 600; }
  aside .tab.tab-claude:not(.active) { border: 1px solid transparent; }
  main > .panel { display: none; }
  main > .panel.show { display: block; }
  main > #review:target, main > #cloud-research:target, main > #extras:target { display: block; }
  .qn-cloud-banner { display: block; margin: 0 0 20px; padding: 14px 18px; background: #4a1c24; color: #fff; text-decoration: none; border-radius: 10px; font-weight: 600; font-size: 15px; line-height: 1.4; }
  .qn-cloud-banner:hover { background: #6b2a36; color: #fff; }
  .qn-build-tag { font-size: 10px; opacity: .55; margin: 16px 0 0; }
  .card .notes-btn { align-self: flex-start; border: 1px solid #e3ddd6; background: #faf8f6; color: #4a1c24; padding: 6px 12px; border-radius: 6px; font-size: 13px; cursor: pointer; }
  .card .notes-btn:hover { background: #4a1c24; color: #fff; }
  .card.has-notes .notes-btn { border-color: #4a1c24; font-weight: 600; }
  #notes-modal[hidden] { display: none; }
  #notes-modal { position: fixed; inset: 0; z-index: 50; background: rgba(30,16,18,.45); display: flex; align-items: flex-start; justify-content: center; padding: 16px; overflow: auto; }
  .notes-box { width: min(920px, 100%); max-height: none; margin: auto 0; background: #fff; border-radius: 14px; padding: 18px 20px 20px; box-shadow: 0 12px 40px rgba(30,16,18,.15); }
  .notes-box h2 { margin: 0 0 8px; font-size: 17px; line-height: 1.35; }
  .notes-hint { margin: 0 0 12px; font-size: 12px; color: #777; line-height: 1.45; }
  .notes-box .field-label { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; font-size: 13px; margin: 14px 0 6px; color: #444; font-weight: 600; }
  .notes-box select, .notes-box input[type=text] { width: 100%; border: 1px solid #e3ddd6; border-radius: 8px; padding: 8px; font: inherit; }
  .notes-status-row select { max-width: 220px; }
  .rte-wrap { border: 1px solid #e3ddd6; border-radius: 10px; background: #fff; overflow: hidden; }
  .rte-toolbar { display: flex; flex-wrap: wrap; gap: 4px; padding: 6px 8px; border-bottom: 1px solid #ece6df; background: #faf8f6; }
  .rte-toolbar button { border: 1px solid #e3ddd6; background: #fff; border-radius: 6px; min-width: 28px; height: 28px; padding: 0 8px; font-size: 12px; cursor: pointer; color: #333; }
  .rte-toolbar button:hover { background: #4a1c24; color: #fff; border-color: #4a1c24; }
  .rte-toolbar button.tb-h { font-weight: 700; }
  .rte-body { min-height: 140px; max-height: min(52vh, 520px); overflow: auto; padding: 12px 14px; font-size: 14px; line-height: 1.55; outline: none; }
  .rte-body:focus { box-shadow: inset 0 0 0 2px rgba(74,28,36,.12); }
  .rte-body h2 { font-size: 1.15rem; margin: 0.75em 0 0.35em; }
  .rte-body h3 { font-size: 1rem; margin: 0.65em 0 0.3em; }
  .rte-body p { margin: 0.35em 0; }
  .rte-body ul, .rte-body ol { margin: 0.35em 0; padding-left: 1.4em; }
  .research-row { border: 1px solid #ece6df; border-radius: 10px; padding: 10px; margin-top: 10px; background: #faf8f6; }
  .research-row-head { display: flex; gap: 8px; margin-bottom: 8px; flex-wrap: wrap; align-items: center; }
  .research-row-head input { flex: 1; min-width: 140px; }
  .qn-research-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 12px; }
  .qn-research-tabs button { border: 1px solid #e3ddd6; background: #faf8f6; color: #4a1c24; padding: 8px 11px; border-radius: 8px; font-size: 12px; font-weight: 600; cursor: pointer; line-height: 1.2; }
  .qn-research-tabs button:hover { border-color: #4a1c24; }
  .qn-research-tabs button.on { background: #4a1c24; color: #fff; border-color: #4a1c24; }
  .qn-research-tabs button.has-user { box-shadow: inset 0 0 0 1px rgba(74,28,36,.35); }
  .qn-research-panel { display: none; }
  .qn-research-panel.show { display: block; }
  .qn-panel-hint { font-size: 12px; color: #777; margin: 0 0 10px; line-height: 1.45; }
  .qn-builtin-research { border: 2px solid #4a1c24; border-radius: 10px; padding: 14px 16px; margin: 0 0 14px; background: #fff; max-height: min(42vh, 400px); overflow: auto; font-size: 14px; line-height: 1.55; }
  .qn-builtin-research .qn-builtin-label { margin: 0 0 10px; font-size: 12px; font-weight: 700; color: #4a1c24; text-transform: uppercase; letter-spacing: .02em; }
  .qn-builtin-research:empty { display: none; }
  .qn-builtin-research h2 { font-size: 1.1rem; margin: 0.85em 0 0.4em; color: #4a1c24; }
  .qn-builtin-research h3 { font-size: 1rem; margin: 0.75em 0 0.35em; }
  .field-label-sub { font-size: 12px; color: #777; margin: 4px 0 6px; font-weight: 500; line-height: 1.45; }
  .btn-secondary { border: 1px solid #e3ddd6; background: #fff; border-radius: 8px; padding: 6px 12px; cursor: pointer; font-size: 13px; }
  .btn-row { display: flex; gap: 8px; margin-top: 16px; position: sticky; bottom: 0; background: #fff; padding-top: 8px; border-top: 1px solid #ece6df; }
  #cloud-research { max-width: 100%; }
  a.card.cloud-card { text-decoration: none; color: inherit; cursor: pointer; transition: border-color .15s ease, box-shadow .15s ease; }
  a.card.cloud-card:hover { border-color: #4a1c24; box-shadow: 0 4px 18px rgba(74,28,36,.12); }
  a.card.cloud-card:focus-visible { outline: 2px solid #4a1c24; outline-offset: 2px; }
  a.card.cloud-card .cloud-card-cta { margin-top: auto; align-self: flex-start; background: #4a1c24; color: #fff; padding: 8px 14px; border-radius: 6px; font-size: 14px; }
  a.card.cloud-card:hover .cloud-card-cta { background: #6b2a36; }
  .card.cloud-card-user { position: relative; padding-right: 16px; }
  .card.cloud-card-user .remove { position: absolute; top: 8px; right: 8px; width: 28px; height: 28px; border: 0; border-radius: 50%; background: #f3eeea; color: #4a1c24; cursor: pointer; font-size: 18px; line-height: 1; }
  .card.cloud-card-user .remove:hover { background: #4a1c24; color: #fff; }
  .card.cloud-card-user a.cloud-open { margin-top: auto; align-self: flex-start; text-decoration: none; background: #4a1c24; color: #fff; padding: 8px 14px; border-radius: 6px; font-size: 14px; }
  .card.cloud-card-user a.cloud-open:hover { background: #6b2a36; }
  #cloud-add-modal[hidden] { display: none; }
"""

script_start = mala.index("<script>")
script_end = mala.rindex("</script>")
hub_script = mala[script_start:script_end + len("</script>")]
hub_script = hub_script.replace("var STORE = 'mala-dash-v1';", "var STORE = 'quality-node-dash-v1';")
hub_script = hub_script.replace("'mala-google-picker'", "'qn-google-picker'")
hub_script = hub_script.replace("data.source !== 'mala-dash'", "data.source !== 'qn-dash'")

data = json.loads(DOCS.read_text(encoding="utf-8"))
note_seeds = json.loads(SEEDS.read_text(encoding="utf-8")) if SEEDS.is_file() else {}
note_seeds_js = json.dumps(note_seeds, ensure_ascii=False)

def resolve_seed_ref(seed: dict, ref) -> str:
    if ref == "personal":
        return seed.get("personalNote") or ""
    if not ref:
        return ""
    for ent in seed.get("entries") or []:
        if ent.get("id") == ref:
            return ent.get("body") or ""
    return ""


def builtin_templates(seeds: dict) -> str:
    chunks = []
    for qid, seed in seeds.items():
        for tab in seed.get("tabs") or []:
            tid = tab["id"]
            inner = resolve_seed_ref(seed, tab.get("ref"))
            chunks.append(
                f'<template id="builtin-{html.escape(qid)}-{html.escape(tid)}">{inner}</template>'
            )
    return "\n".join(chunks)


tab_config_js = json.dumps(
    {qid: seed["tabs"] for qid, seed in note_seeds.items() if seed.get("tabs")},
    ensure_ascii=False,
)

builtin_tpl_html = builtin_templates(note_seeds)

CLOUD_FILE = ROOT / "data" / "cloud-research.json"


def cloud_global_links_html() -> str:
    if not CLOUD_FILE.is_file():
        return '<p class="note"><em>No cloud links configured yet.</em></p>'
    catalog = json.loads(CLOUD_FILE.read_text(encoding="utf-8"))
    items = catalog.get("global") or []
    if not items:
        return '<p class="note"><em>Add links in <code>data/cloud-research.json</code> → <code>global</code>.</em></p>'
    cards = []
    for it in items:
        url, label, note = it[0], it[1], it[2] if len(it) > 2 else ""
        kind = note if note else "Claude.ai share"
        cards.append(
            f'        <a class="card cloud-card" href="{html.escape(url, quote=True)}" '
            f'target="_blank" rel="noopener noreferrer">'
            f'<div class="title">{html.escape(label)}</div>'
            f'<div class="kind">{html.escape(kind)}</div>'
            f'<span class="cloud-card-cta">Open in new tab</span></a>'
        )
    return '<div class="grid cloud-links-grid">\n' + "\n".join(cards) + "\n      </div>"


cloud_links_block = cloud_global_links_html()
_cloud_js = (ROOT / "scripts" / "cloud-sidebar.js").read_text(encoding="utf-8")

def card(doc, section):
    url = doc["url"].split("?")[0]
    qid = f"{section['id']}-row-{doc['row']}"
    title = f"Row {doc['row']} · {doc['title']}"
    return (
        f'        <div class="card" data-url="{html.escape(url, quote=True)}" '
        f'data-qn-id="{html.escape(qid, quote=True)}">'
        f'<div class="title">{html.escape(title)}</div>'
        f'<div class="kind">Google Doc</div>'
        f'<button type="button" class="notes-btn">My notes &amp; research</button>'
        f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">Open Google Doc</a></div>'
    )

awaiting = [card(d, s) for s in data["sections"] if s["id"] == "awaiting-review" for d in s["documents"]]
earlier = [card(d, s) for s in data["sections"] if s["id"] == "earlier-drafts" for d in s["documents"]]

notes_modal = """
<div id="notes-modal" hidden>
  <div class="notes-box" role="dialog" aria-labelledby="notes-title">
    <h2 id="notes-title"></h2>
    <p class="notes-hint">Write as much as you need — full pages of notes. Use the toolbar for <strong>bold</strong>, headings, and lists. Everything stays here (not a new Google Doc). Paste from Docs/Sheets works.</p>
    <label class="field-label notes-status-row">Review status
      <select id="notes-status"><option value="pending">Pending review</option><option value="in-progress">In progress</option><option value="research-done">Research done</option><option value="ready-staging">Ready for staging</option></select>
    </label>
    <div class="field-label">Research</div>
    <p class="field-label-sub">Use the tabs below. Each tab shows <strong>pre-filled research</strong> on top and an editor for <strong>your manual search</strong> underneath. Shared Claude links live in the sidebar → <strong>Claude important research</strong>.</p>
    <div class="qn-research-tabs" id="notes-research-tabs" role="tablist"></div>
    <div id="notes-research-panels"></div>
    <div class="btn-row">
      <button type="button" class="btn-secondary" id="notes-close">Close</button>
    </div>
  </div>
</div>
"""

_notes_js_tpl = (ROOT / "scripts" / "notes-tabs.js").read_text(encoding="utf-8")
notes_js = _notes_js_tpl.replace("__NOTE_SEEDS__", note_seeds_js).replace(
    "__TAB_CONFIG__", tab_config_js
)

QN_SHOW_PANEL_JS = """
  function panelFromHash() {
    var h = (location.hash || '').replace(/^#/, '');
    if (h === 'cloud' || h === 'cloud-research') return 'cloud-research';
    if (h === 'extras') return 'extras';
    return 'review';
  }
  function showPanel(id) {
    if (!id) id = 'review';
    document.querySelectorAll('aside .tab').forEach(function (b) {
      b.classList.toggle('active', b.getAttribute('data-panel') === id);
    });
    document.querySelectorAll('main > .panel').forEach(function (p) { p.classList.remove('show'); });
    var panel = document.getElementById(id);
    if (panel) panel.classList.add('show');
    document.body.classList.toggle('cloud-panel-active', id === 'cloud-research');
    var banner = document.querySelector('.qn-cloud-banner');
    if (banner) banner.hidden = id !== 'review';
  }
  window.qnShowPanel = showPanel;
  document.querySelectorAll('aside .tab').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      var id = btn.getAttribute('data-panel');
      if (!id) return;
      if (btn.getAttribute('href')) {
        e.preventDefault();
        if (location.hash !== '#' + id) history.pushState(null, '', '#' + id);
      }
      showPanel(id);
    });
  });
  showPanel(panelFromHash());
  window.addEventListener('hashchange', function () { showPanel(panelFromHash()); });
"""
if "function showPanel(id)" in hub_script:
    hub_script = re.sub(
        r"  function showPanel\(id\) \{[\s\S]*?"
        r"window\.addEventListener\('hashchange', function \(\) \{[\s\S]*?\}\);\n",
        QN_SHOW_PANEL_JS,
        hub_script,
        count=1,
    )
else:
    hub_script = hub_script.replace(
        """  document.querySelectorAll('aside button.tab').forEach(function (btn) {
    btn.addEventListener('click', function () {
      document.querySelectorAll('aside button.tab').forEach(function (b) { b.classList.remove('active'); });
      document.querySelectorAll('.panel').forEach(function (p) { p.classList.remove('show'); });
      btn.classList.add('active');
      document.getElementById(btn.getAttribute('data-panel')).classList.add('show');
    });
  });""",
        QN_SHOW_PANEL_JS,
    )
hub_script = hub_script.replace(
    "  document.getElementById('add-doc').addEventListener('click', openModal);",
    """  document.getElementById('add-doc').addEventListener('click', function () {
    var cloud = document.getElementById('cloud-research');
    if (cloud && cloud.classList.contains('show') && typeof window.qnOpenCloudAddModal === 'function') {
      window.qnOpenCloudAddModal();
      return;
    }
    openModal();
  });""",
)
if hub_script.rstrip().endswith("</script>"):
    hub_script = hub_script.rstrip()[:- len("</script>")].rstrip()
if "var QN_NOTE_SEEDS" in hub_script:
    hub_script = hub_script[: hub_script.index("\n  var QN_NOTE_SEEDS")].rstrip()
if "var QN_CLOUD_NOTES" in hub_script:
    hub_script = hub_script[: hub_script.index("\n  var QN_CLOUD_NOTES")].rstrip()
if not hub_script.rstrip().endswith("})();"):
    hub_script = hub_script.rstrip() + "\n})();"
inject_pos = hub_script.rfind("})();")
hub_script = hub_script[:inject_pos] + notes_js + "\n" + _cloud_js + "\n" + hub_script[inject_pos:] + "\n</script>"

html_out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta name="qn-build" content="claude-sidebar-v8">
<title>Quality Node — Review Dashboard</title>
<style>
{base_css}
{notes_css}
</style>
</head>
<body>
<aside>
  <h1>Quality Node</h1>
  <a class="tab tab-claude" href="#cloud-research" data-panel="cloud-research">Claude important research</a>
  <a class="tab active" href="#review" data-panel="review">Review queue</a>
  <a class="tab" href="#extras" data-panel="extras">Sheets &amp; links</a>
  <p class="qn-build-tag">Build: claude-v8</p>
</aside>
<main>
  <a class="qn-cloud-banner" href="#cloud-research">Claude important research — open curated shares &amp; artifacts</a>
  <div class="panel show" id="review">
    <h2>Manual review queue</h2>
    <p class="note">34 Google Docs not on staging — your manual review &amp; competitor research. Use <strong>+</strong> to add more docs or sheets.</p>
    <section class="group">
      <h3>Awaiting your review</h3>
      <div class="grid">
{chr(10).join(awaiting)}
      </div>
    </section>
    <section class="group">
      <h3>Earlier drafts</h3>
      <div class="grid">
{chr(10).join(earlier)}
      </div>
    </section>
    <section class="group">
      <h3>Added items</h3>
      <div class="grid"></div>
    </section>
  </div>
  <div class="panel" id="extras">
    <h2>Sheets &amp; links</h2>
    <p class="note">Add your Quality Node master sheet, staging links, or reference pages.</p>
    <section class="group"><h3>Sheets</h3><div class="grid"></div></section>
    <section class="group"><h3>Pages</h3><div class="grid"></div></section>
    <section class="group"><h3>Docs</h3><div class="grid"></div></section>
  </div>
  <div class="panel" id="cloud-research">
    <h2>Claude important research</h2>
    <p class="note">Separate from per-doc notes — shared <strong>Claude</strong> conversations and artifacts for the whole project.</p>
    <section class="group">
      <h3>Curated links</h3>
      {cloud_links_block}
    </section>
    <section class="group">
      <h3>Your added links</h3>
      <p class="note" style="margin: -4px 0 12px;">Use <strong>+ Add Claude link</strong> or the <strong>+</strong> button (bottom-right) — saved in your browser.</p>
      <button type="button" class="btn-secondary" id="cloud-add-inline" style="margin-bottom: 12px;">+ Add Claude link</button>
      <div class="grid cloud-links-grid" id="cloud-user-grid"></div>
    </section>
    <div class="field-label" style="margin-top: 16px;">Your links &amp; notes</div>
    <p class="field-label-sub">Paste more cloud links or notes here (saved in your browser). Repo links above come from <code>data/cloud-research.json</code>.</p>
    <div class="rte-wrap" id="wrap-cloud-notes">
      <div class="rte-toolbar" data-for="cloud-notes-editor"></div>
      <div id="cloud-notes-editor" class="rte-body" contenteditable="true" data-placeholder="Paste Claude notes, summaries…"></div>
    </div>
  </div>
</main>
<button type="button" id="add-doc" aria-label="Add item">+</button>
<div id="add-toast" hidden></div>
<div id="cloud-add-modal" hidden>
  <div class="modal" role="dialog" aria-labelledby="cloud-add-title">
    <div class="modal-head">
      <h2 id="cloud-add-title">Add Claude link</h2>
      <button type="button" id="cloud-add-close" aria-label="Close">×</button>
    </div>
    <p class="modal-help">Paste a <strong>claude.ai/share/…</strong> or <strong>claude.ai/artifact/…</strong> link. It appears as a card under <em>Your added links</em>.</p>
    <input id="cloud-add-url" type="url" placeholder="https://claude.ai/share/… or artifact/…">
    <input id="cloud-add-title-input" type="text" placeholder="Title on the card">
    <input id="cloud-add-note" type="text" placeholder="Short description (optional)">
    <button type="button" id="cloud-add-confirm">Add Claude link</button>
    <p id="cloud-add-error"></p>
  </div>
</div>
<div id="add-modal" hidden>
  <div class="modal" role="dialog" aria-labelledby="add-title">
    <div class="modal-head">
      <h2 id="add-title">Add a document</h2>
      <button type="button" id="add-close" aria-label="Close">×</button>
    </div>
    <div class="modal-kind">
      <button type="button" data-kind="doc" class="on">Google Docs</button>
      <button type="button" data-kind="sheet">Google Sheets</button>
    </div>
    <label class="section-pick">Add to
      <select id="add-section">
        <option>Pages</option>
        <option>Docs</option>
        <option>Sheets</option>
      </select>
    </label>
    <p class="modal-help">Open Google Docs or Sheets, pick a file, or paste a link below.</p>
    <button type="button" id="browse-google">Show my Google Docs</button>
    <details class="paste">
      <summary>Paste a link instead</summary>
      <input id="add-url" type="url" placeholder="Paste the Google Doc or Sheet link">
      <input id="add-name" type="text" placeholder="Name to show on the card">
      <button type="button" id="add-confirm">Add to dashboard</button>
    </details>
    <p id="add-error"></p>
  </div>
</div>
<div id="qn-builtin-templates" hidden aria-hidden="true">
{builtin_tpl_html}
</div>
{notes_modal}
{hub_script}
</body>
</html>
"""

(ROOT / "index.html").write_text(html_out, encoding="utf-8")

cloud_standalone = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<title>Claude important research — Quality Node</title>
<style>
  body {{ margin: 0; font-family: system-ui, -apple-system, "Segoe UI", Arial, sans-serif; background: #f5f3ef; color: #222; padding: 24px; line-height: 1.5; }}
  .wrap {{ max-width: 1100px; margin: 0 auto; }}
  h1 {{ margin: 0 0 8px; font-size: 22px; color: #4a1c24; }}
  .note {{ color: #666; margin: 0 0 20px; }}
  .back {{ display: inline-block; margin-bottom: 20px; color: #4a1c24; font-weight: 600; text-decoration: none; }}
  .back:hover {{ text-decoration: underline; }}
  .group h3 {{ font-size: 12px; text-transform: uppercase; letter-spacing: .06em; color: #7a6a6f; margin: 0 0 12px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }}
  .card {{ position: relative; background: #fff; border: 1px solid #e3ddd6; border-radius: 10px; padding: 16px; display: flex; flex-direction: column; gap: 10px; }}
  .card .title {{ font-weight: 600; font-size: 15px; line-height: 1.35; }}
  .card .kind {{ font-size: 12px; color: #7a6a6f; }}
  a.card.cloud-card {{ text-decoration: none; color: inherit; cursor: pointer; transition: border-color .15s ease, box-shadow .15s ease; }}
  a.card.cloud-card:hover {{ border-color: #4a1c24; box-shadow: 0 4px 18px rgba(74,28,36,.12); }}
  a.card.cloud-card .cloud-card-cta {{ margin-top: auto; align-self: flex-start; background: #4a1c24; color: #fff; padding: 8px 14px; border-radius: 6px; font-size: 14px; }}
  a.card.cloud-card:hover .cloud-card-cta {{ background: #6b2a36; }}
</style>
</head>
<body>
<div class="wrap">
  <a class="back" href="index.html#cloud-research">← Back to dashboard</a>
  <h1>Claude important research</h1>
  <p class="note">Shared Claude conversations for the whole project (not inside each doc&rsquo;s notes). Click a card to open.</p>
  <section class="group">
    <h3>Curated links</h3>
    {cloud_links_block}
  </section>
</div>
</body>
</html>
"""
(ROOT / "claude-research.html").write_text(cloud_standalone, encoding="utf-8")
(ROOT / "cloud-research.html").write_text(
    """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="0;url=claude-research.html">
<title>Redirecting…</title></head>
<body><p>Moved to <a href="claude-research.html">Claude important research</a>.</p></body></html>""",
    encoding="utf-8",
)

print("Wrote index.html, claude-research.html,", len(awaiting) + len(earlier), "docs")