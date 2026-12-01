import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Ref {
  id: string; budget_n2: string; claim_id: string; label: string; evidence: string;
  n: number; ratio: string; lo: string; hi: string; cold_wall_s: string; warm_wall_s: string;
}

const PREFS_KEY = "study-020-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

const budgetText = (b: string) => (b === "1" ? "N²" : `${b} N²`);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text !== undefined) e.textContent = text;
  return e;
}

function drawRuler(refs: Ref[], selected: string): void {
  const host = document.querySelector<HTMLElement>("#ruler")!;
  host.replaceChildren();
  const w = 560, rowH = 56, top = 28, h = top + refs.length * rowH + 36, left = 96, right = 24;
  const lo = 0.85, hi = 1.8;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (w - left - right);
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, "aria-hidden": "true", focusable: "false" });
  root.append(svg("line", { x1: x(1), x2: x(1), y1: top - 12, y2: h - 30, class: "parity" }));
  root.append(svg("text", { x: x(1), y: top - 16, class: "axis-label", "text-anchor": "middle" }, "parity 1"));
  root.append(svg("path", { d: `M${x(1.03)} ${h - 30} l-6 10 h12 z`, class: "target-notch" }));
  root.append(svg("text", { x: x(1.03) + 10, y: h - 8, class: "axis-label" }, "target 1.03"));
  refs.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    const on = r.id === selected;
    const g = svg("g", { class: on ? "pin on" : "pin" });
    g.append(svg("text", { x: 0, y: y + 5, class: "row-label" }, `cold ${budgetText(r.budget_n2)}`));
    g.append(svg("line", { x1: x(+r.lo), x2: x(+r.hi), y1: y, y2: y, class: "interval" }));
    g.append(svg("line", { x1: x(+r.lo), x2: x(+r.lo), y1: y - 7, y2: y + 7, class: "interval" }));
    g.append(svg("line", { x1: x(+r.hi), x2: x(+r.hi), y1: y - 7, y2: y + 7, class: "interval" }));
    g.append(svg("rect", { x: x(+r.ratio) - 6, y: y - 6, width: 12, height: 12, class: "site" }));
    g.append(svg("text", { x: x(+r.ratio), y: y - 14, class: "value", "text-anchor": "middle" }, r.ratio));
    root.append(g);
  });
  root.append(svg("line", { x1: left, x2: w - right, y1: h - 30, y2: h - 30, class: "axis" }));
  host.append(root);
}

function fillTable(refs: Ref[]): void {
  const body = document.querySelector<HTMLElement>("#ruler-table tbody")!;
  body.replaceChildren(...refs.map((r) => {
    const tr = el("tr");
    tr.append(el("th", `cold ${budgetText(r.budget_n2)}`), el("td", r.ratio), el("td", `${r.lo} to ${r.hi}`), el("td", r.claim_id));
    tr.firstElementChild!.setAttribute("scope", "row");
    return tr;
  }));
}

function fillCard(card: HTMLElement, r: Ref, data: StudyData, heading: string): void {
  const claim = data.claims.find((c) => c.id === r.claim_id);
  const dl = el("dl", undefined, "pair-list");
  const add = (k: string, v: string) => dl.append(el("dt", k), el("dd", v));
  add("Ratio, warm over cold", r.ratio);
  add("95% interval", `${r.lo} to ${r.hi}`);
  add("Instances", `${r.n} of ${r.n}`);
  add("Wall seconds, summed", `cold ${r.cold_wall_s}, warm ${r.warm_wall_s}`);
  add("Evidence label", r.label);
  dl.append(el("dt", "Evidence file"));
  const dd = el("dd");
  dd.append(el("code", r.evidence));
  dl.append(dd);
  const quote = el("blockquote", claim ? `${r.claim_id}: ${claim.text.replaceAll("N^2", "N²")}` : r.claim_id);
  const wallNote = el("p", "Wall seconds come from C7.", "muted");
  card.replaceChildren(el("h3", heading), dl, quote, wallNote);
}

function render(data: StudyData): void {
  const refs = data.references as Ref[];
  const prefs = readPrefs(PREFS_KEY, { selected: "cold1", compare: "cold01" });
  let selected = refs.some((r) => r.id === prefs.selected) ? prefs.selected : "cold1";
  let compare = refs.some((r) => r.id === prefs.compare) && prefs.compare !== selected ? prefs.compare : refs.find((r) => r.id !== selected)!.id;

  const group = document.querySelector<HTMLElement>("#budgets")!;
  const select = document.querySelector<HTMLSelectElement>("#compare-with")!;
  const buttons = refs.map((r) => {
    const b = el("button", `Cold start at ${budgetText(r.budget_n2)}`, "budget");
    b.type = "button";
    b.setAttribute("role", "radio");
    b.dataset.ref = r.id;
    b.addEventListener("click", () => choose(r.id));
    b.addEventListener("keydown", (e) => {
      const i = refs.findIndex((x) => x.id === r.id);
      if (e.key === "ArrowDown" || e.key === "ArrowRight") { e.preventDefault(); choose(refs[(i + 1) % refs.length].id, true); }
      if (e.key === "ArrowUp" || e.key === "ArrowLeft") { e.preventDefault(); choose(refs[(i + refs.length - 1) % refs.length].id, true); }
    });
    return b;
  });
  group.replaceChildren(...buttons);

  const update = () => {
    buttons.forEach((b) => {
      const on = b.dataset.ref === selected;
      b.setAttribute("aria-checked", String(on));
      b.tabIndex = on ? 0 : -1;
    });
    select.replaceChildren(...refs.filter((r) => r.id !== selected).map((r) => {
      const o = el("option", `Cold start at ${budgetText(r.budget_n2)}`);
      o.value = r.id;
      return o;
    }));
    if (compare === selected) compare = refs.find((r) => r.id !== selected)!.id;
    select.value = compare;
    const a = refs.find((r) => r.id === selected)!;
    const b = refs.find((r) => r.id === compare)!;
    fillCard(document.querySelector("#card-a")!, a, data, `Selected: cold start at ${budgetText(a.budget_n2)}`);
    fillCard(document.querySelector("#card-b")!, b, data, `Beside it: cold start at ${budgetText(b.budget_n2)}`);
    drawRuler(refs, selected);
    writePrefs(PREFS_KEY, { selected, compare });
  };
  const choose = (id: string, focus = false) => {
    selected = id;
    update();
    if (focus) buttons.find((b) => b.dataset.ref === id)?.focus();
  };
  select.addEventListener("change", () => { compare = select.value; update(); });

  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(refs.length, 900, (i) => choose(refs[i].id), (s) => {
    playState.textContent = s;
    play.hidden = s === "playing" || reducedMotion.matches;
    pause.hidden = s !== "playing";
  });
  play.hidden = reducedMotion.matches;
  play.addEventListener("click", () => { playback.jump(0); playback.play(); });
  pause.addEventListener("click", () => { playback.pause(); play.focus(); });

  document.querySelector("#export")!.addEventListener("click", () => {
    const rows = [selected, compare].map((id) => ({ ...refs.find((r) => r.id === id)! }));
    const ids = [...new Set([...rows.map((r) => r.claim_id), "C7"])];
    downloadJson(`study-020-comparison-${selected}-vs-${compare}.json`, { selected, compare_with: compare, rows }, data, ids);
    document.querySelector("#export-status")!.textContent = `Saved study-020-comparison-${selected}-vs-${compare}.json`;
  });

  fillTable(refs);
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.references) || data.references.length !== 3) throw new Error("unexpected data shape");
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
