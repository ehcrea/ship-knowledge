"""Study layer: the sources and rules behind the structure pages and the lessons, and the stability lab
(an interactive GZ curve under the stability lesson).

    python3 tools/drawings/study.py

Puts the code (refsOf, the stability model and stabLab) between /*STUDY*/ and /*end STUDY*/ before the 3D models,
the templates between <!--SRC:...--> markers, and a few one-line hooks into the Component (marked //STUDY), so
running it again replaces them. Every text is a t('...') literal, so tools/i18n/extract.py finds it.
"""
import os
import re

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
    ],
    'shipbuild': [
        (EYRES, 'Textbook: shipyards, blocks, welding and launching.'),
    ],
    'lights': [
        ('COLREGs 1972, Part C, Rules 20 to 31', 'Lights and shapes.'),
        ('COLREGs 1972, Part B, Rules 13 to 15', 'Overtaking, head-on and crossing situations.'),
    ],
    'mooring': [
        ('OCIMF, Mooring Equipment Guidelines (MEG4)', 'Design and safe use of mooring lines, winches and fittings.'),
    ],
    'lifeboats': [
        ('SOLAS, Chapter III', 'Life-saving appliances and arrangements.'),
        ('LSA Code', 'International Life-Saving Appliance Code: lifeboats, liferafts and launching.'),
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
    ],
}


def js(s):
    return "t('" + s.replace('\\', '\\\\').replace("'", "\\'") + "')"


def refs_js():
    rows = []
    for k, v in REFS.items():
        rows.append(f"    {k}: [" + ', '.join(f'[{js(a)}, {js(b)}]' for a, b in v) + ']')
    return 'function refsOf(id) {\n  const R = {\n' + ',\n'.join(rows) + '\n  };\n  return (R[id] || []).map(([s, w]) => ({ s, w }));\n}\n'


CODE = r"""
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
<div style="display: flex; flex-wrap: wrap; gap: 8px; align-items: center">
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

# one-line hooks into the Component, each with a //STUDY tag and an anchor it goes after
HOOKS = [
    ("wordsLabel: t('Words in this lesson:'),", " refs: refsOf(L.id), hasRefs: refsOf(L.id).length > 0, //STUDY"),
    ("details: det, hasDetails: det.length > 0,", " refs: refsOf(S.id), hasRefs: refsOf(S.id).length > 0, lab: stabLab(this, s), //STUDY"),
    ("details: t('Vessel details'), close: t('Close'),", " refs: t('Sources and rules'), refsNote: t('The main rules and books behind this page. The guide simplifies them: for study or work, read the source itself.'), //STUDY"),
    ("lplay: true, lend: false, lnonce: 0", ", lab: { type: 'ore', cargo: 40000, db: 3000, ts: 0, deck: 0, heel: 20 } /*STUDY*/"),
]


if __name__ == '__main__':
    s = open(P, encoding='utf-8').read()
    # code
    s = re.sub(r'/\*STUDY\*/\n.*?/\*end STUDY\*/\n', '', s, flags=re.S)
    code = '/*STUDY*/\n' + refs_js() + CODE.strip() + '\n/*end STUDY*/\n'
    a = s.index('/*H3D*/')
    s = s[:a] + code + s[a:]
    # templates
    s = re.sub(r'<!--SRC:(ship|lesson|lab)-->.*?<!--end SRC:\1-->\n?', '', s, flags=re.S)
    det = '{{f.v}}</dd></div>\n</sc-for>\n</dl>\n'
    assert s.count(det) == 1
    s = s.replace(det, det + SRC_SHIP + '\n')
    i = s.index('{{an.wordsLabel}}')
    i = s.index('</sc-for>\n</div>\n', i) + len('</sc-for>\n</div>\n')
    s = s[:i] + SRC_LESSON + '\n' + s[i:]
    note = '<p style="margin: 0; font-size: 13px; color: #4A5A66">{{an.note}}</p>\n'
    assert s.count(note) == 1
    s = s.replace(note, LAB_TPL + '\n' + note)
    # hooks
    s = re.sub(r', lab: \{ type: [^}]*\} /\*STUDY\*/', '', s)
    s = re.sub(r' refs: [^\n]*?//STUDY', '', s)
    for anchor, add in HOOKS:
        assert s.count(anchor) == 1, anchor
        s = s.replace(anchor, anchor + add)
    open(P, 'w', encoding='utf-8').write(s)
    print('study layer written:', sum(len(v) for v in REFS.values()), 'references on', len(REFS), 'pages and lessons, and the stability lab')
