# Plan: better 3D models

Goal: the 3D ships look smooth and real, with details worth looking at, and stay fast on a phone. Each session ends in one
pull request and can go live on its own.

Written on 23 December 2026. Nothing is built yet.

## 1. What there is now

Two separate renderers, both our own code:

- `tools/drawings/hull3d.js` (`H3D`): the turntable viewer on the anatomy pages, with five models.
- `tools/game/sail.js` (`SAIL`): the game, with the yacht, the other boats and the bay.

| Model | Where | Triangles now |
|---|---|---|
| Bulk carrier | anatomy | 2,898 |
| Hull section | anatomy | 2,054 |
| Engine room | anatomy | 2,672 |
| Bridge | anatomy | 1,256 |
| Cargo hold | anatomy | 718 |
| Yacht | game | 4,134, sails not counted |
| Other sailing yacht | game | 1,960 |
| Motor boat | game | 96 |

Of the 49 ships, only the bulk carrier has a 3D model.

### Why they look rough

**Viewer**

- Every plate has one normal, so each curve shows its flat facets. This is the main cause. More triangles alone would not fix it.
- Every plate also gets a dark outline, which draws a grid over the hull.
- One light and no shadows: the house does not stand on the deck, and dark sides go flat.

**Bulk carrier**

- The bulbous bow is a separate ball pushed into the hull, with a visible seam.
- The stern is a box with a sharp corner, and the bow is cut from straight pieces.
- The rudder and the propeller blades are flat plates; the lifeboat is three boxes.
- The windows are long black strips. There are no rails, ladders, anchors, winch drums, vents or draught marks.
- The model is about 186 m long, but the page says the ship is about 230 m long.

**Yacht**

- The hull is already smooth. The deckhouse, cockpit and mast are square boxes with sharp edges.
- The deck is one flat colour. The winches are plain cones, and there are no sheets, cleats or blocks.
- The foot of the mainsail looks stepped in one still picture. Find out why in session 4.

## 2. Rules that stay

- No 3D library, downloaded models, textures or pictures. No real brands.
- Numbers, picking a part, "Peel away", "Spread apart" and the highlight keep working on every model.
- The same parts keep the same numbers, so links, the quiz and the four languages stay valid.
- A detail belongs to a numbered part where one fits. Otherwise it has no number; it does not get a new text by default.
- Reduced motion, keyboard, mouse and touch as now.

## 3. Budgets

| | Limit |
|---|---|
| Triangles, one anatomy model | 40,000 |
| Triangles, yacht in the game | 15,000 near, 4,000 far |
| Triangles, another boat in the game | 4,000 near, 1,000 far |
| Time to build a model when it is opened | 150 ms on a laptop |
| Game drawing time | at most 15% above today, measured with `SAIL.bench` before and after |
| Extra download, all sessions together | 30 kB compressed (`app.js` is 977 kB compressed now) |

If a model breaks a limit, details go before smoothness.

## 4. Sessions

### Session 1: smooth surfaces and better light in the viewer

All five anatomy models gain from this at once.

- **Smooth normals:** a plate can name a smooth group. Corners shared inside a group get an averaged normal, unless the angle
  between the plates is above a limit (about 35°). Real edges, such as the deck edge, stay sharp.
- **Outlines** only at real edges and between parts, no longer between the facets of one curve.
- **Light:** a sky and ground tint, one main light, a soft shine by material (paint, bare metal, glass, rubber).
- **Shadows:** one shadow map from the main light, which also shades the inside of holds. Without support for it, the model is
  drawn without shadows.
- **Shared shapes:** rounded box, cylinder, tube along a curve, lathe, and a loft with a spline through its stations.
- **Smaller vertices:** colours and part numbers as bytes, so finer models do not fill a phone's memory.
- **Picking:** test a plate's bounding sphere first, so hovering stays quick with many plates.

Done when: the five models look smooth where they are round and sharp where they have edges, and every part can still be picked.

**Session 1 built (23 December 2026).** Triangles: hull section 2,876, bulk carrier 7,286, bridge 11,942, engine room 15,222,
cargo hold 2,604. Each model builds in under 100 ms on a laptop, and `app.js` grew by 5.5 kB compressed. The shared shapes are in
`shapes()`, the normals and outlines in `finish()`. Not tried on a real phone.

### Session 2: the bulk carrier

- **Hull:** one lofted surface with fair lines: flared bow, bulb growing out of the stem, rounded bilge, a stern that sweeps up to
  the transom. Fine stations at the ends, coarse in the straight middle.
- **Size:** match the page (about 230 m, seven holds) and correct the beam and depth to suit.
- **Under the stern:** twisted propeller blades with a boss cap, a rudder with a wing section, and its horn.
- **Deck:** hatch covers in panels with their stiffeners and wheels, coaming brackets, rails, ladders, vents, air pipes, hatches,
  mooring winches with drums, bollards, fairleads.
- **Bow:** anchors in their pockets, windlasses with chain, foremast with lights.
- **House:** single windows, decks with rails and outside stairs, bridge wings, radar mast, funnel with exhaust pipes, a real
  free-fall lifeboat shape and its ramp, rescue boat with a davit.
- **Marks:** boot-top line, draught marks and load line, built from small shapes.

Done when: bow, stern and midship stills look right beside the 2D drawing, and all 17 numbers point to their parts.

**Session 2 built (23 December 2026).** The hull is one formula, the half breadth `Y(x, z)` in `bulk()`: 229 m long, 32.2 m wide,
20 m deep, draught 14.2 m, block coefficient 0.845, displacement about 85,600 t (`models.test.mjs` checks length and coefficient).
35,489 triangles, built in about 80 ms; `app.js` is about 13 kB larger, compressed, than before session 1. Not tried on a real phone.

### Session 3: inside the ship

- **Engine room:** round cylinders, pipes with bends and flanges, valves, pump and generator shapes, gratings, handrails,
  a stair with steps.
- **Bridge:** consoles with sloped, rounded edges, screens with a simple picture, chairs, wheel, window frames.
- **Cargo hold:** corrugated bulkhead with rounded folds, ladder cages, a cargo heap with a natural slope.
- **Hull section:** oval holes that are real openings with a rim, a round bilge, T-shaped stiffeners, weld lines at the joints.

Done when: no round thing shows corners at normal zoom, and "Peel away" and "Spread apart" still explain the structure.

**Session 3 built (23 December 2026).** New shared helpers in `hull3d.js`: `pipe` (round bends and flanges), `holed` (a plate with
a real opening and rim) and `art` (pictures on screens); rounded boxes now take 44 triangles instead of 108. Engine room 39,466
triangles, cargo hold about 16,000, bridge 15,100, hull section 13,300; each builds in under 100 ms. `app.js` is about 23 kB larger,
compressed, than before session 1, so about 7 kB are left for session 4. The engine room is at its limit. Not tried on a real phone.

### Session 4: the yacht and the boats in the game

- **Deckhouse:** curved front, rounded edges, a cambered roof, windows with frames.
- **Cockpit:** rounded coamings, seats with cushions, teak planks drawn in the shader, a pedestal with a compass.
- **Rig:** oval mast and boom, swept spreaders, blocks, mainsheet, genoa sheets to the winches, a boom vang.
- **Deck:** winches with drums, cleats, hatches with frames, bow roller, stanchions with proper bases, a stern platform.
- **Hull:** a slight sheer and tumblehome, a cove stripe, a small rounded transom.
- **Light on board:** the sails and the house shade the deck.
- **Other boats:** a real motor boat with a flared bow and rounded cabin; the other yacht gets the new hull in its light version.
- **Far and near versions,** switched by distance, so the bay does not slow down.

The handling does not change: size, weight, sail area and position of the sails stay, and so does the lid that keeps water out of
the cockpit.

Done when: the 5,288 game checks pass, `SAIL.dry` still counts no water in the cockpit, and drawing time is within the budget.

**Session 4 built (2026-12-23).** One helper, `skin`, cuts any curved surface into triangles with smooth normals; the hull, deckhouse, cushions, winches, mast and the motor boat all use it. The boats come in three versions: the one you sail, another one within 90 m, and one far away or in the harbour. The shader draws the planks, lets metal and glass mirror the sky, and shades the deck behind the sails, the deckhouse and the edge of the cockpit. Size, weight, sail area, sail position and the lid did not change.

| | Result | Limit |
|---|---|---|
| Triangles, the yacht you sail | 13,719 | 15,000 |
| Triangles, another yacht, near and far | 3,926 and 943 | 4,000 and 1,000 |
| Triangles, motor boat, near and far | 3,665 and 655 | 4,000 and 1,000 |
| Game drawing time against the old boats, side by side in one page | 9 to 15% more | 15% more |
| Extra download, sessions 1 to 4 | 28.8 kB | 30 kB |

`SAIL.dry`: no water in the cockpit in 72 views each in a calm, moderate and fresh sea. Not tried on a real phone. With 1.2 kB of download left, session 5 needs a new limit first.

### Session 5 (optional): more ships in 3D

The new parts make further ships much cheaper to build. Suggested order:

1. **Sailing yacht:** reuse the model of the game on her anatomy page.
2. **Container ship:** the hull method of session 2, with stacks of containers, lashing bridges and cell guides.
3. **Crude oil tanker** or **ferry,** after seeing how visitors like the first two.

**Built on 23 December 2026:** the container ship, the sailing yacht and, instead of a tanker or ferry, the seagoing tug
(`tools/drawings/ships3d.js`). They have 32,484, 11,193 and 22,565 triangles and build in under 60 ms, inside the limits above.
The 30 kB download limit covered sessions 1 to 4 only. For session 5 the new limit is 25 kB; the three ships take about 15 kB.

Each needs its numbers matched to the existing parts, a view for phones, and its own peel levels.

## 5. How each session is checked

- **New test `tools/tests/models.test.mjs`:** no broken or zero-size plates, normals of length 1 pointing outwards, both sides
  mirrored where they should be, every number close to its own part, every part still visible at some peel level, triangle limits.
- **Hull check:** the volume and waterplane of the new bulk carrier hull give a block coefficient that fits a bulk carrier
  (0.80 to 0.88).
- **Pictures:** the same fixed viewpoints before and after, near and far, at laptop and phone size.
- **Speed:** build time and triangle count for each model; `SAIL.bench` for the game.
- **Existing tests:** `sail`, `hydro` and `resist` must still pass.
- **On a real phone:** needs a person. The test browser cannot show heat, battery use or a weak graphics chip.

## 6. Risks

| Risk | Answer |
|---|---|
| Averaged normals smear real edges | Angle limit, and smooth groups are named by hand |
| Shadow map shows stripes or noise | Offset by slope, soft edges, and a switch to leave it out |
| Too much detail hides what the model teaches | Details stay in the colour family of their part and never cover a number |
| Slow on old phones | Budgets above, lighter versions on narrow screens |
| Wrong details | Shapes follow the 2D drawings and their sources; ask the lecturer or deck officer to look at session 2 and 3 |

## 7. Order

1, 2, 3, 4, then 5 if wanted. Session 1 comes first because 2 and 3 depend on it. Session 4 can move earlier: it uses the game's own
renderer.
