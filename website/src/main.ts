import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Side { count: string; rank: string; at: string }
interface Case { id: string; template: string; claim: string; per_question: Side; per_sql: Side }
interface Level { level: string; claim: string; per_question: { templates: string; share: string }; per_sql: { templates: string; share: string } }
interface Headline { point: string; ci: string[]; clusters: string; queries: string; templates: string; q70: string; q70_share: string; s70: string; s70_share: string }
interface Data extends StudyData { run: string; headline: Headline; cases: Case[]; coverage: Level[]; claims: { id: string; text: string; display_values: string[]; label: string }[] }

const PREFS_KEY = "study013-drawer";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function esc(s: string): string {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
}

function slotted(template: string): string {
  return esc(template).replace(/\b(variable|string|num)\b/g, '<span class="slot">$1</span>');
}

function claimItems(data: Data, ids: string[]): string {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  return `<ul class="claims">${ids.map((id) => {
    const c = byId.get(id)!;
    return `<li><p>${esc(c.text)}</p><p class="tag">${c.id}, ${esc(c.label)}</p></li>`;
  }).join("")}</ul>`;
}

function card(c: Case, withTemplate = true): string {
  return `<div class="card">
    ${withTemplate ? `<p class="sql">${slotted(c.template)}</p>` : ""}
    <dl class="tally">
      <div><dt>Per question</dt><dd><span class="num">${c.per_question.count}</span> queries, rank ${c.per_question.rank}</dd></div>
      <div><dt>Per distinct SQL</dt><dd><span class="num">${c.per_sql.count}</span> SQL strings, rank ${c.per_sql.rank}</dd></div>
    </dl>
  </div>`;
}

function chartSvg(data: Data): string {
  const W = 640, H = 300, L = 56, R = 24, T = 20, B = 48;
  const max = Number(data.headline.templates.replace(/,/g, ""));
  const x = (n: number) => L + (Math.log10(n) / Math.log10(max)) * (W - L - R);
  const y = (p: number) => T + (1 - p / 100) * (H - T - B);
  const series = (key: "per_question" | "per_sql") => data.coverage.map((r) => [Number(r[key].templates.replace(/,/g, "")), Number(r.level)] as const);
  const step = (pts: readonly (readonly [number, number])[]) => {
    let d = `M${x(1).toFixed(1)},${y(0).toFixed(1)}`;
    for (const [n, p] of pts) d += ` H${x(n).toFixed(1)} V${y(p).toFixed(1)}`;
    return d;
  };
  const xt = ["1", "10", "100", data.headline.templates];
  const yt = ["0", "50", "100"];
  const q = series("per_question"), s = series("per_sql");
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="chart-title chart-desc" class="chart">
    <title id="chart-title">Templates needed per coverage level on Spider train</title>
    <desc id="chart-desc">Two step lines over the same templates on a log axis; per question and per distinct SQL nearly overlap at every level.</desc>
    ${yt.map((t) => `<g class="grid"><line x1="${L}" x2="${W - R}" y1="${y(+t)}" y2="${y(+t)}"/><text x="${L - 8}" y="${y(+t) + 4}" text-anchor="end">${t}%</text></g>`).join("")}
    ${xt.map((t) => { const n = Number(t.replace(/,/g, "")); return `<g class="grid"><line x1="${x(n)}" x2="${x(n)}" y1="${T}" y2="${H - B}"/><text x="${x(n)}" y="${H - B + 18}" text-anchor="middle">${t}</text></g>`; }).join("")}
    <text class="axis" x="${(L + W - R) / 2}" y="${H - 8}" text-anchor="middle">templates needed, log scale</text>
    <path class="line q" d="${step(q)}"/>
    <path class="line s" d="${step(s)}"/>
    ${data.coverage.map((r, i) => `<g class="lvl" data-i="${i}">
      <circle class="dot q" cx="${x(q[i][0])}" cy="${y(q[i][1])}" r="5"/>
      <rect class="dot s" x="${x(s[i][0]) - 4.5}" y="${y(s[i][1]) - 4.5}" width="9" height="9"/>
    </g>`).join("")}
  </svg>`;
}

function render(data: Data): void {
  const h = data.headline;
  const cases = data.cases;
  const prefs = readPrefs(PREFS_KEY, { selected: "t1", compared: "t2" });
  if (!cases.some((c) => c.id === prefs.selected)) prefs.selected = "t1";
  if (!cases.some((c) => c.id === prefs.compared) || prefs.compared === prefs.selected) prefs.compared = cases.find((c) => c.id !== prefs.selected)!.id;

  app.innerHTML = `
  <section class="lead" aria-labelledby="title">
    <div class="lead-text">
      <h1 id="title">Do repeated questions inflate the head of Spider's SQL templates?</h1>
      <p class="question">Spider often pairs several paraphrased questions with one gold SQL. We asked whether counting each distinct SQL once, instead of once per question, changes how many soft templates cover 70% of Spider train.</p>
      <div class="finding" id="finding">
        <h2>Finding on Spider train, ${h.queries} queries</h2>
        <p>Inconclusive. The 70% coverage share moved by <strong class="num">${h.point}</strong> points (95% interval <span class="num">${h.ci[0]}</span> to <span class="num">${h.ci[1]}</span>, ${h.clusters} SQL clusters). We had predicted a rise of at least 1.0 point.</p>
        <p><span class="label">Per distinct SQL</span> ${h.s70} of ${h.templates} templates cover 70% of ${h.clusters} clusters, ${h.s70_share}%.</p>
        <p><span class="label">Per question, the paper's counting</span> ${h.q70} of ${h.templates} cover 70% of ${h.queries} queries, ${h.q70_share}%.</p>
      </div>
      <p><a class="action" href="#drawer">Inspect the five head templates</a></p>
    </div>
    <figure class="lead-card" aria-labelledby="saved-cap">
      <figcaption id="saved-cap">Saved example: the rank 1 template on Spider train</figcaption>
      ${card(cases[0])}
    </figure>
  </section>

  <section id="drawer" class="drawer" aria-labelledby="drawer-title">
    <h2 id="drawer-title">Spider train: the five head templates, counted per question and per distinct SQL</h2>
    <p class="note">Pick a template to see its two tallies and where they come from, compare it with another one, and export the pair.</p>
    <div class="drawer-grid">
      <fieldset class="picker">
        <legend>Template, by per-question rank</legend>
        ${cases.map((c) => `<label class="pick" for="case-${c.id}"><input type="radio" name="case" id="case-${c.id}" value="${c.id}"${c.id === prefs.selected ? " checked" : ""}><span class="sql">${slotted(c.template)}</span></label>`).join("")}
      </fieldset>
      <div class="inspect">
        <h3 id="sel-heading" class="sql"></h3>
        <div id="sel-card"></div>
        <p class="evidence" id="sel-evidence"></p>
        <label class="compare-label" for="compare">Compare with</label>
        <select id="compare">${cases.map((c) => `<option value="${c.id}">${esc(c.template)}</option>`).join("")}</select>
        <p id="relation" class="relation" aria-live="polite"></p>
        <button id="export" type="button" class="primary">Export this comparison</button>
        <p class="note">The file carries the data hash and claim C14; <code>python3 website/tools/check_export.py file.json</code> checks it against the saved run.</p>
      </div>
    </div>
  </section>

  <section class="chart-sec" aria-labelledby="chart-h">
    <h2 id="chart-h">Spider train: templates needed for each coverage level, both countings</h2>
    <div class="chart-wrap scroll-region" tabindex="0" aria-label="Coverage chart, scrolls sideways on narrow screens">${chartSvg(data)}</div>
    <p class="legend"><span class="key q"></span>Per question, ${h.queries} queries <span class="key s"></span>Per distinct SQL, ${h.clusters} clusters</p>
    <div class="controls">
      <button id="play" type="button">Step through the six levels</button>
      <button id="pause" type="button" disabled>Pause</button>
      <p id="playstate" aria-live="polite"></p>
    </div>
    <p id="readout" class="readout"></p>
    ${claimItems(data, ["C15"])}
  </section>

  <section class="more" aria-labelledby="more-h">
    <h2 id="more-h">The paper and our work</h2>
    <details id="d-paper"><summary>The paper: what it set out to do and its method</summary>
      <p>Li, Mimno and Jo ask how hard it really is to write the SQL behind natural language questions. Their argument is that the queries people need are bounded by practical use, so they follow a few recurring shapes, and fixed templates could serve much of the work that code-generating models now do.</p>
      <p>Their method in plain terms: take each gold SQL query, replace every table, column and alias name with <span class="slot">variable</span> and every literal with its type, such as <span class="slot">string</span> or <span class="slot">num</span> (Appendix D). What remains is a soft template. They count how often each template occurs across a pool drawn from several benchmarks and report how few templates cover a given share of all queries, and how templates split into frequency groups. Every query counts once, so several paraphrased questions over one SQL count several times. The paper releases no code.</p>
    </details>
    <details id="d-repro"><summary>Reproduction on Spider train: what we rebuilt and how close it came</summary>
      <p>We rewrote the Appendix D rules with the sqlglot parser and ran them on the public Spider train queries, counted per question as the paper does.</p>
      ${claimItems(data, ["C10", "C2", "C7"])}
      <p>The two head templates the paper names come out at the top. Our shares are not a like-for-like check of the paper's coverage table, because the paper pools several sources and coverage depends on pool size.</p>
    </details>
    <details id="d-ext"><summary>Our extension on Spider train: one count per distinct SQL</summary>
      ${claimItems(data, ["C1", "C3", "C4", "C6", "C9"])}
    </details>
    <details id="d-dev"><summary>Development slice, Spider validation: the estimate that did not carry over</summary>
      ${claimItems(data, ["C5"])}
    </details>
    <details id="d-checks"><summary>Checks on the Spider train run: validator and clean rerun</summary>
      ${claimItems(data, ["C11", "C12"])}
    </details>
    <details id="d-limits"><summary>Limits and what is unrun</summary>
      ${claimItems(data, ["C13"])}
      <p>The validator reads Appendix D the same way our extractor does, so a shared misreading of the paper would not be caught. The paper's own extraction output is not released.</p>
    </details>
    <details id="d-evidence"><summary>Evidence: every claim with its label</summary>
      <ul class="claims claims-table">${data.claims.map((c) => `<li><p>${esc(c.text)}</p><p class="tag">${c.id}, ${esc(c.label)}</p></li>`).join("")}</ul>
      <p class="note">Data hash <code class="hash">${data.data_sha256}</code>, from <code>${esc(data.run)}</code>.</p>
    </details>
    <details id="d-sources"><summary>Sources and licenses</summary>
      <ul>
        <li>Paper: Li, Mimno and Jo, "Are LLMs Overkill for Databases?: A Study on the Finiteness of SQL", <a href="https://arxiv.org/abs/2603.25568v1">arXiv 2603.25568v1</a>. Read only; no text or figures copied.</li>
        <li>Data: <a href="https://huggingface.co/datasets/xlangai/spider">Spider via Hugging Face</a>, CC BY-SA. Only the database name and SQL columns are read.</li>
        <li>Parser: <a href="https://pypi.org/project/sqlglot/">sqlglot</a>, MIT license.</li>
        <li>Fonts: IBM Plex Serif and IBM Plex Mono, SIL Open Font License, through Fontsource.</li>
        <li>Design review used the Unslop signs list by Damir Sokolovsky, CC BY license.</li>
      </ul>
    </details>
  </section>`;

  const byId = new Map(cases.map((c) => [c.id, c]));
  const compare = document.querySelector<HTMLSelectElement>("#compare")!;
  const relation = document.querySelector<HTMLElement>("#relation")!;

  function relationText(a: Case, b: Case): string {
    const qa = +a.per_question.rank, qb = +b.per_question.rank, sa = +a.per_sql.rank, sb = +b.per_sql.rank;
    const above = (x: number, y: number) => (x < y ? "above" : "below");
    const same = (qa < qb) === (sa < sb);
    return `Per question the selected template ranks ${above(qa, qb)} the compared one (rank ${a.per_question.rank} against ${b.per_question.rank}); per distinct SQL it ranks ${above(sa, sb)} it (rank ${a.per_sql.rank} against ${b.per_sql.rank}). ${same ? "The order is the same under both countings." : "The order swaps between the two countings."}`;
  }

  function update(): void {
    const a = byId.get(prefs.selected)!;
    for (const opt of Array.from(compare.options)) opt.disabled = opt.value === a.id;
    if (prefs.compared === a.id) prefs.compared = cases.find((c) => c.id !== a.id)!.id;
    compare.value = prefs.compared;
    const b = byId.get(prefs.compared)!;
    document.querySelector("#sel-heading")!.innerHTML = slotted(a.template);
    document.querySelector("#sel-card")!.innerHTML = card(a, false);
    document.querySelector("#sel-evidence")!.innerHTML = `Evidence: <code>${esc(data.run)}#${a.per_question.at}</code> and <code>#${a.per_sql.at}</code>, claim ${a.claim}.`;
    relation.textContent = relationText(a, b);
    writePrefs(PREFS_KEY, prefs);
  }

  document.querySelectorAll<HTMLInputElement>("input[name=case]").forEach((el) => el.addEventListener("change", () => { prefs.selected = el.value; update(); }));
  compare.addEventListener("change", () => { prefs.compared = compare.value; update(); });
  document.querySelector("#export")!.addEventListener("click", () => {
    const a = byId.get(prefs.selected)!, b = byId.get(prefs.compared)!;
    const side = (c: Case) => ({ case: c.id, template: c.template, claim: c.claim,
      per_question: { count: c.per_question.count, rank: c.per_question.rank, evidence: `${data.run}#${c.per_question.at}` },
      per_sql: { count: c.per_sql.count, rank: c.per_sql.rank, evidence: `${data.run}#${c.per_sql.at}` } });
    const same = (+a.per_question.rank < +b.per_question.rank) === (+a.per_sql.rank < +b.per_sql.rank);
    downloadJson(`study-013-${a.id}-vs-${b.id}.json`, { kind: "template comparison", selected: side(a), compared: side(b), order_same: same, relation: relationText(a, b) }, data, ["C14"]);
  });
  update();

  const levels = Array.from(document.querySelectorAll<SVGGElement>(".lvl"));
  const readout = document.querySelector<HTMLElement>("#readout")!;
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const show = (i: number) => {
    levels.forEach((g, j) => g.classList.toggle("on", j === i));
    const r = data.coverage[i];
    readout.textContent = `${r.level}% coverage: ${r.per_question.templates} templates per question (${r.per_question.share}% of ${h.templates}), ${r.per_sql.templates} per distinct SQL (${r.per_sql.share}%).`;
  };
  const pb = new Playback(data.coverage.length, 900, show, (s) => {
    playstate.textContent = s === "playing" ? "Playing, one level at a time" : s === "paused" ? "Paused" : "Showing the last level";
    pauseBtn.disabled = s !== "playing";
    playBtn.disabled = s === "playing";
  });
  const applyMotion = () => {
    playBtn.hidden = reducedMotion.matches;
    pauseBtn.hidden = reducedMotion.matches;
    if (reducedMotion.matches) {
      levels.forEach((g) => g.classList.add("on"));
      playstate.textContent = "Reduced motion: all six levels shown at once";
      readout.textContent = "";
    }
  };
  playBtn.addEventListener("click", () => { pb.reset(); pb.play(); });
  pauseBtn.addEventListener("click", () => pb.pause());
  show(3);
  applyMotion();
  reducedMotion.addEventListener("change", applyMotion);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || !Array.isArray(data.coverage) || !data.headline) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
