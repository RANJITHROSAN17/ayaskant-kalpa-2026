/* Exploratory synthetic data, never operational validation. */
'use strict';
(async () => {
  const chart = document.getElementById('research-chart');
  const select = document.getElementById('research-case');
  const seeds = document.getElementById('research-seed');
  const detail = document.getElementById('research-detail');
  if (!chart || !select || !seeds || !detail) return;
  try {
    const response = await fetch('assets/robustness-comparison.json');
    if (!response.ok) throw new Error('Benchmark data unavailable.');
    const data = await response.json();
    const cases = [...new Set(data.after.map(r => r.case))];
    const labels = {baseline:'Baseline · GNSS withheld', high_noise:'High magnetic noise', magnetic_bias:'Magnetic bias +100 nT', flat_map:'Flat magnetic map', limited_coverage:'Map coverage gap', initial_fix_error:'Initial fix error', static_spoof:'Static GNSS offset', nominal_gnss:'Nominal · perfect synthetic GNSS'};
    for (const id of cases) select.add(new Option(labels[id] || id, id));
    for (const seed of [...new Set(data.after.map(r => r.seed))]) seeds.add(new Option(`Seed ${seed}`, seed));
    select.value = 'magnetic_bias';
    function draw() {
      const match = r => r.case === select.value && String(r.seed) === seeds.value;
      const before = data.before.find(match), after = data.after.find(match);
      if (!before || !after) { chart.textContent = 'No result for this case.'; detail.textContent = ''; return; }
      const rows = [ ['Before guard',before.navigator_errors_m.p95,'before'], ['Current guard',after.navigator_errors_m.p95,'after'], ['INS baseline',after.ins_errors_m.p95,'ins'] ];
      const scale = Math.max(1,...rows.map(row => row[1]));
      chart.replaceChildren();
      for (const [label, value, type] of rows) {
        const row=document.createElement('div'); row.className=`research-row ${type}`;
        const title=document.createElement('span'); title.textContent=label;
        const track=document.createElement('div'); track.className='research-track'; track.setAttribute('aria-hidden','true');
        const bar=document.createElement('i'); bar.className='research-bar'; bar.style.width=`${100*value/scale}%`; track.append(bar);
        const number=document.createElement('span'); number.className='research-value'; number.textContent=`${value.toFixed(1)} m`;
        row.append(title,track,number);chart.append(row);
      }
      const pct = Math.round(after.degraded_fraction_after_60s * 100);
      const cover = Math.round(after.heuristic_uncertainty_coverage_fraction_after_60s * 100);
      let text = `Current: ${pct}% of post-60-second samples marked degraded. Heuristic uncertainty covered ${cover}% of errors in this simulation. Maximum error: ${after.navigator_errors_m.max.toFixed(1)} m.`;
      if (after.case === 'magnetic_bias') text += after.magnetic_disagreement_latency_s === null ? ' Guard did not latch.' : ` Guard latched ${after.magnetic_disagreement_latency_s.toFixed(1)} s after bias injection.`;
      detail.textContent=text;
    }
    select.addEventListener('change', draw); seeds.addEventListener('change', draw); draw();
  } catch (error) { chart.textContent = 'Benchmark data unavailable. The navigation replay is unaffected.'; }
})();
