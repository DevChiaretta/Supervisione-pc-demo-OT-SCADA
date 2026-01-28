const $ = (id) => document.getElementById(id);

const state = {
  backendOnline: null,
  values: [],
  maxPoints: 30,
};

function logLine(msg) {
  const el = $("uiLog");
  const ts = new Date().toISOString().slice(0, 19);
  el.textContent = `[${ts}] ${msg}\n` + el.textContent;
}

function setBackendStatus(online) {
  state.backendOnline = online;

  const mini = $("backendStatus");
  const dot = $("backendDot");

  if (online) {
    mini.textContent = "Backend: online";
    dot.style.background = "rgba(34,197,94,.55)";
    dot.style.boxShadow = "0 0 0 4px rgba(34,197,94,.12)";
  } else {
    mini.textContent = "Backend: OFFLINE";
    dot.style.background = "rgba(255,77,77,.55)";
    dot.style.boxShadow = "0 0 0 4px rgba(255,77,77,.12)";
  }
}

function setQuality(q) {
  const b = $("qualityBadge");
  const label = $("qualityLabel");

  b.textContent = q;
  label.textContent = q;

  b.classList.remove("ok", "bad", "init");
  if (q === "OK") b.classList.add("ok");
  else if (q === "BAD") b.classList.add("bad");
  else b.classList.add("init");

  // lamps
  $("lampRed").classList.toggle("on", q === "BAD");
  $("lampYellow").classList.toggle("on", q === "INIT");
  $("lampGreen").classList.toggle("on", q === "OK");
}

async function fetchJson(url, opts) {
  const res = await fetch(url, opts);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return await res.json();
}

function pushValue(v) {
  if (v === null || v === undefined) return;
  state.values.push(Number(v));
  while (state.values.length > state.maxPoints) state.values.shift();
  drawSparkline();
}

function drawSparkline() {
  const c = $("sparkline");
  if (!c) return;

  const ctx = c.getContext("2d");
  const w = c.width;
  const h = c.height;

  ctx.clearRect(0, 0, w, h);

  // grid
  ctx.globalAlpha = 0.35;
  ctx.lineWidth = 1;
  ctx.strokeStyle = "rgba(255,255,255,.15)";
  for (let i = 1; i < 6; i++) {
    const y = (h / 6) * i;
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }
  ctx.globalAlpha = 1;

  const vals = state.values;
  if (vals.length < 2) return;

  const min = Math.min(...vals);
  const max = Math.max(...vals);
  const span = Math.max(1, max - min);

  const pad = 10;
  const xStep = (w - pad * 2) / (vals.length - 1);

  ctx.lineWidth = 2;
  ctx.strokeStyle = "rgba(232,240,251,.92)";
  ctx.beginPath();

  for (let i = 0; i < vals.length; i++) {
    const x = pad + i * xStep;
    const yNorm = (vals[i] - min) / span;
    const y = (h - pad) - yNorm * (h - pad * 2);

    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.stroke();

  // last point
  const last = vals[vals.length - 1];
  const x = pad + (vals.length - 1) * xStep;
  const yNorm = (last - min) / span;
  const y = (h - pad) - yNorm * (h - pad * 2);

  ctx.fillStyle = "rgba(34,197,94,.9)";
  ctx.beginPath();
  ctx.arc(x, y, 3.5, 0, Math.PI * 2);
  ctx.fill();
}

async function refreshSnapshot() {
  try {
    const snap = await fetchJson("/plc/snapshot");
    setBackendStatus(true);

    setQuality(snap.quality);

    $("plcValue").textContent = snap.value === null ? "—" : String(snap.value);
    $("plcTs").textContent = snap.timestamp || "—";
    $("plcErr").textContent = snap.error || "—";

    pushValue(snap.value);
  } catch (e) {
    setBackendStatus(false);
    setQuality("INIT");

    $("plcValue").textContent = "—";
    $("plcTs").textContent = "—";
    $("plcErr").textContent = "Backend offline";
  }
}

async function refreshMetrics() {
  try {
    const m = await fetchJson("/metrics");
    setBackendStatus(true);

    $("mUptime").textContent = String(m.uptime_seconds);
    $("mPolls").textContent = String(m.polls_total);
    $("mErrors").textContent = String(m.errors_total);
  } catch (e) {
    setBackendStatus(false);

    $("mUptime").textContent = "—";
    $("mPolls").textContent = "—";
    $("mErrors").textContent = "—";
  }
}

async function resetError() {
  try {
    await fetchJson("/plc/reset-error", { method: "POST" });
    logLine("Reset error -> requested");
    await refreshSnapshot();
    await refreshMetrics();
  } catch (e) {
    logLine("Reset error FAILED (backend offline?)");
  }
}

async function plcStop() {
  try {
    await fetchJson("/plc/stop", { method: "POST" });
    logLine("PLC stop -> requested");
  } catch {
    logLine("PLC stop FAILED");
  }
}

async function plcStart() {
  try {
    await fetchJson("/plc/start", { method: "POST" });
    logLine("PLC start -> requested");
  } catch {
    logLine("PLC start FAILED");
  }
}

function wireUi() {
  $("btnReset").addEventListener("click", resetError);
  $("btnStop").addEventListener("click", plcStop);
  $("btnStart").addEventListener("click", plcStart);

  // first draw empty
  drawSparkline();
}

function startLoops() {
  refreshSnapshot();
  refreshMetrics();

  setInterval(refreshSnapshot, 1000);
  setInterval(refreshMetrics, 2000);
}

wireUi();
startLoops();
logLine("UI started. Snapshot: 1s · Metrics: 2s · Sparkline: 30 points");
