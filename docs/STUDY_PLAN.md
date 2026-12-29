# Study plan: high school first, then bachelor level

Written 8 December 2026. It starts from the rating of that day:

| Audience | Score |
| --- | --- |
| Hobbyists | 9/10 |
| High school | 8/10 |
| Bachelor | 6/10 |

The order is fixed: phase 1 closes the high school gaps, and phase 2 the bachelor gaps. Each item is built in `tools/drawings/study.py` (the study layer), translated into TR, NL and DE, tested on a phone, then committed, deployed and republished.

## Phase 1: high school (target 9/10)

The gaps:
- Lessons end without the reader checking what they understood.
- The labs use words like displacement and bending moment with no gentle lead-in.
- Nothing ties a lesson to the physics students already learn at school.
- A teacher has nothing to hand out.

| # | Feature | What it is | Done when |
| --- | --- | --- | --- |
| 1.1 | **Check yourself** | Three multiple-choice questions at the end of each of the 23 lessons. A click on an answer says right or wrong and why, then shows a score ("2 of 3") and a "Try again" button. The questions come only from the lesson text. | 69 questions, every lesson |
| 1.2 | **Links to school physics** | One box on each technical lesson that names the school topic behind it, such as Archimedes' principle, moments, density, Newton's third law, pressure or corrosion as chemistry, in one or two sentences. | About 12 lessons |
| 1.3 | **Before you start** | A short lead-in above each lab that explains the key words with an everyday picture. For example: a seesaw for GZ, a plank on two people's shoulders for bending. | Both labs |
| 1.4 | **Print a worksheet** | A button that prints the lesson steps, the check-yourself questions with answer lines, and the answers on a separate page for the teacher. | Every lesson |

Phase 1 was built on 8 December 2026, in `tools/drawings/study_hs.py`. All four items are done: 69 questions, 12 physics links, key words for both labs, and the worksheet.

## Phase 2: bachelor level (target 8/10)

The gaps:
- Theory is explained but not derived.
- Whole subjects are missing.
- There is too little practice and no exam-like test.

| # | Feature | What it is |
| --- | --- | --- |
| 2.1 | **Formula sheet** | One page of every formula used on the site: hydrostatics, stability, free surface, load line and FWA, strength, stowage. Each formula comes with its symbols and units, a short derivation and a link to the lesson and examples that use it. |
| 2.2 | **Exam mode** | A timed test of 10 questions drawn at random from all the worked example generators (and, from 2.3 on, the new ones), marked at the end, with the worked solution of every question. |
| 2.3 | **30 more worked examples** | These cover: <ul><li>Inclining experiment.</li><li>Free surface correction from tank dimensions.</li><li>KG after loading and discharging several weights.</li><li>Heel from a transverse shift.</li><li>Trim with MCTC: change of trim and new draughts fore and aft.</li><li>Draught survey.</li><li>GZ from KN cross curves.</li><li>IMO intact stability criteria (areas under the GZ curve, GZ at 30°, angle of maximum GZ, GM).</li><li>Shear force and bending moment from a simple load case.</li><li>Section modulus and deck stress.</li></ul> |
| 2.4 | **Hydrostatics lesson and lab** | A ship-shaped hull (not a box). Change the draught and see the displacement, TPC, KB, BM, KM, LCB and MCTC change, drawn as hydrostatic curves. Includes the derivation of BM = I/∇. |
| 2.5 | **Resistance and propulsion lesson and lab** | Friction and wave resistance, the Froude number and the ITTC-57 friction line. Effective power against speed, and why power rises roughly with the cube of speed (slow steaming). |
| 2.6 | **Damage stability basics** | A lesson on lost buoyancy against added weight, the permeability of a flooded compartment, and why the bulkheads are where they are. One worked example. |
| 2.7 | **Progress tracking** | The device remembers which lessons, checks and examples are done, and shows a tick on each lesson card. Nothing is sent anywhere. |

Phase 2 so far: 2.1 (formula sheet) and 2.2 (exam mode) were built on 14 December 2026, as the Study tab, in `tools/drawings/study_bsc.py`. Exam mode draws from every worked example generator, so the examples of 2.3 join it as soon as they are added.

2.3 was built on 14 December 2026, in `tools/drawings/study_ex2.py`: 30 new examples, so 44 in all (15 on stability, 10 on load lines, 5 on cargo, 6 on hogging and sagging, 4 on stowage and 4 on tank cargo). They cover every topic in the list above except the angle of maximum GZ, which needs a whole GZ curve and fits better in the hydrostatics lab of 2.4. A lesson shows its first four examples, with a button for the rest. Draught answers are checked to within 2 mm (or 1 cm for the barge), not to 1%, which would let a wrong draught through.

2.4 was built on 23 December 2026: the lesson "The hull under water" (`tools/drawings/lesson_hydro.py`) and its lab (`tools/drawings/study_hydro.py`).

- **Hull:** 180 m × 32 m × 18 m, given by one formula for the half-breadth, with a fuller stern above the water. Its block coefficient is 0.77 to 0.84. It is not a real ship, and the lab says so.
- **Curves:** displacement, TPC, MCTC, KB, BM, KM and LCB against the draught, from Simpson's rule over 60 slices. A table sets them beside a box of the same size.
- **Angle of maximum GZ:** the whole hull is heeled at constant displacement in steps of 3°, without a change of trim. The height of G is a slider.
- **BM = I/∇:** in the lesson, in five steps with live numbers in the lab, and on the formula sheet.
- **Also added:** five worked examples (49 in all), five entries on the formula sheet, three questions, key words and sources.
- **Checked:** `tools/tests/hydro.test.mjs` compares the sums with exact answers for a box, and the hull's values with each other.

2.5 was built on 23 December 2026: the lesson "Resistance and power" (`tools/drawings/lesson_resist.py`) and its lab (`tools/drawings/study_resist.py`).

2.6 was built on 23 December 2026: the lesson "Damage stability" (`tools/drawings/lesson_damage.py`) and its worked example (`tools/drawings/study_damage.py`): the new GM of a flooded box-shaped ship by lost buoyancy. `tools/tests/damage.test.mjs` works out the figures of the lesson a second way.

- **Method:** Holtrop and Mennen (1982), with the ITTC-57 friction line, for three ships of typical size: a 180 m bulk carrier, a 300 m container ship and an 85 m coaster.
- **Lab:** sliders for the speed, the fouling of the hull and the length of the voyage. It shows the ship with her own waves (the length to scale), the resistance in four parts, the power against speed beside an exact cube, and a table that compares with sailing 10% slower.
- **Limits, also stated in the lab:** calm deep water, fixed propulsive efficiency and fuel rate, main engine only.
- **Also added:** five worked examples (54 in all), a formula sheet section with four entries, three questions, key words and sources.
- **Checked:** `tools/tests/resist.test.mjs` compares the method with the example ship printed in the paper, and the numbers in the lesson with the lab.

2.7 was built on 23 December 2026, in `tools/drawings/study_prog.py`. It is the last step of phase 2.

- **Where it is kept:** in the visitor's own browser (`localStorage`, `sk-progress`). Nothing is sent anywhere. The About page says so, and "Clear my progress" removes it.
- **When a lesson is ticked off:** every step was on screen for a second and a half, and every question was answered right. Worked examples count apart, when right before their solution was opened.
- **Where it shows:** a tick on the lesson cards, a line above the lessons, a note under each lesson's questions, and the page "My progress" in the Study tab, with the best and last exam mark.
- **Order matters:** progress is kept by the number of a step, question or example, so add new ones at the end of their list.
- **Checked:** `tools/tests/progress.test.mjs` ticks off every lesson and example, and tries two open tabs, damaged data and a browser that refuses to store.

## Content review, 23 December 2026

All English content was read again after phase 2. Scores: hobbyists 9, high school 9, bachelor 7.5 (on 8 December: 9, 8 and 6). The Turkish, Dutch and German texts were not reviewed.

Fixed after the review:

- **Outdated facts:** the largest cruise ships, car carriers, dredgers and crane vessels, membrane tanks and dual-fuel engines on LNG carriers, electromagnetic catapults, manure on cattle ships, superyachts.
- **Removed:** the claim that a frigate stops from 30 knots within 1.5 ship lengths. No reliable source was found.
- **Rules made exact:** the crossing rule is for power-driven ships, ships of 50 m or more carry a second masthead light, the WNA mark is for ships up to 100 m long.
- **Sources:** every ship page, structure page and lesson now names its main rules or books (`SRC` and `PAGE_SRC` in `tools/drawings/study.py`).
- **Glossary:** 14 more words, with the new topics "Stability" and "Mooring and anchoring".
- **Privacy:** the fonts come from the site itself (`fonts/`), so nothing is asked from Google.

## Phase 3: more subjects

| Step | What | State |
|---|---|---|
| 3.1 | Lesson "Ships and the environment": MARPOL, waste, ballast water, sulphur, new fuels, CO₂ | Built 24 December 2026 |
| 3.2 | Worked examples for anchoring, turning and propulsion | Built 24 December 2026 |
| 3.3 | Lesson on tides and passage planning, with squat | Built 24 December 2026 |
| 3.4 | Lesson on how a ship moves in waves: the ideas and the simple formulas only | Built 24 December 2026 |
| 3.5 | Cavitation and fatigue, added to the lessons on propulsion and on hogging and sagging | Built 25 December 2026 |

3.1 is `tools/drawings/lesson_environment.py`, with two worked examples in `study_environment.py` (CO₂ per tonne-mile, and the tank for another fuel), three formulas, three questions and four glossary words.

- **Checked online:** the sulphur limits, the ballast water date, the waste distances, the CO₂ and energy per tonne of oil, LNG and methanol, and the rating rules. The energy and density of ammonia and hydrogen, and the density of the other fuels, come from general tables.
- **Goes out of date:** the emission control areas grow, and the world rule on a price for CO₂ (the IMO Net-Zero Framework) was not adopted by December 2026. The lesson does not mention that rule. Look at both once a year.
- **Test:** `tools/tests/environment.test.mjs`.

3.2 is `tools/drawings/study_handling.py`: nine worked examples (66 in all), seven formulas and key words on the three lessons.

- **Anchoring:** how many shackles, the chain that hangs free (catenary), the swinging circle.
- **Turning:** the wheel-over point, the rate of turn, the width needed in a bend.
- **Propulsion:** slip, torque in the shaft, thrust and the ideal efficiency.
- **Test:** `tools/tests/handling.test.mjs` works out every answer a second way, for the textbook numbers and 400 random sets each.

3.3 is `tools/drawings/lesson_tides.py`: six steps that follow one ship through one tide, with four worked examples in `study_tides.py` (70 in all), four formulas, three questions and four glossary words.

- **Worked examples:** the height of the tide, squat and under-keel clearance, the earliest time to pass, the course to steer across a current.
- **Checked online:** the short squat formulas of Barrass, the four stages of the IMO guidelines, chart datum and the times between high waters.
- **Simplified:** the tide is one cosine wave, and the squat formulas are rough and on the safe side. The lesson says so.
- **Test:** `tools/tests/tides.test.mjs`.

3.4 is `tools/drawings/lesson_motions.py`: six steps that follow one ship and one wave, with five worked examples in `study_motions.py` (75 in all), four formulas, three questions and four glossary words.

- **Worked examples:** length of a wave, the roll period, how often she meets the waves, the speed at which waves and roll are in step, acceleration at the bow.
- **Checked online:** the IMO formula for the period of encounter (MSC.1/Circ.1228) and the speed of waves in deep water, both through search summaries. The circular itself could not be read here.
- **Simplified:** the roll period uses 0.8 × B ÷ √GM. The IMO stability code has a more exact number that depends on length, breadth and draught.
- **Test:** `tools/tests/motions.test.mjs`.

3.5 adds two steps to each of two lessons. It is the last step of phase 3. The steps are in `tools/drawings/lesson_cavitation.py` (steps 5 and 6 of "Propulsion and steering") and `lesson_hogsag.py` (steps 5 and 6 of "Hogging and sagging"). There are four worked examples in `study_cavfat.py` (79 in all), four formulas, two questions and two glossary words.

- **Worked examples:** the cavitation number, the blade area by Keller's formula, the life of a welded joint, the damage of a year's waves by Miner's rule.
- **Checked online:** the design life of 25 years in North Atlantic waves, Miner's rule, the fatigue class at 2 million cycles with slope 3, and the vapour pressure of about 1.7 kPa, all through search summaries. Keller's formula comes from general knowledge and still has to be compared with a textbook.
- **Simplified:** the life of a weld follows one straight line, which is on the safe side for small stress ranges. The 80 million waves assume 85% of the time at sea and one wave every 8 seconds.
- **Test:** `tools/tests/cavfat.test.mjs`.

## Added after the plan: cathodic protection and degaussing

Built 25 December 2026, at the user's request. "Rust, paint and anodes" has three more steps (a battery in sea water, impressed current, the protection potential), and there is a new lesson of five steps, "A ship's magnetic field". There are five worked examples in `tools/drawings/study_protect.py` (84 in all), five formulas, five questions, key words, four glossary words and four sources.

- **Read in the source:** the protection potentials, current densities, paint damage, anode formula and capacities, shaft grounding, the ban on impressed current in ballast tanks and stray current, all in the ABS Guidance Notes on Cathodic Protection of Ships (2017). The coils come from the Federation of American Scientists page of 1998, and the Earth's field, deperming and the range from Wikipedia.
- **From general knowledge:** the potential of bare steel (about -0.65 V), the correction of the compass, the L coil's name, and the formulas for the field of a coil and far from a ship. The book by J. J. Holmes is named as a source but was not read.
- **Simplified:** a ship's coil is taken as a flat circle without steel, and the field falls with the third power of the distance only from about one ship length away. No figures of real naval ships are given.
- **Test:** `tools/tests/protect.test.mjs`.

## Added after the plan: fairer check questions

Built 25 December 2026, after a review of the content that day (hobbyists 9, high school 8.5, bachelor 8 out of 10; the review was made by Claude, not by an independent expert).

- **The problem:** in 64 of the 98 check questions the right answer was the longest one, where chance would give about 33. Some wrong answers were silly.
- **The change:** 149 answers in 72 questions are new. Wrong answers are now common mistakes, close to the right one in length. The questions, their order and the explanations are the same, so saved progress stays valid.
- **Test:** `tools/tests/questions.test.mjs` checks this in all four languages.
- **Still open from the review:** a check by a lecturer, a deck officer and native speakers. More rules of the road and lessons on navigation, the engine, firefighting and distress calls were added next, see below.

## Added after the plan: more rules of the road

Built 25 December 2026, from the same review. "Lights and rules of the road" went from four steps to nine: the steady bearing, who gives way to whom, a narrow channel, whistle signals, and fog. Below the steps there is a new practice block, "What would you do?", with twelve situations seen from above. There are three more check questions (101 in all), six key words and two more sources.

- **Read in the source:** Rules 5 to 19, 25 to 30, 34 and 35 in the text of COLREGs 1972 on Wikisource. That copy is not backed by a scan of the official text, and the page of the US Coast Guard could not be opened, so the wording still has to be compared with an official edition.
- **Simplified:** only the common cases are shown. Left out are two sailing vessels meeting (Rule 12), traffic separation schemes (Rule 10), the signals for overtaking in a narrow channel, the lights by ship length, the gong of ships of 100 m or more, and most exceptions. Local rules in ports and rivers can differ.
- **Test:** `tools/tests/road.test.mjs` works out from the drawn positions, courses and speeds whether the ships would collide and who gives way, and compares that with the marked answer.
- **Still open:** a deck officer should read the steps and the twelve situations; native speakers should read the terms.

## Added after the plan: finding the way at sea

Built 25 December 2026, from the same review. A new lesson of eight steps: latitude and longitude, the chart, compass and true course, dead reckoning, bearings, radar, satellites, and checking one against the other. With five worked examples (89 in all), four formulas, four check questions (105 in all), five key words, four glossary words (120 in all) and four sources.

- **Checked online:** three position lines and the triangle they make, variation, deviation and their signs, and the horizon with normal refraction (3.86 times the root of the height, in km), all on Wikipedia. For GPS the lesson says "most of the time within about 10 metres"; a search summary of gps.gov gives a limit of 8 m for 95% of the time, but the standard itself could not be opened.
- **From general knowledge:** the colours and signs on the chart, the limits of radar, jamming and spoofing, and doubling the angle on the bow. Bowditch, IMO Resolution MSC.192(79) and INT 1 are named as sources but were not read.
- **Simplified:** the chart is made up, and the angles between the three norths are drawn larger than they are. Distances are worked out on a flat sea. Left out are great circle sailing, position lines from stars and Sun, running fixes in a current, and the settings of ECDIS.
- **Test:** `tools/tests/navigation.test.mjs`.
- **Still open:** a deck officer or teacher should read the lesson; native speakers should read the terms, above all the Turkish and German names for variation, deviation and dead reckoning.

## Added after the plan: how a ship's engine works

Built 25 December 2026, from the same review. A new lesson of nine steps on the large two-stroke diesel: engine to propeller, inside one cylinder, compression, the power stroke, changing the air and the turbocharger, fuel, where the heat goes, starting and going astern, and what the engineers watch. With five worked examples (94 in all), four formulas, four check questions (109 in all), five key words, three glossary words (123 in all) and three sources.

- **Checked online, in search summaries only:** an efficiency of about 50%, with the exhaust as the largest loss; how the air sweeps the cylinder and what the crosshead does; heating heavy fuel to 140 to 155 °C for injection; a mean effective pressure of about 20 bar; at least twelve starts for a reversible engine (IACS UR M61); slowing down on an oil mist alarm.
- **From general knowledge:** the pressures of about 4 and 160 bar, starting air at about 30 bar (also used elsewhere on the site), the fuel path, the cooling circuits, and what a hot cylinder can mean. Taylor, SOLAS II-1 and UR M61 are named as sources but were not read in full.
- **Simplified:** the cylinder is drawn wider than it is, the pressure curve is worked out from simple formulas, and the parts of the heat are not exact. Left out are four-stroke engines, gas and methanol injection, cylinder oil, waste heat systems and electric propulsion.
- **Test:** `tools/tests/engine.test.mjs`.
- **Still open:** a marine engineer or teacher should read the lesson; native speakers should read the terms, above all crosshead, scavenging and mean effective pressure.

## Added after the plan: fighting a fire on board

Built 25 December 2026, from the same review. A new lesson of nine steps: what a fire needs, how it starts and spreads, fire walls, how it is found, the first minutes, what puts out what, the fire team, CO₂, and the danger of the water itself. With five worked examples (99 in all), four formulas, four check questions (113 in all), five key words, three glossary words in a new group "Fire safety" (126 in all) and three sources.

- **Checked online, in search summaries only:** CO₂ for 40% of the engine room at 0.56 m³/kg, with 85% of it in 2 minutes (FSS Code, chapter 5); the A-60 test (945 °C after 60 minutes, at most 140 °C warmer on average); 0.27 N/mm² at the hydrants and nozzles up to 19 mm; 1,200 litres of air or 30 minutes; more than half of ship fires starting in the engine room, mostly oil on a hot surface; the liner that capsized in New York in 1942.
- **From general knowledge:** the table of what puts out what, the order of the first minutes, smoke killing more people than flames, how fast CO₂ kills, and keeping the space shut for many hours. No source gave a fixed number of hours. SOLAS II-2, the FSS Code and MGN 354 are named as sources but were not read in full.
- **Simplified:** the order of the first minutes differs from ship to ship. Left out are fixed water mist and sprinklers, foam on tankers, fires in containers and batteries, fire pumps, drills and shore help.
- **Test:** `tools/tests/fire.test.mjs`.
- **Still open:** a ship's officer or fire instructor should read the lesson; native speakers should read the terms, above all boundary cooling, fire damper and re-ignition.

## Added after the plan: calling for help at sea

Built 26 December 2026, the last topic from the same review. A new lesson of nine steps: VHF and the horizon, Mayday, Pan-Pan and Sécurité, the red button, what to say, the four sea areas, the emergency beacon, the radar transponder, who comes to help, and false alarms. With five worked examples (104 in all), four formulas, four check questions (117 in all), five key words, four glossary words (130 in all) and three sources.

- **Checked online, in search summaries only:** the order of the spoken call and holding the button for 3 to 5 seconds, depending on the radio; the beacon's 48 hours; the transponder's 12 dots, 1 m height and 5 miles; the range formula with 2.2; the first two legs of an expanding square; cancelling a false DSC alert on channel 16, and reporting a beacon's false alarm to a rescue centre; the sleeping operator of 1912.
- **From general knowledge:** what the four sea areas mean and the reach of about 30 and 150 miles, the duty to help (SOLAS V/33), most alerts being false, satellites over the poles for A4, the beacon's power of 5 W, and a raft drifting at about 4% of the wind speed. The searches gave no source for these. SOLAS IV, the IAMSAR Manual and ITU-R M.628 are named as sources but were not read in full.
- **Simplified:** the exact words of the call differ a little from country to country (call sign and MMSI are left out), and which satellites count for A3 depends on the ship's equipment. Left out are Mayday Relay, NAVTEX, flares, hoisting by helicopter and personal beacons.
- **Test:** `tools/tests/radio.test.mjs`.
- **Still open:** a radio instructor or deck officer should read the lesson; native speakers should read the terms, above all emergency beacon, sea areas and medium wave.

## Added after the plan: how a propeller works

Built 26 December 2026, asked for by the site's owner. A new lesson of eight steps: a screw in wood and in water, pitch and slip, the blade as a wing, the twist, large and slow, fixed and adjustable blades, propeller walk, and nozzles, turning thrusters and waterjets. With a lab (choose pitch, turns and what holds the ship back; it finds her speed, the slip, the angle of the water on the blade, thrust, power and efficiency), five worked examples (109 in all), two groups of formulas, four check questions (121 in all), five key words and four glossary words (134 in all).

- **Checked online:** the lab's polynomials were written down from memory, because the pages read did not hold the table. They match published values for a propeller with four blades to within the rounding (Helma 2020, J. Mar. Sci. Eng. 8(3) 211, read partly through a summary), and two others with three and five blades. Search summaries only: propeller walk, about 30% more pull with a nozzle and its loss above about 10 knots, and the size and weight of the largest propellers.
- **From general knowledge:** the blade as a wing, what adjustable blades are used for, and waterjets for fast boats. Oosterveld and van Oossanen (1975) is named as a source but was not read in full.
- **Simplified:** the lab keeps the wake fraction (0.30) and thrust deduction (0.20) the same at every speed, also in the headwind, where 30% more resistance is an example value. It leaves out cavitation and the propeller's scale effect. The angle of the water leaves out the flow that the propeller itself causes. Propeller walk is described for the usual right-handed propeller; its causes are still debated.
- **Test:** `tools/tests/propeller.test.mjs`.
- **Still open:** a naval architect or lecturer should check the lab; native speakers should read the terms, above all pitch, propeller walk and turning thruster.

## Added after the plan: enclosed spaces

Built 26 December 2026, from the content review below. A new lesson of nine steps: air you cannot trust, where it hides, what eats the oxygen, poisonous gases, good air above and bad air below, airing and testing, the permit and the people, never rushing in, and how a rescue works. With five worked examples (114 in all), three groups of formulas, four check questions (125 in all), five key words and four glossary words. The glossary group "Fire safety" is now "Safety on board".

- **Read in the source:** IMO resolution MSC.581(110) in full: the definition, the four limits, stopping the fan for about 10 minutes, the permit of at most 8 hours, the attendant, the ban on escape devices for entry, and the oxygen left in a closed chain locker at 23 °C (appendix 4). MAIB Safety Bulletins 2/2008 (three deaths in a chain locker) and 3/2014 (20.9%, 10% and 5 to 6% oxygen at three depths). OSHA's page on hydrogen sulphide.
- **Checked in search summaries only:** what less than 16, 10 and 6% oxygen does to people (NIOSH).
- **From general knowledge:** a drill every two months (SOLAS III/19), the lower flammable limits in the example, and the steel wool experiment. SOLAS is named as a source but was not read in full.
- **Simplified:** the effects of low oxygen differ from person to person. The air in the examples mixes perfectly, and the real tank does not. Left out are fumigated cargoes, too much oxygen, nitrogen on gas and chemical tankers, and entry with breathing apparatus into a space known to be unsafe.
- **Test:** `tools/tests/enclosed.test.mjs`.
- **Still open:** a ship's officer or safety instructor should read the lesson; native speakers should read the terms, above all attendant, entry permit and lower flammable limit.

## Expanded after the plan: lifeboats and liferafts

Done 26 December 2026, from the content review below. The lesson went from four steps to ten: the general alarm, lifejacket and immersion suit, places in the boats, free fall, lowering a boat on two wires, throwing a liferaft, getting in and turning a raft over, cold water, waiting for help, and drills. With five worked examples (119 in all), two more check questions (127 in all), five key words, a physics link, three formulas and four glossary words (142 in all).

- **Read in the source:** the LSA Code (2017 edition) for lifejackets, suits, davits, hooks, liferafts and rations; the United States rules in 46 CFR 199, which follow SOLAS chapter III, for drills and the number of places.
- **Read only in search summaries:** the 1-10-1 rule for cold water, and that hooks cause many accidents in drills. The advice on drinking nothing on the first day, on turning a raft over and on seasickness tablets is common teaching that was not looked up.
- **To check by an expert:** the whole lesson, by a ship's officer or safety instructor.
- **Test:** `tools/tests/lifeboats.test.mjs`.

## Added after the plan: how a submersible dives

Built 26 December 2026, as session 2 of [PLAN_SUBMERSIBLE.md](PLAN_SUBMERSIBLE.md). A lesson of six steps (afloat, letting the water in, hanging still, pressure, breathing, coming up), a depth lab, five worked examples (124 in all), four formulas, four check questions (131 in all), five key words and four glossary words.

- **Read in the source:** how fast each colour fades in the clearest ocean water, Smith and Baker (1981), table 1, for 650, 600, 580, 530 and 470 nm. Oxygen of 28.3 litres an hour for each person from IMO MSC/Circ.981, read in a comparison of the standards (Jiang and others 2024, Frontiers in Physiology), not in the guideline itself.
- **Read in search summaries or an encyclopedia only:** open ballast tanks, trim tank and drop weight, and that a crew at normal pressure needs no decompression.
- **Our own example values, marked as such in the lab:** 8 t, 250 of 300 litres in the trim tank, a drop weight of 250 kg.
- **Simplified:** water and craft are squeezed a little at depth, which changes the balance by some kilos; this is left out. Most seas are less clear than the lab. The colours of the circles are a drawing, not a measurement of what an eye sees. How the oxygen supply is controlled is not explained, because no source was read for it.
- **Test:** `tools/tests/dive.test.mjs`.
- **Still open:** a submersible pilot or engineer should read the lesson; native speakers should read the terms, above all trim tank, drop weight and pressure hull.

## Added after the plan: the ocean below

Built 26 December 2026, as session 3 of [PLAN_SUBMERSIBLE.md](PLAN_SUBMERSIBLE.md). Seven steps (light, warm and cold, salt, sound, the seabed, life without the sun, how we know), a dive past eight animals by day and by night, four worked examples (128 in all), two formulas, four check questions (135 in all) and eight glossary words.

- **Read in the source:** NOAA on the thermocline, 35 g of salt, marine snow, vents (found in 1977), corals (18 °C) and living light (80% of the animals in open water between 200 and 1,000 m); WHOI on the helmet jellyfish; the summary of Lassauce and others (2020) on the manta ray (672 m); Wikipedia on lanternfish lights.
- **Read in search summaries only:** vents at about 2,100 m and tube worms over 2 m (NOAA), tube worms at 2,000 to 3,000 m (BOEM), about 1,000 years for one round (NOAA), the floats (NOAA, WHOI), depths of the lanternfish (Wikipedia), turtle dives to 44 m (a study at two nesting beaches in Australia), deep plains (a textbook), depth of the Mariana Trench (NOAA).
- **General knowledge:** the two formulas for the speed of sound (they agree to within 1 m/s down to 1,000 m, and the check value of Mackenzie is met), the average effect of temperature and salt on density, the lamp of the anglerfish, tube worms without a mouth.
- **Our own example values:** the temperatures of a warm sea, and one depth for each animal within the range given.
- **Left out, because no source was read:** how much of our oxygen comes from plankton, the salt content of the Mediterranean, the greatest depth of a green turtle.
- **Cut to stay within 32 kB:** a worked example on marine snow, and glossary entries for ridge and trench, which the lesson explains itself.
- **Test:** `tools/tests/ocean.test.mjs`.
- **Still open:** a marine biologist or oceanographer should read the lesson; native speakers should read the names of the animals.

## Added after the plan: clean energy on board

Built 27 December 2026, as session 2 of [PLAN_NEW_ENERGY.md](PLAN_NEW_ENERGY.md), which lists the sources. Nine steps, the fuel lab (four example ships, six energy sources), five worked examples (133 in all), two sets of formulas, five check questions and six glossary words.

- **Test:** `tools/tests/energy.test.mjs`.
- **Not in the lab:** the weight and room of the tanks, a reserve, and gas that escapes unburnt. The page says so for the first two, and the third is in the text on LNG.
- **Still open:** someone who works with ship fuels should read the lesson; the EU values should be read in the regulation itself; native speakers should read the terms, above all "well-to-wake".

## Added after the plan: ships that sail themselves

Built 27 December 2026, as session 3 of [PLAN_NEW_ENERGY.md](PLAN_NEW_ENERGY.md), which lists the sources. Eight steps, the sensor lab (five sensors, five things on the water, four kinds of weather, and the crossing from the rules of the road), five worked examples (distance sailed before an order arrives, time left to take over, two sensors together, pixels on a camera picture, alarms per operator), five check questions, three formulas and five glossary words. The two newest lessons now have their own topic, "New energy and smart ships".

- **Simplified on purpose:** what each sensor sees is our own simple scale (nothing, perhaps, sure), and the lab says so. No reliable source gave ranges that hold for every ship.
- **Left out:** the number of jobs, the year of the first unmanned engine rooms, and names of real ships.
- **Test:** `tools/tests/smart.test.mjs`.

## Content review of 26 December 2026

Hobbyists 9, high school 8.5, bachelor 8 out of 10; the review was made by Claude, not by an independent expert. Four statements were wrong or misleading and are corrected: a radar transponder answers X-band radar only; fishing vessels must not hinder anyone in a narrow channel (Rule 9 (c)); the 7 seconds between waves belong to 16 knots, not 8; VHF reaches about 15 to 20 miles between two large ships, not 20 to 30. The tests now check all four.

## Content review of 28 December 2026

Hobbyists 9, high school 8 (8.5 after the correction), bachelor 8 out of 10; again by Claude, not by an independent expert. Two questions in the submersible lesson marked a wrong answer as right. They are corrected, and the tests now hold a list of right answers that a sum or a direction decides.

- **Still open:** more depth in the other 16 lessons with only four steps; piracy; a check by a ship's officer or lecturer and by native speakers.

## Added after that review: stability and snap-back

Built 29 December 2026. The stability lesson went from four steps to ten: free surface, the GZ curve, a slow push and a gust, the criteria of the IS Code, list or loll, and the inclining experiment. The mooring lesson went from five steps to seven: what happens when a line breaks, and staying safe on the mooring deck. Seven check questions and four glossary words are new.

- **The numbers:** the curve is that of the lab's own ship with its preset "Grain and logs on deck", so a visitor can find it again there.
- **Sources for snap-back:** MAIB report 13/2017 and IMO MSC.1/Circ.1619 and 1620.
- **Left out:** the wind pressure of the weather criterion, because we could not read it in the IMO text; and when to fill the tank on the high side of a ship with a loll, because sources differ.
- **Test:** `tools/tests/stability.test.mjs`.

## Added after that: awake on watch

Built 29 December 2026: a lesson of nine steps on watches, the body clock, six on and six off, what tiredness does, a grounding, hours of rest, the watch alarm, safety management and what helps. It has five check questions, five worked examples, four formulas and six glossary words.

- **Sources:** IMO MSC.1/Circ.1598 (fatigue), MAIB report 8/2014 (the grounding, and the STCW hours of rest it quotes), the Project Horizon report of 2012, IMO MSC.128(75) (alarm times), the ISM Code. The ship of the accident is not named.
- **Simplified:** the curve of the body clock is a sketch; the failure rates in the example on safeguards are made up, and the text says so.
- **Left out:** the exceptions to the hours of rest that a flag state may allow.
- **Test:** `tools/tests/watch.test.mjs`.
- **Still open:** a ship's officer should read the lesson; native speakers should read the terms, above all near miss, microsleep and safety management system.

## Added after that: weather and the route

Built 29 December 2026: a lesson of nine steps on the best way across, the great circle, the weather map, wind and waves, heavy weather, tropical storms, how sure a forecast is, a loss in 2015, and the choices a master has. It has five check questions, five worked examples, four formulas and seven glossary words.

- **Sources:** Met Office (Beaufort scale, wind around lows and highs), NOAA Mariners Weather Log of April 2006 (highest wave), IMO MSC.1/Circ.1228 and A.528(13), NTSB MAR-17/01 (the loss; the ship is not named). The forecast errors of 2025 come from a news article on the NHC report, because the NHC site refuses automated reading.
- **Simplified:** adding the speed of a storm to its wind is a rough sum; the two routes of step 1 are made up; the map of step 8 is a sketch. The lesson says so.
- **Left out:** the "1-2-3 rule" for hurricanes, which the NHC no longer endorses according to search results from its own guide; and fuel savings by weather routeing, because the sources differ a lot.
- **Test:** `tools/tests/weather.test.mjs`.
- **Still open:** a ship's officer should read the lesson; native speakers should read the terms, above all weather routeing, significant wave height and dangerous semicircle.

## Added after that: keeping the cargo in place

Built 29 December 2026: a lesson of nine steps on why cargo moves, grip, how a stack holds together, the true weight, trucks and trailers, how many lashings, stiff ships, a loss in 2019, and four good habits. It has five check questions, five worked examples, four formulas and seven glossary words. The short lessons on container stowage and ro-ro loading stay as they are; this one explains the forces behind both.

- **Sources:** IMO MSC.1/Circ.1623 (CSS Code, Annex 13), IMO MSC.479(102) for road vehicles, SOLAS VI/2 for the checked weight, the Dutch Safety Board report of 2020 (the ship is not named in the lesson), the IMO briefing of 9 January 2026 on reporting lost containers, and the World Shipping Council figures for 2025.
- **Simplified:** the sum for a rolling ship leaves out going up and down; the ship of step 7 is an example, not the ship of 2019. Friction uses the careful values of the IMO, not measured ones. The lesson or its formulas say so.
- **Left out:** parametric rolling, which belongs with ship motions, and cargo that turns liquid, such as wet ore.
- **Test:** `tools/tests/securing.test.mjs`.
- **Still open:** a ship's officer should read the lesson; native speakers should read the terms, above all maximum securing load, trestle and cargo securing manual.

## Not planned

- Calculating the motions of a real ship in waves: it needs more than a box model to be honest. Step 3.4 explains the ideas only.
- Structural scantlings to class rules: the rules themselves are the source.

## Before telling students about it

Ask one maritime lecturer or deck officer to read the lessons, the labs and the worked examples, and fix what they find.
