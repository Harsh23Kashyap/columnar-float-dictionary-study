import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface FloatCol { name: string; bytes_dict: number; bytes_nodict: number; dictionary_in_default: boolean }
interface Workload {
  workload: string; rows: number; parquet_bytes: number; orc_bytes: number; parquet_nofloatdict_bytes: number;
  nonfloat_bytes: number; float_cols: FloatCol[]; E: number | null; parquet_smaller: boolean;
  negative_control_change: number | null; claim_ids: string[];
}

const PREFS_KEY = "study-036-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const fmt = (n: number) => n.toLocaleString("en-US");
const SVG = "http://www.w3.org/2000/svg";

function el(tag: string, attrs: Record<string, string | number>, parent: Element): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  parent.appendChild(e);
  return e;
}

// Draws A and C as rows of chunks on one byte axis with the ORC size as a tick; scale is the larger of the three files.
function strip(host: HTMLElement, w: Workload, scaleMax?: number): void {
  host.replaceChildren();
  const max = scaleMax ?? Math.max(w.parquet_bytes, w.orc_bytes, w.parquet_nofloatdict_bytes);
  const W = 600, rowH = 26, gap = 18, left = 28;
  const svg = el("svg", { viewBox: `0 0 ${W + left + 8} ${2 * rowH + gap + 24}`, role: "img", class: "strip" }, host);
  el("title", {}, svg).textContent = `${w.workload}: Parquet default ${fmt(w.parquet_bytes)} bytes, float dictionaries off ${fmt(w.parquet_nofloatdict_bytes)} bytes, ORC ${fmt(w.orc_bytes)} bytes`;
  const x = (b: number) => (b / max) * W;
  const rows: [string, "dict" | "nodict", number][] = [["A", "dict", w.parquet_bytes], ["C", "nodict", w.parquet_nofloatdict_bytes]];
  rows.forEach(([label, arm, total], i) => {
    const y = 8 + i * (rowH + gap);
    const t = el("text", { x: 0, y: y + rowH * 0.7, class: "strip-label" }, svg);
    t.textContent = label;
    let cx = left;
    el("rect", { x: cx, y, width: x(w.nonfloat_bytes), height: rowH, class: "chunk nonfloat" }, svg);
    cx += x(w.nonfloat_bytes);
    let used = w.nonfloat_bytes;
    for (const c of w.float_cols) {
      const b = arm === "dict" ? c.bytes_dict : c.bytes_nodict;
      el("rect", { x: cx, y, width: Math.max(x(b), 0.5), height: rowH, class: arm === "dict" ? "chunk float" : "chunk float-off" }, svg);
      cx += x(b);
      used += b;
    }
    el("rect", { x: cx, y, width: Math.max(x(total - used), 0), height: rowH, class: "chunk meta" }, svg);
  });
  const ox = left + x(w.orc_bytes);
  el("line", { x1: ox, x2: ox, y1: 2, y2: 2 * rowH + gap + 14, class: "orc-tick" }, svg);
  const lab = el("text", { x: Math.min(ox, W + left - 40), y: 2 * rowH + gap + 24, class: "strip-label" }, svg);
  lab.textContent = "ORC";
}

function overview(host: HTMLElement, rows: Workload[]): void {
  host.replaceChildren();
  const max = Math.max(...rows.flatMap((w) => [w.parquet_bytes, w.orc_bytes, w.parquet_nofloatdict_bytes]));
  const W = 520, left = 64, bh = 10, rowH = 40;
  const svg = el("svg", { viewBox: `0 0 ${W + left + 12} ${rows.length * rowH + 28}`, role: "img", class: "overview" }, host);
  el("title", {}, svg).textContent = "File bytes per workload: Parquet default, Parquet with float dictionaries off, and ORC as a tick";
  rows.forEach((w, i) => {
    const y = 8 + i * rowH;
    el("text", { x: 0, y: y + 15, class: "strip-label" }, svg).textContent = w.workload;
    el("rect", { x: left, y, width: (w.parquet_bytes / max) * W, height: bh, class: "chunk float" }, svg);
    el("rect", { x: left, y: y + bh + 3, width: (w.parquet_nofloatdict_bytes / max) * W, height: bh, class: "chunk float-off" }, svg);
    const ox = left + (w.orc_bytes / max) * W;
    el("line", { x1: ox, x2: ox, y1: y - 3, y2: y + 2 * bh + 6, class: "orc-tick" }, svg);
  });
  el("line", { x1: left, x2: left, y1: 0, y2: rows.length * rowH, class: "axis" }, svg);
  el("text", { x: left, y: rows.length * rowH + 20, class: "strip-label" }, svg).textContent = "0 bytes";
  const legend = document.createElement("p");
  legend.className = "note";
  legend.innerHTML = '<span class="legend-item"><span class="key k-a"></span>A Parquet default</span> <span class="legend-item"><span class="key k-c"></span>C float dictionaries off</span> <span class="legend-item"><span class="key k-o"></span>B ORC</span>';
  host.appendChild(legend);
}

function lead(w: Workload): number { return w.orc_bytes - w.parquet_bytes; }
function added(w: Workload): number { return w.parquet_nofloatdict_bytes - w.parquet_bytes; }
function eText(w: Workload): string { return w.E === null ? "undefined (ORC is smaller under defaults)" : w.E.toFixed(3); }

function facts(dl: HTMLElement, w: Workload): void {
  const items: [string, string][] = [
    ["A Parquet default", `${fmt(w.parquet_bytes)} bytes`],
    ["B ORC default", `${fmt(w.orc_bytes)} bytes`],
    ["C float dictionaries off", `${fmt(w.parquet_nofloatdict_bytes)} bytes`],
    ["Float columns", `${w.float_cols.length} of 20`],
    ["E = (C minus A) / (B minus A)", eText(w)],
  ];
  if (w.negative_control_change !== null) items.push(["C against A", `${w.negative_control_change >= 0 ? "+" : ""}${(w.negative_control_change * 100).toFixed(2)}%`]);
  dl.replaceChildren();
  for (const [k, v] of items) {
    const dt = document.createElement("dt"); dt.textContent = k;
    const dd = document.createElement("dd"); dd.innerHTML = v.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/,/g, ",<wbr>");
    dl.append(dt, dd);
  }
}

function colTable(t: HTMLElement, w: Workload): void {
  t.innerHTML = "<caption>Float column chunks</caption><thead><tr><th scope=\"col\">Column</th><th scope=\"col\">Dictionary in A</th><th scope=\"col\">Bytes in A</th><th scope=\"col\">Bytes in C</th></tr></thead>";
  const body = document.createElement("tbody");
  for (const c of w.float_cols) {
    const tr = document.createElement("tr");
    for (const v of [c.name, c.dictionary_in_default ? "yes" : "no", fmt(c.bytes_dict), fmt(c.bytes_nodict)]) {
      const td = document.createElement("td"); td.textContent = v; tr.appendChild(td);
    }
    body.appendChild(tr);
  }
  t.appendChild(body);
}

function walkSteps(w: Workload): string[] {
  return [
    `A, Parquet with defaults: ${fmt(w.parquet_bytes)} bytes.`,
    `B, ORC with defaults: ${fmt(w.orc_bytes)} bytes, so Parquet's lead is ${fmt(lead(w))} bytes.`,
    `C, Parquet with float dictionaries off: ${fmt(w.parquet_nofloatdict_bytes)} bytes, ${fmt(added(w))} bytes more than A.`,
    w.E === null ? "E is undefined here: ORC is already smaller under defaults, so there is no lead to explain." : `E = ${fmt(added(w))} / ${fmt(lead(w))} = ${w.E.toFixed(3)}.`,
  ];
}

function caseOut(w: Workload) {
  return { workload: w.workload, rows: w.rows, parquet_bytes: w.parquet_bytes, orc_bytes: w.orc_bytes, parquet_nofloatdict_bytes: w.parquet_nofloatdict_bytes,
    nonfloat_bytes: w.nonfloat_bytes, float_cols: w.float_cols, lead_bytes: lead(w), float_dict_off_added_bytes: added(w),
    E: w.E === null ? null : added(w) / lead(w) };
}

function render(data: StudyData): void {
  const rows = data.workloads as Workload[];
  const byName = new Map(rows.map((w) => [w.workload, w]));
  strip($("#hero-strip"), byName.get("ml")!);
  overview($("#overview"), rows);
  $("#prov").textContent = `Data file sha256 ${data.data_sha256}, writer pyarrow ${String(data.pyarrow)}, package version ${data.package_version}.`;

  const pick = $<HTMLSelectElement>("#pick");
  const compare = $<HTMLSelectElement>("#compare");
  for (const w of rows) { pick.add(new Option(w.workload, w.workload)); compare.add(new Option(w.workload, w.workload)); }
  const prefs = readPrefs(PREFS_KEY, { pick: "ml", compare: "log" });
  pick.value = byName.has(prefs.pick) ? prefs.pick : "ml";
  compare.value = byName.has(prefs.compare) && prefs.compare !== pick.value ? prefs.compare : (pick.value === "log" ? "ml" : "log");

  const walk = $("#walk");
  let playback: Playback;
  const showStep = (i: number) => walk.querySelectorAll("li").forEach((li, j) => li.classList.toggle("dim", !reducedMotion.matches && j > i));

  const update = () => {
    if (compare.value === pick.value) compare.value = rows.find((w) => w.workload !== pick.value)!.workload;
    const w = byName.get(pick.value)!, c = byName.get(compare.value)!;
    $("#case-h").textContent = `Evidence sheet: ${w.workload}, 1,000,000 rows`;
    $("#cmp-h").textContent = `Compared workload: ${c.workload}`;
    strip($("#case-strip"), w);
    strip($("#cmp-strip"), c);
    facts($("#case-facts"), w);
    facts($("#cmp-facts"), c);
    colTable($("#case-cols"), w);
    walk.replaceChildren(...walkSteps(w).map((s) => { const li = document.createElement("li"); li.textContent = s; return li; }));
    playback?.reset();
    if (reducedMotion.matches) showStep(3);
    writePrefs(PREFS_KEY, { pick: pick.value, compare: compare.value });
  };
  const playstate = $("#playstate");
  playback = new Playback(4, 1200, showStep, (s) => { playstate.textContent = s; });
  pick.addEventListener("change", update);
  compare.addEventListener("change", update);
  update();
  showStep(reducedMotion.matches ? 3 : 0);
  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause");
  play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches;
  play.addEventListener("click", () => { playback.reset(); playback.play(); });
  pause.addEventListener("click", () => playback.pause());

  $("#export").addEventListener("click", () => {
    const w = byName.get(pick.value)!, c = byName.get(compare.value)!;
    const ids = [...new Set(["C2", "C10", ...w.claim_ids, ...c.claim_ids])].sort();
    const name = `study-036-file-sheet-${w.workload}-vs-${c.workload}.json`;
    downloadJson(name, { kind: "file sheet", case: caseOut(w), compare: caseOut(c), source: data.source }, data, ids);
    $("#export-status").textContent = `Wrote ${name}. Check it with python3 website/tools/check_export.py <file>.`;
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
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
