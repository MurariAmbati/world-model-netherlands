/**
 * Kingdom Modeller - Utrecht Pilot
 * Netherlands Hydrological Simulation Platform
 */

const state = {
  simulation: { running: false, paused: false, time: 0, duration: 172800, speed: 1, interval: null },
  activeScenario: null,
  layers: { ribasimNodes: true, ribasimLinks: true, waterDepth: true, breachLocations: true, discharge: true, ocean: true }
};

const UTRECHT_CENTER = [52.0907, 5.1214];

const floodScenarios = [
  { id: 'lek_1', name: 'Doorbraak Lek - Nieuwegein', type: 'primary', returnPeriod: '1/1250', breachLocation: [52.0275, 5.0842], maxDepth: 4.2, area: 'Utrecht Zuid' },
  { id: 'lek_2', name: 'Doorbraak Lek - Vianen', type: 'primary', returnPeriod: '1/2000', breachLocation: [51.9889, 5.0917], maxDepth: 3.8, area: 'Vianen' },
  { id: 'nederrijn', name: 'Nederrijn - Wijk bij Duurstede', type: 'primary', returnPeriod: '1/1250', breachLocation: [51.9742, 5.3389], maxDepth: 3.5, area: 'Wijk bij Duurstede' },
  { id: 'ark', name: 'Amsterdam-Rijnkanaal overflow', type: 'regional', returnPeriod: '1/500', breachLocation: [52.1033, 5.1167], maxDepth: 2.1, area: 'Utrecht Noord' },
  { id: 'combined', name: 'Gecombineerd Scenario', type: 'combined', returnPeriod: 'Combined', breachLocation: [52.0907, 5.1214], maxDepth: 5.0, area: 'Groot Utrecht' }
];

const ribasimNetwork = {
  nodes: [
    { id: 'RN001', name: 'Pannerdensch Kanaal', type: 'bifurcation', coords: [51.8792, 6.0256], level: 9.5 },
    { id: 'RN002', name: 'IJsselkop', type: 'bifurcation', coords: [51.9631, 5.9461], level: 8.2 },
    { id: 'RN003', name: 'Waal-Lek Split', type: 'bifurcation', coords: [51.8483, 5.3583], level: 4.1 },
    { id: 'RN004', name: 'Wijk bij Duurstede', type: 'gauge', coords: [51.9742, 5.3389], level: 5.8 },
    { id: 'RN005', name: 'Nieuwegein Sluice', type: 'structure', coords: [52.0275, 5.0842], level: 2.1 },
    { id: 'RN006', name: 'Vianen Lock', type: 'structure', coords: [51.9889, 5.0917], level: 1.8 },
    { id: 'RN007', name: 'Utrecht Centrum', type: 'urban', coords: [52.0907, 5.1214], level: 1.5 },
    { id: 'RN008', name: 'Houten', type: 'urban', coords: [52.0283, 5.1667], level: 2.2 },
    { id: 'RN009', name: 'ARK Noord', type: 'canal', coords: [52.1500, 5.1083], level: 0.5 },
    { id: 'RN010', name: 'ARK Midden', type: 'canal', coords: [52.1033, 5.1167], level: 0.3 },
    { id: 'RN011', name: 'Vecht Utrecht', type: 'river', coords: [52.1064, 5.1303], level: 0.8 },
    { id: 'RN012', name: 'Hoek van Holland', type: 'coastal', coords: [51.9789, 4.1197], level: 0.0 },
    { id: 'RN013', name: 'IJmuiden', type: 'coastal', coords: [52.4617, 4.5561], level: 0.0 }
  ],
  links: [
    { id: 'RL001', name: 'Lek', from: 'RN003', to: 'RN006', type: 'river', flow: 850, width: 250, depth: 8.5 },
    { id: 'RL002', name: 'Lek Utrecht', from: 'RN006', to: 'RN005', type: 'river', flow: 820, width: 220, depth: 7.2 },
    { id: 'RL003', name: 'Nederrijn', from: 'RN002', to: 'RN004', type: 'river', flow: 480, width: 180, depth: 6.5 },
    { id: 'RL004', name: 'Nederrijn West', from: 'RN004', to: 'RN005', type: 'river', flow: 450, width: 150, depth: 5.8 },
    { id: 'RL005', name: 'Amsterdam-Rijnkanaal', from: 'RN009', to: 'RN010', type: 'canal', flow: 45, width: 100, depth: 4.5 },
    { id: 'RL006', name: 'Vecht', from: 'RN011', to: 'RN007', type: 'river', flow: 20, width: 25, depth: 2.5 },
    { id: 'RL007', name: 'Utrecht-Houten', from: 'RN007', to: 'RN008', type: 'canal', flow: 15, width: 20, depth: 2.2 }
  ]
};

const dischargeStations = [
  { name: 'Lobith', coords: [51.8431, 6.1086], value: 2150, normal: 2200 },
  { name: 'Tiel', coords: [51.8875, 5.4333], value: 1450, normal: 1500 },
  { name: 'Amerongen', coords: [51.9667, 5.4167], value: 420, normal: 450 },
  { name: 'Hagestein', coords: [51.9833, 5.1167], value: 680, normal: 750 },
  { name: 'Wijk bij Duurstede', coords: [51.9742, 5.3389], value: 380, normal: 420 }
];

const colorScale = [
  { min: 0, max: 1, color: '#a8d5ff' },
  { min: 1, max: 3, color: '#74b9ff' },
  { min: 3, max: 5, color: '#0984e3' },
  { min: 5, max: 10, color: '#0652DD' },
  { min: 10, max: 100, color: '#1B1464' }
];

function getDepthColor(d) {
  for (var i = 0; i < colorScale.length; i++) {
    if (d >= colorScale[i].min && d < colorScale[i].max) return colorScale[i].color;
  }
  return '#1B1464';
}

function log(msg, type) {
  type = type || 'info';
  var el = document.querySelector('.log-entries');
  if (!el) return;
  var colors = { info: '#3b82f6', success: '#22c55e', warning: '#f59e0b', error: '#ef4444', model: '#8b5cf6', flood: '#06b6d4' };
  var time = new Date().toTimeString().slice(0, 8);
  var div = document.createElement('div');
  div.className = 'log-entry';
  div.innerHTML = '<span style="color:' + (colors[type] || colors.info) + '">[' + time + ']</span> ' + msg;
  el.appendChild(div);
  el.scrollTop = el.scrollHeight;
}

var map = L.map('map', { center: UTRECHT_CENTER, zoom: 10, zoomControl: false });

L.control.zoom({ position: 'topleft' }).addTo(map);
L.control.scale({ position: 'bottomleft', metric: true, imperial: false }).addTo(map);

L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
  maxZoom: 19, attribution: 'OpenStreetMap | LIWO | Deltares'
}).addTo(map);

var layers = {
  ocean: L.layerGroup().addTo(map),
  waterDepth: L.layerGroup().addTo(map),
  ribasimLinks: L.layerGroup().addTo(map),
  ribasimNodes: L.layerGroup().addTo(map),
  discharge: L.layerGroup().addTo(map),
  breachLocations: L.layerGroup().addTo(map)
};

function renderOcean() {
  layers.ocean.clearLayers();
  var coords = [[53.5, 3.0], [53.5, 4.8], [52.9, 4.7], [52.5, 4.5], [52.1, 4.3], [51.9, 4.1], [51.8, 4.0], [51.5, 3.5], [51.3, 3.0], [53.5, 3.0]];
  L.polygon(coords, { color: '#1e3a5f', weight: 2, fillColor: '#0984e3', fillOpacity: 0.5 }).bindTooltip('<b>Noordzee</b>').addTo(layers.ocean);
}

function renderWaterDepths() {
  layers.waterDepth.clearLayers();
  ribasimNetwork.links.forEach(function(link) {
    var from = ribasimNetwork.nodes.find(function(n) { return n.id === link.from; });
    var to = ribasimNetwork.nodes.find(function(n) { return n.id === link.to; });
    if (from && to) {
      L.polyline([from.coords, to.coords], { color: getDepthColor(link.depth), weight: Math.max(6, link.width / 15), opacity: 0.8 })
        .bindTooltip('<b>' + link.name + '</b><br>Depth: ' + link.depth + ' m').addTo(layers.waterDepth);
    }
  });
}

function renderRibasim() {
  layers.ribasimLinks.clearLayers();
  layers.ribasimNodes.clearLayers();
  ribasimNetwork.links.forEach(function(link) {
    var from = ribasimNetwork.nodes.find(function(n) { return n.id === link.from; });
    var to = ribasimNetwork.nodes.find(function(n) { return n.id === link.to; });
    if (from && to) {
      L.polyline([from.coords, to.coords], { color: '#1e3a5f', weight: 2, opacity: 0.4, dashArray: '5,5' })
        .bindTooltip('<b>' + link.name + '</b><br>Flow: ' + link.flow + ' m3/s').addTo(layers.ribasimLinks);
    }
  });
  var nodeColors = { bifurcation: '#dc2626', gauge: '#2563eb', structure: '#7c3aed', urban: '#f59e0b', rural: '#22c55e', canal: '#0ea5e9', river: '#3b82f6', coastal: '#06b6d4' };
  ribasimNetwork.nodes.forEach(function(node) {
    L.circleMarker(node.coords, { radius: node.type === 'bifurcation' ? 10 : 7, fillColor: nodeColors[node.type] || '#6b7280', fillOpacity: 0.9, color: '#fff', weight: 2 })
      .bindTooltip('<b>' + node.name + '</b><br>Type: ' + node.type).addTo(layers.ribasimNodes);
  });
}

function renderBreachLocations() {
  layers.breachLocations.clearLayers();
  floodScenarios.forEach(function(s) {
    var color = s.type === 'primary' ? '#dc2626' : s.type === 'regional' ? '#f59e0b' : '#7c3aed';
    L.marker(s.breachLocation, {
      icon: L.divIcon({ className: 'breach-marker', html: '<div style="width:24px;height:24px;background:' + color + ';border:3px solid white;border-radius:50%;box-shadow:0 2px 8px rgba(0,0,0,0.4);cursor:pointer;"></div>', iconSize: [24, 24], iconAnchor: [12, 12] })
    }).bindTooltip('<b>' + s.name + '</b><br>Return: ' + s.returnPeriod).on('click', function() { loadScenario(s); }).addTo(layers.breachLocations);
  });
}

function renderDischarge() {
  layers.discharge.clearLayers();
  dischargeStations.forEach(function(s) {
    var ratio = s.value / s.normal;
    var color = ratio > 1.1 ? '#dc2626' : ratio < 0.9 ? '#f59e0b' : '#22c55e';
    L.circleMarker(s.coords, { radius: 10, fillColor: color, fillOpacity: 0.9, color: '#fff', weight: 2 })
      .bindTooltip('<b>' + s.name + '</b><br>Discharge: ' + s.value + ' m3/s').addTo(layers.discharge);
  });
}

function loadScenario(scenario) {
  state.activeScenario = scenario;
  map.flyTo(scenario.breachLocation, 12, { duration: 1 });
  var panel = document.querySelector('.scenario-panel');
  if (panel) { panel.innerHTML = '<h4>' + scenario.name + '</h4><p>Return: ' + scenario.returnPeriod + ' | Max: ' + scenario.maxDepth + 'm</p>'; panel.style.display = 'block'; }
  log('Loaded: ' + scenario.name, 'flood');
}

function startSimulation() {
  if (!state.activeScenario) { log('Select a scenario first', 'warning'); return; }
  if (state.simulation.running) return;
  state.simulation.running = true;
  log('Starting: ' + state.activeScenario.name, 'model');
  state.simulation.interval = setInterval(function() {
    if (!state.simulation.paused) {
      state.simulation.time += 60;
      if (state.simulation.time >= state.simulation.duration) { stopSimulation(); log('Complete', 'success'); }
      updateTime();
    }
  }, 100);
}

function pauseSimulation() { state.simulation.paused = !state.simulation.paused; log(state.simulation.paused ? 'Paused' : 'Resumed', 'info'); }
function stopSimulation() { state.simulation.running = false; state.simulation.paused = false; state.simulation.time = 0; if (state.simulation.interval) clearInterval(state.simulation.interval); updateTime(); }
function updateTime() { var h = Math.floor(state.simulation.time / 3600); var m = Math.floor((state.simulation.time % 3600) / 60); var el = document.querySelector('.sim-time'); if (el) el.textContent = String(h).padStart(2, '0') + ':' + String(m).padStart(2, '0') + ':00'; }

function toggleLayer(name, visible) { state.layers[name] = visible; if (layers[name]) { if (visible) map.addLayer(layers[name]); else map.removeLayer(layers[name]); } }

function initLayerPanel() {
  var list = document.querySelector('.layer-list');
  if (!list) return;
  list.innerHTML = '<div class="layer-group"><div class="layer-group-header">Water</div>' +
    '<div class="layer-item"><input type="checkbox" checked onchange="toggleLayer(\'ocean\',this.checked)"><label>North Sea</label></div>' +
    '<div class="layer-item"><input type="checkbox" checked onchange="toggleLayer(\'waterDepth\',this.checked)"><label>River Depths</label></div>' +
    '<div class="layer-item"><input type="checkbox" checked onchange="toggleLayer(\'breachLocations\',this.checked)"><label>Breaches</label></div></div>' +
    '<div class="layer-group"><div class="layer-group-header">Ribasim</div>' +
    '<div class="layer-item"><input type="checkbox" checked onchange="toggleLayer(\'ribasimNodes\',this.checked)"><label>Nodes</label></div>' +
    '<div class="layer-item"><input type="checkbox" checked onchange="toggleLayer(\'ribasimLinks\',this.checked)"><label>Links</label></div></div>' +
    '<div class="layer-group"><div class="layer-group-header">PCR-GLOBWB</div>' +
    '<div class="layer-item"><input type="checkbox" checked onchange="toggleLayer(\'discharge\',this.checked)"><label>Discharge</label></div></div>';
}

function initLegend() {
  var container = document.querySelector('#map-canvas');
  if (!container) return;
  var legend = document.createElement('div');
  legend.style.cssText = 'position:absolute;bottom:70px;right:10px;background:white;padding:12px;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.15);z-index:1000;font-size:12px;';
  legend.innerHTML = '<div style="font-weight:600;margin-bottom:8px;">Water Depth</div>' +
    '<div style="display:flex;align-items:center;gap:8px;margin:4px 0;"><span style="width:20px;height:12px;background:#a8d5ff;"></span>0-1m</div>' +
    '<div style="display:flex;align-items:center;gap:8px;margin:4px 0;"><span style="width:20px;height:12px;background:#74b9ff;"></span>1-3m</div>' +
    '<div style="display:flex;align-items:center;gap:8px;margin:4px 0;"><span style="width:20px;height:12px;background:#0984e3;"></span>3-5m</div>' +
    '<div style="display:flex;align-items:center;gap:8px;margin:4px 0;"><span style="width:20px;height:12px;background:#0652DD;"></span>5-10m</div>' +
    '<div style="display:flex;align-items:center;gap:8px;margin:4px 0;"><span style="width:20px;height:12px;background:#1B1464;"></span>>10m</div>';
  container.appendChild(legend);
}

function initEvents() {
  var play = document.getElementById('sim-play');
  var pause = document.getElementById('sim-pause');
  var stop = document.getElementById('sim-stop');
  if (play) play.addEventListener('click', startSimulation);
  if (pause) pause.addEventListener('click', pauseSimulation);
  if (stop) stop.addEventListener('click', stopSimulation);
  map.on('mousemove', function(e) { var el = document.getElementById('coords'); if (el) el.textContent = e.latlng.lat.toFixed(4) + ' N, ' + e.latlng.lng.toFixed(4) + ' E'; });
  
  // 3D Buttons
  var btn1953 = document.getElementById('btn-1953-flood');
  var btnWhatIf = document.getElementById('btn-whatif-engine');
  var btnCoastal = document.getElementById('btn-coastal-demo');
  
  if (btn1953) btn1953.addEventListener('click', function() { launch3DViewer('1953'); });
  if (btnWhatIf) btnWhatIf.addEventListener('click', function() { launch3DViewer('whatif'); });
  if (btnCoastal) btnCoastal.addEventListener('click', function() { launch3DViewer('coastal'); });
}

// ============================================================================
// 3D Viewer - Three.js Implementation
// ============================================================================

var viewer3D = {
  scene: null,
  camera: null,
  renderer: null,
  controls: null,
  animationId: null,
  water: null,
  terrain: null,
  active: false
};

function launch3DViewer(mode) {
  log('Launching 3D viewer: ' + mode, 'info');
  
  var container = document.getElementById('viewer-3d');
  if (!container) {
    log('3D container not found', 'error');
    return;
  }
  
  container.style.display = 'block';
  container.innerHTML = '';
  viewer3D.active = true;
  
  // Create close button
  var closeBtn = document.createElement('button');
  closeBtn.innerHTML = '&times; Close 3D View';
  closeBtn.style.cssText = 'position:absolute;top:20px;right:20px;z-index:100001;background:#dc2626;color:white;border:none;padding:12px 24px;font-size:16px;font-weight:bold;border-radius:8px;cursor:pointer;';
  closeBtn.onclick = close3DViewer;
  container.appendChild(closeBtn);
  
  // Create info panel
  var infoPanel = document.createElement('div');
  infoPanel.style.cssText = 'position:absolute;top:20px;left:20px;z-index:100001;background:rgba(0,0,0,0.8);color:white;padding:20px;border-radius:10px;max-width:350px;';
  
  if (mode === '1953') {
    infoPanel.innerHTML = '<h2 style="margin:0 0 10px 0;color:#fbbf24;">1953 Watersnoodramp</h2>' +
      '<p style="margin:0 0 10px 0;">The North Sea flood of 1953 was the deadliest natural disaster in modern Dutch history.</p>' +
      '<ul style="margin:0;padding-left:20px;"><li>Date: 31 January - 1 February 1953</li><li>Deaths: 1,836 in Netherlands</li><li>Flooded area: 1,650 km²</li><li>165,000 people evacuated</li></ul>' +
      '<p style="margin:10px 0 0 0;font-size:12px;opacity:0.8;">Use mouse to orbit, scroll to zoom</p>';
  } else if (mode === 'whatif') {
    infoPanel.innerHTML = '<h2 style="margin:0 0 10px 0;color:#34d399;">What-If Engine</h2>' +
      '<p style="margin:0 0 10px 0;">Explore climate scenarios and infrastructure impacts.</p>' +
      '<div style="margin-top:15px;"><button onclick="runWhatIfScenario(\'sealevel\')" style="background:#0ea5e9;color:white;border:none;padding:8px 16px;margin:4px;border-radius:4px;cursor:pointer;">+1m Sea Level</button>' +
      '<button onclick="runWhatIfScenario(\'storm\')" style="background:#f59e0b;color:white;border:none;padding:8px 16px;margin:4px;border-radius:4px;cursor:pointer;">Extreme Storm</button>' +
      '<button onclick="runWhatIfScenario(\'dyke\')" style="background:#dc2626;color:white;border:none;padding:8px 16px;margin:4px;border-radius:4px;cursor:pointer;">Dyke Breach</button></div>';
  } else {
    infoPanel.innerHTML = '<h2 style="margin:0 0 10px 0;color:#7c3aed;">Coastal Storm Surge</h2>' +
      '<p style="margin:0 0 10px 0;">Simulating storm surge impact on Dutch coastline.</p>' +
      '<p style="margin:0;font-size:12px;opacity:0.8;">Use mouse to orbit, scroll to zoom</p>';
  }
  container.appendChild(infoPanel);
  
  // Initialize Three.js
  try {
    init3DScene(container, mode);
    animate3D();
    log('3D viewer initialized successfully', 'success');
  } catch (err) {
    log('3D error: ' + err.message, 'error');
    console.error(err);
    container.innerHTML += '<div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);color:white;font-size:24px;text-align:center;"><p>3D Engine Error</p><p style="font-size:14px;">' + err.message + '</p></div>';
  }
}

function init3DScene(container, mode) {
  // Scene
  viewer3D.scene = new THREE.Scene();
  viewer3D.scene.background = new THREE.Color(mode === '1953' ? 0x1a1a2e : 0x0a1628);
  viewer3D.scene.fog = new THREE.FogExp2(0x0a1628, 0.002);
  
  // Camera
  viewer3D.camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 1, 20000);
  viewer3D.camera.position.set(0, 300, 600);
  
  // Renderer
  viewer3D.renderer = new THREE.WebGLRenderer({ antialias: true });
  viewer3D.renderer.setSize(window.innerWidth, window.innerHeight);
  viewer3D.renderer.setPixelRatio(window.devicePixelRatio);
  container.appendChild(viewer3D.renderer.domElement);
  
  // Controls (manual implementation since OrbitControls may not load)
  var isDragging = false;
  var prevMouseX = 0, prevMouseY = 0;
  var rotationX = 0, rotationY = 0;
  var zoom = 600;
  
  container.addEventListener('mousedown', function(e) {
    isDragging = true;
    prevMouseX = e.clientX;
    prevMouseY = e.clientY;
  });
  
  container.addEventListener('mousemove', function(e) {
    if (!isDragging) return;
    var deltaX = e.clientX - prevMouseX;
    var deltaY = e.clientY - prevMouseY;
    rotationY += deltaX * 0.005;
    rotationX += deltaY * 0.005;
    rotationX = Math.max(-Math.PI/3, Math.min(Math.PI/3, rotationX));
    viewer3D.camera.position.x = zoom * Math.sin(rotationY) * Math.cos(rotationX);
    viewer3D.camera.position.y = 300 + zoom * Math.sin(rotationX);
    viewer3D.camera.position.z = zoom * Math.cos(rotationY) * Math.cos(rotationX);
    viewer3D.camera.lookAt(0, 0, 0);
    prevMouseX = e.clientX;
    prevMouseY = e.clientY;
  });
  
  container.addEventListener('mouseup', function() { isDragging = false; });
  container.addEventListener('mouseleave', function() { isDragging = false; });
  
  container.addEventListener('wheel', function(e) {
    e.preventDefault();
    zoom += e.deltaY * 0.5;
    zoom = Math.max(200, Math.min(2000, zoom));
    viewer3D.camera.position.x = zoom * Math.sin(rotationY) * Math.cos(rotationX);
    viewer3D.camera.position.y = 300 + zoom * Math.sin(rotationX);
    viewer3D.camera.position.z = zoom * Math.cos(rotationY) * Math.cos(rotationX);
    viewer3D.camera.lookAt(0, 0, 0);
  }, { passive: false });
  
  // Lighting
  var ambientLight = new THREE.AmbientLight(0x404060, 0.5);
  viewer3D.scene.add(ambientLight);
  
  var directionalLight = new THREE.DirectionalLight(0xffffff, 1);
  directionalLight.position.set(100, 200, 100);
  viewer3D.scene.add(directionalLight);
  
  var moonLight = new THREE.DirectionalLight(0x6699cc, 0.3);
  moonLight.position.set(-50, 100, -50);
  viewer3D.scene.add(moonLight);
  
  // Create terrain (Netherlands topography - simplified)
  var terrainGeometry = new THREE.PlaneGeometry(2000, 2000, 100, 100);
  var vertices = terrainGeometry.attributes.position.array;
  
  for (var i = 0; i < vertices.length; i += 3) {
    var x = vertices[i];
    var y = vertices[i + 1];
    var dist = Math.sqrt(x * x + y * y);
    // Netherlands is mostly flat and below sea level
    vertices[i + 2] = -5 + Math.sin(x * 0.01) * 3 + Math.cos(y * 0.01) * 3 + (dist > 600 ? (dist - 600) * 0.02 : 0);
  }
  terrainGeometry.computeVertexNormals();
  
  var terrainMaterial = new THREE.MeshStandardMaterial({
    color: 0x2d5016,
    roughness: 0.9,
    metalness: 0.1,
    flatShading: true
  });
  
  viewer3D.terrain = new THREE.Mesh(terrainGeometry, terrainMaterial);
  viewer3D.terrain.rotation.x = -Math.PI / 2;
  viewer3D.terrain.position.y = -10;
  viewer3D.scene.add(viewer3D.terrain);
  
  // Create water/flood
  var waterGeometry = new THREE.PlaneGeometry(2000, 2000, 50, 50);
  var waterMaterial = new THREE.MeshStandardMaterial({
    color: mode === '1953' ? 0x1a3a5c : 0x0077be,
    transparent: true,
    opacity: 0.85,
    roughness: 0.2,
    metalness: 0.3
  });
  
  viewer3D.water = new THREE.Mesh(waterGeometry, waterMaterial);
  viewer3D.water.rotation.x = -Math.PI / 2;
  viewer3D.water.position.y = mode === '1953' ? 15 : 5;
  viewer3D.scene.add(viewer3D.water);
  
  // Add dykes
  createDykes(mode);
  
  // Add buildings/houses
  createBuildings(mode);
  
  // Add grid helper
  var grid = new THREE.GridHelper(2000, 40, 0x444444, 0x222222);
  grid.position.y = -10;
  viewer3D.scene.add(grid);
  
  // Handle window resize
  window.addEventListener('resize', function() {
    if (viewer3D.active && viewer3D.camera && viewer3D.renderer) {
      viewer3D.camera.aspect = window.innerWidth / window.innerHeight;
      viewer3D.camera.updateProjectionMatrix();
      viewer3D.renderer.setSize(window.innerWidth, window.innerHeight);
    }
  });
}

function createDykes(mode) {
  var dykeGeometry = new THREE.BoxGeometry(800, 30, 20);
  var dykeMaterial = new THREE.MeshStandardMaterial({ color: 0x8b7355, roughness: 0.8 });
  
  // Main coastal dyke
  var dyke1 = new THREE.Mesh(dykeGeometry, dykeMaterial);
  dyke1.position.set(-300, 5, -400);
  viewer3D.scene.add(dyke1);
  
  var dyke2 = new THREE.Mesh(dykeGeometry, dykeMaterial);
  dyke2.position.set(300, 5, -400);
  viewer3D.scene.add(dyke2);
  
  // If 1953 scenario, show breach
  if (mode === '1953') {
    var breachGeometry = new THREE.BoxGeometry(100, 40, 25);
    var breachMaterial = new THREE.MeshStandardMaterial({ color: 0x1a3a5c, transparent: true, opacity: 0.9 });
    var breach = new THREE.Mesh(breachGeometry, breachMaterial);
    breach.position.set(0, 10, -400);
    viewer3D.scene.add(breach);
    
    // Breach marker
    var markerGeometry = new THREE.ConeGeometry(15, 40, 8);
    var markerMaterial = new THREE.MeshStandardMaterial({ color: 0xff0000, emissive: 0x330000 });
    var marker = new THREE.Mesh(markerGeometry, markerMaterial);
    marker.position.set(0, 50, -400);
    viewer3D.scene.add(marker);
  }
}

function createBuildings(mode) {
  var buildingCount = mode === '1953' ? 80 : 40;
  
  for (var i = 0; i < buildingCount; i++) {
    var width = 15 + Math.random() * 20;
    var height = 20 + Math.random() * 40;
    var depth = 15 + Math.random() * 20;
    
    var geometry = new THREE.BoxGeometry(width, height, depth);
    var isFlooded = mode === '1953' && Math.random() > 0.3;
    var material = new THREE.MeshStandardMaterial({
      color: isFlooded ? 0x4a5568 : 0xd97706,
      roughness: 0.7
    });
    
    var building = new THREE.Mesh(geometry, material);
    var x = (Math.random() - 0.5) * 1200;
    var z = (Math.random() - 0.5) * 800 + 200;
    building.position.set(x, height / 2 - 10, z);
    viewer3D.scene.add(building);
    
    // Add roof
    var roofGeometry = new THREE.ConeGeometry(Math.max(width, depth) * 0.7, 15, 4);
    var roofMaterial = new THREE.MeshStandardMaterial({ color: 0x8b4513 });
    var roof = new THREE.Mesh(roofGeometry, roofMaterial);
    roof.rotation.y = Math.PI / 4;
    roof.position.set(x, height - 2, z);
    viewer3D.scene.add(roof);
  }
}

function animate3D() {
  if (!viewer3D.active) return;
  
  viewer3D.animationId = requestAnimationFrame(animate3D);
  
  // Animate water
  if (viewer3D.water) {
    var time = Date.now() * 0.001;
    var vertices = viewer3D.water.geometry.attributes.position.array;
    for (var i = 0; i < vertices.length; i += 3) {
      var x = vertices[i];
      var y = vertices[i + 1];
      vertices[i + 2] = Math.sin(x * 0.02 + time) * 2 + Math.cos(y * 0.02 + time * 0.8) * 2;
    }
    viewer3D.water.geometry.attributes.position.needsUpdate = true;
  }
  
  viewer3D.renderer.render(viewer3D.scene, viewer3D.camera);
}

function close3DViewer() {
  viewer3D.active = false;
  
  if (viewer3D.animationId) {
    cancelAnimationFrame(viewer3D.animationId);
  }
  
  var container = document.getElementById('viewer-3d');
  if (container) {
    container.style.display = 'none';
    container.innerHTML = '';
  }
  
  // Cleanup Three.js
  if (viewer3D.renderer) {
    viewer3D.renderer.dispose();
  }
  if (viewer3D.scene) {
    viewer3D.scene.clear();
  }
  
  viewer3D.scene = null;
  viewer3D.camera = null;
  viewer3D.renderer = null;
  viewer3D.water = null;
  viewer3D.terrain = null;
  
  log('3D viewer closed', 'info');
}

function runWhatIfScenario(type) {
  log('Running What-If scenario: ' + type, 'model');
  
  if (!viewer3D.water) return;
  
  if (type === 'sealevel') {
    // Animate sea level rise
    var targetY = viewer3D.water.position.y + 20;
    var currentY = viewer3D.water.position.y;
    var animate = function() {
      if (currentY < targetY) {
        currentY += 0.5;
        viewer3D.water.position.y = currentY;
        requestAnimationFrame(animate);
      }
    };
    animate();
  } else if (type === 'storm') {
    // Make water more turbulent
    viewer3D.water.material.color.setHex(0x2a4a6a);
    log('Storm surge activated', 'flood');
  } else if (type === 'dyke') {
    // Simulate dyke breach
    viewer3D.water.position.y = 25;
    viewer3D.water.material.opacity = 0.9;
    log('Dyke breach simulated - flooding inland', 'flood');
  }
}

document.addEventListener('DOMContentLoaded', function() {
  log('Kingdom Modeller - Utrecht Pilot', 'info');
  try {
    renderOcean();
    renderWaterDepths();
    renderRibasim();
    renderBreachLocations();
    renderDischarge();
    initLayerPanel();
    initLegend();
    initEvents();
    log('Map layers loaded', 'success');
    log('Click breach markers to load scenarios', 'info');
    map.setView(UTRECHT_CENTER, 10);
  } catch (err) {
    log('Error: ' + err.message, 'error');
    console.error(err);
  }
});
