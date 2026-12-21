const paths = {
  search: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/>',
  save: '<path d="M6 3h12q1 0 1 2v16l-7-4-7 4V5q0-2 1-2Z"/>',
  flask: '<path d="M9 3h6m-5 0v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  sparkle: '<path d="M10 4q0 8 8 9-8 1-8 9-1-8-9-9 8-1 9-9ZM19 2v6m-3-3h6"/>',
  pin: '<path d="M20 10q0 5-8 12-8-7-8-12a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.8"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4m10-4v4M3 10h18"/>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  down: '<path d="m6 9 6 6 6-6"/>',
  x: '<path d="M6 6l12 12M6 18 18 6"/>',
  arrow: '<path d="M4 12h16m-7-7 7 7-7 7"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
};
const $ = (s) => document.querySelector(s),
  $$ = (s) => [...document.querySelectorAll(s)];
const icon = (k) =>
  `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[k]}</svg>`;
$$("[data-icon]").forEach((el) => (el.innerHTML = icon(el.dataset.icon)));
const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
const examples = [
  "Navy school bag with a damaged zip at Terminal 3",
  "Black Sony headset with a ripped left ear pad at North Station",
  "Yellow Yale keys with a star charm near Downtown Plaza",
];
const names = {
  keyword: "Keyword Search",
  vector: "Semantic Search",
  hybrid: "Hybrid Search",
  hybrid_reranked: "Hybrid Search + Reranking",
};
const descriptions = {
  keyword: "SQLite · BM25",
  vector: "ChromaDB · BGE",
  hybrid: "BM25 + ChromaDB · RRF",
  hybrid_reranked: "RRF + attribute scoring",
};
const form = $("#searchForm"),
  fields = form.elements,
  modal = $("#modal"),
  listing = $("#listing");
// Keep the original storage key so previously saved items are still available.
const saved = new Set(JSON.parse(localStorage.getItem("findit-saved") || "[]"));
let info,
  view = "find",
  mode = "hybrid_reranked",
  last = {},
  requestNumber = 0,
  show = 8,
  timer,
  items = new Map();
function alertUser(text) {
  clearTimeout(timer);
  $("#toast").textContent = text;
  $("#toast").hidden = false;
  timer = setTimeout(() => ($("#toast").hidden = true), 3200);
}
async function api(path, body) {
  const r = await fetch(
    "/api/" + path,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {},
  );
  const data = await r.json();
  if (!r.ok)
    throw Error(typeof data.detail === "string" ? data.detail : "Check the fields and try again.");
  return data;
}
const dateText = (day) =>
  new Date(day + "T00:00:00").toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
function when(day) {
  const ago = (Date.parse(info.today) - Date.parse(day)) / 86400000;
  return ago === 0 ? "Today" : ago === 1 ? "Yesterday" : dateText(day).slice(0, -5);
}
const options = (arr, label) =>
  (label ? `<option value="">${label}</option>` : "") +
  arr.map((x) => `<option>${esc(x)}</option>`).join("");
const title = (r) =>
  esc([r.color, r.brand === "Unbranded" ? "" : r.brand, r.kind].filter(Boolean).join(" "));
function bookmark(r) {
  return `<button aria-label="${saved.has(r.id) ? "Unsave" : "Save"} ${title(r)}" aria-pressed="${saved.has(r.id)}" class="bookmark" data-save="${r.id}">${icon("save")}</button>`;
}
function card(r) {
  items.set(r.id, r);
  return `<article><button class="card" data-open="${r.id}">${art(r)}<div class="description">
 <h3>${title(r)}</h3>${r.matches ? `<p class="feature">${esc(r.detail)}</p>` : ""}<div class="meta"><span>${icon("pin")}${esc(r.location)}</span><span>${icon("clock")}${when(r.day)}</span></div></div></button>${bookmark(r)}</article>`;
}
function toggle(id) {
  if (saved.has(id)) saved.delete(id);
  else saved.add(id);
  localStorage.setItem("findit-saved", JSON.stringify([...saved]));
  badge();
  $$('[data-save="' + id + '"]').forEach((b) => (b.outerHTML = bookmark(items.get(id))));
  if (view === "saved") navigate("saved");
}
function badge() {
  $("#badge").textContent = saved.size || "";
  $("#count").textContent = info.count.toLocaleString("en-US");
}
function syncForm() {
  $$(".filters select").forEach((s) => {
    const caption = s.parentNode.querySelector("span");
    if (caption) caption.textContent = s.selectedOptions[0]?.textContent || "";
  });
  $("#clear").hidden = ![...new FormData(form).values()].some(Boolean);
}
function graphTrace(data) {
  const steps = data.workflow || [];
  if (!steps.length) return "";
  const both = steps.includes("chroma") && steps.includes("bm25");
  const labels = {
    interpret: both ? "Interpret clues" : "Read query",
    chroma: "ChromaDB", bm25: both ? "BM25 + ChromaDB in parallel" : "BM25",
    rank: both ? "Combine ranks" : "Rank", rerank: "Rerank", review: "Review",
    no_match: "No match", clarify: data.clarification ? "Ask for a clue" : "Check missing clues",
    fetch_report: "Retrieve report", answer_report: data.model ? "Answer with Qwen" : "Show extract"
  };
  const path = steps.filter(id => !(both && id === "chroma"))
    .map(id => `<span>${esc(labels[id] || id)}</span>`).join('<i aria-hidden="true">→</i>');
  return `<div class="graphPath" aria-label="Executed LangGraph nodes">${path}</div>`;
}

function render(data) {
  const { hits, ms, clarification: c, clues } = data;
  listing.classList.toggle("results", Boolean(last.query && view === "find"));
  const searching = view === "find" && last.query;
  const header = view === "saved" ? "Saved items" : searching ? "Best matches" : "Recently found";
  const buttons = Object.keys(names)
    .map((m) => `<button data-mode="${m}" aria-pressed="${mode === m}">${names[m]}</button>`)
    .join("");
  const notice = data.notice ? `<p class="notice">${esc(data.notice)}</p>` : "";
  const sample = c
    ? `<div class="clarify">${icon("sparkle")}<b>${esc(c.question)}</b>${c.options.map((x) => `<button data-refine="${esc(x)}">${esc(x)}</button>`).join("")}</div>`
    : "";
  listing.innerHTML = `<div class="listHeader"><h2>${header}</h2>
 ${searching ? `<div class="switch">${buttons}</div>` : view === "find" ? `<span class="demo">Demo data · ${dateText(info.today)}</span>` : ""}</div>
 ${searching && ms != null ? `<div class="diagnosis"><details class="graphToggle"><summary>LangGraph</summary>${graphTrace(data)}</details>${descriptions[mode]} · ${ms} ms ${clues && Object.keys(clues).length ? " · Detected " + Object.values(clues).map(esc).join(", ") : ""}</div>${notice}${sample}` : ""}
 ${
   hits.length
     ? `<div class="cards">${hits.slice(0, show).map(card).join("")}</div>
 ${hits.length > show ? '<button id="more" class="secondary">Show more ' + icon("down") + "</button>" : ""}`
     : `<div class="empty">${view === "saved" ? "Use the bookmark on an item to save it on this device." : "No matches found. Try a broader description or remove a filter."}</div>`
 }`;
  if ($("#more"))
    $("#more").onclick = () => {
      show += 8;
      render(data);
    };
}
async function search() {
  const n = ++requestNumber;
  show = 8;
  syncForm();
  const params = { ...Object.fromEntries(new FormData(form)), mode };
  form.setAttribute("aria-busy", "true");
  try {
    const data = await api("search", params);
    if (n === requestNumber) {
      last = params;
      render(data);
    }
  } catch (e) {
    alertUser(e.message);
  } finally {
    form.removeAttribute("aria-busy");
  }
}
async function navigate(page) {
  const n = ++requestNumber;
  view = page;
  show = 8;
  $$("[data-page]").forEach((b) => b.classList.toggle("active", b.dataset.page === page));
  $("#find").hidden = page !== "find";
  listing.hidden = page === "lab";
  $("#lab").hidden = page !== "lab";
  if (page === "find") await search();
  if (page === "saved") {
    const hits = await Promise.all(
      [...saved].reverse().map((id) => api("reports/" + id).catch(() => null)),
    );
    if (n === requestNumber) render({ hits: hits.filter(Boolean) });
  }
  if (page === "lab") lab();
}
function dialog(html) {
  modal.innerHTML = `<button class="close" aria-label="Close">${icon("x")}</button>` + html;
  modal.querySelector(".close").onclick = () => modal.close();
  if (!modal.open) modal.showModal();
  modal.scrollTop = 0;
}
function detail(id) {
  const r = items.get(id);
  dialog(`<div class="detailHero">${art(r)}${bookmark(r)}</div><div class="inside">
 <small>${id.startsWith("FND") ? "Simulated report" : "Local report"} · ${id} · Illustration only</small>
 <h2>${title(r)}</h2><p>${esc(r.detail)}</p>
 <p class="row">${icon("pin")}${esc(r.location)} · ${esc(r.spot)}</p>
 <p class="row">${icon("calendar")}${dateText(r.day)}</p>
 ${r.matches ? `<div class="trace"><b>Retrieval evidence</b><p>Semantic rank ${r.vector_rank || "—"} · BM25 rank ${r.keyword_rank || "—"} · Cosine ${r.cosine ?? "—"}</p>${r.matches.length ? "Matched " + r.matches.join(", ") : ""}</div>` : ""}
 <h3>Ask about this report</h3><form id="ask"><input required minlength="2" maxlength="200" aria-label="Question about item" placeholder="Where exactly was it found?"><button class="primary">Ask</button></form>
 <div id="answer" aria-live="polite"></div></div>`);
  const f = $("#ask"),
    answer = $("#answer");
  f.onsubmit = async (e) => {
    e.preventDefault();
    const q = f.querySelector("input").value.trim();
    if (!q) return;
    f.querySelector("button").disabled = true;
    answer.textContent = "Reading report…";
    try {
      const data = await api("reports/" + id + "/ask", { question: q });
      const method = {quoted:"Local Qwen · source quote", field:"Report field", declined:"Insufficient evidence", extract:"Offline report extract"};
      answer.innerHTML = `<p>${esc(data.answer)}</p><small>LangGraph · ${method[data.status]}</small>
        <details class="source"><summary>Check source [${esc(data.citation)}]</summary><p>${esc(data.source)}</p></details>`;
      answer.scrollIntoView({block:"nearest"});
    } catch (e) {
      answer.textContent = e.message;
    } finally {
      f.querySelector("button").disabled = false;
    }
  };
}
function newReport() {
  dialog(`<div class="inside"><h2>Report a find</h2><p>Saved only in this local demo. Leave out names, contact details and other personal information.</p>
 <form id="submitReport">
 <label>Category<select name="kind" required>${options(info.kinds, "Choose a category")}</select></label>
 <label>Color<select name="color" required>${options(info.colors, "Choose a color")}</select></label>
 <label>Brand (optional)<input name="brand" maxlength="40" placeholder="e.g. Nike"></label>
 <label>Date found<input name="day" type="date" required value="${info.today}" max="${info.today}"></label>
 <label class="wide">Location<select name="location" required>${options(info.places, "Choose a location")}</select></label>
 <label class="wide">Distinctive features<textarea required name="detail" minlength="3" maxlength="160" placeholder="Describe any identifying marks or details"></textarea></label>
 <button class="primary wide">Save found item</button><span class="err wide" role="alert"></span>
 </form></div>`);
  $("#submitReport").onsubmit = async (e) => {
    e.preventDefault();
    const f = e.target;
    f.querySelector("button").disabled = true;
    try {
      const r = await api("reports", Object.fromEntries(new FormData(f)));
      info.count++;
      badge();
      form.reset();
      fields.query.value = r.id;
      mode = "hybrid_reranked";
      modal.close();
      await navigate("find");
      alertUser("Saved locally · " + r.id);
    } catch (e) {
      f.querySelector(".err").textContent = e.message;
      f.querySelector("button").disabled = false;
    }
  };
}
function lab() {
  const b = info.benchmark;
  $("#lab").innerHTML = `<button id="jumpEval" class="primary">View evaluation ↓</button><h1>Retrieval lab</h1>
 <p>Compare four ways to search the same reports. Open a result to inspect its retrieval evidence.</p>
 <form id="compare"><input aria-label="Compare a query" maxlength="300" required value="${esc(last.query || examples[0])}"><button class="primary">Compare</button></form>
 <div id="columns"></div><div id="labGraph"></div><section id="evaluation"></section>`;
  $("#jumpEval").onclick = () => $("#evaluation").scrollIntoView();
  evaluation($("#evaluation"), b, $("#compare"));
  const f = $("#compare"),
    cols = $("#columns");
  f.onsubmit = async (e) => {
    e.preventDefault();
    const query = f.querySelector("input").value.trim();
    if (!query) return;
    f.querySelector("button").disabled = true;
    try {
      const methods = Object.keys(names);
      const results = await Promise.all(methods.map((mode) => api("search", { query, mode })));
      const trace = graphTrace(results[methods.indexOf("hybrid_reranked")]);
      $("#labGraph").innerHTML = trace ? `<h3>LangGraph · Hybrid Search + Reranking</h3>${trace}` : "";
      cols.innerHTML = results
        .map(
          (set, i) => `<section><h3>${names[methods[i]]}</h3>
 <small>${descriptions[methods[i]]} · ${set.ms ?? 0} ms</small>
 ${
   set.hits
     .slice(0, 5)
     .map((r, j) => {
       const key = methods[i] + r.id;
       items.set(key, r);
       return `<button data-open="${key}">${j + 1}. ${title(r)}<small>${r.id} · ${esc(r.location)}</small></button>`;
     })
     .join("") || "<p>No matches</p>"
 }</section>`,
        )
        .join("");
    } catch (e) {
      alertUser(e.message);
    } finally {
      f.querySelector("button").disabled = false;
    }
  };
  f.requestSubmit();
}
document.onclick = (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  const d = b.dataset;
  if (d.page) navigate(d.page);
  if (d.save) toggle(d.save);
  if (d.open) {
    const r = items.get(d.open);
    items.set(r.id, r);
    detail(r.id);
  }
  if (d.mode) {
    mode = d.mode;
    search();
  }
  if (d.example) {
    form.reset();
    fields.query.value = examples[d.example];
    mode = "hybrid_reranked";
    search();
  }
  if (d.refine) {
    fields.query.value = (last.query + " " + d.refine).slice(0, 300);
    search();
  }
};
form.onsubmit = (e) => {
  e.preventDefault();
  search();
};
form.oninput = syncForm;
form.onchange = (e) => {
  if (e.target.tagName === "SELECT") search();
};
$("#clear").onclick = () => {
  form.reset();
  mode = "hybrid_reranked";
  search();
  fields.query.focus();
};
$("#report").onclick = newReport;
modal.onclick = (e) => {
  if (e.target === modal) {
    const { left, top, right, bottom } = modal.getBoundingClientRect();
    if (e.clientX < left || e.clientX > right || e.clientY < top || e.clientY > bottom)
      modal.close();
  }
};
async function boot() {
  info = await api("info");
  badge();
  if (matchMedia("(max-width:650px)").matches) fields.query.placeholder = "Describe what you lost…";
  $("#clock").textContent = "Simulated reports · " + dateText(info.today);
  fields.kind.innerHTML = options(info.kinds, "All categories");
  fields.location.innerHTML = options(info.places, "All locations");
  fields.day.innerHTML =
    '<option value="">Any date</option>' +
    Array.from({ length: 90 }, (_, i) => {
      const day = new Date(Date.parse(info.today) - 86400000 * i).toISOString().slice(0, 10);
      return `<option value="${day}">${when(day)}</option>`;
    }).join("");
  $$(".filters select").forEach((s) => {
    const caption = document.createElement("span");
    caption.setAttribute("aria-hidden", "true");
    s.before(caption);
  });
  await search();
}
boot().catch((e) => alertUser("Unable to load reports. " + e.message));
