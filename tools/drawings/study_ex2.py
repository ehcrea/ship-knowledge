"""More worked examples (phase 2.3 of docs/STUDY_PLAN.md), read by study.py. EX_MORE is JavaScript: exMore(id) gives extra
generators for a lesson, in the same form as exOf in study.py: (R, f) => { q, steps, ans, dec, unit, tol? }.
tol, when given, is the absolute tolerance of the answer check (for draughts, where 1% would be far too generous).
"""

EX_MORE_COUNT = 30

EX_MORE = r"""
function exMore(id) {
  const rd = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d), sinD = (a) => Math.sin(a * Math.PI / 180), atanD = (x) => Math.atan(x) * 180 / Math.PI;
  const E = {
    stability: [
      // the inclining experiment
      (R, f) => { const D = R(8000, 5000, 12000, 500), w = R(15, 10, 20, 1), d = R(12, 10, 16, 0.5), l = R(8, 6, 10, 0.5), G0 = R(1.0, 0.6, 2.0, 0.05);
        const a = rd(w * d * l / (D * G0), 3), tn = rd(a / l, 4), wd = rd(w * d, 1), GM = rd(wd / (D * tn), 2);
        const v = { D: f(D, 0), w: f(w, 0), d: f(d, 1), l: f(l, 1), a: f(a, 3), tn: f(tn, 4), wd: f(wd, 1), GM: f(GM, 2) };
        return { q: tf('During an inclining experiment a ship of {D} t displacement has a weight of {w} t moved {d} m across the deck. A pendulum {l} m long swings {a} m sideways. Find her GM.', v),
          steps: [tf('The pendulum gives the angle of heel: tan θ = deflection ÷ length = {a} ÷ {l} = {tn}.', v),
            tf('The heeling moment is w × d = {w} × {d} = {wd} t·m.', v),
            tf('She comes to rest where the heeling moment w × d × cos θ equals the righting moment Δ × GM × sin θ. So GM = w × d ÷ (Δ × tan θ) = {wd} ÷ ({D} × {tn}) = {GM} m.', v),
            t('From GM and the KM in the tables the yard finds the light ship KG, which every later stability calculation starts from.')], ans: GM, dec: 2, unit: 'm' }; },
      // KG after loading and discharging
      (R, f) => { const D = R(12000, 8000, 30000, 500), KG = R(7.2, 5.5, 9, 0.05), w1 = R(1500, 500, 3000, 100), k1 = R(9.5, 2, 12, 0.1), w2 = R(800, 200, 2000, 100), k2 = R(2.5, 1, 8, 0.1);
        const M0 = rd(D * KG, 0), m1 = rd(w1 * k1, 0), m2 = rd(w2 * k2, 0), W = D + w1 - w2, M = M0 + m1 - m2, KG1 = rd(M / W, 2);
        const v = { D: f(D, 0), KG: f(KG, 2), w1: f(w1, 0), k1: f(k1, 1), w2: f(w2, 0), k2: f(k2, 1), M0: f(M0, 0), m1: f(m1, 0), m2: f(m2, 0), W: f(W, 0), M: f(M, 0), KG1: f(KG1, 2) };
        return { q: tf('A ship of {D} t has KG {KG} m. She loads {w1} t at {k1} m above the keel and discharges {w2} t from {k2} m. Find her new KG.', v),
          steps: [tf('Moments about the keel. Ship: {D} × {KG} = {M0} t·m. Loaded: {w1} × {k1} = {m1} t·m. Discharged: {w2} × {k2} = {m2} t·m, which is taken away.', v),
            tf('New weight: {D} + {w1} − {w2} = {W} t. New moment: {M0} + {m1} − {m2} = {M} t·m.', v),
            tf('New KG = {M} ÷ {W} = {KG1} m.', v)], ans: KG1, dec: 2, unit: 'm' }; },
      // a weight moved upwards
      (R, f) => { const D = R(20000, 10000, 40000, 1000), w = R(300, 100, 500, 50), d = R(8, 3, 12, 0.5), wd = rd(w * d, 1), g = rd(wd / D, 3);
        const v = { D: f(D, 0), w: f(w, 0), d: f(d, 1), wd: f(wd, 1), g: f(g, 3) };
        return { q: tf('A ship of {D} t displacement lifts {w} t of cargo {d} m higher, from the hold onto the deck. How far does her centre of gravity rise?', v),
          steps: [t('When a weight on board moves, G moves parallel to it: GG₁ = w × d ÷ Δ.'), tf('GG₁ = {w} × {d} ÷ {D} = {wd} ÷ {D} = {g} m.', v),
            tf('Her GM falls by the same {g} m.', v)], ans: g, dec: 3, unit: 'm' }; },
      // list from a transverse shift
      (R, f) => { const D = R(15000, 6000, 30000, 500), GM = R(0.9, 0.4, 2, 0.05), d = R(10, 4, 16, 0.5), th0 = R(6, 2, 12, 0.5), w = Math.max(10, rd(Math.tan(th0 * Math.PI / 180) * GM * D / d / 10, 0) * 10);
        const g = rd(w * d / D, 3), tn = rd(g / GM, 4), th = rd(atanD(tn), 1);
        const v = { D: f(D, 0), GM: f(GM, 2), w: f(w, 0), d: f(d, 1), g: f(g, 3), tn: f(tn, 4), th: f(th, 1) };
        return { q: tf('A ship of {D} t displacement and GM {GM} m shifts {w} t of cargo {d} m across the ship. Find the angle of list.', v),
          steps: [tf('G moves sideways: GG₁ = w × d ÷ Δ = {w} × {d} ÷ {D} = {g} m.', v),
            tf('The ship lists until G is under M again: tan θ = GG₁ ÷ GM = {g} ÷ {GM} = {tn}.', v), tf('θ = {th}°.', v)], ans: th, dec: 1, unit: '°' }; },
      // free surface from the tank's size
      (R, f) => { const l = R(20, 10, 30, 1), b = R(12, 6, 14, 0.5), r = [1.025, 0.95, 0.86][R(0, 0, 2, 1)], D = R(20000, 15000, 40000, 1000);
        const i = rd(l * b * b * b / 12, 0), F = rd(r * i, 0), g = rd(F / D, 3);
        const v = { l: f(l, 0), b: f(b, 1), r: f(r, 3), D: f(D, 0), i: f(i, 0), F: f(F, 0), g: f(g, 3) };
        return { q: tf('A slack tank {l} m long and {b} m wide holds liquid with a density of {r} t/m³. The ship displaces {D} t. Find the virtual rise of G caused by the free surface.', v),
          steps: [tf('The second moment of the free surface about its own centre line: i = l × b³ ÷ 12 = {l} × {b}³ ÷ 12 = {i} m⁴.', v),
            tf('Free surface moment = ρ × i = {r} × {i} = {F} t·m.', v), tf('Virtual rise of G = FSM ÷ Δ = {F} ÷ {D} = {g} m.', v)], ans: g, dec: 3, unit: 'm' }; },
      // a centre line bulkhead in the tank
      (R, f) => { const l = R(18, 10, 30, 1), b = R(14, 8, 20, 1), r = [1.025, 0.95][R(0, 0, 1, 1)], h = b / 2;
        const F = rd(r * l * b * b * b / 12, 0), F1 = rd(r * l * h * h * h / 12, 0), F2 = 2 * F1;
        const v = { l: f(l, 0), b: f(b, 0), r: f(r, 3), h: f(h, 1), F: f(F, 0), F1: f(F1, 0), F2: f(F2, 0) };
        return { q: tf('A slack tank {l} m long and {b} m wide holds liquid of {r} t/m³. A longitudinal bulkhead on the centre line divides it into two equal tanks. Find the free surface moment of the two tanks together.', v),
          steps: [tf('Undivided: FSM = ρ × l × b³ ÷ 12 = {F} t·m.', v),
            tf('Each half is {h} m wide: ρ × l × {h}³ ÷ 12 = {F1} t·m.', v),
            tf('Together 2 × {F1} = {F2} t·m: a quarter of the undivided tank, because breadth counts cubed. That is why tanks are divided lengthwise.', v)], ans: F2, dec: 0, unit: 't·m' }; },
      // KM of a box barge
      (R, f) => { const L = R(60, 40, 100, 1), B = R(12, 8, 20, 0.5), T = R(3, 1.5, 5, 0.1), KB = rd(T / 2, 2), BM = rd(B * B / (12 * T), 2), KM = rd(KB + BM, 2);
        const v = { L: f(L, 0), B: f(B, 1), T: f(T, 1), KB: f(KB, 2), BM: f(BM, 2), KM: f(KM, 2) };
        return { q: tf('A box-shaped barge {L} m long and {B} m wide floats at an even keel draught of {T} m. Find her KM.', v),
          steps: [tf('For a box, B is halfway down the draught: KB = T ÷ 2 = {KB} m.', v),
            tf('BM = I ÷ ∇ = (L × B³ ÷ 12) ÷ (L × B × T) = B² ÷ (12 × T) = {B}² ÷ (12 × {T}) = {BM} m.', v),
            tf('KM = KB + BM = {KB} + {BM} = {KM} m.', v)], ans: KM, dec: 2, unit: 'm' }; },
      // GM of a loaded box barge
      (R, f) => { const L = R(70, 40, 100, 1), B = R(14, 8, 20, 0.5), Tt = R(3, 1.5, 5, 0.1), W = rd(L * B * Tt * 1.025 / 100, 0) * 100;
        const T = rd(W / (L * B * 1.025), 2), KB = rd(T / 2, 2), BM = rd(B * B / (12 * T), 2), KM = rd(KB + BM, 2), KG = rd(KM - R(1.2, 0.4, 3, 0.1), 1), GM = rd(KM - KG, 2);
        const v = { L: f(L, 0), B: f(B, 1), W: f(W, 0), KG: f(KG, 1), sw: f(1.025, 3), T: f(T, 2), KB: f(KB, 2), BM: f(BM, 2), KM: f(KM, 2), GM: f(GM, 2) };
        return { q: tf('A box-shaped barge {L} m long and {B} m wide displaces {W} t in sea water, with KG {KG} m. Find her GM.', v),
          steps: [tf('Draught: T = Δ ÷ (L × B × ρ) = {W} ÷ ({L} × {B} × {sw}) = {T} m.', v),
            tf('KB = T ÷ 2 = {KB} m. BM = B² ÷ (12 × T) = {BM} m. So KM = {KM} m.', v),
            tf('GM = KM − KG = {KM} − {KG} = {GM} m.', v)], ans: GM, dec: 2, unit: 'm' }; },
      // GZ from the cross curves
      (R, f) => { const p = [20, 30, 40, 50][R(1, 0, 3, 1)], KG = R(8.2, 6, 10, 0.1), sn = rd(sinD(p), 4), KN = rd(KG * sn + R(0.6, 0.2, 1.2, 0.01), 2), KGs = rd(KG * sn, 2), GZ = rd(KN - KGs, 2);
        const v = { p: f(p, 0), KG: f(KG, 1), sn: f(sn, 4), KN: f(KN, 2), KGs: f(KGs, 2), GZ: f(GZ, 2) };
        return { q: tf('From the cross curves, a ship\'s KN at {p}° of heel is {KN} m. Her KG is {KG} m. Find GZ at {p}°.', v),
          steps: [t('The cross curves give KN, the righting lever measured from the keel. Correct it for the real height of G: GZ = KN − KG × sin φ.'),
            tf('sin {p}° = {sn}, so KG × sin φ = {KG} × {sn} = {KGs} m.', v), tf('GZ = {KN} − {KGs} = {GZ} m.', v)], ans: GZ, dec: 2, unit: 'm' }; },
      // righting moment
      (R, f) => { const D = R(25000, 8000, 60000, 1000), GM = R(1.1, 0.4, 2.5, 0.05), d = R(8, 3, 10, 1), sn = rd(sinD(d), 4), GZ = rd(GM * sn, 3), RM = rd(D * GZ, 0), kN = rd(RM * 9.81, 0);
        const v = { D: f(D, 0), GM: f(GM, 2), d: f(d, 0), sn: f(sn, 4), GZ: f(GZ, 3), RM: f(RM, 0), kN: f(kN, 0), g: f(9.81, 2) };
        return { q: tf('A ship of {D} t displacement and GM {GM} m is heeled {d}°. Find her righting moment.', v),
          steps: [tf('At small angles GZ = GM × sin θ = {GM} × {sn} = {GZ} m.', v), tf('Righting moment = Δ × GZ = {D} × {GZ} = {RM} t·m.', v),
            tf('Times g = {g} that is about {kN} kN·m.', v)], ans: RM, dec: 0, unit: 't·m' }; },
      // area under the GZ curve with Simpson's second rule
      (R, f) => { const a = R(0.15, 0.08, 0.22, 0.01), b = rd(a * 2.1 + R(0, -0.03, 0.03, 0.01), 2), c = rd(b * 1.45 + R(0, -0.04, 0.04, 0.01), 2), h = 0.1745;
        const S = rd(3 * a + 3 * b + c, 2), A = rd(3 * h / 8 * S, 4), ok = A >= 0.055;
        const v = { a: f(a, 2), b: f(b, 2), c: f(c, 2), h: f(h, 4), S: f(S, 2), A: f(A, 4), min: f(0.055, 3) };
        return { q: tf('A ship\'s GZ curve gives GZ = 0 at 0°, {a} m at 10°, {b} m at 20° and {c} m at 30°. Using Simpson\'s second rule, find the area under the curve up to 30°.', v),
          steps: [tf('The interval h is 10°, which is {h} rad.', v), t('Simpson\'s second rule for three intervals: area = 3h ÷ 8 × (y₀ + 3y₁ + 3y₂ + y₃).'),
            tf('Sum: 0 + 3 × {a} + 3 × {b} + {c} = {S}.', v), tf('Area = 3 × {h} ÷ 8 × {S} = {A} m·rad.', v),
            ok ? tf('That meets the IS Code minimum of {min} m·rad up to 30°.', v) : tf('That is below the IS Code minimum of {min} m·rad up to 30°: she may not sail in this condition.', v)],
          ans: A, dec: 4, unit: 'm·rad' }; },
      // the most deck cargo she can take
      (R, f) => { const D = R(15000, 8000, 30000, 500), KG = R(7.5, 5, 9, 0.1), KM = rd(KG + R(1.4, 0.9, 1.6, 0.05), 2), G = R(0.5, 0.3, 0.8, 0.05), kd = rd(KM + R(6, 4, 10, 0.5), 1);
        const KGx = rd(KM - G, 2), a = rd(KGx - KG, 2), b = rd(kd - KGx, 2), w = rd(D * a / b, 0);
        const v = { D: f(D, 0), KG: f(KG, 1), KM: f(KM, 2), G: f(G, 2), kd: f(kd, 1), KGx: f(KGx, 2), a: f(a, 2), b: f(b, 2), w: f(w, 0) };
        return { q: tf('A ship of {D} t has KG {KG} m and KM {KM} m. She must keep a GM of at least {G} m. How much deck cargo can she load with its centre of gravity {kd} m above the keel? Take KM as unchanged.', v),
          steps: [tf('The highest KG allowed is KM − GM = {KM} − {G} = {KGx} m.', v),
            tf('With w tonnes on deck: ({D} × {KG} + w × {kd}) ÷ ({D} + w) = {KGx}.', v),
            tf('So w = {D} × ({KGx} − {KG}) ÷ ({kd} − {KGx}) = {D} × {a} ÷ {b} = {w} t.', v),
            t('In practice KM changes a little as she sinks deeper, so the officers check the result in the tables.')], ans: w, dec: 0, unit: 't' }; }
    ],
    loadline: [
      // change of trim
      (R, f) => { const w = R(200, 50, 300, 10), d = R(40, 10, 60, 1), M = R(250, 150, 500, 5), m = w * d, tr = rd(m / M, 1);
        const v = { w: f(w, 0), d: f(d, 0), M: f(M, 0), m: f(m, 0), tr: f(tr, 1) };
        return { q: tf('A ship with an MCTC of {M} t·m moves {w} t of fuel {d} m aft. Find the change of trim.', v),
          steps: [t('MCTC is the moment needed to change the trim by one centimetre.'), tf('Trimming moment = w × d = {w} × {d} = {m} t·m.', v),
            tf('Change of trim = {m} ÷ {M} = {tr} cm, by the stern.', v)], ans: tr, dec: 1, unit: 'cm' }; },
      // new draughts after loading forward
      (R, f) => { const Tf = R(7.6, 5, 10, 0.05), Ta = rd(Tf + R(0.6, 0, 1.5, 0.05), 2), w = R(400, 100, 600, 50), T = R(40, 20, 60, 1), M = R(300, 200, 600, 10), d = R(30, 10, 50, 1);
        const s = rd(w / T, 1), tr = rd(w * d / M, 1), h = rd(tr / 2, 1), c = rd(s + h, 1), ca = rd(s - h, 1), Tf1 = rd(Tf + c / 100, 2), Ta1 = rd(Ta + ca / 100, 2);
        const v = { Tf: f(Tf, 2), Ta: f(Ta, 2), w: f(w, 0), T: f(T, 0), M: f(M, 0), d: f(d, 0), s: f(s, 1), tr: f(tr, 1), h: f(h, 1), c: f(c, 1), ca: f(ca, 1), Tf1: f(Tf1, 2), Ta1: f(Ta1, 2), cu: f(-ca, 1) };
        return { q: tf('A ship floats at {Tf} m forward and {Ta} m aft. Her TPC is {T} t/cm and MCTC {M} t·m, with the centre of flotation amidships. She loads {w} t at {d} m forward of the centre of flotation. By how many centimetres does her forward draught change?', v),
          steps: [tf('Sinkage, the same at both ends: {w} ÷ {T} = {s} cm.', v),
            tf('Change of trim: {w} × {d} ÷ {M} = {tr} cm, by the head. With the centre of flotation amidships, half goes to each end: {h} cm.', v),
            ca >= 0 ? tf('Forward: {s} + {h} = {c} cm deeper, so {Tf1} m. Aft: {s} − {h} = {ca} cm deeper, so {Ta1} m.', v) : tf('Forward: {s} + {h} = {c} cm deeper, so {Tf1} m. Aft the trim outweighs the sinkage: she rises {cu} cm, to {Ta1} m.', v)], ans: c, dec: 1, unit: 'cm' }; },
      // displacement from the hydrostatic table
      (R, f) => { const T0 = R(9, 6, 12, 0.1), D0 = R(42000, 20000, 70000, 100), P = R(55, 30, 80, 0.5), c = R(6, 1, 9, 1), T = rd(T0 + c / 100, 2), x = rd(c * P, 1), D = rd(D0 + x, 0);
        const v = { T0: f(T0, 2), D0: f(D0, 0), P: f(P, 1), T: f(T, 2), c: f(c, 0), x: f(x, 1), D: f(D, 0), sw: f(1.025, 3) };
        return { q: tf('The hydrostatic table gives a displacement of {D0} t at {T0} m draught, with a TPC of {P}. The ship floats at {T} m. Find her displacement.', v),
          steps: [tf('She floats {c} cm deeper than the table line.', v), tf('Extra displacement: {c} × {P} = {x} t.', v),
            tf('Δ = {D0} + {x} = {D} t, in sea water of {sw} t/m³.', v)], ans: D, dec: 0, unit: 't' }; },
      // correcting the table displacement for the dock water
      (R, f) => { const Dt = R(35000, 15000, 60000, 100), r = R(1.015, 1.0, 1.024, 0.001), V = rd(Dt / 1.025, 0), D = rd(V * r, 0);
        const v = { Dt: f(Dt, 0), r: f(r, 3), V: f(V, 0), D: f(D, 0), sw: f(1.025, 3) };
        return { q: tf('The hydrostatic table, made for sea water of {sw} t/m³, gives a displacement of {Dt} t for the draught read in a dock. The dock water has a density of {r} t/m³. Find the true displacement.', v),
          steps: [tf('At the same draught the underwater volume is the same: ∇ = {Dt} ÷ {sw} = {V} m³.', v), tf('True displacement = ∇ × ρ = {V} × {r} = {D} t.', v),
            t('A draught survey always measures the dock water density, with a hydrometer, for this correction.')], ans: D, dec: 0, unit: 't' }; },
      // the quarter mean draught
      (R, f) => { const F = R(7.4, 5, 11, 0.01), A = rd(F + R(0.5, 0, 1.2, 0.01), 2), fa = rd((F + A) / 2, 3), M = rd(fa + R(0.04, -0.06, 0.08, 0.01), 2), Q = rd((F + 6 * M + A) / 8, 3);
        const v = { F: f(F, 2), A: f(A, 2), M: f(M, 2), fa: f(fa, 3), Q: f(Q, 3) };
        return { q: tf('For a draught survey the marks read {F} m forward, {M} m amidships (the mean of both sides) and {A} m aft. Find the quarter mean draught.', v),
          steps: [tf('Mean of forward and aft: ({F} + {A}) ÷ 2 = {fa} m. The midship reading differs from it because the hull is bent.', v),
            tf('Quarter mean = (F + 6 × M + A) ÷ 8 = ({F} + 6 × {M} + {A}) ÷ 8 = {Q} m.', v),
            t('This allows for the hogging or sagging of the hull before the hydrostatic table is entered.')], ans: Q, dec: 3, unit: 'm', tol: 0.002 }; },
      // TPC from the ship's size
      (R, f) => { const L = R(180, 100, 300, 5), B = R(30, 18, 48, 0.5), C = R(0.85, 0.75, 0.9, 0.01), A = rd(L * B * C, 0), T = rd(A * 1.025 / 100, 1);
        const v = { L: f(L, 0), B: f(B, 1), C: f(C, 2), A: f(A, 0), T: f(T, 1), sw: f(1.025, 3) };
        return { q: tf('A ship {L} m long and {B} m wide has a waterplane area coefficient of {C} at her load draught. Find her TPC in sea water.', v),
          steps: [tf('Waterplane area: A_w = L × B × C_w = {L} × {B} × {C} = {A} m².', v), tf('TPC = A_w × ρ ÷ 100 = {A} × {sw} ÷ 100 = {T} t/cm.', v)], ans: T, dec: 1, unit: 't/cm' }; },
      // load draught in a dock
      (R, f) => { const S = R(11.2, 8, 14, 0.05), W = R(220, 120, 320, 5), r = R(1.01, 1.0, 1.02, 0.001), diff = rd(1.025 - r, 3), DWA = rd(W * diff / 0.025, 0), T = rd(S + DWA / 1000, 3);
        const v = { S: f(S, 2), W: f(W, 0), r: f(r, 3), diff: f(diff, 3), DWA: f(DWA, 0), DWm: f(DWA / 1000, 3), T: f(T, 3), sw: f(1.025, 3), k: f(0.025, 3) };
        return { q: tf('A ship has a summer draught of {S} m and an FWA of {W} mm. She loads in a dock where the water has a density of {r} t/m³. To what draught may she load?', v),
          steps: [tf('DWA = FWA × ({sw} − ρ) ÷ {k} = {W} × {diff} ÷ {k} = {DWA} mm.', v),
            tf('She may load {DWA} mm deeper than her summer draught: {S} + {DWm} = {T} m.', v), t('When she reaches the sea she rises to her summer draught.')], ans: T, dec: 3, unit: 'm', tol: 0.002 }; }
    ],
    cargo: [
      // sinking while loading and deballasting
      (R, f) => { const L = R(6000, 2000, 8000, 500), B = rd(L * R(0.4, 0.2, 0.7, 0.05) / 250, 0) * 250, T = R(70, 45, 120, 1), N = L - B, s = rd(N / T, 1);
        const v = { L: f(L, 0), B: f(B, 0), T: f(T, 0), N: f(N, 0), s: f(s, 1) };
        return { q: tf('A bulk carrier loads ore at {L} t an hour while pumping out ballast at {B} t an hour. Her TPC is {T}. How many centimetres an hour does she sink?', v),
          steps: [tf('Her weight grows by {L} − {B} = {N} t an hour.', v), tf('Sinkage = {N} ÷ {T} = {s} cm an hour.', v),
            t('The officers watch the draught and trim as she loads, and pace the ballast to the loading.')], ans: s, dec: 1, unit: t('cm/h') }; },
      // draught of a box barge
      (R, f) => { const L = R(60, 30, 100, 1), B = R(14, 8, 24, 0.5), Tt = R(2.5, 1, 4, 0.1), W = rd(L * B * Tt * 1.025 / 50, 0) * 50, V = rd(W / 1.025, 0), T = rd(V / (L * B), 2);
        const v = { L: f(L, 0), B: f(B, 1), W: f(W, 0), V: f(V, 0), T: f(T, 2), sw: f(1.025, 3) };
        return { q: tf('A box-shaped barge {L} m long and {B} m wide weighs {W} t with her cargo. Find her draught in sea water.', v),
          steps: [tf('She floats when she displaces her own weight: ∇ = Δ ÷ ρ = {W} ÷ {sw} = {V} m³.', v), tf('Draught = ∇ ÷ (L × B) = {V} ÷ ({L} × {B}) = {T} m.', v)], ans: T, dec: 2, unit: 'm', tol: 0.01 }; },
      // from sea water into fresh
      (R, f) => { const T = R(2.4, 1, 4, 0.01), T2 = rd(T * 1.025, 3), c = rd((T2 - T) * 100, 1);
        const v = { T: f(T, 2), T2: f(T2, 3), c: f(c, 1), sw: f(1.025, 3), fw: f(1, 3) };
        return { q: tf('A box-shaped barge floats at {T} m in sea water of {sw} t/m³. How deep does she float in fresh water of {fw} t/m³?', v),
          steps: [t('Her weight does not change, so she must displace the same mass: the volume grows as the density falls.'),
            tf('For a box the draught is in proportion to the volume: T₂ = T₁ × ρ₁ ÷ ρ₂ = {T} × {sw} ÷ {fw} = {T2} m.', v),
            tf('She sinks {c} cm. For a ship at her summer draught this sinkage is the FWA.', v)], ans: T2, dec: 3, unit: 'm', tol: 0.002 }; }
    ],
    hogsag: [
      // shear force in a barge with cargo in the middle third
      (R, f) => { const L = R(60, 40, 120, 5), W0 = R(1200, 500, 3000, 100), w = R(1800, 600, 3600, 150), F = w / 3;
        const v = { L: f(L, 0), W0: f(W0, 0), w: f(w, 0), b: f((W0 + w) / L, 2), h: f(W0 / L, 2), q: f(w / L, 2), L3: f(L / 3, 2), F: f(F, 0) };
        return { q: tf('A box-shaped barge {L} m long has her own weight of {W0} t spread evenly along her. She carries {w} t of cargo spread evenly over the middle third of her length. Find the largest shear force, in tonnes.', v),
          steps: [tf('Buoyancy per metre: ({W0} + {w}) ÷ {L} = {b} t/m. Hull weight per metre: {W0} ÷ {L} = {h} t/m.', v),
            tf('In the end thirds the net load is {b} − {h} = {q} t/m upwards, so the shear force grows to {q} × {L3} = {F} t where the cargo starts.', v),
            tf('In the middle third it falls back to zero at midships. The largest shear force is {F} t: a third of the cargo.', v)], ans: F, dec: 0, unit: 't' }; },
      // bending moment in the same barge
      (R, f) => { const L = R(60, 40, 120, 5), W0 = R(1200, 500, 3000, 100), w = R(1800, 600, 3600, 150), F = w / 3, M = rd(w * L / 12, 0);
        const v = { L: f(L, 0), W0: f(W0, 0), w: f(w, 0), F: f(F, 0), L3: f(L / 3, 2), L6: f(L / 6, 2), M: f(M, 0) };
        return { q: tf('A box-shaped barge {L} m long has her own weight of {W0} t spread evenly along her, and {w} t of cargo spread evenly over the middle third. Find the largest bending moment, in t·m.', v),
          steps: [tf('The shear force rises to w ÷ 3 = {F} t at a third of the length, and falls back to zero at midships.', v),
            tf('The bending moment at midships is the area under the shear curve up to there: ½ × {L3} × {F} + ½ × {L6} × {F} = {M} t·m.', v),
            t('That is w × L ÷ 12. The middle carries more weight than its buoyancy, so she sags. The hull\'s own even weight adds nothing, because the buoyancy under it is just as even.')], ans: M, dec: 0, unit: 't·m' }; },
      // deck stress from the section properties
      (R, f) => { const I = R(280, 180, 450, 5), y = R(9.5, 7, 13, 0.1), Z = rd(I / y, 1), M = rd(R(110, 60, 170, 5) * Z / 50, 0) * 50, s = rd(M / Z, 0);
        const v = { M: f(M, 0), I: f(I, 0), y: f(y, 1), Z: f(Z, 1), s: f(s, 0) };
        return { q: tf('A hull section has a second moment of area of {I} m⁴. Its neutral axis is {y} m below the deck. With a hogging bending moment of {M} MN·m, find the stress in the deck.', v),
          steps: [tf('Section modulus at the deck: Z = I ÷ y = {I} ÷ {y} = {Z} m³.', v), tf('σ = M ÷ Z = {M} ÷ {Z} = {s} MPa.', v),
            t('In hogging the deck is in tension.')], ans: s, dec: 0, unit: 'MPa' }; },
      // bottom and deck stress when the neutral axis is low
      (R, f) => { const D = R(18, 14, 24, 0.5), yb = rd(D * R(0.45, 0.4, 0.48, 0.01), 2), yd = rd(D - yb, 2), I = R(300, 180, 500, 5), M = rd(R(100, 60, 150, 5) * I / yb / 50, 0) * 50, sb = rd(M * yb / I, 0), sd = rd(M * yd / I, 0);
        const v = { D: f(D, 1), yb: f(yb, 2), yd: f(yd, 2), I: f(I, 0), M: f(M, 0), sb: f(sb, 0), sd: f(sd, 0) };
        return { q: tf('A ship {D} m deep has her neutral axis {yb} m above the keel, and the hull section has I = {I} m⁴. In sagging the hull carries {M} MN·m. Find the stress in the bottom plating.', v),
          steps: [t('σ = M × y ÷ I, with y measured from the neutral axis.'), tf('Bottom: σ = {M} × {yb} ÷ {I} = {sb} MPa, in tension when sagging.', v),
            tf('The deck is {yd} m above the neutral axis: {M} × {yd} ÷ {I} = {sd} MPa, in compression. It lies further away, so it is stressed more.', v)], ans: sb, dec: 0, unit: 'MPa' }; }
    ],
    tankcargo: [
      // volume to load, corrected for temperature
      (R, f) => { const m = R(40000, 15000, 90000, 500), r = R(0.86, 0.8, 0.92, 0.001), k = R(0.99, 0.975, 0.999, 0.001), V = rd(m / r, 0), Vo = rd(V / k, 0);
        const v = { m: f(m, 0), r: f(r, 3), k: f(k, 3), V: f(V, 0), Vo: f(Vo, 0) };
        return { q: tf('A tanker must load {m} t of crude oil with a density at 15 °C of {r} t/m³. At the loading temperature the volume correction factor is {k}. What volume should the tanks show?', v),
          steps: [tf('Volume at 15 °C = mass ÷ density at 15 °C = {m} ÷ {r} = {V} m³.', v),
            tf('The oil is warmer, so it takes up more room: observed volume = {V} ÷ {k} = {Vo} m³.', v), t('The tank gauges measure that observed volume, from the ullage.')], ans: Vo, dec: 0, unit: 'm³' }; },
      // how much a tank may take
      (R, f) => { const C = R(12000, 5000, 25000, 100), r = R(0.85, 0.78, 0.95, 0.01), V = rd(C * 0.98, 0), m = rd(V * r, 0);
        const v = { C: f(C, 0), r: f(r, 2), p: f(0.98, 2), V: f(V, 0), m: f(m, 0) };
        return { q: tf('A cargo tank holds {C} m³. Tanks are filled to no more than 98% to leave room for the oil to expand. How many tonnes of oil with a density of {r} t/m³ can it take?', v),
          steps: [tf('Usable volume: {C} × {p} = {V} m³.', v), tf('Mass = {V} × {r} = {m} t.', v)], ans: m, dec: 0, unit: 't' }; }
    ],
    stowage: [
      // centre of gravity of a stack on deck
      (R, f) => { const h = R(22, 15, 28, 0.1), H = 2.59, w = [R(28, 10, 30, 1), R(22, 10, 30, 1), R(16, 8, 30, 1), R(10, 4, 30, 1)].sort((x, y) => y - x);
        const k = w.map((_, i) => rd(h + H * (i + 0.5), 2)), M = rd(w.reduce((s, x, i) => s + x * k[i], 0), 1), W = w.reduce((s, x) => s + x, 0), K = rd(M / W, 2);
        const v = { h: f(h, 1), H: f(H, 2), a: f(w[0], 0), b: f(w[1], 0), c: f(w[2], 0), d: f(w[3], 0), k1: f(k[0], 2), k2: f(k[1], 2), k3: f(k[2], 2), k4: f(k[3], 2), M: f(M, 1), W: f(W, 0), K: f(K, 2) };
        return { q: tf('Four containers stand in a stack on deck, the lowest on a hatch cover {h} m above the keel. Each box is {H} m high, with its centre of gravity at half its height. From the bottom up they weigh {a}, {b}, {c} and {d} t. Find the height of the stack\'s centre of gravity above the keel.', v),
          steps: [tf('Heights of the four centres: {k1}, {k2}, {k3} and {k4} m.', v),
            tf('Moments: {a} × {k1} + {b} × {k2} + {c} × {k3} + {d} × {k4} = {M} t·m, for {W} t.', v),
            tf('KG of the stack = {M} ÷ {W} = {K} m. Heavy boxes at the bottom keep it low.', v)], ans: K, dec: 2, unit: 'm' }; },
      // list from loading containers off the centre line
      (R, f) => { const D = R(30000, 20000, 60000, 1000), KG = R(9, 7, 11, 0.1), KM = rd(KG + R(1.8, 1.2, 2.5, 0.1), 1), w = R(200, 60, 300, 20), kg = rd(KM + R(10, 6, 16, 0.5), 1), d = R(8, 3, 10, 0.5);
        const W = D + w, KG1 = rd((D * KG + w * kg) / W, 2), GM = rd(KM - KG1, 2), g = rd(w * d / W, 3), tn = rd(g / GM, 4), th = rd(atanD(tn), 1);
        const v = { D: f(D, 0), KG: f(KG, 1), KM: f(KM, 1), w: f(w, 0), kg: f(kg, 1), d: f(d, 1), W: f(W, 0), KG1: f(KG1, 2), GM: f(GM, 2), g: f(g, 3), tn: f(tn, 4), th: f(th, 1) };
        return { q: tf('A container ship of {D} t has KG {KG} m and KM {KM} m. She loads {w} t of containers on deck, {kg} m above the keel and {d} m to port of the centre line. Take KM as unchanged. Find the list.', v),
          steps: [tf('New KG: ({D} × {KG} + {w} × {kg}) ÷ {W} = {KG1} m, so GM = {KM} − {KG1} = {GM} m.', v),
            tf('G moves sideways: {w} × {d} ÷ {W} = {g} m.', v), tf('tan θ = {g} ÷ {GM} = {tn}, so she lists {th}° to port.', v),
            t('The planner balances each bay across the ship, so that the ship sails upright.')], ans: th, dec: 1, unit: '°' }; }
    ]
  };
  return E[id] || [];
}
"""
