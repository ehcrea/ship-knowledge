# Ship Knowledge — Interactive Guide

An interactive guide to ships, boats and offshore units.

**Live page:** https://ehcrea.github.io/ship-knowledge/

## What's inside

- **Ship anatomy:** 39 vessels, each drawn three ways (side, front and rear) with numbered parts. Switch with the Side / Front / Rear buttons, or swipe past either end of the drawing on a phone. They are grouped as:
  - Ships: multi-purpose ship, container ship, car & passenger ferry, chemical tanker, anchor handling tug supplier, fishing vessel.
  - Cargo ships: bulk carrier (with a midship cross-section of its ballast tanks), crude oil tanker, LNG carrier, reefer, ro-ro carrier, heavy-lift ship, cattle ship, car carrier, LPG carrier.
  - Passenger ships: cruise ship, sailing yacht, fast ferry.
  - Service and navy vessels: tug, icebreaker, trailing suction hopper dredger, cable-laying ship, frigate, submarine, cutter suction dredger, aircraft carrier, research vessel.
  - Offshore units: jack-up rig, drill ship, semi-submersible, crane vessel, FPSO, pipelay vessel, wind turbine installation vessel.
  - Small craft: pilot boat, rescue lifeboat, motor yacht, harbour fireboat, push boat.

  Hover over a part to see its name and what it does. Click it to pin it below the drawing. Propellers, radars, flags, sails and water jets move gently; the motion stops when the system asks for reduced motion.
- **Quiz:** "Name it" (pick the name of the highlighted part) and "Find it" (click the named part on the drawing), with score and streaks. Quiz one vessel or all of them.
- **Search:** across all part names and descriptions.

## Files

| Path | What it is |
|---|---|
| `index.html` | The web page served by GitHub Pages (generated, do not edit by hand) |
| `dc-runtime.js` | Small renderer that runs the design template in any browser |
| `design/project/Main.dc.html` | The source design (Claude design-canvas artboard): markup, drawings and data |
| `design/project/canvas.json` | Canvas index for the design |
| `tools/build.py` | Builds `index.html` from the design file |
| `icons/` | Favicon and app icons; `icon.svg` is the source |
| `tools/make_icons.py` | Renders the PNG and ICO icons from `icons/icon.svg` (needs `pymupdf` and `pillow`) |
| `site.webmanifest` | App name, colours and icons for "Add to Home Screen" |

## Editing

Edit `design/project/Main.dc.html`, then rebuild and preview:

```bash
python3 tools/build.py
python3 -m http.server 8765
```

Open http://127.0.0.1:8765 to check it, then commit and push. GitHub Pages republishes automatically.

## Notes

The ship drawings are simplified schematics drawn for this project, not to scale. The "what it does" descriptions are written in plain language for this project.
