// The words and buttons of the page around the game. The canvas belongs to SAIL; these only call it.
function sailBlock() {
  const on = SAIL.now(), now = SAIL.windNow(), C = SAIL.crew(), focus = (fn) => () => { fn(); SAIL.focus(); };
  const pill = (on) => 'min-height:44px;padding:0 14px;border-radius:999px;border:1px solid #0B2233;font:inherit;font-size:14px;font-weight:600;' + (on ? 'background:#0B2233;color:#F3F0E8' : 'background:#FFFDF8;color:#0B2233');
  const btn = (label, fn, off) => ({ label, pick: focus(fn), off: off ? 'true' : 'false', style: 'min-height:44px;min-width:44px;padding:0 14px;border-radius:8px;border:1px solid #0B2233;font:inherit;font-size:14px;font-weight:600;background:#FFFDF8;color:#0B2233;' + (off ? 'opacity:.45' : '') });
  const tile = (n, label, on, fn, ok) => ({ n: ok ? '✓' : n, label, on: on ? 'true' : 'false', pick: focus(fn), dot: 'flex:none;width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;' + (ok ? 'background:#1E7F56;color:#FFFFFF' : on ? 'background:#F0A35E;color:#0B2233' : 'background:#E6EEF1;color:#0B2233'), style: 'min-height:52px;padding:8px 12px;border-radius:12px;border:1px solid ' + (on ? '#0B2233;background:#0B2233;color:#F3F0E8' : '#D6CFBF;background:#FFFDF8;color:#0B2233') + ';font:inherit;font-size:15px;font-weight:600;text-align:left;display:flex;gap:10px;align-items:center' });
  const pick = (label, on, fn) => ({ label, on: on ? 'true' : 'false', style: pill(on), pick: focus(fn) });
  const eng = Math.round(C.eng * 100), power = eng ? (eng > 0 ? t('ahead {n}%') : t('astern {n}%')).replace('{n}', Math.abs(eng)) : t('off');
  const gear = SAIL.gear(), X = SAIL.exNow(), W = SAIL.exWords(X), ids = SAIL.exIds(), w = X && W[X.id], i = X ? ids.indexOf(X.id) : -1, les = X && SAIL.exLesson(X.id), go = (id) => () => { SAIL.exercise(id); SAIL.focus(); };
  return {
    ex: {
      h: t('Exercises'), items: ids.map((id, k) => tile(String(k + 1), W[id][0], !!X && X.id === id, () => SAIL.exercise(id), SAIL.exDone(id))).concat(tile('~', t('Sail freely'), !X, () => SAIL.exercise(null))),
      on: !!X, name: w ? w[0] : '', steps: w ? w[1].map((text, k) => ({ text, mark: k < X.i ? '✓' : String(k + 1), style: 'display:flex;gap:10px;align-items:flex-start;' + (k === X.i ? 'font-weight:700;color:#0B2233' : 'color:#4A5A66'), dot: 'flex:none;width:24px;height:24px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;' + (k < X.i ? 'background:#1E7F56;color:#FFFFFF' : k === X.i ? 'background:#0B2233;color:#F3F0E8' : 'border:1px solid #4A5A66;color:#33444F') })) : [],
      done: !!X && X.done, learnH: t('What you learned'), learn: w && X.done ? w[2] : '', lesson: !!les && X.done, href: '#learn/' + les, lessonLabel: t('Open the lesson'),
      btns: X ? [btn(SAIL.demo() ? t('Now you') : t('Show me'), () => SAIL.show()), btn(t('Start the exercise again'), go(X.id))].concat(ids[i + 1] ? [btn(t('Next') + ': ' + W[ids[i + 1]][0], go(ids[i + 1]))] : []) : [],
    },
    allH: t('All controls'), keysH: t('Keys and controller'), look: t('To look around, drag with the right mouse button, or with two fingers in full screen. There the mouse wheel zooms too. Changing the view turns the picture straight again.'),
    groups: [
      { h: t('Wind'), picks: [['light', t('Light')], ['moderate', t('Moderate')], ['strong', t('Strong')]].map(([id, l]) => pick(l, now === id, () => SAIL.wind(id))), btns: [] },
      { h: t('Weather'), picks: Object.entries(SAIL.skyWords()).map(([id, l]) => pick(l, SAIL.weatherNow() === id, () => SAIL.weather(id))), btns: [] },
      { h: t('Time of day'), picks: Object.entries(SAIL.timeWords()).map(([id, l]) => pick(l, SAIL.timeNow() === id, () => SAIL.daytime(id))), btns: [] },
      { h: t('Sheets'), picks: [pick(t('Sail help'), C.help, () => SAIL.help())], btns: [btn(t('Pull in'), () => SAIL.sheet(-1)), btn(t('Let out'), () => SAIL.sheet(1))] },
      { h: t('Sails'), picks: [], btns: [btn(C.sails ? t('Lower the sails') : t('Hoist the sails'), () => SAIL.sails()), btn(t('Take in a reef'), () => SAIL.reef(1), C.reef > 1), btn(t('Shake out a reef'), () => SAIL.reef(-1), C.reef < 1)] },
      { h: t('Engine') + ': ' + power, picks: [], btns: [btn(t('Astern'), () => SAIL.engine(C.eng > 0 ? 0 : C.eng - 0.5), C.eng <= -1), btn(t('Stop'), () => SAIL.engine(0), !eng), btn(t('Ahead'), () => SAIL.engine(C.eng < 0 ? 0 : C.eng + 0.5), C.eng >= 1)] },
      { h: t('Anchor and lines'), picks: [], btns: [btn(gear.anchor ? t('Bring up the anchor') : t('Let go the anchor'), () => SAIL.anchor())].concat(gear.anchor ? [btn(t('Less chain'), () => SAIL.sheet(-1)), btn(t('More chain'), () => SAIL.sheet(1))] : [], [btn(gear.moored ? t('Let go the lines') : t('Make the lines fast'), () => SAIL.lines())]) },
      { h: t('Start again'), picks: [], btns: [btn(t('In the bay'), () => SAIL.start('bay')), btn(t('At anchor'), () => SAIL.start('anchor')), btn(t('In the harbour'), () => SAIL.start('berth'))] },
      { h: t('Picture and sound'), picks: [pick(t('Show wind and forces'), on.aids, () => SAIL.aids()), pick(t('Sound'), on.sound, () => SAIL.sound()), pick(t('Time') + ' ×4', on.fast, () => SAIL.fast())], btns: [btn(t('Change the view'), () => SAIL.camera()), btn(SAIL.isPaused() ? t('Go on') : t('Pause'), () => SAIL.pause()), btn(t('Full screen'), () => SAIL.fullscreen(true))] },
    ],
    tip: t('Drag sideways on the picture to steer. Let go, and she keeps her course. With sail help on, the crew trims the sheets for you; pull a sheet yourself and you take over.'),
    keys: (SAIL.hasPad() ? t('Controller: the left stick steers, the triggers pull the sheets in and let them out, up and down on the D-pad run the engine, left hoists or lowers the sails, the shoulder buttons reef.') + ' ' : '') + (TOUCH ? '' : t('Keys: ← and → steer, ↑ and ↓ pull the sheets in and let them out, Shift and N run the engine ahead and astern, 0 stops it, H hoists or lowers the sails, R and T reef, L is sail help, C changes the view, U changes the weather, J the time of day, V shows wind and forces, X speeds up the time, F is full screen, O is sound, E shows the exercises, G shows how an exercise is done, K drops and lifts the anchor, M makes the lines fast, P pauses, Backspace starts again. Click the picture first.')),
    note: t('The sailing is simplified but true to the lessons, and does not replace training. Nothing about the exercises is stored.'),
  };
}
