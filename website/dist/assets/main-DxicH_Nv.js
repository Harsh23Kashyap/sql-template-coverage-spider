(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))a(r);new MutationObserver(r=>{for(const o of r)if(o.type==="childList")for(const p of o.addedNodes)p.tagName==="LINK"&&p.rel==="modulepreload"&&a(p)}).observe(document,{childList:!0,subtree:!0});function n(r){const o={};return r.integrity&&(o.integrity=r.integrity),r.referrerPolicy&&(o.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?o.credentials="include":r.crossOrigin==="anonymous"?o.credentials="omit":o.credentials="same-origin",o}function a(r){if(r.ep)return;r.ep=!0;const o=n(r);fetch(r.href,o)}})();async function I(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const s=await t.json();if(s.schema!==1||!Array.isArray(s.claims))throw new Error("unexpected data shape");return s}function R(t,s,n,a){const r={schema:1,package_version:n.package_version,data_sha256:n.data_sha256,claim_ids:a,exported_at:new Date().toISOString(),...s},o=new Blob([JSON.stringify(r,null,1)],{type:"application/json"}),p=document.createElement("a");p.href=URL.createObjectURL(o),p.download=t,p.click(),URL.revokeObjectURL(p.href)}const S=window.matchMedia("(prefers-reduced-motion: reduce)");class B{constructor(s,n,a,r){this.steps=s,this.intervalMs=n,this.onStep=a,this.onState=r,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(S.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}function H(t,s){try{const n=localStorage.getItem(t);if(!n)return s;const a=JSON.parse(n);return typeof a=="object"&&a!==null?{...s,...a}:s}catch{return s}}function D(t,s){try{localStorage.setItem(t,JSON.stringify(s))}catch{}}const M="study013-drawer",m=document.querySelector("#status"),P=document.querySelector("#error"),k=document.querySelector("#app");function y(t){return t.replace(/[&<>"]/g,s=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[s])}function _(t){return y(t).replace(/\b(variable|string|num)\b/g,'<span class="slot">$1</span>')}function q(t,s){const n=new Map(t.claims.map(a=>[a.id,a]));return`<ul class="claims">${s.map(a=>{const r=n.get(a);return`<li><p>${y(r.text)}</p><p class="tag">${r.id}, ${y(r.label)}</p></li>`}).join("")}</ul>`}function E(t,s=!0){return`<div class="card">
    ${s?`<p class="sql">${_(t.template)}</p>`:""}
    <dl class="tally">
      <div><dt>Per question</dt><dd><span class="num">${t.per_question.count}</span> queries, rank ${t.per_question.rank}</dd></div>
      <div><dt>Per distinct SQL</dt><dd><span class="num">${t.per_sql.count}</span> SQL strings, rank ${t.per_sql.rank}</dd></div>
    </dl>
  </div>`}function F(t){const x=Number(t.headline.templates.replace(/,/g,"")),u=l=>56+Math.log10(l)/Math.log10(x)*560,h=l=>20+(1-l/100)*232,b=l=>t.coverage.map(e=>[Number(e[l].templates.replace(/,/g,"")),Number(e.level)]),g=l=>{let e=`M${u(1).toFixed(1)},${h(0).toFixed(1)}`;for(const[i,c]of l)e+=` H${u(i).toFixed(1)} V${h(c).toFixed(1)}`;return e},w=["1","10","100",t.headline.templates],L=["0","50","100"],f=b("per_question"),v=b("per_sql");return`<svg viewBox="0 0 640 300" role="img" aria-labelledby="chart-title chart-desc" class="chart">
    <title id="chart-title">Templates needed per coverage level on Spider train</title>
    <desc id="chart-desc">Two step lines over the same templates on a log axis; per question and per distinct SQL nearly overlap at every level.</desc>
    ${L.map(l=>`<g class="grid"><line x1="56" x2="616" y1="${h(+l)}" y2="${h(+l)}"/><text x="48" y="${h(+l)+4}" text-anchor="end">${l}%</text></g>`).join("")}
    ${w.map(l=>{const e=Number(l.replace(/,/g,""));return`<g class="grid"><line x1="${u(e)}" x2="${u(e)}" y1="20" y2="252"/><text x="${u(e)}" y="270" text-anchor="middle">${l}</text></g>`}).join("")}
    <text class="axis" x="${672/2}" y="292" text-anchor="middle">templates needed, log scale</text>
    <path class="line q" d="${g(f)}"/>
    <path class="line s" d="${g(v)}"/>
    ${t.coverage.map((l,e)=>`<g class="lvl" data-i="${e}">
      <circle class="dot q" cx="${u(f[e][0])}" cy="${h(f[e][1])}" r="5"/>
      <rect class="dot s" x="${u(v[e][0])-4.5}" y="${h(v[e][1])-4.5}" width="9" height="9"/>
    </g>`).join("")}
  </svg>`}function N(t){const s=t.headline,n=t.cases,a=H(M,{selected:"t1",compared:"t2"});n.some(e=>e.id===a.selected)||(a.selected="t1"),(!n.some(e=>e.id===a.compared)||a.compared===a.selected)&&(a.compared=n.find(e=>e.id!==a.selected).id),k.innerHTML=`
  <section class="lead" aria-labelledby="title">
    <div class="lead-text">
      <h1 id="title">Do repeated questions inflate the head of Spider's SQL templates?</h1>
      <p class="question">Spider often pairs several paraphrased questions with one gold SQL. We asked whether counting each distinct SQL once, instead of once per question, changes how many soft templates cover 70% of Spider train.</p>
      <div class="finding" id="finding">
        <h2>Finding on Spider train, ${s.queries} queries</h2>
        <p>Inconclusive. The 70% coverage share moved by <strong class="num">${s.point}</strong> points (95% interval <span class="num">${s.ci[0]}</span> to <span class="num">${s.ci[1]}</span>, ${s.clusters} SQL clusters). We had predicted a rise of at least 1.0 point.</p>
        <p><span class="label">Per distinct SQL</span> ${s.s70} of ${s.templates} templates cover 70% of ${s.clusters} clusters, ${s.s70_share}%.</p>
        <p><span class="label">Per question, the paper's counting</span> ${s.q70} of ${s.templates} cover 70% of ${s.queries} queries, ${s.q70_share}%.</p>
      </div>
      <p><a class="action" href="#drawer">Inspect the five head templates</a></p>
    </div>
    <figure class="lead-card" aria-labelledby="saved-cap">
      <figcaption id="saved-cap">Saved example: the rank 1 template on Spider train</figcaption>
      ${E(n[0])}
    </figure>
  </section>

  <section id="drawer" class="drawer" aria-labelledby="drawer-title">
    <h2 id="drawer-title">Spider train: the five head templates, counted per question and per distinct SQL</h2>
    <p class="note">Pick a template to see its two tallies and where they come from, compare it with another one, and export the pair.</p>
    <div class="drawer-grid">
      <fieldset class="picker">
        <legend>Template, by per-question rank</legend>
        ${n.map(e=>`<label class="pick" for="case-${e.id}"><input type="radio" name="case" id="case-${e.id}" value="${e.id}"${e.id===a.selected?" checked":""}><span class="sql">${_(e.template)}</span></label>`).join("")}
      </fieldset>
      <div class="inspect">
        <h3 id="sel-heading" class="sql"></h3>
        <div id="sel-card"></div>
        <p class="evidence" id="sel-evidence"></p>
        <label class="compare-label" for="compare">Compare with</label>
        <select id="compare">${n.map(e=>`<option value="${e.id}">${y(e.template)}</option>`).join("")}</select>
        <p id="relation" class="relation" aria-live="polite"></p>
        <button id="export" type="button" class="primary">Export this comparison</button>
        <p class="note">The file carries the data hash and claim C14; <code>python3 website/tools/check_export.py file.json</code> checks it against the saved run.</p>
      </div>
    </div>
  </section>

  <section class="chart-sec" aria-labelledby="chart-h">
    <h2 id="chart-h">Spider train: templates needed for each coverage level, both countings</h2>
    <div class="chart-wrap scroll-region" tabindex="0" aria-label="Coverage chart, scrolls sideways on narrow screens">${F(t)}</div>
    <p class="legend"><span class="key q"></span>Per question, ${s.queries} queries <span class="key s"></span>Per distinct SQL, ${s.clusters} clusters</p>
    <div class="controls">
      <button id="play" type="button">Step through the six levels</button>
      <button id="pause" type="button" disabled>Pause</button>
      <p id="playstate" aria-live="polite"></p>
    </div>
    <p id="readout" class="readout"></p>
    ${q(t,["C15"])}
  </section>

  <section class="more" aria-labelledby="more-h">
    <h2 id="more-h">The paper and our work</h2>
    <details id="d-paper"><summary>The paper: what it set out to do and its method</summary>
      <p>Li, Mimno and Jo ask how hard it really is to write the SQL behind natural language questions. Their argument is that the queries people need are bounded by practical use, so they follow a few recurring shapes, and fixed templates could serve much of the work that code-generating models now do.</p>
      <p>Their method in plain terms: take each gold SQL query, replace every table, column and alias name with <span class="slot">variable</span> and every literal with its type, such as <span class="slot">string</span> or <span class="slot">num</span> (Appendix D). What remains is a soft template. They count how often each template occurs across a pool drawn from several benchmarks and report how few templates cover a given share of all queries, and how templates split into frequency groups. Every query counts once, so several paraphrased questions over one SQL count several times. The paper releases no code.</p>
    </details>
    <details id="d-repro"><summary>Reproduction on Spider train: what we rebuilt and how close it came</summary>
      <p>We rewrote the Appendix D rules with the sqlglot parser and ran them on the public Spider train queries, counted per question as the paper does.</p>
      ${q(t,["C10","C2","C7"])}
      <p>The two head templates the paper names come out at the top. Our shares are not a like-for-like check of the paper's coverage table, because the paper pools several sources and coverage depends on pool size.</p>
    </details>
    <details id="d-ext"><summary>Our extension on Spider train: one count per distinct SQL</summary>
      ${q(t,["C1","C3","C4","C6","C9"])}
    </details>
    <details id="d-dev"><summary>Development slice, Spider validation: the estimate that did not carry over</summary>
      ${q(t,["C5"])}
    </details>
    <details id="d-checks"><summary>Checks on the Spider train run: validator and clean rerun</summary>
      ${q(t,["C11","C12"])}
    </details>
    <details id="d-limits"><summary>Limits and what is unrun</summary>
      ${q(t,["C13"])}
      <p>The validator reads Appendix D the same way our extractor does, so a shared misreading of the paper would not be caught. The paper's own extraction output is not released.</p>
    </details>
    <details id="d-evidence"><summary>Evidence: every claim with its label</summary>
      <ul class="claims claims-table">${t.claims.map(e=>`<li><p>${y(e.text)}</p><p class="tag">${e.id}, ${y(e.label)}</p></li>`).join("")}</ul>
      <p class="note">Data hash <code class="hash">${t.data_sha256}</code>, from <code>${y(t.run)}</code>.</p>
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
  </section>`;const r=new Map(n.map(e=>[e.id,e])),o=document.querySelector("#compare"),p=document.querySelector("#relation");function x(e,i){const c=+e.per_question.rank,$=+i.per_question.rank,d=+e.per_sql.rank,C=+i.per_sql.rank,T=(Q,O)=>Q<O?"above":"below",j=c<$==d<C;return`Per question the selected template ranks ${T(c,$)} the compared one (rank ${e.per_question.rank} against ${i.per_question.rank}); per distinct SQL it ranks ${T(d,C)} it (rank ${e.per_sql.rank} against ${i.per_sql.rank}). ${j?"The order is the same under both countings.":"The order swaps between the two countings."}`}function u(){const e=r.get(a.selected);for(const c of Array.from(o.options))c.disabled=c.value===e.id;a.compared===e.id&&(a.compared=n.find(c=>c.id!==e.id).id),o.value=a.compared;const i=r.get(a.compared);document.querySelector("#sel-heading").innerHTML=_(e.template),document.querySelector("#sel-card").innerHTML=E(e,!1),document.querySelector("#sel-evidence").innerHTML=`Evidence: <code>${y(t.run)}#${e.per_question.at}</code> and <code>#${e.per_sql.at}</code>, claim ${e.claim}.`,p.textContent=x(e,i),D(M,a)}document.querySelectorAll("input[name=case]").forEach(e=>e.addEventListener("change",()=>{a.selected=e.value,u()})),o.addEventListener("change",()=>{a.compared=o.value,u()}),document.querySelector("#export").addEventListener("click",()=>{const e=r.get(a.selected),i=r.get(a.compared),c=d=>({case:d.id,template:d.template,claim:d.claim,per_question:{count:d.per_question.count,rank:d.per_question.rank,evidence:`${t.run}#${d.per_question.at}`},per_sql:{count:d.per_sql.count,rank:d.per_sql.rank,evidence:`${t.run}#${d.per_sql.at}`}}),$=+e.per_question.rank<+i.per_question.rank==+e.per_sql.rank<+i.per_sql.rank;R(`study-013-${e.id}-vs-${i.id}.json`,{kind:"template comparison",selected:c(e),compared:c(i),order_same:$,relation:x(e,i)},t,["C14"])}),u();const h=Array.from(document.querySelectorAll(".lvl")),b=document.querySelector("#readout"),g=document.querySelector("#play"),w=document.querySelector("#pause"),L=document.querySelector("#playstate"),f=e=>{h.forEach((c,$)=>c.classList.toggle("on",$===e));const i=t.coverage[e];b.textContent=`${i.level}% coverage: ${i.per_question.templates} templates per question (${i.per_question.share}% of ${s.templates}), ${i.per_sql.templates} per distinct SQL (${i.per_sql.share}%).`},v=new B(t.coverage.length,900,f,e=>{L.textContent=e==="playing"?"Playing, one level at a time":e==="paused"?"Paused":"Showing the last level",w.disabled=e!=="playing",g.disabled=e==="playing"}),l=()=>{g.hidden=S.matches,w.hidden=S.matches,S.matches&&(h.forEach(e=>e.classList.add("on")),L.textContent="Reduced motion: all six levels shown at once",b.textContent="")};g.addEventListener("click",()=>{v.reset(),v.play()}),w.addEventListener("click",()=>v.pause()),f(3),l(),S.addEventListener("change",l)}async function A(){m.setAttribute("aria-busy","true"),m.textContent="Loading saved results",m.hidden=!1,P.hidden=!0;try{const t=await I();if(!Array.isArray(t.cases)||!Array.isArray(t.coverage)||!t.headline)throw new Error("unexpected data shape");N(t),k.hidden=!1,k.setAttribute("data-ready",""),m.setAttribute("aria-busy","false"),m.textContent="Saved results loaded",m.hidden=!0}catch{m.setAttribute("aria-busy","false"),m.textContent="",P.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{A()});A();
