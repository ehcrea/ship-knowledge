"""Bachelor layer of the study features, read by study.py: the Study tab, with the formula sheet and exam mode.

SYMBOLS: (symbol, meaning and unit), shown once at the top of the formula sheet.
SHEET: sections of (title, formulas); a formula is (name, [formula lines], where it comes from, lesson id).
The formula lines are symbols only and are not translated; their decimal points follow the reader's language.
"""
from study_prog import PROG_TPL

SYMBOLS = [
    ('Δ', 'displacement: the mass of the ship and everything on board (t)'),
    ('∇', 'underwater volume (m³)'),
    ('ρ', 'density of the water or of a liquid (t/m³); sea water 1.025, fresh water 1.000'),
    ('L, B, T', 'length, breadth and draught (m)'),
    ('T_F, T_A, T_m', 'draught forward, aft and mean (m)'),
    ('A_w', 'waterplane area (m²)'),
    ('TPC', 'tonnes per centimetre immersion (t/cm)'),
    ('MCTC', 'moment to change trim by one centimetre (t·m/cm)'),
    ('LCB, LCF', 'positions along the ship of B and of F, the centre of the waterplane (m)'),
    ('C_B', 'block coefficient: how much of the box around the hull is filled'),
    ('y, h', 'half-breadth of the waterplane and the spacing between two of them (m)'),
    ('KN', 'righting lever measured from the keel, read from the cross curves (m)'),
    ('FWA, DWA', 'fresh water and dock water allowance (mm)'),
    ('w, kg', 'a weight (t) and the height of its centre of gravity above the keel (m)'),
    ('K, B, G, M', 'keel, centre of buoyancy, centre of gravity, metacentre'),
    ('KB, BM, KM, KG, GM', 'heights and distances between those points (m)'),
    ('I_T', 'second moment of area of the waterplane about the centreline (m⁴)'),
    ('I_L', 'second moment of area of the waterplane about the crosswise axis through F (m⁴)'),
    ('i', 'second moment of area of a tank\'s free surface (m⁴)'),
    ('FSM', 'free surface moment (t·m)'),
    ('φ', 'angle of heel'),
    ('GZ', 'righting lever (m)'),
    ('q, w(x), b(x)', 'load, weight and buoyancy per metre of length (t/m or kN/m)'),
    ('F, M', 'shear force (MN) and bending moment (MN·m)'),
    ('I, y, Z', 'second moment of area of the hull section (m⁴), distance from the neutral axis (m), section modulus (m³)'),
    ('σ', 'bending stress (MPa)'),
    ('Δσ, C_f', 'stress range of one cycle and fatigue class of the joint (MPa)'),
    ('N, n_i', 'cycles until a joint cracks, and cycles it really gets'),
    ('l, μ', 'length of a flooded space (m) and its permeability: the part that water can fill (no unit)'),
    ('v', 'speed of the ship (m/s); one knot is 0.514 m/s'),
    ('R_T, R_F', 'total resistance and friction (kN)'),
    ('S', 'wetted surface of the hull (m²)'),
    ('ν', 'kinematic viscosity of the water; sea water at 15 °C: 1.19 × 10⁻⁶ m²/s'),
    ('Re, Fn, C_F', 'Reynolds number, Froude number, friction coefficient (no unit)'),
    ('λ', 'length of a wave (m)'),
    ('P_E, P_B', 'effective power, which moves the hull, and power of the engine (kW)'),
    ('η_D, η_S', 'efficiency of the propulsion and of the shaft'),
    ('V, m', 'volume (m³) and mass (t) of a cargo'),
    ('n, Q', 'number of pumps and the rate of one pump (m³/h)'),
    ('c, D', 'CO₂ per tonne of fuel (t/t) and distance sailed (nautical miles)'),
    ('P, n_s', 'pitch of the propeller (m) and its turns per second'),
    ('Q_p, T_p', 'torque in the shaft (kN·m) and thrust of the propeller (kN)'),
    ('J, K_T, K_Q', 'advance number, thrust coefficient and torque coefficient of a propeller (no unit)'),
    ('φ_p, β_w, r_p', 'angle of the blade and angle of the water, at the distance r_p (m) from the middle of the shaft'),
    ('t, w_a', 'thrust deduction and wake fraction (no unit)'),
    ('σ_n, p_v', 'cavitation number (no unit) and vapour pressure of the water (kPa)'),
    ('h_s, D_p, z', 'depth of the shaft (m), diameter of the propeller (m) and number of blades'),
    ('A_E, A_c', 'area of all propeller blades and of the full circle (m²)'),
    ('s, h_a', 'chain hanging free of the seabed and height of the hawse pipe above the seabed (m)'),
    ('F_h, w_c', 'horizontal pull on the chain (kN) and its weight in water (kN/m)'),
    ('R, β', 'radius of a turn (nautical miles) and drift angle'),
    ('h_t, h_l', 'height of the tide and height at low water (m)'),
    ('r_t, D_t, t_l', 'tidal range (m), hours from low to high water, and hours since low water'),
    ('V_k, c_s', 'speed through the water and speed of the current across the track (knots)'),
    ('T_w, T_e, T_r', 'period of the waves, time between two crests that meet the ship, and her own roll period (s)'),
    ('α', 'angle between the bow and the direction the waves come from; 0° is from ahead'),
    ('z_a, a_z', 'height of a motion to each side of its middle (m) and its greatest acceleration (m/s²)'),
    ('S_c, j_b', 'painted steel under water (m²) and current density for bare steel (mA/m²)'),
    ('f_c, f_s, r_c', 'damaged part of the paint, its value at the start, and what is added each year'),
    ('I_c, I_m, T_d', 'current for the hull, its average (A), and time between dockings (years)'),
    ('Q_a, u_a', 'charge that an anode gives (A·h/kg) and the part of it that can be used'),
    ('B_e, δ, ψ', 'strength of the Earth\'s field (µT), its angle below the horizontal, and course from magnetic north'),
    ('B_c, R_c, N_c, I', 'field in the centre of a coil (T), its radius (m), its turns and its current (A)'),
    ('Δφ, Δλ, φ_m', 'difference of latitude and of longitude (minutes), and the latitude halfway (degrees)'),
    ('C, d_e, v_e', 'compass course, deviation and variation (degrees; east is plus, west is minus)'),
    ('h_e, h_f', 'height of the eye and of the light above the sea (m)'),
    ('p_e, V_s, z_c', 'mean effective pressure (kPa), volume swept by one piston (m³) and number of cylinders'),
    ('b_c, s_p', 'bore of a cylinder and stroke of its piston (m)'),
    ('m_f, H_f, η_e', 'fuel burnt per second (kg/s), its energy (kJ/kg) and the efficiency of the engine'),
    ('T_1, T_2, p_1, p_2', 'temperature (K) and pressure of the air before and after compression'),
    ('k_c', 'exponent of the compression, about 1.35 (no unit)'),
    ('Q_w, m_w, ΔT_c', 'heat carried by the cooling water (kW), its flow (kg/s) and how much it warms up (°C)'),
    ('V_g, f_g, v_g', 'volume of the space (m³), share the gas must fill, and volume of 1 kg of CO₂ gas (0.56 m³/kg)'),
    ('V_b, p_f, p_r, u_b', 'volume of an air cylinder (litres), its pressure at the start and at the end (bar) and air used per minute (litres)'),
    ('h_d, v_d', 'height of a free fall (m) and speed at the water (m/s)'),
    ('z_r, d_p', 'depth of a plate under water (m) and its diameter (m)'),
    ('k_s, A_s, d_s, ΔT_s', 'heat conducted by a suit (W/(m·K)), its area (m²), its thickness (m) and the difference in temperature across it (°C)'),
    ('V_r, Q_f, n_a', 'volume of a closed space (m³), fresh air from a fan (m³/h) and number of air changes'),
    ('o_0, o_1, o_a', 'oxygen in a closed space at the start and at the end, and in fresh air (20.9%)'),
    ('φ_1, φ_2, d_g', 'latitudes of two places, and the angle between them seen from the centre of the Earth (°)'),
    ('u_r, u_t, W_r, W_l', 'wind around the eye, speed of the storm, wind on the right and on the left of its path (knots)'),
    ('α_e', 'angle between the bow and the waves: 0° from ahead, 180° from behind (°)'),
    ('M_f', 'mass of fuel used (t)'),
    ('F_y, a_y', 'force (kN) and acceleration (m/s²) that push cargo sideways'),
    ('μ_d, g', 'friction between cargo and deck (no unit), and gravity, 9.81 m/s²'),
    ('MSL, CS', 'maximum securing load of a lashing, and what may be counted on in a calculation (kN)'),
    ('α_l, n_b', 'angle between a lashing and the deck (°), and number of lashings on one side'),
    ('b_t, h_g', 'width of a load and height of its centre of gravity above the deck (m)'),
    ('φ_r, h_r', 'roll to each side (rad), and height above the point the ship rolls around (m)'),
    ('S_n, S_g, D_z', 'sleep needed and sleep got in a day, and sleep debt (hours)'),
    ('T_q, T_m', 'setting of the watch alarm, and time the master needs to reach the bridge (s)'),
    ('c_i, t_½', 'amount at the start, and half-life (hours)'),
    ('q_1, q_2, q_3', 'chance that each safeguard fails, from 0 to 1'),
    ('d_n, p_n', 'opening of a nozzle (m) and pressure just before it (Pa)'),
    ('q_s, T_s', 'water turning into steam (kg/s) and its temperature at the start (°C)'),
    ('h_s, h_c', 'height of the antenna of the ship and of the coast station above the sea (m)'),
    ('R_e, h_a', 'radius of the Earth (m) and height of an antenna (m)'),
    ('v_w, k_w, v_c', 'speed of the wind (knots), share of it with which a raft drifts, and speed of the current (knots)'),
    ('s_t, n_l', 'distance between the tracks of a search (nautical miles) and number of legs (an even number)'),
    ('P_s, r_s', 'power of a sender (W) and distance to it (m)'),
    ('t_e, c', 'time until the echo is back (s) and speed of light (m/s)'),
    ('K_c, z_d', 'how fast one colour of light fades (per metre) and depth (m)'),
    ('T_s, S_s, c_s', 'temperature of sea water (°C), grams of salt in a kilogram, and speed of sound (m/s)'),
    ('V_o, n_p, t_h, P_o', 'volume of the oxygen bottles (litres), people on board, hours, and pressure in the bottles (bar)'),
    ('E_p, P_p', 'energy (kWh) and power (kW) at the propeller'),
    ('η_b, u_c, e_b', 'part of the battery\'s energy that reaches the propeller, part of the battery that is used, and energy per kilogram (kWh/kg)'),
    ('H_k, η_f, g_f', 'energy in a kilogram of fuel (kWh/kg), part of it that reaches the propeller, and greenhouse gas per megajoule (g/MJ)'),
    ('τ_l, τ_o', 'time a message takes one way, and time the operator needs (s)'),
    ('u_1, u_2', 'chance that the first and the second sensor find an object, from 0 to 1'),
    ('l_o, r_o', 'width of an object and its distance (m)'),
    ('θ_c, n_x', 'angle a camera sees from side to side (degrees), and its number of pixels in that direction'),
    ('H, e', 'energy per tonne of fuel (GJ/t) and CO₂ per tonne-mile (g)'),
]

SHEET = [
    ('Hydrostatics', [
        ('Archimedes\' principle', ['Δ = ρ · ∇'],
         'Water pressure grows with depth, ρ·g·depth. Added up over the hull, the upward push equals the weight of the water the hull pushes aside. A floating ship sinks until that push equals her weight, so her mass equals the mass of the water she displaces.',
         'cargo'),
        ('Tonnes per centimetre immersion', ['TPC = A_w · ρ / 100', 'sinkage (cm) = w / TPC'],
         'Sinking 1 cm deeper adds a slice of A_w × 0.01 m³ under water. That slice of water has a mass of A_w · ρ / 100 tonnes, so that is the load that sinks the ship 1 cm. It holds while the sides are near upright over the draught range.',
         'loadline'),
        ('Mean draught', ['T_m = (T_F + T_A) / 2'],
         'With the marks read at the bow and the stern, the draught midway along the ship is their average. Trim is T_A − T_F.',
         'loadline'),
        ('Box-shaped hull', ['∇ = L · B · T', 'KB = T / 2', 'A_w = L · B'],
         'For a box the underwater part is a rectangular block: its volume is length times breadth times draught, and its centre, B, is halfway up the draught.',
         'stability'),
        ('Block coefficient', ['C_B = ∇ / (L · B · T)', '∇ = C_B · L · B · T'],
         'Put the underwater hull in a box of the same length, breadth and draught: C_B is the part of the box she fills. A full bulk carrier has about 0.8 to 0.85, a fast container ship about 0.6 to 0.7.',
         'hydro'),
        ('Simpson\'s first rule', ['area = h/3 · (y₀ + 4y₁ + 2y₂ + 4y₃ + y₄)'],
         'A parabola is drawn through each group of three points, and the area under a parabola is known exactly: h/3 · (1, 4, 1). Joining the groups gives 1, 4, 2, 4, 1. It needs an odd number of points. For a waterplane given by half-breadths, double the result.',
         'hydro'),
        ('Trim', ['MCTC = Δ · GM_L / (100 · L) ≈ ρ · I_L / (100 · L)', 'change of trim (cm) = w · d / MCTC'],
         'Moving a weight w a distance d along the ship gives a trimming moment w·d. She turns about F until the righting moment lengthwise, Δ·GM_L·(trim / L), balances it. For a trim of 1 cm that is Δ·GM_L/(100·L). GM_L is nearly BM_L = I_L/∇, because KB − KG is small beside it.',
         'hydro'),
    ]),
    ('Load lines', [
        ('Fresh water allowance', ['FWA (mm) = Δ / (4 · TPC)'],
         'In fresh water the ship must displace Δ/1.000 m³ instead of Δ/1.025 m³: 0.025·Δ/1.025 m³ more. A layer 1 cm thick holds TPC/1.025 m³, so the sinkage is 0.025·Δ/TPC cm, which is Δ/(40·TPC) cm or Δ/(4·TPC) mm.',
         'loadline'),
        ('Dock water allowance', ['DWA = FWA · (1.025 − ρ) / 0.025'],
         'Water between fresh and salt makes the ship sink by the same fraction of the FWA as its density lies between 1.025 and 1.000.',
         'loadline'),
        ('Cargo still to load', ['w = (T_summer − T_m) · 100 · TPC'],
         'The draught still available, in centimetres, times the tonnes that sink her one centimetre.',
         'loadline'),
    ]),
    ('Transverse stability', [
        ('Centre of gravity after loading', ['KG = Σ(w · kg) / Σw'],
         'Take moments about the keel: each weight times its height. The total moment divided by the total weight is the height at which the whole weight acts.',
         'stability'),
        ('Metacentric height', ['KM = KB + BM', 'GM = KM − KG'],
         'M lies BM above B, and B lies KB above the keel. G lies KG above the keel. GM is what remains between them: positive when M is above G.',
         'stability'),
        ('Metacentric radius', ['BM = I_T / ∇', 'box: I_T = L · B³ / 12, so BM = B² / (12 · T)'],
         'Heeled by a small angle φ, a wedge of buoyancy moves from the high side to the low side. A strip of waterplane with half-breadth y moves a wedge of ½y²φ per metre a distance of 4y/3. Summed over the length this is φ·I_T, so B moves BB₁ = I_T·φ/∇ sideways. M is where the new line of buoyancy crosses the centreline, so BM = BB₁/φ = I_T/∇.',
         'hydro'),
        ('GZ from the cross curves, and its largest value', ['GZ = KN − KG · sin φ', 'largest GZ: where dGZ/dφ = 0'],
         'KN is the lever for a ship with G at the keel, and depends on the hull alone. Raising G by KG takes KG·sin φ off it. The curve is highest where it stops rising. Up to that angle a steady push that slowly grows can still be held; beyond it the ship goes over.',
         'hydro'),
        ('Free surface', ['FSM = ρ_liquid · i', 'rectangular tank: i = l · b³ / 12', 'GM_fluid = GM − ΣFSM / Δ'],
         'When the ship heels, the surface of a slack liquid stays level, so its centre moves to the low side, as a wedge of buoyancy does. The effect on the ship is the same as raising G by FSM/Δ. A long, narrow tank, or one split lengthwise, has a far smaller i, because breadth counts cubed.',
         'stability'),
        ('Righting lever at small angles', ['GZ ≈ GM · sin φ', 'righting moment = Δ · GZ (t·m)'],
         'For small heel M stays put, so the line of buoyancy passes through M. GZ is the side of the right-angled triangle GZM opposite φ. Beyond about 10 to 15°, M moves and GZ must come from the cross curves: GZ = KN − KG · sin φ.',
         'stability'),
        ('IS Code general criteria (MSC.267(85))', ['area under GZ, 0°–30°: ≥ 0.055 m·rad', '0°–40°: ≥ 0.090 m·rad', '30°–40°: ≥ 0.030 m·rad', 'GZ ≥ 0.20 m at 30° or more', 'largest GZ at 25° or more', 'GM₀ ≥ 0.15 m'],
         'The areas are energy: how much work wind and waves must do to heel the ship that far. The criteria come from statistics of ships that survived and ships that capsized. 40° is replaced by the angle at which water floods in, if that is smaller.',
         'stability'),
    ]),
    ('Damage stability', [
        ('Lost buoyancy, box-shaped hull', ['T₁ = L · T / (L − μ · l)', 'I₁ = (L − μ · l) · B³ / 12', 'BM₁ = I₁ / ∇'],
         'For a space amidships, over the full breadth and depth. Her weight stays the same, so the volume that carries her stays L·B·T. Only the length L − μ·l is left to provide it, so the draught grows. The flooded part of the waterplane no longer counts, so I falls. G does not move.',
         'damage'),
        ('Added weight', ['w = ρ · μ · l · B · T₁', 'Δ₁ = Δ + w'],
         'The water counts as a weight on board that fills the space up to the new waterline T₁. T₁ depends on w and w on T₁, so solve them together or step by step. Take the free surface of the water into account. GM comes out different from the lost buoyancy method, but the righting moment Δ·GM is the same.',
         'damage'),
    ]),
    ('Resistance and propulsion', [
        ('Friction (ITTC-57)', ['Re = v · L / ν', 'C_F = 0.075 / (log₁₀ Re − 2)²', 'R_F = ½ · ρ · v² · S · C_F'],
         'The pressure of the moving water is ½·ρ·v². Friction is a small part C_F of it, over the whole wetted surface. The line for C_F was agreed by the towing tanks in 1957, from tests with plates and models. With ρ in t/m³ the result is in kN.',
         'resist'),
        ('Froude number and the wave of the ship', ['Fn = v / √(g · L)', 'λ = 2π · v² / g', 'λ / L = 2π · Fn²'],
         'A wave in deep water with length λ runs at v = √(g·λ / 2π). The waves of a ship keep up with her, so their speed is hers, and that sets their length. At Fn = 0.4 the wave is as long as the ship. Models are towed at the same Froude number as the ship, so that their waves have the same shape.',
         'resist'),
        ('Power', ['P_E = R_T · v', 'P_B = P_E / (η_D · η_S)'],
         'Work is force times distance, so power is force times speed. With R in kN and v in m/s the result is in kW. The engine must also cover the losses at the propeller and in the shaft.',
         'resist'),
        ('Speed, power and fuel', ['power ≈ constant · v³', 'fuel for a voyage ≈ constant · v²'],
         'If the resistance grows with v², the power grows with v³. The voyage takes a time that falls with 1/v, so the fuel, power times time, grows with v². Where waves matter, both grow faster than this.',
         'resist'),
    ]),
    ('Propeller', [
        ('Apparent slip', ['slip = 1 − v / (P · n_s)'],
         'In a solid the propeller would move one pitch P in each turn, so P·n_s is its speed without slip. The ship moves more slowly, because the water gives way. The part that is missing is the slip.',
         'propulsion'),
        ('Torque', ['Q_p = power / (2π · n_s)'],
         'Work is force times distance. In one turn a force on an arm r covers 2π·r, so the work is 2π·Q_p, and the power is that times the turns per second. With power in kW the result is in kN·m.',
         'propulsion'),
        ('Thrust and ideal efficiency', ['T_p = R_T / (1 − t)', 'v_a = v · (1 − w_a)', 'C = T_p / (½ · ρ · v_a² · A)', 'η = 2 / (1 + √(1 + C))'],
         'The propeller is seen as a thin disc of area A that speeds up the water passing through it. Half of the extra speed comes before the disc and half behind it. The energy left in the faster water is lost, and that sets the limit η. A large, lightly loaded disc loses least.',
         'propulsion'),
        ('Angle of the blade and of the water', ['tan φ_p = P / (2π · r_p)', 'tan β_w = v_a / (2π · r_p · n_s)'],
         'Unroll one turn: the blade goes 2π·r_p round and one pitch P ahead. In one second it goes 2π·r_p·n_s round, while the water comes in at v_a. The difference φ_p − β_w is the angle at which the water meets the blade, before the propeller itself bends the flow.',
         'propeller'),
        ('Thrust, torque and efficiency from tests', ['J = v_a / (n_s · D_p)', 'T_p = K_T · ρ · n_s² · D_p⁴', 'Q_p = K_Q · ρ · n_s² · D_p⁵', 'η = J · K_T / (2π · K_Q)'],
         'Pressure grows with ρ·(n_s·D_p)² and area with D_p², so thrust goes with n_s²·D_p⁴; torque has one more length. The numbers K_T and K_Q depend on J and on the shape, so a small model gives them for the large propeller. Useful power is T_p·v_a, and the shaft gives 2π·n_s·Q_p: divide them and only J, K_T and K_Q are left.',
         'propeller'),
        ('Cavitation number', ['σ_n = (p_air + ρ · g · h_s − p_v) / (½ · ρ · V²)', 'V² = v_a² + (0.7 · π · D_p · n_s)²'],
         'Above the line is the pressure the water can lose before it boils. Below it is the pressure of the moving water, which sets how far the pressure falls on the blade. V is the speed of the blade through the water at 0.7 of the radius, a place that stands for the whole blade.',
         'propulsion'),
        ('Blade area (Keller)', ['A_E / A_c = (1.3 + 0.3 · z) · T_p / ((p − p_v) · D_p²) + 0.2'],
         'A rule from tests, not from theory. The thrust divided by the blade area is the average pressure difference across the blades. It must stay a small part of the margin p − p_v. The last number is 0.2 for one propeller; it is smaller for ships with two.',
         'propulsion'),
    ]),
    ('Anchoring and turning', [
        ('Chain that hangs free', ['s² = h_a² + 2 · h_a · F_h / w_c'],
         'Each piece of a hanging chain is in balance: the pull along the water stays F_h, and the upward pull grows by w_c for each metre. That gives the catenary. It touches the seabed flat, and this is its length up to the hawse pipe. The water\'s push on the chain itself is left out.',
         'anchoring'),
        ('Swinging circle', ['radius = √(chain² − h_a²) + L'],
         'With the chain pulled straight, chain, height and distance over the seabed form a right-angled triangle. The whole length of the ship comes on top. The chain is never quite straight, so this is on the safe side.',
         'anchoring'),
        ('Rate of turn', ['rate (° per minute) = (v / R) · 180 / (60 · π)'],
         'On a circle the angle in radians is the distance divided by the radius. With v in knots and R in nautical miles, v / R is the angle in radians per hour. Divide by 60 for minutes, and multiply by 180 / π for degrees.',
         'turning'),
        ('Width in a bend', ['width = L · sin β + B · cos β'],
         'Seen from above the ship is a rectangle, turned by the drift angle β from the way she moves. Both sides are projected across her path.',
         'turning'),
    ]),
    ('Engine', [
        ('Power of an engine', ['V_s = π · b_c² / 4 · s_p', 'two-stroke: P_B = p_e · V_s · n_s · z_c', 'four-stroke: P_B = p_e · V_s · n_s · z_c / 2'],
         'Pressure times area is a force, and force times stroke is work. So p_e · V_s is the work of one cylinder in one power stroke. Multiply by the power strokes per second and by the number of cylinders.',
         'engine'),
        ('Efficiency of an engine', ['η_e = P_B / (m_f · H_f)'],
         'What comes out at the shaft every second, divided by the energy of the fuel that goes in every second.',
         'engine'),
        ('Temperature after compression', ['T_2 = T_1 · (p_2 / p_1)^((k_c − 1) / k_c)'],
         'For a gas, p · V / T stays the same. Squeezed so fast that little heat escapes, p · V^k_c stays the same too. Take V out of both and this is left. With k_c = 1.35 the power is 0.26.',
         'engine'),
        ('Cooling water', ['m_w = Q_w / (4.19 · ΔT_c)'],
         'It takes 4.19 kJ to warm one kilogram of fresh water by one degree. The flow times that heat times the rise in temperature is the heat carried away every second.',
         'engine'),
    ]),
    ('Radio and rescue', [
        ('Range of VHF', ['range (nautical miles) = 2.2 · (√h_s + √h_c)'],
         'From a height h_a the horizon lies at a distance √(2 · R_e · h_a). The air bends radio waves a little, as if the Earth were a third larger. In nautical miles that gives 2.2 · √h_a, and each antenna sees to its own horizon.',
         'radio'),
        ('Drift of a raft', ['speed = √((k_w · v_w)² + v_c²)'],
         'The wind pushes one way and the current the other. When they are at right angles, Pythagoras gives the speed of the drift.',
         'radio'),
        ('Length of a growing square search', ['length = s_t · n_l / 2 · (n_l / 2 + 1)'],
         'Each pair of legs is one track spacing longer than the pair before: 2 · s_t · (1 + 2 + 3 + …). The sum of the first k numbers is k · (k + 1) / 2.',
         'radio'),
        ('Strength of a signal', ['strength (W/m²) = P_s / (4 · π · r_s²)'],
         'The power spreads evenly over a sphere with the area 4 · π · r_s². At twice the distance, a quarter is left.',
         'radio'),
    ]),
    ('Fire', [
        ('CO₂ for a closed space', ['mass = V_g · f_g / v_g'],
         'The gas must fill a set share of the space: 40% for an engine room. Divide that volume by the volume of one kilogram of gas.',
         'fire'),
        ('Time in breathing apparatus', ['time = V_b · (p_f − p_r) / u_b'],
         'At a steady temperature p · V stays the same. So a litre at 300 bar gives about 300 litres at normal pressure, which is about 1 bar. Divide by what a person uses in a minute.',
         'fire'),
        ('Water from a nozzle', ['speed = √(2 · p_n / ρ)', 'flow = π · d_n² / 4 · speed'],
         'The pressure turns into speed: p_n = ½ · ρ · speed². Solve this for the speed and multiply by the area of the opening. Use SI units, with ρ in kg/m³.',
         'fire'),
        ('Heat taken away by steam', ['heat (kW) = q_s · (4.2 · (100 − T_s) + 2257)'],
         'Each kilogram takes 4.2 kJ for every degree up to 100 °C, and then 2257 kJ to become steam. That last part is by far the larger.',
         'fire'),
    ]),
    ('Lifeboats and survival', [
        ('Speed after a free fall', ['v_d = √(2 · g · h_d)'],
         'The energy of height m·g·h_d becomes the energy of motion ½·m·v_d². The mass cancels. The slide on the ramp adds a little, and the air takes a little.',
         'lifeboats'),
        ('Push of the water on a plate', ['F = ρ · g · z_r · π · d_p² / 4'],
         'The pressure grows with depth. The air behind the plate keeps the pressure of the deck, so only the pressure of the water above counts.',
         'lifeboats'),
        ('Heat lost through a suit', ['Q = k_s · A_s · ΔT_s / d_s'],
         'Fourier\'s law for a flat layer in a steady state. Water that leaks in, or air inside the suit, changes the result a lot.',
         'lifeboats'),
    ]),
    ('Enclosed spaces', [
        ('Airing a space', ['n_a = Q_f · time / V_r', 'o_1 = o_a − (o_a − o_0) · e^(−n_a)'],
         'If the fresh air mixes at once, the difference from fresh air shrinks at a rate that follows the difference itself: d(o_a − o)/dt = −(Q_f / V_r) · (o_a − o). The solution is an exponential. Real spaces have corners that mix badly, so the tests decide.',
         'enclosed'),
        ('Oxygen used up by rust', ['oxygen gone = V_r · (o_a − o_1) / (100 − o_1)', 'iron = oxygen (kg) / 0.43'],
         'The nitrogen and argon, 100 − o_a percent of the air, stay. At the end they are 100 − o_1 percent of what is left. In Fe₂O₃, 112 g of iron hold 48 g of oxygen, which gives 0.43.',
         'enclosed'),
        ('Small shares of a gas', ['ppm = 10⁶ · volume of gas / V_r', 'ppm = 100 · reading (% LFL) · LFL (%)'],
         'One percent is 10,000 ppm. A meter for burnable gas shows a percentage of the lower flammable limit, which is itself a percentage of the air: % of % divides by 100.',
         'enclosed'),
    ]),
    ('Watchkeeping', [
        ('Sleep debt', ['D_z = Σ (S_n − S_g)'],
         'Add up the missing hours of all days. This is bookkeeping, not biology: more sleep in one night does not repair everything at once.',
         'watch'),
        ('Sailed before help comes', ['distance = v · (T_q + 30 s + T_m)'],
         'T_q is the setting of the watch alarm. The alarm on the bridge follows after 15 s and the alarm in the cabin after 15 s more. The worst case is somebody who falls asleep just after pressing the button.',
         'watch'),
        ('What is left after a time', ['c = c_i · 0.5^(time / t_½)'],
         'The amount that disappears each hour is a fixed part of what is there. That gives an exponential, and every half-life halves it.',
         'watch'),
        ('Independent safeguards', ['chance that all fail = q_1 · q_2 · q_3'],
         'Chances may be multiplied only if the safeguards do not affect each other. A common cause, such as too small a crew, makes the real chance much larger.',
         'watch'),
    ]),
    ('Navigation', [
        ('Distance and course over a short stretch', ['east = Δλ · cos φ_m', 'distance = √(Δφ² + east²)', 'tan(course) = east / Δφ'],
         'A minute of latitude is one nautical mile. The circles of latitude shrink towards the poles with the cosine of the latitude, and a minute of longitude shrinks with them. What is left is a right-angled triangle.',
         'navigation'),
        ('From compass to true course', ['true = C + d_e + v_e'],
         'The compass needle is off by two angles that simply add up: one from the steel of the ship and one from the Earth. East is plus, west is minus.',
         'navigation'),
        ('Distance to the horizon', ['horizon = 2.08 · √h_e', 'light seen at 2.08 · (√h_e + √h_f)'],
         'The line of sight touches the Earth and makes a right angle with the radius there. Pythagoras gives √(2 · R · h), or 1.93 · √h in nautical miles. The air bends light down a little, which makes it 2.08.',
         'navigation'),
        ('Distance by radar', ['distance = c · t_e / 2'],
         'The pulse travels out and back at the speed of light, so half the time counts. One nautical mile takes 12.4 millionths of a second.',
         'navigation'),
        ('Sailed before an order from shore arrives', ['distance = v · (2 · τ_l + τ_o)'],
         'The picture travels to the shore and the order travels back, so the delay of the link counts twice. In between, a person has to understand and decide.',
         'smart'),
        ('Two sensors together', ['chance that at least one finds it = 1 − (1 − u_1) · (1 − u_2)'],
         'The object is missed only if both miss it. If they fail independently, those two chances are multiplied. Bad weather that troubles both at once makes the real chance smaller.',
         'smart'),
        ('Size on a camera picture', ['pixels = 57.3 · l_o / r_o · n_x / θ_c'],
         'For a small angle, width divided by distance is the angle in radians, and one radian is 57.3 degrees. The pixels are spread evenly over the angle that the camera sees.',
         'smart'),
    ]),
    ('Weather and routes', [
        ('Great circle distance', ['cos d_g = sin φ_1 · sin φ_2 + cos φ_1 · cos φ_2 · cos Δλ', 'distance = 60 · d_g'],
         'd_g is an angle in degrees, and one degree is 60 nautical miles. This takes the Earth as a perfect sphere; the error is less than about half a percent.',
         'weather'),
        ('Wind on the two sides of a storm', ['W_r = u_r + u_t', 'W_l = u_r − u_t'],
         'A simple sum for a storm north of the equator. In a real storm friction, its shape and the weather around it change the result.',
         'weather'),
        ('Speed at which waves from behind can carry the ship along', ['V = 1.8 · √L / cos(180° − α_e)'],
         'V in knots, L in metres, from IMO MSC.1/Circ.1228. It holds for 135° < α_e < 225°. Above this speed the ship can start surfing and suddenly turn sideways.',
         'weather'),
        ('Fuel for a stretch', ['M_f ∝ V² · distance'],
         'Power grows about with the cube of the speed and time falls with it, so fuel per mile grows with the square. Wind, waves and very low speeds spoil this rule.',
         'weather'),
    ]),
    ('Tides and passage planning', [
        ('Height of the tide', ['h_t = h_l + r_t · (1 − cos(180° · t_l / D_t)) / 2'],
         'The Moon passes at a steady rate, so to a first approximation the water rises and falls as a cosine wave. From low to high water is half a wave, 180°. The rule of twelfths is this curve in round numbers.',
         'tides'),
        ('Squat (Barrass, short formulas)', ['open water: squat = C_B · V_k² / 100', 'narrow channel: squat = C_B · V_k² / 50'],
         'The pressure under the hull falls with the square of the speed of the water, so squat grows with V². The numbers 100 and 50 come from tests with ships and models in shallow water. They are rough and on the safe side.',
         'tides'),
        ('Under-keel clearance', ['clearance = charted depth + h_t − draught − squat'],
         'Depth of the water minus everything the ship needs. Waves, heel and denser or fresher water also change it.',
         'tides'),
        ('Steering across a current', ['sin u = c_s / V_k', 'speed over the ground = √(V_k² − c_s²)'],
         'Her speed through the water and the current add up as arrows. For a current straight across the track they form a right-angled triangle, with V_k as the longest side. The angle u is how far she must point into the current.',
         'tides'),
    ]),
    ('Waves and ship motions', [
        ('Length and speed of a wave in deep water', ['λ = g · T_w² / (2π) = 1.56 · T_w²', 'speed = λ / T_w = 1.56 · T_w'],
         'In deep water gravity alone pulls the crests back, and the speed of a wave follows from its length: √(g · λ / 2π). With speed = λ / T_w this gives both formulas. They hold where the water is deeper than half a wave length.',
         'motions'),
        ('Own roll period', ['T_r = 2π · k / √(g · GM) ≈ 0.8 · B / √GM'],
         'For small angles the ship swings like a pendulum: the moment that rights her is Δ · g · GM · φ, and k tells how far her mass lies from the axis. With k at about 0.4 · B, and 2π / √g about 2, this gives 0.8 · B / √GM.',
         'motions'),
        ('Meeting the waves', ['T_e = 3 · T_w² / (3 · T_w + V_k · cos α)'],
         'A wave runs at 1.56 · T_w metres a second, which is about 3 · T_w knots. The part of the ship\'s speed towards the waves, V_k · cos α, comes on top. The time between two crests is the wave length divided by that sum. IMO gives this formula to masters.',
         'motions'),
        ('Acceleration of a motion', ['a_z = (2π / T_e)² · z_a'],
         'A motion like a sine wave has its greatest acceleration at its ends. Half the period gives four times the acceleration, so quick motions are hardest on cargo and crew.',
         'motions'),
    ]),
    ('Corrosion and magnetism', [
        ('Current for a painted hull', ['f_c = f_s + r_c · years', 'I_c = S_c · j_b · f_c / 1000'],
         'Only the places where the paint is damaged need current, so the value for bare steel is multiplied by the damaged part. A faster ship brings more oxygen to the steel, so j_b grows with speed.',
         'corrosion'),
        ('Mass of the anodes', ['m = I_m · T_d · 8760 / (Q_a · u_a)'],
         'Current times time is charge; a year has 8,760 hours. Divide by the charge that one kilogram gives. The factor u_a, 0.7 to 0.95, is there because the last part of a block no longer gives enough current.',
         'corrosion'),
        ('Parts of the Earth\'s field', ['down = B_e · sin δ', 'along = B_e · cos δ · cos ψ', 'across = B_e · cos δ · sin ψ'],
         'Split the field into a part straight down and a level part, then split the level part along and across the ship. Each part has its own coil.',
         'magnet'),
        ('Field of a round coil', ['B_c = μ₀ · N_c · I / (2 · R_c)', 'μ₀ = 4π · 10⁻⁷ T·m/A'],
         'Each short piece of cable adds a little field, and all pieces are at the same distance R_c from the centre. Adding them around the circle gives this formula.',
         'magnet'),
        ('Field far from a ship', ['B₂ = B₁ · (r₁ / r₂)³'],
         'From far away a ship looks like one small magnet with two poles. Their fields nearly cancel, and what is left falls with the third power of the distance. It holds from about one ship length away.',
         'magnet'),
    ]),
    ('Submersibles', [
        ('Pressure and force on a sphere', ['p = ρ · g · z_d', 'force = p · π/4 · D²'],
         'A column of water one metre square and z_d deep has the mass ρ · z_d, and its weight rests on that square metre. On a sphere the pressure works at right angles to the wall everywhere. Add up only the parts that point one way, and what is left is the pressure times the circle you see from that side.',
         'dive'),
        ('Trim water for hanging still', ['trim water (t) = ρ · ∇ − mass without trim water'],
         'She hangs still when her mass equals that of the water she pushes aside, ρ · ∇. A change of density Δρ changes the lift by Δρ · ∇, so she must be trimmed again in water that is more or less salt.',
         'dive'),
        ('Oxygen in reserve', ['V_o = 28.3 · n_p · t_h / P_o'],
         'The IMO guidelines count on 28.3 litres an hour for each person at normal pressure. At P_o bar the same gas takes about P_o times less room. Gas that stays behind in the bottle is left out.',
         'dive'),
        ('Light under water', ['light left = e^(−K_c · z_d)'],
         'Every metre of water takes away the same part of the light that reaches it. That gives an exponential curve, just as with a thing that loses the same percentage every year. K_c differs a lot from colour to colour.',
         'dive'),
    ]),
    ('The ocean', [
        ('Speed of sound in the sea', ['c_s = 1449.2 + 4.6 T_s − 0.055 T_s² + 0.00029 T_s³ + (1.34 − 0.01 T_s)(S_s − 35) + 0.016 z_d'],
         'Not derived but fitted to measurements (Medwin 1975), and good down to about 1,000 m. Warmth makes the sound faster near the surface and pressure makes it faster deep down, so the lowest speed lies in between.',
         'ocean'),
        ('Heavier and lighter sea water', ['Δρ ≈ −0.17 · ΔT_s + 0.78 · ΔS_s (kg/m³)'],
         'A straight line that fits well near 10 °C and 35 g of salt. In water close to freezing, temperature counts for less. The effect of pressure is left out.',
         'ocean'),
    ]),
    ('Fuel and emissions', [
        ('CO₂ of a voyage', ['CO₂ = m · c', 'heavy fuel oil: c = 3.114', 'LNG: c = 2.750', 'methanol: c = 1.375'],
         'All the carbon in the fuel leaves as CO₂. A CO₂ molecule weighs 44 for every 12 of carbon. Heavy fuel oil is 84.93% carbon by mass, so c = 0.8493 × 44 / 12 = 3.114.',
         'environment'),
        ('Carbon intensity', ['e = CO₂ · 10⁶ / (cargo · D)', 'yearly rating: CO₂ · 10⁶ / (capacity · D)'],
         'Emissions divided by transport work, in grams per tonne-mile. The yearly rating uses what the ship can carry, its deadweight or gross tonnage, because the real cargo is not reported for every ship.',
         'environment'),
        ('Tank for the same energy', ['V₂ = V₁ · ρ₁ · H₁ / (ρ₂ · H₂)'],
         'The energy in a tank is V·ρ·H. Set it equal for both fuels and solve for V₂. Insulation and empty safety spaces come on top.',
         'environment'),
        ('Battery for a trip', ['E_p = P_p · D / V_k', 'battery (kWh) = E_p / (η_b · u_c)', 'mass (kg) = battery / e_b'],
         'Power times time gives the energy at the propeller. Divide by what is lost on the way, η_b ≈ 0.92, and by the part of the battery that is used, u_c ≈ 0.8.',
         'energy'),
        ('Fuel for the same trip', ['mass (kg) = E_p / (η_f · H_k)', 'greenhouse gas (t) = mass · 3.6 · H_k · g_f / 10⁶'],
         'An engine or a fuel cell brings about half of the energy to the propeller, η_f ≈ 0.47 to 0.49. One kWh is 3.6 MJ. The value g_f counts everything from the source of the fuel to the ship.',
         'energy'),
    ]),
    ('Longitudinal strength', [
        ('Load, shear force and bending moment', ['q(x) = b(x) − w(x)', 'F(x) = ∫₀ˣ q dx', 'M(x) = ∫₀ˣ F dx'],
         'Cut the hull at x. The part aft of the cut is in balance only if the cut carries its net load: that is the shear force. The moment of that load about the cut is the bending moment. So F is the area under the load curve and M the area under the shear curve. Both are zero at the bow and the stern, and M is largest where F crosses zero.',
         'hogsag'),
        ('Bending stress', ['σ = M · y / I', 'Z = I / y', 'σ = M / Z'],
         'In beam theory a plane section stays plane, so the strain, and the stress, grow in a straight line from the neutral axis. The deck and the bottom, furthest from it, carry the most. With M in MN·m and Z in m³, σ comes out in MPa.',
         'hogsag'),
        ('Fatigue life of a weld', ['N = 2 · 10⁶ · (C_f / Δσ)³'],
         'Tests with welded joints give a straight line when stress range and number of cycles are both drawn on a logarithmic scale. Its slope gives the power 3. The class C_f is the range that the joint stands for 2 million cycles. For small ranges the real curve is flatter, so this is on the safe side.',
         'hogsag'),
        ('Adding up damage (Miner)', ['Σ n_i / N_i ≤ 1'],
         'If a joint can stand N_i cycles of one size, n_i of them use up the part n_i / N_i of its life. Add the parts of all sizes: at 1 a crack is expected. The order of the waves is left out, so it is an estimate.',
         'hogsag'),
    ]),
    ('Cargo work', [
        ('Mass of a liquid cargo', ['m = ρ · V'],
         'Density is mass per unit of volume. Cargo volumes change with temperature, so the density used must be for the cargo\'s actual temperature.',
         'tankcargo'),
        ('Pumping time', ['time (h) = V / (n · Q)'],
         'All pumps working together move n·Q m³ an hour. In practice the rate drops near the end, when the tanks are stripped.',
         'tankcargo'),
        ('Container slot and stack weight', ['slot = BB RR TT', 'Σ m (stack) ≤ allowed stack weight'],
         'Bay along the ship, row across it from the centre line (odd to starboard, even to port), tier upwards (02, 04 … in the hold, 82 and up on deck). The hatch cover and the corner posts limit what a stack may weigh.',
         'stowage'),
        ('Rule of thumb for lashings', ['Σ MSL (one side) ≥ m · g'],
         'From the CSS Code, Annex 13. It takes a push sideways as strong as gravity itself, for any ship and any place on board. Friction is left out, and so are the angles; lashings steeper than 60° do not count.',
         'securing'),
        ('Lashings against sliding', ['F_y = m · a_y', 'F_y ≤ μ_d · m · g + n_b · CS · (μ_d · sin α_l + cos α_l)', 'CS = MSL / 1.5'],
         'A lashing helps twice: it pulls the load back, and it presses it onto the deck, which adds friction. The factor 1.5 covers lashings that do not all pull equally. On an open deck, wind and water come on top of F_y.',
         'securing'),
        ('Tipping of a load', ['a_y = g · b_t / (2 · h_g)'],
         'Moments around the lower edge: the push m · a_y works at the height h_g, the weight m · g at half the width. At this acceleration a loose load starts to tip.',
         'securing'),
        ('Sideways acceleration in a roll', ['a_y = g · sin φ_r + (2π / T_r)² · φ_r · h_r'],
         'The largest value, at the end of a roll that follows a sine wave. The first part is gravity along the sloping deck, the second is the swing. Going up and down is left out.',
         'securing'),
    ]),
]


def bsc_js(js, ex_lessons):
    """studyData(): the symbols and the formula sheet as t() literals, and the lessons that have worked examples."""
    sym = ', '.join(f'[{js(a)}, {js(b)}]' for a, b in SYMBOLS)
    secs = []
    for title, fs in SHEET:
        items = ', '.join('[' + js(n) + ', [' + ', '.join(js(x) for x in lines) + '], ' + js(d) + ", '" + l + "']" for n, lines, d, l in fs)
        secs.append('[' + js(title) + ', [' + items + ']]')
    return ('const EX_IDS = [' + ', '.join(f"'{x}'" for x in ex_lessons) + '];\n'
            'function studyData() {\n  return { sym: [' + sym + '],\n    sheet: [\n      ' + ',\n      '.join(secs) + '] };\n}\n')


BSC_CODE = r"""
// ---------------- the Study tab: a formula sheet with where each formula comes from, and exam mode built from the worked example generators
function skPrint(html) {
  let st = document.getElementById('sk-print-css2');
  if (!st) { st = document.createElement('style'); st.id = 'sk-print-css2';
    st.textContent = '#sk-print2{display:none}@media print{body>*:not(#sk-print2){display:none!important}#sk-print2{display:block!important;font:10.5pt/1.4 Georgia,serif;color:#000;background:#fff}'
      + '#sk-print2 h1{font:800 17pt Archivo,Arial,sans-serif;margin:0 0 6pt}#sk-print2 h2{font:700 12.5pt Archivo,Arial,sans-serif;margin:12pt 0 4pt;border-bottom:1px solid #000}'
      + '#sk-print2 .f{break-inside:avoid;margin:0 0 7pt}#sk-print2 .eq{font:600 11pt "SF Mono",Menlo,Consolas,monospace;margin:2pt 0 2pt 10pt}#sk-print2 .d{margin:2pt 0 0 10pt;font-size:9.5pt}'
      + '#sk-print2 table{border-collapse:collapse;font-size:9.5pt}#sk-print2 td{padding:1pt 8pt 1pt 0;vertical-align:top}}';
    document.head.appendChild(st); }
  let el = document.getElementById('sk-print2');
  if (!el) { el = document.createElement('div'); el.id = 'sk-print2'; document.body.appendChild(el); }
  el.innerHTML = html;
  window.print();
}
function exNear(v, ans, dec, tl) { const x = String(v).replace(/[\s ]/g, ''); if (!/^-?[0-9.,]+$/.test(x)) return false;
  const tol = tl != null ? tl : Math.max(Math.abs(ans) * 0.01, 0.5 * Math.pow(10, -dec));
  return [x.replace(/,/g, '.'), x.replace(/,/g, ''), x.replace(/\./g, '').replace(/,/g, '.')].some((c) => { const n = Number(c); return c !== '' && isFinite(n) && Math.abs(n - ans) <= tol; }); }
function exMake(gen, seed, nf) { const rnd = exRng(seed * 7919 + 17);
  const R = (def, lo, hi, step) => { if (!seed) return def; const x = lo + Math.floor(rnd() * (Math.round((hi - lo) / step) + 1)) * step; return +x.toFixed(6); };
  return gen(R, nf); }
function studyBlock(comp, s) {
  if (s.view !== 'study') return { on: false };
  const loc = LANG === 'en' ? 'en' : LANG + '-' + LANG.toUpperCase();
  const nf = (x, d) => (+x.toFixed(d)).toLocaleString(loc, { minimumFractionDigits: d, maximumFractionDigits: d });
  const LS = lessonsData(), title = (id) => (LS.find((x) => x.id === id) || {}).title || '';
  const go = (id) => () => comp.setState((p) => ({ view: 'learn', lesson: id, lstep: 0, lplay: true, lend: false, lnonce: p.lnonce + 1, query: '' }));
  const tabSt = (on) => 'min-height:42px;padding:0 18px;border-radius:999px;font:inherit;font-weight:700;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8;' : '#D6CFBF;background:#FFFDF8;color:#0B2233;');
  const D = studyData(), isEx = s.sTab === 'exam', isPg = s.sTab === 'progress';
  const out = { on: true, isSheet: !isEx && !isPg, isExam: isEx, isProg: isPg, pg: progBlock(comp, s), tabsLabel: t('Study'),
    tabs: [['formulas', t('Formula sheet')], ['exam', t('Exam mode')], ['progress', t('My progress')]].map(([id, label]) => ({ label, on: id === (isEx ? 'exam' : isPg ? 'progress' : 'formulas') ? 'true' : 'false', style: tabSt(id === (isEx ? 'exam' : isPg ? 'progress' : 'formulas')),
      pick: () => comp.setState({ sTab: id, progAsk: false }) })) };
  // the formula sheet
  out.sheet = { h: t('Formula sheet'), intro: t('Every formula the lessons, labs and worked examples use, with its symbols and where it comes from. Open a lesson to see the idea at work, and its worked examples to practise it.'),
    symH: t('Symbols and units'), sym: D.sym.map(([a, b]) => ({ a, b })), fromLabel: t('Where it comes from'),
    secs: D.sheet.map(([h, fs]) => ({ h, fs: fs.map(([n, lines, d, l]) => ({ n, lines: lines.map((x) => ({ x })), d,
      go: go(l), goLabel: (EX_IDS.includes(l) ? tf('Lesson and worked examples: {t}', { t: title(l) }) : tf('Lesson: {t}', { t: title(l) })) })) })),
    printLabel: t('Print the formula sheet'),
    print: () => { const esc = (x) => String(x).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])).replace(/(\p{L}{1,2})_(\p{L}+)/gu, '$1<sub>$2</sub>');
      skPrint('<h1>' + esc(t('Ship Knowledge')) + ': ' + esc(t('Formula sheet')) + '</h1>'
        + '<h2>' + esc(t('Symbols and units')) + '</h2><table>' + D.sym.map(([a, b]) => '<tr><td><b>' + esc(a) + '</b></td><td>' + esc(b) + '</td></tr>').join('') + '</table>'
        + D.sheet.map(([h, fs]) => '<h2>' + esc(h) + '</h2>' + fs.map(([n, lines, d]) => '<div class="f"><b>' + esc(n) + '</b>' + lines.map((x) => '<div class="eq">' + esc(x) + '</div>').join('') + '<div class="d">' + esc(d) + '</div></div>').join('')).join('')); } };
  // exam mode: questions drawn from every worked example generator, each with its own random numbers
  const all = []; EX_IDS.forEach((id) => exOf(id).forEach((g, i) => all.push([id, i])));
  const E = s.exam, setE = (f) => comp.setState((p) => (p.exam ? { exam: Object.assign({}, p.exam, f(p.exam)) } : {}));
  const start = (n) => () => { const pool = all.slice(); for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
    const items = pool.slice(0, Math.min(n, pool.length)).map(([k, i]) => ({ k, i, seed: 1 + Math.floor(Math.random() * 1e9) }));
    comp.setState({ exam: { items, v: items.map(() => ''), open: items.map(() => false), done: false, t0: Date.now(), t1: 0 } }); };
  const ex = { h: t('Exam mode'), intro: tf('A test drawn at random from all {n} kinds of worked example, each with its own numbers. Work on paper, type your answers, then hand in to see your mark and every worked solution.', { n: all.length }),
    started: !!E, notStarted: !E, done: !!(E && E.done), notDone: !!(E && !E.done),
    starts: [[5, 15], [10, 30]].map(([n, m]) => ({ label: tf('{n} questions, about {m} minutes', { n, m }), pick: start(n) })),
    ruleH: t('Exam rules'), rules: [t('Use a calculator, paper and the formula sheet, as in most exams.'), t('Give each answer in the unit shown, to the decimals the question asks for. A comma or a point both work.'), t('Answers within 1% count as right.')] };
  if (E) {
    let right = 0;
    ex.items = E.items.map((it, qi) => {
      const gen = exOf(it.k)[it.i], P = exMake(gen, it.seed, nf), ok = exNear(E.v[qi], P.ans, P.dec, P.tol), a = nf(P.ans, P.dec) + (P.unit ? ' ' + P.unit : '');
      if (ok) right++;
      return { n: tf('Question {n} of {m}', { n: qi + 1, m: E.items.length }), topic: title(it.k), q: P.q, unit: P.unit, value: E.v[qi], done: E.done,
        inputLabel: tf('Your answer to question {n}', { n: qi + 1 }),
        onInput: (ev) => { const x = ev.target.value; setE((c) => ({ v: c.v.map((y, j) => (j === qi ? x : y)) })); },
        res: !E.done ? '' : String(E.v[qi]).trim() === '' ? tf('No answer. The answer is {a}.', { a }) : ok ? tf('Right: {a}.', { a }) : tf('Wrong. The answer is {a}.', { a }),
        resStyle: 'margin:0;font-weight:700;color:' + (ok ? '#2E7D4F' : '#B3261E'),
        open: E.done && E.open[qi], openOn: E.open[qi] ? 'true' : 'false', toggle: () => setE((c) => ({ open: c.open.map((y, j) => (j === qi ? !y : y)) })),
        toggleLabel: E.open[qi] ? t('Hide the worked solution') : t('Show the worked solution'),
        steps: P.steps.map((x) => ({ x })) };
    });
    const blank = E.v.filter((x) => String(x).trim() === '').length, mins = Math.max(1, Math.round(((E.t1 || Date.now()) - E.t0) / 60000)), pct = Math.round(100 * right / E.items.length);
    // handing in keeps the mark, and ticks off every example that was answered right
    ex.handIn = () => { const c = comp.state.exam; if (!c || c.done) return; let k = 0;
      c.items.forEach((it, qi) => { const P = exMake(exOf(it.k)[it.i], it.seed, nf); if (exNear(c.v[qi], P.ans, P.dec, P.tol)) { k++; PROG.example(it.k + '-' + it.i); } });
      PROG.exam(Math.round(100 * k / c.items.length)); setE(() => ({ done: true, t1: Date.now() })); };
    ex.handInLabel = t('Hand in');
    ex.blankNote = blank === 1 ? t('One question has no answer yet.') : blank ? tf('{n} questions have no answer yet.', { n: blank }) : '';
    ex.score = tf('Your mark: {r} of {n} right ({p}%). Time taken: {m} min.', { r: right, n: E.items.length, p: pct, m: mins });
    ex.verdict = pct >= 80 ? t('Very good: you know this well.') : pct >= 50 ? t('A pass. Open the worked solutions of the ones you missed, then try a new exam.') : t('Not yet a pass. Go back to the lessons and their worked examples, then try again.');
    ex.again = () => comp.setState({ exam: null }); ex.againLabel = t('New exam');
    ex.quit = () => comp.setState({ exam: null }); ex.quitLabel = t('Stop this exam');
  }
  out.ex = ex;
  return out;
}
"""

STUDY_TPL = """<!--SRC:study--><sc-if value="{{isStudy}}" hint-placeholder-val="{{ false }}">
<div style="display: flex; flex-direction: column; gap: 16px">
<div role="group" aria-label="{{st.tabsLabel}}" style="display: flex; flex-wrap: wrap; gap: 8px">
<sc-for list="{{st.tabs}}" as="tb" hint-placeholder-count="2">
<button onClick="{{tb.pick}}" aria-pressed="{{tb.on}}" style="{{tb.style}}">{{tb.label}}</button>
</sc-for>
</div>
<sc-if value="{{st.isSheet}}" hint-placeholder-val="{{ true }}">
<section aria-label="{{st.sheet.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-wrap: wrap; gap: 10px 16px; align-items: flex-start; justify-content: space-between">
<div style="display: flex; flex-direction: column; gap: 6px; flex: 1 1 300px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{st.sheet.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{st.sheet.intro}}</p>
</div>
<button onClick="{{st.sheet.print}}" style="min-height: 40px; padding: 0 14px; border-radius: 999px; border: 1px solid #D6CFBF; background: #FFFDF8; color: #0B2233; font: inherit; font-size: 14px; font-weight: 600">{{st.sheet.printLabel}}</button>
</div>
<details style="background: #F3F0E8; border-radius: 10px; padding: 10px 16px">
<summary style="cursor: pointer; font-weight: 700; color: #0B2233; min-height: 28px; display: list-item">{{st.sheet.symH}}</summary>
<dl style="margin: 8px 0 0; display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 6px 14px">
<sc-for list="{{st.sheet.sym}}" as="sy" hint-placeholder-count="4">
<dt style="font-weight: 800; color: #0B2233; font-family: 'SF Mono', Menlo, Consolas, monospace; font-size: 14px">{{sy.a}}</dt><dd style="margin: 0; color: #33444F">{{sy.b}}</dd>
</sc-for>
</dl>
</details>
<sc-for list="{{st.sheet.secs}}" as="sc" hint-placeholder-count="3">
<div style="display: flex; flex-direction: column; gap: 10px; padding-top: 12px; border-top: 2px solid #0B2233">
<h3 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 19px; color: #0B2233">{{sc.h}}</h3>
<sc-for list="{{sc.fs}}" as="fo" hint-placeholder-count="3">
<div style="display: flex; flex-direction: column; gap: 6px; padding: 12px 16px; border: 1px solid #ECE6D8; border-radius: 12px; background: #FFFFFF">
<p style="margin: 0; font-weight: 700; color: #0B2233">{{fo.n}}</p>
<div style="display: flex; flex-direction: column; gap: 4px; padding: 8px 12px; background: #EAF1F4; border-radius: 8px; overflow-x: auto">
<sc-for list="{{fo.lines}}" as="ln" hint-placeholder-count="2">
<code style="font-family: 'SF Mono', Menlo, Consolas, monospace; font-size: 15px; font-weight: 600; color: #0B2233; white-space: pre-wrap">{{ln.x}}</code>
</sc-for>
</div>
<p style="margin: 0; color: #33444F; font-size: 15px; line-height: 1.5; max-width: 780px"><strong style="color: #2D5466">{{st.sheet.fromLabel}}:</strong> {{fo.d}}</p>
<div><button onClick="{{fo.go}}" style="min-height: 36px; padding: 0 12px; border-radius: 999px; border: 1px solid #D6CFBF; background: #F3F0E8; color: #0B2233; font: inherit; font-size: 13px; font-weight: 600; text-align: left">→ {{fo.goLabel}}</button></div>
</div>
</sc-for>
</div>
</sc-for>
</section>
</sc-if>
@PROG@<sc-if value="{{st.isExam}}" hint-placeholder-val="{{ false }}">
<section aria-label="{{st.ex.h}}" style="background: #FFFDF8; border: 1px solid #D6CFBF; border-radius: 16px; padding: 18px 22px 20px; display: flex; flex-direction: column; gap: 14px">
<div style="display: flex; flex-direction: column; gap: 6px">
<h2 style="margin: 0; font-family: Archivo, sans-serif; font-weight: 800; font-size: 22px; line-height: 1.2">{{st.ex.h}}</h2>
<p style="margin: 0; color: #33444F; max-width: 760px">{{st.ex.intro}}</p>
</div>
<sc-if value="{{st.ex.started}}" hint-placeholder-val="{{ false }}">
<sc-for list="{{st.ex.items}}" as="eq" hint-placeholder-count="3">
<div style="display: flex; flex-direction: column; gap: 8px; padding-top: 14px; border-top: 1px solid #ECE6D8">
<p style="margin: 0; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: #B8441A; font-weight: 700">{{eq.n}} · {{eq.topic}}</p>
<p style="margin: 0; color: #0B2233; max-width: 760px">{{eq.q}}</p>
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 8px">
<input type="text" inputmode="decimal" autocomplete="off" value="{{eq.value}}" onChange="{{eq.onInput}}" aria-label="{{eq.inputLabel}}" style="width: 130px; height: 40px; box-sizing: border-box; padding: 0 12px; border-radius: 8px; border: 1px solid #B9B09C; background: #FFFFFF; color: #0B2233; font: inherit; font-size: 15px">
<span style="font-weight: 600; color: #33444F">{{eq.unit}}</span>
<sc-if value="{{eq.done}}" hint-placeholder-val="{{ false }}">
<button onClick="{{eq.toggle}}" aria-expanded="{{eq.openOn}}" style="min-height: 40px; padding: 0 14px; border-radius: 999px; border: 1px solid #D6CFBF; background: #FFFDF8; color: #0B2233; font: inherit; font-weight: 600; font-size: 14px">{{eq.toggleLabel}}</button>
</sc-if>
</div>
<p style="{{eq.resStyle}}" aria-live="polite">{{eq.res}}</p>
<sc-if value="{{eq.open}}" hint-placeholder-val="{{ false }}">
<ol style="margin: 0; padding: 12px 16px 12px 36px; background: #F3F0E8; border-radius: 10px; display: flex; flex-direction: column; gap: 6px; color: #33444F; font-size: 15px; line-height: 1.5">
<sc-for list="{{eq.steps}}" as="sp" hint-placeholder-count="3">
<li>{{sp.x}}</li>
</sc-for>
</ol>
</sc-if>
</div>
</sc-for>
<sc-if value="{{st.ex.done}}" hint-placeholder-val="{{ false }}">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px 16px; padding: 14px 16px; background: #F3F0E8; border-radius: 10px" aria-live="polite">
<p style="margin: 0; flex: 1 1 280px"><strong style="color: #0B2233">{{st.ex.score}}</strong> <span style="color: #33444F">{{st.ex.verdict}}</span></p>
<button onClick="{{st.ex.again}}" style="min-height: 40px; padding: 0 16px; border-radius: 999px; border: 1px solid #0B2233; background: #0B2233; color: #F3F0E8; font: inherit; font-size: 14px; font-weight: 600">↻ {{st.ex.againLabel}}</button>
</div>
</sc-if>
<sc-if value="{{st.ex.notDone}}" hint-placeholder-val="{{ true }}">
<div style="display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; padding-top: 14px; border-top: 1px solid #ECE6D8">
<button onClick="{{st.ex.handIn}}" style="min-height: 44px; padding: 0 22px; border-radius: 999px; border: 1px solid #B8441A; background: #B8441A; color: #FFFDF8; font: inherit; font-size: 15px; font-weight: 700">{{st.ex.handInLabel}}</button>
<span style="color: #4A5A66; font-size: 14px">{{st.ex.blankNote}}</span>
<button onClick="{{st.ex.quit}}" style="min-height: 40px; padding: 0 14px; border-radius: 999px; border: 1px solid #D6CFBF; background: #FFFDF8; color: #0B2233; font: inherit; font-size: 14px; font-weight: 600; margin-left: auto">{{st.ex.quitLabel}}</button>
</div>
</sc-if>
</sc-if>
<sc-if value="{{st.ex.notStarted}}" hint-placeholder-val="{{ true }}">
<div style="display: flex; flex-direction: column; gap: 6px; padding: 12px 16px; background: #F3F0E8; border-radius: 10px">
<p style="margin: 0; font-weight: 700; color: #0B2233">{{st.ex.ruleH}}</p>
<ul style="margin: 0; padding-left: 20px; color: #33444F; display: flex; flex-direction: column; gap: 4px">
<sc-for list="{{st.ex.rules}}" as="ru" hint-placeholder-count="3">
<li>{{ru}}</li>
</sc-for>
</ul>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 10px">
<sc-for list="{{st.ex.starts}}" as="sa" hint-placeholder-count="2">
<button onClick="{{sa.pick}}" style="min-height: 44px; padding: 0 20px; border-radius: 999px; border: 1px solid #0B2233; background: #0B2233; color: #F3F0E8; font: inherit; font-size: 15px; font-weight: 700">▶ {{sa.label}}</button>
</sc-for>
</div>
</sc-if>
</section>
</sc-if>
</div>
</sc-if><!--end SRC:study-->"""

# hooks for the Study tab: (anchor, text put right after it); each is wrapped in /*STAB*/ … /*end STAB*/ so a rerun replaces it
S2_HOOKS = [
    ("if (h[0] === 'about') return { view: 'about', query: '' };", " if (h[0] === 'study') return { view: 'study', sTab: h[1] === 'exam' || h[1] === 'progress' ? h[1] : 'formulas', query: '' };"),
    ("function hashOf(s){", " if (s.view === 'study') return '#study' + (s.sTab === 'exam' || s.sTab === 'progress' ? '/' + s.sTab : '');"),
    ("s.view === 'about' ? t('About') :", " s.view === 'study' ? t('Study') :"),
    (": s.view === 'about' && !q ? t('What this site is, who made it, and where to find more.')", " : s.view === 'study' && !q ? t('A formula sheet with every formula behind the lessons and labs, exam mode with a marked test drawn from all the worked examples, and your own progress.')"),
    ("tab('sail', t('Set sail!')),", " tab('study', t('Study')),"),
    ("['view', 'ship', 'face', 'part', 'gTerm', 'lesson', 'lstep', 'sx', 'dive', 'h3d'", ", 'sTab'"),
    ("isAbout: s.view === 'about' && !q,", " isStudy: s.view === 'study' && !q, st: studyBlock(this, s),"),
    ("componentDidUpdate(prevProps, prevState){", " progWatch(this);"),
    ("componentDidMount(){", " progWatch(this);"),
]
STUDY_TPL = STUDY_TPL.replace('@PROG@', PROG_TPL)
