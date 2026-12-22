const STORAGE_KEY = "quality-node-review-v1";

const REVIEW_LABELS = {
  pending: "Pending review",
  "in-progress": "In progress",
  "research-done": "Research done",
  "ready-staging": "Ready for staging",
};

const STATUS_ORDER = {
  pending: 0,
  "in-progress": 1,
  "research-done": 2,
  "ready-staging": 3,
};

let state = loadState();
let catalog = null;
let activeFilter = "all";
let searchQuery = "";
let sortMode = "row";
let allDocs = [];
let saveIndicatorTimer = null;

function docId(sectionId, row) {
  return `${sectionId}-row-${row}`;
}

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

function markSaving() {
  const el = document.getElementById("save-indicator");
  if (!el) return;
  el.textContent = "Saving…";
  el.classList.add("is-saving");
  el.classList.remove("is-saved");
  clearTimeout(saveIndicatorTimer);
}

function markSaved() {
  const el = document.getElementById("save-indicator");
  if (!el) return;
  el.classList.remove("is-saving");
  el.classList.add("is-saved");
  el.textContent = "Saved";
  saveIndicatorTimer = setTimeout(() => {
    el.textContent = "All changes saved";
    el.classList.remove("is-saved");
  }, 2000);
}

function saveState() {
  markSaving();
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  updateDashboard();
  markSaved();
}

function ensureDocState(id) {
  if (!state[id]) {
    state[id] = {
      personalNote: "",
      reviewStatus: "pending",
      entries: [],
      expanded: false,
    };
  }
  if (state[id].expanded === undefined) state[id].expanded = false;
  return state[id];
}

function uid() {
  return `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

async function loadCatalog() {
  const res = await fetch("./data/documents.json");
  if (!res.ok) throw new Error("Failed to load document list");
  return res.json();
}

function flattenDocs(data) {
  return data.sections.flatMap((section) =>
    section.documents.map((doc) => ({
      ...doc,
      sectionId: section.id,
      sectionTitle: section.title,
    }))
  );
}

function docHasNotes(docState) {
  if (!docState) return false;
  if (docState.personalNote?.trim()) return true;
  if (docState.reviewStatus && docState.reviewStatus !== "pending") return true;
  return (docState.entries ?? []).some((e) => e.title?.trim() || e.body?.trim());
}

function getReviewStatus(id) {
  return ensureDocState(id).reviewStatus || "pending";
}

function matchesFilter(doc, docState) {
  const id = docId(doc.sectionId, doc.row);
  const status = docState?.reviewStatus || "pending";

  if (activeFilter === "all") return true;
  if (activeFilter === doc.sectionId) return true;
  if (activeFilter.startsWith("status:")) {
    return status === activeFilter.replace("status:", "");
  }
  if (activeFilter === "has-notes") return docHasNotes(docState);
  if (activeFilter === "no-notes") return !docHasNotes(docState);
  return true;
}

function matchesSearch(doc) {
  if (!searchQuery) return true;
  const q = searchQuery.toLowerCase();
  const id = docId(doc.sectionId, doc.row);
  const ds = state[id];
  const inNotes = (ds?.personalNote || "").toLowerCase().includes(q);
  const inResearch = (ds?.entries || []).some(
    (e) => (e.title + e.body).toLowerCase().includes(q)
  );
  return (
    doc.title.toLowerCase().includes(q) ||
    String(doc.row).includes(q) ||
    doc.sectionTitle.toLowerCase().includes(q) ||
    inNotes ||
    inResearch
  );
}

function sortDocs(docs) {
  const list = [...docs];
  if (sortMode === "row") {
    list.sort((a, b) => a.row - b.row);
  } else if (sortMode === "title") {
    list.sort((a, b) => a.title.localeCompare(b.title));
  } else if (sortMode === "status") {
    list.sort((a, b) => {
      const sa = STATUS_ORDER[getReviewStatus(docId(a.sectionId, a.row))] ?? 0;
      const sb = STATUS_ORDER[getReviewStatus(docId(b.sectionId, b.row))] ?? 0;
      if (sa !== sb) return sa - sb;
      return a.row - b.row;
    });
  }
  return list;
}

function setCardExpanded(card, expanded, persist = true) {
  const id = card.dataset.docId;
  card.classList.toggle("is-collapsed", !expanded);
  const details = card.querySelector(".doc-card-details");
  const toggle = card.querySelector(".doc-toggle");
  if (details) details.hidden = !expanded;
  if (toggle) toggle.setAttribute("aria-expanded", String(expanded));
  if (persist) {
    ensureDocState(id).expanded = expanded;
    saveState();
  }
}

function setAllExpanded(expanded) {
  document.querySelectorAll(".doc-card").forEach((card) => {
    if (!card.classList.contains("is-hidden")) {
      setCardExpanded(card, expanded, false);
      ensureDocState(card.dataset.docId).expanded = expanded;
    }
  });
  saveState();
}

function applyStatusUi(card, status) {
  const badge = card.querySelector(".review-status");
  const dot = card.querySelector(".status-dot");
  const sel = card.querySelector(".review-select");
  if (badge) {
    badge.textContent = REVIEW_LABELS[status] || status;
    badge.dataset.status = status;
  }
  if (dot) dot.dataset.status = status;
  if (sel) sel.value = status;
}

function refreshNoteIndicator(card, docState) {
  const ind = card.querySelector(".note-indicator");
  if (ind) ind.hidden = !docHasNotes(docState);
}

function addResearchEntry(card, type = "personal") {
  const id = card.dataset.docId;
  const list = card.querySelector(".research-list");
  const entry = { id: uid(), type, title: "", body: "" };
  ensureDocState(id).entries.push(entry);
  createResearchEntry(list, id, entry);
  if (!card.classList.contains("is-collapsed")) {
    list.lastElementChild?.querySelector(".entry-body")?.focus();
  }
}

function createResearchEntry(parentList, id, entryData) {
  const tpl = document.getElementById("research-entry-template");
  const node = tpl.content.firstElementChild.cloneNode(true);
  const typeSel = node.querySelector(".entry-type");
  const titleIn = node.querySelector(".entry-title");
  const bodyTa = node.querySelector(".entry-body");
  const delBtn = node.querySelector(".btn-delete");

  typeSel.value = entryData.type || "personal";
  titleIn.value = entryData.title || "";
  bodyTa.value = entryData.body || "";
  node.dataset.entryId = entryData.id;
  node.dataset.type = typeSel.value;

  const persist = () => {
    const docState = ensureDocState(id);
    const entry = docState.entries.find((e) => e.id === entryData.id);
    if (entry) {
      entry.type = typeSel.value;
      entry.title = titleIn.value;
      entry.body = bodyTa.value;
      node.dataset.type = typeSel.value;
      saveState();
      const card = parentList.closest(".doc-card");
      if (card) refreshNoteIndicator(card, docState);
    }
  };

  typeSel.addEventListener("change", persist);
  titleIn.addEventListener("input", debounce(persist, 300));
  bodyTa.addEventListener("input", debounce(persist, 300));

  delBtn.addEventListener("click", () => {
    const docState = ensureDocState(id);
    docState.entries = docState.entries.filter((e) => e.id !== entryData.id);
    node.remove();
    saveState();
    const card = parentList.closest(".doc-card");
    if (card) refreshNoteIndicator(card, docState);
  });

  parentList.appendChild(node);
}

function renderNavItem(doc) {
  const tpl = document.getElementById("nav-item-template");
  const btn = tpl.content.firstElementChild.cloneNode(true);
  const id = docId(doc.sectionId, doc.row);
  btn.dataset.navFor = id;
  btn.querySelector(".nav-row").textContent = `${doc.row}`;
  btn.querySelector(".nav-title").textContent = doc.title;
  const status = getReviewStatus(id);
  btn.querySelector(".nav-dot").dataset.status = status;

  btn.addEventListener("click", () => scrollToDoc(id, true));
  return btn;
}

function scrollToDoc(id, expand = false) {
  const card = document.querySelector(`.doc-card[data-doc-id="${CSS.escape(id)}"]`);
  if (!card || card.classList.contains("is-hidden")) return;
  if (expand) setCardExpanded(card, true, true);
  card.scrollIntoView({ behavior: "smooth", block: "start" });
  card.classList.remove("is-highlight");
  void card.offsetWidth;
  card.classList.add("is-highlight");
  setActiveNav(id);
}

function setActiveNav(id) {
  document.querySelectorAll(".nav-item").forEach((n) => {
    n.classList.toggle("is-active", n.dataset.navFor === id);
  });
}

function renderCard(doc) {
  const tpl = document.getElementById("doc-card-template");
  const card = tpl.content.firstElementChild.cloneNode(true);
  const id = docId(doc.sectionId, doc.row);
  card.dataset.docId = id;
  card.dataset.sectionId = doc.sectionId;

  card.querySelector(".row-badge").textContent = `Row ${doc.row}`;
  card.querySelector(".section-tag").textContent = doc.sectionTitle;
  card.querySelector(".doc-title").textContent = doc.title;
  card.querySelector(".btn-open").href = doc.url;

  const docState = ensureDocState(id);
  const personal = card.querySelector(".personal-note");
  personal.value = docState.personalNote || "";
  personal.id = `personal-${id}`;
  const label = card.querySelector(".personal-label");
  if (label) label.setAttribute("for", personal.id);

  applyStatusUi(card, docState.reviewStatus || "pending");
  refreshNoteIndicator(card, docState);
  setCardExpanded(card, !!docState.expanded, false);

  const toggle = card.querySelector(".doc-toggle");
  toggle.addEventListener("click", () => {
    const expanded = card.classList.contains("is-collapsed");
    setCardExpanded(card, expanded);
  });

  card.querySelector(".summary-body").addEventListener("click", (e) => {
    if (e.target.closest("a, select, button")) return;
    const expanded = card.classList.contains("is-collapsed");
    setCardExpanded(card, expanded);
  });

  personal.addEventListener("input", debounce(() => {
    ensureDocState(id).personalNote = personal.value;
    saveState();
    refreshNoteIndicator(card, ensureDocState(id));
  }, 300));

  card.querySelector(".review-select").addEventListener("change", (e) => {
    ensureDocState(id).reviewStatus = e.target.value;
    applyStatusUi(card, e.target.value);
    saveState();
    refreshNoteIndicator(card, ensureDocState(id));
  });

  card.querySelectorAll(".btn-quick").forEach((btn) => {
    btn.addEventListener("click", () => {
      setCardExpanded(card, true);
      addResearchEntry(card, btn.dataset.quickType);
    });
  });

  const list = card.querySelector(".research-list");
  for (const entry of docState.entries) {
    createResearchEntry(list, id, entry);
  }

  card.querySelector(".btn-add").addEventListener("click", () => {
    setCardExpanded(card, true);
    addResearchEntry(card, "personal");
  });

  return card;
}

function debounce(fn, ms) {
  let t;
  return (...args) => {
    clearTimeout(t);
    t = setTimeout(() => fn(...args), ms);
  };
}

function updateProgress() {
  const counts = { pending: 0, "in-progress": 0, "research-done": 0, "ready-staging": 0 };
  allDocs.forEach((d) => {
    const s = getReviewStatus(docId(d.sectionId, d.row));
    counts[s] = (counts[s] || 0) + 1;
  });

  const ready = counts["ready-staging"];
  const pct = allDocs.length ? Math.round((ready / allDocs.length) * 100) : 0;
  const fill = document.getElementById("progress-fill");
  const bar = document.getElementById("progress-bar");
  const pctEl = document.getElementById("progress-pct");
  if (fill) fill.style.width = `${pct}%`;
  if (bar) {
    bar.setAttribute("aria-valuenow", String(ready));
    bar.setAttribute("aria-valuemax", String(allDocs.length));
  }
  if (pctEl) pctEl.textContent = `${ready}/${allDocs.length}`;

  const chips = document.getElementById("progress-chips");
  if (chips) {
    chips.innerHTML = [
      ["Pending", counts.pending],
      ["In progress", counts["in-progress"]],
      ["Research done", counts["research-done"]],
      ["Ready", counts["ready-staging"]],
    ]
      .map(([label, n]) => `<span class="progress-chip">${label}: <strong>${n}</strong></span>`)
      .join("");
  }
}

function applyVisibility() {
  const ordered = sortDocs(allDocs);
  const app = document.getElementById("app");
  ordered.forEach((doc) => {
    const id = docId(doc.sectionId, doc.row);
    const card = app.querySelector(`.doc-card[data-doc-id="${CSS.escape(id)}"]`);
    if (card) app.appendChild(card);
  });

  let visible = 0;
  document.querySelectorAll(".doc-card").forEach((card) => {
    const id = card.dataset.docId;
    const doc = allDocs.find((d) => docId(d.sectionId, d.row) === id);
    if (!doc) return;
    const docState = state[id];
    const show = matchesSearch(doc) && matchesFilter(doc, docState);
    card.classList.toggle("is-hidden", !show);
    if (show) visible++;
  });

  document.querySelectorAll(".nav-item").forEach((nav) => {
    const card = document.querySelector(`.doc-card[data-doc-id="${CSS.escape(nav.dataset.navFor)}"]`);
    nav.classList.toggle("is-hidden-nav", !card || card.classList.contains("is-hidden"));
  });

  const statsEl = document.getElementById("stats");
  const withNotes = allDocs.filter((d) => docHasNotes(state[docId(d.sectionId, d.row)])).length;
  if (statsEl) {
    statsEl.textContent = `Showing ${visible} of ${allDocs.length} documents · ${withNotes} with your notes`;
  }

  const empty = document.getElementById("empty-state");
  if (empty) empty.hidden = visible > 0;

  updateProgress();
}

function updateDashboard() {
  applyVisibility();
  allDocs.forEach((doc) => {
    const id = docId(doc.sectionId, doc.row);
    const card = document.querySelector(`.doc-card[data-doc-id="${CSS.escape(id)}"]`);
    if (!card) return;
    const st = getReviewStatus(id);
    applyStatusUi(card, st);
    const nav = document.querySelector(`.nav-item[data-nav-for="${CSS.escape(id)}"]`);
    if (nav) nav.querySelector(".nav-dot").dataset.status = st;
    refreshNoteIndicator(card, state[id]);
  });
}

async function init() {
  catalog = await loadCatalog();
  allDocs = flattenDocs(catalog);

  const app = document.getElementById("app");
  const navList = document.getElementById("doc-nav-list");

  for (const doc of allDocs) {
    app.appendChild(renderCard(doc));
    navList.appendChild(renderNavItem(doc));
  }

  document.querySelectorAll(".filter-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".filter-chip").forEach((b) => b.classList.remove("is-active"));
      btn.classList.add("is-active");
      activeFilter = btn.dataset.filter;
      applyVisibility();
    });
  });

  document.getElementById("search").addEventListener("input", (e) => {
    searchQuery = e.target.value.trim();
    applyVisibility();
  });

  document.getElementById("sort").addEventListener("change", (e) => {
    sortMode = e.target.value;
    applyVisibility();
  });

  document.getElementById("btn-expand-all").addEventListener("click", () => setAllExpanded(true));
  document.getElementById("btn-collapse-all").addEventListener("click", () => setAllExpanded(false));

  document.getElementById("btn-clear-filters").addEventListener("click", () => {
    activeFilter = "all";
    searchQuery = "";
    document.getElementById("search").value = "";
    document.querySelectorAll(".filter-chip").forEach((b) => b.classList.remove("is-active"));
    document.querySelector('.filter-chip[data-filter="all"]').classList.add("is-active");
    applyVisibility();
  });

  document.getElementById("btn-export").addEventListener("click", () => {
    const blob = new Blob(
      [JSON.stringify({ version: 1, exportedAt: new Date().toISOString(), notes: state }, null, 2)],
      { type: "application/json" }
    );
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `quality-node-notes-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  });

  document.getElementById("btn-import").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const text = await file.text();
      const data = JSON.parse(text);
      const imported = data.notes ?? data;
      if (typeof imported !== "object") throw new Error("Invalid format");
      state = { ...state, ...imported };
      saveState();
      location.reload();
    } catch (err) {
      alert("Could not import file: " + (err.message || "invalid JSON"));
    }
    e.target.value = "";
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && !/input|textarea|select/i.test(document.activeElement?.tagName)) {
      e.preventDefault();
      document.getElementById("search").focus();
    }
  });

  const observer = new IntersectionObserver(
    (entries) => {
      const visible = entries
        .filter((en) => en.isIntersecting)
        .sort((a, b) => b.intersectionRatio - a.intersectionRatio);
      if (visible[0]) {
        const id = visible[0].target.dataset.docId;
        if (id) setActiveNav(id);
      }
    },
    { rootMargin: "-20% 0px -60% 0px", threshold: [0, 0.25, 0.5] }
  );

  document.querySelectorAll(".doc-card").forEach((card) => observer.observe(card));

  applyVisibility();
}

init().catch((err) => {
  document.getElementById("app").innerHTML = `<p class="error">Failed to load: ${err.message}</p>`;
});