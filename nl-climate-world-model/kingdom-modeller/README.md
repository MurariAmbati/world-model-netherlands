# Kingdom Modeller Interface

Electron-based desktop modelling application for the Netherlands World Model.

Inspired by [3Di Modeller Interface](https://docs.3di.live/) pattern:
- **Map-first operational cockpit** — center canvas with GIS layers
- **GIS authoring + schematisation editor** — layers panel, attribute editing
- **Simulation controls** — timeline scrubber, play/pause, speed

## Structure

```
kingdom-modeller/
├── src/
│   ├── main/           # Electron main process
│   │   ├── main.js     # App entry point
│   │   └── preload.js  # Context bridge
│   └── renderer/       # UI (HTML/CSS/JS)
│       ├── index.html  # Main window
│       ├── styles/     # CSS
│       └── scripts/    # Frontend JS
├── package.json
└── README.md
```

## UI Layout

```
┌─────────────────────────────────────────────────────────┐
│ ◇ kingdom modeller          [controls]           [user]│  <- toolbar
├──────────┬─────────────────────────────────┬────────────┤
│ layers   │                                 │ properties │
│          │         MAP CANVAS              │            │
│ modules  │                                 │ results    │
│          │                                 │            │
│          ├─────────────────────────────────┤            │
│          │  2020 ──────●────────── 2100    │            │  <- timeline
├──────────┴─────────────────────────────────┴────────────┤
│ ready              scenario: baseline            v0.1.0 │  <- statusbar
└─────────────────────────────────────────────────────────┘
```

## Getting Started

```bash
cd kingdom-modeller
npm install
npm start
```

## Planned Features

- [ ] MapLibre GL integration for map canvas
- [ ] Layer management (toggle, style, order)
- [ ] Module configuration panel
- [ ] Timeline/simulation controls
- [ ] Property inspector for selected features
- [ ] Results viewer (charts, time series)
- [ ] Export capabilities (GeoPackage, NetCDF)
