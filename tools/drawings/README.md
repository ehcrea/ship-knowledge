# Drawing scripts

The ship drawings in `design/project/Main.dc.html` are generated SVG. These scripts build them.

Run everything with `tools/drawings/run.sh`. It rewrites the drawings and rebuilds `index.html`. On an unchanged tree it makes no diff.

| File | What it does |
| --- | --- |
| `cargo.py`, `offshore.py`, `detail.py`, `other.py`, `boats.py`, `new.py` | Drawing helpers: hulls, houses, cranes, machinery, lifeboats |
| `endkit.py` | Builder for front and rear views |
| `more.py`, `putmore.py` | The added vessels and small craft |
| `endviews.py`, `endall.py`, `putviews.py` | Front and rear views (`viewfix.json` holds hand fixes) |
| `topkit.py` | Builder for top views: hull outlines, deckhouses, hatches, cranes; dashed for parts below deck or under water |
| `sidespots.js`, `topviews.py`, `puttop.py` | Top views: x positions come from the side view, so the two line up (`topfix.json` holds balloon moves; balloons closer than 34 units move onto the water with a leader line) |
| `setdot.py`, `dots-more.json` | Balloon positions |
| `animate.py` | Classes and CSS for the moving parts |
| `jackup_lesson.py` | How it works: the jack-up rig lesson (drawing and CSS) |
| `lessonkit.py`, `lesson_*.py` | How it works lessons: each script draws one lesson and installs it (`lesson_shipbuild`, `lesson_hogsag`, `lesson_materials` and `lesson_corrosion` are the hull structure lessons) |
| `hull_section.py` | Ship structure: the midship cross-section of a bulk carrier (drawing, entry and its 19 parts) |
| `gloss_structure.py` | The 18 glossary terms of Hull and structure |
| `trucks.py` | Ferry vehicle deck |
| `balloons.js` | Checks that number balloons are at least 30 units apart |
| `nudge.js` | Suggests balloon moves for any that are too close |
| `sea.py` | One-off: sea and waterline pass (already applied) |

Generated JSON goes to `out/`, which is not committed.
