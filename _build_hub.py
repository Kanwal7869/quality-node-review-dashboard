"""Generate index.html — same UX as mala-dash, Quality Node content only."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
MALA = Path.home() / "mala-dash-0a49861941c7/index.html"
DOCS = ROOT / "data/documents.json"
SEEDS = ROOT / "data/note-seeds.json"

mala = MALA.read_text(encoding="utf-8")
# Extract style block from mala
style_start = mala.index("<style>") + len("<style>")
style_end = mala.index("</style>")
base_css = mala[style_start:style_end]

notes_css = """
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
  .qn-builtin-research { border: 2px solid #4a1c24; border-radius: 10px; padding: 14px 16px; margin: 0 0 12px; background: #fff; max-height: min(58vh, 520px); overflow: auto; font-size: 14px; line-height: 1.55; }
  .qn-builtin-research .qn-builtin-label { margin: 0 0 12px; padding-bottom: 8px; border-bottom: 1px solid #ece6df; font-size: 13px; font-weight: 700; color: #4a1c24; }
  .qn-builtin-research h2 { font-size: 1.1rem; margin: 0.85em 0 0.4em; color: #4a1c24; }
  .qn-builtin-research h3 { font-size: 1rem; margin: 0.75em 0 0.35em; }
  .qn-builtin-entry-title { font-size: 1rem; margin: 1em 0 0.35em; padding-top: 0.5em; border-top: 1px dashed #e3ddd6; color: #333; }
  .field-label-sub { font-size: 12px; color: #777; margin: 8px 0 6px; font-weight: 600; }
  .btn-secondary { border: 1px solid #e3ddd6; background: #fff; border-radius: 8px; padding: 6px 12px; cursor: pointer; font-size: 13px; }
  .btn-row { display: flex; gap: 8px; margin-top: 16px; position: sticky; bottom: 0; background: #fff; padding-top: 8px; border-top: 1px solid #ece6df; }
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

def builtin_templates(seeds: dict) -> str:
    chunks = []
    for qid, seed in seeds.items():
        inner = seed.get("personalNote") or ""
        for ent in seed.get("entries") or []:
            title = html.escape(ent.get("title") or "")
            body = ent.get("body") or ""
            inner += f'<h3 class="qn-builtin-entry-title">{title}</h3>{body}'
        chunks.append(f'<template id="builtin-{html.escape(qid, quote=True)}">{inner}</template>')
    return "\n".join(chunks)

builtin_tpl_html = builtin_templates(note_seeds)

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
    <div class="field-label">Personal summary</div>
    <div class="rte-wrap" id="wrap-personal">
      <div class="rte-toolbar" data-for="notes-personal"></div>
      <div id="notes-personal" class="rte-body" contenteditable="true" data-placeholder="Long-form review notes…"></div>
    </div>
    <div class="field-label">Research documents</div>
    <div id="notes-builtin" class="qn-builtin-research" hidden></div>
    <div class="field-label">Your editable research
      <button type="button" class="btn-secondary" id="notes-add-entry">+ Add research page</button>
      <button type="button" class="btn-secondary" id="notes-copy-builtin">Copy keyword template below</button>
    </div>
    <p class="field-label-sub">Keyword research for this doc appears in the box above (UAE first, then global). Use the button to copy into editable pages.</p>
    <div id="notes-entries"></div>
    <div class="btn-row">
      <button type="button" class="btn-secondary" id="notes-load-seed" hidden>Load keyword research template</button>
      <button type="button" class="btn-secondary" id="notes-close">Close</button>
    </div>
  </div>
</div>
"""

notes_js = (
    r"""
  var QN_NOTES = 'quality-node-review-v1';
  var QN_NOTE_SEEDS = """
    + note_seeds_js
    + r""";
  function qnLoad() { try { return JSON.parse(localStorage.getItem(QN_NOTES)) || {}; } catch (e) { return {}; } }
  function qnSave(s) { localStorage.setItem(QN_NOTES, JSON.stringify(s)); }
  function qnSeedCopy(qid) {
    var raw = QN_NOTE_SEEDS[qid];
    if (!raw) return null;
    return JSON.parse(JSON.stringify(raw));
  }
  function htmlText(h) {
    if (!h) return '';
    var d = document.createElement('div');
    d.innerHTML = h;
    return (d.textContent || d.innerText || '').replace(/\s+/g, ' ').trim();
  }
  function qnHas(st) {
    if (!st) return false;
    if (htmlText(st.personalNote)) return true;
    return (st.entries || []).some(function (e) { return (e.title || '').trim() || htmlText(e.body); });
  }
  function renderBuiltin(qid) {
    var box = document.getElementById('notes-builtin');
    var tpl = document.getElementById('builtin-' + qid);
    if (!box) return;
    if (!tpl || !htmlText(tpl.innerHTML)) {
      box.hidden = true;
      box.innerHTML = '';
      return;
    }
    box.hidden = false;
    box.innerHTML = '<p class="qn-builtin-label">Keyword research — UAE / Dubai first, then global (queries, competitors, H2 plan)</p>' + tpl.innerHTML;
  }
  function qnApplySeeds() {
    var all = qnLoad();
    var changed = false;
    Object.keys(QN_NOTE_SEEDS).forEach(function (qid) {
      if (!all[qid] || !qnHas(all[qid])) {
        all[qid] = qnSeedCopy(qid);
        changed = true;
      }
    });
    if (changed) qnSave(all);
  }
  function qnStateFor(qid) {
    var all = qnLoad();
    var st = all[qid];
    if (st && qnHas(st)) return st;
    var seed = qnSeedCopy(qid);
    if (seed) {
      all[qid] = seed;
      qnSave(all);
      return seed;
    }
    return st || { personalNote: '', reviewStatus: 'pending', entries: [] };
  }
  function qnLoadSeedIntoModal() {
    if (!openQn || !QN_NOTE_SEEDS[openQn]) return;
  var seed = qnSeedCopy(openQn);
    if (!seed) return;
    var all = qnLoad();
    all[openQn] = seed;
    qnSave(all);
    setRteHtml(document.getElementById('notes-personal'), seed.personalNote || '');
    document.getElementById('notes-status').value = seed.reviewStatus || 'pending';
    renderEnt(seed.entries || []);
    refreshNoteFlags();
    document.getElementById('notes-load-seed').hidden = true;
    updateSeedButtons();
  }
  function updateSeedButtons() {
    var hasTpl = openQn && document.getElementById('builtin-' + openQn);
    var copyBtn = document.getElementById('notes-copy-builtin');
    var loadBtn = document.getElementById('notes-load-seed');
    if (copyBtn) copyBtn.hidden = !hasTpl;
    if (loadBtn) loadBtn.hidden = !hasTpl || qnHas(qnLoad()[openQn]);
  }
  function refreshNoteFlags() {
    var s = qnLoad();
    document.querySelectorAll('[data-qn-id]').forEach(function (c) {
      c.classList.toggle('has-notes', qnHas(s[c.getAttribute('data-qn-id')]));
    });
  }
  function setRteHtml(el, raw) {
    if (!raw) { el.innerHTML = ''; return; }
    if (raw.indexOf('<') === -1) {
      el.innerHTML = '<p>' + raw.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\n/g,'</p><p>') + '</p>';
    } else {
      el.innerHTML = raw;
    }
  }
  function buildToolbar(toolbar, editor) {
    toolbar.innerHTML = '';
    var actions = [
      { label: 'B', title: 'Bold', cmd: 'bold', cls: 'tb-h' },
      { label: 'I', title: 'Italic', cmd: 'italic', cls: 'tb-i' },
      { label: 'U', title: 'Underline', cmd: 'underline' },
      { sep: true },
      { label: 'H2', title: 'Heading 2', block: 'h2', cls: 'tb-h' },
      { label: 'H3', title: 'Heading 3', block: 'h3', cls: 'tb-h' },
      { sep: true },
      { label: '• List', title: 'Bullet list', cmd: 'insertUnorderedList' },
      { label: '1. List', title: 'Numbered list', cmd: 'insertOrderedList' },
      { sep: true },
      { label: 'Clear', title: 'Clear formatting', cmd: 'removeFormat' }
    ];
    actions.forEach(function (a) {
      if (a.sep) {
        toolbar.appendChild(document.createElement('span')).style.width = '4px';
        return;
      }
      var b = document.createElement('button');
      b.type = 'button';
      b.textContent = a.label;
      b.title = a.title;
      if (a.cls) b.className = a.cls;
      b.addEventListener('mousedown', function (e) { e.preventDefault(); });
      b.addEventListener('click', function () {
        editor.focus();
        if (a.block) document.execCommand('formatBlock', false, '<' + a.block + '>');
        else document.execCommand(a.cmd, false, null);
        persistQn();
      });
      toolbar.appendChild(b);
    });
  }
  function wireRte(editor) {
    var wrap = editor.closest('.rte-wrap');
    var toolbar = wrap ? wrap.querySelector('.rte-toolbar') : null;
    if (toolbar && !toolbar.dataset.wired) {
      buildToolbar(toolbar, editor);
      toolbar.dataset.wired = '1';
    }
    editor.addEventListener('input', debounceQn);
    editor.addEventListener('blur', persistQn);
  }
  var persistT;
  function debounceQn() { clearTimeout(persistT); persistT = setTimeout(persistQn, 400); }
  var openQn = null;
  var nm = document.getElementById('notes-modal');
  function createEntryRow(ent, i) {
    var row = document.createElement('div');
    row.className = 'research-row';
    row.setAttribute('data-id', ent.id || String(Date.now() + i));
    row.innerHTML = '<div class="research-row-head"><select class="ent-type"><option value="competitor">Competitor</option><option value="long-research">Long research</option><option value="doc-type">Doc type</option><option value="sources">Sources</option><option value="personal">Personal</option></select><input class="ent-title" type="text" placeholder="Page title (optional)"><button type="button" class="ent-del btn-secondary" title="Remove">×</button></div><div class="rte-wrap"><div class="rte-toolbar"></div><div class="ent-body rte-body" contenteditable="true"></div></div>';
    row.querySelector('.ent-type').value = ent.type || 'competitor';
    row.querySelector('.ent-title').value = ent.title || '';
    setRteHtml(row.querySelector('.ent-body'), ent.body || '');
    wireRte(row.querySelector('.ent-body'));
    row.querySelector('.ent-type').addEventListener('change', persistQn);
    row.querySelector('.ent-title').addEventListener('input', debounceQn);
    row.querySelector('.ent-del').addEventListener('click', function () {
      row.remove();
      persistQn();
    });
    return row;
  }
  function renderEnt(entries) {
    var w = document.getElementById('notes-entries');
    w.innerHTML = '';
    entries.forEach(function (ent, i) { w.appendChild(createEntryRow(ent, i)); });
  }
  function persistQn() {
    if (!openQn) return;
    var personal = document.getElementById('notes-personal');
    var st = {
      personalNote: personal.innerHTML,
      reviewStatus: document.getElementById('notes-status').value,
      entries: []
    };
    document.querySelectorAll('#notes-entries .research-row').forEach(function (r) {
      st.entries.push({
        id: r.getAttribute('data-id'),
        type: r.querySelector('.ent-type').value,
        title: r.querySelector('.ent-title').value,
        body: r.querySelector('.ent-body').innerHTML
      });
    });
    var all = qnLoad();
    all[openQn] = st;
    qnSave(all);
    refreshNoteFlags();
  }
  buildToolbar(document.querySelector('#wrap-personal .rte-toolbar'), document.getElementById('notes-personal'));
  wireRte(document.getElementById('notes-personal'));
  document.querySelectorAll('.notes-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var card = btn.closest('.card');
      openQn = card.getAttribute('data-qn-id');
      document.getElementById('notes-title').textContent = card.querySelector('.title').textContent;
      renderBuiltin(openQn);
      var seed = qnSeedCopy(openQn);
      var all = qnLoad();
      var st = all[openQn];
      if (seed && !qnHas(st)) {
        all[openQn] = seed;
        qnSave(all);
        st = seed;
      } else {
        st = qnStateFor(openQn);
      }
      setRteHtml(document.getElementById('notes-personal'), st.personalNote || '');
      document.getElementById('notes-status').value = st.reviewStatus || 'pending';
      renderEnt(st.entries || []);
      updateSeedButtons();
      nm.hidden = false;
      var builtin = document.getElementById('notes-builtin');
      if (builtin && !builtin.hidden) builtin.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      else document.getElementById('notes-personal').focus();
    });
  });
  document.getElementById('notes-load-seed').addEventListener('click', qnLoadSeedIntoModal);
  document.getElementById('notes-copy-builtin').addEventListener('click', function () { qnLoadSeedIntoModal(); });
  document.getElementById('notes-status').addEventListener('change', persistQn);
  document.getElementById('notes-add-entry').addEventListener('click', function () {
    var all = qnLoad();
    var st = all[openQn] || { personalNote: document.getElementById('notes-personal').innerHTML, reviewStatus: 'pending', entries: [] };
  st.entries = st.entries || [];
    var ent = { id: String(Date.now()), type: 'long-research', title: '', body: '<p></p>' };
    st.entries.push(ent);
    all[openQn] = st;
    qnSave(all);
    var w = document.getElementById('notes-entries');
    var row = createEntryRow(ent, st.entries.length);
    w.appendChild(row);
    row.querySelector('.ent-body').focus();
    persistQn();
  });
  document.getElementById('notes-close').addEventListener('click', function () { persistQn(); nm.hidden = true; openQn = null; });
  nm.addEventListener('click', function (e) { if (e.target === nm) { persistQn(); nm.hidden = true; openQn = null; } });
  qnApplySeeds();
  refreshNoteFlags();
"""
)

hub_script = hub_script.replace("})();", notes_js + "\n})();")

html_out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="qn-build" content="seed-row17-v3-builtin">
<title>Quality Node — Review Dashboard</title>
<style>
{base_css}
{notes_css}
</style>
</head>
<body>
<aside>
  <h1>Quality Node</h1>
  <button class="tab active" data-panel="review">Review queue</button>
  <button class="tab" data-panel="extras">Sheets &amp; links</button>
</aside>
<main>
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
</main>
<button type="button" id="add-doc" aria-label="Add a document">+</button>
<div id="add-toast" hidden></div>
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
print("Wrote index.html,", len(awaiting) + len(earlier), "docs")