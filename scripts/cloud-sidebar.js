  var QN_CLOUD_NOTES = 'quality-node-cloud-sidebar-v1';
  function cloudLoad() {
    try { return JSON.parse(localStorage.getItem(QN_CLOUD_NOTES)) || {}; } catch (e) { return {}; }
  }
  function cloudSave(data) {
    localStorage.setItem(QN_CLOUD_NOTES, JSON.stringify(data));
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
      cloudSave({ notes: editor.innerHTML });
    }
    editor.addEventListener('input', function () {
      clearTimeout(editor._qnT);
      editor._qnT = setTimeout(persistCloud, 400);
    });
    editor.addEventListener('blur', persistCloud);
  }
  initCloudSidebar();
  document.querySelectorAll('aside .tab').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var isCloud = btn.getAttribute('data-panel') === 'cloud-research';
      document.body.classList.toggle('cloud-panel-active', isCloud);
    });
  });