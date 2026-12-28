# Plan: "Set sail!", a 3D sailing game for Ship Knowledge

**Prompt for the first message:** Save this plan as `docs/PLAN_SET_SAIL.md`. Read it, `docs/LEARNINGS_AND_SPEC.md` and the
sister game `../Aircraft Knowledge/tools/game/fly.js` (read only, never change that repository). Check the plan against
the code as it is now, tell me what does not fit and ask me the questions in section 2. Then start session 1. Stop at
the end of each session, show me the result, and commit or push only when I say "Ship it".

---

## 1. The idea

You stand behind the wheel of a 15 m sailing yacht in a small bay. You leave the berth under engine, hoist the sails,
find the wind, tack, gybe, reef, anchor and come home again, at your own pace. Short guided exercises explain each move
while you try it and link to the matching lesson. Nothing is scored.

It teaches the one thing the site's 23 lessons do not cover yet: **how a boat sails**. The yacht is the site's own (ship
id `yacht`: 15 m, mast, mainsail, genoa, boom, stays, deckhouse, cockpit, ballast keel, rudder, engine, propeller), so
every part the player uses already has a name and a description on the site.

### Rules that hold throughout

- No scores, stars, timers or lives. Feedback is what the boat does, plus one calm sentence saying why.
- Original work only: no real yacht type, brand, sail logo, harbour or company colours.
- Everything is built in code: no 3D library, downloaded models, textures or sound files.
- Nothing new is stored. The About page promises that only the language is remembered, so settings last for the visit.
- No disaster drama. Running aground or hitting the quay hard stops the boat, says what happened and offers "Try again".
- Every text exists in EN, TR, NL and DE, in the same form of address as the rest of the site.
- It works with keyboard, mouse and touch, and respects the system's reduced motion setting.

## 2. Questions for me, with the default you use if I don't mind

| Question | Default |
|---|---|
| Name in the menu | "Set sail!" · TR "Yelken açalım!" · NL "Zeilen maar!" · DE "Segel setzen!" |
| Which vessel? | Only the 15 m yacht first. A motor ship (coaster with bow thruster) is an optional later session |
| Who trims the sails at the start? | "Sail help" is on and trims them; the trimming exercise switches it off |
| Is sailing too slow to be fun? | Short distances (a bay about 3 km across) and a "Time ×1 / ×4" button |
| Other boats? | None at first; one or two slow ones in the right-of-way exercise |

## 3. Where it sits on the site

- A new tab after Quiz: `view: 'sail'`, address `#sail`, and `#sail/tack` for an exercise. Extend `hashOf` and the hash
  parser. Check that the menu still fits on a phone: this is the seventh tab.
- A **"Sail it"** button on the yacht's anatomy page, and a link on the training barque's page.
- "Try it in Set sail!" links in the lessons that match: `stability`, `propulsion`, `turning`, `docking`, `mooring`,
  `anchoring` and `lights`.
- **One new lesson, "How a yacht sails"** (id `sailing`), in the site's lesson format: the wind and the no-go zone, the
  sail as a wing, why the keel stops the boat sliding sideways, tacking and gybing, heeling and reefing. Include
  "Check yourself" questions and the school physics box, like the other lessons.
- New glossary words where missing: tack, gybe, luff, sheet, halyard, reef, leeway, heel, apparent wind, close-hauled,
  beam reach, broad reach, running, windward and leeward.

## 4. How it is built

- `tools/game/sail.js`: the whole game (physics, drawing, input, exercises) in one IIFE that exposes `SAIL`.
- `tools/game/sail.py`: publishes it as `game/sail.js`, fetched when the page opens, and puts the loader (`loader.js`) in
  `design/project/Main.dc.html` between `/*sail*/` and `/*end sail*/`. Edit `sail.js` and `loader.js`, never the published file or that block.
- The page's buttons and text live in the template; the canvas and the instruments belong to the game.
- `tools/tests/sail.test.mjs`: the physics and the exercises tested in Node, without a browser.
- Keep the physics free of the page (`SAIL.sim`), so the tests and the autopilot can run it.

### What to take from the flying game

`fly.js` solved most of the hard parts. Copy and adapt these, and leave its flight physics out:

| Part | What to look for in `fly.js` |
|---|---|
| Even motion at any frame rate | `advance`, `between`, `camera` |
| Automatic picture quality | `LEVELS`, `RUNGS`, `autoQ`, `target` |
| Sky, clouds, weather, time of day, final colour pass | `drawSky2`, `driftClouds`, `WX`, `finish` |
| Trees drawn in large numbers | `seeTrees`, `instAt` |
| Touch controls and icon layout | `touchUi`, `wireTouch`, `qmBottom` |
| Full screen, also on an iPhone | `fullscreen`, `canFull`, `fsEl` |
| Map, step box, warnings | `drawMap`, `hud`, `panel`, `freeAt`, `showAt` |
| Exercises and the "Show me" autopilot | `exNew`, `pilot`, `showMe`, `mine` |
| Controller and sound | `pad`, `audioOn`, `sound` |

`tools/drawings/hull3d.js` (`H3D`) can lend its maths and loft ideas, but it is a turntable viewer. The game gets its own
renderer, and there is no 3D yacht yet: build one for the game, in metres, from the yacht's 2D drawings. Consider
offering that model as the yacht's 3D view on the anatomy page later.

## 5. The physics

A fixed step of 1/120 s. Motion forward, sideways and turning (surge, sway, yaw) plus heel comes from forces; pitch and
heave follow the waves with damping. State that it is simplified but true to the lessons.

### The boat (about values; make them agree with the anatomy page)

| | |
|---|---|
| Length overall / at the waterline | 15 m / about 13 m |
| Beam, draught | about 4.4 m, about 2.3 m |
| Displacement | about 14 t |
| Sail area, main and genoa | about 110 m² |
| Engine | about 55 kW |
| Metacentric height GM | about 1.3 m |

### The forces

- **Apparent wind** = true wind minus the boat's velocity. Every sail force uses it. Show both on the screen.
- **Sails:** lift and drag from the angle between the sail and the apparent wind. Lift rises to a maximum at about 20°,
  then the sail stalls; below about 5° it flaps and gives almost nothing. The main and the genoa each have their own
  sheet, and the genoa loses power behind the main when running.
- **The boom** can only be held in by its sheet. The wind swings it out to the limit the sheet allows, and across in a
  tack or a gybe.
- **Keel and rudder** are wings under water. The keel needs a small leeway angle (about 3–5°) to balance the sails'
  side force, so it works badly at very low speed. The rudder needs water flowing past it: no speed, no steering. The
  propeller's wash gives some steering when motoring ahead.
- **Hull resistance:** friction that grows with the square of the speed, plus wave resistance that climbs steeply near
  the hull speed, V ≈ 0.4 √(g · L_WL), about 8.8 kt here.
- **Heel:** the sails' side force times its height above the keel's force, against m · g · GM · sin(heel) for small
  angles and a smooth GZ curve beyond them. Heel spills wind and pulls the bow towards the wind (weather helm).
- **Engine:** thrust ahead and astern, with prop walk as a small optional effect that is explained when it appears.
- **Water under the keel:** a depth map; the boat takes the ground when depth is less than draught.
- **Anchor:** holds when enough chain is out (about 4–5 times the depth) and the boat has dragged it in; it drags if not.
- **Wind** shifts slowly and has soft gusts, visible as darker patches on the water. No gusts in the first exercises.

### Help for beginners, in the control layer and never inside the physics

- **Sail help** trims the sheets for the present wind angle.
- **Hold course:** with the wheel let go, the boat keeps its heading instead of wandering. It fades out as the player
  steers, and is off in the exercise about weather helm.
- Keys start gently and build up while held; the wheel returns to the middle by itself.

### Tests (`sail.test.mjs`)

Set the expected range first, tune the boat to reach it, and keep the test. These are targets for a typical cruising
yacht of this size, not data from a real one:

- In 12 kt of true wind: about 6–7 kt close-hauled, about 7.5–8.5 kt on a beam reach, about 5.5–7 kt running.
- No progress to windward closer than about 40° to the true wind; best progress at about 42–48°.
- Heel of about 15–20° close-hauled in 12 kt of wind; well over 25° in 20 kt with full sail, and less after reefing.
- Sheets fully out on a beam reach: the sails flap and the boat slows. Sheets too tight: slower than well trimmed.
- A tack from 6 kt carries through the wind; one started at 1–2 kt stalls head to wind ("in irons"), with a way out.
- Engine: about 7–8 kt at full power; stopping from 6 kt in a few boat lengths; a tight turn of about 2–3 boat lengths.
- With no wind and no engine the boat comes to rest and stays there. No force creates motion from nothing.
- Same result at 30, 60, 120 and 144 frames a second. Port and starboard tack are mirror images.
- Hands off for 60 s in every wind: no wild swings, no capsize, no broken numbers.

## 6. The picture

- **The sea is the heart of it.** A grid that moves with the camera, fine near the boat and coarse far away, shaped by
  4–6 sine waves with real deep-water speeds (c ≈ 1.25 √λ). The same wave function runs in JavaScript, so the boat
  floats on the waves that are seen. Keep the phases small on the processor side: phones lose precision on large numbers.
- **Colour of the water** worked out in the shader: sky colour at flat angles, deep green-blue when looking down, sun
  glitter, a lighter tone over shallows, foam on steep crests from about 12 kt of wind. No second drawing of the scene
  for reflections.
- **Keep water out of the boat:** the sea must not show inside the cockpit when the boat heels or pitches. Mask the hull
  opening with the stencil or the depth buffer. Prove this in session 1, because it is easy to find too late.
- **Wake and bow wave:** a foam trail and a V of about 19° each side, growing with speed.
- **The yacht:** hull, deck, cockpit, wheel that turns, rudder, keel, mast, boom, stays. Sails are curved meshes that
  fill, change side, flap and shrink when reefed, with telltales. The propeller is visible in the underwater view.
- **The bay:** hills, woods, a village, a harbour with a quay, pontoons and moored boats, a lighthouse, a beach, an
  islet, an anchorage, and buoys. Use the IALA region A colours (red to port when entering) and say that region B is
  the other way round. Draw sheets of shallow water where the ground rises.
- **Weather:** light wind, moderate, fresh, rain, fog. **Time of day:** dawn, midday, dusk, night with correct
  navigation lights, the lighthouse and lit harbour lights. Match the `lights` lesson.
- **Views:** behind the boat, at the wheel, from above, and **under water** to see the keel and rudder at work.
- **Wind made visible:** a switch that draws thin wind streaks, plus small arrows for sail force, keel force and drive.

### Speed, built in from the first session

The flying game had to be repaired for this after it was finished. Start here with:

1. **Draw between two physics steps**, for position, rotation, boom and sails. Otherwise the boat shakes against the
   camera on 60 and 120 Hz screens.
2. **A camera that follows by an exact formula over the frame's time**, not by a fixed fraction per frame.
3. **Quality that adapts in small steps:** lower the resolution a little before removing detail, undo a step that does
   not help, ignore the first seconds, and be able to climb back on a 60 Hz screen.
4. Draw the sky after the solid things. Only send trees and houses that are in view.
5. Redraw the 2D instruments at 30 times a second, not every frame.
6. Stop completely when the tab is hidden or the section is left.

Target: 60 frames a second on a phone of the last few years at Medium. Measure on a visible page: a hidden browser pane
slows the animation and gives meaningless numbers.

## 7. Controls

| Move | Keyboard | Touch |
|---|---|---|
| Steer | ← → or A D | Drag on the left half of the picture |
| Sheets in / out (both) | ↑ ↓ or W S | Slider on the right, "Sheets" |
| Engine ahead / astern | Shift / N, 0 for neutral | The same slider when "Engine" is chosen |
| Hoist or lower the sails | H | Button |
| Reef, and shake it out | R, T | Button |
| Anchor down / up | K | Button, shown when the boat is slow |
| Mooring lines | M | Button, shown near the quay |
| View | C | Icon |
| Pause | P or Esc | Icon |
| Start again | Backspace | Icon |

- Steering right turns the bow right. Explain once that a tiller works the other way; the yacht has a wheel.
- The game takes keys only while the picture has the focus. Browser shortcuts with Ctrl, Cmd or Alt pass through.
- A controller: left stick steers, triggers work the sheets. Use a stick only after it has been seen at rest.
- Touch targets are at least 44 px. Buttons are real HTML buttons with labels.

## 8. On the screen

- **Top left icons:** time of day, weather, view, exercises. **Top right icons:** full screen, start again, pause,
  sound. Where the picture is short, the right-hand icons stand two by two. Icons are see-through with an outline.
- **Instruments:** speed in knots and km/h, heading, depth, heel, and the main one: a **wind dial** with the boat in the
  middle, the true and apparent wind, and the no-go zone shaded.
- **A trim hint** for each sail: "flapping", "good", "too tight". Use words, not colour alone.
- **A map** in full screen: north up, depths, buoys, the boat's track and the wind.
- **The "what is happening" line**, for example: "The sail flaps: pull the sheet in or turn away from the wind." ·
  "Close-hauled: the keel turns the side force into forward motion." · "Head to wind: the boat has stopped. Push the
  boom out to one side and wait for the bow to turn."
- Messages must stay between the icons on a 375 px wide phone, also in German and Turkish.
- Sound starts off: wind, water along the hull, flapping sails, engine, creaking ropes, a distant gull.

## 9. The exercises

Each one sets the scene, shows two to four short steps, ticks them, and ends with "What you learned" and a lesson link.
Each has a **"Show me"** button: an autopilot sails it while the wheel and sheets are seen to move.

| # | Exercise | What the player does | Lesson |
|---|---|---|---|
| 1 | Leave the berth | Let go the lines, motor out between the buoys | `mooring`, `propulsion` |
| 2 | Set the sails | Turn into the wind, hoist, bear away and stop the engine | `sailing` |
| 3 | Find the trim | Sail help off: let the sheet out until it flaps, then pull in until it just stops | `sailing` |
| 4 | Points of sail | Close-hauled, beam reach, running; compare the speeds | `sailing` |
| 5 | Tack | Turn the bow through the wind; what to do when the boat stops halfway | `sailing` |
| 6 | Gybe with care | Pull the boom in first, turn the stern through the wind, let it out | `sailing` |
| 7 | Sail to windward | Reach a buoy straight upwind by tacking | `sailing` |
| 8 | Too much wind | Feel the heel and the heavy wheel, then reef | `stability` |
| 9 | Drop anchor | Stop head to wind in the right depth, let out enough chain, check that it holds | `anchoring` |
| 10 | Who gives way? | Meet another sailing boat and a motor boat | `lights` |
| 11 | Back alongside | Motor in slowly, use astern, make the lines fast | `docking`, `mooring` |
| 12 | Night entry | Follow the lit buoys and the lighthouse home | `lights` |
| 13 | Stop a heavy ship | Coaster: full ahead to 10 knots, then full astern until she lies still | `propulsion` |
| 14 | Turn a heavy ship | Coaster: rudder hard over through 180° | `turning` |
| 15 | Use the bow thruster | Coaster: turn her at rest, stop the turn, then feel how little it does at speed | `docking` |
| 16 | Drive a harbour tug | Tug: turn right round on the spot, full ahead to 10 knots, then full astern until she lies still | `docking` |
| 17 | Stop a tanker in time | Tanker: stop the engine early enough to lie still within 150 m of a marker 1,600 m ahead | `propulsion` |
| 18 | Watch from shore | Coaster that sails herself: watch her avoid a tug, take over for a small boat only the camera shows, wait out a broken link, give the steering back | `smart` |
| 19 | Let the rotor help | Coaster with a rotor sail: 8 knots with the engine alone, the same with the rotor, then see it brake into the wind | `energy` |

Free sailing is always available, from the berth, in the bay, or at anchor.

Check the right-of-way and buoyage texts against the COLREGs and the IALA system before shipping, and keep the note that
the game does not replace training.

## 10. Sessions

Each session is one branch and one pull request. It ends with tests, a check on desktop and phone sizes, a short report
of what is not verified, and a stop for my "Ship it".

1. **Proof of the hard parts.** The new tab; a test sea with waves; a simple hull floating on it with no water inside;
   drawing between physics steps; a measured frame time. Check that the page's own redraws leave the canvas alone.
2. **The boat sails.** The full physics with its tests, steering, sheets, engine, sail help and hold course. Simple looks.
3. **The yacht and the bay.** The detailed yacht, moving sails, harbour, coast, buoys, depth, wake, the four views.
4. **Controls and instruments.** Wind dial, trim hints, messages, touch controls, icons, full screen, map, pause, sound.
5. **Exercises 1–8** with their steps, texts and tests.
6. **Exercises 9–12 and "Show me"** for all twelve; controller support.
7. **Weather, time of day, lights, sounds** and automatic quality, with before and after measurements.
8. **The lesson "How a yacht sails"**, glossary words, links from the other pages, README counts, spec update and a final
   review in all four languages.

**Optional session 9 (built on 25 December 2026):** a coaster with a bow thruster, to feel how slowly a heavy ship stops and turns.

## 11. Done means

- `sail.test.mjs` passes, including the autopilot finishing every exercise in every wind it is offered in.
- `embed.py` reports every string translated and none unused, in TR, NL and DE.
- `node tools/seo_content.mjs design/project/Main.dc.html >/dev/null` and `python3 tools/build.py` run clean.
- Checked at 1440 × 900, 375 × 812 and 844 × 390, in full screen, in German and Turkish, with reduced motion, and with
  the older WebGL 1. The browser console shows no errors.
- The anatomy pages, the 3D structure models and the Study tab still work. Opening the page without visiting the game
  starts no WebGL for it.
- Report what was measured and what was not tried, such as a real iPhone, a real controller or the sound by ear.
- After shipping: the Pages build reports success, the live files match the local ones, and the artifact is republished
  from its live version, as the spec describes.

## 12. Traps the flying game fell into

| Trap | Do this |
|---|---|
| Drawing the raw physics steps | Draw between two steps (section 6) |
| Long slow swings after the player lets go | Add the help layer and test the boat hands off for 60 s |
| Automatic quality that could only go down | Test that it climbs back at a steady 16.7 ms a frame |
| The iPhone has no full screen for a canvas | Fall back to a fixed layer that fills the window, with the safe areas |
| Icons, map, messages and buttons overlapping on phones | Let one function place them all, from measured sizes |
| The page's redraw resets styles the game has set | Compare and set them again every frame, or keep them out of the template |
| An old version in the local preview | Remove the service worker and clear the caches before testing |
| A faulty device reported as a controller took over | Ignore a stick until it has been seen at rest |
| "Stopped" judged by speed through the air or water | Use speed over the ground |

## 13. Notes from the sessions

### Session 1 (18 December 2026): the sea, a simple hull, the loop

Where the plan did not match the code, and what was done:

- **The yacht's 2D drawing is not to scale.** Its length is about 50 units a metre, but the mast then stands under 4 m above the deck and the keel 1.4 m deep. The shapes and part names come from the drawing; the sizes come from the table in section 5.
- **The page's renderer reuses elements by position and strips attributes it did not write**, so a redraw would reset a canvas. The page therefore holds only `<sail-view>`, and the game's canvas lives in its shadow root. It is made once and kept for the whole visit: one WebGL context.
- **Water in the boat:** solved with the depth buffer, without a stencil. An unseen lid over the cockpit is drawn between the boat and the sea. When the rim itself goes under (about 35° of heel with the bow well up or down), water shows there, as it should.
- **Generators:** run `sail.py` in any order with `study.py` and `hull3d.py`; they leave each other's blocks in place.
- None of the glossary words of section 3 exist yet, so session 8 adds them all.

The drive and the steering are stand-ins until session 2. `?saildebug` shows the frame time; `?sailwebgl1` forces WebGL 1.

### Session 2 (18 December 2026): the boat sails

- **Measured on flat water in 12 kt:** about 6.4 kt at 45°, 7.9 kt on a beam reach, 5.5 kt running; best progress to windward at 46°. Run `node tools/tests/sail.test.mjs` for the checked ranges.
- **Pointing:** progress dies away smoothly closer to the wind (about half at 30°, almost none at 26°) instead of stopping at 40°. A hard limit would be false to the physics; the message "Too close to the wind" comes at 36°.
- **Crew:** sail help and hold course are in `crewSheets` and `crewRudder`. They only move the sheets and the wheel. Sail help also hauls the main in before a gybe.
- **Gusts** are drawn as darker patches from the same formula the boat feels (`gustAt`, `gustWaves`).
- **Moved forward:** simple moving sails, boom, wheel and rudder, a small readout and the message line, because the physics cannot be judged without them. Session 4 replaces the readout with the wind dial.
- **Sea buttons became wind buttons:** the sea follows the wind.
- **Left for later:** prop walk, depth, anchor, trimming main and genoa separately (the keys move both).

### Session 3 (18 December 2026): the yacht and the bay

- **One ground, three uses:** `ground(x, z)` gives the height of land and the depth of water for the physics, the coast and the colour of the sea. Change the bay there.
- **Where things are:** x is east, z is south. The bay opens to the west, the harbour (`HB`) lies in the east, the lighthouse on the northern point, the islet in the south-west, the shoal in the north-west, the yellow special buoy straight upwind of the bay start (for exercise 7).
- **Buoys:** IALA region A. Coming in means heading east, so red cans stand on the north side and green cones on the south side. Also a safe water mark, an isolated danger mark on the shoal and a special mark. The region B remark still has to be written with the exercises.
- **Touching:** hull points against boxes (`WALLS`) and round buoys; the keel slides off a slope easily and holds going up it. The messages offer "Start again" instead of a separate "Try again".
- **Tied up** is a state without visible lines; exercise 1 and 11 need real mooring lines. The anchor is drawn but does not work yet.
- **Trees** are part of one fixed mesh instead of being chosen each frame: about 331,000 points in all draw in well under 3 ms on this Mac, so nothing more was needed. Check this on a real phone first if speed is a problem.
- **Not done:** arrows for the sail, keel and drive forces, and the wind streaks (the switch in section 6). They fit session 4, with the instruments.
- `SAIL.raw.look = [eye, at]` fixes the camera at a place in the bay, for tests.

### Session 4 (18 December 2026): instruments and controls

- **One place for the layout:** `layout()` measures every block over the picture and places the message, the map and the key of the arrows from those sizes. A new block goes in there, then run the overlap check at 320, 375, 844 and 1280 px with every message in German and Dutch.
- **Blocks:** icons top left (view, wind, forces, time) and top right (sound, pause, start again, full screen); wind dial and values bottom left; map, sail buttons and slider bottom right. The slider and sail buttons show on touch screens and in full screen, the map only in full screen.
- **One slider, two uses:** sheets or engine, changed with the button under it. Touching the sheets switches sail help off, as before.
- **`trimHint(S)`** gives one word for each sail and uses the same `bestTrim` as the sail help, so the two never disagree. The exercises can use it.
- **`hear(S)`** gives the sound levels without any page, so they are tested. Sound is off at the start.
- **Arrows:** 1 m for each 1000 N, 10 m at most, eased over a quarter of a second. They answer "why does she sail forwards": the sails pull sideways and forwards, the keel holds the sideways part.
- **Full screen:** the real one, or a layer that fills the window where there is none (iPhone) or where the browser never answers. `?sailnofs` forces the layer.
- **Wake:** repaired after session 3. It was too coarse and wave crests cut holes in it.
- **Not done:** the list of exercises opens from this screen in session 5.

### Session 5 (18 December 2026): exercises 1 to 8

- **An exercise** is an entry in `EX`: a start, the wind, and one function for each step that says when it is done. The words are apart in `exWords`, so a test can check that every step has a text and every number is filled in. `exLook` runs after the physics and never changes the boat.
- **The scripted sailor** (`PILOT` in `sail.test.mjs`) does every exercise with only the wheel, sheets, sails, reefs and engine. Session 6 can move it into the game for "Show me". The tests also check that no exercise finishes with hands off.
- **Order:** the trimming and gybing exercises need sail help off; it starts off there, and trimming steps do not count with it on.
- **The gybe text** judges how far out the sheet was when the boom crossed, not the speed of the boom, because that also depends on the wind.
- **On the picture** the step stands in the same card as the messages. During an exercise only urgent messages come in beside it (stuck head to wind, aground, knocks, shallow water). The orange dot on the dial and the ring on the map show where to go.
- **Links:** `#sail/tack` and so on open an exercise. Which ones are done is kept only until the page is closed.
- **Lessons:** there is no `sailing` lesson yet (session 8). Only exercises 1 (`propulsion`) and 8 (`stability`) link to a lesson; add the others with `lesson:` when it exists.
- **Region B** is mentioned at the end of exercise 1. Check it and the right-of-way texts against the IALA system and the COLREGs before exercise 10.

### Session 6 (18 December 2026): exercises 9 to 12, "Show me" and the controller

- **New exercises:** anchor, who gives way, back alongside, night entry. They link to the lessons `anchoring`, `lights` and `docking`.
- **Anchor:** it holds by the chain that is out against the height from the ground to the bow: badly below 2 times, fully at 5 times. With the
  sails down the sheet controls (↑ ↓, the slider, the buttons) work the chain. K drops and lifts it. The seabed behind the islet is now flat, 7.4 m,
  so that the depth on the screen and the length of chain agree.
- **Lines:** M, or the button near the pontoon, when she lies nearly still within about a boat's width.
- **Other boats** exist only in exercise 10: a yacht on starboard tack and a motor boat that gives way. Passing ahead, coming too close or turning away
  with right of way stops the exercise with the reason and a button to start again.
- **Night:** one number (`S.night`, 0 or 1) darkens sky, sea, land and boats. Buoys flash with their own rhythm, the lights on the moles are steady, houses have
  lit windows, and boats show red, green and white only to the side where they belong. Only exercise 12 uses it; session 7 can offer it as a time of day.
- **"Show me"** (G) sails every exercise from its start with the player's own controls. Any control the player moves takes over. What was shown gets no tick.
  The same sailor (`PILOT`) drives the tests, also at 15 and 120 steps a second.
- **Controller:** left stick, triggers, D-pad, shoulder buttons. Tested with a simulated one only.
- **Not tested:** a real phone, a real controller, and whether beginners find exercise 10 clear.
- **Rules checked** against Wikipedia's summaries of COLREG rules 9, 12, 13, 17 and 18 and the IALA marks; the official rule text could not be opened. The light rules for a yacht under engine were not checked against a source.

### Session 7 (18 December 2026): weather, time of day, lights, sounds, speed

- `TIMES` (dawn, midday, dusk, night) and `SKIES` (clear, cloudy, rain, fog) are tables. `lightOf(time, weather)` makes the colours
  of the moment from them, without the page, and `pack` puts them in one array of nine vectors, `Q`, that every shader
  reads. A new time or weather is one new row.
- The light changes over two seconds; a new start, an exercise and reduced motion change it at once. With reduced motion
  the falling rain is not drawn; the grey sky and the shorter view remain.
- Weather does not change the wind: the wind has its own button. The night exercise sets `S.night`; choosing a time of
  day takes over from it. Navigation and harbour lights are lit at dawn, dusk and night, and also in rain and fog, and fade with the
  same distance as the haze, only later.
- The safe-water buoy carries a bell that can be heard within about 900 m, which is of use in fog. Sound signals of
  ships in fog are not in the game.
- Speed: the land is cut into squares of 500 m and only those in view are drawn. Per frame on an Apple M3, drawing time
  measured with `SAIL.bench(40, w, h, level, true)`, before and after:

  | Scene | 2880×1800 High | 1170×2532 Medium | 844×390 Low | Land triangles sent |
  |---|---|---|---|---|
  | Bay | 3.0 → 3.1 ms | 1.6 → 1.6 ms | 0.6 → 0.5 ms | 110 k → 18–22 k |
  | Harbour | 3.0 → 3.0 ms | 1.6 → 1.6 ms | 0.7 → 0.6 ms | 110 k → 54–66 k |
  | Give way | 3.1 → 3.2 ms | 1.8 → 1.9 ms | 0.9 → 0.8 ms | 110 k → 15–21 k |
  | Night | 3.0 → 3.2 ms | 1.7 → 1.8 ms | 0.7 → 0.6 ms | 110 k → 63–72 k |
  | Rain, new | 3.0 ms | 1.6 ms | 0.5 ms | 18–22 k |
  | Fog, new | 2.5 ms | 1.3 ms | 0.4 ms | 0 |

  The sky with clouds costs about what the cut-up land saves. A phone was not measured.

### Session 8 (18 December 2026): the lesson, glossary, links and documents

- **Lesson `sailing`** (`tools/drawings/lesson_sailing.py`): five steps, one picture each. Four questions, the school physics box
  "Splitting a force into parts" and one textbook. The forces in step 3 are drawn to one scale: the pull of the sail is the hold of the keel plus the forward part.
- **Glossary:** 14 sailing words in a new topic (`gloss_sailing.py`). `kw` is kept narrow, so that "sheet" of steel or "running" engines do not turn into sailing words.
- **Links:** "Try it" under eight lessons (`TRY_SAIL`), "Sail it" on the yacht's page, "How a yacht sails" on the tall ship's page, and the lesson link after exercises 2 to 7.
- **Address:** the About page, the labs and the worked examples still said "Sie" and "siniz"; they now say "du" and "sen" like the rest. Turkish "iskota" is now spelled "ıskota".
- **Reduced motion:** the labels of most lessons were missing when the system asks for reduced motion, because they fade in with an animation. One rule now shows them.
- **First exercise link:** the first link from a lesson to an exercise opened free sailing, because building the game started a new boat. It now keeps the exercise.
- **Domain:** the site moved to `ship.ehcrea.com`. `build.py` now also writes `robots.txt`, which counts there.

### Session 9 (25 December 2026): the coaster

- **The ship:** 88 m long, 13.5 m wide, 5.5 m draught, about 4,800 tonnes: the coaster of the resistance lesson. Her resistance is fitted to that
  lesson's figures (within 6% from 10 to 14 knots). Constants `SB` and `SP`, forces in `shipForces`, one step in `shipStep`. The yacht's physics are unchanged.
- **What the trials gave:** 12.4 knots at full ahead. From 10 knots she stops in 490 m (5.6 lengths, 3 minutes), and her bow swings about 20° to
  starboard. Turning circle: advance 283 m (3.2 lengths), tactical diameter 304 m (3.5 lengths), about 40% of the speed left at the end of a long
  turn. The thruster turns her at up to 49° a minute at rest and does almost nothing above 6 knots. The tests hold these against the IMO limits
  (15 lengths to stop, 4.5 advance, 5 tactical diameter). The hull, rudder and thruster figures are typical values, not those of a real ship.
- **Controls:** the slider is always the engine; ↑ and ↓ work it too. Two buttons, keys 1 and 2, or the triggers of a controller push the bow.
  Sails, reefs, sail help, anchor and lines are left out for her. The harbour is too shallow for her draught, so she starts in the bay.
- **Exercises 13 to 15**, with "Show me", linked from `propulsion`, `turning` and `docking`.
- **Picture:** one mesh of 9,646 triangles, made when she is first chosen; propeller and rudder move and are seen under water. Two white masthead
  lights at night, because she is longer than 50 m. Drawing time on an Apple M3 (`SAIL.bench`), yacht and coaster: 3.6 and 3.8 ms at 2880×1800 High,
  2.3 and 2.1 ms at 1170×2532 Medium, 0.8 and 0.6 ms at 844×390 Low. A phone was not measured.

### Session 10 (25 December 2026): the harbour tug and the tanker

- **The fleet:** `FLEET` in `tools/game/sail.js` holds one entry per ship: size, forces, outline, mesh, eye, cameras, lights and dial. `S.ship` is
  now the ship's name; `true` still means the coaster, and her numbers and tests are unchanged.
- **The tug:** 32 m long, 12 m wide, 4.6 m draught, about 800 tonnes, 690 kN ahead at rest (70 tonnes of pull). Two propellers under her stern turn
  with the wheel (up to 60°), and keys 1 and 2 turn her on the spot. In the trials: 13.0 knots at full ahead, a full turn in about 25 seconds while
  moving 2 m, and 34 to 41 m to stop from 10 knots.
- **The tanker:** 180 m long, 32.2 m wide, 11 m draught, about 50,000 tonnes, 1,250 kN ahead. One propeller, one rudder, no bow thruster, so those
  buttons are hidden. In the trials: 14.2 knots at full ahead, about 1,000 m (5.6 lengths, 6 minutes) to stop from 10 knots, turning circle with an
  advance of 4.0 and a tactical diameter of 2.8 lengths. These are inside the IMO limits.
- **What is simplified:** all figures are typical values, not those of real ships. The tug's propellers turn together under the wheel, although real
  ones can be set one by one. No ship tows or pushes another. The bay is 16 m deep, so a real tanker would feel the bottom; the game leaves that out.
- **Exercises 16 and 17**, with "Show me", linked from `docking` and `propulsion`. The tanker's takes over nine minutes, so "Show me" runs it at ×4.
- **Picture:** 6,944 triangles for the tug and 11,504 for the tanker, made when she is first chosen. Drawing time on an Apple M3 (`SAIL.bench`), yacht,
  coaster, tug and tanker: 3.5, 3.8, 3.8 and 3.8 ms at 2880×1800 High. A phone was not measured.

### Session 11 (26 December 2026): a display like a ship's bridge

- **What was weak:** the values stood in a plain text table, most buttons had a sign but no word, the rudder slider had no scale, the engine lever
  showed no figure, the menu hid its choices behind buttons that had to be pressed again and again, and pale buttons were hard to see on clouds.
- **Instruments:** a compass tape at the top with the heading, the wind and the goal of the exercise; a wind dial with degrees and red and green
  close-hauled sectors; large figures with small units; a rudder indicator, red to port and green to starboard; an engine lever with its order in
  per cent. The map in full screen has rings at 500 and 1,000 m and a dashed line to where she will be in three minutes. At night the instruments dim.
- **Buttons and menus:** one dark style, words under the signs where there is room, the name of the view on its button, and every choice of vessel,
  wind, weather and time of day in sight. The vessel can also be chosen in the start box. A bar shows the steps of an exercise, and a warning gets an
  amber edge.
- **Layout:** `layout()` still decides every place from measured sizes. New classes: `snug` (620 to 930 px wide) and `small` (up to 760 px). Four
  vessels, with and without an exercise, in and out of full screen, at eight sizes and in four languages: nothing overlaps or runs over its edge.
- **What is simplified:** on a phone in the page, the tape, the small values and the words under the signs are left out; most of them come back in
  full screen, the words do not. The rudder scale runs to the largest angle of the vessel, not to a fixed 35 degrees.

**Changed on 26 December 2026:** in full screen the map stands on the left, above the speed and wind display. Only where there is no room for it there, on a low wide screen, does it stay beside the buttons on the right. While the start box ("Take the wheel") is open, the map is hidden; it appears when the box closes.

### Session 12 (28 December 2026): a ship watched from shore, and a rotor sail

Planned in section 7 of `PLAN_NEW_ENERGY.md`, which also has the measured numbers.

- **She steers herself:** `S.auto` holds who steers, her course, the link and the plan for a lost link; `selfSail()` works her rudder and engine, `hand()`
  gives the steering to the player and back. She avoids only vessels marked `known`. Vessels marked `keep` hold their course and stay up to 2 km away.
- **Shore picture:** the camera on the bridge looks a little higher, so the vessel stays in sight under the message; on an upright phone it also turns towards it.
  Without a link the last picture and the instruments stand still.
- **Hits** are now measured to the side of a ship, not to her middle. The yacht keeps the old rule.
- **Rotor:** `rotorForce()`; Q takes over or gives back, B starts or stops the rotor. The rotor can also be put on the coaster when sailing freely.
- **What is simplified:** no delay on the link, one ship for one person, one simple rule for giving way, and the power to spin the rotor is told but not counted.
  In the picture the rotor turns more slowly than a real one, so that the eye can follow it.
