  var QN_CLOUD_NOTES = 'quality-node-cloud-sidebar-v1';
  function cloudLoad() {
    try {
      var d = JSON.parse(localStorage.getItem(QN_CLOUD_NOTES)) || {};
      if (typeof d.notes !== 'string') d.notes = d.notes || '';
      if (!Array.isArray(d.links)) d.links = [];
      return d;
    } catch (e) {
      return { notes: '', links: [] };
    }
  }
  function cloudSave(data) {
    localStorage.setItem(QN_CLOUD_NOTES, JSON.stringify(data));
  }
  function cleanClaudeUrl(raw) {
    var s = String(raw || '').trim();
    var m = s.match(/https?:\/\/(?:www\.)?claude\.ai\/(?:share|artifact)\/[a-zA-Z0-9_-]+/);
    return m ? m[0] : null;
  }
  function cloudKindFromUrl(url) {
    return url.indexOf('/artifact/') !== -1 ? 'Claude artifact' : 'Claude share';
  }
  function renderCloudUserLinks() {
    var grid = document.getElementById('cloud-user-grid');
    if (!grid) return;
    var links = cloudLoad().links || [];
    grid.innerHTML = '';
    if (!links.length) {
      grid.innerHTML = '<p class="note" style="grid-column: 1 / -1; margin: 0;">No links yet — click <strong>+</strong> to add one.</p>';
      return;
    }
    links.forEach(function (item, idx) {
      var card = document.createElement('div');
      card.className = 'card cloud-card-user';
      card.setAttribute('data-cloud-url', item.url);
      var rm = document.createElement('button');
      rm.type = 'button';
      rm.className = 'remove';
      rm.setAttribute('aria-label', 'Remove');
      rm.textContent = '\u00d7';
      rm.addEventListener('click', function () {
        var data = cloudLoad();
        data.links = (data.links || []).filter(function (_, i) { return i !== idx; });
        cloudSave(data);
        renderCloudUserLinks();
      });
      var title = document.createElement('div');
      title.className = 'title';
      title.textContent = item.label || item.title || 'Claude link';
      var kind = document.createElement('div');
      kind.className = 'kind';
      kind.textContent = item.note || cloudKindFromUrl(item.url);
      var open = document.createElement('a');
      open.className = 'cloud-open';
      open.href = item.url;
      open.target = '_blank';
      open.rel = 'noopener noreferrer';
      open.textContent = 'Open in new tab';
      card.appendChild(rm);
      card.appendChild(title);
      card.appendChild(kind);
      card.appendChild(open);
      grid.appendChild(card);
    });
  }
  function initCloudSidebar() {
    var editor = document.getElementById('cloud-notes-editor');
    if (!editor) return;
    var stored = cloudLoad().notes || '';
    if (typeof setRteHtml === 'function') setRteHtml(editor, stored);
    else editor.innerHTML = stored || '';
    var wrap = editor.closest('.rte-wrap');
    var toolbar = wrap && wrap.querySelector('.rte-toolbar');
    if (toolbar && typeof buildToolbar === 'function' && typeof wireRte === 'function') {
      buildToolbar(toolbar, editor);
      wireRte(editor);
    }
    function persistCloud() {
      var data = cloudLoad();
      data.notes = editor.innerHTML;
      cloudSave(data);
    }
    editor.addEventListener('input', function () {
      clearTimeout(editor._qnT);
      editor._qnT = setTimeout(persistCloud, 400);
    });
    editor.addEventListener('blur', persistCloud);
    renderCloudUserLinks();
  }
  function initCloudAddModal() {
    var modal = document.getElementById('cloud-add-modal');
    if (!modal) return;
    var err = document.getElementById('cloud-add-error');
    var urlIn = document.getElementById('cloud-add-url');
    var titleIn = document.getElementById('cloud-add-title-input');
    var noteIn = document.getElementById('cloud-add-note');
    function closeCloudAdd() {
      modal.hidden = true;
    }
    window.qnOpenCloudAddModal = function () {
      err.textContent = '';
      urlIn.value = '';
      titleIn.value = '';
      noteIn.value = '';
      modal.hidden = false;
      urlIn.focus();
    };
    document.getElementById('cloud-add-close').addEventListener('click', closeCloudAdd);
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeCloudAdd();
    });
    document.getElementById('cloud-add-confirm').addEventListener('click', function () {
      var url = cleanClaudeUrl(urlIn.value);
      var label = titleIn.value.trim();
      var note = noteIn.value.trim();
      if (!url) {
        err.textContent = 'Paste a valid Claude share or artifact link (claude.ai/share/… or claude.ai/artifact/…).';
        urlIn.focus();
        return;
      }
      if (!label) {
        label = cloudKindFromUrl(url) + ' link';
      }
      var data = cloudLoad();
      data.links = data.links || [];
      if (data.links.some(function (row) { return row.url === url; })) {
        err.textContent = 'That link is already in Your added links.';
        return;
      }
      data.links.push({ url: url, label: label, note: note || cloudKindFromUrl(url) });
      cloudSave(data);
      urlIn.value = '';
      titleIn.value = '';
      noteIn.value = '';
      err.textContent = '';
      renderCloudUserLinks();
      closeCloudAdd();
    });
    modal.addEventListener('paste', function (e) {
      var text = (e.clipboardData || window.clipboardData).getData('text');
      var url = cleanClaudeUrl(text);
      if (!url) return;
      e.preventDefault();
      urlIn.value = url;
      if (!titleIn.value.trim()) titleIn.value = cloudKindFromUrl(url) + ' link';
      titleIn.focus();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !modal.hidden) closeCloudAdd();
    });
  }
  initCloudSidebar();
  initCloudAddModal();
  var cloudAddInline = document.getElementById('cloud-add-inline');
  if (cloudAddInline) {
    cloudAddInline.addEventListener('click', function () {
      if (typeof window.qnOpenCloudAddModal === 'function') window.qnOpenCloudAddModal();
    });
  }
  document.querySelectorAll('aside .tab').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var isCloud = btn.getAttribute('data-panel') === 'cloud-research';
      document.body.classList.toggle('cloud-panel-active', isCloud);
    });
  });
  if (document.getElementById('cloud-research') && document.getElementById('cloud-research').classList.contains('show')) {
    document.body.classList.add('cloud-panel-active');
  }