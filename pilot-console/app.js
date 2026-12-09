/* Ayaskant experimental pilot console. No framework, no external requests. */
'use strict';

const $ = (id) => document.getElementById(id);
const state = {
  token: sessionStorage.getItem('ayaskant-token') || '',
  map: null,
  mapImage: null,
  history: [],
  events: [],
  latest: null,
  lastEventAt: performance.now(),
  connection: 'connecting',
  abort: null,
  demoSpeed: 2,
  demoRequested: false,
};

const sourceLabels = {
  GNSS: 'GNSS solution',
  MAGNETIC: 'Magnetic-aided solution',
  INS: 'INS dead reckoning',
};

function setConnection(status, text) {
  state.connection = status;
  const el = $('connection');
  el.className = `connection ${status}`;
  el.lastChild.textContent = ` ${text}`;
  $('footer-status').textContent = text;
}

async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (state.token) headers['X-Ayaskant-Token'] = state.token;
  if (options.body) headers['Content-Type'] = 'application/json';
  const response = await fetch(path, { ...options, headers });
  if (response.status === 401 && path !== '/api/session') {
    state.token = '';
    sessionStorage.removeItem('ayaskant-token');
    await bootstrap();
    throw new Error('Session renewed; retry the action');
  }
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
  return data;
}

async function bootstrap() {
  const response = await fetch('/api/session', { cache: 'no-store' });
  if (!response.ok) throw new Error('Unable to establish a same-origin session');
  const session = await response.json();
  state.token = session.token;
  sessionStorage.setItem('ayaskant-token', state.token);
  state.map = session.map;
  $('map-name').textContent = session.map.name;
  await loadMapImage();
}

async function loadMapImage() {
  try {
    const response = await fetch('/api/map.png', { headers: { 'X-Ayaskant-Token': state.token } });
    if (!response.ok) throw new Error('Map image failed');
    const blob = await response.blob();
    state.mapImage = await createImageBitmap(blob);
    $('map-empty').style.display = 'none';
    drawMap();
  } catch (error) {
    $('map-empty').style.display = 'grid';
    $('map-empty').textContent = error.message;
  }
}

function connectStream() {
  if (state.abort) state.abort.abort();
  const abort = new AbortController();
  state.abort = abort;
  setConnection('connecting', 'Connecting');
  fetch('/api/stream', { headers: { 'X-Ayaskant-Token': state.token }, signal: abort.signal })
    .then(async (response) => {
      if (!response.ok) throw new Error(`Stream rejected (${response.status})`);
      setConnection('online', 'Live telemetry');
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        let boundary;
        while ((boundary = buffer.indexOf('\n\n')) >= 0) {
          const block = buffer.slice(0, boundary);
          buffer = buffer.slice(boundary + 2);
          const dataLine = block.split('\n').find((line) => line.startsWith('data: '));
          if (dataLine) handleEvent(JSON.parse(dataLine.slice(6)));
        }
      }
      throw new Error('Stream closed');
    })
    .catch((error) => {
      if (error.name === 'AbortError') return;
      setConnection('offline', 'Reconnecting');
      setTimeout(connectStream, 1500);
    });
}

function handleEvent(event) {
  if (event.type === 'navigation') {
    state.latest = event.data;
    state.lastEventAt = performance.now();
    state.history.push({ estimate: event.data, truth: event.demo_truth || null });
    if (state.history.length > 600) state.history.shift();
    updateSolution(event.data);
    updatePipeline(event.data);
    drawMap();
    drawChart();
    maybeLogTransition(event.data);
  } else if (event.type === 'reset') {
    state.history = [];
    state.latest = null;
    state.events = [];
    renderEvents();
    updateSolution(null);
    updatePipeline(null);
    drawMap();
    drawChart();
    $('start-demo').disabled = false;
    $('start-demo').textContent = 'Start replay';
    state.demoRequested = false;
  } else if (event.type === 'demo_complete') {
    addEvent('Replay complete', 'recovery');
    $('start-demo').disabled = false;
    $('start-demo').textContent = 'Start replay';
    state.demoRequested = false;
  } else if (event.type === 'demo_error') {
    addEvent(event.message, 'alarm');
    $('start-demo').disabled = false;
    $('start-demo').textContent = 'Start replay';
    state.demoRequested = false;
  }
}

function updateSolution(estimate) {
  if (!estimate) {
    $('solution-heading').textContent = 'Awaiting telemetry';
    $('quality').textContent = 'NO DATA';
    $('quality').className = 'badge neutral';
    for (const id of ['latitude', 'longitude', 'altitude', 'uncertainty', 'sample-age']) $(id).textContent = '—';
    $('system-note').textContent = 'Start the synthetic demo or connect a telemetry source.';
    return;
  }
  $('solution-heading').textContent = sourceLabels[estimate.source] || 'Navigation estimate';
  const quality = estimate.quality === 'CAUTION' || estimate.status === 'DEGRADED' ? 'caution' : 'good';
  $('quality').textContent = estimate.status === 'DEGRADED' ? 'DEGRADED' : estimate.quality;
  $('quality').className = `badge ${quality}`;
  $('latitude').textContent = `${estimate.latitude_deg.toFixed(6)}°`;
  $('longitude').textContent = `${estimate.longitude_deg.toFixed(6)}°`;
  $('altitude').textContent = estimate.altitude_m.toFixed(0);
  $('uncertainty').textContent = estimate.horizontal_uncertainty_m.toFixed(0);
  $('system-note').textContent = estimate.reasons.length ? estimate.reasons.join(' · ') : 'No integrity or availability warnings.';

  $('gnss-state').textContent = estimate.integrity.status;
  $('mag-available').textContent = estimate.magnetic_available ? 'Available' : 'Unavailable';
  $('mag-confidence').textContent = `${estimate.magnetic_confidence.toFixed(0)}%`;
  $('confidence-value').textContent = `${estimate.magnetic_confidence.toFixed(0)}%`;
  $('confidence-bar').style.width = `${estimate.magnetic_confidence}%`;
  $('map-coverage').textContent = `${(estimate.map_coverage * 100).toFixed(0)}%`;
  $('observability').textContent = estimate.observability_nt_per_m.toFixed(4);
  $('ess').textContent = estimate.effective_sample_size.toFixed(0);
  $('nis').textContent = estimate.integrity.nis.toFixed(2);
}

function updatePipeline(estimate) {
  const gnss = $('pipe-gnss');
  const mag = $('pipe-mag');
  const parakh = $('pipe-parakh');
  const output = $('pipe-output');
  gnss.className = 'pipeline-node';
  mag.className = 'pipeline-node';
  parakh.className = 'pipeline-node monitor';
  output.className = 'pipeline-node output';
  if (!estimate) {
    $('pipeline-stage').textContent = 'Starting synthetic replay…';
    $('pipe-gnss-state').textContent = 'Waiting';
    $('pipe-mag-state').textContent = 'Waiting';
    $('pipe-parakh-state').textContent = 'Integrity check';
    $('pipe-output-state').textContent = 'Awaiting fix';
    return;
  }
  const integrity = estimate.integrity.status;
  if (integrity === 'ACCEPTED') {
    gnss.classList.add('active');
    $('pipe-gnss-state').textContent = 'Accepted';
  } else if (integrity === 'REJECTED_SUSPECT') {
    gnss.classList.add('rejected');
    $('pipe-gnss-state').textContent = 'Withheld';
  } else if (integrity === 'NOT_EVALUATED') {
    gnss.classList.add('warning');
    $('pipe-gnss-state').textContent = 'Unchecked';
  } else {
    $('pipe-gnss-state').textContent = 'Unavailable';
  }
  if (estimate.magnetic_available) {
    mag.classList.add('active');
    $('pipe-mag-state').textContent = 'Aiding position';
  } else {
    mag.classList.add('warning');
    $('pipe-mag-state').textContent = 'Aiding unavailable';
  }
  if (estimate.quality === 'CAUTION' || estimate.status === 'DEGRADED') parakh.classList.add('warning');
  else parakh.classList.add('active');
  $('pipe-parakh-state').textContent = estimate.status === 'DEGRADED' ? 'Degraded output' : 'Monitoring agreement';
  output.classList.add('active');
  $('pipe-output-state').textContent = estimate.source === 'MAGNETIC' ? 'Magnetic + INS' : estimate.source;
  if (estimate.source === 'GNSS') {
    $('pipeline-stage').textContent = 'Satellite fix available · magnetic evidence cross-checks it';
  } else if (estimate.source === 'MAGNETIC' && integrity === 'REJECTED_SUSPECT') {
    $('pipeline-stage').textContent = 'GNSS withheld · magnetic map + INS carry the estimate';
  } else if (estimate.source === 'MAGNETIC') {
    $('pipeline-stage').textContent = 'GNSS lost · magnetic map + INS carry the estimate';
  } else {
    $('pipeline-stage').textContent = 'Magnetic aiding unavailable · INS drift is shown explicitly';
  }
}

function maybeLogTransition(estimate) {
  const previous = state.history.length > 1 ? state.history[state.history.length - 2].estimate : null;
  if (!previous || previous.source !== estimate.source) {
    addEvent(`Solution source → ${estimate.source}`, estimate.source === 'INS' ? 'alarm' : 'recovery');
  }
  if (previous && previous.integrity.status !== estimate.integrity.status) {
    addEvent(`GNSS monitor → ${estimate.integrity.status}`, estimate.integrity.status === 'REJECTED_SUSPECT' ? 'alarm' : 'info');
  }
}

function addEvent(text, kind = 'info') {
  const last = state.events[state.events.length - 1];
  if (last && last.text === text && performance.now() - last.at < 1000) return;
  state.events.push({ text, kind, at: performance.now(), t: state.latest ? state.latest.timestamp_s : 0 });
  if (state.events.length > 60) state.events.shift();
  renderEvents();
}

function renderEvents() {
  const list = $('events');
  list.replaceChildren();
  if (!state.events.length) {
    const empty = document.createElement('li');
    empty.className = 'event-empty';
    empty.textContent = 'No transitions yet.';
    list.append(empty);
    return;
  }
  for (const event of [...state.events].reverse()) {
    const li = document.createElement('li');
    li.className = event.kind;
    const time = document.createElement('time');
    time.textContent = `${event.t.toFixed(1)}s`;
    const text = document.createElement('span');
    text.textContent = event.text;
    li.append(time, text);
    list.append(li);
  }
}

function prepareCanvas(canvas) {
  const rect = canvas.getBoundingClientRect();
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  const width = Math.max(1, Math.round(rect.width * ratio));
  const height = Math.max(1, Math.round(rect.height * ratio));
  if (canvas.width !== width || canvas.height !== height) {
    canvas.width = width;
    canvas.height = height;
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  return { ctx, width: rect.width, height: rect.height };
}

function project(lat, lon, width, height) {
  if (!state.map || !Number.isFinite(lat) || !Number.isFinite(lon)) return null;
  const b = state.map.bounds;
  return {
    x: (lon - b.west) / (b.east - b.west) * width,
    y: (1 - (lat - b.south) / (b.north - b.south)) * height,
  };
}

function drawTrack(ctx, points, width, height, color, dashed = false) {
  ctx.save();
  ctx.strokeStyle = color;
  ctx.lineWidth = 1.8;
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  if (dashed) ctx.setLineDash([5, 5]);
  ctx.beginPath();
  let started = false;
  for (const point of points) {
    const p = project(point[0], point[1], width, height);
    if (!p) { started = false; continue; }
    if (!started) { ctx.moveTo(p.x, p.y); started = true; }
    else ctx.lineTo(p.x, p.y);
  }
  ctx.stroke();
  ctx.restore();
}

function drawMap() {
  const { ctx, width, height } = prepareCanvas($('map-canvas'));
  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = '#07111d';
  ctx.fillRect(0, 0, width, height);
  if (state.mapImage) ctx.drawImage(state.mapImage, 0, 0, width, height);
  else {
    ctx.strokeStyle = '#1d3043';
    ctx.lineWidth = 1;
    for (let x = 0; x < width; x += 50) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, height); ctx.stroke(); }
    for (let y = 0; y < height; y += 50) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke(); }
  }
  const truth = state.history.filter((h) => h.truth).map((h) => [h.truth.latitude_deg, h.truth.longitude_deg]);
  const ins = state.history.map((h) => [h.estimate.ins_latitude_deg, h.estimate.ins_longitude_deg]);
  const gnss = state.history.filter((h) => h.estimate.gnss_latitude_deg !== null)
    .map((h) => [h.estimate.gnss_latitude_deg, h.estimate.gnss_longitude_deg]);
  const solution = state.history.map((h) => [h.estimate.latitude_deg, h.estimate.longitude_deg]);
  drawTrack(ctx, truth, width, height, '#d9e4eeaa', true);
  drawTrack(ctx, ins, width, height, '#ffbf69');
  drawTrack(ctx, gnss, width, height, '#64a9ff');
  drawTrack(ctx, solution, width, height, '#52e0d1');
  if (state.latest) {
    const point = project(state.latest.latitude_deg, state.latest.longitude_deg, width, height);
    if (point) {
      ctx.beginPath();
      ctx.arc(point.x, point.y, 5, 0, Math.PI * 2);
      ctx.fillStyle = '#52e0d1';
      ctx.shadowColor = '#52e0d1';
      ctx.shadowBlur = 12;
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.strokeStyle = '#eafffb';
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }
  }
}

function drawChart() {
  const { ctx, width, height } = prepareCanvas($('chart-canvas'));
  ctx.clearRect(0, 0, width, height);
  const padding = { left: 36, right: 12, top: 12, bottom: 22 };
  const plotW = width - padding.left - padding.right;
  const plotH = height - padding.top - padding.bottom;
  ctx.font = '10px system-ui, sans-serif';
  ctx.strokeStyle = '#1d3043';
  ctx.fillStyle = '#8da3b8';
  ctx.lineWidth = 1;
  for (let i = 0; i <= 3; i++) {
    const y = padding.top + plotH * i / 3;
    ctx.beginPath(); ctx.moveTo(padding.left, y); ctx.lineTo(width - padding.right, y); ctx.stroke();
  }
  const data = state.history.slice(-180);
  if (!data.length) return;
  const maxUncertainty = Math.max(100, ...data.map((h) => h.estimate.horizontal_uncertainty_m)) * 1.1;
  ctx.fillText(`${maxUncertainty.toFixed(0)}m`, 2, padding.top + 4);
  ctx.fillText('0m', 12, padding.top + plotH);
  ctx.fillText('confidence', padding.left, height - 4);
  ctx.fillText('100%', width - 38, padding.top + 4);
  const x = (i) => padding.left + (data.length === 1 ? 0 : i / (data.length - 1) * plotW);
  const y = (value) => padding.top + plotH * (1 - Math.min(value, maxUncertainty) / maxUncertainty);
  ctx.beginPath();
  data.forEach((h, i) => { if (i === 0) ctx.moveTo(x(i), y(h.estimate.horizontal_uncertainty_m)); else ctx.lineTo(x(i), y(h.estimate.horizontal_uncertainty_m)); });
  ctx.strokeStyle = '#ffbf69'; ctx.lineWidth = 1.8; ctx.stroke();
  ctx.beginPath();
  data.forEach((h, i) => {
    const cy = padding.top + plotH * (1 - h.estimate.magnetic_confidence / 100);
    if (i === 0) ctx.moveTo(x(i), cy); else ctx.lineTo(x(i), cy);
  });
  ctx.strokeStyle = '#52e0d1'; ctx.lineWidth = 1.8; ctx.stroke();
}

async function startDemo(scenario, speed) {
  if (state.demoRequested) return;
  state.demoRequested = true;
  const button = $('start-demo');
  button.disabled = true;
  button.textContent = 'Starting…';
  try {
    await api('/api/demo', { method: 'POST', body: JSON.stringify({ action: 'start', scenario, speed }) });
    button.textContent = 'Replay running';
  } catch (error) {
    state.demoRequested = false;
    button.disabled = false;
    button.textContent = 'Start replay';
    addEvent(error.message, 'alarm');
  }
}

$('demo-form').addEventListener('submit', (event) => {
  event.preventDefault();
  startDemo($('scenario').value, Number($('speed').value));
});

$('reset').addEventListener('click', async () => {
  try {
    await api('/api/reset', { method: 'POST', body: '{}' });
    addEvent('Navigation state reset', 'info');
  } catch (error) { addEvent(error.message, 'alarm'); }
});

$('clear-events').addEventListener('click', () => { state.events = []; renderEvents(); });
window.addEventListener('resize', () => { drawMap(); drawChart(); });
window.addEventListener('beforeunload', () => { if (state.abort) state.abort.abort(); });
setInterval(() => {
  if (state.latest) $('sample-age').textContent = ((performance.now() - state.lastEventAt) / 1000).toFixed(1);
}, 250);

(async () => {
  try {
    await bootstrap();
    connectStream();
    // Open directly into a visualized explanation rather than a setup screen.
    setTimeout(() => startDemo('jamming', 2), 650);
  } catch (error) {
    setConnection('offline', 'Service unavailable');
    $('system-note').textContent = error.message;
  }
})();
