/**
 * Kingdom Modeller - Interactive Demo Mode
 * Arrow-based navigation with speaker notes and live actions
 */

const DemoMode = {
  active: false,
  currentStep: 0,
  overlay: null,
  highlighter: null,
  
  // Demo steps with actions, outputs, and visualizations
  steps: [
    {
      title: "Initializing Kingdom Modeller",
      notes: "Starting the Netherlands Climate World Model platform. The system connects to hydrological model backends and loads the Utrecht pilot region.",
      target: null,
      position: "center",
      action: "init",
      visualization: {
        type: "progress",
        title: "System Initialization",
        items: [
          { label: "PCR-GLOBWB 2.0", status: "connected", color: "#22c55e" },
          { label: "Ribasim 0.6.0", status: "connected", color: "#22c55e" },
          { label: "LISFLOOD-FP 8.1", status: "connected", color: "#22c55e" },
          { label: "Utrecht Pilot", status: "loaded", color: "#3b82f6" }
        ]
      },
      output: [
        { type: "info", text: "[10:24:01] Kingdom Modeller v0.1.0 starting..." },
        { type: "success", text: "[10:24:04] ✓ All model backends connected" },
        { type: "info", text: "[10:24:05] Loaded 15 nodes, 7 links, 5 scenarios" },
        { type: "success", text: "[10:24:07] ✓ Kingdom Modeller ready" }
      ]
    },
    {
      title: "Loading KNMI Climate Data",
      notes: "Fetching real-time meteorological data from KNMI (Royal Netherlands Meteorological Institute). This includes precipitation, temperature, and sea level observations.",
      target: "#panel-nlwm",
      position: "right",
      action: "load_knmi",
      visualization: {
        type: "bars",
        title: "KNMI'23 Climate Scenarios (2050)",
        data: [
          { label: "GL", temp: "+1.0°C", sea: "+20cm", color: "#22c55e" },
          { label: "GH", temp: "+2.0°C", sea: "+30cm", color: "#f59e0b", active: true },
          { label: "WL", temp: "+2.0°C", sea: "+40cm", color: "#3b82f6" },
          { label: "WH", temp: "+2.3°C", sea: "+50cm", color: "#ef4444" }
        ]
      },
      output: [
        { type: "info", text: "[10:24:12] Fetching KNMI'23 scenarios..." },
        { type: "success", text: "[10:24:14] ✓ Downloaded 4 climate scenarios" },
        { type: "info", text: "[10:24:15] GH: +2.0°C, -5% summer rain, +30cm sea" },
        { type: "success", text: "[10:24:16] ✓ Climate data cached" }
      ]
    },
    {
      title: "Validating Model Schematisation",
      notes: "Running automated validation checks on the hydrological model. This ensures all network connections are valid, cross-sections are defined, and boundary conditions are set.",
      target: "#btn-validate",
      position: "bottom",
      action: "validate",
      visualization: {
        type: "checklist",
        title: "Validation Results",
        items: [
          { label: "Network topology", status: "pass", detail: "15 nodes, 7 links" },
          { label: "Cross-sections", status: "warn", detail: "Channel #8 missing" },
          { label: "Upstream boundary", status: "pass", detail: "Lobith Q=2150 m³/s" },
          { label: "Downstream boundary", status: "pass", detail: "North Sea h=0.0m" },
          { label: "AHN4 DEM", status: "pass", detail: "100% coverage" },
          { label: "LGN2021 land use", status: "pass", detail: "100% coverage" }
        ]
      },
      output: [
        { type: "info", text: "[10:24:20] Starting validation..." },
        { type: "warning", text: "[10:24:22] ⚠ Channel #8: Missing cross-section" },
        { type: "warning", text: "[10:24:24] Result: 0 errors, 1 warning" }
      ]
    },
    {
      title: "Running PCR-GLOBWB Simulation",
      notes: "Executing a 30-year hydrological simulation using PCR-GLOBWB 2.0. This global model calculates river discharge, groundwater recharge, and water demand across the Rhine-Meuse delta.",
      target: ".simulation-controls",
      position: "bottom",
      action: "run_pcrglobwb",
      visualization: {
        type: "chart",
        title: "Lobith Discharge (1991-2020)",
        data: [
          { year: 1991, value: 2340 },
          { year: 1995, value: 2890 },
          { year: 2000, value: 2180 },
          { year: 2005, value: 2520 },
          { year: 2010, value: 2450 },
          { year: 2015, value: 2280 },
          { year: 2020, value: 2150 }
        ],
        unit: "m³/s",
        color: "#3b82f6"
      },
      output: [
        { type: "info", text: "[10:24:30] Domain: Rhine-Meuse delta" },
        { type: "model", text: "[10:24:32] Running 30-year simulation..." },
        { type: "success", text: "[10:24:58] ✓ PCR-GLOBWB complete" }
      ]
    },
    {
      title: "Selecting Flood Zone: Leidsche Rijn",
      notes: "Selecting the Leidsche Rijn district in western Utrecht as the flood simulation area. This low-lying polder area (-1.5m to +2m NAP) is vulnerable to Lek river flooding.",
      target: "#map-canvas",
      position: "left",
      action: "select_zone",
      mapAction: { type: "zoomTo", lat: 52.0833, lng: 5.0500, zoom: 14 },
      visualization: {
        type: "district_map",
        title: "Selected District: Leidsche Rijn",
        district: {
          name: "Leidsche Rijn",
          area: "24.5 km²",
          population: "95,000",
          elevation: "-1.5m to +2m NAP",
          landUse: [
            { type: "Residential", pct: 45, color: "#f59e0b" },
            { type: "Industrial", pct: 20, color: "#6b7280" },
            { type: "Green/Water", pct: 25, color: "#22c55e" },
            { type: "Infrastructure", pct: 10, color: "#3b82f6" }
          ]
        }
      },
      output: [
        { type: "info", text: "[10:25:02] Selected zone: Leidsche Rijn" },
        { type: "info", text: "[10:25:03] Population: 95,000 residents" },
        { type: "info", text: "[10:25:04] Critical facilities: 3 hospitals, 12 schools" },
        { type: "success", text: "[10:25:05] ✓ Zone boundaries loaded" }
      ]
    },
    {
      title: "Configuring Breach: Lek Dyke Ring 44",
      notes: "Setting up a dyke breach scenario at the Lek near Nieuwegein. Dyke Ring 44 protects Leidsche Rijn with a 1/1250 year flood protection standard.",
      target: "#map-canvas",
      position: "left",
      action: "load_scenario",
      mapAction: { type: "zoomTo", lat: 52.0275, lng: 5.0842, zoom: 15 },
      visualization: {
        type: "schematic",
        title: "Breach Parameters",
        breach: {
          "Dyke Ring": "44 - Kromme Rijn",
          "Breach Point": "Lek km 48.2",
          "Coordinates": "52.0275°N, 5.0842°E",
          "Breach Width": "150 m",
          "Formation Time": "6 hours",
          "Design Standard": "1/1,250 yr"
        }
      },
      output: [
        { type: "info", text: "[10:25:08] Loading: Doorbraak Lek km 48.2" },
        { type: "info", text: "[10:25:10] Breach formation: 150m over 6 hours" },
        { type: "success", text: "[10:25:12] ✓ Breach scenario configured" }
      ]
    },
    {
      title: "Running Flood Simulation: Leidsche Rijn",
      notes: "Executing LISFLOOD-FP to model flood inundation in Leidsche Rijn district. The simulation tracks water depth, flow velocity, and flood extent over 48 hours.",
      target: "#map-canvas",
      position: "left",
      action: "run_lisflood",
      mapAction: { type: "zoomTo", lat: 52.0600, lng: 5.0300, zoom: 13 },
      visualization: {
        type: "flood_district",
        title: "Leidsche Rijn Flood Progression",
        district: "Leidsche Rijn",
        timeline: [
          { hour: 0, depth: 0, flooded: 0, status: "Breach initiated" },
          { hour: 6, depth: 1.2, flooded: 15, status: "Vikingrijn flooded" },
          { hour: 12, depth: 2.4, flooded: 38, status: "Terwijde reached" },
          { hour: 18, depth: 3.1, flooded: 62, status: "Leidsche Rijn Centrum" },
          { hour: 24, depth: 3.5, flooded: 78, status: "Maximum extent" },
          { hour: 48, depth: 3.6, flooded: 82, status: "Stabilized" }
        ],
        summary: {
          peakDepth: "3.6 m",
          floodedArea: "20.1 km²",
          affectedPop: "78,000",
          buildings: "8,450",
          damage: "€1.8B"
        }
      },
      output: [
        { type: "model", text: "[10:25:15] LISFLOOD-FP 8.1 | Grid: 25m | 48h" },
        { type: "info", text: "[10:25:28] T+12h: Terwijde neighborhood flooded" },
        { type: "warning", text: "[10:25:35] ⚠ T+18h: Water reaching Leidsche Rijn Centrum" },
        { type: "success", text: "[10:25:42] ✓ Simulation complete" }
      ]
    },
    {
      title: "Menu Bar Navigation",
      notes: "The menu bar provides access to all application functions including File operations (New, Open, Save), Edit commands, View options, Layer management, Model operations, Simulation controls, Plugins, and Help documentation.",
      target: "#menubar",
      position: "bottom",
      action: null,
      visualization: {
        type: "menu_tree",
        title: "Menu Structure",
        items: [
          { name: "File", sub: "New, Open, Save, Export" },
          { name: "Edit", sub: "Undo, Copy, Paste, Select All" },
          { name: "View", sub: "Zoom, Pan, Layers, 3D" },
          { name: "Model", sub: "Run, Validate, Settings" },
          { name: "Help", sub: "Docs, About, Check Updates" }
        ]
      }
    },
    {
      title: "Main Toolbar",
      notes: "Quick access toolbar with project operations (New, Open, Save), navigation tools (Pan, Select, Identify), measurement tools, and drawing tools for creating schematisation elements.",
      target: "#toolbar .toolbar-group:first-child",
      position: "bottom",
      action: null,
      visualization: {
        type: "icon_grid",
        title: "Toolbar Actions",
        groups: [
          { name: "File", icons: ["[New]", "[Open]", "[Save]"] },
          { name: "Navigate", icons: ["[Pan]", "[Zoom]", "[Info]"] },
          { name: "Measure", icons: ["[Dist]", "[Area]"] },
          { name: "Draw", icons: ["[Line]", "[Poly]", "[Node]"] }
        ]
      }
    },
    {
      title: "Layers Panel",
      notes: "Manage all data layers in your project. Toggle visibility with checkboxes, organize into groups (Model Layers, Results, Base Layers), and adjust rendering order by dragging.",
      target: "#panel-layers",
      position: "right",
      action: null,
      visualization: {
        type: "layer_tree",
        title: "Layer Groups",
        layers: [
          { name: "Model Layers", checked: true, children: ["Channels", "Nodes", "Structures"] },
          { name: "Results", checked: true, children: ["Water Depth", "Velocity", "Arrival Time"] },
          { name: "Base Layers", checked: true, children: ["AHN4 DEM", "OpenStreetMap", "Satellite"] }
        ]
      }
    },
    {
      title: "World Model Panel",
      notes: "Configure the integrated climate model. Select KNMI'23 scenarios (GL, GH, WL, WH), set simulation periods, and toggle 10 system modules: Climate, Water, Land, Energy, Transport, Buildings, Agriculture, Industry, Health, and Governance.",
      target: "#panel-nlwm",
      position: "right",
      action: null,
      visualization: {
        type: "module_grid",
        title: "System Modules",
        modules: [
          { name: "Climate", icon: "C", active: true },
          { name: "Water", icon: "W", active: true },
          { name: "Land", icon: "L", active: true },
          { name: "Energy", icon: "E", active: false },
          { name: "Transport", icon: "T", active: false },
          { name: "Buildings", icon: "B", active: true },
          { name: "Agriculture", icon: "A", active: false },
          { name: "Industry", icon: "I", active: false },
          { name: "Health", icon: "H", active: true },
          { name: "Governance", icon: "G", active: false }
        ]
      }
    },
    {
      title: "Interactive Map",
      notes: "Central map view showing the Utrecht pilot region. Blue lines indicate water courses with depth-based coloring. Red markers show breach locations. Click markers to load flood scenarios.",
      target: "#map-canvas",
      position: "left",
      action: null,
      visualization: {
        type: "map_legend",
        title: "Map Legend",
        items: [
          { color: "#2196F3", label: "Depth < 1m" },
          { color: "#1565C0", label: "Depth 1-2m" },
          { color: "#0D47A1", label: "Depth > 2m" },
          { color: "#F44336", label: "Breach Location", shape: "marker" },
          { color: "#4CAF50", label: "Pumping Station", shape: "marker" }
        ]
      }
    },
    {
      title: "Timeline Controls",
      notes: "Scrub through simulation timesteps using the timeline slider. Use playback controls to animate flood progression. Time markers show 6-hour intervals over a 24-48 hour simulation period.",
      target: "#timeline",
      position: "top",
      action: null,
      visualization: {
        type: "timeline",
        title: "Simulation Timeline",
        markers: [
          { time: "00:00", event: "Breach" },
          { time: "06:00", event: "Expansion" },
          { time: "12:00", event: "Peak Flow" },
          { time: "24:00", event: "Stabilize" },
          { time: "48:00", event: "End" }
        ]
      }
    },
    {
      title: "Properties Panel",
      notes: "View and edit attributes of selected features. Modify channel dimensions, cross-section shapes, connection nodes, and calculation parameters. Changes update the schematisation immediately.",
      target: "#panel-properties",
      position: "left",
      action: null,
      visualization: {
        type: "properties",
        title: "Channel Properties",
        props: [
          { label: "ID", value: "ch_lek_001" },
          { label: "Width", value: "85 m" },
          { label: "Depth", value: "4.2 m" },
          { label: "Manning n", value: "0.035" },
          { label: "Upstream", value: "node_052" },
          { label: "Downstream", value: "node_053" }
        ]
      }
    },
    {
      title: "Results & Analysis",
      notes: "After simulation, view time series charts for water levels, discharge, velocity, and volume. Export data as CSV or NetCDF for analysis in Python, R, or other tools.",
      target: ".panel-tabs [data-panel='results']",
      position: "left",
      action: null,
      visualization: {
        type: "results_chart",
        title: "Time Series Preview",
        series: [
          { name: "Water Level", unit: "m NAP", peak: "+3.2" },
          { name: "Discharge", unit: "m³/s", peak: "1,850" },
          { name: "Velocity", unit: "m/s", peak: "2.1" }
        ],
        exports: ["CSV", "NetCDF", "GeoTIFF"]
      }
    },
    {
      title: "3D Visualization",
      notes: "Launch immersive 3D views of flood scenarios. The 1953 Flood recreates the historic Watersnoodramp. What-If Engine explores climate scenarios. Storm Demo shows coastal surge impacts.",
      target: "#btn-1953-flood",
      position: "bottom",
      action: null,
      visualization: {
        type: "viz_cards",
        title: "3D Experiences",
        cards: [
          { name: "1953 Flood", desc: "Watersnoodramp", icon: "[3D]" },
          { name: "What-If", desc: "Scenario Explorer", icon: "[SIM]" },
          { name: "Storm Demo", desc: "Coastal Surge", icon: "[VIZ]" }
        ]
      }
    },
    {
      title: "Demo Complete",
      notes: "You've completed the Kingdom Modeller tour! To explore further: click a breach marker to load a scenario, press Play to run a simulation, or launch a 3D visualization. Press Escape to exit this demo.",
      target: null,
      position: "center",
      action: null,
      visualization: {
        type: "summary",
        title: "Quick Start Actions",
        actions: [
          { icon: "1.", text: "Click breach marker to load scenario" },
          { icon: "2.", text: "Press Play to run simulation" },
          { icon: "3.", text: "Use 3D button for immersive view" },
          { icon: "4.", text: "Check Results tab for analysis" }
        ]
      }
    }
  ],
  
  init: function() {
    this.createOverlay();
    this.createHighlighter();
    this.bindKeyboardEvents();
    console.log('[Demo] Initialized with ' + this.steps.length + ' steps');
  },
  
  createOverlay: function() {
    this.overlay = document.createElement('div');
    this.overlay.id = 'demo-overlay';
    this.overlay.innerHTML = `
      <div class="demo-backdrop"></div>
      <div class="demo-panel">
        <div class="demo-header">
          <span class="demo-step-indicator">Step <span id="demo-step-num">1</span> of ${this.steps.length}</span>
          <button class="demo-close-btn" title="End Demo (Esc)">&times;</button>
        </div>
        <div class="demo-content">
          <h2 class="demo-title"></h2>
          <div class="demo-notes"></div>
          <div class="demo-action-output" style="display:none;">
            <div class="demo-action-header">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4,17 10,11 4,5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>
              <span>Console Output</span>
            </div>
            <div class="demo-action-content"></div>
          </div>
        </div>
        <div class="demo-progress">
          <div class="demo-progress-bar"></div>
        </div>
        <div class="demo-navigation">
          <button class="demo-btn demo-prev" disabled>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="15,18 9,12 15,6"/></svg>
            Previous
          </button>
          <div class="demo-dots"></div>
          <button class="demo-btn demo-next">
            Next
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9,18 15,12 9,6"/></svg>
          </button>
        </div>
        <div class="demo-speaker-notes-toggle">
          <label>
            <input type="checkbox" id="demo-speaker-mode" checked>
            Speaker Notes
          </label>
          <span style="margin-left: 12px; color: var(--text-muted);">Use ← → arrows to navigate</span>
        </div>
      </div>
    `;
    document.body.appendChild(this.overlay);
    
    // Create dots
    const dotsContainer = this.overlay.querySelector('.demo-dots');
    for (let i = 0; i < this.steps.length; i++) {
      const dot = document.createElement('span');
      dot.className = 'demo-dot' + (i === 0 ? ' active' : '');
      dot.setAttribute('data-step', i);
      dot.addEventListener('click', () => this.goToStep(i));
      dotsContainer.appendChild(dot);
    }
    
    // Bind events
    this.overlay.querySelector('.demo-prev').addEventListener('click', () => this.prevStep());
    this.overlay.querySelector('.demo-next').addEventListener('click', () => this.nextStep());
    this.overlay.querySelector('.demo-close-btn').addEventListener('click', () => this.end());
  },
  
  createHighlighter: function() {
    this.highlighter = document.createElement('div');
    this.highlighter.id = 'demo-highlighter';
    document.body.appendChild(this.highlighter);
  },
  
  bindKeyboardEvents: function() {
    document.addEventListener('keydown', (e) => {
      if (!this.active) return;
      
      switch(e.key) {
        case 'ArrowRight':
        case 'Space':
        case 'Enter':
          e.preventDefault();
          this.nextStep();
          break;
        case 'ArrowLeft':
          e.preventDefault();
          this.prevStep();
          break;
        case 'Escape':
          e.preventDefault();
          this.end();
          break;
        case 'Home':
          e.preventDefault();
          this.goToStep(0);
          break;
        case 'End':
          e.preventDefault();
          this.goToStep(this.steps.length - 1);
          break;
      }
    });
  },
  
  start: function() {
    this.active = true;
    this.currentStep = 0;
    this.overlay.classList.add('active');
    this.showStep(0);
    log('Demo mode started - Press arrows to navigate', 'info');
  },
  
  end: function() {
    this.active = false;
    this.overlay.classList.remove('active');
    this.highlighter.style.display = 'none';
    log('Demo mode ended', 'info');
  },
  
  nextStep: function() {
    if (this.currentStep < this.steps.length - 1) {
      this.goToStep(this.currentStep + 1);
    } else {
      this.end();
    }
  },
  
  prevStep: function() {
    if (this.currentStep > 0) {
      this.goToStep(this.currentStep - 1);
    }
  },
  
  goToStep: function(stepIndex) {
    this.currentStep = stepIndex;
    this.showStep(stepIndex);
  },
  
  showStep: function(stepIndex) {
    const step = this.steps[stepIndex];
    
    // Update panel content
    this.overlay.querySelector('.demo-title').textContent = step.title;
    this.overlay.querySelector('.demo-notes').textContent = step.notes;
    this.overlay.querySelector('#demo-step-num').textContent = stepIndex + 1;
    
    // Update progress bar
    const progress = ((stepIndex + 1) / this.steps.length) * 100;
    this.overlay.querySelector('.demo-progress-bar').style.width = progress + '%';
    
    // Update dots
    this.overlay.querySelectorAll('.demo-dot').forEach((dot, i) => {
      dot.classList.toggle('active', i === stepIndex);
      dot.classList.toggle('completed', i < stepIndex);
    });
    
    // Update navigation buttons
    this.overlay.querySelector('.demo-prev').disabled = stepIndex === 0;
    const nextBtn = this.overlay.querySelector('.demo-next');
    if (stepIndex === this.steps.length - 1) {
      nextBtn.innerHTML = 'Finish <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20,6 9,17 4,12"/></svg>';
    } else {
      nextBtn.innerHTML = 'Next <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9,18 15,12 9,6"/></svg>';
    }
    
    // Handle action output (displayed instantly)
    const outputPanel = this.overlay.querySelector('.demo-action-output');
    const outputContent = this.overlay.querySelector('.demo-action-content');
    
    if (step.output && step.output.length > 0) {
      outputPanel.style.display = 'block';
      outputContent.innerHTML = '';
      this.showOutput(step.output, outputContent);
    } else {
      outputPanel.style.display = 'none';
    }
    
    // Handle visualization
    this.renderVisualization(step);
    
    // Handle map actions (zoom/pan)
    this.executeMapAction(step);
    
    // Position panel and highlighter
    this.positionPanel(step);
    this.highlightTarget(step);
  },
  
  executeMapAction: function(step) {
    if (!step.mapAction) return;
    
    const action = step.mapAction;
    
    // Try to access the Leaflet map instance
    if (typeof map !== 'undefined' && map && map.setView) {
      if (action.type === 'zoomTo') {
        map.setView([action.lat, action.lng], action.zoom, { animate: true, duration: 0.8 });
        console.log('[Demo] Map zoomed to:', action.lat, action.lng, 'zoom:', action.zoom);
      }
    } else if (typeof window.mapInstance !== 'undefined' && window.mapInstance) {
      if (action.type === 'zoomTo') {
        window.mapInstance.setView([action.lat, action.lng], action.zoom, { animate: true, duration: 0.8 });
      }
    } else {
      console.log('[Demo] Map action queued:', action);
    }
  },
  
  renderVisualization: function(step) {
    const outputPanel = this.overlay.querySelector('.demo-action-output');
    let vizContainer = this.overlay.querySelector('.demo-visualization');
    
    if (!vizContainer) {
      vizContainer = document.createElement('div');
      vizContainer.className = 'demo-visualization';
      outputPanel.parentNode.insertBefore(vizContainer, outputPanel);
    }
    
    if (!step.visualization) {
      vizContainer.style.display = 'none';
      return;
    }
    
    vizContainer.style.display = 'block';
    const viz = step.visualization;
    let html = `<div class="viz-title">${viz.title}</div><div class="viz-content">`;
    
    switch (viz.type) {
      case 'progress':
        html += '<div class="viz-progress-list">';
        viz.items.forEach(item => {
          const statusIcon = item.status === 'connected' || item.status === 'loaded' ? '✓' : '●';
          const statusClass = 'success';
          html += `<div class="viz-progress-item ${statusClass}"><span class="viz-icon" style="color:${item.color}">${statusIcon}</span><span>${item.label}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'bars':
        html += '<div class="viz-scenario-bars">';
        viz.data.forEach(item => {
          const isActive = item.active ? ' active' : '';
          html += `<div class="viz-scenario${isActive}" style="border-left: 3px solid ${item.color}">
            <span class="viz-scenario-label">${item.label}</span>
            <span class="viz-scenario-temp">${item.temp}</span>
            <span class="viz-scenario-sea">${item.sea}</span>
          </div>`;
        });
        html += '</div>';
        break;
        
      case 'chart':
        html += '<div class="viz-chart">';
        html += '<svg viewBox="0 0 200 80" class="viz-line-chart">';
        // Draw grid
        html += '<line x1="20" y1="10" x2="20" y2="65" stroke="#ddd" stroke-width="1"/>';
        html += '<line x1="20" y1="65" x2="195" y2="65" stroke="#ddd" stroke-width="1"/>';
        // Draw data line
        const points = viz.data;
        const maxY = Math.max(...points.map(p => p.value));
        const yScale = 50 / maxY;
        const xStep = 170 / (points.length - 1);
        let pathD = '';
        points.forEach((p, i) => {
          const x = 25 + i * xStep;
          const y = 60 - (p.value * yScale);
          pathD += (i === 0 ? 'M' : 'L') + `${x},${y} `;
        });
        html += `<path d="${pathD}" fill="none" stroke="#2196F3" stroke-width="2"/>`;
        // Draw points
        points.forEach((p, i) => {
          const x = 25 + i * xStep;
          const y = 60 - (p.value * yScale);
          html += `<circle cx="${x}" cy="${y}" r="3" fill="#2196F3"/>`;
        });
        // Labels
        html += `<text x="25" y="75" font-size="6" fill="#666">${points[0].year}</text>`;
        html += `<text x="175" y="75" font-size="6" fill="#666">${points[points.length-1].year}</text>`;
        html += `<text x="5" y="15" font-size="5" fill="#666">${maxY}</text>`;
        html += '</svg>';
        html += `<div class="viz-chart-label">${viz.label || 'Value'}</div>`;
        html += '</div>';
        break;
        
      case 'checklist':
        html += '<div class="viz-checklist">';
        viz.items.forEach(item => {
          const icon = item.status === 'pass' ? '✓' : item.status === 'warn' ? '⚠' : '✗';
          const cls = item.status === 'pass' ? 'pass' : item.status === 'warn' ? 'warn' : 'fail';
          html += `<div class="viz-check-item ${cls}"><span class="viz-check-icon">${icon}</span><span class="viz-check-label">${item.label}</span><span class="viz-check-detail">${item.detail || ''}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'schematic':
        html += '<div class="viz-schematic">';
        Object.entries(viz.breach).forEach(([key, val]) => {
          html += `<div class="viz-prop"><span class="viz-prop-key">${key}:</span><span class="viz-prop-val">${val}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'flood_progression':
        html += '<div class="viz-flood">';
        html += '<div class="viz-flood-bars">';
        const maxArea = Math.max(...viz.data.map(d => d.area));
        viz.data.forEach(d => {
          // Use percentage of max area, with minimum 5% for visibility
          const pct = maxArea > 0 ? Math.max(5, (d.area / maxArea) * 100) : 5;
          const depthLabel = d.depth > 0 ? `${d.depth}m` : '';
          html += `<div class="viz-flood-bar">
            <span class="viz-flood-depth">${depthLabel}</span>
            <div class="viz-flood-fill" style="height:${pct}%"></div>
            <span class="viz-flood-hour">T+${d.hour}h</span>
          </div>`;
        });
        html += '</div>';
        html += `<div class="viz-flood-impact">
          <span>Buildings: ${viz.impact.buildings}</span>
          <span>Damage: ${viz.impact.damage}</span>
        </div>`;
        html += '</div>';
        break;
      
      case 'district_map':
        html += '<div class="viz-district">';
        html += `<div class="viz-district-header">
          <span class="viz-district-name">${viz.district.name}</span>
          <span class="viz-district-stats">${viz.district.area} | ${viz.district.population} residents</span>
        </div>`;
        html += `<div class="viz-district-elev">Elevation: ${viz.district.elevation}</div>`;
        html += '<div class="viz-landuse">';
        viz.district.landUse.forEach(lu => {
          html += `<div class="viz-landuse-bar">
            <span class="viz-landuse-label">${lu.type}</span>
            <div class="viz-landuse-track"><div class="viz-landuse-fill" style="width:${lu.pct}%;background:${lu.color}"></div></div>
            <span class="viz-landuse-pct">${lu.pct}%</span>
          </div>`;
        });
        html += '</div></div>';
        break;
      
      case 'flood_district':
        html += '<div class="viz-flood-district">';
        html += `<div class="viz-fd-header">${viz.district}</div>`;
        html += '<div class="viz-fd-timeline">';
        viz.timeline.forEach((t, i) => {
          const pct = t.flooded;
          const isLast = i === viz.timeline.length - 1;
          html += `<div class="viz-fd-step ${isLast ? 'final' : ''}">
            <div class="viz-fd-bar-wrap">
              <div class="viz-fd-bar" style="height:${pct}%"></div>
            </div>
            <div class="viz-fd-info">
              <span class="viz-fd-hour">T+${t.hour}h</span>
              <span class="viz-fd-pct">${t.flooded}%</span>
            </div>
          </div>`;
        });
        html += '</div>';
        html += '<div class="viz-fd-status">';
        const lastStep = viz.timeline[viz.timeline.length - 1];
        html += `<span class="viz-fd-status-text">${lastStep.status}</span>`;
        html += '</div>';
        html += '<div class="viz-fd-summary">';
        html += `<div class="viz-fd-stat"><span class="viz-fd-val">${viz.summary.peakDepth}</span><span class="viz-fd-lbl">Max Depth</span></div>`;
        html += `<div class="viz-fd-stat"><span class="viz-fd-val">${viz.summary.floodedArea}</span><span class="viz-fd-lbl">Flooded</span></div>`;
        html += `<div class="viz-fd-stat"><span class="viz-fd-val">${viz.summary.affectedPop}</span><span class="viz-fd-lbl">Affected</span></div>`;
        html += `<div class="viz-fd-stat highlight"><span class="viz-fd-val">${viz.summary.damage}</span><span class="viz-fd-lbl">Damage</span></div>`;
        html += '</div></div>';
        break;
        
      case 'menu_tree':
        html += '<div class="viz-menu-tree">';
        viz.items.forEach(item => {
          html += `<div class="viz-menu-item"><strong>${item.name}</strong><span>${item.sub}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'icon_grid':
        html += '<div class="viz-icon-grid">';
        viz.groups.forEach(g => {
          html += `<div class="viz-icon-group"><span class="viz-icon-label">${g.name}</span><span class="viz-icons">${g.icons.join(' ')}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'layer_tree':
        html += '<div class="viz-layer-tree">';
        viz.layers.forEach(layer => {
          const check = layer.checked ? '☑' : '☐';
          html += `<div class="viz-layer"><span class="viz-layer-check">${check}</span><strong>${layer.name}</strong></div>`;
          layer.children.forEach(child => {
            html += `<div class="viz-layer-child">└ ${child}</div>`;
          });
        });
        html += '</div>';
        break;
        
      case 'module_grid':
        html += '<div class="viz-module-grid">';
        viz.modules.forEach(m => {
          const cls = m.active ? 'active' : 'inactive';
          html += `<div class="viz-module ${cls}"><span class="viz-module-icon">${m.icon}</span><span class="viz-module-name">${m.name}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'map_legend':
        html += '<div class="viz-legend">';
        viz.items.forEach(item => {
          const shape = item.shape === 'marker' ? '●' : '█';
          html += `<div class="viz-legend-item"><span style="color:${item.color}">${shape}</span>${item.label}</div>`;
        });
        html += '</div>';
        break;
        
      case 'timeline':
        html += '<div class="viz-timeline">';
        html += '<div class="viz-timeline-track"></div>';
        viz.markers.forEach((m, i) => {
          const left = (i / (viz.markers.length - 1)) * 100;
          html += `<div class="viz-timeline-marker" style="left:${left}%"><span class="viz-tl-dot"></span><span class="viz-tl-time">${m.time}</span><span class="viz-tl-event">${m.event}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'properties':
        html += '<div class="viz-properties">';
        viz.props.forEach(p => {
          html += `<div class="viz-prop"><span class="viz-prop-key">${p.label}</span><span class="viz-prop-val">${p.value}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'results_chart':
        html += '<div class="viz-results">';
        viz.series.forEach(s => {
          html += `<div class="viz-result-row"><span class="viz-result-name">${s.name}</span><span class="viz-result-peak">${s.peak}</span><span class="viz-result-unit">${s.unit}</span></div>`;
        });
        html += `<div class="viz-exports">Export: ${viz.exports.map(e => `<span class="viz-export-btn">${e}</span>`).join(' ')}</div>`;
        html += '</div>';
        break;
        
      case 'viz_cards':
        html += '<div class="viz-cards">';
        viz.cards.forEach(c => {
          html += `<div class="viz-card"><span class="viz-card-icon">${c.icon}</span><span class="viz-card-name">${c.name}</span><span class="viz-card-desc">${c.desc}</span></div>`;
        });
        html += '</div>';
        break;
        
      case 'summary':
        html += '<div class="viz-summary">';
        viz.actions.forEach(a => {
          html += `<div class="viz-action"><span class="viz-action-icon">${a.icon}</span>${a.text}</div>`;
        });
        html += '</div>';
        break;
    }
    
    html += '</div>';
    vizContainer.innerHTML = html;
  },
  
  // Display output instantly (no animation)
  showOutput: function(lines, container) {
    lines.forEach(line => {
      const span = document.createElement('div');
      span.className = 'log-' + line.type;
      span.textContent = line.text;
      container.appendChild(span);
    });
  },
  
  positionPanel: function(step) {
    const panel = this.overlay.querySelector('.demo-panel');
    panel.className = 'demo-panel demo-position-' + step.position;
  },
  
  highlightTarget: function(step) {
    if (!step.target) {
      this.highlighter.style.display = 'none';
      return;
    }
    
    const target = document.querySelector(step.target);
    if (!target) {
      this.highlighter.style.display = 'none';
      return;
    }
    
    const rect = target.getBoundingClientRect();
    const padding = 4;
    
    this.highlighter.style.display = 'block';
    this.highlighter.style.left = (rect.left - padding) + 'px';
    this.highlighter.style.top = (rect.top - padding) + 'px';
    this.highlighter.style.width = (rect.width + padding * 2) + 'px';
    this.highlighter.style.height = (rect.height + padding * 2) + 'px';
    
    // Scroll into view if needed
    target.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
};

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
  DemoMode.init();
  
  // Add demo button handler
  const demoBtn = document.getElementById('btn-start-demo');
  if (demoBtn) {
    demoBtn.addEventListener('click', function() {
      DemoMode.start();
    });
  }
});

// Global function to start demo from anywhere
function startDemo() {
  DemoMode.start();
}
