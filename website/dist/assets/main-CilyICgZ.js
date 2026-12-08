(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const a of document.querySelectorAll('link[rel="modulepreload"]'))n(a);new MutationObserver(a=>{for(const i of a)if(i.type==="childList")for(const p of i.addedNodes)p.tagName==="LINK"&&p.rel==="modulepreload"&&n(p)}).observe(document,{childList:!0,subtree:!0});function o(a){const i={};return a.integrity&&(i.integrity=a.integrity),a.referrerPolicy&&(i.referrerPolicy=a.referrerPolicy),a.crossOrigin==="use-credentials"?i.credentials="include":a.crossOrigin==="anonymous"?i.credentials="omit":i.credentials="same-origin",i}function n(a){if(a.ep)return;a.ep=!0;const i=o(a);fetch(a.href,i)}})();async function P(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const s=await e.json();if(s.schema!==1||!Array.isArray(s.claims))throw new Error("unexpected data shape");return s}function H(e,s){try{const o=localStorage.getItem(e);if(!o)return s;const n=JSON.parse(o);return typeof n=="object"&&n!==null?{...s,...n}:s}catch{return s}}function O(e,s){try{localStorage.setItem(e,JSON.stringify(s))}catch{}}const L=window.matchMedia("(prefers-reduced-motion: reduce)");class q{constructor(s,o,n,a){this.steps=s,this.intervalMs=o,this.onStep=n,this.onState=a,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(L.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}function B(e,s,o,n){const a={schema:1,package_version:o.package_version,data_sha256:o.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...s},i=new Blob([JSON.stringify(a,null,1)],{type:"application/json"}),p=document.createElement("a");p.href=URL.createObjectURL(i),p.download=e,p.click(),URL.revokeObjectURL(p.href)}const R="lexichash-bench",E={top10:"Top-10 mean (our extension)",top1_tb10:"Max, ties split by the top-10 mean",top1:"Max (the paper's LexicHash score)",minhash_k12:"MinHash k=12",minhash_k16:"MinHash k=16"},A={top10:"Top-10 mean",top1_tb10:"Max + tie split",top1:"Max",minhash_k12:"MinHash k=12",minhash_k16:"MinHash k=16"},$=document.querySelector("#status"),j=document.querySelector("#error"),h=document.querySelector("#app"),v=e=>e.replace(/[&<>"]/g,s=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[s]),S=e=>e.toFixed(3),N=e=>e.toFixed(4),T=e=>(e>=0?"+":"-")+Math.abs(e).toFixed(3);function l(e,s){const o=e.claims.find(n=>n.id===s);if(!o)throw new Error(`claim ${s} missing`);return`${v(o.text)} <span class="cid">${s}</span>`}function F(){return`<figure class="strips" aria-labelledby="strips-cap">
  <pre class="strip" aria-hidden="true"><span class="shared">ACGTTGCA</span>CTTAG
<span class="pad">    </span><span class="shared">ACGTTGCA</span>GATCC</pre>
  <figcaption id="strips-cap">Schematic, not data: two hashed k-mers from two reads. LexicHash scores a pair by how long a prefix they share (bracketed); a longer shared prefix means a longer exact match.</figcaption>
</figure>`}function I(e,s){const x=d=>8+(d-.4)/.44999999999999996*348,f=s.map((d,g)=>{const u=e.scores[d].auc_prc,m=24+g*40;return`<g class="${d==="top10"?"ours":""}"><text x="8" y="${m-6}" class="lab">${v(A[d])}</text>
      <line x1="8" x2="${x(u)}" y1="${m+6}" y2="${m+6}" class="bar"/><circle cx="${x(u)}" cy="${m+6}" r="5" class="dot"/>
      <text x="${x(u)+10}" y="${m+10}" class="val">${S(u)}</text></g>`}).join("");return`<svg viewBox="0 0 420 ${24+s.length*40}" role="img" aria-labelledby="ladder-title" class="ladder">
    <title id="ladder-title">AUC-PRC of five scores on simulated dataset seed ${e.seed}; axis from ${.4} to ${.85}</title>${f}</svg>`}function D(e,s){const o=["top10","top1_tb10","top1","minhash_k12"],g=r=>48+(r+.5)*(576/s.length),u=r=>16+(1-(r-.55)/.29999999999999993)*244,m=[.6,.7,.8].map(r=>`<line x1="48" x2="624" y1="${u(r)}" y2="${u(r)}" class="grid"/><text x="40" y="${u(r)+4}" class="tick" text-anchor="end">${r.toFixed(1)}</text>`).join(""),y=(r,t,c)=>r==="top10"?`<circle cx="${t}" cy="${c}" r="6" class="s-ours"/>`:r==="top1_tb10"?`<rect x="${t-4.5}" y="${c-4.5}" width="9" height="9" class="s-mid"/>`:r==="top1"?`<circle cx="${t}" cy="${c}" r="5" class="s-base"/>`:`<path d="M${t-5} ${c-5}L${t+5} ${c+5}M${t+5} ${c-5}L${t-5} ${c+5}" class="s-mh"/>`,k=s.map((r,t)=>o.map(c=>y(c,g(t),u(r.scores[c].auc_prc))).join("")+`<text x="${g(t)}" y="280" class="tick" text-anchor="middle">${r.seed}</text>`).join(""),w=o.map(r=>`<li><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">${y(r,8,8)}</svg>${v(E[r])}</li>`).join(""),C=s.map(r=>`<tr><th scope="row">${r.seed}</th>${o.map(t=>`<td>${S(r.scores[t].auc_prc)}</td>`).join("")}</tr>`).join("");return`<div class="scroll-region" tabindex="0" role="region" aria-label="AUC-PRC dot chart, scrolls sideways on narrow screens">
    <svg viewBox="0 0 640 300" class="dots" role="img" aria-labelledby="dots-title"><title id="dots-title">AUC-PRC per simulated dataset for four scores; the top-10 mean sits above the max on every dataset</title>${m}${k}
    <text x="${688/2}" y="296" class="tick" text-anchor="middle">dataset seed</text></svg></div>
    <ul class="legend">${w}</ul>
    <details><summary>The same values as a table</summary><div class="scroll-region" tabindex="0" role="region" aria-label="AUC-PRC table">
    <table><thead><tr><th scope="col">Seed</th>${o.map(r=>`<th scope="col">${v(A[r])}</th>`).join("")}</tr></thead><tbody>${C}</tbody></table></div></details>
    <p class="note">${l(e,"C3")}</p>`}function G(e){const s=e.datasets,o=e.methods,n=s.map(t=>t.seed),a=H(R,{seed:n[0],a:"top10",b:"top1"});n.includes(a.seed)||(a.seed=n[0]),o.includes(a.a)||(a.a="top10"),o.includes(a.b)||(a.b="top1");const i=s[0],p=t=>o.map(c=>`<option value="${c}"${c===t?" selected":""}>${v(E[c])}</option>`).join("");h.innerHTML=`
<section class="hero" aria-labelledby="q">
  <div class="claimcol">
    <p class="kicker">Read overlap detection, simulated long reads</p>
    <h1 id="q">Does averaging the 10 longest LexicHash matches rank read overlaps better than the longest one?</h1>
    <p class="lede">LexicHash scores a pair of reads by the longest exact match it finds across its hash masks. We kept the same sketches and averaged the 10 longest matches instead.</p>
    <dl class="pair-list facts">
      <dt>Finding</dt><dd>${l(e,"C1")}</dd>
      <dt>Size of the gain</dt><dd>${l(e,"C2")}</dd>
      <dt>Control</dt><dd>${l(e,"C3")}</dd>
    </dl>
    <p><button type="button" id="open-first" class="primary">Open seed ${i.seed} in the bench</button></p>
  </div>
  <figure class="example">
    <figcaption><strong>One saved dataset, seed ${i.seed}.</strong> AUC-PRC of each score on the same ${i.n_pairs.toLocaleString("en-US")} pairs, ${i.n_pos.toLocaleString("en-US")} of them true overlaps. Simulated reads.</figcaption>
    ${I(i,o)}
  </figure>
</section>

<section class="halves" aria-label="The paper and our work">
  <article aria-labelledby="paper-h">
    <h2 id="paper-h">The paper, on real PacBio NCTC reads</h2>
    ${F()}
    <p><strong>What it set out to do.</strong> Estimate which pairs of long reads overlap without fixing a k-mer size in advance, the choice MinHash forces on its user.</p>
    <p><strong>Method in plain terms.</strong> Each read is reduced to one hashed entry per random mask: the smallest k-mer under that mask's lexicographic order. Two reads are compared by the length of the prefix their entries share, and the pair's score is the longest such prefix across all masks.</p>
    <p><strong>What it reported.</strong> ${l(e,"C9")}</p>
  </article>
  <article aria-labelledby="ours-h">
    <h2 id="ours-h">Our runs, on simulated reads</h2>
    <h3>Reproduction: the paper's ordering, simulated reads</h3>
    <p>${l(e,"C10")}</p>
    <p>${l(e,"C8")}</p>
    <h3>Extension: the top-10 mean, 8 sealed simulated datasets</h3>
    <p>${l(e,"C2")}</p>
    <p>${l(e,"C5")}</p>
    <p>${l(e,"C6")}</p>
    <p>${l(e,"C7")}</p>
    <h3>Checks on the extension run</h3>
    <p>${l(e,"C11")}</p>
    <p>${l(e,"C12")}</p>
  </article>
</section>

<section aria-labelledby="chart-h" class="chart">
  <h2 id="chart-h">AUC-PRC on each of 8 sealed simulated datasets</h2>
  ${D(e,s)}
</section>

<section aria-labelledby="bench-h" class="bench" id="bench">
  <h2 id="bench-h">Dataset bench: simulated reads, sealed seeds</h2>
  <p class="note">Pick a dataset, read its evidence, compare two scores and export the comparison. Values are the per-dataset rows behind ${e.dataset_claim_ids&&e.dataset_claim_ids.join(", ")}.</p>
  <div class="bench-grid">
    <div class="rail">
      <h3 id="rail-h">Datasets</h3>
      <ul class="seeds" aria-labelledby="rail-h">${n.map(t=>`<li><button type="button" data-seed="${t}" aria-pressed="false">Seed ${t}</button></li>`).join("")}</ul>
      <p class="play"><button type="button" id="play">Step through all datasets</button> <span id="playstate" aria-live="polite">paused</span></p>
    </div>
    <div class="sheet">
      <h3 id="sheet-h">Evidence</h3>
      <div id="evidence"></div>
      <h3>Compare two scores</h3>
      <div class="compare">
        <label>Score A <select id="pick-a">${p(a.a)}</select></label>
        <label>Score B <select id="pick-b">${p(a.b)}</select></label>
      </div>
      <p id="result" aria-live="polite"></p>
      <p><button type="button" id="export" class="primary">Export this comparison (JSON)</button></p>
      <p class="note">The export carries the data hash and claim ids; <code>tools/check_export.py</code> accepts it only if every value matches the shipped data.</p>
    </div>
  </div>
</section>

<section class="more" aria-labelledby="more-h">
  <h2 id="more-h">Methods, limits, evidence and sources</h2>
  <details><summary>Methods: how the simulated runs were set up</summary>
    <p>${l(e,"C4")}</p>
    <p>${l(e,"C14")}</p>
    <p>Reads were simulated from a random genome so every true overlap is known exactly. LexicHash was reimplemented from the paper's description; MinHash uses one hash per function and no canonical k-mers. AUC-PRC is average precision over all pairs, AUC-ROC the area under the ROC curve. The extension's protocol, seeds and target were sealed before the evaluation run.</p>
    <p>${l(e,"C13")}</p>
  </details>
  <details><summary>Limits</summary>
    <p>${l(e,"C14")}</p>
    <p>${l(e,"C15")}</p>
    <p>The paper's prefix-tree search returns only top pairs; the top-10 mean needs all per-mask match lengths for a pair, so it may not fit that search without changes.</p>
  </details>
  <details><summary>Evidence: every claim on this page</summary>
    <ul class="claims">${e.claims.map(t=>`<li>${l(e,t.id)}</li>`).join("")}</ul>
    <p class="note">Data hash <code>${e.data_sha256.slice(0,16)}</code>, package version ${v(e.package_version)}.</p>
  </details>
  <details><summary>Sources and licenses</summary>
    <ul>
      <li>Greenberg, Ravi and Shomorony, LexicHash: sequence similarity estimation via lexicographic comparison of hashes, Bioinformatics 2023, <a href="https://doi.org/10.1093/bioinformatics/btad652">doi:10.1093/bioinformatics/btad652</a>, CC BY.</li>
      <li>The authors' code at <a href="https://github.com/gcgreenberg/LexicHash">github.com/gcgreenberg/LexicHash</a> carries no license, so none of it is copied here; the mechanism was rewritten from the paper.</li>
      <li>No real reads are shipped; all data on this page come from simulated reads.</li>
    </ul>
  </details>
</section>`;const M=h.querySelector("#evidence"),x=h.querySelector("#result"),f=h.querySelector("#pick-a"),d=h.querySelector("#pick-b"),g=Array.from(h.querySelectorAll("[data-seed]")),u=()=>s.find(t=>t.seed===a.seed);function m(){const t=u();g.forEach(b=>b.setAttribute("aria-pressed",String(Number(b.dataset.seed)===t.seed))),M.innerHTML=`<dl class="pair-list"><dt>Dataset</dt><dd>seed ${t.seed}, simulated reads</dd>
      <dt>Pairs scored</dt><dd>${t.n_pairs.toLocaleString("en-US")}</dd><dt>True overlaps</dt><dd>${t.n_pos.toLocaleString("en-US")} of ${t.n_pairs.toLocaleString("en-US")}</dd>
      <dt>Run time</dt><dd>${t.seconds.toFixed(1)} s on one CPU</dd></dl>
      <div class="scroll-region" tabindex="0" role="region" aria-label="Scores on seed ${t.seed}"><table><thead><tr><th scope="col">Score</th><th scope="col">AUC-PRC</th><th scope="col">AUC-ROC</th><th scope="col">Tie rate</th></tr></thead>
      <tbody>${o.map(b=>`<tr${b==="top10"?' class="ours"':""}><th scope="row">${v(E[b])}</th><td>${S(t.scores[b].auc_prc)}</td><td>${S(t.scores[b].auc_roc)}</td><td>${t.scores[b].tie_rate_pos_neg===void 0?"not measured":N(t.scores[b].tie_rate_pos_neg)}</td></tr>`).join("")}</tbody></table></div>`;const c=t.scores[f.value],_=t.scores[d.value];x.textContent=`Seed ${t.seed}: ${A[f.value]} ${S(c.auc_prc)} minus ${A[d.value]} ${S(_.auc_prc)} = ${T(c.auc_prc-_.auc_prc)} AUC-PRC (AUC-ROC ${T(c.auc_roc-_.auc_roc)}).`,a.a=f.value,a.b=d.value,O(R,a)}const y=t=>{a.seed=t,m()};g.forEach(t=>t.addEventListener("click",()=>{C.pause(),y(Number(t.dataset.seed))})),f.addEventListener("change",m),d.addEventListener("change",m),h.querySelector("#open-first").addEventListener("click",()=>{y(i.seed),h.querySelector("#bench").scrollIntoView({behavior:L.matches?"auto":"smooth"}),g[0].focus({preventScroll:!0})});const k=h.querySelector("#play"),w=h.querySelector("#playstate"),C=new q(n.length,1200,t=>y(n[t]),t=>{w.textContent=t,k.textContent=t==="playing"?"Pause":"Step through all datasets"}),r=()=>{k.hidden=L.matches,w.hidden=L.matches};r(),L.addEventListener("change",r),k.addEventListener("click",()=>{if(w.textContent==="playing"){C.pause();return}w.textContent==="done"&&C.jump(0),C.play()}),h.querySelector("#export").addEventListener("click",()=>{const t=u(),c=_=>({auc_prc:_.auc_prc,auc_roc:_.auc_roc});B(`lexichash-seed-${t.seed}-${f.value}-vs-${d.value}.json`,{kind:"dataset-comparison",seed:t.seed,n_pairs:t.n_pairs,n_pos:t.n_pos,data_label:"actual local execution, simulated reads",method_a:f.value,method_b:d.value,values_a:c(t.scores[f.value]),values_b:c(t.scores[d.value]),auc_prc_difference:t.scores[f.value].auc_prc-t.scores[d.value].auc_prc},e,e.dataset_claim_ids??[])}),m()}async function U(){$.hidden=!1,$.setAttribute("aria-busy","true"),$.textContent="Loading saved results",j.hidden=!0;try{const e=await P();if(!Array.isArray(e.datasets)||!Array.isArray(e.methods))throw new Error("unexpected data shape");G(e),h.hidden=!1,h.setAttribute("data-ready",""),$.setAttribute("aria-busy","false"),$.textContent="Saved results loaded",$.hidden=!0}catch{$.setAttribute("aria-busy","false"),$.textContent="",j.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{U()});U();
