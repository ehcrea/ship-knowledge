# Plan: new energy and smart ships

Written on 27 December 2026. All six sessions are built. The plan added two lessons, a fuel lab, three vessels and two exercises in "Set sail!".
The rules of [PLAN_SHIPS_2D_3D.md](PLAN_SHIPS_2D_3D.md), [PLAN_SET_SAIL.md](PLAN_SET_SAIL.md) and [STUDY_PLAN.md](STUDY_PLAN.md) still apply.

## 1. Why

| | On the site now |
|---|---|
| Methanol, ammonia, hydrogen | One step in "Ships and the environment", one line about methanol in the engine lesson |
| Batteries as the main power | Only in the submarine and the submersible |
| Fuel cells, wind assistance, shore power | Nothing |
| Ships that sail with fewer people, or none | Nothing |

## 2. Decisions, with the default used if you don't mind

| Question | Default |
|---|---|
| Name | "New energy and smart ships", not "Future ships": much of it already sails |
| How sure is it? | Each technology carries one of three labels: **in use**, **first ships**, **being studied** |
| Where on the site? | The lessons in "How it works", the vessels among the ships, and one page part that links them. No new menu tab: the menu is full |
| Which fuel is best? | The site does not choose. It shows what each one costs in room, weight, safety and clean electricity |
| Names of real ships | Not in the lessons, as elsewhere on the site. They stay in this plan as sources |
| Rules under discussion | Left out until they are adopted (see section 9) |
| Nuclear power | One sentence: used in navy ships and some icebreakers, being studied for cargo ships |
| Military drones | Left out |

## 3. First: room for it (session 1)

`app.js` is 1,552 kB compressed, with a limit of 1,562. It holds the Turkish, Dutch and German texts for every visitor: **about 652 kB**.

- Each language gets a file of its own, fetched only by those who need it. English needs none.
- Expected first load: about 900 kB in English and 1,120 kB in the other languages, instead of 1,552 kB for everyone.
- Pages in `/tr/`, `/nl/` and `/de/` must never show English first, so the language file loads before the page is drawn. Changing the language
  fetches the new file, and if that fails the page stays as it is and says so.
- Offline use: the language of the visit is saved, and another one when it is first used.
- Nothing else changes for the visitor. This is worth doing even without the rest of this plan.

**Built on 27 December 2026.** `tools/i18n/embed.py` writes `lang/tr.js`, `lang/nl.js` and `lang/de.js`; `tools/tests/lang.test.mjs` checks them.
Measured with `gzip -9`: 875 kB in English (it was 1,522) and about 1,090 kB in the other languages. Only the languages someone reads are kept for offline use.

## 4. Lesson "Clean energy on board" (session 2)

| Step | What it shows |
|---|---|
| 1. A tank full of energy | Why oil won: a lot of energy in little room. What a ship needs for one crossing and for one ocean |
| 2. Batteries | Charged from shore, no smoke, very little is lost. Heavy, so good for short, regular crossings |
| 3. A fuel cell | Hydrogen and oxygen make electricity, water and heat, without burning. Animated: gas in, electrons round the circuit, water out |
| 4. Storing hydrogen | As gas under high pressure, or as a liquid at −253 °C. Light, but it needs much room; it leaks and burns easily |
| 5. Methanol and ammonia | Liquids that are easier to carry. Methanol still gives CO₂; ammonia gives none at the funnel but is very poisonous |
| 6. Where does it come from? | Hydrogen from natural gas or from clean electricity: the same gas, a very different climate effect |
| 7. Wind again | Rotor sails, wing sails and kites, and why a turning cylinder pulls. They save fuel; they rarely replace the engine |
| 8. In port | Shore power: the engines stop beside the town |
| 9. Which ship, which energy? | The fuel lab |

**The fuel lab.** Choose a voyage and an energy source; the drawing fills the ship with the tanks or batteries needed. It shows room, weight, how much of
the cargo is lost, CO₂ at the funnel, and one sentence with the verdict. First numbers, from the values already used in the environment lesson:

| Voyage | Energy at the propeller | Battery at 110 Wh/kg |
|---|---|---|
| Crossing of 5 nautical miles, 2 MW, 10 knots | 1 MWh | 1.4 MWh, 12 t |
| Ferry, 35 nautical miles, 8 MW, 17 knots | 16 MWh | 22 MWh, 203 t |
| Coaster, 800 nautical miles, 2.2 MW, 12 knots | 147 MWh | 199 MWh, 1,800 t |
| Container ship, 11,000 nautical miles, 35 MW, 18 knots | 21,400 MWh | 29,000 MWh, **264,000 t**: more than such a ship can carry |

(8% lost between battery and propeller, and 80% of the battery used.) Compared with the same energy as marine diesel, the fuel alone, without its tank, takes about 1.7 times
the room as LNG, 2.4 as methanol, 3 as ammonia, 4 as liquid hydrogen and 12 as hydrogen gas at 350 bar. The tanks add to that; the lab says so and does
not hide it in one number.

Also: worked examples (size of a battery, tonnes of hydrogen for a crossing, charging power in port, fuel saved by a rotor), formulas, check questions and
glossary words, as in the other lessons. The step "New fuels need room" stays and links here.

## 5. Lesson "Ships that sail themselves" (session 3)

| Step | What it shows |
|---|---|
| 1. Nothing new, and yet | From autopilot and unmanned engine rooms to ships that plan their own way |
| 2. Who does the work? | People on board, people on shore, or the ship herself. This can differ for each task, and change during one voyage |
| 3. How a ship sees | Radar, AIS, cameras, lidar and sound, and what each one misses: a small boat without AIS, fog, spray, a low sun |
| 4. Making one picture | Several sensors, one object: how they are combined, and what happens when they disagree |
| 5. The rules of the road | Written for people: "good seamanship" and "in ample time" are hard to turn into a program. Links to that lesson |
| 6. The people on shore | A remote operations centre, one operator with several ships, a slow or broken link, and the safe state she then goes to |
| 7. Who is responsible? | A human master, on board or not. The world code of 2026 |
| 8. What is hard | Fire, a rope in the propeller, a person in the water, mooring, cyber attacks. And what happens to jobs at sea, told fairly |

**Small lab:** the same crossing situation in clear weather, in fog and with one sensor broken. The visitor turns sensors on and off and sees which objects
the ship still knows about. It uses the situations of the rules lesson, so no second set of rules is written.

## 6. Three vessels in 2D and 3D (sessions 4 and 5)

Our own designs with typical sizes; no copied shapes or names. They become vessels 51 to 53.

| Vessel | What makes her worth it |
|---|---|
| **Hydrogen ferry**, about 80 m, double-ended, cars and passengers | Liquid hydrogen tank high in the open air, vent mast, fuel cell room, battery room, charging tower |
| **Cargo ship with rotor sails**, about 180 m | Rotors that can tilt for bridges and cranes, methanol tanks with the empty safety space around them, shore power connection |
| **Uncrewed survey vessel**, about 20 m | No bridge windows, sensor mast, winch with an underwater robot, a small place for a crew in harbour |

Improving the 2D drawing first, then the 3D model with the shared ship builder, as in earlier sessions. The rotors turn in 3D, unless reduced motion is on.

## 7. Two exercises in "Set sail!" (session 6)

They become exercises 18 and 19 of the bay. Both use the coaster that is already there, so no new ship is needed. As in the other exercises there is
no score, a mistake is explained in one sentence, and "Show me" does the whole exercise with the same controls as the player.

### Exercise 18: Watch from shore (lesson "Ships that sail themselves")

You sit in a control centre on land. The coaster sails west by herself at about 9 knots. You see her camera picture, the map and a small panel: who is
steering (**Ship** or **You**), the link, and what her sensors know about each vessel.

| Step | What happens | What you do | What it shows |
|---|---|---|---|
| 1. Let her work | A vessel she knows well comes from starboard. She turns behind it by herself and returns to her course | Nothing: watch | Most of the watch is watching, and that is hard work too |
| 2. Take over | A small boat comes from starboard. It sends no AIS and her radar does not keep it. Only the camera shows it. She does not react | Press **Take over**, turn to starboard in time, pass behind the boat | The person on shore is there for what the ship misses. Early and clearly, as the rules ask |
| 3. The link breaks | The picture stands still and the controls do nothing for about 20 seconds. She follows the plan made beforehand: she slows down and keeps her course | Wait, then take over when the picture is back | A lost link is expected, and planned for |
| 4. Hand back | The water is clear | Bring her back to her course and press **Give back** | Who steers must be clear at every moment |

At the end she tells how long before the meeting you turned, and how far away the boat stayed.

**Measured on 28 December 2026 with the game's own coaster** (8.9 knots, a boat at 6 knots from starboard, in calm water without wind; least distance to her hull):

| Order given before the meeting | Turn 60° to starboard | Engine full astern | Only stop the engine |
|---|---|---|---|
| 180 s | 385 m | 402 m | 82 m |
| 120 s | 196 m | 146 m | 20 m |
| 90 s | 108 m | 54 m | hits |
| 60 s | 32 m | hits | hits |
| 45 s | 3 m | hits | hits |

So the boat must be in sight at least three minutes before the meeting, the hint comes at about 150 seconds, and passing at less than 50 m
counts as too close. These are numbers for the game, not rules for real ships. Fog in the game leaves about 230 m of sight, some 40 seconds: too late.
The exercise therefore always has clear weather, and its last text tells about the fog.

### Exercise 19: Let the rotor help (lesson "Clean energy on board")

The coaster gets one rotor sail, 18 m high and 3 m wide, only in this exercise and as a choice when sailing freely. Wind: 20 knots.

| Step | What you do | What it shows |
|---|---|---|
| 1. Engine only | Sail at 8 knots with the wind from the side, rotor off. The game notes the engine's push | The starting point |
| 2. Start the rotor | Spin it up and ease the engine until she sails 8 knots again | The same speed with much less engine |
| 3. Turn into the wind | Steer into the wind | The rotor now only holds her back: stop it |

A first sum (lift 7 and drag 2 times the pressure of the wind on the rotor's front) gives about 23 kN, half of the 44 kN she needs at 8 knots, with the wind
from the side; 10% at 30° from ahead; and a brake of 14 kN straight into the wind. With 12 knots of wind it is about a fifth. The exercise must say that this is one
good moment, not a year: a tanker saved about 8% in a year.

**Read before building (28 December 2026):** [a wind tunnel test](https://repository.tudelft.nl/record/uuid:ae200352-5d8b-4551-900b-3d316cc5fd49) of a rotor 1 m wide gives a lift of about 6 when its surface moves
three times as fast as the wind; [a calculation at full size](https://wumtia.soton.ac.uk/wp-content/uploads/2025/10/RINA-Wind-Propulsion-Paper-Jones_Prince_Hudson_Cocks_sent.pdf) gives a lift of about 9 and a drag of about 2. Both were read from the figures.
The game keeps 7 and 2, between the two.

### How it is built

- `tools/game/sail.js`: a second helmsman for the ship herself, what her sensors know about each vessel (`seen`), the link (`link`), one more force and one
  more moving part for the rotor. The rotor turns in the picture, but stands still with reduced motion. The yacht, the tug and the tanker keep their numbers.
- Two more buttons, only in these exercises: **Take over / Give back** and **Rotor on / off**. Also by key, by touch and on a controller.
- The state "Ship / You", the link and the rotor are told in words and to screen readers, not by colour alone.
- The words "remote operations centre" and "fallback state" are already in the glossary; both lessons get a button to their exercise.
- The link to shore is simplified: there is no delay in normal use, one ship per operator, and the ship's own decisions follow a simple rule.
- **Exercise 18 is built first.** If the two together pass a limit, exercise 19 is left out and reported.

| Compressed | Limit |
|---|---|
| `game/sail.js`, loaded on demand (now 89 kB) | 99 kB |
| First load | 2 kB more in English, 4 kB more in another language |
| Drawing time of the coaster | Not more than 10% above today, measured in the same way |

**Tests:** the scripted sailor finishes both exercises; doing nothing in step 2 leads to a collision; a turn at 45 seconds is judged too late; buttons do
nothing while the link is broken; the ship passes behind the first vessel by herself; the rotor's push is worked out a second way at five wind angles; all
older exercises give the same results as before. Looked at in full screen and at phone size in four languages.

**Built on 28 December 2026.** `game/sail.js` is 94 kB; the first load and the drawing time are practically unchanged. In the finished exercise:

- Taking over 140 s before the meeting leaves 280 m to the small boat, 100 s 159 m, 60 s 54 m (only just enough), 50 s and less is too late. If nobody takes over, the boat
  passes within a few metres or is hit, and the exercise says why.
- At 8 knots the engine has to push with 49 kN alone and 26 kN with the rotor, which pulls with 23 kN. Into the wind it brakes with 7 kN or more.
- The first step runs at four times the speed, because one only watches.

## 8. Limits

| Compressed | Limit |
|---|---|
| First load after session 1 | 950 kB in English, 1,180 kB in another language |
| First load after all sessions | 1,050 kB in English, 1,310 kB in another language |
| Each lesson with lab, drawings and questions, English | 35 kB |
| Each vessel in 2D, with texts | 10 kB |
| Each 3D model | 40,000 triangles, 150 ms, loaded on demand |

## 9. Facts

**Checked on 27 December 2026**

| Subject | What was found |
|---|---|
| World code for autonomous ships | The MASS Code, resolution MSC.595(111), was adopted in May 2026 and took effect on 1 July 2026. It is voluntary and for cargo ships. A mandatory one is planned for 1 January 2032 at the earliest. The master stays responsible, on board or not: [IMO](https://www.imo.org/en/mediacentre/hottopics/pages/autonomous-shipping.aspx), [DNV](https://www.dnv.com/news/2026/imo-mcs-111-new-mass-code-adopted/) |
| How common are they? | IMO: no autonomous or remotely controlled SOLAS cargo ship trades internationally yet (same IMO page) |
| Uncrewed survey vessels | In use: [12 m](https://www.fugro.com/news/business-news/2023/fugro-blue-essence-completes-worlds-first-fully-remote-offshore-wind-rov-inspection) and [21 m](https://www.marinetechnologynews.com/news/autonomy-inside-building-ocean-608366), run from shore |
| Liquid hydrogen ferry | In service since 2023 with 400 kW of fuel cells and a tank for 4 t: [Ballard](https://blog.ballard.com/marine/norled-hydra-operational-milestones-ballard-fcwave) |
| Hydrogen gas ferry | Passengers since July 2024; 360 kW, 246 kg at 250 bar: [report for the US Department of Energy](https://www.sandia.gov/app/uploads/sites/273/2025/02/Sea-Change-DOE-Report.pdf) |
| Large battery ferry | About 40 MWh, 130 m, in service since October 2026: [New Mobility](https://newmobility.news/en/2026/10/27/worlds-largest-electric-ferry-makes-waves-but-range-remains-challenge/) |
| Ammonia | First ocean ship with an ammonia engine delivered in June 2026: [Safety4Sea, with DNV figures](https://safety4sea.com/dnv-15-new-orders-or-alternative-fueled-vessels-in-june-2026/) |
| Rotor sails | 8.2% less fuel in one year on a tanker, checked independently: [Wikipedia](https://en.wikipedia.org/wiki/Maersk_Pelican). Ships fitted: [list of the wind ship association](https://www.wind-ship.org/vessel-list/) |
| Batteries for ships | 77 to 168 Wh/kg, depending on the type: [one maker's data](https://corvusenergy.com/wp-content/uploads/2019/04/datasheets_Corvus-Energy_Dolphin-NxtGen-ESS-Energy_2025.02.23.pdf). The lab uses 110 |
| Shore power | From 2030, container and passenger ships over 5,000 GT must use it in the main EU ports, with exceptions: [European Commission](https://transport.ec.europa.eu/transport-modes/maritime/decarbonising-maritime-transport-fueleu-maritime_en) |

**Found for session 2, on the same day**

| Subject | What was used |
|---|---|
| Battery ferry | 92% from shore to battery and 92% from battery to propeller, together about 85%: [University of Southampton](https://www.southampton.ac.uk/~assets/doc/smmi/The%20Future%20of%20Batteries%20in%20the%20Marine%20Sector.pdf) |
| Fuel cell | About 53% at best: [Ballard](https://www.ballard.com/wp-content/uploads/2024/11/FCwave_20241008.pdf). With an electric drive of about 92%: 49% to the propeller |
| Engine | 47% to the propeller for every fuel, our own round value (medium-speed engines reach 46 to 47.6%) |
| Greenhouse gas from the source | Hydrogen from natural gas 132 g for each MJ, marine diesel about 91 g. Read in search summaries of [guidance on FuelEU Maritime](https://transport.ec.europa.eu/document/download/d4426ccc-ef46-4292-8b6d-5bf7a620f5ba_en?filename=fueleu_guidance_document_for_shipping_companies_2025-10-08.pdf&prefLang=nl); **the table in the regulation itself was not opened** |
| Clean electricity to liquid hydrogen | About 55 kWh for a kilogram ([US Department of Energy](https://www.energy.gov/eere/fuelcells/doe-technical-targets-hydrogen-production-electrolysis/)) and 10 to 13 to make it liquid ([same](https://www.hydrogen.energy.gov/pdfs/19001_hydrogen_liquefaction_costs.pdf)): about 25 of 100 units reach the propeller |
| The four ships of the lab | Our own example values, not real ships |

**Still open**
- How much room the *tanks* add: still not settled. The lab counts the fuel only, and says so.
- The climate effect from source to propeller of ammonia, and of the fuels made with clean electricity. Step 6 gives numbers only for hydrogen from natural gas and marine diesel.
- Whether the 2026 code still uses IMO's older "four degrees" of autonomy, and what it says about the collision rules. The lesson does not mention the degrees until
  this is read in the resolution itself.
- Whether a well-known small container ship in Norway now sails with nobody on board. Reports disagree, so it is left out.

**Left out:** the IMO Net-Zero Framework, a world price on CO₂. The vote planned for 4 December 2026
[did not take place](https://marineinsight360.com/news/imo-drops-4-december-net-zero-vote-carbon-price-talks-slip).

**This section ages faster than the rest.** Both lessons show the month in which the facts were checked. Look at them once a year: the labels of section 2,
the code for autonomous ships, shore power and the Net-Zero Framework.

### Autonomous ships, read again for session 3 (27 December 2026)

From [IMO resolution MSC.595(111)](https://wwwcdn.imo.org/localresources/en/KnowledgeCentre/IndexofIMOResolutions/MSCResolutions/MSC.595(111).pdf), adopted 21 May 2026, in effect 1 July 2026, voluntary. The [IMO](https://www.imo.org/en/mediacentre/hottopics/pages/autonomous-shipping.aspx) plans a mandatory code for 1 January 2032 at the earliest.

- It has no "four degrees" but modes of operation (4.22), which may change during a voyage (8.6.1).
- One human master is responsible at any time and can step in; the master may be on shore, but is on board if other people are (8.7.3, 14.2.1).
- The fallback state is planned beforehand (4.12, 8.4), also for a lost link (17.2.9). The examples in the lesson (slow down, hold her place, anchor) are ours.
- The ship must follow the collision rules (16.2) and still help people in danger (21). Remote operators need at least seafarers' training (14.2.2). One centre may run several ships (5.9.4).
- Sensors: [review by Thombre and others](https://research.aalto.fi/en/publications/sensors-and-ai-techniques-for-situational-awareness-in-autonomous/); wooden boats and radar: [NTSB](https://www.ntsb.gov/advocacy/safety-alerts/Pages/SA-087.aspx); who must send AIS: [IMO](https://www.imo.org/en/ourwork/safety/pages/ais.aspx).

### Rotor sails, methanol and survey vessels, read for session 5 (28 December 2026)

- Rotor sails: 24 x 4 m is a common size, also on a foot that tilts to lay the rotor down; about 180 to 225 turns a minute; 40 to 160 kW to spin one ([EMSA](https://www.emsa.europa.eu/opr-documents/download/7664/5078/23.html), [maker's brochure](https://www.norsepower.com/app/uploads/2024/04/Norsepower-Brochure-screen-version-78_proofread.pdf)). The page gives the 8% measured on a tanker, not the maker's own 5 to 25%.
- Methanol, [MSC.1/Circ.1621](https://wwwcdn.imo.org/localresources/fr/Documents/MSC.1-Circ.1621.pdf): an empty safety space round the tank, except against the outer plating below the lowest waterline, another methanol tank or the pump room; gas without oxygen above the methanol; double-walled pipes; sensors for leaks; filling station on open deck with trays. A revision was prepared in September 2026; look again when it is adopted.
- Uncrewed survey vessels of 21 to 24 m: diesel generators and electric motors, robots launched through a well in the hull, several echo sounders, run from shore ([Marine Technology News](https://www.marinetechnologynews.com/news/autonomy-inside-building-ocean-608366), [RINA](https://www.rina.org.uk/res/SIG%20SHIPS%20of%202024%20Reach%20Remote%201.pdf)). 4 to 5 knots while surveying was given for a 9 m vessel ([Baird](https://www.bairdmaritime.com/work-boat-world/specialised-fields/unmanned-craft-non-naval/vessel-review-argus-versatile-hybrid-survey-and-inspection-usv-for-norways-argeo/)).

## 10. Sessions

| # | Result | Size of the work |
|---|---|---|
| 1 | Each visitor loads one language only; the site is much lighter. **Done** | Medium |
| 2 | Lesson "Clean energy on board", with the fuel lab. **Done** | Large |
| 3 | Lesson "Ships that sail themselves", with the sensor lab. **Done** | Medium |
| 4 | The hydrogen ferry in 2D and 3D. **Done** | Medium |
| 5 | The cargo ship with rotor sails and the uncrewed survey vessel in 2D and 3D. **Done** | Large |
| 6 | Optional: two exercises in "Set sail!", "Watch from shore" and "Let the rotor help" (section 7). **Done** | Large |

Each session can go live on its own. After session 3 the subject is complete, so that is a good moment to decide about the vessels. Session 6 is
the last one of this plan. Session 5 of the submersible plan (sea life) is separate and can go before or after any of these.

## 11. Checks

- All 24 existing test files, plus one for the language files (every text present, right language first, failed load, offline) and one for each lesson
  with its lab, worked out a second way.
- The model test covers the new vessels, including that every 3D number exists in 2D.
- Looked at on a wide screen and at phone size, in four languages, with reduced motion.
- Worth asking for: someone who works with ship fuels, and a navigator, to read the two lessons.
