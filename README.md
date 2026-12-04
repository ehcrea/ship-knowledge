# Ship Knowledge — Interactive Encyclopedia

An interactive guide to ships and offshore units, based on
*Ship Knowledge — A Modern Encyclopedia* by K. van Dokkum (DOKMAR, 2003).

**Live page:** https://ehcrea.github.io/ship-knowledge/

## What's inside

- **Ship anatomy:** 39 vessels, each drawn three ways (side, front and rear) with numbered parts. Switch with the Side / Front / Rear buttons, or swipe past either end of the drawing on a phone. They are grouped as in the book:
  - Ships from Chapter 1: multi-purpose ship, container ship, car & passenger ferry, chemical tanker, anchor handling tug supplier, fishing vessel.
  - Cargo ships from Chapter 3: bulk carrier (with a midship cross-section of its ballast tanks), crude oil tanker, LNG carrier, reefer, ro-ro carrier, heavy-lift ship, cattle ship.
  - Passenger ships from Chapter 3: cruise ship, sailing yacht.
  - Service and navy vessels from Chapter 3: tug, icebreaker, trailing suction hopper dredger, cutter suction dredger, cable-laying ship, frigate, submarine, aircraft carrier.
  - Offshore units from Chapter 3: jack-up rig, drill ship, semi-submersible, crane vessel, FPSO, pipelay vessel.
  - Beyond the book, added for this project: car carrier, LPG carrier, fast ferry, research vessel and wind turbine installation vessel in their groups, plus a Small craft group: pilot boat, rescue lifeboat, motor yacht, harbour fireboat and push boat. Their part names and figures are typical values, not taken from the book.

  Hover over a part to see its name and what it does. Click it to pin it and jump to the chapter that explains it.
- **Quiz:** "Name it" (pick the name of the highlighted part) and "Find it" (click the named part on the drawing), with score and streaks. Quiz one vessel or all of them.
- **Chapters:** all 16 chapters of the book with their sections and page numbers.
- **Search:** across chapters, sections, part names and descriptions.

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

## Sources and credits

Chapter titles, section outlines, part names and the figures quoted for each vessel come from the book by K. van Dokkum (DOKMAR, 2003). The ship drawings are simplified schematics drawn for this project. The "what it does" descriptions are written in plain language for this project, not quoted from the book.
