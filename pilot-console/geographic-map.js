/* Geographic display only: positions are supplied by the parent experience. */
'use strict';
(() => {
  const card = document.querySelector('[data-geographic-map]');
  if (!card || !window.L) return;
  const kind = card.dataset.geographicMap;
  const mapElement = card.querySelector('.geo-map');
  const status = card.querySelector('.geo-status');
  const followButton = card.querySelector('.geo-follow');
  const initial = [44.76286014625987, -76.00257633242194];
  const map = L.map(mapElement, { scrollWheelZoom: false }).setView(initial, 11);
  const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'
  }).addTo(map);
  let failed = false;
  tiles.on('tileerror', () => {
    if (!failed) { failed = true; status.textContent = 'Map tiles unavailable. Check your connection; navigation data is unaffected.'; }
  });
  let marker = null, uncertainty = null, lastSegment = null, lastTime = 0;
  let follow = true;
  let history = [];
  const track = L.polyline([], {color:'#007f75', weight:4}).addTo(map);
  const markerColor = kind === 'flight' ? '#d07500' : '#007f75';
  map.on('dragstart zoomstart', (event) => { if (event.originalEvent) follow = false; });
  if (followButton) followButton.addEventListener('click', () => {
    follow = true;
    if (marker) map.setView(marker.getLatLng(), Math.max(map.getZoom(), 11));
  });
  function position(lat, lon, radius, reset) {
    if (!Number.isFinite(lat) || !Number.isFinite(lon) || Math.abs(lat)>90 || Math.abs(lon)>180) return;
    const point = [lat, lon];
    if (reset) { history = []; track.setLatLngs([]); }
    if (!marker) marker = L.circleMarker(point, {radius:8, color:'#fff', weight:2, fillColor:markerColor, fillOpacity:1}).addTo(map);
    else marker.setLatLng(point);
    history.push(point); if(history.length > 600) history.shift(); track.setLatLngs(history);
    if (Number.isFinite(radius) && radius >= 0) {
      if (!uncertainty) uncertainty = L.circle(point, {radius, color:'#007f75', weight:2, fillOpacity:.12}).addTo(map);
      else uncertainty.setLatLng(point).setRadius(radius);
    } else if (uncertainty) { map.removeLayer(uncertainty); uncertainty = null; }
    if (follow) map.panTo(point, {animate:false});
  }
  if (kind === 'pilot') window.addEventListener('ayaskant-navigation', e => {
    const estimate = e.detail;
    if (!estimate) { history=[];track.setLatLngs([]);if(marker){map.removeLayer(marker);marker=null;}if(uncertainty){map.removeLayer(uncertainty);uncertainty=null;}return; }
    position(estimate.latitude_deg, estimate.longitude_deg, estimate.horizontal_uncertainty_m, estimate.timestamp_s < lastTime);
    lastTime=estimate.timestamp_s;
  });
  if (kind === 'pilot') window.addEventListener('ayaskant-navigation-history', e => {
    const estimates = e.detail;
    history = [];
    track.setLatLngs([]);
    if (!estimates.length) {
      if (marker) { map.removeLayer(marker); marker = null; }
      if (uncertainty) { map.removeLayer(uncertainty); uncertainty = null; }
      lastTime = 0;
      return;
    }
    history = estimates.slice(-600, -1).map(item => [item.latitude_deg, item.longitude_deg]);
    const current = estimates[estimates.length - 1];
    position(current.latitude_deg, current.longitude_deg, current.horizontal_uncertainty_m, false);
    lastTime = current.timestamp_s;
  });
  if (kind === 'flight') window.addEventListener('ayaskant-flight', e => {
    const detail = e.detail;
    position(detail.lat, detail.lon, null, detail.segment !== lastSegment || detail.time < lastTime);
    lastSegment = detail.segment; lastTime=detail.time;
  });
  // The concept model has no geographic coordinates; context pages do not contain a live track.
  if (kind === 'context') L.circleMarker(initial, {radius:7, color:'#fff', fillColor:'#007f75', fillOpacity:1}).addTo(map).bindPopup('Perth magnetic-map reference area, Canada. Not your location.');
  setTimeout(() => map.invalidateSize(), 100);
})();
