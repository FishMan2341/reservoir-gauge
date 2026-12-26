"use strict";
const $ = (s) => document.querySelector(s);
const NS = "http://www.w3.org/2000/svg";
const css = getComputedStyle(document.documentElement);
const C = (name) => css.getPropertyValue("--" + name).trim();
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const still = matchMedia("(prefers-reduced-motion: reduce)");
const DAY = 864e5;

function el(parent, name, attrs = {}, text) {
  const e = document.createElementNS(NS, name);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (text !== undefined) e.textContent = text;
  parent.append(e);
  return e;
}
const fmt = (x, d = 0) => x.toLocaleString("en-GB", { minimumFractionDigits: d, maximumFractionDigits: d });
const gwh = (mwh) => fmt(mwh / 1000, 1);
const pct = (x) => Math.round(100 * x) + "%";
const date = (d, year = true) => `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]}${year ? " " + d.getUTCFullYear() : ""}`;
const clock = (d) => d.toISOString().slice(11, 16);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

/* Clears an SVG and sizes it to its box, so that text is never scaled. */
function fresh(svg, h) {
  const w = Math.round(svg.getBoundingClientRect().width);
  svg.replaceChildren();
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
  svg.style.height = h + "px";
  return w;
}

/* ---------- The instrument ---------- */
function instrument(D) {
  const H = D.half, N = H.level.length, img = $("#photo"), box = img.parentElement, range = $("#time"), play = $("#play");
  const jumps = [...document.querySelectorAll("[data-t]")];
  const at = (iso) => (Date.parse(iso) / 1000 - H.start) / 1800;
  const shots = jumps.map((b) => ({ b, i: at(b.dataset.t), d: new Date(b.dataset.t), src: `images/${b.dataset.t.slice(0, 10)}.webp` }));
  shots.forEach((s) => { s.keep = new Image(); s.keep.src = s.src; });
  const [qa, qb, qc] = D.curve;
  const area = (mwh) => { const h = 2 * qa, s = Math.sqrt(qb * qb - 4 * qa * (qc - mwh)); return (-qb + s) / h; };
  const lines = document.querySelectorAll("#shore path");
  let now = shots[0].i, timer = 0, board;

  function drawBoard() {
    const svg = $("#board"), r = svg.getBoundingClientRect(), w = r.width, h = r.height;
    svg.replaceChildren();
    svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
    const y = (m) => h - 10 - (m / D.full) * (h - 20);
    const step = (h - 20) / 45.5, clip = el(el(svg, "defs"), "clipPath", { id: "wet" });
    const wet = el(clip, "rect", { x: 0, width: w, height: h });
    const plate = (g, ink) => {
      for (let i = 0; i <= 45; i++) el(g, "rect", { x: 0, y: y(i * 200) - step * .28, width: i % 5 ? w * .2 : w * .4, height: step * .56, fill: ink });
      for (let k = 1; k <= 8; k++) el(g, "text", { x: w * .5, y: y(k * 1000) + (w > 65 ? 9 : 7), fill: ink }, k);
    };
    el(svg, "rect", { width: w, height: h, fill: "#fff" });
    plate(el(svg, "g"), C("ink"));
    const g = el(svg, "g", { "clip-path": "url(#wet)" });
    el(g, "rect", { width: w, height: h, fill: C("water") });
    plate(g, "#fff");
    el(svg, "text", { x: w * .5, y: 19, fill: C("ink"), style: "font:700 12px 'Schibsted Grotesk',sans-serif" }, "GWh");
    const halo = el(svg, "path", { fill: "none", stroke: "#fff", "stroke-width": 5.5, "stroke-linecap": "square" }), band = el(svg, "path", { fill: "none", stroke: C("ink"), "stroke-width": 2.5 });
    board = { svg, set(m) {
      wet.setAttribute("y", y(m));
      const a = y(Math.min(D.full, m + D.band)), b = y(Math.max(0, m - D.band)), x = w - 4;
      for (const p of [halo, band]) p.setAttribute("d", `M${x - 6} ${a}H${x}V${b}H${x - 6}`);
    } };
  }

  function drawMeter() {
    const svg = $("#meter"), w = fresh(svg, 112), x = (i) => 8 + (i / (N - 1)) * (w - 16), mid = 46, k = 36 / 520;
    const bars = (sign) => H.net.map((v, i) => (v * sign > 0 ? `M${x(i - .5).toFixed(1)} ${mid}V${(mid - v * k).toFixed(1)}H${x(i + .5).toFixed(1)}V${mid}` : "")).join("");
    for (let d = 0; d <= 14; d++) {
      const i = d * 48 - 1, day = new Date((H.start + i * 1800) * 1000);
      if (d) el(svg, "line", { x1: x(i), x2: x(i), y1: 10, y2: 88, stroke: C("hair") });
      if (d < 14 && (w > 500 || d % 2 === 1)) el(svg, "text", { x: x(i + 24), y: 107, "text-anchor": "middle", "font-size": 12, fill: C("ink2") }, `${day.getUTCDate()}${w > 500 || d === 1 ? " July" : ""}`);
    }
    el(svg, "path", { d: bars(1), fill: C("water") });
    el(svg, "path", { d: bars(-1), fill: C("rust") });
    el(svg, "line", { x1: 0, x2: w, y1: mid, y2: mid, stroke: C("ink2") });
    for (const s of shots) el(svg, "path", { d: `M${x(s.i) - 5} 0h10l-5 8z`, fill: C("ink") });
    for (const [t, ty] of [["Pumping", 21], ["Generating", 82]]) el(svg, "text", { x: 6, y: ty, "font-size": 12.5, "font-weight": 700, fill: C("ink"), stroke: C("paper"), "stroke-width": 4, "paint-order": "stroke" }, t);
  }

  function show(i, fromRange) {
    now = clamp(i, 0, N - 1);
    const lo = Math.floor(now), hi = Math.min(N - 1, lo + 1), m = H.level[lo] + (H.level[hi] - H.level[lo]) * (now - lo);
    const d = new Date((H.start + now * 1800) * 1000), mw = H.net[Math.ceil(now)] * 2;
    const shot = shots.filter((s) => s.i <= now + .6).pop() || shots[0], live = Math.abs(shot.i - now) < .6;
    if (!img.src.endsWith(shot.src)) {
      img.src = shot.src;
      img.alt = `Dinorwig’s upper lake from above on ${date(shot.d)}.`;
    }
    box.classList.toggle("stale", !live);
    $("#stamp").textContent = live ? `Satellite photo, ${date(shot.d)}, ${clock(shot.d)}` : now < shot.i ? `Next photo: ${date(shot.d, false)}` : `Last photo: ${date(shot.d, false)}`;
    shots.forEach((s) => s.b.setAttribute("aria-pressed", live && s === shot));
    const ha = area(m), S = D.shore, n = S.base.length;
    const path = "M" + S.base.map((b, k) => { const r = b + S.slope[k] * ha, a = 2 * Math.PI * k / n; return `${(S.cx + r * Math.cos(a)).toFixed(1)} ${(S.cy + r * Math.sin(a)).toFixed(1)}`; }).join("L") + "Z";
    lines.forEach((p) => p.setAttribute("d", path));
    board.set(m);
    const doing = Math.abs(mw) < 20 ? "standing by" : mw > 0 ? `pumping at ${fmt(mw)} MW` : `generating ${fmt(-mw)} MW`;
    $("#read").innerHTML = `<b>${pct(m / D.full)} full</b><span>${gwh(m)} GWh by the meter, ±${gwh(D.band)}</span><span>${date(d, false)}, ${clock(d)}, ${doing}</span>`;
    if (!fromRange) range.value = Math.round(now);
    range.setAttribute("aria-valuetext", `${date(d, false)} ${clock(d)}, ${pct(m / D.full)} full, ${doing}`);
  }

  function label(on) {
    play.lastElementChild.textContent = on ? "Pause" : "Play";
    play.querySelector("path").setAttribute("d", on ? "M3 1.5h3.5v13H3zM9.5 1.5H13v13H9.5z" : "M3 1.5v13l11-6.5z");
  }
  function stop() { cancelAnimationFrame(timer); timer = 0; label(false); }
  /* Runs at 13 hours a second and rests on each photo, so that the eye can compare line and shore. */
  function run(end) {
    let last, rest = shots.some((s) => Math.abs(s.i - now) < .01) ? 1100 : 0;
    label(true);
    const frame = (t) => {
      const dt = Math.min(60, t - (last ?? t));
      last = t;
      if (rest > 0) rest -= dt;
      else {
        const next = now + dt * .026, hit = shots.find((s) => s.i > now + .01 && s.i <= next);
        show(hit ? hit.i : next);
        if (hit) rest = 1500;
      }
      if (now >= end - .01) return stop();
      timer = requestAnimationFrame(frame);
    };
    timer = requestAnimationFrame(frame);
  }
  play.addEventListener("click", () => {
    started = true;
    if (timer) return stop();
    if (now >= N - 1.5) show(0);
    run(N - 1);
  });
  range.addEventListener("input", () => { started = true; stop(); show(+range.value, true); });
  jumps.forEach((b, k) => b.addEventListener("click", () => { started = true; stop(); show(shots[k].i); }));

  /* One short run on arrival, over the three photos. */
  let started = false;
  const watch = new IntersectionObserver((es) => {
    if (!es[0].isIntersecting || started || still.matches) return;
    started = true;
    watch.disconnect();
    show(shots[0].i);
    run(shots[2].i);
  }, { threshold: .6 });
  document.addEventListener("visibilitychange", () => { if (document.hidden && timer) stop(); });

  const draw = () => { drawBoard(); drawMeter(); show(now); };
  draw();
  watch.observe($(".stage"));
  return draw;
}

/* ---------- Eight years ---------- */
function years(D) {
  const svg = $("#tides"), range = $("#day"), out = $("#yread"), zero = Date.UTC(2019, 0, 1) + D.daily.start * DAY, V = D.daily.v;
  const days = V.map((_, i) => i).filter((i) => V[i]), shots = D.test.map((t) => ({ t: Date.parse(t[0]), d: new Date(t[0]) }));
  const shotDays = new Set(D.test.map((t) => t[0].slice(0, 10)));
  range.min = days[0]; range.max = days[days.length - 1];
  let cur = Math.round((Date.UTC(2026, 6, 12) - zero) / DAY), G, mark;
  const place = (t) => { const d = new Date(t), y = d.getUTCFullYear(); return [y - 2019, (t - Date.UTC(y, 0, 1)) / DAY]; };

  function draw() {
    const phone = svg.getBoundingClientRect().width < 600, rowH = phone ? 40 : 50, pitch = rowH + (phone ? 13 : 14), top = 24, left = phone ? 38 : 52;
    const w = fresh(svg, top + pitch * 8), x = (d) => left + (d / 366) * (w - left - 1), base = (r) => top + r * pitch + rowH;
    G = { left, w, pitch, top, rowH, x, base };
    for (let m = 0; m < 12; m += phone ? 3 : 1) el(svg, "text", { x: x((Date.UTC(2020, m, 1) - Date.UTC(2020, 0, 1)) / DAY), y: 12 }, MONTHS[m].slice(0, 3));
    for (let r = 0; r < 8; r++) {
      el(svg, "rect", { x: left, y: base(r) - rowH, width: w - left, height: rowH, fill: C("slate2") });
      el(svg, "text", { x: 0, y: base(r) - rowH / 2 + 5, class: "yr" }, 2019 + r);
      for (const [col, fill] of [[2, C("wash-d")], [0, C("water-d")]]) {
        let d = "", open = false;
        V.forEach((v, i) => {
          const [row, day] = place(zero + i * DAY);
          if (row !== r) return;
          if (v) { const y = (base(r) - (v[col] / 910) * rowH).toFixed(1); d += open ? `L${x(day).toFixed(1)} ${y}` : `M${x(day).toFixed(1)} ${base(r)}V${y}`; open = x(day).toFixed(1); }
          else if (open) { d += `V${base(r)}Z`; open = false; }
        });
        if (open) d += `V${base(r)}Z`;
        el(svg, "path", { d, fill });
      }
    }
    for (const s of shots) { const [r, d] = place(s.t); el(svg, "path", { d: `M${x(d) - 4} ${base(r) - rowH - 7}h8l-4 6.5z`, fill: "#f1c27a" }); }
    for (const [a, b] of D.still) {
      const [r, d0] = place(Date.parse(a)), n = Math.round((Date.parse(b) - Date.parse(a)) / DAY), full = V[Math.round((Date.parse(a) - zero) / DAY) + 20][1] > 455;
      el(svg, "text", { x: x(d0 + n / 2), y: base(r) - rowH / 2 + 5, "text-anchor": "middle", style: `font-weight:700;fill:${full ? "#0f1d23" : C("chalk")}` }, phone ? `${n} days still` : `Stood still for ${n} days`);
    }
    mark = el(svg, "line", { stroke: "#fff", "stroke-width": 2 });
    show(cur);
  }
  function show(i) {
    cur = clamp(i, days[0], days[days.length - 1]);
    const t = zero + cur * DAY, [r, d] = place(t), v = V[cur];
    mark.setAttribute("x1", G.x(d)); mark.setAttribute("x2", G.x(d));
    mark.setAttribute("y1", G.base(r) - G.rowH - 4); mark.setAttribute("y2", G.base(r) + 4);
    const iso = new Date(t).toISOString().slice(0, 10);
    const flat = v[2] - v[0] < 5, text = `${date(new Date(t))}: ${flat ? `${pct(v[1] / 910)} full all day, ${fmt(v[1] / 100, 1)} GWh.` : `${pct(v[1] / 910)} full on average, from ${fmt(v[0] / 100, 1)} to ${fmt(v[2] / 100, 1)} GWh.`}${shotDays.has(iso) ? " Photographed that morning." : ""}`;
    out.textContent = text;
    range.value = cur;
    range.setAttribute("aria-valuetext", text);
  }
  const pick = (e) => {
    const b = svg.getBoundingClientRect(), r = clamp(Math.floor((e.clientY - b.top - G.top + 7) / G.pitch), 0, 7);
    const d = clamp(Math.round(((e.clientX - b.left - G.left) / (G.w - G.left)) * 366), 0, 365);
    show(Math.round((Date.UTC(2019 + r, 0, 1) + d * DAY - zero) / DAY));
  };
  svg.addEventListener("pointerdown", pick);
  svg.addEventListener("pointermove", (e) => { if (e.pointerType === "mouse") pick(e); });
  range.addEventListener("input", () => show(+range.value));
  draw();
  return draw;
}

/* Arrow keys step through marks. The text beside the chart says which one is chosen. */
function stepper(svg, count, choose, start) {
  let k = start;
  svg.tabIndex = 0;
  svg.addEventListener("keydown", (e) => {
    const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
    if (!step) return;
    e.preventDefault();
    choose((k + step + count) % count);
  });
  return { get: () => k, set: (v) => { k = v; } };
}

/* ---------- The test ---------- */
function scatter(D) {
  const svg = $("#scatter"), out = $("#pick"), [qa, qb, qc] = D.curve, line = (a) => qa * a * a + qb * a + qc;
  const T = [...D.test].sort((p, q) => p[1] - q[1]);
  svg.setAttribute("aria-label", `Scatter of ${T.length} images. Use the arrow keys to step through them.`);
  let P, ring;
  function choose(k) {
    key.set(k);
    const t = T[k], d = new Date(t[0]);
    ring.setAttribute("cx", P[k][0]); ring.setAttribute("cy", P[k][1]);
    out.innerHTML = `<b>${date(d)}</b><br>Meter ${gwh(t[2])} GWh, photo ${gwh(t[3])} GWh. The lake covered ${fmt(t[1], 1)} hectares.${["", " Part of the 2023 shutdown.", " This is the misread photo."][t[4]]}`;
  }
  const key = stepper(svg, T.length, choose, T.findIndex((t) => t[0].startsWith("2026-07-10")));
  function draw() {
    const phone = svg.getBoundingClientRect().width < 500, h = phone ? 360 : 470, w = fresh(svg, h), L = 30, B = 44, top = 22;
    const x = (a) => L + ((a - 15) / 13) * (w - L - 4), y = (m) => top + (1 - m / 9100) * (h - top - B);
    for (let g = 0; g <= 9; g += 3) { el(svg, "line", { x1: L, x2: w, y1: y(g * 1000), y2: y(g * 1000), stroke: C("rule") }); el(svg, "text", { x: L - 8, y: y(g * 1000) + 4, "text-anchor": "end" }, g); }
    for (let a = 16; a <= 28; a += 4) el(svg, "text", { x: x(a), y: h - B + 20, "text-anchor": "middle" }, a);
    el(svg, "text", { x: 0, y: 11, class: "k" }, "GWh, by the meter");
    el(svg, "text", { x: w, y: h - 6, "text-anchor": "end", class: "k" }, "Lake size in the photo, hectares");
    const A = Array.from({ length: 53 }, (_, i) => 15.4 + i * .24), ok = (m) => clamp(m, 0, 9100);
    el(svg, "path", { d: "M" + A.map((a) => `${x(a)} ${y(ok(line(a) + D.band))}`).join("L") + "L" + A.reverse().map((a) => `${x(a)} ${y(ok(line(a) - D.band))}`).join("L") + "Z", fill: C("wash") });
    el(svg, "path", { d: "M" + A.filter((a) => line(a) >= 0 && line(a) <= 9100).map((a) => `${x(a)} ${y(line(a))}`).join("L"), fill: "none", stroke: C("ink2"), "stroke-width": 1.5 });
    P = T.map((t) => [x(t[1]), y(t[2])]);
    T.forEach((t, k) => {
      const [px, py] = P[k];
      if (t[4] === 2) el(svg, "path", { d: `M${px - 6} ${py - 6}l12 12m0-12l-12 12`, stroke: C("rust"), "stroke-width": 3.5 });
      else el(svg, "circle", { cx: px, cy: py, r: 5.5, fill: t[4] ? C("paper") : C("water"), stroke: t[4] ? C("rust") : C("paper"), "stroke-width": t[4] ? 2.5 : 1.5 });
    });
    const s = T.findIndex((t) => t[4] === 1), m = T.findIndex((t) => t[4] === 2);
    el(svg, "text", { x: P[s][0] - 12, y: P[s][1] - 8, "text-anchor": "end", class: "k" }, "2023 shutdown, 8 images");
    el(svg, "text", { x: P[m][0], y: P[m][1] + 24, "text-anchor": "middle", class: "k" }, "Misread photo");
    ring = el(svg, "circle", { r: 11, fill: "none", stroke: C("ink"), "stroke-width": 2 });
    choose(key.get());
  }
  const near = (e) => {
    const b = svg.getBoundingClientRect(), X = e.clientX - b.left, Y = e.clientY - b.top;
    let best = 0, dist = 1e9;
    P.forEach(([px, py], k) => { const q = (px - X) ** 2 + (py - Y) ** 2; if (q < dist) { dist = q; best = k; } });
    if (dist < 2500 && best !== key.get()) choose(best);
  };
  svg.addEventListener("pointermove", near);
  svg.addEventListener("pointerdown", near);
  draw();
  return draw;
}

/* ---------- Yearly lines ---------- */
function yearLines(svg, D, o) {
  const box = svg.parentElement, tip = document.createElement("div");
  box.style.position = "relative";
  tip.className = "tip"; tip.hidden = true;
  box.append(tip);
  let G;
  function draw() {
    const h = o.h, w = fresh(svg, h), L = o.left ?? 34, R = 14, top = o.top ?? 22, B = 24;
    const x = (i) => L + 6 + (i / 7) * (w - L - R - 6), y = (v) => top + (1 - v / o.max) * (h - top - B);
    G = { x, w, y };
    for (const t of o.ticks) { el(svg, "line", { x1: L, x2: w, y1: y(t), y2: y(t), stroke: t ? C("hair") : C("ink2") }); el(svg, "text", { x: L - 8, y: y(t) + 4, "text-anchor": "end" }, o.tick(t)); }
    D.years.forEach((n, i) => { if (w > 330 || i % 2 === 0 || i === 7) if (w > 330 || i !== 6) el(svg, "text", { x: x(i), y: h - 5, "text-anchor": "middle" }, w > 420 ? n : "’" + n.slice(2)); });
    for (const s of o.series) {
      if (s.low) el(svg, "path", { d: "M" + s.high.map((v, i) => `${x(i)} ${y(v)}`).join("L") + "L" + s.low.map((v, i) => `${x(i)} ${y(v)}`).reverse().join("L") + "Z", fill: C("wash") });
    }
    for (const s of o.series) {
      el(svg, "path", { d: "M" + s.v.map((v, i) => `${x(i)} ${y(v)}`).join("L"), fill: "none", stroke: C(s.c), "stroke-width": 2.5, "stroke-linejoin": "round", "stroke-linecap": "round" });
      for (const i of s.mark) {
        el(svg, "circle", { cx: x(i), cy: y(s.v[i]), r: 5, fill: C(s.c), stroke: C("paper"), "stroke-width": 2 });
        el(svg, "text", { x: x(i), y: y(s.v[i]) + (s.under || (s.v[i - 1] > s.v[i] && s.v[i + 1] > s.v[i]) ? 19 : -11), "text-anchor": i === 0 ? "start" : i === 7 ? "end" : "middle", class: "k" }, o.val(s.v[i]));
      }
      if (s.name) el(svg, "text", { x: x(s.at[0]), y: y(s.v[Math.floor(s.at[0])]) + s.at[1], "text-anchor": s.at[2] || "start", class: "k" }, s.name);
    }
    G.line = el(svg, "line", { y1: top, y2: h - B, stroke: C("ink"), visibility: "hidden" });
  }
  const move = (e) => {
    const b = svg.getBoundingClientRect(), i = clamp(Math.round(((e.clientX - b.left - G.x(0)) / (G.x(7) - G.x(0))) * 7), 0, 7);
    G.line.setAttribute("x1", G.x(i)); G.line.setAttribute("x2", G.x(i)); G.line.setAttribute("visibility", "visible");
    tip.hidden = false;
    tip.innerHTML = `<b>${D.years[i]}</b>` + o.series.map((s) => `<br>${s.tip}: ${o.val(s.v[i])}${s.low ? ` (${o.val(s.low[i])} to ${o.val(s.high[i])})` : ""}`).join("");
    tip.style.top = "0px";
    tip.style.left = clamp(G.x(i) + 10 + tip.offsetWidth > G.w ? G.x(i) - tip.offsetWidth - 10 : G.x(i) + 10, 0, Math.max(0, G.w - tip.offsetWidth)) + "px";
  };
  const leave = () => { tip.hidden = true; G.line.setAttribute("visibility", "hidden"); };
  svg.addEventListener("pointermove", move);
  svg.addEventListener("pointerdown", move);
  svg.addEventListener("pointerleave", leave);
  draw();
  return draw;
}

/* ---------- Outages ---------- */
function outages(D) {
  const svg = $("#exh3"), out = $("#opick"), O = D.outages, t0 = Date.UTC(2019, 1, 1), t1 = Date.UTC(2026, 11, 1), at = (s) => Date.parse(s + "Z");
  svg.setAttribute("aria-label", `Timeline of ${O.length} outages at six units. Use the arrow keys to step through them.`);
  let R, sel;
  function choose(k) {
    key.set(k);
    const [u, a, b, n, why] = O[k], end = at(b) >= t1 ? "still out on 30 November 2026" : `to ${date(new Date(at(b)))}`;
    R.forEach((r, i) => r.setAttribute("stroke", i === k ? C("ink") : "none"));
    out.innerHTML = `<b>Unit ${u}, ${fmt(n)} days</b>, ${date(new Date(at(a)))} ${end}. Operator’s notice: ${why.replace(/&/g, "&amp;").replace(/</g, "&lt;")}.`;
  }
  const key = stepper(svg, O.length, choose, O.findIndex((o) => o[3] > 1000));
  function draw() {
    const phone = svg.getBoundingClientRect().width < 600, pitch = phone ? 34 : 38, top = 40, L = phone ? 44 : 60, h = top + 6 * pitch + 26, w = fresh(svg, h);
    const x = (t) => L + ((t - t0) / (t1 - t0)) * (w - L), bar = phone ? 18 : 22;
    for (const [a, b] of D.still) el(svg, "rect", { x: x(Date.parse(a)), y: 20, width: x(Date.parse(b)) - x(Date.parse(a)), height: h - 44, fill: "#dfe5e6" });
    D.still.forEach(([a, b]) => el(svg, "text", { x: (x(Date.parse(a)) + x(Date.parse(b))) / 2, y: 13, "text-anchor": "middle", class: "k" }, phone ? "All shut" : "Whole plant shut"));
    for (let y = 2019; y <= 2026; y++) { const X = Math.max(L, x(Date.UTC(y, 0, 1))); el(svg, "line", { x1: X, x2: X, y1: 20, y2: h - 24, stroke: C("rule") }); el(svg, "text", { x: X + 3, y: h - 6 }, phone ? "’" + (y - 2000) : y); }
    for (let u = 1; u <= 6; u++) { const Y = top + (u - 1) * pitch; el(svg, "line", { x1: L, x2: w, y1: Y + bar / 2, y2: Y + bar / 2, stroke: C("ink2") }); el(svg, "text", { x: 0, y: Y + bar / 2 + 4, class: "k" }, "Unit " + u); }
    R = O.map(([u, a, b, n, , un]) => {
      const X = x(at(a)), W = Math.max(3, x(at(b)) - X);
      return el(svg, "rect", { x: X, y: top + (u - 1) * pitch, width: W, height: bar, fill: un ? C("rust") : "#5e7079", "stroke-width": 2.5 });
    });
    O.forEach(([u, a, b, n, , un]) => { if (un && n > 1000) el(svg, "text", { x: x(at(a)) + 8, y: top + (u - 1) * pitch + bar / 2 + 4.5, style: "fill:#fff;font-weight:700" }, phone ? `${fmt(n)} days` : `${fmt(n)} days, unplanned`); });
    const s = O.findIndex((o) => o[5] && o[3] < 1000), sx = x(at(O[s][1])), sy = top + (O[s][0] - 1) * pitch;
    if (!phone) el(svg, "text", { x: sx - 6, y: sy + bar + 12, "text-anchor": "middle" }, "Unplanned");
    choose(key.get());
  }
  const near = (e) => {
    const b = svg.getBoundingClientRect(), X = e.clientX - b.left, Y = e.clientY - b.top;
    let best = -1, dist = 1e9;
    R.forEach((r, k) => {
      const rx = +r.getAttribute("x"), rw = +r.getAttribute("width"), ry = +r.getAttribute("y") + 11;
      const q = Math.max(rx - X, 0, X - rx - rw) + (Math.abs(Y - ry) > 18 ? 1e6 : 0);
      if (q < dist) { dist = q; best = k; }
    });
    if (dist < 14 && best !== key.get()) choose(best);
  };
  svg.addEventListener("pointermove", near);
  svg.addEventListener("pointerdown", near);
  draw();
  return draw;
}

function plants(D) {
  return D.plants.map((p, k) => {
    const box = document.createElement("div");
    $("#small").append(box);
    const svg = el(box, "svg", { role: "img", "aria-label": `${p.name}, declared power as a share of rating. The values are in the table below.` });
    const low = p.share.indexOf(Math.min(...p.share));
    const draw = yearLines(svg, D, { h: 215, left: 38, top: 46, max: 1, ticks: [0, .5, 1], tick: pct, val: pct, series: [{ v: p.share, c: "rust", mark: [low], under: true, tip: "Declared" }] });
    const name = () => { el(svg, "text", { x: 0, y: 14, class: "k", style: "font-size:15px" }, p.name); el(svg, "text", { x: 0, y: 31 }, `${fmt(p.mw)} MW`); };
    name();
    return () => { draw(); name(); };
  });
}

fetch("data.json").then((r) => r.json()).then((D) => {
  const h = (k) => D.hours.map((r) => r[k]);
  const redraw = [
    instrument(D), years(D), scatter(D), outages(D), ...plants(D),
    yearLines($("#exh1"), D, { h: 300, max: 1, ticks: [0, .25, .5, .75, 1], tick: pct, val: pct, left: 42, series: [
      { v: D.eff, c: "ink", mark: [7], tip: "Efficiency", name: "Efficiency", at: [4, -11] },
      { v: D.dec, c: "rust", mark: [0, 6], tip: "Declared power", name: "Declared power", at: [3, 34, "end"] }] }),
    yearLines($("#exh2"), D, { h: 300, max: 9, ticks: [0, 3, 6, 9], tick: (t) => t + " h", val: (v) => fmt(v, 1), left: 34, series: [
      { v: h(0), low: h(1), high: h(2), c: "water", mark: [0, 7], tip: "At declared power", name: "At declared power", at: [2, -48, "middle"] },
      { v: h(3), c: "ink", mark: [7], under: true, tip: "At full rating", name: "At full rating", at: [4, 22] }] }),
  ];
  let width = innerWidth, wait;
  addEventListener("resize", () => {
    if (innerWidth === width) return;
    width = innerWidth;
    clearTimeout(wait);
    wait = setTimeout(() => redraw.forEach((f) => f()), 120);
  });
}).catch(() => document.documentElement.classList.add("failed"));
