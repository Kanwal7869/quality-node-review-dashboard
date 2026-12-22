"""Generate index.html — same UX as mala-dash, Quality Node content only."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
MALA = Path.home() / "mala-dash-0a49861941c7/index.html"
DOCS = ROOT / "data/documents.json"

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
  #notes-modal { position: fixed; inset: 0; z-index: 50; background: rgba(30,16,18,.45); display: flex; align-items: center; justify-content: center; padding: 20px; }
  .notes-box { width: min(520px, 100%); max-height: 90vh; overflow: auto; background: #fff; border-radius: 14px; padding: 18px; }
  .notes-box h2 { margin: 0 0 12px; font-size: 17px; line-height: 1.35; }
  .notes-box label { display: block; font-size: 13px; margin: 12px 0 6px; color: #444; }
  .notes-box select, .notes-box textarea, .notes-box input[type=text] { width: 100%; border: 1px solid #e3ddd6; border-radius: 8px; padding: 8px; font: inherit; }
  .notes-box textarea { min-height: 72px; resize: vertical; }
  .research-row { border: 1px solid #ece6df; border-radius: 8px; padding: 10px; margin-top: 8px; background: #faf8f6; }
  .research-row-head { display: flex; gap: 8px; margin-bottom: 6px; flex-wrap: wrap; }
  .btn-secondary { border: 1px solid #e3ddd6; background: #fff; border-radius: 8px; padding: 8px 12px; cursor: pointer; }
  .btn-row { display: flex; gap: 8px; margin-top: 14px; }
"""

script_start = mala.index("<script>")
script_end = mala.rindex("</script>")
hub_script = mala[script_start:script_end + len("</script>")]
hub_script = hub_script.replace("var STORE = 'mala-dash-v1';", "var STORE = 'quality-node-dash-v1';")
hub_script = hub_script.replace("'mala-google-picker'", "'qn-google-picker'")
hub_script = hub_script.replace("data.source !== 'mala-dash'", "data.source !== 'qn-dash'")

data = json.loads(DOCS.read_text(encoding="utf-8"))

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
    <label>Review status<select id="notes-status"><option value="pending">Pending review</option><option value="in-progress">In progress</option><option value="research-done">Research done</option><option value="ready-staging">Ready for staging</option></select></label>
    <label>Personal summary<textarea id="notes-personal" rows="3"></textarea></label>
    <label>Research <button type="button" class="btn-secondary" id="notes-add-entry">+ Add</button></label>
    <div id="notes-entries"></div>
    <div class="btn-row"><button type="button" class="btn-secondary" id="notes-close">Close</button></div>
  </div>
</div>
"""

notes_js = """
  var QN_NOTES = 'quality-node-review-v1';
  function qnLoad() { try { return JSON.parse(localStorage.getItem(QN_NOTES)) || {}; } catch (e) { return {}; } }
  function qnSave(s) { localStorage.setItem(QN_NOTES, JSON.stringify(s)); }
  function qnHas(st) {
    if (!st) return false;
    if ((st.personalNote || '').trim()) return true;
    if (st.reviewStatus && st.reviewStatus !== 'pending') return true;
    return (st.entries || []).some(function (e) { return (e.title || e.body || '').trim(); });
  }
  function refreshNoteFlags() {
    var s = qnLoad();
    document.querySelectorAll('[data-qn-id]').forEach(function (c) {
      c.classList.toggle('has-notes', qnHas(s[c.getAttribute('data-qn-id')]));
    });
  }
  var openQn = null;
  var nm = document.getElementById('notes-modal');
  function renderEnt(entries) {
    var w = document.getElementById('notes-entries');
    w.innerHTML = '';
    entries.forEach(function (ent, i) {
      var row = document.createElement('div');
      row.className = 'research-row';
      row.setAttribute('data-id', ent.id || String(Date.now() + i));
      row.innerHTML = '<div class="research-row-head"><select class="ent-type"><option value="competitor">Competitor</option><option value="long-research">Long notes</option><option value="doc-type">Doc type</option><option value="sources">Sources</option></select><input class="ent-title" type="text" placeholder="Title"><button type="button" class="ent-del btn-secondary">×</button></div><textarea class="ent-body" rows="3"></textarea>';
      w.appendChild(row);
      row.querySelector('.ent-type').value = ent.type || 'competitor';
      row.querySelector('.ent-title').value = ent.title || '';
      row.querySelector('.ent-body').value = ent.body || '';
    });
    w.querySelectorAll('.ent-type,.ent-title,.ent-body').forEach(function (el) {
      el.addEventListener('input', persistQn);
      el.addEventListener('change', persistQn);
    });
    w.querySelectorAll('.ent-del').forEach(function (b) {
      b.addEventListener('click', function () {
        b.closest('.research-row').remove();
        persistQn();
      });
    });
  }
  function persistQn() {
    if (!openQn) return;
    var st = { personalNote: document.getElementById('notes-personal').value, reviewStatus: document.getElementById('notes-status').value, entries: [] };
    document.querySelectorAll('#notes-entries .research-row').forEach(function (r) {
      st.entries.push({ id: r.getAttribute('data-id'), type: r.querySelector('.ent-type').value, title: r.querySelector('.ent-title').value, body: r.querySelector('.ent-body').value });
    });
    var all = qnLoad(); all[openQn] = st; qnSave(all); refreshNoteFlags();
  }
  document.querySelectorAll('.notes-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var card = btn.closest('.card');
      openQn = card.getAttribute('data-qn-id');
      document.getElementById('notes-title').textContent = card.querySelector('.title').textContent;
      var st = qnLoad()[openQn] || { personalNote: '', reviewStatus: 'pending', entries: [] };
      document.getElementById('notes-personal').value = st.personalNote || '';
      document.getElementById('notes-status').value = st.reviewStatus || 'pending';
      renderEnt(st.entries || []);
      nm.hidden = false;
    });
  });
  document.getElementById('notes-personal').addEventListener('input', persistQn);
  document.getElementById('notes-status').addEventListener('change', persistQn);
  document.getElementById('notes-add-entry').addEventListener('click', function () {
    var st = qnLoad()[openQn] || { personalNote: '', reviewStatus: 'pending', entries: [] };
    st.entries.push({ id: String(Date.now()), type: 'competitor', title: '', body: '' });
    var all = qnLoad(); all[openQn] = st; qnSave(all); renderEnt(st.entries);
  });
  document.getElementById('notes-close').addEventListener('click', function () { nm.hidden = true; openQn = null; });
  nm.addEventListener('click', function (e) { if (e.target === nm) { nm.hidden = true; openQn = null; } });
  refreshNoteFlags();
"""

hub_script = hub_script.replace("})();", notes_js + "\n})();")

html_out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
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
{notes_modal}
{hub_script}
</body>
</html>
"""

(ROOT / "index.html").write_text(html_out, encoding="utf-8")
print("Wrote index.html,", len(awaiting) + len(earlier), "docs")