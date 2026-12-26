  var QN_NOTES = 'quality-node-review-v1';
  var QN_NOTE_SEEDS = __NOTE_SEEDS__;
  var QN_TAB_CONFIG = __TAB_CONFIG__;
  var QN_TAB_DEFAULT = [
    { id: 'overview', label: 'Overview', ref: 'personal' },
    { id: 'uae-kw', label: 'UAE keywords', ref: null },
    { id: 'global-kw', label: 'Global keywords', ref: null },
    { id: 'uae-comp', label: 'UAE competitors', ref: null },
    { id: 'global-comp', label: 'Global competitors', ref: null },
    { id: 'cloud', label: 'Cloud important research', ref: null },
    { id: 'manual', label: 'My manual search', ref: null }
  ];
  function qnLoad() { try { return JSON.parse(localStorage.getItem(QN_NOTES)) || {}; } catch (e) { return {}; } }
  function qnSave(s) { localStorage.setItem(QN_NOTES, JSON.stringify(s)); }
  function qnSeedCopy(qid) {
    var raw = QN_NOTE_SEEDS[qid];
    if (!raw) return null;
    return JSON.parse(JSON.stringify(raw));
  }
  function getTabConfig(qid) {
    if (QN_TAB_CONFIG[qid] && QN_TAB_CONFIG[qid].length) return QN_TAB_CONFIG[qid];
    return QN_TAB_DEFAULT;
  }
  function htmlText(h) {
    if (!h) return '';
    var d = document.createElement('div');
    d.innerHTML = h;
    return (d.textContent || d.innerText || '').replace(/\s+/g, ' ').trim();
  }
  function tabManualHasContent(st) {
    if (!st || !st.research || !st.research.tabs) return false;
    return Object.keys(st.research.tabs).some(function (tid) {
      return htmlText((st.research.tabs[tid] || {}).manual);
    });
  }
  function qnHas(st) {
    if (!st) return false;
    if (tabManualHasContent(st)) return true;
    if (htmlText(st.personalNote)) return true;
    return (st.entries || []).some(function (e) { return (e.title || '').trim() || htmlText(e.body); });
  }
  function migrateResearch(st, qid) {
    var cfg = getTabConfig(qid);
    if (st.research && st.research.tabs) {
      cfg.forEach(function (t) {
        if (!st.research.tabs[t.id]) st.research.tabs[t.id] = { manual: '' };
      });
      return st;
    }
    var tabs = {};
    cfg.forEach(function (t) {
      if (!tabs[t.id]) tabs[t.id] = { manual: '' };
    });
    var refToTab = {};
    cfg.forEach(function (t) {
      if (t.ref && t.ref !== 'personal') refToTab[t.ref] = t.id;
    });
    if (htmlText(st.personalNote)) {
      if (tabs.overview) tabs.overview.manual = st.personalNote;
      else if (tabs.summary) tabs.summary.manual = st.personalNote;
    }
    (st.entries || []).forEach(function (e) {
      var tid = refToTab[e.id];
      if (tid && htmlText(e.body)) tabs[tid].manual = e.body;
      else if (e.type === 'competitor' && tabs.competitors && !htmlText(tabs.competitors.manual)) tabs.competitors.manual = e.body;
      else if (e.type === 'long-research' && tabs.keywords && !htmlText(tabs.keywords.manual)) tabs.keywords.manual = e.body;
      else if (tid === 'manual' && htmlText(e.body)) tabs.manual.manual = e.body;
    });
    st.research = { activeTab: cfg[0].id, tabs: tabs };
    return st;
  }
  function readStateFromDom(st) {
    var cfg = getTabConfig(openQn);
    if (!st.research) st.research = { activeTab: cfg[0].id, tabs: {} };
    st.research.tabs = st.research.tabs || {};
    cfg.forEach(function (t) {
      var manualEl = document.querySelector('.qn-tab-manual[data-tab-id="' + t.id + '"]');
      st.research.tabs[t.id] = { manual: manualEl ? manualEl.innerHTML : ((st.research.tabs[t.id] || {}).manual || '') };
    });
    var activeBtn = document.querySelector('#notes-research-tabs button.on');
    if (activeBtn) st.research.activeTab = activeBtn.getAttribute('data-tab-id');
    return st;
  }
  function syncPersonalFromTabs(st) {
    var t = st.research && st.research.tabs;
    if (!t) return;
    if (t.overview && htmlText(t.overview.manual)) st.personalNote = t.overview.manual;
    else if (t.summary && htmlText(t.summary.manual)) st.personalNote = t.summary.manual;
  }
  function qnApplySeeds() {
    var all = qnLoad();
    var changed = false;
    Object.keys(QN_NOTE_SEEDS).forEach(function (qid) {
      var cur = all[qid] ? migrateResearch(JSON.parse(JSON.stringify(all[qid])), qid) : null;
      if (!cur || !qnHas(cur)) {
        var seed = qnSeedCopy(qid);
        if (seed) {
          all[qid] = migrateResearch(seed, qid);
          changed = true;
        }
      }
    });
    if (changed) qnSave(all);
  }
  function setRteHtml(el, raw) {
    if (!el) return;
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
        var sp = document.createElement('span');
        sp.style.width = '4px';
        toolbar.appendChild(sp);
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
  function tabReferenceHtml(qid, tabId) {
    var tpl = document.getElementById('builtin-' + qid + '-' + tabId);
    if (!tpl || !htmlText(tpl.innerHTML)) return '';
    return '<p class="qn-builtin-label">Pre-filled research</p>' + tpl.innerHTML;
  }
  function updateTabIndicators(st) {
    var tabs = (st.research && st.research.tabs) || {};
    document.querySelectorAll('#notes-research-tabs button').forEach(function (btn) {
      var tid = btn.getAttribute('data-tab-id');
      btn.classList.toggle('has-user', htmlText((tabs[tid] || {}).manual));
    });
  }
  function switchResearchTab(tabId) {
    document.querySelectorAll('#notes-research-tabs button').forEach(function (btn) {
      var on = btn.getAttribute('data-tab-id') === tabId;
      btn.classList.toggle('on', on);
      btn.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    document.querySelectorAll('.qn-research-panel').forEach(function (p) {
      p.classList.toggle('show', p.getAttribute('data-tab-id') === tabId);
    });
    var all = qnLoad();
    if (openQn && all[openQn] && all[openQn].research) all[openQn].research.activeTab = tabId;
    if (openQn) { qnSave(all); }
  }
  function buildResearchUI(qid, st) {
    var cfg = getTabConfig(qid);
    var tabBar = document.getElementById('notes-research-tabs');
    var panels = document.getElementById('notes-research-panels');
    tabBar.innerHTML = '';
    panels.innerHTML = '';
    var tabData = (st.research && st.research.tabs) || {};
    cfg.forEach(function (t) {
      var b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('data-tab-id', t.id);
      b.setAttribute('role', 'tab');
      b.textContent = t.label;
      b.addEventListener('click', function () {
        persistQn();
        switchResearchTab(t.id);
      });
      tabBar.appendChild(b);
      var panel = document.createElement('div');
      panel.className = 'qn-research-panel';
      panel.setAttribute('data-tab-id', t.id);
      panel.setAttribute('role', 'tabpanel');
      var refHtml = tabReferenceHtml(qid, t.id);
      var refBlock = refHtml ? '<div class="qn-builtin-research qn-tab-reference">' + refHtml + '</div>' : '';
      var isCloud = t.id === 'cloud';
      var hint = isCloud
        ? 'Curated cloud research links (Drive, Sheets, shared docs). Pre-filled links above when provided; add yours below.'
        : 'Add competitors, keywords, or notes you find manually (Google, Ahrefs, etc.) in the editor below.';
      var manualLabel = isCloud ? 'Your cloud research links' : 'Your manual search';
      var placeholder = isCloud
        ? 'Paste cloud links — Google Drive, Sheets, Docs, Notion…'
        : 'Paste links, queries, screenshots notes…';
      panel.innerHTML =
        '<p class="qn-panel-hint">' + hint + '</p>' +
        refBlock +
        '<div class="field-label">' + manualLabel + '</div>' +
        '<div class="rte-wrap"><div class="rte-toolbar"></div>' +
        '<div class="qn-tab-manual rte-body" contenteditable="true" data-tab-id="' + t.id + '" data-placeholder="' + placeholder + '"></div></div>';
      panels.appendChild(panel);
      var manualEl = panel.querySelector('.qn-tab-manual');
      setRteHtml(manualEl, (tabData[t.id] || {}).manual || '');
      wireRte(manualEl);
    });
    updateTabIndicators(st);
    var start = (st.research && st.research.activeTab) || cfg[0].id;
    if (!cfg.some(function (c) { return c.id === start; })) start = cfg[0].id;
    switchResearchTab(start);
  }
  function persistQn() {
    if (!openQn) return;
    var all = qnLoad();
    var st = all[openQn] || {};
    st.reviewStatus = document.getElementById('notes-status').value;
    readStateFromDom(st);
    syncPersonalFromTabs(st);
    st.entries = st.entries || [];
    all[openQn] = st;
    qnSave(all);
    updateTabIndicators(st);
    refreshNoteFlags();
  }
  function refreshNoteFlags() {
    var s = qnLoad();
    document.querySelectorAll('[data-qn-id]').forEach(function (c) {
      var id = c.getAttribute('data-qn-id');
      var st = s[id];
      if (st) migrateResearch(st, id);
      c.classList.toggle('has-notes', qnHas(st));
    });
  }
  document.querySelectorAll('.notes-btn').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var card = btn.closest('.card');
      openQn = card.getAttribute('data-qn-id');
      document.getElementById('notes-title').textContent = card.querySelector('.title').textContent;
      var all = qnLoad();
      var st = all[openQn] ? JSON.parse(JSON.stringify(all[openQn])) : {};
      if (!qnHas(st) && QN_NOTE_SEEDS[openQn]) {
        st = migrateResearch(qnSeedCopy(openQn) || st, openQn);
      } else {
        st = migrateResearch(st, openQn);
      }
      if (QN_NOTE_SEEDS[openQn] && QN_NOTE_SEEDS[openQn].reviewStatus && st.reviewStatus === 'pending') {
        st.reviewStatus = QN_NOTE_SEEDS[openQn].reviewStatus;
      }
      document.getElementById('notes-status').value = st.reviewStatus || 'pending';
      buildResearchUI(openQn, st);
      all[openQn] = st;
      qnSave(all);
      nm.hidden = false;
    });
  });
  document.getElementById('notes-status').addEventListener('change', persistQn);
  document.getElementById('notes-close').addEventListener('click', function () { persistQn(); nm.hidden = true; openQn = null; });
  nm.addEventListener('click', function (e) { if (e.target === nm) { persistQn(); nm.hidden = true; openQn = null; } });
  qnApplySeeds();
  refreshNoteFlags();