# Plan: better 2D drawings and a 3D model for every ship

Written on 24 December 2026. Sessions 1 to 9 are built; the notes under the session list say what each one brought. It continues [PLAN_3D_MODELS.md](PLAN_3D_MODELS.md), whose rules still apply.

## 1. What there is now

All 49 ships were looked at in all four views, side by side.

| | Now |
|---|---|
| Ships with a 3D model | 4 of 49: bulk carrier, container ship, tug, sailing yacht |
| Ships without one | 45 |
| Side views | Good on most ships, about 80 to 1,080 shapes each |
| Top views | Fair, about 40 to 240 shapes |
| Front and rear views | Weakest, about 35 to 290 shapes; not touched in the last round |
| 3D code | About 61 kB compressed, inside `app.js` (1,163 kB). Everyone downloads it, also people who never open a model |

### Weak points in 2D

1. **Front and rear views are small.** Most ships fill a quarter of the picture's width or less; the rest is empty sea and sky.
2. **Front views look alike.** Many are the same white house on a different coloured hull.
3. **Platforms are plain boxes.** The semi-submersible, the crane vessel and the jack-up rig have flat columns, decks and crane houses.
4. **Some hull shapes are wrong or borrowed.** The frigate has the blunt bow of a cargo ship. The pilot boat, rescue boat and fire boat share nearly the same long hull.
5. **A few views are almost empty.** Top views of the submarine, tall ship and sailing yacht; front views of the submarine, push boat, floating dock and split hopper barge; the crane vessel's rear view.
6. **The large tanker's side view is plain** beside the container ship and the ferry.

## 2. How the work is done

- **By family, 2D and 3D together.** The 3D model follows the 2D drawing, so a ship's drawing is corrected first and her model is built right after it.
- **One hull builder.** Length, breadth, depth, draught, bow, stern and fullness are settings. Each ship adds only what makes her different.
- **Shared parts.** Deckhouse, funnel, mast, crane, lifeboat, winch, helideck, thruster and lattice leg are made once and reused.
- **3D is loaded only when a model is opened.** The 3D code moves out of `app.js` into its own files, one per family. The offline copy still includes them. If a file cannot load, the 2D drawing stays and a short message says so.

## 3. Rules that stay

- No 3D library, downloaded models, textures or pictures. No real brands or ship names.
- The same parts keep the same numbers, so links, the quiz and the four languages stay valid.
- "Peel away", "Spread apart", picking a part and the highlight work on every model.
- Reduced motion, keyboard, mouse and touch as now. New texts in four languages.
- Sizes and shapes that are not certain are checked against a source first. A detail that cannot be confirmed is left out.

## 4. Limits

| | Limit |
|---|---|
| First page | Must become smaller than today (about 60 kB less after session 1) |
| 2D, all sessions together | 65 kB compressed (40 kB until session 6) |
| 3D, one ship | 5 kB compressed on average (the last three took 5.2 kB each) |
| 3D, all 45 ships | 200 kB compressed, never loaded on the first page |
| Triangles, one ship | 40,000 |
| Time to build a model | 150 ms on a laptop |

If a ship breaks a limit, small details go before smooth shapes.

## 5. Sessions

| # | Family | Ships | Main 2D work |
|---|---|---|---|
| 1 | Groundwork and tankers | crude oil tanker, chemical tanker (2) | Front and rear views of **all** ships drawn closer; tanker decks |
| 2 | Cargo ships | multi-purpose, LNG, LPG, reefer, coaster, heavy-lift (6) | Different houses and bows from the front |
| 3 | High-sided ships | ferry, ro-ro, car carrier, cruise, cattle (5) | Ramps, balconies, deck openings |
| 4 | Offshore support | AHTS, PSV, DSV, ERRV, seismic (5) | Working decks and sterns |
| 5 | Offshore specials | drill ship, pipelay, FPSO, cable ship, research (5) | Towers, reels, process deck |
| 6 | Platforms | jack-up, semi-submersible, crane vessel, wind turbine installation vessel, floating dock (5) | Redraw columns, legs, cranes and decks |
| 7 | Dredging, harbour and rescue | dredger, cutter dredger, split hopper barge, push boat, fire boat, pilot boat, rescue boat (7) | Own hull shapes for the small boats |
| 8 | Navy and ice | frigate, minehunter, icebreaker, aircraft carrier, submarine (5) | Correct frigate bow; submarine views |
| 9 | Small craft and sail | fishing vessel, motor yacht, CTV, fast ferry, tall ship (5) | Rigging and sails; twin hulls from the front |

The four ships that already have a model get their 2D front and rear views in session 1; the sailing yacht's top view goes with session 9.

**Session 1 is the test.** It moves the 3D code, builds the hull builder and makes two ships with it. If two ships cannot stay inside the limits,
the plan is changed before 43 more follow.

**Session 1 built (24 December 2026).** The two tankers stay inside the limits, so the plan stays as it is.
- The first page became about 55 kB lighter; the viewer and one family are fetched when a model is opened.
- The front and rear views of all ships are drawn about 1.8 times larger.
- `m3d/kit.js` is the ship builder. The two tankers together take 5.3 kB, have about 36,000 triangles each and build in about 45 ms.
- The crude oil tanker: 327 m long, fullness 0.82. The chemical tanker: 180 m, fullness 0.78.
- The 2D side and top views of both tankers have more detail.
- New checks: the size and fullness of both ships, and that nothing inside comes through the hull.

**Session 2 built (24 December 2026).** Six cargo ships have a 3D model: the LNG carrier (288 m), the LPG carrier (100 m), the multi-purpose ship (118.55 m), the reefer (150 m), the coaster (88 m) and the heavy-lift ship (217 m). Each has 26,000 to 39,000 triangles. The two new files are 11.4 kB compressed, about 2 kB a ship; the shared parts add 2 kB to the viewer; the first page grows by 9 kB for the drawings. All side and top views have more detail, and five ships have a more detailed front view. Corrected in the drawings: the reefer's containers stand on the hatch covers, the heavy-lift ship's windlass stands on the forecastle, and the LPG carrier's tanks are inside the hull in the front and rear views. The sizes of the models, apart from the multi-purpose ship, are typical ones and not on the page.

**Session 3 built (24 December 2026).** The five high-sided ships have a 3D model: the ferry (200 m), the ro-ro carrier (190 m), the car carrier (200 m), the cruise ship (290 m) and the cattle ship (136 m). These are typical sizes, not those of real ships. Each has 23,000 to 39,000 triangles. The new file is 11.9 kB compressed, about 2.4 kB a ship; the first page grows by about 10 kB, nearly all for the drawings. Corrected in the drawings: the car carrier's stern ramp is on the starboard side in the rear view too, the cruise ship has twelve lifeboats a side from above as in the side view, and the cattle ship's pens cover the length of the open decks.

**Session 4 built (24 December 2026).** The five offshore support ships have a 3D model: the anchor handler (80 m), the platform supply vessel (82 m), the diving support vessel (120 m), the emergency response and rescue vessel (62 m) and the seismic survey ship (92 m). These are typical sizes, not those of real ships. Each has 17,000 to 28,000 triangles. The new file is 12.3 kB compressed, about 2.5 kB a ship; the first page grows by about 6 kB, nearly all for the drawings. Corrected in the drawings: the seismic ship is wider aft from above, as in her rear view, and the rescue vessel's fire monitor stands in the middle of the bow in the front view, as from above.

**Session 5 built (24 December 2026).** The five special offshore ships have a 3D model: the drill ship (230 m), the pipelay vessel (200 m), the FPSO (300 m, with the front part of a shuttle tanker), the cable ship (140 m) and the research ship (90 m). The lengths are the typical ones on the site; the other sizes are typical too, not those of real ships. Each has 21,000 to 40,000 triangles. The new file is 14.3 kB compressed, about 2.9 kB a ship; the first page grows by about 7 kB, nearly all for the drawings. Corrected in the drawings: the FPSO looks to the right, like every other ship, with her turret in the bow and her flag at the stern; the pipelay vessel's reels stand upright in every view, and her crane is on the port side from above, as in the views from ahead and astern; the drill ship has an engine casing with a funnel from above and from astern. No new texts were needed.

**Session 6 built (24 December 2026).** The five platforms have a 3D model: the jack-up rig (hull 70 m), the semi-submersible (pontoons 115 m), the crane vessel (200 m), the wind turbine installation vessel (160 m) and the floating dock (200 m, with a ship of 122 m on the blocks). All sizes are typical ones, not those of real units. Each has 19,000 to 40,000 triangles. Four of the five have no ship's hull, so `models.test.mjs` checks the length and breadth of their main body instead. Corrected in the drawings: the jack-up's legs stand in the same places from the side and from above; the semi-submersible has the same colours in every view, and her cranes and house agree; the crane vessel's two cranes are on the right sides from ahead, and the smaller one points aft from above; the installation vessel's crane stands round a leg from above, and her blades and nacelles are on the right sides from astern; the floating dock has its keel blocks under the ship, shores between the walls and the ship, and a propeller and rudder from astern. No new texts were needed. The drawings have now used about 38 kB. The limit for all nine sessions was 40 kB; it was raised to 65 kB after this session, which leaves about 27 kB for sessions 7 to 9.

**Session 7 built (24 December 2026).** The seven dredging, harbour and rescue ships have a 3D model: the hopper dredger (167 m), the cutter dredger (hull 92 m), the split hopper barge (76 m), the push boat (34 m, with the stern part of a barge of coal), the fireboat (38 m), the pilot boat (18 m) and the rescue boat (17 m). Sizes that the site does not give are typical ones, not those of real ships. Each has 7,000 to 24,000 triangles. The new file is 18.7 kB compressed, about 2.7 kB a ship. The small boats have their own hulls now, in the drawings and in 3D: a bottom in a V shape with a chine for the pilot boat and the rescue boat, and a workboat bow with a bulwark for the fireboat. Corrected in the drawings: the hopper dredger's suction pipe is on the starboard side in every view, and her hopper is as long from above as from the side; the cutter dredger stands on one spud with the other one raised; the split hopper barge's funnel is on the same side in every view; the fireboat has two propellers and rudders, and her tower monitor stands on the centre line; the push boat has three propellers with a steering rudder and two flanking rudders each. No new texts were needed. The drawings have now used about 46 of the 65 kB, which leaves about 19 kB for sessions 8 and 9.

**Session 8 built (25 December 2026).** The five navy and ice ships have a 3D model: the frigate (130 m), the minehunter (55 m), the icebreaker (120 m), the aircraft carrier (flight deck 330 m) and the submarine (68 m). Sizes that the site does not give are typical ones, not those of real ships. Each has 15,000 to 23,000 triangles. The new file is about 17 kB compressed, 3.4 kB a ship. The carrier's flight deck comes off before her side is cut away; the other four have only the cut. Corrected in the drawings: the frigate has a raked bow with the sonar dome under it, a closed mast, and the same greys in every view; the carrier's elevator is aft of the island and on the starboard side in every view, her close-in weapon is on the port side, and from above the landing aircraft comes in along the angled deck; the submarine's sail planes sit on the sail; the icebreaker's hangar, crane and lifeboats stand in the same places from above as from the side. All five have more fine detail. The drawings of this session add about 6 kB to the first page, so about 52 of the 65 kB are used.

**Session 9 built (25 December 2026).** The last five ships have a 3D model: the fishing vessel (24 m), the motor yacht (25 m), the crew transfer vessel (26 m), the fast ferry (100 m) and the tall ship (hull 80 m). Sizes that the site does not give are typical ones, not those of real ships. Each has 10,000 to 21,000 triangles. The new file is about 21 kB compressed, 4.2 kB a ship; all models together take about 186 of the 200 kB. On the tall ship the sails come off before her side is cut away; the other four have only the cut. The code for small boats moved from `harbour.js` to `m3d/boatkit.js`, which both families use. Corrected in the drawings: the tall ship has whole square sails and a round bottom from ahead and astern; both catamarans have slender hulls with a clear tunnel between them; the fast ferry's gearbox stands between the engine and the waterjet, and her evacuation system is at the port side in every view; the fishing vessel's forecastle deck follows the hull. All six, with the sailing yacht's top view, have more detail. The drawings have used about 62 of the 65 kB.

### A session is done when

- every ship in it has a corrected 2D drawing where needed, and a 3D model with all her visible parts numbered
- cargo tanks, holds or engine room can be seen by peeling the hull away, where the 2D drawing shows them
- the checks below pass, and before and after pictures have been compared

## 6. Checks

- `tools/tests/models.test.mjs` for every new model: no broken plates, normals pointing outwards, both sides mirrored where they should be, every number close to its part, triangles and build time.
- New: the model's length matches the length on the ship's page, and every number in the model exists in the 2D drawing.
- New: the first page loads no 3D file; opening a model loads only what it needs; offline still works in the file list.
- 2D: numbers at least 30 units apart, no overlapping labels, phone width in four languages.
- All other tests still pass.
- **Needs a person:** a real phone, and a deck officer or lecturer for the shapes.

## 7. Risks

| Risk | Answer |
|---|---|
| 45 ships that all look the same | Each ship needs at least three features of her own that show from a distance |
| Closer front and rear views move the numbers | Only the frame changes; the drawing's own coordinates stay |
| Wide ships do not fit a closer frame | The frame is set per ship; the aircraft carrier and platforms stay wide |
| Moving the 3D code breaks the four existing ships or the four structure models | Done first, with all eight compared before and after |
| Too much for one go | Every session can be published on its own, and the plan can stop after any of them |

## 8. Order

Session 1 must come first. Sessions 2 to 9 do not depend on each other. The suggested order puts the best-known ships early.
A shorter version is sessions 1, 2, 3, 6 and 8: 23 more ships, and the plainest drawings improved.

## 9. After the plan: the finish of the 2D drawings (26 December 2026)

A review of all side, top, front and rear views found flat surfaces, bare holds and roofs, hidden names on the sterns, and mistakes: on twelve ships the propeller stood on top of the engine room. `tools/drawings/polish.py` corrects these and gives all ships the same light. It added 40 kB to the compressed app file, on top of the 65 kB of section 2.
The hulls seen from ahead and astern shared one simple shape. They now show the ship's own bow and stern: `tools/drawings/sections.mjs` cuts eleven cross-sections from each 3D hull (six forward, five aft) and `polish.py` draws them in front of each other. 38 ships have them (the hopper barge only astern), and twelve bulbs got their true, tall shape. This added about 34 kB.
The outline stays the widest section, so the numbers did not have to move. Without sections: the two catamarans, the sailing yacht, the platforms and barges, the submarine, the hopper barge from ahead (it is drawn open) and the wind turbine ship (a box by nature).
