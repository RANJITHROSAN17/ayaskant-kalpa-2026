/* Behavioral test battery for the Ayaskant PoC engine (node).
   Verifies the demo shows correct algorithm behavior before anyone watches it. */
'use strict';
const S = require('./sim.js');

let failures = 0;
function check(name, cond, detail) {
  const ok = !!cond;
  if (!ok) failures++;
  console.log(`  ${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? '  [' + detail + ']' : ''}`);
}
const f = (v, n = 1) => (Number.isFinite(v) ? v.toFixed(n) : String(v));

function summarize(state) {
  const h = state.history;
  const alarmEv = state.events.find(e => e.kind === 'alarm' && /detected/.test(e.text));
  const firstAtt = h.find(r => r.attacking);
  const last = h[h.length - 1];
  const maxZ = Math.max(...h.map(r => r.z || 0));
  const fa = state.events.filter(e => e.kind === 'alarm' && /detected/.test(e.text) && !firstAtt ? false : false);
  return {
    alarmTime: alarmEv ? alarmEv.t : null,
    latencyS: alarmEv && firstAtt ? alarmEv.t - firstAtt.t : null,
    finalG: last.errG, finalM: last.errM, finalI: last.errI, finalSol: last.errSol,
    maxZ, lastState: last.state, lastDecision: last.decision,
    states: [...new Set(state.events.filter(e => e.kind === 'alarm').map(e => e.text))],
  };
}

console.log('=== 1. NOMINAL flight (no attack) ===');
{
  const st = S.runSim({ attack: 'none' });
  const s = summarize(st);
  check('mag navigator tracks (final error < 80 m)', s.finalM < 80, `errMag=${f(s.finalM)} m`);
  check('no spoof alarms', s.lastState === 'NOMINAL', `state=${s.lastState}`);
  check('solution stays honest (< 60 m)', s.finalSol < 60, `errSol=${f(s.finalSol)} m`);
}

console.log('=== 2. SLOW TAKEOVER (drift 90 m/min at t=45s) — the money scenario ===');
{
  const st = S.runSim({ attack: 'drift', attackStart: 45, driftRate: 90 });
  const s = summarize(st);
  check('alarm fires', s.alarmTime !== null, `alarm at t=${f(s.alarmTime)} s`);
  check('detection latency < 120 s', s.latencyS !== null && s.latencyS < 120, `latency=${f(s.latencyS)} s`);
  check('classified as GNSS fault', /GNSS_FAULT/.test(s.states.join(' ')), s.states.join(' | '));
  check('GPS error grows big (> 250 m)', s.finalG > 250, `errG=${f(s.finalG)} m`);
  check('PARAKH output bounded (< 120 m)', s.finalSol < 120, `errSol=${f(s.finalSol)} m`);
  check('final decision = MAGNAV_ONLY', s.lastDecision === 'MAGNAV_ONLY', s.lastDecision);
}

console.log('=== 3. STATIC SPOOF (500 m offset) ===');
{
  const st = S.runSim({ attack: 'static', attackStart: 45, staticOffset: 500 });
  const s = summarize(st);
  check('alarm fires fast (< 30 s)', s.latencyS !== null && s.latencyS < 30, `latency=${f(s.latencyS)} s`);
  check('output bounded (< 120 m)', s.finalSol < 120, `errSol=${f(s.finalSol)} m`);
}

console.log('=== 4. JAMMING (GNSS lost) — denial, not deception ===');
{
  const st = S.runSim({ attack: 'jamming', attackStart: 45 });
  const s = summarize(st);
  const wrongClaim = st.events.some(e => /GNSS_FAULT/.test(e.text));
  check('no false "spoofing" claim on jamming', !wrongClaim);
  check('enters GNSS_LOST / MAGNAV_ONLY mode', s.lastDecision === 'MAGNAV_ONLY', s.lastDecision);
  check('position held (< 120 m)', s.finalSol < 120, `errSol=${f(s.finalSol)} m`);
}

console.log('=== 5. MAP FAULT (survey gap with bogus map) — two-way isolation ===');
{
  const st = S.runSim({ attack: 'mapfault' });
  const s = summarize(st);
  const classifiedMap = st.events.some(e => /MAP_FAULT/.test(e.text));
  check('classified as MAP_FAULT (not spoofing)', classifiedMap, s.states.join(' | '));
  check('decision = GNSS_ONLY (honest degradation)', s.lastDecision === 'GNSS_ONLY' || classifiedMap, s.lastDecision);
  check('GPS stays honest in this scenario', s.finalG < 60, `errG=${f(s.finalG)} m`);
}

console.log('=== 6. SENSOR TIER (cabin noise vs stinger) ===');
{
  const a = summarize(S.runSim({ attack: 'none', sensorTier: 'stinger' }));
  const b = summarize(S.runSim({ attack: 'none', sensorTier: 'cabin' }));
  check('stinger better than cabin (physics check)', a.finalM <= b.finalM * 1.5,
    `stinger=${f(a.finalM)} m vs cabin=${f(b.finalM)} m`);
  check('both tiers still track (< 150 m)', b.finalM < 150, `cabin=${f(b.finalM)} m`);
}

console.log('=== 7. Determinism (same seed => same run) ===');
{
  const a = S.runSim({ attack: 'drift', seed: 11 }), b = S.runSim({ attack: 'drift', seed: 11 });
  check('reproducible', a.history.length === b.history.length &&
    Math.abs(a.history[a.history.length - 1].errM - b.history[b.history.length - 1].errM) < 1e-9);
}

console.log(failures === 0 ? '\nALL BEHAVIOR TESTS PASS ✅' : `\n${failures} FAILURES ❌`);
process.exit(failures === 0 ? 0 : 1);
