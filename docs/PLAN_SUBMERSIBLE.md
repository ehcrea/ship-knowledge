# Plan: an exploration submersible and the ocean below

Written on 26 December 2026. Session 1 (the vehicle in 2D and 3D, with her page), session 2 (the lesson on diving, with the depth lab), session 3 (the ocean below, with the animals), session 4 (the dive: the place, the craft and her steering) and session 5 (life and exercises, 28 December 2026) are built. It adds one vehicle, two lessons and a dive in "Set sail!".
The rules of [PLAN_SHIPS_2D_3D.md](PLAN_SHIPS_2D_3D.md) and [PLAN_SET_SAIL.md](PLAN_SET_SAIL.md) still apply.

## 1. Why

| | On the site now |
|---|---|
| Navy submarine | Yes: 2D, 3D, 13 parts |
| Oceanographic research ship | Yes: 2D, 3D |
| Small manned submersible | No |
| Thermocline, salinity, plankton, hydrothermal vents | Not mentioned at all |
| Sea animals | A whale, once, as something to keep away from |

Pressure and Archimedes' principle are covered for ships that float. How a vessel goes down, hangs still and comes up again is not.

**The word:** a *submarine* can look after itself for weeks; a *submersible* is small and needs a mother ship. The page explains this in its first
sentence, and both words lead to it in the search.

## 2. Decisions, with the default used if you don't mind

| Question | Default |
|---|---|
| Whose design? | Our own. The photo shows the type (clear sphere, two side floats, yellow panels); no brand, name or copied shape |
| How deep may she go? | 300 m, a common rating for three-person craft of this type |
| Where does the dive take place? | A made-up warm-water reef, wall and small wreck, 5 to 120 m deep. No real place |
| Deep animals and hot vents? | In the ocean lesson only, because this craft cannot go there |
| A new menu tab for the dive? | No: a choice inside "Set sail!", as the menu already has enough tabs |
| The wreck | An old cargo ship sunk on purpose as an artificial reef. No accident, no victims |

## 3. The vehicle (session 1)

Our own design; the sizes are typical ones, not those of a real craft:

| | |
|---|---|
| Crew | 1 pilot and 2 passengers |
| Length × width × height | about 4.6 × 2.9 × 2.5 m |
| Weight in air | about 8 t |
| Clear sphere | about 2.1 m across outside; the air inside stays at normal pressure |
| Greatest depth | 300 m |
| Speed | about 3 knots |
| Dive | about 8 hours, plus 96 hours of reserve air |

**Parts, numbered:** clear sphere · hatch · pilot's seat and controls · side floats with ballast tanks · trim tank · batteries · main thrusters ·
vertical and side thrusters · drop weight · oxygen bottles · CO₂ absorber · robot arm · sample basket · lights and cameras · sonar and underwater
telephone · lifting point. Parts that cannot be shown clearly are left out.

- **2D:** side, top, front and rear, with the same shading as the ships. She is small, so she fills the picture, with a diver beside her for scale.
- **3D:** in a family file of her own (`m3d/dive.js`), loaded only when opened. "Peel away" takes off panels, then floats, then the sphere.
- **New for the 3D viewer:** a see-through sphere with a soft shine. The viewer has no such material, so this is tried first.
- She becomes vessel 50. The number 49 stands in the front page, search texts, README and four languages and changes everywhere.

## 4. Lesson "How a submersible dives" (session 2)

| Step | What it shows |
|---|---|
| 1. Floating | Air in the ballast tanks holds her up beside the mother ship |
| 2. Going down | Water fills the tanks. They stay full and open below, so they need not be strong |
| 3. Hanging still | The trim tank takes in or pushes out a little water until she weighs what the water she displaces weighs |
| 4. Pressure | About 1 bar more every 10 m. Why a sphere is the best shape |
| 5. Breathing | Oxygen is added and CO₂ is absorbed, at normal pressure. So there is no decompression, unlike for a diver |
| 6. Coming up, always | Thrusters, blowing the tanks, dropping the weight: several ways that do not depend on each other |

**Depth lab:** a slider from 0 to 300 m and one for the trim water. It shows pressure, force on the sphere, light left, colours left, and whether she
sinks, hangs or rises.

**Worked example, already calculated:** at 300 m the water adds 1,025 × 9.81 × 300 = 3.02 MPa, about 30 bar. On the cross-section of a 2.1 m sphere
(3.46 m²) that is 10.4 MN, the weight of about 1,065 t.
A second one: going from fresh to salt water, her lift grows by 2.5%, about 200 kg on 8 t. That is why she trims again in each sea.

## 5. Lesson "The ocean below" (session 3)

| Step | What it shows |
|---|---|
| 1. Light | Sunlit zone to 200 m, twilight zone to 1,000 m, midnight zone to 4,000 m. Red goes first |
| 2. Warm and cold | The thermocline, and 0 to 4 °C in the deep ocean |
| 3. Salt | About 35 g in a kilogram; salt and cold make water heavy and drive the slow deep currents |
| 4. Sound | About 1,500 m/s, and the layer near 1,000 m that carries it far |
| 5. The seabed | Shelf, slope, plain, seamount, ridge and trench |
| 6. Life without the sun | Hydrothermal vents, found in 1977, where bacteria live on chemicals |
| 7. How we know | Sonar, floats, water samples, ROVs. 28.7% of the seabed was mapped in detail in April 2026 |

**Explorer:** a tall picture of the sea to scroll or step through, with eight animals at their depths. A click tells what each one is and how it
lives there. Planned: reef fish, green turtle, reef manta ray, jellyfish, lanternfish (up each night, down each day), cold-water coral, anglerfish,
tube worms.

About 14 new glossary words, for example thermocline, salinity, plankton, buoyancy control, continental shelf, seamount and bioluminescence.

## 6. The dive (sessions 4 and 5)

About 15 minutes, calm, with no score, timer or lives. Air and battery are shown as instruments but never run out: at a low level the mother ship
asks her to come up.

**Session 4, the place and the craft**
- The game's code (about 97 kB compressed) now loads on the first page for everyone. It moves to its own file, loaded when the tab opens. This pays
  for much of what this plan adds. The game must work exactly as before.
- The dive is a second file with its own small scene. The bay stays untouched: it is only about 16 m deep and its boats stay on the surface.
- Water that turns blue-green and dim with depth, colours that come back in her lamps, drifting specks, light rays near the surface.
- Physics: weight against lift, trim, thrusters in all directions, drag, a gentle current and the seabed.
- Controls: keyboard, touch and gamepad, with separate up and down. Instruments: depth, height above the seabed, heading, speed, trim, sonar picture.

**Built in session 4.** The games are `game/sail.js` and `game/dive.js`; the page only holds `tools/game/loader.js` with the names of the exercises. The dive
takes her shape from the 3D model on her page and its tools from the sailing game (`kit`), so it adds about 23 kB. World and forces: `seabed`, `solid`, `step` in
`tools/game/dive.js`. Two helpers are on at the start: "Keep depth" (the thrusters hold the depth where the pilot lets go) and "Trim help" (the crew sets the trim water).
Two things are kinder than in real life: red light fades more slowly, so that she keeps some yellow, and the battery never falls below 12%.
Not tried yet: a real phone and a real game controller.

**Session 5, life and exercises**
- Reef, wall, sand, wreck; a school of fish, turtle, manta ray, jellyfish, sea fans. They keep their distance and nothing attacks.
- Five exercises: **1** dive and hang still at 15 m · **2** follow the reef wall without touching it · **3** look at the wreck with the lamps ·
  **4** take a water sample below the thermocline · **5** film the turtle from a distance, come up slowly and meet the mother ship.
- "Show me" for each, as in the other exercises. Links to and from both lessons.
- If she touches the reef, she stops, and one sentence says why corals must not be touched.

**Built in session 5.** Everything is in `tools/game/dive.js`: the animals in `LIFE`, `SCHOOLS`, `JELLY` and `roam`, the exercises in `EX`, their words in `exWords`,
"Show me" in `PILOT`. The addresses are `#sail/dive/hang`, `wall`, `wreck`, `sample` and `film`. The dive's file grew from about 23 to 33 kB compressed.
- The turtle swims at about 0.5 m/s, as measured on green turtles ([MEPS 2009](https://int-res.com/abstracts/meps/v386/p275-286)); her size follows
  [NOAA](https://www.fisheries.noaa.gov/species/green-turtle), and the manta's follows the [Manta Trust](https://mantatrust.org/mobula-alfredi).
- Water bottles go down open at both ends and are closed at the chosen depth ([NOAA Ocean Exploration](https://oceanexplorer.noaa.gov/expedition-feature/okeanos-ex2101-features-ctd/)).
- The 8 to 20 m for filming, and the distance at which an animal swims aside, are choices of the game. No source gave one figure, so the texts do not call it a rule.
- Not tried yet: a real phone, a real game controller, and a check of the translations by native speakers.

## 7. Limits

An earlier lesson added about 27 kB to the first page, so the numbers are based on that.

| Compressed | Limit |
|---|---|
| Vehicle, 2D and texts | 10 kB |
| Vehicle, 3D | 6 kB, loaded on demand |
| Each lesson with drawings, questions and four languages | 32 kB |
| Dive scene | 45 kB, loaded on demand |
| First page after all sessions | Not larger than today (1,562 kB for `app.js`) |
| 3D model | 40,000 triangles, 150 ms |
| Dive scene | 30 pictures a second or better on a normal phone; the picture gets simpler by itself if it is slower |

## 8. Facts

**Checked on 26 December 2026**
- Ocean zones at 200, 1,000 and 4,000 m: [NOAA](https://noaa.gov/jetstream/ocean/layers-of-ocean)
- Three-person craft with a 300 m rating, 96 hours of life support: [a maker's pages](https://www.uboatworx.com/model/supersub)
- Drop weights, trim tanks and open ballast tanks: [Submersible, Wikipedia](https://en.wikipedia.org/wiki/Submersible)
- Sound: about 1,500 m/s, slowest near 1,000 m: [DOSITS](https://dosits.org/tutorials/science/tutorial-speed)
- Vents found in 1977: [WHOI](https://www.whoi.edu/feature/history-hydrothermal-vents/discovery/1977.html); water over 370 °C: [NOAA](https://oceanservice.noaa.gov/facts/vents.html)
- 28.7% of the seabed mapped: [Seabed 2030](https://seabed2030.org/2026/04/20/global-seabed-mapping-reaches-new-milestone-as-five-million-square-kilometres-added-in-a-year/)
- Deep-sea anglerfish, 300 to 4,000 m: [MBARI](https://www.mbari.org/?p=83342)
- Reef manta ray, deepest known dive 672 m: [Lassauce and others, 2020](https://research.mantatrust.org/lassauce-et-al-2020)
- Cold-water coral, 39 to 3,380 m; Røst Reef at 300 to 400 m: [Wikipedia](https://en.wikipedia.org/wiki/Lophelia)

- How fast each colour of light fades in the clearest sea water: Smith and Baker, Applied Optics 20 (1981), table 1. 1% of red light is left at about 13 m, 1% of blue at about 260 m
- Oxygen: 28.3 litres an hour for each person, 18 to 23% in the cabin, at most 0.5% CO₂: [comparison of standards, 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11499119/)
- Not confirmed: how much a craft of this size can trim (the lab calls its 300 litres an example) and how the oxygen supply is controlled (left out)

**Checked for session 3**
- The thermocline has no fixed depth. The lesson says so, and says only that it ends near 1,000 m in much of the ocean: [NOAA](https://oceanservice.noaa.gov/facts/thermocline.html)
- Most vents lie at about 2,100 m: [NOAA fact sheet](https://oceanexplorer.noaa.gov/edu/materials/hydrothermal-vents-fact-sheet.pdf)
- Average salt content, 35 g in a kilogram: [NOAA](https://oceanservice.noaa.gov/facts/whysalty.html)
- Not confirmed: the greatest depth of a green turtle. The lesson gives only what one study measured near a nesting beach (44 m)

What cannot be confirmed is left out.

## 9. Sessions

| # | Result | Size of the work |
|---|---|---|
| 1 | The submersible in 2D and 3D, with her own page | Medium |
| 2 | Lesson "How a submersible dives", with the depth lab | Medium |
| 3 | Lesson "The ocean below", with the animals | Medium |
| 4 | The game loads on demand; the dive site, water and steering work | Large |
| 5 | Sea life and five exercises | Large |

Each session can go live on its own. After session 3 the subject is complete without the game, so that is a good moment to decide again.

**Session 4 is the test for the dive.** If it does not run well on a phone, or steering up and down is not pleasant, sessions 4 and 5 are changed or
dropped before any animals are built.

## 10. Checks

- All 21 existing test files, plus three new ones: diving (pressure, lift and lab), ocean (depths and zones), dive game (physics, exercises, "Show me").
- The model test covers the new vehicle, including that every 3D number exists in 2D.
- Looked at on a wide screen and at phone size, in four languages, with reduced motion as well.
- The first page loads neither the game nor the dive; both are in the list of files saved for offline use.
- Worth asking for: a submersible pilot or marine biologist for the two lessons, and native speakers for the texts.
