const STORAGE_KEY = "quality-node-review-v1";

const REVIEW_LABELS = {
  pending: "Pending review",
  "in-progress": "In progress",
  "research-done": "Research done",
  "ready-staging": "Ready for staging",
};

let state = loadState();

let catalog = null;
let activeFilter = "all";
let searchQuery = "";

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

function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  updateStats();
}

function ensureDocState(id) {
  if (!state[id]) {
    state[id] = { personalNote: "", reviewStatus: "pending", entries: [] };
  }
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

function matchesFilter(doc, docState) {
  if (activeFilter === "all") return true;
  if (activeFilter === doc.sectionId) return true;
  if (activeFilter === "has-notes") return docHasNotes(docState);
  if (activeFilter === "no-notes") return !docHasNotes(docState);
  return true;
}

function matchesSearch(doc) {
  if (!searchQuery) return true;
  const q = searchQuery.toLowerCase();
  return (
    doc.title.toLowerCase().includes(q) ||
    String(doc.row).includes(q) ||
    doc.sectionTitle.toLowerCase().includes(q)
  );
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
      refreshCardStatus(id);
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
    refreshCardStatus(id);
    applyVisibility();
  });

  parentList.appendChild(node);
}

function refreshCardStatus(id) {
  const card = document.querySelector(`.doc-card[data-doc-id="${CSS.escape(id)}"]`);
  if (!card) return;
  const docState = ensureDocState(id);
  const badge = card.querySelector(".review-status");
  badge.textContent = REVIEW_LABELS[docState.reviewStatus] || docState.reviewStatus;
  badge.dataset.status = docState.reviewStatus;
}

function renderCard(doc) {
  const tpl = document.getElementById("doc-card-template");
  const card = tpl.content.firstElementChild.cloneNode(true);
  const id = docId(doc.sectionId, doc.row);
  card.dataset.docId = id;
  card.dataset.sectionId = doc.sectionId;

  card.querySelector(".row-badge").textContent = `Row ${doc.row}`;
  card.querySelector(".section-tag").textContent = doc.sectionTitle;
  const link = card.querySelector(".doc-title a");
  link.href = doc.url;
  link.textContent = doc.title;

  const docState = ensureDocState(id);
  const personal = card.querySelector(".personal-note");
  personal.value = docState.personalNote || "";
  personal.id = `personal-${id}`;
  const label = card.querySelector(".personal-label");
  if (label) label.setAttribute("for", personal.id);

  const reviewSel = card.querySelector(".review-select");
  reviewSel.value = docState.reviewStatus || "pending";
  refreshCardStatus(id);

  personal.addEventListener("input", debounce(() => {
    ensureDocState(id).personalNote = personal.value;
    saveState();
    applyVisibility();
  }, 300));

  reviewSel.addEventListener("change", () => {
    ensureDocState(id).reviewStatus = reviewSel.value;
    saveState();
    refreshCardStatus(id);
    applyVisibility();
  });

  const list = card.querySelector(".research-list");
  for (const entry of docState.entries) {
    createResearchEntry(list, id, entry);
  }

  card.querySelector(".btn-add").addEventListener("click", () => {
    const entry = { id: uid(), type: "competitor", title: "", body: "" };
    ensureDocState(id).entries.push(entry);
    createResearchEntry(list, id, entry);
    saveState();
    applyVisibility();
    list.lastElementChild?.querySelector(".entry-body")?.focus();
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

function applyVisibility() {
  const cards = document.querySelectorAll(".doc-card");
  let visible = 0;
  cards.forEach((card) => {
    const id = card.dataset.docId;
    const sectionId = card.dataset.sectionId;
    const doc = allDocs.find((d) => docId(d.sectionId, d.row) === id);
    if (!doc) return;
    const docState = state[id];
    const show = matchesSearch(doc) && matchesFilter({ ...doc, sectionId }, docState);
    card.classList.toggle("is-hidden", !show);
    if (show) visible++;
  });
  const statsEl = document.getElementById("stats");
  const withNotes = allDocs.filter((d) => docHasNotes(state[docId(d.sectionId, d.row)])).length;
  statsEl.textContent = `Showing ${visible} of ${allDocs.length} documents · ${withNotes} with your notes`;
}

let allDocs = [];

async function init() {
  catalog = await loadCatalog();
  allDocs = flattenDocs(catalog);
  const app = document.getElementById("app");
  for (const doc of allDocs) {
    app.appendChild(renderCard(doc));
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

  document.getElementById("btn-export").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify({ version: 1, exportedAt: new Date().toISOString(), notes: state }, null, 2)], {
      type: "application/json",
    });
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

  applyVisibility();
}

function updateStats() {
  applyVisibility();
}

init().catch((err) => {
  document.getElementById("app").innerHTML = `<p class="error">Failed to load: ${err.message}</p>`;
});
