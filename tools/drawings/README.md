# Drawing scripts

The ship drawings in `design/project/Main.dc.html` are generated SVG. These scripts build them.

`tools/drawings/run.sh` is stale: the drawings have since been edited by hand, and rerunning it rewrites existing ships. Run single scripts instead; `animate.py`, `trucks.py` and `ships2.py` are safe to rerun.

| File | What it does |
| --- | --- |
| `cargo.py`, `offshore.py`, `detail.py`, `other.py`, `boats.py`, `new.py` | Drawing helpers: hulls, houses, cranes, machinery, lifeboats |
| `endkit.py` | Builder for front and rear views |
| `more.py`, `putmore.py` | The added vessels and small craft |
| `ships2.py` | Ten more vessels (PSV, minehunter, coaster, tall ship, DSV, seismic vessel, CTV, ERRV, split hopper barge, floating dock), all four views; `check` tests balloons, `preview` writes `out/ships2.html`, `install` puts them in the page and in `animate.py` |
| `endviews.py`, `endall.py`, `putviews.py` | Front and rear views (`viewfix.json` holds hand fixes) |
| `topkit.py` | Builder for top views: hull outlines, deckhouses, hatches, cranes; dashed for parts below deck or under water |
| `sidespots.js`, `topviews.py`, `puttop.py` | Top views: x positions come from the side view, so the two line up (`topfix.json` holds balloon moves; balloons closer than 34 units move onto the water with a leader line) |
| `setdot.py`, `dots-more.json` | Balloon positions |
| `animate.py` | Classes and CSS for the moving parts |
| `jackup_lesson.py` | How it works: the jack-up rig lesson (drawing and CSS) |
| `lessonkit.py`, `lesson_*.py` | How it works lessons: each script draws one lesson and installs it (`lesson_shipbuild`, `lesson_hogsag`, `lesson_materials` and `lesson_corrosion` are the hull structure lessons) |
| `hull_section.py` | Ship structure: the midship cross-section of a bulk carrier (drawing, entry and its 19 parts) |
| `hull3d.js`, `hull3d.py` | The 3D models, drawn with WebGL (drag to turn, pinch to zoom, tap to pick, peel away layers, spread apart): `hull()` is the midship section in the 2D section's units, `bulk()` the whole bulk carrier in metres (229 m, seven holds): its form is one formula, the half breadth `Y(x, z)`, and holds, frames and draught marks follow it through `P`, `bridge()` the ship's bridge in the units of its 2D plan, `engineroom()` the engine room, open at the top, in the units of its 2D plan, `cargohold()` one hold of the bulk carrier with its near side cut away, in the units of its 2D section. `shapes()` holds the round shapes every model can use (turned parts, rounded boxes, pipes, lofted skins); plates that name the same smooth group `sm` are shaded as one curve; the shadows come from a shadow map, and are left out where a device cannot draw it. Ships with a model are the keys of `MODELS`; `hull3d.py` puts `hull3d.js` into the page's script |
| `bridge_plan.py` | Ship structure: plan of a typical integrated bridge (drawing, entry and its 22 parts: navigation, alarms and communications), the 8 glossary terms of Bridge and navigation, and the drawing's words in `SVGT` |
| `engine_room.py` | Ship structure: plan of a cargo ship's engine room (drawing, entry and its 21 parts: main engine, shaft line, generators, pumps, purifiers, boiler, control room), the 5 glossary terms of Engine room, and the drawing's words in `SVGT` |
| `cargo_hold.py` | Ship structure: one cargo hold of a bulk carrier cut along its length (drawing, entry and its 16 parts: hatch covers, coaming, stools, corrugated bulkheads, tanks, ladder, bilge well), 4 glossary terms of Hull and structure, and the drawing's words in `SVGT` |
| `study.py` | For students: "Sources and rules" (the conventions, codes and textbooks behind each structure page and lesson, in `REFS`), and the stability lab under the stability lesson (a box-shaped bulk carrier you load with sliders; it works out KG, free surface, KM, GM and the GZ curve, and checks the IS Code 2008 general criteria and the summer draught), and the worked examples (`EX_JS`, plus `EX_MORE` from `study_ex2.py`: with those of `study_hydro.py` and `study_resist.py` 54 exam-style questions under eight technical lessons, the first four shown and the rest on request, each a generator that gives the textbook numbers first and a fresh, realistic set on "New numbers", with an answer check that reads either decimal mark (within 1%, or an absolute `tol` where a generator gives one), and the worked solution), and the longitudinal strength lab under the hogging and sagging lesson (the same box ship with seven holds and three ballast tanks: weight and buoyancy along her, shear force and bending moment, checked against allowed still water values, with the draughts and trim). The high school layer comes from `study_hs.py`: three "Check yourself" questions under every lesson (`CHK`, the right answer written first and shown in a fixed shuffled order), a "Link to school physics" box on the technical lessons (`PHYS`), the key words before each lab (`PREP`), and a printable worksheet with a page of answers. The Study tab (`#study`, `#study/exam`) comes from `study_bsc.py`: the formula sheet (`SYMBOLS` and `SHEET`, each formula with where it comes from and a link to its lesson, printable) and exam mode (5 or 10 questions drawn from every worked example generator, marked on hand-in). Its hooks into the page are wrapped in `/*STAB*/ … /*end STAB*/`. Safe to rerun |
| `study_hydro.py`, `lesson_hydro.py` | The hydrostatics lab, its five worked examples and its lesson. The hull is one formula, `hyY(s, z)`; it is written twice, in JavaScript for the lab and in Python (`half`) for the lesson's drawings, so change both. `tools/tests/hydro.test.mjs` checks the sums |
| `study_resist.py`, `lesson_resist.py` | The speed and power lab, its five worked examples and its lesson. The resistance follows Holtrop and Mennen (1982) for three ships of typical size (`RS.SHIPS`). The lesson repeats some of the lab's results for the container ship (`POWER` and the texts of step 5); `tools/tests/resist.test.mjs` checks them, and the method against the example ship in the paper |
| `gloss_structure.py`, `gloss_sailing.py` | The 18 glossary terms of Hull and structure, and the 14 of Sailing |
| `trucks.py` | Ferry vehicle deck |
| `balloons.js` | Checks that number balloons are at least 30 units apart |
| `nudge.js` | Suggests balloon moves for any that are too close |
| `backdrop.py` | Sky, clouds, far coast and sea of the ship drawings and lessons, and the ship seen from above in the mooring and docking lessons (rerun-safe) |
| `home.py` | The front page and the ship and lesson galleries: template, CSS and logic between `HOME` markers (rerun-safe; the harbour scene is built from the container ship drawing) |
| `sea.py` | One-off: sea and waterline pass (already applied) |

Generated JSON goes to `out/`, which is not committed.
