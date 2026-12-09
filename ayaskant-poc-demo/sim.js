/* ===========================================================================
   AYASKANT PoC — simulation engine (pure logic, no DOM).
   Demonstrates the PARAKH concept: GNSS <-> magnetic-anomaly navigation,
   two-way integrity monitoring (NIS + CUSUM + observability-gated isolation).

   HONEST LABEL: this is a simulated world demonstrating algorithm behavior.
   Revised Python estimators have synthetic evidence only; real-flight validation is pending.

   Loaded by index.html (browser) and test-sim.js (node). Classic script —
   works from file:// with zero dependencies.
   =========================================================================== */
'use strict';

/* ---------------- deterministic RNG (mulberry32) ---------------- */
function makeRNG(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function randn(rng) {
  let u = 0, v = 0;
  while (u === 0) u = rng();
  while (v === 0) v = rng();
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}

/* ---------------- magnetic anomaly world (value-noise field) ---------------- */
function makeWorld(seed, opts) {
  opts = opts || {};
  const W = opts.widthM || 12000;         // east extent (m)
  const H = opts.heightM || 8000;         // north extent (m)
  const nx = opts.nx || 96, ny = opts.ny || 64;
  const amp = opts.ampNt || 80;           // anomaly amplitude (nT)
  const rng = makeRNG(seed);
  let g = new Float32Array(nx * ny);
  for (let i = 0; i < g.length; i++) g[i] = randn(rng);
  // separable box blur -> smooth, ~coherent anomaly features
  const passes = opts.smooth || 5, r = opts.blurRadius || 2;
  for (let p = 0; p < passes; p++) {
    let h = new Float32Array(nx * ny);
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
      let s = 0, c = 0;
      for (let k = -r; k <= r; k++) { const xx = x + k; if (xx >= 0 && xx < nx) { s += g[y * nx + xx]; c++; } }
      h[y * nx + x] = s / c;
    }
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
      let s = 0, c = 0;
      for (let k = -r; k <= r; k++) { const yy = y + k; if (yy >= 0 && yy < ny) { s += h[yy * nx + x]; c++; } }
      g[y * nx + x] = s / c;
    }
  }
  // normalize to amplitude
  let mean = 0; for (let i = 0; i < g.length; i++) mean += g[i]; mean /= g.length;
  let sd = 0; for (let i = 0; i < g.length; i++) sd += (g[i] - mean) * (g[i] - mean);
  sd = Math.sqrt(sd / g.length) || 1;
  for (let i = 0; i < g.length; i++) g[i] = (g[i] - mean) / sd * amp;

  const world = {
    W, H, nx, ny, g, amp,
    dx: W / (nx - 1), dy: H / (ny - 1),
    sample: function (x, y) {                    // bilinear, clamped
      const fx = Math.min(Math.max(x / world.dx, 0), nx - 1.001);
      const fy = Math.min(Math.max(y / world.dy, 0), ny - 1.001);
      const i = Math.floor(fx), j = Math.floor(fy);
      const tx = fx - i, ty = fy - j;
      const a = g[j * nx + i], b = g[j * nx + i + 1];
      const c = g[(j + 1) * nx + i], d = g[(j + 1) * nx + i + 1];
      return (1 - tx) * (1 - ty) * a + tx * (1 - ty) * b + (1 - tx) * ty * c + tx * ty * d;
    },
    gradMag: function (x, y) {                   // |dT/dx| in nT/m (grid-based)
      const step = world.dx;
      const gx = (world.sample(x + step, y) - world.sample(x - step, y)) / (2 * step);
      const gy = (world.sample(x, y + step) - world.sample(x, y - step)) / (2 * step);
      return Math.hypot(gx, gy);
    }
  };
  // relative observability O = gradient / median gradient (1.0 = typical terrain)
  const grads = [];
  for (let j = 0; j < ny; j += 4) for (let i = 0; i < nx; i += 4) grads.push(world.gradMag(i * world.dx, j * world.dy));
  grads.sort((a, b) => a - b);
  const med = grads[Math.floor(grads.length / 2)] || 1e-6;
  world.obs = function (x, y) { return world.gradMag(x, y) / med; };
  return world;
}

/* ---------------- flight path (Catmull-Rom spline, constant speed) ---------------- */
function makePath(waypoints, speed) {
  const pts = waypoints.slice();
  pts.unshift(waypoints[0]); pts.push(waypoints[waypoints.length - 1]);
  const segLens = [], samples = [];
  const K = 24;
  for (let i = 1; i < pts.length - 2; i++) {
    for (let k = 0; k < K; k++) {
      const t = k / K;
      const p0 = pts[i - 1], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2];
      const t2 = t * t, t3 = t2 * t;
      const x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3);
      const y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3);
      samples.push([x, y]);
    }
  }
  samples.push(pts[pts.length - 2]);
  let total = 0;
  for (let i = 1; i < samples.length; i++) { total += Math.hypot(samples[i][0] - samples[i - 1][0], samples[i][1] - samples[i - 1][1]); segLens.push(total); }
  return {
    duration: total / speed,
    length: total,
    at: function (t) {                            // position + heading at time t
      const d = Math.min(Math.max(t * speed, 0), total - 1e-6);
      let i = segLens.findIndex(L => L >= d); if (i < 0) i = segLens.length - 1;
      const s0 = i > 0 ? segLens[i - 1] : 0, s1 = segLens[i];
      const f = (d - s0) / Math.max(s1 - s0, 1e-6);
      const p0 = samples[Math.max(i - 1, 0)], p1 = samples[i + 1] || samples[i];
      const x = samples[i][0] + (samples[Math.min(i + 1, samples.length - 1)][0] - samples[i][0]) * f;
      const y = samples[i][1] + (samples[Math.min(i + 1, samples.length - 1)][1] - samples[i][1]) * f;
      const hdg = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]);   // heading: 0 = +x (east)
      return { x, y, hdg };
    }
  };
}

/* ---------------- scenario config ---------------- */
const ATTACKS = ['none', 'jamming', 'static', 'drift', 'mapfault'];
function defaultConfig(overrides) {
  return Object.assign({
    seed: 7,
    speed: 50,                 // m/s
    dt: 0.5,                   // sim step (s)
    sensorTier: 'stinger',     // 'stinger' (clean, 3 nT) | 'cabin' (noisy, 12 nT)
    attack: 'drift',           // ATTACKS
    attackStart: 45,           // s
    driftRate: 90,             // m/min (takeover ramp; 90 = "slow creep" at 1.5 m/s)
    staticOffset: 500,         // m
    nParticles: 250,
    // PARAKH constants (mirrors code/specs/PARAKH_spec.md, scaled for the demo)
    k_instant: 4.5,
    cusum_slack: 2.2,
    cusum_h: 8.0,
    obsHigh: 1.2,
    obsLow: 0.5,
    recoverEpochs: 30,
  }, overrides || {});
}

/* ---------------- the simulation ---------------- */
function createSim(cfg) {
  cfg = defaultConfig(cfg);
  const world = makeWorld(cfg.seed);
  const rng = makeRNG(cfg.seed + 101);
  const sigmaMeas = cfg.sensorTier === 'cabin' ? 12 : 3;      // nT
  const path = makePath([[600, 1200], [2600, 3400], [5200, 1600], [7600, 3800], [9800, 2200], [11400, 4200]], cfg.speed);

  // map-fault scenario: pick the lowest-observability patch along the path
  let faultCenter = null;
  if (cfg.attack === 'mapfault') {
    let best = Infinity;
    for (let t = 0; t < path.duration; t += 2) {
      const p = path.at(t); const o = world.obs(p.x, p.y);
      if (o < best) { best = o; faultCenter = [p.x, p.y]; }
    }
    world.sampleOrig = world.sample;
    world.sample = function (x, y) {                        // corrupt map in the patch
      const d = Math.hypot(x - faultCenter[0], y - faultCenter[1]);
      return world.sampleOrig(x, y) + (d < 700 ? 55 : 0);   // bogus map bump
    };
    world.sampleTruth = world.sampleOrig;                   // truth uses clean field
    const obsOrig = world.obs;                              // observability of the TERRAIN
    world.obs = function (x, y) {                           // (the fault is a survey gap:
      const d = Math.hypot(x - faultCenter[0], y - faultCenter[1]);   //  map unreliable there)
      return d < 700 ? 0.25 : obsOrig(x, y);
    };
  } else {
    world.sampleTruth = world.sample;
  }

  const start = path.at(0);
  const N = cfg.nParticles;
  const state = {
    t: 0, step: 0, cfg, world, path, sigmaMeas, faultCenter,
    done: false,
    truth: { x: start.x, y: start.y, hdg: start.hdg },
    ins: { x: start.x, y: start.y, vbias: 0 },
    gnss: { x: start.x, y: start.y, valid: true },
    particles: [], weights: [],
    parakh: {
      g: 0, z: 0, alarm: false, state: 'NOMINAL', decision: 'FUSED',
      cooldown: 0, cleanStreak: 0, alarmTime: null, firstAlarmFor: null,
    },
    pl: 60, err: { gnss: 0, mag: 0, ins: 0, sol: 0 }, obs: 1,
    history: [], events: [],
  };
  for (let i = 0; i < N; i++) {
    state.particles.push([start.x + randn(rng) * 60, start.y + randn(rng) * 60]);
    state.weights.push(1 / N);
  }
  // precompute "map fault" corrupted region for observability honesty note
  return state;
}

function pushEvent(state, text, kind) {
  state.events.push({ t: state.t, text, kind: kind || 'info' });
  if (state.events.length > 60) state.events.shift();
}

function stepSim(state) {
  const { cfg, world, path } = state;
  const dt = cfg.dt;
  if (state.t >= path.duration) { state.done = true; return state; }
  state.t += dt; state.step++;

  /* ---- truth ---- */
  const p = path.at(state.t);
  const vx = (p.x - state.truth.x) / dt, vy = (p.y - state.truth.y) / dt;
  state.truth = { x: p.x, y: p.y, hdg: p.hdg };

  /* ---- INS (velocity aiding + slow bias walk) ---- */
  state.ins.vbias += randn(rng(state)) * 0.02;
  state.ins.x += (vx + state.ins.vbias) * dt;
  state.ins.y += (vy + 0.6 * state.ins.vbias) * dt;

  /* ---- GNSS channel (attacked) ---- */
  const attacking = state.t >= cfg.attackStart && cfg.attack !== 'none';
  let gx = state.truth.x + randn(rng(state)) * 2;
  let gy = state.truth.y + randn(rng(state)) * 2;
  let valid = true;
  if (attacking) {
    if (cfg.attack === 'jamming') valid = false;
    else if (cfg.attack === 'static') { gx += cfg.staticOffset * 0.7; gy += cfg.staticOffset * 0.7; }
    else if (cfg.attack === 'drift') {
      const ramp = (state.t - cfg.attackStart) / 60 * cfg.driftRate;   // meters
      gy += ramp; gx += 0.15 * ramp;
    } else if (cfg.attack === 'mapfault') { /* GNSS stays honest */ }
  }
  state.gnss = { x: gx, y: gy, valid };

  /* ---- magnetometer measurement (of the TRUE field) ---- */
  const zMag = world.sampleTruth(state.truth.x, state.truth.y) + randn(rng(state)) * state.sigmaMeas;
  state.zMag = zMag;

  /* ---- particle filter (map-matching navigator) ---- */
  const P = state.particles, w = state.weights;
  for (let i = 0; i < P.length; i++) {
    P[i][0] += vx * dt + randn(rng(state)) * 2.2;
    P[i][1] += vy * dt + randn(rng(state)) * 2.2;
    const innov = zMag - world.sample(P[i][0], P[i][1]);
    w[i] *= Math.exp(-(innov * innov) / (2 * state.sigmaMeas * state.sigmaMeas));
    if (!(w[i] > 0)) w[i] = 1e-300;
  }
  let wsum = 0; for (let i = 0; i < w.length; i++) wsum += w[i];
  for (let i = 0; i < w.length; i++) w[i] /= wsum;
  let neff = 0; for (let i = 0; i < w.length; i++) neff += w[i] * w[i];
  neff = 1 / neff;
  if (neff < P.length / 3) {                                   // systematic resample
    const newP = []; const rngR = rng(state);
    const cum = []; let acc = 0;
    for (let i = 0; i < w.length; i++) { acc += w[i]; cum.push(acc); }
    let j = 0;
    for (let i = 0; i < P.length; i++) {
      const u = (i + rngR()) / P.length;
      while (j < cum.length - 1 && cum[j] < u) j++;
      newP.push([P[j][0] + randn(rng(state)) * 1.5, P[j][1] + randn(rng(state)) * 1.5]);
    }
    state.particles = newP; state.weights = newP.map(() => 1 / newP.length);
  }
  let mx = 0, my = 0; for (let i = 0; i < state.particles.length; i++) { mx += state.weights[i] * state.particles[i][0]; my += state.weights[i] * state.particles[i][1]; }
  let vx2 = 0, vy2 = 0; for (let i = 0; i < state.particles.length; i++) { vx2 += state.weights[i] * (state.particles[i][0] - mx) ** 2; vy2 += state.weights[i] * (state.particles[i][1] - my) ** 2; }
  const sigmaMag = Math.max(Math.sqrt(vx2 + vy2) / 2, 12);     // uncertainty floor 12 m
  state.sigmaMag = sigmaMag; state.magVx = vx2; state.magVy = vy2;

  /* ---- errors + PARAKH output solution (spec-faithful fusion) ---- */
  const errG = state.gnss.valid ? Math.hypot(gx - state.truth.x, gy - state.truth.y) : NaN;
  const errM = Math.hypot(mx - state.truth.x, my - state.truth.y);
  const errI = Math.hypot(state.ins.x - state.truth.x, state.ins.y - state.truth.y);
  state.obs = world.obs(state.truth.x, state.truth.y);

  /* ---- PARAKH (two-way integrity) ---- */
  const K = state.parakh;
  if (state.gnss.valid) {
    const dx = gx - mx, dy = gy - my;
    const sigmaG = 3;                                          // spoofed GNSS *looks* confident
    const z = Math.hypot(dx, dy) / Math.sqrt(sigmaG * sigmaG + sigmaMag * sigmaMag);
    K.z = z;
    K.g = Math.max(0, K.g + (z - cfg.cusum_slack) * dt);
    const instant = z > cfg.k_instant;
    const cusum = K.g > cfg.cusum_h;
    if ((instant || cusum) && !K.alarm) {
      K.alarm = true; K.alarmTime = state.t; K.refG = undefined; K.refM = undefined;
      // two-way isolation: who lies? consult the map's own observability
      const O = state.obs;
      if (O >= cfg.obsHigh) { K.state = 'GNSS_FAULT'; K.decision = 'MAGNAV_ONLY'; }
      else if (O <= cfg.obsLow) { K.state = 'MAP_FAULT'; K.decision = 'GNSS_ONLY'; }
      else { K.state = 'SUSPECT'; K.decision = 'FUSED_DEGRADED'; }
      pushEvent(state, `${instant ? 'Disagreement' : 'CUSUM ramp'} detected (z=${z.toFixed(1)}) → ${K.state}`, 'alarm');
    }
    if (K.alarm) {
      // INS-referee adjudication (spec §4): short-term inertial consistency decides
      // who is lying when terrain observability is ambiguous. δ = channel vs INS.
      const dG = Math.hypot(gx - state.ins.x, gy - state.ins.y);
      const dM = Math.hypot(mx - state.ins.x, my - state.ins.y);
      K.refG = K.refG === undefined ? dG : 0.85 * K.refG + 0.15 * dG;
      K.refM = K.refM === undefined ? dM : 0.85 * K.refM + 0.15 * dM;
      if (K.state === 'SUSPECT') {
        if (K.refG > 2 * K.refM + 40) {
          K.state = 'GNSS_FAULT'; K.decision = 'MAGNAV_ONLY';
          pushEvent(state, 'INS referee: GNSS diverging from inertial estimate → GNSS_FAULT', 'alarm');
        } else if (K.refM > 2 * K.refG + 40) {
          K.state = 'MAP_FAULT'; K.decision = 'GNSS_ONLY';
          pushEvent(state, 'INS referee: magnetic solution diverging → MAP_FAULT', 'alarm');
        }
      }
      K.cleanStreak = (z < 1.0) ? K.cleanStreak + 1 : 0;
      if (K.cleanStreak >= cfg.recoverEpochs) {
        K.alarm = false; K.state = 'NOMINAL'; K.decision = 'FUSED'; K.g = 0; K.cleanStreak = 0;
        K.refG = undefined; K.refM = undefined;
        pushEvent(state, 'Channels consistent again → GNSS reinstated', 'recover');
      }
    } else if (z > 1.8 && K.state === 'NOMINAL' && attacking) {
      K.state = 'SUSPECT'; K.decision = 'FUSED_DEGRADED';
      pushEvent(state, 'Channels disagreeing — watching closely (SUSPECT)', 'warn');
    }
    state.pl = 3 * sigmaMag;
  } else {
    K.z = 0; K.decision = 'MAGNAV_ONLY';
    if (K.state !== 'GNSS_LOST') { K.state = 'GNSS_LOST'; pushEvent(state, 'GNSS lost (jamming) → MagNav carries the solution', 'alarm'); }
    state.pl = 3 * sigmaMag;
  }

  /* ---- output solution (spec-faithful fusion — never "pick the better one") ---- */
  let solX, solY;
  if (K.decision === 'MAGNAV_ONLY') { solX = mx; solY = my; }
  else if (K.decision === 'GNSS_ONLY') { solX = gx; solY = gy; }
  else if (K.decision === 'FUSED_DEGRADED') { solX = 0.9 * mx + 0.1 * gx; solY = 0.9 * my + 0.1 * gy; }
  else {                                                          // FUSED: inverse-variance
    const sg = 3, sm = sigmaMag, wG = 1 / (sg * sg), wM = 1 / (sm * sm);
    solX = (wG * gx + wM * mx) / (wG + wM); solY = (wG * gy + wM * my) / (wG + wM);
  }
  state.err = { gnss: errG, mag: errM, ins: errI, sol: Math.hypot(solX - state.truth.x, solY - state.truth.y) };
  state.sol = { x: solX, y: solY };

  /* ---- history ---- */
  state.history.push({
    t: state.t, errG, errM, errI, errSol: state.err.sol, z: K.z, g: K.g,
    pl: state.pl, obs: state.obs, decision: K.decision, state: K.state,
    truthX: state.truth.x, truthY: state.truth.y,
    gnssX: state.gnss.x, gnssY: state.gnss.y, gnssValid: state.gnss.valid,
    magX: mx, magY: my, insX: state.ins.x, insY: state.ins.y,
    solX: state.sol.x, solY: state.sol.y,
    zMag, zMap: world.sample(mx, my), attacking,
  });
  return state;
}

// tiny stateless rng wrapper keyed to state (keeps createSim deterministic)
const _rngCache = new WeakMap();
function rng(state) {
  if (!_rngCache.has(state)) _rngCache.set(state, makeRNG(state.cfg.seed + 7919));
  return _rngCache.get(state);
}

function runSim(cfg, maxT) {
  const state = createSim(cfg);
  while (!state.done && state.t < (maxT || 1e9)) stepSim(state);
  return state;
}

/* ---------------- node export / browser global ---------------- */
const AyaskantSim = { makeRNG, randn, makeWorld, makePath, defaultConfig, createSim, stepSim, runSim, ATTACKS };
if (typeof module !== 'undefined' && module.exports) module.exports = AyaskantSim;
if (typeof window !== 'undefined') window.AyaskantSim = AyaskantSim;
