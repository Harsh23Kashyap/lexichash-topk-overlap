import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Score { auc_prc: number; auc_roc: number; tie_rate_pos_neg?: number }
interface Dataset { seed: number; n_pairs: number; n_pos: number; seconds: number; scores: Record<string, Score> }
interface Prefs { seed: number; a: string; b: string }

const PREFS_KEY = "lexichash-bench";
const LABELS: Record<string, string> = {
  top10: "Top-10 mean (our extension)",
  top1_tb10: "Max, ties split by the top-10 mean",
  top1: "Max (the paper's LexicHash score)",
  minhash_k12: "MinHash k=12",
  minhash_k16: "MinHash k=16",
};
const SHORT: Record<string, string> = { top10: "Top-10 mean", top1_tb10: "Max + tie split", top1: "Max", minhash_k12: "MinHash k=12", minhash_k16: "MinHash k=16" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
const f3 = (x: number) => x.toFixed(3);
const f4 = (x: number) => x.toFixed(4);
const signed = (x: number) => (x >= 0 ? "+" : "-") + Math.abs(x).toFixed(3);

function claim(data: StudyData, id: string): string {
  const c = data.claims.find((k) => k.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return `${esc(c.text)} <span class="cid">${id}</span>`;
}

function readStrips(): string {
  return `<figure class="strips" aria-labelledby="strips-cap">
  <pre class="strip" aria-hidden="true"><span class="shared">ACGTTGCA</span>CTTAG
<span class="pad">    </span><span class="shared">ACGTTGCA</span>GATCC</pre>
  <figcaption id="strips-cap">Schematic, not data: two hashed k-mers from two reads. LexicHash scores a pair by how long a prefix they share (bracketed); a longer shared prefix means a longer exact match.</figcaption>
</figure>`;
}

function ladder(d: Dataset, methods: string[]): string {
  const lo = 0.4, hi = 0.85, w = 420, rowH = 40, left = 8, right = 64;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (w - left - right);
  const rows = methods.map((m, i) => {
    const v = d.scores[m].auc_prc, y = 24 + i * rowH, ours = m === "top10";
    return `<g class="${ours ? "ours" : ""}"><text x="${left}" y="${y - 6}" class="lab">${esc(SHORT[m])}</text>
      <line x1="${left}" x2="${x(v)}" y1="${y + 6}" y2="${y + 6}" class="bar"/><circle cx="${x(v)}" cy="${y + 6}" r="5" class="dot"/>
      <text x="${x(v) + 10}" y="${y + 10}" class="val">${f3(v)}</text></g>`;
  }).join("");
  return `<svg viewBox="0 0 ${w} ${24 + methods.length * rowH}" role="img" aria-labelledby="ladder-title" class="ladder">
    <title id="ladder-title">AUC-PRC of five scores on simulated dataset seed ${d.seed}; axis from ${lo} to ${hi}</title>${rows}</svg>`;
}

function dotChart(data: StudyData, ds: Dataset[]): string {
  const series = ["top10", "top1_tb10", "top1", "minhash_k12"];
  const lo = 0.55, hi = 0.85, w = 640, h = 300, l = 48, r = 16, t = 16, b = 40;
  const x = (i: number) => l + (i + 0.5) * ((w - l - r) / ds.length);
  const y = (v: number) => t + (1 - (v - lo) / (hi - lo)) * (h - t - b);
  const ticks = [0.6, 0.7, 0.8].map((v) => `<line x1="${l}" x2="${w - r}" y1="${y(v)}" y2="${y(v)}" class="grid"/><text x="${l - 8}" y="${y(v) + 4}" class="tick" text-anchor="end">${v.toFixed(1)}</text>`).join("");
  const shape = (m: string, cx: number, cy: number) => m === "top10" ? `<circle cx="${cx}" cy="${cy}" r="6" class="s-ours"/>`
    : m === "top1_tb10" ? `<rect x="${cx - 4.5}" y="${cy - 4.5}" width="9" height="9" class="s-mid"/>`
    : m === "top1" ? `<circle cx="${cx}" cy="${cy}" r="5" class="s-base"/>`
    : `<path d="M${cx - 5} ${cy - 5}L${cx + 5} ${cy + 5}M${cx + 5} ${cy - 5}L${cx - 5} ${cy + 5}" class="s-mh"/>`;
  const marks = ds.map((d, i) => series.map((m) => shape(m, x(i), y(d.scores[m].auc_prc))).join("") +
    `<text x="${x(i)}" y="${h - b + 20}" class="tick" text-anchor="middle">${d.seed}</text>`).join("");
  const legend = series.map((m) => `<li><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">${shape(m, 8, 8)}</svg>${esc(LABELS[m])}</li>`).join("");
  const rows = ds.map((d) => `<tr><th scope="row">${d.seed}</th>${series.map((m) => `<td>${f3(d.scores[m].auc_prc)}</td>`).join("")}</tr>`).join("");
  return `<div class="scroll-region" tabindex="0" role="region" aria-label="AUC-PRC dot chart, scrolls sideways on narrow screens">
    <svg viewBox="0 0 ${w} ${h}" class="dots" role="img" aria-labelledby="dots-title"><title id="dots-title">AUC-PRC per simulated dataset for four scores; the top-10 mean sits above the max on every dataset</title>${ticks}${marks}
    <text x="${(w + l) / 2}" y="${h - 4}" class="tick" text-anchor="middle">dataset seed</text></svg></div>
    <ul class="legend">${legend}</ul>
    <details><summary>The same values as a table</summary><div class="scroll-region" tabindex="0" role="region" aria-label="AUC-PRC table">
    <table><thead><tr><th scope="col">Seed</th>${series.map((m) => `<th scope="col">${esc(SHORT[m])}</th>`).join("")}</tr></thead><tbody>${rows}</tbody></table></div></details>
    <p class="note">${claim(data, "C3")}</p>`;
}

function render(data: StudyData): void {
  const ds = data.datasets as Dataset[];
  const methods = data.methods as string[];
  const seeds = ds.map((d) => d.seed);
  const prefs = readPrefs<Prefs>(PREFS_KEY, { seed: seeds[0], a: "top10", b: "top1" });
  if (!seeds.includes(prefs.seed)) prefs.seed = seeds[0];
  if (!methods.includes(prefs.a)) prefs.a = "top10";
  if (!methods.includes(prefs.b)) prefs.b = "top1";
  const first = ds[0];
  const opts = (sel: string) => methods.map((m) => `<option value="${m}"${m === sel ? " selected" : ""}>${esc(LABELS[m])}</option>`).join("");

  app.innerHTML = `
<section class="hero" aria-labelledby="q">
  <div class="claimcol">
    <p class="kicker">Read overlap detection, simulated long reads</p>
    <h1 id="q">Does averaging the 10 longest LexicHash matches rank read overlaps better than the longest one?</h1>
    <p class="lede">LexicHash scores a pair of reads by the longest exact match it finds across its hash masks. We kept the same sketches and averaged the 10 longest matches instead.</p>
    <dl class="pair-list facts">
      <dt>Finding</dt><dd>${claim(data, "C1")}</dd>
      <dt>Size of the gain</dt><dd>${claim(data, "C2")}</dd>
      <dt>Control</dt><dd>${claim(data, "C3")}</dd>
    </dl>
    <p><button type="button" id="open-first" class="primary">Open seed ${first.seed} in the bench</button></p>
  </div>
  <figure class="example">
    <figcaption><strong>One saved dataset, seed ${first.seed}.</strong> AUC-PRC of each score on the same ${first.n_pairs.toLocaleString("en-US")} pairs, ${first.n_pos.toLocaleString("en-US")} of them true overlaps. Simulated reads.</figcaption>
    ${ladder(first, methods)}
  </figure>
</section>

<section class="halves" aria-label="The paper and our work">
  <article aria-labelledby="paper-h">
    <h2 id="paper-h">The paper, on real PacBio NCTC reads</h2>
    ${readStrips()}
    <p><strong>What it set out to do.</strong> Estimate which pairs of long reads overlap without fixing a k-mer size in advance, the choice MinHash forces on its user.</p>
    <p><strong>Method in plain terms.</strong> Each read is reduced to one hashed entry per random mask: the smallest k-mer under that mask's lexicographic order. Two reads are compared by the length of the prefix their entries share, and the pair's score is the longest such prefix across all masks.</p>
    <p><strong>What it reported.</strong> ${claim(data, "C9")}</p>
  </article>
  <article aria-labelledby="ours-h">
    <h2 id="ours-h">Our runs, on simulated reads</h2>
    <h3>Reproduction: the paper's ordering, simulated reads</h3>
    <p>${claim(data, "C10")}</p>
    <p>${claim(data, "C8")}</p>
    <h3>Extension: the top-10 mean, 8 sealed simulated datasets</h3>
    <p>${claim(data, "C2")}</p>
    <p>${claim(data, "C5")}</p>
    <p>${claim(data, "C6")}</p>
    <p>${claim(data, "C7")}</p>
    <h3>Checks on the extension run</h3>
    <p>${claim(data, "C11")}</p>
    <p>${claim(data, "C12")}</p>
  </article>
</section>

<section aria-labelledby="chart-h" class="chart">
  <h2 id="chart-h">AUC-PRC on each of 8 sealed simulated datasets</h2>
  ${dotChart(data, ds)}
</section>

<section aria-labelledby="bench-h" class="bench" id="bench">
  <h2 id="bench-h">Dataset bench: simulated reads, sealed seeds</h2>
  <p class="note">Pick a dataset, read its evidence, compare two scores and export the comparison. Values are the per-dataset rows behind ${data.dataset_claim_ids && (data.dataset_claim_ids as string[]).join(", ")}.</p>
  <div class="bench-grid">
    <div class="rail">
      <h3 id="rail-h">Datasets</h3>
      <ul class="seeds" aria-labelledby="rail-h">${seeds.map((s) => `<li><button type="button" data-seed="${s}" aria-pressed="false">Seed ${s}</button></li>`).join("")}</ul>
      <p class="play"><button type="button" id="play">Step through all datasets</button> <span id="playstate" aria-live="polite">paused</span></p>
    </div>
    <div class="sheet">
      <h3 id="sheet-h">Evidence</h3>
      <div id="evidence"></div>
      <h3>Compare two scores</h3>
      <div class="compare">
        <label>Score A <select id="pick-a">${opts(prefs.a)}</select></label>
        <label>Score B <select id="pick-b">${opts(prefs.b)}</select></label>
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
    <p>${claim(data, "C4")}</p>
    <p>${claim(data, "C14")}</p>
    <p>Reads were simulated from a random genome so every true overlap is known exactly. LexicHash was reimplemented from the paper's description; MinHash uses one hash per function and no canonical k-mers. AUC-PRC is average precision over all pairs, AUC-ROC the area under the ROC curve. The extension's protocol, seeds and target were sealed before the evaluation run.</p>
    <p>${claim(data, "C13")}</p>
  </details>
  <details><summary>Limits</summary>
    <p>${claim(data, "C14")}</p>
    <p>${claim(data, "C15")}</p>
    <p>The paper's prefix-tree search returns only top pairs; the top-10 mean needs all per-mask match lengths for a pair, so it may not fit that search without changes.</p>
  </details>
  <details><summary>Evidence: every claim on this page</summary>
    <ul class="claims">${data.claims.map((c) => `<li>${claim(data, c.id)}</li>`).join("")}</ul>
    <p class="note">Data hash <code>${data.data_sha256.slice(0, 16)}</code>, package version ${esc(data.package_version)}.</p>
  </details>
  <details><summary>Sources and licenses</summary>
    <ul>
      <li>Greenberg, Ravi and Shomorony, LexicHash: sequence similarity estimation via lexicographic comparison of hashes, Bioinformatics 2023, <a href="https://doi.org/10.1093/bioinformatics/btad652">doi:10.1093/bioinformatics/btad652</a>, CC BY.</li>
      <li>The authors' code at <a href="https://github.com/gcgreenberg/LexicHash">github.com/gcgreenberg/LexicHash</a> carries no license, so none of it is copied here; the mechanism was rewritten from the paper.</li>
      <li>No real reads are shipped; all data on this page come from simulated reads.</li>
    </ul>
  </details>
</section>`;

  const evidence = app.querySelector<HTMLElement>("#evidence")!;
  const result = app.querySelector<HTMLElement>("#result")!;
  const pickA = app.querySelector<HTMLSelectElement>("#pick-a")!;
  const pickB = app.querySelector<HTMLSelectElement>("#pick-b")!;
  const seedButtons = Array.from(app.querySelectorAll<HTMLButtonElement>("[data-seed]"));

  const current = () => ds.find((d) => d.seed === prefs.seed)!;
  function show(): void {
    const d = current();
    seedButtons.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === d.seed)));
    evidence.innerHTML = `<dl class="pair-list"><dt>Dataset</dt><dd>seed ${d.seed}, simulated reads</dd>
      <dt>Pairs scored</dt><dd>${d.n_pairs.toLocaleString("en-US")}</dd><dt>True overlaps</dt><dd>${d.n_pos.toLocaleString("en-US")} of ${d.n_pairs.toLocaleString("en-US")}</dd>
      <dt>Run time</dt><dd>${d.seconds.toFixed(1)} s on one CPU</dd></dl>
      <div class="scroll-region" tabindex="0" role="region" aria-label="Scores on seed ${d.seed}"><table><thead><tr><th scope="col">Score</th><th scope="col">AUC-PRC</th><th scope="col">AUC-ROC</th><th scope="col">Tie rate</th></tr></thead>
      <tbody>${methods.map((m) => `<tr${m === "top10" ? ' class="ours"' : ""}><th scope="row">${esc(LABELS[m])}</th><td>${f3(d.scores[m].auc_prc)}</td><td>${f3(d.scores[m].auc_roc)}</td><td>${d.scores[m].tie_rate_pos_neg === undefined ? "not measured" : f4(d.scores[m].tie_rate_pos_neg!)}</td></tr>`).join("")}</tbody></table></div>`;
    const a = d.scores[pickA.value], b = d.scores[pickB.value];
    result.textContent = `Seed ${d.seed}: ${SHORT[pickA.value]} ${f3(a.auc_prc)} minus ${SHORT[pickB.value]} ${f3(b.auc_prc)} = ${signed(a.auc_prc - b.auc_prc)} AUC-PRC (AUC-ROC ${signed(a.auc_roc - b.auc_roc)}).`;
    prefs.a = pickA.value; prefs.b = pickB.value;
    writePrefs(PREFS_KEY, prefs);
  }
  const select = (seed: number) => { prefs.seed = seed; show(); };

  seedButtons.forEach((b) => b.addEventListener("click", () => { playback.pause(); select(Number(b.dataset.seed)); }));
  pickA.addEventListener("change", show);
  pickB.addEventListener("change", show);
  app.querySelector("#open-first")!.addEventListener("click", () => {
    select(first.seed);
    const target = app.querySelector<HTMLElement>("#bench")!;
    target.scrollIntoView({ behavior: reducedMotion.matches ? "auto" : "smooth" });
    seedButtons[0].focus({ preventScroll: true });
  });

  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(seeds.length, 1200, (i) => select(seeds[i]), (s) => {
    playState.textContent = s;
    playBtn.textContent = s === "playing" ? "Pause" : "Step through all datasets";
  });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => {
    if (playState.textContent === "playing") { playback.pause(); return; }
    if (playState.textContent === "done") playback.jump(0);
    playback.play();
  });

  app.querySelector("#export")!.addEventListener("click", () => {
    const d = current();
    const pick = (s: Score) => ({ auc_prc: s.auc_prc, auc_roc: s.auc_roc });
    downloadJson(`lexichash-seed-${d.seed}-${pickA.value}-vs-${pickB.value}.json`, {
      kind: "dataset-comparison", seed: d.seed, n_pairs: d.n_pairs, n_pos: d.n_pos, data_label: "actual local execution, simulated reads",
      method_a: pickA.value, method_b: pickB.value, values_a: pick(d.scores[pickA.value]), values_b: pick(d.scores[pickB.value]),
      auc_prc_difference: d.scores[pickA.value].auc_prc - d.scores[pickB.value].auc_prc,
    }, data, (data.dataset_claim_ids as string[]) ?? []);
  });

  show();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.datasets) || !Array.isArray(data.methods)) throw new Error("unexpected data shape");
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
