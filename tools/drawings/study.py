"""Study layer: the sources and rules behind the structure pages and the lessons, and the stability lab
(an interactive GZ curve under the stability lesson).

    python3 tools/drawings/study.py

Also the worked examples (EX_JS): exam-style questions under the technical lessons, with an answer check and the worked
solution. Also the longitudinal strength lab under the hogging and sagging lesson. Puts the code (refsOf, exOf and exBlock,
the stability model and stabLab, the strength model and strengthLab) between /*STUDY*/ and /*end STUDY*/ before the 3D models,
the templates between <!--SRC:...--> markers, and a few one-line hooks into the Component (marked //STUDY), so
running it again replaces them. Every text is a t('...') literal, so tools/i18n/extract.py finds it.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from study_hs import CHK, PHYS, PREP, order  # noqa: E402
from study_damage import DMG_EX, DMG_EX_COUNT
from study_environment import ENV_EX, ENV_EX_COUNT
from study_handling import HND_EX, HND_EX_COUNT
from study_tides import TID_EX, TID_EX_COUNT
from study_motions import MOT_EX, MOT_EX_COUNT
from study_cavfat import CAV_EX, CAV_EX_COUNT
from study_protect import PRO_EX, PRO_EX_COUNT
from study_navigation import NAV_EX, NAV_EX_COUNT
from study_engine import ENG_EX, ENG_EX_COUNT
from study_fire import FIR_EX, FIR_EX_COUNT
from study_radio import RAD_EX, RAD_EX_COUNT
from study_lifeboats import LFB_EX, LFB_EX_COUNT
from study_enclosed import ENC_EX, ENC_EX_COUNT
from study_watch import WAT_EX, WAT_EX_COUNT
from study_weather import WEA_EX, WEA_EX_COUNT
from study_securing import SEC_EX, SEC_EX_COUNT
from study_propeller import PRL_CODE, PRL_EX, PRL_EX_COUNT, PRL_TPL
from study_dive import DPL_CODE, DPL_EX, DPL_EX_COUNT, DPL_TPL
from study_ocean import OCL_CODE, OCL_EX, OCL_EX_COUNT, OCL_TPL
from study_energy import FLL_CODE, FLL_EX, FLL_EX_COUNT, FLL_TPL
from study_smart import SNL_CODE, SNL_EX, SNL_EX_COUNT, SNL_TPL
from study_resist import RSL_CODE, RSL_EX, RSL_EX_COUNT, RSL_TPL
from study_hydro import HYD_CODE, HYD_EX, HYD_EX_COUNT, HYD_TPL
from study_prog import PROG_CODE
from study_road import ROAD_CODE, ROAD_TPL, road_js
from study_ex2 import EX_MORE, EX_MORE_COUNT  # noqa: E402
from study_bsc import bsc_js, BSC_CODE, STUDY_TPL, S2_HOOKS  # noqa: E402

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'project', 'Main.dc.html')

EYRES = 'D. J. Eyres and G. J. Bruce, Ship Construction (Butterworth-Heinemann)'
CSR = 'IACS Common Structural Rules for Bulk Carriers and Oil Tankers (CSR BC & OT)'
# page or lesson id: [(source, what it covers)]
REFS = {
    'hull': [
        (CSR, 'The classification societies\' rules for the hull structure of bulk carriers and tankers: plate thicknesses, stiffeners and strength.'),
        ('SOLAS, Chapter II-1, Regulation 9', 'Double bottoms in passenger ships and cargo ships.'),
        ('SOLAS, Chapter XII', 'Additional safety measures for bulk carriers.'),
        (EYRES, 'Textbook: hull structure, framing systems and how ships are built.'),
    ],
    'bridgeplan': [
        ('SOLAS, Chapter V, Regulation 19', 'The navigation equipment every ship must carry, by size: compasses, radars, ECDIS, AIS, BNWAS.'),
        ('SOLAS, Chapter V, Regulation 20', 'Voyage data recorders.'),
        ('SOLAS, Chapter IV', 'Radio communications and the GMDSS.'),
        ('IMO Resolution MSC.252(83)', 'Performance standards for integrated navigation systems (INS).'),
        ('IMO Resolution MSC.128(75)', 'Performance standards for a bridge navigational watch alarm system (BNWAS).'),
        ('IMO MSC/Circ.982', 'Guidelines on ergonomic criteria for bridge equipment and layout.'),
    ],
    'engineroom': [
        ('SOLAS, Chapter II-1, Part C', 'Machinery installations, including the steering gear (Regulation 29).'),
        ('SOLAS, Chapter II-1, Part E', 'Periodically unattended machinery spaces (UMS).'),
        ('MARPOL, Annex I, Regulation 14', 'Oil filtering equipment: the 15 ppm limit for oily bilge water.'),
        ('MARPOL, Annex VI', 'Air pollution from ships: limits on sulphur in fuel and on NOx from diesel engines.'),
        ('D. A. Taylor, Introduction to Marine Engineering (Butterworth-Heinemann)', 'Textbook: main engines, auxiliary machinery and ship systems.'),
    ],
    'cargohold': [
        ('SOLAS, Chapter XII', 'Additional safety measures for bulk carriers: hold strength, water ingress alarms and hatch covers.'),
        ('International Convention on Load Lines 1966, Annex I', 'Freeboard, and the rules for hatchways, coamings and hatch covers.'),
        ('IMSBC Code', 'International Maritime Solid Bulk Cargoes Code: how each bulk cargo may be loaded and carried.'),
        ('International Grain Code', 'Stability of ships carrying grain, which can shift in the holds.'),
        (CSR, 'Structural rules for the holds, bulkheads, stools and hatch coamings of bulk carriers.'),
    ],
    'stability': [
        ('IMO Intact Stability Code 2008 (IS Code), Part A, 2.2', 'The general stability criteria: areas under the GZ curve, GZ at 30°, the angle of largest GZ and GM. The lab below checks them.'),
        ('SOLAS, Chapter II-1, Regulation 5-1', 'The stability information that must be given to the master.'),
        ('B. Barrass and D. R. Derrett, Ship Stability for Masters and Mates (Butterworth-Heinemann)', 'Textbook: centre of gravity, metacentre, GZ curves and free surface.'),
    ],
    'hydro': [
        ('SOLAS, Chapter II-1, Regulation 5-1', 'The stability information that must be given to the master.'),
        ('IMO Intact Stability Code 2008 (IS Code), Part A, 2.2', 'The largest righting lever should come at an angle of heel of 25° or more.'),
        ('B. Barrass and D. R. Derrett, Ship Stability for Masters and Mates (Butterworth-Heinemann)', 'Textbook: Simpson\'s rules, TPC, trim, hydrostatic curves and KN cross curves.'),
    ],
    'damage': [
        ('SOLAS, Chapter II-1, Part B-1 (Regulations 4 to 8-1)', 'Damage stability: many possible damages are weighed by how likely they are. Regulation 7-3 gives the permeabilities.'),
        ('SOLAS, Chapter II-1, Regulation 12', 'Where the collision bulkhead must stand, and the bulkheads around the engine room and the shaft.'),
        ('B. Barrass and D. R. Derrett, Ship Stability for Masters and Mates (Butterworth-Heinemann)', 'Textbook: flooded compartments, permeability, lost buoyancy and added weight.'),
    ],
    'motions': [
        ('IMO MSC.1/Circ.1228, Revised Guidance to the Master for Avoiding Dangerous Situations in Adverse Weather and Sea Conditions', 'How often a ship meets the waves, and which rhythms to avoid.'),
        ('International Code on Intact Stability, 2008 (2008 IS Code)', 'The weather criterion: wind from the side and rolling in waves.'),
        ('B. Barrass and D. R. Derrett, Ship Stability for Masters and Mates (Butterworth-Heinemann)', 'Textbook: the roll period and stiff and tender ships.'),
    ],
    'radio': [
        ('SOLAS, Chapter IV', 'The radios ships must carry in each sea area, and the watch they must keep.'),
        ('IAMSAR Manual', 'How searches and rescues at sea are organised: rescue centres, leading at the scene and search patterns.'),
        ('Recommendation ITU-R M.628', 'What a radar transponder must do: its dots on the radar, its height and its battery.'),
    ],
    'securing': [
        ('IMO MSC.1/Circ.1623, amendments to the CSS Code (2020)', 'Annex 13: the rule of thumb, friction, the strength of lashings and the full calculation.'),
        ('IMO Resolution MSC.479(102)', 'Guidelines for securing road vehicles on ro-ro ships: strength, number and angles of lashings, brakes and trestles.'),
        ('SOLAS, Chapter VI, Regulation 2', 'The weight of every packed container must be checked before it is loaded.'),
        ('SOLAS, Chapter V, Regulations 31 and 32', 'Since 2026: lost containers must be reported, and what the report must say.'),
        ('Dutch Safety Board, Safe container transport north of the Wadden Islands (2020)', 'The loss of 342 containers in 2019, with tests of a model ship in waves.'),
        ('World Shipping Council, Containers Lost at Sea, 2026 update', 'How many containers are lost each year.'),
    ],
    'weather': [
        ('IMO Resolution A.528(13)', 'Recommendation on weather routeing: advice can help, but the final decision is always the master\'s.'),
        ('IMO Resolution A.893(21)', 'Guidelines for voyage planning, in which the weather is one of the first things to look at.'),
        ('IMO MSC.1/Circ.1228, Revised Guidance to the Master for Avoiding Dangerous Situations in Adverse Weather and Sea Conditions', 'Section 4: which waves are dangerous for which ship, and how to get out of them.'),
        ('Met Office, Beaufort wind force scale', 'Wind speeds, and the wave heights that belong to them on the open sea.'),
        ('NHC Forecast Verification Report, 2025 season', 'How far the forecasts of Atlantic storms were off.'),
        ('NTSB report MAR-17/01', 'The cargo ship that sank in a hurricane in 2015.'),
    ],
    'watch': [
        ('STCW Code, Section A-VIII/1', 'The hours of rest that everyone on watch must get, and the records of them.'),
        ('Maritime Labour Convention 2006, Standard A2.3', 'Hours of work and rest for all seafarers.'),
        ('IMO MSC.1/Circ.1598', 'Guidelines on fatigue: sleep, the body clock, naps, coffee, and what the company and the crew can do.'),
        ('Project Horizon, Research Report 2012', 'Officers in ship simulators on four on, eight off and six on, six off: when they slept, and when they nodded off.'),
        ('MAIB report 8/2014', 'The small cargo ship that ran aground in 2013 while the officer on watch was asleep.'),
        ('IMO Resolution MSC.128(75)', 'Performance standards for a bridge navigational watch alarm system (BNWAS).'),
        ('SOLAS, Chapter IX, and the ISM Code', 'Every shipping company must have a safety management system.'),
    ],
    'enclosed': [
        ('IMO Resolution MSC.581(110)', 'The world-wide advice since 2025 on entering enclosed spaces: tests, limits, permit, attendant and rescue, with the rust tests used here.'),
        ('SOLAS, Regulations XI-1/7 and III/19', 'Ships must carry instruments to test the air, and practise entry and rescue.'),
        ('MAIB, Safety Bulletins 2/2008 and 3/2014', 'The British accident investigators on the deaths in a chain locker, a tank and spaces next to a hold.'),
    ],
    'fire': [
        ('SOLAS, Chapter II-2', 'Rules for fire protection, detection and fire fighting: fire walls, dampers, hoses, pumps and fire teams.'),
        ('FSS Code, Chapter 5', 'How much CO₂ a ship must carry for its engine room, and how fast it must flow in.'),
        ('MCA, Marine Guidance Note 354', 'Safe use of CO₂ systems: the danger to people, and what to do before anyone goes back in.'),
    ],
    'engine': [
        ('D. A. Taylor, Introduction to Marine Engineering (Butterworth-Heinemann)', 'Textbook: main engines, auxiliary machinery and ship systems.'),
        ('SOLAS, Chapter II-1, Part C', 'Rules for machinery: engines, steering gear, controls and alarms.'),
        ('IACS UR M61', 'How much starting air a ship must carry: twelve starts for an engine that also runs astern.'),
    ],
    'navigation': [
        ('SOLAS, Chapter V, Regulation 19', 'The navigation equipment every ship must carry, by size: compasses, radars, ECDIS, AIS, BNWAS.'),
        ('N. Bowditch, The American Practical Navigator (National Geospatial-Intelligence Agency)', 'Handbook, free to download: charts, compasses, dead reckoning, bearings, radar and satellites.'),
        ('IMO Resolution MSC.192(79)', 'What a ship\'s radar must be able to do, and how exact it must be.'),
        ('IHO, Chart INT 1', 'The symbols, abbreviations and terms used on sea charts.'),
    ],
    'tides': [
        ('SOLAS, Chapter V, Regulation 34', 'Every voyage must be planned before the ship leaves.'),
        ('IMO Resolution A.893(21), Guidelines for Voyage Planning', 'The four stages: appraisal, planning, execution and monitoring.'),
        ('B. Barrass and D. R. Derrett, Ship Stability for Masters and Mates (Butterworth-Heinemann)', 'Textbook: squat in open water and in narrow channels, with the short formulas used here.'),
    ],
    'environment': [
        ('International Convention for the Prevention of Pollution from Ships (MARPOL), Annexes I to VI', 'The rules for oil, chemicals, packaged goods, sewage, garbage and air pollution.'),
        ('Ballast Water Management Convention (BWM Convention), 2004, Regulation D-2', 'How clean treated ballast water must be.'),
        ('MARPOL, Annex VI, Regulations 14 and 28', 'Sulphur in fuel, emission control areas, and the yearly carbon intensity rating.'),
        ('IMO Resolution MEPC.364(79)', 'Energy and CO₂ per tonne of fuel oil, LNG and methanol. The figures for ammonia and hydrogen come from general tables.'),
    ],
    'resist': [
        ('J. Holtrop and G. G. J. Mennen, An approximate power prediction method, International Shipbuilding Progress 29 (1982)', 'The method behind the lab: resistance worked out from the main sizes of a ship.'),
        ('ITTC Recommended Procedure 7.5-02-02-01, Resistance Test', 'How towing tanks measure resistance, with the ITTC-57 friction line.'),
        ('MARPOL, Annex VI, Chapter 4', 'Energy efficiency of ships: EEDI, EEXI and the carbon intensity rating (CII).'),
        ('A. F. Molland, S. R. Turnock and D. A. Hudson, Ship Resistance and Propulsion (Cambridge University Press)', 'Textbook: friction, waves, propellers and power.'),
    ],
    'loadline': [
        ('International Convention on Load Lines 1966, and its 1988 Protocol', 'Freeboard, the load line mark and the seasonal zones.'),
    ],
    'cargo': [
        ('International Convention on Load Lines 1966, and its 1988 Protocol', 'How deep a ship may be loaded.'),
        ('Ballast Water Management Convention (BWM Convention), 2004', 'Treating ballast water so it does not carry living organisms to other seas.'),
    ],
    'hogsag': [
        ('IACS Unified Requirement S11', 'Longitudinal strength standard: still-water and wave bending moments.'),
        (EYRES, 'Textbook: hull girder strength and the structure that carries it.'),
        (CSR, 'Fatigue: a life of at least 25 years in the waves of the North Atlantic.'),
        ('A. F. Hobbacher, Recommendations for Fatigue Design of Welded Joints and Components (International Institute of Welding)', 'Fatigue classes of welded joints and the rule for adding up damage.'),
    ],
    'shipbuild': [
        (EYRES, 'Textbook: shipyards, blocks, welding and launching.'),
    ],
    'lights': [
        ('COLREGs 1972, Part C, Rules 20 to 31', 'Lights and shapes.'),
        ('COLREGs 1972, Part B, Rules 5 to 19', 'Look-out, risk of collision, narrow channels, who gives way, and sailing in fog.'),
        ('COLREGs 1972, Part D, Rules 32 to 37', 'Sound and light signals.'),
    ],
    'mooring': [
        ('OCIMF, Mooring Equipment Guidelines (MEG4)', 'Design and safe use of mooring lines, winches and fittings.'),
        ('IMO MSC.1/Circ.1619', 'Guidelines on the design of mooring arrangements: mooring areas count as possible snap-back zones.'),
        ('MAIB report 13/2017', 'The accident with the mooring line on a gas tanker in 2015, and what was learned from it.'),
    ],
    'lifeboats': [
        ('SOLAS, Chapter III', 'Life-saving appliances and arrangements.'),
        ('LSA Code', 'International Life-Saving Appliance Code: lifeboats, liferafts and launching.'),
        ('Transport Canada, TP 13822, Survival in Cold Waters', 'What cold water does to people, and how suits and rafts help.'),
        ('IMO Circular MSC.1/Circ.1206', 'How to prevent accidents with lifeboats, above all with hooks and in drills.'),
    ],
    'helideck': [
        ('CAP 437, UK Civil Aviation Authority', 'Standards for offshore helicopter landing areas.'),
    ],
    'tankcargo': [
        ('ISGOTT, International Safety Guide for Oil Tankers and Terminals', 'Safe cargo handling, inert gas and tank cleaning.'),
        ('MARPOL, Annex I', 'Prevention of oil pollution from ships.'),
    ],
    'stowage': [
        ('IMO Code of Safe Practice for Cargo Stowage and Securing (CSS Code)', 'Stowing and lashing cargo, containers included.'),
    ],
    'roro': [
        ('IMO Code of Safe Practice for Cargo Stowage and Securing (CSS Code)', 'Stowing and lashing vehicles and other cargo.'),
    ],
    'pilot': [
        ('SOLAS, Chapter V, Regulation 23', 'Pilot transfer arrangements: pilot ladders and how they are rigged.'),
    ],
    'corrosion': [
        ('IMO Resolution MSC.215(82), PSPC', 'Performance standard for protective coatings in ballast tanks.'),
        ('ABS Guidance Notes on Cathodic Protection of Ships (2017)', 'Protection potentials, current densities, anodes and impressed current.'),
    ],
    'magnet': [
        ('J. J. Holmes, Reduction of a Ship\'s Magnetic Field Signatures (Morgan & Claypool)', 'Textbook: where the field of a ship comes from, and how coils and deperming make it smaller.'),
        ('Federation of American Scientists, Military Analysis Network: Degaussing', 'Short description of the coils and what each one does.'),
        ('NOAA, World Magnetic Model', 'Strength and direction of the Earth\'s field at any place.'),
    ],
    'sailing': [
        ('C. A. Marchaj, Aero-Hydrodynamics of Sailing (Adlard Coles)', 'Textbook: the forces on sails, keel and hull.'),
    ],
}

# sources shared by several pages, by short name
SRC = {
    'LL': ('International Convention on Load Lines 1966, and its 1988 Protocol', 'Freeboard, the load line mark and the seasonal zones.'),
    'CSS': ('IMO Code of Safe Practice for Cargo Stowage and Securing (CSS Code)', 'Stowing and securing cargo so it cannot shift at sea.'),
    'IMDG': ('IMDG Code', 'International Maritime Dangerous Goods Code: packing, marking and stowing dangerous goods.'),
    'VGM': ('SOLAS, Chapter VI, Regulation 2', 'The weight of every packed container must be checked before it is loaded.'),
    'OPEN': ('IMO MSC/Circ.608/Rev.1', 'Interim guidelines for open-top container ships.'),
    'RVEH': ('SOLAS, Chapter II-2, Regulation 20', 'Fire protection of vehicle and ro-ro spaces.'),
    'DAM': ('SOLAS, Chapter II-1, Part B-1', 'Subdivision and damage stability: staying afloat with flooded compartments.'),
    'STHLM': ('Stockholm Agreement 1996', 'Extra stability for ro-ro passenger ships in northern Europe, with water on the car deck.'),
    'SRTP': ('SOLAS, Chapter II-2, Regulation 21', 'Safe return to port: after a limited fire, a large passenger ship must still be able to sail.'),
    'LSAP': ('SOLAS, Chapter III', 'Life-saving appliances and arrangements.'),
    'IBC': ('IBC Code', 'International Bulk Chemical Code: how chemical tankers are built and equipped.'),
    'MAR2': ('MARPOL, Annex II', 'Pollution by noxious liquid substances carried in bulk.'),
    'MAR1': ('MARPOL, Annex I, Regulation 19', 'Double hulls for oil tankers.'),
    'ISG': ('ISGOTT, International Safety Guide for Oil Tankers and Terminals', 'Safe cargo handling, inert gas and tank cleaning.'),
    'IGC': ('IGC Code', 'International Gas Carrier Code: tanks, materials and safety on ships that carry liquefied gas.'),
    'LGH': ('McGuire and White, Liquefied Gas Handling Principles on Ships and in Terminals (SIGTTO)', 'Textbook: gas tanks, boil-off gas and reliquefaction.'),
    'OSV': ('IMO Resolution MSC.235(82)', 'Guidelines for the design and construction of offshore supply vessels.'),
    'ISB': ('IMO Resolution MSC.415(97), amending the IS Code, Part B', 'Stability during anchor handling, towing, escort and lifting work.'),
    'TOW': ('IMO MSC/Circ.884', 'Guidelines for safe ocean towing.'),
    'CTA': ('Cape Town Agreement of 2012', 'Safety of fishing vessels of 24 metres and over.'),
    'FAO': ('FAO Code of Conduct for Responsible Fisheries (1995)', 'Fishing without emptying the sea: gear, by-catch and fish stocks.'),
    'MODU': ('IMO MODU Code 2009', 'Construction and equipment of mobile offshore drilling units.'),
    'JU': ('ISO 19905-1', 'Checking that a jack-up can stand safely at a given site: seabed, waves and wind.'),
    'DP': ('IMO MSC.1/Circ.1580', 'Guidelines for vessels and units with dynamic positioning, and the DP classes 1, 2 and 3.'),
    'WARR': ('DNV-ST-N001', 'Standard for marine operations: heavy lifts, transports and installation at sea.'),
    'FPSO': ('IMO Resolution MEPC.311(73)', 'How the oil pollution rules of MARPOL Annex I apply to FPSOs and storage units.'),
    'PIPE': ('DNV-ST-F101', 'Standard for submarine pipelines: design, laying and testing.'),
    'SOL12': ('SOLAS, Chapter XII', 'Additional safety measures for bulk carriers.'),
    'IMSBC': ('IMSBC Code', 'International Maritime Solid Bulk Cargoes Code: how each bulk cargo may be loaded and carried.'),
    'CSRr': (CSR, 'Structural rules for the holds, tanks, bulkheads and hatches of bulk carriers and oil tankers.'),
    'TAY': ('D. A. Taylor, Introduction to Marine Engineering (Butterworth-Heinemann)', 'Textbook: main engines, refrigeration and other ship systems.'),
    'EYR': (EYRES, 'Textbook: hull structure, framing systems and how ships are built.'),
    'MO43': ('Marine Order 43, Australian Maritime Safety Authority', 'Rules for ships that carry livestock: pens, air, water and stability.'),
    'MAR4': ('MARPOL, Annex IV', 'Sewage from ships, including drainage from spaces with live animals.'),
    'YD': ('L. Larsson, R. E. Eliasson and M. Orych, Principles of Yacht Design (Adlard Coles)', 'Textbook: hull, keel, rig and stability of yachts.'),
    'I12217': ('ISO 12217', 'Stability and buoyancy of small craft with a hull up to 24 metres long.'),
    'HENS': ('H. Hensen, Tug Use in Port (The Nautical Institute)', 'Textbook: types of tugs and how they assist ships.'),
    'POLAR': ('IMO Polar Code', 'Safety and pollution rules for ships in polar waters.'),
    'URI': ('IACS Unified Requirements I1 to I3', 'Polar classes: how strong the hull and machinery must be for ice.'),
    'DR68': ('DR-68, Guidelines for the assignment of reduced freeboards for dredgers', 'When a dredger may load deeper than other ships.'),
    'LONDON': ('London Convention 1972 and its 1996 Protocol', 'Dumping at sea, including dredged sand and silt.'),
    'BRAY': ('R. N. Bray, A. D. Bates and J. M. Land, Dredging: A Handbook for Engineers', 'Textbook: types of dredgers, soils and how much they can move.'),
    'ICPC': ('Recommendations of the International Cable Protection Committee (ICPC)', 'Planning, laying and repairing cables on the sea floor.'),
    'NSC': ('Naval Ship Code (NATO ANEP-77)', 'A safety standard for navy surface ships, based on the IMO rules.'),
    'RT': ('K. J. Rawson and E. C. Tupper, Basic Ship Theory (Butterworth-Heinemann)', 'Textbook: stability, strength and design of ships, warships included.'),
    'SUBM': ('R. Burcher and L. Rydill, Concepts in Submarine Design (Cambridge University Press)', 'Textbook: hull, buoyancy, propulsion and layout of submarines.'),
    'R27': ('COLREGs 1972, Rule 27', 'Lights and shapes for vessels that cannot easily get out of the way, such as those towing gear, diving or clearing mines.'),
    'WIND': ('IMO Intact Stability Code 2008 (IS Code), Part A, 2.3', 'The weather criterion: wind from the side and rolling in waves.'),
    'HSC': ('HSC Code 2000', 'International Code of Safety for High-Speed Craft.'),
    'SPS': ('IMO Special Purpose Ships Code 2008 (SPS Code)', 'Safety on ships that carry scientists, trainees or other special staff.'),
    'WB': ('Workboat Code Edition 3, UK Maritime and Coastguard Agency', 'Construction and equipment of small workboats and pilot boats.'),
    'V23': ('SOLAS, Chapter V, Regulation 23', 'Pilot transfer arrangements: pilot ladders and how they are rigged.'),
    'SAR': ('International Convention on Maritime Search and Rescue 1979 (SAR)', 'How countries organise rescue at sea.'),
    'IAM': ('IAMSAR Manual', 'International handbook for search and rescue by aircraft and ships.'),
    'LSA': ('LSA Code', 'International Life-Saving Appliance Code: lifeboats, liferafts and launching.'),
    'NFPA': ('NFPA 1925', 'Standard on marine fire-fighting vessels.'),
    'TRIN': ('ES-TRIN', 'European standard with technical requirements for inland navigation vessels.'),
    'DIVE': ('IMO Resolution MSC.548(107)', 'International Code of Safety for Diving Operations 2023.'),
    'JNCC': ('JNCC guidelines for geophysical surveys (2017)', 'Reducing the risk of harm to whales and dolphins from loud sound.'),
    'LRD': ('Lloyd’s Register, Rules for the Construction and Classification of Floating Docks', 'Strength, stability and equipment of floating docks.'),
    'MEG': ('OCIMF, Mooring Equipment Guidelines (MEG4)', 'Design and safe use of mooring lines, winches and fittings.'),
    'ROWE': ("R. W. Rowe, The Shiphandler's Guide (The Nautical Institute)", 'Textbook: pivot point, turning, berthing and anchoring.'),
    'CARL': ('J. S. Carlton, Marine Propellers and Propulsion (Butterworth-Heinemann)', 'Textbook: propellers, cavitation, noise and vibration.'),
    'MOLL': ('A. F. Molland, S. R. Turnock and D. A. Hudson, Ship Resistance and Propulsion (Cambridge University Press)', 'Textbook: friction, waves, propellers and power.'),
    'BSER': ('M. W. C. Oosterveld and P. van Oossanen, Further computer-analyzed data of the Wageningen B-screw series, International Shipbuilding Progress 22 (1975)', 'The tests behind the lab: thrust and torque of a whole family of propellers.'),
    'C981': ('IMO MSC/Circ.981', 'Guidelines for the design, construction and operation of passenger submersible craft.'),
    'BUSB': ('R. F. Busby, Manned Submersibles (Office of the Oceanographer of the Navy, 1976)', 'Textbook: pressure hulls, ballast, life support and the history of small submersibles.'),
    'SMBK': ('R. C. Smith and K. S. Baker, Optical properties of the clearest natural waters, Applied Optics 20 (1981)', 'How fast each colour of light fades in the clearest sea water; used in the depth lab.'),
    'NOAO': ('NOAA Ocean Service and Ocean Exploration, Ocean facts', 'Short, checked answers about the sea.'),
    'STEW': ('R. H. Stewart, Introduction to Physical Oceanography (Texas A&M University)', 'Free textbook about the sea.'),
    'FUEU': ('Regulation (EU) 2023/1805, FuelEU Maritime, Annex II', 'Greenhouse gas of each fuel from its source, and shore power in port.'),
    'IGF': ('IMO IGF Code, and the interim guidelines for methanol, fuel cells, hydrogen and ammonia', 'Safety rules for ships with these fuels.'),
    'H1701': ('IMO MSC.1/Circ.1701', 'Interim guidelines for the safety of ships using hydrogen as fuel (2026).'),
    'M1621': ('IMO MSC.1/Circ.1621', 'Interim guidelines for the safety of ships using methanol or ethanol as fuel (2020).'),
    'WASP': ('EMSA, Potential of Wind-Assisted Propulsion for Shipping (2023)', 'Rotor sails and other sails for cargo ships: how they work, what they save and which rules apply.'),
    'EMSAH': ('EMSA, Study investigating the safety of hydrogen as fuel on ships', 'Why the tank, the valves and the vent mast stand in the open air.'),
    'SBAT': ('University of Southampton, The Future of Batteries in the Marine Sector', 'How much of the electricity reaches the propeller of a battery ferry.'),
    'DOEH': ('U.S. Department of Energy, technical targets and program records on hydrogen', 'Electricity needed to make hydrogen and to cool it until it is liquid.'),
    'MASSC': ('IMO Resolution MSC.595(111), International Code of Safety for Maritime Autonomous Surface Ships (MASS Code)', 'The world safety code for autonomous cargo ships, voluntary since 1 July 2026.'),
    'SENSR': ('S. Thombre and others, Sensors and AI Techniques for Situational Awareness in Autonomous Ships: A Review (IEEE, 2022)', 'What each sensor is good at, and how they are combined.'),
    'COLB': ('COLREGs 1972, Part B, Rules 5 to 19', 'Look-out, risk of collision, narrow channels, who gives way, and sailing in fog.'),
    'MACK': ('K. V. Mackenzie, Nine-term equation for sound speed in the oceans, Journal of the Acoustical Society of America 70 (1981)', 'The speed of sound used in this lesson.'),
    'STEER': ('SOLAS, Chapter II-1, Regulation 29', 'Steering gear: how fast and how far it must turn the rudder.'),
    'MANO': ('IMO Resolution MSC.137(76)', 'Standards for ship manoeuvrability: turning circle, stopping and keeping course.'),
    'URA': ('IACS Unified Requirement A1', 'Anchoring equipment: how heavy the anchors and how long the chains must be.'),
    'PIANC': ('PIANC Report 106, Innovations in Navigation Lock Design (2009)', 'How modern locks are planned, filled and emptied.'),
    'URW': ('IACS Unified Requirement W11', 'Normal and higher strength hull structural steels.'),
}
PAGE_SRC = """
capricorn CSS IMDG LL
container CSS VGM OPEN
ferry DAM STHLM RVEH
tanker IBC MAR2
ahts ISB OSV TOW
fishing CTA FAO
jackup MODU JU
drillship MODU DP
semisub MODU DP
cranevessel ISB WARR DP
fpso FPSO
pipelay PIPE DP
bulk SOL12 IMSBC CSRr
vlcc MAR1 ISG CSRr
lng IGC LGH
reefer LL TAY
heavylift WARR CSS
cattle MO43 MAR4
cruise DAM SRTP LSAP
yacht YD I12217
tug ISB TOW HENS
icebreaker POLAR URI
dredger DR68 LONDON BRAY
cableship ICPC DP R27
frigate NSC RT
submarine SUBM
cutterdredger BRAY LONDON
carrier NSC RT
pctc RVEH CSS WIND
lpg IGC LGH
fastcat HSC
hydroferry IGF H1701 EMSAH
rotorship WASP M1621 LL
usv MASSC SENSR COLB
submersible C981 BUSB
research SPS R27
wtiv JU WARR ISB
pilotboat WB V23
sarboat SAR IAM
motoryacht I12217 YD
fireboat NFPA
pushboat TRIN
psv OSV DP
minehunter NSC R27
coaster LL IMSBC CSS
tallship SPS RT
dsv DIVE DP R27
seismic JNCC SPS R27
ctv WB
errv IAM LSA
hopper LONDON DR68
floatingdock LRD EYR
docking HENS MEG ROWE
propulsion MOLL CARL STEER
propeller CARL MOLL BSER
dive C981 BUSB SMBK
ocean NOAO STEW SMBK MACK
energy FUEU IGF SBAT DOEH
smart MASSC SENSR COLB
turning MANO ROWE
anchoring URA ROWE
locks PIANC
materials URW EYR
anchorhandling ISB OSV
trawl CTA FAO
"""
for _line in PAGE_SRC.split('\n'):
    if _line:
        _id, *_src = _line.split()
        assert _id not in REFS, _id
        REFS[_id] = [SRC[k] for k in _src]

def js(s):
    return "t('" + s.replace('\\', '\\\\').replace("'", "\\'") + "')"


def refs_js():
    rows = []
    for k, v in REFS.items():
        rows.append(f"    {k}: [" + ', '.join(f'[{js(a)}, {js(b)}]' for a, b in v) + ']')
    return 'function refsOf(id) {\n  const R = {\n' + ',\n'.join(rows) + '\n  };\n  return (R[id] || []).map(([s, w]) => ({ s, w }));\n}\n'


# worked examples, exam style. EX_JS is JavaScript: for each lesson id, a list of generators (R, f) => problem.
# R(default, low, high, step) gives the default on first view and a random value after "New numbers";
# f(x, decimals) formats a number for the reader's language. A problem is { q, steps, ans, dec, unit }.
# Every text is a t() or tf() literal, so tools/i18n/extract.py finds it.
EX_JS = r"""
function exOf(id) {
  const E = {
    stability: [
      (R, f) => { const L = R(9000, 7000, 12000, 500), kL = R(10.5, 9.5, 11.5, 0.1), C = R(40000, 25000, 50000, 1000), kC = R(5.0, 4.0, 6.5, 0.1), B = R(3000, 1000, 5000, 500), kB = R(0.9, 0.6, 1.0, 0.1);
        const mL = Math.round(L * kL), mC = Math.round(C * kC), mB = Math.round(B * kB), W = L + C + B, M = mL + mC + mB, KG = Math.round(M / W * 100) / 100;
        const v = { L: f(L, 0), kL: f(kL, 1), C: f(C, 0), kC: f(kC, 1), B: f(B, 0), kB: f(kB, 1), mL: f(mL, 0), mC: f(mC, 0), mB: f(mB, 0), W: f(W, 0), M: f(M, 0), KG: f(KG, 2) };
        return { q: tf('A bulk carrier has a light ship of {L} t with its centre of gravity {kL} m above the keel. She loads {C} t of iron ore with its centre of gravity at {kC} m, and {B} t of ballast in the double bottom at {kB} m. Find her KG.', v),
          steps: [t('Take moments about the keel: each weight times its height above the keel.'),
            tf('Light ship: {L} × {kL} = {mL} t·m. Ore: {C} × {kC} = {mC} t·m. Ballast: {B} × {kB} = {mB} t·m.', v),
            tf('Total weight: {L} + {C} + {B} = {W} t. Total moment: {mL} + {mC} + {mB} = {M} t·m.', v),
            tf('KG = total moment ÷ total weight = {M} ÷ {W} = {KG} m.', v)], ans: KG, dec: 2, unit: 'm' }; },
      (R, f) => { const D = R(30000, 15000, 60000, 1000), KM = R(10.6, 8, 14, 0.05), KG = Math.round((KM - R(2.4, 1, 3.5, 0.05)) * 100) / 100, F = R(2400, 1000, 6000, 100);
        const fsc = Math.round(F / D * 100) / 100, KGf = Math.round((KG + fsc) * 100) / 100, GM = Math.round((KM - KGf) * 100) / 100;
        const v = { D: f(D, 0), KM: f(KM, 2), KG: f(KG, 2), F: f(F, 0), fsc: f(fsc, 2), KGf: f(KGf, 2), GM: f(GM, 2) };
        return { q: tf('A ship of {D} t displacement has KM {KM} m and KG {KG} m. One ballast tank is part full, with a free surface moment of {F} t·m. Find her GM, corrected for free surface.', v),
          steps: [tf('The free surface correction is the free surface moment divided by the displacement: {F} ÷ {D} = {fsc} m.', v),
            tf('It acts as a rise of G: the fluid KG is {KG} + {fsc} = {KGf} m.', v),
            tf('GM = KM − fluid KG = {KM} − {KGf} = {GM} m.', v)], ans: GM, dec: 2, unit: 'm' }; },
      (R, f) => { const GM = R(1.2, 0.3, 2.5, 0.05), d = R(10, 4, 12, 1), sn = Math.round(Math.sin(d * Math.PI / 180) * 10000) / 10000, GZ = Math.round(GM * sn * 100) / 100;
        const v = { GM: f(GM, 2), d: f(d, 0), sn: f(sn, 4), GZ: f(GZ, 2) };
        return { q: tf('A ship with a GM of {GM} m is heeled {d}° by a gust of wind. Using the small-angle rule, find her righting lever GZ.', v),
          steps: [t('At small angles, up to about 10° to 15°, the metacentre M stays put, and GZ = GM × sin θ.'), tf('sin {d}° = {sn}.', v), tf('GZ = {GM} × {sn} = {GZ} m.', v)], ans: GZ, dec: 2, unit: 'm' }; }
    ],
    loadline: [
      (R, f) => { const D = R(40000, 10000, 80000, 2000), T = Math.round(D / (4 * R(200, 120, 320, 10))), FWA = Math.round(D / (4 * T));
        const v = { D: f(D, 0), T: f(T, 0), T4: f(4 * T, 0), FWA: f(FWA, 0) };
        return { q: tf('A ship floats at her summer load line with a displacement of {D} t. Her TPC, the tonnes needed to sink her one centimetre, is {T}. Find her fresh water allowance (FWA).', v),
          steps: [t('The fresh water allowance is how much deeper the ship floats in fresh water than in sea water: FWA (mm) = Δ ÷ (4 × TPC).'),
            tf('FWA = {D} ÷ (4 × {T}) = {D} ÷ {T4} = {FWA} mm.', v),
            tf('So in fresh water she may load until the summer mark is {FWA} mm under water: that is the F mark.', v)], ans: FWA, dec: 0, unit: 'mm' }; },
      (R, f) => { const FWA = R(200, 100, 300, 10), rho = R(1.01, 1.0, 1.02, 0.001), diff = Math.round((1.025 - rho) * 1000) / 1000, DWA = Math.round(FWA * diff / 0.025);
        const v = { FWA: f(FWA, 0), rho: f(rho, 3), diff: f(diff, 3), DWA: f(DWA, 0) };
        return { q: tf('A ship with an FWA of {FWA} mm loads in a dock where the water has a density of {rho} t/m³. How far may the summer mark be under water when she finishes loading?', v),
          steps: [t('Sea water is 1.025 t/m³ and fresh water 1.000 t/m³: a difference of 0.025.'),
            tf('The dock water allowance is the part of the FWA that matches this dock: DWA = FWA × (1.025 − {rho}) ÷ 0.025.', v),
            tf('DWA = {FWA} × {diff} ÷ 0.025 = {DWA} mm.', v),
            tf('At sea she will rise {DWA} mm, back to her summer mark.', v)], ans: DWA, dec: 0, unit: 'mm' }; },
      (R, f) => { const F = R(7.8, 4, 11, 0.05), tr = R(0.8, 0.1, 2, 0.1), A = Math.round((F + tr) * 100) / 100, m = Math.round((F + A) / 2 * 100) / 100;
        const v = { F: f(F, 2), A: f(A, 2), tr: f(tr, 2), m: f(m, 2) };
        return { q: tf('The draught marks read {F} m at the bow and {A} m at the stern. Find the mean draught.', v),
          steps: [tf('The mean of the forward and aft draughts: ({F} + {A}) ÷ 2 = {m} m.', v),
            tf('The difference, {A} − {F} = {tr} m, is the trim. The stern is deeper, so she trims by the stern.', v),
            t('For exact work the officers also correct for the hull bending (hogging or sagging), using the midship marks.')], ans: m, dec: 2, unit: 'm' }; }
    ],
    cargo: [
      (R, f) => { const T = R(30, 10, 80, 1), s = R(50, 10, 80, 1), W = T * s;
        const v = { T: f(T, 0), W: f(W, 0), s: f(s, 0), sm: f(s / 100, 2) };
        return { q: tf('A ship with a TPC of {T} t/cm loads another {W} t. How many centimetres deeper does she float?', v),
          steps: [t('TPC is the weight that sinks the ship one centimetre, at her present draught.'), tf('Sinkage = weight ÷ TPC = {W} ÷ {T} = {s} cm.', v),
            tf('She floats {s} cm, or {sm} m, deeper. This works for small changes, where the sides are nearly straight.', v)], ans: s, dec: 0, unit: 'cm' }; },
      (R, f) => { const S = R(12.2, 8, 15, 0.05), cm = R(40, 5, 90, 1), T = R(60, 20, 90, 1), now = Math.round((S - cm / 100) * 100) / 100, W = cm * T;
        const v = { t: f(now, 2), S: f(S, 2), T: f(T, 0), dm: f(cm / 100, 2), cm: f(cm, 0), W: f(W, 0) };
        return { q: tf('A bulk carrier floats at a mean draught of {t} m. Her summer draught is {S} m and her TPC is {T} t/cm. How much more cargo may she load?', v),
          steps: [tf('She may sink {S} − {t} = {dm} m = {cm} cm more.', v), tf('Each centimetre takes {T} t: {cm} × {T} = {W} t.', v),
            t('Before loading it, the officers check the trim and the stresses on the loading computer, as well as the draught.')], ans: W, dec: 0, unit: 't' }; }
    ],
    hogsag: [
      (R, f) => { const Z = R(40, 20, 80, 1), s = R(150, 80, 200, 1), M = s * Z;
        const v = { M: f(M, 0), Z: f(Z, 0), s: f(s, 0) };
        return { q: tf('In a hogging condition the hull girder carries a bending moment of {M} MN·m. The section modulus of the hull at the deck is {Z} m³. Find the bending stress in the deck.', v),
          steps: [t('A ship bends like a beam: stress = bending moment ÷ section modulus, σ = M ÷ Z.'), tf('σ = {M} MN·m ÷ {Z} m³ = {s} MN/m², which is {s} MPa.', v),
            t('In hogging the deck is pulled apart, so this is a tensile stress.')], ans: s, dec: 0, unit: 'MPa' }; },
      (R, f) => { const s = R(175, 150, 235, 5), Z = R(40, 20, 80, 1), M = s * Z;
        const v = { s: f(s, 0), Z: f(Z, 0), M: f(M, 0) };
        return { q: tf('The rules allow a bending stress of {s} MPa in the deck. With a section modulus of {Z} m³, what bending moment may the hull carry?', v),
          steps: [t('Turn σ = M ÷ Z round: M = σ × Z.'), tf('M = {s} MN/m² × {Z} m³ = {M} MN·m.', v),
            t('The loading computer keeps the still water bending moment below the allowed value, leaving room for the waves.')], ans: M, dec: 0, unit: 'MN·m' }; }
    ],
    stowage: [
      (R, f) => { const p2 = (n) => String(n).padStart(2, '0'), b = R(22, 1, 40, 1), r = R(4, 1, 12, 1), ti = [2, 4, 6, 8, 82, 84, 86, 88, 90][R(6, 0, 8, 1)];
        const v = { slot: p2(b) + p2(r) + p2(ti), b: p2(b), r: p2(r), t: p2(ti) };
        return { q: tf('A container is stowed in slot {slot}. Which row is it in?', v),
          steps: [tf('Split the number into three pairs: bay {b}, row {r}, tier {t}.', v),
            r % 2 ? tf('Row {r}: an odd number, so it is on the starboard side of the centre line.', v) : tf('Row {r}: an even number, so it is on the port side of the centre line.', v),
            ti >= 80 ? tf('Tier {t} is on deck: the deck tiers count 82, 84, 86 and up.', v) : tf('Tier {t} is in the hold: the hold tiers count 02, 04, 06 and up.', v)], ans: r, dec: 0, unit: '' }; },
      (R, f) => { const w = [R(30, 8, 32, 1), R(28, 8, 32, 1), R(26, 8, 32, 1), R(22, 8, 32, 1), R(20, 8, 32, 1)].sort((x, y) => y - x), S = w.reduce((x, y) => x + y, 0), o = R(6, 1, 12, 1), L = S - o;
        const v = { L: f(L, 0), a: f(w[0], 0), b: f(w[1], 0), c: f(w[2], 0), d: f(w[3], 0), e: f(w[4], 0), S: f(S, 0), o: f(o, 0) };
        return { q: tf('A stack on a hatch cover may weigh at most {L} t. The planner has put containers of {a}, {b}, {c}, {d} and {e} t in it. By how many tonnes is the stack over its limit?', v),
          steps: [tf('Add up the stack: {a} + {b} + {c} + {d} + {e} = {S} t.', v), tf('Over the limit: {S} − {L} = {o} t.', v),
            t('Swap a heavy box for a lighter one. Heavy boxes also belong low in the stack, for stability and for the lashings.')], ans: o, dec: 0, unit: 't' }; }
    ],
    tankcargo: [
      (R, f) => { const V = R(80000, 30000, 150000, 5000), n = R(3, 3, 4, 1), q = R(3000, 2000, 5000, 500), Q = n * q, h = Math.round(V / Q * 10) / 10;
        const v = { V: f(V, 0), n: f(n, 0), q: f(q, 0), Q: f(Q, 0), h: f(h, 1) };
        return { q: tf('A tanker carries {V} m³ of crude oil. She has {n} cargo pumps, each pumping {q} m³ an hour. How long does it take to discharge her, in hours?', v),
          steps: [tf('Together the pumps move {n} × {q} = {Q} m³ an hour.', v), tf('Time = {V} ÷ {Q} = {h} hours.', v),
            t('In practice it takes longer: the pumps slow down at the start and when draining the last oil from each tank.')], ans: h, dec: 1, unit: t('h') }; },
      (R, f) => { const V = R(30000, 5000, 60000, 1000), r = R(0.85, 0.78, 0.95, 0.01), m = Math.round(V * r);
        const v = { V: f(V, 0), r: f(r, 2), m: f(m, 0) };
        return { q: tf('A tank holds {V} m³ of oil with a density of {r} t/m³. What is the mass of the oil?', v),
          steps: [t('Mass = volume × density.'), tf('Mass = {V} × {r} = {m} t.', v),
            t('Oil expands as it warms, so a real cargo is measured with a correction to the volume at 15 °C.')], ans: m, dec: 0, unit: 't' }; }
    ]
  };
  return (E[id] || []).concat(exMore(id), exHydro(id), exResist(id), exDamage(id), exEnviron(id), exHandling(id), exTides(id), exMotions(id), exCavFat(id), exProtect(id), exNavigation(id), exEngine(id), exFire(id), exRadio(id), exPropeller(id), exDive(id), exOcean(id), exEnergy(id), exSmart(id), exEnclosed(id), exWatch(id), exWeather(id), exSecuring(id), exLifeboats(id));
}
"""

EX_LESSONS = ['stability', 'loadline', 'cargo', 'hogsag', 'stowage', 'tankcargo', 'hydro', 'damage', 'resist', 'environment', 'propulsion', 'anchoring', 'turning', 'tides', 'motions', 'corrosion', 'magnet', 'navigation', 'engine', 'fire', 'radio', 'propeller', 'enclosed', 'watch', 'weather', 'securing', 'lifeboats', 'dive', 'ocean', 'energy', 'smart']
EX_COUNT = 14 + EX_MORE_COUNT + HYD_EX_COUNT + RSL_EX_COUNT + DMG_EX_COUNT + ENV_EX_COUNT + HND_EX_COUNT + TID_EX_COUNT + MOT_EX_COUNT + CAV_EX_COUNT + PRO_EX_COUNT + NAV_EX_COUNT + ENG_EX_COUNT + FIR_EX_COUNT + RAD_EX_COUNT + PRL_EX_COUNT + DPL_EX_COUNT + OCL_EX_COUNT + FLL_EX_COUNT + SNL_EX_COUNT + ENC_EX_COUNT + WAT_EX_COUNT + WEA_EX_COUNT + SEC_EX_COUNT + LFB_EX_COUNT


def ex_js():
    return EX_JS.strip() + '\n' + EX_MORE.strip() + '\n' + HYD_EX.strip() + '\n' + RSL_EX.strip() + '\n' + DMG_EX.strip() + '\n' + ENV_EX.strip() + '\n' + HND_EX.strip() + '\n' + TID_EX.strip() + '\n' + MOT_EX.strip() + '\n' + CAV_EX.strip() + '\n' + PRO_EX.strip() + '\n' + NAV_EX.strip() + '\n' + ENG_EX.strip() + '\n' + FIR_EX.strip() + '\n' + RAD_EX.strip() + '\n' + PRL_EX.strip() + '\n' + DPL_EX.strip() + '\n' + OCL_EX.strip() + '\n' + FLL_EX.strip() + '\n' + SNL_EX.strip() + '\n' + ENC_EX.strip() + '\n' + WAT_EX.strip() + '\n' + WEA_EX.strip() + '\n' + SEC_EX.strip() + '\n' + LFB_EX.strip() + '\n'


def hs_js():
    """chkOf, physOf and prepOf: the high school data as t() literals, the options in their fixed shuffled order."""
    rows = []
    for k, qs in CHK.items():
        items = []
        for q, opts, why in qs:
            at = order(q, len(opts))
            shown = opts[1:at + 1] + [opts[0]] + opts[at + 1:]
            items.append('[' + js(q) + ', [' + ', '.join(js(o) for o in shown) + '], ' + str(at) + ', ' + js(why) + ']')
        rows.append(f'    {k}: [' + ', '.join(items) + ']')
    out = 'function chkOf(id) {\n  const C = {\n' + ',\n'.join(rows) + '\n  };\n  return C[id] || [];\n}\n'
    out += 'function physOf(id) {\n  const P = {\n' + ',\n'.join(f'    {k}: [{js(a)}, {js(b)}]' for k, (a, b) in PHYS.items()) + '\n  };\n  return P[id] || null;\n}\n'
    out += 'function prepOf(id) {\n  const P = {\n' + ',\n'.join(f'    {k}: [' + ', '.join(f'[{js(a)}, {js(b)}]' for a, b in v) + ']' for k, v in PREP.items()) + '\n  };\n  return P[id] || [];\n}\n'
    return out


HS_CODE = r"""
// ---------------- high school layer: check yourself under every lesson, the link to school physics, key words before a lab, and a worksheet to print
function hsPrint(L, qs, phys) {
  const esc = (x) => String(x).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  let st = document.getElementById('sk-print-css');
  if (!st) { st = document.createElement('style'); st.id = 'sk-print-css';
    st.textContent = '#sk-print{display:none}@media print{body>*:not(#sk-print){display:none!important}#sk-print{display:block!important;font:11.5pt/1.45 Georgia,serif;color:#000;background:#fff}'
      + '#sk-print h1{font:800 19pt Archivo,Arial,sans-serif;margin:0 0 6pt}#sk-print h2{font:700 13pt Archivo,Arial,sans-serif;margin:14pt 0 5pt}'
      + '#sk-print .who{display:flex;gap:24pt;margin:0 0 10pt}#sk-print .who span{flex:1;border-bottom:1px solid #000;padding-bottom:2pt}'
      + '#sk-print ol{margin:0;padding-left:18pt}#sk-print li{margin:0 0 7pt;break-inside:avoid}#sk-print .op{display:block;margin:2pt 0 0 4pt}'
      + '#sk-print .box{border:1px solid #000;padding:6pt 9pt;margin:8pt 0}#sk-print .key{break-before:page}#sk-print .ln{border-bottom:1px solid #000;height:22pt}}';
    document.head.appendChild(st); }
  let el = document.getElementById('sk-print');
  if (!el) { el = document.createElement('div'); el.id = 'sk-print'; document.body.appendChild(el); }
  const ABC = 'ABCD';
  let h = '<h1>' + esc(tf('Worksheet: {t}', { t: L.title })) + '</h1>'
    + '<div class="who"><span>' + esc(t('Name')) + ':</span><span>' + esc(t('Date')) + ':</span></div>'
    + '<h2>' + esc(t('Read')) + '</h2><ol>' + L.steps.map((x) => '<li><b>' + esc(x[0]) + '.</b> ' + esc(x[1]) + '</li>').join('') + '</ol>';
  if (phys) h += '<div class="box"><b>' + esc(t('Link to school physics')) + ': ' + esc(phys[0]) + '.</b> ' + esc(phys[1]) + '</div>';
  h += '<h2>' + esc(t('Check yourself')) + '</h2><ol>' + qs.map((q) => '<li>' + esc(q[0]) + q[1].map((o, j) => '<span class="op">☐ ' + ABC[j] + '. ' + esc(o) + '</span>').join('') + '</li>').join('') + '</ol>'
    + '<h2>' + esc(t('In your own words')) + '</h2><p>' + esc(t('Explain the most important idea of this lesson to someone who has never been on a ship.')) + '</p>'
    + '<div class="ln"></div><div class="ln"></div><div class="ln"></div><div class="ln"></div>'
    + '<div class="key"><h2>' + esc(tf('Answers: {t}', { t: L.title })) + '</h2><ol>' + qs.map((q) => '<li><b>' + ABC[q[2]] + '. ' + esc(q[1][q[2]]) + '</b> ' + esc(q[3]) + '</li>').join('') + '</ol></div>';
  el.innerHTML = h;
  window.print();
}
function hsBlock(comp, s) {
  if (s.view !== 'learn') return { on: false };
  const LS = lessonsData(), L = LS.find((x) => x.id === s.lesson) || LS[0], qs = chkOf(L.id), phys = physOf(L.id), prep = prepOf(L.id);
  const picks = ((s.chk || {})[L.id] || []).slice();
  // handlers can outlive a render: each pick reads the live state, and an answered question stays answered
  const pick = (qi, oi) => () => comp.setState((p) => { const all = Object.assign({}, p.chk), cur = (all[L.id] || []).slice();
    if (cur[qi] !== undefined && cur[qi] !== null) return {}; cur[qi] = oi; all[L.id] = cur; if (oi === qs[qi][2]) PROG.right(L.id, qi); return { chk: all }; });
  const ABC = 'ABCD';
  const items = qs.map(([q, opts, right, why], qi) => {
    const got = picks[qi], done = got !== undefined && got !== null;
    return { n: tf('Question {n} of {m}', { n: qi + 1, m: qs.length }), q,
      opts: opts.map((o, oi) => { const isR = oi === right, isP = oi === got;
        const look = !done ? 'border:1px solid #B9B09C;background:#FFFFFF;color:#0B2233;' : isR ? 'border:2px solid #2E7D4F;background:#E6F2EA;color:#0B2233;' : isP ? 'border:2px solid #B3261E;background:#FBE9E7;color:#0B2233;' : 'border:1px solid #E2DCCD;background:#FFFFFF;color:#6B7B86;';
        return { label: ABC[oi] + '. ' + o, pick: pick(qi, oi), pressed: isP ? 'true' : 'false', disabled: done ? 'true' : 'false',
          mark: done && isR ? '✓' : done && isP ? '✗' : '',
          style: 'display:flex;align-items:center;gap:10px;justify-content:space-between;text-align:left;min-height:44px;padding:8px 14px;border-radius:10px;font:inherit;font-size:15px;line-height:1.35;' + look + (done ? 'cursor:default;' : '') }; }),
      done, res: !done ? '' : got === right ? t('Right.') : tf('Not quite: the answer is {a}.', { a: ABC[right] }),
      resStyle: 'margin:0;font-weight:700;color:' + (got === right ? '#2E7D4F' : '#B3261E'), why };
  });
  const nDone = items.filter((x) => x.done).length, nRight = qs.filter((q, i) => picks[i] === q[2]).length, all = qs.length > 0 && nDone === qs.length;
  return { on: true,
    phys: phys ? { on: true, label: t('Link to school physics'), h: phys[0], p: phys[1] } : { on: false },
    chk: { on: qs.length > 0, h: t('Check yourself'), intro: t('Quick questions on this lesson. Pick an answer to see whether it is right, and why.'), items,
      all, score: tf('You got {n} of {m} right.', { n: nRight, m: qs.length }), scoreTip: nRight === qs.length ? t('Well done.') : t('Go through the steps of the lesson again, then try once more.'),
      retry: () => comp.setState((p) => ({ chk: Object.assign({}, p.chk, { [L.id]: [] }) })), retryLabel: t('Try again'),
      prog: progNote(L.id), print: () => hsPrint(L, qs, phys), printLabel: t('Print a worksheet'), printTip: t('Lesson, questions and a page of answers for the teacher.') },
    prepOn: prep.length > 0, prepAlone: ['lights', 'damage', 'environment', 'propulsion', 'anchoring', 'turning', 'tides', 'motions', 'corrosion', 'magnet', 'navigation', 'engine', 'fire', 'radio', 'enclosed', 'watch', 'weather', 'securing', 'lifeboats'].includes(L.id), prepH: t('Before you start: key words'), prep: prep.map(([w, d]) => ({ w, d })) };
}
"""

PHYS_TPL = """<!--SRC:phys--><sc-if value="{{hs.phys.on}}" hint-placeholder-val="{{ false }}">
<aside aria-label="{{hs.phys.label}}" style="background: #EAF1F4; border: 1px solid #C5D6DE; border-radius: 16px; padding: 14px 20px; display: flex; flex-direction: column; gap: 4px">
<p style="margin: 0; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #2D5466; font-weight: 700">{{hs.phys.label}}</p>
<p style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 18px; color: #0B2233">{{hs.phys.h}}</p>
<p style="margin: 0; color: #33444F; max-width: 760px">{{hs.phys.p}}</p>
</aside>
</sc-if><!--end SRC:phys-->"""

CHK_TPL = """<!--SRC:chk--><sc-if value="{{hs.chk.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{hs.chk.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-wrap: wrap; gap: 10px 16px; align-items: flex-start; justify-content: space-between">
<div style="display: flex; flex-direction: column; gap: 6px; flex: 1 1 300px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{hs.chk.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{hs.chk.intro}}</p>
</div>
<button onClick="{{hs.chk.print}}" title="{{hs.chk.printTip}}" style="min-height: 40px; padding: 0 14px; border-radius: 999px; border: 1px solid #D6CFBF; background: #FFFDF8; color: #0B2233; font: inherit; font-size: 14px; font-weight: 600">{{hs.chk.printLabel}}</button>
</div>
<sc-for list="{{hs.chk.items}}" as="cq" hint-placeholder-count="3">
<div style="display: flex; flex-direction: column; gap: 8px; padding-top: 14px; border-top: 1px solid #ECE6D8">
<p style="margin: 0; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #B8441A; font-weight: 700">{{cq.n}}</p>
<p style="margin: 0; color: #0B2233; font-weight: 600; max-width: 760px">{{cq.q}}</p>
<div role="group" aria-label="{{cq.q}}" style="display: flex; flex-direction: column; gap: 6px; max-width: 640px">
<sc-for list="{{cq.opts}}" as="op" hint-placeholder-count="3">
<button onClick="{{op.pick}}" aria-pressed="{{op.pressed}}" aria-disabled="{{op.disabled}}" style="{{op.style}}"><span>{{op.label}}</span><span aria-hidden="true" style="font-weight: 800">{{op.mark}}</span></button>
</sc-for>
</div>
<div aria-live="polite">
<sc-if value="{{cq.done}}" hint-placeholder-val="{{ false }}">
<p style="{{cq.resStyle}}">{{cq.res}}</p>
<p style="margin: 2px 0 0; color: #33444F; max-width: 760px">{{cq.why}}</p>
</sc-if>
</div>
</div>
</sc-for>
<sc-if value="{{hs.chk.all}}" hint-placeholder-val="{{ false }}">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px 16px; padding: 12px 16px; background: #F3F0E8; border-radius: 10px">
<p style="margin: 0; font-weight: 800; color: #0B2233">{{hs.chk.score}} <span style="font-weight: 400; color: #33444F">{{hs.chk.scoreTip}}</span></p>
<button onClick="{{hs.chk.retry}}" style="min-height: 40px; padding: 0 16px; border-radius: 999px; border: 1px solid #0B2233; background: #0B2233; color: #F3F0E8; font: inherit; font-size: 14px; font-weight: 600">↻ {{hs.chk.retryLabel}}</button>
</div>
</sc-if>
<sc-if value="{{hs.chk.prog.on}}" hint-placeholder-val="{{ false }}"><p style="margin: 0; font-size: 14px; color: #33444F" aria-live="polite"><span aria-hidden="true" style="color: #2E7D4F; font-weight: 800">{{hs.chk.prog.mark}}</span> {{hs.chk.prog.x}} <a href="#study/progress" style="color: #A63C14; font-weight: 700">{{hs.chk.prog.more}}</a></p></sc-if>
</section>
</sc-if><!--end SRC:chk-->"""

PREP_TPL = """<sc-if value="{{hs.prepOn}}" hint-placeholder-val="{{ false }}">
<details style="background: #F3F0E8; border-radius: 10px; padding: 10px 16px">
<summary style="cursor: pointer; font-weight: 700; color: #0B2233; min-height: 28px; display: list-item">{{hs.prepH}}</summary>
<dl style="margin: 8px 0 0; display: flex; flex-direction: column; gap: 8px">
<sc-for list="{{hs.prep}}" as="pw" hint-placeholder-count="4">
<div><dt style="font-weight: 700; color: #0B2233">{{pw.w}}</dt><dd style="margin: 0; color: #33444F">{{pw.d}}</dd></div>
</sc-for>
</dl>
</details>
</sc-if>
"""

# lessons without a lab show their key words above the worked examples
PREP_ALONE_TPL = '<!--SRC:prep--><sc-if value="{{hs.prepAlone}}" hint-placeholder-val="{{ false }}">\n' + PREP_TPL + '</sc-if><!--end SRC:prep-->'


CODE = r"""
// ---------------- worked examples under a lesson: type an answer and check it, open the worked solution, or ask for new numbers
function exRng(a) { return () => { a = (a + 0x6D2B79F5) | 0; let z = Math.imul(a ^ (a >>> 15), 1 | a); z = (z + Math.imul(z ^ (z >>> 7), 61 | z)) ^ z; return ((z ^ (z >>> 14)) >>> 0) / 4294967296; }; }
function exBlock(comp, s) {
  const list = s.view === 'learn' ? exOf(s.lesson) : [];
  if (!list.length) return { on: false };
  const loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase();
  const nf = (x, d) => (+x.toFixed(d)).toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d });
  const blank = { v: '', r: '', open: false, seed: 0, seen: false };
  const st = (k) => Object.assign({}, blank, (s.ex || {})[k]);
  // handlers can outlive a render, so each change reads the live state: f(current) gives the fields to change
  const set = (k, f) => comp.setState((p) => { const cur = Object.assign({}, blank, (p.ex || {})[k]);
    return { ex: Object.assign({}, p.ex, { [k]: Object.assign(cur, f(cur)) }) }; });
  // read "5,72", "5.72", "25,500" or "25.500": accept the answer if any reading of the number is close enough
  const near = (v, ans, dec, tl) => { const x = String(v).replace(/[\s ]/g, ''); if (!/^-?[0-9.,]+$/.test(x)) return false;
    const tol = tl != null ? tl : Math.max(Math.abs(ans) * 0.01, 0.5 * Math.pow(10, -dec));
    return [x.replace(/,/g, '.'), x.replace(/,/g, ''), x.replace(/\./g, '').replace(/,/g, '.')].some((c) => { const n = Number(c); return c !== '' && isFinite(n) && Math.abs(n - ans) <= tol; }); };
  // the problem for a seed: seed 0 gives the textbook numbers, any other seed a random set
  const make = (gen, seed) => { const rnd = exRng(seed * 7919 + 17);
    const R = (def, lo, hi, step) => { if (!seed) return def; const x = lo + Math.floor(rnd() * (Math.round((hi - lo) / step) + 1)) * step; return +x.toFixed(6); };
    return gen(R, nf); };
  const items = list.map((gen, i) => {
    const k = s.lesson + '-' + i, e = st(k), P = make(gen, e.seed), a = nf(P.ans, P.dec) + (P.unit ? ' ' + P.unit : '');
    const res = e.r === 'ok' ? tf('Right: {a}.', { a }) : e.r === 'no' ? t('Not yet. Check your steps, or open the worked solution.') : e.r === 'empty' ? t('Type your answer first.') : '';
    return { n: tf('Example {n}', { n: i + 1 }), tick: PROG.get().x[k] ? '✓ ' + t('Done') : '', q: P.q, unit: P.unit, value: e.v, inputLabel: tf('Your answer to example {n}', { n: i + 1 }),
      onInput: (ev) => { const v = ev.target.value; set(k, () => ({ v, r: '' })); },
      // the answer is worked out again from the live seed, so a click right after "New numbers" checks the new problem
      check: () => set(k, (c) => { const Q = make(gen, c.seed), r = String(c.v).trim() === '' ? 'empty' : near(c.v, Q.ans, Q.dec, Q.tol) ? 'ok' : 'no'; if (r === 'ok' && !c.seen) PROG.example(k); return { r }; }),
      fresh: () => set(k, (c) => { let n = 0; while (!n || n === c.seed) n = 1 + Math.floor(Math.random() * 1e9); return { seed: n, v: '', r: '', open: false, seen: false }; }),
      res, resStyle: 'margin:0;font-size:14px;font-weight:700;color:' + (e.r === 'ok' ? '#2E7D4F' : e.r === 'no' ? '#B3261E' : '#4A5A66'),
      open: e.open, openOn: e.open ? 'true' : 'false', toggle: () => set(k, (c) => ({ open: !c.open, seen: true })), toggleLabel: e.open ? t('Hide the worked solution') : t('Show the worked solution'),
      steps: P.steps.map((x, j) => ({ n: j + 1, x })), answer: tf('Answer: {a}', { a }) };
  });
  // a lesson with many examples shows the first four, and the rest on request
  const ak = 'all-' + s.lesson, all = !!(s.ex || {})[ak];
  return { on: true, h: t('Worked examples'), intro: t('Exam-style questions on this lesson. Work each one out on paper first, then check your answer. The worked solution shows every step. New numbers gives you the same question again with different values.'),
    checkLabel: t('Check'), freshLabel: t('New numbers'), items: all ? items : items.slice(0, 4),
    more: { on: items.length > 4, label: all ? t('Show fewer examples') : tf('Show all {n} worked examples', { n: items.length }), open: all ? 'true' : 'false',
      pick: () => comp.setState((p) => ({ ex: Object.assign({}, p.ex, { [ak]: !(p.ex || {})[ak] }) })) } };
}

// ---------------- the longitudinal strength lab: a box-shaped bulk carrier with seven holds; weight, buoyancy, shear force and bending moment along her
const LS = { L: 180, B: 32, RHO: 1.025, TS: 12.2, N: 360, G: 9.81 / 1000, SFLIM: 80, HOG: 1600, SAG: 2600, HMAX: 12000,
  // fixed weights [t, from, to] in metres from the stern: hull steel, machinery, deckhouse, forecastle, fuel and stores
  fixed: [[6000, 0, 180], [2000, 5, 25], [700, 3, 23], [300, 168, 180], [1500, 10, 25]],
  hold: (k) => [165 - 20 * k, 185 - 20 * k], DB: [14000, 25, 165], FP: [2500, 168, 180], AP: [1000, 0, 6] };
function lslCalc(v) {
  const items = LS.fixed.slice();
  v.h.forEach((w, i) => { const [a, b] = LS.hold(i + 1); items.push([w, a, b]); });
  items.push([v.db, LS.DB[1], LS.DB[2]], [v.fp, LS.FP[1], LS.FP[2]], [v.ap, LS.AP[1], LS.AP[2]]);
  const W = items.reduce((s, x) => s + x[0], 0), LCG = items.reduce((s, x) => s + x[0] * (x[1] + x[2]) / 2, 0) / W;
  // a box floats with a straight waterline: the centre of buoyancy moves L/12 x trim / draught, so trim puts it under G
  const Tm = W / (LS.RHO * LS.L * LS.B), d = 12 * Tm * (LCG - LS.L / 2) / LS.L, Ta = Tm - d / 2, Tf = Tm + d / 2;
  const N = LS.N, dx = LS.L / N, sf = [0], bm = [0], wq = [], bq = [];
  for (let i = 0; i < N; i++) { const x = (i + 0.5) * dx;
    let w = 0; for (const [m, a, b] of items) if (x > a && x < b) w += m / (b - a);
    const bb = LS.RHO * LS.B * (Ta + (Tf - Ta) * x / LS.L); wq.push(w); bq.push(bb);
    sf.push(sf[i] + (bb - w) * dx); bm.push(bm[i] + (sf[i] + sf[i + 1]) / 2 * dx); }
  // in MN and MN·m; the bending moment is counted positive when hogging
  return { W, Tm, Ta, Tf, sf: sf.map((x) => x * LS.G), bm: bm.map((x) => -x * LS.G), wq, bq };
}
function strengthLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'hogsag') return { on: false };
  const v = s.lsl, r = lslCalc(v), loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase();
  const nf = (x, d) => (+x.toFixed(d)).toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d });
  const set = (f) => comp.setState((p) => ({ lsl: Object.assign({}, p.lsl, f(p.lsl)) }));
  const btn = 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid #D6CFBF;background:#FFFDF8;color:#0B2233;';
  const px = (x) => 40 + x / LS.L * 580, f1 = (x) => x.toFixed(1);
  // the profile: deck at 18 m, 4 px a metre, keel at y 112
  const Y = (h) => 112 - h * 4, holds = v.h.map((w, i) => { const [a, b] = LS.hold(i + 1), fr = w / LS.HMAX, top = Y(16.5), bot = Y(1.8);
    return { x: f1(px(a) + 1.5), w: f1(px(b) - px(a) - 3), y: f1(top), h: f1(bot - top), fy: f1(bot - fr * (bot - top)), fh: f1(fr * (bot - top)), tx: f1((px(a) + px(b)) / 2), n: i + 1 }; });
  const tank = (cap, val, a, b, h0, h1) => { const fr = val / cap; return { x: f1(px(a)), w: f1(px(b) - px(a)), y: f1(Y(h0) - fr * (Y(h0) - Y(h1))), h: f1(fr * (Y(h0) - Y(h1))) }; };
  const prof = { holds, db: tank(LS.DB[0], v.db, 25, 165, 0, 1.8), fp: tank(LS.FP[0], v.fp, 168, 180, 0, 18), ap: tank(LS.AP[0], v.ap, 0, 6, 0, 18),
    hull: f1(px(0)) + ',' + Y(18) + ' ' + f1(px(180)) + ',' + Y(18) + ' ' + f1(px(180)) + ',' + Y(0) + ' ' + f1(px(0)) + ',' + Y(0),
    house: { x: f1(px(3)), w: f1(px(23) - px(3)) }, wl: 'M0 ' + f1(Y(r.Ta) - (Y(r.Tf) - Y(r.Ta)) * 40 / 580) + ' L640 ' + f1(Y(r.Tf) + (Y(r.Tf) - Y(r.Ta)) * 20 / 580) };
  prof.sea = '0,' + prof.wl.split(' ')[1] + ' 640,' + prof.wl.split(' ')[3] + ' 640,150 0,150';
  // the three charts share the x scale: weight and buoyancy (20..110), shear force around 205, bending moment around 355
  const pts = (arr, yf, step) => { const o = []; for (let i = 0; i < arr.length; i += step) o.push(f1(px(i * LS.L / (arr.length - 1))) + ',' + f1(yf(arr[i]))); return o.join(' '); };
  const wmax = Math.max(...r.wq, ...r.bq) * 1.05, yw = (q) => 110 - q / wmax * 88;
  const wpts = []; r.wq.forEach((q, i) => { wpts.push(f1(px(i * 0.5)) + ',' + f1(yw(q)), f1(px(i * 0.5 + 0.5)) + ',' + f1(yw(q))); });
  const sfAbs = r.sf.map(Math.abs), sfMax = Math.max(...sfAbs), sfAt = sfAbs.indexOf(sfMax), sfR = Math.max(LS.SFLIM * 1.25, sfMax * 1.1), ys = (q) => 205 - q * 50 / sfR;
  const hog = Math.max(0, ...r.bm), sag = Math.max(0, ...r.bm.map((q) => -q)), bmR = Math.max(LS.SAG * 1.35, hog * 1.1, sag * 1.1), yb = (q) => 355 - q * 50 / bmR;
  const hogP = hog / LS.HOG * 100, sagP = sag / LS.SAG * 100, isHog = hogP >= sagP, bmAt = r.bm.indexOf(isHog ? hog : -sag), sfP = sfMax / LS.SFLIM * 100;
  const bh = [25, 45, 65, 85, 105, 125, 145, 165].map((x) => ({ x: f1(px(x)) }));
  const chart = { wArea: f1(px(0)) + ',110 ' + wpts.join(' ') + ' ' + f1(px(180)) + ',110', bLine: pts(r.bq, yw, 4), sfLine: pts(r.sf, ys, 2), bmLine: pts(r.bm, yb, 2),
    sfHi: f1(ys(LS.SFLIM)), sfLo: f1(ys(-LS.SFLIM)), hogY: f1(yb(LS.HOG)), sagY: f1(yb(-LS.SAG)),
    sfDot: { x: f1(px(sfAt / 2)), y: f1(ys(r.sf[sfAt])), c: sfP > 100 ? '#B3261E' : '#E07B2A' }, bmDot: { x: f1(px(bmAt / 2)), y: f1(yb(r.bm[bmAt])), c: (isHog ? hogP : sagP) > 100 ? '#B3261E' : '#E07B2A' },
    holdsX: holds.map((h) => ({ x: h.tx, n: h.n })), bh,
    tW: t('Weight and buoyancy along the ship (t/m)'), tS: t('Shear force (MN)'), tB: t('Bending moment (MN·m)'), weight: t('Weight'), buoy: t('Buoyancy'), lim: t('allowed'),
    hogL: t('Hogging'), sagL: t('Sagging'), aft: t('Stern'), fore: t('Bow'),
    label: t('Charts of weight and buoyancy, shear force and bending moment along the ship, from the stern to the bow') };
  const row = (label, ok, val, need) => ({ label, val, need, mark: ok ? '✓' : '✗', markLabel: ok ? t('meets it') : t('fails'), style: 'font-weight:800;color:' + (ok ? '#2E7D4F' : '#B3261E') });
  const trim = r.Ta - r.Tf, trimTxt = Math.abs(trim) < 0.05 ? t('even keel') : nf(Math.abs(trim), 2) + ' m ' + (trim > 0 ? t('by the stern') : t('by the head'));
  const crit = [
    row(t('Largest shear force'), sfP <= 100, tf('{v} MN, {p}% of the allowed value', { v: nf(sfMax, 0), p: nf(sfP, 0) }), '≤ ' + nf(LS.SFLIM, 0) + ' MN'),
    row(isHog ? t('Largest bending moment, hogging') : t('Largest bending moment, sagging'), (isHog ? hogP : sagP) <= 100,
      tf('{v} MN·m, {p}% of the allowed value', { v: nf(isHog ? hog : sag, 0), p: nf(isHog ? hogP : sagP, 0) }), '≤ ' + nf(isHog ? LS.HOG : LS.SAG, 0) + ' MN·m'),
    row(t('Draught within the summer load line'), r.Tm <= LS.TS, nf(r.Tm, 2) + ' m', '≤ ' + nf(LS.TS, 1) + ' m')];
  const allOk = crit.every((c) => c.mark === '✓'), notes = [];
  notes.push(isHog ? t('The hull is hogging: the ends carry more weight than their buoyancy and droop, so the deck is stretched and the bottom squeezed.')
    : t('The hull is sagging: the middle carries more weight than its buoyancy and droops, so the deck is squeezed and the bottom stretched.'));
  if (sfP > 100) notes.push(t('The shear force peaks at a bulkhead between a heavy part of the ship and a light one, where the load changes suddenly. Spread the cargo more evenly.'));
  if (Math.min(r.Ta, r.Tf) < 0.3) notes.push(t('One end of the ship would lift out of the water: this simple model is no longer accurate there.'));
  else { if (r.Tf < 4.5) notes.push(tf('The forward draught is only {t} m: in a head sea the bow would slam into the waves. Take more ballast forward.', { t: nf(r.Tf, 2) }));
    if (r.Ta < 5.5) notes.push(tf('The aft draught is only {t} m: the propeller may not be fully under water.', { t: nf(r.Ta, 2) })); }
  if (Math.abs(trim) > 2) notes.push(t('A large trim makes the ship hard to handle and can put a draught mark out of reach of the port. Move weight towards the higher end.'));
  const holdSl = v.h.map((w, i) => ({ label: tf('Hold {n}', { n: i + 1 }), value: w, max: LS.HMAX, step: 250, show: nf(w, 0) + ' t',
    on: (e) => { const x = +e.target.value; set((p) => ({ h: p.h.map((q, j) => (j === i ? x : q)) })); } }));
  const tankSl = [['db', t('Ballast in the double bottom'), LS.DB[0]], ['fp', t('Fore peak tank'), LS.FP[0]], ['ap', t('Aft peak tank'), LS.AP[0]]].map(([k, label, max]) => ({ label, value: v[k], max, step: 100, show: nf(v[k], 0) + ' t',
    on: (e) => { const x = +e.target.value; set(() => ({ [k]: x })); } }));
  const Z = [0, 0, 0, 0, 0, 0, 0];
  const presets = [[t('All holds alike'), { h: Z.map(() => 8000), db: 0, fp: 0, ap: 0 }], [t('Alternate holds, heavy ore'), { h: [12000, 0, 12000, 0, 12000, 0, 12000], db: 0, fp: 0, ap: 0 }],
    [t('In ballast'), { h: Z.slice(), db: 14000, fp: 2500, ap: 1000 }], [t('Heavy weather ballast, hold 4 flooded'), { h: [0, 0, 0, 10500, 0, 0, 0], db: 14000, fp: 2500, ap: 1000 }], [t('Cargo in the middle holds only'), { h: [0, 0, 12000, 12000, 12000, 0, 0], db: 0, fp: 0, ap: 0 }],
    [t('Cargo in the end holds only'), { h: [12000, 12000, 0, 0, 0, 12000, 12000], db: 0, fp: 0, ap: 0 }]].map(([label, o]) => ({ label, style: btn, pick: () => set(() => o) }));
  return { on: true, h: t('Try it: bend the hull girder'),
    intro: t('Put cargo in the seven holds and water in the ballast tanks, and watch how weight and buoyancy are spread along the ship. Where they do not match, the hull is sheared and bent. The lab checks the largest shear force and bending moment against the allowed values, as the loading computer does before the ship sails.'),
    model: t('The ship is a box 180 m long and 32 m wide, with seven holds of 20 m. She weighs 9,000 t empty, and carries 1,500 t of fuel and stores aft. The lab shows the loads in still water; at sea the waves add to them, which is why the allowed values leave a margin.'),
    presetsLabel: t('Start from:'), presets, holdsLabel: t('Cargo in each hold'), tanksLabel: t('Ballast'), holdSl, tankSl,
    profLabel: tf('The ship from the side, bow to the right, floating at {a} m aft and {f} m forward', { a: nf(r.Ta, 2), f: nf(r.Tf, 2) }), prof, chart,
    resultsLabel: t('Loading condition'),
    results: [[t('Displacement'), nf(r.W, 0) + ' t'], [t('Draught aft'), nf(r.Ta, 2) + ' m'], [t('Draught forward'), nf(r.Tf, 2) + ' m'], [t('Mean draught'), nf(r.Tm, 2) + ' m'], [t('Trim'), trimTxt]].map(([k, val]) => ({ k, v: val })),
    critLabel: t('Hull strength in still water'), crit, needLabel: t('needed'),
    verdict: allOk ? t('This loading keeps the hull within its allowed strength: the ship may sail.') : t('This loading overstresses the hull or loads her too deep: change it before the ship sails.'),
    verdictStyle: 'margin:0;padding:10px 14px;border-radius:10px;font-weight:700;' + (allOk ? 'background:#E3F1E8;color:#1F5C38' : 'background:#F9E3E1;color:#8C1D18'),
    notes: notes.map((x) => ({ x })) };
}

// ---------------- the stability lab: a box-shaped bulk carrier, loaded with sliders; exact GZ by clipping the heeled section
const LAB = { L: 180, B: 32, D: 18, TS: 12.2, RHO: 1.025, LS: [9000, 10.5], KG: { ore: 5.0, grain: 9.8 },
  DB: [9000, 0.9, 7380], TT: [6000, 15.5, 922], DK: [12000, 21] };
// the underwater part of the section heeled by phi (radians) to starboard, at displacement area A; returns [area, centroid, c, polygon]
function labUnder(phi, A) {
  const { B, D } = LAB, R = [[-B / 2, 0], [B / 2, 0], [B / 2, D], [-B / 2, D]], u = [-Math.sin(phi), Math.cos(phi)], d = (p) => u[0] * p[0] + u[1] * p[1];
  const clip = (c) => { const o = []; for (let i = 0; i < 4; i++) { const p = R[i], q = R[(i + 1) % 4], a = c - d(p), b = c - d(q);
    if (a >= 0) o.push(p); if ((a >= 0) !== (b >= 0)) { const k = a / (a - b); o.push([p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k]); } } return o; };
  const props = (P) => { let a = 0, x = 0, y = 0; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], cr = p[0] * q[1] - q[0] * p[1]; a += cr; x += (p[0] + q[0]) * cr; y += (p[1] + q[1]) * cr; }
    a /= 2; return a ? [a, [x / (6 * a), y / (6 * a)]] : [0, [0, 0]]; };
  let lo = Math.min(...R.map(d)), hi = Math.max(...R.map(d));
  for (let k = 0; k < 50; k++) { const m = (lo + hi) / 2; if (props(clip(m))[0] < A) lo = m; else hi = m; }
  const P = clip((lo + hi) / 2), [a, c] = props(P); return [a, c, (lo + hi) / 2, P];
}
function labCalc(v) {
  const W = [LAB.LS, [v.cargo, LAB.KG[v.type]], [v.db, LAB.DB[1]], [v.ts, LAB.TT[1]], [v.deck, LAB.DK[1]]];
  const disp = W.reduce((s, w) => s + w[0], 0), KG = W.reduce((s, w) => s + w[0] * w[1], 0) / disp;
  const slack = (x, max) => x > 0 && x < max, FSM = (slack(v.db, LAB.DB[0]) ? LAB.DB[2] : 0) + (slack(v.ts, LAB.TT[0]) ? LAB.TT[2] : 0);
  const KGf = KG + FSM / disp, T = disp / (LAB.RHO * LAB.L * LAB.B), KB = T / 2, BM = LAB.B * LAB.B / (12 * T), KM = KB + BM, GM = KM - KGf, A = LAB.B * T;
  const gz = []; for (let deg = 0; deg <= 60; deg++) { const ph = deg * Math.PI / 180, [, c] = labUnder(ph, A); gz.push(Math.cos(ph) * c[0] + Math.sin(ph) * (c[1] - KGf)); }
  const area = (a, b) => { let s = 0; for (let k = a; k < b; k++) s += (gz[k] + gz[k + 1]) / 2 * Math.PI / 180; return s; };
  let mx = 0; for (let k = 1; k <= 60; k++) if (gz[k] > gz[mx]) mx = k;
  const gz30 = Math.max(...gz.slice(30));
  return { disp, KG, FSM, KGf, T, KB, BM, KM, GM, gz, A30: area(0, 30), A40: area(0, 40), A3040: area(30, 40), gz30, mx, deckEdge: Math.atan2(LAB.D - T, LAB.B / 2) * 180 / Math.PI };
}
function stabLab(comp, s) {
  if (s.view !== 'learn' || s.lesson !== 'stability') return { on: false };
  const v = s.lab, r = labCalc(v), loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase();
  const nf = (x, d) => (+x.toFixed(d)).toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d });
  const set = (o) => comp.setState((p) => ({ lab: Object.assign({}, p.lab, o) }));
  const btn = (on) => 'min-height:40px;padding:0 14px;border-radius:999px;font:inherit;font-size:14px;font-weight:600;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8;' : '#D6CFBF;background:#FFFDF8;color:#0B2233;');
  const slider = (k, label, max, step, unit, note) => ({ label, value: v[k], min: 0, max, step, show: nf(v[k], 0) + ' ' + unit, note: note || '', on: (e) => set({ [k]: +e.target.value }) });
  const slackDB = v.db > 0 && v.db < LAB.DB[0], slackTT = v.ts > 0 && v.ts < LAB.TT[0];
  // the heeled section, in metres, turned to the screen: 5 px a metre, the middle of the hull at (160, 130)
  const ph = v.heel * Math.PI / 180, [, bc, c] = labUnder(ph, LAB.B * r.T), sn = Math.sin(ph), cs = Math.cos(ph);
  const E = (p) => [p[0] * cs + p[1] * sn, -p[0] * sn + p[1] * cs], mid = E([0, LAB.D / 2]);
  const S = (e) => [160 + (e[0] - mid[0]) * 5, 130 - (e[1] - mid[1]) * 5], SP = (p) => S(E(p)), pts = (a) => a.map((q) => q[0].toFixed(1) + ',' + q[1].toFixed(1)).join(' ');
  const hull = pts([[-16, 0], [16, 0], [16, 18], [-16, 18]].map(SP)), wy = S([0, c])[1], G = SP([0, r.KGf]), Bp = SP(bc), Z = [Bp[0], G[1]];
  // the GZ curve: 0..60° across 40..300, GZ from lo to hi down 170..20
  const gmax = Math.max(1, ...r.gz), gmin = Math.min(0, ...r.gz), step = (gmax - gmin) <= 2 ? 0.5 : (gmax - gmin) <= 6 ? 1 : 2;
  const lo = Math.floor(gmin / step - 1e-9) * step, hi = Math.ceil(gmax / step - 1e-9) * step, X = (d) => 40 + d / 60 * 260, Y = (g) => 170 - (g - lo) / (hi - lo) * 150;
  const curve = r.gz.map((g, d) => X(d).toFixed(1) + ',' + Y(g).toFixed(1)).join(' ');
  const gmEnd = Math.max(0, Math.min(57.3, r.GM > 0 ? hi * 57.3 / r.GM : 57.3)), gmLine = 'M' + X(0) + ' ' + Y(0).toFixed(1) + ' L' + X(gmEnd).toFixed(1) + ' ' + Y(r.GM * gmEnd / 57.3).toFixed(1);
  const yt = []; for (let k = 0; k <= Math.round((hi - lo) / step); k++) { const g = lo + k * step; yt.push({ y: Y(g).toFixed(1), ty: (Y(g) + 4).toFixed(1), label: nf(Math.abs(g) < 1e-9 ? 0 : g, step < 1 ? 1 : 0) }); }
  const crit = [
    [t('Area under the GZ curve up to 30°'), r.A30, 0.055, 3, 'm·rad'], [t('Area under the GZ curve up to 40°'), r.A40, 0.09, 3, 'm·rad'],
    [t('Area between 30° and 40°'), r.A3040, 0.03, 3, 'm·rad'], [t('Largest GZ at 30° or more'), r.gz30, 0.2, 2, 'm'],
    [t('Angle of the largest GZ'), r.mx, 25, 0, '°'], [t('Initial GM, free surface included'), r.GM, 0.15, 2, 'm']
  ].map(([label, val, need, d, u]) => { const ok = val >= need; const sp = u === '°' ? '' : ' '; return { label, val: nf(val, d) + sp + u, need: '≥ ' + nf(need, d) + sp + u, mark: ok ? '✓' : '✗', markLabel: ok ? t('meets it') : t('fails'),
    style: 'font-weight:800;color:' + (ok ? '#2E7D4F' : '#B3261E') }; });
  const draughtOk = r.T <= LAB.TS, allOk = crit.every((x) => x.mark === '✓') && draughtOk;
  const notes = [];
  if (!draughtOk) notes.push(tf('The draught is {t} m: deeper than the summer load line at {s} m. Take some weight off.', { t: nf(r.T, 2), s: nf(LAB.TS, 1) }));
  if (slackDB || slackTT) notes.push(tf('Part-full ballast tanks: the water sloshing to the low side raises G by {f} m (the free surface effect). Tanks are kept full or empty at sea.', { f: nf(r.FSM / r.disp, 2) }));
  if (r.GM > 3) notes.push(t('A very large GM makes the ship stiff: she snaps back upright quickly and rolls hard, which is hard on the crew and the cargo. Heavy ore cargoes do this; some ballast high up in the topside tanks eases it.'));
  if (r.deckEdge < 30) notes.push(tf('The deck edge goes under at about {d}°. Past that the waterplane narrows, so GZ grows more slowly and later falls.', { d: nf(r.deckEdge, 0) }));
  const presets = [
    [t('Iron ore, holds full'), { type: 'ore', cargo: 55000, db: 0, ts: 0, deck: 0 }], [t('Grain, holds full'), { type: 'grain', cargo: 45000, db: 0, ts: 0, deck: 0 }],
    [t('Grain and logs on deck'), { type: 'grain', cargo: 45000, db: 0, ts: 0, deck: 12000 }], [t('In ballast'), { type: 'ore', cargo: 0, db: 9000, ts: 6000, deck: 0 }],
    [t('Too much on deck'), { type: 'grain', cargo: 55000, db: 0, ts: 3000, deck: 12000 }]
  ].map(([label, o]) => ({ label, pick: () => set(o), style: btn(false) }));
  return { on: true, h: t('Try it: load a bulk carrier'),
    intro: t('Load the ship with the sliders and watch the centre of gravity G, the metacentric height GM and the curve of righting levers GZ change. The lab checks the IS Code general criteria, as a ship\'s loading computer does before she sails.'),
    model: t('The ship is a box 180 m long, 32 m wide and 18 m deep, with an empty weight of 9,000 t. A real ship has a shaped hull and her own stability booklet, but the physics is the same. Grain shift and wind are left out.'),
    presetsLabel: t('Start from:'), presets,
    typeLabel: t('Cargo in the holds'), types: [['ore', t('Iron ore: heavy, a low heap')], ['grain', t('Grain: light, holds full')]].map(([k, label]) => ({ label, on: v.type === k ? 'true' : 'false', pick: () => set({ type: k }), style: btn(v.type === k) })),
    sliders: [slider('cargo', t('Cargo in the holds'), 55000, 500, 't'), slider('db', t('Ballast in the double bottom'), LAB.DB[0], 250, 't', slackDB ? t('part full') : ''),
      slider('ts', t('Ballast in the topside tanks'), LAB.TT[0], 250, 't', slackTT ? t('part full') : ''), slider('deck', t('Cargo on deck (logs or steel)'), LAB.DK[0], 250, 't')],
    heel: { label: t('Heel angle'), value: v.heel, show: nf(v.heel, 0) + '°', on: (e) => set({ heel: +e.target.value }) },
    figLabel: tf('The midship section heeled {d}° to starboard, seen from astern', { d: nf(v.heel, 0) }),
    hull, wy: wy.toFixed(1), wh: Math.max(0, 260 - wy).toFixed(1), gx: G[0].toFixed(1), gy: G[1].toFixed(1), bx: Bp[0].toFixed(1), by: Bp[1].toFixed(1), zx: Z[0].toFixed(1), zy: Z[1].toFixed(1),
    gzLine: 'M' + G[0].toFixed(1) + ' ' + G[1].toFixed(1) + ' L' + Z[0].toFixed(1) + ' ' + Z[1].toFixed(1),
    wLine: 'M' + G[0].toFixed(1) + ' ' + G[1].toFixed(1) + ' L' + G[0].toFixed(1) + ' ' + (G[1] + 34).toFixed(1), bLine: 'M' + Bp[0].toFixed(1) + ' ' + Bp[1].toFixed(1) + ' L' + Bp[0].toFixed(1) + ' ' + (Bp[1] - 34).toFixed(1),
    gzNow: tf('GZ at {d}°: {g} m', { d: nf(v.heel, 0), g: nf(r.gz[v.heel], 2) }),
    chartLabel: t('Curve of righting levers (GZ) from 0° to 60° of heel'), axisX: t('Heel angle (°)'), axisY: t('GZ (m)'), gmLabel: t('slope of GM'),
    curve, gmLine, yt, zero: Y(0).toFixed(1), mx: X(v.heel).toFixed(1), my: Y(r.gz[v.heel]).toFixed(1), x30: X(30), x40: X(40),
    resultsLabel: t('Loading condition'),
    results: [[t('Displacement'), nf(r.disp, 0) + ' t'], [t('Mean draught'), nf(r.T, 2) + ' m'], [t('KG, centre of gravity above the keel'), nf(r.KG, 2) + ' m'],
      [t('Free surface correction'), nf(r.FSM / r.disp, 2) + ' m'], [t('KM, metacentre above the keel'), nf(r.KM, 2) + ' m'], [t('GM, metacentric height'), nf(r.GM, 2) + ' m']].map(([k, val]) => ({ k, v: val })),
    critLabel: t('IS Code 2008, general criteria'), crit, needLabel: t('needed'),
    draught: { label: t('Draught within the summer load line'), val: nf(r.T, 2) + ' m', need: '≤ ' + nf(LAB.TS, 1) + ' m', mark: draughtOk ? '✓' : '✗', markLabel: draughtOk ? t('meets it') : t('fails'), style: 'font-weight:800;color:' + (draughtOk ? '#2E7D4F' : '#B3261E') },
    verdict: allOk ? t('This loading meets the criteria: the ship may sail.') : t('This loading fails: change it before the ship sails.'),
    verdictStyle: 'margin:0;padding:10px 14px;border-radius:10px;font-weight:700;' + (allOk ? 'background:#E3F1E8;color:#1F5C38' : 'background:#F9E3E1;color:#8C1D18'),
    notes: notes.map((x) => ({ x })) };
}
"""

SRC_SHIP = """<!--SRC:ship--><sc-if value="{{hasRefs}}" hint-placeholder-val="{{ false }}">
<p style="margin: 14px 0 2px; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #4A5A66">{{ui.refs}}</p>
<ul style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column">
<sc-for list="{{refs}}" as="r" hint-placeholder-count="3">
<li style="padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 13px; line-height: 1.45"><strong style="display: block; color: #0B2233">{{r.s}}</strong><span style="color: #4A5A66">{{r.w}}</span></li>
</sc-for>
</ul>
<p style="margin: 6px 0 0; font-size: 12px; color: #4A5A66">{{ui.refsNote}}</p>
</sc-if><!--end SRC:ship-->"""

SRC_LESSON = """<!--SRC:lesson--><sc-if value="{{an.hasRefs}}" hint-placeholder-val="{{ false }}">
<div style="padding: 0 22px 18px; display: flex; flex-direction: column; gap: 4px">
<p style="margin: 0; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #4A5A66">{{ui.refs}}</p>
<ul style="margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column">
<sc-for list="{{an.refs}}" as="r" hint-placeholder-count="2">
<li style="padding: 6px 0; border-top: 1px solid #ECE6D8; font-size: 13px; line-height: 1.45"><strong style="color: #0B2233">{{r.s}}</strong> <span style="color: #4A5A66">· {{r.w}}</span></li>
</sc-for>
</ul>
</div>
</sc-if><!--end SRC:lesson-->"""

LAB_TPL = """<!--SRC:lab--><sc-if value="{{lab.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{lab.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{lab.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{lab.intro}}</p>
</div>
""" + PREP_TPL + """<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center">
<span style="font-size: 13px; color: #4A5A66">{{lab.presetsLabel}}</span>
<sc-for list="{{lab.presets}}" as="pr" hint-placeholder-count="5">
<button onClick="{{pr.pick}}" style="{{pr.style}}">{{pr.label}}</button>
</sc-for>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 300px; display: flex; flex-direction: column; gap: 12px; min-width: 0">
<div style="display: flex; flex-direction: column; gap: 6px">
<span style="font-size: 13px; font-weight: 600; color: #0B2233">{{lab.typeLabel}}</span>
<div style="display: flex; flex-wrap: wrap; gap: 6px" role="group" aria-label="{{lab.typeLabel}}">
<sc-for list="{{lab.types}}" as="ty" hint-placeholder-count="2">
<button onClick="{{ty.pick}}" aria-pressed="{{ty.on}}" style="{{ty.style}}">{{ty.label}}</button>
</sc-for>
</div>
</div>
<sc-for list="{{lab.sliders}}" as="sl" hint-placeholder-count="4">
<label style="display: flex; flex-direction: column; gap: 2px; font-size: 13px; color: #0B2233">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{sl.label}} <em style="font-style: normal; color: #B8441A">{{sl.note}}</em></span><strong>{{sl.show}}</strong></span>
<input type="range" min="{{sl.min}}" max="{{sl.max}}" step="{{sl.step}}" value="{{sl.value}}" onChange="{{sl.on}}" style="width: 100%; accent-color: #B8441A">
</label>
</sc-for>
<dl style="margin: 4px 0 0; display: flex; flex-direction: column">
<p style="margin: 0 0 4px; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #4A5A66">{{lab.resultsLabel}}</p>
<sc-for list="{{lab.results}}" as="rs" hint-placeholder-count="6">
<div style="display: flex; justify-content: space-between; gap: 14px; padding: 6px 0; border-top: 1px solid #ECE6D8; font-size: 13px"><dt style="color: #4A5A66">{{rs.k}}</dt><dd style="margin: 0; font-weight: 700">{{rs.v}}</dd></div>
</sc-for>
</dl>
</div>
<div style="flex: 1 1 320px; display: flex; flex-direction: column; gap: 10px; min-width: 0">
<svg viewBox="0 0 320 260" role="img" aria-label="{{lab.figLabel}}" style="display: block; width: 100%; max-width: 420px; height: auto; background: #EEF3F5; border-radius: 10px">
<rect x="0" y="{{lab.wy}}" width="320" height="{{lab.wh}}" fill="#C8DBE4"></rect>
<polygon points="{{lab.hull}}" fill="#F3F0E8" fill-opacity=".85" stroke="#0B2233" stroke-width="2"></polygon>
<path d="M0 {{lab.wy}} L320 {{lab.wy}}" stroke="#4A7A8C" stroke-width="1.5"></path>
<path d="{{lab.wLine}}" stroke="#B3261E" stroke-width="2"></path><path d="{{lab.bLine}}" stroke="#2F5D7C" stroke-width="2"></path>
<path d="{{lab.gzLine}}" stroke="#E07B2A" stroke-width="3"></path>
<circle cx="{{lab.gx}}" cy="{{lab.gy}}" r="5" fill="#B3261E"></circle><text x="{{lab.gx}}" y="{{lab.gy}}" dx="-14" dy="-6" font-size="13" font-weight="700" fill="#B3261E">G</text>
<circle cx="{{lab.bx}}" cy="{{lab.by}}" r="5" fill="#2F5D7C"></circle><text x="{{lab.bx}}" y="{{lab.by}}" dx="8" dy="14" font-size="13" font-weight="700" fill="#2F5D7C">B</text>
<circle cx="{{lab.zx}}" cy="{{lab.zy}}" r="3.5" fill="#E07B2A"></circle><text x="{{lab.zx}}" y="{{lab.zy}}" dx="6" dy="-6" font-size="13" font-weight="700" fill="#E07B2A">Z</text>
</svg>
<label style="display: flex; flex-direction: column; gap: 2px; font-size: 13px; color: #0B2233">
<span style="display: flex; justify-content: space-between; gap: 10px"><span style="font-weight: 600">{{lab.heel.label}}</span><strong>{{lab.gzNow}}</strong></span>
<input type="range" min="0" max="60" step="1" value="{{lab.heel.value}}" onChange="{{lab.heel.on}}" style="width: 100%; accent-color: #E07B2A">
</label>
<svg viewBox="0 0 320 200" role="img" aria-label="{{lab.chartLabel}}" style="display: block; width: 100%; max-width: 420px; height: auto">
<rect x="40" y="20" width="260" height="150" fill="#FFFFFF" stroke="#D6CFBF"></rect>
<rect x="{{lab.x30}}" y="20" width="43.3" height="150" fill="#F3F0E8"></rect>
<sc-for list="{{lab.yt}}" as="tk" hint-placeholder-count="4">
<path d="M40 {{tk.y}} L300 {{tk.y}}" stroke="#ECE6D8"></path><text x="34" y="{{tk.ty}}" text-anchor="end" font-size="10" fill="#4A5A66">{{tk.label}}</text>
</sc-for>
<path d="M40 {{lab.zero}} L300 {{lab.zero}}" stroke="#8C979D"></path>
<text x="40" y="184" text-anchor="middle" font-size="10" fill="#4A5A66">0</text><text x="83.3" y="184" text-anchor="middle" font-size="10" fill="#4A5A66">10</text><text x="126.7" y="184" text-anchor="middle" font-size="10" fill="#4A5A66">20</text><text x="170" y="184" text-anchor="middle" font-size="10" fill="#4A5A66">30</text><text x="213.3" y="184" text-anchor="middle" font-size="10" fill="#4A5A66">40</text><text x="256.7" y="184" text-anchor="middle" font-size="10" fill="#4A5A66">50</text><text x="300" y="184" text-anchor="middle" font-size="10" fill="#4A5A66">60</text>
<text x="170" y="198" text-anchor="middle" font-size="10" font-weight="700" fill="#0B2233">{{lab.axisX}}</text>
<text x="42" y="14" font-size="10" font-weight="700" fill="#0B2233">{{lab.axisY}}</text>
<path d="{{lab.gmLine}}" stroke="#2F5D7C" stroke-width="1.5" stroke-dasharray="5 4"></path>
<polyline points="{{lab.curve}}" fill="none" stroke="#B8441A" stroke-width="2.5"></polyline>
<circle cx="{{lab.mx}}" cy="{{lab.my}}" r="4.5" fill="#E07B2A" stroke="#FFFFFF" stroke-width="1.5"></circle>
<text x="296" y="164" text-anchor="end" font-size="10" fill="#2F5D7C">- - {{lab.gmLabel}}</text>
</svg>
</div>
</div>
<div style="display: flex; flex-direction: column; gap: 8px">
<p style="margin: 0; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #4A5A66">{{lab.critLabel}}</p>
<div style="display: flex; flex-direction: column">
<sc-for list="{{lab.crit}}" as="cr" hint-placeholder-count="6">
<div style="display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px 14px; padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><span><span style="{{cr.style}}" aria-label="{{cr.markLabel}}">{{cr.mark}}</span> {{cr.label}}</span><span><strong>{{cr.val}}</strong> <span style="color: #4A5A66">({{lab.needLabel}} {{cr.need}})</span></span></div>
</sc-for>
<div style="display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px 14px; padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><span><span style="{{lab.draught.style}}" aria-label="{{lab.draught.markLabel}}">{{lab.draught.mark}}</span> {{lab.draught.label}}</span><span><strong>{{lab.draught.val}}</strong> <span style="color: #4A5A66">({{lab.needLabel}} {{lab.draught.need}})</span></span></div>
</div>
<p style="{{lab.verdictStyle}}" aria-live="polite">{{lab.verdict}}</p>
<sc-for list="{{lab.notes}}" as="nt" hint-placeholder-count="2">
<p style="margin: 0; font-size: 14px; color: #33444F">• {{nt.x}}</p>
</sc-for>
<p style="margin: 4px 0 0; font-size: 12px; color: #4A5A66">{{lab.model}}</p>
</div>
</section>
</sc-if><!--end SRC:lab-->"""

EX_TPL = """<!--SRC:ex--><sc-if value="{{ex.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{ex.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{ex.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{ex.intro}}</p>
</div>
<sc-for list="{{ex.items}}" as="it" hint-placeholder-count="3">
<div style="display: flex; flex-direction: column; gap: 10px; padding-top: 14px; border-top: 1px solid #ECE6D8">
<p style="margin: 0; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #B8441A; font-weight: 700">{{it.n}} <span style="color: #2E7D4F">{{it.tick}}</span></p>
<p style="margin: 0; color: #0B2233; max-width: 760px">{{it.q}}</p>
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px">
<input type="text" inputmode="decimal" autocomplete="off" value="{{it.value}}" onChange="{{it.onInput}}" aria-label="{{it.inputLabel}}" style="width: 130px; height: 40px; box-sizing: border-box; padding: 0 12px; border-radius: 8px; border: 1px solid #B9B09C; background: #FFFFFF; color: #0B2233; font: inherit; font-size: 15px">
<span style="font-weight: 600; color: #33444F">{{it.unit}}</span>
<button onClick="{{it.check}}" style="min-height: 40px; padding: 0 16px; border-radius: 999px; border: 1px solid #0B2233; background: #0B2233; color: #F3F0E8; font-weight: 600; font-size: 14px">{{ex.checkLabel}}</button>
<button onClick="{{it.fresh}}" style="min-height: 40px; padding: 0 14px; border-radius: 999px; border: 1px solid #D6CFBF; background: #FFFDF8; color: #0B2233; font-weight: 600; font-size: 14px">↻ {{ex.freshLabel}}</button>
<button onClick="{{it.toggle}}" aria-expanded="{{it.openOn}}" style="min-height: 40px; padding: 0 14px; border-radius: 999px; border: 1px solid #D6CFBF; background: #FFFDF8; color: #0B2233; font-weight: 600; font-size: 14px">{{it.toggleLabel}}</button>
</div>
<p style="{{it.resStyle}}" aria-live="polite">{{it.res}}</p>
<sc-if value="{{it.open}}" hint-placeholder-val="{{ false }}">
<div style="background: #F3F0E8; border-radius: 10px; padding: 12px 16px; display: flex; flex-direction: column; gap: 6px">
<ol style="margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 6px; color: #33444F; font-size: 15px; line-height: 1.5">
<sc-for list="{{it.steps}}" as="sp" hint-placeholder-count="3">
<li>{{sp.x}}</li>
</sc-for>
</ol>
<p style="margin: 0; font-weight: 800; color: #0B2233">{{it.answer}}</p>
</div>
</sc-if>
</div>
</sc-for>
<sc-if value="{{ex.more.on}}" hint-placeholder-val="{{ false }}">
<div style="padding-top: 14px; border-top: 1px solid #ECE6D8"><button onClick="{{ex.more.pick}}" aria-expanded="{{ex.more.open}}" style="min-height: 42px; padding: 0 18px; border-radius: 999px; border: 1px solid #0B2233; background: #FFFDF8; color: #0B2233; font: inherit; font-size: 14px; font-weight: 700">{{ex.more.label}}</button></div>
</sc-if>
</section>
</sc-if><!--end SRC:ex-->"""

LSL_TPL = """<!--SRC:lsl--><sc-if value="{{lsl.on}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{lsl.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{lsl.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{lsl.intro}}</p>
</div>
""" + PREP_TPL + """<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center">
<span style="font-size: 13px; color: #4A5A66">{{lsl.presetsLabel}}</span>
<sc-for list="{{lsl.presets}}" as="pr" hint-placeholder-count="5">
<button onClick="{{pr.pick}}" style="{{pr.style}}">{{pr.label}}</button>
</sc-for>
</div>
<div role="region" style="overflow-x: auto; margin: 0 -4px; padding: 0 4px" tabindex="0" aria-label="{{lsl.chart.label}}">
<svg viewBox="0 0 640 150" role="img" aria-label="{{lsl.profLabel}}" style="display: block; width: 100%; min-width: 540px; height: auto; background: #EEF3F5; border-radius: 10px">
<polygon points="{{lsl.prof.sea}}" fill="#C8DBE4"></polygon>
<rect x="{{lsl.prof.house.x}}" y="12" width="{{lsl.prof.house.w}}" height="28" fill="#F3F0E8" stroke="#0B2233" stroke-width="1.5"></rect>
<polygon points="{{lsl.prof.hull}}" fill="#F3F0E8" fill-opacity=".9" stroke="#0B2233" stroke-width="2"></polygon>
<rect x="{{lsl.prof.db.x}}" y="{{lsl.prof.db.y}}" width="{{lsl.prof.db.w}}" height="{{lsl.prof.db.h}}" fill="#4A7A8C"></rect>
<rect x="{{lsl.prof.fp.x}}" y="{{lsl.prof.fp.y}}" width="{{lsl.prof.fp.w}}" height="{{lsl.prof.fp.h}}" fill="#4A7A8C"></rect>
<rect x="{{lsl.prof.ap.x}}" y="{{lsl.prof.ap.y}}" width="{{lsl.prof.ap.w}}" height="{{lsl.prof.ap.h}}" fill="#4A7A8C"></rect>
<sc-for list="{{lsl.prof.holds}}" as="hd" hint-placeholder-count="7">
<rect x="{{hd.x}}" y="{{hd.y}}" width="{{hd.w}}" height="{{hd.h}}" fill="#FFFFFF" stroke="#8C979D"></rect>
<rect x="{{hd.x}}" y="{{hd.fy}}" width="{{hd.w}}" height="{{hd.fh}}" fill="#B8441A" fill-opacity=".8"></rect>
<text x="{{hd.tx}}" y="66" text-anchor="middle" font-size="13" font-weight="700" fill="#0B2233">{{hd.n}}</text>
</sc-for>
<path d="{{lsl.prof.wl}}" stroke="#2F5D7C" stroke-width="1.5"></path>
<text x="40" y="146" font-size="11" fill="#33444F">← {{lsl.chart.aft}}</text><text x="620" y="146" text-anchor="end" font-size="11" fill="#33444F">{{lsl.chart.fore}} →</text>
</svg>
<svg viewBox="0 0 640 430" role="img" aria-label="{{lsl.chart.label}}" style="display: block; width: 100%; min-width: 540px; height: auto; margin-top: 12px">
<rect x="40" y="18" width="580" height="92" fill="#FFFFFF" stroke="#D6CFBF"></rect>
<rect x="40" y="150" width="580" height="110" fill="#FFFFFF" stroke="#D6CFBF"></rect>
<rect x="40" y="300" width="580" height="110" fill="#FFFFFF" stroke="#D6CFBF"></rect>
<sc-for list="{{lsl.chart.bh}}" as="b" hint-placeholder-count="8">
<path d="M{{b.x}} 18 L{{b.x}} 110 M{{b.x}} 150 L{{b.x}} 260 M{{b.x}} 300 L{{b.x}} 410" stroke="#ECE6D8"></path>
</sc-for>
<text x="40" y="11" font-size="15" font-weight="700" fill="#0B2233">{{lsl.chart.tW}}</text>
<polygon points="{{lsl.chart.wArea}}" fill="#B8441A" fill-opacity=".25" stroke="#B8441A" stroke-width="1.5"></polygon>
<polyline points="{{lsl.chart.bLine}}" fill="none" stroke="#2F5D7C" stroke-width="2.5"></polyline>
<text x="616" y="12" text-anchor="end" font-size="13" fill="#B8441A">■ {{lsl.chart.weight}} <tspan fill="#2F5D7C">— {{lsl.chart.buoy}}</tspan></text>
<text x="40" y="144" font-size="15" font-weight="700" fill="#0B2233">{{lsl.chart.tS}}</text>
<path d="M40 205 L620 205" stroke="#8C979D"></path>
<path d="M40 {{lsl.chart.sfHi}} L620 {{lsl.chart.sfHi}} M40 {{lsl.chart.sfLo}} L620 {{lsl.chart.sfLo}}" stroke="#B3261E" stroke-width="1.2" stroke-dasharray="6 4"></path>
<text x="616" y="{{lsl.chart.sfHi}}" dy="-3" text-anchor="end" font-size="12" fill="#B3261E">{{lsl.chart.lim}}</text>
<polyline points="{{lsl.chart.sfLine}}" fill="none" stroke="#0B2233" stroke-width="2.2"></polyline>
<circle cx="{{lsl.chart.sfDot.x}}" cy="{{lsl.chart.sfDot.y}}" r="5" fill="{{lsl.chart.sfDot.c}}" stroke="#FFFFFF" stroke-width="1.5"></circle>
<text x="40" y="294" font-size="15" font-weight="700" fill="#0B2233">{{lsl.chart.tB}}</text>
<path d="M40 355 L620 355" stroke="#8C979D"></path>
<path d="M40 {{lsl.chart.hogY}} L620 {{lsl.chart.hogY}} M40 {{lsl.chart.sagY}} L620 {{lsl.chart.sagY}}" stroke="#B3261E" stroke-width="1.2" stroke-dasharray="6 4"></path>
<text x="44" y="312" font-size="12" fill="#4A5A66">↑ {{lsl.chart.hogL}}</text><text x="44" y="405" font-size="12" fill="#4A5A66">↓ {{lsl.chart.sagL}}</text>
<text x="616" y="{{lsl.chart.hogY}}" dy="-3" text-anchor="end" font-size="12" fill="#B3261E">{{lsl.chart.lim}}</text>
<text x="616" y="{{lsl.chart.sagY}}" dy="-3" text-anchor="end" font-size="12" fill="#B3261E">{{lsl.chart.lim}}</text>
<polyline points="{{lsl.chart.bmLine}}" fill="none" stroke="#0B2233" stroke-width="2.2"></polyline>
<circle cx="{{lsl.chart.bmDot.x}}" cy="{{lsl.chart.bmDot.y}}" r="5" fill="{{lsl.chart.bmDot.c}}" stroke="#FFFFFF" stroke-width="1.5"></circle>
<sc-for list="{{lsl.chart.holdsX}}" as="hx" hint-placeholder-count="7">
<text x="{{hx.x}}" y="425" text-anchor="middle" font-size="13" font-weight="700" fill="#4A5A66">{{hx.n}}</text>
</sc-for>
<text x="40" y="425" font-size="12" fill="#4A5A66">← {{lsl.chart.aft}}</text><text x="620" y="425" text-anchor="end" font-size="12" fill="#4A5A66">{{lsl.chart.fore}} →</text>
</svg>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 18px 28px; align-items: flex-start">
<div style="flex: 1 1 300px; display: flex; flex-direction: column; gap: 10px; min-width: 0">
<span style="font-size: 13px; font-weight: 600; color: #0B2233">{{lsl.holdsLabel}}</span>
<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 8px 16px">
<sc-for list="{{lsl.holdSl}}" as="sl" hint-placeholder-count="7">
<label style="display: flex; flex-direction: column; gap: 2px; font-size: 13px; color: #0B2233">
<span style="display: flex; justify-content: space-between; gap: 8px"><span style="font-weight: 600">{{sl.label}}</span><strong>{{sl.show}}</strong></span>
<input type="range" min="0" max="{{sl.max}}" step="{{sl.step}}" value="{{sl.value}}" onChange="{{sl.on}}" style="width: 100%; accent-color: #B8441A">
</label>
</sc-for>
</div>
<span style="font-size: 13px; font-weight: 600; color: #0B2233">{{lsl.tanksLabel}}</span>
<sc-for list="{{lsl.tankSl}}" as="sl" hint-placeholder-count="3">
<label style="display: flex; flex-direction: column; gap: 2px; font-size: 13px; color: #0B2233">
<span style="display: flex; justify-content: space-between; gap: 8px"><span style="font-weight: 600">{{sl.label}}</span><strong>{{sl.show}}</strong></span>
<input type="range" min="0" max="{{sl.max}}" step="{{sl.step}}" value="{{sl.value}}" onChange="{{sl.on}}" style="width: 100%; accent-color: #4A7A8C">
</label>
</sc-for>
</div>
<div style="flex: 1 1 260px; display: flex; flex-direction: column; min-width: 0">
<dl style="margin: 0; display: flex; flex-direction: column">
<p style="margin: 0 0 4px; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #4A5A66">{{lsl.resultsLabel}}</p>
<sc-for list="{{lsl.results}}" as="rs" hint-placeholder-count="5">
<div style="display: flex; justify-content: space-between; gap: 14px; padding: 6px 0; border-top: 1px solid #ECE6D8; font-size: 13px"><dt style="color: #4A5A66">{{rs.k}}</dt><dd style="margin: 0; font-weight: 700">{{rs.v}}</dd></div>
</sc-for>
</dl>
</div>
</div>
<div style="display: flex; flex-direction: column; gap: 8px">
<p style="margin: 0; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #4A5A66">{{lsl.critLabel}}</p>
<div style="display: flex; flex-direction: column">
<sc-for list="{{lsl.crit}}" as="cr" hint-placeholder-count="3">
<div style="display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px 14px; padding: 7px 0; border-top: 1px solid #ECE6D8; font-size: 14px"><span><span style="{{cr.style}}" aria-label="{{cr.markLabel}}">{{cr.mark}}</span> {{cr.label}}</span><span><strong>{{cr.val}}</strong> <span style="color: #4A5A66">({{lsl.needLabel}} {{cr.need}})</span></span></div>
</sc-for>
</div>
<p style="{{lsl.verdictStyle}}" aria-live="polite">{{lsl.verdict}}</p>
<sc-for list="{{lsl.notes}}" as="nt" hint-placeholder-count="2">
<p style="margin: 0; font-size: 14px; color: #33444F">• {{nt.x}}</p>
</sc-for>
<p style="margin: 4px 0 0; font-size: 12px; color: #4A5A66">{{lsl.model}}</p>
</div>
</section>
</sc-if><!--end SRC:lsl-->"""

# one-line hooks into the Component, each with a //STUDY tag and an anchor it goes after
HOOKS = [
    ("wordsLabel: t('Words in this lesson:'),", " refs: refsOf(L.id), hasRefs: refsOf(L.id).length > 0, //STUDY"),
    ("details: det, hasDetails: det.length > 0,", " refs: refsOf(S.id), hasRefs: refsOf(S.id).length > 0, lab: stabLab(this, s), ex: exBlock(this, s), lsl: strengthLab(this, s), hyd: hydroLab(this, s), rsl: speedLab(this, s), prl: propLab(this, s), dpl: depthLab(this, s), ocl: oceanLab(this, s), fll: fuelLab(this, s), snl: sensLab(this, s), hs: hsBlock(this, s), road: roadBlock(this, s), //STUDY"),
    ("details: t('Vessel details'), close: t('Close'),", " refs: t('Sources and rules'), refsNote: t('The main rules and books behind this page. The guide simplifies them: for study or work, read the source itself.'), //STUDY"),
    ("lplay: true, lend: false, lnonce: 0", ", lab: { type: 'ore', cargo: 40000, db: 3000, ts: 0, deck: 0, heel: 20 }, ex: {}, lsl: { h: [8000, 8000, 8000, 8000, 8000, 8000, 8000], db: 0, fp: 0, ap: 0 }, hyd: { T: 10, KG: 10.5 }, rsl: { ship: 'bulk', v: { bulk: 14, box: 21, coaster: 11 }, foul: 0, nm: 5000 }, prl: { P: 4.4, n: 105, load: 'calm' }, dpl: { z: 30, l: 200, w: 'sea', drop: false }, ocl: { z: 5, a: 'turtle', night: false }, snl: { w: 'day', v: 'sea', on: { radar: true, ais: true, cam: true, heat: true, lidar: true } }, fll: { s: 'small', e: 'bat', d: { small: 5, ferry: 35, coaster: 800, box: 11000 } }, chk: {}, road: { i: 0, p: [] }, sTab: 'formulas', exam: null /*STUDY*/"),
]


if __name__ == '__main__':
    s = open(P, encoding='utf-8').read()
    # code
    s = re.sub(r'/\*STUDY\*/\n.*?/\*end STUDY\*/\n', '', s, flags=re.S)
    code = '/*STUDY*/\n' + refs_js() + ex_js() + hs_js() + road_js(js, order) + bsc_js(js, EX_LESSONS) + PROG_CODE.strip() + '\n' + HS_CODE.strip() + '\n' + ROAD_CODE.strip() + '\n' + BSC_CODE.strip() + '\n' + CODE.strip() + '\n' + HYD_CODE.strip() + '\n' + RSL_CODE.strip() + '\n' + PRL_CODE.strip() + '\n' + DPL_CODE.strip() + '\n' + OCL_CODE.strip() + '\n' + FLL_CODE.strip() + '\n' + SNL_CODE.strip() + '\n/*end STUDY*/\n'
    a = s.index('/*H3D*/')
    s = s[:a] + code + s[a:]
    # templates
    s = re.sub(r'<!--SRC:(ship|lesson|lab|ex|lsl|hyd|rsl|prl|dpl|ocl|fll|snl|phys|chk|road|prep|study)-->.*?<!--end SRC:\1-->\n?', '', s, flags=re.S)
    det = '{{f.v}}</dd></div>\n</sc-for>\n</dl>\n'
    assert s.count(det) == 1
    s = s.replace(det, det + SRC_SHIP + '\n')
    i = s.index('{{an.wordsLabel}}')
    i = s.index('</sc-for>\n</div>\n', i) + len('</sc-for>\n</div>\n')
    s = s[:i] + SRC_LESSON + '\n' + s[i:]
    note = '<p style="margin: 0; font-size: 13px; color: #4A5A66">{{an.note}}</p>\n'
    assert s.count(note) == 1
    s = s.replace(note, PHYS_TPL + '\n' + ROAD_TPL + '\n' + CHK_TPL + '\n' + LAB_TPL + '\n' + LSL_TPL + '\n' + HYD_TPL.replace('@PREP@', PREP_TPL) + '\n' + RSL_TPL.replace('@PREP@', PREP_TPL) + '\n' + PRL_TPL.replace('@PREP@', PREP_TPL) + '\n' + DPL_TPL.replace('@PREP@', PREP_TPL) + '\n' + OCL_TPL.replace('@PREP@', PREP_TPL) + '\n' + FLL_TPL.replace('@PREP@', PREP_TPL) + '\n' + SNL_TPL.replace('@PREP@', PREP_TPL) + '\n' + PREP_ALONE_TPL + '\n' + EX_TPL + '\n' + note)
    # hooks
    s = re.sub(r', lab: \{[^\n]*?/\*STUDY\*/', '', s)
    s = re.sub(r' refs: [^\n]*?//STUDY', '', s)
    for anchor, add in HOOKS:
        assert s.count(anchor) == 1, anchor
        s = s.replace(anchor, anchor + add)
    # the Study tab
    about = '<sc-if value="{{isAbout}}" hint-placeholder-val="{{ false }}">'
    assert s.count(about) == 1
    s = s.replace(about, STUDY_TPL + '\n' + about)
    s = re.sub(r'/\*STAB\*/.*?/\*end STAB\*/', '', s)
    for anchor, add in S2_HOOKS:
        assert s.count(anchor) == 1, anchor
        s = s.replace(anchor, anchor + '/*STAB*/' + add + '/*end STAB*/')
    open(P, 'w', encoding='utf-8').write(s)
    print('study layer written:', sum(len(v) for v in REFS.values()), 'references on', len(REFS), 'pages and lessons,', EX_COUNT, 'worked examples on', len(EX_LESSONS), 'lessons, the stability, strength, hydrostatics, speed, propeller, depth, fuel and sensor labs, and the dive past the animals')
